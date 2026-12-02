# Chapter 20 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-21 · **Status after review:** TECHNICAL REVIEW (independent review not yet run)

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | All TOC topics incl. OpenID Federation 1.0 vs 1.1 and FAPI 2.0 Message Signing. Wallet federation → Ch 50; regulation → Ch 61. |
| 2 Technical accuracy | Pass (self), ◐ | OpenID Federation 1.1 structure, claims, endpoints, operators, trust-mark naming ✔ (C20-01, read from the Final spec); FAPI 2.0 MS Final date ✔ (C20-02); FAPI 2.0 SP/AM Final ✔ (catalogue). FAPI 2.0 SP requirement list, MS scope, CIBA details, naming constraints and Fett 2019 findings ◐ (C20-03). |
| 3 Security | Pass (self) | Threat-model table; attack points in 20.4.2, 20.4.7 and Figure 20.1. |
| 4 Diagrams | Pass | Interactive 20.1 (trust chain) runs without script errors, static table provided; Mermaid 20.2 (CIBA poll) parses. |
| 5 Implementation | Pass | Lab 31: 11 tests; Listing 20.1 verbatim. Deviation: Python, protocol-independent core, policy subset. |
| 10 Independent review | **Not yet run** | Deferred. |

Probe points: OpenID Federation 1.1 §6.1.4 policy merge rules for `default` and `add`; §10.2 full chain validation; FAPI 2.0 SP §5 requirement list and algorithm restrictions; CIBA §7 push mode restrictions in FAPI-CIBA.

## Independent review — disposition (v0.1.1, 2026-11-21)

Independent review: `ch20-independent-review.md` (APPROVE WITH MINOR REVISIONS; 3 Minor, 2 Nit). v0.1.0 archived in `archive/ch20-v0.1.0-prereview/`.

| Finding | Disposition |
|---|---|
| R20-01 – R20-03 | Fixed; register C20-03 ✔ for the verified items. |
| R20-04 | Kept ◐ (descriptive, peripheral). |
| R20-05 | Not fixed — Phase 6. |

Lab 31: 11 tests; Listing 20.1 verbatim; Mermaid 1/1. **Status: COMPLETE** (v0.1.1).


## Rules retrofit (2026-11-23)

Editorial rules of 2026-11-23 (EDITORIAL_GUIDELINES §3A; QUALITY_CHECKLIST Gate 11) applied to v0.1.1, giving v0.2.0. Pre-retrofit copy: `archive/ch20-v0.1.1-rules/`.

**Added or changed**

- Section 20.2.1 Where this sits: Figure 20.0, CD-4 highlight (`ch20-where`; FEDTA, PIDP, P-PU, C-06, C-03, C-26, PORTAL, P-CUST, CAPPS) and a paragraph naming the neighbours by Enterprise One identifier and chapter. Former 20.2.x subsections renumbered (+1); no references outside the chapter headings existed.
- Section 20.5.3 (new): nine numbered steps of a call-centre payment approved by CIBA: confidential poll-mode client with private_key_jwt, backchannel authentication request with login_hint, binding_message and payment_initiation RAR, OP checks and rate limit, push to the authentication device, user verification and device-key signature, polling with interval and authorization_pending, DPoP-bound token with the RAR, gateway, introspection and C-15 decision (AZ-11), records; failure branch: a fraudster impersonating the customer on the phone, defeated by the binding message, RAR display and rate limit. N.5 prose 81 → 686 words.
- Section 20.7.3 When not to use it: OpenID Federation for a handful of partners; FAPI 2.0 for public clients (excluded by the profile); Message Signing where no one needs non-repudiation; CIBA when the user is on the initiating device; CIBA without binding message and transaction details; trust marks as authorization.
- Metadata: version 0.2.0, `editorial_rules: 2026-11-23`, revision note, enterprise_one_elements extended (C-08, C-15, C-18, C-38, C-29, AF-06, AZ-11).

**Gate 11 self-check**

| Item | Result |
|---|---|
| Rule 1 — why, problem, predecessors and their limits | 20.1.1 |
| Rule 1 — where to use / not use | 20.7.1; 20.7.3 |
| Rule 2 — N.2.1 Where this sits | 20.2.1, Figure 20.0 (CD-4) |
| Rule 2 — shown in an Enterprise One flow; what crosses each boundary | 20.5.3 (new) |
| Rule 3 — canonical diagrams only for architecture | Figure 20.0 only; Figures 20.1–20.2 are a stepper and a sequence |
| Rule 4 — complete numbered walkthrough + failure branch | 20.5.3 (new) |
| Rule 4 — flagship scenario | None owned; applies FS-04 mechanisms (Ch 14) and the AZ-11 decision (Ch 27) |
| Rule 5 — When not to use it (≥3, with alternatives) | 20.7.3 |
| Rule 5 — conditions and costs; belief corrections | None owned |

**Independent-style check of the new text only** (accuracy, Enterprise One identifiers, cross-references, figure numbering)

- CIBA parameters (backchannel_authentication_endpoint, exactly one hint, binding_message, auth_req_id, interval, poll grant type, authorization_pending, access_denied) restate Section 20.4.7 and Figure 20.2 (CIBA Core 1.0, register C20-02).
- FAPI 2.0's exclusion of public clients restates Section 20.4.6 (independent-review correction of 2026-11-21).
- Introspection by the payments service restates Section 15.8.1.
- Identifiers: C-01, C-03, C-06, C-07, C-15, C-18, C-26, C-29, C-38, AF-05, AF-06, AF-13, AZ-11, TB-7, TB-9.

**Status: COMPLETE (v0.2.0)**
