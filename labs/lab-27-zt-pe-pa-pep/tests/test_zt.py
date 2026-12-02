import subprocess
import sys
import unittest
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB / "src"))
import zt  # noqa: E402
from zt import DataSources, PolicyAdministrator, PolicyEngine, PolicyEnforcementPoint, opa_binary  # noqa: E402

NOW = 1_800_000_000.0


def world():
    sources = DataSources(
        identities={"u-2001": {"hr_status": "active", "groups": ["ops-console"], "aal": 2},
                    "u-3001": {"hr_status": "active", "groups": ["ops-console", "treasury-admin"], "aal": 3}},
        devices={"d-managed": {"managed": True, "compliant": True, "posture_as_of": NOW - 600, "cert_valid": True},
                 "d-byod": {"managed": False, "compliant": False, "posture_as_of": NOW - 600}},
        resources={"ops-console": {"sensitivity": "confidential", "required_group": "ops-console"},
                   "treasury-admin": {"sensitivity": "restricted", "required_group": "treasury-admin"}},
        bad_ips={"203.0.113.66"})
    pe = PolicyEngine(sources)
    peps = {"pep-ops": PolicyEnforcementPoint("pep-ops")}
    return sources, pe, peps, PolicyAdministrator(pe, peps)


class RegoTests(unittest.TestCase):
    def test_trust_algorithm_unit_tests_pass_in_real_opa(self):
        r = subprocess.run([opa_binary(), "test", str(LAB / "policy")], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertRegex(r.stdout, r"PASS: (\d+)/\1\b")   # every Rego unit test passes


class ComponentTests(unittest.TestCase):
    def test_grant_then_pep_admits_bound_session(self):
        _, _, peps, pa = world()
        g = pa.request_access("u-2001", "d-managed", "ops-console", "198.51.100.7", "pep-ops", NOW)
        self.assertTrue(g["granted"])
        self.assertEqual(g["ttl"], 1800)
        ok, why = peps["pep-ops"].admit(g["credential"], "u-2001", "d-managed", "ops-console", NOW + 5)
        self.assertTrue(ok, why)

    def test_unmanaged_device_denied_with_reason(self):
        _, _, _, pa = world()
        g = pa.request_access("u-2001", "d-byod", "ops-console", "198.51.100.7", "pep-ops", NOW)
        self.assertFalse(g["granted"])
        self.assertIn("device is not managed", g["reasons"])

    def test_restricted_resource_requires_step_up(self):
        sources, _, _, pa = world()
        sources.identities["u-3001"]["aal"] = 2
        g = pa.request_access("u-3001", "d-managed", "treasury-admin", "198.51.100.7", "pep-ops", NOW)
        self.assertFalse(g["granted"])
        self.assertEqual(g["obligations"], ["step_up:aal3"])

    def test_credential_is_bound_to_device_and_resource(self):
        _, _, peps, pa = world()
        g = pa.request_access("u-2001", "d-managed", "ops-console", "198.51.100.7", "pep-ops", NOW)
        ok, why = peps["pep-ops"].admit(g["credential"], "u-2001", "d-byod", "ops-console", NOW + 5)
        self.assertFalse(ok)
        self.assertIn("bound to another", why)

    def test_session_expires_and_must_return_to_pa(self):
        _, _, peps, pa = world()
        g = pa.request_access("u-2001", "d-managed", "ops-console", "198.51.100.7", "pep-ops", NOW)
        ok, why = peps["pep-ops"].admit(g["credential"], "u-2001", "d-managed", "ops-console", NOW + 1801)
        self.assertFalse(ok)
        self.assertIn("expired", why)

    def test_signal_reevaluation_revokes_live_session(self):
        sources, _, peps, pa = world()
        g = pa.request_access("u-2001", "d-managed", "ops-console", "198.51.100.7", "pep-ops", NOW)
        sources.devices["d-managed"]["compliant"] = False          # device-compliance-change arrives (Chapter 40A)
        torn = pa.reevaluate("u-2001", NOW + 60)
        self.assertEqual(torn[0][1], ["device is not compliant"])
        ok, why = peps["pep-ops"].admit(g["credential"], "u-2001", "d-managed", "ops-console", NOW + 61)
        self.assertFalse(ok)
        self.assertEqual(why, "session revoked by the policy administrator")

    def test_threat_intel_and_contextual_history(self):
        sources, _, _, pa = world()
        g = pa.request_access("u-2001", "d-managed", "ops-console", "203.0.113.66", "pep-ops", NOW)
        self.assertIn("source address is on a threat-intelligence block list", g["reasons"])
        for i in range(5):
            pa.request_access("u-2001", "d-byod", "ops-console", "198.51.100.7", "pep-ops", NOW + i)
        g = pa.request_access("u-2001", "d-managed", "ops-console", "198.51.100.7", "pep-ops", NOW + 10)
        self.assertIn("too many recent denials for this subject", g["reasons"])

    def test_forged_credential_rejected(self):
        _, _, peps, pa = world()
        g = pa.request_access("u-2001", "d-managed", "ops-console", "198.51.100.7", "pep-ops", NOW)
        h, p, s = g["credential"].split(".")
        forged = ".".join([h, p, s[:-4] + ("AAAA" if s[-4:] != "AAAA" else "BBBB")])
        ok, why = peps["pep-ops"].admit(forged, "u-2001", "d-managed", "ops-console", NOW + 5)
        self.assertFalse(ok)
        self.assertIn("invalid session credential", why)

    def test_engine_failure_fails_closed_and_is_logged(self):
        sources, pe, _, pa = world()
        saved = zt.POLICY
        try:
            zt.POLICY = LAB / "policy" / "missing.rego"
            g = pa.request_access("u-2001", "d-managed", "ops-console", "198.51.100.7", "pep-ops", NOW)
        finally:
            zt.POLICY = saved
        self.assertFalse(g["granted"])
        self.assertTrue(g["reasons"][0].startswith("policy engine error"))
        self.assertFalse(sources.activity[-1]["allow"])


if __name__ == "__main__":
    unittest.main()
