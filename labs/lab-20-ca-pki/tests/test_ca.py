"""Lab 20 tests (Chapter 31): hierarchy, CSR profiles, path validation failures, CRL and OCSP.
Every negative test asserts the reason. Path validation is cross-checked with the real `openssl verify`."""
import datetime as dt
import os
import subprocess
import sys
import tempfile
import unittest

from cryptography import x509

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import ca  # noqa: E402

NOW = dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
API = "api.enterprise-one.test"


def openssl_verify(tmp, leaf, untrusted, root_pem, purpose, at=NOW, host=None, crl=None):
    leaf_p = ca.write_pem(f"{tmp}/leaf-check.pem", leaf)
    cmd = ["openssl", "verify", "-CAfile", root_pem, "-purpose", purpose, "-attime", str(int(at.timestamp()))]
    for i, u in enumerate(untrusted):
        cmd += ["-untrusted", ca.write_pem(f"{tmp}/untrusted{i}.pem", u)]
    if host:
        cmd += ["-verify_hostname", host]
    if crl is not None:
        cmd += ["-crl_check", "-CRLfile", ca.write_pem(f"{tmp}/crl.pem", crl)]
    r = subprocess.run(cmd + [leaf_p], capture_output=True, text=True)
    return r.returncode == 0, (r.stdout + r.stderr).strip()


class Lab20(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="lab20-")
        self.p = ca.pki(NOW, self.tmp)
        self.root, self.issuing = self.p["root"], self.p["issuing"]
        self.key = ca.new_key()
        self.server = ca.sign_csr(self.issuing, ca.make_csr(self.key, API, dns=[API]), "server", NOW, 30)

    def check(self, leaf, purpose="server", host=API, at=NOW, crls=(), untrusted=None, roots=None):
        untrusted = [self.issuing.cert] if untrusted is None else untrusted
        return ca.validate_chain(leaf, untrusted, roots or [self.root.cert], at, purpose, host, crls)

    def test_valid_chain_accepted_by_both_validators(self):
        chain = self.check(self.server)
        self.assertEqual([c.subject for c in chain], [self.server.subject, self.issuing.cert.subject, self.root.cert.subject])
        ok, out = openssl_verify(self.tmp, self.server, [self.issuing.cert], self.p["root_pem"], "sslserver", host=API)
        self.assertTrue(ok, out)

    def test_expired_certificate_rejected(self):
        later = NOW + dt.timedelta(days=31)
        with self.assertRaisesRegex(ValueError, "path validation failed"):
            self.check(self.server, at=later)
        ok, out = openssl_verify(self.tmp, self.server, [self.issuing.cert], self.p["root_pem"], "sslserver", at=later)
        self.assertFalse(ok)
        self.assertIn("expired", out)

    def test_client_certificate_cannot_act_as_server(self):
        client = ca.sign_csr(self.issuing, ca.make_csr(ca.new_key(), "svc", dns=["svc.enterprise-one.test"]), "client", NOW, 7)
        with self.assertRaisesRegex(ValueError, "path validation failed"):
            self.check(client, host="svc.enterprise-one.test")
        ok, out = openssl_verify(self.tmp, client, [self.issuing.cert], self.p["root_pem"], "sslserver")
        self.assertFalse(ok)
        self.assertIn("unsuitable certificate purpose", out)

    def test_name_mismatch_rejected(self):
        with self.assertRaisesRegex(ValueError, "path validation failed"):
            self.check(self.server, host="payments.enterprise-one.test")
        ok, out = openssl_verify(self.tmp, self.server, [self.issuing.cert], self.p["root_pem"], "sslserver",
                                 host="payments.enterprise-one.test")
        self.assertFalse(ok)
        self.assertIn("hostname mismatch", out)

    def test_missing_intermediate_and_untrusted_root_rejected(self):
        with self.assertRaisesRegex(ValueError, "path validation failed"):
            self.check(self.server, untrusted=[])
        other = ca.make_root("Some Other Root", NOW)
        with self.assertRaisesRegex(ValueError, "path validation failed"):
            self.check(self.server, roots=[other.cert])

    def test_path_length_constraint_enforced(self):
        rogue_sub = ca.make_intermediate(self.issuing, "Unauthorised sub-CA", NOW)   # issuing CA has pathLen 0
        leaf = ca.sign_csr(rogue_sub, ca.make_csr(ca.new_key(), API, dns=[API]), "server", NOW, 30)
        with self.assertRaisesRegex(ValueError, "path validation failed"):
            self.check(leaf, untrusted=[rogue_sub.cert, self.issuing.cert])

    def test_name_constraints_enforced(self):
        constrained = ca.make_intermediate(self.root, "Constrained CA", NOW, permitted_dns=["enterprise-one.test"])
        leaf = ca.sign_csr(constrained, ca.make_csr(ca.new_key(), "www.example.com", dns=["www.example.com"]), "server",
                           NOW, 30, allowed_dns_suffix=".example.com")         # a CA operator mistake ...
        with self.assertRaisesRegex(ValueError, "path validation failed"):  # ... caught by the relying party
            self.check(leaf, host="www.example.com", untrusted=[constrained.cert])

    def test_csr_profile_refusals(self):
        k = ca.new_key()
        with self.assertRaisesRegex(ca.IssuanceRefused, "outside the names"):
            ca.sign_csr(self.issuing, ca.make_csr(k, "x", dns=["login.example.com"]), "server", NOW, 30)
        with self.assertRaisesRegex(ca.IssuanceRefused, "exceeds the server profile maximum"):
            ca.sign_csr(self.issuing, ca.make_csr(k, API, dns=[API]), "server", NOW, 398)
        with self.assertRaisesRegex(ca.IssuanceRefused, "no subjectAltName"):
            ca.sign_csr(self.issuing, ca.make_csr(k, API), "server", NOW, 30)

    def test_requested_ca_flag_is_ignored(self):
        k = ca.new_key()
        csr = (x509.CertificateSigningRequestBuilder().subject_name(ca._name(API))
               .add_extension(x509.SubjectAlternativeName([x509.DNSName(API)]), critical=False)
               .add_extension(x509.BasicConstraints(ca=True, path_length=None), critical=True)
               .sign(k, ca.hashes.SHA256()))
        cert = ca.sign_csr(self.issuing, csr, "server", NOW, 30)
        self.assertFalse(cert.extensions.get_extension_for_class(x509.BasicConstraints).value.ca)

    def test_crl_revocation_and_staleness(self):
        crl_ok = ca.issue_crl(self.issuing, NOW)
        self.check(self.server, crls=[crl_ok])
        ca.revoke(self.issuing, self.server, NOW)
        crl = ca.issue_crl(self.issuing, NOW)
        with self.assertRaisesRegex(ValueError, "is revoked"):
            self.check(self.server, crls=[crl])
        ok, out = openssl_verify(self.tmp, self.server, [self.issuing.cert], self.p["root_pem"], "sslserver", crl=crl)
        self.assertFalse(ok)
        self.assertIn("revoked", out)
        with self.assertRaisesRegex(ValueError, "past its nextUpdate"):
            self.check(self.server, crls=[crl_ok], at=NOW + dt.timedelta(days=2))

    def test_missing_crl_soft_fails_unless_required(self):
        # Regression (review of Listing 31.1): with no CRL for an issuer the check silently passed.
        self.check(self.server)                                              # soft-fail, the default
        with self.assertRaisesRegex(ValueError, "revocation status unknown"):
            ca.validate_chain(self.server, [self.issuing.cert], [self.root.cert], NOW, "server", API, (), require_crl=True)

    def test_ocsp_good_revoked_replay_and_stale(self):
        nonce = os.urandom(16)
        resp = ca.ocsp_respond(self.issuing, ca.ocsp_request(self.server, self.issuing.cert, nonce), NOW)
        self.assertEqual(ca.check_ocsp(resp, self.server, self.issuing, nonce, NOW), "good")
        with self.assertRaisesRegex(ValueError, "nonce mismatch"):
            ca.check_ocsp(resp, self.server, self.issuing, os.urandom(16), NOW)
        with self.assertRaisesRegex(ValueError, "stale"):
            ca.check_ocsp(resp, self.server, self.issuing, nonce, NOW + dt.timedelta(hours=5))
        ca.revoke(self.issuing, self.server, NOW)
        nonce2 = os.urandom(16)
        resp2 = ca.ocsp_respond(self.issuing, ca.ocsp_request(self.server, self.issuing.cert, nonce2), NOW)
        self.assertEqual(ca.check_ocsp(resp2, self.server, self.issuing, nonce2, NOW), "revoked")
        with open(f"{self.tmp}/resp.der", "wb") as f:
            f.write(resp2)
        r = subprocess.run(["openssl", "ocsp", "-respin", f"{self.tmp}/resp.der", "-issuer", self.p["issuing_pem"], "-sha256",
                            "-cert", ca.write_pem(f"{self.tmp}/srv.pem", self.server), "-VAfile", self.p["issuing_pem"],
                            "-no_nonce"], capture_output=True, text=True)
        self.assertIn("Response verify OK", r.stdout + r.stderr)
        self.assertIn("revoked", r.stdout)


if __name__ == "__main__":
    unittest.main()
