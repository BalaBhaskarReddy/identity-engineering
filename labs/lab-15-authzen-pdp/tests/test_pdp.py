import json
import sys
import tempfile
import time
import unittest
import urllib.error
import urllib.request
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB / "src"))
from pdp_service import DecisionService, serve  # noqa: E402
from pep import Pep  # noqa: E402
from opa_tools import OpaServer, build_signed_bundle, keypair  # noqa: E402  (Lab 13, via pdp_service's path)
import cedar_lab  # noqa: E402

TABLE = cedar_lab.TABLE
PEP_TOKEN = "illustrative-pep-credential-not-a-real-secret"
ASHA = {"type": "Customer", "id": "c-1"}
MALLORY = {"type": "Customer", "id": "c-9"}
A100 = {"type": "Account", "id": "a-100"}


def post(base, path, body, token=PEP_TOKEN, request_id=None):
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    if request_id:
        headers["X-Request-ID"] = request_id
    req = urllib.request.Request(base + path, data=json.dumps(body).encode(), method="POST", headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            return r.status, json.loads(r.read()), r.headers
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read()), e.headers


class AuthzenService(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        d = Path(cls.tmp.name)
        key, pub = keypair(d)
        cls.opa = OpaServer(build_signed_bundle(d, key, "r-2026-11-23"), pub)
        assert cls.opa.start(), "OPA shadow engine did not start"
        cls.log = d / "decisions.jsonl"
        cls.svc = DecisionService(TABLE, {PEP_TOKEN: "pep-accounts-api"}, cls.log, cls.opa, "r-2026-11-23")
        cls.httpd, cls.base = serve(cls.svc)

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.opa.stop()
        cls.tmp.cleanup()

    def records(self):
        return [json.loads(line) for line in self.log.read_text().splitlines()]

    # --- AuthZEN interface -------------------------------------------------------------------------------------
    def test_metadata_document(self):
        with urllib.request.urlopen(self.base + "/.well-known/authzen-configuration") as r:
            meta = json.loads(r.read())
        self.assertEqual(meta["policy_decision_point"], self.base)
        self.assertEqual(meta["access_evaluation_endpoint"], self.base + "/access/v1/evaluation")

    def test_single_evaluation_permit_and_deny(self):
        s, body, _ = post(self.base, "/access/v1/evaluation", {"subject": ASHA, "action": {"name": "read"}, "resource": A100})
        self.assertEqual((s, body["decision"]), (200, True))
        s, body, _ = post(self.base, "/access/v1/evaluation", {"subject": MALLORY, "action": {"name": "read"}, "resource": A100})
        self.assertEqual((s, body["decision"]), (200, False))

    def test_request_id_is_echoed(self):
        _, _, headers = post(self.base, "/access/v1/evaluation", {"subject": ASHA, "action": {"name": "read"}, "resource": A100},
                             request_id="rid-42")
        self.assertEqual(headers.get("X-Request-ID"), "rid-42")

    def test_unauthenticated_pep_rejected(self):
        s, _, _ = post(self.base, "/access/v1/evaluation", {"subject": ASHA, "action": {"name": "read"}, "resource": A100}, token=None)
        self.assertEqual(s, 401)

    def test_malformed_request_is_400(self):
        s, _, _ = post(self.base, "/access/v1/evaluation", {"subject": {"type": "Customer"}, "action": {"name": "read"}, "resource": A100})
        self.assertEqual(s, 400)

    def test_unknown_resource_is_deny_with_error_context(self):
        s, body, _ = post(self.base, "/access/v1/evaluation", {"subject": ASHA, "action": {"name": "read"},
                                                               "resource": {"type": "Account", "id": "a-404"}})
        self.assertEqual((s, body["decision"], body["context"]["error"]["status"]), (200, False, 404))

    def test_caller_supplied_properties_are_ignored(self):
        """Context enrichment: Mallory claims to be the owner; the PDP reads the owner from the account record."""
        forged = {"type": "Account", "id": "a-100", "properties": {"owner": "c-9", "delegates": ["c-9"]}}
        _, body, _ = post(self.base, "/access/v1/evaluation", {"subject": {**MALLORY, "properties": {"type": "Employee"}},
                                                               "action": {"name": "read"}, "resource": forged})
        self.assertFalse(body["decision"])

    def test_batch_with_defaults_execute_all(self):
        body = {"subject": ASHA, "action": {"name": "read"},
                "evaluations": [{"resource": A100}, {"resource": {"type": "Account", "id": "a-200"}},
                                {"subject": MALLORY, "resource": A100}]}
        _, out, _ = post(self.base, "/access/v1/evaluations", body)
        self.assertEqual([e["decision"] for e in out["evaluations"]], [True, True, False])

    def test_batch_deny_on_first_deny_short_circuits(self):
        body = {"action": {"name": "read"}, "resource": A100, "options": {"evaluations_semantic": "deny_on_first_deny"},
                "evaluations": [{"subject": ASHA}, {"subject": MALLORY}, {"subject": {"type": "Customer", "id": "c-2"}}]}
        _, out, _ = post(self.base, "/access/v1/evaluations", body)
        self.assertEqual([e["decision"] for e in out["evaluations"]], [True, False])

    # --- evidence ----------------------------------------------------------------------------------------------
    def test_decision_log_has_versions_and_no_properties(self):
        post(self.base, "/access/v1/evaluation", {"subject": {**ASHA, "properties": {"email": "asha@example.com"}},
                                                  "action": {"name": "transfer"}, "resource": {"type": "Account", "id": "a-200"},
                                                  "context": {"amount": 10, "acr": "aal2"}}, request_id="rid-frozen")
        rec = [r for r in self.records() if r["request_id"] == "rid-frozen"][-1]
        self.assertFalse(rec["decision"])
        self.assertEqual(rec["determining_policies"], ["frozen-no-transfer"])
        self.assertTrue(rec["policy_version"].startswith("cedar-sha256:"))
        self.assertEqual(rec["shadow"], {"engine": "opa", "bundle_revision": "r-2026-11-23", "decision": False, "mismatch": False})
        self.assertNotIn("asha@example.com", json.dumps(rec), "decision logs carry identifiers, not personal properties")

    def test_shadow_engine_disagreement_is_flagged(self):
        """A candidate Cedar change that drops the forbid: OPA (shadow, current policy) disagrees, and the log says so."""
        weakened = cedar_lab.POLICIES.replace("forbid (principal", "permit (principal").replace("when { resource.frozen }", "when { false }")
        svc = DecisionService(TABLE, {PEP_TOKEN: "pep-test"}, self.log, self.opa, "r-2026-11-23", cedar_policies=weakened)
        d = svc.evaluate({"subject": ASHA, "action": {"name": "transfer"}, "resource": {"type": "Account", "id": "a-200"},
                          "context": {"amount": 10, "acr": "aal2"}}, "pep-test", "rid-shadow")
        self.assertTrue(d["decision"])
        rec = [r for r in self.records() if r["request_id"] == "rid-shadow"][-1]
        self.assertTrue(rec["shadow"]["mismatch"])


class PepFailModes(unittest.TestCase):
    def test_fail_closed_by_default_when_pdp_unreachable(self):
        pep = Pep("http://127.0.0.1:9", PEP_TOKEN, timeout_s=0.2)
        self.assertEqual(pep.authorize(ASHA, "transfer", A100, {"amount": 10, "acr": "aal2"}), (False, "fail-closed"))

    def test_fail_open_only_for_explicitly_listed_low_risk_actions(self):
        pep = Pep("http://127.0.0.1:9", PEP_TOKEN, fail_open_actions=frozenset({"read"}), timeout_s=0.2)
        self.assertEqual(pep.authorize(ASHA, "read", A100), (True, "fail-open"))
        self.assertEqual(pep.authorize(ASHA, "transfer", A100, {"amount": 10, "acr": "aal2"})[1], "fail-closed")

    def test_non_object_or_non_boolean_responses_never_permit(self):
        import http.server, threading
        bodies = [b'"true"', b'[true]', b'{"decision": "true"}', b'{"error": "x"}']

        class H(http.server.BaseHTTPRequestHandler):
            def do_POST(self):
                self.rfile.read(int(self.headers.get("Content-Length", 0)))
                body = bodies.pop(0)
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("X-Request-ID", self.headers.get("X-Request-ID"))
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *a):
                pass

        httpd = http.server.HTTPServer(("127.0.0.1", 0), H)
        threading.Thread(target=httpd.serve_forever, daemon=True).start()
        try:
            pep = Pep(f"http://127.0.0.1:{httpd.server_address[1]}", PEP_TOKEN)
            for _ in range(4):
                self.assertFalse(pep.authorize(ASHA, "transfer", A100, {"amount": 10, "acr": "aal2"})[0])
        finally:
            httpd.shutdown()
            httpd.server_close()

    def test_cache_hits_within_ttl_then_expires(self):
        tmp = tempfile.TemporaryDirectory()
        svc = DecisionService(TABLE, {PEP_TOKEN: "pep-cache"}, Path(tmp.name) / "log.jsonl")
        httpd, base = serve(svc)
        now = [1000.0]
        try:
            pep = Pep(base, PEP_TOKEN, cache_ttl_s=5.0, clock=lambda: now[0])
            self.assertEqual(pep.authorize(ASHA, "read", A100), (True, "pdp"))
            self.assertEqual(pep.authorize(ASHA, "read", A100), (True, "cache"))
            now[0] += 6
            self.assertEqual(pep.authorize(ASHA, "read", A100), (True, "pdp"))
            self.assertEqual(pep.calls, 2)
        finally:
            httpd.shutdown(); tmp.cleanup()


if __name__ == "__main__":
    unittest.main()
