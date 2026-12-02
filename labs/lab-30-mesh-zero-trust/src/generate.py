"""Lab 30 - generate default-deny, identity-based mesh policy from the service catalogue (teaching code, Python 3.13).

Two layers, both default deny:
  * Istio (C-21): mesh-wide STRICT mTLS, an allow-nothing policy per namespace, and one ALLOW per catalogue edge
    naming the caller's SPIFFE principal, methods and paths (AZ-06).
  * Kubernetes NetworkPolicy: a default-deny ingress per namespace and one ingress rule per edge (L3/L4 outer layer;
    it narrows reachability but cannot tell two workloads apart by identity).
The output is verified with Lab 24's checker and its teaching model of Istio's evaluation.
"""
import yaml


def principal(td, svc):
    return f"{td}/ns/{svc['namespace']}/sa/{svc['service_account']}"


def generate(cat: dict) -> tuple[list[dict], list[dict]]:
    td, svcs = cat["trust_domain"], {s["name"]: s for s in cat["services"]}
    namespaces = sorted({s["namespace"] for s in svcs.values()})
    mesh = [{"apiVersion": "security.istio.io/v1", "kind": "PeerAuthentication",
             "metadata": {"name": "default", "namespace": "istio-system"}, "spec": {"mtls": {"mode": "STRICT"}}}]
    net = []
    for ns in namespaces:
        mesh.append({"apiVersion": "security.istio.io/v1", "kind": "AuthorizationPolicy",
                     "metadata": {"name": "allow-nothing", "namespace": ns}, "spec": {}})
        net.append({"apiVersion": "networking.k8s.io/v1", "kind": "NetworkPolicy",
                    "metadata": {"name": "default-deny-ingress", "namespace": ns},
                    "spec": {"podSelector": {}, "policyTypes": ["Ingress"]}})
    by_target: dict[str, list] = {}
    for e in cat["edges"]:
        if e["from"] not in svcs or e["to"] not in svcs:
            raise ValueError(f"edge {e} names a service that is not in the catalogue")
        by_target.setdefault(e["to"], []).append(e)
    for target, edges in sorted(by_target.items()):
        t = svcs[target]
        rules = [{"from": [{"source": {"principals": [principal(td, svcs[e["from"]])]}}],
                  "to": [{"operation": {"methods": e["methods"], "paths": e["paths"]}}]} for e in edges]
        mesh.append({"apiVersion": "security.istio.io/v1", "kind": "AuthorizationPolicy",
                     "metadata": {"name": f"{target}-catalogue", "namespace": t["namespace"]},
                     "spec": {"selector": {"matchLabels": {"app": target}}, "action": "ALLOW", "rules": rules}})
        net.append({"apiVersion": "networking.k8s.io/v1", "kind": "NetworkPolicy",
                    "metadata": {"name": f"{target}-ingress", "namespace": t["namespace"]},
                    "spec": {"podSelector": {"matchLabels": {"app": target}}, "policyTypes": ["Ingress"],
                             "ingress": [{"from": [{"namespaceSelector": {"matchLabels": {"kubernetes.io/metadata.name": svcs[e["from"]]["namespace"]}},
                                                    "podSelector": {"matchLabels": {"app": e["from"]}}} for e in edges],
                                          "ports": [{"protocol": "TCP", "port": t["port"]}]}]}})
    return mesh, net


def network_allows(net: list[dict], src: dict, dst: dict) -> bool:
    """Teaching evaluation of the generated NetworkPolicies (podSelector/namespaceSelector by labels only)."""
    selecting = [p for p in net if p["metadata"]["namespace"] == dst["namespace"]
                 and all(dst.get("labels", {}).get(k) == v for k, v in p["spec"]["podSelector"].get("matchLabels", {}).items())]
    if not selecting:
        return True                                   # Kubernetes: no policy selects the pod -> all ingress allowed
    for p in selecting:
        for rule in p["spec"].get("ingress", []):
            for peer in rule["from"]:
                ns_ok = peer["namespaceSelector"]["matchLabels"]["kubernetes.io/metadata.name"] == src["namespace"]
                pod_ok = all(src.get("labels", {}).get(k) == v for k, v in peer["podSelector"]["matchLabels"].items())
                if ns_ok and pod_ok and any(pt["port"] == dst["port"] for pt in rule["ports"]):
                    return True
    return False


def dump(docs: list[dict]) -> str:
    return yaml.safe_dump_all(docs, sort_keys=False)
