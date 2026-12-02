# Chapter 5 — Independent technical review

**Chapter reviewed:** `ch05-authentication-fundamentals.md` v0.2.0 · **Review date:** 2026-11-21 · **Reviewer:** independent (did not draft the chapter)
**Scope:** full chapter; Interactive Figure 5.1 and its generator `figures/src/ch05_data.py`; ◐ items in `ch05-review.md` and register C5-01; ten-part compliance; Enterprise One consistency.
**Perspectives:** identity/standards, security, cryptography, software, operations, copy-edit.

## 1. Verdict

**APPROVE WITH MINOR REVISIONS.** The chapter is accurate against the primary text of SP 800-63B-4: every AAL rule, reauthentication limit and password rule in §5.4.2 and Figure 5.1 checks out, including SHALL/SHOULD strength. The three points the author asked the reviewer to probe are sound (see §3). Remaining problems are a stale cross-reference left by the restructure and a missing back-matter section.

Counts: **Critical 0 · Major 0 · Minor 2 · Nit 3**.

## 2. Findings

| ID | Sev. | Location | Finding | Required fix |
|---|---|---|---|---|
| R5-01 | Minor | Table 5.2, "Chapter" column, last two rows | "5.6.6" — the pre-restructure number of *Errors and failure handling*, now 5.6.1. The restructure rewrote "Section N.N" references but not bare numbers in table cells (a repository-wide check found no other case). | 5.6.1. |
| R5-02 | Minor | Back matter | No *Further reading* section (EDITORIAL_GUIDELINES §3 and §7). | Add a short annotated list. |
| R5-03 | Nit | §5.4.2, §5.6.2, §5.7.1, §5.8.1 | Tables without number or caption (Gate 9). | Phase 6 renumbering (as D3-06). |
| R5-04 | Nit | §5.9 | Threats are a STRIDE/control table rather than the full eight-row threat-model table of EDITORIAL_GUIDELINES §9. Acceptable at Focused depth for a fundamentals chapter whose technologies are owned by Chapters 6–11. | None required. |
| R5-05 | Nit | `ch05_data.py` docstring | "Section 5.6" (pre-restructure). | Section 5.4 (comment only; figure output unchanged). |

## 3. Probe points from the self-review

1. **§5.4.2 values against the primary text** — all confirmed (table below).
2. **Device-bound platform passkey at AAL3** — the row already says "Reaches AAL3 when the hardware and verifier meet the AAL3 requirements"; that is the right condition (non-exportable key, phishing resistance, and NIST's other AAL3 verifier and authenticator requirements). No change.
3. **Push with number matching** — correctly an out-of-band authenticator, not phishing-resistant: number matching defeats blind approval but a real-time relay passes the number. Correct.

Also checked: biometrics only as part of MFA with a physical authenticator; PSTN as NIST's one *restricted* authenticator (the "weaker out-of-band channel" wording in Figure 5.1 is consistent); 100-attempt upper bound behind "NIST requires limits on failed attempts"; RFC 4226 (Dec 2005), RFC 6238 (May 2011), RFC 9470 (Sep 2023); Bonneau et al. 2012 (35 proposals); WebAuthn Level 1 (2019); SP 800-63-3 (2017) dropping composition rules and periodic changes. Enterprise One rows match ENTERPRISE_ONE.md §5 (workforce AAL2 baseline, AAL3 privileged; customers synced passkeys preferred, AAL2 for payments; partners federated). All mental models end with a rule; the decision table is present. Figure 5.1's static rows match the generator output.

## 4. Claims verified

| Claim | Outcome | Source |
|---|---|---|
| AAL1 overall reauthentication SHOULD ≤ 30 days; inactivity timeout not required | ✔ | pages.nist.gov/800-63-4/sp800-63b/aal/ |
| AAL2 overall SHOULD ≤ 24 h, inactivity SHOULD ≤ 1 h; SHALL offer a phishing-resistant option | ✔ | same |
| AAL3 overall SHALL ≤ 12 h, inactivity SHOULD ≤ 15 min; non-exportable key and phishing resistance SHALL; syncable SHALL NOT | ✔ | same |
| Single-factor crypto + password at AAL3 (Figure 5.1 row "password + security key without PIN") | ✔ | same |
| 15-character minimum for single-factor passwords; 8 when used only in MFA; no composition rules | ✔ | pages.nist.gov/800-63-4/sp800-63b/authenticators/ |
| Recovery methods: saved and issued recovery codes, recovery contacts, repeated identity proofing | ✔ | pages.nist.gov/800-63-4/sp800-63b/events |

## 5. Claims not verifiable

None outstanding.
