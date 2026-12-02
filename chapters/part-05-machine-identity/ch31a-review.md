# Chapter 31A — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-23 · **Status after review:** TECHNICAL REVIEW (independent review not yet run)

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | BOOK_PLAN scope: device certificates, TPM-based attestation, RATS (RFC 9334), EAT, MDM/UEM-issued identities, EST/SCEP, IEEE 802.1X/EAP-TLS, IEEE 802.1AR, device posture for Zero Trust. |
| 2 Technical accuracy | Pass (self), ◐ | RFC 9711 ✔ (C31A-01); RFC 9190 ✔ (C31A-02); TPM-Fail ✔ (C31A-04); TPM 2.0 Library 185 ✔ (C9-05). ◐: EAT claim names `eat_nonce`/`ueid`; RFC 5758 §3.2 wording (C31A-03); 802.1X first edition 2001; SCEP history; fast-roaming note. |
| 3 Security | Pass (self) | Threat-model Table 31A.5; attack points in 31A.4.2, Figure 31A.1 error path and Figure 31A.2 forgeries mode. |
| 4 Diagrams | Pass | Mermaid 31A.1 (enrollment + EAP-TLS sequence) parses; interactive 31A.2 (enrollment stepper, normal and forgeries) with static table. |
| 5 Implementation | Pass | Lab 36: 12 tests with real swtpm 0.7.3, tpm2-tools 5.6, tpm2-openssl 1.2.0, FreeRADIUS 3.2.5 and eapol_test 2.10. Listing 31A.1 verbatim (listing.py OK). Deviations: EK pre-registered (no EK certificate chain); attestation endpoint outside RFC 7030 (labelled); EAP-TLS supplicant uses a software key (wpa_supplicant TPM engine path failed — "bad signature"). |
| 10 Independent review | **Not yet run** | — |

Probe points: the golden PCR 7 value is computed from an illustrative event; one-year device certificate lifetime and 15-minute CRL refresh are Enterprise One policy.

## Independent review — disposition (v0.2.0, 2026-11-23)

Review: `ch31a-independent-review.md` (APPROVE WITH MINOR REVISIONS; Critical 0, Major 0, Minor 3, Nit 2). Pre-review copy: `archive/ch31a-v0.1.0-prereview/`.

| Finding | Disposition |
|---|---|
| R31A-01 | Fixed: SCEP sentence reworded to RFC 8894's own description; September 2020. |
| R31A-02 | Fixed: EK versus IDevID nuance in §31A.4.1. |
| R31A-03 | Fixed: metadata extended. |
| R31A-04 | Fixed: EAT claim names and RFC 5758 §3.2 quoted and ✔; register C31A-01 and C31A-03 updated. |
| R31A-05 | Fixed: 802.1X-2001 and fast roaming (PMK caching, 802.11r-2008) ✔. |

Lab 36: 12 tests pass with the real tools (no code change). Listing 31A.1 verbatim. Mermaid 1/1. No ◐ remains.

## Rules retrofit (2026-11-23)

**Added or changed**

- Section 31A.2.1 Where this sits: Figure 31A.0, CD-6 highlight (`ch31a-where`; P-DEV, C-31, C-32, C-25, C-26) and a paragraph naming the off-diagram consumers (C-01, C-19, C-30, TB-8) and what crosses (EK registration, evidence, certificate, EAP-TLS, compliance, CAEP events). Former 31A.2.1–31A.2.2 renumbered (no references elsewhere).
- Section 31A.5.3 (new): ten numbered steps from procurement registration through key creation, challenge, evidence, appraisal, EST issuance, EAP-TLS admission, use beyond the network, renewal and retirement; failure branch: stolen laptop (no key copy; revocation is the control), cloned software key refused at appraisal/EST, and the TPM-flaw case. N.5 prose 134 → 884 words.
- Section 31A.7.3 When not to use it: 802.1X as authorization; EAP-TLS for BYOD/guests; fleet-wide boot-state attestation; TPM identity for constrained IoT; SCEP with a static challenge; device certificate as user authentication.
- Metadata: version 0.2.0, status, `editorial_rules: 2026-11-23`, revision note.

**Gate 11 self-check**

| Item | Result |
|---|---|
| Rule 1 — why, problem, predecessors and their limits | 31A.1.1 (physical ports, 802.1X with software keys, per-user certificates, PSKs), 31A.1.2, 31A.7.2 |
| Rule 1 — where to use / not use | 31A.7.1 (Table 31A.4); 31A.7.3 |
| Rule 2 — N.2.1 Where this sits | 31A.2.1, Figure 31A.0 (CD-6) |
| Rule 2 — shown in an Enterprise One flow | 31A.5.3 (LF-11, AF-08) |
| Rule 3 — canonical diagrams only for architecture | Figure 31A.0; 31A.1 sequence, 31A.2 stepper |
| Rule 4 — complete numbered walkthrough + failure branch | 31A.5.3 |
| Rule 4 — flagship scenario | None owned |
| Rule 5 — When not to use it | 31A.7.3 (six) |
| Rule 5 — belief corrections | None owned; Zero-Trust-does-not-eliminate-perimeter (Ch 37) not contradicted |

**Independent-style check of the new text only**

- Steps 3–7 restate Lab 36's `enroll.py`/`tpm_device.py` behaviour and the static table of Figure 31A.2; step 8 restates §31A.4.5 and §31A.8.1 (15-minute CRL fetch, remediation VLAN); renewal at two-thirds restates Table 31A.3.
- Identifiers: C-01, C-19, C-25, C-26, C-29, C-30, C-31, C-32, C-38, AF-08, LF-11, TB-6, TB-8, TB-9.

**Status: COMPLETE (v0.2.0)**
