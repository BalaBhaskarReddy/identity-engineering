"""Lab 31 tests (Chapter 20): trust chain resolution, key binding, metadata policy, constraints, trust marks.
Each refusal asserts its reason."""
import os
import sys
import time
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from federation_lab import Entity, FederationError, Resolver  # noqa: E402

NOW = time.time()
TA_ID, INT_ID = "https://ta.finance-federation.example", "https://int.banks.finance-federation.example"   # illustrative
RP_ID, OP_ID, CERT_ID = "https://rp.enterprise-one.example", "https://op.partner-bank.example", "https://cert.finance-federation.example"
OP_META = {"openid_provider": {"issuer": OP_ID, "token_endpoint_auth_methods_supported": ["private_key_jwt", "client_secret_basic"],
                               "grant_types_supported": ["authorization_code", "implicit", "refresh_token"]}}
POLICY_TA = {"openid_provider": {"token_endpoint_auth_methods_supported": {"subset_of": ["private_key_jwt", "tls_client_auth"]},
                                 "grant_types_supported": {"subset_of": ["authorization_code", "refresh_token",
                                                                         "urn:openid:params:grant-type:ciba"]}}}
POLICY_INT = {"openid_provider": {"require_pushed_authorization_requests": {"value": True},
                                  "token_endpoint_auth_methods_supported": {"subset_of": ["private_key_jwt"]}}}


def federation(**over):
    ta = Entity(TA_ID, {"federation_entity": {"organization_name": "Finance Federation"}},
                trust_mark_issuers={"https://finance-federation.example/tm/fapi2": [CERT_ID]})
    inter = Entity(INT_ID, {"federation_entity": {}}, authority_hints=[TA_ID])
    op = Entity(OP_ID, over.get("op_meta", OP_META), authority_hints=[INT_ID])
    cert = Entity(CERT_ID, {"federation_entity": {}}, authority_hints=[TA_ID])
    ta.register(inter, metadata_policy=over.get("ta_policy", POLICY_TA), constraints=over.get("constraints", {"max_path_length": 1}))
    ta.register(cert)
    inter.register(op, metadata_policy=over.get("int_policy", POLICY_INT), lifetime=over.get("lifetime", 86400))
    directory = {e.id: e for e in (ta, inter, op, cert)}
    return ta, inter, op, cert, directory, Resolver({TA_ID: ta.jwks()}, directory)


class Chains(unittest.TestCase):
    def refused(self, fn, text):
        with self.assertRaises(FederationError) as ctx:
            fn()
        self.assertIn(text, str(ctx.exception))

    def test_resolves_via_intermediate_and_applies_policy(self):
        *_, r = federation()
        out = r.resolve(OP_ID, NOW)
        md = out["metadata"]["openid_provider"]
        self.assertEqual((out["trust_anchor"], out["intermediates"]), (TA_ID, 1))
        self.assertEqual(md["token_endpoint_auth_methods_supported"], ["private_key_jwt"])
        self.assertEqual(md["grant_types_supported"], ["authorization_code", "refresh_token"])      # implicit removed
        self.assertTrue(md["require_pushed_authorization_requests"])

    def test_untrusted_anchor(self):
        ta, inter, op, cert, d, _ = federation()
        rogue = Entity("https://ta.rogue.example", {})
        self.refused(lambda: Resolver({rogue.id: rogue.jwks()}, d).resolve(OP_ID, NOW), "no valid trust chain")

    def test_leaf_key_must_be_vouched_for_by_superior(self):
        ta, inter, op, cert, d, r = federation()
        from cryptography.hazmat.primitives.asymmetric import ec
        op.key = ec.generate_private_key(ec.SECP256R1())          # attacker swaps the leaf's key (e.g. hijacked host)
        self.refused(lambda: r.resolve(OP_ID, NOW), "signature invalid")

    def test_subordinate_removed_breaks_chain(self):
        ta, inter, op, cert, d, r = federation()
        del inter.subordinates[OP_ID]                              # federation operator removes the member
        self.refused(lambda: r.resolve(OP_ID, NOW), "no valid trust chain")

    def test_expired_subordinate_statement(self):
        *_, r = federation(lifetime=-10)
        self.refused(lambda: r.resolve(OP_ID, NOW), "expired")

    def test_max_path_length(self):
        federation(constraints={"max_path_length": 0})[-1].resolve(OP_ID, NOW)   # leaf directly below: allowed
        ta, inter, op, cert, d, _ = federation(constraints={"max_path_length": 0})
        sub_int = Entity("https://sub.int.example", {"federation_entity": {}}, authority_hints=[INT_ID])
        inter.register(sub_int)
        leaf = Entity("https://deep.example", OP_META, authority_hints=[sub_int.id])
        sub_int.register(leaf)
        d.update({sub_int.id: sub_int, leaf.id: leaf})
        self.refused(lambda: Resolver({TA_ID: ta.jwks()}, d).resolve(leaf.id, NOW), "max_path_length")

    def test_policy_violation_one_of(self):
        pol = {"openid_provider": {"id_token_signing_alg_values_supported": {"one_of": ["PS256", "ES256"]}}}
        meta = {"openid_provider": {**OP_META["openid_provider"], "id_token_signing_alg_values_supported": "RS256"}}
        *_, r = federation(int_policy=pol, op_meta=meta)
        self.refused(lambda: r.resolve(OP_ID, NOW), "not one of")

    def test_policy_conflict_between_levels(self):
        ta_pol = {"openid_provider": {"require_pushed_authorization_requests": {"value": False}}}
        *_, r = federation(ta_policy=ta_pol)
        self.refused(lambda: r.resolve(OP_ID, NOW), "policy conflict")

    def test_essential_parameter_missing(self):
        pol = {"openid_provider": {"jwks_uri": {"essential": True}}}
        *_, r = federation(int_policy=pol)
        self.refused(lambda: r.resolve(OP_ID, NOW), "essential")


class TrustMarks(unittest.TestCase):
    def test_trust_mark_from_authorised_issuer(self):
        ta, inter, op, cert, d, r = federation()
        op.trust_marks.append(cert.issue_trust_mark(OP_ID, "https://finance-federation.example/tm/fapi2", NOW))
        self.assertEqual(r.resolve(OP_ID, NOW)["trust_marks"], ["https://finance-federation.example/tm/fapi2"])

    def test_trust_mark_from_unauthorised_issuer_or_expired_is_ignored(self):
        ta, inter, op, cert, d, r = federation()
        op.trust_marks.append(inter.issue_trust_mark(OP_ID, "https://finance-federation.example/tm/fapi2", NOW))
        op.trust_marks.append(cert.issue_trust_mark(OP_ID, "https://finance-federation.example/tm/fapi2", NOW, lifetime=-5))
        op.trust_marks.append(cert.issue_trust_mark(RP_ID, "https://finance-federation.example/tm/fapi2", NOW))  # for another entity
        self.assertEqual(r.resolve(OP_ID, NOW)["trust_marks"], [])


if __name__ == "__main__":
    unittest.main()
