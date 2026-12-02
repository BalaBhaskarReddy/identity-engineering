"""Lab 38 tests: each JWT attack succeeds against the vulnerable validator and is refused, for a stated reason,
by the hardened one (Chapter 12A)."""
import os
import sys
import time
import unittest

from joserfc.jwk import ECKey

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from jose_lab import (Issuer, JwtValidator, TokenError, VulnerableValidator, b64u, b64u_decode, decrypt,  # noqa: E402
                      encrypt_for, forge_embedded_jwk, forge_hs_with_public_key, forge_kid_path, forge_none,
                      forge_zero_signature, jwk_thumbprint)

ISS, API = "https://login.enterprise-one.test", "https://api.enterprise-one.test/payments"  # illustrative
NOW = time.time()
IDP = Issuer(ISS)
CLAIMS = {"sub": "cust-4711", "aud": API, "iat": int(NOW), "exp": int(NOW) + 300, "scope": "payments:read",
          "client_id": "mobile-app"}
EVIL = {**CLAIMS, "iss": ISS, "sub": "attacker", "scope": "payments:write"}


def hardened():
    return JwtValidator(ISS, API, IDP.jwks(), typ="at+jwt")


class Baseline(unittest.TestCase):
    def test_valid_access_token(self):
        claims = hardened().validate(IDP.sign(CLAIMS, "at+jwt"), NOW)
        self.assertEqual(claims["sub"], "cust-4711")

    def test_typ_with_media_type_prefix_accepted(self):
        hardened().validate(IDP.sign(CLAIMS, "application/at+jwt"), NOW)


class Attacks(unittest.TestCase):
    def assertRefused(self, token, reason):
        with self.assertRaises(TokenError) as ctx:
            hardened().validate(token, NOW)
        self.assertIn(reason, str(ctx.exception))

    def vulnerable(self):
        return VulnerableValidator(IDP.jwks(), key_files={})

    def test_non_numeric_time_claims_refused_cleanly(self):
        # Regression (review of Listing 12A.1): with PyJWT's time checks disabled, "exp": "9999999999" raised TypeError.
        for name, bad in (("exp", str(int(NOW) + 300)), ("iat", "0"), ("nbf", "0"), ("exp", True)):
            self.assertRefused(IDP.sign({**CLAIMS, name: bad}, "at+jwt"), "NumericDate")

    def test_alg_none(self):
        token = forge_none(EVIL, "k1")
        self.assertEqual(self.vulnerable().validate(token)["sub"], "attacker")
        self.assertRefused(token, "not the algorithm bound to this key")

    def test_algorithm_confusion_hs256_with_public_key(self):
        token = forge_hs_with_public_key(EVIL, IDP.jwks()["keys"][0])
        self.assertEqual(self.vulnerable().validate(token)["scope"], "payments:write")
        self.assertRefused(token, "not the algorithm bound to this key")

    def test_kid_path_injection(self):
        token = forge_kid_path(EVIL)
        self.assertEqual(self.vulnerable().validate(token)["sub"], "attacker")
        self.assertRefused(token, "unknown kid")

    def test_embedded_jwk_key_injection(self):
        token = forge_embedded_jwk(EVIL, "k1")
        self.assertEqual(self.vulnerable().validate(token)["sub"], "attacker")
        self.assertRefused(token, "header 'jwk' refused")

    def test_jku_header_refused(self):
        import jwt
        token = jwt.encode(EVIL, IDP.key, algorithm="ES256", headers={"kid": "k1", "typ": "at+jwt",
                                                                      "jku": "https://attacker.example/jwks"})
        self.assertRefused(token, "header 'jku' refused")

    def test_zero_ecdsa_signature(self):
        self.assertRefused(forge_zero_signature(EVIL, "k1"), "signature invalid")

    def test_tampered_payload(self):
        h, _, s = IDP.sign(CLAIMS, "at+jwt").split(".")
        evil_payload = forge_none(EVIL, "k1").split(".")[1]
        self.assertRefused(f"{h}.{evil_payload}.{s}", "signature invalid")

    def test_cross_jwt_confusion_id_token_as_access_token(self):
        id_token = IDP.sign({**CLAIMS, "aud": API, "nonce": "n-1"}, "JWT")  # same issuer, key and audience
        self.assertEqual(self.vulnerable().validate(id_token)["sub"], "cust-4711")
        self.assertRefused(id_token, "typ 'JWT' refused")

    def test_wrong_audience(self):
        self.assertRefused(IDP.sign({**CLAIMS, "aud": "https://api.enterprise-one.test/cards"}, "at+jwt"), "claims invalid")

    def test_other_issuer_same_kid(self):
        other = Issuer("https://other.example", kid="k1")
        self.assertRefused(other.sign(CLAIMS, "at+jwt"), "signature invalid")

    def test_expired_and_future(self):
        self.assertRefused(IDP.sign({**CLAIMS, "exp": int(NOW) - 120}, "at+jwt"), "expired")
        self.assertRefused(IDP.sign({**CLAIMS, "iat": int(NOW) + 600, "exp": int(NOW) + 900}, "at+jwt"), "not yet valid")

    def test_excessive_lifetime(self):
        self.assertRefused(IDP.sign({**CLAIMS, "exp": int(NOW) + 86400}, "at+jwt"), "lifetime exceeds policy")

    def test_missing_subject(self):
        claims = {k: v for k, v in CLAIMS.items() if k != "sub"}
        self.assertRefused(IDP.sign(claims, "at+jwt"), "claims invalid")


class KeysAndEncryption(unittest.TestCase):
    def test_thumbprint_matches_independent_implementation(self):
        key = ECKey.generate_key("P-256")
        self.assertEqual(jwk_thumbprint(key.as_dict(private=False)), key.thumbprint())

    def test_thumbprint_ignores_optional_members(self):
        jwk = IDP.jwks()["keys"][0]
        self.assertEqual(jwk_thumbprint(jwk), jwk_thumbprint({**jwk, "kid": "other", "use": "enc"}))

    def test_nested_sign_then_encrypt(self):
        recipient = ECKey.generate_key("P-256")
        jwe_token = encrypt_for(recipient, IDP.sign(CLAIMS, "at+jwt").encode())
        self.assertEqual(jwe_token.count("."), 4)
        self.assertEqual(hardened().validate(decrypt(recipient, jwe_token).decode(), NOW)["sub"], "cust-4711")

    def test_jwe_tamper_and_wrong_key(self):
        recipient = ECKey.generate_key("P-256")
        parts = encrypt_for(recipient, b"secret").split(".")
        ct = bytearray(b64u_decode(parts[3])); ct[0] ^= 1
        with self.assertRaises(TokenError):
            decrypt(recipient, ".".join(parts[:3] + [b64u(bytes(ct))] + parts[4:]))
        with self.assertRaises(TokenError):
            decrypt(ECKey.generate_key("P-256"), ".".join(parts))

    def test_jwe_passed_to_jws_validator_is_refused(self):
        token = encrypt_for(ECKey.generate_key("P-256"), b"x")
        with self.assertRaises(TokenError) as ctx:
            hardened().validate(token, NOW)
        self.assertIn("not a JWS", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
