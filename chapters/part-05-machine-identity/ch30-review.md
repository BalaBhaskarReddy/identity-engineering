# Chapter 30 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-23 · **Status after review:** TECHNICAL REVIEW (independent review not yet run)

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | All 10 spec topics: service-to-service trust, service identity, mutual authentication, credential distribution, service authorization, token propagation, delegated service access, service identity federation, east-west security, microservice trust boundaries. |
| 2 Technical accuracy | Pass (self), ◐ | Txn-Token draft -11 claims, request parameters, header and replacement rules ✔ (C30-01, C28-04); SPIFFE SVID and Workload API rules ✔ (C29-07, C29-08); WIMSE draft statuses ✔ (C29-02); Storm-0558 CSRB findings ✔ (C30-02). ◐: BeyondProd paper year (2019) and RFC 9421 date (Feb 2024) from prior knowledge. |
| 3 Security | Pass (self) | Threat-model Table 30.7; attack points in Figure 30.1 notes and Figure 30.2's attack mode. |
| 4 Diagrams | Pass | Mermaid 30.1 (sequence) parses; interactive 30.2 (call-chain stepper, normal and attacks) with static table. |
| 5 Implementation | Pass | Lab 23: 11 tests on real TLS 1.3 sockets with SVIDs from Lab 21's model. Listing 30.1 verbatim (listing.py OK). Deviation: teaching-model SVIDs, JSON lines instead of HTTP, TTS requester passed as argument. |
| 10 Independent review | **Not yet run** | — |

Probe points: Lab 23's illustrative Txn-Token in §30.4.5 is a representative payload, not captured output (values labelled illustrative); the 60-second Txn-Token lifetime and the ledger's 10,000 limit are lab/Enterprise One choices.

## Independent review — disposition (v0.2.0, 2026-11-23)

Review: `ch30-independent-review.md` (APPROVE WITH MINOR REVISIONS; Critical 0, Major 0, Minor 3, Nit 1). Pre-review copy: `archive/ch30-v0.1.0-prereview/`.

| Finding | Disposition |
|---|---|
| R30-01 | Fixed: §30.1.1 now gives CNCF sandbox (March 2018) and graduation (September 2022). |
| R30-02 | Fixed: "four attacks" in §30.5.2 and the Figure 30.2 caption. |
| R30-03 | Fixed: `enterprise_one_elements` extended. |
| R30-04 | Fixed: BeyondProd ✔ (December 2019); RFC 9421 ✔ (February 2024). |

Lab 23: 11 tests pass (no code change). Listing 30.1 verbatim. Mermaid 1/1 (unchanged). No ◐ remains.

## Rules retrofit (2026-11-23)

Editorial rules applied together with the review fixes, giving v0.2.0.

**Added or changed**

- Section 30.2.1 Where this sits: Figure 30.0, CD-6 highlight (`ch30-where`; WLA, WLB, AGENT, C-22, C-25, C-26) and a paragraph naming the neighbours on CD-5 (C-18, C-17, C-21, C-15) and the records in C-38/C-29, with what crosses each (SVID, Txn-Token, customer token stopping at TB-3). Former 30.2.1–30.2.2 renumbered (no references elsewhere).
- Section 30.5.3 (new, flagship FS-05): eight numbered steps — node attestation, workload attestation and SVID issuance (AF-09), edge admission (AZ-01), Txn-Token issuance at C-17, hop 1 with mesh policy (AZ-06), transaction authorization with C-15 (AZ-02), hop 2 with ledger's in-service checks, records with one `txn`; failure branch: a compromised service with a valid SVID (authenticated, refused by policy, TTS refusal, header ignored, containment and the SVID-lifetime window) plus the agent-outage fail-closed case. N.5 prose 71 → 956 words.
- Section 30.7.3 When not to use it: mTLS as authorization (correction, owner Ch 31); Txn-Tokens across domains; Txn-Tokens for asynchronous work; OAuth client credentials east-west (correction, owner Ch 34); bearer JWT-SVIDs where mTLS reaches; message signatures/WPT as default; the full stack for a few services.
- Metadata: version 0.2.0, status, `editorial_rules: 2026-11-23`, revision note.

**Gate 11 self-check**

| Item | Result |
|---|---|
| Rule 1 — why, problem, predecessors and their limits | 30.1.1 (network trust, segmentation, WS-Security/SAML, forwarded OAuth tokens), 30.1.2 |
| Rule 1 — where to use / not use | 30.7.1 (Table 30.6); 30.7.3 |
| Rule 2 — N.2.1 Where this sits | 30.2.1, Figure 30.0 (CD-6; CD-5 neighbours named) |
| Rule 2 — shown in an Enterprise One flow | 30.5.3 (FS-05) |
| Rule 3 — canonical diagrams only for architecture | Figure 30.0 only; 30.1 sequence, 30.2 stepper |
| Rule 4 — complete numbered walkthrough + failure branch | 30.5.3 |
| Rule 4 — flagship scenario | Owner of FS-05 — complete in 30.5.3; Ch 32 and 36 extend |
| Rule 5 — When not to use it | 30.7.3 (seven) |
| Rule 5 — belief corrections | mTLS-not-authorization (also Ch 30) and OAuth-not-universal (also Ch 30) placed in 30.7.3 and shown in the failure branch |

**Independent-style check of the new text only**

- Steps restate C29-08 (Workload API), C32-01/C32-04 (TTL, rotation at half-life), C30-01 (Txn-Token request and claims), Chapter 32's `k8s_psat` choice and Chapter 36's SPIRE-via-SDS choice; the in-service peer re-check defers the header mechanism to Chapter 36 rather than asserting a product default.
- Identifiers: C-03, C-15, C-17, C-18, C-20, C-21, C-22, C-25, C-26, C-29, C-38, AF-09, AF-12, AZ-01, AZ-02, AZ-06, LF-06, TB-3, TB-4, TB-9; FS-04 and FS-07 referenced, not repeated.

**Status: COMPLETE (v0.2.0)**
