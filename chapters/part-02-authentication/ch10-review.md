# Chapter 10 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-13 · **Status after review:** TECHNICAL REVIEW (independent review not yet run)

**Relevance check (author request, 2026-11-13).** The author asked whether a sessions/cookies chapter is still relevant. Targeted checks found: RFC 10017 (Aug 2026) recommends the BFF pattern with session cookies; Chrome DBSC reached general availability in 2026 specifically to protect session cookies; SSF/CAEP/RISC became OpenID Final Specifications in 2025 for session revocation; vendor reports show session-cookie theft at scale as the main MFA bypass. Conclusion: relevant and central; chapter reframed around post-login state and retitled with author approval.

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | Layers of state, cookies, token placement (RFC 10017), lifetimes, rotation, binding (DBSC, DPoP), mobile summary, logout and SSF/CAEP. Token validation → Ch 12A; DPoP/mTLS depth → Ch 14; FedCM → Ch 16–17; mobile → Ch 46. |
| 2 Technical accuracy | Pass (self), ◐ | ✔: RFC 10017 status, DBSC GA and design, SSF/CAEP/RISC Final, CHIPS/FedCM continuation, 64-bit session secret, vendor theft statistics (as vendor data). ◐: AAL3 and PCI 8.2.8 timeouts, DBSC header names and versions, OIDC logout spec status, RFC 6265bis status (C10-06). |
| 3 Security | Pass (self) | Figure 10.2 and the threat model state that no session control fixes a phishable sign-in, and the limits of binding. |
| 4 Diagrams | Pass | Mermaid Figures 10.1 and 10.3 parse; interactive Figure 10.2 runs without script errors and has a static table (hand-written; keep in step manually). |
| 5 Implementation | Pass | Lab 09: 14 tests; Listing 10.1 verbatim. Deviation: Python instead of Spring Boot BFF + Keycloak; logout-token and SET signatures not verified. |
| 6 Illustrative values | Pass | Host names, DBSC cookie TTL and the one-minute revocation objective marked illustrative. |
| 10 Independent review | **Not yet run** | Deferred to save usage. |

Probe points: RFC 10017 exact recommendation language for sensitive apps; CAEP 1.0 event and `sub_id` structure used in Lab 09; DBSC registration header and limits; whether SP 800-63B-4 says anything on session binding beyond 64-bit secrets.

## Independent review — disposition (v0.2.1, 2026-11-21)

Independent review: `ch10-independent-review.md` (APPROVE WITH MINOR REVISIONS; 5 Minor, 2 Nit). v0.2.0 archived in `archive/ch10-v0.2.0-prereview/`.

| Finding | Disposition |
|---|---|
| R10-01 – R10-05 | Fixed. |
| R10-06 | Fixed. |
| R10-07 | Not fixed — Phase 6. |

Register C10-01, C10-02 (except the macOS version), C10-06 ✔. Lab 09: 14 tests; Listing 10.1 verbatim; Mermaid 2/2. **Status: COMPLETE** (v0.2.1).


## Rules retrofit (2026-11-23)

Editorial rules of 2026-11-23 (EDITORIAL_GUIDELINES §3A; QUALITY_CHECKLIST Gate 11) applied to v0.2.1, giving v0.3.0. Pre-retrofit copy: `archive/ch10-v0.2.1-rules/`.

**Added or changed**

- Section 10.2.1 Where this sits: Figure 10.0, CD-3 highlight (`ch10-where`; CLIENT, C-01, C-03, SESS, RP, API, C-30, C-29, C-05) and a paragraph naming the neighbours by Enterprise One identifier and chapter. Former 10.2.x subsections renumbered (+1); no references outside the chapter headings existed.
- Section 10.5.3 (new, flagship FS-09): eight numbered steps: DPoP-bound, rotated refresh-token family at C-03; normal rotation; theft and an off-device attempt refused by key-thumbprint mismatch; on-device misuse through the keystore; reuse detection and family revocation; CAEP session-revoked through C-30 to the BFFs and C-18; correlation at C-29 and response; final state. Failure branch: the dormant victim (rotation as a tripwire, bounded by binding, absolute lifetime, C-05 and step-up) and the refresh race false positive (grace window). N.5 prose 339 → 1129 words.
- Section 10.7.2 When not to use it: a BFF for low-risk apps; stateless sessions where revocation matters; rotation alone for high-value clients; DBSC as the only defence; front-channel logout; long remember-me on regulated sessions.
- Metadata: version 0.3.0, `editorial_rules: 2026-11-23`, revision note, enterprise_one_elements extended (C-30, C-38, AZ-12, TB-3).

**Gate 11 self-check**

| Item | Result |
|---|---|
| Rule 1 — why, problem, predecessors and their limits | 10.1.1 (server-side sessions, SPA tokens in browser storage, implicit grant, third-party cookie changes) |
| Rule 1 — where to use / not use | 10.7.1; 10.7.2 |
| Rule 2 — N.2.1 Where this sits | 10.2.1, Figure 10.0 (CD-3) |
| Rule 2 — shown in an Enterprise One flow; what crosses each boundary | 10.5.3 (new, flagship FS-09) |
| Rule 3 — canonical diagrams only for architecture | Figure 10.0 only; Figures 10.1–10.3 are sequences and comparisons |
| Rule 4 — complete numbered walkthrough + failure branch | 10.5.3 (new, flagship FS-09) |
| Rule 4 — flagship scenario | Owner of FS-09 — complete walkthrough in 10.5.3; Ch 13 owns the token-family mechanics (Figure 13.3), Ch 53 and 56 extend |
| Rule 5 — When not to use it (≥3, with alternatives) | 10.7.2 |
| Rule 5 — conditions and costs; belief corrections | None owned; JWT-versus-opaque (Ch 12A) consistent with the stateless-session item |

**Independent-style check of the new text only** (accuracy, Enterprise One identifiers, cross-references, figure numbering)

- Rotation and reuse rules match Lab 09 (`bff.py`: 'presenting a used one revokes the family') and Lab 05 (`oauth_lab.py` lines 222–224); the grace window matches Section 10.6.1.
- CAEP receivers (BFFs and API gateway C-18) and the one-minute target (illustrative) match Section 10.8.1; access-token lifetime stated as minutes (Figure 12A.2 and Section 13.8.1 use five minutes) after the check removed an unsupported explicit figure in the first draft.
- On-device misuse of a non-exportable key restates Chapter 9 Section 9.3.3 and DBSC/DPoP limits stated in Section 10.4.5. SP 800-63B-4 reauthentication limits and PCI DSS 8.2.8 restate register C5-01 and C10-06.
- Identifiers: C-03, C-05, C-18, C-29, C-30, AF-04, AZ-12.

**Status: COMPLETE (v0.3.0)**
