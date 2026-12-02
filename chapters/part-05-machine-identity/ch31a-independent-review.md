# Chapter 31A — Independent technical review

**Chapter reviewed:** `ch31a-device-identity-attestation-and-network-access.md` v0.1.0 · **Review date:** 2026-11-23 · **Reviewer:** independent (did not draft the chapter)
**Scope:** full chapter; Mermaid Figure 31A.1; Interactive Figure 31A.2 (`ch31a-enrollment`) and static table; Listing 31A.1; Lab 36 (12 tests, run with real swtpm 0.7.3, tpm2-tools 5.6, tpm2-openssl 1.2.0, FreeRADIUS 3.2.5 and `eapol_test`); ◐ items (EAT claim names, RFC 5758 §3.2, 802.1X first edition, SCEP history, fast roaming); register C31A-01…04; Gate 11.

## 1. Verdict

**APPROVE WITH MINOR REVISIONS.** TPM key roles (EK decrypt-only, restricted AK, non-exportable device key), credential activation, TPM2_Certify by name and quotes over a nonce are correctly described and correctly implemented in Lab 36's appraisal. RATS roles and the passport/background-check models match RFC 9334; EST endpoints and encodings match RFC 7030; the EAP-TLS description (server validation by the supplicant, chain to the device CA only, `check_cert_cn`, `check_crl`, TLS 1.3 per RFC 9190) is accurate. All five ◐ items were checked against primary sources; one was imprecise (SCEP's "two decades"). Listing 31A.1 verbatim; Lab 36 passes 12/12; Mermaid 1/1. Counts: **Critical 0 · Major 0 · Minor 3 · Nit 2**.

## 2. Findings

| ID | Sev. | Location | Finding | Required fix |
|---|---|---|---|---|
| R31A-01 | Minor | §31A.1.1 (◐) | "published as Informational RFC 8894 in 2020 after two decades of use" — RFC 8894 describes SCEP as the evolution of the enrolment protocol sponsored by Cisco Systems with wide support, but gives no duration; the "two decades" is unsourced. | Reword to the sourced facts; give the month (September 2020). |
| R31A-02 | Minor | §31A.4.1 | "the TPM's EK certificate plays the IDevID role" overstates the analogy: the EK certificate identifies the TPM, not the platform's model and serial, and the TCG defines separate TPM-resident IDevIDs. | Add the nuance and why Enterprise One registers EKs against serials. |
| R31A-03 | Minor | Front matter | `enterprise_one_elements` omits C-01, C-19, C-30, TB-8, AF-07, AZ-12, which the chapter names as consumers of device identity. | Extend. |
| R31A-04 | Nit | §31A.4.3, §31A.6.2 (◐ C31A-01, C31A-03) | EAT claim names and RFC 5758 §3.2 wording unverified. | Verified: `eat_nonce` (JWT `nonce` must not be used), `ueid`, `swname`, `oemboot`, `dbgstat`; RFC 5758 §3.2 "the encoding MUST omit the parameters field". Mark ✔ and quote. |
| R31A-05 | Nit | §31A.1.1, §31A.8.2 (◐) | 802.1X first edition and the fast-roaming note unverified. | Verified: 802.1X-2001 (IEEE, superseded); PMK caching and IEEE 802.11r-2008 fast BSS transition; name them. |

Probe points: Lab 36's recorded deviations (EK chain not validated; teaching attestation endpoint outside RFC 7030; software key for the EAP-TLS supplicant) are stated in §31A.10.1 and the README; the TLS 1.2 default in the lab is disclosed; TPM-Fail facts match C31A-04. Tables 31A.1–31A.5 in order.

## 3. Claims verified

| Claim | Outcome | Source |
|---|---|---|
| EAT claim names (`eat_nonce`, `ueid`, `swname`, `oemboot`, `dbgstat`) | ✔ verified 2026-11-23 | rfc-editor.org/rfc/rfc9711 §4 |
| RFC 5758 §3.2: parameters omitted for ecdsa-with-SHA* | ✔ verified 2026-11-23 | rfc-editor.org/rfc/rfc5758 |
| IEEE 802.1X first published 2001 | ✔ verified 2026-11-23 | standards.ieee.org 802.1X-2001 (superseded standard) |
| SCEP: Cisco-sponsored, RFC 8894 Informational, September 2020; challengePassword a shared secret that should be high-entropy | ✔ verified 2026-11-23 (duration claim removed) | rfc-editor.org/rfc/rfc8894 |
| Fast roaming without full EAP: PMK caching, 802.11r-2008 FT | ✔ verified 2026-11-23 | IEEE 802.11r-2008; Cisco blog "What is 802.11r" |
| RFC 9711 April 2025; RFC 9190 Feb 2022; TPM-Fail CVEs | ✔ (C31A-01, C31A-02, C31A-04) | rfc-editor.org; USENIX Security 2020; NVD |

## 4. Claims not verifiable

None outstanding.
