# Chapter 53 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-24 · **Status after review:** TECHNICAL REVIEW (self-review); COMPLETE after the independent review below

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | Spec topics: ITDR 53.1; attack surfaces 53.4.1; telemetry 53.4.2; authentication anomalies 53.4.3; credential compromise 53.4.4; token misuse 53.4.5; privilege escalation 53.4.6; behavioural analytics 53.4.8; threat intelligence 53.4.9; SIEM integration 53.4.10; incident response hand-off 53.4.11 (full playbooks Ch 56). |
| 2 Technical accuracy | Pass (self) | Register C53-01…C53-09 ✔ (ATT&CK IDs from attack.mitre.org; Midnight Blizzard from Microsoft primary; Entra categories, Keycloak events, AD FS events from vendor primary docs). Okta event names via Elastic rule content (secondary to Okta catalogue). |
| 3 Standards | Pass | SSF/CAEP/RISC OpenID Final (catalogue); RFC 8417; ATT&CK v20.1 cited. |
| 4 Diagrams | Pass | Figure 53.0 (ch53-where, CD-8); interactive 53.1 (ch53-halyard stepper, 3 modes); 53.2 (ch53-layers cards). No Mermaid. |
| 5 Implementation | Pass | Lab 35 (11 tests) over Lab 44 fixtures; Listing 53.1 verbatim (tools/listing.py OK). |
| 6 Security | Pass | Threat model Table 53.6 for the ITDR system itself; STRIDE per scenario. |
| 7 Operations | Pass | Table 53.4 failure modes; 53.8 operations and metrics; automation criteria Table 53.3. |
| 8 Cross-references | Pass | Ch 7, 8, 10, 11, 13, 14, 17, 35, 40, 40A, 42, 43, 44, 45, 52, 52A, 54, 55, 56, 60. |
| 9 Editorial | Pass | Tables 53.1–53.6; acronyms ITDR, UEBA, SIEM, XDR, SOC added. |
| 10 Independent review | **Not yet run** | — |

**Gate 11 self-check (editorial rules 2026-11-23)**

| Item | Result |
|---|---|
| Rule 1 — why, problem, predecessors | 53.1.1 problem; 53.1.2 SIEM for networks → directory monitoring → UEBA → IOC feeds, each with its limit. |
| Rule 1 — use / not | Table 53.5 decisions; 53.7.3 When not to use it (five cases). |
| Rule 2 — Where this sits | 53.2.1 Figure 53.0 (CD-8) + paragraph: C-01, C-03, C-06, C-02, C-13, C-05, C-34, C-38, C-29, C-30; AZ-12; what crosses (log records in, SETs out). |
| Rule 2 — E1 flow before isolation; neighbours say what crosses | 53.5.2 walkthrough across C-06, C-38, C-29, C-30, C-34, C-35; Table 53.2 names what each source contributes. |
| Rule 3 — canonical diagrams | CD-8 highlight; other figures are timelines/comparisons. |
| Rule 4 — complete walkthrough + failure branch | 53.5.2 eleven numbered steps naming components; failure branches A (per-IP thresholds) and B (no partner context). |
| Rule 4 — flagship | Extends FS-09 (step 6; owner Ch 10) and links FS-10 via Ch 54; Halyard thread introduced here for 54–56. |
| Rule 5 — When not to use it; conditional claims | 53.7.3; UEBA claims conditional (53.4.8). |
| Rule 5 — belief corrections | None assigned; does not contradict "passkeys are not magic" (53.7.3 first bullet presents detection as secondary to phishing-resistant auth). |

**Open ◐ items:** None in chapter text. Halyard is synthetic and labelled so; Halden Payments is fictional (ENTERPRISE_ONE §13).

**Self-review notes:** Thresholds in ITDR rules are illustrative and stated as such; partner-tenant correlation is configuration-derived and explained.

## Independent review (2026-11-24)

**Reviewer:** independent single agent (did not draft the chapter). **Verdict:** APPROVE WITH MINOR REVISIONS — Critical 0, Major 0; all findings dispositioned below. Pre-review copy: `archive/ch53-v0.1.0-prereview/`. **Status after review: COMPLETE (v1.0.0).**

Gates 1–11 re-run: all pass after the fixes below. Gate 11: Rule 1 (53.1 problem and predecessors (network SIEM, directory monitoring, UEBA, IOC feeds) each with its limit; Table 53.5; 53.7.3); Rule 2 (NN.2.1 Where this sits with Figure 53.0 built by `where()` on CD-8; neighbours named by C-/TB-/AF-/AZ- IDs, all verified against ENTERPRISE_ONE; AP-xx used only as principles; metadata matches the text); Rule 3 (only the canonical highlight depicts architecture; other figures are sequences, timelines or comparisons); Rule 4 (53.5.2 eleven numbered steps across C-06, C-38, C-29, C-30, C-34, C-35; failure branches A and B; extends FS-09); Rule 5 (When not to use it, at least three cases with alternatives; claims conditional). Ten-part structure present (NN.1–NN.10, five mental models each ending in a rule). Illustrative values labelled; no realistic-looking credentials; code and Terraform/YAML labelled teaching or illustrative, not production-ready.

| # | Finding | Disposition |
|---|---|---|
| 1 | Minor — 53.1.1 said Midnight Blizzard used the legacy OAuth app "to grant itself" `full_access_as_app`; Microsoft's account says the actor created new malicious OAuth apps and used the legacy app to grant *them* the role. **Fixed** (53.10.3 was already correct). | fixed |
| 2 | Minor — failure branch A claimed "at most two failures per address"; Lab 44's fixture (re-counted) uses up to five per address (116 of 184 addresses once). **Fixed** in the text and in Figure 53.1's per-IP mode (part10_figs.py). | fixed |
| 3 | Minor — Figure 53.1's response step said `session-revoked` ×3; Lab 35's `respond()` emits two (user042, user101). **Fixed** (×2). | fixed |
| 4 | Nit — branch A's first alert at 02:18; Lab 35 fires ITDR-02 at 02:17:20. **Fixed** (02:17). | fixed |
| 5 | Nit — Storm-0558 cross-reference pointed to Chapter 56's investigation; it is Chapter 55's (55.10.3). **Fixed**. | fixed |
| 6 | Nit — quoted CSRB phrase "combined with a token validation flaw" could not be verified verbatim (the press summary says "a flaw in the token validation system"). **Fixed**: paraphrased and attributed to the summary. | fixed |
| 7 | Spot-checks ✔: ATT&CK v20.1 is current (attack.mitre.org versions page, 13 Oct 2026); Microsoft quotes on the test tenant and IOC infeasibility; Halyard timeline re-derived from Lab 35 output (9 alerts, one case; three cases without partner context). | accepted with note |

Checks after the fixes: `python3 publication/html/build.py` OK; runpage 0 errors on ch53–ch60a and canonical.html; balanced `<div>` on all 68 site pages; canonical.py and mmdfigs.py `--check` clean; tools/listing.py OK (Python listings); YAML/HCL listings 58.1, 59.1 and 59.2 diffed by hand against their lab files (verbatim); Mermaid check OK (Chapters 55, 59); headless-Chrome screenshots of ch54, ch55, ch58, ch60 and canonical.html (CD-6) inspected. Labs re-run: 35 (11), 43 (15), 44 (12), 45 (19), 41 (12), 42 (13, 1 skipped) — all pass; fixtures synthetic (3,332 records, all `_synthetic`); no private keys in the tree outside `.generated/`. Deferred to pending items: CROSS_REFERENCES §3 entries (book-wide Phase 6 item).
