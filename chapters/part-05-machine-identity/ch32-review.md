# Chapter 32 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-23 · **Status after review:** TECHNICAL REVIEW (independent review not yet run)

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | All spec topics: SPIFFE and SPIRE architecture, trust domains, node and workload attestation, SPIFFE IDs, X.509-SVID, JWT-SVID, Workload API, bundles, federation, rotation, production deployment. |
| 2 Technical accuracy | Pass (self), ◐ | SPIFFE ID, SVID, bundle, Workload API/Endpoint, federation rules ✔ (C32-03, C29-07, C29-08, C32-05); SPIRE plugins, defaults and rotation ✔ (C32-01, C32-04); CVE-2021-27098 ✔ (C32-02); graduation ✔ (C29-04). ◐: SPIRE 1.16.0 release date; SPIFFE project start 2016–2017; SPIFFE CSI driver named from prior knowledge. |
| 3 Security | Pass (self) | Threat-model Table 32.5; attack points in 32.3, 32.4.6 and Figure 32.2's attack mode. |
| 4 Diagrams | Pass | Mermaid 32.1 (deployment) parses; interactive 32.2 (SPIRE flow stepper, normal and attacks) with static table. |
| 5 Implementation | Pass | Lab 21: 11 tests; teaching model with real SO_PEERCRED attestation and py-spiffe 0.4.0 validation. Listing 32.1 verbatim. Deviation: SPIRE binaries not obtainable. |
| 10 Independent review | **Not yet run** | — |

Decision: ADR-003 accepted (single production trust domain with nested servers). Probe points: Enterprise One path conventions for non-Kubernetes workloads are a design choice.

## Independent review — disposition (v0.2.0, 2026-11-23)

Review: `ch32-independent-review.md` (APPROVE WITH MINOR REVISIONS; Critical 0, Major 0, Minor 4, Nit 1). Pre-review copy: `archive/ch32-v0.1.0-prereview/`.

| Finding | Disposition |
|---|---|
| R32-01 | Fixed: Figure 32.1 label "Service catalogue pipeline LF-06"; Mermaid re-extracted and HTML figure regenerated (`mmdfigs.py --check` up to date). |
| R32-02 | Fixed: start year removed; CNCF sandbox March 2018 ✔. |
| R32-03 | Fixed: upstream-authority rotation nuance in §32.4.7. |
| R32-04 | Fixed: metadata extended. |
| R32-05 | Fixed: SPIRE 1.16.0 sentence restated from the release notes (no date); CSI driver ✔. |

Lab 21: 11 tests pass (no code change). Listing 32.1 verbatim. Mermaid 1/1. No ◐ remains.

## Rules retrofit (2026-11-23)

**Added or changed**

- Section 32.2.1 Where this sits: Figure 32.0, CD-6 highlight (`ch32-where`; AGENT, C-22, WLA, WLB, C-25, C-26, ONPREM) and a paragraph naming what crosses outward (X.509-SVIDs via SDS to the mesh, JWT-SVIDs to proxies and cloud federation, bundles via federation) and inward (registration entries from LF-06 and LF-10). Former 32.2.1–32.2.2 renumbered (no references elsewhere).
- Section 32.5.3 (new, extends FS-05): eight numbered steps — registration via the pipeline, server chain, `k8s_psat` node attestation, CSI socket delivery, workload attestation, issuance with the parent check, use, rotation and records; failure branch: root on one node (blast radius, detection, eviction, the one-hour window, dedicated node pools). N.5 prose 140 → 759 words.
- Section 32.7.3 When not to use it: single-cluster mesh-only estates; cloud-API-only needs; nodes you do not control; JWT-SVIDs as general API tokens; one domain across organisations or environments; join tokens in production.
- Metadata: version 0.2.0, status, `editorial_rules: 2026-11-23`, revision note.

**Gate 11 self-check**

| Item | Result |
|---|---|
| Rule 1 — why, problem, predecessors and their limits | 32.1.1 (per-platform identities, secret bootstrap), 32.1.2, 32.7.2 |
| Rule 1 — where to use / not use | 32.7.1 (Table 32.4); 32.7.3 |
| Rule 2 — N.2.1 Where this sits | 32.2.1, Figure 32.0 (CD-6) |
| Rule 2 — shown in an Enterprise One flow | 32.5.3 (AF-09 feeding AF-12) |
| Rule 3 — canonical diagrams only for architecture | Figure 32.0; Figure 32.1 is the SPIRE deployment topology (kept, captioned against ADR-003; component labels now use Enterprise One identifiers correctly); 32.2 stepper |
| Rule 4 — complete numbered walkthrough + failure branch | 32.5.3 |
| Rule 4 — flagship scenario | Extends FS-05 (owner Ch 30) as the table in §3A.4 requires |
| Rule 5 — When not to use it | 32.7.3 (six) |
| Rule 5 — belief corrections | None owned; "mesh not always required" (Ch 36) consistent with the first bullet |

**Independent-style check of the new text only**

- Steps restate C32-01, C32-04, C29-08, ADR-003 and Section 31.5.3; agent eviction is described without asserting command names.
- Identifiers: C-20, C-21, C-22, C-25, C-26, C-29, C-35, C-38, AF-09, AF-12, LF-06, LF-10, TB-4, TB-7, TB-9.

**Status: COMPLETE (v0.2.0)**
