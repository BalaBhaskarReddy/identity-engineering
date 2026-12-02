# Chapter 22 — Independent technical review

**Chapter reviewed:** `ch22-role-based-access-control.md` v0.1.0 · **Review date:** 2026-11-23 · **Reviewer:** independent (did not draft the chapter)
**Scope:** full chapter; Mermaid Figure 22.1; Interactive Figure 22.2 (`ch22-sod`) and static table; Listing 22.1 and Lab 10 (14 tests); ◐ items (register C22-01, C22-02).

## 1. Verdict

**APPROVE WITH MINOR REVISIONS.** The model (job-function roles, two administrative owners, role-level versus transaction-level SoD, governed group mapping by immutable ID, role explosion) is sound, and the AZ-13 object-level check is placed correctly at C-15. The ◐ pass against the INCITS 359-2004 text found one misstatement of the standard's semantics: the standard does **not** require deassignment to remove a role from active sessions; it leaves that to the implementation. Lab 10 had a state bug: a hierarchy edit refused by SSD still persisted. Listing 22.1 verbatim; Mermaid 1/1. Counts: **Critical 0 · Major 0 · Minor 3 · Nit 3**.

## 2. Findings

| ID | Sev. | Location | Finding | Required fix |
|---|---|---|---|---|
| R22-01 | Minor | §22.4.1; Lab 10 `deassign` comment, README; review question 2 | **Factual error (◐ C22-01).** "When a role is deassigned, the standard removes it from the user's active sessions too." INCITS 359-2004 §6.1.1 DeassignUser: "It is an implementation decision how to proceed with the sessions …" (wait for normal termination, force termination, or inactivate the role). The lab's behaviour (inactivate) is a permitted and safe choice, but readers would wrongly assume any conformant product revokes live sessions. | State the standard's latitude and recommend inactivation or termination for privileged roles; fix the code comment, README and review question. |
| R22-02 | Minor | Lab 10 `add_inheritance` | **Implementation bug.** The new edge is added before the SSD re-check; when the check raises, the edge stays, so a refused hierarchy edit silently takes effect (the existing test only asserted the exception). | Roll back the edge on refusal; add an assertion. |
| R22-03 | Minor | §22.4.2 (◐ C22-01) | Limited hierarchy described as "at most one immediate senior or junior, depending on direction"; the standard says several immediate ascendants but a single immediate descendant. | State the definition exactly. |
| R22-04 | Nit | §22.10.3 | Regulator's sanction marked ◐ and not stated; verified: Commission bancaire reprimand and EUR 4 million fine, July 2008. | State it; mark ✔. |
| R22-05 | Nit | §22.5.2 static table | Row label "Emergency: only one approver on duty" differs from the figure. | Align. |
| R22-06 | Nit | Front matter | C-12 (HR) and C-13 (PAM) used in §22.8.1 but not listed. | Add. |

Probe points: four components and DSD definition — match the standard; group-claim overflow behaviour "vendor-specific" — appropriately hedged; SSD re-check on hierarchy changes — present, now also rolled back on refusal. Structure: all ten parts; four mental models end in **Rule:**; decision Table 22.3; Tables 22.1–22.4 in order.

## 3. Claims verified

| Claim | Outcome | Source |
|---|---|---|
| Four components; general vs limited hierarchies; SSD/DSD as (role set, n); function names | ✔ / limited-hierarchy wording **corrected** | ANSI INCITS 359-2004 text (cs.purdue.edu/homes/ninghui/readings/AccessControl/ANSI+INCITS+359-2004.pdf), §§5–6 |
| DeassignUser and active sessions | **corrected** (R22-01) | same, §6.1.1 |
| NIST model 2000 and 2001 proposed standard; INCITS 359-2012 | ✔ | nist.gov publication pages; csrc.nist.gov (2001/08); webstore.ansi.org |
| Société Générale fine: Commission bancaire, EUR 4 million and reprimand, July 2008 | ✔ | aljazeera.com (4 Jul 2008); tradingsat.com |

## 4. Claims not verifiable

None outstanding.
