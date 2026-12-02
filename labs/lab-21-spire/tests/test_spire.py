"""Lab 21 tests (Chapter 32): node and workload attestation, X.509- and JWT-SVIDs validated with py-spiffe,
authorization of agents, rotation, bundles and federation. Refusals assert reasons."""
import json
import os
import subprocess
import sys
import tempfile
import unittest

from spiffe import JwtBundle, JwtSvid, TrustDomain, X509Svid

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import spire_model as sm  # noqa: E402

TD = "prod.enterprise-one.example"
LEDGER = f"spiffe://{TD}/ns/payments/sa/ledger"


class Clock:
    def __init__(self):
        self.t = 1_800_000_000.0

    def __call__(self):
        return self.t


class Lab21(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="lab21-")
        os.chmod(self.dir, 0o755)
        self.clock = Clock()
        self.server = sm.SpireServer(TD, clock=self.clock)
        self.sock = f"{self.dir}/agent.sock"
        self.agent = sm.SpireAgent(self.server, self.server.create_join_token(), self.sock, clock=self.clock)
        self.addCleanup(self.agent.close)
        self.entry = self.server.create_entry(LEDGER, self.agent.agent_id, {f"unix:uid:{os.getuid()}"}, x509_ttl=3600)

    def test_join_token_is_single_use_and_expires(self):
        token = self.server.create_join_token(ttl=600)
        self.server.attest_agent(token, sm._csr(sm.ec.generate_private_key(sm.ec.SECP256R1())))
        with self.assertRaisesRegex(sm.Refused, "unknown or already used"):
            self.server.attest_agent(token, sm._csr(sm.ec.generate_private_key(sm.ec.SECP256R1())))
        old = self.server.create_join_token(ttl=600)
        self.clock.t += 601
        with self.assertRaisesRegex(sm.Refused, "expired"):
            self.server.attest_agent(old, sm._csr(sm.ec.generate_private_key(sm.ec.SECP256R1())))
        self.assertTrue(self.agent.agent_id.startswith(f"spiffe://{TD}/spire/agent/join_token/"))

    def test_attested_workload_receives_x509_svid_valid_per_py_spiffe(self):
        r = sm.workload_call(self.sock, "FetchX509SVID")
        svid = X509Svid.parse(r["svids"][0]["x509_svid"].encode(), r["svids"][0]["x509_svid_key"].encode())
        self.assertEqual(str(svid.spiffe_id), LEDGER)
        self.assertEqual(svid.leaf.issuer, self.server.ca_cert.subject)
        svid.leaf.verify_directly_issued_by(self.server.ca_cert)

    @unittest.skipUnless(os.geteuid() == 0, "switching to another UID needs root: run `make test-other-uid` (uses sudo)")
    def test_kernel_attestation_denies_other_uid(self):
        code = ("import json,socket;s=socket.socket(socket.AF_UNIX);s.connect(%r);"
                "s.sendall(b'{\"method\":\"FetchX509SVID\",\"metadata\":{\"workload.spiffe.io\":\"true\"}}\\n');"
                "print(s.makefile().readline())") % self.sock

        def drop():
            os.setgid(65534)
            os.setuid(65534)
        # The client needs only the standard library, so run the base interpreter: a venv under a 0750 home directory
        # (Ubuntu 24.04's default) is not reachable by uid 65534.
        base = getattr(sys, "_base_executable", None) or os.path.realpath(sys.executable)
        out = subprocess.run([base, "-I", "-c", code], capture_output=True, text=True, preexec_fn=drop, timeout=10)
        reply = json.loads(out.stdout)
        self.assertEqual(reply["error"], "PermissionDenied")    # uid 65534 matches no entry's selectors

    def test_missing_security_header_rejected(self):
        r = sm.workload_call(self.sock, "FetchX509SVID", header=False)
        self.assertEqual(r["error"], "InvalidArgument")
        self.assertIn("workload.spiffe.io", r["message"])

    def test_jwt_svid_validated_with_audience(self):
        r = sm.workload_call(self.sock, "FetchJWTSVID", audience=[f"spiffe://{TD}/ns/core/sa/accounts"])
        token = r["svids"][0]["svid"]
        bundles = sm.workload_call(self.sock, "FetchJWTBundles")["bundles"][TD]
        bundle = JwtBundle.parse(TrustDomain(TD), json.dumps(bundles).encode())
        svid = JwtSvid.parse_and_validate(token, bundle, {f"spiffe://{TD}/ns/core/sa/accounts"})
        self.assertEqual(str(svid.spiffe_id), LEDGER)
        with self.assertRaises(Exception) as ctx:
            JwtSvid.parse_and_validate(token, bundle, {f"spiffe://{TD}/ns/core/sa/reporting"})
        self.assertIn("audience", str(ctx.exception).lower())
        with self.assertRaisesRegex(sm.Refused, "require an audience"):
            self.server.sign_jwt_svid(self.agent.agent_id, self.entry.entry_id, [])

    def test_agent_cannot_obtain_svid_for_entry_it_does_not_parent(self):
        other_agent = sm.SpireAgent(self.server, self.server.create_join_token(), f"{self.dir}/other.sock", clock=self.clock)
        self.addCleanup(other_agent.close)
        with self.assertRaisesRegex(sm.Refused, "not authorized for this entry"):
            self.server.sign_x509_svid(other_agent.agent_id, self.entry.entry_id, sm._csr(other_agent.key))

    def test_entries_limited_to_own_trust_domain(self):
        with self.assertRaisesRegex(sm.Refused, "this server's trust domain"):
            self.server.create_entry("spiffe://partner.example/ns/x/sa/y", self.agent.agent_id, {"unix:uid:0"})

    def test_rotation_at_half_ttl_with_new_key(self):
        a = sm.workload_call(self.sock, "FetchX509SVID")["svids"][0]
        self.clock.t += 1000
        b = sm.workload_call(self.sock, "FetchX509SVID")["svids"][0]
        self.assertEqual(a["x509_svid"], b["x509_svid"])
        self.clock.t += 900                                    # 1,900 s > half of 3,600 s
        c = sm.workload_call(self.sock, "FetchX509SVID")["svids"][0]
        self.assertNotEqual(a["x509_svid"], c["x509_svid"])
        self.assertNotEqual(a["x509_svid_key"], c["x509_svid_key"])
        self.assertEqual(self.agent.events[-1], ("rotated", LEDGER))

    def test_svid_with_two_uri_sans_rejected_by_py_spiffe(self):
        key = sm.ec.generate_private_key(sm.ec.SECP256R1())
        bad = self.server._sign(LEDGER, key.public_key(), 600, extra_uris=(f"spiffe://{TD}/ns/payments/sa/admin",))
        key_pem = key.private_bytes(sm.serialization.Encoding.PEM, sm.serialization.PrivateFormat.PKCS8,
                                    sm.serialization.NoEncryption())
        with self.assertRaises(Exception) as ctx:
            X509Svid.parse(sm.pem(bad).encode(), key_pem)
        self.assertIn("uri", str(ctx.exception).lower())

    def test_bundle_format(self):
        keys = self.server.bundle()["keys"]
        x5 = [k for k in keys if k["use"] == "x509-svid"]
        jw = [k for k in keys if k["use"] == "jwt-svid"]
        self.assertTrue(x5 and "kid" not in x5[0] and len(x5[0]["x5c"]) == 1)
        self.assertTrue(jw and jw[0]["kid"])

    def test_federation_delivers_partner_bundle_only_to_federated_entries(self):
        partner = sm.SpireServer("partner-bank.example", clock=self.clock)
        self.server.set_federated_bundle("partner-bank.example", partner.bundle())
        r = sm.workload_call(self.sock, "FetchX509SVID")
        self.assertEqual(r["federated_bundles"], {})            # ledger entry does not federate
        self.server.create_entry(f"spiffe://{TD}/ns/payments/sa/partner-gw", self.agent.agent_id,
                                 {f"unix:gid:{os.getgid()}"}, federates_with=("partner-bank.example",))
        r = sm.workload_call(self.sock, "FetchX509SVID")
        roots = [sm.x509.load_pem_x509_certificate(p.encode()) for p in r["federated_bundles"]["partner-bank.example"]]
        pk = sm.ec.generate_private_key(sm.ec.SECP256R1())
        partner_svid = partner._sign("spiffe://partner-bank.example/payments-api", pk.public_key(), 600)
        partner_svid.verify_directly_issued_by(roots[0])        # a partner SVID verifies with the federated bundle
        with self.assertRaises(Exception):
            partner_svid.verify_directly_issued_by(self.server.ca_cert)
        with self.assertRaisesRegex(sm.Refused, "itself"):
            self.server.set_federated_bundle(TD, partner.bundle())


if __name__ == "__main__":
    unittest.main()
