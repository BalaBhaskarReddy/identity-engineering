# Chapter 41 — Independent technical review

**Chapter reviewed:** `ch41-identity-lifecycle-management.md` v0.1.0 · **Review date:** 2026-11-23 · **Reviewer:** independent (did not draft the chapter)
**Scope:** full chapter; Figure 41.0 (`ch41-where`, CD-2), Mermaid Figure 41.1, interactive Figure 41.2 (`ch41-jml`) and static table; Listing 41.1; Lab 46 (25 tests); register C41-01…C41-03; consistency with FS-01/FS-08 (Chapter 19), Chapters 17, 39 and 40A; Gate 11.

## 1. Verdict

**APPROVE WITH MINOR REVISIONS.** The lifecycle state machine, the mover's two-directional delta with grace for requested access, suspension versus deprovisioning versus purge, rehire with birthright only, fail-closed certification and reconciliation are sound and implemented in Lab 46. PCI DSS v4.0.1 (8.2.5 immediate revocation for terminated users, 8.2.6 inactive accounts within 90 days, 7.2.4 six-monthly review), the NIST SP 800-53 AC-2 enhancements and the Midnight Blizzard investigation match their sources. The chapter extends FS-01 and FS-08 rather than repeating them and adds the mover as a complete walkthrough with a failure branch. Counts: **Critical 0 · Major 0 · Minor 2 · Nit 2**.

## 2. Findings

| ID | Sev. | Location | Finding | Fix |
|---|---|---|---|---|
| R41-01 | Minor | §41.5.3; Figure 41.2 data | The walkthrough follows "the analyst from FS-01" (`E-104233`) but names her treasury birthright group `dept-treasury`; Chapter 19's FS-01 grants `dept-treasury-ops` to the same person. | Chapter and figure use `dept-treasury-ops` (and `dept-payments-ops`); `part7_figs.py ch41` regenerated. Lab 46's test fixtures keep their own teaching names. |
| R41-02 | Minor | §41.4.9 | "Guests and partners: federated, time-bound…" left open the guest-account model that Chapter 17 (§17.7.3) rules out for partners. | Partner users federated through the broker C-06 (AF-06), not guest accounts in the workforce directory. |
| R41-03 | Nit | Front matter; §41.3.2 | Metadata listed C-17 (not depicted) and omitted C-19 (step 7), C-06, AF-06; C-31 named without its ID. | Metadata corrected; "(C-31)" added. |
| R41-04 | Nit | §41.7.3 | Gendered "himself" for a generic owner. | "who is in turn subject to JML". |

Probe points: 14-day grace, 90-day purge and the six-month contractor maximum are labelled illustrative; `token-claims-change` in step 7 matches Table 40.2; "minutes for workforce access tokens" agrees with Chapter 40's 10-minute illustrative value; Listing 41.1 verbatim (listing.py OK); Tables 41.1–41.4 in reading order.

## 3. Claims verified

| Claim | Outcome | Source |
|---|---|---|
| PCI DSS v4.0.1 7.2.4, 8.2.5, 8.2.6 | ✔ (C41-02) | PCI DSS requirement text via Microsoft Learn mappings |
| SP 800-53 Rev. 5 AC-2 enhancements | ✔ (C41-03) | csf.tools rendering of the catalogue |
| Midnight Blizzard (detected 12 Jan 2024; password spray on a legacy test tenant account without MFA; test OAuth app; `full_access_as_app`) | ✔ (C41-01) | microsoft.com security blog, 25 Jan 2024 |
| SCIM 2.0, RFC 7643/7644, September 2015 | ✔ | STANDARDS_CATALOGUE |

## 4. Claims not verifiable

None outstanding.
