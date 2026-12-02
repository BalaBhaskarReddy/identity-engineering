import json
import sys
import unittest
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB / "src"))
from pam import HOUR, Broker, Eligibility, PamError, Recorder, Target, Vault  # noqa: E402

T0 = 1_800_000_000.0


def world():
    db = Target("ledger-db-01")
    vault = Vault()
    vault.onboard(db, "postgres")
    scope = frozenset({("ledger-db-01", "postgres")})
    broker = Broker([
        Eligibility("u-dba-1", "db-admin", 4, frozenset({"u-lead-1", "u-lead-2"}), scope, frozenset({"echo", "true"})),
        Eligibility("u-lead-1", "db-admin", 4, frozenset({"u-lead-2"}), scope, frozenset({"echo"})),
        Eligibility("u-sec-1", "break-glass", 1, frozenset(), scope, frozenset({"echo"}))])
    return db, vault, broker


def elevate(broker, now=T0, hours=2):
    rid = broker.request("u-dba-1", "db-admin", "vacuum ledger tables", "CHG-4471", hours, 3, now)
    return broker.approve(rid, "u-lead-1", now)


class BrokerTests(unittest.TestCase):
    def test_no_standing_privilege_until_approved(self):
        _, _, broker = world()
        self.assertEqual(broker.standing(T0), [])
        g = elevate(broker)
        self.assertEqual(broker.standing(T0 + 60), ["u-dba-1"])
        self.assertEqual(broker.standing(T0 + 2 * HOUR), [])          # expired automatically
        self.assertFalse(g.active(T0 + 2 * HOUR))

    def test_request_rules(self):
        _, _, broker = world()
        with self.assertRaisesRegex(PamError, "AAL3"):
            broker.request("u-dba-1", "db-admin", "x", "CHG-1", 1, 2, T0)
        with self.assertRaisesRegex(PamError, "exceeds the role maximum"):
            broker.request("u-dba-1", "db-admin", "x", "CHG-1", 8, 3, T0)
        with self.assertRaisesRegex(PamError, "justification and change ticket"):
            broker.request("u-dba-1", "db-admin", "x", "", 1, 3, T0)
        with self.assertRaisesRegex(PamError, "not eligible"):
            broker.request("u-dev-9", "db-admin", "x", "CHG-1", 1, 3, T0)

    def test_approval_rules(self):
        _, _, broker = world()
        rid = broker.request("u-lead-1", "db-admin", "index rebuild", "CHG-2", 1, 3, T0)
        with self.assertRaisesRegex(PamError, "cannot approve their own"):
            broker.approve(rid, "u-lead-1", T0)
        rid2 = broker.request("u-dba-1", "db-admin", "x", "CHG-3", 1, 3, T0)
        with self.assertRaisesRegex(PamError, "not authorised"):
            broker.approve(rid2, "u-dba-1-friend", T0)
        self.assertEqual(broker.approve(rid, "u-lead-2", T0).approver, "u-lead-2")


class VaultTests(unittest.TestCase):
    def test_checkout_requires_active_grant_and_rotates_on_checkin(self):
        db, vault, broker = world()
        g = elevate(broker)
        pw = vault.checkout(g, "ledger-db-01", "postgres", T0 + 60)
        self.assertTrue(db.login("postgres", pw))
        with self.assertRaisesRegex(PamError, "already checked out"):
            vault.checkout(g, "ledger-db-01", "postgres", T0 + 61)
        vault.checkin(g, "ledger-db-01", "postgres", T0 + 600)
        self.assertFalse(db.login("postgres", pw))                     # the copy the admin saw is now useless
        with self.assertRaisesRegex(PamError, "no active grant"):
            vault.checkout(g, "ledger-db-01", "postgres", T0 + 3 * HOUR)

    def test_revoked_grant_cannot_check_out(self):
        _, vault, broker = world()
        g = elevate(broker)
        broker.revoke(g.id)
        with self.assertRaisesRegex(PamError, "no active grant"):
            vault.checkout(g, "ledger-db-01", "postgres", T0 + 60)


class RecorderTests(unittest.TestCase):
    def test_session_recorded_in_real_pty_and_verifiable(self):
        _, _, broker = world()
        g = elevate(broker)
        rec = Recorder()
        r = rec.run(g, ["echo", "VACUUM ANALYZE ledger_entries"], T0 + 60)
        lines = r["cast"].splitlines()
        self.assertEqual(json.loads(lines[0])["version"], 2)
        self.assertIn("VACUUM ANALYZE ledger_entries", "".join(json.loads(l)[2] for l in lines[1:]))
        self.assertTrue(rec.verify(r))

    def test_tampering_with_recording_is_detected(self):
        _, _, broker = world()
        g = elevate(broker)
        rec = Recorder()
        r = rec.run(g, ["echo", "DROP TABLE audit_log"], T0 + 60)
        r["cast"] = r["cast"].replace("DROP TABLE audit_log", "SELECT 1")
        self.assertFalse(rec.verify(r))

    def test_command_outside_allow_list_refused(self):
        _, _, broker = world()
        g = elevate(broker)
        with self.assertRaisesRegex(PamError, "not allowed for role db-admin"):
            Recorder().run(g, ["bash", "-c", "id"], T0 + 60)


class BreakGlassTests(unittest.TestCase):
    def test_break_glass_alerts_requires_review_and_expires(self):
        db, vault, broker = world()
        g = broker.break_glass("u-sec-1", "PAM approvers unreachable during outage", T0)
        self.assertEqual(broker.alerts[0][0], "critical")
        self.assertEqual(broker.reviews_due[0], (g.id, T0 + 24 * HOUR))
        pw = vault.checkout(g, "ledger-db-01", "postgres", T0 + 10)
        vault.checkin(g, "ledger-db-01", "postgres", T0 + 20)
        self.assertFalse(db.login("postgres", pw))
        self.assertFalse(g.active(T0 + HOUR))
        with self.assertRaisesRegex(PamError, "not a break-glass custodian"):
            broker.break_glass("u-dba-1", "x", T0)


if __name__ == "__main__":
    unittest.main()
