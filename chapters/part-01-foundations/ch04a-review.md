# Chapter 4A — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-12 · **Status after review:** TECHNICAL REVIEW (independent review deferred at the author's request)

## Self-review against quality gates

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass | All sixteen TOC topics covered: security goals, randomness, hashes, MACs, AEAD, key derivation, RSA/ECDSA/EdDSA, key agreement and ML-KEM, what signatures prove, public-key validation and trust anchors, key generation and hardware protection, rotation and revocation, algorithm identifiers and negotiation, agility, post-quantum threat model, misuse patterns. Full depth; §10 omitted with justification in front matter. |
| 2 Technical accuracy | Pass (self) | Statuses checked against primary sources in RESEARCH_REGISTER §2.6 (C4A-01 – C4A-12). One item ◐: FIPS 206 "no public draft" (absence; re-check before publication). Cryptoperiods in Table 4A.3 labelled illustrative Enterprise One policy. |
| 3 Standards | Pass | Table 4A.6 with status labels; drafts (SP 800-57 Rev 6, SP 800-131A Rev 3) cited as drafts with the final revision in force. STANDARDS_CATALOGUE refreshed to v0.2.2 (v0.2.1 archived): RFC 9964 ⚠ → ✔, SP 800-227 ⚠ → ✔, SP 800-90C and RFC 9864 added. |
| 4 Diagrams | Pass | Two Mermaid figures (4A.2, 4A.4) parse. Three interactive figures generated with their static tables from `publication/html/figures/src/ch04a_data.py`; Figure 4A.5 reads the sizes Lab 37 measured (`expected/sizes.json`), so figure, table and lab agree. jsdom run 0 errors; screenshots inspected (a first screenshot of 4A.5 showed empty bars because headless Chrome captured before the width transition; DOM dump and a second capture confirmed correct rendering). Figures renumbered into reading order before release. |
| 5 Implementation | Pass | Lab 37 validated: 13/13 Python experiments on `cryptography` 50.0.1 (Python 3.13), 7 unit tests, 200-iteration flakiness check with no failures; 8/8 Java checks on OpenJDK 21.0.12. Listings 4A.1 and 4A.2 copied verbatim and labelled teaching code; unsafe modules are named `teaching_*` and their outputs are verified with the real library. |
| 6 Security | Pass | Attacks presented defensively and self-contained (forgery, prediction and key recovery against locally generated keys only); Table 4A.2 misuse table; Table 4A.5 threat model. |
| 7 Operations | Pass | §4A.12 signals; §4A.13 failure modes; key inventory pattern in §4A.7. |
| 8 Cross-references | Pass | Logged in CROSS_REFERENCES §3 (4A.3 – 4A.11). |
| 9 Editorial | Pass | Tables 4A.1–4A.6, figures 4A.1–4A.5 and listings 4A.1–4A.2 numbered in order; no pipe characters inside generated table cells (‖ used for concatenation); acronyms added to ACRONYMS. |
| 10 Independent review | **Deferred** | Per the author's instruction ("review them later"). Chapter cannot be COMPLETE until it is done. |

## Points for the independent reviewer to probe

1. §4A.6.15 and Table 4A.4: whether the post-quantum guidance for long-lived trust anchors is appropriately hedged for 2026 (composite and ML-DSA certificate profiles are still drafts or new RFCs).
2. Table 4A.3: whether ES256 for the workforce IdP plus "RSA with SHA-256 for SAML" is the right default, and whether the illustrative cryptoperiods could be mistaken for recommendations.
3. §4A.6.1: the treatment of non-repudiation (technical evidence versus attribution).
4. Lab 37 E04 and E09: whether demonstrating token prediction and nonce-reuse key recovery is presented safely enough (local keys only; no network; teaching modules isolated).
5. §4A.14: "ML-DSA deterministic: optional (hedged by default)" wording against FIPS 204.

---

## Independent review — disposition (v0.2.0, 2026-11-13)

Independent review: `ch04a-independent-review.md` (REVISION REQUIRED; 0 Critical, 6 Major, 15 Minor, 6 Nit). v0.1.0 of the chapter, review files, Lab 37, figure generator and figures archived in `archive/ch04a-v0.1.0/`. Self-review correction: Gate 5 said each cited experiment showed what the chapter claimed; R4A-06 showed several did not.

| Finding | Disposition |
|---|---|
| R4A-01 Major | Fixed. Table 4A.3 split by who controls the key: Entra ID (C-01) vendor-held, relying-party-side controls; Keycloak issuers (C-03, C-07) an accepted exception with compensating controls (Chapter 57); custody rule reworded as "where the product allows it"; §4A.6.11 and Figure 4A.3 scoped to self-operated issuers. Chapter 4 corrected to match. |
| R4A-02 Major | Fixed. Self-operated OIDC issuers publish RS256 (required by OIDC Core §15.1, default per §3.1.3.7) and ES256; "one active key per algorithm per issuer"; Table 4A.4 row 1 rewritten. |
| R4A-03 Major | Fixed. Root CA validity ends by 2035 with a planned ML-DSA or composite successor; Avoid cell rewritten; §4A.6.15 states the final IR 8547 scope and the RFC 9881 / composite status. |
| R4A-04 Major | Fixed. Compromise practice and §4A.6.12 rewritten (own RPs flushed, external RPs notified, SAML SPs manual; exposure = slowest external cache); standby key in Figure 4A.4, Figure 4A.3 and Table 4A.6; short JWKS `max-age` and refresh-on-unknown-`kid`. |
| R4A-05 Major | Fixed. Hash "Provides" qualified ("only when the digest itself is protected") in the figure, static table and §4A.6.3; integrity definition in §4A.6.1 covers deliberate change. |
| R4A-06 Major | Fixed. Every experiment carries a kind ("demonstrates failure" / "shows correct practice"); new E14 (AES-CTR tampering) and E15 (X25519 man in the middle); E08 retitled; Lab 37 columns in Figure 4A.1 and Table 4A.2 say what each experiment shows; timing claim for E03/J06 dropped; padding oracle marked not demonstrated. |
| R4A-07 | Fixed. E02 now applies the extension to the HMAC tag and asserts it fails. |
| R4A-08 | Fixed. `Ed25519` identifier; ES256 branch converts r‖s and rejects other lengths; E13 contrasts `verify_naive` (accepts `none` and HS256 confusion) with `verify_pinned`; test that DER is rejected. |
| R4A-09 | Fixed. Figure 4A.2 adds `use=sig` and `typ = at+jwt`; caption explains. |
| R4A-10 | Fixed. §4A.6.10 and Table 4A.2 reworded (allowlist bound to issuer; `x5c` with path validation; DPoP `jwk` bound by `cnf.jkt`; SSRF). |
| R4A-11 | Fixed. Lab 01's verifier now binds the algorithm to the key (Chapter 4 R4-17); §4A.6.13 points to it. |
| R4A-12 | Fixed. §4A.6.1 adds time-stamping, transaction-bound challenges with user verification, and evidence retention against the PQ timeline. |
| R4A-13 | Fixed. Private key destroyed at deactivation; Destroyed defined accordingly; compromise reachable "from pre-activation, active, suspended or deactivated"; Figure 4A.4 sequence reordered. |
| R4A-14 | Fixed. ECDSA size measured from the JWS form; RSA modulus measured; §4A.14 note corrected. |
| R4A-15 | Fixed. Length extension limited to SHA-256/SHA-512; truncated variants and SHA-3 noted. |
| R4A-16 | Fixed. Hybrid X25519MLKEM768 is the TLS default. |
| R4A-17 | Fixed. Session-key cryptoperiod "30 days or 2^32 encryptions"; M2M row restricted to partner clients; own workloads via SPIRE (AP-04). |
| R4A-18 | Fixed. STRIDE categories in Table 4A.5, detective controls link to Chapter 53; listing captions state Python 3.13 and `cryptography` 50.0.1; mandated banner in captions, module docstrings and README. |
| R4A-19 | Fixed. CSPRNG, KMAC, DHKEM, HPKE, CBC, CTR, ECB expanded; "man in the middle" used throughout; ACRONYMS updated. |
| R4A-20 | Mostly fixed. SP 800-90A/B, 800-56C, 800-108, 800-185, FIPS 140-3, RFC 4226/6238, 9068, 9180 added; JEP keys split; RFC 9794 month and authors, RFC 10024 title, RFC 9881 authors. **Deferred:** RFC 9935 authors (copy-edit). RFC 7636 and 9954 are not cited in the 4A text. |
| R4A-21 | Fixed. Chapter 45 references replaced (8, 15, 20); AZ-13 wording and chapters aligned; CI pipeline points to Appendix F. |
| R4A-22 | Fixed. Front matter aligned. |
| R4A-23 | Fixed. Tables 4A.6 and 4A.7 numbered, references now Table 4A.8; Mermaid captions name C-03. |
| R4A-24 | Fixed. §4A.6.15 lists the broken algorithms and notes AES-128 remains acceptable. |
| R4A-25 | Fixed. Hybrid definition hedged per RFC 9794. |
| R4A-26 | Fixed. README versions and JDK-17 failure symptom. |
| R4A-27 | Fixed. `aria-pressed` on goal, primitive, state buttons and size rows. |

Validation after revision: Lab 37 15/15 experiments, 9 unit tests, Java 8/8; 5 repeated full runs without failure; Mermaid 2/2; jsdom 0 errors; listings verbatim. Status: awaiting the reviewer's fix verification.

## Fix verification disposition (v0.2.1, 2026-11-13)

Fix verification returned APPROVE WITH MINOR REVISIONS (26 resolved, 1 partial; new: 2 Minor, 3 Nit). Chapter v0.2.0 is preserved in the reviewer's diff baseline; changes are small and recorded here.

| Finding | Disposition |
|---|---|
| N4A-01 Minor | Fixed. Figure 4A.2 checks "marked as an access token" (RFC 9068 `at+jwt`, or the issuer's documented marker such as Keycloak's payload `typ: Bearer`); caption explains. |
| N4A-02 Minor | Fixed. Destroy-at-deactivation applies where the product supports it; Keycloak keeps passive key pairs until deletion, recorded in Figures 4A.3, 4A.4 and Table 4A.3 as part of the custody exception. |
| N4A-03 Nit | Fixed. Catalogue row for composite ML-DSA now says IESG-approved, RFC Editor queue. |
| N4A-04 Nit | Fixed. E14 hard-coded fact replaced and the test asserts the tampered plaintext; E10 note explains its two halves; all Java checks print their kind. |
| N4A-05 Nit | Fixed. Comment on the HMAC secret in `verify_naive`; Listing 4A.2 re-synchronized. |
| R4A-20 (partial) | Deferred to copy-edit: RFC 9935 authors. |

Validation: Lab 37 15/15, 9 tests, Java 8/8; Mermaid 2/2; listings verbatim. **Chapter 4A marked COMPLETE (v0.2.1).** Pre-publication re-checks carried in the register: FIPS 206 public draft (R44-12), composite certificates (R44-04).

## Post-completion update (v0.2.2, 2026-11-13)

Table 4A.3 now notes that Keycloak has no native HSM key provider and that HSM vendors supply key-provider plugins (register R44-05, resolved during the Chapter 4 fix verification). v0.2.1 archived in `archive/ch04a-v0.2.1/`. Status remains COMPLETE.

## Delta review — disposition (v0.3.1, 2026-11-21)

Delta review appended to `ch04a-independent-review.md` (APPROVE WITH MINOR REVISIONS; 3 Minor). v0.3.0 archived in `archive/ch04a-v0.3.0-prereview/`.

| Finding | Disposition |
|---|---|
| D4A-01 | Fixed. RFC 10073 cited in 4A.9.2 and Table 4A.5; added to Table 4A.8, BIBLIOGRAPHY, STANDARDS_CATALOGUE (row replaces the draft); register R44-04 ✔. |
| D4A-02, D4A-03 | Fixed. |

**Status: COMPLETE** (v0.3.1). Remaining ◐: FIPS 206 public-draft status (C4A-08/R44-12) — peripheral, re-check at publication.


## Rules retrofit (2026-11-23)

Editorial rules of 2026-11-23 (EDITORIAL_GUIDELINES §3A; QUALITY_CHECKLIST Gate 11) applied to v0.3.1, giving v0.4.0. Pre-retrofit copy: `archive/ch04a-v0.3.1-rules/`.

**Added or changed**

- Section 4A.2.1 Where this sits: Figure 4A.0, CD-1 highlight (`ch04a-where`; C-26, C-25, C-22, C-01, C-03, C-08, C-27, C-18, C-21, with notes on vendor-held and self-operated keys) and a paragraph on where keys live and who verifies them. Former 4A.2.x renumbered (no external references existed).
- New Section 4A.5.3 (651 words): one customer access token from key generation (C-03 key provider exception) through JWKS publication, DPoP holder key and `cnf.jkt`, ES256 signing, TLS 1.3 hybrid key exchange, verification at C-18 per Figure 4A.2, SVID-based mTLS anchored in C-25/C-26, and records; failure branches for rotation without a standby key and HS256 algorithm confusion. N.5 844 → 1495 words.
- Section 4A.7.4 When not to use it: asymmetric signatures inside one service; JWE to hide claims; an HSM for every key; custom constructions; post-quantum everywhere now.
- Metadata: version 0.4.0, editorial_rules, revision note, enterprise_one_elements + C-08, C-18, C-21, C-27, TB-3.

**Gate 11 self-check**

| Item | Result |
|---|---|
| Rule 1 — predecessors and limits | 4A.1.1–4A.1.2 |
| Rule 1 — where to use / not use | 4A.7.1 Table 4A.4; 4A.7.4 |
| Rule 2 — Where this sits | 4A.2.1, Figure 4A.0 (CD-1) |
| Rule 2 — E1 flow; what crosses | 4A.5.3 (JWKS, token, DPoP proof, SVIDs per hop) |
| Rule 3 | Figure 4A.0; other figures are a decision flow, state table, sequence and comparison |
| Rule 4 — walkthrough + failure branch | 4A.5.3 + two branches |
| Rule 4 — flagship | None owned |
| Rule 5 — When not to use it | 4A.7.4, five situations |
| Rule 5 — belief corrections | None owned; JWT-vs-opaque (Ch 12A) consistent with the JWE point |

**Independent-style check of the new text only** (accuracy, Enterprise One identifiers, cross-references, figure numbering)

- DPoP details (proof over method, URL, time and access-token hash; `cnf.jkt` thumbprint binding) match RFC 9449 as already used in Chapter 14; the proof key is trusted only through `cnf.jkt` as 4A.5.1 states.
- C-03 key custody stated as the recorded Keycloak key-provider exception (Table 4A.6); RS256 key also published (Table 4A.4), which makes the HS256-with-RSA-public-key confusion scenario coherent.
- Hybrid X25519MLKEM768 (RFC 10024) as in Table 4A.4; SVID chain to C-25 and offline root in C-26 as in 4A.8.1 and Chapter 4 Figure 4.2.
- ML-DSA size comparison ('tens of times larger') follows Table 4A.5 (2,420 vs 64 bytes). Lab 37 teaching modules carry the 'Deliberately vulnerable — laboratory use only' banner (checked in teaching_ecdsa.py).

**Status: COMPLETE (v0.4.0)**
