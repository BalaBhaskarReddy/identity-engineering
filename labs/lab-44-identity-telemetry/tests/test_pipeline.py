"""Lab 44 tests (Chapter 55): normalisation, transport, integrity, privacy, retention and evidence."""
import json
import os
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))
import pipeline as p  # noqa: E402

FIX = HERE.parent / "fixtures"


class Pipeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.events = p.load(FIX / "halyard")

    def test_every_source_normalises_to_known_ocsf_classes(self):
        classes = {e["class_uid"] for e in self.events}
        self.assertLessEqual(classes, {p.AUTHENTICATION, p.ACCOUNT_CHANGE, p.API_ACTIVITY})
        self.assertEqual({e["x_enterprise_one"]["source"] for e in self.events},
                         {"adfs", "mfa", "dc", "broker", "mcp", "cloudtrail"})

    def test_kerberos_service_ticket_keeps_encryption_type(self):
        tgs = [e for e in self.events if e["activity_id"] == p.SERVICE_TICKET]
        self.assertTrue(tgs)
        self.assertTrue(all(e["auth_protocol_id"] == p.KERBEROS for e in tgs))
        self.assertIn("0x17", {e["unmapped"]["ticket_encryption_type"] for e in tgs})

    def test_unknown_record_shape_is_refused_not_dropped(self):
        with self.assertRaises(ValueError):
            p.normalise("broker", {"type": "SOMETHING_NEW", "time": 0, "clientId": "x", "ipAddress": "192.0.2.1"})

    def test_unsynthetic_fixture_is_refused(self):
        tmp = HERE / "_tmp_fixture"
        tmp.mkdir(exist_ok=True)
        try:
            (tmp / "mfa.jsonl").write_text(json.dumps({"ts": 1, "user": "a", "event": "push_sent", "ip": "192.0.2.1"}) + "\n")
            with self.assertRaises(ValueError):
                p.load(tmp)
        finally:
            for f in tmp.iterdir():
                f.unlink()
            tmp.rmdir()

    def test_opentelemetry_transport_carries_every_event(self):
        shipped = p.ship(self.events[:50])
        self.assertEqual(len(shipped), 50)
        first = shipped[0].log_record
        self.assertEqual(json.loads(first.body)["class_uid"], first.attributes["ocsf.class_uid"])
        self.assertEqual(shipped[0].resource.attributes["service.name"], "c-38-identity-pipeline")

    def test_hash_chain_detects_modification(self):
        s = p.EvidenceStore()
        for e in self.events[:100]:
            s.append(e)
        s.seal()
        self.assertEqual(s.verify(), (True, "ok"))
        s.records[40][1]["status_id"] = p.SUCCESS if s.records[40][1]["status_id"] == p.FAILURE else p.FAILURE
        ok, why = s.verify()
        self.assertFalse(ok)
        self.assertIn("record 40", why)

    def test_seal_detects_truncation(self):
        s = p.EvidenceStore()
        for e in self.events[:30]:
            s.append(e)
        s.seal()
        del s.records[-5:]                       # an insider deletes the last five records
        self.assertFalse(s.verify()[0])

    def test_forged_seal_is_reported_not_raised(self):
        # Regression (review of Listing 55.1): pub.verify raised InvalidSignature instead of returning (False, reason).
        s = p.EvidenceStore()
        for e in self.events[:10]:
            s.append(e)
        s.seal()
        s.seals[-1]["sig"] = "00" * 64
        ok, why = s.verify()
        self.assertFalse(ok)
        self.assertIn("invalid signature", why)

    def test_pseudonymisation_hides_user_and_truncates_ip(self):
        key = p.new_pseudonym_key()
        e = next(x for x in self.events if x.get("src_endpoint", {}).get("ip", "").startswith("203.0.113."))
        q = p.pseudonymise(e, key)
        self.assertNotIn("name", q["user"])
        self.assertTrue(q["src_endpoint"]["ip"].endswith(".0"))
        self.assertEqual(q["user"]["uid"], p.pseudonymise(e, key)["user"]["uid"])   # stable within one key period
        self.assertNotEqual(q["user"]["uid"], p.pseudonymise(e, p.new_pseudonym_key())["user"]["uid"])

    def test_retention_follows_pci_10_5_1(self):
        self.assertEqual(p.retention_tier("cde_auth", 80), "hot")
        self.assertEqual(p.retention_tier("cde_auth", 200), "archive")
        self.assertEqual(p.retention_tier("cde_auth", 366), "delete")
        self.assertEqual(p.retention_tier("debug_raw", 8), "delete")

    def test_clock_drift_flagged(self):
        self.assertEqual(p.clock_findings(self.events, {"adfs": 150, "dc": 4200, "broker": -90}), ["dc"])

    def test_evidence_pack_maps_controls_and_proves_integrity(self):
        s = p.EvidenceStore()
        for e in self.events:
            s.append(e)
        s.seal()
        pack = p.evidence_pack(s, "2026-11-07")
        self.assertTrue(pack["integrity"]["verified"])
        for cid in ("PCI-10.2.1.4", "PCI-10.2.1.5", "PCI-10.2.1.2", "SOC2-CC7.2"):
            self.assertEqual(pack["controls"][cid]["status"], "evidence present", cid)
        self.assertEqual(pack["field_completeness"]["incomplete"], 0)

    def test_evidence_pack_reports_missing_evidence(self):
        s = p.EvidenceStore()
        for e in self.events:
            if e["class_uid"] != p.ACCOUNT_CHANGE:          # the MFA adapter stopped sending enrolment events
                s.append(e)
        s.seal()
        self.assertEqual(p.evidence_pack(s, "x")["controls"]["PCI-10.2.1.5"]["status"], "NO EVIDENCE")


if __name__ == "__main__":
    unittest.main()
