import shutil
import ssl
import sys
import time
import unittest
import warnings
from pathlib import Path

import jwt
from cryptography.hazmat.primitives.asymmetric import ec

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB / "src"))
import pki  # noqa: E402
from ssf import CAEP, POLL, PUSH, VERIFICATION, Receiver, Transmitter, serve  # noqa: E402

GEN = LAB / ".generated"
ALICE = {"format": "email", "email": "u-2001@enterprise-one.example"}
BOB = {"format": "email", "email": "u-2002@enterprise-one.example"}
REVOKED = CAEP + "session-revoked"


class SsfTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        warnings.simplefilter("ignore", ResourceWarning)
        shutil.rmtree(GEN, ignore_errors=True)
        ca = pki.make_ca("E1 services CA")
        cls.ca_crt, _ = pki.write(GEN, "ca", None, ca[1])
        cls.crt, cls.key = pki.write(GEN, "localhost", *pki.issue(ca, "localhost", False, ["localhost"]))
        cls.ctx = ssl.create_default_context(cafile=str(cls.ca_crt))

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(GEN, ignore_errors=True)

    def setUp(self):
        self.tx = Transmitter({"rx-token-ops": "https://ops.enterprise-one.example",
                               "rx-token-other": "https://other.example"}, min_verification_interval=60)
        self.tx.client_ctx = self.ctx
        self.tsrv = serve(self.tx.handler(), str(self.crt), str(self.key))
        self.tx.issuer = f"https://localhost:{self.tsrv.server_address[1]}"
        self.rx = Receiver(self.tx.issuer, "https://ops.enterprise-one.example", "rx-token-ops", self.ctx, "push-secret-1")
        self.rsrv = serve(self.rx.push_handler(), str(self.crt), str(self.key))
        self.rx.discover()

    def tearDown(self):
        self.tsrv.shutdown()
        self.rsrv.shutdown()

    def push_stream(self, events=(REVOKED, CAEP + "credential-change")):
        code, s = self.rx.create_stream(list(events), PUSH, f"https://localhost:{self.rsrv.server_address[1]}/ssf/push")
        self.assertEqual(code, 201)
        self.assertEqual(self.rx.add_subject(ALICE), 200)
        self.rx.sessions[ALICE["email"]] = {"sess-1", "sess-2"}
        return s

    def test_metadata_and_stream_creation(self):
        self.assertEqual(self.rx.meta["delivery_methods_supported"], [PUSH, POLL])
        s = self.push_stream(events=[REVOKED, "https://example.com/unsupported"])
        self.assertEqual(s["iss"], self.tx.issuer)
        self.assertEqual(s["aud"], "https://ops.enterprise-one.example")
        self.assertIn(REVOKED, s["events_delivered"])
        self.assertNotIn("https://example.com/unsupported", s["events_delivered"])

    def test_management_requires_authentication_and_own_stream(self):
        s = self.push_stream()
        other = Receiver(self.tx.issuer, "https://other.example", "rx-token-other", self.ctx, "x")
        other.discover()
        code, _ = other._call("GET", f"{self.tx.issuer}/ssf/streams?stream_id={s['stream_id']}")
        self.assertEqual(code, 404)
        anon = Receiver(self.tx.issuer, "x", "wrong-token", self.ctx, "x")
        anon.discover()
        self.assertEqual(anon._call("GET", f"{self.tx.issuer}/ssf/streams?stream_id={s['stream_id']}")[0], 401)

    def test_push_session_revoked_ends_sessions(self):
        self.push_stream()
        self.assertEqual(self.tx.emit(REVOKED, ALICE, {"event_timestamp": int(time.time()), "initiating_entity": "policy"}), 1)
        self.assertEqual(self.tx.push_log[-1][1], 202)
        self.assertEqual(self.rx.sessions[ALICE["email"]], set())

    def test_complex_subject_matches_added_user(self):
        self.push_stream()
        self.tx.emit(REVOKED, {"format": "complex", "user": ALICE, "device": {"format": "opaque", "id": "LT-4411"}}, {})
        self.assertEqual(self.rx.sessions[ALICE["email"]], set())

    def test_events_for_subjects_not_added_are_not_sent(self):
        self.push_stream()
        self.assertEqual(self.tx.emit(REVOKED, BOB, {}), 0)

    def test_verification_echoes_state_and_is_rate_limited(self):
        self.push_stream()
        self.assertEqual(self.rx.request_verification("n-7f3a"), 204)
        time.sleep(0.2)
        self.assertEqual(self.rx.verified_states, ["n-7f3a"])
        self.assertEqual(self.rx.request_verification("n-again"), 429)

    def test_poll_delivery_with_ack_and_more_available(self):
        self.rx.create_stream([REVOKED], POLL)
        self.rx.add_subject(ALICE)
        for _ in range(3):
            self.tx.emit(REVOKED, ALICE, {})
        acks, errs, more = self.rx.poll(max_events=2)
        self.assertEqual((len(acks), errs, more), (2, {}, True))
        acks2, _, more2 = self.rx.poll(max_events=2, ack=acks)
        self.assertEqual((len(acks2), more2), (1, False))
        acks3, _, _ = self.rx.poll(max_events=2, ack=acks2)
        self.assertEqual(acks3, [])

    def test_paused_stream_holds_and_disabled_drops(self):
        self.push_stream()
        self.assertEqual(self.rx.set_status("paused")[1]["status"], "paused")
        self.tx.emit(REVOKED, ALICE, {})
        self.assertEqual(self.rx.sessions[ALICE["email"]], {"sess-1", "sess-2"})
        self.rx.set_status("enabled")
        self.assertEqual(self.rx.sessions[ALICE["email"]], set())
        self.rx.sessions[ALICE["email"]] = {"sess-3"}
        self.rx.set_status("disabled")
        self.tx.emit(REVOKED, ALICE, {})
        self.rx.set_status("enabled")
        self.assertEqual(self.rx.sessions[ALICE["email"]], {"sess-3"})

    def test_unilateral_pause_sends_stream_updated_first(self):
        s = self.push_stream()
        self.tx.set_status(s["stream_id"], "paused", "maintenance", unilateral=True)
        self.assertEqual(self.rx.stream_status, ["paused"])

    def test_receiver_rejects_forged_wrong_audience_and_wrong_issuer(self):
        s = self.push_stream()
        stream = self.tx.streams[s["stream_id"]]
        good_jti, good = self.tx.make_set(stream, REVOKED, ALICE, {}, "t1")
        rogue = ec.generate_private_key(ec.SECP256R1())
        forged = jwt.encode(jwt.decode(good, options={"verify_signature": False}), rogue, algorithm="ES256",
                            headers={"typ": "secevent+jwt", "kid": self.tx.kid})
        with self.assertRaisesRegex(Exception, "signature does not verify"):
            self.rx.validate(forged)
        other_aud = {**stream, "aud": "https://other.example"}
        with self.assertRaisesRegex(Exception, "not addressed to this receiver"):
            self.rx.validate(self.tx.make_set(other_aud, REVOKED, ALICE, {}, "t2")[1])
        saved, self.tx.issuer = self.tx.issuer, "https://evil.example"
        bad_iss = self.tx.make_set(stream, REVOKED, ALICE, {}, "t3")[1]
        self.tx.issuer = saved
        with self.assertRaisesRegex(Exception, "issuer not accepted"):
            self.rx.validate(bad_iss)

    def test_receiver_rejects_set_issued_in_the_future(self):
        # Regression (review of Listing 40A.1): no check on iat in the future.
        s = self.push_stream()
        good = self.tx.make_set(self.tx.streams[s["stream_id"]], REVOKED, ALICE, {}, "t4")[1]
        claims = {**jwt.decode(good, options={"verify_signature": False}), "iat": int(time.time()) + 3600}
        future = jwt.encode(claims, self.tx.key, algorithm="ES256", headers={"typ": "secevent+jwt", "kid": self.tx.kid})
        with self.assertRaises(Exception) as ctx:
            self.rx.validate(future)
        self.assertEqual(getattr(ctx.exception, "code", None), "invalid_request")

    def test_push_errors_use_rfc8935_codes(self):
        s = self.push_stream()
        stream = self.tx.streams[s["stream_id"]]
        stream["aud"] = "https://other.example"                 # transmitter misconfiguration
        self.tx.emit(REVOKED, ALICE, {})
        self.assertEqual(self.tx.push_log[-1][1], 400)
        self.assertEqual(self.rx.errors[-1][0], "invalid_audience")
        self.assertEqual(len(stream["failed"]), 1)
        stream["aud"] = "https://ops.enterprise-one.example"
        stream["delivery"]["authorization_header"] = "Bearer guessed"
        self.tx.emit(REVOKED, ALICE, {})
        self.assertEqual(self.rx.errors[-1][0], "authentication_failed")

    def test_duplicate_set_is_acknowledged_but_not_reprocessed(self):
        s = self.push_stream()
        _, token = self.tx.make_set(self.tx.streams[s["stream_id"]], REVOKED, ALICE, {}, "t9")
        c = self.rx.validate(token)
        self.assertEqual(self.rx.process(c), REVOKED)
        self.assertEqual(self.rx.process(c), "duplicate ignored")

    def test_set_shape(self):
        s = self.push_stream()
        _, token = self.tx.make_set(self.tx.streams[s["stream_id"]], VERIFICATION, {"format": "opaque", "id": s["stream_id"]},
                                    {"state": "x"}, "t10")
        self.assertEqual(jwt.get_unverified_header(token)["typ"], "secevent+jwt")
        c = jwt.decode(token, options={"verify_signature": False})
        self.assertEqual(set(c), {"iss", "iat", "jti", "aud", "txn", "sub_id", "events"})


if __name__ == "__main__":
    unittest.main()
