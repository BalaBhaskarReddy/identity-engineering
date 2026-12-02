# Lab 12 — Relationship-based access control with OpenFGA

**Chapter:** 24 · **Environment:** local (L) · **Status:** validated on 2026-11-23 — Python 3.13, OpenFGA CLI v0.9.0 (`fga model test`, which evaluates the model with an embedded OpenFGA engine, no server needed); 6 OpenFGA model tests (15 checks, 2 ListObjects, 1 ListUsers) and 5 Python tests pass.

**Deviation from the lab plan (recorded):** the plan used an OpenFGA server. This environment cannot run containers, so the lab uses the OpenFGA CLI's built-in test runner, which evaluates Check, ListObjects and ListUsers against the model and tuples in `model/sharing.fga.yaml` with the real engine but without a persistent store or HTTP API. Consistency tokens and the "new enemy" problem cannot be shown with a single embedded store, so `src/zookie_model.py` is a clearly labelled **teaching model** of Zanzibar snapshot reads (not OpenFGA). To run against a server, start OpenFGA (for example `openfga run` with the memory datastore) and use `fga store import --file model/sharing.fga.yaml`. Identifiers and dates are illustrative.

## 1. Objective

- Model Enterprise One's customer sharing (**AZ-03**): account owners, households, delegated viewers (family, adviser) and blocked users, with statements inheriting from accounts.
- Use the main ReBAC operators: direct relations, usersets (`household#member`), computed relations (`viewer`), tuple-to-userset inheritance (`can_view_statements from account`, `viewer from parent`), exclusion (`but not blocked`) and a **condition** (`not_expired`) that makes the adviser's grant time-bound.
- Ask the reverse questions: ListObjects (which statements can Ravi see?) and ListUsers (who can view this account?).
- Show that model tests catch regressions: dropping the exclusion makes the suite fail.
- Understand snapshot consistency: a stale replica lets a removed user see new content; a consistency token stored with the content prevents it.

## 2. Structure and commands

```text
lab-12-rebac-openfga/
├── Makefile
├── README.md
├── model/model.fga           authorization model (schema 1.1, one condition)
├── model/sharing.fga.yaml    tuples and 6 tests (check, list_objects, list_users)
├── src/zookie_model.py       teaching model: ACL revisions, lagging replicas, consistency tokens
└── tests/test_rebac.py       5 tests (runs fga model test; regression guard; new-enemy scenarios)
```

```sh
cd labs/lab-12-rebac-openfga
make tools      # once: fetch pinned engines
make fga-test   # Tests 6/6 passing, Checks 15/15, ListObjects 2/2, ListUsers 1/1
make test       # Ran 5 tests ... OK
make clean
```

## 3. Security checks

| Test | What a failure would mean |
|---|---|
| Delegate can view, not transfer or share | Sharing read access hands over the account |
| Stranger cannot view | Default allow somewhere in the graph |
| Adviser grant expires after 30 days | Delegations live forever |
| Blocked user denied through the household; blocked owner cannot transfer | Exclusion ignored; fraud holds ineffective |
| Folder inheritance does not flow upward | Access to a subfolder leaks the parent |
| ListUsers includes household members | "Who can see this?" answered from direct tuples only, hiding indirect access |
| Weakened model fails the suite | Model edits reach production untested |
| Stale snapshot without token; token refuses stale replica | The new-enemy problem: removed users see content created after their removal |

## 4. Limits

No persistent store, no Watch/changelog API, no performance testing, one-level inheritance in the teaching model. Chapter 24 exercises extend the model.
