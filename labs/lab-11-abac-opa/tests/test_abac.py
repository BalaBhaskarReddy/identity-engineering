import subprocess
import sys
import unittest
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB / "src"))
import abac_pep  # noqa: E402
from abac_pep import Pip, decide, opa_binary  # noqa: E402

NOW = 1_800_000_000.0
HOUR, DAY = 3600, 86400


def pip(**overrides) -> Pip:
    hr = {"u-2001": {"as_of": NOW - HOUR, "employment_status": "active", "clearance": "confidential", "department": "fraud"},
          "u-1001": {"as_of": NOW - HOUR, "employment_status": "active", "clearance": "internal", "department": "payments"},
          "u-3001": {"as_of": NOW - 3 * DAY, "employment_status": "active", "clearance": "restricted", "department": "fraud"}}
    devices = {"d-managed": {"as_of": NOW - 600, "managed": True, "compliant": True},
               "d-byod": {"as_of": NOW - 600, "managed": False, "compliant": False}}
    catalogue = {"ds-cards": {"as_of": NOW - DAY, "classification": "confidential", "allowed_purposes": []}}
    payments = {"pay-889": {"as_of": NOW - 60, "amount_eur": 25000, "initiator": "u-1002"}}
    args = dict(hr=hr, devices=devices, catalogue=catalogue, payments=payments,
                max_age_s={"hr": DAY, "devices": HOUR, "catalogue": 7 * DAY, "payments": 300})
    args.update(overrides)
    return Pip(**args)


class OpaPolicyTests(unittest.TestCase):
    def test_rego_unit_tests_pass_with_real_opa(self):
        r = subprocess.run([opa_binary(), "test", str(LAB / "policy")], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("PASS: 13/13", r.stdout)

    def test_policy_passes_strict_check_and_format(self):
        self.assertEqual(subprocess.run([opa_binary(), "check", "--strict", str(LAB / "policy")]).returncode, 0)
        fmt = subprocess.run([opa_binary(), "fmt", "-l", str(LAB / "policy")], capture_output=True, text=True)
        self.assertEqual(fmt.stdout.strip(), "", "policy files must be opa fmt clean")


class PepThroughOpa(unittest.TestCase):
    def test_confidential_read_from_managed_device(self):
        d = decide(pip(), "u-2001", {"roles": ["analyst"]}, "read", "dataset", "ds-cards", {"device_id": "d-managed"}, NOW)
        self.assertTrue(d["allow"], d)

    def test_same_read_from_byod_denied_with_reason(self):
        d = decide(pip(), "u-2001", {"roles": ["analyst"]}, "read", "dataset", "ds-cards", {"device_id": "d-byod"}, NOW)
        self.assertFalse(d["allow"])
        self.assertIn("unmanaged or non-compliant device", d["reasons"])

    def test_stale_hr_attributes_deny(self):
        d = decide(pip(), "u-3001", {"roles": ["analyst"]}, "read", "dataset", "ds-cards", {"device_id": "d-managed"}, NOW)
        self.assertFalse(d["allow"])
        self.assertIn("hr attributes are stale", d["reasons"][0])

    def test_unknown_subject_or_device_deny(self):
        d = decide(pip(), "u-9999", {}, "read", "dataset", "ds-cards", {"device_id": "d-managed"}, NOW)
        self.assertEqual(d["reasons"], ["attributes: no hr record"])
        d = decide(pip(), "u-2001", {}, "read", "dataset", "ds-cards", {"device_id": "d-unknown"}, NOW)
        self.assertFalse(d["allow"])

    def test_payment_amount_comes_from_record_not_request(self):
        claims = {"roles": ["payments-approver"], "acr": "aal2"}
        forged = {"device_id": "d-managed", "amount_eur": 20}  # the caller claims a small amount; the PEP ignores it
        d = decide(pip(), "u-1001", claims, "approve", "payment", "pay-889", forged, NOW)
        self.assertFalse(d["allow"])
        self.assertEqual(d["obligations"], ["step_up:aal3"])

    def test_payment_approved_after_step_up(self):
        claims = {"roles": ["payments-approver"], "acr": "aal3"}
        self.assertTrue(decide(pip(), "u-1001", claims, "approve", "payment", "pay-889", {"device_id": "d-managed"}, NOW)["allow"])

    def test_engine_failure_fails_closed(self):
        saved = abac_pep.POLICY
        abac_pep.POLICY = LAB / "policy" / "missing.rego"
        try:
            d = decide(pip(), "u-2001", {}, "read", "dataset", "ds-cards", {"device_id": "d-managed"}, NOW)
        finally:
            abac_pep.POLICY = saved
        self.assertFalse(d["allow"])
        self.assertTrue(d["reasons"][0].startswith("engine error"))


if __name__ == "__main__":
    unittest.main()
