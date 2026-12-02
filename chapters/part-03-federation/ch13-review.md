# Chapter 13 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-21 · **Status after review:** TECHNICAL REVIEW (independent review not yet run)

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | All 19 TOC topics incl. "delegation, not authentication" and RFC 8414. Strong client authentication → Ch 14; introspection, revocation, DCR → Ch 15. |
| 2 Technical accuracy | Pass (self), ◐ | OAuth 2.1 draft -17 status ✔ (C13-01); Salesloft Drift facts ✔ (C13-03). OAuth history dates, RFC 9700 statements, RFC 8414 issuer rule and RFC 8628 details from prior knowledge (◐, C13-02); refresh "grace period" described as a product feature (◐). |
| 3 Security | Pass (self) | Threat-model table; attack points flagged in 13.4.4, 13.4.5 and Figure 13.2. |
| 4 Diagrams | Pass | Mermaid 13.1 (roles) and 13.3 (refresh lifecycle, stateDiagram) parse; interactive 13.2 (three grants) runs without script errors, static table provided. |
| 5 Implementation | Pass | Lab 05 core: 13 tests; Listing 13.1 verbatim. Deviation: Python instead of Spring Authorization Server/Keycloak with Java clients. |
| 10 Independent review | **Not yet run** | Deferred. |

Probe points: RFC 6749 §4.1.2 wording on revoking tokens after code reuse (SHOULD); RFC 9700 §2.1.1 PKCE for confidential clients; RFC 8628 §3.5 slow_down increment.

## Independent review — disposition (v0.1.1, 2026-11-21)

Independent review: `ch13-independent-review.md` (APPROVE WITH MINOR REVISIONS; 3 Minor, 2 Nit). v0.1.0 archived in `archive/ch13-v0.1.0-prereview/`.

| Finding | Disposition |
|---|---|
| R13-01 – R13-03 | Fixed. |
| R13-04 | Fixed; register C13-02 ✔. |
| R13-05 | ◐ kept (product feature); tables Phase 6. |

Lab 05: 27 tests; Listing 13.1 verbatim; Mermaid 2/2. **Status: COMPLETE** (v0.1.1).


## Rules retrofit (2026-11-23)

Editorial rules of 2026-11-23 (EDITORIAL_GUIDELINES §3A; QUALITY_CHECKLIST Gate 11) applied to v0.1.1, giving v0.2.0. Pre-retrofit copy: `archive/ch13-v0.1.1-rules/`.

**Added or changed**

- Section 13.2.1 Where this sits: Figure 13.0, CD-5 highlight (`ch13-where`; C-03, P-CALLER, C-17, C-18, SVC, C-15) and a paragraph naming the neighbours by Enterprise One identifier and chapter. Former 13.2.x subsections renumbered (+1); the RFC 9700 '§2.2.2' citation in 13.4.7 is an external section number and was left unchanged.
- Section 13.5.3 (new): ten numbered steps of the web banking BFF (confidential client) through the code grant with PKCE, RFC 9207 iss check and private_key_jwt, the call through C-18 (AZ-01) to the accounts service and C-15 (AZ-02), refresh rotation, sign-out with RFC 7009 revocation, and records; failure branch: a code leaked by a callback-page script, with code-replay revocation of the family (RFC 6749 §4.1.2, Listing 13.1). N.5 prose 112 → 744 words.
- Section 13.7.3 When not to use it: OAuth as authentication; OAuth for every machine call (note of the Ch 34 correction: mTLS/SPIFFE, cloud federation, HTTP Message Signatures); first-party server-rendered apps; the device grant where a browser exists; implicit and password grants; JWT access tokens by reflex (pointer to Ch 12A's correction).
- Metadata: version 0.2.0, `editorial_rules: 2026-11-23`, revision note, enterprise_one_elements extended (C-15, C-38, C-29, AZ-01, AZ-02).

**Gate 11 self-check**

| Item | Result |
|---|---|
| Rule 1 — why, problem, predecessors and their limits | 13.1.1 (password anti-pattern, OAuth 1.0 signatures, OAuth 2.0 trade-offs) |
| Rule 1 — where to use / not use | 13.7.1; 13.7.3 |
| Rule 2 — N.2.1 Where this sits | 13.2.1, Figure 13.0 (CD-5) |
| Rule 2 — shown in an Enterprise One flow; what crosses each boundary | 13.5.3 (new) |
| Rule 3 — canonical diagrams only for architecture | Figure 13.0; Figure 13.1 (roles and channels, pre-rules) is a protocol view and its caption now points to Figure 13.0 as the architecture view; Figures 13.2–13.3 are a stepper and a state machine |
| Rule 4 — complete numbered walkthrough + failure branch | 13.5.3 (new) |
| Rule 4 — flagship scenario | Applies FS-04 (Ch 14) and FS-09 (Ch 10); owns the token-family mechanics FS-09 relies on (Figure 13.3, 13.5.3 steps 8–9) |
| Rule 5 — When not to use it (≥3, with alternatives) | 13.7.3 |
| Rule 5 — conditions and costs; belief corrections | OAuth is not universal for machines (owner Ch 34) noted; JWT-versus-opaque (owner Ch 12A) noted; neither contradicted |

**Independent-style check of the new text only** (accuracy, Enterprise One identifiers, cross-references, figure numbering)

- Code-grant steps restate Section 13.4.4 and Listing 13.1; code-replay revocation matches RFC 6749 §4.1.2 ('SHOULD revoke … all tokens previously issued based on that authorization code') and Lab 05 lines 197–199.
- Five-minute access tokens, rotation and the BFF as a confidential client restate Section 13.8.1; private_key_jwt as default confidential-client authentication restates the Chapter 14 decision table (Section 14.7.1).
- RFC 9700 wording corrected during the check to 'clients should not use the implicit grant; the password grant must not be used' and pointed at Section 13.4.5. RFC 9421 (HTTP Message Signatures) is already catalogued in Chapter 30.
- Identifiers: C-03, C-07, C-15, C-17, C-18, C-29, C-38, AF-04, AF-13, AZ-01, AZ-02, TB-1, TB-3.

**Status: COMPLETE (v0.2.0)**
