# Chapter 36 — Independent technical review

**Chapter reviewed:** `ch36-service-mesh-identity-and-security.md` v0.1.0 · **Review date:** 2026-11-23 · **Reviewer:** independent (did not draft the chapter)
**Scope:** full chapter; Mermaid Figure 36.1; Interactive Figure 36.2 (`ch36-mesh-path`) and static table; Listings 36.1 (YAML, checked against `manifests/good/peer-authentication.yaml`) and 36.2 (Python, `tools/listing.py`); Lab 24 (12 tests); ◐ items (Envoy and Istio origins, `trustDomainAliases` semantics, ISTIO-SECURITY-2026-008); register C36-01…C36-05; Gate 11.

## 1. Verdict

**APPROVE WITH MINOR REVISIONS.** The PeerAuthentication modes and precedence, RequestAuthentication's acceptance of token-less requests and the DENY `notRequestPrincipals` pattern, the CUSTOM → DENY → ALLOW evaluation order, SPIRE-via-SDS identity, ambient mode's ztunnel/waypoint split and the two security bulletins match the Istio documentation and bulletins recorded in the register. All ◐ items were confirmed; the eMudhra bulletin is now described from its text rather than left unanalysed. Listings verbatim; Lab 24 passes 12/12; Mermaid 1/1. Counts: **Critical 0 · Major 0 · Minor 2 · Nit 2**.

## 2. Findings

| ID | Sev. | Location | Finding | Required fix |
|---|---|---|---|---|
| R36-01 | Minor | §36.4.7 (◐) | ISTIO-SECURITY-2026-008 summarised as "distrusted compromised eMudhra intermediate CA certificates" with "details not analysed". | Verified and stated: keys of eight eMudhra intermediates (incl. Sectigo cross-signs) disclosed as compromised on 20 Oct 2026; bulletin 21 Oct 2026; fixed 1.31.3, 1.30.7, exceptional 1.29.10; Envoy, Go and ztunnel do not enforce CT. |
| R36-02 | Minor | Front matter | `enterprise_one_elements` omits C-14, C-18, C-20, C-25, C-29, C-38, AF-09, AZ-01, AZ-02. | Extend. |
| R36-03 | Nit | §36.4.6 (◐) | Alias direction stated from memory. | Verified: the MeshConfig reference says identities in the trust domain and its aliases "will be treated the same"; the migration task also recommends `cluster.local` in policy principals. Quote and add. |
| R36-04 | Nit | §36.1.1 (◐) | Envoy (2016) and Istio (2017) origins. | Verified: Envoy open-sourced September 2016 (CNCF post, Sept 2017); Istio 0.1 announced May 2017. |

Probe points: "only one mesh-wide and one namespace-wide policy honoured; oldest workload policy wins" matches C36-03; the 1.31 release date discrepancy with the Phase 1 record is resolved in favour of the supported-releases page (C36-01); the decision on ambient versus sidecar is recorded in text with ADR-012 still unwritten (a pending item, not a defect of this chapter). Tables 36.1–36.4 in order.

## 3. Claims verified

| Claim | Outcome | Source |
|---|---|---|
| ISTIO-SECURITY-2026-008 details | ✔ verified 2026-11-23 | istio.io/latest/news/security/istio-security-2026-008/ |
| `trustDomainAliases`: domain and aliases treated the same | ✔ verified 2026-11-23 | istio.io MeshConfig reference; task "Trust domain migration" |
| Envoy open-sourced September 2016 | ✔ verified 2026-11-23 | cncf.io/blog/2017/09/13/cncf-hosts-envoy/ |
| Istio announced (0.1) May 2017 | ✔ verified 2026-11-23 | istio.io/blog/2017/0.1-announcement/; InfoQ 2017-05 |
| Supported releases, ambient GA, security concepts, 2026-009, 2021-006 | ✔ (C36-01…C36-05) | istio.io |

## 4. Claims not verifiable

None outstanding.
