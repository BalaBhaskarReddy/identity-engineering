"""Lab 42 — cloud-native identity reference architecture checks (Chapters 58 and 59).

Two parts:
1. `Authenticator`: a TEACHING MODEL of kube-apiserver's structured JWT authenticator (AuthenticationConfiguration,
   apiserver.config.k8s.io/v1). Claim validation, claim mappings and user validation use a real CEL
   implementation (cel-python 0.5.0), not Kubernetes' cel-go, so library-specific CEL extensions may differ.
   Signature, issuer, audience and expiry checks use PyJWT. No API server runs here (recorded deviation).
2. `check_*`: invariants of the reference architecture over the repository's manifests and Terraform (parsed
   with PyYAML and python-hcl2), standing in for an admission dry run and `terraform validate` + policy check.
"""
from __future__ import annotations

from pathlib import Path

import celpy
import hcl2
import jwt
import yaml

ROOT = Path(__file__).resolve().parents[1]


class AuthError(Exception):
    pass


def _cel(expr: str, activation: dict):
    env = celpy.Environment()
    prog = env.program(env.compile(expr))
    return prog.evaluate({k: celpy.json_to_cel(v) for k, v in activation.items()})


def _py(v):
    """CEL values back to Python for comparisons and output."""
    if isinstance(v, (list, tuple)):
        return [_py(x) for x in v]
    if isinstance(v, bool):
        return bool(v)
    return str(v) if isinstance(v, str) else v


class Authenticator:
    def __init__(self, config: dict, jwks_by_issuer: dict, service_account_issuer: str):
        if config.get("apiVersion") != "apiserver.config.k8s.io/v1" or config.get("kind") != "AuthenticationConfiguration":
            raise ValueError("not an AuthenticationConfiguration v1")
        urls = [a["issuer"]["url"] for a in config["jwt"]]
        if len(urls) != len(set(urls)) or service_account_issuer in urls:
            raise ValueError("issuer url must be unique and must not equal --service-account-issuer")
        if len(urls) > 64:
            raise ValueError("at most 64 JWT authenticators")
        for a in config["jwt"]:
            if len(a["issuer"]["audiences"]) > 1 and a["issuer"].get("audienceMatchPolicy") != "MatchAny":
                raise ValueError("audienceMatchPolicy MatchAny required with several audiences")
        self.config, self.jwks = config, jwks_by_issuer

    def authenticate(self, token: str, now: int) -> dict:
        iss = jwt.decode(token, options={"verify_signature": False}).get("iss")
        auth = next((a for a in self.config["jwt"] if a["issuer"]["url"] == iss), None)
        if auth is None:
            raise AuthError("no authenticator for issuer")
        kid = jwt.get_unverified_header(token).get("kid")
        key = next((jwt.PyJWK(k).key for k in self.jwks[iss]["keys"] if k["kid"] == kid), None)
        if key is None:
            raise AuthError("unknown signing key")
        try:
            claims = jwt.decode(token, key, algorithms=["ES256"], audience=auth["issuer"]["audiences"], issuer=iss,
                                options={"verify_exp": False})
        except jwt.PyJWTError as exc:
            raise AuthError(f"token rejected: {exc}") from exc
        if claims["exp"] < now:
            raise AuthError("token expired")
        for rule in auth.get("claimValidationRules", []):
            ok = (claims.get(rule["claim"]) == rule["requiredValue"]) if "claim" in rule else bool(_cel(rule["expression"], {"claims": claims}))
            if not ok:
                raise AuthError(rule.get("message", "claim validation failed"))
        m = auth["claimMappings"]
        username = (m["username"].get("prefix", "") + str(claims[m["username"]["claim"]])) if "claim" in m["username"] \
            else _py(_cel(m["username"]["expression"], {"claims": claims}))
        groups = []
        if "groups" in m:
            groups = _py(_cel(m["groups"]["expression"], {"claims": claims})) if "expression" in m["groups"] \
                else [m["groups"].get("prefix", "") + g for g in claims.get(m["groups"]["claim"], [])]
            groups = [groups] if isinstance(groups, str) else groups
        uid = str(claims.get(m["uid"]["claim"])) if "uid" in m and "claim" in m["uid"] else None
        user = {"username": username, "groups": groups, "uid": uid}
        for rule in auth.get("userValidationRules", []):
            if not bool(_cel(rule["expression"], {"user": user})):
                raise AuthError(rule.get("message", "user validation failed"))
        return user


# ------------------------------------------------------------------ reference-architecture invariants
def load_manifests(directory: Path = ROOT / "k8s") -> list[dict]:
    docs = []
    for p in sorted(directory.glob("*.yaml")):
        docs += [d for d in yaml.safe_load_all(p.read_text()) if d]
    return docs


def check_manifests(docs: list[dict]) -> list[str]:
    """RA-xx findings (empty list = compliant)."""
    findings = []
    kinds = {d["kind"] for d in docs}
    for required in ("AuthenticationConfiguration", "ValidatingAdmissionPolicy", "ClusterSPIFFEID", "PeerAuthentication"):
        if required not in kinds:
            findings.append(f"RA-01 missing {required}")
    for d in docs:
        k, spec = d["kind"], d.get("spec", {})
        if k == "Deployment":
            pod = spec["template"]["spec"]
            if pod.get("serviceAccountName", "default") == "default":
                findings.append("RA-02 workload runs as the default service account")
            if pod.get("automountServiceAccountToken", True):
                findings.append("RA-03 API token automounted")
            for c in pod["containers"]:
                if "@sha256:" not in c["image"]:
                    findings.append(f"RA-04 image not pinned by digest: {c['image']}")
                if "limits" not in c.get("resources", {}):
                    findings.append("RA-05 no resource limits")
            for v in pod.get("volumes", []):
                for s in v.get("projected", {}).get("sources", []):
                    t = s.get("serviceAccountToken")
                    if t and (not t.get("audience") or t.get("expirationSeconds", 3600) > 3600):
                        findings.append("RA-06 projected token without audience or longer than 1 h")
        if k == "PeerAuthentication" and spec.get("mtls", {}).get("mode") != "STRICT":
            findings.append("RA-07 mesh mTLS not STRICT")
        if k == "AuthorizationPolicy":
            for rule in spec.get("rules", []):
                for f in rule.get("from", []):
                    if any(pr in ("*", "") for pr in f.get("source", {}).get("principals", [])):
                        findings.append("RA-08 AuthorizationPolicy allows any principal")
        if k == "ClusterSPIFFEID" and "{{ .PodSpec.ServiceAccountName }}" not in spec.get("spiffeIDTemplate", ""):
            findings.append("RA-09 SPIFFE ID not derived from the service account")
        if k == "ValidatingAdmissionPolicy" and spec.get("failurePolicy") != "Fail":
            findings.append("RA-10 identity admission policy fails open")
        if k == "Certificate" and spec.get("privateKey", {}).get("rotationPolicy") != "Always":
            findings.append("RA-11 certificate key not rotated on renewal")
        if k == "AuthenticationConfiguration":
            for a in d["jwt"]:
                if not a.get("userValidationRules"):
                    findings.append(f"RA-12 no userValidationRules for {a['issuer']['url']} (system: prefix not blocked)")
    return findings


def _clean(v):
    """python-hcl2 8.x keeps quotes on labels and values and adds __is_block__/__comments__ markers."""
    if isinstance(v, dict):
        return {k.strip('"'): _clean(x) for k, x in v.items() if not k.startswith("__")}
    if isinstance(v, list):
        return [_clean(x) for x in v]
    return v.strip('"') if isinstance(v, str) else v


def load_terraform(directory: Path = ROOT / "terraform" / "reference") -> dict:
    out = {}
    for p in sorted(directory.glob("*.tf")):
        with p.open() as fh:
            out[p.name] = _clean(hcl2.load(fh))
    return out


def _unq(v):
    return v.strip('"') if isinstance(v, str) else v


def check_terraform(tf: dict) -> list[str]:
    findings = []
    for name, doc in tf.items():
        for block in doc.get("resource", []):
            for rtype, items in block.items():
                for rname, body in items.items():
                    if rtype == "google_iam_workload_identity_pool_provider" and not _unq(body.get("attribute_condition")):
                        findings.append(f"RA-20 {rname}: workload identity provider without attribute_condition")
                    if rtype == "azurerm_federated_identity_credential":
                        subj = _unq(body.get("subject", ""))
                        if "*" in subj or not subj.startswith("system:serviceaccount:"):
                            findings.append(f"RA-21 {rname}: federated credential subject is not one service account")
                    if rtype == "aws_iam_role" and int(body.get("max_session_duration", 3600)) > 3600:
                        findings.append(f"RA-22 {rname}: role sessions longer than 1 h")
        for block in doc.get("data", []):
            for dtype, items in block.items():
                if dtype != "aws_iam_policy_document":
                    continue
                for dname, body in items.items():
                    for st in body.get("statement", []):
                        conds = [_unq(c.get("variable")) for c in st.get("condition", [])]
                        if "sts:AssumeRole" in [_unq(a) for a in st.get("actions", [])] and not any("kubernetes-service-account" in str(c) for c in conds):
                            findings.append(f"RA-23 {dname}: Pod Identity trust not narrowed to a service account")
        for block in doc.get("terraform", []):
            for prov in block.get("required_providers", [{}]):
                for pname, spec in prov.items():
                    if not str(spec.get("version", "")).startswith("~>"):
                        findings.append(f"RA-24 provider {pname} not pinned")
    return findings
