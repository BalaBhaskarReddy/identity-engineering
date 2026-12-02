# Chapter 38 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-23 · **Status after review:** TECHNICAL REVIEW (independent review not yet run)

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | All eleven spec topics: SP 800-207 (38.1.1, 38.4), BeyondCorp (38.1.1, 38.4.8), PE (38.4.1), PA (38.4.2), PEP (38.4.3), decision process (38.4.4), enterprise resources / identity systems / device security (38.4.6), network architecture (38.4.7), deployment models (Table 38.3). |
| 2 Technical accuracy | Pass (self) | SP 800-207 ✔ C37-01 and second pass C38-04 (input categories, plane separation, PEP–PA rule, PEP split, PA credentials); BeyondCorp ✔ C38-01, C38-05 (2014 PDF read); SP 1800-35 ✔ C38-02; Cloudflare ✔ C38-03. A first draft listed 'logs' among trust-algorithm inputs; corrected to SP 800-207's five categories after the second pass. |
| 3 Standards | Pass | SP 800-207 Final; SP 800-207A Final Sep 2023; SP 1800-35 Final Jun 2025 (catalogue row added). |
| 4 Diagrams | Pass | Figure 38.0 (ch38-where, CD-7); interactive Figure 38.2 (ch38-pe-pa-pep stepper, two modes) with static table. No Mermaid (the stepper is the sequence view). Canonical `--check` 44 variants valid; mmdfigs `--check` up to date (51 blocks); Mermaid parses (check.mjs); runpage errors 0; balanced `<div>` on all pages; headless-Chrome screenshot of Chapter 37 (Figures 37.0 and 37.1) inspected. |
| 5 Implementation | Pass | Lab 27: 8 Rego (opa test) + 10 Python tests pass with OPA 1.22.4. Listing 38.1 (Rego) verified verbatim by script; Listing 38.2 verbatim (tools/listing.py OK). Drafting finding: PyJWT checked `iat` against the wall clock with the lab's explicit clock in the future (ImmatureSignatureError) — time claims now checked against the explicit clock. Deviation recorded: in-process components, no Kubernetes/mesh. |
| 10 Independent review | **Not yet run** | — |

**Gate 11 self-check (editorial rules 2026-11-23)**

| Item | Result |
|---|---|
| Rule 1 — why, problem, predecessors and their limits | 38.1.1 (BeyondCorp answered 'can it work?'; SP 800-207 'what are the parts?'; SP 1800-35 the implementation gap) |
| Rule 1 — where to use / not use | Table 38.6; 38.7.3 |
| Rule 2 — N.2.1 Where this sits | 38.2.1, Figure 38.0 (CD-7); names C-15, C-14, C-19, C-18, C-21, C-01, C-11, C-31, C-25, C-05, C-38, C-29, C-30, TB-6 |
| Rule 2 — shown in an Enterprise One flow | 38.5.3 (enclave access across TB-6; AF-01) |
| Rule 3 — canonical diagrams only for architecture | Figure 38.0; Tables 38.2–38.4 map rather than redraw; ENTERPRISE_ONE §13 refinement recorded (C-19 SSH gateway, enclave SSH CA in KMS) |
| Rule 4 — complete numbered walkthrough + failure branch | 38.5.3: eight steps mapped to SP 800-207 roles; failure branch: lateral movement inside the enclave's implicit trust zone; stale posture |
| Rule 5 — When not to use it | 38.7.3 (six) |
| Rule 5 — belief corrections | None owned; consistent with Ch 37 (enclave model framed as a deliberate perimeter) |

**◐ items and probe points for the independent reviewer**

- Google's commercial product naming deliberately not stated (BeyondCorp Enterprise / Chrome Enterprise Premium relationship not confirmed from a primary statement).
- Probe: Table 38.3 'Enterprise One use' column and 38.5.3 introduce the SSH gateway on C-19 — recorded in ENTERPRISE_ONE §13.
- Probe: Listing 38.1 length (46 lines) — reviewer may prefer a shorter excerpt.

**Status: TECHNICAL REVIEW (v0.1.0)** — prose ≈4,500 words; N.5 ≈730 words.

## Independent review — disposition (v0.1.1, 2026-11-23)

Review: `ch38-independent-review.md` (APPROVE WITH MINOR REVISIONS; Critical 0, Major 0, Minor 2, Nit 1). Pre-review copy: `archive/ch38-v0.1.0-prereview/`.

| Finding | Disposition |
|---|---|
| R38-01 | Fixed: §38.5.3 steps 2–3 — gateway-audience access token, validated by the gateway; ID token not used as an access credential. |
| R38-02 | Fixed: unprivileged account stated; privileged access via C-13 (Chapter 43). ENTERPRISE_ONE C-19 inventory row and §13 (new boundary line), canonical.py CD-1 C-19 description updated; canonical figures regenerated (`--check` 48 variants valid). |
| R38-03 | Fixed: AF-03 removed from metadata. |

Lab 27: 8/8 Rego and 10/10 Python pass, no code change. Listings verbatim. Gate 11 passes. No ◐ remains. **Status: COMPLETE (v0.1.1).**
