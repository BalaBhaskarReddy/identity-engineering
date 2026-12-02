# Chapter 27 — Independent technical review

**Chapter reviewed:** `ch27-authorization-architecture-and-enforcement.md` v0.1.0 · **Review date:** 2026-11-23 · **Reviewer:** independent (did not draft the chapter)
**Scope:** full chapter; Mermaid Figure 27.1; Interactive Figure 27.2 (`ch27-pep-pdp`, two modes) and static table; Listing 27.1 and Lab 15 (14 tests at start); ◐ items (register C27-01..03, C21-01).

## 1. Verdict

**APPROVE WITH MINOR REVISIONS.** The AuthZEN 1.0 description (evaluation and evaluations endpoints, defaults in batch, the three `evaluations_semantic` values, per-item errors as `decision: false` with context, `X-Request-ID` echo, metadata fields) matches the Final specification as recorded in C21-01/C27-02. The architectural rules — the PEP decides what is asked, enrichment from systems of record, cache inputs before decisions, fail modes as policy, layers that complement rather than substitute — are sound, and the Istio fragment-bypass investigation is accurate. The one ◐ (PEP/PDP history, SP 800-207 split) is confirmed. Lab 15's PEP did not fully meet the chapter's own claim about malformed PDP responses. Listing 27.1 verbatim; Mermaid 1/1. Counts: **Critical 0 · Major 0 · Minor 1 · Nit 3**.

## 2. Findings

| ID | Sev. | Location | Finding | Required fix |
|---|---|---|---|---|
| R27-01 | Minor | Lab 15 `pep.py` `_post`; note after Listing 27.1 | A PDP response that is valid JSON but not an object (for example `"true"` or `[true]`) made `.get` raise `AttributeError`, which escaped the PEP instead of producing a deny or the route's fail mode — contrary to "anything other than an explicit boolean `true` … is a deny". | Reject non-object bodies as no decision; add a test with non-object and non-boolean responses; state the behaviour in the text. |
| R27-02 | Nit | §27.1.1 (◐ C27-01) | History confirmed: RFC 2753 (January 2000); SP 800-207 §3 breaks the PDP into policy engine and policy administrator; SP 800-162 §2.4.3. | Mark ✔; cite RFC 2753. |
| R27-03 | Nit | §27.4.5 | The rules say decision-cache keys include the policy version; Lab 15's cache does not (it is exercise 1), which the text did not say. | Say so. |
| R27-04 | Nit | §27.5.1 static table | Outage mode in the figure uses account a-100; the table said "Same". The figure merges Cedar and OPA shadow into one step (7 steps vs 8 rows) — acceptable, content identical. | Align the account. |

Probe points: AuthZEN batch short-circuit — the text correctly says the specification's *examples* end at the deciding evaluation rather than asserting a normative omission rule; PEP authentication — Lab 15 returns 401; fail-open only for listed actions — tested. Structure: ten parts; five mental models with **Rule:**; decision Table 27.4; Tables 27.1–27.5 in order.

## 3. Claims verified

| Claim | Outcome | Source |
|---|---|---|
| PEP/PDP in RFC 2753 (Informational, Jan 2000) | ✔ | rfc-editor.org/info/rfc2753 |
| SP 800-207 §3: PDP = policy engine + policy administrator; August 2020 | ✔ | nvlpubs.nist.gov/nistpubs/specialpublications/NIST.SP.800-207.pdf |
| SP 800-162 functional points | ✔ | NIST.SP.800-162.pdf §2.4.3 |
| AuthZEN 1.0 Final, January 2026; request/response, batch, metadata | ✔ (C21-01, C27-02) | openid.net/specs/authorization-api-1_0-final.html |
| Istio CVE-2021-39156 | ✔ (unchanged, C27-03) | istio.io ISTIO-SECURITY-2021-008 |

## 4. Claims not verifiable

None outstanding.
