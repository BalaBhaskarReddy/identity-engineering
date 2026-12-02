"""Lab 06 tests (Chapter 16): every ID token, UserInfo and logout-token check refuses for a stated reason."""
import os
import sys
import time
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from oidc_lab import OidcError, OpenIDProvider, RelyingParty  # noqa: E402

ISS, CID = "https://login.enterprise-one.test", "web-banking"                  # illustrative
NOW = time.time()


class Base(unittest.TestCase):
    def setUp(self):
        self.op = OpenIDProvider(ISS)
        self.rp = RelyingParty(CID, ISS, self.op.discovery(), self.op.jwks)
        self.t = self.rp.start()

    def resp(self, **kw):
        args = dict(user="cust-4711", client_id=CID, nonce=self.t["nonce"], now=NOW, sid="sid-1", email="ada@example.com")
        args.update(kw)
        return self.op.login(**args)

    def refused(self, fn, text):
        with self.assertRaises(OidcError) as ctx:
            fn()
        self.assertIn(text, str(ctx.exception))


class IdToken(Base):
    def test_valid_sign_in_keys_account_by_issuer_and_subject(self):
        self.rp.sign_in(self.resp(), self.t["nonce"], NOW)
        self.assertIn((ISS, "cust-4711"), self.rp.accounts)

    def test_nonce_missing_or_wrong(self):
        self.refused(lambda: self.rp.sign_in(self.resp(nonce=None), self.t["nonce"], NOW), "nonce")
        self.refused(lambda: self.rp.sign_in(self.resp(nonce="other"), self.t["nonce"], NOW), "nonce")

    def test_other_issuer_with_same_kid(self):
        evil = OpenIDProvider("https://login.attacker.example")
        r = evil.login("cust-4711", CID, self.t["nonce"], NOW, "s", "ada@example.com")
        self.refused(lambda: self.rp.sign_in(r, self.t["nonce"], NOW), "token invalid")

    def test_token_for_another_client(self):
        self.refused(lambda: self.rp.sign_in(self.resp(client_id="other-app"), self.t["nonce"], NOW), "token invalid")

    def test_multiple_audiences_need_azp(self):
        import jwt
        claims = {"iss": ISS, "sub": "cust-4711", "aud": [CID, "other-app"], "iat": int(NOW), "exp": int(NOW) + 300,
                  "nonce": self.t["nonce"]}
        tok = jwt.encode(claims, self.op.keys["k1"], algorithm="RS256", headers={"kid": "k1"})
        self.refused(lambda: self.rp.validate_id_token(tok, self.t["nonce"], NOW), "azp")
        ok = jwt.encode({**claims, "azp": CID}, self.op.keys["k1"], algorithm="RS256", headers={"kid": "k1"})
        self.assertEqual(self.rp.validate_id_token(ok, self.t["nonce"], NOW)["azp"], CID)

    def test_expired_and_future(self):
        self.refused(lambda: self.rp.sign_in(self.resp(now=NOW - 1000), self.t["nonce"], NOW), "expired")
        self.refused(lambda: self.rp.sign_in(self.resp(now=NOW + 1000), self.t["nonce"], NOW), "future")

    def test_substituted_access_token_fails_at_hash(self):
        r = self.resp()
        r["access_token"] = self.resp()["access_token"]           # a different (attacker-chosen) access token
        self.refused(lambda: self.rp.sign_in(r, self.t["nonce"], NOW), "at_hash")

    def test_max_age_and_acr(self):
        rp = RelyingParty(CID, ISS, self.op.discovery(), self.op.jwks, max_age=60, required_acr="aal3")
        self.refused(lambda: rp.sign_in(self.resp(), self.t["nonce"], NOW), "acr below")
        # Regression (review of Listing 16.1): a stronger acr than required must be accepted, an unknown one refused.
        rp3 = RelyingParty(CID, ISS, self.op.discovery(), self.op.jwks, required_acr="aal1")
        rp3.sign_in(self.resp(), self.t["nonce"], NOW)             # the OP asserts aal2
        rp4 = RelyingParty(CID, ISS, self.op.discovery(), self.op.jwks, required_acr="aal1")
        rp4.ACR_ORDER = ("aal1",)
        self.refused(lambda: rp4.sign_in(self.resp(), self.t["nonce"], NOW), "not recognised")
        old = self.resp(now=NOW - 400)
        rp2 = RelyingParty(CID, ISS, self.op.discovery(), self.op.jwks, max_age=60)
        rp2.LEEWAY = 150                                            # isolate the max_age check from expiry
        self.refused(lambda: rp2.sign_in(old, self.t["nonce"], NOW), "max_age")

    def test_discovery_issuer_must_match(self):
        bad = {**self.op.discovery(), "issuer": "https://login.attacker.example"}
        self.refused(lambda: RelyingParty(CID, ISS, bad, self.op.jwks), "issuer mismatch")


class Keys(Base):
    def test_rotation_triggers_one_refresh(self):
        self.rp.sign_in(self.resp(), self.t["nonce"], NOW)
        self.op.rotate()
        self.rp.sign_in(self.resp(), self.t["nonce"], NOW + 61)
        self.assertEqual(self.rp.jwks.fetches, 2)

    def test_unknown_kid_flood_is_rate_limited(self):
        import jwt
        self.rp.sign_in(self.resp(), self.t["nonce"], NOW)
        for i in range(100):
            tok = jwt.encode({"iss": ISS}, self.op.keys["k1"], algorithm="RS256", headers={"kid": f"random-{i}"})
            self.refused(lambda: self.rp.validate_id_token(tok, "n", NOW + 1), "unknown kid")
        self.assertEqual(self.rp.jwks.fetches, 1)


class UserInfoAndAccounts(Base):
    def test_userinfo_sub_must_match(self):
        r = self.resp()
        c = self.rp.validate_id_token(r["id_token"], self.t["nonce"], NOW, r["access_token"])
        self.assertEqual(self.rp.userinfo_claims(self.op, r["access_token"], c)["email"], "ada@example.com")
        other = self.resp(user="cust-9999")
        self.refused(lambda: self.rp.userinfo_claims(self.op, other["access_token"], c), "sub does not match")

    def test_attacker_chosen_email_does_not_reach_victim_account(self):         # the nOAuth lesson
        victim = self.rp.sign_in(self.resp(), self.t["nonce"], NOW)
        t2 = self.rp.start()                                     # attacker's own login, email claim set to the victim's
        attacker = self.rp.sign_in(self.op.login("cust-6666", CID, t2["nonce"], NOW, "sid-2", "ada@example.com"), t2["nonce"], NOW)
        self.assertNotEqual(self.rp.sessions[victim]["account"], self.rp.sessions[attacker]["account"])
        self.assertEqual(self.rp.sessions[attacker]["account"], (ISS, "cust-6666"))


class BackChannelLogout(Base):
    def test_logout_by_sid_ends_session(self):
        s = self.rp.sign_in(self.resp(), self.t["nonce"], NOW)
        self.assertEqual(self.rp.backchannel_logout(self.op.logout_token(CID, NOW, sid="sid-1"), NOW), 1)
        self.assertNotIn(s, self.rp.sessions)

    def test_logout_token_rules(self):
        self.rp.sign_in(self.resp(), self.t["nonce"], NOW)
        self.refused(lambda: self.rp.backchannel_logout(self.op.logout_token(CID, NOW, sid="sid-1", nonce="n"), NOW), "nonce")
        self.refused(lambda: self.rp.backchannel_logout(self.op.logout_token(CID, NOW, sid="sid-1", events={}), NOW), "events")
        self.refused(lambda: self.rp.backchannel_logout(self.op.logout_token(CID, NOW), NOW), "sid or sub")
        # Regression: exp is REQUIRED in a logout token (Back-Channel Logout 1.0 errata set 1); a token without it is
        # refused even though it is otherwise valid and fresh.
        self.refused(lambda: self.rp.backchannel_logout(self.op.logout_token(CID, NOW, sid="sid-1", exp=None), NOW), "without exp")
        tok = self.op.logout_token(CID, NOW, sid="sid-1")
        self.rp.backchannel_logout(tok, NOW)
        self.refused(lambda: self.rp.backchannel_logout(tok, NOW), "replayed")

    def test_id_token_is_not_a_logout_token_and_vice_versa(self):
        r = self.resp()
        self.refused(lambda: self.rp.backchannel_logout(r["id_token"], NOW), "typ must be logout+jwt")
        self.refused(lambda: self.rp.validate_id_token(self.op.logout_token(CID, NOW, sid="sid-1"), "n", NOW), "not an ID token")


if __name__ == "__main__":
    unittest.main()
