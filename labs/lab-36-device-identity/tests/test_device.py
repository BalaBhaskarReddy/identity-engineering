"""Lab 36 tests (Chapter 31A): a real software TPM (swtpm + tpm2-tools + tpm2-openssl), evidence appraisal, EST-shaped
enrollment over HTTPS, and EAP-TLS with the real FreeRADIUS server and eapol_test. Refusals assert reasons.
Tests are skipped (with the reason) when the Lab 36 packages are not installed; see README."""
import base64
import datetime as dt
import hashlib
import json
import os
import shutil
import ssl
import subprocess
import sys
import tempfile
import unittest
import urllib.error
import urllib.request

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "src"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "lab-20-ca-pki", "src"))
import ca  # noqa: E402

TOOLS = all(shutil.which(t) for t in ("swtpm", "tpm2_createek", "tpm2_checkquote", "freeradius", "eapol_test"))
if TOOLS:
    import eap  # noqa: E402
    import enroll  # noqa: E402
    from tpm_device import SoftTpmDevice  # noqa: E402
    from cryptography import x509  # noqa: E402
    from cryptography.hazmat.primitives.serialization import pkcs7  # noqa: E402

NOW = dt.datetime.now(dt.timezone.utc)
SECURE_BOOT = b"secure-boot: enabled; db: enterprise-one-uefi-ca (illustrative event)"
GOLDEN_PCR7 = hashlib.sha256(b"\x00" * 32 + hashlib.sha256(SECURE_BOOT).digest()).hexdigest()


@unittest.skipUnless(TOOLS, "Lab 36 needs swtpm, tpm2-tools, tpm2-openssl, freeradius and eapol_test (make tools with IE_LAB36=1)")
class Lab36(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="lab36-")
        cls.root = ca.make_root("Enterprise One Lab Root CA", NOW)
        cls.devca = ca.make_intermediate(cls.root, "Enterprise One Lab Device CA", NOW)
        cls.root_pem = ca.write_pem(f"{cls.tmp}/root.pem", cls.root.cert)
        k = ca.new_key()
        srv = ca.sign_csr(cls.devca, ca.make_csr(k, "est.enterprise-one.test", dns=["est.enterprise-one.test"]), "server", NOW, 30)
        cls.srv_pem, cls.srv_key = f"{cls.tmp}/srv.pem", ca.write_pem(f"{cls.tmp}/srv.key", k)
        with open(cls.srv_pem, "wb") as f:
            f.write(srv.public_bytes(ca.serialization.Encoding.PEM) + cls.devca.pem())
        cls.verifier = enroll.Verifier(GOLDEN_PCR7, cls.tmp)
        cls.est = enroll.EnrollmentService(cls.verifier, cls.devca, cls.srv_pem, cls.srv_key)
        cls.ctx = ssl.create_default_context(cafile=cls.root_pem)
        cls.ctx.check_hostname = False                            # loopback lab: the name is checked by the CA test above

    @classmethod
    def tearDownClass(cls):
        cls.est.close()

    def device(self, serial="LAPTOP-0001", register=True, boot=SECURE_BOOT):
        d = SoftTpmDevice(serial)
        self.addCleanup(d.close)
        pub = d.provision()
        if register:
            self.verifier.registered[serial] = pub["ek_pem"]
        d.measure(7, boot)
        return d, pub

    def post(self, path, payload, auth=None, raw=False):
        req = urllib.request.Request(f"https://127.0.0.1:{self.est.port}{path}",
                                     data=payload if raw else json.dumps(payload).encode(), method="POST")
        if auth:
            req.add_header("Authorization", "Basic " + base64.b64encode(auth.encode()).decode())
        try:
            with urllib.request.urlopen(req, context=self.ctx) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            return e.code, e.read()

    def attest(self, d, pub, tamper=None):
        st, body = self.post("/attest/challenge", {"serial": d.serial, "ak_public_hex": pub["ak_public"], "ak_pem": pub["ak_pem"]})
        self.assertEqual(st, 200, body)
        ch = json.loads(body)
        device_key = d.create_device_key()
        evidence = {"sid": ch["session"], "activated_hex": d.activate_credential(bytes.fromhex(ch["credential"])).hex(),
                    "quote": d.quote(ch["nonce"]), "certify": d.certify_device_key(), "device_key_public_hex": device_key.hex()}
        if tamper:
            tamper(evidence, ch)
        return self.post("/attest/evidence", evidence)

    def enroll(self, d, code):
        csr_der = subprocess.run(["openssl", "req", "-in", d.p("device.csr"), "-outform", "DER"], capture_output=True).stdout
        return self.post("/.well-known/est/simpleenroll", base64.b64encode(csr_der), auth=f"{d.serial}:{code}", raw=True)

    def test_full_attested_enrollment_issues_device_certificate(self):
        d, pub = self.device()
        st, body = self.attest(d, pub)
        self.assertEqual(st, 200, body)
        d.csr()
        code = json.loads(body)["enrollment_code"]
        st, p7 = self.enroll(d, code)
        self.assertEqual(st, 200, p7)
        cert = pkcs7.load_der_pkcs7_certificates(base64.b64decode(p7))[0]
        self.assertEqual(cert.extensions.get_extension_for_class(x509.SubjectAlternativeName).value
                         .get_values_for_type(x509.UniformResourceIdentifier), ["urn:enterprise-one:device:LAPTOP-0001"])
        ca.validate_chain(cert, [self.devca.cert], [self.root.cert], NOW, "client")
        # the certified key is the TPM key: a signature made inside the TPM verifies with the certificate
        sig = d.sign_with_device_key(b"challenge")
        cert.public_key().verify(sig, b"challenge", ca.ec.ECDSA(ca.hashes.SHA256()))
        # the enrollment code is single use
        st, body = self.enroll(d, code)
        self.assertEqual((st, json.loads(body)["error"]), (401, "unknown, used or foreign enrollment code"))

    def test_cacerts_returns_pkcs7(self):
        with urllib.request.urlopen(f"https://127.0.0.1:{self.est.port}/.well-known/est/cacerts", context=self.ctx) as r:
            certs = pkcs7.load_der_pkcs7_certificates(base64.b64decode(r.read()))
        self.assertEqual(certs[0].subject, self.devca.cert.subject)

    def test_unregistered_device_refused(self):
        d, pub = self.device("ROGUE-9999", register=False)
        st, body = self.post("/attest/challenge", {"serial": d.serial, "ak_public_hex": pub["ak_public"], "ak_pem": pub["ak_pem"]})
        self.assertEqual((st, json.loads(body)["error"]), (403, "device is not registered"))

    def test_ak_from_another_tpm_cannot_activate_credential(self):
        d, pub = self.device("LAPTOP-0002")
        other = SoftTpmDevice("CLONE")                        # attacker presents an AK from a TPM it controls
        self.addCleanup(other.close)
        other_pub = other.provision()
        st, body = self.post("/attest/challenge", {"serial": d.serial, "ak_public_hex": other_pub["ak_public"], "ak_pem": other_pub["ak_pem"]})
        ch = json.loads(body)
        with self.assertRaisesRegex(RuntimeError, "tpm2_activatecredential failed"):
            other.activate_credential(bytes.fromhex(ch["credential"]))   # bound to the registered EK, not the clone's

    def test_replayed_nonce_and_tampered_quote_rejected(self):
        d, pub = self.device("LAPTOP-0003")
        st, body = self.attest(d, pub, tamper=lambda ev, ch: ev.update(quote=d.quote("00" * 16)))
        self.assertEqual((st, json.loads(body)["error"]), (403, "quote verification failed (signature, nonce or PCR digest)"))

    def test_wrong_boot_state_rejected(self):
        d, pub = self.device("LAPTOP-0004", boot=b"secure-boot: disabled (illustrative event)")
        st, body = self.attest(d, pub)
        self.assertEqual((st, json.loads(body)["error"]), (403, "PCR 7 does not match the approved Secure Boot state"))

    def test_certify_of_another_key_rejected(self):
        d, pub = self.device("LAPTOP-0005")

        def swap(ev, ch):
            # same TPM, a second key that the AK did not certify
            d.tpm("tpm2_create", "-C", d.p("prim.ctx"), "-G", "ecc256:ecdsa", "-u", d.p("k2.pub"), "-r", d.p("k2.priv"))
            ev["device_key_public_hex"] = open(d.p("k2.pub"), "rb").read().hex()
        st, body = self.attest(d, pub, tamper=swap)
        self.assertEqual((st, json.loads(body)["error"]), (403, "AK certified a different key"))

    def test_enrollment_requires_code_and_attested_key(self):
        d, pub = self.device("LAPTOP-0006")
        st, body = self.post("/.well-known/est/simpleenroll", b"AAAA", raw=True)
        self.assertEqual(st, 401)
        st, body = self.attest(d, pub)                             # attest the TPM key ...
        code = json.loads(body)["enrollment_code"]
        sw = ca.new_key()                                          # ... then submit a CSR for a software key
        csr = ca.make_csr(sw, d.serial, uris=["urn:x"]).public_bytes(ca.serialization.Encoding.DER)
        st, body = self.post("/.well-known/est/simpleenroll", base64.b64encode(csr), auth=f"{d.serial}:{code}", raw=True)
        self.assertEqual((st, json.loads(body)["error"]), (400, "CSR key is not the attested TPM-resident key"))


@unittest.skipUnless(TOOLS, "Lab 36 needs freeradius and eapol_test")
@unittest.skipUnless(os.access("/etc/freeradius/3.0", os.R_OK | os.X_OK),
                     "cannot read /etc/freeradius/3.0: run as root, or join the freerad group once "
                     "(sudo usermod -aG freerad $USER, then open a new shell) — see README")
class Lab36EapTls(unittest.TestCase):
    """802.1X EAP-TLS against real FreeRADIUS. The supplicant uses a software-held device key (labelled deviation:
    wpa_supplicant 2.10 reaches TPM keys only through the legacy tpm2tss engine, which failed here; see README)."""

    @classmethod
    def setUpClass(cls):
        w = cls.w = tempfile.mkdtemp(prefix="lab36-eap-")
        cls.root = ca.make_root("Enterprise One Lab Root CA", NOW)
        cls.devca = ca.make_intermediate(cls.root, "Enterprise One Lab Device CA", NOW)
        sk = ca.new_key()
        scert = ca.sign_csr(cls.devca, ca.make_csr(sk, "radius.enterprise-one.test", dns=["radius.enterprise-one.test"]), "server", NOW, 30)
        with open(f"{w}/server.pem", "wb") as f:
            f.write(scert.public_bytes(ca.serialization.Encoding.PEM) + cls.devca.pem())
        ca.write_pem(f"{w}/server.key", sk)
        with open(f"{w}/ca.pem", "wb") as f:
            f.write(cls.root.pem() + cls.devca.pem())
        os.makedirs(f"{w}/cadir")
        ca.write_pem(f"{w}/cadir/root.pem", cls.root.cert)
        ca.write_pem(f"{w}/cadir/devca.pem", cls.devca.cert)
        cls.good = cls.device("LAPTOP-0101")
        cls.revoked = cls.device("LAPTOP-0102")
        ca.revoke(cls.devca, cls.revoked[2], NOW)
        ca.write_pem(f"{w}/cadir/devca.crl.pem", ca.issue_crl(cls.devca, NOW))
        ca.write_pem(f"{w}/cadir/root.crl.pem", ca.issue_crl(cls.root, NOW))
        subprocess.run(["openssl", "rehash", f"{w}/cadir"], check=True)
        cls.port = 18121
        cls.secret = eap.configure(f"{w}/conf", f"{w}/server.pem", f"{w}/server.key", f"{w}/ca.pem", f"{w}/cadir",
                                   check_crl=True, base_port=cls.port)
        cls.radius = eap.Radius(f"{w}/conf", cls.port)

    @classmethod
    def tearDownClass(cls):
        cls.radius.stop()

    @classmethod
    def device(cls, serial, issuer=None):
        k = ca.new_key()
        cert = enroll.issue_device_certificate(issuer or cls.devca, serial, k.public_key(), NOW)
        return ca.write_pem(f"{cls.w}/{serial}.pem", cert), ca.write_pem(f"{cls.w}/{serial}.key", k), cert

    def run_eap(self, identity, dev):
        return eap.eapol(self.w, identity, f"{self.w}/ca.pem", dev[0], dev[1], self.secret, self.port)

    def test_valid_device_certificate_is_accepted(self):
        ok, out = self.run_eap("LAPTOP-0101", self.good)
        self.assertTrue(ok, out[-800:])

    def test_identity_must_match_certificate(self):
        ok, out = self.run_eap("LAPTOP-0999", self.good)
        self.assertFalse(ok)
        self.assertIn("EAP-Failure", out)

    def test_revoked_device_rejected_by_crl(self):
        ok, out = self.run_eap("LAPTOP-0102", self.revoked)
        self.assertFalse(ok)
        self.assertIn("certificate revoked", open(self.radius.log).read())

    def test_certificate_from_unknown_ca_rejected(self):
        rogue_root = ca.make_root("Rogue Root", NOW)
        rogue = self.device("LAPTOP-0103", issuer=ca.make_intermediate(rogue_root, "Rogue Device CA", NOW))
        ok, out = self.run_eap("LAPTOP-0103", rogue)
        self.assertFalse(ok)
        self.assertIn("unable to get local issuer certificate", open(self.radius.log).read())


if __name__ == "__main__":
    unittest.main()
