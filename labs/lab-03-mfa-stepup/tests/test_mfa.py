"""Lab 03 tests. Run from the lab directory: python3 -m unittest discover -s tests -v"""
import hashlib
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import mfa  # noqa: E402

K20 = b"12345678901234567890"


class RfcVectors(unittest.TestCase):
    def test_rfc4226_appendix_d(self):
        expected = ["755224", "287082", "359152", "969429", "338314", "254676", "287922", "162583", "399871", "520489"]
        self.assertEqual([mfa.hotp(K20, c) for c in range(10)], expected)

    def test_rfc6238_appendix_b(self):
        sha1 = {59: "94287082", 1111111109: "07081804", 1111111111: "14050471", 1234567890: "89005924",
                2000000000: "69279037", 20000000000: "65353130"}
        for t, code in sha1.items():
            self.assertEqual(mfa.totp(K20, t, digits=8), code)
        self.assertEqual(mfa.totp(b"12345678901234567890123456789012", 59, digits=8, digest=hashlib.sha256), "46119246")
        self.assertEqual(mfa.totp(b"1234567890" * 6 + b"1234", 59, digits=8, digest=hashlib.sha512), "90693936")


class Totp(unittest.TestCase):
    def test_skew_window_and_no_replay(self):
        v = mfa.TotpVerifier(K20)
        code = mfa.totp(K20, 1000)
        self.assertTrue(v.verify(code, 1000 + 25)[0])          # next step, within the window
        self.assertFalse(v.verify(code, 1000 + 26)[0])         # same code again: refused
        self.assertFalse(mfa.TotpVerifier(K20).verify(code, 1000 + 95)[0])   # three steps later: refused

    def test_attempt_limit(self):
        v = mfa.TotpVerifier(K20)
        for _ in range(5):
            v.verify("000000", 1000)
        self.assertEqual(v.verify(mfa.totp(K20, 1000), 1000), (False, "too many failures; use another method or recover"))


class Push(unittest.TestCase):
    def test_number_matching(self):
        p = mfa.PushService()
        tx = p.start("asha", 0)
        shown = p.shown_on_sign_in_page(tx)
        self.assertFalse(p.respond(tx, "00" if shown != "00" else "01", 5))   # blind approval fails
        tx2 = mfa.PushService().start("asha", 0)
        self.assertIsNotNone(tx2)

    def test_correct_number_approves(self):
        p = mfa.PushService()
        tx = p.start("asha", 0)
        self.assertTrue(p.respond(tx, p.shown_on_sign_in_page(tx), 5))

    def test_fatigue_caps(self):
        p = mfa.PushService()
        self.assertIsNotNone(p.start("asha", 0))
        self.assertIsNone(p.start("asha", 10))                  # one outstanding prompt at a time
        p2 = mfa.PushService(max_outstanding=5)
        sent = [p2.start("asha", t * 200) for t in range(5)]
        self.assertEqual(sum(1 for s in sent if s), 3)          # at most three prompts per hour


class StepUp(unittest.TestCase):
    def test_challenge_for_weak_or_old_authentication(self):
        req = mfa.Requirement("urn:e1:acr:aal3", max_age=300)
        status, h = mfa.check_step_up({"acr": "urn:e1:acr:aal2", "auth_time": 1000}, req, 1100)
        self.assertEqual(status, 401)
        self.assertIn('error="insufficient_user_authentication"', h["WWW-Authenticate"])
        self.assertIn('acr_values="urn:e1:acr:aal3"', h["WWW-Authenticate"])
        self.assertIn('max_age="300"', h["WWW-Authenticate"])
        self.assertEqual(mfa.check_step_up({"acr": "urn:e1:acr:aal3", "auth_time": 1000}, req, 1400)[0], 401)
        self.assertEqual(mfa.check_step_up({"acr": "urn:e1:acr:aal3", "auth_time": 1000}, req, 1200)[0], 200)


if __name__ == "__main__":
    unittest.main()
