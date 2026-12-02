# Chapter 32 — Independent technical review

**Chapter reviewed:** `ch32-spiffe-and-spire.md` v0.1.0 · **Review date:** 2026-11-23 · **Reviewer:** independent (did not draft the chapter)
**Scope:** full chapter; Mermaid Figure 32.1; Interactive Figure 32.2 (`ch32-spire-flow`) and static table; Listing 32.1; Lab 21 (11 tests); ◐ items (SPIRE 1.16.0 release date, SPIFFE start year, SPIFFE CSI driver); register C32-01…C32-05, C29-07, C29-08; ADR-003; Gate 11.

## 1. Verdict

**APPROVE WITH MINOR REVISIONS.** The SPIFFE ID syntax, X.509-SVID and JWT-SVID rules, bundle format, Workload Endpoint requirements (Unix socket, no direct client authentication, mandatory `workload.spiffe.io` header), RPC list, federation profiles and rules, SPIRE plugin lists, defaults (one-hour SVID TTL, 24-hour CA TTL, 600-second join tokens, rotation at half-life, `availability_target`) and CVE-2021-27098 all match the primary sources recorded in the register. ADR-003 is consistent with ENTERPRISE_ONE §10.2. Listing 32.1 verbatim; Lab 21 passes 11/11; Mermaid 1/1. Counts: **Critical 0 · Major 0 · Minor 4 · Nit 1**.

## 2. Findings

| ID | Sev. | Location | Finding | Required fix |
|---|---|---|---|---|
| R32-01 | Minor | Figure 32.1 (Mermaid) | "Service catalogue C-14 pipeline": C-14 is the policy administration point, not the service catalogue (which has no component identifier; it drives LF-06). | Relabel "Service catalogue pipeline LF-06"; regenerate. |
| R32-02 | Minor | §32.1.1 (◐) | "SPIFFE began in 2016–2017" — no primary source found (Chapter 30 had said 2017). | Remove the year; state the verifiable CNCF sandbox date (March 2018). |
| R32-03 | Minor | §32.4.7 | CA rotation described only for a self-signed SPIRE CA; with an upstream authority (Enterprise One's design) the bundle anchor is the upstream root and does not change on routine intermediate rotation. | Add the nuance and point to Section 31.5.3. |
| R32-04 | Minor | Front matter | `enterprise_one_elements` omits C-20, C-29, C-35, C-38, AF-12, LF-10, TB-7. | Extend. |
| R32-05 | Nit | §32.1.1, §32.5.2 (◐) | SPIRE 1.16.0 date and the SPIFFE CSI driver unverified. | 1.16.0 confirmed from its release notes (experimental WIT-SVIDs, `kmip` key manager); no date stated in the sources reached, so the chapter states none. `spiffe/spiffe-csi` confirmed. |

Probe points: the claim that a node's root compromise yields exactly the node's authorized identities follows from the Workload API's design and is now walked through (§32.5.3); `https_spiffe` bootstrap with an operator-supplied bundle and "never merge bundles" match C32-05; Lab 21's deviations (teaching model, JSON lines, join token only) are stated. Tables 32.1–32.5 in order.

## 3. Claims verified

| Claim | Outcome | Source |
|---|---|---|
| SPIFFE accepted into the CNCF sandbox, 29 Mar 2018 | ✔ verified 2026-11-23 | cncf.io/blog/2018/03/29/cncf-to-host-the-spiffe-project |
| SPIRE 1.16.0 released; adds experimental WIT-SVIDs and `kmip` key manager | ✔ verified 2026-11-23 | newreleases.io mirror of github.com/spiffe/spire release v1.16.0 |
| SPIFFE CSI driver (`spiffe/spiffe-csi`) | ✔ verified 2026-11-23 | github.com/spiffe/spiffe-csi; pkg.go.dev |
| Plugins, defaults, rotation, federation, CVE-2021-27098 | ✔ (C32-01…C32-05) | spiffe.io docs; spiffe/spiffe standards; osv.dev |

## 4. Claims not verifiable

- SPIFFE project start year and SPIRE 1.16.0's exact release date: not found in primary sources reachable here; neither is stated in the chapter any longer.
