"""Lab 32 tests: DID resolution (part A, Chapter 49) and SD-JWT VC issuance, presentation, status (Chapter 50)."""
import sys
import time
import unittest
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric import ec, ed25519
from jwcrypto.jwk import JWK

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import did  # noqa: E402
from vc import Issuer, VCError, Verifier, Wallet, b64u, claim_at, issuer_signature, status_of, MISSING  # noqa: E402

E1 = "https://credentials.enterprise-one.example"
VCT = "https://credentials.enterprise-one.example/vct/account-holder"
VERIFIER = "x509_san_dns:verify.partner.example"     # illustrative client_id with an OpenID4VP prefix
NOW = time.time()


class DidResolution(unittest.TestCase):
    def test_did_key_round_trip_ed25519_and_p256(self):
        for key in (ed25519.Ed25519PrivateKey.generate().public_key(), ec.generate_private_key(ec.SECP256R1()).public_key()):
            d = did.did_key(key)
            doc = did.resolve_key(d)
            vm = doc["assertionMethod"][0]
            self.assertEqual(doc["id"], d)
            self.assertEqual(did.assertion_key(doc, vm).public_bytes_raw() if hasattr(key, "public_bytes_raw") else
                             did.assertion_key(doc, vm).public_numbers(), key.public_bytes_raw() if hasattr(key, "public_bytes_raw") else key.public_numbers())
        self.assertTrue(did.did_key(ed25519.Ed25519PrivateKey.generate().public_key()).startswith("did:key:z6Mk"))
        self.assertTrue(did.did_key(ec.generate_private_key(ec.SECP256R1()).public_key()).startswith("did:key:zDn"))

    def test_did_web_url_transformation(self):
        self.assertEqual(did.did_web_url("did:web:issuer.example"), "https://issuer.example/.well-known/did.json")
        self.assertEqual(did.did_web_url("did:web:issuer.example:users:ana"), "https://issuer.example/users/ana/did.json")
        self.assertEqual(did.did_web_url("did:web:issuer.example%3A8443"), "https://issuer.example:8443/.well-known/did.json")

    def test_did_web_document_must_match_the_did(self):
        web = {"https://issuer.example/.well-known/did.json": {"id": "did:web:attacker.example"}}
        with self.assertRaisesRegex(did.ResolutionError, "id does not match"):
            did.resolve_web("did:web:issuer.example", web)

    def test_only_assertion_method_keys_sign_credentials(self):
        key = ec.generate_private_key(ec.SECP256R1()).public_key()
        doc = {"id": "did:web:issuer.example", "assertionMethod": [], "authentication": ["did:web:issuer.example#k1"],
               "_keys": {"did:web:issuer.example#k1": key}}
        with self.assertRaisesRegex(did.ResolutionError, "not authorized for assertionMethod"):
            did.assertion_key(doc, "did:web:issuer.example#k1")


class Credentials(unittest.TestCase):
    def setUp(self):
        self.issuer = Issuer(E1, VCT)
        self.wallet = Wallet()
        self.lists = {}
        self.verifier = Verifier(VERIFIER, {E1: self.issuer.key}, lambda uri: self.lists[uri])

    def issue(self, batch=1):
        offer = self.issuer.offer({"given_name": "Ana", "family_name": "Ribeiro", "birthdate": "1990-04-02",
                                   "age_over_18": True, "account_holder": True}, tx_code="493817")
        code = offer["grants"]["urn:ietf:params:oauth:grant-type:pre-authorized_code"]["pre-authorized_code"]
        at = self.issuer.token_endpoint({"grant_type": "urn:ietf:params:oauth:grant-type:pre-authorized_code",
                                         "pre-authorized_code": code, "tx_code": "493817"})["access_token"]
        n = self.issuer.nonce_endpoint()["c_nonce"]
        resp = self.issuer.credential_endpoint(at, {"credential_configuration_id": "E1AccountHolder",
                                                    "proofs": {"jwt": [self.wallet.proof(self.issuer.id, n, NOW)]}}, NOW, batch=batch)
        self.wallet.store(resp)
        self.lists[self.issuer.status.uri] = self.issuer.status.token(self.issuer.key, self.issuer.id, NOW)
        return resp

    def test_wrong_tx_code_refused(self):
        offer = self.issuer.offer({"given_name": "Ana"}, tx_code="111111")
        code = offer["grants"]["urn:ietf:params:oauth:grant-type:pre-authorized_code"]["pre-authorized_code"]
        with self.assertRaisesRegex(VCError, "wrong tx_code"):
            self.issuer.token_endpoint({"grant_type": "urn:ietf:params:oauth:grant-type:pre-authorized_code",
                                        "pre-authorized_code": code, "tx_code": "000000"})

    def test_proof_nonce_is_single_use(self):
        offer = self.issuer.offer({"given_name": "Ana"}, tx_code="1")
        code = offer["grants"]["urn:ietf:params:oauth:grant-type:pre-authorized_code"]["pre-authorized_code"]
        at = self.issuer.token_endpoint({"grant_type": "urn:ietf:params:oauth:grant-type:pre-authorized_code",
                                         "pre-authorized_code": code, "tx_code": "1"})["access_token"]
        proof = self.wallet.proof(E1, self.issuer.nonce_endpoint()["c_nonce"], NOW)
        self.issuer.credential_endpoint(at, {"proofs": {"jwt": [proof]}}, NOW)
        with self.assertRaisesRegex(VCError, "replayed c_nonce"):
            self.issuer.credential_endpoint(at, {"proofs": {"jwt": [proof]}}, NOW)

    def test_selective_disclosure_reveals_only_requested_claims(self):
        self.issue()
        req = self.verifier.request(VCT, ["age_over_18", "account_holder"])
        resp = self.wallet.present(req)
        self.assertNotIn("Ribeiro", str(resp))                     # undisclosed claims never leave the wallet
        self.assertEqual(self.verifier.verify(resp, NOW), {"age_over_18": True, "account_holder": True})

    def test_replayed_presentation_refused(self):
        self.issue()
        req = self.verifier.request(VCT, ["age_over_18"])
        resp = self.wallet.present(req)
        self.verifier.verify(resp, NOW)
        with self.assertRaisesRegex(VCError, "replayed state"):
            self.verifier.verify(resp, NOW)
        req2 = self.verifier.request(VCT, ["age_over_18"])          # same presentation against a new nonce
        with self.assertRaisesRegex(VCError, "presentation invalid"):
            self.verifier.verify({"vp_token": resp["vp_token"], "state": req2["state"]}, NOW)

    def test_holder_binding_requires_the_wallet_key(self):
        self.issue()
        req = self.verifier.request(VCT, ["age_over_18"])
        stolen = self.wallet.present(req, key=JWK.generate(kty="EC", crv="P-256"))   # copied credential, other key
        with self.assertRaisesRegex(VCError, "presentation invalid"):
            self.verifier.verify(stolen, NOW)

    def test_untrusted_issuer_refused(self):
        rogue = Issuer("https://credentials.rogue.example", VCT)
        self.issuer = rogue
        self.issue()
        with self.assertRaisesRegex(VCError, "not on the trust list"):
            self.verifier.verify(self.wallet.present(self.verifier.request(VCT, ["age_over_18"])), NOW)

    def test_missing_requested_claim_refused(self):
        self.issue()
        req = self.verifier.request(VCT, ["age_over_18", "nationality"])
        with self.assertRaisesRegex(VCError, "not disclosed"):
            self.verifier.verify(self.wallet.present(req), NOW)

    def test_revocation_through_status_list(self):
        resp = self.issue()
        self.issuer.status.set(resp["credentials"][0]["idx"])
        self.lists[self.issuer.status.uri] = self.issuer.status.token(self.issuer.key, self.issuer.id, NOW)
        with self.assertRaisesRegex(VCError, "revoked"):
            self.verifier.verify(self.wallet.present(self.verifier.request(VCT, ["age_over_18"])), NOW)

    def test_same_credential_is_linkable_batch_is_not(self):
        self.issue()
        a = self.wallet.present(self.verifier.request(VCT, ["age_over_18"]))["vp_token"]["acct"][0]
        b = self.wallet.present(self.verifier.request(VCT, ["age_over_18"]))["vp_token"]["acct"][0]
        self.assertEqual(issuer_signature(a), issuer_signature(b))     # two verifiers can correlate the holder
        self.wallet.creds.clear()
        self.issue(batch=2)
        c = self.wallet.present(self.verifier.request(VCT, ["age_over_18"]), use=0)["vp_token"]["acct"][0]
        d = self.wallet.present(self.verifier.request(VCT, ["age_over_18"]), use=1)["vp_token"]["acct"][0]
        self.assertNotEqual(issuer_signature(c), issuer_signature(d))


class ReviewRegressions(unittest.TestCase):
    """Review of Listings 50.1 and 50.2."""

    def test_nested_claim_paths_are_followed(self):
        payload = {"age_equal_or_over": {"18": True, "21": False}, "nationalities": ["PT", "BR"]}
        self.assertIs(claim_at(payload, ["age_equal_or_over", "18"]), True)
        self.assertEqual(claim_at(payload, ["nationalities", 1]), "BR")
        self.assertIs(claim_at(payload, ["age_equal_or_over", "65"]), MISSING)   # parent present, child absent
        self.assertIs(claim_at(payload, ["nationalities", 5]), MISSING)

    def _list_token(self, key, bits, raw, uri="https://status.example/1"):
        import zlib
        import jwt as pyjwt
        pem = key.export_to_pem(private_key=True, password=None)
        return pyjwt.encode({"sub": uri, "iss": "x", "iat": int(NOW), "exp": int(NOW) + 60,
                             "status_list": {"bits": bits, "lst": b64u(zlib.compress(bytes(raw)))}},
                            pem, algorithm="ES256", headers={"typ": "statuslist+jwt"}), uri

    def test_multi_bit_status_values_and_bounds(self):
        from jwcrypto.jwk import JWK
        key = JWK.generate(kty="EC", crv="P-256")
        token, uri = self._list_token(key, 2, [0b11100100])                # indexes 0..3 hold 0, 1, 2, 3
        self.assertEqual([status_of(token, key, i, uri, NOW) for i in range(4)], [0, 1, 2, 3])
        with self.assertRaisesRegex(VCError, "outside the status list"):
            status_of(token, key, 4, uri, NOW)
        with self.assertRaisesRegex(VCError, "outside the status list"):
            status_of(token, key, -1, uri, NOW)

if __name__ == "__main__":
    unittest.main()
