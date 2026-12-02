"""Lab 09 tests: each asserts why a session is kept, refreshed or refused (Chapter 10)."""
import os
import sys
import unittest

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from bff import (BACKCHANNEL_EVENT, BFF, CAEP_SESSION_REVOKED, AuthorizationServer, SessionError,  # noqa: E402
                 session_cookie)

ORIGIN = "https://app.bank.example"          # illustrative


def new():
    bff = BFF(ORIGIN, AuthorizationServer())
    sid, cookie = bff.login("alice", "aal2", "idp-sid-1", now=0)
    return bff, sid, cookie


class Tests(unittest.TestCase):
    def test_cookie_attributes(self):
        c = session_cookie("x")
        for part in ("__Host-e1sid=x", "Path=/", "Secure", "HttpOnly", "SameSite=Lax"):
            self.assertIn(part, c)
        self.assertNotIn("Domain", c)

    def test_tokens_never_in_cookie_and_ids_are_random(self):
        bff, sid, cookie = new()
        s = next(iter(bff.sessions.values()))
        self.assertNotIn(s.tokens["access_token"], cookie)
        self.assertGreaterEqual(len(sid), 43)                   # 32 bytes base64url
        self.assertNotIn(sid, bff.sessions)                     # stored by hash only

    def test_login_rotates_session_id(self):
        bff, sid, _ = new()
        sid2, _ = bff.login("alice", "aal2", "idp-sid-1", now=10, old_sid=sid)
        self.assertNotEqual(sid, sid2)
        with self.assertRaisesRegex(SessionError, "no session"):
            bff.request(sid, "GET", None, now=11)

    def test_idle_timeout(self):
        bff, sid, _ = new()
        bff.request(sid, "GET", None, now=3000)
        with self.assertRaisesRegex(SessionError, "expired"):
            bff.request(sid, "GET", None, now=3000 + 3601)

    def test_absolute_timeout(self):
        bff, sid, _ = new()
        t = 0
        while t < 24 * 3600 - 1800:
            t += 1800; bff.request(sid, "GET", None, now=t)       # active all day
        with self.assertRaisesRegex(SessionError, "expired"):
            bff.request(sid, "GET", None, now=24 * 3600 + 1)

    def test_aal3_shorter_idle(self):
        bff = BFF(ORIGIN, AuthorizationServer())
        sid, _ = bff.login("admin", "aal3", "idp-sid-2", now=0)
        with self.assertRaisesRegex(SessionError, "expired"):
            bff.request(sid, "GET", None, now=15 * 60 + 1)

    def test_cross_origin_post_refused(self):
        bff, sid, _ = new()
        with self.assertRaisesRegex(SessionError, "cross-origin"):
            bff.request(sid, "POST", "https://evil.example", now=1)
        bff.request(sid, "POST", ORIGIN, now=1)

    def test_refresh_rotation_and_reuse_detection(self):
        bff, sid, _ = new()
        s = next(iter(bff.sessions.values()))
        stolen = s.tokens["refresh_token"]
        bff.refresh_tokens(sid, now=1)                           # legitimate rotation
        with self.assertRaisesRegex(SessionError, "reuse detected"):
            bff.as_.refresh(stolen)                              # attacker replays the old token
        with self.assertRaisesRegex(SessionError, "revoked"):
            bff.refresh_tokens(sid, now=2)                       # whole family is dead: forces re-login

    def test_stolen_bound_cookie_dies_without_device_key(self):
        bff, sid, _ = new()
        key = ec.generate_private_key(ec.SECP256R1())
        bff.bind_device(sid, key.public_key(), now=0)
        bff.request(sid, "GET", None, now=100)                   # stolen cookie works only until it expires
        with self.assertRaisesRegex(SessionError, "device proof"):
            bff.request(sid, "GET", None, now=601)
        attacker = ec.generate_private_key(ec.SECP256R1())
        c = bff.device_challenge(sid)
        with self.assertRaisesRegex(SessionError, "device proof failed"):
            bff.device_refresh(sid, attacker.sign(c, ec.ECDSA(hashes.SHA256())), now=602)

    def test_device_holder_refreshes(self):
        bff, sid, _ = new()
        key = ec.generate_private_key(ec.SECP256R1())
        bff.bind_device(sid, key.public_key(), now=0)
        c = bff.device_challenge(sid)
        cookie = bff.device_refresh(sid, key.sign(c, ec.ECDSA(hashes.SHA256())), now=590)
        self.assertIn("Max-Age=600", cookie)
        bff.request(sid, "GET", None, now=1100)

    def test_logout_clears(self):
        bff, sid, _ = new()
        self.assertIn("Max-Age=0", bff.logout(sid))
        with self.assertRaisesRegex(SessionError, "no session"):
            bff.request(sid, "GET", None, now=1)

    def test_backchannel_logout_by_sid(self):
        bff, sid, _ = new()
        other, _ = bff.login("bob", "aal2", "idp-sid-9", now=0)
        n = bff.backchannel_logout({"sid": "idp-sid-1", "events": {BACKCHANNEL_EVENT: {}}})
        self.assertEqual(n, 1)
        with self.assertRaises(SessionError):
            bff.request(sid, "GET", None, now=1)
        bff.request(other, "GET", None, now=1)

    def test_backchannel_rejects_id_token_shape(self):
        bff, _, _ = new()
        with self.assertRaisesRegex(SessionError, "not a logout token"):
            bff.backchannel_logout({"sid": "idp-sid-1", "nonce": "n", "events": {BACKCHANNEL_EVENT: {}}})

    def test_caep_session_revoked(self):
        bff, sid, _ = new()
        n = bff.caep_event({"sub_id": {"format": "email", "email": "alice"}, "events": {CAEP_SESSION_REVOKED: {"event_timestamp": 1}}})
        self.assertEqual(n, 1)
        with self.assertRaises(SessionError):
            bff.request(sid, "GET", None, now=2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
