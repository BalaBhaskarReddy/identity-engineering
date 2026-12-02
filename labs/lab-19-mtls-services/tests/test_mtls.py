"""Lab 19 tests (Chapter 31): mutual TLS 1.3 on real sockets with Lab 20 certificates. Refusals assert reasons."""
import datetime as dt
import os
import ssl
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "src"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "lab-20-ca-pki", "src"))
import ca  # noqa: E402
import mtls  # noqa: E402

NOW = dt.datetime.now(dt.timezone.utc)
LEDGER, PAYMENTS = "ledger.enterprise-one.test", "payments.enterprise-one.test"


def last(svc):
    """The server logs from its own thread; wait briefly for the entry about the connection just attempted."""
    for _ in range(200):
        if svc.log:
            return svc.log[-1]
        time.sleep(0.01)
    raise AssertionError("server recorded nothing")


class Lab19(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="lab19-")
        cls.p = ca.pki(NOW, cls.tmp)
        cls.bundle = f"{cls.tmp}/bundle.pem"
        with open(cls.bundle, "wb") as f:                      # trust anchor plus issuing CA for chain building
            f.write(cls.p["root"].pem() + cls.p["issuing"].pem())

    def issue(self, name, profile, days=7, issuer=None, not_before=None):
        key = ca.new_key()
        cert = ca.sign_csr(issuer or self.p["issuing"], ca.make_csr(key, name, dns=[name]), profile, NOW, days,
                           not_before=not_before)
        return ca.write_pem(f"{self.tmp}/{name}-{profile}.pem", cert), ca.write_pem(f"{self.tmp}/{name}-{profile}.key", key), cert

    def service(self, crl_pem=None):
        cert, key, _ = self.issue(LEDGER, "server", 30)
        svc = mtls.MtlsService(mtls.server_context(cert, key, self.bundle, crl_pem), {"post-entry": {PAYMENTS}})
        self.addCleanup(svc.close)
        return svc

    def test_mutual_authentication_and_authorization(self):
        svc = self.service()
        cert, key, _ = self.issue(PAYMENTS, "client")
        self.assertEqual(mtls.call(mtls.client_context(self.bundle, cert, key), svc.port, LEDGER, "post-entry"), "OK post-entry")
        self.assertEqual(last(svc), (PAYMENTS, "post-entry", True))

    def test_authenticated_but_not_authorized(self):
        svc = self.service()
        cert, key, _ = self.issue("reporting.enterprise-one.test", "client")
        reply = mtls.call(mtls.client_context(self.bundle, cert, key), svc.port, LEDGER, "post-entry")
        self.assertEqual(reply, "DENY not authorized for post-entry")   # TLS succeeded; policy said no

    def test_no_client_certificate_refused(self):
        svc = self.service()
        with self.assertRaises((ssl.SSLError, ConnectionError, OSError)):
            mtls.call(mtls.client_context(self.bundle), svc.port, LEDGER, "post-entry")
        self.assertEqual(last(svc)[0], "<handshake failed>")
        self.assertIn("CERTIFICATE", last(svc)[2].upper())

    def test_certificate_from_untrusted_ca_refused(self):
        svc = self.service()
        rogue_root = ca.make_root("Rogue Root", NOW)
        rogue = ca.make_intermediate(rogue_root, "Rogue Issuing", NOW)
        cert, key, _ = self.issue(PAYMENTS, "client", issuer=rogue)
        with self.assertRaises((ssl.SSLError, ConnectionError, OSError)):
            mtls.call(mtls.client_context(self.bundle, cert, key), svc.port, LEDGER, "post-entry")
        self.assertIn("unable to get local issuer certificate", last(svc)[2].lower())

    def test_server_only_certificate_cannot_authenticate_a_client(self):
        svc = self.service()
        cert, key, _ = self.issue(PAYMENTS, "server")          # EKU serverAuth only
        with self.assertRaises((ssl.SSLError, ConnectionError, OSError)):
            mtls.call(mtls.client_context(self.bundle, cert, key), svc.port, LEDGER, "post-entry")
        self.assertIn("unsuitable certificate purpose", last(svc)[2].lower())

    def test_expired_client_certificate_refused(self):
        svc = self.service()
        cert, key, _ = self.issue(PAYMENTS, "client", days=1, not_before=NOW - dt.timedelta(days=2))
        with self.assertRaises((ssl.SSLError, ConnectionError, OSError)):
            mtls.call(mtls.client_context(self.bundle, cert, key), svc.port, LEDGER, "post-entry")
        self.assertIn("expired", last(svc)[2].lower())

    def test_revoked_client_certificate_refused_with_crl(self):
        cert, key, c = self.issue(PAYMENTS, "client")
        ca.revoke(self.p["issuing"], c, NOW)
        crl = ca.write_pem(f"{self.tmp}/issuing.crl.pem", ca.issue_crl(self.p["issuing"], NOW))
        svc = self.service(crl_pem=crl)
        with self.assertRaises((ssl.SSLError, ConnectionError, OSError)):
            mtls.call(mtls.client_context(self.bundle, cert, key), svc.port, LEDGER, "post-entry")
        self.assertIn("revoked", last(svc)[2].lower())

    def test_client_verifies_server_name(self):
        svc = self.service()
        cert, key, _ = self.issue(PAYMENTS, "client")
        with self.assertRaisesRegex(ssl.SSLCertVerificationError, "mismatch|match"):
            mtls.call(mtls.client_context(self.bundle, cert, key), svc.port, "accounts.enterprise-one.test", "post-entry")

    def test_tls12_client_refused_by_tls13_only_server(self):
        svc = self.service()
        cert, key, _ = self.issue(PAYMENTS, "client")
        with self.assertRaises(ssl.SSLError):
            mtls.call(mtls.client_context(self.bundle, cert, key, max_version=ssl.TLSVersion.TLSv1_2), svc.port, LEDGER, "x")

    def test_certificate_thumbprint_for_bound_tokens(self):
        _, _, c = self.issue(PAYMENTS, "client")
        t = ca.x5t_s256(c)
        self.assertEqual(len(t), 43)                           # base64url SHA-256, no padding (RFC 8705 cnf)
        self.assertNotIn("=", t)


if __name__ == "__main__":
    unittest.main()
