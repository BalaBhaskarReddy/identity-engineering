# Chapter 31 — Independent technical review

**Chapter reviewed:** `ch31-pki-x509-and-mutual-tls.md` v0.1.0 · **Review date:** 2026-11-23 · **Reviewer:** independent (did not draft the chapter)
**Scope:** full chapter; Mermaid Figures 31.1 and 31.3; Interactive Figure 31.2 (`ch31-chain-validation`) and static table; Listing 31.1; Labs 20 (11 tests) and 19 (10 tests); ◐ items (revocation sets, X.509 first edition, DigiNotar bankruptcy month, RFC 7250/9525 dates); register C31-01…C31-05; consistency with Chapter 32 and ADR-003; Gate 11.

## 1. Verdict

**APPROVE WITH MINOR REVISIONS** (after the fix of one Major finding, verified below). The X.509 field table, RFC 5280 path validation with revocation as a separate step, CRL/OCSP semantics, the TLS 1.3 client-authentication message order and alerts, RFC 8705's `x5t#S256`, SC-063, SC-081v3, Let's Encrypt's OCSP shutdown and short-lived profile, ARI (RFC 9773) and RFC 9846 all match their sources. The DigiNotar investigation is accurate. The one substantive error was architectural: Figure 31.1 constrained the services issuing CA to `pathLenConstraint` 0 while also making it the upstream authority of SPIRE, whose root and nested servers are CAs below it (ADR-003) — every SVID chain would have failed validation. Listing 31.1 verbatim; Labs 20 and 19 pass; Mermaid 2/2. Counts: **Critical 0 · Major 1 · Minor 4 · Nit 1**.

## 2. Findings

| ID | Sev. | Location | Finding | Required fix |
|---|---|---|---|---|
| R31-01 | Major | Figure 31.1 (Mermaid), §31.4.1 | Services issuing CA drawn with `pathLenConstraint` 0 yet shown as SPIRE's upstream authority; with ADR-003's root SPIRE server and nested servers there are two CA levels below it, so SVID chains violate basic constraints. The root's `pathLen 1` was likewise incompatible with that depth (where trust-anchor constraints are enforced). | Services CA `pathLenConstraint` 2 (explained in text); drop the root's path length; leaf-only CAs keep 0; regenerate the HTML figure. |
| R31-02 | Minor | §31.4.1 | "relying parties can trust only the CA relevant to them — the mesh does not trust the device CA" is not what the architecture provides: a trust store holding the shared root (SPIRE's bundle anchors on the upstream root) accepts chains from every issuing CA. | Say how populations are actually separated: post-validation checks (SPIFFE URI SAN; device-CA chain for NAC), name constraints, anchoring on issuing CAs where possible. Shown in the new failure branch. |
| R31-03 | Minor | §31.3.2 | EKU presented as a constraint relying parties enforce down the chain; RFC 5280 does not define EKU in CA certificates as a constraint (many validators and the CA/B Forum profile enforce it). | Add the caveat. |
| R31-04 | Minor | Table 31.3 (◐) | Browser revocation sets named "◐" without facts. | Verified: Chrome CRLSets are curated and delivered daily; Firefox CRLite enabled for all desktop users from Firefox 137. |
| R31-05 | Minor | Front matter | `enterprise_one_elements` omits C-22, C-24, C-31, C-32, AF-08, AF-09, AF-12, AZ-06, TB-6, which the chapter depicts. | Extend. |
| R31-06 | Nit | §31.1.1, §31.10.3 (◐) | X.509 first edition and DigiNotar bankruptcy date unverified. | Verified: ITU-T X.509 (11/1988); declared bankrupt 20 September 2011. |

Probe points: §31.4.4's "the application additionally checks EKU" is accurate for RFC 5280 (EKU is outside §6) and the listing's library performs it; OCSP nonces are correctly described as replay protection where used; renewal at two-thirds of lifetime matches common automation defaults and is not attributed to a standard. Tables 31.1–31.6 in reading order; cross-references to Chapters 8, 14, 31A, 32, 34, 35, 60A resolve.

## 3. Claims verified

| Claim | Outcome | Source |
|---|---|---|
| SC-063 (OCSP optional, CRL rules, short-lived ≤10/≤7 days) | ✔ (C31-01) | cabforum.org ballot SC-063 |
| Let's Encrypt OCSP end dates | ✔ (C31-02) | letsencrypt.org 2024-12-05 |
| Let's Encrypt 160-hour GA, Jan 2026 | ✔ (C31-03) | letsencrypt.org 2026-01-15 |
| RFC 9773 ARI, June 2025 | ✔ (C31-04) | rfc-editor.org |
| ITU-T X.509 first edition, November 1988 | ✔ verified 2026-11-23 | itu.int/rec/T-REC-X.509-198811-S |
| DigiNotar declared bankrupt 20 Sep 2011 | ✔ verified 2026-11-23 | Virus Bulletin and The Register, 20 Sep 2011; SANS ISC diary 11614 |
| Firefox CRLite on for all desktop users from Firefox 137; Chrome CRLSets curated, daily | ✔ verified 2026-11-23 | hacks.mozilla.org, August 2025 |
| RFC 9525, Service Identity in TLS, November 2023 | ✔ verified 2026-11-23 | rfc-editor.org/info/rfc9525 |
| SPIRE CA below an upstream authority; nested servers (depth for R31-01) | ✔ | Chapter 32 / ADR-003; C32-01 |

## 4. Claims not verifiable

None outstanding. (RFC 7250's date is not stated in the chapter.)

## 5. Fix verification (Major finding)

R31-01: Figure 31.1 now shows the services CA with `pathLenConstraint` 2 and leaf-only CAs with 0; §31.4.1 explains the depth; the new walkthrough (§31.5.3, step 5) checks the path against it. Mermaid re-extracted and re-rendered (`mmdfigs.py --check`: up to date); Mermaid parses 2/2. Lab 20 is unaffected (its teaching CA issues leaves only) and still passes 11/11.
