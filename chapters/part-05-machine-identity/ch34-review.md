# Chapter 34 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-23 · **Status after review:** TECHNICAL REVIEW (independent review not yet run)

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | All 11 spec topics: client credentials, confidential clients, client secrets, Private Key JWT, mTLS client authentication, workload OAuth, token exchange, client registration, credential rotation, service authorization, M2M security patterns. |
| 2 Technical accuracy | Pass (self), ◐ | RFC 10070 ✔ (R44-09); RFC 8705 ✔ (C14-01); Salesloft Drift ✔ (C34-01). ◐ (prior knowledge, stable RFC text): RFC 6749 §4.4.3 refresh-token SHOULD NOT; RFC 8705 §2.1 metadata names; RFC 8707 `invalid_target`; FAPI 2.0 client authentication requirement as summarised from Chapter 20. |
| 3 Security | Pass (self) | Threat-model Table 34.6; attack points in Figure 34.1 and Figure 34.2. |
| 4 Diagrams | Pass | Mermaid 34.1 (partner M2M sequence) parses; interactive 34.2 (methods × threats, cards) with static table. |
| 5 Implementation | Pass | Lab 17: 11 tests over real HTTPS (found and fixed a missing public-client check during drafting); Lab 18: 7 tests extending Lab 05. Listing 34.1 verbatim. Deviation: Python teaching AS instead of Keycloak. |
| 10 Independent review | **Not yet run** | — |

Probe points: the Basic header in §34.4.1 decodes to an illustrative client ID and secret (labelled); 5-minute partner token lifetime is Enterprise One policy.

## Independent review — disposition (v0.2.0, 2026-11-23)

Review: `ch34-independent-review.md` (APPROVE WITH MINOR REVISIONS; Critical 0, Major 0, Minor 3, Nit 1). Pre-review copy: `archive/ch34-v0.1.0-prereview/`.

| Finding | Disposition |
|---|---|
| R34-01 | Fixed: §34.8.1 — partner certificates from the partner's CA in a separate partner trust store. |
| R34-02 | Fixed: §34.4.7 — AZ-02 decided by C-15. |
| R34-03 | Fixed: metadata extended. |
| R34-04 | Fixed: RFC 6749, 8705 and 8707 details quoted and ✔. |

Labs 17 (11) and 18 (7) pass, no code change. Listing 34.1 verbatim. Mermaid 1/1. No ◐ remains.

## Rules retrofit (2026-11-23)

**Added or changed**

- Section 34.2.1 Where this sits: Figure 34.0, CD-6 highlight (`ch34-where`; PART, C-07, C-26, C-25, C-22, WLA) and a paragraph naming what crosses (partner certificate or assertion → bound token → gateway and PDP on CD-5), the inventory, and the neighbours that are deliberately not OAuth (AF-12, AF-10, AF-14) and the token-exchange alternative (C-17). Former 34.2.1–34.2.2 renumbered (no references elsewhere).
- Section 34.5.3 (new): nine numbered steps of partner `northwind-pay` — onboarding and registration (LF-08), token request, client authentication and policy at C-07, issuance with `cnf`, gateway admission (AZ-01) with binding check, object-level PDP decision (AZ-02), records, rotation, offboarding; failure branch: stolen token (rejected by binding) and compromised partner host (damage bounded by registration; detection; recovery). N.5 prose 76 → 828 words.
- Section 34.7.3 When not to use it (owned correction — OAuth is not universal for machines): east-west calls in one trust domain; workloads calling their cloud; messages through intermediaries (RFC 9421 signatures); machines acting for a person; device network admission; client secrets for anything new; bearer tokens across organisation boundaries.
- Metadata: version 0.2.0, status, `editorial_rules: 2026-11-23`, revision note.

**Gate 11 self-check**

| Item | Result |
|---|---|
| Rule 1 — why, problem, predecessors and their limits | 34.1.1 (API keys, Basic credentials, shared secrets, audience attacks), 34.1.2 |
| Rule 1 — where to use / not use | 34.7.1 (Table 34.5); 34.7.3 |
| Rule 2 — N.2.1 Where this sits | 34.2.1, Figure 34.0 (CD-6; CD-5 neighbours named) |
| Rule 2 — shown in an Enterprise One flow | 34.5.3 (AF-13, AZ-01, AZ-02, LF-08) |
| Rule 3 — canonical diagrams only for architecture | Figure 34.0; 34.1 sequence, 34.2 comparison |
| Rule 4 — complete numbered walkthrough + failure branch | 34.5.3 |
| Rule 4 — flagship scenario | None owned |
| Rule 5 — When not to use it | 34.7.3 (seven) |
| Rule 5 — belief corrections | Owner of "OAuth is not universal for machines": 34.7.3 (mTLS/SPIFFE, cloud-native federation, signed requests all named); consistent with Ch 29 and 30 |

**Independent-style check of the new text only**

- Steps restate Lab 17's handler (Listing 34.1), the verified RFC text, Table 34.3 and §34.8.1; the partner trust-store separation follows Section 31.4.1.
- Identifiers: C-07, C-11, C-15, C-18, C-26, C-29, C-38, AF-13, AZ-01, AZ-02, LF-07, LF-08, TB-7, TB-9.

**Status: COMPLETE (v0.2.0)**
