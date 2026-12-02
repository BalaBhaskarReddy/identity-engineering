"""Lab 15 - a centralized policy decision service with an AuthZEN-shaped interface (teaching code, Python 3.13).

Implements the HTTPS JSON binding of the OpenID AuthZEN Authorization API 1.0 *shape* over plain HTTP on loopback:
  GET  /.well-known/authzen-configuration
  POST /access/v1/evaluation    {subject, action, resource, context?} -> {decision, context?}
  POST /access/v1/evaluations   {evaluations: [...], subject?, action?, resource?, context?, options?} -> {evaluations: [...]}
Behind it: context enrichment from systems of record (PIP), a primary engine (Cedar via cedarpy, Lab 14) and a shadow
engine (OPA server with Lab 13's signed bundle) whose disagreements are logged, and a JSON-lines decision log.
Not production: no TLS, static bearer credentials for PEPs (production uses mTLS or workload identity, Chapter 30).
"""
import hashlib
import json
import sys
import threading
import time
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

LABS = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(LABS / "lab-14-cedar" / "src"))
sys.path.insert(0, str(LABS / "lab-13-opa-rego" / "src"))
import cedar_lab  # noqa: E402

SEMANTICS = {"execute_all", "deny_on_first_deny", "permit_on_first_permit"}


class BadRequest(Exception):
    pass


class DecisionService:
    def __init__(self, table: dict, pep_tokens: dict, log_path: Path, opa_server=None, opa_revision: str | None = None,
                 cedar_policies: str = cedar_lab.POLICIES):
        self.table = table                      # systems of record: accounts and principals
        self.pep_tokens = pep_tokens            # bearer value -> PEP name (illustrative credentials)
        self.log_path = log_path
        self.opa = opa_server                   # shadow engine (Lab 13 OpaServer) or None
        self.opa_revision = opa_revision
        self.cedar_policies = cedar_policies
        self.cedar_version = "cedar-sha256:" + hashlib.sha256(cedar_policies.encode()).hexdigest()[:12]
        self.lock = threading.Lock()

    # --- request validation and enrichment ---------------------------------------------------------------------
    @staticmethod
    def _require(obj, key, sub=None):
        v = obj.get(key) if isinstance(obj, dict) else None
        if sub:
            if not isinstance(v, dict) or not all(isinstance(v.get(k), str) and v.get(k) for k in sub):
                raise BadRequest(f"{key} must contain non-empty string fields {', '.join(sub)}")
        return v

    def validate(self, req: dict) -> dict:
        self._require(req, "subject", ("type", "id"))
        self._require(req, "resource", ("type", "id"))
        self._require(req, "action", ("name",))
        if "context" in req and not isinstance(req["context"], dict):
            raise BadRequest("context must be an object")
        return req

    def enrich(self, req: dict) -> tuple[str, str, str, dict]:
        """Trusted facts come from systems of record; caller-supplied resource and subject properties are ignored."""
        s, r = req["subject"], req["resource"]
        known = self.table["principals"].get(s["id"])
        if r["type"] != "Account" or r["id"] not in self.table["accounts"]:
            raise LookupError("unknown resource")
        if not known or known["type"] != s["type"]:
            raise LookupError("unknown subject")
        allowed_ctx = {"read": ("purpose",), "transfer": ("amount", "acr")}.get(req["action"]["name"], ())
        ctx = {k: v for k, v in req.get("context", {}).items() if k in allowed_ctx}
        return s["id"], req["action"]["name"], r["id"], ctx

    # --- evaluation ---------------------------------------------------------------------------------------------
    def evaluate(self, req: dict, pep: str, request_id: str | None) -> dict:
        decision_id = str(uuid.uuid4())
        try:
            principal, action, account, ctx = self.enrich(self.validate(req))
        except LookupError as e:
            self._log(decision_id, request_id, pep, req, False, "none", [], f"enrichment: {e}", None)
            return {"decision": False, "context": {"id": decision_id, "error": {"status": 404, "message": str(e)}}}
        try:
            primary = cedar_lab.decide(principal, action, account, ctx, policies=self.cedar_policies, table=self.table)
        except Exception as e:  # noqa: BLE001 - malformed request for the schema, unknown action: deny
            primary = {"allow": False, "policies": [], "errors": [f"engine: {type(e).__name__}"]}
        allow = primary["allow"] and not primary["errors"]  # an evaluation error never permits
        shadow = None
        if self.opa is not None:
            shadow = self._opa(principal, action, account, ctx)
        self._log(decision_id, request_id, pep, req, allow, "cedar", primary["policies"],
                  "; ".join(primary["errors"]) or None, shadow)
        return {"decision": allow, "context": {"id": decision_id}}

    def _opa(self, principal, action, account, ctx):
        p = {"id": principal, **self.table["principals"][principal]}
        r = {"type": "Account", "id": account, **self.table["accounts"][account]}
        try:
            return bool(self.opa.query("e1/customer_api/allow", {"principal": p, "action": action, "resource": r, "context": ctx}))
        except OSError:
            return None

    def evaluate_batch(self, body: dict, pep: str, request_id: str | None) -> dict:
        items = body.get("evaluations")
        if not isinstance(items, list) or not items:
            raise BadRequest("evaluations must be a non-empty array")
        semantic = (body.get("options") or {}).get("evaluations_semantic", "execute_all")
        if semantic not in SEMANTICS:
            raise BadRequest("unknown evaluations_semantic")
        out = []
        for item in items:
            merged = {k: item.get(k, body.get(k)) for k in ("subject", "action", "resource", "context") if item.get(k, body.get(k)) is not None}
            try:
                res = self.evaluate(merged, pep, request_id)
            except BadRequest as e:
                res = {"decision": False, "context": {"error": {"status": 400, "message": str(e)}}}
            out.append(res)
            if semantic == "deny_on_first_deny" and not res["decision"]:
                break
            if semantic == "permit_on_first_permit" and res["decision"]:
                break
        return {"evaluations": out}

    def _log(self, decision_id, request_id, pep, req, allow, engine, policies, error, shadow):
        rec = {"decision_id": decision_id, "time": time.time(), "request_id": request_id, "pep": pep,
               "subject": {"type": req.get("subject", {}).get("type"), "id": req.get("subject", {}).get("id")},
               "action": (req.get("action") or {}).get("name"),
               "resource": {"type": req.get("resource", {}).get("type"), "id": req.get("resource", {}).get("id")},
               "decision": allow, "engine": engine, "policy_version": self.cedar_version, "determining_policies": policies,
               "error": error, "shadow": None if shadow is None else {"engine": "opa", "bundle_revision": self.opa_revision,
                                                                       "decision": shadow, "mismatch": shadow != allow}}
        with self.lock, open(self.log_path, "a") as f:
            f.write(json.dumps(rec) + "\n")


def make_handler(svc: DecisionService, base_url: str):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def _send(self, status: int, body: dict, request_id: str | None = None):
            data = json.dumps(body).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            if request_id:
                self.send_header("X-Request-ID", request_id)  # AuthZEN: return the PEP's request identifier
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            if self.path == "/.well-known/authzen-configuration":
                return self._send(200, {"policy_decision_point": base_url,
                                        "access_evaluation_endpoint": base_url + "/access/v1/evaluation",
                                        "access_evaluations_endpoint": base_url + "/access/v1/evaluations"})
            self._send(404, {"error": "not found"})

        def do_POST(self):
            rid = self.headers.get("X-Request-ID")
            auth = self.headers.get("Authorization", "")
            pep = svc.pep_tokens.get(auth[7:]) if auth.startswith("Bearer ") else None
            if pep is None:
                return self._send(401, {"error": "PEP authentication required"}, rid)
            try:
                body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"null")
                if not isinstance(body, dict):
                    raise BadRequest("body must be a JSON object")
                if self.path == "/access/v1/evaluation":
                    return self._send(200, svc.evaluate(body, pep, rid), rid)
                if self.path == "/access/v1/evaluations":
                    return self._send(200, svc.evaluate_batch(body, pep, rid), rid)
                return self._send(404, {"error": "not found"}, rid)
            except (BadRequest, json.JSONDecodeError, ValueError) as e:
                return self._send(400, {"error": str(e)}, rid)
            except Exception:  # noqa: BLE001 - never leak internals; the PEP treats 500 as deny
                return self._send(500, {"error": "internal error"}, rid)

    return Handler


def serve(svc: DecisionService, port: int = 0) -> tuple[ThreadingHTTPServer, str]:
    httpd = ThreadingHTTPServer(("127.0.0.1", port), None)
    base = f"http://127.0.0.1:{httpd.server_address[1]}"
    httpd.RequestHandlerClass = make_handler(svc, base)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd, base
