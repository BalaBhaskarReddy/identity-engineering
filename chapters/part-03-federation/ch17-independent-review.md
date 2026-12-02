# Chapter 17 — Independent technical review

**Chapter reviewed:** `ch17-enterprise-federation-and-single-sign-on.md` v0.1.0 · **Review date:** 2026-11-21 · **Reviewer:** independent (did not draft the chapter)
**Scope:** full chapter; Mermaid Figure 17.1; Interactive Figure 17.2 (generated) and static table; Listing 17.1 and Lab 08 (13 tests); ◐ items (register C17-01, C17-02).

## 1. Verdict

**APPROVE WITH MINOR REVISIONS.** The federation-versus-SSO distinction, authority binding of IdPs to namespaces, (IdP, subject) linking, allowlisted role mapping, assurance caps, brokering as tier-0 and the lifecycle are correct and well defended; Listing 17.1 implements each with a stated attack point. The ◐ FAL summary was imprecise against the final SP 800-63C-4. Lab 08: 13 tests pass; Listing 17.1 verbatim; Figure 17.2 regenerates unchanged. Counts: **Critical 0 · Major 0 · Minor 2 · Nit 2**.

## 2. Findings

| ID | Sev. | Location | Finding | Required fix |
|---|---|---|---|---|
| R17-01 | Minor | §17.4.2 FAL paragraph | ◐ summary of FALs. SP 800-63C-4: FAL1 signed bearer assertion with injection protection only recommended; FAL2 adds strong injection protection (SHALL) **and a trust agreement established before the transaction**; FAL3 requires the RP to verify an authenticator in addition to the assertion — a holder-of-key assertion *or* a bound authenticator. The draft omitted the trust agreement and reduced FAL3 to holder-of-key. | Restate from the primary text. |
| R17-02 | Minor | Back matter | No *Further reading*. | Add. |
| R17-03 | Nit | §17.1.1, §17.4.1, §17.4.3, §17.10.3 | Remaining ◐ on eduGAIN, entity categories, OIDC Core §4 and Storm-0558 details — all consistent with primary sources (edugain.org; Core §4 *Initiating Login from a Third Party*; CSRB findings already verified for Chapter 1). | Mark ✔ or remove markers. |
| R17-04 | Nit | Uncaptioned tables | — | Phase 6. |

Probe points: 63C-4 FAL2 injection protection — SHALL, with RP-started transactions (R17-01); OIDC third-party-initiated login — correctly described (`initiate_login_uri`, solicited request); CSRB key-scope finding — consistent with the text. E1: AF-01, AF-02, AF-06, C-06, C-09, C-30, AP-02, TB-7 used correctly; the broker as the only controlled path across planes matches Chapter 4.

## 3. Claims verified

| Claim | Outcome | Source |
|---|---|---|
| FAL1–FAL3 definitions | **Corrected** | pages.nist.gov/800-63-4/sp800-63c/fal/ |
| eduGAIN interfederation | ✔ | edugain.org, *Description of the eduGAIN Service* |
| Storm-0558 mechanism | ✔ (C17-02; Chapter 1 review) | CSRB report |

## 4. Claims not verifiable

None outstanding.
