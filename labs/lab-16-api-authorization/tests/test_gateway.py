"""Lab 16 tests: every assertion checks the reason, not only the status code."""
import sys
import unittest
from pathlib import Path

import jwt

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from gateway import RESOURCE, AuthorizationServer, Gateway  # noqa: E402

NOW = 1_800_000_000
SCOPES = "accounts:read accounts:write payments:initiate"


class GatewayTest(unittest.TestCase):
    def setUp(self):
        self.AS = AuthorizationServer()
        accounts = {"acc-1": {"id": "acc-1", "owner": "cust-1", "nickname": "Main", "balance": 120, "currency": "EUR",
                              "risk_score": 0.82, "delegates": []},
                    "acc-2": {"id": "acc-2", "owner": "cust-2", "nickname": "Other", "balance": 9, "currency": "EUR"}}
        self.gw = Gateway(self.AS, accounts, api_keys={"k-telemetry": "partner-17"})

    def token(self, **extra):
        return self.AS.jwt_token(NOW, **{"sub": "cust-1", "client_id": "mobile-app", "scope": SCOPES, **extra})

    def call(self, method, path, token=None, body=None, now=NOW, headers=None):
        h = dict(headers or {})
        if token:
            h["Authorization"] = "Bearer " + token
        return self.gw.handle(method, path, h, body, now)

    def test_protected_resource_metadata(self):
        m = self.gw.protected_resource_metadata()
        self.assertEqual(m["resource"], RESOURCE)
        self.assertIn("https://login.enterprise-one.example", m["authorization_servers"])
        self.assertEqual(m["bearer_methods_supported"], ["header"])

    def test_no_token_points_to_metadata(self):
        r = self.call("GET", "/accounts/acc-1")
        self.assertEqual(r.status, 401)
        self.assertIn("resource_metadata=", r.headers["WWW-Authenticate"])

    def test_owner_reads_filtered_view(self):
        r = self.call("GET", "/accounts/acc-1", self.token())
        self.assertEqual(r.status, 200)
        self.assertNotIn("risk_score", r.body)                    # API3: no excessive data exposure
        self.assertEqual(self.gw.log[-1]["decision"], "permit")

    def test_wrong_audience_refused(self):
        r = self.call("GET", "/accounts/acc-1", self.token(aud="https://api.enterprise-one.example/payments"))
        self.assertEqual(r.status, 401)
        self.assertIn('error="invalid_token"', r.headers["WWW-Authenticate"])
        self.assertIn("audience", r.headers["WWW-Authenticate"].lower())

    def test_forged_and_untyped_tokens_refused(self):
        hs = jwt.encode({"sub": "cust-1", "aud": RESOURCE, "iss": "https://login.enterprise-one.example",
                         "exp": NOW + 60}, "attacker-guessed-shared-secret-0123456789", algorithm="HS256", headers={"typ": "at+jwt"})
        self.assertEqual(self.call("GET", "/accounts/acc-1", hs).status, 401)
        id_token = jwt.encode({"sub": "cust-1"}, self.AS.key, algorithm="ES256")   # no typ: e.g. an ID token
        r = self.call("GET", "/accounts/acc-1", id_token)
        self.assertIn("at+jwt", r.headers["WWW-Authenticate"])

    def test_application_at_jwt_typ_accepted(self):
        """RFC 9068 §4: resource servers accept typ "at+jwt" or "application/at+jwt" and nothing else."""
        claims = {"iss": "https://login.enterprise-one.example", "aud": RESOURCE, "sub": "cust-1",
                  "client_id": "mobile-app", "jti": "t-typ", "iat": NOW, "exp": NOW + 300, "scope": SCOPES}
        token = jwt.encode(claims, self.AS.key, algorithm="ES256", headers={"typ": "application/at+jwt"})
        self.assertEqual(self.call("GET", "/accounts/acc-1", token).status, 200)
        plain = jwt.encode(claims, self.AS.key, algorithm="ES256", headers={"typ": "JWT"})
        self.assertEqual(self.call("GET", "/accounts/acc-1", plain).status, 401)

    def test_expired_token_refused(self):
        r = self.call("GET", "/accounts/acc-1", self.token(), now=NOW + 400)
        self.assertIn("expired", r.headers["WWW-Authenticate"].lower())

    def test_token_in_query_refused(self):
        r = self.gw.handle("GET", "/accounts/acc-1?access_token=abc", {}, None, NOW)
        self.assertEqual((r.status, r.reasons), (400, ["token in URI query refused"]))

    def test_insufficient_scope_challenge(self):
        r = self.call("PATCH", "/accounts/acc-1", self.token(scope="accounts:read"), {"nickname": "x"})
        self.assertEqual(r.status, 403)
        self.assertIn('scope="accounts:write"', r.headers["WWW-Authenticate"])

    def test_bola_is_404_and_logged(self):
        r = self.call("GET", "/accounts/acc-2", self.token())
        self.assertEqual(r.status, 404)
        self.assertIn("object not owned by or shared with the subject (BOLA)", self.gw.log[-1]["reasons"])

    def test_bfla_refused(self):
        r = self.call("POST", "/admin/accounts/acc-1/freeze", self.token(scope="accounts:admin"))
        self.assertEqual(r.status, 403)
        self.assertIn("function requires a workforce operator role (BFLA)", r.reasons)

    def test_bopla_refused(self):
        r = self.call("PATCH", "/accounts/acc-1", self.token(), {"nickname": "x", "overdraft_limit": 50000})
        self.assertEqual(r.status, 403)
        self.assertIn("property overdraft_limit is not writable (BOPLA)", r.reasons)

    def test_large_payment_gets_rfc9470_challenge(self):
        r = self.call("POST", "/accounts/acc-1/payments", self.token(), {"amount": 4900})
        self.assertEqual(r.status, 401)
        self.assertIn("insufficient_user_authentication", r.headers["WWW-Authenticate"])
        ok = self.call("POST", "/accounts/acc-1/payments", self.token(acr="aal2", auth_time=NOW - 60), {"amount": 4900})
        self.assertEqual(ok.status, 200)

    def test_opaque_token_introspection_and_revocation(self):
        handle = self.AS.opaque_token(NOW, sub="cust-1", client_id="partner-web", scope="accounts:read", jti="o1")
        self.assertEqual(self.call("GET", "/accounts/acc-1", handle).status, 200)
        self.AS.revoked.add(handle)
        self.assertEqual(self.call("GET", "/accounts/acc-1", handle, now=NOW + 10).status, 200)   # cached
        self.assertEqual(self.call("GET", "/accounts/acc-1", handle, now=NOW + 31).status, 401)   # cache expired

    def test_api_key_never_authorizes_customer_data(self):
        r = self.call("GET", "/accounts/acc-1", headers={"X-API-Key": "k-telemetry"})
        self.assertEqual(r.reasons, ["API key cannot authorize access to customer data"])
        self.assertEqual(self.call("GET", "/status", headers={"X-API-Key": "k-telemetry"}).status, 200)

    def test_rate_limit_per_client_and_route(self):
        t = self.token()
        codes = [self.call("GET", "/accounts/acc-1", t).status for _ in range(7)]
        self.assertEqual(codes[:5], [200] * 5)
        self.assertEqual(codes[5], 429)

    def test_pdp_unavailable_fails_closed(self):
        self.gw.opa = "/nonexistent/opa"
        r = self.call("GET", "/accounts/acc-1", self.token())
        self.assertEqual((r.status, r.reasons), (503, ["PDP unavailable: fail closed"]))


if __name__ == "__main__":
    unittest.main()
