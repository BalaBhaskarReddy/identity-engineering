# Chapter 19 — Independent technical review

**Chapter reviewed:** `ch19-scim-and-identity-provisioning.md` v0.1.0 · **Review date:** 2026-11-21 · **Reviewer:** independent (did not draft the chapter)
**Scope:** full chapter; Mermaid Figure 19.1; Interactive Figure 19.2 (generated) and static table; Listing 19.1 and Lab 46 (16 tests); ◐ items (register C19-03).

## 1. Verdict

**APPROVE WITH MINOR REVISIONS.** The provisioning model (authoritative source outward, movers remove access, leavers revoke sessions and tokens, provisioning channels as privileged channels) is right, and the SCIM protocol details — endpoints, schemas, filters, PATCH, Bulk limits, ETags and errors — match RFC 7643/7644. The ◐ pass found that two "drafts" had been published as RFCs. Lab 46: 16 tests pass; Listing 19.1 verbatim; Figure 19.2 regenerates unchanged. Counts: **Critical 0 · Major 0 · Minor 2 · Nit 2**.

## 2. Findings

| ID | Sev. | Location | Finding | Required fix |
|---|---|---|---|---|
| R19-01 | Minor | §19.1.1; front matter; Official references | **Factual error (◐ item C19-03).** "Drafts for SCIM events and device schemas were in progress." Both are published: **RFC 9967**, *SCIM Profile for Security Event Tokens* (Proposed Standard, May 2026, updates RFC 7643/7644) and **RFC 9944**, *Device Schema Extensions to the SCIM Model* (Proposed Standard, May 2026). The working group has no active WG draft on these topics. | Cite both RFCs; add to catalogue and bibliography. |
| R19-02 | Minor | Back matter | No *Further reading*. | Add. |
| R19-03 | Nit | §19.1.1, §19.4.5 | ◐ on SPML, the SCIM 2.0 RFC statuses and the scimType list — verified (the list is complete per RFC 7644 §3.12). | Mark ✔. |
| R19-04 | Nit | Uncaptioned tables | — | Phase 6. |

Probe points: RFC 7644 §3.5.2 PATCH paths for extension attributes (`urn:…:enterprise:2.0:User:department`) — as used in Listing 19.1; §3.12 scimType list — complete; RFC 7643 enterprise attributes — correct; draft-ietf-scim-events — superseded by RFC 9967 (R19-01). E1: C-01, C-09, C-11, C-12, C-30, C-37, TB-2W used correctly.

## 3. Claims verified

| Claim | Outcome | Source |
|---|---|---|
| RFC 9967 and RFC 9944 published (PS, May 2026) | **Corrected** | rfc-editor.org/info/rfc9967; rfc-editor.org/info/rfc9944; datatracker SCIM WG documents |
| RFC 7642 (Informational), 7643/7644 (PS, Sep 2015); scimType list | ✔ | RFC Editor records; RFC 7644 §3.12 |
| RFC 9865 cursor pagination; Cash App 8-K | ✔ (C19-01, C19-02) | register |

## 4. Claims not verifiable

None outstanding.
