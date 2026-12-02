"""Lab 45 tests, part 1 (Chapter 56): exposure windows after a signing-key compromise, rotate-twice, and the
recovery order. Simulated clock in seconds; 1 h = 3600."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import drill as d  # noqa: E402

H = 3600
AUD = "https://portal.enterprise-one.example"


def setup():
    idp = d.Issuer("https://broker.enterprise-one.example/realms/partners")
    idp.new_key("k1")
    idp.activate("k1", 0)
    return idp


def forge_with(idp, kid):
    # The attacker holds the private key of `kid` and mints a fresh five-minute token whenever it wants one.
    return lambda t: idp.sign({"sub": "user101@halden.example", "aud": AUD, "iat": int(t), "exp": int(t) + 300}, kid=kid)


class Exposure(unittest.TestCase):
    def drill(self, rp, push=False):
        idp = rp.issuer
        rp.accepts(forge_with(idp, "k1")(0), 0)               # warm cache before the incident
        idp.emergency_rotation("k1", "k2", t=1 * H)           # detection and rotation one hour in
        if push:
            rp.on_key_revoked("k1", 1 * H)
        return d.exposure(rp, forge_with(idp, "k1"), 1 * H, 30 * H)

    def test_ttl_cache_keeps_trusting_stolen_key_until_expiry(self):
        last = self.drill(d.TtlCacheRP(setup(), AUD, ttl=24 * H))
        self.assertGreaterEqual(last, 23 * H)                 # nearly a day of forged tokens after rotation

    def test_kid_miss_refetch_does_not_shorten_removal(self):
        last = self.drill(d.KidMissRP(setup(), AUD, ttl=24 * H))
        self.assertGreaterEqual(last, 23 * H)                 # it learns new keys fast, forgets old ones slowly

    def test_short_ttl_bounds_exposure(self):
        last = self.drill(d.KidMissRP(setup(), AUD, ttl=1 * H))
        self.assertTrue(last is None or last < 2 * H)        # bounded by one TTL after rotation

    def test_push_closes_the_window(self):
        self.assertIsNone(self.drill(d.PushRP(setup(), AUD, ttl=24 * H), push=True))

    def test_emergency_rotation_breaks_ttl_only_rps_for_legitimate_users(self):
        idp = setup()
        kid_rp, ttl_rp = d.KidMissRP(idp, AUD, ttl=24 * H), d.TtlCacheRP(idp, AUD, ttl=24 * H)
        for rp in (kid_rp, ttl_rp):
            rp.accepts(forge_with(idp, "k1")(0), 0)
        idp.emergency_rotation("k1", "k2", t=H)
        legit = idp.sign({"sub": "user042@halden.example", "aud": AUD, "iat": H, "exp": H + 300})
        self.assertTrue(kid_rp.accepts(legit, H + 100))       # learns k2 on the unknown kid
        self.assertFalse(ttl_rp.accepts(legit, H + 100))      # outage for real users until its cache expires

    def test_scheduled_rotation_publishes_before_signing(self):
        idp = setup()
        rp = d.TtlCacheRP(idp, AUD, ttl=6 * H)
        rp.accepts(forge_with(idp, "k1")(0), 0)
        idp.scheduled_rotation("k2", t=H)                     # published, not yet used
        idp.activate("k2", t=8 * H)                           # after one full cache TTL
        token = idp.sign({"sub": "u", "aud": AUD, "iat": 8 * H, "exp": 8 * H + 300})
        self.assertTrue(rp.accepts(token, 8 * H + 10))
        hasty = setup()
        early = d.TtlCacheRP(hasty, AUD, ttl=6 * H)
        early.fetch(0.5 * H)                                  # cached before k2 was published
        hasty.scheduled_rotation("k2", t=H)
        hasty.activate("k2", t=2 * H)                         # activated before one TTL elapsed
        token2 = hasty.sign({"sub": "u", "aud": AUD, "iat": 2 * H, "exp": 2 * H + 300})
        self.assertFalse(early.accepts(token2, 2 * H + 10))   # this RP rejects real users until 6.5 h


class Pinned(unittest.TestCase):
    def test_retains_previous_requires_rotating_twice(self):
        idp = setup()
        rp = d.PinnedRP(idp, AUD, retains_previous=True)
        rp.pin("k1")
        idp.emergency_rotation("k1", "k2", t=H)
        rp.pin("k2")
        self.assertTrue(rp.accepts(forge_with(idp, "k1")(H), H))      # previous (stolen) certificate still honoured
        idp.emergency_rotation("k2", "k3", t=2 * H)
        rp.pin("k3")
        self.assertFalse(rp.accepts(forge_with(idp, "k1")(2 * H), 2 * H))

    def test_plain_pin_is_safe_after_one_repin_but_needs_a_human(self):
        idp = setup()
        rp = d.PinnedRP(idp, AUD)
        rp.pin("k1")
        idp.emergency_rotation("k1", "k2", t=H)
        self.assertTrue(rp.accepts(forge_with(idp, "k1")(H), H))      # until someone re-pins
        rp.pin("k2")
        self.assertFalse(rp.accepts(forge_with(idp, "k1")(H), H))


class Recovery(unittest.TestCase):
    def test_computed_order_satisfies_dependencies(self):
        self.assertEqual(d.check_plan(d.recovery_order()), [])

    def test_restoring_trust_before_double_rotation_is_rejected(self):
        bad = ["cut_partner_trust", "isolate_adfs_farm", "reset_service_accounts", "rotate_token_signing_first",
               "repin_broker", "restore_partner_trust"]
        problems = d.check_plan(bad)
        self.assertTrue(any(p.startswith("repin_broker before rotate_token_signing_second") for p in problems))
        self.assertTrue(any(p.startswith("missing reset_krbtgt_second") for p in problems))

    def test_family_revocation_counts(self):
        idp = setup()
        idp.families.update({"f1": "user042@halden.example", "f2": "user042@halden.example", "f3": "user007@halden.example"})
        self.assertEqual(idp.revoke_families("user042@halden.example"), 2)
        self.assertEqual(idp.revoke_families(), 3)


if __name__ == "__main__":
    unittest.main()
