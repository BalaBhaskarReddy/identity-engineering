# Lab 30 — Service mesh Zero Trust: default deny generated from the service catalogue

**Chapter:** 39 (extends Lab 24 of Chapter 36) · **Environment:** local (L; the plan said K) · **Status:** validated on 2026-11-23 — Python 3.13, PyYAML; 7 tests pass.

**Deviation from the lab plan (recorded):** the plan called for Istio AuthorizationPolicies on a cluster. No cluster is available, so — like Lab 24 — the generated manifests are checked with Lab 24's checker and evaluated with Lab 24's labelled teaching model of Istio's documented semantics; the NetworkPolicy evaluation is a labelled teaching model too (label selectors and ports only). Closure: apply to an Istio 1.32 cluster with Lab 42. Service names are illustrative.

## 1. Objective

- Generate both layers from one source of truth (`catalogue/services.yaml`): Istio mesh-wide STRICT mTLS, `allow-nothing` per namespace and one ALLOW per callee listing each caller's SPIFFE principal, methods and paths; Kubernetes default-deny ingress and one ingress rule per callee.
- Prove the policy equals the catalogue: every edge allowed, every other pair of services denied, wrong operations denied, plaintext refused before policy.
- Show the limit of the network layer: a pod that carries the caller's labels passes NetworkPolicy; only the identity check in the mesh stops it.

## 2. Structure and commands

```text
lab-30-mesh-zero-trust/
├── Makefile
├── README.md
├── catalogue/services.yaml   services and allowed calls
├── src/generate.py           generate(), network_allows(), dump()
└── tests/test_generate.py    7 tests (imports Lab 24's check() and decide())
```

```sh
cd labs/lab-30-mesh-zero-trust
make test     # Ran 7 tests ... OK
```

## 3. Security checks

| Test | What a failure would mean |
|---|---|
| Generated policy passes Lab 24's checker | Permissive mode, allow-by-exclusion or a missing default deny slipped into generated policy |
| Every catalogue edge allowed | Default deny breaks real dependencies (the most common reason teams switch it off) |
| Nothing outside the catalogue allowed | Lateral movement between services is possible |
| Allowed pair, wrong operation | Reachability is mistaken for authorization |
| Plaintext rejected | A pod outside the mesh bypasses identity |
| Label impostor passes the network layer, not the mesh | Network policy alone treated as workload identity |
| Unknown service in an edge | The generator invents principals |

## 4. Limits

No egress policy, no ambient waypoints, no multi-cluster; in-service transaction checks are Chapter 30's.
