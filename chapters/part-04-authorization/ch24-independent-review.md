# Chapter 24 — Independent technical review

**Chapter reviewed:** `ch24-relationship-based-access-control.md` v0.1.0 · **Review date:** 2026-11-23 · **Reviewer:** independent (did not draft the chapter)
**Scope:** full chapter; Mermaid Figure 24.1; Interactive Figure 24.2 (`ch24-check`, two modes) and static table; Listing 24.1 and Lab 12 (real OpenFGA engine via `fga model test`: 6/6 tests, 15/15 checks, ListObjects 2/2, ListUsers 1/1; 5 Python tests); ◐ items (register C24-01..04).

## 1. Verdict

**APPROVE WITH MINOR REVISIONS.** The graph model, rewrite kinds, hierarchy as recursive tuple-to-userset, exclusion as the risky operator, the new-enemy problem and consistency tokens, one-writer-per-relation and reconciliation are accurate and well motivated. The Zanzibar internals marked ◐ were all confirmed against the paper. The OpenFGA model is correct schema 1.1 (type restrictions, `with` condition, CEL over `timestamp`/`duration`); the walk in Figure 24.2 matches the model. One internal inconsistency (the document hierarchy depth) and an imprecise product-origin statement were found. Listing 24.1 verbatim; Mermaid 1/1. Counts: **Critical 0 · Major 0 · Minor 2 · Nit 2**.

## 2. Findings

| ID | Sev. | Location | Finding | Required fix |
|---|---|---|---|---|
| R24-01 | Minor | Chapter overview; Figure 24.1 caption | "Kim … can view the folder two levels above it" / "through a folder two levels up". In Figure 24.1 and the lab tuples Kim is a viewer of `folder:loans-2026`, the contract's direct parent. | Say "the folder that contains it" / "its parent folder". |
| R24-02 | Minor | §24.1.1 (◐ C24-03) | "OpenFGA (created at Auth0, now part of Okta)": CNCF states it "was developed by a group of Okta employees, and is the foundation for the Auth0 FGA commercial offering"; Sandbox since September 2022. | Use the CNCF wording; add the Sandbox date. |
| R24-03 | Nit | §24.4.4 | Storage list omits that SQLite is beta and memory is for development only. | Qualify. |
| R24-04 | Nit | §24.1.1, §24.4.2–24.4.6 | ◐ on Fong 2011 and Zanzibar internals; all verified. | Mark ✔ with section numbers. |

Probe points: CEL condition syntax and parameter types — accepted by the real engine; ListUsers returns Ravi through the household userset — confirmed by the model test; README `openfga run` / `fga store import` — standard CLI usage, not exercised (recorded deviation). Structure: ten parts; four mental models with **Rule:**; decision Table 24.3; Tables 24.1–24.4 in order.

## 3. Claims verified

| Claim | Outcome | Source |
|---|---|---|
| Zanzibar: new enemy §2.2; rewrite leaves §2.3.1; read/write/watch/check/expand §2.4; Spanner; zookies; Leopard §3.2.4; caching and request deduplication §3.2.5 | ✔ | usenix.org/system/files/atc19-pang.pdf |
| Fong, ReBAC protection model and policy language, CODASPY 2011 | ✔ | dblp conf/codaspy/Fong11; ucalgary.ca |
| OpenFGA origin, CNCF Sandbox Sep 2022, Incubating Nov 2025, ListObjects/ListUsers | ✔ / origin **corrected** | cncf.io/blog/2025/11/11/openfga-becomes-a-cncf-incubating-project |
| OpenFGA storage back ends | ✔ / qualified | github.com/openfga/openfga README |
| CVE-2024-31452 | ✔ (unchanged, C24-04) | osv.dev |

## 4. Claims not verifiable

None outstanding.
