# Chapter 3 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-12 · **Status after review:** TECHNICAL REVIEW (independent review in progress)

## Self-review against quality gates

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass | All twelve TOC topics plus the taxonomy [+]. Focused depth; omitted template sections justified in metadata. |
| 2 Technical accuracy | Pass (self) | Facts checked against primary sources in RESEARCH_REGISTER §2.4 (C3-01 – C3-08). Two items marked ◐ (C3-09 EUDI deadline from legal analyses; C3-10 NIST AC-6(2) and PCI DSS 8.6 wording). |
| 3 Standards | Pass | Status labels in §3.21; WIMSE and DID 1.1 marked as draft / CR. |
| 4 Diagrams | Pass | Two Mermaid figures parse; two interactive figures generated from one data source (`publication/html/figures/src/ch03_types.py`) that also generates the static table, so text and figure cannot diverge. jsdom run: no errors. |
| 5 Implementation | Pass | Listing 3.1 abridged from `inventory.py` v0.1.0 and labelled as such; 11 tests pass; thresholds marked illustrative. |
| 6 Security | Pass | Threat table by type; four defensive scenarios. |
| 7 Operations | Pass (Focused) | §3.15 operational measures. |
| 8 Cross-references | Pass | Logged in CROSS_REFERENCES §3. |
| 9 Editorial | Pass | Acronyms in figure data expanded at first use; tables 3.1–3.6 and figures 3.1–3.3 numbered in order. |
| 10 Independent review | **In progress** | |

---

## Independent review — disposition (v0.2.0, 2026-11-12)

Independent review: `ch03-independent-review.md` (REVISION REQUIRED; 1 Critical, 7 Major, 28 Minor, 8 Nit). v0.1.0 of the chapter, code, figures and figure generator archived in `archive/ch03-v0.1.0/`. Self-review corrections: Gate 9 claimed acronyms were expanded (R3-34) and Gate 5 that the listing was an abridgement of the code (R3-27); both were wrong.

| Finding | Disposition |
|---|---|
| R3-01 Critical | Fixed. "No *long-lived stored* secret", with bearer-token theft and replay stated; Kubernetes extended-expiry caveat; Figure 3.1 data, threat table, takeaways and Q11 updated. |
| R3-02 | Fixed. Types defined by what an identity is; *credential maturity* introduced as a separate attribute (Table 3.1, §3.6.1, glossary); vendor usages of "service account" and "workload identity" stated; gMSA, Kubernetes and GCP cases placed; Exercise 1 rewritten. |
| R3-03 | Fixed. Decision tree rebuilt (host before physical endpoint; registration before resource identifier; workload question by nature); notes for shared accounts, partner agents and hosts with TPM keys; all listed edge cases traced. |
| R3-04 | Fixed. AC-6(2) "accounts or roles"; separate account stated as Enterprise One's stricter choice. |
| R3-05 | Fixed. GDPR Article 5 applies equally to employees; differences stated as scale and channels. |
| R3-06 | Fixed. Rules scoped by type sets; decentralized and API identities excluded from NHI rules. |
| R3-07 | Fixed. Three agent populations described separately; C-07 for partner agents in text, Figure 3.1, Figure 3.2 and classifier note. |
| R3-08 | Fixed. Status validated (INV-00); disabled or suspended identities with live credentials flagged (INV-13). |
| R3-09 – R3-19 | Fixed (WIT-SVID wording; SP 800-63-4 scope wording and reference; RFC 8707 SHOULD/mapping; RATS vs EAT; `private_key_jwt` from OIDC Core plus rfc7523bis note; MCP optional authorization; eIDAS date 24 Dec 2026 from Implementing Reg. 2024/2979; 802.1AR ML-DSA amendment; Midnight Blizzard wording; privileged accounts in workforce plane; Figure 3.2 issuers incl. C-02, C-07, C-23, C-24, external issuers, owner of record for all NHI). |
| R3-20 | Fixed. "At Enterprise One" column in the static table; workload count corrected; Appendix A described as the reference architecture. |
| R3-21 – R3-27 | Fixed in code v0.2.0: lifetime-based INV-03 with more secret kinds and expired credentials ignored; INV-10 by credential subject; INV-05 with creation grace period and per-type thresholds (consumers excluded); `used_by` defined as distinct workloads and environments normalized; INV-11 (NHI5) and INV-12 (shared human accounts) added; table-driven tests covering every rule and type; listing copied verbatim. |
| R3-28 – R3-30 | Fixed (NHI6 in shared-deployment scenario; gMSA KDS root key and retrieval rights as assets, dMSA mentioned; TPM "reduces", with revocation and clearing). |
| R3-31 – R3-36 | Fixed (RFC 8693, SP 800-63-4, OIDC Core, rfc7523bis, Implementing Reg. 2024/2979 added; Microsoft URLs and NCCoE entry corrected; VCDM alias noted; TOC topic renamed; glossary entries reconciled; acronyms expanded and CI/CD, WIMSE spelling fixed in ACRONYMS; front matter synced; catalogue SPIFFE and WIMSE rows refreshed, previous catalogue archived). |
| R3-37 – R3-44 | Fixed (Nits). |

Status: revisions complete; awaiting the reviewer's fix verification before COMPLETE.

## Round 2 disposition (v0.2.1, code v0.3.0, 2026-11-12)

Fix verification returned REVISION REQUIRED, narrowly (37 resolved, 7 partial; new: 2 Major, 6 Minor, 3 Nit). Chapter v0.2.0 archived in `archive/ch03-v0.2.0/`.

| Finding | Disposition |
|---|---|
| N-01 Major | Credential maturity redefined as two attributes, *kind* (static secret, platform-managed secret, long-lived key pair, short-lived platform-issued) and *binding* (bearer, key, hardware key); recorded in code (`Credential.binding`, `credential_maturity()`), tested. |
| N-02 Major | `Credential.actor` added; INV-10 allows delegated tokens naming the agent as actor and the partner agent's own client credential; tests for both. |
| N-03 | INV-13 limited to credentials that work without the account (certificates, client secrets, keys, refresh tokens); passkeys and passwords excluded; decentralized label corrected. |
| N-04 | Kubernetes 1-year default extension and EKS 90-day period stated with citations ([K8S-APISERVER], [AWS-EKS-SA]); closing paragraph says "nominally short-lived". |
| N-05 | eIDAS reasoning anchored on the Article 5a(23) and 5c(6) acts (2024/2979, 2024/2981); register ◐ for the other acts. |
| N-06 | Partner agent identifier claims stated as partner-asserted; accountability contractual (Chapter 2, Section 2.10). |
| N-07 | q5/q6 ask about the identity, not the entity; machine note and §3.10 rule on role sessions issued to software on a host. |
| N-08 | Register C3-10 corrected and reordered; C3-05 source URL added. |
| N-09 – N-11 | Catalogue rows, ACRONYMS (KDS, dMSA, M2M) and Table 3.6 title aligned; INV-08 excludes machines and devices; a future-dated credential is reported (INV-00) and excluded without suppressing other rules. |
| R3-07, R3-15, R3-21, R3-24, R3-25, R3-27, R3-34 (partial) | Table 3.1 and §3.12 agent wording; eIDAS (N-05); `refresh_token` added to static secrets; environment normalization handles production-*, prd-*, dr; INV-11 relabelled (NHI5 needs entitlement analysis); listing elisions marked with comments; IGA in Figure 3.2 and M2M expanded. |

## Round 3 (final) disposition (v0.2.2, code v0.3.1, 2026-11-12)

Round 2 verification: **APPROVE WITH MINOR REVISIONS** (no Critical or Major open). Applied: GLOSSARY "Agent identity" and "Credential maturity" aligned with the chapter (R3-07, N-01); binding derived from credential kind, impossible combinations rejected (R2-02); `keytab` and `user_refresh_token` added to credentials that outlive the account (N-03); INV-10 exemption limited to `delegated_token` naming the agent as actor, partner-agent inventory modelling stated (R2-01); environment prefixes limited to prod/production/prd, with dr and live exact only (R2-03); classifier workload note carries the acceptance-period caveat (R2-04). Tests pass.

**Status: COMPLETE.** Open copy-edit item: entry-into-force dates of eIDAS implementing acts 2024/2977, 2980 and 2982 (register C3-09 ◐, for Chapter 50).

## Post-completion update (v0.2.3, 2026-11-13)

The RFC 7523 update cited as an Internet-Draft in the RFC Editor queue was published as RFC 10070 (Nov 2026). One sentence and the reference row updated; v0.2.2 archived in `archive/ch03-v0.2.2/`. No other change; status remains COMPLETE.

## Delta review — disposition (v0.3.1, 2026-11-21)

Delta review appended to `ch03-independent-review.md` (APPROVE WITH MINOR REVISIONS; 4 Minor, 2 Nit). v0.3.0 and `ch03-classify.html` archived in `archive/ch03-v0.3.0-prereview/`.

| Finding | Disposition |
|---|---|
| D3-01 | Fixed (Chapter 43). |
| D3-02 | Fixed in `ch03_types.py`; figures regenerated (taxonomy unchanged, classify note now Section 3.5.2). |
| D3-03 | Fixed. |
| D3-04 | Fixed. |
| D3-05 | Fixed. |
| D3-06 | Not fixed — deferred to the Phase 6 renumbering pass to avoid renumbering every later table. |

**Status: COMPLETE** (v0.3.1).


## Rules retrofit (2026-11-23)

Editorial rules of 2026-11-23 (EDITORIAL_GUIDELINES §3A; QUALITY_CHECKLIST Gate 11) applied to v0.3.1, giving v0.4.0. Pre-retrofit copy: `archive/ch03-v0.3.1-rules/`.

**Added or changed**

- Section 3.2.1 Where this sits: Figure 3.0, CD-1 highlight (`ch03-where`; six populations and the issuing systems C-01, C-03, C-06, C-07, C-13, C-22, C-23, C-35, C-11) and a paragraph naming the issuer of each identity type and its chapter. Former 3.2.1–3.2.2 renumbered; the in-chapter reference in 3.1.1 updated (3.2.3).
- New Section 3.5.3 (593 words): one service, several identities — eight steps from catalogue entry with owner (C-12) through SPIRE registration and X.509-SVID (C-22, AF-09), EKS Pod Identity role session (C-23, C-10, AF-10), API audience at C-03, partner client registration, use through C-18 and C-21 (AF-12, AZ-06), rotation and termination; orphan failure branch tied to Listing 3.1 finding INV-02. N.5 546 → 1139 words.
- Section 3.7.2 When not to use it: the taxonomy as an authorization model; splitting identities in tiny estates; NHI as one category; separate silos for wallets and agents.
- Metadata: version 0.4.0, editorial_rules, revision note, enterprise_one_elements + C-20, C-21, C-15, AF-09, AF-10, AF-12.

**Gate 11 self-check**

| Item | Result |
|---|---|
| Rule 1 — predecessors and limits | 3.1.1 (user-only vocabulary, service accounts with typed passwords, lagging vocabulary) |
| Rule 1 — where to use / not use | 3.7.1; 3.7.2 |
| Rule 2 — Where this sits | 3.2.1, Figure 3.0 (CD-1) |
| Rule 2 — E1 flow; what crosses | 3.5.3 (SVID, role session, audience-bound token per verifier) |
| Rule 3 | Figure 3.0; Figure 3.3 is a decision tree (allowed) |
| Rule 4 — walkthrough + failure branch | 3.5.3 + orphan branch |
| Rule 4 — flagship | None owned; FS-05 (Ch 30) and FS-06 (Ch 33) previewed in steps 4 and 6 |
| Rule 5 — When not to use it | 3.7.2, four situations |
| Rule 5 — belief corrections | Agent identity ≠ service account (owner Ch 52) consistent (3.6.2, 3.8.1) |

**Independent-style check of the new text only** (accuracy, Enterprise One identifiers, cross-references, figure numbering)

- SPIFFE ID path follows the book's convention (`spiffe://prod.enterprise-one.example/ns/<namespace>/sa/<service-account>`, as used for `ledger`). EKS Pod Identity exchanging the service-account identity for IAM role credentials matches AF-10 and Chapter 33.
- INV-01 and INV-02 messages quoted from `code/python/e1_identity_inventory/inventory.py` verbatim ('owner has left; reassign ownership or retire the identity'); NHI1:2025 label as used by the checker.
- Ownership-review claim reworded during the check to what 3.5.1 already states (owner's leaver event triggers review) instead of an invented IGA routing rule.
- No new external facts.

**Status: COMPLETE (v0.4.0)**
