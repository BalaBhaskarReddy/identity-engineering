import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from rbac_lab import Permission, Rbac, RbacError, may_approve, roles_from_groups, roles_needed  # noqa: E402


def payments_model() -> Rbac:
    """Enterprise One payments operations roles (illustrative)."""
    r = Rbac()
    for role in ["employee", "payments-viewer", "payments-initiator", "payments-approver", "payments-supervisor", "auditor"]:
        r.add_role(role)
    r.grant("employee", Permission("read", "intranet"))
    r.grant("payments-viewer", Permission("read", "payment"))
    r.grant("payments-initiator", Permission("create", "payment"))
    r.grant("payments-approver", Permission("approve", "payment"))
    r.grant("auditor", Permission("read", "audit-log"))
    r.add_inheritance("payments-viewer", "employee")
    r.add_inheritance("payments-initiator", "payments-viewer")
    r.add_inheritance("payments-approver", "payments-viewer")
    r.add_inheritance("payments-supervisor", "payments-approver")
    r.add_ssd("approver-not-auditor", {"payments-approver", "auditor"})
    r.add_dsd("initiate-xor-approve", {"payments-initiator", "payments-approver"})
    return r


class CoreAndHierarchy(unittest.TestCase):
    def test_default_deny_for_unassigned_permission(self):
        r = payments_model(); r.assign("asha", "payments-viewer")
        s = r.create_session("asha", {"payments-viewer"})
        self.assertTrue(r.check_access(s, "read", "payment"))
        self.assertFalse(r.check_access(s, "approve", "payment"))
        self.assertFalse(r.check_access(s, "delete", "payment"), "unknown operation must be denied")

    def test_senior_role_inherits_junior_permissions(self):
        r = payments_model(); r.assign("ravi", "payments-supervisor")
        s = r.create_session("ravi", {"payments-supervisor"})
        self.assertTrue(r.check_access(s, "approve", "payment"))
        self.assertTrue(r.check_access(s, "read", "intranet"), "inherited through approver > viewer > employee")

    def test_only_active_roles_count(self):
        r = payments_model(); r.assign("asha", "payments-approver")
        s = r.create_session("asha", {"payments-viewer"})  # least privilege: activate only what the task needs
        self.assertFalse(r.check_access(s, "approve", "payment"))

    def test_cannot_activate_unassigned_role(self):
        r = payments_model(); r.assign("asha", "payments-viewer")
        with self.assertRaisesRegex(RbacError, "not authorized"):
            r.create_session("asha", {"payments-approver"})

    def test_hierarchy_cycle_refused(self):
        r = payments_model()
        with self.assertRaisesRegex(RbacError, "cycle"):
            r.add_inheritance("employee", "payments-supervisor")

    def test_deassign_removes_role_from_active_sessions(self):
        r = payments_model(); r.assign("ravi", "payments-approver")
        s = r.create_session("ravi", {"payments-approver"})
        r.deassign("ravi", "payments-approver")
        self.assertFalse(r.check_access(s, "approve", "payment"), "revocation must reach live sessions")


class SeparationOfDuty(unittest.TestCase):
    def test_static_sod_blocks_conflicting_assignment(self):
        r = payments_model(); r.assign("mei", "auditor")
        with self.assertRaisesRegex(RbacError, "static separation of duty approver-not-auditor"):
            r.assign("mei", "payments-approver")

    def test_static_sod_sees_inherited_roles(self):
        r = payments_model(); r.assign("mei", "auditor")
        with self.assertRaisesRegex(RbacError, "static separation"):
            r.assign("mei", "payments-supervisor")  # supervisor inherits approver

    def test_static_sod_rechecked_when_hierarchy_changes(self):
        r = payments_model(); r.add_role("ops-lead"); r.assign("mei", "auditor"); r.assign("mei", "ops-lead")
        with self.assertRaisesRegex(RbacError, "static separation"):
            r.add_inheritance("ops-lead", "payments-approver")
        self.assertNotIn("payments-approver", r.authorized_roles("mei"), "a refused hierarchy edit must not persist")

    def test_dynamic_sod_allows_holding_but_not_activating_both(self):
        r = payments_model(); r.assign("li", "payments-initiator"); r.assign("li", "payments-approver")
        s = r.create_session("li", {"payments-initiator"})
        with self.assertRaisesRegex(RbacError, "dynamic separation of duty initiate-xor-approve"):
            r.activate(s, "payments-approver")

    def test_dsd_does_not_stop_approving_own_payment_in_a_later_session(self):
        """The limitation of RBAC: SoD on roles is not SoD on the object."""
        r = payments_model(); r.assign("li", "payments-initiator"); r.assign("li", "payments-approver")
        r.create_session("li", {"payments-initiator"})          # Monday: creates pay-889
        tuesday = r.create_session("li", {"payments-approver"})  # Tuesday: approver session is legal under DSD
        self.assertTrue(r.check_access(tuesday, "approve", "payment"), "pure RBAC permits it")
        ok, reason = may_approve(r, tuesday, {"id": "pay-889", "initiator": "li", "amount_eur": 25000})
        self.assertFalse(ok)
        self.assertIn("object-level separation of duty", reason)

    def test_other_approver_permitted(self):
        r = payments_model(); r.assign("asha", "payments-approver")
        s = r.create_session("asha", {"payments-approver"})
        self.assertEqual(may_approve(r, s, {"id": "pay-889", "initiator": "li", "amount_eur": 25000})[0], True)


class GroupsAndScale(unittest.TestCase):
    GOVERNED = {"0f1e-approvers": "payments-approver", "7a2c-viewers": "payments-viewer"}  # immutable group IDs

    def test_unknown_and_display_name_groups_grant_nothing(self):
        roles = roles_from_groups(["Payments Approvers", "9999-unknown", "7a2c-viewers"], self.GOVERNED)
        self.assertEqual(roles, {"payments-viewer"})

    def test_role_explosion_arithmetic(self):
        self.assertEqual(roles_needed(400, 12, per_branch=True), 4800)
        self.assertEqual(roles_needed(400, 12, per_branch=False), 12)


if __name__ == "__main__":
    unittest.main()
