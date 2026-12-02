"""Lab 43 tests (Chapter 54). Each test runs an attack against a lab-owned object, shows the vulnerable
configuration failing, and asserts that the defended configuration (and, where one exists, the Lab 35
detection) holds. DELIBERATELY VULNERABLE components are labelled in src/attack_range.py."""
import secrets
import sys
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import attack_range as r  # noqa: E402  (also puts Labs 05, 07, 22, 35, 38 on the path)
from cryptography.hazmat.primitives.asymmetric import ec  # noqa: E402
import detect  # noqa: E402  Lab 35
from jose_lab import (Issuer, JwtValidator, TokenError, VulnerableValidator, forge_embedded_jwk,  # noqa: E402
                      forge_hs_with_public_key, forge_none)
from oauth_lab import AuthorizationServer, Client, ClientApp, OAuthError, ResourceServer  # noqa: E402
from saml_lab import ServiceProvider, make_key_and_cert  # noqa: E402
from trust_policy import evaluate, web_identity_context  # noqa: E402

NOW = time.time()
ISS, API, API2 = "https://login.enterprise-one.test", "https://api.enterprise-one.test/accounts", "https://api.enterprise-one.test/payments"
CB = "https://app.enterprise-one.test/callback"


class Passwords(unittest.TestCase):
    def test_spray_stays_under_lockout_and_finds_weak_accounts(self):
        idp = r.ToyIdP()
        users = r.build_population(idp)
        found = r.spray(idp, users)
        self.assertEqual(sorted(found), ["user007@range.test", "user023@range.test"])
        self.assertLessEqual(max(idp.failures.values()), 2)            # lockout (5) never reached
        self.assertFalse(any(idp.login(u, "x", "192.0.2.1") == "locked" for u in users[:3]))

    def test_denylist_at_set_time_defeats_the_spray(self):
        idp = r.ToyIdP(denylist=frozenset(r.COMMON))
        self.assertEqual(r.spray(idp, r.build_population(idp)), [])

    def test_spray_is_visible_to_lab35_when_grouped_by_target(self):
        idp = r.ToyIdP()
        r.spray(idp, r.build_population(idp))
        events = [{"class_uid": 3002, "activity_id": 1, "status_id": 1 if e["ok"] else 2, "time": i * 1000,
                   "user": {"name": e["user"]}, "src_endpoint": {"ip": e["ip"]}, "service": {"name": "range-idp"},
                   "x_enterprise_one": {"source": "adfs"}} for i, e in enumerate(idp.events)]
        self.assertEqual(detect.password_spray(events)[0].rule, "ITDR-01")

    def test_stuffing_with_synthetic_corpus_and_breached_screening(self):
        corpus = [(f"user{i:03d}@range.test", f"Synthetic-Leak-{i}") for i in range(0, 60, 6)]
        idp = r.ToyIdP()
        users = r.build_population(idp)
        for u, pw in corpus[:3]:
            idp.set_password(u, pw)                                     # three users reused a leaked password
        self.assertEqual(len(r.stuffing(idp, corpus)), 3)
        screened = r.ToyIdP(denylist=frozenset(pw for _, pw in corpus))
        r.build_population(screened)
        self.assertFalse(any(screened.set_password(u, pw) for u, pw in corpus[:3]))
        self.assertEqual(r.stuffing(screened, corpus), [])
        self.assertTrue(users)


class Mfa(unittest.TestCase):
    def test_push_fatigue_vs_number_matching_vs_passkey(self):
        self.assertFalse(r.push_fatigue("push", 6))
        self.assertTrue(r.push_fatigue("push", 7))
        self.assertFalse(r.push_fatigue("number_matching", 50))
        self.assertFalse(r.push_fatigue("passkey", 50))

    def test_aitm_relays_otp_but_not_a_passkey(self):
        self.assertTrue(r.aitm_otp(secrets.token_bytes(20), int(NOW // 30)))
        key = ec.generate_private_key(ec.SECP256R1())
        ch = secrets.token_bytes(32)
        cd, blob = r.webauthn_assertion(key, r.PHISH_ORIGIN, ch)       # victim is on the phishing origin
        self.assertIn("rejected: origin", r.rp_verify(key.public_key(), cd, blob, ch))
        cd, blob = r.webauthn_assertion(key, r.RP_ORIGIN, ch)
        self.assertEqual(r.rp_verify(key.public_key(), cd, blob, ch), "accepted")


class Directory(unittest.TestCase):
    def test_kerberoasting_cracks_a_weak_service_password_offline(self):
        salt = secrets.token_bytes(16)
        words = [f"Service{y}!" for y in range(2015, 2030)] + r.COMMON
        self.assertEqual(r.offline_crack(r.tgs_blob("Service2019!", salt), salt, words), "Service2019!")
        managed = secrets.token_urlsafe(90)                             # gMSA-style random 120-character secret
        self.assertIsNone(r.offline_crack(r.tgs_blob(managed, salt), salt, words))

    def test_pass_the_hash_needs_no_password(self):
        h = r.nt_like("correct horse battery staple (synthetic)")
        self.assertTrue(r.pass_the_hash(stolen_hash=h, server_hash=h))
        self.assertFalse(r.pass_the_hash(stolen_hash=r.nt_like("guess"), server_hash=h))


class Tokens(unittest.TestCase):
    def test_jwt_attacks_accepted_by_vulnerable_refused_by_hardened(self):
        idp = Issuer(ISS)
        evil = {"iss": ISS, "sub": "attacker", "aud": API, "iat": int(NOW), "exp": int(NOW) + 300, "scope": "payments:write"}
        forged = [forge_none(evil, "k1"), forge_hs_with_public_key(evil, idp.jwks()["keys"][0]), forge_embedded_jwk(evil, "k1")]
        vulnerable = VulnerableValidator(idp.jwks(), key_files={})
        hardened = JwtValidator(ISS, API, idp.jwks(), typ="at+jwt")
        accepted = 0
        for t in forged:
            try:
                accepted += vulnerable.validate(t)["sub"] == "attacker"
            except Exception:
                pass
            with self.assertRaises(TokenError):
                hardened.validate(t, NOW)
        self.assertEqual(accepted, 3)

    def test_redirect_prefix_matching_leaks_code_exact_matching_refuses(self):
        evil = CB + ".evil.example/steal"
        self.assertTrue(r.lenient_redirect_ok(CB, evil))
        a = AuthorizationServer(ISS)
        a.register(Client("mobile-app", [CB], {"accounts:read"}))
        params = ClientApp("mobile-app", CB, a.metadata()).start("accounts:read")
        params["redirect_uri"] = evil
        with self.assertRaises(OAuthError) as ctx:
            a.authorize(params, "cust-4711", NOW)
        self.assertIn("not registered", str(ctx.exception))

    def _login(self, dpop=False):
        a = AuthorizationServer(ISS)
        a.register(Client("mobile-app", [CB], {"accounts:read"}, require_dpop=dpop))
        app = ClientApp("mobile-app", CB, a.metadata(), dpop=dpop)
        form = app.callback(a.authorize(app.start("accounts:read", resource=API), "cust-4711", NOW))
        proof = app.dpop_proof("POST", ISS + "/token", NOW) if dpop else None
        return a, app, a.token(form, {"client_id": "mobile-app"}, NOW, dpop=proof)

    def test_refresh_token_replay_revokes_the_family(self):
        a, _, first = self._login()
        a.token({"grant_type": "refresh_token", "refresh_token": first["refresh_token"]}, {"client_id": "mobile-app"}, NOW)
        with self.assertRaises(OAuthError) as ctx:                      # the thief replays the copied token
            a.token({"grant_type": "refresh_token", "refresh_token": first["refresh_token"]}, {"client_id": "mobile-app"}, NOW)
        self.assertIn("reuse detected", str(ctx.exception))

    def test_stolen_dpop_bound_token_useless_without_key(self):
        a, _, tok = self._login(dpop=True)
        with self.assertRaises(OAuthError) as ctx:
            ResourceServer(a, API, API).request("GET", "Bearer " + tok["access_token"], NOW, "accounts:read")
        self.assertIn("without proof", str(ctx.exception))

    def test_confused_deputy_token_for_another_api_refused(self):
        a, _, tok = self._login()
        with self.assertRaises(OAuthError):
            ResourceServer(a, API2, API2).request("GET", "Bearer " + tok["access_token"], NOW, "accounts:read")


class Federation(unittest.TestCase):
    def test_golden_saml_accepted_by_sp_and_caught_by_issuance_correlation(self):
        key, cert = make_key_and_cert("halden-adfs-token-signing")
        sp = ServiceProvider("https://broker.enterprise-one.example/realms/partners",
                             "https://broker.enterprise-one.example/realms/partners/broker/halden/endpoint",
                             "https://adfs.halden.example/adfs/services/trust", cert)
        result = r.golden_saml(key, cert, sp, "user101@halden.example", NOW)   # key stolen off the AD FS farm
        self.assertEqual(result["name_id"], "user101@halden.example")          # every SP check passed
        self.assertEqual(result["attributes"]["role"], "partner-finance-admin")
        broker_login = {"class_uid": 3002, "activity_id": 1, "status_id": 1, "time": int(NOW * 1000),
                        "user": {"name": "user101@halden.example"}, "src_endpoint": {"ip": "203.0.113.140"},
                        "unmapped": {"identity_provider": "halden"}, "x_enterprise_one": {"source": "broker"}}
        self.assertEqual([a.rule for a in detect.saml_without_issuance([broker_login])], ["ITDR-05"])

    def test_ci_trust_wildcard_admits_another_repository(self):
        provider = "token.actions.ci.enterprise-one.example"
        fork = web_identity_context(provider, {"sub": "repo:enterprise-one/experiments:pull_request", "aud": "sts.amazonaws.com"})
        principal = ("Federated", f"arn:aws:iam::111111111111:oidc-provider/{provider}")
        self.assertTrue(evaluate(r.ci_trust("repo:enterprise-one/*"), principal, "sts:AssumeRoleWithWebIdentity", fork)[0])
        exact = r.ci_trust("repo:enterprise-one/payments-api:ref:refs/heads/main")
        self.assertFalse(evaluate(exact, principal, "sts:AssumeRoleWithWebIdentity", fork)[0])


if __name__ == "__main__":
    unittest.main()
