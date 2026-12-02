"""Lab 39 - OpenID Shared Signals Framework 1.0: a transmitter and a receiver over HTTPS (teaching code, Python 3.13).

Transmitter (C-30 hub role, or an IdP): Transmitter Configuration Metadata at /.well-known/ssf-configuration, JWKS,
stream management (create/read/update/delete), status (enabled/paused/disabled), add/remove subject, verification,
SETs signed with ES256 (typ secevent+jwt, sub_id, txn, no exp), delivery by push (RFC 8935) or poll (RFC 8936).
Receiver (a relying party): discovers the transmitter, creates a stream, validates every SET before acknowledging,
and maps CAEP session-revoked / credential-change to its session store.
Real TLS 1.3 and real signatures; bearer tokens, identifiers and the session store are illustrative.
"""
import hashlib
import http.client
import json
import ssl
import threading
import time
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

import jwt
from cryptography.hazmat.primitives.asymmetric import ec

PUSH, POLL = "urn:ietf:rfc:8935", "urn:ietf:rfc:8936"
SSF = "https://schemas.openid.net/secevent/ssf/event-type/"
CAEP = "https://schemas.openid.net/secevent/caep/event-type/"
VERIFICATION, STREAM_UPDATED = SSF + "verification", SSF + "stream-updated"
SUPPORTED = [CAEP + "session-revoked", CAEP + "credential-change", CAEP + "device-compliance-change",
             CAEP + "risk-level-change", VERIFICATION, STREAM_UPDATED]


def canon(obj) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"))


def subject_matches(added: dict, sub_id: dict) -> bool:
    """A complex subject matches if its user member equals an added simple subject (or the subjects are equal)."""
    return canon(added) == canon(sub_id) or canon(added) == canon(sub_id.get("user", {}))


class _Json(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def body(self):
        n = int(self.headers.get("Content-Length", 0))
        return self.rfile.read(n) if n else b""

    def reply(self, code, obj=None, ctype="application/json"):
        data = b"" if obj is None else (obj if isinstance(obj, bytes) else json.dumps(obj).encode())
        self.send_response(code)
        if data:
            self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


# --------------------------------------------------------------------------------------------------- transmitter
class Transmitter:
    def __init__(self, receivers: dict[str, str], min_verification_interval: int = 2):
        self.receivers = receivers                      # bearer token -> receiver audience (illustrative credentials)
        self.key = ec.generate_private_key(ec.SECP256R1())
        self.kid = hashlib.sha256(self.key.public_key().public_numbers().x.to_bytes(32, "big")).hexdigest()[:16]
        self.streams: dict[str, dict] = {}
        self.min_verification_interval = min_verification_interval
        self.lock = threading.RLock()
        self.push_log: list[tuple[str, int]] = []
        self.issuer = None

    # -- SETs
    def make_set(self, stream: dict, event_type: str, sub_id: dict, claims: dict, txn: str) -> tuple[str, str]:
        jti = uuid.uuid4().hex
        payload = {"iss": self.issuer, "iat": int(time.time()), "jti": jti, "aud": stream["aud"], "txn": txn,
                   "sub_id": sub_id, "events": {event_type: claims}}
        return jti, jwt.encode(payload, self.key, algorithm="ES256", headers={"typ": "secevent+jwt", "kid": self.kid})

    def emit(self, event_type: str, sub_id: dict, claims: dict, txn: str | None = None) -> int:
        """Send one event to every stream that asked for it and covers the subject. Returns the number of SETs made."""
        txn, n = txn or uuid.uuid4().hex, 0
        with self.lock:
            for s in self.streams.values():
                if event_type not in s["events_delivered"] or s["status"] == "disabled":
                    continue
                if event_type not in (VERIFICATION, STREAM_UPDATED) and not any(subject_matches(a, sub_id) for a in s["subjects"]):
                    continue
                jti, token = self.make_set(s, event_type, sub_id, claims, txn)
                n += 1
                if s["status"] == "paused" and event_type != STREAM_UPDATED:
                    s["held"].append((jti, token))        # SSF: SHOULD hold events while paused
                else:
                    self._deliver(s, jti, token)
        return n

    def _deliver(self, s, jti, token):
        if s["delivery"]["method"] == POLL:
            s["queue"][jti] = token
            return
        u = urlparse(s["delivery"]["endpoint_url"])
        conn = http.client.HTTPSConnection(u.hostname, u.port, context=self.client_ctx, timeout=5)
        headers = {"Content-Type": "application/secevent+jwt", "Accept": "application/json"}
        if s["delivery"].get("authorization_header"):
            headers["Authorization"] = s["delivery"]["authorization_header"]
        try:
            conn.request("POST", u.path, body=token, headers=headers)
            r = conn.getresponse()
            r.read()
            self.push_log.append((jti, r.status))
            if r.status != 202:
                s["failed"][jti] = token                 # kept for retry or operator review
        except OSError:
            self.push_log.append((jti, 0))
            s["failed"][jti] = token

    def set_status(self, stream_id: str, status: str, reason: str | None = None, unilateral=False):
        with self.lock:
            s = self.streams[stream_id]
            if unilateral:                               # SSF 8.1.5: tell the receiver before pausing or disabling
                self.emit_stream_updated(s, status, reason)
            s["status"] = status
            if status == "disabled":
                s["held"].clear()
            if status == "enabled":
                held, s["held"] = s["held"], []
                for jti, token in held:
                    self._deliver(s, jti, token)

    def emit_stream_updated(self, s, status, reason):
        claims = {"status": status, **({"reason": reason} if reason else {})}
        jti, token = self.make_set(s, STREAM_UPDATED, {"format": "opaque", "id": s["stream_id"]}, claims, uuid.uuid4().hex)
        self._deliver(s, jti, token)

    # -- HTTP
    def handler(tx):
        class H(_Json):
            def auth(self):
                h = self.headers.get("Authorization", "")
                aud = tx.receivers.get(h[7:]) if h.startswith("Bearer ") else None
                if aud is None:
                    self.reply(401, {"error": "invalid_token"})
                return aud

            def stream_for(self, aud, sid):
                s = tx.streams.get(sid)
                if s is None or s["aud"] != aud:          # a receiver sees only its own streams
                    self.reply(404, {"error": "unknown stream"})
                    return None
                return s

            def public(self, s):
                return {k: v for k, v in s.items() if k not in ("queue", "held", "failed", "subjects", "status", "last_verify")}

            def do_GET(self):
                u = urlparse(self.path)
                if u.path == "/.well-known/ssf-configuration":
                    b = tx.issuer
                    return self.reply(200, {"spec_version": "1_0", "issuer": b, "jwks_uri": b + "/jwks.json",
                                            "delivery_methods_supported": [PUSH, POLL],
                                            "configuration_endpoint": b + "/ssf/streams", "status_endpoint": b + "/ssf/status",
                                            "add_subject_endpoint": b + "/ssf/subjects/add",
                                            "remove_subject_endpoint": b + "/ssf/subjects/remove",
                                            "verification_endpoint": b + "/ssf/verify",
                                            "authorization_schemes": [{"spec_urn": "urn:ietf:rfc:6749"}], "default_subjects": "NONE"})
                if u.path == "/jwks.json":
                    jwk = json.loads(jwt.algorithms.ECAlgorithm.to_jwk(tx.key.public_key()))
                    return self.reply(200, {"keys": [{**jwk, "kid": tx.kid, "alg": "ES256", "use": "sig"}]})
                aud = self.auth()
                if aud is None:
                    return
                sid = parse_qs(u.query).get("stream_id", [None])[0]
                s = self.stream_for(aud, sid)
                if s is None:
                    return
                if u.path == "/ssf/streams":
                    return self.reply(200, self.public(s))
                if u.path == "/ssf/status":
                    return self.reply(200, {"stream_id": sid, "status": s["status"]})
                self.reply(404)

            def do_DELETE(self):
                aud = self.auth()
                if aud is None:
                    return
                sid = parse_qs(urlparse(self.path).query).get("stream_id", [None])[0]
                if self.stream_for(aud, sid) is not None:
                    with tx.lock:
                        del tx.streams[sid]
                    self.reply(204)

            def do_PATCH(self):
                aud = self.auth()
                if aud is None:
                    return
                req = json.loads(self.body() or b"{}")
                s = self.stream_for(aud, req.get("stream_id"))
                if s is None:
                    return
                with tx.lock:
                    if "events_requested" in req:
                        s["events_requested"] = req["events_requested"]
                        s["events_delivered"] = [e for e in SUPPORTED if e in req["events_requested"] or e in (VERIFICATION, STREAM_UPDATED)]
                    if "description" in req:
                        s["description"] = req["description"]
                self.reply(200, self.public(s))

            def do_POST(self):
                u = urlparse(self.path)
                aud = self.auth()
                if aud is None:
                    return
                req = json.loads(self.body() or b"{}")
                if u.path == "/ssf/streams":
                    d = req.get("delivery", {})
                    if d.get("method") not in (PUSH, POLL) or (d["method"] == PUSH and not d.get("endpoint_url", "").startswith("https://")):
                        return self.reply(400, {"error": "invalid delivery"})
                    sid = uuid.uuid4().hex
                    if d["method"] == POLL:
                        d = {**d, "endpoint_url": f"{tx.issuer}/ssf/poll/{sid}"}   # the transmitter supplies poll URLs
                    asked = req.get("events_requested", [])
                    s = {"stream_id": sid, "iss": tx.issuer, "aud": aud, "events_supported": SUPPORTED,
                         "events_requested": asked,
                         "events_delivered": [e for e in SUPPORTED if e in asked or e in (VERIFICATION, STREAM_UPDATED)],
                         "delivery": d, "min_verification_interval": tx.min_verification_interval,
                         "description": req.get("description"), "status": "enabled", "subjects": [], "queue": {},
                         "held": [], "failed": {}, "last_verify": 0.0}
                    with tx.lock:
                        tx.streams[sid] = s
                    return self.reply(201, self.public(s))
                sid = u.path.removeprefix("/ssf/poll/") if u.path.startswith("/ssf/poll/") else req.get("stream_id")
                s = self.stream_for(aud, sid)
                if s is None:
                    return
                if u.path == "/ssf/status":
                    if req.get("status") not in ("enabled", "paused", "disabled"):
                        return self.reply(400, {"error": "invalid status"})
                    tx.set_status(s["stream_id"], req["status"], req.get("reason"))
                    return self.reply(200, {"stream_id": s["stream_id"], "status": s["status"]})
                if u.path == "/ssf/subjects/add":
                    with tx.lock:
                        s["subjects"].append(req["subject"])
                    return self.reply(200)
                if u.path == "/ssf/subjects/remove":
                    with tx.lock:
                        s["subjects"] = [x for x in s["subjects"] if canon(x) != canon(req["subject"])]
                    return self.reply(204)
                if u.path == "/ssf/verify":
                    now = time.time()
                    if now - s["last_verify"] < s["min_verification_interval"]:
                        return self.reply(429, {"error": "too many verification requests"})
                    s["last_verify"] = now
                    self.reply(204)
                    claims = {"state": req["state"]} if "state" in req else {}
                    jti, token = tx.make_set(s, VERIFICATION, {"format": "opaque", "id": s["stream_id"]}, claims, uuid.uuid4().hex)
                    with tx.lock:
                        tx._deliver(s, jti, token)
                    return
                if u.path == f"/ssf/poll/{s['stream_id']}":
                    return self.poll(s, req)
                self.reply(404)

            def poll(self, s, req):                       # RFC 8936
                with tx.lock:
                    for j in req.get("ack", []):
                        s["queue"].pop(j, None)
                    for j, e in req.get("setErrs", {}).items():
                        s["failed"][j] = s["queue"].pop(j, None) or e
                    pending = list(s["queue"].items())
                mx = req.get("maxEvents")
                batch = pending if mx is None else pending[:mx]
                self.reply(200, {"sets": dict(batch), "moreAvailable": len(pending) > len(batch)})
        return H


# ------------------------------------------------------------------------------------------------------ receiver
# RFC 8935 Section 2.4 error codes, used directly so each refusal reads as the code the transmitter receives.
ERR = {"invalid_request", "invalid_key", "invalid_issuer", "invalid_audience", "authentication_failed", "access_denied"}


class SetError(Exception):
    def __init__(self, code, description):
        super().__init__(description)
        assert code in ERR, code
        self.code, self.description = code, description


class Receiver:
    LEEWAY = 60                                                   # seconds of clock skew tolerated on iat

    def __init__(self, expected_issuer: str, audience: str, bearer: str, ctx: ssl.SSLContext, push_secret: str):
        self.expected_issuer, self.aud, self.bearer, self.ctx = expected_issuer, audience, bearer, ctx
        self.push_auth = f"Bearer {push_secret}"
        self.seen: set[str] = set()
        self.sessions: dict[str, set] = {}             # subject email -> live session ids (illustrative store)
        self.not_before: dict[str, int] = {}
        self.verified_states: list[str] = []
        self.stream_status: list[str] = []
        self.errors: list[tuple[str, str]] = []
        self.meta, self.keys, self.stream = None, {}, None

    def _call(self, method, url, body=None, auth=True):
        u = urlparse(url)
        conn = http.client.HTTPSConnection(u.hostname, u.port, context=self.ctx, timeout=5)
        h = {"Content-Type": "application/json"}
        if auth:
            h["Authorization"] = f"Bearer {self.bearer}"
        conn.request(method, u.path + (f"?{u.query}" if u.query else ""), body=json.dumps(body) if body is not None else None, headers=h)
        r = conn.getresponse()
        data = r.read()
        return r.status, (json.loads(data) if data else None)

    def discover(self):
        u = urlparse(self.expected_issuer)
        code, meta = self._call("GET", f"{u.scheme}://{u.netloc}/.well-known/ssf-configuration{u.path}", auth=False)
        if code != 200 or meta["issuer"] != self.expected_issuer:   # SSF: issuer must match the one used to fetch
            raise ValueError("transmitter metadata issuer mismatch")
        self.meta = meta
        _, jwks = self._call("GET", meta["jwks_uri"], auth=False)
        self.keys = {k["kid"]: jwt.algorithms.ECAlgorithm.from_jwk(json.dumps(k)) for k in jwks["keys"]}
        return meta

    def create_stream(self, events, method=PUSH, endpoint_url=None):
        delivery = {"method": method}
        if method == PUSH:
            delivery.update(endpoint_url=endpoint_url, authorization_header=self.push_auth)
        code, s = self._call("POST", self.meta["configuration_endpoint"], {"delivery": delivery, "events_requested": events,
                                                                           "description": "Enterprise One RP"})
        self.stream = s
        return code, s

    def add_subject(self, subject):
        return self._call("POST", self.meta["add_subject_endpoint"], {"stream_id": self.stream["stream_id"], "subject": subject})[0]

    def request_verification(self, state):
        return self._call("POST", self.meta["verification_endpoint"], {"stream_id": self.stream["stream_id"], "state": state})[0]

    def set_status(self, status):
        return self._call("POST", self.meta["status_endpoint"], {"stream_id": self.stream["stream_id"], "status": status})

    # -- validation before acknowledgement (RFC 8935 Section 2; SSF Section 4)
    def validate(self, token: str) -> dict:
        try:
            header = jwt.get_unverified_header(token)
        except jwt.InvalidTokenError:
            raise SetError("invalid_request", "not a JWT")
        if header.get("typ") != "secevent+jwt":
            raise SetError("invalid_request", "typ is not secevent+jwt")
        if header.get("alg") != "ES256":
            raise SetError("invalid_key", "unexpected algorithm")
        key = self.keys.get(header.get("kid"))
        if key is None:
            raise SetError("invalid_key", "unknown kid")
        try:
            c = jwt.decode(token, key, algorithms=["ES256"], options={"verify_aud": False, "verify_iss": False,
                                                                      "require": ["iss", "iat", "jti", "events"]})
        except jwt.InvalidSignatureError:
            raise SetError("invalid_key", "signature does not verify")
        except jwt.InvalidTokenError as e:
            raise SetError("invalid_request", f"malformed SET: {type(e).__name__}")
        if not isinstance(c["iat"], (int, float)) or c["iat"] > time.time() + self.LEEWAY:
            raise SetError("invalid_request", "iat is not a NumericDate or is in the future")
        if c["iss"] != self.expected_issuer:
            raise SetError("invalid_issuer", "issuer not accepted")
        if self.aud not in (c["aud"] if isinstance(c.get("aud"), list) else [c.get("aud")]):
            raise SetError("invalid_audience", "SET not addressed to this receiver")
        if "exp" in c or "sub" in c or "sub_id" not in c:
            raise SetError("invalid_request", "SSF SETs carry sub_id and no exp or sub")
        return c

    def process(self, c: dict) -> str:
        if c["jti"] in self.seen:
            return "duplicate ignored"
        self.seen.add(c["jti"])
        (etype, claims), = c["events"].items()
        sub = c["sub_id"].get("user", c["sub_id"])
        who = sub.get("email")
        if etype == VERIFICATION:
            self.verified_states.append(claims.get("state"))
        elif etype == STREAM_UPDATED:
            self.stream_status.append(claims["status"])
        elif etype == CAEP + "session-revoked":
            self.sessions[who] = set()
        elif etype == CAEP + "credential-change":
            self.not_before[who] = claims.get("event_timestamp", c["iat"])
            self.sessions[who] = set()
        return etype

    def poll(self, max_events=10, ack=(), set_errs=None):
        code, r = self._call("POST", self.stream["delivery"]["endpoint_url"],
                             {"maxEvents": max_events, "returnImmediately": True, "ack": list(ack), "setErrs": set_errs or {}})
        acks, errs = [], {}
        for jti, token in r["sets"].items():
            try:
                self.process(self.validate(token))
                acks.append(jti)
            except SetError as e:
                errs[jti] = {"err": e.code, "description": e.description}
        return acks, errs, r.get("moreAvailable", False)

    def push_handler(rx):
        class H(_Json):
            def do_POST(self):
                if self.headers.get("Authorization") != rx.push_auth:
                    rx.errors.append(("authentication_failed", "push without the agreed authorization header"))
                    return self.reply(400, {"err": "authentication_failed", "description": "missing or wrong credentials"})
                if self.headers.get("Content-Type") != "application/secevent+jwt":
                    return self.reply(400, {"err": "invalid_request", "description": "wrong content type"})
                try:
                    c = rx.validate(self.body().decode())
                except SetError as e:
                    rx.errors.append((e.code, e.description))
                    return self.reply(400, {"err": e.code, "description": e.description})
                rx.process(c)                            # persisted before 202; heavier work would be asynchronous
                self.reply(202)
        return H


def serve(handler, cert, key, port=0):
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.minimum_version = ssl.TLSVersion.TLSv1_3
    ctx.load_cert_chain(cert, key)
    srv = ThreadingHTTPServer(("127.0.0.1", port), handler)
    srv.socket = ctx.wrap_socket(srv.socket, server_side=True)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv

