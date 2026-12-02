# Lab 10 — RBAC with hierarchies and separation of duty

**Chapter:** 22 · **Environment:** local (L) · **Status:** validated on 2026-11-23 — Python 3.13, standard library only, 14 tests pass.

**Deviation from the lab plan (recorded):** the plan used Spring Security with IdP groups (Lab 06). This version is a Python teaching engine that follows the component structure of ANSI/INCITS 359 (Core, Hierarchical, Static and Dynamic Separation of Duty) so that every rule is visible and tested; it is not a product and not a conformance implementation of the standard's functional specification. The IdP side is represented by `roles_from_groups()`, which maps immutable group identifiers from a token claim to roles. Production RBAC lives in the IdP, the IGA platform (C-11) and the policy decision service (C-15). Names, roles and amounts are illustrative.

## 1. Objective

- Core RBAC: users, roles, permissions (operation, object), user and permission assignment, sessions with *active* roles, default deny.
- Hierarchical RBAC: senior roles inherit junior permissions; cycles refused; inherited roles count for constraints.
- Static separation of duty (SSD) checked at assignment *and* when the hierarchy changes; dynamic separation of duty (DSD) checked at activation.
- Revocation reaches live sessions: deassignment inactivates the role in the user's active sessions. INCITS 359 leaves this to the implementation (wait for the session to end, terminate it, or inactivate the role); waiting is unsafe for privileged roles.
- A hierarchy edit refused by SSD leaves the hierarchy unchanged.
- The limit of RBAC: DSD does not stop an initiator approving their own payment in a later session; `may_approve()` adds the object-level check that Enterprise One's AZ-13 needs (Chapters 22–23).
- Group mapping from IdP claims: only governed, immutable group IDs grant roles; display names and unknown groups grant nothing.

## 2. Structure and commands

```text
lab-10-rbac/
├── Makefile
├── README.md
├── src/rbac_lab.py      Rbac (assign, deassign, add_inheritance, add_ssd, add_dsd, create_session, activate, check_access),
│                        roles_from_groups, may_approve, roles_needed
└── tests/test_rbac.py   14 tests
```

```sh
cd labs/lab-10-rbac
make test     # Ran 14 tests ... OK
make clean
```

## 3. Security checks

| Test | What a failure would mean |
|---|---|
| Default deny, only active roles count, unassigned role cannot be activated | Permissions leak beyond what the session needs |
| Hierarchy cycle refused | Every role inherits every other role |
| Deassignment reaches active sessions | A removed approver keeps approving until logout |
| SSD at assignment, through inheritance, and on hierarchy change | Auditor and approver in one person — the control can be bypassed by editing the hierarchy |
| DSD at activation | Initiate and approve in one session |
| Own payment in a later session refused by `may_approve` | Role-level SoD mistaken for transaction-level SoD |
| Unknown and display-name groups ignored | A user who can create a group named "Payments Approvers" becomes an approver |

## 4. Limits

No persistence, no administrative authorization (who may assign roles is itself an RBAC policy — Chapter 42), no role-cardinality constraints, no temporal constraints (Chapter 28), no break-glass procedure. Extend it in the Chapter 22 exercises.
