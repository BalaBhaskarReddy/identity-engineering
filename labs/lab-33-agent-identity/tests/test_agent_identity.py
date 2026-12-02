"""Lab 33 tests: agent registration, attestation-gated SVIDs and lifecycle. Each refusal asserts its reason."""
import sys
import time
import unittest
from pathlib import Path

import jwt
from cryptography import x509
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from agent_registry import TD, AgentError, AgentRegistry, sm  # noqa: E402

DIGEST = "sha256:" + "a1" * 32                      # illustrative image digest
GOOD = {"k8s:ns:agents", "k8s:sa:assistant", f"container:image_digest:{DIGEST}"}


def csr():
    key = ec.generate_private_key(ec.SECP256R1())
    return x509.CertificateSigningRequestBuilder().subject_name(x509.Name([])).sign(key, hashes.SHA256())


class AgentIdentity(unittest.TestCase):
    def setUp(self):
        self.server = sm.SpireServer(TD)
        node_id, _ = self.server.attest_agent(self.server.create_join_token(), csr())
        self.reg = AgentRegistry(self.server, node_id, {"u-owner-17", "u-platsec-2"})
        self.reg.register("assistant", "u-owner-17", "customer support assistant", {"get_balance", "pay_bill"}, DIGEST, "high")

    def test_owner_must_be_a_workforce_identity(self):
        with self.assertRaisesRegex(AgentError, "active workforce identity"):
            self.reg.register("rogue", "spiffe://prod.enterprise-one.example/agent/other", "x", {"t"}, DIGEST)

    def test_capabilities_required(self):
        with self.assertRaisesRegex(AgentError, "without declared capabilities"):
            self.reg.register("empty", "u-owner-17", "x", set(), DIGEST)

    def test_unapproved_agent_gets_no_svid_and_owner_cannot_self_approve(self):
        with self.assertRaisesRegex(AgentError, "not registered and active"):
            self.reg.x509_svid("assistant", GOOD, csr())
        with self.assertRaisesRegex(AgentError, "cannot approve their own agent"):
            self.reg.approve("assistant", "u-owner-17")

    def test_svid_for_attested_agent(self):
        self.reg.approve("assistant", "u-platsec-2")
        cert = self.reg.x509_svid("assistant", GOOD, csr())
        uris = cert.extensions.get_extension_for_class(x509.SubjectAlternativeName).value.get_values_for_type(
            x509.UniformResourceIdentifier)
        self.assertEqual(uris, [f"spiffe://{TD}/agent/assistant"])
        self.assertLessEqual((cert.not_valid_after_utc - cert.not_valid_before_utc).total_seconds(), 3600 + 30)

    def test_image_mismatch_refused(self):
        self.reg.approve("assistant", "u-platsec-2")
        tampered = {"k8s:ns:agents", "k8s:sa:assistant", "container:image_digest:sha256:" + "ff" * 32}
        with self.assertRaisesRegex(AgentError, "does not match the registered image"):
            self.reg.x509_svid("assistant", tampered, csr())

    def test_jwt_svid_is_audience_bound_and_short(self):
        self.reg.approve("assistant", "u-platsec-2")
        tok = self.reg.jwt_svid("assistant", GOOD, ["https://login.enterprise-one.example"])
        c = jwt.decode(tok, self.server.jwt_key.public_key(), algorithms=["ES256"],
                       audience="https://login.enterprise-one.example", options={"verify_iat": False})
        self.assertEqual((c["sub"], c["exp"] - c["iat"]), (f"spiffe://{TD}/agent/assistant", 300))

    def test_retired_agent_cannot_obtain_credentials(self):
        self.reg.approve("assistant", "u-platsec-2")
        self.reg.retire("assistant")
        with self.assertRaisesRegex(AgentError, "not registered and active"):
            self.reg.jwt_svid("assistant", GOOD, ["aud"])
        with self.assertRaisesRegex(AgentError, "cannot go from retired to active"):
            self.reg.resume("assistant")

    def test_owner_leaving_suspends_agents(self):
        self.reg.approve("assistant", "u-platsec-2")
        self.assertEqual(self.reg.owner_left("u-owner-17"), ["assistant"])
        with self.assertRaisesRegex(AgentError, "not registered and active"):
            self.reg.x509_svid("assistant", GOOD, csr())
        self.assertFalse(self.reg.inventory()[0]["owner_active"])
        self.reg.reassign("assistant", "u-platsec-2")
        self.reg.resume("assistant")
        self.assertTrue(self.reg.x509_svid("assistant", GOOD, csr()))


if __name__ == "__main__":
    unittest.main()
