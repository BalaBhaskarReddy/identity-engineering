# Chapter 31 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-23 · **Status after review:** TECHNICAL REVIEW (independent review not yet run)

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | All 16 spec topics: PKI, CAs, root and intermediate CAs, X.509, chains, CSRs, validation, revocation, CRL, OCSP, TLS handshake, mTLS, client certificate authentication, certificate-bound tokens, lifecycle, automated renewal. |
| 2 Technical accuracy | Pass (self), ◐ | SC-063 ✔ (C31-01); Let's Encrypt OCSP end ✔ (C31-02) and short-lived GA ✔ (C31-03); ARI RFC 9773 ✔ (C31-04); DigiNotar ✔ (C31-05; bankruptcy month ◐); SC-081v3 and RFC 9846 ✔ (register #26, #15). ◐: browser revocation sets (CRLSets, CRLite) named without detail; RFC 7250 and RFC 9525 dates from the catalogue; X.509 first edition 1988 from prior knowledge. |
| 3 Security | Pass (self) | Threat-model Table 31.6; attack points in 31.3, 31.4.5 and Figure 31.2. |
| 4 Diagrams | Pass | Mermaid 31.1 (hierarchy) and 31.3 (TLS 1.3 mTLS sequence) parse; interactive 31.2 (validation steps × Lab 20 certificates, cards) with static table. |
| 5 Implementation | Pass | Lab 20: 11 tests (cryptography 50.0.1; cross-checked with `openssl verify`/`openssl ocsp`); Lab 19: 10 tests (real TLS 1.3). Listing 31.1 verbatim (listing.py OK). Deviation: step-ca not obtainable; Python CA with OpenSSL cross-checks. |
| 10 Independent review | **Not yet run** | — |

Probe points: lifetimes per class (30-day services, one-year devices) are Enterprise One policy; "Enterprise One publishes CRLs within minutes" is a stated design target.

## Independent review — disposition (v0.2.0, 2026-11-23)

Review: `ch31-independent-review.md` (APPROVE WITH MINOR REVISIONS after fix verification; Critical 0, Major 1, Minor 4, Nit 1). Pre-review copy: `archive/ch31-v0.1.0-prereview/`.

| Finding | Disposition |
|---|---|
| R31-01 (Major) | Fixed and verified: Figure 31.1 (Mermaid) and §31.4.1 — services CA `pathLenConstraint` 2 for the SPIRE CAs; root path length removed; HTML figure regenerated. |
| R31-02 | Fixed: §31.4.1 explains that a shared root admits every issuing CA and how populations are separated; §31.5.3 failure branch demonstrates it. |
| R31-03 | Fixed: EKU-in-CA caveat in §31.3.2. |
| R31-04 | Fixed: Table 31.3 revocation-set row with verified facts (◐ removed). |
| R31-05 | Fixed: metadata extended. |
| R31-06 | Fixed: ✔ X.509 (11/1988) and DigiNotar bankruptcy (20 September 2011). Register C31-05 updated. |

Labs 20 (11) and 19 (10) pass, no code change. Listing 31.1 verbatim. Mermaid 2/2. No ◐ remains.

## Rules retrofit (2026-11-23)

**Added or changed**

- Section 31.2.1 Where this sits: Figure 31.0, CD-6 highlight (`ch31-where`; C-26, C-25, C-22, C-28, C-31, C-24, ONPREM, WLA, WLB) and a paragraph naming each issuing CA's consumer (SPIRE, cert-manager, device management, Roles Anywhere) with the credential that crosses, plus TB-0 and RFC 8705 neighbours. Former 31.2.1–31.2.2 renumbered (no references elsewhere).
- Section 31.5.3 (new): eight numbered steps from the root ceremony through SPIRE's upstream intermediate, SVID issuance, the TLS 1.3 handshake, path validation with the corrected path length, SPIFFE checks and authorization, records and renewal; failure branch: a genuine device certificate presented to `ledger` (valid path, refused at SPIFFE validation) and the operational twin (pathLen 0). N.5 prose 218 → 909 words.
- Section 31.7.3 When not to use it: mTLS as authorization (owned correction); client certificates for people; a private PKI for a handful of endpoints; revocation as primary control; public Web PKI for internal client auth; certificates where raw keys or platform tokens suffice.
- Metadata: version 0.2.0, status, `editorial_rules: 2026-11-23`, revision note.

**Gate 11 self-check**

| Item | Result |
|---|---|
| Rule 1 — why, problem, predecessors and their limits | 31.1.1 (X.500/X.509, Web PKI failures, revocation's failure, shorter lifetimes), 31.1.2 |
| Rule 1 — where to use / not use | 31.7.1 (Table 31.5); 31.7.3 |
| Rule 2 — N.2.1 Where this sits | 31.2.1, Figure 31.0 (CD-6) |
| Rule 2 — shown in an Enterprise One flow | 31.5.3 (beneath FS-05's hop; AF-09, AF-12, AZ-06) |
| Rule 3 — canonical diagrams only for architecture | Figure 31.0; 31.1 is a CA hierarchy (data structure of the PKI), 31.3 a sequence, 31.2 a validation stepper |
| Rule 4 — complete numbered walkthrough + failure branch | 31.5.3 |
| Rule 4 — flagship scenario | None owned; extends FS-05 (Section 30.5.3) below the transport |
| Rule 5 — When not to use it | 31.7.3 (six) |
| Rule 5 — belief corrections | Owner of "mTLS does not solve authorization": 31.3.4, 31.5.3 failure branch, 31.7.3 |

**Independent-style check of the new text only**

- SVID profile restates C29-07; SPIRE CA TTL C32-01; nested servers and `k8s_psat` per ADR-003; TLS 1.3 message order per Figure 31.3. URI name-constraint matching (host part) per RFC 5280 §4.2.1.10.
- Identifiers: C-22, C-24, C-25, C-26, C-28, C-29, C-31, C-38, AF-08, AF-09, AF-11, AF-12, AZ-06, TB-0, TB-4, TB-6, TB-9.

**Status: COMPLETE (v0.2.0)**
