# Chapter 43 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-23 · **Status after review:** TECHNICAL REVIEW (independent review not yet run)

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | All ten topics: PAM architecture (43.4.1), privileged accounts (43.4.2, Table 43.2), privileged sessions (43.4.3), vaulting (43.4.4), JIT (43.4.5), JEA (43.4.6), session recording (43.4.7), break-glass (43.4.8), privileged identity lifecycle (43.4.9), monitoring (43.4.10). |
| 2 Technical accuracy | Pass (self) | PIM ✔ C43-01; JEA ✔ C43-04; PCI 8.2.2/8.4.1 ✔ C43-03; SP 800-53 AC-6(5)/(9) ✔ C42-03; enterprise access model ✔ C44-01; LastPass ✔ C43-02 (primary for scope; details via TechTarget attributing to LastPass's February 2023 publication). |
| 3 Standards | Pass | — |
| 4 Diagrams | Pass | Figure 43.0 (ch43-where, CD-8); interactive Figure 43.2 (ch43-jit stepper, three modes) with static table. No Mermaid (the stepper is the sequence view). Canonical `--check` 48 variants valid; mmdfigs `--check` up to date (54 blocks; Figures 41.1, 42.1, 44.1 laid out top-to-bottom via mmd_layout.json, as were 37.1 and 39.1); Mermaid parses; runpage errors 0; balanced `<div>` on all pages; headless-Chrome screenshot of Chapter 44 (Figures 44.0, 44.1, 44.2) inspected. |
| 5 Implementation | Pass | Lab 47: 9 tests pass; real PTY sessions. Listings 43.1 and 43.2 verbatim (listing.py OK). Deviation recorded (no Vault/OpenBao, no SSH). |
| 10 Independent review | **Not yet run** | — |

**Gate 11 self-check (editorial rules 2026-11-23)**

| Item | Result |
|---|---|
| Rule 1 — why, problem, predecessors and their limits | 43.1.1 (shared accounts → vaults → jump hosts → PAWs → JIT) |
| Rule 1 — where to use / not use | Table 43.4; 43.7.3 |
| Rule 2 — N.2.1 Where this sits | 43.2.1, Figure 43.0 (CD-8); names C-13, C-01, C-08, C-31, C-02, C-20, C-09, C-10, C-26, C-27, C-38, C-29, C-11, AF-07, AZ-08, TB-8, TB-5, AP-03, AP-09 |
| Rule 2 — shown in an Enterprise One flow | 43.5.3 (AF-07, AZ-08) |
| Rule 3 — canonical diagrams only for architecture | Figure 43.0; Figure 43.2 is a sequence stepper |
| Rule 4 — complete numbered walkthrough + failure branch | 43.5.3: eight steps (PAW and AAL3, activation, approval, gateway with injected credential, command policy and recording, rotation and expiry, correlation of DB audit log with PAM session, review); failure branch: unreachable approver → break-glass; privileged use without a PAM session (undiscovered DB superuser) |
| Rule 5 — When not to use it | 43.7.3 (six) |
| Rule 5 — belief corrections | None owned; consistent with Ch 29 (workload identity instead of vaulted service-account passwords) |

**◐ items and probe points for the independent reviewer**

- Probe: Table 43.2 and the break-glass design are Enterprise One's (no vendor guidance quoted).
- Probe: AWS elevation via groups toggled by C-13 — a design choice, not a claimed AWS feature.

**Status: TECHNICAL REVIEW (v0.1.0)** — prose ≈4,100 words; N.5 ≈640 words.

## Independent review — disposition (v0.1.1, 2026-11-23)

Review: `ch43-independent-review.md` (APPROVE WITH MINOR REVISIONS; Critical 0, Major 0, Minor 2). Pre-review copy: `archive/ch43-v0.1.0-prereview/`.

| Finding | Disposition |
|---|---|
| R43-01 | Fixed: §43.4.8 distinguishes break-glass accounts from emergency activation; §43.5.3 failure branch (a) rewritten; Figure 43.2 column and data renamed (`part7_figs.py ch43` regenerated). |
| R43-02 | Fixed: §43.4.5 and §43.8.1 — active IAM role sessions outlive assignment removal; session duration ≤ activation maximum; deny-policy early revocation (register RV7-02). |

Lab 47: 9/9 pass, no code change (its `break_glass` function is the emergency activation path, now named so in the text). Gate 11 passes. No ◐ remains. **Status: COMPLETE (v0.1.1).**
