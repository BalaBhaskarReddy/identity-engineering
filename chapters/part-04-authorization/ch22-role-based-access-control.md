---
chapter: "22"
title: "Role-Based Access Control"
part: "IV"
status: COMPLETE
version: 0.2.2
standards_checked: 2026-11-23
depth: Focused
omitted_template_sections:
  - "Role mining algorithms and access certification campaigns: Chapter 42"
  - "Privileged roles and just-in-time elevation: Chapter 43 (and Chapter 28 for time-bound grants)"
  - "Cloud IAM role models (AWS IAM, Kubernetes RBAC) in depth: Chapters 33, 58, 59"
enterprise_one_elements: [C-01, C-11, C-12, C-13, C-15, C-19, AP-07, AZ-04, AZ-13, LF-01, LF-02, LF-03, C-37, C-38, C-29, C-30]
labs: ["10"]
code: [labs/lab-10-rbac/src/rbac_lab.py]
independent_review: "passed 2026-11-23"
structure: ten-part
editorial_rules: 2026-11-23
revision_note: "0.2.0 retrofits the editorial rules of 2026-11-23 (Section 22.2.1 Where this sits with Figure 22.0 (CD-2); Section 22.5.1 rewritten as a numbered walkthrough from hire to approval to move, with a hierarchy-edit failure branch; Section 22.7.3 When not to use it with the RBAC-is-not-obsolete correction; Foundations subsections renumbered; 0.1.1 archived in archive/ch22-v0.1.1-rules/)"
---

# Chapter 22 — Role-Based Access Control

## Chapter overview

Role-based access control (RBAC) is the most widely deployed authorization model in enterprises. Instead of granting permissions to people one at a time, an organisation defines **roles** that correspond to job functions, grants permissions to roles, and assigns people to roles. When someone joins, moves or leaves, administrators change role assignments, not thousands of individual permissions. RBAC also gives auditors a vocabulary for one of their oldest controls: **separation of duties**.

This chapter develops RBAC from its standard definition (ANSI/INCITS 359): core RBAC, sessions, role hierarchies and static and dynamic separation of duty. It then turns to how RBAC is actually run — groups in identity providers, business and application roles, governance — and to its limits: role explosion, and the fact that separation of duties on *roles* is not separation of duties on *transactions*. Lab 10 implements the model with tests, including the limitation.

## Learning objectives

After studying this chapter you will be able to:

1. Define users, roles, permissions, user and permission assignment, and sessions, and explain default deny in RBAC.
2. Explain role hierarchies and how inheritance interacts with constraints.
3. Distinguish static from dynamic separation of duty, and both from object-level separation of duties.
4. Map identity-provider groups to application roles safely.
5. Design an enterprise role model (business and application roles) and recognise role explosion and role creep.
6. Decide when RBAC is sufficient and when attributes or relationships are needed.

## 22.1 Why

### 22.1.1 Historical background

Operating systems had groups long before RBAC had a name, but groups collect *users*; nothing says what a group may do or forbids conflicting memberships. In 1992 David Ferraiolo and Richard Kuhn of NIST described role-based access control for commercial and civilian systems, where access follows job function rather than clearance or ownership. Sandhu and colleagues generalised it in the RBAC96 family of models, and the strands were unified as the NIST RBAC model, published as the American National Standard ANSI INCITS 359-2004 and revised as INCITS 359-2012. The standard is organised in four components: **Core RBAC**, **Hierarchical RBAC**, **Static Separation of Duty (SSD)** and **Dynamic Separation of Duty (DSD)** relations.

RBAC became the backbone of enterprise directories (groups), databases (`GRANT role TO user`), ERP systems, cloud platforms (Kubernetes `Role` and `RoleBinding`; cloud IAM roles) and identity governance products. Its popularity also exposed its weaknesses: organisations with thousands of roles, roles that encode resources ("approver-branch-12"), and auditors discovering that the roles which looked separate on paper were held by the same people.

### 22.1.2 Problems being solved

- **Administration at scale** — assign a person to a function once, not hundreds of permissions to each person.
- **Least privilege by job function** — a teller gets a teller's permissions and nothing else.
- **Separation of duties** — no single person can both initiate and approve, or both approve and audit.
- **Auditability** — "who can approve payments?" has an answer: the members of the approver role.
- **Joiner, mover, leaver** — changes of job change role assignments (Chapter 19).

## 22.2 Foundations

### 22.2.1 Where this sits

<!-- html-figure: ch22-where -->
<!-- static-only -->
![Figure 22.0 — Where role-based access control sits in the human identity lifecycle (CD-2)](../../diagrams/canonical/CD-2.svg)

Highlighted in the interactive edition: 6 Authorization; 12 Suspension; 13 Termination; Employee; HR system (C-12); IGA (C-11); Workforce IdP (C-01); SCIM services (C-37); Apps and SaaS; Policy decision (C-15).
<!-- /static-only -->

*Figure 22.0 — Where role-based access control sits in the human identity lifecycle (CD-2).*

Figure 22.0 highlights where roles are born, carried and used. Business roles are defined and assigned in the IGA platform C-11, driven by job data from the HR system C-12 and governed by approvals, separation-of-duty rules and access reviews (Chapters 19, 42). Application roles are realised as governed groups in the workforce IdP C-01, provisioned to SCIM-capable applications through C-37, and carried as group identifiers in ID and access tokens (Chapters 16, 19). Applications map those groups to their own roles and enforce them (AZ-04); for decisions that need more than a role — the initiator of *this* payment, the AAL of *this* session — the payments service asks the policy decision service C-15, which uses the role as one attribute among several (AZ-13; Chapters 23, 27). Privileged roles are not assigned standing at all: they are eligible assignments activated just in time through PAM C-13 (Chapter 43). Movers and leavers change roles through the same chain in reverse (lifecycle steps 12–13; FS-08 in Chapter 19).

### 22.2.2 Before you read

- **Chapter 21** — the four-input request; RBAC answers it using only the subject's roles and the permission's (action, resource type).
- **Chapter 19** — provisioning and the joiner–mover–leaver process that maintains role assignments.
- **Chapter 2, Figure 2.1** — the AZ-13 payment approval scenario used again here.

### 22.2.3 Key terms

| Term | Meaning |
|---|---|
| Role | A named job function that bundles permissions |
| Permission | An approval to perform an operation on one or more objects (operation, object) |
| User assignment (UA) | The many-to-many relation between users and roles |
| Permission assignment (PA) | The many-to-many relation between permissions and roles |
| Session | A user's activation of a subset of their assigned roles |
| Role hierarchy | A partial order in which senior roles inherit the permissions of junior roles |
| SSD | Static separation of duty: constraints on which roles a user may be *assigned* together |
| DSD | Dynamic separation of duty: constraints on which roles a user may *activate* together in one session |
| Business role / application role | A role in the organisation's language (for example "payments operations analyst") versus a role an application understands |
| Role explosion | Growth of the role count because roles encode attributes such as location or resource |
| Role creep | Accumulation of roles over a career because movers keep old roles |

*Table 22.1 — RBAC terms.*

## 22.3 Mental models

### 22.3.1 A role is a job function, not a person or a resource

Roles describe what someone does ("approve payments"), not who they are ("Asha's role") and not what they act on ("approver for account 4711"). A role that names a resource is an access control list in disguise and leads directly to role explosion.

**Rule:** name roles after job functions; when the role name needs a resource or a location in it, the distinction belongs in an attribute or relationship instead.

### 22.3.2 Two administrative acts, two owners

RBAC separates *what a role may do* (permission assignment, owned by the application or resource owner) from *who holds the role* (user assignment, owned by the business and governed by IGA). Most RBAC failures are one owner doing the other's job: an application team assigning users directly, or a manager adding permissions to a role to help one person.

**Rule:** resource owners define roles and their permissions; the business assigns people to roles through governed processes; neither edits the other.

### 22.3.3 Separation of duty on roles is not separation of duty on transactions

SSD and DSD forbid holding or activating conflicting roles. They do not know which payment a person initiated. An employee who legitimately holds both initiator and approver roles (allowed in a small team with DSD) can initiate a payment on Monday and approve it on Tuesday in a different session. The regulatory control — "the approver is not the initiator *of this payment*" — needs the payment record.

**Rule:** enforce role-level separation of duty with SSD or DSD, and transaction-level separation of duty with a check that reads the transaction.

### 22.3.4 A group is a set of users; a role is a set of permissions bound to users

Directory groups are an implementation of user assignment, nothing more. Treating group *names* as roles, letting users create groups, or letting nested groups flow unchecked into applications turns the directory into an uncontrolled policy store.

**Rule:** map only governed groups, by immutable identifier, to application roles — never by display name.

## 22.4 Mechanics

### 22.4.1 Core RBAC

Core RBAC is a handful of sets and relations: USERS, ROLES, OPS (operations), OBS (objects), PRMS (permissions, each an operation on an object), UA ⊆ USERS × ROLES, PA ⊆ PRMS × ROLES, and SESSIONS. Each session belongs to one user and activates a subset of that user's roles. An access check asks whether any *active* role of the session holds the permission; if none does, the answer is deny. The standard also specifies administrative functions (add and delete users and roles, assign and deassign), supporting system functions (create session, add and drop active roles, check access) and review functions (assigned users of a role, assigned roles of a user) with optional advanced review of role, user and session permissions (`AssignUser`, `DeassignUser`, `CreateSession`, `AddActiveRole`, `CheckAccess`, `AssignedUsers` and so on).

Two details matter in practice. **Sessions and least privilege:** activating only the roles a task needs lets an administrator browse with a viewer role and elevate only when necessary — the conceptual ancestor of just-in-time elevation (Chapters 28 and 43). **Revocation:** when a role is deassigned while a session has it active, the standard leaves the outcome to the implementation — wait for the session to end, terminate it, or inactivate the role. Waiting leaves a live session with power it should no longer have, so for privileged roles an implementation should inactivate the role or end the session. Lab 10 inactivates the role in every active session and tests that the session loses the role's permissions at once.

### 22.4.2 Role hierarchies

A role hierarchy is a partial order: if `payments-supervisor` is senior to `payments-approver`, supervisors inherit every approver permission and are counted as members of the approver role. The standard distinguishes **general** hierarchies (any partial order, multiple inheritance) from **limited** hierarchies (a tree-like restriction: a role may have several immediate seniors but at most one immediate junior). Hierarchies remove duplication — every role inherits `employee` — but they also make permissions harder to see: an assignment's effective permissions are the union over the whole closure.

Figure 22.1 shows Enterprise One's payments-operations roles, used in Lab 10.

```mermaid
flowchart BT
    EMP["employee<br/>read intranet"]
    VIEW["payments-viewer<br/>read payment"]
    INIT["payments-initiator<br/>create payment"]
    APPR["payments-approver<br/>approve payment"]
    SUP["payments-supervisor"]
    AUD["auditor<br/>read audit-log"]
    VIEW --> EMP
    INIT --> VIEW
    APPR --> VIEW
    SUP --> APPR
    APPR -. "SSD: never both" .- AUD
    INIT -. "DSD: not in one session" .- APPR
```
<!-- html-figure: ch22-mmd-1 -->

*Figure 22.1 — The payments-operations role hierarchy of Lab 10 (arrows point from senior to junior role; seniors inherit). Dotted lines are separation-of-duty constraints: approver and auditor may never be assigned together (SSD, which also catches supervisors through inheritance); initiator and approver may be held together but not activated in one session (DSD).*

▲ **Attack point.** A hierarchy edit is a permission grant. Adding `ops-lead` as senior to `payments-approver` silently makes every ops lead an approver — and, if an ops lead is also an auditor, silently violates SSD. Lab 10 re-checks SSD whenever the hierarchy changes and leaves the hierarchy unchanged when the edit is refused.

### 22.4.3 Constraints: static and dynamic separation of duty

An **SSD** relation is a pair (role set, n): no user may be *assigned* n or more roles from the set, counting inherited roles. It is checked when roles are assigned and when the hierarchy changes. It matches controls like "approvers are never auditors". A **DSD** relation has the same shape but constrains roles *activated in one session*. It suits small teams where people must sometimes do both jobs, just not at once. Other constraints found in products and the literature include cardinality (at most two emergency administrators), prerequisite roles (only viewers may become approvers) and temporal constraints (Chapter 28).

Listing 22.1 shows Lab 10's activation function, which enforces DSD over the closure of the proposed active roles, and the AZ-13 check that adds what RBAC cannot express.

*Listing 22.1 — Role activation with dynamic separation of duty, and object-level separation of duty for approvals (excerpt of `labs/lab-10-rbac/src/rbac_lab.py`; Python 3.13; teaching code)*

```python
def activate(self, s: Session, role: str):
    if role not in self.authorized_roles(s.user):
        raise RbacError(f"{s.user} is not authorized for {role}")
    proposed = set().union(*(self.closure(r) for r in s.active | {role}))
    for c in self.dsd:
        if len(proposed & c.roles) >= c.n:
            raise RbacError(f"activating {role} violates dynamic separation of duty {c.name}")
    s.active.add(role)
```

```python
def may_approve(rbac: Rbac, s: Session, payment: dict) -> tuple[bool, str]:
    """AZ-13 core: RBAC permission plus the object-level SoD that RBAC cannot express. Payment comes from the record."""
    if not rbac.check_access(s, "approve", "payment"):
        return False, "no active role grants approve on payment"
    if payment["initiator"] == s.user:
        return False, "initiator may not approve own payment (object-level separation of duty)"
    return True, "permitted by role and object-level separation of duty"
```

### 22.4.4 Users, groups and the identity provider

In practice, user assignment is stored as directory or IdP **groups** and delivered to applications as a `groups` or `roles` claim in tokens (Chapters 13 and 16), or looked up at run time. Four rules keep this safe:

1. **Map by immutable identifier.** Group display names can be duplicated or renamed; Lab 10's `roles_from_groups()` maps only object identifiers listed in a governed mapping and ignores everything else.
2. **Allowlist, do not pass through.** Applications accept only the groups they have mapped. An unknown group grants nothing.
3. **Bound the claim.** Users in hundreds of groups produce oversized tokens; IdPs truncate or replace the list with a reference (behaviour is vendor-specific). Filter the claim per application or look groups up server side.
4. **Mind freshness.** A group claim is a snapshot taken at token issuance; removal takes effect only when the token expires or the session is re-evaluated (Chapter 40A).

Nested groups are convenient for administration and dangerous for review: a membership three levels deep is invisible in most consoles. Enterprise One allows nesting only inside IGA-managed business roles.

### 22.4.5 Static and dynamic RBAC

"Static" and "dynamic" are used in two senses. In the standard they qualify separation of duty (SSD and DSD above). In practice they also describe *how role membership is decided*: **static** membership is an explicit assignment recorded in UA; **dynamic** membership is computed from attributes ("everyone with department = payments and employment status = active is a payments-viewer"), as in rule-based or dynamic groups in IdPs. Dynamic membership reduces administrative work and stale assignments, at the price of moving the real policy into attribute rules — a step towards ABAC (Chapter 23) that must be governed like policy.

### 22.4.6 Enterprise RBAC

Large organisations use two tiers:

- **Application roles** are defined by each application in its own terms (`payments-approver` in the payments console; `ClusterRole` in Kubernetes).
- **Business roles** are defined by the organisation ("Payments Operations Analyst, Mumbai") and bundle application roles across systems. IGA (C-11) assigns business roles from HR data and requests, provisions the underlying groups (Chapter 19) and certifies them periodically (Chapter 42).

Roles are engineered **top-down** (from job descriptions and processes) or **bottom-up** by **role mining** (clustering existing permissions to propose roles). Bottom-up mining reproduces whatever excess access exists today; top-down design misses real work. Most programmes combine both and accept a residue of individually requested access, reviewed more often.

**RBAC limitations** follow directly from the model's four inputs: RBAC uses only the subject's roles and a permission's operation and object. It cannot see resource attributes (owner, amount, classification), context (time, device, AAL) or relationships (this customer's adviser). Encoding those in role names causes **role explosion**: 400 branches × 12 functions needs 4,800 roles if branch is in the role, 12 if branch is an attribute (Lab 10). The remedy is not more roles but combining RBAC with attributes and relationships at the PDP (Chapters 23–24).

## 22.5 End-to-end flows

### 22.5.1 From hire to approval: a complete walkthrough

A new payments analyst, Li, joins, approves payments, and later moves to treasury (lifecycle flows LF-01 and LF-02; decisions AZ-04 and AZ-13). Each step names the component that acts.

1. **Role assignment.** The HR system C-12 records the hire; the IGA platform C-11 assigns the business role *Payments Operations Analyst* by policy, because it is the birthright role for that job code (FS-01, Chapter 19). The business role contains the application roles `payments-initiator` and `payments-approver`; the team is small, so a dynamic separation-of-duty (DSD) rule, not a static one, governs the pair. C-11 checks the static rules (SSD) first — Li holds no auditor role — and records the assignment with its reason.
2. **Groups.** C-11 adds Li to the two governed groups in the workforce IdP C-01 that realise those application roles.
3. **Sign-in.** Li signs in to the payments operations console behind the access proxy C-19 (Chapter 16). The ID and access tokens carry the group identifiers; the console maps them, through a governed map from group identifiers to roles (Section 22.4.4; Lab 10's `roles_from_groups`).
4. **Session activation (DSD).** The console activates only `payments-initiator` for Li's initiating work. To approve, Li switches mode, which ends the initiator activation: the DSD rule allows holding both roles but never activating both in one session.
5. **Object-level decision.** When Li approves payment `pay-889`, the payments service calls the policy decision service C-15, which checks the approver role, the session's AAL and — reading the payment record — that Li is not its initiator (AZ-13; Chapter 21, Section 21.5.2). RBAC answered *what kind of user is Li*; the PDP answers *may Li approve this payment*.
6. **Move.** Li transfers to treasury (LF-02). C-12 records the change; C-11 removes the old business role and with it both groups, assigns the treasury role, and — because removal matters as much as addition — verifies the removal in its next reconciliation. C-01's next tokens no longer carry the payments groups; active sessions are re-evaluated on the change event (Chapter 40A).
7. **Review and records.** Every assignment, activation, decision and removal is logged; the quarterly access review shows Li's managers the roles Li holds with their reasons (Chapter 42), and the SoD catalogue reports violations weekly (Section 22.8.1).

**Failure branch — a well-meant hierarchy edit.** To simplify administration, an administrator adds `ops-lead` as senior to `payments-approver` (the edit the attack point in Section 22.4.2 warns about) — but two operations leads also hold `auditor` for a quarterly control review, and an SSD rule forbids auditor and approver together. Without a check, the edit would silently give those two auditors approval rights: effective permissions changed for people nobody reassigned. Lab 10 re-checks every existing assignment against SSD when a hierarchy edge is added, refuses the edit, and leaves the hierarchy unchanged (Section 22.4.2; Lab 10, `add_inheritance`). In production, IGA must run the same check on role-model changes, and the access review shows effective (inherited) roles, not only direct ones — otherwise reviewers approve what they can see while the hierarchy grants what they cannot.

### 22.5.2 Comparing separation-of-duty controls

Figure 22.2 compares four levels of separation-of-duty control against six situations auditors ask about.

<!-- html-figure: ch22-sod -->
<!-- static-only -->
*Figure 22.2 — Separation-of-duty controls compared: none, static (SSD), dynamic (DSD), and DSD plus object-level checks at the PDP. Interactive in the HTML edition.*

| Situation | No SoD | SSD | DSD | DSD + object-level at PDP |
|---|---|---|---|---|
| Auditor is also an approver | Allowed | Blocked | Allowed | Blocked (SSD kept for this pair) |
| Initiate and approve in one session | Allowed | Blocked (if both roles conflict) | Blocked | Blocked |
| Initiate Monday, approve own payment Tuesday | Allowed | Blocked only if no one may hold both | Allowed | Blocked |
| Hierarchy edit makes an auditor an approver | Allowed | Blocked if re-checked | Allowed | Blocked |
| Two colleagues collude | Allowed | Not addressed | Not addressed | Limited: detection, four-eyes above threshold |
| Only one approver on duty (emergency) | Allowed | Blocked (needs break-glass) | Allowed with DSD | Break-glass role with extra logging |
<!-- /static-only -->

## 22.6 Failure modes

### 22.6.1 Operational failure modes

| Failure | Why it happens | Effect | Mitigation |
|---|---|---|---|
| Role explosion | Roles encode branch, product or resource | Thousands of roles nobody can review | Attributes for scope; roles for function only |
| Role creep | Movers keep previous roles | Toxic combinations, excess access | Mover recertification (LF-02); time-limited assignments |
| Stale group claims | Long-lived tokens or sessions | Removed users keep access | Short tokens, session re-evaluation on change events |
| Claim overflow | Users in many groups | Truncated claims, failed logins, or missing roles | Filter groups per app; server-side lookup |
| Orphan roles | Applications retired, roles left | Unknown access paths, noise in reviews | Role ownership, usage telemetry, expiry |
| SoD drift | Hierarchy or role-content edits | Violations no one notices | Re-check SSD on every change; periodic SoD report |
| Break-glass abuse | Emergency role used routinely | Controls bypassed | Alert on every use; time limit; post-use review |

*Table 22.2 — Operational failure modes of RBAC.*

### 22.6.2 Common mistakes

- Checking `role == "admin"` in code instead of checking a permission; every new role then needs code changes.
- Roles that name resources or locations.
- Mapping groups by display name, or accepting any group in the token.
- Treating role-level SoD as transaction-level SoD.
- Granting a permission to a role "temporarily" for one person.
- Self-service group creation in the same directory that feeds application roles.
- Forgetting that the right to assign roles is itself privileged and needs its own RBAC and SoD.

## 22.7 Trade-offs

### 22.7.1 Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| Role granularity | Few broad roles · many narrow roles | Broad for stable job functions; narrow only for sensitive operations | Over-privilege · administration and review effort |
| Scope (branch, tenant, product) | In the role name · as an attribute | Attribute whenever the scope has more than a handful of values | ABAC needed in the PDP |
| Where roles live | IdP groups in tokens · application database · IGA + PDP lookup | Tokens for coarse, stable roles; PDP lookup for sensitive or volatile ones | Freshness · integration effort |
| Hierarchy | Flat · general hierarchy | Hierarchy for shared baselines (employee, viewer); keep it shallow | Hidden effective permissions |
| SoD | SSD · DSD · object-level | SSD for auditor/approver; DSD for small teams; object-level for every four-eyes control on transactions | Staffing flexibility · PDP check per transaction |
| Membership | Static assignment · dynamic (attribute rule) | Dynamic for broad baselines; static and approved for privileged roles | Rules become policy to govern |

*Table 22.3 — RBAC design decisions.*

### 22.7.2 Comparison with alternatives

ACLs are exact per object and unmanageable across an organisation. ABAC (Chapter 23) handles scope, context and resource attributes without new roles, but its policies are harder to review for "who can do X". ReBAC (Chapter 24) handles ownership, sharing and hierarchies of resources. RBAC remains the right model for job functions and the easiest for auditors; modern designs use roles as *one attribute* of the subject inside an ABAC or ReBAC policy.

### 22.7.3 When not to use it

**RBAC is not obsolete.** This is the misconception the chapter most needs to correct. Most entitlements in an enterprise are still best expressed as roles: they follow job functions that HR already records, they can be reviewed by a manager who understands the job, and an auditor can answer "who can approve payments?" by listing role members — a question that attribute and relationship policies make hard to answer (Section 22.7.2). Enterprise One's workforce access (AZ-04) is role-based and will remain so; ABAC and ReBAC are added where roles run out, and roles stay as an attribute inside those policies.

**Where roles run out — use something else:**

- **Ownership and sharing of individual objects.** "The customer who owns this account" or "the adviser this customer invited" is not a role; a role per account is role explosion. Use relationships (ReBAC, Chapter 24) or an owner attribute (Chapter 23).
- **Scope with many values.** `teller-branch-0412` multiplied by hundreds of branches is a naming scheme, not a model. Keep the role (`teller`) and express the branch as an attribute checked by the PDP (Table 22.3).
- **Context.** Device posture, time, network zone, authentication strength and risk change per request; roles do not. Use ABAC conditions (Chapter 23) for "only from a managed device" or "AAL3 above 25,000 EUR".
- **Transaction-level separation of duties.** SSD and DSD constrain role assignments and sessions; they cannot see that *this* payment was initiated by *this* approver yesterday. Use an object-level check at the PDP (Figure 22.2, last column).
- **Dynamic membership for privileged roles.** Attribute-driven ("everyone in department X") membership is fine for baselines and dangerous for privilege: a data error grants administration silently. Privileged roles are assigned explicitly, approved, and activated just in time (Section 22.8.1).
- **Deep hierarchies.** Each level hides effective permissions from reviewers and lets one edit propagate privilege widely (Section 22.5.1, failure branch). Keep hierarchies shallow.

## 22.8 Production reality

### 22.8.1 Architecture at Enterprise One

- **AZ-04 workforce entitlements.** Business roles in IGA (C-11), sourced from HR (C-12); application roles as governed Entra ID groups (C-01); applications map group object identifiers to roles.
- **Privileged roles** are never standing: they are eligible assignments activated just in time through PAM (C-13, Chapter 43).
- **AZ-13 payment approval** uses RBAC for the approver role, DSD inside the operations console, and C-15 for object-level SoD and AAL; it fails closed (AP-07).
- **SoD catalogue.** Every SSD and DSD rule has an owner and a control reference; violations are reported weekly to risk.

### 22.8.2 Operations and monitoring

Track roles per user (distribution and outliers), roles with no use in 90 days, permissions granted but never exercised (from decision logs), SoD violations detected and resolved, certification completion and revocation rates, break-glass activations, and the time from HR leaver event to removal of the last group membership.

## 22.9 Security

| Category | Content |
|---|---|
| Assets | Role definitions, assignments, group memberships, SoD rules |
| Threat actors | Insiders accumulating access; administrators abusing assignment rights; attackers with directory write access |
| Entry points | IGA requests, directory and group administration, hierarchy edits, token group claims, application role tables |
| Trust boundaries | TB-2W (workforce identity plane), TB-8 (privileged administration) |
| Attack scenarios | Self-assignment by an administrator (Elevation of privilege); group named like a privileged group (Spoofing); hierarchy edit granting approver rights (Elevation); stale group claim after leaving (Elevation); initiator approving own payment (Repudiation / fraud) |
| Preventive controls | SoD on assignment rights; immutable-ID mapping; SSD re-check on hierarchy changes; object-level SoD at the PDP; JIT for privileged roles |
| Detective controls | Alerts on privileged group changes; SoD reports; unused-access analytics |
| Recovery | Remove assignments and sessions; recertify affected roles; review decisions made under the excess access |

*Table 22.4 — RBAC threat model.*

## 22.10 Practice

### 22.10.1 Practical implementation: Lab 10

Lab 10 (`labs/lab-10-rbac/`) implements core RBAC with sessions, a general role hierarchy with cycle detection, SSD checked on assignment and on hierarchy changes, DSD on activation, revocation that reaches live sessions, refused hierarchy edits that leave no trace, a governed group-to-role mapping and the object-level approval check. Its 14 tests include the limitation of Section 22.3.3: pure RBAC permits Li to approve her own payment in a later session; `may_approve()` refuses it. The RBAC engine is a teaching implementation of the INCITS 359 model. Run `make test`.

### 22.10.2 Exercises

1. Add a cardinality constraint (at most two users in `payments-supervisor`) to Lab 10 and test it.
2. Add a prerequisite-role constraint: only users authorized for `payments-viewer` may be assigned `payments-approver`.
3. Model 400 branches with branch as an attribute and write the policy that replaces 4,800 roles.
4. Write the review query "who can approve payments, and through which assignment or inheritance path?".
5. Design a break-glass role for AZ-13 with time limit, alerting and post-use review.

### 22.10.3 Investigation

In January 2008 Société Générale disclosed a loss of about 4.9 billion euros from unauthorised positions built by a trader, Jérôme Kerviel, who had previously worked in the bank's middle office and, according to the bank's reports, used his knowledge of control timing — closing fictitious positions just before controls would flag them and replacing them with new ones. In July 2008 the French banking regulator, the Commission bancaire, reprimanded the bank and fined it 4 million euros for internal-control failings. Using the bank's published reports and press coverage, analyse: which separation-of-duty principle the move from middle to front office strained; why role-level SoD would not have caught the scheme; which object-level controls (on trades, confirmations and limits) were needed; and how decision and audit evidence should be designed so that cancelled-and-replaced transactions are visible as a pattern.

### 22.10.4 Architecture challenge

Enterprise One's retail network has 400 branches, 12 job functions and frequent temporary cover between nearby branches. Today it has 5,300 roles. Design the replacement: which distinctions stay as roles, which become attributes or relationships, how temporary cover is granted and expires, how SoD is preserved, how the migration avoids a period in which either too much or too little access is granted, and what evidence auditors will receive.

### 22.10.5 Review questions

1. What are the four components of the ANSI RBAC standard?
2. The standard lets an implementation choose what deassignment does to active sessions. Which choice should a privileged role use, and why?
3. How do inherited roles interact with SSD, and why must SSD be re-checked on hierarchy changes?
4. Give a control that SSD enforces and one only DSD can provide.
5. Why can RBAC not enforce "the approver is not the initiator of this payment"?
6. What are the risks of mapping IdP group names to application roles?

## Key takeaways

- Roles are job functions bundling permissions; users get roles, never permissions directly.
- Hierarchies remove duplication but hide effective permissions; every hierarchy edit is a grant.
- SSD constrains assignment, DSD constrains activation; neither constrains a transaction.
- Map only governed groups by immutable ID; group claims are snapshots.
- When roles need resources or locations in their names, add attributes or relationships rather than roles.

## Further reading

- D. Ferraiolo, R. Sandhu, S. Gavrila, D. R. Kuhn, R. Chandramouli, *Proposed NIST standard for role-based access control*, ACM TISSEC 4(3), 2001 — the model behind ANSI INCITS 359.
- R. Sandhu et al., *Role-Based Access Control Models*, IEEE Computer, 1996 — RBAC96.
- NIST RBAC project pages (csrc.nist.gov) — history and economic studies of RBAC.

## Official references

- ANSI INCITS 359-2004, *Information Technology — Role Based Access Control*; revised as INCITS 359-2012 [INCITS-359].
- D. Ferraiolo, D. R. Kuhn, *Role-Based Access Controls*, 15th National Computer Security Conference, 1992 [Ferraiolo1992RBAC].
- Société Générale, reports of the Special Committee of the Board and General Inspection on the 2008 trading loss, 2008 [SOCGEN-2008].
