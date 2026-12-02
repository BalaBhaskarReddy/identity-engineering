# Chapter 60A — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-24 · **Status after review:** TECHNICAL REVIEW (self-review); COMPLETE after the independent review below

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | TOC topics: HNDL vs forge-later 60A.1.1/60A.3.1; NIST PQC (FIPS 203–206) 60A.4.1; hybrid TLS (RFC 10024) 60A.4.2; PQC in X.509 60A.4.3; JOSE/COSE 60A.4.4; sizes Table 60A.3; inventory 60A.4.8; sequencing 60A.4.9; HSM/KMS readiness 60A.4.6; interoperability and fallback 60A.4.10; roadmap 60A.4.12; plus SAML 60A.4.5, FIDO 60A.4.7, CNSA 2.0 60A.4.11. |
| 2 Technical accuracy | Pass (self) | C60A-01…C60A-12; ◐: FIPS 206 absence of draft, XML Signature ML-DSA identifiers, ML-DSA authenticator availability, RFC 6265 cookie minimum (prior knowledge), COSE KEM successor revision. |
| 3 Standards | Pass | Every item in Table 60A.2 with status label and date; drafts as work in progress. |
| 4 Diagrams | Pass | Figure 60A.0 (ch60a-where, CD-8); interactive 60A.1 (ch60a-hybrid stepper), 60A.2 (ch60a-waves cards). |
| 5 Implementation | Pass | Lab 41 (12 tests, real ML-KEM/ML-DSA); Listing 60A.1 verbatim. |
| 6 Security | Pass | Table 60A.8 threat model. |
| 7 Operations | Pass | Table 60A.6; 60A.8. |
| 8 Cross-references | Pass | Ch 4, 8, 13–17, 19, 25–27, 29–36, 41–46, 52A, 53–56, 58–60A. |
| 9 Editorial | Pass | Tables 60A.1–60A.8. |
| 10 Independent review | **Not yet run** | — |

**Gate 11 self-check (editorial rules 2026-11-23)**

| Item | Result |
|---|---|
| Rule 1 — why, problem, predecessors | 60A.1.2 deprecation-deadline migrations → agility as slogan → waiting, with limits. |
| Rule 1 — use / not | Table 60A.7; 60A.7.3 When not to use it (five cases). |
| Rule 2 — Where this sits | 60A.2.1 Figure 60A.0 (CD-8) + paragraph: C-18, C-19, C-21, C-26, C-25, C-28, C-22, C-01, C-03, C-06, C-07, C-08, C-10; TB-0/4/7/9; what crosses. |
| Rule 2 — E1 flow before isolation; neighbours say what crosses | 60A.5.3 walkthrough: inventory, C-18 canary, AF-04 app, C-21, AF-13 partners, test PKI, token rehearsal. |
| Rule 3 — canonical diagrams | CD-8 highlight; others are stepper and cards. |
| Rule 4 — complete walkthrough + failure branch | 60A.5.3 nine steps; failure branches (middlebox; premature token migration). |
| Rule 4 — flagship | Applies FS-04 (owner Ch 14) at the transport layer. |
| Rule 5 — When not to use it; conditional claims | 60A.7.3. |
| Rule 5 — belief corrections | JWT-vs-opaque consistent (size argument strengthens opaque for some classes). |

**Open ◐ items:** C60A-06, C60A-10, C60A-11 (absence findings), C60A-12, C60A-05 successor.

**Self-review notes:** ADR-020 accepted; investigation is a reader-captured trace (Section 60A.10.3).

## Independent review (2026-11-24)

**Reviewer:** independent single agent (did not draft the chapter). **Verdict:** APPROVE WITH MINOR REVISIONS — Critical 0, Major 0; all findings dispositioned below. Pre-review copy: `archive/ch60a-v0.1.0-prereview/`. **Status after review: COMPLETE (v1.0.0).**

Gates 1–11 re-run: all pass after the fixes below. Gate 11: Rule 1 (60A.1 two clocks; deadline-driven migrations, agility as slogan, waiting for certainty; Table 60A.7; 60A.7.3); Rule 2 (NN.2.1 Where this sits with Figure 60A.0 built by `where()` on CD-8; neighbours named by C-/TB-/AF-/AZ- IDs, all verified against ENTERPRISE_ONE; AP-xx used only as principles; metadata matches the text); Rule 3 (only the canonical highlight depicts architecture; other figures are sequences, timelines or comparisons); Rule 4 (60A.5.3 Wave 1 at the edge and a first ML-DSA chain in nine steps; failure branches (middlebox; premature token migration)); Rule 5 (When not to use it, at least three cases with alternatives; claims conditional). Ten-part structure present (NN.1–NN.10, five mental models each ending in a rule). Illustrative values labelled; no realistic-looking credentials; code and Terraform/YAML labelled teaching or illustrative, not production-ready.

| # | Finding | Disposition |
|---|---|---|
| 1 | Minor — C60A-11: "no ML-DSA identifiers for XML Signature" is no longer complete: individual Internet-Draft draft-eastlake-rfc9231bis-xmlsec-uris-11 (19 Nov 2026) proposes `…/2026/08/xmldsig-more#ml-dsa-44/65/87`. **Fixed**: 60A.4.5 says that, as of 24 November 2026, no OASIS/W3C specification or RFC exists, and names the individual draft and its lack of standing. | fixed |
| 2 | Minor — NIST IR 8547 is final (October 2026) and notes earlier federal deadlines (EO 14412 / OMB M-26-15: PQC key establishment by 31 Dec 2030, signatures by 31 Dec 2031). **Fixed** in Table 60A.2 and 60A.4.11; reference added. | fixed |
| 3 | C60A-05 ◐ → ✔: draft-ietf-cose-pqc-kem-01 (23 Nov 2026), COSE WG, COSE only, replaces draft-ietf-jose-pqc-kem. **Fixed** in Table 60A.2. | fixed |
| 4 | C60A-06 and C60A-10 absence claims reworded with a date ("as of 24 November 2026, no … was found"); C60A-10 also notes a vendor public beta of ML-DSA passkeys opened 3 Nov 2026, not for production. C60A-12 ✔ (RFC 6265 §6.1 quoted); "must support" softened to "asks browsers to support". HSM and SPIRE/Keycloak readiness rows reworded as Enterprise One's open items rather than ◐ facts. **Fixed**. | fixed |
| 5 | Investigation 60A.10.3 is a reader-captured trace, now labelled explicitly as "a trace you capture yourself, not a reported incident"; note added that `-trace` needs an OpenSSL build with SSL tracing (else `-msg` or Wireshark). **Fixed**. | fixed |
| 6 | Spot-checks ✔: RFC 10024 (Aug 2026; 4588/0x11EC; 1,216/1,120 bytes; order note), RFC 10073 (Nov 2026), RFC 9964 (May 2026; -48/-49/-50; AKP 7; `alg` REQUIRED; 32-byte seed), RFC 9935 (Mar 2026); FIPS 203–205, SP 800-227, CNSA 2.0 FAQ dates. Lab 41 uses ML-KEM-768 and ML-DSA from pyca/cryptography 50.0.1 (bundled OpenSSL 4.0.2), confirmed by import and runtime version. | accepted with note |

Checks after the fixes: `python3 publication/html/build.py` OK; runpage 0 errors on ch53–ch60a and canonical.html; balanced `<div>` on all 68 site pages; canonical.py and mmdfigs.py `--check` clean; tools/listing.py OK (Python listings); YAML/HCL listings 58.1, 59.1 and 59.2 diffed by hand against their lab files (verbatim); Mermaid check OK (Chapters 55, 59); headless-Chrome screenshots of ch54, ch55, ch58, ch60 and canonical.html (CD-6) inspected. Labs re-run: 35 (11), 43 (15), 44 (12), 45 (19), 41 (12), 42 (13, 1 skipped) — all pass; fixtures synthetic (3,332 records, all `_synthetic`); no private keys in the tree outside `.generated/`. Deferred to pending items: CROSS_REFERENCES §3 entries (book-wide Phase 6 item).

## Local validation (2026-11-24)

LV-09 (2026-11-24): a real TLS 1.3 handshake with X25519MLKEM768 completed between OpenSSL 3.5.9 `s_server` and `s_client` (author's machine, `make tls-hybrid`); a classical-only client was refused by the hybrid-only server; an unconfigured OpenSSL 3.5.9 client negotiated X25519MLKEM768. Consistent with §60A.4 and the Lab 41 model; no chapter change (the chapter makes no claim about OpenSSL's default group list).
