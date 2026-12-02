"""Lab 45 tests, part two (Chapter 60): migration parity and waves, multi-region failover, capacity.
Numbers are illustrative (ENTERPRISE_ONE §1.3)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import operations as o  # noqa: E402


class Migration(unittest.TestCase):
    def test_parity_finds_group_and_name_format_changes(self):
        adfs = {"sub": "S-1-5-21-illustrative", "upn": "user101@halden.example", "groups": ["Finance-Admins", "Staff"],
                "iat": 1, "exp": 2}
        entra = {"sub": "pairwise-illustrative", "upn": "user101@halden.example", "groups": ["Staff"], "iat": 3, "exp": 4}
        diffs = o.parity("partner-portal", adfs, entra)
        self.assertEqual(len(diffs), 2)
        self.assertIn("groups ['Finance-Admins'] lost", diffs[0])
        self.assertIn("sub", diffs[1])

    def test_identical_identity_has_no_differences(self):
        c = {"sub": "x", "groups": ["a", "b"], "iat": 1}
        self.assertEqual(o.parity("app", c, {**c, "groups": ["b", "a"], "iat": 9}), [])

    def test_waves_cover_population_and_privileged_last(self):
        waves = o.plan_waves(400, {"low": ["intranet"], "medium": ["partner-portal"], "high": ["settlement-console"]})
        self.assertEqual(sum(w.users for w in waves), 400)
        self.assertEqual([w.name for w in waves], ["pilot", "early", "general", "privileged"])
        self.assertEqual(waves[-1].max_error_rate, 0.0)

    def test_wave_gates(self):
        w = o.Wave("early", 40, ["intranet"])
        self.assertEqual(o.wave_decision(w, 1000, 5, 0), "proceed")
        self.assertEqual(o.wave_decision(w, 1000, 30, 0), "rollback")
        self.assertTrue(o.wave_decision(w, 1000, 0, 2).startswith("hold"))


class Resilience(unittest.TestCase):
    def deployment(self, keys_b, mode):
        a = o.Region("A", signing_keys={"a-2026"}, sessions={f"s{i}" for i in range(100)})
        b = o.Region("B", signing_keys=keys_b)
        o.replicate(a, b, mode, inflight={"s98", "s99"})
        return o.IdPDeployment({"A": a, "B": b}, jwks={"a-2026", "b-2026"}, session_replication=mode)

    def test_region_with_its_own_published_key_keeps_issuing(self):
        r = self.deployment({"b-2026"}, "async").failover("A", "B")
        self.assertTrue(r["can_issue_tokens"])
        self.assertEqual(r["sessions_lost"], 2)                          # in-flight writes (RPO > 0)

    def test_region_without_usable_key_cannot_issue(self):
        r = self.deployment(set(), "async").failover("A", "B")
        self.assertFalse(r["can_issue_tokens"])

    def test_no_session_replication_means_everyone_signs_in_again(self):
        r = self.deployment({"b-2026"}, "none").failover("A", "B")
        self.assertEqual(r["sessions_lost"], 100)

    def test_storm_dwarfs_normal_peak(self):
        normal = o.peak_rps(daily=400_000, peak_share_of_day_in_hour=0.15)     # customers, illustrative
        storm = o.storm_rps(users=400_000, window_s=1800)
        self.assertGreater(storm, 10 * normal)
        self.assertGreaterEqual(o.instances_needed(storm, per_instance_rps=50), 2 * o.instances_needed(normal, 50))


if __name__ == "__main__":
    unittest.main()
