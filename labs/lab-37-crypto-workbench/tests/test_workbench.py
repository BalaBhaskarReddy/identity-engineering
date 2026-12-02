"""Tests for Lab 37 (Python). Run from the lab directory: python3 -m unittest discover -s tests -v"""
import hashlib
import os
import random
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "python"))

from cryptography.hazmat.primitives import hashes                           # noqa: E402
from cryptography.hazmat.primitives.asymmetric import ec                    # noqa: E402
from cryptography.hazmat.primitives.asymmetric.utils import encode_dss_signature  # noqa: E402

import teaching_ecdsa, teaching_mt, teaching_sha256, workbench               # noqa: E402,E401


class TeachingModules(unittest.TestCase):
    def test_sha256_extension_matches_hashlib(self):
        for n in (0, 1, 55, 56, 63, 64, 100):
            prefix = os.urandom(n)
            ext = os.urandom(n % 17 + 1)
            forged = teaching_sha256.extend(hashlib.sha256(prefix).digest(), n, ext)
            self.assertEqual(forged, hashlib.sha256(prefix + teaching_sha256.padding(n) + ext).digest())

    def test_teaching_ecdsa_signatures_verify_with_real_library(self):
        d = int.from_bytes(os.urandom(31), "big") + 1
        pub = ec.derive_private_key(d, ec.SECP256R1()).public_key()
        sig = teaching_ecdsa.sign_with_k(d, b"m", int.from_bytes(os.urandom(31), "big") + 1)
        pub.verify(encode_dss_signature(*sig), b"m", ec.ECDSA(hashes.SHA256()))   # raises if wrong

    def test_recover_key_refuses_distinct_nonces(self):
        d = 12345
        s1 = teaching_ecdsa.sign_with_k(d, b"a", 777)
        s2 = teaching_ecdsa.sign_with_k(d, b"b", 778)
        with self.assertRaises(ValueError):
            teaching_ecdsa.recover_key(b"a", s1, b"b", s2)

    def test_mt_clone_requires_624_outputs(self):
        with self.assertRaises(ValueError):
            teaching_mt.clone_from_outputs([1, 2, 3])
        r = random.Random(42)
        clone = teaching_mt.clone_from_outputs([r.getrandbits(32) for _ in range(624)])
        self.assertEqual([clone.random() for _ in range(5)], [r.random() for _ in range(5)])


class Experiments(unittest.TestCase):
    def test_every_experiment_behaves_as_described(self):
        for fn in workbench.EXPERIMENTS:
            with self.subTest(fn.__name__):
                self.assertTrue(fn()["ok"], fn.__name__)

    def test_security_facts(self):
        self.assertFalse(workbench.e02_length_extension()["facts"]["hmac_accepts_forgery"])
        self.assertFalse(workbench.e10_signature_edge_cases()["facts"]["zero_signature_accepted"])
        f = workbench.e13_algorithm_pinning()["facts"]
        self.assertTrue(f["naive_accepts_alg_none"])          # the attack works against the naive pattern
        self.assertTrue(f["naive_accepts_hs256_confusion"])
        self.assertFalse(f["pinned_accepts_either"])          # and fails against the pinned one
        self.assertTrue(f["pinned_verifies_es256_jws"])
        self.assertIn("admin", workbench.e14_unauthenticated_encryption()["facts"]["tampered_plaintext"])
        f15 = workbench.e15_unauthenticated_key_exchange()["facts"]
        self.assertTrue(f15["mallory_has_alice_key"] and f15["mallory_has_bob_key"])

    def test_every_experiment_declares_what_it_shows(self):
        for fn in workbench.EXPERIMENTS:
            self.assertIn(fn()["kind"], ("demonstrates failure", "shows correct practice"), fn.__name__)

    def test_pinned_es256_rejects_der_encoded_signature(self):
        from cryptography.hazmat.primitives.asymmetric import ec as _ec
        k = _ec.generate_private_key(_ec.SECP256R1())
        der = k.sign(b"x", _ec.ECDSA(hashes.SHA256()))
        keys = {"k": workbench.PinnedKey("k", "ES256", k.public_key())}
        self.assertFalse(workbench.verify_pinned(keys, {"kid": "k", "alg": "ES256"}, b"x", der))

    def test_sizes_match_fips_203_204(self):
        s = {x["alg"]: (x["public_key"], x["output"]) for x in workbench.measure_sizes()}
        self.assertEqual(s["ML-DSA-44"], (1312, 2420))
        self.assertEqual(s["ML-DSA-65"], (1952, 3309))
        self.assertEqual(s["ML-DSA-87"], (2592, 4627))
        self.assertEqual(s["ML-KEM-768"], (1184, 1088))
        self.assertEqual(s["ML-KEM-1024"], (1568, 1568))
        self.assertEqual(s["Ed25519"], (32, 64))


if __name__ == "__main__":
    unittest.main()
