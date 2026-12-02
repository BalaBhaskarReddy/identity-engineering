"""Lab 04 tests: each asserts the reason a ceremony is accepted or refused (Chapter 8)."""
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from webauthn_rp import (BE, BS, CeremonyError, RelyingParty, SoftAuthenticator, cbor_dec, cbor_enc)  # noqa: E402

RP_ID, ORIGIN = "bank.example", "https://bank.example"          # illustrative names


def setup(synced=False, require_uv=True):
    rp = RelyingParty(RP_ID, {ORIGIN}, require_uv=require_uv)
    auth = SoftAuthenticator(synced=synced)
    cid = rp.finish_registration(auth.create(RP_ID, ORIGIN, rp.new_challenge("alice")))
    return rp, auth, cid


class Tests(unittest.TestCase):
    def test_cbor_round_trip(self):
        v = {1: 2, 3: -7, -1: 1, "fmt": "none", "x": b"\x00\x01", "l": [True, False, 500, 70000]}
        self.assertEqual(cbor_dec(cbor_enc(v))[0], v)

    def test_register_and_authenticate(self):
        rp, auth, cid = setup()
        self.assertEqual(rp.finish_authentication(auth.get(RP_ID, ORIGIN, rp.new_challenge("alice"))), "alice")
        self.assertEqual(rp.warnings, [])

    def test_phishing_origin_rejected(self):
        rp, auth, _ = setup()
        # a look-alike page whose browser-reported origin differs; even if the attacker relays the RP ID
        resp = auth.get(RP_ID, "https://bank-example.test", rp.new_challenge("alice"))
        with self.assertRaisesRegex(CeremonyError, "origin"):
            rp.finish_authentication(resp)

    def test_credential_scoped_to_rp_id(self):
        rp, auth, _ = setup()
        rp.new_challenge("alice")
        self.assertIsNone(auth.get("bank-example.test", "https://bank-example.test", b"x" * 32))

    def test_rp_id_hash_mismatch(self):
        rp, auth, _ = setup()
        other = RelyingParty("other.example", {ORIGIN})
        other.creds = rp.creds
        with self.assertRaisesRegex(CeremonyError, "RP ID hash"):
            other.finish_authentication(auth.get(RP_ID, ORIGIN, other.new_challenge("alice")))

    def test_challenge_single_use(self):
        rp, auth, _ = setup()
        resp = auth.get(RP_ID, ORIGIN, rp.new_challenge("alice"))
        rp.finish_authentication(resp)
        with self.assertRaisesRegex(CeremonyError, "reused"):
            rp.finish_authentication(resp)

    def test_wrong_ceremony_type(self):
        rp, auth, _ = setup()
        reg = auth.create(RP_ID, ORIGIN, rp.new_challenge("alice"))
        cd = json.loads(reg["clientDataJSON"]); cd["type"] = "webauthn.get"
        with self.assertRaisesRegex(CeremonyError, "ceremony type"):
            rp.finish_registration({**reg, "clientDataJSON": json.dumps(cd).encode()})

    def test_user_verification_required(self):
        rp, auth, _ = setup()
        resp = auth.get(RP_ID, ORIGIN, rp.new_challenge("alice"))
        ad = bytearray(resp["authenticatorData"]); ad[32] &= ~0x04       # clear UV
        with self.assertRaisesRegex(CeremonyError, "user verification"):
            rp.finish_authentication({**resp, "authenticatorData": bytes(ad)})

    def test_tampered_signature_base(self):
        rp, auth, _ = setup(require_uv=False)
        resp = auth.get(RP_ID, ORIGIN, rp.new_challenge("alice"))
        ad = bytearray(resp["authenticatorData"]); ad[32] &= ~0x04       # flag change breaks the signature
        with self.assertRaisesRegex(CeremonyError, "signature invalid"):
            rp.finish_authentication({**resp, "authenticatorData": bytes(ad)})

    def test_counter_regression_flagged(self):
        rp, auth, cid = setup()
        first = auth.get(RP_ID, ORIGIN, rp.new_challenge("alice"))
        clone_state = dict(auth.creds)                                    # a "cloned" authenticator
        rp.finish_authentication(first)
        auth.creds = clone_state
        rid, key, _ = auth.creds[cid]; auth.creds[cid] = (rid, key, 0)
        rp.finish_authentication(auth.get(RP_ID, ORIGIN, rp.new_challenge("alice")))
        self.assertTrue(any("cloned" in w for w in rp.warnings))

    def test_synced_passkey_flags_and_zero_counter(self):
        rp, auth, cid = setup(synced=True)
        self.assertTrue(rp.creds[cid].backup_eligible and rp.creds[cid].backed_up)
        for _ in range(2):
            rp.finish_authentication(auth.get(RP_ID, ORIGIN, rp.new_challenge("alice")))
        self.assertEqual(rp.warnings, [])                                # zero counters are not a clone signal

    def test_device_bound_flags(self):
        rp, _, cid = setup(synced=False)
        self.assertFalse(rp.creds[cid].backup_eligible or rp.creds[cid].backed_up)

    def test_other_users_credential_rejected(self):
        rp, auth, _ = setup()
        with self.assertRaisesRegex(CeremonyError, "unknown credential"):
            rp.finish_authentication(auth.get(RP_ID, ORIGIN, rp.new_challenge("mallory")))

    def test_flag_constants(self):
        self.assertEqual((BE, BS), (0x08, 0x10))


if __name__ == "__main__":
    unittest.main(verbosity=2)
