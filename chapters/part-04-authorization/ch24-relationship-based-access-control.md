---
chapter: "24"
title: "Relationship-Based Access Control"
part: "IV"
status: COMPLETE
version: 0.2.2
standards_checked: 2026-11-23
depth: Focused
omitted_template_sections:
  - "Zanzibar-style engines compared with OPA and Cedar: Chapter 26"
  - "Delegation, consent and time-bound grants in depth: Chapter 28"
  - "Partner and tenant-scoped administration (AZ-10): Chapter 48"
enterprise_one_elements: [C-16, C-15, C-03, AP-06, AP-07, AZ-03, AZ-10, C-18, C-38, C-29]
labs: ["12"]
code: [labs/lab-12-rebac-openfga/model/model.fga, labs/lab-12-rebac-openfga/src/zookie_model.py]
independent_review: "passed 2026-11-23"
structure: ten-part
editorial_rules: 2026-11-23
revision_note: "0.2.0 retrofits the editorial rules of 2026-11-23 (Section 24.2.1 Where this sits with Figure 24.0 (CD-5); Section 24.5.2 rewritten as a numbered walkthrough of share, check and revoke (AZ-03) with a new-enemy failure branch; Section 24.7.3 When not to use it; Foundations subsections renumbered; 0.1.1 archived in archive/ch24-v0.1.1-rules/)"
---

# Chapter 24 — Relationship-Based Access Control

## Chapter overview

Many authorization questions are about relationships. May Ravi see this statement? Yes, because the statement belongs to an account whose owner shared it with her household, and Ravi is a member of that household. May Kim open this contract? Yes, because she can view the folder that contains it. Neither question is about a role or an attribute of Ravi or Kim alone; both are about paths in a graph of users, groups and objects.

Relationship-based access control (ReBAC) makes those relationships the policy. It became an industrial discipline when Google described **Zanzibar**, its global authorization system, in 2019; open-source engines such as OpenFGA and SpiceDB followed. This chapter covers relationship graphs and tuples, hierarchical authorization, how a check is evaluated by walking the graph, the Zanzibar architecture, consistency models and the "new enemy" problem, and how relationship authorization is scaled. Lab 12 builds Enterprise One's sharing model in the real OpenFGA engine and demonstrates snapshot consistency with a small teaching model.

## Learning objectives

After studying this chapter you will be able to:

1. Model ownership, membership, sharing and hierarchy as relationship tuples and rewrite rules.
2. Evaluate a check by hand by traversing a relationship graph, including exclusion and inheritance.
3. Explain the Zanzibar architecture: tuples, namespace configuration, check, expand, read, write and watch.
4. Explain the new-enemy problem and how consistency tokens (zookies, ZedTokens) prevent it.
5. Use reverse queries (which objects, which users) and know their cost.
6. Decide when ReBAC is the right model and how to combine it with ABAC conditions.

## 24.1 Why

### 24.1.1 Historical background

Social networks made relationships the obvious basis of access ("friends of friends may see this photo"), and researchers formalised relationship-based access control in the early 2010s (Fong's ReBAC model, ACM CODASPY 2011). File systems had always had a hierarchy — a folder's permissions flow to its contents — and collaboration products added sharing with individuals, groups and "anyone in the organisation".

In 2019 Google published *Zanzibar: Google's Consistent, Global Authorization System* at USENIX ATC. It described one service storing access-control relationships for hundreds of Google services — including Calendar, Cloud, Drive, Maps, Photos and YouTube — that "scales to trillions of access control lists and millions of authorization requests per second", with 95th-percentile latency below 10 milliseconds and availability above 99.999% over three years of production use. The paper's contributions were a uniform data model (relation tuples), a configuration language for deriving relations, and an answer to consistency at global scale. Open-source systems inspired by it followed, notably **OpenFGA** (developed by a group of Okta employees and the foundation of the Auth0 FGA service; CNCF Sandbox from September 2022 and Incubating since November 2025) and **SpiceDB** (AuthZed).

### 24.1.2 Problems being solved

- **Sharing** — owners grant access to individuals or groups, per object, and revoke it.
- **Hierarchies** — folders, projects, organisations, accounts and their sub-objects inherit permissions.
- **Groups of groups** — nested membership without flattening into millions of entries.
- **Reverse questions** — "what can this user see?" and "who can see this?" for listings and reviews.
- **One authorization service for many applications** — consistent semantics instead of each product inventing ACLs.

## 24.2 Foundations

### 24.2.1 Where this sits

<!-- html-figure: ch24-where -->
<!-- static-only -->
![Figure 24.0 — Where relationship-based access control sits in the authorization architecture (CD-5)](../../diagrams/canonical/CD-5.svg)

Highlighted in the interactive edition: ReBAC store (C-16); Policy decision (C-15); Service; Authorization server (C-03); Caller; API gateway (C-18); Decision log (C-38).
<!-- /static-only -->

*Figure 24.0 — Where relationship-based access control sits in the authorization architecture (CD-5).*

Figure 24.0 highlights the relationship store at the side of the decision architecture. The ReBAC store C-16 (OpenFGA) holds relationship tuples — owner, household member, delegate, blocked, folder parent — written by the services that own each fact: accounts, sharing (with consent records, Chapter 28), fraud and documents (Section 24.8.1). Services ask C-16 *check*, *list objects* and *list users* questions for sharing (AZ-03) and partner delegated administration (AZ-10, Chapter 48), and ask the policy decision service C-15 for attribute rules such as AAL, risk and amount (Chapter 23); for some decisions C-15 calls C-16 as a policy information point (Chapter 27). What arrives at the service is the customer's access token from C-03 via the API gateway C-18 (Chapters 13–14): the token says who is asking; C-16 says how that person is related to this account. Consistency matters after every change: Zanzibar-style engines return a consistency token on writes, while OpenFGA — Enterprise One's engine — offers a higher-consistency mode that bypasses its cache, which services use where a stale permit would be harmful (Section 24.4.6). Decisions and relationship writes are logged through C-38. Chapter 26 compares the engines and Chapter 28 the delegation designs built on them.

### 24.2.2 Before you read

- **Chapter 21** — the four-input request; ReBAC answers it from stored relationships.
- **Chapter 22** — group membership is the simplest relationship; RBAC roles can be modelled as relations.
- **Chapter 23** — conditions over attributes, which ReBAC engines add as caveats or conditions.

### 24.2.3 Key terms

| Term | Meaning |
|---|---|
| Relation tuple | A stored fact `object#relation@subject`, for example `account:a-100#owner@user:asha` |
| Userset | A set of subjects defined by another relation: `household:h-7#member` |
| Authorization model / namespace configuration | Types, relations and rewrite rules that derive relations from stored tuples |
| Rewrite rule | How a relation is computed: direct tuples, another relation on the same object, or a relation on a related object (tuple-to-userset) |
| Check | "Does subject S have relation R on object O?" |
| Expand / ListUsers | "Which subjects have R on O?" |
| ListObjects / LookupResources | "Which objects of type T does S have R on?" |
| Condition (caveat) | An attribute expression attached to a tuple or relation, evaluated at check time with context |
| Consistency token | Zookie (Zanzibar), ZedToken (SpiceDB): a snapshot position that later reads must not precede |
| New enemy problem | A removed user sees content created after their removal because a check used an older snapshot |

*Table 24.1 — ReBAC terms.*

## 24.3 Mental models

### 24.3.1 Permissions are paths in a graph

Every permitted check corresponds to a path from the subject to the object through stored tuples, following the model's rewrite rules. Asking "why does Ravi have access?" means finding the path; revoking access means cutting every path, not one edge.

**Rule:** explain and revoke access by paths — review the graph, not individual tuples.

### 24.3.2 Data plus model, never one without the other

A tuple means nothing without the model that interprets it (`delegate` might grant view or transfer), and the model means nothing without tuples. Changing the model re-interprets every stored tuple at once.

**Rule:** version and test the model like code, and treat model changes as mass permission changes.

### 24.3.3 Relationships for structure, conditions for circumstances

Ownership, membership, sharing and containment are relationships; amounts, time windows, device posture and authentication strength are attributes. Squeezing attributes into tuples (a tuple per day of validity) or relationships into attributes (a list of advisers on every account) produces stale, unmanageable data.

**Rule:** store structure as tuples; express circumstances as conditions evaluated with request context, or in the ABAC layer.

### 24.3.4 Order matters: a check must see every change that preceded the content

If an ACL change and a content change happen in that order, every later check of that content must see the ACL change. A replica that serves an older snapshot lets a removed user see new content.

**Rule:** carry a consistency token from content writes into later checks wherever a stale "permit" would be harmful.

## 24.4 Mechanics

### 24.4.1 Relationship graphs and tuples

A ReBAC store holds tuples. In OpenFGA's notation each tuple has a user, a relation and an object: `user:asha` is `owner` of `account:a-100`; `household:h-7#member` is `delegate` of `account:a-100` (a userset: every member of the household); `account:a-100` is `account` of `statement:s-2026-10` (an object-to-object link). Figure 24.1 draws Lab 12's data as a graph.

```mermaid
flowchart LR
    ASHA["user:asha"] -- "owner" --> A100["account:a-100"]
    RAVI["user:ravi"] -- "member" --> H7["household:h-7"]
    H7 -- "#member is delegate" --> A100
    MEI["user:mei"] -- "delegate, condition not_expired" --> A100
    A100 -- "account of" --> S1["statement:s-2026-10"]
    LI["user:li"] -- "owner" --> LOANS["folder:loans"]
    LOANS -- "parent of" --> L26["folder:loans-2026"]
    KIM["user:kim"] -- "viewer" --> L26
    L26 -- "parent of" --> DOC["document:contract-889"]
```
<!-- html-figure: ch24-mmd-1 -->

*Figure 24.1 — Lab 12's relationship graph. Ravi reaches the statement through his household; Mei through a time-bound delegation; Kim reaches the contract through its parent folder, on which she is a viewer, but not the folder above that.*

### 24.4.2 Object relationships and hierarchical authorization

The model turns tuples into permissions with three kinds of rewrite, which Zanzibar's paper calls *this* (direct tuples), *computed userset* (another relation on the same object) and *tuple-to-userset* (a relation on a related object) (paper §2.3.1). Hierarchical authorization is tuple-to-userset applied recursively: `viewer from parent` makes every viewer of a folder a viewer of its subfolders and documents. Set operators combine relations: union (`or`), intersection (`and`) and exclusion (`but not`). Listing 24.1 is Lab 12's account type.

*Listing 24.1 — The account type in Lab 12's authorization model (excerpt of `labs/lab-12-rebac-openfga/model/model.fga`; OpenFGA schema 1.1; teaching model)*

```text
type account
  relations
    define owner: [user]
    define household: [household]
    # The owner shares read access with a person or a whole household; adviser grants expire.
    define delegate: [user, user with not_expired, household#member]
    define blocked: [user]
    define viewer: (owner or delegate) but not blocked
    define can_view_statements: viewer
    define can_transfer: owner but not blocked
    define can_share: owner
```

The type restrictions in brackets constrain what may be written: a `delegate` may be a user, a user with the `not_expired` condition, or the member set of a household — nothing else. The `not_expired` condition (a CEL expression over a grant time and duration, defined in the same model) makes the adviser's access lapse after 30 days without anyone deleting a tuple.

▲ **Attack point.** Exclusion (`but not blocked`) and intersection are where engines and models most often go wrong: they require proving a negative across the whole graph. The OpenFGA vulnerability examined in Section 24.10.3 affected exactly models with exclusion or intersection.

### 24.4.3 Graph-based permission evaluation

A **check** expands the requested relation through the rewrite rules and searches for a path. For "may Ravi view statement s-2026-10": `can_view` on a statement is `can_view_statements from account`, so the engine reads the statement's `account` tuples (a-100) and evaluates `can_view_statements` there; that is `viewer`, which is `(owner or delegate) but not blocked`; `owner` has no tuple for Ravi; `delegate` includes `household:h-7#member`, so the engine checks whether Ravi is a member of h-7 — he is; finally it confirms that Ravi is not in `blocked`. Engines evaluate branches concurrently, stop at the first sufficient path for unions, and bound recursion depth (Figure 24.2 steps through it).

The reverse queries are harder. **ListObjects** (OpenFGA) or **LookupResources** (SpiceDB) must find every object reachable from a subject; **ListUsers** or **Expand** must find every subject that reaches an object. Their cost grows with the graph; production systems paginate them, bound them, or precompute indexes for the hot ones (Zanzibar's Leopard index for deeply nested group membership; §3.2.4). Lab 12's ListUsers test shows why reverse queries matter for reviews: "who can view account a-100?" returns Ravi, who has no tuple on the account at all.

### 24.4.4 Zanzibar architecture

The paper describes a service that clients call with five operations: **read** tuples, **write** tuples (with optimistic concurrency), **watch** a change stream, **check** a relation and **expand** a relation into its effective userset tree. Namespace configurations hold the rewrite rules for each object type. Tuples are stored in Google's Spanner database, whose externally consistent timestamps give every write a global order; checks are evaluated at a snapshot timestamp. Serving relies heavily on caching and request deduplication for hot objects, and on the Leopard index for deeply nested groups (API §2.4, Spanner storage §3.1, caching and lock table §3.2.5).

Open-source engines reproduce the model and API, not Google's infrastructure. OpenFGA stores tuples in PostgreSQL or MySQL, with SQLite in beta (and memory for development only) and exposes Check, BatchCheck, ListObjects, ListUsers, Expand, Read, Write and ReadChanges; SpiceDB offers similar operations with a schema language of definitions, relations and permissions, and caveats for conditions.

### 24.4.5 Tuple-based authorization in practice

Tuples must be written when the business fact changes — an account opened, a household member added, a share granted — usually by the owning service in the same workflow, sometimes through an outbox or change-data-capture pipeline so that the tuple write cannot be lost. Two disciplines keep the store trustworthy:

- **One writer per relation.** The accounts service writes `owner`; the sharing service writes `delegate`; the fraud service writes `blocked`. Nobody else can.
- **Reconciliation.** Periodically compare tuples with the systems of record (Chapter 19's reconciliation applied to relationships) and alert on drift.

### 24.4.6 Consistency models

The **new enemy problem** (Zanzibar §2.2) has two forms: a user removed from an ACL sees content added *after* the removal, because the check used a snapshot from before the removal; or content's ACL is changed and the old ACL is applied to new content. Zanzibar's answer is the **zookie**: when content is modified, the client obtains a token encoding the current snapshot and stores it with the content; later checks pass the zookie, and the server evaluates at a snapshot at least that fresh.

Open-source engines expose the trade-off directly. SpiceDB requests choose `minimize_latency`, `at_least_as_fresh` (with a ZedToken), `at_exact_snapshot` or `fully_consistent`; OpenFGA requests choose `MINIMIZE_LATENCY` (the default, allowing cached results) or `HIGHER_CONSISTENCY`. Lab 12's teaching model shows the failure and the fix: a replica at revision 1 lets the removed user see a document created at revision 2; the document's token refuses that replica.

### 24.4.7 Scaling relationship-based access control

Scale comes from four techniques: **caching** of sub-results (with the consistency caveats above), **denormalised indexes** for deep groups and hot reverse queries, **batching** (BatchCheck for a page of results), and **model design** — shallow hierarchies, bounded recursion, avoiding wildcards and exclusions on hot paths. Listing pages are the classic trap: filtering a 10,000-row search result by calling Check 10,000 times is slow; calling ListObjects over a huge graph is slower. The usual answers are to search within a pre-filtered set (tenant, folder), to batch checks for the visible page only, or to maintain a search index that carries access-control data refreshed from the tuple change stream.

## 24.5 End-to-end flows

### 24.5.1 Checking a shared statement

Figure 24.2 steps through the check of Section 24.4.3 and, in a second mode, the adviser's check after the delegation has expired.

<!-- html-figure: ch24-check -->
<!-- static-only -->
*Figure 24.2 — Evaluating `check(user:ravi, can_view, statement:s-2026-10)` by graph traversal, and the adviser's expired grant. Interactive in the HTML edition.*

| Step | Household member (permit) | Adviser after 30 days (deny) |
|---|---|---|
| 1 | Statements service asks: can Ravi `can_view` s-2026-10? | Can Mei `can_view_statements` on a-100, with `current_time` in context? |
| 2 | Rewrite: `can_view_statements from account` → read `statement:s-2026-10#account` = a-100 | Rewrite: `viewer` = `(owner or delegate) but not blocked` |
| 3 | `viewer` on a-100: owner? no tuple for Ravi | `delegate@user:mei` tuple found, with condition `not_expired` |
| 4 | delegate: `household:h-7#member` → is Ravi a member of h-7? yes | Evaluate condition: `current_time < grant_time + 720h` → false |
| 5 | `blocked` contains Ravi? no → permit | No other path → deny |
<!-- /static-only -->

### 24.5.2 Sharing and revoking at Enterprise One (AZ-03): a complete walkthrough

Asha shares account `a-100` with her financial adviser Mei for 30 days, Mei reads a statement, and Asha revokes the share. Each step names the component that acts and what it records.

1. **Share request.** Asha opens the mobile app, signed in with her passkey (Chapter 14, FS-04), and chooses *Share with my adviser*. The app calls the sharing service with her access token; the API gateway C-18 admits the call (AZ-01).
2. **May she share?** The sharing service asks the ReBAC store C-16 `check(user:asha, can_share, account:a-100)`. `can_share` is derived from `owner`, and the accounts service — the only writer of ownership — wrote `account:a-100#owner@user:asha` when the account was opened. Permit.
3. **Consent and tuple.** The sharing service records Asha's consent — who, what, for how long — as the authoritative grant record (Chapter 28), then writes `account:a-100#delegate@user:mei` with the condition `not_expired` and the grant time as its context.
4. **Mei's request.** Mei, signed in as a customer-plane user with an adviser profile, asks the statements service for statement `s-2026-10`. The service asks C-16 `check(user:mei, can_view, statement:s-2026-10)` with `current_time` in the request context. C-16 rewrites `can_view` through the statement's `account` relation to `a-100`, finds the `delegate` tuple, evaluates `not_expired` — true on day 12 — checks that Mei is not in `blocked`, and permits (Figure 24.2 shows the traversal).
5. **Attribute rules.** Downloading a full statement also requires an AAL2 session and a risk score below the threshold, which the statements service asks of the policy decision service C-15 (AZ-02; Chapter 23). Relationship and attribute decisions are combined in the service: both must permit (Section 24.8.1).
6. **Revocation.** On day 20 Asha revokes the share. The sharing service deletes the tuple, records the revocation time, and ends the consent record.
7. **After revocation.** Mei asks for a statement generated on day 21. Because statements on shared accounts are a path where a stale permit is harmful, the statements service sends these checks with OpenFGA's `HIGHER_CONSISTENCY` preference, so C-16 skips its cache and reads current tuples; the check cannot be answered from a result computed before the deletion. Deny. (A Zanzibar-style engine would achieve the same with the consistency token returned by the delete, stored with the revocation record — the design Lab 12's teaching model tests.)
8. **Records.** The consent record, every tuple write and delete with its time, and every check with its consistency preference with its result go through the logging pipeline C-38. Asha's *Who can see my account* page, fed by `ListUsers`, now shows nobody but her (Section 24.8.1).

**Failure branch — the new enemy.** Suppose step 7 is implemented with the default `MINIMIZE_LATENCY` and no token. C-16 answers from a cached sub-result computed on day 19, before the revocation, and permits: Mei, removed from the account, sees a statement created *after* her removal — the first form of the new-enemy problem (Section 24.4.6; Zanzibar §2.2). Nothing errors and nothing is logged as unusual: the check returned a well-formed permit. Lab 12's consistency-token model makes the failure testable. The fix is a consistency design for the paths where staleness is harmful — on OpenFGA, `HIGHER_CONSISTENCY` for checks on shared accounts and for content created after a sharing change, at the cost of database load; on token-based engines, the token from every ACL change carried into later checks. The fraud service's `blocked` relation, which overrides every path through exclusion, carries the same requirement: a fraud hold that a cache can ignore for minutes is not a hold.

## 24.6 Failure modes

### 24.6.1 Operational failure modes

| Failure | Why it happens | Effect | Mitigation |
|---|---|---|---|
| Tuple drift | Service writes business data but tuple write fails | Owners lose access, or removed users keep it | Outbox pattern; reconciliation against systems of record |
| Stale reads | Replicas and caches serve old snapshots | New-enemy exposure; revoked shares still work briefly | Consistency tokens on sensitive paths; higher-consistency mode after revocation |
| Slow reverse queries | ListObjects over large graphs | Timeouts on listing pages | Pre-filter, paginate, batch checks, search index with ACL data |
| Deep or cyclic graphs | Nested groups, folder trees | Latency, recursion limits | Depth limits, flattening indexes, model review |
| Model change regressions | Rewrite rule edited | Mass permission change | Model tests (Lab 12), shadow evaluation before rollout |
| Store outage | Central relationship service down | All sharing checks fail | Regional replicas; fail closed for writes; explicit degraded mode for reads |

*Table 24.2 — Operational failure modes of ReBAC.*

### 24.6.2 Common mistakes

- Modelling time limits, amounts or device posture as tuples.
- Letting several services write the same relation.
- Revoking by deleting one tuple when other paths still grant access.
- Ignoring consistency because "replication is fast".
- Using wildcards (`user:*`, public access) on relations that also grant write.
- Filtering large result sets with one check per row.
- Shipping model changes without tests that cover exclusion and inheritance.

## 24.7 Trade-offs

### 24.7.1 Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| Model | ReBAC · ABAC · RBAC | ReBAC for sharing, ownership chains and hierarchies; ABAC for circumstances; RBAC for job functions | Operating a relationship store |
| Engine | OpenFGA · SpiceDB · managed service · in-house | Open-source engine unless scale or integration demands otherwise | Engine-specific schema and operations |
| Conditions | Engine conditions or caveats · separate ABAC check | Engine conditions for simple per-tuple limits (expiry); ABAC for request context such as AAL and device | Two places to look for the policy |
| Consistency | Minimize latency · token-based · fully consistent | Tokens after revocations and for content created after ACL changes; latency mode elsewhere | Token plumbing; load |
| Listing | Check per row · batch check · reverse query · ACL-aware search index | Batch check for small pages; index for large searchable collections | Index freshness |

*Table 24.3 — ReBAC design decisions.*

### 24.7.2 Comparison with alternatives

ACLs stored on each object (Chapter 21) are ReBAC without derivation: no inheritance, no groups of groups, no reverse queries beyond scanning. RBAC can be expressed in ReBAC (`role:approver#member@user:li`), but RBAC tools make governance and certification easier. ABAC can approximate relationships by copying them into attributes (an `advisers` list on every account), which goes stale and hides reverse questions. Policy engines such as OPA and Cedar (Chapter 26) can evaluate relationships if the relevant data is supplied with the request, which works for local hierarchies (a document and its folder) but not for global graphs.

### 24.7.3 When not to use it

ReBAC is the right model for ownership, sharing and hierarchies of resources. It is the wrong one, or an expensive one, here:

- **Job-function access for the workforce.** Roles express it directly and IGA certifies them; modelling `role:approver#member@user:li` in a graph store works but loses the governance tooling roles come with (Section 24.7.2, Chapter 22).
- **Context-dependent rules.** AAL, device posture, risk and amount belong to the request, not to the graph. Engine conditions are fine for per-tuple limits such as expiry; anything richer belongs in an ABAC check at C-15 (Table 24.3).
- **Small, local hierarchies.** A document and its folder can be authorized by a policy engine given the folder chain with the request (Chapter 26); a global relationship store is justified when relationships cross services and reverse questions ("who can see this?") matter.
- **A relationship store as a second source of truth.** If the store's tuples are copies of facts owned elsewhere (account ownership in the core banking system) and synchronisation lags or fails, decisions are made on stale data with high confidence. Make the owning service the only writer, or derive relationships at query time; never let two systems write the same relation (Section 24.8.1).
- **Latency-critical paths without a consistency design.** A store queried with `MINIMIZE_LATENCY` may answer from a cache after a revocation. Where a stale permit is harmful, pay for higher consistency (or consistency tokens, on engines that offer them) on those calls; where it is not, accept the cache explicitly (Section 24.5.2, failure branch).
- **Ad hoc tuples outside the model repository.** A relation written by a script, outside the reviewed model and writer permissions, is an unreviewed grant. Writers are limited to their relations and the model is tested (Lab 12, `fga model test`).

## 24.8 Production reality

### 24.8.1 Architecture at Enterprise One

- **C-16 relationship store** (OpenFGA) serves AZ-03 sharing and AZ-10 partner delegated administration; it runs as a regional cluster with a PostgreSQL backend, close to the services that call it (AP-06).
- **Writers**: accounts (owner, household), sharing (delegate, with consent records), fraud (blocked), document services (folder hierarchy). Each has its own client credentials and may write only its relations, enforced by the store's API authorization and reviewed in the model repository.
- **Combination with C-15**: services ask C-16 for relationships and C-15 for attribute rules (AAL, risk, amount); for some decisions C-15 calls C-16 as a PIP. Both fail closed for writes (AP-07).
- **Reviews**: ListUsers over customer accounts feeds the "who can see my account" page in the app — customers review their own shares.

### 24.8.2 Operations, monitoring and performance

Monitor check latency percentiles and error rates per caller, cache hit ratio, reverse-query latency and truncation, consistency-mode usage, tuple-write failures and reconciliation drift, model version deployed, and the number of tuples per relation (sudden growth often means a modelling mistake such as tuples per time slot). Load-test listing pages with realistic graph shapes before launch.

## 24.9 Security

| Category | Content |
|---|---|
| Assets | Tuples, the authorization model, consistency tokens, the relationship store's write API |
| Threat actors | Customers trying to reach others' accounts; former delegates; compromised services with tuple-write rights; insiders editing models |
| Entry points | Sharing APIs; service tuple writes; model deployment pipeline; reverse-query APIs (information disclosure) |
| Trust boundaries | TB-0 (customer requests), TB-4 (service to relationship store) |
| Attack scenarios | Write of an unauthorised `owner` tuple by a compromised service (Elevation of privilege); stale snapshot after revocation (Elevation); engine or model bug in exclusion (Elevation); enumeration through ListUsers (Information disclosure); unbounded reverse queries (Denial of service) |
| Preventive controls | One writer per relation with scoped credentials; type restrictions in the model; tested models; consistency tokens; bounded and authorised reverse queries |
| Detective controls | Tuple-write audit stream (Watch / ReadChanges) into the SIEM; reconciliation drift alerts; anomalous share patterns |
| Recovery | Delete or correct tuples from the audit stream; roll back models; patch engines |

*Table 24.4 — ReBAC threat model.*

## 24.10 Practice

### 24.10.1 Practical implementation: Lab 12

Lab 12 (`labs/lab-12-rebac-openfga/`) defines Enterprise One's sharing model in OpenFGA schema 1.1 with usersets, inheritance, exclusion and a time-bound condition, and tests it with the real engine through `fga model test`: 6 tests covering 15 checks, ListObjects and ListUsers. A Python test proves that removing the exclusion makes the suite fail. A separately labelled teaching model demonstrates the new-enemy problem and consistency tokens. The lab uses the OpenFGA CLI's embedded engine rather than an OpenFGA server. Run `make tools`, `make fga-test`, `make test`.

### 24.10.2 Exercises

1. Add an `organisation` type for business customers with `admin` and `member` relations, where admins can share any account the organisation owns.
2. Add a test showing that Kim cannot see a document moved out of `loans-2026`, and explain which tuple changes.
3. Express "Mei may view statements only during business hours" — as an OpenFGA condition and as an ABAC rule — and argue which is better.
4. Design the outbox-based tuple writer for the sharing service so that a share and its tuple cannot diverge.
5. Estimate the number of checks needed to render a statements list of 50 rows with and without BatchCheck.

### 24.10.3 Investigation

In April 2024 the OpenFGA project published an advisory (CVE-2024-31452): some users of OpenFGA v1.5.0 to v1.5.2 were vulnerable to authorization bypass when calling Check or ListObjects, and were "very likely affected if your model involves exclusion (e.g. `a but not b`) or intersection (e.g. `a and b`)"; v1.5.3 fixed it. Using the advisory and release notes, analyse: why exclusion and intersection are harder for a graph engine than union; which of Lab 12's tests would have exposed such a bug, and which would not; how Enterprise One should pin, test and roll out engine versions; and what evidence (tuple audit, decision logs) would let you find decisions affected while the vulnerable version ran.

### 24.10.4 Architecture challenge

Enterprise One's corporate-banking portal must support business customers with thousands of employees, nested departments, accounts owned by legal entities within a group, and delegated administrators who can grant access only within their department and only up to their own permissions. Design the relationship model, the rules that stop delegated administrators granting more than they hold, the consistency strategy for revocations, the listing strategy for an account list of 20,000 accounts, and how auditors obtain "who could access account X on date D".

### 24.10.5 Review questions

1. What is a relation tuple, and what is a userset?
2. Name the three rewrite kinds and give an example of each.
3. Why are exclusion and intersection riskier than union?
4. Describe the new-enemy problem and how zookies solve it.
5. Why are reverse queries expensive, and how are listing pages built at scale?
6. What should be modelled as a relationship and what as a condition?

## Key takeaways

- ReBAC stores facts about relationships and derives permissions by walking a graph under a tested model.
- Hierarchies and sharing are natural in ReBAC; circumstances such as time and AAL belong in conditions or ABAC.
- Revocation means cutting every path; reverse queries show the paths.
- Consistency is a security property: carry tokens where a stale permit matters.
- One writer per relation, reconciliation, tested models and pinned engines keep the graph trustworthy.

## Further reading

- R. Pang et al., *Zanzibar: Google's Consistent, Global Authorization System*, USENIX ATC 2019 — sections on the data model, consistency and the serving architecture.
- OpenFGA documentation, *Modeling guides* and *Query consistency* — how the concepts in this chapter map to a real engine.
- AuthZed documentation, *Consistency* and *ZedTokens and Zookies* — the same trade-off in SpiceDB.

## Official references

- R. Pang et al., USENIX ATC 2019 [Pang2019Zanzibar].
- OpenFGA documentation and CNCF incubation announcement, November 2025 [OPENFGA-DOCS] [CNCF-OPENFGA-2025].
- AuthZed, SpiceDB API consistency documentation [SPICEDB-CONSISTENCY].
- OpenFGA security advisory for CVE-2024-31452 (authorization bypass), April 2024 [CVE-2024-31452].
- P. W. L. Fong, *Relationship-Based Access Control: Protection Model and Policy Language*, ACM CODASPY 2011 [Fong2011ReBAC].
