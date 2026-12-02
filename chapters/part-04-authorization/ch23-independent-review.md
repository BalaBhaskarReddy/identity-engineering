# Chapter 23 — Independent technical review

**Chapter reviewed:** `ch23-attribute-based-access-control.md` v0.1.0 · **Review date:** 2026-11-23 · **Reviewer:** independent (did not draft the chapter)
**Scope:** full chapter; Mermaid Figure 23.1; Interactive Figure 23.2 (`ch23-abac`, two modes) and static table; Listing 23.1 (Rego) and Lab 11 (real OPA v1.22.4: 13 Rego tests, 95.1% coverage, `opa check --strict`, `opa fmt -l` clean; 9 Python tests); ◐ items (register C23-01..04, C21-03 as used here).

## 1. Verdict

**APPROVE WITH MINOR REVISIONS.** The chapter's core security messages — whoever writes an attribute writes policy, one authority per attribute, missing is not false, freshness as a security property, perishable context-dependent permits — are correct and well demonstrated by the lab (the fail-open negation and its guarding test are a good teaching device). Lab 11's Rego is correct under Rego v1: `!=` and comparisons over undefined values make the body fail, so missing initiator, clearance or classification deny. All ◐ items were confirmed. One generalisation about engine semantics was imprecise. Listing 23.1 verbatim; Figure 23.2 and its static table agree; Mermaid 1/1. Counts: **Critical 0 · Major 0 · Minor 1 · Nit 2**.

## 2. Findings

| ID | Sev. | Location | Finding | Required fix |
|---|---|---|---|---|
| R23-01 | Minor | §23.3.3 | "In most policy languages a condition over an absent attribute is undefined" is true of Rego only: Cedar raises an evaluation error (policy skipped, verified in Lab 14), XACML yields an empty bag or *Indeterminate* (`MustBePresent`). The rule is right; the engine claim is not general. | State per-engine behaviour. |
| R23-02 | Nit | Lab 11 `decide()` | `request_ctx` supplies `device_id`, `network_zone` and `purpose`; the chapter says environment attributes must not come from the client. The lab intends PEP-observed connection metadata, but the code does not say so. | Document the intent in the docstring. |
| R23-03 | Nit | §23.1.1, §23.4.1, §23.4.7 | ◐ on SP 800-178 date, 800-162 flow wording, AWS condition keys and XACML combining algorithms; all verified. | Mark ✔ with sources; list the XACML 3.0 algorithms precisely. |

Probe points: Rego v1 `not` over undefined — correct as described; obligations as a non-standard OPA output shape — the chapter presents `decision` as the lab's own structure (correct; OPA has no obligation concept); freshness limits labelled illustrative and match the lab (HR 24 h, devices 1 h, payments 5 min). Structure: ten parts; five mental models with **Rule:**; decision Table 23.4; Tables 23.1–23.5 in order.

## 3. Claims verified

| Claim | Outcome | Source |
|---|---|---|
| SP 800-178, October 2016 | ✔ | csrc.nist.gov/pubs/sp/800/178/final |
| SP 800-162 functional flow and PEP/PDP/PIP/PAP (§2.3, §2.4.3); January 2014, updated August 2019 | ✔ | nvlpubs.nist.gov NIST.SP.800-162.pdf; csrc.nist.gov/pubs/sp/800/162/upd1/final (upd1 Feb 2019, superseded 2 Aug 2019) |
| `aws:PrincipalTag`, `aws:ResourceTag` | ✔ | docs.aws.amazon.com/IAM/latest/UserGuide/access_tags.html |
| XACML 3.0 combining algorithms; NotApplicable/Indeterminate | ✔ | docs.axiomatics.com ALFA combining algorithms (XACML 3.0 algorithms) |
| XACML 1.0 2003, 2.0 2005, 3.0 2013 | ✔ | en.wikipedia.org/wiki/XACML |
| OPA behaviour (Rego v1, check, fmt, coverage) | ✔ re-run | OPA v1.22.4 in Lab 11 |

## 4. Claims not verifiable

None outstanding. (OPA 1.0 release month in C23-04 is not stated in this chapter; see Chapter 26.)
