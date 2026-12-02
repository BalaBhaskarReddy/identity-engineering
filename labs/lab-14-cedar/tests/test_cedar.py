import sys
import unittest
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB / "src"))
from cedar_lab import POLICIES, TABLE, decide, validate  # noqa: E402

FRAGILE_FORBID = POLICIES + '''
@id("high-risk-no-transfer")
forbid (principal, action == Action::"transfer", resource)
when { context.risk > 80 };
'''


class SchemaValidation(unittest.TestCase):
    def test_policies_validate_against_schema(self):
        v = validate()
        self.assertTrue(v.validation_passed, v.errors)

    def test_typo_in_attribute_is_caught_before_deployment(self):
        v = validate(POLICIES.replace("resource.transfer_limit", "resource.transferLimit"))
        self.assertFalse(v.validation_passed)

    def test_unguarded_optional_context_attribute_is_rejected(self):
        """context.risk is optional in the schema: the validator demands `context has risk` first."""
        self.assertFalse(validate(FRAGILE_FORBID).validation_passed)


class DecisionTable(unittest.TestCase):
    def test_same_decisions_as_the_rego_policy_of_lab_13(self):
        for case in TABLE["cases"]:
            with self.subTest(case["why"]):
                self.assertEqual(decide(case["p"], case["a"], case["r"], case["ctx"])["allow"], case["allow"])

    def test_forbid_overrides_permit_and_is_reported(self):
        d = decide("c-1", "transfer", "a-200", {"amount": 10, "acr": "aal2"})
        self.assertFalse(d["allow"])
        self.assertEqual(d["policies"], ["frozen-no-transfer"])

    def test_permit_reports_determining_policy(self):
        self.assertEqual(decide("e-7", "read", "a-100", {"purpose": "customer-service"})["policies"], ["adviser-read"])

    def test_no_applicable_permit_is_deny_with_no_reasons(self):
        d = decide("c-9", "read", "a-100", {})
        self.assertEqual((d["allow"], d["policies"]), (False, []))


class SkipOnError(unittest.TestCase):
    def test_erroring_forbid_is_skipped_so_it_does_not_deny(self):
        """Without validation, the high-risk forbid errors on a missing attribute and is ignored: the transfer is allowed."""
        d = decide("c-1", "transfer", "a-100", {"amount": 10, "acr": "aal2"}, policies=FRAGILE_FORBID, schema=None)
        self.assertTrue(d["allow"])
        self.assertTrue(d["errors"], "the evaluation error is reported in diagnostics")

    def test_guarded_forbid_denies_when_risk_is_present(self):
        guarded = FRAGILE_FORBID.replace("context.risk > 80", "context has risk && context.risk > 80")
        self.assertTrue(validate(guarded).validation_passed)
        self.assertFalse(decide("c-1", "transfer", "a-100", {"amount": 10, "acr": "aal2", "risk": 95}, policies=guarded)["allow"])


if __name__ == "__main__":
    unittest.main()
