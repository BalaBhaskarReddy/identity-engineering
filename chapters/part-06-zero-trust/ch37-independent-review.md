# Chapter 37 — Independent technical review

**Chapter reviewed:** `ch37-zero-trust-principles.md` v0.1.0 · **Review date:** 2026-11-23 · **Reviewer:** independent (did not draft the chapter)
**Scope:** full chapter; Figure 37.0 (`ch37-where`, CD-7), Mermaid Figure 37.1, interactive Figure 37.2 (`ch37-ztmm`) and its static table; register C37-01…C37-06, C38-01/02; no lab of its own (exercises point to Labs 26–30 and 39, all passing); Enterprise One IDs; Gate 11.

## 1. Verdict

**APPROVE WITH MINOR REVISIONS.** The perimeter history, the Jericho Forum → Kindervag → BeyondCorp → SP 800-207 → M-22-09 arc, the seven tenets (Table 37.2 compared line by line with SP 800-207 §2.1), the PE + PA = PDP definition, the trust-algorithm variants (criteria/score, singular/contextual), CISA ZTMM 2.0's five pillars, three cross-cutting capabilities and four stages, and the Uber 2022 investigation all match their sources. The owned belief correction ("Zero Trust does not eliminate perimeter controls") is present in 37.3.5, 37.7.3, 37.8.1 and the takeaways. One factual point was overstated (the DoD activity split) and one tenet realisation was misleading. Counts: **Critical 0 · Major 0 · Minor 2 · Nit 2**.

## 2. Findings

| ID | Sev. | Location | Finding | Fix |
|---|---|---|---|---|
| R37-01 | Minor | §37.4.7 | "152 activities — 92 target-level and 60 advanced-level" stated as fact from a secondary source (Microsoft Learn). DoD officials (Army.mil 2024; DefenseScoop 2024) describe 91 target-level activities as the required minimum; the totals (45 capabilities, 152 activities, target by 2027, advanced by 2032) agree. | State the totals and the discrepancy explicitly (spec: explain disagreements between sources). |
| R37-02 | Minor | Table 37.2, tenet 2 | 802.1X (AF-08) listed as a realisation of "all communication is secured regardless of network location". 802.1X authenticates a device to the network; it does not protect traffic (no confidentiality or integrity without MACsec), and §37.5.3 itself says it "grants network access only". | Realisation is TLS to every application regardless of network plus mesh mTLS; 802.1X noted as not relied on for this tenet. |
| R37-03 | Nit | Front matter | `enterprise_one_elements` lists AF-03, which the chapter does not depict. | Removed. |
| R37-04 | Nit | §37.4.2 | Chapter 43's privileged access controls referenced without the component ID listed in metadata (C-13). | "(PAM, C-13)" added. |

Probe points checked: §37.5.3 step 7 threshold (25,000 EUR, AAL3) matches AZ-13 in ENTERPRISE_ONE §8 and Chapter 22; the leaver objective (one minute at receivers, 15 minutes overall) matches FS-08 and Chapter 10.8.1; Figure 37.2's interactive cards and static table say the same thing per pillar and are labelled as the book's illustration, not CISA text; Tables 37.1–37.5 and Figures 37.0–37.2 are numbered in reading order; cross-references to Chapters 8, 10, 13, 21–27, 31, 31A, 32, 36, 38–40A, 41–43, 55 resolve.

## 3. Claims verified

| Claim | Outcome | Source |
|---|---|---|
| SP 800-207 tenets, PE/PA/PEP, PDP = PE + PA, trust-algorithm variants, enclave deployment model | ✔ (C37-01) | nvlpubs.nist.gov NIST.SP.800-207 |
| CISA ZTMM 2.0 pillars, cross-cutting capabilities, stages; April 2023 | ✔ (C37-02) | CISA via Microsoft Learn |
| DoD ZT Strategy: Nov 2022, seven pillars, 45 capabilities, 152 activities, target 2027, advanced 2032 | ✔; split corrected (R37-01) | learn.microsoft.com dod-zero-trust-strategy-intro (92/60); army.mil article 283397 and defensescoop.com (91 target-level, per DoD officials) — verified 2026-11-23 |
| M-22-09 (26 Jan 2022; FY2024 goals; MFA at application layer, not VPN) | ✔ (C37-04) | whitehouse.gov |
| Kindervag 2010 report title | ✔ (C37-05) | ISC2; Forrester |
| Uber September 2022 (contractor, push fatigue, Slack, OpenDNS, HackerOne, Lapsus$) | ✔ (C37-06) | uber.com newsroom |
| BeyondCorp from 2011, six ;login: articles from Dec 2014 | ✔ (C38-01) | Google BeyondCorp pages |

## 4. Claims not verifiable

None outstanding. Enterprise One's baseline stage per pillar (§37.4.7) is the book's assertion for the case study.
