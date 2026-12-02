"""Lab 24 — Istio peer authentication and authorization policies: a checker and a teaching model of enforcement
(Chapter 36).

The checker validates manifests against the subset of the Istio security API this lab uses (field names, modes,
actions) and against Enterprise One's rules. The model evaluates a request the way Istio documents it: the narrowest
PeerAuthentication applies (port-level, then workload, namespace, mesh), UNSET inherits and the mesh default is
PERMISSIVE; then CUSTOM (not modelled), DENY and ALLOW policies — any matching DENY denies; if ALLOW policies select the
workload, a request must match one of them; with no policies, requests are allowed. Teaching model, not Envoy
(recorded deviation: no cluster in the authoring environment).
"""
from dataclasses import dataclass, field

import yaml

ROOT_NAMESPACE = "istio-system"
SOURCE_FIELDS = {"principals", "notPrincipals", "requestPrincipals", "notRequestPrincipals", "namespaces", "notNamespaces",
                 "ipBlocks", "notIpBlocks", "remoteIpBlocks", "notRemoteIpBlocks"}
OPERATION_FIELDS = {"hosts", "notHosts", "ports", "notPorts", "methods", "notMethods", "paths", "notPaths"}
SPEC_FIELDS = {"PeerAuthentication": {"selector", "mtls", "portLevelMtls"},
               "AuthorizationPolicy": {"selector", "targetRef", "targetRefs", "action", "provider", "rules"},
               "RequestAuthentication": {"selector", "targetRef", "targetRefs", "jwtRules"}}
MODES = {"UNSET", "DISABLE", "PERMISSIVE", "STRICT"}
ACTIONS = {"ALLOW", "DENY", "AUDIT", "CUSTOM"}


def load(paths) -> list[dict]:
    docs = []
    for p in paths:
        with open(p) as f:
            docs += [d for d in yaml.safe_load_all(f) if d and "kind" in d]
    return docs


def check(docs: list[dict], trust_domains: set[str], production_namespaces: set[str]) -> list[str]:
    findings = []
    has_mesh_strict = False
    deny_all = {d["metadata"]["namespace"] for d in docs if d["kind"] == "AuthorizationPolicy" and not d.get("spec")}
    for d in docs:
        kind, name, ns = d["kind"], d["metadata"]["name"], d["metadata"].get("namespace", "default")
        where = f"{kind} {ns}/{name}"
        if d.get("apiVersion") not in ("security.istio.io/v1", "security.istio.io/v1beta1"):
            findings.append(f"{where}: unexpected apiVersion {d.get('apiVersion')}")
        spec = d.get("spec") or {}
        unknown = set(spec) - SPEC_FIELDS.get(kind, set())
        if unknown:
            findings.append(f"{where}: unknown spec fields {sorted(unknown)}")
        if kind == "PeerAuthentication":
            mode = (spec.get("mtls") or {}).get("mode", "UNSET")
            if mode not in MODES:
                findings.append(f"{where}: invalid mode {mode}")
            if ns == ROOT_NAMESPACE and "selector" not in spec and mode == "STRICT":
                has_mesh_strict = True
            if ns in production_namespaces and mode in ("PERMISSIVE", "DISABLE"):
                findings.append(f"{where}: {mode} mTLS in a production namespace")
        if kind == "AuthorizationPolicy":
            action = spec.get("action", "ALLOW")
            if action not in ACTIONS:
                findings.append(f"{where}: invalid action {action}")
            for rule in spec.get("rules", []):
                for f in rule.get("from", []):
                    src = f.get("source", {})
                    bad = set(src) - SOURCE_FIELDS
                    if bad:
                        findings.append(f"{where}: unknown source fields {sorted(bad)}")
                    for p in src.get("principals", []):
                        if p == "*" and action == "ALLOW":
                            findings.append(f"{where}: ALLOW for any authenticated principal")
                        elif p != "*" and p.split("/", 1)[0] not in trust_domains:
                            findings.append(f"{where}: principal {p} outside trusted domains")
                    if src.get("notPrincipals") and action == "ALLOW":
                        findings.append(f"{where}: ALLOW with notPrincipals (allow-list by exclusion)")
                for t in rule.get("to", []):
                    op = t.get("operation", {})
                    bad = set(op) - OPERATION_FIELDS
                    if bad:
                        findings.append(f"{where}: unknown operation fields {sorted(bad)}")
                    if (action == "DENY" and op.get("paths")) or (action == "ALLOW" and op.get("notPaths")):
                        findings.append(f"{where}: path-based {action} is fragile to normalisation; prefer ALLOW with paths")
    if not has_mesh_strict:
        findings.append("no mesh-wide STRICT PeerAuthentication in the root namespace")
    for ns in production_namespaces - deny_all:
        findings.append(f"namespace {ns} has no default-deny (allow-nothing) policy")
    return findings


@dataclass
class Request:
    namespace: str
    labels: dict
    port: int
    mtls: bool
    peer: str | None = None            # source.principal, e.g. prod.enterprise-one.example/ns/payments/sa/payments-api
    method: str = "GET"
    path: str = "/"
    jwt: str | None = None             # "valid", "invalid" or None
    request_principal: str | None = None
    extra: dict = field(default_factory=dict)


def _selected(doc, req) -> bool:
    ns = doc["metadata"].get("namespace")
    sel = (doc.get("spec") or {}).get("selector", {}).get("matchLabels")
    if ns == ROOT_NAMESPACE and not sel:
        return True                                                      # mesh-wide
    if ns != req.namespace:
        return False
    return not sel or all(req.labels.get(k) == v for k, v in sel.items())


def mtls_mode(docs, req) -> str:
    pas = [d for d in docs if d["kind"] == "PeerAuthentication" and _selected(d, req)]
    def scope(d):
        ns, sel = d["metadata"].get("namespace"), (d.get("spec") or {}).get("selector")
        return 2 if sel else (1 if ns != ROOT_NAMESPACE else 0)
    for d in sorted(pas, key=scope, reverse=True):                       # narrowest first
        spec = d.get("spec") or {}
        port = (spec.get("portLevelMtls") or {}).get(req.port) or (spec.get("portLevelMtls") or {}).get(str(req.port))
        if port and port.get("mode", "UNSET") != "UNSET":
            return port["mode"]                                          # port-level setting wins for that port
        mode = (spec.get("mtls") or {}).get("mode", "UNSET")
        if mode != "UNSET":
            return mode
    return "PERMISSIVE"                                                   # mesh default


def _match_value(value, patterns) -> bool:
    if value is None:
        return False
    for p in patterns:
        if p == "*" or p == value or (p.endswith("*") and value.startswith(p[:-1])) or (p.startswith("*") and value.endswith(p[1:])):
            return True
    return False


def _rule_matches(rule, req, aliases) -> bool:
    peer = req.peer
    if peer and aliases:                                                 # trust-domain aliases: treat alias as equal
        td, rest = peer.split("/", 1)
        if td in aliases:
            peer = f"{aliases[td]}/{rest}"
    for f in rule.get("from", []) or [{}]:
        src = f.get("source", {})
        ok = True
        if "principals" in src and not _match_value(peer, src["principals"]):
            ok = False
        if "notPrincipals" in src and _match_value(peer, src["notPrincipals"]):
            ok = False
        if "requestPrincipals" in src and not _match_value(req.request_principal, src["requestPrincipals"]):
            ok = False
        if "notRequestPrincipals" in src and _match_value(req.request_principal, src["notRequestPrincipals"]):
            ok = False
        if "namespaces" in src and not (peer and _match_value(peer.split("/")[2], src["namespaces"])):
            ok = False
        if ok:
            break
    else:
        return False
    for t in rule.get("to", []) or [{}]:
        op = t.get("operation", {})
        if "methods" in op and not _match_value(req.method, op["methods"]):
            continue
        if "paths" in op and not _match_value(req.path, op["paths"]):
            continue
        if "notPaths" in op and _match_value(req.path, op["notPaths"]):
            continue
        return True
    return False


def decide(docs: list[dict], req: Request, trust_domain: str = "prod.enterprise-one.example",
           aliases: tuple = ()) -> tuple[bool, str]:
    mode = mtls_mode(docs, req)
    if mode == "STRICT" and not req.mtls:
        return False, "connection rejected: STRICT mTLS and the client sent plaintext"
    if not req.mtls:
        req.peer = None                                                  # no peer identity without mTLS
    if req.jwt == "invalid":
        return False, "401: invalid JWT rejected by RequestAuthentication"
    alias_map = {a: trust_domain for a in aliases}
    policies = [d for d in docs if d["kind"] == "AuthorizationPolicy" and _selected(d, req)]
    for d in policies:
        if (d.get("spec") or {}).get("action") == "DENY" and any(_rule_matches(r, req, alias_map) for r in d["spec"].get("rules", [])):
            return False, f"denied by DENY policy {d['metadata']['name']}"
    allows = [d for d in policies if (d.get("spec") or {}).get("action", "ALLOW") == "ALLOW"]
    if not allows:
        return True, "allowed: no ALLOW policy selects this workload"
    for d in allows:
        if any(_rule_matches(r, req, alias_map) for r in (d.get("spec") or {}).get("rules", [])):
            return True, f"allowed by {d['metadata']['name']}"
    return False, "denied: no ALLOW policy matched"
