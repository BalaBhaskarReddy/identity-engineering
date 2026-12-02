"""Offline tests for the Lab 01 teaching verifier (no Keycloak needed).

Run: python3 -m unittest tests/test_verifier.py -v
Each test builds a token with a throw-away key and a stub JWKS, then asserts the *reason* for rejection.
"""
import json
import sys
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from cryptography.hazmat.primitives import hashes                                   # noqa: E402
from cryptography.hazmat.primitives.asymmetric import ec, padding, rsa                # noqa: E402
from cryptography.hazmat.primitives.asymmetric.utils import decode_dss_signature     # noqa: E402
from e1lab import TokenRejected, b64u, verify_access_token                           # noqa: E402

ISS, AUD = "http://localhost:8080/realms/e1-workforce", "https://api.enterprise-one.test/reports"
RSA_KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)
EC_KEY = ec.generate_private_key(ec.SECP256R1())


def jwks(rsa_alg="RS256"):
    n = RSA_KEY.public_key().public_numbers()
    e = EC_KEY.public_key().public_numbers()
    return {"keys": [
        {"kid": "r1", "kty": "RSA", "alg": rsa_alg, "use": "sig",
         "n": b64u(n.n.to_bytes((n.n.bit_length() + 7) // 8, "big")), "e": b64u(n.e.to_bytes(3, "big"))},
        {"kid": "e1", "kty": "EC", "crv": "P-256", "alg": "ES256", "use": "sig",
         "x": b64u(e.x.to_bytes(32, "big")), "y": b64u(e.y.to_bytes(32, "big"))}]}


def make(claims=None, header=None, alg="RS256", kid="r1", tamper=False):
    now = int(time.time())
    c = {"iss": ISS, "aud": AUD, "typ": "Bearer", "iat": now, "exp": now + 300}
    c.update(claims or {})
    h = {"alg": alg, "typ": "JWT", "kid": kid}
    h.update(header or {})
    si = f"{b64u(json.dumps(h).encode())}.{b64u(json.dumps(c).encode())}".encode()
    if alg == "RS256":
        sig = RSA_KEY.sign(si, padding.PKCS1v15(), hashes.SHA256())
    elif alg == "PS256":
        sig = RSA_KEY.sign(si, padding.PSS(padding.MGF1(hashes.SHA256()), 32), hashes.SHA256())
    else:
        r, s = decode_dss_signature(EC_KEY.sign(si, ec.ECDSA(hashes.SHA256())))
        sig = r.to_bytes(32, "big") + s.to_bytes(32, "big")
    tok = si.decode() + "." + b64u(sig)
    if tamper:                                    # change the payload, keep the signature
        h64, _, s64 = tok.split(".")
        c["aud"] = "https://api.enterprise-one.test/payments"
        tok = f"{h64}.{b64u(json.dumps(c).encode())}.{s64}"
    return tok


class Verifier(unittest.TestCase):
    def reject(self, token, reason, **kw):
        with self.assertRaises(TokenRejected) as cm:
            verify_access_token(token, kw.pop("keys", jwks()), kw.pop("iss", ISS), AUD, **kw)
        self.assertIn(reason, str(cm.exception))

    def test_valid_rs256_and_es256(self):
        self.assertEqual(verify_access_token(make(), jwks(), ISS, AUD)["aud"], AUD)
        self.assertEqual(verify_access_token(make(alg="ES256", kid="e1"), jwks(), ISS, AUD,
                                             allowed_algs=frozenset({"RS256", "ES256"}))["aud"], AUD)

    def test_tampered_payload(self):
        self.reject(make(tamper=True), "signature invalid")

    def test_wrong_issuer_with_the_right_keys(self):
        self.reject(make(), "issuer", iss="http://localhost:8080/realms/e1-customers")

    def test_expired_beyond_leeway(self):
        self.reject(make({"exp": int(time.time()) - 120}), "token expired")

    def test_not_yet_valid(self):
        self.reject(make({"nbf": int(time.time()) + 600}), "not yet valid")

    def test_alg_none_and_unlisted_algorithm(self):
        unsigned = b64u(b'{"alg":"none","kid":"r1"}') + "." + make().split(".")[1] + "."
        self.reject(unsigned, "not allowed")
        self.reject(make(alg="ES256", kid="e1"), "not allowed")                 # issuer configured for RS256 only

    def test_algorithm_bound_to_key(self):
        self.reject(make(alg="PS256"), "does not match the key", allowed_algs=frozenset({"RS256", "PS256"}))

    def test_crit_header(self):
        self.reject(make(header={"crit": ["exp-ext"], "exp-ext": 1}), "critical header")

    def test_id_token_is_not_an_access_token(self):
        self.reject(make({"typ": "ID"}), "not an access token")

    def test_non_numeric_exp(self):
        self.reject(make({"exp": "tomorrow"}), "not numeric")

    def test_es256_wrong_signature_length(self):
        h64, p64, s64 = make(alg="ES256", kid="e1").split(".")
        self.reject(f"{h64}.{p64}.{b64u(b'x' * 70)}", "signature invalid", allowed_algs=frozenset({"ES256"}))

    def test_encryption_key_not_used_for_verification(self):
        keys = jwks()
        keys["keys"][0]["use"] = "enc"                 # same kid, but published for encryption only
        self.reject(make(), "signing key not found", keys=keys)

    def test_malformed(self):
        self.reject("not-a-jwt", "malformed")


if __name__ == "__main__":
    unittest.main()
