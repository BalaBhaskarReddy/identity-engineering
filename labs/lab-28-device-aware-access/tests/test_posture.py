import subprocess
import sys
import unittest
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB / "src"))
import posture  # noqa: E402
from posture import Uem, decide, opa_binary  # noqa: E402

NOW = 1_800_000_000.0
LOW2 = {"aal": 2, "risk": "low"}


def uem():
    healthy = {"managed": True, "compliant": True, "disk_encrypted": True, "edr_healthy": True, "os_patch_age_days": 4,
               "attested": True, "posture_as_of": NOW - 900}
    return Uem({"LT-4411": healthy, "LT-0007": {**healthy, "edr_healthy": False},
                "LT-0042": {**healthy, "os_patch_age_days": 45}, "LT-0099": {**healthy, "posture_as_of": NOW - 6 * 3600}})


class PolicyTests(unittest.TestCase):
    def test_rego_suite_passes_in_real_opa(self):
        r = subprocess.run([opa_binary(), "test", str(LAB / "policy")], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("PASS: 8/8", r.stdout)


class DecisionTests(unittest.TestCase):
    def test_healthy_attested_device(self):
        self.assertEqual(decide(uem(), "LT-4411", LOW2, "sensitive", NOW)["effect"], "allow")

    def test_edr_unhealthy_denied_for_sensitive_limited_for_standard(self):
        d = decide(uem(), "LT-0007", LOW2, "sensitive", NOW)
        self.assertEqual((d["effect"], d["reasons"]), ("deny", ["endpoint protection is not healthy"]))
        self.assertEqual(decide(uem(), "LT-0007", LOW2, "standard", NOW)["effect"], "limited")

    def test_patch_age_threshold_depends_on_tier(self):
        self.assertEqual(decide(uem(), "LT-0042", LOW2, "standard", NOW)["effect"], "allow")
        self.assertIn("operating system patches are too old", decide(uem(), "LT-0042", LOW2, "sensitive", NOW)["reasons"])

    def test_stale_posture_and_unknown_device(self):
        self.assertIn("device posture is stale", decide(uem(), "LT-0099", LOW2, "sensitive", NOW)["reasons"])
        d = decide(uem(), "LT-UNKNOWN", LOW2, "sensitive", NOW)
        self.assertEqual(d["effect"], "deny")
        self.assertIn("device is not managed", d["reasons"])

    def test_client_claims_about_posture_are_ignored(self):
        d = decide(uem(), "LT-0007", LOW2, "sensitive", NOW, client_claims={"edr_healthy": True, "compliant": True})
        self.assertEqual(d["effect"], "deny")

    def test_privileged_step_up_carries_acr_values(self):
        d = decide(uem(), "LT-4411", LOW2, "privileged", NOW)
        self.assertEqual((d["effect"], d["acr_values"]), ("step_up", "aal3"))
        self.assertEqual(decide(uem(), "LT-4411", {"aal": 3, "risk": "low"}, "privileged", NOW)["effect"], "allow")

    def test_engine_failure_is_deny(self):
        saved = posture.POLICY
        try:
            posture.POLICY = LAB / "policy" / "missing.rego"
            self.assertEqual(decide(uem(), "LT-4411", LOW2, "sensitive", NOW)["effect"], "deny")
        finally:
            posture.POLICY = saved


if __name__ == "__main__":
    unittest.main()
