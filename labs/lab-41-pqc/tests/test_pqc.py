"""Lab 41 tests (Chapter 60A): hybrid key agreement layout and combiner (RFC 10024), downgrade policy, a real
ML-DSA X.509 chain, ML-DSA JWS (RFC 9964) with an algorithm allow-list, sizes, and the migration plan."""
import json
import sys
import time
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))
import pqc  # noqa: E402

NOW = int(time.time())
CLAIMS = {"iss": "https://login.enterprise-one.test", "sub": "cust-4711", "aud": "https://api.enterprise-one.test/accounts",
          "iat": NOW, "exp": NOW + 300, "scope": "accounts:read"}               # illustrative


class Hybrid(unittest.TestCase):
    def test_x25519mlkem768_sizes_and_agreement(self):
        c = pqc.client_hello()
        cw = c.wire()
        self.assertEqual(len(cw), 1216)                                      # 1184 + 32 (RFC 10024)
        sw, server_secret = pqc.server_respond(cw)
        self.assertEqual(len(sw), 1120)                                      # 1088 + 32
        client_secret = pqc.client_finish(c, sw)
        self.assertEqual(len(client_secret), 64)
        self.assertEqual(client_secret, server_secret)
        self.assertEqual(pqc.hkdf_extract(b"", client_secret), pqc.hkdf_extract(b"", server_secret))

    def test_mlkem_secret_comes_first(self):
        c = pqc.client_hello()
        sw, secret = pqc.server_respond(c.wire())
        self.assertEqual(secret[:32], c.mlkem_key.decapsulate(sw[:1088]))   # ML-KEM ss || X25519 ss

    def test_tampered_ciphertext_gives_different_secret(self):
        c = pqc.client_hello()
        sw, secret = pqc.server_respond(c.wire())
        bad = bytes([sw[0] ^ 1]) + sw[1:]
        self.assertNotEqual(pqc.client_finish(c, bad), secret)              # ML-KEM implicit rejection

    def test_downgrade_fails_closed_under_hybrid_policy(self):
        prefs = ["X25519MLKEM768", "X25519"]
        self.assertEqual(pqc.negotiate(prefs, ["X25519MLKEM768", "X25519"], "hybrid-preferred"), "X25519MLKEM768")
        self.assertEqual(pqc.negotiate(prefs, ["X25519"], "hybrid-preferred"), "X25519")     # visible fallback
        with self.assertRaises(ValueError):
            pqc.negotiate(prefs, ["X25519"], "hybrid-required")


class Pki(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.keys, cls.chain = pqc.build_chain("pq")
        cls.ckeys, cls.cchain = pqc.build_chain("classical")

    def test_mldsa_chain_validates_with_rfc9881_oids(self):
        self.assertEqual(pqc.verify_chain(self.chain, self.chain[2]), "valid")
        self.assertEqual([c.signature_algorithm_oid.dotted_string for c in self.chain],
                         ["2.16.840.1.101.3.4.3.18", "2.16.840.1.101.3.4.3.19", "2.16.840.1.101.3.4.3.19"])

    def test_wrong_anchor_and_substituted_intermediate_refused(self):
        self.assertEqual(pqc.verify_chain(self.chain, self.cchain[2]), "untrusted root")
        mixed = [self.chain[0], self.cchain[1], self.chain[2]]
        self.assertTrue(pqc.verify_chain(mixed, self.chain[2]).startswith("invalid"))

    def test_chain_size_grows_by_an_order_of_magnitude(self):
        pq, classical = pqc.chain_bytes(self.chain), pqc.chain_bytes(self.cchain)
        self.assertGreater(pq, 8 * classical)
        self.assertGreater(pq, 9000)                                         # bytes on every full handshake


class Jose(unittest.TestCase):
    def test_mldsa_jws_round_trip_and_size(self):
        k = pqc.MLDSA["ML-DSA-65"].generate()
        jwks = {"keys": [pqc.akp_jwk(k, "ML-DSA-65", "pq-1")]}
        tok = pqc.jws_sign(CLAIMS, k, "ML-DSA-65", "pq-1")
        self.assertEqual(pqc.jws_verify(tok, jwks, {"ML-DSA-65"})["sub"], "cust-4711")
        self.assertGreater(len(tok), 4000)                                   # 3309-byte signature, base64url
        self.assertLess(len(pqc.es256_token(CLAIMS)), 400)

    def test_algorithm_allow_list_is_configuration(self):
        k = pqc.MLDSA["ML-DSA-44"].generate()
        jwks = {"keys": [pqc.akp_jwk(k, "ML-DSA-44", "pq-2")]}
        tok = pqc.jws_sign(CLAIMS, k, "ML-DSA-44", "pq-2")
        with self.assertRaises(ValueError):
            pqc.jws_verify(tok, jwks, {"ML-DSA-65", "ML-DSA-87"})            # policy excludes level 2

    def test_header_cannot_choose_another_algorithm(self):
        k = pqc.MLDSA["ML-DSA-65"].generate()
        jwks = {"keys": [pqc.akp_jwk(k, "ML-DSA-65", "pq-1")]}
        h, p, s = pqc.jws_sign(CLAIMS, k, "ML-DSA-65", "pq-1").split(".")
        forged_h = pqc.b64u(json.dumps({"alg": "ML-DSA-44", "kid": "pq-1", "typ": "at+jwt"}).encode())
        with self.assertRaises(ValueError):
            pqc.jws_verify(f"{forged_h}.{p}.{s}", jwks, {"ML-DSA-44", "ML-DSA-65"})


class Inventory(unittest.TestCase):
    def test_plan_orders_transport_then_pki_then_tokens(self):
        inv = json.loads((HERE.parent / "data" / "inventory.json").read_text())
        plan = pqc.plan(inv)
        wave1 = {c["id"] for c in plan[1]}
        self.assertIn("TB-0 edge TLS (C-18)", wave1)
        self.assertIn("Offline root CA (C-25)", {c["id"] for c in plan[2]})
        self.assertIn("Customer AS token signing (C-03)", {c["id"] for c in plan[3]})
        self.assertEqual([c["id"] for c in plan[0]], ["Lab 41 hybrid test endpoint"])

    def test_blockers_are_reported(self):
        inv = json.loads((HERE.parent / "data" / "inventory.json").read_text())
        blocked = {c["id"]: c["blocked_by"] for w in pqc.plan(inv).values() for c in w if c["blocked_by"]}
        self.assertEqual(blocked["Offline root CA (C-25)"], ["on-prem HSM firmware"])
        self.assertIn("Partner API mTLS (AF-13)", blocked)


if __name__ == "__main__":
    unittest.main()
