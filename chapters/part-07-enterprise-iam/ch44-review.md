# Chapter 44 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-23 · **Status after review:** TECHNICAL REVIEW (independent review not yet run)

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | All eleven topics: AD (44.4.1), Entra ID (44.4.2), LDAP (44.4.3), directory synchronisation (44.4.4), federation and hybrid identity (44.4.5), directory design (44.4.6), group management (44.4.7), directory security (44.4.8), source of truth (44.4.9), modernisation (44.4.10). |
| 2 Technical accuracy | Pass (self), ◐ | Enterprise access model ✔ C44-01; Cloud Sync ✔ C44-02; Entra rename ✔ C44-03; Zerologon ✔ C44-04; hybrid methods and PHS recommendation ✔ C44-05; RFC 4510–4519 ✔ C44-06; slapd behaviour observed ✔ C44-07; NTLM, LDAP signing ✔ C18-01/C18-05. ◐ AD details stated from prior knowledge: replication rights expose password material; AdminSDHolder-style protection objects (probe). |
| 3 Standards | Pass | RFC 4510 row added; RFC 4511/4513 ◐ → ✔ (dates). |
| 4 Diagrams | Pass | Figure 44.0 (ch44-where, CD-8); Figure 44.1 Mermaid flowchart converted (TB layout); interactive Figure 44.2 (ch44-ad-paths cards) with static table. Canonical `--check` 48 variants valid; mmdfigs `--check` up to date (54 blocks; Figures 41.1, 42.1, 44.1 laid out top-to-bottom via mmd_layout.json, as were 37.1 and 39.1); Mermaid parses; runpage errors 0; balanced `<div>` on all pages; headless-Chrome screenshot of Chapter 44 (Figures 44.0, 44.1, 44.2) inspected. |
| 5 Implementation | Pass | Lab 49 extended with a real OpenLDAP slapd 2.6.10 (apt): 8 new tests, 20 total. Listing 44.1 (slapd template) verified verbatim by script. Drafting finding: libldap canonicalised localhost to the host name during TLS checks (certificate now names both). Deviation recorded. |
| 10 Independent review | **Not yet run** | — |

**Gate 11 self-check (editorial rules 2026-11-23)**

| Item | Result |
|---|---|
| Rule 1 — why, problem, predecessors and their limits | 44.1.1 (per-system lists → X.500/LDAP → AD → cloud directories → hybrid; flat admin → tiering → enterprise access model) |
| Rule 1 — where to use / not use | Table 44.3; 44.7.3 |
| Rule 2 — N.2.1 Where this sits | 44.2.1, Figure 44.0 (CD-8); names C-02, C-01, C-09, C-12, C-11, C-37, C-19, C-13, C-38, C-29, AF-01/02/03, TB-6, TB-8 |
| Rule 2 — shown in an Enterprise One flow | 44.5.3 (AF-03 via C-19, AF-01, AZ-04) |
| Rule 3 — canonical diagrams only for architecture | Figure 44.0; Figure 44.1 is a data-flow view of synchronisation and sign-in (component detail CD-8 shows as nodes) |
| Rule 4 — complete numbered walkthrough + failure branch | 44.5.3: eight steps (IGA grant, AD write by connector, scoped Cloud Sync, Kerberos via proxy, modern token and SCIM, records, help-desk social-engineering attempt refused by ACL, detection); failure branch: over-broad help-desk rights, synchronised cloud admin, DC protocol flaw |
| Rule 5 — When not to use it | 44.7.3 (six) |
| Rule 5 — belief corrections | None owned |

**◐ items and probe points for the independent reviewer**

- ◐ AD replication-rights and AdminSDHolder statements (prior knowledge).
- Probe: '31 applications' still binding to LDAP/Kerberos is illustrative.
- Probe: 44.5.3 step 4 proxy Kerberos delegation is product-specific (as Chapter 18 states).

**Status: TECHNICAL REVIEW (v0.1.0)** — prose ≈4,600 words; N.5 ≈640 words.

## Independent review — disposition (v0.1.1, 2026-11-23)

Review: `ch44-independent-review.md` (APPROVE WITH MINOR REVISIONS; Critical 0, Major 0, Minor 3, Nit 1). Pre-review copy: `archive/ch44-v0.1.0-prereview/`.

| Finding | Disposition |
|---|---|
| R44-01 | Fixed: §44.4.1 DCSync statement made precise; ◐ → ✔ (register RV7-03). |
| R44-02 | Fixed: §44.4.8 AdminSDHolder/SDProp statement made precise; ◐ → ✔ (register RV7-04). |
| R44-03 | Fixed: §44.7.3 partners through C-06 (AF-06); metadata adds AF-06. |
| R44-04 | Fixed: §44.4.6 AP-02 attribution. |

Lab 49: 20/20 pass with real slapd 2.6.10, no code change. Mermaid parses. Gate 11 passes. No ◐ remains. **Status: COMPLETE (v0.1.1).**
