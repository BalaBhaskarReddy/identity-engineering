"""Lab 17 tests (Chapter 34): client credentials over real HTTPS with three client authentication methods, secret
rotation with overlap, resource indicators, scope limits and certificate-bound access tokens. Refusals assert reasons."""
import base64
import datetime as dt
import json
import os
import ssl
import sys
import tempfile
import time
import unittest
import urllib.error
import urllib.parse
import urllib.request

from cryptography.hazmat.primitives.asymmetric import ec

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "src"))
import m2m_as  # noqa: E402
import ca  # noqa: E402  (Lab 20, via m2m_as's path)
from oauth_lab import Client, client_assertion  # noqa: E402
from pkjwt import JwksCache  # noqa: E402

ISS = "https://m2m.enterprise-one.test"                         # illustrative
ACCOUNTS = "https://api.enterprise-one.test/accounts"
NOW = dt.datetime.now(dt.timezone.utc)
SECRET_V1 = "illustrative-secret-v1-not-a-real-credential"
SECRET_V2 = "illustrative-secret-v2-not-a-real-credential"


class Lab17(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        t = cls.tmp = tempfile.mkdtemp(prefix="lab17-")
        p = ca.pki(NOW, t)
        cls.issuing = p["issuing"]
        with open(f"{t}/bundle.pem", "wb") as f:
            f.write(p["root"].pem() + p["issuing"].pem())
        cls.bundle = f"{t}/bundle.pem"

        def server_cert(name):
            k = ca.new_key()
            c = ca.sign_csr(cls.issuing, ca.make_csr(k, name, dns=[name]), "server", NOW, 30)
            return ca.write_pem(f"{t}/{name}.pem", c), ca.write_pem(f"{t}/{name}.key", k)
        cls.pk = ec.generate_private_key(ec.SECP256R1())
        jwks = {"keys": [{"kty": "EC", "crv": "P-256", "kid": "p7-1", "alg": "ES256",
                          "x": base64.urlsafe_b64encode(cls.pk.public_key().public_numbers().x.to_bytes(32, "big")).rstrip(b"=").decode(),
                          "y": base64.urlsafe_b64encode(cls.pk.public_key().public_numbers().y.to_bytes(32, "big")).rstrip(b"=").decode()}]}
        cls.clock = {"t": time.time()}
        cls.as_ = m2m_as.M2MAuthorizationServer(ISS, JwksCache(lambda uri: jwks), clock=lambda: cls.clock["t"])
        cls.as_.register(Client("batch-reports", [], {"accounts:read"}, grant_types={"client_credentials"}))
        cls.as_.add_secret("batch-reports", SECRET_V1, not_after=cls.clock["t"] + 3600)   # old version: overlap window
        cls.as_.add_secret("batch-reports", SECRET_V2)
        cls.as_.register_jwks_uri(Client("partner-7", [], {"accounts:read"}, grant_types={"client_credentials"}),
                                  "https://partner-7.example/jwks.json")
        cls.as_.register_tls_client(Client("ledger-sync", [], {"accounts:read", "accounts:write"}, grant_types={"client_credentials"}),
                                    "spiffe://prod.enterprise-one.example/ns/payments/sa/ledger-sync")
        cls.as_.register(Client("mobile-app", ["https://app.example/cb"], {"accounts:read"}, grant_types={"client_credentials"}))
        for cid in ("batch-reports", "partner-7", "ledger-sync", "mobile-app"):
            cls.as_.resources[cid] = {ACCOUNTS}
        c, k = server_cert("m2m.enterprise-one.test")
        cls.tok = m2m_as.https_server(m2m_as.token_endpoint(cls.as_), c, k, cls.bundle)
        c, k = server_cert("api.enterprise-one.test")
        cls.api = m2m_as.https_server(m2m_as.resource_endpoint(cls.as_, ACCOUNTS, "accounts:read", require_binding=False), c, k, cls.bundle)
        cls.strict = m2m_as.https_server(m2m_as.resource_endpoint(cls.as_, ACCOUNTS, "accounts:read", require_binding=True), c, k, cls.bundle)
        cls.ledger_cert = cls.client_cert("spiffe://prod.enterprise-one.example/ns/payments/sa/ledger-sync")
        cls.other_cert = cls.client_cert("spiffe://prod.enterprise-one.example/ns/analytics/sa/reporting")

    @classmethod
    def tearDownClass(cls):
        for s in (cls.tok, cls.api, cls.strict):
            s.shutdown()

    @classmethod
    def client_cert(cls, uri):
        k = ca.new_key()
        c = ca.sign_csr(cls.issuing, ca.make_csr(k, "client", uris=[uri]), "client", NOW, 1)
        name = uri.rsplit("/", 1)[-1]
        return ca.write_pem(f"{cls.tmp}/{name}.pem", c), ca.write_pem(f"{cls.tmp}/{name}.key", k)

    def ctx(self, cert=None):
        c = ssl.create_default_context(cafile=self.bundle)
        c.check_hostname = False                 # loopback lab; server names are checked in Lab 19
        if cert:
            c.load_cert_chain(*cert)
        return c

    def token(self, form, basic=None, cert=None):
        req = urllib.request.Request(f"https://127.0.0.1:{self.tok.server_address[1]}/token",
                                     data=urllib.parse.urlencode(form).encode(), method="POST")
        req.add_header("Content-Type", "application/x-www-form-urlencoded")
        if basic:
            req.add_header("Authorization", "Basic " + base64.b64encode(f"{basic[0]}:{basic[1]}".encode()).decode())
        try:
            with urllib.request.urlopen(req, context=self.ctx(cert)) as r:
                return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read())

    def call_api(self, token, cert=None, strict=False):
        srv = self.strict if strict else self.api
        req = urllib.request.Request(f"https://127.0.0.1:{srv.server_address[1]}/accounts")
        req.add_header("Authorization", f"Bearer {token}")
        try:
            with urllib.request.urlopen(req, context=self.ctx(cert)) as r:
                return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read())

    CC = {"grant_type": "client_credentials", "resource": ACCOUNTS, "scope": "accounts:read"}

    def test_client_secret_basic_and_no_refresh_token(self):
        st, body = self.token(self.CC, basic=("batch-reports", SECRET_V2))
        self.assertEqual(st, 200, body)
        self.assertNotIn("refresh_token", body)                          # RFC 6749 §4.4.3
        self.assertEqual(self.call_api(body["access_token"])[1]["client_id"], "batch-reports")

    def test_secret_rotation_overlap_and_expiry_of_old_version(self):
        self.assertEqual(self.token(self.CC, basic=("batch-reports", SECRET_V1))[0], 200)   # during overlap
        self.clock["t"] += 3601
        try:
            st, body = self.token(self.CC, basic=("batch-reports", SECRET_V1))
            self.assertEqual((st, body["error_description"]), (401, "client secret version has expired"))
            self.assertEqual(self.token(self.CC, basic=("batch-reports", SECRET_V2))[0], 200)
        finally:
            self.clock["t"] -= 3601

    def test_wrong_secret_is_invalid_client_401(self):
        st, body = self.token(self.CC, basic=("batch-reports", "guess"))
        self.assertEqual((st, body["error"]), (401, "invalid_client"))

    def test_private_key_jwt(self):
        a = client_assertion("partner-7", self.pk, "p7-1", ISS, self.clock["t"])
        st, body = self.token(dict(self.CC, client_id="partner-7", client_assertion=a,
                                   client_assertion_type="urn:ietf:params:oauth:client-assertion-type:jwt-bearer"))
        self.assertEqual(st, 200, body)

    def test_tls_client_auth_issues_certificate_bound_token(self):
        st, body = self.token(dict(self.CC, client_id="ledger-sync"), cert=self.ledger_cert)
        self.assertEqual(st, 200, body)
        import jwt
        self.assertIn("x5t#S256", jwt.decode(body["access_token"], options={"verify_signature": False})["cnf"])
        self.assertEqual(self.call_api(body["access_token"], cert=self.ledger_cert)[0], 200)
        st2, err = self.call_api(body["access_token"], cert=self.other_cert)   # stolen token, attacker's own certificate
        self.assertEqual((st2, err["error_description"]), (401, "certificate does not match cnf x5t#S256"))
        st3, err = self.call_api(body["access_token"])                          # stolen token, no certificate
        self.assertEqual(st3, 401)

    def test_tls_client_auth_requires_matching_certificate(self):
        st, body = self.token(dict(self.CC, client_id="ledger-sync"), cert=self.other_cert)
        self.assertEqual((st, body["error_description"]), (401, "certificate does not match the registered SAN URI"))
        st, body = self.token(dict(self.CC, client_id="ledger-sync"))
        self.assertEqual((st, body["error_description"]), (401, "tls_client_auth requires a client certificate"))

    def test_strict_api_refuses_unbound_tokens(self):
        _, body = self.token(self.CC, basic=("batch-reports", SECRET_V2))
        st, err = self.call_api(body["access_token"], strict=True)
        self.assertEqual((st, err["error_description"]), (401, "this API requires certificate-bound tokens"))

    def test_resource_indicator_and_scope_limits(self):
        st, body = self.token(dict(self.CC, resource="https://api.enterprise-one.test/payments"), basic=("batch-reports", SECRET_V2))
        self.assertEqual((st, body["error"]), (400, "invalid_target"))
        st, body = self.token(dict(self.CC, scope="accounts:write"), basic=("batch-reports", SECRET_V2))
        self.assertEqual((st, body["error"]), (400, "invalid_scope"))

    def test_token_audience_enforced_by_resource_server(self):
        self.as_.resources["batch-reports"].add("https://api.enterprise-one.test/reports")
        _, body = self.token(dict(self.CC, resource="https://api.enterprise-one.test/reports"), basic=("batch-reports", SECRET_V2))
        st, err = self.call_api(body["access_token"])
        self.assertEqual((st, err["error"]), (401, "invalid_token"))
        self.assertIn("Audience", err["error_description"])

    def test_public_client_cannot_use_client_credentials(self):
        st, body = self.token(dict(self.CC, client_id="mobile-app"))
        self.assertEqual((st, body["error"]), (400, "unauthorized_client"))

    def test_insufficient_scope_is_403(self):
        self.as_.clients["batch-reports"].scopes.add("reports:read")
        _, body = self.token(dict(self.CC, scope="reports:read"), basic=("batch-reports", SECRET_V2))
        self.assertEqual(self.call_api(body["access_token"]), (403, {"error": "insufficient_scope"}))


if __name__ == "__main__":
    unittest.main()
