# Chapter 16 — Independent technical review

**Chapter reviewed:** `ch16-openid-connect.md` v0.1.0 · **Review date:** 2026-11-21 · **Reviewer:** independent (did not draft the chapter)
**Scope:** full chapter; Interactive Figure 16.1 and static table; Mermaid Figure 16.2; Listing 16.1 and Lab 06 (16 tests); ◐ items (register C16-01..03).

## 1. Verdict

**APPROVE WITH MINOR REVISIONS.** The separation of ID and access tokens, the four questions an ID token answers, (`iss`, `sub`) as account key, the validation order, UserInfo `sub` matching, discovery issuer checks and the logout comparison are correct and security-led. The ◐ pass found the logout-token claim list incomplete (`exp` is required) and two Enterprise One inconsistencies. Lab 06: 16 tests pass; Listing 16.1 verbatim. Counts: **Critical 0 · Major 0 · Minor 4 · Nit 2**.

## 2. Findings

| ID | Sev. | Location | Finding | Required fix |
|---|---|---|---|---|
| R16-01 | Minor | §16.4.7; Lab 06 `backchannel_logout` | **Factual error (◐ item C16-01).** The logout-token claim list omits `exp`, which Back-Channel Logout 1.0 (errata set 1, Final 15 Dec 2023) makes REQUIRED; explicit typing `logout+jwt` is RECOMMENDED, not required. Lab 06 did not check `exp` on logout tokens. | Correct the text; add the `exp` check to the lab (existing tests pass). |
| R16-02 | Minor | §16.8.1 Customer sign-in | "AAL3-class authentication for payment approvals (AZ-13)" — AZ-13 is the workforce approval flow, and Enterprise One customers authenticate at AAL2 for payments (ENTERPRISE_ONE §5); customer payment step-up is AF-05. | AAL2 with AF-05 step-up. |
| R16-03 | Minor | §16.8.1 Logout | "RP sessions limited to 15 minutes idle (Chapter 10)" contradicts Chapter 10, which gives customer AAL2 sessions 1 hour idle and 24 hours absolute (15 minutes is the AAL3/PCI value). | Align with Chapter 10. |
| R16-04 | Minor | Back matter | No *Further reading*. | Add. |
| R16-05 | Nit | §16.1.1, §16.4.3 | ◐ on dates, ISO numbering and §3.1.3.7 wording; verified. The `azp` steps are SHOULD in Core; Lab 06 and Enterprise One treat them as MUST, which is a fine stricter policy but should be said. | Mark ✔; state SHOULD versus local MUST. |
| R16-06 | Nit | §16.1.1 | OIDC4IDA Final month remains ◐ (peripheral); tables uncaptioned (Phase 6). | Keep. |

Probe points: §3.1.3.7 order — matches (decrypt, `iss`, `aud`, `azp`, signature/algorithm, `exp`, `iat`, `nonce`, `acr`, `auth_time`); Back-Channel Logout §2.4/§2.6 — corrected (R16-01); Discovery issuer validation — stated; ISO/IEC 26131:2024 — confirmed as Core with errata set 2.

## 3. Claims verified

| Claim | Outcome | Source |
|---|---|---|
| Back-Channel Logout 1.0 incorporating errata set 1 (Final, Dec 2023): required claims, `nonce` MUST NOT, `typ` RECOMMENDED, signed | ✔ / **corrected** | openid.net/specs/openid-connect-backchannel-1_0.html |
| ISO/IEC 26131:2024 = OIDC Core 1.0 incorporating errata set 2 | ✔ | iso.org/standard/89056 |
| Core Final Feb 2014; errata set 2 Dec 2023; logout specs Final Sep 2022 | ✔ (catalogue, consistent with openid.net) | openid.net |
| nOAuth (June 2023) and Microsoft guidance | ✔ (C16-03) | register |

## 4. Claims not verifiable

OIDC4IDA Final month (peripheral).
