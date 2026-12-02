"""Lab 36 — Verifier and enrollment side: TPM evidence appraisal and an EST-shaped enrollment service (Chapter 31A).

Appraisal (RATS verifier role, RFC 9334): credential activation binds the AK to the registered EK; a quote over a fresh
nonce shows PCR state; TPM2_Certify by the AK shows the device key is TPM-resident with the expected attributes.
Enrollment: RFC 7030 paths /.well-known/est/cacerts and /.well-known/est/simpleenroll over HTTPS (base64 PKCS#10 in,
base64 PKCS#7 certs-only out). Attestation is a separate, labelled teaching endpoint (/attest) that yields a one-time
enrollment code bound to the attested key: it is not part of RFC 7030. Offline TPM tools (tpm2_makecredential -T none,
tpm2_checkquote) do the TPM-format cryptography; parsing of TPM structures here is limited to what the checks need.
"""
import base64
import datetime as dt
import hashlib
import json
import os
import re
import secrets
import ssl
import struct
import subprocess
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.serialization import pkcs7

TPM_ALG_NULL, TPM_ALG_ECC = 0x0010, 0x0023
ATTR = {"fixedTPM": 0x2, "fixedParent": 0x10, "sensitiveDataOrigin": 0x20, "restricted": 0x10000, "sign": 0x40000}
TPM_ST_ATTEST_CERTIFY = 0x8017


class AppraisalFailed(Exception):
    pass


def _tpm2b(b: bytes, i: int) -> tuple[bytes, int]:
    n = struct.unpack(">H", b[i:i + 2])[0]
    return b[i + 2:i + 2 + n], i + 2 + n


def parse_public(tpm2b_public: bytes) -> dict:
    """TPM2B_PUBLIC for an ECC key -> name, attributes and the public point."""
    tpmt, _ = _tpm2b(tpm2b_public, 0)
    typ, name_alg, attrs = struct.unpack(">HHI", tpmt[:8])
    if typ != TPM_ALG_ECC or name_alg != 0x000B:
        raise AppraisalFailed("only ECC keys with SHA-256 names are accepted")
    i = 8
    _, i = _tpm2b(tpmt, i)                                           # authPolicy
    sym = struct.unpack(">H", tpmt[i:i + 2])[0]
    i += 2 if sym == TPM_ALG_NULL else 6
    scheme = struct.unpack(">H", tpmt[i:i + 2])[0]
    i += 2 if scheme == TPM_ALG_NULL else 4
    curve = struct.unpack(">H", tpmt[i:i + 2])[0]
    i += 2
    kdf = struct.unpack(">H", tpmt[i:i + 2])[0]
    i += 2 if kdf == TPM_ALG_NULL else 4
    x, i = _tpm2b(tpmt, i)
    y, i = _tpm2b(tpmt, i)
    if curve != 0x0003:
        raise AppraisalFailed("only NIST P-256 keys are accepted")
    key = ec.EllipticCurvePublicNumbers(int.from_bytes(x, "big"), int.from_bytes(y, "big"), ec.SECP256R1()).public_key()
    return {"name": struct.pack(">H", name_alg) + hashlib.sha256(tpmt).digest(), "attributes": attrs, "key": key}


def has(attrs: int, *names) -> bool:
    return all(attrs & ATTR[n] for n in names)


def parse_certify(attest: bytes) -> bytes:
    magic, typ = struct.unpack(">IH", attest[:6])
    if magic != 0xFF544347 or typ != TPM_ST_ATTEST_CERTIFY:
        raise AppraisalFailed("not a TPM-generated certify structure")
    i = 6
    _, i = _tpm2b(attest, i)                   # qualifiedSigner
    _, i = _tpm2b(attest, i)                   # extraData
    i += 17 + 8                                # clockInfo, firmwareVersion
    name, i = _tpm2b(attest, i)
    return name


class Verifier:
    """Appraises evidence from devices registered by UEM (C-31) with their EK public keys."""

    def __init__(self, golden_pcr7: str, workdir: str):
        self.golden_pcr7, self.dir = golden_pcr7.lower(), workdir
        self.registered: dict[str, str] = {}           # serial -> EK public key PEM (from manufacturing data via UEM)
        self.sessions: dict[str, dict] = {}

    def run(self, *cmd) -> subprocess.CompletedProcess:
        return subprocess.run(list(cmd), capture_output=True, text=True)

    def challenge(self, serial: str, ak_public_hex: str, ak_pem: str) -> dict:
        if serial not in self.registered:
            raise AppraisalFailed("device is not registered")
        ak = parse_public(bytes.fromhex(ak_public_hex))
        if not has(ak["attributes"], "fixedTPM", "fixedParent", "restricted", "sign"):
            raise AppraisalFailed("AK must be a restricted, fixed signing key")
        if ak["key"].public_numbers() != serialization.load_pem_public_key(ak_pem.encode()).public_numbers():
            raise AppraisalFailed("AK PEM does not match the AK public area")
        d = tempfile.mkdtemp(dir=self.dir)
        with open(f"{d}/ek.pem", "w") as f:
            f.write(self.registered[serial])
        secret = secrets.token_bytes(32)
        with open(f"{d}/secret", "wb") as f:
            f.write(secret)
        r = self.run("tpm2_makecredential", "-T", "none", "-u", f"{d}/ek.pem", "-G", "ecc", "-s", f"{d}/secret",
                     "-n", ak["name"].hex(), "-o", f"{d}/cred")
        if r.returncode != 0:
            raise AppraisalFailed("makecredential failed: " + r.stderr[-200:])
        sid, nonce = secrets.token_hex(8), secrets.token_hex(16)
        self.sessions[sid] = {"serial": serial, "secret": secret, "nonce": nonce, "ak": ak, "ak_pem": ak_pem, "dir": d}
        return {"session": sid, "credential": open(f"{d}/cred", "rb").read().hex(), "nonce": nonce}

    def appraise(self, sid: str, activated_hex: str, quote: dict, certify: dict, device_key_public_hex: str) -> dict:
        s = self.sessions.pop(sid, None)                                   # one attempt per challenge
        if s is None:
            raise AppraisalFailed("unknown or used attestation session")
        if bytes.fromhex(activated_hex) != s["secret"]:
            raise AppraisalFailed("credential activation failed: AK is not in the TPM holding the registered EK")
        d = s["dir"]
        for k in ("msg", "sig", "pcrs"):
            with open(f"{d}/q.{k}", "wb") as f:
                f.write(bytes.fromhex(quote[k]))
        with open(f"{d}/ak.pem", "w") as f:
            f.write(s["ak_pem"])
        r = self.run("tpm2_checkquote", "-u", f"{d}/ak.pem", "-m", f"{d}/q.msg", "-s", f"{d}/q.sig", "-f", f"{d}/q.pcrs",
                     "-g", "sha256", "-q", s["nonce"])
        if r.returncode != 0:
            raise AppraisalFailed("quote verification failed (signature, nonce or PCR digest)")
        m = re.search(r"^\s+7\s*:\s*0x([0-9A-Fa-f]+)", r.stdout, re.M)
        if not m or m.group(1).lower() != self.golden_pcr7:
            raise AppraisalFailed("PCR 7 does not match the approved Secure Boot state")
        key = parse_public(bytes.fromhex(device_key_public_hex))
        if not has(key["attributes"], "fixedTPM", "fixedParent", "sensitiveDataOrigin", "sign") or has(key["attributes"], "restricted"):
            raise AppraisalFailed("device key must be a TPM-generated, non-exportable, unrestricted signing key")
        attest = bytes.fromhex(certify["attest"])
        try:
            s["ak"]["key"].verify(bytes.fromhex(certify["sig"]), attest, ec.ECDSA(hashes.SHA256()))
        except Exception:
            raise AppraisalFailed("certify signature is not from the attested AK") from None
        if parse_certify(attest) != key["name"]:
            raise AppraisalFailed("AK certified a different key")
        return {"serial": s["serial"], "device_key": key["key"]}


class EnrollmentService:
    """EST-shaped HTTPS service in front of the device issuing CA."""

    def __init__(self, verifier: Verifier, issuing_ca, server_cert_pem: str, server_key_pem: str, clock=None):
        self.verifier, self.ca = verifier, issuing_ca
        self.clock = clock or (lambda: dt.datetime.now(dt.timezone.utc))
        self.codes: dict[str, dict] = {}
        svc = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def reply(self, code, body: bytes, ctype="application/json"):
                self.send_response(code)
                self.send_header("Content-Type", ctype)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def do_GET(self):
                if self.path == "/.well-known/est/cacerts":
                    der = pkcs7.serialize_certificates([svc.ca.cert], serialization.Encoding.DER)
                    return self.reply(200, base64.b64encode(der), "application/pkcs7-mime")
                self.reply(404, b"{}")

            def do_POST(self):
                body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
                try:
                    if self.path == "/attest/challenge":
                        return self.reply(200, json.dumps(svc.verifier.challenge(**json.loads(body))).encode())
                    if self.path == "/attest/evidence":
                        result = svc.verifier.appraise(**json.loads(body))
                        code = secrets.token_urlsafe(16)
                        svc.codes[code] = result
                        return self.reply(200, json.dumps({"enrollment_code": code}).encode())
                    if self.path == "/.well-known/est/simpleenroll":
                        return svc.simpleenroll(self, body)
                except AppraisalFailed as exc:
                    return self.reply(403, json.dumps({"error": str(exc)}).encode())
                self.reply(404, b"{}")

        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        ctx.minimum_version = ssl.TLSVersion.TLSv1_2
        ctx.load_cert_chain(server_cert_pem, server_key_pem)
        self.httpd.socket = ctx.wrap_socket(self.httpd.socket, server_side=True)
        self.port = self.httpd.server_address[1]
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()

    def simpleenroll(self, h, body: bytes):
        auth = h.headers.get("Authorization", "")
        if not auth.startswith("Basic "):
            return h.reply(401, b'{"error": "enrollment requires an attestation-bound enrollment code"}')
        user, _, code = base64.b64decode(auth[6:]).decode().partition(":")
        grant = self.codes.pop(code, None)                                   # single use
        if grant is None or grant["serial"] != user:
            return h.reply(401, b'{"error": "unknown, used or foreign enrollment code"}')
        der = base64.b64decode(body)
        d = tempfile.mkdtemp()
        with open(f"{d}/req.der", "wb") as f:
            f.write(der)
        r = subprocess.run(["openssl", "req", "-inform", "DER", "-in", f"{d}/req.der", "-verify", "-noout", "-pubkey"],
                           capture_output=True, text=True)
        # tpm2-openssl 1.2.0 encodes ecdsa-with-SHA256 with explicit NULL parameters, which the strict `cryptography`
        # parser rejects; OpenSSL verifies the proof of possession and extracts the key (see Section 31A.6.2).
        if r.returncode != 0 or "verify OK" not in r.stderr + r.stdout:
            return h.reply(400, b'{"error": "CSR signature invalid"}')
        csr_key = serialization.load_pem_public_key(r.stdout[r.stdout.index("-----BEGIN"):].encode())
        if csr_key.public_numbers() != grant["device_key"].public_numbers():
            return h.reply(400, b'{"error": "CSR key is not the attested TPM-resident key"}')
        cert = issue_device_certificate(self.ca, grant["serial"], csr_key, self.clock())
        der7 = pkcs7.serialize_certificates([cert], serialization.Encoding.DER)
        return h.reply(200, base64.b64encode(der7), "application/pkcs7-mime; smime-type=certs-only")

    def close(self):
        self.httpd.shutdown()


def issue_device_certificate(ca, serial: str, public_key, now: dt.datetime, days: int = 365) -> x509.Certificate:
    """Names come from the registration (serial), not from the CSR; the CSR contributes only the proven key."""
    name = x509.Name([x509.NameAttribute(x509.oid.NameOID.ORGANIZATION_NAME, "Enterprise One (illustrative)"),
                      x509.NameAttribute(x509.oid.NameOID.SERIAL_NUMBER, serial),
                      x509.NameAttribute(x509.oid.NameOID.COMMON_NAME, serial)])
    cert = (x509.CertificateBuilder().subject_name(name).issuer_name(ca.cert.subject).public_key(public_key)
            .serial_number(x509.random_serial_number()).not_valid_before(now - dt.timedelta(minutes=5))
            .not_valid_after(now + dt.timedelta(days=days))
            .add_extension(x509.BasicConstraints(ca=False, path_length=None), critical=True)
            .add_extension(x509.KeyUsage(True, False, False, False, False, False, False, False, False), critical=True)
            .add_extension(x509.ExtendedKeyUsage([x509.oid.ExtendedKeyUsageOID.CLIENT_AUTH]), critical=False)
            .add_extension(x509.SubjectAlternativeName([x509.UniformResourceIdentifier(f"urn:enterprise-one:device:{serial}")]), critical=False)
            .add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(ca.key.public_key()), critical=False)
            .sign(ca.key, hashes.SHA256()))
    ca.issued[cert.serial_number] = cert
    return cert
