"""LV-05 fixture: a local test issuer for Listing 59.1 (k8s/authentication-config.yaml) on a kind cluster.

  prepare DIR              lab CA, issuer TLS certificate (DNS name ie-issuer), one ES256 (P-256) signing key per issuer,
                           discovery documents and JWKS under DIR/www, and DIR/authentication-config.yaml: Listing 59.1
                           with only issuer.discoveryURL and issuer.certificateAuthority added (the issuer URLs,
                           audiences, CEL rules and mappings are unchanged, so the API server checks the listing itself)
  patch-manifest IN OUT    add --authentication-config and a read-only hostPath mount to a kube-apiserver static pod
  mint DIR CASE            print a signed test token for CASE (see CASES)

All keys are generated per run into DIR (default ~/.cache/identity-engineering/kind-authn, outside the book); all names, IDs and e-mail addresses are illustrative.
"""
import datetime as dt
import json
import sys
import time
import uuid
from pathlib import Path

import jwt
import yaml
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import NameOID

HERE = Path(__file__).resolve().parent
LISTING = HERE.parent / "k8s" / "authentication-config.yaml"
ISSUER_HOST, ISSUER_PORT = "ie-issuer", 8443                 # container name on the kind Docker network
SLUG = {0: "workforce", 1: "ci"}                             # path prefix per jwt[] entry, in listing order
MOUNT_DIR = "/etc/kubernetes/ie-auth"
CONFIG_IN_NODE = f"{MOUNT_DIR}/authentication-config.yaml"


def _pem(key) -> bytes:
    return key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption())


def _cert(subject_cn, pub, signer, issuer_name, ca=False, dns=None):
    """A well-formed test certificate (key identifiers, key usage, EKU) that strict verifiers accept."""
    now = dt.datetime.now(dt.timezone.utc)
    b = (x509.CertificateBuilder().subject_name(x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, subject_cn)]))
         .issuer_name(issuer_name).public_key(pub).serial_number(x509.random_serial_number())
         .not_valid_before(now - dt.timedelta(minutes=5)).not_valid_after(now + dt.timedelta(days=2))
         .add_extension(x509.BasicConstraints(ca=ca, path_length=0 if ca else None), critical=True)
         .add_extension(x509.SubjectKeyIdentifier.from_public_key(pub), critical=False)
         .add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(signer.public_key()), critical=False))
    if ca:
        b = b.add_extension(x509.KeyUsage(digital_signature=False, content_commitment=False, key_encipherment=False,
                                          data_encipherment=False, key_agreement=False, key_cert_sign=True,
                                          crl_sign=True, encipher_only=False, decipher_only=False), critical=True)
    else:
        b = (b.add_extension(x509.KeyUsage(digital_signature=True, content_commitment=False, key_encipherment=False,
                                           data_encipherment=False, key_agreement=False, key_cert_sign=False,
                                           crl_sign=False, encipher_only=False, decipher_only=False), critical=True)
              .add_extension(x509.ExtendedKeyUsage([x509.oid.ExtendedKeyUsageOID.SERVER_AUTH]), critical=False))
    if dns:
        b = b.add_extension(x509.SubjectAlternativeName([x509.DNSName(dns)]), critical=False)
    return b.sign(signer, hashes.SHA256())


def prepare(d: Path):
    (d / "www").mkdir(parents=True, exist_ok=True)
    ca_key = ec.generate_private_key(ec.SECP256R1())
    ca_name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "IE lab issuer CA (test only)")])
    ca = _cert("IE lab issuer CA (test only)", ca_key.public_key(), ca_key, ca_name, ca=True)
    tls_key = ec.generate_private_key(ec.SECP256R1())
    tls = _cert(ISSUER_HOST, tls_key.public_key(), ca_key, ca_name, dns=ISSUER_HOST)
    (d / "ca.pem").write_bytes(ca.public_bytes(serialization.Encoding.PEM))
    (d / "issuer.pem").write_bytes(tls.public_bytes(serialization.Encoding.PEM))
    (d / "issuer.key").write_bytes(_pem(tls_key))

    cfg = yaml.safe_load(LISTING.read_text())
    meta = {}
    for i, entry in enumerate(cfg["jwt"]):
        slug = SLUG[i]
        base = f"https://{ISSUER_HOST}:{ISSUER_PORT}/{slug}"
        key = ec.generate_private_key(ec.SECP256R1())
        kid = f"{slug}-{uuid.uuid4().hex[:8]}"
        (d / f"{slug}-signing.key").write_bytes(_pem(key))
        jwk = json.loads(jwt.algorithms.ECAlgorithm.to_jwk(key.public_key()))
        jwk.update({"kid": kid, "use": "sig", "alg": "ES256"})
        site = d / "www" / slug
        (site / ".well-known").mkdir(parents=True, exist_ok=True)
        (site / "jwks.json").write_text(json.dumps({"keys": [jwk]}))
        (site / ".well-known" / "openid-configuration").write_text(json.dumps({
            "issuer": entry["issuer"]["url"],              # must equal issuer.url (Kubernetes docs)
            "jwks_uri": f"{base}/jwks.json",
            "id_token_signing_alg_values_supported": ["ES256"],
            "response_types_supported": ["id_token"],
            "subject_types_supported": ["public"]}))
        entry["issuer"]["discoveryURL"] = f"{base}/.well-known/openid-configuration"
        entry["issuer"]["certificateAuthority"] = (d / "ca.pem").read_text()
        meta[slug] = {"iss": entry["issuer"]["url"], "aud": entry["issuer"]["audiences"][0], "kid": kid}
    header = ("# Generated by kind/authn_fixture.py from k8s/authentication-config.yaml (Listing 59.1).\n"
              "# Only issuer.discoveryURL and issuer.certificateAuthority were added, to reach the local test issuer.\n")
    (d / "authentication-config.yaml").write_text(header + yaml.safe_dump(cfg, sort_keys=False))
    (d / "issuers.json").write_text(json.dumps(meta, indent=1))
    print(f"prepared {d}")


def patch_manifest(src: Path, dst: Path):
    pod = yaml.safe_load(src.read_text())
    c = pod["spec"]["containers"][0]
    if any(a.startswith("--oidc-") for a in c["command"]):
        sys.exit("kube-apiserver already has --oidc-* flags; --authentication-config cannot be combined with them")
    c["command"] = [a for a in c["command"] if not a.startswith("--authentication-config=")]
    c["command"].append(f"--authentication-config={CONFIG_IN_NODE}")
    c.setdefault("volumeMounts", [])
    c["volumeMounts"] = [m for m in c["volumeMounts"] if m.get("name") != "ie-auth"]
    c["volumeMounts"].append({"name": "ie-auth", "mountPath": MOUNT_DIR, "readOnly": True})
    vols = [v for v in pod["spec"].setdefault("volumes", []) if v.get("name") != "ie-auth"]
    vols.append({"name": "ie-auth", "hostPath": {"path": MOUNT_DIR, "type": "DirectoryOrCreate"}})
    pod["spec"]["volumes"] = vols
    dst.write_text(yaml.safe_dump(pod, sort_keys=False))


# Each case differs from "ok" (or "ci-ok") in exactly one respect, so a refusal can only come from that rule.
CASES = {
    "ok":         ("workforce", {}),
    "unverified": ("workforce", {"email_verified": False}),
    "aal2":       ("workforce", {"acr": "aal2"}),
    "long-lived": ("workforce", {"exp_after": 7200}),
    "wrong-aud":  ("workforce", {"aud": "kubernetes-dev"}),
    "ci-ok":      ("ci", {}),
    "ci-other":   ("ci", {"sub": "repo:enterprise-one/platform-deploy:environment:staging"}),
}


def mint(d: Path, case: str) -> str:
    slug, change = CASES[case]
    meta = json.loads((d / "issuers.json").read_text())[slug]
    now = int(time.time())
    if slug == "workforce":
        claims = {"sub": "a1b2c3d4", "email": "ana@enterprise-one.example", "email_verified": True,
                  "acr": "aal3", "groups": ["k8s-readers"], "oid": "00000000-0000-0000-0000-00000000a001"}
    else:
        claims = {"sub": "repo:enterprise-one/platform-deploy:environment:production"}
    claims.update({"iss": meta["iss"], "aud": meta["aud"], "iat": now - 5, "exp": now + 600})
    claims.update({k: v for k, v in change.items() if k != "exp_after"})
    if "exp_after" in change:
        claims["exp"] = claims["iat"] + change["exp_after"]
    key = serialization.load_pem_private_key((d / f"{slug}-signing.key").read_bytes(), None)
    return jwt.encode(claims, key, algorithm="ES256", headers={"kid": meta["kid"]})


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "prepare":
        prepare(Path(sys.argv[2]))
    elif cmd == "patch-manifest":
        patch_manifest(Path(sys.argv[2]), Path(sys.argv[3]))
    elif cmd == "mint":
        print(mint(Path(sys.argv[2]), sys.argv[3]))
    else:
        sys.exit(__doc__)
