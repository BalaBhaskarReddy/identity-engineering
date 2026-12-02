# Chapter 36 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-23 · **Status after review:** TECHNICAL REVIEW (independent review not yet run)

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | All 13 spec topics: mesh architecture, Istio, Envoy, control and data plane, workload identity, mTLS, peer authentication, request authentication, authorization policies, trust-domain migration, certificate rotation, Zero Trust service communication, multi-cluster identity. |
| 2 Technical accuracy | Pass (self), ◐ | Supported releases ✔ (C36-01; discrepancy with Phase 1 row 29 recorded); ambient GA ✔ (C36-02); security concepts ✔ (C36-03); bulletins 2026-009 and 2021-006 ✔ (C36-04, C36-05); SPIRE SDS ✔ (C32-04). ◐: Envoy (2016) and Istio (2017) origins; `trustDomainAliases` semantics from the migration task (not re-read); 2026-008 eMudhra details not analysed. |
| 3 Security | Pass (self) | Threat-model Table 36.4; attack points in Figure 36.2's misconfiguration mode. |
| 4 Diagrams | Pass | Mermaid 36.1 (mesh architecture) parses; interactive 36.2 (mesh path stepper) with static table. |
| 5 Implementation | Pass | Lab 24: 12 tests (checker + teaching model). Listing 36.1 (YAML) verbatim (checked by script); Listing 36.2 verbatim (listing.py OK). Deviation: no cluster; manifests validated and modelled, not applied. Drafting finding: the first good manifest used a path-based DENY, which the checker flagged; replaced by a DENY by namespace. |
| 10 Independent review | **Not yet run** | — |

Decision recorded in text: ambient for channels and analytics namespaces, sidecar for payments (Enterprise One open item "sidecar vs ambient"); ADR-012 not yet written.

## Independent review — disposition (v0.2.0, 2026-11-23)

Review: `ch36-independent-review.md` (APPROVE WITH MINOR REVISIONS; Critical 0, Major 0, Minor 2, Nit 2). Pre-review copy: `archive/ch36-v0.1.0-prereview/`.

| Finding | Disposition |
|---|---|
| R36-01 | Fixed: §36.4.7 describes ISTIO-SECURITY-2026-008 from the bulletin. |
| R36-02 | Fixed: metadata extended. |
| R36-03 | Fixed: alias semantics quoted; `cluster.local` recommendation added. |
| R36-04 | Fixed: Envoy (September 2016) and Istio (May 2017) ✔. |

Lab 24: 12 tests pass (no code change). Listings 36.1 (YAML) and 36.2 verbatim. Mermaid 1/1. No ◐ remains. ADR-012 (sidecar vs ambient) remains unwritten — the decision is recorded in Table 36.3.

## Rules retrofit (2026-11-23)

**Added or changed**

- Section 36.2.1 Where this sits: Figure 36.0, CD-5 highlight (`ch36-where`; C-21, SVC, C-15, C-14, C-18, C-38, C-29) — chosen over CD-6 because CD-6 does not depict the mesh; the paragraph names the identity source on CD-6 (SPIRE via SDS, Figure 32.0), the policy pipeline, CUSTOM ext_authz to C-15, the in-service transaction decision and the edge token. Former 36.2.1–36.2.2 renumbered (no references elsewhere).
- Section 36.5.3 (new, extends FS-05): eight numbered steps — catalogue edge to generated policy, CI checks, istiod rollout with AUDIT first, identities via SDS, STRICT connection, CUSTOM/DENY/ALLOW evaluation at the receiving proxy, in-service decision, records; failure branch: protection configured but not applied (PERMISSIVE namespace; ISTIO-SECURITY-2026-009; ambient layer-7 rule without a waypoint). N.5 prose 113 → 694 words.
- Section 36.7.3 When not to use it (owned correction — a service mesh is not always required): small estates (library mTLS); north-south only (gateway); unmeshable workloads (SPIRE or platform identity); the mesh as business authorization (mTLS-not-authorization, owner Ch 31); network policy as a substitute; ambient where layer 7 is needed everywhere.
- Metadata: version 0.2.0, status, `editorial_rules: 2026-11-23`, revision note.

**Gate 11 self-check**

| Item | Result |
|---|---|
| Rule 1 — why, problem, predecessors and their limits | 36.1.1 (shared libraries, sidecars, sidecar costs → ambient; bulletins), 36.1.2 |
| Rule 1 — where to use / not use | 36.7.1 (Table 36.3); 36.7.3 |
| Rule 2 — N.2.1 Where this sits | 36.2.1, Figure 36.0 (CD-5; CD-6 named for identity) |
| Rule 2 — shown in an Enterprise One flow | 36.5.3 (AF-12, AZ-06; FS-05) |
| Rule 3 — canonical diagrams only for architecture | Figure 36.0; Figure 36.1 (mesh internals: istiod, sidecars, ztunnel, waypoints, SDS) kept as the component detail CD-5 summarises as one node; 36.2 stepper |
| Rule 4 — complete numbered walkthrough + failure branch | 36.5.3 |
| Rule 4 — flagship scenario | Extends FS-05 (owner Ch 30) as §3A.4 requires |
| Rule 5 — When not to use it | 36.7.3 (six) |
| Rule 5 — belief corrections | Owner of "a service mesh is not always required": 36.7.3; also mTLS-not-authorization (also Ch 36): 36.7.3 and the failure branch |

**Independent-style check of the new text only**

- Policy names and rules restate Lab 24's `manifests/good/payments-authz.yaml`; evaluation order restates C36-03; the 2026-009 description restates C36-04.
- Identifiers: C-14, C-15, C-18, C-21, C-29, C-38, AF-09, AF-12, AZ-01, AZ-02, AZ-06, TB-4.

**Status: COMPLETE (v0.2.0)**

## Local validation (2026-11-24)

LV-06: Listing 36.1 applied unchanged to Istio 1.32.0 on Kubernetes v1.37.0 (kind, author's machine). Plaintext calls from outside the mesh were accepted under the default PERMISSIVE mode and refused once the listing was applied; mesh-to-mesh calls kept working over mTLS. The listing and the chapter's description of STRICT mode are confirmed. (The run's one failed check was the test script's sidecar detection, which missed Istio's native-sidecar injection; fixed in `labs/lab-24-istio-mtls/kind/lv06-mesh.sh`. The chapter makes no claim about where the proxy container is placed.)
