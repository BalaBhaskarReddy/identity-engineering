# Chapter 35 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-23 · **Status after review:** TECHNICAL REVIEW (independent review not yet run)

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | All 16 spec topics: architecture, vaults, distribution, issuance, dynamic secrets, credential/certificate/key rotation, revocation, HSM, cloud KMS, CI/CD secrets, Kubernetes secrets, ESO, leakage prevention, machine identity inventory. |
| 2 Technical accuracy | Pass (self), ◐ | Secrets Manager steps and labels ✔ (C35-01); ESO pause ✔ (C35-02); cert-manager graduation ✔ (C35-03); CircleCI ✔ (C35-04); OpenBao/Vault ✔ (C35-05). ◐: ESO current maturity and versions; OpenBao 2.7 exact date; Vault 2015 origin; KMS encryption provider for etcd and KMS rotation details stated generically. |
| 3 Security | Pass (self) | Threat-model Table 35.5; attack points in 35.3 and Figure 35.2. |
| 4 Diagrams | Pass | Mermaid 35.1 (architecture) parses; interactive 35.2 (rotation stepper, alternating vs single user) with static table. |
| 5 Implementation | Pass | Lab 25: 9 tests (trust-bundle rollover over real TLS). Listing 35.1 verbatim. Deviation: cert-manager, Vault/OpenBao and ESO not runnable; rotation logic implemented. |
| 10 Independent review | **Not yet run** | — |

## Independent review — disposition (v0.2.0, 2026-11-23)

Review: `ch35-independent-review.md` (APPROVE WITH MINOR REVISIONS; Critical 0, Major 0, Minor 3, Nit 1). Pre-review copy: `archive/ch35-v0.1.0-prereview/`.

| Finding | Disposition |
|---|---|
| R35-01 | Fixed: OpenBao 2.7.0 = 23 September 2026 (2.7.3 = 19 November 2026) in §35.1.1, Official references and BIBLIOGRAPHY [OPENBAO-RELEASES]; register C35-05 corrected. |
| R35-02 | Fixed: ESO CNCF sandbox status stated; register C35-02 updated. |
| R35-03 | Fixed: metadata extended. |
| R35-04 | Fixed: Vault (April 2015), KMS provider and KMS rotation ✔. |

Lab 25: 9 tests pass (no code change). Listing 35.1 verbatim. Mermaid 1/1. No ◐ remains.

## Rules retrofit (2026-11-23)

**Added or changed**

- Section 35.2.1 Where this sits: Figure 35.0, CD-6 highlight (`ch35-where`; C-27, C-26, C-25, C-28, WLB, C-23, C-33) and a paragraph naming what custody holds (CA, token-signing, SPIRE keys), how workloads and pipelines reach the store (Pod Identity sessions, OIDC federation), the inventory, logging and PAM. Former 35.2.1–35.2.2 renumbered (no references elsewhere).
- Section 35.5.3 (new): eight numbered steps for `ledger`'s RDS credential — registration with KMS key and resource policy, read path with Pod Identity, `createSecret`/`setSecret`/`testSecret`/`finishSecret` with alternating users and an administrative secret, consumer convergence, records; failure branch: a leaked credential (the leaked password belongs to `AWSPREVIOUS`, so one rotation is not enough; find every use; remove copies last; move up the ladder). N.5 prose 131 → 717 words.
- Section 35.7.3 When not to use it: a store for an eliminable credential; scheduled rotation before consumers can survive it; dynamic credentials for unsuitable targets; ESO for high-value secrets; encrypted files in Git for credentials; a dedicated HSM for every key; log masking as a control.
- Metadata: version 0.2.0, status, `editorial_rules: 2026-11-23`, revision note.

**Gate 11 self-check**

| Item | Result |
|---|---|
| Rule 1 — why, problem, predecessors and their limits | 35.1.1 (configuration files, Vault, cloud stores, base64 Secrets), 35.1.2 |
| Rule 1 — where to use / not use | 35.7.1 (Table 35.4); 35.7.3 |
| Rule 2 — N.2.1 Where this sits | 35.2.1, Figure 35.0 (CD-6) |
| Rule 2 — shown in an Enterprise One flow | 35.5.3 (AF-10 read path, LF-09 discipline) |
| Rule 3 — canonical diagrams only for architecture | Figure 35.0; Figure 35.1 (pre-rules secrets architecture) kept — it details the stores and distribution paths inside C-27/C-26 that CD-6 summarises as two nodes; 35.2 stepper |
| Rule 4 — complete numbered walkthrough + failure branch | 35.5.3 |
| Rule 4 — flagship scenario | None owned |
| Rule 5 — When not to use it | 35.7.3 (seven) |
| Rule 5 — belief corrections | None owned |

**Independent-style check of the new text only**

- Rotation steps restate C35-01 and Lab 25's `AlternatingUserRotation`; the separate administrative secret for alternating users follows AWS's rotation-strategy documentation; the double-rotation subtlety follows from the labels (`AWSPREVIOUS` remains a working user until the next rotation).
- Identifiers: C-11, C-23, C-26, C-27, C-29, C-38, TB-9.

**Status: COMPLETE (v0.2.0)**
