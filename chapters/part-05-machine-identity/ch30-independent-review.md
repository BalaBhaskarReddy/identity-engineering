# Chapter 30 — Independent technical review

**Chapter reviewed:** `ch30-service-to-service-authentication-and-authorization.md` v0.1.0 · **Review date:** 2026-11-23 · **Reviewer:** independent (did not draft the chapter)
**Scope:** full chapter; Mermaid Figure 30.1; Interactive Figure 30.2 (`ch30-call-chain`) and static table; Listing 30.1 and Lab 23 (11 tests); ◐ items (BeyondProd year, RFC 9421 date); register C30-01, C30-02, C29-07, C29-08; Gate 11.

## 1. Verdict

**APPROVE WITH MINOR REVISIONS.** The two-questions model (peer workload vs transaction), the refusal to forward user tokens beyond the first resource server, and the Txn-Token description (required claims, `typ` `txntoken+jwt`, `Txn-Token` header, request parameters, non-expansion and immutable `txn`/`sub`/`aud` in replacements) match draft-ietf-oauth-transaction-tokens-11, which remains the current revision (WG consensus, waiting for write-up; IESG submission targeted December 2026). X.509-SVID and JWT-SVID rules and the Workload API's attestation model are correct. The Storm-0558 investigation matches the CSRB report. Both ◐ items are confirmed. Listing 30.1 is verbatim; Lab 23 passes 11/11; Mermaid 1/1. Counts: **Critical 0 · Major 0 · Minor 3 · Nit 1**.

## 2. Findings

| ID | Sev. | Location | Finding | Required fix |
|---|---|---|---|---|
| R30-01 | Minor | §30.1.1 | "SPIFFE (2017 onwards …)" is unsourced and disagrees with Chapter 32 ("2016–2017"); no primary source for the start year was found. | Replace with the verifiable milestones: CNCF sandbox March 2018, graduation September 2022 (C29-04). |
| R30-02 | Minor | §30.5.2, Figure 30.2 caption | Text and caption say "three attacks"; the static table and the interactive figure show four (unauthorized peer, forwarded token, tampered `tctx`, authentic over-limit amount). | Say four and name the fourth. |
| R30-03 | Minor | Front matter | `enterprise_one_elements` omits C-03, C-18, C-20, C-25, C-26, C-29, C-38, AF-09, AZ-01, AZ-02, LF-06, TB-9, all depicted or named. | Extend. |
| R30-04 | Nit | §30.1.1, Further reading | BeyondProd confirmed as December 2019; RFC 9421 confirmed February 2024. | Mark ✔; add the month. |

Probe points: Table 30.2 correctly labels the WIMSE profiles as drafts and RFC 9421 as a standard; §30.4.3 states that the Workload API does not authenticate callers directly (per the Workload Endpoint specification, C29-08); §30.6.2's JWT-SVID audience advice matches the JWT-SVID specification; the 60-second Txn-Token lifetime is labelled an Enterprise One choice within the draft's "minutes or less". Lab 23's recorded deviations (teaching-model SVIDs, JSON lines, requester-by-argument TTS) are stated in §30.10.1. Tables 30.1–30.7 in order.

## 3. Claims verified

| Claim | Outcome | Source |
|---|---|---|
| Transaction Tokens draft -11 (30 Jul 2026), WG consensus, current revision | ✔ re-checked 2026-11-23 | datatracker.ietf.org/doc/draft-ietf-oauth-transaction-tokens/ |
| Txn-Token claims and request parameters | ✔ (C30-01) | draft-ietf-oauth-transaction-tokens-11 |
| BeyondProd published December 2019 | ✔ verified 2026-11-23 | cloud.google.com blog "BeyondProd: How Google moved from perimeter-based to cloud-native security"; TechCrunch 17 Dec 2019 |
| RFC 9421, HTTP Message Signatures, February 2024 | ✔ verified 2026-11-23 | rfc-editor.org/info/rfc9421 |
| SPIFFE accepted to CNCF sandbox (29 Mar 2018) | ✔ verified 2026-11-23 | cncf.io/blog/2018/03/29/cncf-to-host-the-spiffe-project |
| Storm-0558 CSRB findings | ✔ (C30-02) | CSRB report (cisa.gov) |

## 4. Claims not verifiable

- SPIFFE project start year (2016 or 2017): no primary source found; removed from Chapter 30 (see R30-01; Chapter 32 handled in its own review).
