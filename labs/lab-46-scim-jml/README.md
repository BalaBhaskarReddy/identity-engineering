# Lab 46 — SCIM 2.0 service provider and joiner-mover-leaver automation

**Chapters:** 19 (SCIM) and 41 (lifecycle; to be extended there) · **Environment:** local (L) · **Status:** validated on 2026-11-21 — Python 3.13 (standard library only), 16 tests pass; extended for Chapter 41 on 2026-11-23 — 25 tests pass (16 + 9).

**Deviation from the lab plan (recorded):** the plan called for a SCIM 2.0 server and an HR simulator, integrated with Lab 01's Keycloak. This version implements both in-process in Python without HTTP or Keycloak; requests are `handle(method, path, token, body, query, if_match)` calls returning `(status, body)`. Chapter 41 will extend the same lab (approvals, access reviews, retention) rather than duplicate it. Teaching code: subset of RFC 7643/7644 (no `/Schemas`, `/ResourceTypes` or `/ServiceProviderConfig` endpoints, no sorting, no `attributes` projection, simple PATCH paths only), in-memory store, bearer tokens as a dictionary. Names, tokens and identifiers are illustrative.

## 1. Objective

- **Resources**: Users (core and enterprise extension) and Groups with server-assigned `id`, `meta` (`resourceType`, `created`, `lastModified`, `location`, weak ETag `version`), case-insensitive `userName` uniqueness (409 `uniqueness`), read-only `id`, `meta` and `groups`.
- **Filters**: tokenizer and recursive-descent parser for `eq ne co sw ew gt ge lt le pr`, `and`/`or`/`not`, parentheses, sub-attributes and extension URNs; malformed filters return 400 `invalidFilter`; quoted values cannot change the filter's structure. Pagination with `startIndex`/`count`.
- **PATCH** (`PatchOp`): `add`/`replace`/`remove` on attributes, extension attributes and group `members`; 400 `mutability` for read-only targets; `If-Match` with 412 on stale ETags; `PUT` cannot change `id`.
- **Bulk** with `bulkId` references (resolved recursively, no code evaluation), `failOnErrors`, and a 413 limit.
- **Authorization**: 401 for unknown tokens, 403 without `scim:write`.
- **Deprovisioning hook**: deactivation or deletion calls `on_deprovision` (end sessions, revoke tokens) and removes group memberships.
- **HR sync**: joiner creates the account and department group membership; mover changes the department and removes the old group; leaver deactivates; repeated runs change nothing.

## 2. Structure and commands

```text
lab-46-scim-jml/
├── Makefile
├── README.md
├── src/scim_lab.py        ScimServiceProvider, parse_filter, matches, HrSync
├── src/lifecycle.py       Lifecycle (Chapter 41): states, birthright, mover deltas, requests, SoD, certification, reconciliation
├── tests/test_scim.py     16 tests
└── tests/test_lifecycle.py 9 tests
```

```sh
cd labs/lab-46-scim-jml
make test     # Ran 16 tests ... OK
make clean
```

## 3. Security checks

| Test | What a failure would mean |
|---|---|
| Uniqueness, read-only `id`/`groups` | Account collisions; clients granting themselves group membership |
| Authorization | Anyone can create or read identities |
| Filter injection and invalid filters | Data exposure through crafted filters; parser crashes |
| ETag precondition | Lost updates between concurrent provisioning clients |
| Deactivation hook, membership cleanup | Leavers keep sessions, tokens or group-derived access |
| Bulk limit and reference resolution | Resource exhaustion; injection through bulk data |
| JML idempotency, mover cleanup | Access accumulation ("privilege creep") and duplicate accounts |

## Chapter 41 extension (2026-11-23)

`src/lifecycle.py` adds a lifecycle engine on top of the same SCIM service provider, driven by HR records and an explicit clock:

- **States** pre-hire (account created inactive before the start date) → active → suspended (leave: sign-in disabled, sessions ended by the provider's deprovisioning hook, access kept) → terminated (all memberships removed, purge scheduled after a 90-day retention) → purged (`DELETE`).
- **Birthright** from (department, job) policy, applied as SCIM group memberships.
- **Mover deltas**: old birthright removed and new added at once; *requested* access justified by the previous role gets a 14-day grace expiry and is removed unless re-approved.
- **Requests**: approver must be the manager or the entitlement owner, never the requester; separation-of-duty pairs refused; every grant expires.
- **Rehire** before purge reactivates the same account with birthright only.
- **Certification**: keep/revoke per item; undecided items revoked (fail closed); reviewers cannot certify themselves.
- **Reconciliation**: accounts with no HR record (orphans) and memberships nobody granted (drift).

| Test | What a failure would mean |
|---|---|
| Pre-hire inactive until start | Accounts usable before anyone is accountable for them |
| Mover delta and grace expiry | Privilege creep: movers keep the previous role's access indefinitely |
| Self-approval, wrong approver, SoD | Users grant themselves access or toxic combinations |
| Leave suspends without removal | Either leavers on leave keep signing in, or returners lose everything and re-request it |
| Leaver removal and purge after retention | Accounts and data kept forever, or deleted before retention obligations end |
| Rehire with birthright only | Old requested access silently returns |
| Certification fails closed | Unreviewed access survives every campaign |
| Orphans and drift | Hand-made accounts and memberships outside governance go unnoticed |

Deviation (recorded): in-process, no workflow engine, no HTTP; approvals are function arguments.

## Change log
- **2026-11-24.** Fixture department group renamed `dept-treasury` → `dept-treasury-ops`, the name FS-01 uses in Chapters 19 and 41 and in the Part VII figure. 25 tests.
