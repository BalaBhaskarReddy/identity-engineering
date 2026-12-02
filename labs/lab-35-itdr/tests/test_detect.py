"""Lab 35 tests (Chapter 53): each detection fires on the synthetic Halyard day, stays silent on the benign day,
correlation builds one case, and response emits CAEP/RISC payloads."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import detect as d  # noqa: E402


class Detections(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.attack = d.tel.load(d.LAB44 / "fixtures" / "halyard")
        cls.benign = d.tel.load(d.LAB44 / "fixtures" / "benign")
        cls.alerts = d.run(cls.attack)

    def rules(self, alerts):
        return [a.rule for a in alerts]

    def test_kill_chain_detected_in_order(self):
        self.assertEqual(self.rules(self.alerts),
                         ["ITDR-01", "ITDR-01b", "ITDR-02", "ITDR-03", "ITDR-04", "ITDR-06", "ITDR-05", "ITDR-07", "ITDR-07"])

    def test_spray_grouped_by_target_not_source_ip(self):
        spray = next(a for a in self.alerts if a.rule == "ITDR-01")
        self.assertIn("source addresses", spray.summary)
        per_ip = d.password_spray([e for e in self.attack if e.get("src_endpoint", {}).get("ip") == "198.51.100.17"])
        self.assertEqual(per_ip, [])                                   # one address alone shows nothing

    def test_spray_hit_identified(self):
        hit = next(a for a in self.alerts if a.rule == "ITDR-01b")
        self.assertIn("user:user042@halden.example", hit.entities)

    def test_mfa_fatigue_requires_denials_then_approval(self):
        self.assertEqual(len(d.mfa_fatigue(self.attack)), 1)
        no_approval = [e for e in self.attack if e.get("activity_name") != "push_approved"]
        self.assertEqual(d.mfa_fatigue(no_approval), [])

    def test_kerberoasting_ignores_aes_and_documented_exception(self):
        roast = d.kerberoasting(self.attack)
        self.assertEqual([sorted(a.entities)[1] for a in roast], ["user:user042@halden.example"])
        self.assertEqual(len(d.kerberoasting(self.attack, exceptions=frozenset())), 2)   # red-team run appears without it

    def test_forged_assertion_has_no_partner_issuance(self):
        golden = d.saml_without_issuance(self.attack)
        self.assertEqual([a.entities & {"user:user101@halden.example"} for a in golden], [{"user:user101@halden.example"}])

    def test_benign_day_is_silent_for_high_fidelity_rules(self):
        self.assertEqual(d.run(self.benign), [])

    def test_low_fidelity_rule_creates_noise(self):
        noisy = d.run(self.benign, include_low_fidelity=True)
        self.assertTrue(noisy)
        self.assertTrue(all(a.rule == "ITDR-08" for a in noisy))       # the travelling user, not an attack

    def test_correlation_builds_one_incident(self):
        cases = d.correlate(self.alerts)
        self.assertEqual(len(cases), 1)
        self.assertEqual(len(cases[0]), 9)

    def test_without_partner_context_the_incident_splits(self):
        cases = d.correlate(self.alerts, link_partner_idp=False)
        self.assertEqual(len(cases), 3)          # the spray, user042's chain and the forged user101 session: three tickets

    def test_response_emits_caep_and_risc(self):
        sets = d.respond(d.correlate(self.alerts)[0])
        types = [t for s in sets for t in s["events"]]
        self.assertIn("https://schemas.openid.net/secevent/caep/event-type/session-revoked", types)
        self.assertIn("https://schemas.openid.net/secevent/risc/event-type/account-credential-change-required", types)
        risc_subjects = {s["sub_id"]["email"] for s in sets if any("risc" in t for t in s["events"])}
        self.assertEqual(risc_subjects, {"user042@halden.example", "user101@halden.example"})
        self.assertTrue(all("sub" not in s for s in sets))             # SSF: sub_id, never sub


if __name__ == "__main__":
    unittest.main()
