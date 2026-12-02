# Chapter 4 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-12 · **Status after review:** TECHNICAL REVIEW (independent review deferred at the author's request)

## Self-review against quality gates

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass | All TOC topics: IdPs, SPs/RPs, AS, RS, brokers, directories, credential stores, policy engines, trust authorities, patterns, centralized vs decentralized, logical roles vs deployable services, trust relationships and failure propagation. Full depth; §10–12 omitted with justification in front matter (protocol messages in 12–16, cryptography in 4A). |
| 2 Technical accuracy | Pass (self) | Standard statuses taken from STANDARDS_CATALOGUE (✔ rows) and RESEARCH_REGISTER C4 (RFC 9207, OpenID Federation 1.0, XACML 3.0, AuthZEN 1.0, Keycloak 26.8.2). Self-check corrected one error before release: NIST SP 800-207's *policy administrator* had been mapped to the XACML PAP; it is half of the PDP (with the policy engine). |
| 3 Standards | Pass | Table 4.6 with status labels and dates; Keycloak cited as project documentation, not a standard. |
| 4 Diagrams | Pass | Figures 4.2 and 4.3 parse (Mermaid check 2/2). Interactive Figures 4.1 and 4.4 generated with their static tables from `publication/html/figures/src/ch04_data.py`; jsdom run clicks every control with 0 errors; screenshots inspected. |
| 5 Implementation | Pass | Lab 01 validated 13/13 against Keycloak 26.8.2 on OpenJDK 21 (distribution path). Compose path written but **not executed** (no container runtime in the authoring environment) — stated in the lab README. Listing 4.1 is copied verbatim from `e1lab.py` and labelled as teaching code. Lab passwords and keys are generated per run, never committed. |
| 6 Security | Pass | Table 4.4 threat model; nine failure scenarios with propagation path, bound and mitigations; lab negative tests (audience, issuer/realm, `alg=none`, assertion replay, secret fallback, ROPC, PKCE, redirect URI). |
| 7 Operations | Pass | §4.12 operational checklist by role; §4.13 failure modes. |
| 8 Cross-references | Pass | Forward references to 4A, 12A, 13–17, 19, 20, 26, 27, 29, 31, 32, 35, 40A, 41, 43, 50, 53, 55–57, 60 logged in CROSS_REFERENCES. |
| 9 Editorial | Pass | Tables 4.1–4.6 and figures 4.1–4.4 numbered in order; illustrative domains only; acronyms in ACRONYMS. |
| 10 Independent review | **Deferred** | Per the author's instruction ("review them later"). Chapter cannot be COMPLETE until it is done. |

## Points for the independent reviewer to probe

1. Role assignments in Figure 4.1 (e.g., whether C-02 Active Directory should be listed as an authorization server / token service for its Kerberos ticket-granting role).
2. Propagation lists in Figure 4.4, in particular the bounds stated for the PDP-outage and SPIRE-outage scenarios, which depend on cache lifetimes the book sets later (Chapters 27, 32).
3. Table 4.3: whether "Trust federation by statement" should be a separate style or a mechanism inside the federated style.
4. Lab 01: the claim that a workforce token is rejected by the customer realm *because* that realm's JWKS lacks the key (issuer check would also reject it; the test asserts rejection, not which check fired).

---

## Independent review — disposition (v0.2.0, 2026-11-13)

Independent review: `ch04-independent-review.md` (REVISION REQUIRED; 0 Critical, 8 Major, 15 Minor, 4 Nit). v0.1.0 of the chapter, review files, Lab 01 sources, figure generator and figures archived in `archive/ch04-v0.1.0/`. Self-review corrections: Gate 5 said "Lab 01 validated" while `make down-local` did not stop the server and three verifier checks were untested; Gate 2 missed that C-01 is a vendor-hosted IdP.

| Finding | Disposition |
|---|---|
| R4-01 Major | Fixed. Broker scenario now reaches C-01, C-03 and their brokered relying parties; bound rewritten (partner-only identities and roles in each plane); Figure 4.3 adds broker → both planes; §4.6.4 and the transitive-trust lesson say so. |
| R4-02 Major | Fixed. C-09, AWS accounts and C-13 added to both workforce IdP scenarios and to Figure 4.3. |
| R4-03 Major | Fixed. C-01 described as vendor-held key custody (§4.6.2, §4.6.6, §4.7.1, §4.7.3, §4.8.2, §4.8.3, Figures 4.2–4.4, takeaways); Figure 4.2 drops the HSM; key-custody scenario no longer lists C-01 or C-03; Keycloak issuers recorded as a custody exception (Chapter 4A, Table 4A.3; register R44-05 ◐). |
| R4-04 Major | Fixed. Issuing-CA bound rewritten (root anchoring, revocation checking, lifetimes bound certificates not issuance); mitigations add name constraints, issuing-CA anchoring and revocation checking; offline root moved to recovery. |
| R4-05 Major | Fixed. `validate.py` reads the client's stored secret through the admin API and asserts it is refused by Basic and POST (`invalid_client`); README and §4.11 explain that the authenticator type is the control. |
| R4-06 Major | Fixed. Live checks added for tampered payload (signature) and right-keys/wrong-issuer (issuer); every negative check asserts the reason; 12 offline tests (`tests/test_verifier.py`) cover expiry, not-yet-valid, `crit`, token type, algorithm/key mismatch, non-numeric `exp`, ES256 length and malformed input. |
| R4-07 Major | Fixed. `up-local` records the PID; `down-local` stops it and waits for exit, then confirms the port is closed; `clean-local` added. Verified: stops in about 3 s with no Java process left. |
| R4-08 Major | Fixed. PIP and PAP split in Figure 4.1 and Table 4.1; C-05, C-11, C-14, C-16 reassigned per Enterprise One. |
| R4-09 | Fixed. PDP scenario split into central distribution (staleness) and local replica (that enforcement point); SPIRE defaults (1 h / 5 min) and node/entry behaviour; workforce IdP outage bound adds key-cache expiry. |
| R4-10 | Fixed. OpenID Federation 1.1 cited with the split; [OIDF-FED-1.1] added. |
| R4-11 | Fixed. PEP/PDP from RFC 2753 (2000); XACML 1.0 (2003) added PIP/PAP. XACML 1.0 date ◐ (register R44-07). |
| R4-12 | Fixed. Figure 4.4 panel lists origin and affected components; visually hidden "(origin)/(affected)" text; `aria-pressed` on Figure 4.1. A `<noscript>` table was not added (the HTML edition requires JavaScript throughout; the print edition keeps the static tables). |
| R4-13 | Fixed. "Most arrows"; certificate and metadata trust named as key trust, provisioning as configuration trust; all Figure 4.3 edges and Figure 4.4 "via" labels use the four kinds (checked by an assertion in the generator). |
| R4-14 | Fixed. Mitigations moved to the rows they address; stolen-key row adds cache flush and tenant/audience-restricted validation. |
| R4-15 | Fixed. Added C-10, C-23, C-24, C-33, C-34, C-37; C-36 renamed with an issuer/verifier role distinct from the authenticator verifier; C-03 gets the signal role; caption says "(selection)" and lists omitted components. |
| R4-16 | Fixed. Shared master-realm administrator named in §4.7.3 and the lab README. |
| R4-17 | Fixed. Algorithm bound to the JWK; per-issuer allow-list (RS256); `crit` rejected; access-token type checked (Keycloak `typ: Bearer`, or RFC 9068 `at+jwt`); numeric claims validated inside the try; ES256 length checked. Listing 4.1 re-synchronized (verbatim). |
| R4-18 | Fixed. Assertion typed `client-authentication+jwt` (Keycloak accepts it, verified); issuer as sole audience noted; Keycloak's audience leniency noted; RFC 7523, RFC 7636 and the bis draft added to Table 4.7, bibliography and catalogue. |
| R4-19 | Fixed. Rendered realm files, `.env` (umask 077), `lab.json` and key all 0600; SHA-1 of the Keycloak archive verified against the published value (same-origin limitation stated); `fullScopeAllowed: false` on all lab clients; `__pycache__/` ignored. |
| R4-20 | Fixed. `service_account` scope and the `roles`-scope audience mechanism named in §4.11, Table 4.5 and README. |
| R4-21 | Fixed. Front matter records omitted sections and owners; STRIDE and ATT&CK (T1606.002, T1484.002) in Table 4.4; Figure 4.3 grouped into TB-9, TB-7, TB-2W, TB-2C, TB-4 and authorization subgraphs; failure table numbered (Table 4.6; references Table 4.7); lab deviations recorded in the README, §4.11 and LAB_STRATEGY. **Open:** compose path still to be executed before COMPLETE. |
| R4-22 | Fixed. Broker account linking and pre-account hijacking in Table 4.4 with controls; lab README explains `verifyEmail: false` (no SMTP). |
| R4-23 | Fixed. "Trust federation by statement" folded into the federated style as bilateral vs multilateral. |
| R4-24 | Fixed. PKCE, SAML, XACML, OIDC, SSF, JWKS, SPIFFE, SVID, PAM, M2M, SCIM, LDAP, MFA, IAM, CA, HSM, KMS, PKI expanded at first prose use. |
| R4-25 | Fixed. SPIFFE wording; glossary note on OpenID Federation Trust Anchor; six new glossary terms. |
| R4-26 | Fixed. Figure 4.2 shows the browser redirects, the back-channel token request with the PKCE verifier and an `alt` error branch. |
| R4-27 | Fixed. Key material compared; Location header case-insensitive; `sub` placeholder in the expected token; Exercise 1 redesigned to exercise the audience check; review question 11 covers architecture styles; front matter adds AP-03, TB-5, TB-8. |

Validation after revision (2026-11-13, fresh scratch copy, Keycloak 26.8.2, OpenJDK 21): `make init` (all files 0600), checksum OK, `make validate` 15/15, `make test` 12/12, `make down-local` stops the server. Mermaid 2/2 (chapter) and 1/1 (README); jsdom 0 errors; Listing 4.1 verbatim. Status: awaiting the reviewer's fix verification.

## Fix verification disposition (v0.2.1, 2026-11-13)

Fix verification returned APPROVE WITH MINOR REVISIONS (26 resolved, 1 partial: R4-21; new: 6 Minor, 2 Nit). The reviewer stated that no further independent round is needed if the compose run, the RFC 10070 citations and the Figure 4.3/4.4 corrections are done and `make validate` and `make test` still pass.

| Finding | Disposition |
|---|---|
| N4-01 Minor | Fixed. Verified at rfc-editor.org: the RFC 7523 update is **RFC 10070** (Proposed Standard, Nov 2026; updates RFC 7521, 7522, 7523, 9126; token endpoint MUST NOT be used as `aud`). Updated in §4.11, Table 4.7, `e1lab.py`, the lab README, Chapter 3 (v0.2.3, v0.2.2 archived), the bibliography, the catalogue and the register (R44-09). |
| N4-02 Minor | Fixed. Figure 4.3 regrouped: C-25 inside TB-9, C-09 in TB-5, C-13 in TB-8, C-18 and C-19 at the edge (TB-0); caption explains; `GW → CAPI` labelled (transitive trust). |
| N4-03 Minor | Fixed. Broker mitigation now names the Keycloak custody exception and its compensating controls. |
| N4-04 Minor | Fixed. "Policy bundle distribution unavailable": origin C-14 (bundle service), runtime dependency leading to staleness. |
| N4-05 Minor | Partly fixed, untested. `make init` records the host UID; `compose.yaml` runs Keycloak as that UID with group 0 so the 0600 realm files are readable. Still open with R4-21 until a container runtime is available. |
| N4-06 Minor | Fixed. One [RFC10070] entry in the bibliography and one RFC 10070 row in the catalogue (both draft entries removed). |
| N4-07 Nit | Fixed. Claim softened to "the main checks"; offline test added for a key published with `use: enc` (13 offline tests). The ES256 length check stays as defence in depth (a wrong-length signature also fails verification). |
| N4-08 Nit | Fixed. `init_lab.py` sets `umask 077` before creating files. |
| R44-05 | Resolved. Keycloak has no native HSM key provider; HSM vendors supply key-provider plugins through its SPI (Thales Luna, Securosys). Noted in §4.6.6 and in Chapter 4A Table 4A.3 (v0.2.2, v0.2.1 archived). |
| R44-07 | Resolved. XACML 1.0 OASIS Standard February 2003 (reviewer-confirmed). |

Validation (fresh scratch copy, 2026-11-13): `make init` (all files and directories owner-only), `make validate` 15/15, `make test` 13/13, `make down-local` stops the server; Mermaid 2/2; jsdom 0 errors; Listing 4.1 verbatim.

**Status: TECHNICAL REVIEW (v0.2.1).** All review findings are addressed except R4-21/N4-05: the Lab 01 container path must be executed on a machine with a container runtime before Chapter 4 is marked COMPLETE.

## Independent review of v0.3.0 — disposition (v0.3.1, 2026-11-21)

Review appended to `ch04-independent-review.md` (APPROVE WITH MINOR REVISIONS; 5 Minor, 2 Nit). v0.3.0 and its two interactive figures archived in `archive/ch04-v0.3.0-prereview/`.

| Finding | Disposition |
|---|---|
| R4B-01 | Fixed (2 million customers). |
| R4B-02 | Fixed (Section 4.5.2). |
| R4B-03 | Fixed: decision table added to 4.7.2. |
| R4B-04 | Fixed in `ch04_data.py`; figures regenerated; static rows match the generator output. |
| R4B-05 | Fixed. |
| R4B-06 | Fixed. |
| R4B-07 | Not fixed — Phase 6 renumbering pass. |

**Status: TECHNICAL REVIEW** (v0.3.1). The only remaining gate is the Lab 01 Docker Compose path, which the author must execute; once it passes, the chapter can be marked COMPLETE without further review.

## Rules retrofit and review — disposition (v0.4.0, 2026-11-23)

Editorial rules of 2026-11-23 applied to v0.3.1 (archived in `archive/ch04-v0.3.1-rules/`), then reviewed against all gates (`ch04-independent-review.md`, "Review (2026-11-23)": APPROVE WITH MINOR REVISIONS; 4 Minor, 2 Nit).

**Added:** Section 4.2.1 Where this sits (Figure 4.0, CD-1 highlight `ch04-where`, eighteen components; neighbours paragraph); former 4.2.1–4.2.2 renumbered 4.2.2–4.2.3 (no external references existed); Section 4.5.1 numbered walkthrough of Figure 4.3 (eight steps with the role and trust relationship at each step) plus a signing-key compromise branch (N.5 379 → 1011 words of prose); Section 4.7.3 When not to use it (broker with one upstream, one deployable per role, external custody everywhere, signals for receivers that cannot act, holder-held credentials for workforce sign-in); metadata `editorial_rules`, version 0.4.0, elements + C-38, C-29, AF-01, TB-0, TB-3.

| Finding | Disposition |
|---|---|
| R4C-01 | Fixed (4.1.1 predecessor and its limits). |
| R4C-02 | Fixed (Figure 4.2 caption). |
| R4C-03 | Fixed. |
| R4C-04 | Fixed. |
| R4C-05 | Fixed. |
| R4C-06 | Deferred to Phase 6 (CROSS_REFERENCES §3). |

**Compose path (2026-11-23):** not runnable here — no Docker daemon, and `quay.io` refused by the egress proxy (403). Not worked around.

**Status: TECHNICAL REVIEW** (v0.4.0; parked). Remaining gate: the author's Lab 01 compose run.


## Closure (2026-11-23)

The author ran the Lab 01 container path (`make init`, `make up`, `make validate`, `make test`) on WSL2 with Docker: `make validate` 15/15 PASS (issuer separation, key separation, private_key_jwt grant, token verification, audience and issuer rejection, tampering, alg none, assertion replay, stored-secret refusal, password grant refusal, PKCE required, unregistered redirect refused); `make test` 13/13 OK. The last open item (findings R4-21/N4-05) is closed. Chapter 4 marked COMPLETE at v0.4.1 (no text change beyond the lab-status note). Docker/Compose versions were not reported and are not recorded.
