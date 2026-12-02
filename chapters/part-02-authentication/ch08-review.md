# Chapter 8 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-13 · **Status after review:** TECHNICAL REVIEW (independent review not yet run)

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | All 20 TOC topics covered. Platform-authenticator internals → Ch 9; total-loss recovery → Ch 11; CTAP wire detail summarised only (justified in front matter). |
| 2 Technical accuracy | Pass (self), ◐ | Authenticator-data layout, flag bits, COSE ES256 parameters and the signature base are exercised by Lab 04 and the CBOR round-trip test. WebAuthn L3 status and CXF/CXP status ✔ (C8-01, C8-02). Level 3 feature details, attestation formats, MDS contents and FIDO history dates from prior knowledge (◐, C8-03). No CTAP version numbers claimed. |
| 3 Security | Pass (self) | Threat model includes downgrade, recovery and provider takeover; phishing resistance tied explicitly to the RP's origin check. |
| 4 Diagrams | Pass | Mermaid Figure 8.1 parses (semicolons removed from messages). |
| 5 Implementation | Pass | Lab 04: 14 tests; Listing 8.1 matches the source verbatim. Deviation: Python instead of a Java library with a browser. Teaching code, ES256 and `none` attestation only. |
| 6 Illustrative values | Pass | `bank.example`, the 25,000 EUR threshold and country domains are marked illustrative; keys are generated per run. |
| 10 Independent review | **Not yet run** | Deferred to save usage. |

Probe points for the independent reviewer: the related-origins document name and format; whether the Signal API, hints and conditional create are in the 25 Aug 2026 Recommendation as described; the SP 800-63B-4 syncable-authenticator rule (C5-01); Keycloak WebAuthn flow names; whether the software authenticator's simplification (no RP-ID-to-origin check) is clearly enough flagged.

## Independent review — disposition (v0.2.1, 2026-11-21)

Independent review: `ch08-independent-review.md` (APPROVE WITH MINOR REVISIONS; 4 Minor, 2 Nit). v0.2.0 archived in `archive/ch08-v0.2.0-prereview/`. All ◐ markers in the text resolved (register C8-03 ✔).

| Finding | Disposition |
|---|---|
| R8-01 | Fixed (formed July 2012, launched February 2013). |
| R8-02 | Fixed (`enterprise-one.example`). |
| R8-03 | Fixed. |
| R8-04 | Fixed. |
| R8-05 | Fixed. |
| R8-06 | Not fixed — Phase 6. |

Lab 04: 14 tests pass; Listing 8.1 verbatim; Mermaid 1/1. **Status: COMPLETE** (v0.2.1).


## Rules retrofit (2026-11-23)

Editorial rules of 2026-11-23 (EDITORIAL_GUIDELINES §3A; QUALITY_CHECKLIST Gate 11) applied to v0.2.1, giving v0.3.0. Pre-retrofit copy: `archive/ch08-v0.2.1-rules/`.

**Added or changed**

- Section 8.2.1 Where this sits: Figure 8.0, CD-3 highlight (`ch08-where`; P-USER, AUTHN, PLAT, CLIENT, C-08, C-01, C-03, C-04 — the variant registered in phase 1) and a paragraph naming the neighbours by Enterprise One identifier and chapter. Former 8.2.x subsections renumbered (+1); no references outside the chapter headings existed.
- Section 8.5.3 (new, flagship FS-02): nine numbered steps of a customer passkey sign-in — OIDC redirect, Keycloak WebAuthn Passwordless options with a single-use challenge and empty allowCredentials under conditional mediation, browser RP ID enforcement, user verification and signature, assertion fields, verification at C-08 in the order of 8.4.4 (counter 0 and BE/BS handling), C-05 scoring and AAL2, session and ID token with acr/amr/auth_time, audit — plus the workforce variant (device-bound passkey; AAL3 security key for AZ-13) and two failure branches: a phishing page (RP ID and origin refusals) and takeover through the platform account's recovery. N.5 prose 333 → 1258 words.
- Section 8.7.3 When not to use it: the mandatory correction 'passkeys are not magic' (recovery as the real authenticator, synced-credential custody, device and ecosystem limits, unprotected session) followed by: synced passkeys at AAL3; attestation for consumers; machines and agents; removing passwords before recovery is ready; hand-written RP code.
- Metadata: version 0.3.0, `editorial_rules: 2026-11-23`, revision note, enterprise_one_elements extended (C-04, C-38, C-29, AF-01, AF-04, AF-05).

**Gate 11 self-check**

| Item | Result |
|---|---|
| Rule 1 — why, problem, predecessors and their limits | 8.1.1 (U2F/UAF, FIDO2, passkeys) and 8.1.2 (including what FIDO2 does not solve) |
| Rule 1 — where to use / not use | 8.7.1; 8.7.3 |
| Rule 2 — N.2.1 Where this sits | 8.2.1, Figure 8.0 (CD-3) |
| Rule 2 — shown in an Enterprise One flow; what crosses each boundary | 8.5.3 (new, flagship FS-02) |
| Rule 3 — canonical diagrams only for architecture | Figure 8.0 only; Figure 8.1 is a sequence |
| Rule 4 — complete numbered walkthrough + failure branch | 8.5.3 (new, flagship FS-02) |
| Rule 4 — flagship scenario | Owner of FS-02 — complete walkthrough in 8.5.3; Ch 16 extends it |
| Rule 5 — When not to use it (≥3, with alternatives) | 8.7.3 |
| Rule 5 — conditions and costs; belief corrections | Passkeys are not magic — owner; present in full in 8.7.3 and illustrated by 8.5.3 failure branch 2 |

**Independent-style check of the new text only** (accuracy, Enterprise One identifiers, cross-references, figure numbering)

- Every WebAuthn field and check in 8.5.3 (challenge storage and single use, RP ID suffix rule, conditional mediation attributes, clientDataJSON type/challenge/origin, authenticatorData flags UP/UV/BE/BS and counter, userHandle, verification order) restates Sections 8.4.2–8.4.4 and 8.5.1–8.5.2, verified against WebAuthn Level 3 (register C8-01, C8-03).
- Keycloak WebAuthn Passwordless configuration, RP ID enterprise-one.example, attestation none, UV required and the AAGUID allow-list for AZ-13 keys match Section 8.8.1.
- Synced passkeys not permitted at AAL3 matches Figure 5.1 and SP 800-63B-4 (register C5-01).
- Failure branch 2 claims only that WebAuthn cannot distinguish a synced copy — a direct consequence of syncing the same private key; no new external facts.
- Identifiers: C-01, C-03, C-04, C-05, C-08, C-38, C-29, AF-01, AF-04, AZ-13, TB-2W, TB-2C, TB-8.

**Status: COMPLETE (v0.3.0)**
