# Lab 24 — Istio strict mTLS and authorization policies

**Chapter:** 36 · **Environment:** local (L; planned K) · **Status:** validated on 2026-11-23 — Python 3.13, PyYAML 6.0.3; 12 tests pass.

**Deviation from the lab plan (recorded):** the plan applies the manifests to Istio 1.31.x clusters with SPIRE identities and multi-cluster. No cluster or container runtime is available in the authoring environment, so the lab (1) validates the manifests against the subset of the Istio security API they use and against Enterprise One's rules, and (2) evaluates requests with a **labelled teaching model** of Istio's documented semantics (PeerAuthentication precedence and port-level settings; CUSTOM → DENY → ALLOW evaluation; implicit deny when ALLOW policies exist; RequestAuthentication accepting requests without tokens; trust-domain aliases). It is not Envoy. Closure: apply `manifests/good/` to an Istio 1.32 cluster and run the same request matrix with real traffic (Chapter 59, Lab 42).

## 1. Objective

- Mesh-wide `STRICT` PeerAuthentication in the root namespace; `allow-nothing` default deny per namespace.
- `ledger` accepts only `POST /entries` from `payments-api` (AZ-06); the analytics namespace is denied explicitly by identity.
- `payments-api` validates customer JWTs (RequestAuthentication) and **denies requests without a token** (DENY with `notRequestPrincipals: ["*"]`).
- Trust-domain migration with `trustDomainAliases`.
- A checker that flags PERMISSIVE in production, ALLOW with `notPrincipals`, path-based DENY, `principals: ["*"]`, foreign trust domains, unknown fields, and missing mesh-wide STRICT or default deny.

## 2. Structure and commands

```text
lab-24-istio-mtls/
├── Makefile
├── README.md
├── manifests/good/        mesh-config.yaml, peer-authentication.yaml, payments-authz.yaml, gateway-jwt.yaml
├── manifests/bad/         misconfigured.yaml — deliberately vulnerable, laboratory use only
├── src/mesh_policy.py     load, check, mtls_mode, decide (teaching model)
└── tests/test_mesh.py     12 tests
```

```sh
cd labs/lab-24-istio-mtls
make test       # Ran 12 tests ... OK
```

## 3. Security checks

| Test | What a failure would mean |
|---|---|
| Good manifests pass; mesh config trust domain and alias | The reference configuration itself violates policy |
| Bad manifests produce eight specific findings | Misconfigurations reach clusters unnoticed |
| payments-api → POST /entries allowed | — (baseline) |
| Another workload denied by default deny; wrong method denied | Implicit allow inside the namespace |
| Plaintext rejected under STRICT | Non-mesh or attacker pods talk to services without identity |
| DENY evaluated before a mistaken allow-all | One permissive policy overrides explicit denies |
| PERMISSIVE namespace: plaintext carries no principal, principal rules deny | Misreading PERMISSIVE as safe |
| Port-level STRICT on a PERMISSIVE workload enforced | The class of bug fixed in ISTIO-SECURITY-2026-009 |
| Old trust domain accepted only with an alias | Migration breaks traffic, or aliases left forever |
| Missing JWT denied only because of the DENY rule; invalid JWT rejected | RequestAuthentication mistaken for "token required" |
| No policies → allow | (documents the default) |

## 4. Limits

No Envoy, no SDS, no CUSTOM (ext_authz) policies, no ambient waypoints, simplified string matching; the checker knows only the fields these manifests use.

## Change log

- **2026-11-24 (kind check).** Added `kind/` and `make kind-mesh` (LV-06): Istio 1.32.0 (minimal profile) in a throwaway kind cluster; Listing 36.1 applied unchanged; plaintext from a non-meshed client accepted before (PERMISSIVE) and refused after (STRICT), mesh-to-mesh still served. Not yet run against a cluster — results to be recorded here.
- **2026-11-24 — Validated on Istio (LV-06).** Istio 1.32.0 (minimal profile) on Kubernetes v1.37.0 (kind): `manifests/good/peer-authentication.yaml` (Listing 36.1) accepted unchanged; plaintext from a non-meshed client returned 200 before (PERMISSIVE) and failed after (`000`, STRICT), mesh-to-mesh 200 throughout. The run reported 6/7 because the script looked for `istio-proxy` only in `containers`; Istio injects it as a native sidecar (init container with `restartPolicy: Always`) by default since 1.27. Check fixed to accept either placement.
