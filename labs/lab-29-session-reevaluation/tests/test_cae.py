import sys
import unittest
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB / "src"))
from cae import CAEP, ResourceServer  # noqa: E402
from posture import Uem  # noqa: E402

NOW = 1_800_000_000.0


def server():
    rec = {"managed": True, "compliant": True, "disk_encrypted": True, "edr_healthy": True, "os_patch_age_days": 3,
           "attested": True, "posture_as_of": NOW - 600}
    rs = ResourceServer(Uem({"LT-4411": dict(rec), "LT-5000": dict(rec)}), risk={})
    rs.open_session("s1", "u-2001", "LT-4411", 2, "198.51.100.7", NOW)
    return rs


class CaeTests(unittest.TestCase):
    def test_session_admitted_and_used(self):
        rs = server()
        self.assertEqual(rs.request("s1", "198.51.100.7", NOW + 10), (200, {"effect": "allow"}))

    def test_session_revoked_event_ends_session_at_next_request(self):
        rs = server()
        self.assertEqual(rs.receive(CAEP + "session-revoked", "u-2001", {"event_timestamp": NOW + 20}, NOW + 21), [("s1", 401)])
        code, h = rs.request("s1", "198.51.100.7", NOW + 22)
        self.assertEqual(code, 401)
        self.assertIn('error="invalid_token"', h["WWW-Authenticate"])

    def test_device_non_compliance_denies_with_reason(self):
        rs = server()
        rs.receive(CAEP + "device-compliance-change", "u-2001",
                   {"previous_status": "compliant", "current_status": "not-compliant", "event_timestamp": NOW + 30}, NOW + 31)
        self.assertEqual(rs.sessions["s1"]["state"], "ended")
        self.assertEqual(rs.log[-1]["reasons"], ["device is not compliant"])

    def test_medium_risk_produces_rfc9470_challenge_then_step_up_restores(self):
        rs = server()
        out = rs.receive(CAEP + "risk-level-change", "u-2001", {"principal": "USER", "current_level": "MEDIUM",
                                                                  "event_timestamp": NOW + 40}, NOW + 41)
        self.assertEqual(out, [("s1", 401)])
        code, h = rs.request("s1", "198.51.100.7", NOW + 42)       # session waits for step-up
        self.assertEqual(code, 401)
        rs.risk["u-2001"] = "low"                                    # risk cleared after the stronger sign-in
        self.assertEqual(rs.complete_step_up("s1", 3, NOW + 60)[0], 200)

    def test_step_up_challenge_header(self):
        rs = server()
        rs.tier = "privileged"
        code, h = rs.request("s1", "203.0.113.9", NOW + 50)          # new IP triggers re-evaluation
        self.assertEqual(code, 401)
        self.assertEqual(h["WWW-Authenticate"], 'Bearer error="insufficient_user_authentication", acr_values="aal3"')

    def test_credential_change_invalidates_older_sessions_only(self):
        rs = server()
        rs.receive(CAEP + "credential-change", "u-2001", {"credential_type": "fido2-platform", "change_type": "revoke",
                                                            "event_timestamp": NOW + 70}, NOW + 71)
        self.assertEqual(rs.request("s1", "198.51.100.7", NOW + 72)[0], 401)
        rs.open_session("s2", "u-2001", "LT-5000", 2, "198.51.100.7", NOW + 80)
        self.assertEqual(rs.request("s2", "198.51.100.7", NOW + 81)[0], 200)

    def test_delayed_older_event_cannot_undo_newer(self):
        rs = server()
        rs.receive(CAEP + "device-compliance-change", "u-2001",
                   {"previous_status": "compliant", "current_status": "not-compliant", "event_timestamp": NOW + 100}, NOW + 101)
        out = rs.receive(CAEP + "device-compliance-change", "u-2001",
                         {"previous_status": "not-compliant", "current_status": "compliant", "event_timestamp": NOW + 90}, NOW + 102)
        self.assertEqual(out, [])
        self.assertFalse(rs.uem.records["LT-4411"]["compliant"])
        self.assertEqual(rs.log[-1]["what"], "ignored stale https://schemas.openid.net/secevent/caep/event-type/device-compliance-change")

    def test_high_risk_denies(self):
        rs = server()
        rs.receive(CAEP + "risk-level-change", "u-2001", {"principal": "USER", "current_level": "HIGH"}, NOW + 110)
        self.assertEqual(rs.request("s1", "198.51.100.7", NOW + 111)[0], 401)
        self.assertEqual(rs.log[-1]["reasons"], ["user risk is high"])


if __name__ == "__main__":
    unittest.main()
