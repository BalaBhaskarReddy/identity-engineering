# Chapter 12 — Independent technical review

**Chapter reviewed:** `ch12-saml-2-0.md` v0.2.0 · **Review date:** 2026-11-21 · **Reviewer:** independent (did not draft the chapter)
**Scope:** full chapter; Interactive Figures 12.1 and 12.2 with static tables; Mermaid Figure 12.3; Listing 12.1 and Lab 07 (15 tests); ◐ items (register C12-02).

## 1. Verdict

**APPROVE WITH MINOR REVISIONS.** Technically strong and security-correct: the "verify, then use only the signed node" rule, exactly-one-assertion, pinned certificate, DTD refusal, replay and audience checks, IdP-initiated risks and SLO limits are all stated correctly, and the vulnerability table is complete for 2026. Lab 07 attacks every check and passes 15 tests; Listing 12.1 is verbatim. The ◐ citations are now verified. Counts: **Critical 0 · Major 0 · Minor 2 · Nit 2**.

## 2. Findings

| ID | Sev. | Location | Finding | Required fix |
|---|---|---|---|---|
| R12-01 | Minor | §12.1.1, §12.4.4 | ◐ citations: the XSW study count and the XML Encryption attack. Verified: 11 of 14 major frameworks (USENIX Security 2012 abstract); Jager and Somorovsky, *How to Break XML Encryption*, ACM CCS 2011. | State and cite; add bibliography entry. |
| R12-02 | Minor | Back matter | No *Further reading*. | Add. |
| R12-03 | Nit | Front matter | `enterprise_one_elements` lists C-07 (M2M AS), which the chapter does not use, and omits AF-02 and AF-06, which §12.8.1 implements. | Update. |
| R12-04 | Nit | Uncaptioned tables | — | Phase 6. |

Probe points: (1) signed Response with unsigned Assertion — SAML Profiles' POST rules allow protection by signing either each Assertion or the Response; the chapter's condition (process the assertion within the verified Response tree) is the correct safe reading; (2) ACS URL — the IdP must confirm that a requested ACS location belongs to the requester; the chapter's metadata rule is consistent; (3) XML Encryption 1.1 includes AES-GCM. Comment-injection example (`<!---->`) and its explanation are correct; PartialLogout is a defined second-level status.

## 3. Claims verified

| Claim | Outcome | Source |
|---|---|---|
| XSW in 11 of 14 SAML frameworks (2012) | ✔ (◐ → ✔) | usenix.org/conference/usenixsecurity12/technical-sessions/presentation/somorovsky |
| XML Encryption CBC attack, Jager and Somorovsky, ACM CCS 2011 | ✔ (◐ → ✔) | nds.rub.de/research/publications/breaking-xml-encryption; w3.org blog, 2011 |
| ruby-saml CVEs and fix versions | ✔ (C12-03, unchanged) | github.blog GHSL |

## 4. Claims not verifiable

None outstanding.
