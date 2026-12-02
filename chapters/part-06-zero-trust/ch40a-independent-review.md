# Chapter 40A — Independent technical review

**Chapter reviewed:** `ch40a-shared-signals-ssf-caep-and-risc.md` v0.1.0 · **Review date:** 2026-11-23 · **Reviewer:** independent (did not draft the chapter)
**Scope:** full chapter; Figure 40A.0 (`ch40a-where`, CD-2), Mermaid Figure 40A.1, interactive Figure 40A.2 (`ch40a-ssf-delivery`) and static table; Listing 40A.1; Lab 39 (13 tests, real TLS 1.3, ES256); register C40A-01…C40A-07; RISC records in BIBLIOGRAPHY and ACRONYMS (◐); FS-08 extension; Gate 11.

## 1. Verdict

**APPROVE WITH MINOR REVISIONS.** SET claim rules (RFC 8417 and SSF's tightening — `typ` `secevent+jwt`, `sub_id`, `sub` and `exp` MUST NOT appear; re-checked in SSF 1.0 §4.1.2, §4.1.3, §4.1.7), RFC 9493 formats, SSF metadata location and fields, stream management status codes and field ownership, verification (204, 429 above `min_verification_interval`), stream-updated, RFC 8935 push (202; 400 with registered error codes) and RFC 8936 poll (`maxEvents`, `returnImmediately`, `ack`, `setErrs`, `moreAvailable`) match their sources, as do the RISC event list and the CircleCI investigation. RFC 8935/8936 error handling — validate and persist before 202, de-duplicate by `jti`, `setErrs` in poll — is correctly described and implemented in Lab 39. Counts: **Critical 0 · Major 0 · Minor 3 · Nit 1**.

## 2. Findings

| ID | Sev. | Location | Finding | Fix |
|---|---|---|---|---|
| R40A-01 | Minor | BIBLIOGRAPHY [OIDF-RISC] (◐ C40A-05) | Record titled "OpenID Risk Information Sharing and Coordination Profile 1.0". The specification's title is "OpenID RISC Profile Specification 1.0" and it expands RISC as "Risk Incident Sharing and Coordination" — as ACRONYMS.md and the chapter already say. | Bibliography record corrected (title, expansion, URL, chapters 10, 40, 40A); ◐ → ✔. |
| R40A-02 | Minor | §40A.4.10 | "every OIDC relying party implements [back-channel logout]" — Back-Channel Logout is optional and far from universal. | "widely supported … though optional, so not universal". |
| R40A-03 | Minor | §40A.5.3 step 4 | The hub's re-signing is Enterprise One's design, not SSF's (SSF defines only transmitter–receiver pairs); the text did not say so, nor what it implies for trust. | Sentence added: C-30 is a receiver of each source and a transmitter in its own name; receivers trust C-30's issuer and keys; the hub key's sensitivity. |
| R40A-04 | Nit | §40A.1.1 | "approved as OpenID Final Specifications on 29 August 2025": the documents carry Published 29 August 2025; the Foundation announced approval on 2 September 2025. | Reworded to "published … on 29 August 2025, approval announced 2 September 2025". |

Probe points: SSF's PUT replace (200) is from the SSF text and Lab 39 records that it does not implement PUT; the leaver timings match FS-08 (Section 19.5.4) and Section 10.8.1's one-minute objective; the static table of Figure 40A.2 matches the interactive figure; Listing 40A.1 verbatim (listing.py). Tables 40A.1–40A.5 in reading order.

## 3. Claims verified

| Claim | Outcome | Source |
|---|---|---|
| SSF 1.0 published 29 August 2025; verification 204/429; `sub` and `exp` MUST NOT | ✔ re-verified 2026-11-23 | openid.net/specs/openid-sharedsignals-framework-1_0-final.html |
| Final approval announced 2 September 2025 | ✔ verified 2026-11-23 | sgnl.ai post of 2 Sep 2025 quoting the OIDF announcement |
| RISC title "OpenID RISC Profile Specification 1.0"; expansion "Risk Incident Sharing and Coordination"; August 2025 | ✔ verified 2026-11-23 | openid.net/specs/openid-risc-1_0-final.html |
| RFC 8417, 8935, 8936, 9493 details | ✔ (C40A-02/03/04/07) | rfc-editor.org |
| CircleCI incident (16, 19, 22, 29 Dec 2022; 4 Jan 2023) | ✔ (C40A-06) | circleci.com incident report |

## 4. Claims not verifiable

None outstanding.
