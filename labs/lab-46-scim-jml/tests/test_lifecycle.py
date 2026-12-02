"""Lab 46 tests for Chapter 41: lifecycle states, mover deltas, requests and SoD, leave, rehire, purge, certification,
reconciliation. Each assertion names the reason or the resulting state."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from lifecycle import DAY, Lifecycle, LifecycleError  # noqa: E402
from scim_lab import USER, ScimServiceProvider  # noqa: E402

W = "illustrative-write-token"
T0 = 1_800_000_000.0
BIRTHRIGHT = {"*": ["all-staff"], "treasury": ["dept-treasury-ops"], "treasury/analyst": ["treasury-dashboard"],
              "payments": ["dept-payments"], "payments/ops": ["payments-console"]}
OWNERS = {"payment-approver": "u-owner-pay", "payment-initiator": "u-owner-pay", "fx-pricing": "u-owner-fx"}
SOD = [("payment-initiator", "payment-approver")]


def world():
    ended = []
    sp = ScimServiceProvider("https://scim.example/v2", {W: {"scim:write"}}, on_deprovision=ended.append)
    return sp, Lifecycle(sp, W, BIRTHRIGHT, OWNERS, SOD), ended


def hr(status="active", dept="treasury", job="analyst", start=T0, manager="E-900"):
    return [{"emp": "E-104233", "email": "e104233@enterprise-one.example", "status": status, "dept": dept, "job": job,
             "start": start, "manager": manager}]


def groups_of(sp, scim_id):
    return sorted(g["displayName"] for g in sp.store["Groups"].values() if any(m["value"] == scim_id for m in g["members"]))


class LifecycleTests(unittest.TestCase):
    def test_pre_hire_account_is_inactive_until_start(self):
        sp, lc, _ = world()
        lc.run(hr(start=T0 + 7 * DAY), T0)
        i = lc.ids["E-104233"]
        self.assertEqual((i.state, sp.store["Users"][i.scim_id]["active"]), ("pre-hire", False))
        lc.run(hr(start=T0 + 7 * DAY), T0 + 7 * DAY)
        self.assertEqual(i.state, "active")
        self.assertEqual(groups_of(sp, i.scim_id), ["all-staff", "dept-treasury-ops", "treasury-dashboard"])

    def test_mover_delta_removes_old_birthright_and_starts_grace_for_requests(self):
        sp, lc, _ = world()
        lc.run(hr(), T0)
        lc.request("E-104233", "fx-pricing", "u-owner-fx", T0)
        events = lc.run(hr(dept="payments", job="ops", manager="E-901"), T0 + 30 * DAY)
        i = lc.ids["E-104233"]
        self.assertIn(("mover", "E-104233"), events)
        self.assertEqual(groups_of(sp, i.scim_id), ["all-staff", "dept-payments", "fx-pricing", "payments-console"])
        self.assertEqual(i.grants["fx-pricing"].expires, T0 + 44 * DAY)
        self.assertEqual(lc.expire(T0 + 45 * DAY), [("E-104233", "fx-pricing")])
        self.assertNotIn("fx-pricing", groups_of(sp, i.scim_id))

    def test_request_rules_self_approval_wrong_approver_and_sod(self):
        _, lc, _ = world()
        lc.run(hr(), T0)
        with self.assertRaisesRegex(LifecycleError, "cannot approve their own"):
            lc.request("E-104233", "fx-pricing", "E-104233", T0)
        with self.assertRaisesRegex(LifecycleError, "neither the manager nor the entitlement owner"):
            lc.request("E-104233", "fx-pricing", "u-random", T0)
        lc.request("E-104233", "payment-initiator", "E-900", T0)
        with self.assertRaisesRegex(LifecycleError, "separation of duties"):
            lc.request("E-104233", "payment-approver", "u-owner-pay", T0)

    def test_leave_suspends_without_removing_access(self):
        sp, lc, ended = world()
        lc.run(hr(), T0)
        lc.request("E-104233", "fx-pricing", "E-900", T0)
        lc.run(hr(status="leave"), T0 + DAY)
        i = lc.ids["E-104233"]
        self.assertEqual((i.state, sp.store["Users"][i.scim_id]["active"]), ("suspended", False))
        self.assertIn(i.scim_id, ended)                          # sessions and tokens ended by the provider hook
        self.assertIn("fx-pricing", groups_of(sp, i.scim_id))
        lc.run(hr(), T0 + 60 * DAY)
        self.assertEqual(i.state, "active")

    def test_leaver_removes_everything_then_purges_after_retention(self):
        sp, lc, ended = world()
        lc.run(hr(), T0)
        lc.request("E-104233", "fx-pricing", "E-900", T0)
        lc.run(hr(status="terminated"), T0 + DAY)
        i = lc.ids["E-104233"]
        self.assertEqual(groups_of(sp, i.scim_id), [])
        self.assertIn(i.scim_id, ended)
        self.assertEqual(lc.expire(T0 + 50 * DAY), [])
        self.assertEqual(lc.expire(T0 + 91 * DAY), [("E-104233", "purged")])
        self.assertNotIn(i.scim_id, sp.store["Users"])

    def test_rehire_reactivates_same_account_with_birthright_only(self):
        sp, lc, _ = world()
        lc.run(hr(), T0)
        lc.request("E-104233", "fx-pricing", "E-900", T0)
        scim_id = lc.ids["E-104233"].scim_id
        lc.run(hr(status="terminated"), T0 + DAY)
        events = lc.run(hr(start=T0 + 30 * DAY), T0 + 30 * DAY)
        self.assertIn(("rehire", "E-104233"), events)
        self.assertEqual(lc.ids["E-104233"].scim_id, scim_id)
        self.assertEqual(groups_of(sp, scim_id), ["all-staff", "dept-treasury-ops", "treasury-dashboard"])

    def test_certification_keeps_revokes_and_fails_closed(self):
        sp, lc, _ = world()
        lc.run(hr(), T0)
        lc.request("E-104233", "fx-pricing", "E-900", T0)
        lc.request("E-104233", "payment-initiator", "E-900", T0)
        r = lc.certify({("E-104233", "fx-pricing"): "keep"}, "E-900", T0 + 60 * DAY)
        self.assertEqual(r, {"kept": [("E-104233", "fx-pricing")], "revoked": [("E-104233", "payment-initiator")]})
        with self.assertRaisesRegex(LifecycleError, "cannot certify their own"):
            lc.certify({}, "E-104233", T0 + 61 * DAY)

    def test_reconciliation_finds_orphans_and_drift(self):
        sp, lc, _ = world()
        lc.run(hr(), T0)
        _, local = sp.handle("POST", "/Users", W, {"schemas": [USER], "userName": "dashboard-local-admin"})
        g = lc._group("treasury-dashboard-admin")
        sp.handle("PATCH", f"/Groups/{g['id']}", W, {"schemas": ["urn:ietf:params:scim:api:messages:2.0:PatchOp"],
                  "Operations": [{"op": "add", "path": "members", "value": [{"value": lc.ids['E-104233'].scim_id}]}]})
        r = lc.reconcile(hr())
        self.assertEqual(r["orphans"], ["dashboard-local-admin"])
        self.assertEqual(r["drift"], [("treasury-dashboard-admin", lc.ids["E-104233"].scim_id)])

    def test_runs_are_idempotent(self):
        sp, lc, _ = world()
        lc.run(hr(), T0)
        before = {k: dict(v) for k, v in sp.store["Users"].items()}
        self.assertEqual(lc.run(hr(), T0 + 1), [])
        self.assertEqual(len(sp.store["Users"]), len(before))


if __name__ == "__main__":
    unittest.main()
