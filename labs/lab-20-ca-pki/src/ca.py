"""Lab 20 — A private certificate authority: root, intermediate, leaf profiles, CSRs, CRLs and OCSP (Chapter 31).

Teaching code built on the maintained `cryptography` library (no hand-rolled cryptography). Keys are generated at
run time into a temporary directory and never committed. Names are illustrative (`*.enterprise-one.test`).
Path validation uses cryptography's RFC 5280 / Web PKI verifier; revocation is checked explicitly afterwards, because
path validation and revocation checking are separate steps (Section 31.4.6).
"""
import datetime as dt
import hashlib
from dataclasses import dataclass, field

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509 import ocsp
from cryptography.x509.oid import ExtendedKeyUsageOID, NameOID
from cryptography.x509.verification import PolicyBuilder, Store, VerificationError

UTC = dt.timezone.utc
SERVER_AUTH, CLIENT_AUTH = ExtendedKeyUsageOID.SERVER_AUTH, ExtendedKeyUsageOID.CLIENT_AUTH


class IssuanceRefused(Exception):
    """Raised when a CSR asks for something the issuing profile does not allow."""


@dataclass
class Authority:
    """A CA: its key, its certificate, and the records it keeps about what it issued and revoked."""
    name: str
    key: ec.EllipticCurvePrivateKey
    cert: x509.Certificate
    issued: dict = field(default_factory=dict)       # serial -> certificate
    revoked: dict = field(default_factory=dict)      # serial -> (revocation time, reason)

    def pem(self) -> bytes:
        return self.cert.public_bytes(serialization.Encoding.PEM)


def _name(cn: str) -> x509.Name:
    return x509.Name([x509.NameAttribute(NameOID.ORGANIZATION_NAME, "Enterprise One (illustrative)"),
                      x509.NameAttribute(NameOID.COMMON_NAME, cn)])


def new_key() -> ec.EllipticCurvePrivateKey:
    return ec.generate_private_key(ec.SECP256R1())


def make_root(cn: str, now: dt.datetime, days: int = 3650) -> Authority:
    key = new_key()
    ski = x509.SubjectKeyIdentifier.from_public_key(key.public_key())
    cert = (x509.CertificateBuilder().subject_name(_name(cn)).issuer_name(_name(cn)).public_key(key.public_key())
            .serial_number(x509.random_serial_number()).not_valid_before(now - dt.timedelta(minutes=5))
            .not_valid_after(now + dt.timedelta(days=days))
            .add_extension(x509.BasicConstraints(ca=True, path_length=1), critical=True)
            .add_extension(x509.KeyUsage(False, False, False, False, False, True, True, False, False), critical=True)
            .add_extension(ski, critical=False)
            .sign(key, hashes.SHA256()))
    return Authority(cn, key, cert)


def make_intermediate(parent: Authority, cn: str, now: dt.datetime, days: int = 1095, path_length: int = 0,
                      crl_url: str | None = None, ocsp_url: str | None = None,
                      permitted_dns: list[str] | None = None) -> Authority:
    key = new_key()
    b = (x509.CertificateBuilder().subject_name(_name(cn)).issuer_name(parent.cert.subject).public_key(key.public_key())
         .serial_number(x509.random_serial_number()).not_valid_before(now - dt.timedelta(minutes=5))
         .not_valid_after(now + dt.timedelta(days=days))
         .add_extension(x509.BasicConstraints(ca=True, path_length=path_length), critical=True)
         .add_extension(x509.KeyUsage(False, False, False, False, False, True, True, False, False), critical=True)
         .add_extension(x509.SubjectKeyIdentifier.from_public_key(key.public_key()), critical=False)
         .add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(parent.key.public_key()), critical=False))
    if permitted_dns:
        b = b.add_extension(x509.NameConstraints([x509.DNSName(d) for d in permitted_dns], None), critical=True)
    b = _revocation_pointers(b, crl_url, ocsp_url)
    cert = b.sign(parent.key, hashes.SHA256())
    parent.issued[cert.serial_number] = cert
    return Authority(cn, key, cert)


def _revocation_pointers(b, crl_url, ocsp_url):
    if crl_url:
        b = b.add_extension(x509.CRLDistributionPoints([x509.DistributionPoint(
            [x509.UniformResourceIdentifier(crl_url)], None, None, None)]), critical=False)
    if ocsp_url:
        b = b.add_extension(x509.AuthorityInformationAccess([x509.AccessDescription(
            x509.oid.AuthorityInformationAccessOID.OCSP, x509.UniformResourceIdentifier(ocsp_url))]), critical=False)
    return b


def make_csr(key: ec.EllipticCurvePrivateKey, cn: str, dns: list[str] = (), uris: list[str] = ()) -> x509.CertificateSigningRequest:
    sans = [x509.DNSName(d) for d in dns] + [x509.UniformResourceIdentifier(u) for u in uris]
    b = x509.CertificateSigningRequestBuilder().subject_name(_name(cn))
    if sans:
        b = b.add_extension(x509.SubjectAlternativeName(sans), critical=False)
    return b.sign(key, hashes.SHA256())


# Issuance profiles: what the CA is willing to put into a certificate, whatever the CSR asks for.
PROFILES = {
    "server": {"eku": [SERVER_AUTH], "max_days": 90},
    "client": {"eku": [CLIENT_AUTH], "max_days": 30},
    "workload": {"eku": [SERVER_AUTH, CLIENT_AUTH], "max_days": 1},
}


def sign_csr(ca: Authority, csr: x509.CertificateSigningRequest, profile: str, now: dt.datetime, days: float,
             allowed_dns_suffix: str = ".enterprise-one.test", crl_url: str | None = None,
             ocsp_url: str | None = None, not_before: dt.datetime | None = None) -> x509.Certificate:
    """Issue from a CSR under a named profile. The CSR proves possession of the key and *requests* names;
    the profile and the registration checks decide. Requested extensions other than SANs are ignored."""
    p = PROFILES[profile]
    if not csr.is_signature_valid:
        raise IssuanceRefused("CSR signature invalid: no proof of possession of the private key")
    if days > p["max_days"]:
        raise IssuanceRefused(f"validity {days} days exceeds the {profile} profile maximum of {p['max_days']}")
    try:
        sans = list(csr.extensions.get_extension_for_class(x509.SubjectAlternativeName).value)
    except x509.ExtensionNotFound:
        raise IssuanceRefused("CSR has no subjectAltName; names are carried in SANs, not in the CN") from None
    for n in sans:
        if isinstance(n, x509.DNSName) and not n.value.endswith(allowed_dns_suffix):
            raise IssuanceRefused(f"DNS name {n.value} is outside the names this registration may request")
    start = not_before or (now - dt.timedelta(minutes=5))
    b = (x509.CertificateBuilder().subject_name(csr.subject).issuer_name(ca.cert.subject).public_key(csr.public_key())
         .serial_number(x509.random_serial_number()).not_valid_before(start)
         .not_valid_after(start + dt.timedelta(days=days))
         .add_extension(x509.BasicConstraints(ca=False, path_length=None), critical=True)
         .add_extension(x509.KeyUsage(True, False, False, False, False, False, False, False, False), critical=True)
         .add_extension(x509.ExtendedKeyUsage(p["eku"]), critical=False)
         .add_extension(x509.SubjectAlternativeName(sans), critical=not len(csr.subject))
         .add_extension(x509.SubjectKeyIdentifier.from_public_key(csr.public_key()), critical=False)
         .add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(ca.key.public_key()), critical=False))
    b = _revocation_pointers(b, crl_url, ocsp_url)
    cert = b.sign(ca.key, hashes.SHA256())
    ca.issued[cert.serial_number] = cert
    return cert


def revoke(ca: Authority, cert: x509.Certificate, when: dt.datetime,
           reason: x509.ReasonFlags = x509.ReasonFlags.key_compromise) -> None:
    ca.revoked[cert.serial_number] = (when, reason)


def issue_crl(ca: Authority, now: dt.datetime, next_update: dt.timedelta = dt.timedelta(days=1)) -> x509.CertificateRevocationList:
    b = (x509.CertificateRevocationListBuilder().issuer_name(ca.cert.subject).last_update(now)
         .next_update(now + next_update)
         .add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(ca.key.public_key()), critical=False)
         .add_extension(x509.CRLNumber(len(ca.revoked) + int(now.timestamp())), critical=False))
    for serial, (when, reason) in ca.revoked.items():
        b = b.add_revoked_certificate(x509.RevokedCertificateBuilder().serial_number(serial).revocation_date(when)
                                      .add_extension(x509.CRLReason(reason), critical=False).build())
    return b.sign(ca.key, hashes.SHA256())


def ocsp_respond(ca: Authority, request_der: bytes, now: dt.datetime, validity: dt.timedelta = dt.timedelta(hours=4)) -> bytes:
    """An OCSP responder for certificates this CA issued (RFC 6960), signing with the CA key itself."""
    req = ocsp.load_der_ocsp_request(request_der)
    cert = ca.issued.get(req.serial_number)
    if cert is None:
        return ocsp.OCSPResponseBuilder.build_unsuccessful(ocsp.OCSPResponseStatus.UNAUTHORIZED).public_bytes(serialization.Encoding.DER)
    if req.serial_number in ca.revoked:
        when, reason = ca.revoked[req.serial_number]
        status, rev_time, rev_reason = ocsp.OCSPCertStatus.REVOKED, when, reason
    else:
        status, rev_time, rev_reason = ocsp.OCSPCertStatus.GOOD, None, None
    b = (ocsp.OCSPResponseBuilder().add_response(cert=cert, issuer=ca.cert, algorithm=hashes.SHA256(), cert_status=status,
                                                this_update=now, next_update=now + validity, revocation_time=rev_time,
                                                revocation_reason=rev_reason)
         .responder_id(ocsp.OCSPResponderEncoding.HASH, ca.cert))
    try:
        nonce = req.extensions.get_extension_for_class(x509.OCSPNonce).value
        b = b.add_extension(nonce, critical=False)
    except x509.ExtensionNotFound:
        pass
    return b.sign(ca.key, hashes.SHA256()).public_bytes(serialization.Encoding.DER)


def ocsp_request(cert: x509.Certificate, issuer: x509.Certificate, nonce: bytes) -> bytes:
    return (ocsp.OCSPRequestBuilder().add_certificate(cert, issuer, hashes.SHA256())
            .add_extension(x509.OCSPNonce(nonce), critical=False).build().public_bytes(serialization.Encoding.DER))


def check_ocsp(response_der: bytes, cert: x509.Certificate, issuer: Authority, nonce: bytes, now: dt.datetime) -> str:
    """Return 'good' or 'revoked'; raise ValueError for anything that is not a fresh, authentic answer."""
    resp = ocsp.load_der_ocsp_response(response_der)
    if resp.response_status != ocsp.OCSPResponseStatus.SUCCESSFUL:
        raise ValueError(f"OCSP responder did not answer: {resp.response_status.name}")
    issuer.cert.public_key().verify(resp.signature, resp.tbs_response_bytes, ec.ECDSA(resp.signature_hash_algorithm))
    if resp.serial_number != cert.serial_number:
        raise ValueError("OCSP response is about a different certificate")
    if resp.extensions.get_extension_for_class(x509.OCSPNonce).value.nonce != nonce:
        raise ValueError("OCSP nonce mismatch: possible replay of an old response")
    if not (resp.this_update_utc <= now < resp.next_update_utc):
        raise ValueError("OCSP response is stale or not yet valid")
    return "revoked" if resp.certificate_status == ocsp.OCSPCertStatus.REVOKED else "good"


def validate_chain(leaf: x509.Certificate, intermediates: list[x509.Certificate], roots: list[x509.Certificate],
                   now: dt.datetime, purpose: str, dns_name: str | None = None,
                   crls: list[x509.CertificateRevocationList] = (), require_crl: bool = False) -> list[x509.Certificate]:
    """RFC 5280 path validation (signature, validity, basic constraints, name constraints, EKU, name),
    then revocation against the supplied CRLs. Returns the validated chain or raises ValueError with the reason.
    require_crl=False soft-fails when no CRL is supplied for an issuer (short-lived certificates, Chapter 32);
    require_crl=True hard-fails instead (long-lived device certificates, Chapter 31A)."""
    policy = PolicyBuilder().store(Store(roots)).time(now)
    try:
        if purpose == "server":
            chain = policy.build_server_verifier(x509.DNSName(dns_name)).verify(leaf, intermediates)
        else:
            chain = policy.build_client_verifier().verify(leaf, intermediates).chain
    except VerificationError as exc:
        raise ValueError(f"path validation failed: {exc}") from exc
    for cert, issuer in zip(chain, chain[1:]):
        crl = next((c for c in crls if c.issuer == issuer.subject), None)
        if crl is None:
            if require_crl:
                raise ValueError("no CRL for the issuer: revocation status unknown")
            continue                                             # soft-fail: stated, never silent by accident
        if not crl.is_signature_valid(issuer.public_key()):
            raise ValueError("CRL signature invalid")
        if crl.next_update_utc and crl.next_update_utc < now:
            raise ValueError("CRL is past its nextUpdate: revocation status unknown")
        if crl.get_revoked_certificate_by_serial_number(cert.serial_number) is not None:
            raise ValueError(f"certificate {cert.serial_number:x} is revoked")
    return chain


def x5t_s256(cert: x509.Certificate) -> str:
    """RFC 8705 certificate thumbprint used in `cnf` of certificate-bound access tokens."""
    import base64
    return base64.urlsafe_b64encode(hashlib.sha256(cert.public_bytes(serialization.Encoding.DER)).digest()).rstrip(b"=").decode()


def write_pem(path, obj) -> str:
    """Write a certificate, CRL or private key (unencrypted, lab-only, in a temporary directory) as PEM."""
    if isinstance(obj, ec.EllipticCurvePrivateKey):
        data = obj.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption())
    else:
        data = obj.public_bytes(serialization.Encoding.PEM)
    with open(path, "wb") as f:
        f.write(data)
    return str(path)


def pki(now: dt.datetime, tmp: str) -> dict:
    """The lab's standard hierarchy: an offline-style root, one issuing CA, and PEM files for the TLS labs."""
    root = make_root("Enterprise One Lab Root CA", now)
    issuing = make_intermediate(root, "Enterprise One Lab Issuing CA 1", now,
                                crl_url="http://pki.enterprise-one.test/issuing1.crl",
                                ocsp_url="http://ocsp.enterprise-one.test")
    return {"root": root, "issuing": issuing, "root_pem": write_pem(f"{tmp}/root.pem", root.cert),
            "issuing_pem": write_pem(f"{tmp}/issuing.pem", issuing.cert)}
