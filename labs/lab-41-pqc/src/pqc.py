"""Lab 41 — post-quantum migration workbench for identity infrastructure (Chapter 60A).

Real algorithms: ML-KEM-768 (FIPS 203), ML-DSA-44/65/87 (FIPS 204), X25519 and ECDSA P-256, all from
pyca/cryptography 50.0.1 (bundled OpenSSL 4.0.2). Real X.509: ML-DSA certificates signed and verified by the
same library (algorithm identifiers per RFC 9881). Teaching parts, labelled: the TLS 1.3 key-share and
combiner code reproduces RFC 10024's X25519MLKEM768 byte layout and concatenation but is not a TLS stack
(Python's ssl module here links OpenSSL 3.0, which has no ML-KEM: recorded deviation); the JWS code builds
RFC 9964 ML-DSA JWS compact serialisations by hand.
"""
from __future__ import annotations

import base64
import datetime as dt
import hashlib
import hmac
import json
from dataclasses import dataclass

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec, mldsa, mlkem, x25519
from cryptography.x509.oid import NameOID

MLDSA = {"ML-DSA-44": mldsa.MLDSA44PrivateKey, "ML-DSA-65": mldsa.MLDSA65PrivateKey, "ML-DSA-87": mldsa.MLDSA87PrivateKey}
X25519MLKEM768 = 0x11EC                     # RFC 10024 NamedGroup codepoint (4588)


# ------------------------------------------------------------------ 1. hybrid key agreement (RFC 10024 layout)
@dataclass
class ClientShare:
    mlkem_key: mlkem.MLKEM768PrivateKey
    x_key: x25519.X25519PrivateKey

    def wire(self) -> bytes:
        """Client key_share for X25519MLKEM768: ML-KEM-768 encapsulation key (1184) || X25519 share (32)."""
        return self.mlkem_key.public_key().public_bytes_raw() + self.x_key.public_key().public_bytes_raw()


def client_hello() -> ClientShare:
    return ClientShare(mlkem.MLKEM768PrivateKey.generate(), x25519.X25519PrivateKey.generate())


def server_respond(client_wire: bytes) -> tuple[bytes, bytes]:
    """Server key_share: ML-KEM ciphertext (1088) || X25519 share (32); shared secret: ML-KEM ss || X25519 ss."""
    if len(client_wire) != 1216:
        raise ValueError("bad X25519MLKEM768 client share length")
    ek, xpub = client_wire[:1184], client_wire[1184:]
    ss_kem, ct = mlkem.MLKEM768PublicKey.from_public_bytes(ek).encapsulate()
    xs = x25519.X25519PrivateKey.generate()
    ss_x = xs.exchange(x25519.X25519PublicKey.from_public_bytes(xpub))
    return ct + xs.public_key().public_bytes_raw(), ss_kem + ss_x


def client_finish(share: ClientShare, server_wire: bytes) -> bytes:
    if len(server_wire) != 1120:
        raise ValueError("bad X25519MLKEM768 server share length")
    ct, xpub = server_wire[:1088], server_wire[1088:]
    return share.mlkem_key.decapsulate(ct) + share.x_key.exchange(x25519.X25519PublicKey.from_public_bytes(xpub))


def hkdf_extract(salt: bytes, ikm: bytes) -> bytes:
    """TLS 1.3 HKDF-Extract (SHA-256), shown only to make the point that the hybrid secret enters the key
    schedule exactly where the (EC)DHE secret did."""
    return hmac.new(salt or b"\x00" * 32, ikm, hashlib.sha256).digest()


def negotiate(client_groups: list[str], server_groups: list[str], policy: str) -> str:
    """First mutually supported group in client preference order, then the client's policy:
    'hybrid-required' fails closed if a downgrade (or a middlebox) removed the hybrid group."""
    chosen = next((g for g in client_groups if g in server_groups), None)
    if chosen is None:
        raise ValueError("handshake_failure: no common group")
    if policy == "hybrid-required" and "MLKEM" not in chosen:
        raise ValueError(f"policy violation: negotiated {chosen} without ML-KEM")
    return chosen


# ------------------------------------------------------------------ 2. ML-DSA test PKI (real X.509)
def _name(cn: str) -> x509.Name:
    return x509.Name([x509.NameAttribute(NameOID.ORGANIZATION_NAME, "Enterprise One Test PKI (illustrative)"),
                      x509.NameAttribute(NameOID.COMMON_NAME, cn)])


def issue(subject_key, subject_cn: str, issuer_key, issuer_cn: str, ca: bool, path_len, days: int,
          san: str | None = None) -> x509.Certificate:
    now = dt.datetime.now(dt.timezone.utc)
    b = (x509.CertificateBuilder().subject_name(_name(subject_cn)).issuer_name(_name(issuer_cn))
         .public_key(subject_key.public_key()).serial_number(x509.random_serial_number())
         .not_valid_before(now - dt.timedelta(minutes=5)).not_valid_after(now + dt.timedelta(days=days))
         .add_extension(x509.BasicConstraints(ca=ca, path_length=path_len), critical=True)
         .add_extension(x509.KeyUsage(digital_signature=not ca, content_commitment=False, key_encipherment=False,
                                      data_encipherment=False, key_agreement=False, key_cert_sign=ca, crl_sign=ca,
                                      encipher_only=False, decipher_only=False), critical=True))
    if san:
        b = b.add_extension(x509.SubjectAlternativeName([x509.UniformResourceIdentifier(san)]), critical=False)
    algorithm = hashes.SHA256() if isinstance(issuer_key, ec.EllipticCurvePrivateKey) else None   # ML-DSA: no pre-hash
    return b.sign(issuer_key, algorithm)


def build_chain(family: str):
    """Root -> issuing CA -> workload leaf. family 'pq': ML-DSA-87 / ML-DSA-65 / ML-DSA-44; 'classical': P-256."""
    if family == "pq":
        keys = [mldsa.MLDSA87PrivateKey.generate(), mldsa.MLDSA65PrivateKey.generate(), mldsa.MLDSA44PrivateKey.generate()]
    else:
        keys = [ec.generate_private_key(ec.SECP256R1()) for _ in range(3)]
    root = issue(keys[0], "Test Root", keys[0], "Test Root", True, 1, 3650)
    inter = issue(keys[1], "Test Issuing CA", keys[0], "Test Root", True, 0, 365)
    leaf = issue(keys[2], "payments-api", keys[1], "Test Issuing CA", False, None, 1,
                 san="spiffe://prod.enterprise-one.example/ns/payments/sa/payments-api")
    return keys, [leaf, inter, root]


def verify_chain(chain: list[x509.Certificate], trust_anchor: x509.Certificate) -> str:
    leaf, inter, root = chain
    if root.fingerprint(hashes.SHA256()) != trust_anchor.fingerprint(hashes.SHA256()):
        return "untrusted root"
    try:
        root.verify_directly_issued_by(root)
        inter.verify_directly_issued_by(root)
        leaf.verify_directly_issued_by(inter)
    except Exception as exc:                                     # InvalidSignature or ValueError
        return f"invalid: {type(exc).__name__}"
    return "valid"


def chain_bytes(chain) -> int:
    """Bytes a TLS server sends for its chain (leaf + intermediate; the root is not sent)."""
    return sum(len(c.public_bytes(serialization.Encoding.DER)) for c in chain[:2])


# ------------------------------------------------------------------ 3. ML-DSA in JOSE (RFC 9964)
def b64u(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


def b64u_d(s: str) -> bytes:
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


def akp_jwk(key, alg: str, kid: str) -> dict:
    """Public AKP JWK (RFC 9964): kty AKP, alg required, pub = raw public key."""
    return {"kty": "AKP", "alg": alg, "kid": kid, "pub": b64u(key.public_key().public_bytes_raw())}


def jws_sign(claims: dict, key, alg: str, kid: str, typ: str = "at+jwt") -> str:
    h = b64u(json.dumps({"alg": alg, "kid": kid, "typ": typ}, separators=(",", ":")).encode())
    p = b64u(json.dumps(claims, separators=(",", ":")).encode())
    return f"{h}.{p}." + b64u(key.sign(f"{h}.{p}".encode()))


PUBLIC = {"ML-DSA-44": mldsa.MLDSA44PublicKey, "ML-DSA-65": mldsa.MLDSA65PublicKey, "ML-DSA-87": mldsa.MLDSA87PublicKey}


def jws_verify(token: str, jwks: dict, allowed: set[str]) -> dict:
    """Crypto-agile validation: the algorithm comes from the key (AKP alg is mandatory) and must be on the
    relying party's allow-list; the header's alg must equal the key's."""
    h64, p64, s64 = token.split(".")
    header = json.loads(b64u_d(h64))
    jwk = next((k for k in jwks["keys"] if k["kid"] == header.get("kid")), None)
    if jwk is None or jwk.get("kty") != "AKP":
        raise ValueError("unknown kid or not an AKP key")
    if header.get("alg") != jwk["alg"] or jwk["alg"] not in allowed:
        raise ValueError(f"alg {header.get('alg')} not allowed for this key")
    PUBLIC[jwk["alg"]].from_public_bytes(b64u_d(jwk["pub"])).verify(b64u_d(s64), f"{h64}.{p64}".encode())
    return json.loads(b64u_d(p64))


def es256_token(claims: dict) -> str:
    import jwt
    return jwt.encode(claims, ec.generate_private_key(ec.SECP256R1()), algorithm="ES256", headers={"kid": "k1", "typ": "at+jwt"})


# ------------------------------------------------------------------ 4. cryptographic inventory and waves
QUANTUM_VULNERABLE = {"RSA", "ECDSA", "ECDH", "X25519", "Ed25519"}


def classify(asset: dict) -> dict:
    """Harvest-now-decrypt-later applies to confidentiality (key exchange, encryption) of data with a long
    secrecy lifetime; forge-later applies to signatures only while the signed object is still trusted."""
    algs = set(asset["algorithms"])
    vulnerable = bool(algs & QUANTUM_VULNERABLE) and not any(a.startswith(("ML-", "SLH-", "X25519MLKEM")) for a in algs)
    if not vulnerable:
        risk = "migrated"
    elif asset["use"] == "key-exchange" and asset.get("secrecy_years", 0) >= 5:
        risk = "harvest-now-decrypt-later"
    elif asset["use"] == "signature" and asset.get("trust_years", 0) >= 5:
        risk = "long-lived trust anchor"
    elif asset["use"] == "signature":
        risk = "forge-later (short-lived)"
    else:
        risk = "key-exchange (short secrecy)"
    wave = {"harvest-now-decrypt-later": 1, "key-exchange (short secrecy)": 1, "long-lived trust anchor": 2,
            "forge-later (short-lived)": 3, "migrated": 0}[risk]
    blockers = [b for b in asset.get("dependencies", []) if b in asset.get("unsupported", [])]
    return {"id": asset["id"], "risk": risk, "wave": wave, "blocked_by": blockers}


def plan(inventory: list[dict]) -> dict:
    out = {0: [], 1: [], 2: [], 3: []}
    for a in inventory:
        c = classify(a)
        out[c["wave"]].append(c)
    return out
