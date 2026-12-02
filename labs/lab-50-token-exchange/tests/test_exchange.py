"""Lab 50 tests (Chapter 15): token exchange, delegation chains, introspection, revocation and cross-domain chaining.
Each refusal asserts its reason."""
import os
import sys
import time
import unittest

import jwt

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from exchange_lab import AS, AT_TYPE, JWT_BEARER, TE, OAuthError  # noqa: E402

A, B = "https://login.enterprise-one.test", "https://as.partner-bank.example"           # illustrative
AGENT_GW, PAY, LEDGER = "https://agents.enterprise-one.test", "https://api.enterprise-one.test/payments", "https://ledger.enterprise-one.test"
AGENT = "spiffe://prod.enterprise-one.example/agent/assistant"
NOW = time.time()
RAR = [{"type": "payment_initiation", "instructedAmount": {"currency": "EUR", "amount": "120.00"},
        "creditorAccount": {"iban": "DE02100100100006820101"}}]                        # illustrative IBAN


def world():
    a = AS(A)
    a.allow_exchange("agent-runtime", AGENT_GW, {PAY: {"payments:initiate", "payments:read"}, B: {"accounts:read"}})
    a.allow_exchange("payments-svc", PAY, {LEDGER: {"ledger:post"}})
    a.resource_servers["payments-svc"] = "illustrative-introspection-secret"
    user = a.issue("cust-4711", "mobile-app", AGENT_GW, {"payments:initiate", "payments:read", "accounts:read"}, NOW,
                   authorization_details=RAR, may_act={"sub": AGENT})
    actor = a.issue(AGENT, "agent-runtime", A, set(), NOW)
    return a, user, actor


def te(subject, **kw):
    return {"grant_type": TE, "subject_token": subject, "subject_token_type": AT_TYPE, **kw}


def claims(token):
    return jwt.decode(token, options={"verify_signature": False})


class Exchange(unittest.TestCase):
    def refused(self, fn, error, text):
        with self.assertRaises(OAuthError) as ctx:
            fn()
        self.assertEqual(ctx.exception.error, error)
        self.assertIn(text, str(ctx.exception))

    def test_delegation_records_actor_and_keeps_rar(self):
        a, user, actor = world()
        out = a.token_exchange("agent-runtime", te(user, actor_token=actor, actor_token_type=AT_TYPE, audience=PAY,
                                                   scope="payments:initiate"), NOW)
        c = claims(out["access_token"])
        self.assertEqual((c["sub"], c["aud"], c["act"], c["scope"]), ("cust-4711", PAY, {"sub": AGENT}, "payments:initiate"))
        self.assertEqual(c["authorization_details"], RAR)
        self.assertEqual(out["issued_token_type"], AT_TYPE)

    def test_impersonation_has_no_act(self):
        a, user, _ = world()
        self.assertNotIn("act", claims(a.token_exchange("agent-runtime", te(user, audience=PAY), NOW)["access_token"]))

    def test_may_act_restricts_actor(self):
        a, user, _ = world()
        rogue = a.issue("spiffe://prod.enterprise-one.example/agent/other", "agent-runtime", A, set(), NOW)
        self.refused(lambda: a.token_exchange("agent-runtime", te(user, actor_token=rogue, actor_token_type=AT_TYPE, audience=PAY), NOW),
                     "invalid_grant", "may_act")

    def test_second_hop_nests_actor_chain(self):
        a, user, actor = world()
        pay = a.token_exchange("agent-runtime", te(user, actor_token=actor, actor_token_type=AT_TYPE, audience=PAY,
                                                   scope="payments:initiate"), NOW)["access_token"]
        svc = a.issue("payments-svc", "payments-svc", A, set(), NOW)
        a.allow_exchange("payments-svc", PAY, {LEDGER: {"payments:initiate"}})
        out = a.token_exchange("payments-svc", te(pay, actor_token=svc, actor_token_type=AT_TYPE, audience=LEDGER), NOW)
        self.assertEqual(claims(out["access_token"])["act"], {"sub": "payments-svc", "act": {"sub": AGENT}})

    def test_request_errors_follow_rfc8693(self):
        # Regression (review of Listing 15.1): error codes, actor_token_type, actor bound to the authenticated client.
        a, user, actor = world()
        self.refused(lambda: a.token_exchange("agent-runtime", {**te(user, audience=PAY), "subject_token_type": "urn:x"}, NOW),
                     "invalid_request", "access-token subjects")
        self.refused(lambda: a.token_exchange("agent-runtime", {**te(user, audience=PAY), "grant_type": "password"}, NOW),
                     "unsupported_grant_type", "password")
        self.refused(lambda: a.token_exchange("agent-runtime", te(user, actor_token=actor, audience=PAY), NOW),
                     "invalid_request", "actor_token_type")
        other = a.issue(AGENT, "payments-svc", A, set(), NOW)        # right subject, issued to a different client
        self.refused(lambda: a.token_exchange("agent-runtime", te(user, actor_token=other, actor_token_type=AT_TYPE,
                                                                   audience=PAY), NOW),
                     "invalid_request", "authenticated client")

    def test_issued_token_names_the_exchanging_client(self):
        a, user, actor = world()
        out = a.token_exchange("agent-runtime", te(user, actor_token=actor, actor_token_type=AT_TYPE, audience=PAY), NOW)
        self.assertEqual(claims(out["access_token"])["client_id"], "agent-runtime")

    def test_scope_cannot_widen(self):
        a, user, _ = world()
        self.refused(lambda: a.token_exchange("agent-runtime", te(user, audience=PAY, scope="payments:initiate payments:admin"), NOW),
                     "invalid_scope", "payments:admin")

    def test_target_and_client_policy(self):
        a, user, _ = world()
        self.refused(lambda: a.token_exchange("agent-runtime", te(user, audience=LEDGER), NOW), "invalid_target", LEDGER)
        self.refused(lambda: a.token_exchange("mobile-app", te(user, audience=PAY), NOW), "unauthorized_client", "may not")

    def test_subject_token_must_be_addressed_to_exchanger(self):
        a, _, _ = world()
        foreign = a.issue("cust-4711", "mobile-app", PAY, {"payments:initiate"}, NOW)   # aud is the payments API
        self.refused(lambda: a.token_exchange("agent-runtime", te(foreign, audience=PAY), NOW), "invalid_grant", "Audience")

    def test_expired_subject_token(self):
        a, user, _ = world()
        self.refused(lambda: a.token_exchange("agent-runtime", te(user, audience=PAY), NOW + 3600), "invalid_grant", "expired")


class IntrospectionRevocation(unittest.TestCase):
    def test_introspection_reflects_revocation_but_local_jwt_validation_does_not(self):
        a, user, _ = world()
        tok = a.token_exchange("agent-runtime", te(user, audience=PAY), NOW)["access_token"]
        self.assertTrue(a.introspect(tok, "payments-svc", "illustrative-introspection-secret", NOW)["active"])
        a.revoke(tok)
        self.assertEqual(a.introspect(tok, "payments-svc", "illustrative-introspection-secret", NOW), {"active": False})
        local = jwt.decode(tok, a.key.public_key(), algorithms=["ES256"], audience=PAY)   # still verifies offline
        self.assertEqual(local["sub"], "cust-4711")

    def test_introspection_requires_authentication(self):
        a, user, _ = world()
        with self.assertRaises(OAuthError) as ctx:
            a.introspect(user, "payments-svc", "wrong", NOW)
        self.assertEqual(ctx.exception.error, "invalid_client")

    def test_revoking_garbage_is_not_an_error(self):
        a, _, _ = world()
        a.revoke("not-a-token")


class Chaining(unittest.TestCase):
    def setUp(self):
        self.a, self.user, _ = world()
        self.b = AS(B)
        self.b.trust(A, self.a.key.public_key(), {"cust-4711": "pb-customer-99"}, {"accounts:read"})

    def grant(self, scope="accounts:read"):
        return self.a.chaining_grant("agent-runtime", {"subject_token": self.user, "scope": scope}, B, NOW)["access_token"]

    def test_chained_token_in_other_domain(self):
        out = self.b.jwt_bearer("agent-runtime", {"grant_type": JWT_BEARER, "assertion": self.grant()}, NOW)
        c = claims(out["access_token"])
        self.assertEqual((c["iss"], c["sub"], c["scope"]), (B, "pb-customer-99", "accounts:read"))

    def test_grant_is_one_time(self):
        g = self.grant()
        self.b.jwt_bearer("agent-runtime", {"grant_type": JWT_BEARER, "assertion": g}, NOW)
        with self.assertRaises(OAuthError) as ctx:
            self.b.jwt_bearer("agent-runtime", {"grant_type": JWT_BEARER, "assertion": g}, NOW)
        self.assertIn("not replayed", str(ctx.exception))

    def test_untrusted_issuer_and_unmapped_subject(self):
        stranger = AS("https://login.unknown.example")
        g = stranger.issue("cust-4711", "x", B, {"accounts:read"}, NOW, typ="JWT")
        with self.assertRaises(OAuthError) as ctx:
            self.b.jwt_bearer("agent-runtime", {"grant_type": JWT_BEARER, "assertion": g}, NOW)
        self.assertIn("not trusted", str(ctx.exception))
        self.b.subject_map[A] = {}
        with self.assertRaises(OAuthError) as ctx:
            self.b.jwt_bearer("agent-runtime", {"grant_type": JWT_BEARER, "assertion": self.grant()}, NOW)
        self.assertIn("no local account", str(ctx.exception))

    def test_grant_for_another_domain_refused(self):
        g = self.a.issue("cust-4711", "agent-runtime", "https://as.other-bank.example", {"accounts:read"}, NOW, typ="JWT")
        with self.assertRaises(OAuthError) as ctx:
            self.b.jwt_bearer("agent-runtime", {"grant_type": JWT_BEARER, "assertion": g}, NOW)
        self.assertIn("assertion invalid", str(ctx.exception))

    def test_chaining_policy_limits_scope(self):
        out = self.b.jwt_bearer("agent-runtime", {"grant_type": JWT_BEARER, "assertion": self.grant("accounts:read payments:initiate")}, NOW)
        self.assertEqual(claims(out["access_token"])["scope"], "accounts:read")


if __name__ == "__main__":
    unittest.main()
