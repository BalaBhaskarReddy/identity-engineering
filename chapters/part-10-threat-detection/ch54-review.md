# Chapter 54 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-24 · **Status after review:** TECHNICAL REVIEW (self-review); COMPLETE after the independent review below

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | All 17 spec topics: stuffing/spraying 54.4.1; phishing 54.4.2; MFA fatigue 54.4.3; session hijacking, token theft, replay 54.4.4; Golden SAML 54.4.5; Kerberoasting, pass-the-ticket, pass-the-hash 54.4.6; OAuth redirect 54.4.7; JWT 54.4.8; certificate compromise 54.4.9; confused deputy 54.4.10; privilege escalation 54.4.11; workload supply chain 54.4.12; summary Table 54.2. |
| 2 Technical accuracy | Pass (self) | C53-01, C53-08, C54-01…C54-04 ✔. Kerberoasting/PTH explicitly labelled teaching models in text and lab. |
| 3 Standards | Pass | RFC 9700, 9207, 8707, 9449; NIST SP 800-63B-4 blocklists. |
| 4 Diagrams | Pass | Figure 54.0 (ch54-where, CD-9); interactive 54.1 (ch54-defences cards); 54.2 (ch54-golden stepper, 3 modes). |
| 5 Implementation | Pass | Lab 43 (15 tests) reusing Labs 05, 07, 22, 35, 38 unmodified; Listing 54.1 verbatim with deliberately-vulnerable banner. |
| 6 Security | Pass | Defensive framing; safety note; Table 54.5 threat model of the attack programme; every attack paired with control and detection. |
| 7 Operations | Pass | Table 54.3 (how defences fail); 54.8 programme operations. |
| 8 Cross-references | Pass | Ch 6, 8, 10, 11, 12, 12A, 13, 14, 15, 18, 22, 28, 29, 31, 32, 33, 34, 35, 42, 43, 44, 45, 52, 52A, 53, 55, 56. |
| 9 Editorial | Pass | Tables 54.1–54.5; acronyms AiTM, gMSA, SPN, AS-REP, HAR, DKM. |
| 10 Independent review | **Not yet run** | — |

**Gate 11 self-check (editorial rules 2026-11-23)**

| Item | Result |
|---|---|
| Rule 1 — why, problem, predecessors | 54.1.1, 54.1.2 vulnerability-centric testing → perimeter assumptions → folklore, with limits. |
| Rule 1 — use / not | Table 54.4; 54.7.3 When not to use it (five cases). |
| Rule 2 — Where this sits | 54.2.1 Figure 54.0 (CD-9) + paragraph naming AT-01…AT-14 with components, TB-x and what crosses. |
| Rule 2 — E1 flow before isolation; neighbours say what crosses | 54.5.3 Halyard attacker-side walkthrough across Halden AD FS, DCs, C-06, C-34, C-35. |
| Rule 3 — canonical diagrams | CD-9 highlight; other figures are comparison and attack walk-through. |
| Rule 4 — complete walkthrough + failure branch | 54.5.3 ten numbered steps with assumption exploited and chain-ending control; counterfactual failure branch. |
| Rule 4 — flagship | Extends FS-10 (step 9; owner Ch 28) and FS-09 (step 7). |
| Rule 5 — When not to use it; conditional claims | 54.7.3; claims conditional (Figure 54.1 middle column states what bound tokens do not fix). |
| Rule 5 — belief corrections | Consistent with "passkeys are not magic" (help-desk path 54.4.3) and "mTLS/OAuth" corrections; none owned. |

**Open ◐ items:** None in chapter text.

**Self-review notes:** No working tooling against real services; ATT&CK "—" rows explained in Table 54.2 caption.

## Independent review (2026-11-24)

**Reviewer:** independent single agent (did not draft the chapter). **Verdict:** APPROVE WITH MINOR REVISIONS — Critical 0, Major 0; all findings dispositioned below. Pre-review copy: `archive/ch54-v0.1.0-prereview/`. **Status after review: COMPLETE (v1.0.0).**

Gates 1–11 re-run: all pass after the fixes below. Gate 11: Rule 1 (54.1 attack moved to identity; predecessors vulnerability-centric testing, perimeter assumptions, folklore; Table 54.4; 54.7.3); Rule 2 (NN.2.1 Where this sits with Figure 54.0 built by `where()` on CD-9; neighbours named by C-/TB-/AF-/AZ- IDs, all verified against ENTERPRISE_ONE; AP-xx used only as principles; metadata matches the text); Rule 3 (only the canonical highlight depicts architecture; other figures are sequences, timelines or comparisons); Rule 4 (54.5.3 attacker-side walkthrough of Halyard with the chain-ending control per step; counterfactual failure branch; extends FS-10 (step 9) and FS-09 (step 7)); Rule 5 (When not to use it, at least three cases with alternatives; claims conditional). Ten-part structure present (NN.1–NN.10, five mental models each ending in a rule). Illustrative values labelled; no realistic-looking credentials; code and Terraform/YAML labelled teaching or illustrative, not production-ready.

| # | Finding | Disposition |
|---|---|---|
| 1 | Minor — Table 54.2 maps privilege escalation to CD-9's AT-06, but Figure 54.0 did not highlight AT-06 or C-13 and 54.2.1 did not name them. **Fixed**: `where()` line, static list and paragraph; metadata gains C-13, C-18, AF-15, AZ-08. | fixed |
| 2 | Nit — Storm-0558 cross-reference (Chapter 56 → 55). **Fixed**. | fixed |
| 3 | Safety check: Lab 43 runs in-process only (no sockets, no real corpora), every attack paired with its control and detection, laboratory banner present; Listing 54.1 verbatim. No working tooling against real services. | accepted with note |
| 4 | Spot-checks ✔: Golden SAML (CyberArk 2017); Okta 2023 root cause (134 customers, HAR files, five hijacked sessions); CircleCI; UNC5537; RFC 9700/9207/8707; CISA AA23-320A technique IDs. | accepted with note |

Checks after the fixes: `python3 publication/html/build.py` OK; runpage 0 errors on ch53–ch60a and canonical.html; balanced `<div>` on all 68 site pages; canonical.py and mmdfigs.py `--check` clean; tools/listing.py OK (Python listings); YAML/HCL listings 58.1, 59.1 and 59.2 diffed by hand against their lab files (verbatim); Mermaid check OK (Chapters 55, 59); headless-Chrome screenshots of ch54, ch55, ch58, ch60 and canonical.html (CD-6) inspected. Labs re-run: 35 (11), 43 (15), 44 (12), 45 (19), 41 (12), 42 (13, 1 skipped) — all pass; fixtures synthetic (3,332 records, all `_synthetic`); no private keys in the tree outside `.generated/`. Deferred to pending items: CROSS_REFERENCES §3 entries (book-wide Phase 6 item).
