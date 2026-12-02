# Chapter 39 — Independent technical review

**Chapter reviewed:** `ch39-zero-trust-networking-and-microsegmentation.md` v0.1.0 · **Review date:** 2026-11-23 · **Reviewer:** independent (did not draft the chapter)
**Scope:** full chapter; Figure 39.0 (`ch39-where`, CD-7), Mermaid Figure 39.1, interactive Figure 39.2 (`ch39-access-models`) and static table; Listings 39.1 and 39.2; Labs 26 (10 tests) and 30 (7 tests); register C39-01 (◐), C39-02; consistency with Chapters 17, 38 and 41; Gate 11.

## 1. Verdict

**APPROVE WITH MINOR REVISIONS.** NetworkPolicy semantics (unselected pods are non-isolated; policies are additive allow-lists; default deny is an empty-rule policy selecting all pods), the identity-aware proxy's three security properties, ZTNA connector architecture, SASE scope, and the Ivanti Connect Secure / CISA ED 24-01 investigation (CVE-2023-46805, CVE-2024-21887, 22 January mitigation, Supplemental V1 disconnect by 2 February 23:59, V2 9 February with CVE-2024-22024) match their sources. The belief correction (perimeter controls remain) is carried in 39.7.3 and the takeaways. The ◐ on single packet authorization is resolved. One walkthrough detail contradicted Chapter 17. Counts: **Critical 0 · Major 0 · Minor 3 · Nit 0**.

## 2. Findings

| ID | Sev. | Location | Finding | Fix |
|---|---|---|---|---|
| R39-01 | Minor | §39.5.3 intro, steps 2, 3, 4, 9 | The contractor is a "guest account in C-01, federated from her employer's IdP". Chapter 17 (§17.7.3) lists guest accounts for partners in the workforce directory as a wrong choice, and AP-02/AF-06 route partner users through the broker C-06; Chapter 41 models contractors as sponsored workforce identities with an end date in C-11. | Contractor identity created by her sponsor through C-11 with a six-week end date (Chapter 41); explicitly workforce, not AF-06; passkey enrolled at onboarding; C-19 receives the ID token as relying party; end of engagement disables the identity and fires leaver signals. Metadata adds C-06, C-11, AF-06. |
| R39-02 | Minor | §39.4.3 (◐ C39-01) | Single packet authorization stated with ◐ as "the specification's mechanism for this first packet". | Verified (secondary, two independent sources): SDP protects connections to its components with SPA; v2.0 revised the recommended SPA format with nonce and timestamp against replay. Text rewritten; ◐ → ✔. |
| R39-03 | Minor | Figure 39.1 (Mermaid) | Laptop node labelled "device cert + ID token": in the OIDC code flow the browser carries the proxy's session cookie; the ID token goes to the proxy (the relying party) from the IdP. Lab 26's bearer ID token is a recorded deviation, not the production flow. | Label "device cert + proxy session (OIDC)"; re-extracted and re-rendered (`mmdfigs.py --check` up to date). |

Probe points: '14 legacy applications' (39.8.1) is labelled illustrative; Table 39.2 and Figure 39.2's static table agree with the interactive cards; Listings 39.1 and 39.2 verbatim (listing.py OK); "Ivanti … used together, the first removes the authentication the second requires" is a fair inference from the two CVE descriptions and is worded as such. Tables 39.1–39.5 in reading order.

## 3. Claims verified

| Claim | Outcome | Source |
|---|---|---|
| CSA SDP v2.0, March 2022 | ✔ (C39-01) | cloudsecurityalliance.org press release, 10 Mar 2022 |
| SDP uses single packet authorization; v2 revised the recommended SPA message format (nonce, timestamp) | ✔ verified 2026-11-23 (secondary) | appgate.com blog on SDP v2 (SDP working-group author); csoonline.com article 3658089 |
| SASE introduced by Gartner in 2019 | ✔ (secondary) | C39-01 |
| Ivanti CVEs, ED 24-01 and Supplemental Directions V1/V2 | ✔ (C39-02) | cisa.gov ED 24-01 |
| Kubernetes NetworkPolicy semantics | ✔ | kubernetes.io Network Policies |

## 4. Claims not verifiable

None outstanding. SPA is confirmed from secondary sources only (the CSA PDF was not re-read); the statement is limited to what both sources say.
