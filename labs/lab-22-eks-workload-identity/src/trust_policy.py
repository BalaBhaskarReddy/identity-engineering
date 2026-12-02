"""Lab 22 — Static checks and a trust-policy evaluator for EKS workload identity Terraform (Chapter 33).

Parses the Terraform with python-hcl2 (the terraform binary was not obtainable in the authoring environment), resolves
the small set of expressions the module uses, and evaluates `aws_iam_policy_document` trust statements against
simulated STS requests built from token claims. Teaching code: it implements the subset of IAM policy evaluation the
module needs (Allow statements; StringEquals and StringLike conditions with case-sensitive matching; implicit deny),
not the full IAM policy language.
"""
import fnmatch
import re
from pathlib import Path

import hcl2

ROOT = Path(__file__).resolve().parents[1]


def _unq(v):
    if isinstance(v, str) and len(v) >= 2 and v[0] == v[-1] == '"':
        return v[1:-1]
    if isinstance(v, list):
        return [_unq(x) for x in v]
    if isinstance(v, dict):
        return {_unq(k): _unq(x) for k, x in v.items() if k != "__is_block__"}
    return v


def load(directory: Path) -> dict:
    merged: dict = {}
    for f in sorted(Path(directory).glob("*.tf")):
        with open(f) as fh:
            doc = _unq(hcl2.load(fh))
        for kind, blocks in doc.items():
            merged.setdefault(kind, []).extend(blocks if isinstance(blocks, list) else [blocks])
    return merged


class Module:
    def __init__(self, directory: Path, overrides: dict | None = None):
        self.raw = load(directory)
        self.vars = {}
        for block in self.raw.get("variable", []):
            for name, body in block.items():
                self.vars[name] = body.get("default")
        self.vars.update(overrides or {})
        self.locals = {k: v for b in self.raw.get("locals", []) for k, v in b.items()}
        self.resources = {(t, n): body for b in self.raw.get("resource", []) for t, named in b.items() for n, body in named.items()}
        self.data = {(t, n): body for b in self.raw.get("data", []) for t, named in b.items() for n, body in named.items()}

    # ---- expression resolution (the subset used by the module) ----------------------------------------
    def resolve(self, value):
        if isinstance(value, list):
            return [self.resolve(v) for v in value]
        if not isinstance(value, str):
            return value
        return re.sub(r"\$\{([^{}]+)\}", lambda m: str(self._expr(m.group(1).strip())), value)

    def _expr(self, e: str):
        m = re.fullmatch(r'replace\((.+?),\s*"(.*?)",\s*"(.*?)"\)', e)
        if m:
            return str(self._expr(m.group(1))).replace(m.group(2), m.group(3))
        if e.startswith("var."):
            return self.vars[e[4:]]
        if e.startswith("local."):
            return self.resolve(self.locals[e[6:]])
        m = re.fullmatch(r"aws_iam_openid_connect_provider\.(\w+)\.arn", e)
        if m:
            url = self.resolve(self.resources[("aws_iam_openid_connect_provider", m.group(1))]["url"])
            return f"arn:aws:iam::{self.vars['account_id']}:oidc-provider/{url.replace('https://', '')}"
        m = re.fullmatch(r"data\.aws_iam_policy_document\.(\w+)\.json", e)
        if m:
            return f"<policy:{m.group(1)}>"
        raise ValueError(f"unsupported expression {e}")

    def statements(self, doc_name: str) -> list[dict]:
        out = []
        for s in self.data[("aws_iam_policy_document", doc_name)].get("statement", []):
            out.append({
                "effect": s.get("effect", "Allow"),
                "actions": self.resolve(s.get("actions", [])),
                "principals": [{"type": p["type"], "identifiers": self.resolve(p["identifiers"])} for p in s.get("principals", [])],
                "conditions": [{"test": c["test"], "variable": self.resolve(c["variable"]), "values": self.resolve(c["values"])}
                               for c in s.get("condition", [])],
            })
        return out

    def trust_doc_of(self, role: str) -> str:
        ref = self.resources[("aws_iam_role", role)]["assume_role_policy"]
        return re.fullmatch(r"\$\{data\.aws_iam_policy_document\.(\w+)\.json\}", ref).group(1)


def _match(test: str, actual, expected: list[str]) -> bool:
    if actual is None:
        return False                                    # a condition on a missing key does not match
    if test == "StringEquals":
        return actual in expected
    if test == "StringLike":
        return any(fnmatch.fnmatchcase(actual, pattern) for pattern in expected)
    raise ValueError(f"condition operator {test} not modelled")


def evaluate(statements: list[dict], principal: tuple[str, str], action: str, context: dict) -> tuple[bool, str]:
    """Implicit deny unless some Allow statement matches principal, action and every condition.
    Any matching Allow suffices, so a statement whose conditions fail does not stop later statements.
    Explicit Deny statements are not modelled: the trust policies of Lab 22 contain none."""
    first_failure = None
    for s in statements:
        if s["effect"] != "Allow" or action not in s["actions"]:
            continue
        if not any(p["type"] == principal[0] and principal[1] in p["identifiers"] for p in s["principals"]):
            continue
        failed = [c["variable"] for c in s["conditions"] if not _match(c["test"], context.get(c["variable"]), c["values"])]
        if not failed:
            return True, "allowed"
        first_failure = first_failure or f"condition not satisfied: {failed[0]}"   # keep looking; report if none allows
    return False, first_failure or "no statement allows this principal and action (implicit deny)"


def web_identity_context(provider_host: str, claims: dict) -> dict:
    """The condition keys STS exposes for AssumeRoleWithWebIdentity are prefixed with the provider host."""
    ctx = {f"{provider_host}:sub": claims.get("sub")}
    aud = claims.get("aud")
    ctx[f"{provider_host}:aud"] = aud if isinstance(aud, str) else (aud[0] if aud else None)
    return ctx


def lint(module: Module) -> list[str]:
    """Findings for trust policies that federate web identities, plus module hygiene."""
    findings = []
    for (t, name), _ in module.data.items():
        if t != "aws_iam_policy_document":
            continue
        for s in module.statements(name):
            if "sts:AssumeRoleWithWebIdentity" not in s["actions"]:
                continue
            keys = {c["variable"].rsplit(":", 1)[-1]: c for c in s["conditions"]}
            if "aud" not in keys:
                findings.append(f"{name}: web identity trust without an aud condition")
            if "sub" not in keys:
                findings.append(f"{name}: web identity trust without a sub condition")
            else:
                c = keys["sub"]
                if c["test"] != "StringEquals" or any("*" in v or "?" in v for v in c["values"]):
                    findings.append(f"{name}: sub condition uses wildcards ({c['test']} {c['values']})")
            for p in s["principals"]:
                if "*" in p["identifiers"]:
                    findings.append(f"{name}: principal '*'")
    tf = module.raw.get("terraform", [{}])[0]
    pins = tf.get("required_providers", [{}])[0]
    aws = pins.get("aws", {}) if isinstance(pins, dict) else {}
    if not str(aws.get("version", "")).startswith("~>"):
        findings.append("aws provider version is not pinned with ~>")
    if "required_version" not in tf:
        findings.append("terraform required_version missing")
    for block in module.raw.get("provider", []):
        for _, body in block.items():
            if any(k in body for k in ("access_key", "secret_key", "token")):
                findings.append("credentials in provider block")
    return findings
