"""Lab 05 hardening tests (Chapter 14): PAR, RFC 9207 issuer identification, DPoP, Private Key JWT (RFC 7523 as
updated by RFC 10070). Each refusal asserts its reason."""
import os
import sys
import time
import unittest

from cryptography.hazmat.primitives.asymmetric import ec

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from oauth_lab import (AuthorizationServer, Client, ClientApp, OAuthError, ResourceServer, b64u,  # noqa: E402
                       client_assertion)

ISS = "https://login.enterprise-one.test"                                     # illustrative
API = "https://api.enterprise-one.test/payments"
CB = "https://app.enterprise-one.test/callback"
NOW = time.time()


def partner_jwks(key, kid="p-1"):
    n = key.public_key().public_numbers()
    return {"keys": [{"kty": "EC", "crv": "P-256", "kid": kid, "alg": "ES256",
                      "x": b64u(n.x.to_bytes(32, "big")), "y": b64u(n.y.to_bytes(32, "big"))}]}


class Base(unittest.TestCase):
    def setUp(self):
        self.a = AuthorizationServer(ISS)
        self.a.register(Client("mobile-app", [CB], {"payments:write", "accounts:read"}, require_par=True, require_dpop=True))
        self.app = ClientApp("mobile-app", CB, self.a.metadata(), dpop=True)
        self.rs = ResourceServer(self.a, API, API)

    def refused(self, fn, error, text):
        with self.assertRaises(OAuthError) as ctx:
            fn()
        self.assertEqual(ctx.exception.error, error)
        self.assertIn(text, str(ctx.exception))

    def par_login(self):
        pushed = self.a.push(self.app.start("payments:write", resource=API), {"client_id": "mobile-app"}, NOW)
        redirect = self.a.authorize({"client_id": "mobile-app", "request_uri": pushed["request_uri"]}, "cust-4711", NOW)
        form = self.app.callback(redirect)
        proof = self.app.dpop_proof("POST", ISS + "/token", NOW)
        return self.a.token(form, {"client_id": "mobile-app"}, NOW, dpop=proof)


class Par(Base):
    def test_front_channel_parameters_refused_when_par_required(self):
        self.refused(lambda: self.a.authorize(self.app.start("payments:write"), "cust-4711", NOW), "invalid_request", "must use PAR")

    def test_request_uri_single_use_and_expiry(self):
        pushed = self.a.push(self.app.start("payments:write", resource=API), {"client_id": "mobile-app"}, NOW)
        self.a.authorize({"client_id": "mobile-app", "request_uri": pushed["request_uri"]}, "cust-4711", NOW)
        self.refused(lambda: self.a.authorize({"client_id": "mobile-app", "request_uri": pushed["request_uri"]}, "u", NOW),
                     "invalid_request", "used")
        late = self.a.push(self.app.start("payments:write"), {"client_id": "mobile-app"}, NOW)
        self.refused(lambda: self.a.authorize({"client_id": "mobile-app", "request_uri": late["request_uri"]}, "u", NOW + 120),
                     "invalid_request", "expired")


class MixUp(Base):
    def test_response_from_other_issuer_rejected(self):
        evil = AuthorizationServer("https://attacker.example")                 # honest-looking second AS
        evil.register(Client("mobile-app", [CB], {"payments:write"}))
        params = self.app.start("payments:write")                           # client sent the user to ISS
        redirect = evil.authorize(params, "cust-4711", NOW)                  # but the response comes from elsewhere
        self.refused(lambda: self.app.callback(redirect), "invalid_request", "iss does not match")

    def test_metadata_advertises_iss_parameter(self):
        self.assertTrue(self.a.metadata()["authorization_response_iss_parameter_supported"])


class DPoP(Base):
    def test_bound_token_works_with_fresh_proof(self):
        at = self.par_login()["access_token"]
        claims = self.rs.request("POST", "DPoP " + at, NOW, "payments:write", self.app.dpop_proof("POST", API, NOW, at))
        self.assertIn("jkt", claims["cnf"])

    def test_token_endpoint_requires_proof(self):
        pushed = self.a.push(self.app.start("payments:write", resource=API), {"client_id": "mobile-app"}, NOW)
        form = self.app.callback(self.a.authorize({"client_id": "mobile-app", "request_uri": pushed["request_uri"]}, "u", NOW))
        self.refused(lambda: self.a.token(form, {"client_id": "mobile-app"}, NOW), "invalid_dpop_proof", "required")

    def test_stolen_token_without_key_is_useless(self):
        at = self.par_login()["access_token"]
        self.refused(lambda: self.rs.request("POST", "Bearer " + at, NOW, "payments:write"), "invalid_token", "without proof")
        thief = ClientApp("mobile-app", CB, self.a.metadata(), dpop=True)  # attacker's own key
        self.refused(lambda: self.rs.request("POST", "DPoP " + at, NOW, "payments:write", thief.dpop_proof("POST", API, NOW, at)),
                     "invalid_token", "does not match cnf.jkt")

    def test_proof_bound_to_method_uri_time_and_token(self):
        at = self.par_login()["access_token"]
        cases = [(self.app.dpop_proof("GET", API, NOW, at), "htm or htu"),
                 (self.app.dpop_proof("POST", API + "/other", NOW, at), "htm or htu"),
                 (self.app.dpop_proof("POST", API, NOW - 600, at), "iat outside"),
                 (self.app.dpop_proof("POST", API, NOW, "another-token"), "ath does not match")]
        for proof, reason in cases:
            self.refused(lambda: self.rs.request("POST", "DPoP " + at, NOW, "payments:write", proof), "invalid_dpop_proof", reason)

    def test_proof_replay_refused(self):
        at = self.par_login()["access_token"]
        proof = self.app.dpop_proof("POST", API, NOW, at)
        self.rs.request("POST", "DPoP " + at, NOW, "payments:write", proof)
        self.refused(lambda: self.rs.request("POST", "DPoP " + at, NOW, "payments:write", proof), "invalid_dpop_proof", "replayed")

    def test_refresh_token_bound_to_dpop_key(self):
        rt = self.par_login()["refresh_token"]
        thief = ClientApp("mobile-app", CB, self.a.metadata(), dpop=True)
        self.refused(lambda: self.a.token({"grant_type": "refresh_token", "refresh_token": rt}, {"client_id": "mobile-app"}, NOW,
                                          dpop=thief.dpop_proof("POST", ISS + "/token", NOW)), "invalid_grant", "another DPoP key")


class PrivateKeyJwt(Base):
    def setUp(self):
        super().setUp()
        self.key = ec.generate_private_key(ec.SECP256R1())
        self.a.register(Client("partner-7", [], {"payments:write"}, grant_types={"client_credentials"}, jwks=partner_jwks(self.key)))

    def cc(self, assertion):
        return self.a.token({"grant_type": "client_credentials", "resource": API},
                            {"client_id": "partner-7", "client_assertion": assertion,
                             "client_assertion_type": "urn:ietf:params:oauth:client-assertion-type:jwt-bearer"}, NOW)

    def test_valid_assertion(self):
        self.assertEqual(self.cc(client_assertion("partner-7", self.key, "p-1", ISS, NOW))["token_type"], "Bearer")

    def test_token_endpoint_as_audience_refused(self):                  # RFC 10070: issuer is the sole audience
        self.refused(lambda: self.cc(client_assertion("partner-7", self.key, "p-1", ISS + "/token", NOW)),
                     "invalid_client", "assertion invalid")
        self.refused(lambda: self.cc(client_assertion("partner-7", self.key, "p-1", [ISS, "https://other.example"], NOW)),
                     "invalid_client", "exactly the issuer")

    def test_untyped_assertion_refused(self):
        self.refused(lambda: self.cc(client_assertion("partner-7", self.key, "p-1", ISS, NOW, typ="JWT")),
                     "invalid_client", "client-authentication+jwt")

    def test_replayed_assertion_and_foreign_key(self):
        assertion = client_assertion("partner-7", self.key, "p-1", ISS, NOW)
        self.cc(assertion)
        self.refused(lambda: self.cc(assertion), "invalid_client", "replayed")
        attacker = ec.generate_private_key(ec.SECP256R1())
        self.refused(lambda: self.cc(client_assertion("partner-7", attacker, "p-1", ISS, NOW)), "invalid_client", "assertion invalid")


if __name__ == "__main__":
    unittest.main()
