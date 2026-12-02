"""Lab 08 tests (Chapter 17): home realm discovery, issuer and domain authority, linking, claim mapping, assurance caps,
off-boarding and key rollover. Each refusal asserts its reason."""
import os
import sys
import time
import unittest

import jwt
from cryptography.hazmat.primitives.asymmetric import ec

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from broker_lab import Broker, FederationError, Upstream, UpstreamIdP  # noqa: E402

BROKER = "https://partners.enterprise-one.test"                                  # illustrative
NOW = time.time()


def world():
    b = Broker(BROKER)
    acme, globex = UpstreamIdP("https://idp.acme.example"), UpstreamIdP("https://login.globex.example")
    b.add_upstream(Upstream("acme", acme.issuer, acme.key.public_key(), {"acme.example"}, max_acr="aal2",
                            role_map={"treasury-approvers": "treasury_approver", "treasury-viewers": "treasury_viewer"}))
    b.add_upstream(Upstream("globex", globex.issuer, globex.key.public_key(), {"globex.example"}, max_acr="aal3",
                            role_map={"fin-ops": "treasury_viewer"}))
    return b, acme, globex


def claims(token):
    return jwt.decode(token, options={"verify_signature": False})


class Broker08(unittest.TestCase):
    def refused(self, fn, text):
        with self.assertRaises(FederationError) as ctx:
            fn()
        self.assertIn(text, str(ctx.exception))

    def test_home_realm_discovery(self):
        b, _, _ = world()
        self.assertEqual([b.discover("ada@ACME.example"), b.discover("bo@globex.example"), b.discover("cy@gmail.example")],
                         ["acme", "globex", "local"])

    def test_one_authoritative_idp_per_domain(self):
        b, _, _ = world()
        rogue = UpstreamIdP("https://idp.rogue.example")
        self.refused(lambda: b.add_upstream(Upstream("rogue", rogue.issuer, rogue.key.public_key(), {"acme.example"})), "overlap")

    def test_idp_cannot_assert_users_of_another_domain(self):
        b, _, globex = world()
        a = globex.assertion("g-1", BROKER, NOW, email="ceo@acme.example")
        self.refused(lambda: b.accept("globex", a, NOW), "not authoritative for acme.example")

    def test_assertion_must_come_from_the_selected_idp(self):
        b, acme, globex = world()
        a = globex.assertion("g-1", BROKER, NOW, email="bo@globex.example")
        self.refused(lambda: b.accept("acme", a, NOW), "assertion invalid for acme")

    def test_jit_link_is_stable_per_idp_subject(self):
        b, acme, _ = world()
        s1 = b.accept("acme", acme.assertion("a-17", BROKER, NOW, email="ada@acme.example"), NOW)
        s2 = b.accept("acme", acme.assertion("a-17", BROKER, NOW, email="ada.lovelace@acme.example"), NOW)
        self.assertEqual(b.sessions[s1]["user"], b.sessions[s2]["user"])

    def test_no_account_linking_by_email(self):
        b, acme, _ = world()
        s1 = b.accept("acme", acme.assertion("a-17", BROKER, NOW, email="ada@acme.example"), NOW)
        s2 = b.accept("acme", acme.assertion("a-99", BROKER, NOW, email="ada@acme.example"), NOW)  # recycled address
        self.assertNotEqual(b.sessions[s1]["user"], b.sessions[s2]["user"])

    def test_role_mapping_is_an_allowlist(self):
        b, acme, _ = world()
        s = b.accept("acme", acme.assertion("a-17", BROKER, NOW, groups=["treasury-viewers", "Domain Admins", "admin"]), NOW)
        self.assertEqual(claims(b.downstream_token(s, "treasury-portal", NOW))["roles"], ["treasury_viewer"])

    def test_attribute_release_filters_claims(self):
        b, acme, _ = world()
        s = b.accept("acme", acme.assertion("a-17", BROKER, NOW, email="ada@acme.example", national_id="X123"), NOW)
        c = claims(b.downstream_token(s, "treasury-portal", NOW))
        self.assertEqual(c["email"], "ada@acme.example")
        self.assertNotIn("national_id", c)

    def test_assurance_is_capped_by_trust_level(self):
        b, acme, globex = world()
        s1 = b.accept("acme", acme.assertion("a-17", BROKER, NOW, acr="aal3"), NOW)
        s2 = b.accept("globex", globex.assertion("g-1", BROKER, NOW, acr="aal3"), NOW)
        s3 = b.accept("globex", globex.assertion("g-2", BROKER, NOW, acr="urn:unknown"), NOW)
        self.assertEqual([b.sessions[s]["acr"] for s in (s1, s2, s3)], ["aal2", "aal3", "aal1"])

    def test_downstream_token_names_broker_and_idp(self):
        b, acme, _ = world()
        s = b.accept("acme", acme.assertion("a-17", BROKER, NOW), NOW)
        c = claims(b.downstream_token(s, "treasury-portal", NOW))
        self.assertEqual((c["iss"], c["idp"], c["aud"]), (BROKER, "acme", "treasury-portal"))
        self.assertTrue(c["sub"].startswith("u-"))

    def test_wrong_audience_and_expired(self):
        b, acme, _ = world()
        self.refused(lambda: b.accept("acme", acme.assertion("a-17", "https://other.example", NOW), NOW), "assertion invalid")
        self.refused(lambda: b.accept("acme", acme.assertion("a-17", BROKER, NOW - 600), NOW), "expired")

    def test_offboarding_disables_and_ends_sessions(self):
        b, acme, _ = world()
        b.accept("acme", acme.assertion("a-17", BROKER, NOW), NOW)
        b.accept("acme", acme.assertion("a-18", BROKER, NOW), NOW)
        self.assertEqual(b.disable("acme"), 2)
        self.assertEqual(b.discover("ada@acme.example"), "local")
        self.refused(lambda: b.accept("acme", acme.assertion("a-17", BROKER, NOW), NOW), "disabled")

    def test_key_rollover(self):
        b, acme, _ = world()
        old = acme.key
        acme.key = ec.generate_private_key(ec.SECP256R1())
        self.refused(lambda: b.accept("acme", acme.assertion("a-17", BROKER, NOW), NOW), "assertion invalid")
        b.rotate_upstream_key("acme", acme.key.public_key())
        b.accept("acme", acme.assertion("a-17", BROKER, NOW), NOW)
        self.assertIsNot(old, acme.key)


if __name__ == "__main__":
    unittest.main()
