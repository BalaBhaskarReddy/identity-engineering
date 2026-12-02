"""Lab 18 tests (Chapter 34): Private Key JWT with jwks_uri, key rollover, bounded refresh, algorithm confusion,
lifetime and replay. Builds on Lab 05's authorization server and client_assertion(). Refusals assert reasons."""
import base64
import json
import os
import secrets
import sys
import unittest

import jwt
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ec

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "src"))
import pkjwt  # noqa: E402
from oauth_lab import Client, OAuthError, client_assertion  # noqa: E402  (Lab 05, via pkjwt's path)

ISS = "https://m2m.enterprise-one.test"                       # C-07, illustrative
URI = "https://partner-7.example/.well-known/jwks.json"        # illustrative partner JWKS endpoint


def jwk(key, kid):
    n = key.public_key().public_numbers()
    b = lambda i: base64.urlsafe_b64encode(i.to_bytes(32, "big")).rstrip(b"=").decode()  # noqa: E731
    return {"kty": "EC", "crv": "P-256", "x": b(n.x), "y": b(n.y), "kid": kid, "alg": "ES256", "use": "sig"}


class Clock:
    t = __import__("time").time() - 10_000         # in the past: PyJWT still checks iat against real time

    def __call__(self):
        return self.t


class Lab18(unittest.TestCase):
    def setUp(self):
        self.clock = Clock()
        self.k1, self.k2 = ec.generate_private_key(ec.SECP256R1()), ec.generate_private_key(ec.SECP256R1())
        self.published = {"keys": [jwk(self.k1, "p7-2026-1")]}
        self.cache = pkjwt.JwksCache(lambda uri: json.loads(json.dumps(self.published)), clock=self.clock, ttl=3600, min_interval=60)
        self.as_ = pkjwt.JwksUriAuthorizationServer(ISS, self.cache, clock=self.clock)
        self.as_.register_jwks_uri(Client("partner-7", [], {"accounts:read"}, grant_types={"client_credentials"}), URI)

    def cc(self, assertion):
        auth = {"client_id": "partner-7", "client_assertion_type": "urn:ietf:params:oauth:client-assertion-type:jwt-bearer",
                "client_assertion": assertion}
        return self.as_.token({"grant_type": "client_credentials", "scope": "accounts:read"}, auth, self.clock())

    def refused(self, fn, reason):
        with self.assertRaises(OAuthError) as ctx:
            fn()
        self.assertEqual(ctx.exception.error, "invalid_client")
        self.assertIn(reason, ctx.exception.description)

    def test_lab05_assertion_verified_through_jwks_uri(self):
        r = self.cc(client_assertion("partner-7", self.k1, "p7-2026-1", ISS, self.clock()))
        self.assertEqual(r["token_type"], "Bearer")
        self.assertEqual(self.cache.fetches, 1)

    def test_key_rollover_with_overlap_then_retirement(self):
        self.cc(client_assertion("partner-7", self.k1, "p7-2026-1", ISS, self.clock()))
        self.published["keys"].append(jwk(self.k2, "p7-2026-2"))            # 1. publish the new key alongside the old
        self.clock.t += 61
        self.cc(client_assertion("partner-7", self.k2, "p7-2026-2", ISS, self.clock()))   # unknown kid -> refresh
        self.cc(client_assertion("partner-7", self.k1, "p7-2026-1", ISS, self.clock()))   # old key still valid (overlap)
        self.published["keys"] = [jwk(self.k2, "p7-2026-2")]               # 2. retire the old key
        self.clock.t += 3601                                                # cache TTL passes
        self.refused(lambda: self.cc(client_assertion("partner-7", self.k1, "p7-2026-1", ISS, self.clock())), "assertion invalid")

    def test_unknown_kid_refresh_is_rate_limited(self):
        self.cc(client_assertion("partner-7", self.k1, "p7-2026-1", ISS, self.clock()))
        attacker = ec.generate_private_key(ec.SECP256R1())
        for _ in range(20):
            self.clock.t += 1
            self.refused(lambda: self.cc(client_assertion("partner-7", attacker, secrets.token_hex(4), ISS, self.clock())),
                         "assertion invalid")
        self.assertLessEqual(self.cache.fetches, 2)                         # at most one refresh per 60 s

    def test_alg_none_and_hmac_key_confusion_rejected(self):
        now = int(self.clock())
        claims = {"iss": "partner-7", "sub": "partner-7", "aud": ISS, "iat": now, "exp": now + 60, "jti": secrets.token_hex(8)}
        none_token = jwt.encode(claims, None, algorithm="none", headers={"kid": "p7-2026-1", "typ": "client-authentication+jwt"})
        self.refused(lambda: self.cc(none_token), "assertion invalid")
        public_pem = self.k1.public_key().public_bytes(serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo)
        header = base64.urlsafe_b64encode(json.dumps({"alg": "HS256", "kid": "p7-2026-1", "typ": "client-authentication+jwt"}).encode()).rstrip(b"=")
        body = base64.urlsafe_b64encode(json.dumps(claims).encode()).rstrip(b"=")
        import hashlib
        import hmac
        sig = base64.urlsafe_b64encode(hmac.new(public_pem, header + b"." + body, hashlib.sha256).digest()).rstrip(b"=")
        self.refused(lambda: self.cc(b".".join([header, body, sig]).decode()), "assertion invalid")

    def test_lifetime_limit_and_expiry(self):
        now = int(self.clock())
        long_lived = jwt.encode({"iss": "partner-7", "sub": "partner-7", "aud": ISS, "iat": now, "exp": now + 3600,
                                 "jti": secrets.token_hex(8)}, self.k1, algorithm="ES256",
                                headers={"kid": "p7-2026-1", "typ": "client-authentication+jwt"})
        self.refused(lambda: self.cc(long_lived), "lifetime exceeds 300 seconds")
        old = client_assertion("partner-7", self.k1, "p7-2026-1", ISS, self.clock() - 120)
        self.refused(lambda: self.cc(old), "sub, expiry or lifetime invalid")

    def test_replay_rejected_and_cache_bounded(self):
        a = client_assertion("partner-7", self.k1, "p7-2026-1", ISS, self.clock())
        self.cc(a)
        self.refused(lambda: self.cc(a), "assertion replayed")
        self.assertEqual(len(self.as_.seen_jti), 1)
        self.clock.t += 301
        self.assertEqual(len(self.as_.seen_jti), 0)                         # expired assertions need no memory

    def test_audience_rules_from_lab05_preserved(self):
        self.refused(lambda: self.cc(client_assertion("partner-7", self.k1, "p7-2026-1", ISS + "/token", self.clock())),
                     "assertion invalid")


if __name__ == "__main__":
    unittest.main()
