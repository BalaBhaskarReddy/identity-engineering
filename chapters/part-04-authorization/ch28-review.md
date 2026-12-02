# Chapter 28 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-23 · **Status after review:** TECHNICAL REVIEW (independent review not yet run)

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | All 10 spec topics: fine-grained authorization, delegated permissions, consent, JIT, time-bound permissions, dynamic authorization, attribute propagation, revocation, continuous authorization, decision auditability. |
| 2 Technical accuracy | Pass (self), ◐ | GNAP RFC 9635 ✔; transaction-tokens -11 status ✔ (C28-04); Wiz SAS case ✔ (C28-05); Macaroons NDSS 2014 ✔. ◐: UMA 2.0 Recommendation date (C28-01), FAPI grant management (C28-02), Biscuit details (C28-03), RFC 9396 field list (from Chapter 15, C15-04). |
| 3 Security | Pass (self) | Threat-model Table 28.6; attack point in 28.4.1. |
| 4 Diagrams | Pass | Mermaid 28.1 (consent to revocation) parses; interactive 28.2 (grant designs) with static table. |
| 5 Implementation | n/a | Exercises only; extend Labs 12, 15 and 50. |
| 10 Independent review | **Not yet run** | — |

Probe points: revocation-latency targets in §28.8.1 are illustrative; the AF-16 flow in §28.5.1 relies on Chapter 15's token-exchange behaviour.

## Independent review — disposition (v0.1.1, 2026-11-23)

Independent review: `ch28-independent-review.md` (APPROVE WITH MINOR REVISIONS; 1 Minor, 2 Nit). v0.1.0 and the pre-fix `ch28-grants.html` archived in `archive/ch28-v0.1.0-prereview/`.

| Finding | Disposition |
|---|---|
| R28-01 | Fixed in §28.4.3, Figure 28.1 (message and caption), Figure 28.2 (static table, `part4_figs.py`, regenerated) and §28.8.1. Register C28-01 records the CAEP event list. |
| R28-02 | Fixed; register C28-01, C28-02, C28-03 ✔. |
| R28-03 | No change. |

Mermaid 1/1. No ◐ remains in the chapter. **Status: COMPLETE** (v0.1.1).


## Rules retrofit (2026-11-23)

Editorial rules of 2026-11-23 (EDITORIAL_GUIDELINES §3A; QUALITY_CHECKLIST Gate 11) applied to v0.1.1, giving v0.2.0. Pre-retrofit copy: `archive/ch28-v0.1.1-rules/`.

**Added or changed**

- Section 28.2.1 Where this sits: Figure 28.0, CD-5 highlight (`ch28-where`; C-03, C-17, P-CALLER, C-18, C-34, SVC, C-15, C-16, C-11, C-38, C-29) and a paragraph naming the neighbours by Enterprise One identifier and chapter. Former 28.2.x subsections renumbered (+1); no references outside the chapter headings existed.
- Section 28.5.3 (new, flagship FS-10); 28.5.1 points to it: eight numbered steps of the banking assistant paying a bill: SVID for the agent from SPIRE, RAR proposed from the bill, passkey step-up and token with may_act, token exchange at C-17 with JWT-SVID actor token (sub = customer, act = agent, audience-bound, RAR unchanged), tool call through the MCP gateway C-34 with the AZ-09 decision at C-15, AZ-11 at the payments service with introspection and field-by-field RAR comparison, records, final state; failure branches: prompt injection from a crafted bill (AT-14) denied because tool parameters diverge from the approved RAR, and withdrawal of the delegation. N.5 prose 186 → 1047 words.
- Section 28.7.3 When not to use it: a service account for an agent (the agent-is-not-a-service-account correction, owned by Ch 52, stated here as §3A.5 requires); impersonation; RAR for every request; capability tokens where revocation matters; standing grants; continuous evaluation without receivers; UMA or GNAP today.
- Metadata: version 0.2.0, `editorial_rules: 2026-11-23`, revision note, enterprise_one_elements extended (C-18, C-22, C-34, C-35, C-38, AF-05, AF-17).

**Gate 11 self-check**

| Item | Result |
|---|---|
| Rule 1 — why, problem, predecessors and their limits | 28.1.1 |
| Rule 1 — where to use / not use | 28.7.1 (Table 28.5); 28.7.3 |
| Rule 2 — N.2.1 Where this sits | 28.2.1, Figure 28.0 (CD-5) |
| Rule 2 — shown in an Enterprise One flow; what crosses each boundary | 28.5.3 (new, flagship FS-10); 28.5.1 points to it |
| Rule 3 — canonical diagrams only for architecture | Figure 28.0 only; Figures 28.1–28.2 are a delegation sequence and a comparison |
| Rule 4 — complete numbered walkthrough + failure branch | 28.5.3 (new, flagship FS-10); 28.5.1 points to it |
| Rule 4 — flagship scenario | Owner of FS-10 — complete walkthrough in 28.5.3; Ch 15 gives the token-service view; Ch 52 and 52A extend |
| Rule 5 — When not to use it (≥3, with alternatives) | 28.7.3 |
| Rule 5 — conditions and costs; belief corrections | Agent identity is not solved by a service account (owner Ch 52; also Ch 28) — present in 28.7.3 |

**Independent-style check of the new text only** (accuracy, Enterprise One identifiers, cross-references, figure numbering)

- Token-exchange details (may_act, act, audience, RAR preserved, actor identity from SPIRE) restate Chapter 15 Sections 15.5.1 and 15.8.1; AZ-09 inputs restate ENTERPRISE_ONE §AZ; payments introspection restates Section 15.8.1.
- Revocation path (Enterprise One-defined revocation event plus CAEP session-revoked through C-30) restates Section 28.8.1 (independent-review correction of 2026-11-23: CAEP 1.0 has no grant-revocation event). C-17's consent check on each exchange is stated as Enterprise One's design.
- The prompt-injection branch relies only on RAR binding and the agent limit, both already part of 28.5.1; no claim is made about detecting injection in text.
- Identifiers: C-03, C-15, C-17, C-18, C-22, C-29, C-30, C-34, C-35, C-38, AF-05, AF-16, AZ-09, AZ-11, AT-14.

**Status: COMPLETE (v0.2.0)**
