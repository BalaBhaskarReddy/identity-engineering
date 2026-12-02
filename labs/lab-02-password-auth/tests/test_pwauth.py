"""Lab 02 tests. Run from the lab directory: python3 -m unittest discover -s tests -v"""
import os
import sys
import time
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import pwauth  # noqa: E402

BREACHED = ["correcthorsebatterystaple", "Summer2026!Summer2026!", "letmeinletmeinletmein"]
BLOCK = {"enterpriseone2026enterprise", "passwordpassword"}


class Policy(unittest.TestCase):
    def setUp(self):
        self.src = pwauth.RangeSource(BREACHED)
        self.bc = pwauth.BreachChecker(self.src)

    def check(self, pw, mfa=False, user="asha"):
        pwauth.check_new_password(pw, used_with_mfa=mfa, username=user, blocklist=BLOCK, breached=self.bc)

    def test_lengths(self):
        with self.assertRaisesRegex(pwauth.PolicyError, "15"):
            self.check("short-but-ok")                        # 12 characters, used alone
        self.check("short-but-ok", mfa=True)                   # acceptable as one factor of MFA
        self.check("a long passphrase with no rules")          # no composition rules required

    def test_blocklist_username_and_breach(self):
        for pw in ("PasswordPassword", "my name is asha and this is mine", "correcthorsebatterystaple"):
            with self.assertRaises(pwauth.PolicyError):
                self.check(pw)

    def test_empty_username_does_not_reject_everything(self):
        # Regression (review of Listing 6.1): "" in folded is always true.
        pwauth.check_new_password("correct horse battery staple", used_with_mfa=False, username="", blocklist=set())

    def test_checks_use_the_normalised_password(self):
        # Fullwidth letters NFKC-normalise to ASCII, so the blocklist must see the normalised form.
        with self.assertRaises(pwauth.PolicyError):
            pwauth.check_new_password("\uff50\uff41\uff53\uff53\uff57\uff4f\uff52\uff44123456",
                                  used_with_mfa=False, username="ana", blocklist={"password123456"})

    def test_k_anonymity_sends_only_prefix(self):
        self.bc.is_breached("an unusual passphrase nobody uses")
        self.assertTrue(all(len(q) == 5 for q in self.src.queries))

    def test_unicode_normalization(self):
        rec = pwauth.hash_password("café au lait every morning")          # precomposed e-acute
        v = pwauth.PasswordVerifier({"u": rec})
        self.assertTrue(v.sign_in("u", "café au lait every morning", "s", now=0)[0])  # combining accent


class Verification(unittest.TestCase):
    def test_argon2id_record_format_and_parameters(self):
        rec = pwauth.hash_password("a long passphrase with no rules")
        self.assertTrue(rec.startswith("$argon2id$v=19$m=19456,t=2,p=1$"))
        self.assertNotEqual(rec, pwauth.hash_password("a long passphrase with no rules"))   # unique salt

    def test_pepper_required_to_verify(self):
        rec = pwauth.hash_password("a long passphrase with no rules", pepper=b"p" * 32)
        self.assertTrue(pwauth.PasswordVerifier({"u": rec}, pepper=b"p" * 32).sign_in("u", "a long passphrase with no rules", "s", 0)[0])
        self.assertFalse(pwauth.PasswordVerifier({"u": rec}).sign_in("u", "a long passphrase with no rules", "s", 0)[0])

    def test_legacy_records_upgraded_on_sign_in(self):
        users = {"a": pwauth.legacy_pbkdf2("old but long password"), "b": pwauth.legacy_scrypt("old but long password")}
        v = pwauth.PasswordVerifier(users)
        for u in ("a", "b"):
            self.assertTrue(v.sign_in(u, "old but long password", "s", 0)[0])
            self.assertTrue(users[u].startswith("$argon2id$"))
        self.assertEqual(sum(1 for e in v.events if e[0] == "rehash"), 2)

    def test_uniform_failure_and_comparable_timing(self):
        v = pwauth.PasswordVerifier({"asha": pwauth.hash_password("a long passphrase with no rules")})
        t0 = time.perf_counter(); r1 = v.sign_in("asha", "wrong guess", "s1", 0); t1 = time.perf_counter()
        r2 = v.sign_in("nobody", "wrong guess", "s2", 0); t2 = time.perf_counter()
        self.assertEqual(r1, r2)
        self.assertLess(abs((t1 - t0) - (t2 - t1)), 0.05)   # both run one Argon2id verification

    def test_throttling_not_lockout(self):
        v = pwauth.PasswordVerifier({"asha": pwauth.hash_password("a long passphrase with no rules")})
        for i in range(5):
            v.sign_in("asha", "wrong", "attacker", now=0)
        self.assertEqual(v.sign_in("asha", "a long passphrase with no rules", "home", now=0.5)[1], "Too many attempts. Try again later.")
        self.assertTrue(v.sign_in("asha", "a long passphrase with no rules", "home", now=2)[0])   # delay expired: no lockout

    def test_per_source_budget_slows_spraying(self):
        users = {f"user{i}": pwauth.hash_password("a long passphrase with no rules") for i in range(25)}
        v = pwauth.PasswordVerifier(users)
        results = [v.sign_in(f"user{i}", "Summer2026!Summer2026!", "sprayer", now=1) for i in range(25)]
        self.assertEqual(sum(1 for r in results if r[1].startswith("Too many")), 5)


if __name__ == "__main__":
    unittest.main()
