---
chapter: "19"
title: "SCIM and Identity Provisioning"
part: "III"
status: COMPLETE
version: 0.2.3
standards_checked: 2026-11-21
depth: Focused (shorter)
omitted_template_sections:
  - "Identity lifecycle processes, approvals and governance: Chapters 41 and 42"
  - "Directory synchronisation (Entra Connect, LDAP sync) in depth: Chapter 44"
  - "SCIM security events (RFC 9967) and device schema (RFC 9944): summarised only"
enterprise_one_elements: [C-01, C-09, C-11, C-12, C-30, C-37, TB-2W, C-02, C-08, C-13, C-17, C-19, C-31, C-38, C-29, AF-01, AZ-04, AZ-12, LF-01, LF-03]
labs: ["46"]
code: [labs/lab-46-scim-jml/src/scim_lab.py]
independent_review: "passed 2026-11-21"
structure: ten-part
editorial_rules: 2026-11-23
revision_note: "0.2.0 retrofits the editorial rules of 2026-11-23 (Section 19.2.1 Where this sits with Figure 19.0 (CD-2); new Sections 19.5.3 and 19.5.4, the flagship walkthroughs FS-01 (joiner) and FS-08 (leaver), each with a failure branch; Figure 19.1 caption points to the canonical view; Section 19.7.3 When not to use it; Foundations subsections renumbered; 0.1.1 archived in archive/ch19-v0.1.1-rules/)"
---

# Chapter 19 — SCIM and Identity Provisioning

## Chapter overview

Federation (Chapters 12–17) answers "who is this user right now?" at sign-in. It does not create the account in the application beforehand, update it when the person changes role, or — most importantly — remove it when they leave. Accounts that exist without a matching person, and permissions that outlive the job that justified them, are among the most common findings in audits and post-incident reviews.

The **System for Cross-domain Identity Management (SCIM) 2.0** standardises provisioning over HTTP and JSON: a schema for users and groups, a REST protocol to create, read, update, delete and search them, filtering, PATCH, bulk operations and discovery endpoints. This chapter explains SCIM's architecture and protocol, the provisioning, deprovisioning and synchronisation patterns built on it, and the security of provisioning channels, which hold the keys to every account. Lab 46 implements a SCIM service provider and an HR-driven joiner-mover-leaver sync.

## Learning objectives

After studying this chapter you will be able to:

1. Describe SCIM's roles, resources, schemas and endpoints.
2. Write SCIM filters and PATCH requests, and interpret SCIM errors.
3. Design joiner, mover and leaver flows from an authoritative source to applications.
4. Explain why deprovisioning must also end sessions and tokens, not only accounts.
5. Secure a provisioning channel: authentication, authorization, input handling and monitoring.

## 19.1 Why

### 19.1.1 Historical background

Before SCIM, provisioning meant per-application connectors: LDAP writes, CSV uploads, proprietary APIs, or the Service Provisioning Markup Language (SPML, OASIS Standards 1.0 in 2003 and 2.0 in 2006), which saw limited adoption. As SaaS spread, SCIM began in 2011 as "Simple Cloud Identity Management" with a lightweight JSON schema and REST API; the IETF published **SCIM 2.0** in September 2015 as RFC 7642 (concepts, Informational), RFC 7643 (core schema) and RFC 7644 (protocol), both Proposed Standards. It became the provisioning interface of workforce IdPs and SaaS applications. The IETF SCIM working group reopened in the 2020s: **cursor-based pagination** was published as RFC 9865 (Proposed Standard, October 2025), updating RFC 7643 and RFC 7644; a **SCIM profile for Security Event Tokens** (RFC 9967) and **device schema extensions** (RFC 9944), both Proposed Standards, followed in May 2026.

Deprovisioning failures keep making news. In December 2021 a former employee of Cash App Investing downloaded reports containing information on about 8.2 million customers, which the employee had regularly accessed in their previous role, after the employment had ended (Block, Inc. Form 8-K, April 2022).

### 19.1.2 Problems being solved

- **Accounts before first use**: applications need the account, its attributes and groups before (or at) first sign-in.
- **Changes propagate**: names, departments, managers and roles change; applications must follow.
- **Timely removal**: leavers lose access everywhere, promptly and verifiably.
- **One interface instead of hundreds** of connectors.
- **Auditability**: who was provisioned where, when and why.

## 19.2 Foundations

### 19.2.1 Where this sits

<!-- html-figure: ch19-where -->
<!-- static-only -->
![Figure 19.0 — Where SCIM and provisioning sit in the human identity lifecycle (CD-2)](../../diagrams/canonical/CD-2.svg)

Highlighted in the interactive edition: 1 Creation; 3 Enrollment; 4 Credential issuance; 6 Authorization; 11 Revocation; 12 Suspension; 13 Termination; HR system (C-12); IGA (C-11); Workforce IdP (C-01); SCIM services (C-37); Apps and SaaS; Shared Signals (C-30); Directory (AD) (C-02); MFA, passkeys (C-08); Employee.
<!-- /static-only -->

*Figure 19.0 — Where SCIM and provisioning sit in the human identity lifecycle (CD-2).*

Figure 19.0 highlights the provisioning spine of the human lifecycle. Identities originate in the HR system C-12 (creation, step 1) and flow through the IGA platform C-11, which computes birthright and approved access (authorization, step 6) and creates accounts in the workforce IdP C-01 and, where on-premises applications need them, Active Directory C-02 (Chapters 18, 44). From there SCIM carries accounts and group memberships outward: C-01 pushes to SCIM-capable SaaS and to AWS IAM Identity Center C-09 (Chapter 33), and C-11 pushes to internal applications through SCIM services C-37 (Section 19.5.2). Enrollment and credential issuance (steps 3–4) happen at the IdP with MFA and passkey services C-08 (Chapters 8, 11); termination (steps 11–13) travels as SCIM deactivation and, in parallel, as CAEP `session-revoked` events through the Shared Signals hub C-30 (Chapter 40A). What SCIM carries is state — `active`, attributes, memberships — not sessions or tokens, which is why the leaver needs both channels. This chapter owns two flagship scenarios: the joiner (FS-01) and the leaver (FS-08); Chapter 41 extends both into full lifecycle management and Chapter 42 into governance.

### 19.2.2 Before you read

- **Chapter 2** — the identity lifecycle and accountability.
- **Chapter 13** — OAuth bearer tokens, which usually protect SCIM endpoints.
- **Chapter 17** — JIT provisioning in federation, the alternative and complement to SCIM.

### 19.2.3 Key terms

| Term | Meaning |
|---|---|
| SCIM client | The party that pushes changes (an IdP or IGA system) |
| SCIM service provider | The party that hosts resources (an application exposing `/Users`, `/Groups`) |
| Resource / resource type | A User, Group or extension object; described at `/ResourceTypes` |
| Schema | Attribute definitions (`urn:ietf:params:scim:schemas:core:2.0:User`, enterprise extension) |
| `id` / `externalId` | Service-provider-assigned identifier / the client's identifier for the resource |
| Filter | Query expression (`userName eq "ada@example.com"`) |
| PatchOp | Partial update with `add`, `replace`, `remove` operations |
| Joiner / mover / leaver (JML) | The lifecycle events that provisioning implements |
| Authoritative source | The system whose records define who should have accounts (usually HR) |

*Table 19.1 — Key terms — SCIM and Identity Provisioning.*

## 19.3 Mental models

### 19.3.1 Provisioning is the lifecycle; federation is the moment

Federation decides at sign-in; provisioning decides whether an account and its permissions should exist at all, including when nobody signs in.

**Rule:** for anything that matters after a person leaves — API keys, shared data, scheduled jobs, offline access — provisioning, not federation, must remove it.

### 19.3.2 The source of truth flows one way

HR (or a contract system) says who works here; the IGA system decides what they should have; SCIM tells applications. When applications become sources of identity, drift follows.

**Rule:** identities and entitlements flow from the authoritative source outward; changes made directly in applications are reconciled back or reverted.

### 19.3.3 Deprovisioning is not finished when the account is disabled

A disabled account may still have live sessions, refresh tokens, personal access tokens and delegated grants.

**Rule:** a leaver event must disable the account and revoke its sessions and tokens in the same operation.

### 19.3.4 The provisioning channel is a privileged channel

A SCIM token can create administrators in an application.

**Rule:** protect SCIM credentials like administrator credentials: scoped, short-lived where possible, monitored, and never shared across applications.

## 19.4 Mechanics

### 19.4.1 SCIM architecture and endpoints

SCIM is a REST protocol over HTTPS with JSON bodies (`application/scim+json`). A service provider exposes:

| Endpoint | Purpose |
|---|---|
| `/Users`, `/Groups` | Create (POST), search (GET with `filter`), read, replace (PUT), modify (PATCH), delete |
| `/Me` | The authenticated subject's own resource |
| `/Bulk` | Several operations in one request, with `bulkId` cross-references |
| `/.search` | Search via POST, keeping filters out of URLs and logs |
| `/ServiceProviderConfig`, `/ResourceTypes`, `/Schemas` | Discovery: supported features, resource types and attribute definitions |

*Table 19.2 — SCIM architecture and endpoints.*

Authentication is not fixed by SCIM; in practice OAuth bearer tokens (often long-lived, issued by the application to the IdP) or mutual TLS.

### 19.4.2 Schemas: Users, Groups and extensions

The **core User schema** (RFC 7643) defines `userName` (unique, required), `name` (with `givenName`, `familyName`), `displayName`, `emails`, `phoneNumbers`, `active`, `title`, `preferredLanguage`, `groups` (read-only, derived from group membership) and others; the **enterprise extension** adds `employeeNumber`, `department`, `costCenter`, `organization`, `division` and `manager`. The **Group schema** has `displayName` and `members`. Every resource carries `schemas`, a server-assigned `id`, an optional `externalId` (the client's key — Lab 46 uses the HR employee number), and `meta` (`resourceType`, `created`, `lastModified`, `location`, `version` as an ETag). Attribute characteristics — mutability (`readOnly`, `readWrite`, `immutable`, `writeOnly`), returned, uniqueness, case-exactness — are published in `/Schemas` and decide what clients may change.

### 19.4.3 Filters, sorting and pagination

The `filter` parameter supports `eq`, `ne`, `co`, `sw`, `ew`, `pr`, `gt`, `ge`, `lt`, `le`, logical `and`, `or`, `not`, grouping, sub-attribute paths (`name.familyName`) and value filters on multi-valued attributes (`emails[type eq "work"]`). String comparisons follow the attribute's `caseExact` setting; `userName` is case-insensitive. Results come as a `ListResponse` with `totalResults`, `startIndex` (1-based) and `itemsPerPage`; index pagination is unstable when data changes between pages, which RFC 9865's cursors address. Filters are input from the client: the service provider must parse them, not translate them by string concatenation into SQL or LDAP (Lab 46 parses into a tree; Chapter 18's LDAP injection is the warning).

### 19.4.4 PATCH and Bulk

**PATCH** carries a `PatchOp` message: a list of operations, each with `op` (`add`, `replace`, `remove`), an optional `path` and a `value`:

```json
{"schemas": ["urn:ietf:params:scim:api:messages:2.0:PatchOp"],
 "Operations": [
   {"op": "replace", "path": "active", "value": false},
   {"op": "remove", "path": "members[value eq \"2819c223-7f76-453a-919d-413861904646\"]"}
 ]}
```

*(two illustrative operations; the second applies to a Group)*

PATCH avoids sending whole resources and avoids clobbering concurrent changes; with `If-Match` and the resource's ETag, a stale update fails with 412. **Bulk** sends many operations in one request; `bulkId` lets later operations reference resources created earlier in the same request, `failOnErrors` stops after a number of errors, and the service provider advertises `maxOperations` and `maxPayloadSize`, refusing larger requests with 413.

### 19.4.5 Errors

Errors use the `Error` message with an HTTP status and, for 400, a `scimType`: `invalidFilter`, `tooMany`, `uniqueness` (with 409), `mutability`, `invalidSyntax`, `invalidPath`, `noTarget`, `invalidValue`, `invalidVers`, `sensitive` (the complete list in RFC 7644 §3.12). Clients must handle 409 on create (the account exists — find and link it rather than retry) and 412 on update (re-read and re-apply).

## 19.5 End-to-end flows

### 19.5.1 Provisioning, deprovisioning and synchronisation

Figure 19.1 shows Enterprise One's provisioning architecture; Figure 19.2 steps through joiner, mover and leaver.

```mermaid
flowchart LR
    HR["C-12 HR system<br/>(authoritative source)"] -- "hire, change, terminate" --> IGA["C-11 IGA<br/>policy, approvals, roles"]
    IGA -- "accounts and groups" --> IDP["C-01 Entra ID<br/>(workforce IdP)"]
    IDP -- "SCIM 2.0 push" --> SAAS["SaaS apps<br/>(SCIM service providers)"]
    IGA -- "SCIM 2.0 push" --> INT["C-37 internal SCIM services"]
    IDP -- "SCIM / federation" --> AWS["C-09 IAM Identity Center"]
    IGA -- "leaver: revoke sessions and tokens" --> SSF["C-30 Shared Signals<br/>(CAEP session-revoked)"]
    SSF --> SAAS
    SAAS -. "reconciliation reads (GET /Users)" .-> IGA
```
<!-- html-figure: ch19-mmd-1 -->

*Figure 19.1 — Provisioning at Enterprise One (TB-2W): the data flows between the components highlighted in Figure 19.0 (CD-2), which remains the architecture view. Identities flow outward from HR through IGA and the IdP; reconciliation flows back; leaver events also travel as revocation signals.*

**Joiner.** HR creates a record; IGA computes birthright access (department groups); SCIM creates the user (`externalId` = employee number) and adds group memberships before the first day. **Mover.** A department change replaces attributes and, critically, *removes* the old department's groups — the step most often missed, producing privilege creep. **Leaver.** On termination the user is deactivated (`active: false`) in every application, sessions and tokens are revoked, group memberships are removed, and deletion follows after the retention period. **Synchronisation** runs continuously or periodically; it must be **idempotent** (running twice changes nothing) and **reconciling** (reading application state back and correcting drift). Lab 46's `HrSync` (Listing 19.1) implements this loop.

*Listing 19.1 — HR-driven joiner-mover-leaver reconciliation (excerpt of `labs/lab-46-scim-jml/src/scim_lab.py`; Python 3.13; teaching code)*

```python
def run(self, hr_records: list) -> list:
    actions = []
    for rec in hr_records:
        user, dept_group = self._find(rec["employeeNumber"]), f"dept-{rec['department']}"
        if rec["status"] == "terminated":
            if user and user["active"]:
                self.sp.handle("PATCH", f"/Users/{user['id']}", self.token,
                               {"schemas": [PATCH], "Operations": [{"op": "replace", "path": "active", "value": False}]})
                for g in user.get("groups", []):                      # leaver: remove every membership, not only deactivate
                    self.sp.handle("PATCH", f"/Groups/{g['value']}", self.token, {"schemas": [PATCH], "Operations": [
                        {"op": "remove", "path": f'members[value eq "{user["id"]}"]'}]})
                actions.append(("leaver", rec["employeeNumber"]))
            continue
        if user is None:
            _, user = self.sp.handle("POST", "/Users", self.token, {
                "schemas": [USER, ENTERPRISE], "userName": rec["email"], "externalId": rec["employeeNumber"],
                "name": {"givenName": rec["given"], "familyName": rec["family"]}, "active": True,
                ENTERPRISE: {"employeeNumber": rec["employeeNumber"], "department": rec["department"]}})
            actions.append(("joiner", rec["employeeNumber"]))
        elif user.get(ENTERPRISE, {}).get("department") != rec["department"]:
            old = f"dept-{user[ENTERPRISE]['department']}"
            self.sp.handle("PATCH", f"/Users/{user['id']}", self.token, {"schemas": [PATCH], "Operations": [
                {"op": "replace", "path": f"{ENTERPRISE}:department", "value": rec["department"]}]})
            g = self._group(old)
            self.sp.handle("PATCH", f"/Groups/{g['id']}", self.token, {"schemas": [PATCH], "Operations": [
                {"op": "remove", "path": f'members[value eq "{user["id"]}"]'}]})
            actions.append(("mover", rec["employeeNumber"]))
        g = self._group(dept_group)
        if not any(m["value"] == user["id"] for m in g.get("members", [])):
            self.sp.handle("PATCH", f"/Groups/{g['id']}", self.token, {"schemas": [PATCH], "Operations": [
                {"op": "add", "path": "members", "value": [{"value": user["id"]}]}]})
    return actions
```

<!-- html-figure: ch19-jml -->
<!-- static-only -->
*Figure 19.2 — Joiner, mover and leaver as SCIM operations. Interactive in the HTML edition.*

| Event | HR → IGA | SCIM operations to each application | Also |
|---|---|---|---|
| Joiner | New record, start date | `POST /Users` (externalId, enterprise attributes); `PATCH /Groups/{id}` add member | Credentials and passkey enrolment (Chapter 11) |
| Mover | Department or manager change | `PATCH /Users/{id}` replace department; `PATCH /Groups/{old}` remove member; `PATCH /Groups/{new}` add member | Access review of non-birthright access (Chapter 42) |
| Leaver | Termination | `PATCH /Users/{id}` `active: false`; remove memberships; later `DELETE` | Revoke sessions, refresh tokens, PATs; CAEP event; transfer ownership of data and jobs |
<!-- /static-only -->

### 19.5.2 Integration patterns

| Pattern | Description | Use when |
|---|---|---|
| IdP push | The workforce IdP provisions SaaS apps via SCIM | Standard SaaS with SCIM support |
| IGA push | The IGA platform provisions directly, including non-SSO apps | Applications needing approvals and fine-grained entitlements |
| JIT plus SCIM deprovisioning | Accounts created at first federated login; SCIM (or events) only to disable | Apps that support JIT but limited SCIM |
| Inbound SCIM | HR or a partner pushes identities into Enterprise One's IdP | HR-driven workforce provisioning; B2B partners managing their users |
| Reconciliation-only | Periodic reads to detect orphaned accounts | Apps without write APIs; audit |

*Table 19.3 — Integration patterns.*

### 19.5.3 Flagship scenario FS-01 — a new employee joins: a complete walkthrough

This is the book's reference walkthrough of a joiner, from the HR record to the first sign-in (flagship scenario FS-01, lifecycle flow LF-01); Chapter 41 extends it. Each step names the Enterprise One component that acts, what crosses and what is recorded.

1. **The hire (creation).** HR records a new treasury operations analyst in the HR system C-12: employee number `E-104233`, start date, department, manager, contract type. The record's creation emits a hire event to the IGA platform C-11. HR is authoritative for *whether* she should exist; nothing downstream invents her.
2. **Identity and birthright access (authorization).** C-11 creates her identity record, links it to the HR record and her manager, and computes birthright access from policy: the all-staff group and the `dept-treasury-ops` group. It checks separation-of-duty rules before granting anything (Chapter 22). Requests for anything beyond birthright — for example the payment-approver role — will go through an approval workflow later (AZ-04, Chapter 42).
3. **Accounts.** C-11 creates her account in the workforce IdP C-01 ahead of the start date, with no credential and sign-in blocked until then; because her role uses on-premises reporting, it also creates her Active Directory C-02 account, which synchronises into C-01 (Chapter 44).
4. **Provisioning outward.** C-01 pushes her to the SCIM-capable SaaS applications her groups are assigned to — `POST /Users` with `externalId` = `E-104233` and the enterprise extension attributes, then `PATCH /Groups/{id}` to add her — and to AWS IAM Identity Center C-09. C-11 pushes her to internal applications through SCIM services C-37 (Listing 19.1). Each service provider returns its own `id`, which C-11 records for later updates.
5. **Proofing and enrollment (day one).** She reports on site. HR verifies her identity documents in person at IAL2, and the proofing session ends with authenticators bound (Chapter 11, Sections 11.5.1 and 11.8): on her managed laptop, already enrolled in device management C-31, she registers a device-bound passkey through MFA and passkey services C-08, then a second passkey on her phone, as Enterprise One requires two (Chapter 8, Section 8.5.3; Chapter 6, Section 6.5.2). C-01 unblocks sign-in.
6. **First sign-in.** She opens an internal application behind the access proxy C-19. C-01 authenticates her with the new passkey and issues an ID token carrying her group claims (AF-01; Chapter 16, Section 16.5.3). The application maps `dept-treasury-ops` to its own role and lets her in. The access exists because steps 2–4 put it there, not because she asked on the day.
7. **Records.** The hire event, C-11's birthright decision with the policy that produced it, every SCIM operation and response, the proofing outcome, both passkey registrations and the first sign-in go through the logging pipeline C-38 to SIEM/ITDR C-29, and C-11 keeps the evidence that each entitlement had a reason — what an auditor will ask for in the next access review (Chapter 42).

**Failure branch — the day-one workaround.** One SaaS application's SCIM endpoint returns HTTP 429 and then 500 during step 4; C-01 retries and then marks the provisioning job failed. On day one she cannot use the treasury dashboard, her manager escalates, and an application administrator creates a local account for her by hand with the dashboard's "power user" role "to unblock her". The account is outside IGA: no approval, no separation-of-duty check, and — because it was created locally with a different user name — it will not be deactivated by SCIM when she leaves. Enterprise One's controls: provisioning failures alert the application owner and C-11 rather than waiting for a ticket; the nightly reconciliation (Section 19.8.1) reads every SCIM-capable application and reports accounts without an HR link and entitlements without an approval, so the hand-made account surfaces within a day; and application administrators are themselves reviewed for local account creation. The first control is the one that fails in practice — the reason reconciliation, not provisioning, is the safety net.

### 19.5.4 Flagship scenario FS-08 — an employee leaves and access is revoked everywhere: a complete walkthrough

This is the book's reference walkthrough of a leaver (flagship scenario FS-08, lifecycle flow LF-03, revocation decision AZ-12); Chapter 41 extends it and Chapter 40A covers the signals in depth. A relationship manager resigns; her last day ends at 17:00.

1. **Termination (trigger).** At 17:00 the HR system C-12 sets her status to terminated and emits the event to C-11. For a dismissal the effective time would be immediate and the same steps would start at once.
2. **Disable at the source of sign-in.** C-11 starts the leaver workflow: it disables her accounts in C-01 and C-02. New sign-ins now fail everywhere C-01 or C-02 is the IdP.
3. **End what already exists.** Disabling an account does not end existing sessions or tokens. C-01 revokes her refresh tokens and sign-in sessions; the customer and partner planes are not involved because she has no identities there (AP-02). The access proxy C-19 and every relying party that receives Shared Signals get a CAEP `session-revoked` event through C-30 and end her sessions (Chapter 10, Section 10.8.1). Enterprise One's objectives (illustrative): sessions at receivers of the event end within one minute of it (Chapter 10, Section 10.8.1), and all of a leaver's sessions and tokens, including those bounded only by expiry, within 15 minutes (Chapter 28, Section 28.8.1).
4. **Deprovision everywhere.** C-01 pushes `PATCH /Users/{id}` with `active: false` to every SCIM-capable SaaS application and to IAM Identity Center C-09; C-11 does the same to internal applications through C-37, then removes her group memberships (Listing 19.1, Figure 19.2). Accounts are deactivated, not deleted, so their audit trails and data survive (Section 19.7.1).
5. **Delegations, grants and credentials that are not sessions.** C-11's leaver checklist revokes what SCIM and session revocation do not reach: delegations held by agents acting for her at the token exchange service C-17 (Chapter 28); OAuth grants she gave to integrations inside SaaS tenants (Chapter 17, Section 17.5.3, failure branch); personal access tokens; and any PAM C-13 credential she had checked out, which PAM rotates (Chapter 43). AWS role sessions she obtained earlier expire within their configured session duration (Chapter 33).
6. **Devices and ownership.** Device management C-31 retires her laptop and revokes its device certificate (Chapter 31A). Non-human identities, jobs and data she owned are reassigned to her manager (Chapter 3, Section 3.5.3).
7. **Reconciliation and evidence.** That night, reconciliation reads every SCIM-capable application and confirms that her accounts are inactive; C-11 produces a report of applications without SCIM for manual removal, with an owner and a deadline (Section 19.8.1). The timestamps of steps 1–6 for each system are kept as evidence against the one-hour deactivation SLA (illustrative), which auditors test.
8. **Final state.** No sign-in path, no live session, no active account in any governed application, no standing delegation, no owned credential — and a record that proves it.

**Failure branch — the application nobody connected.** A reporting tool used by her former team was set up years ago with local accounts and no SCIM; it is on the manual-removal report of step 7, but the owner is on leave. Two days after leaving she signs in with her local password from home and downloads customer reports she had accessed routinely in her previous role — the shape of the Cash App Investing incident of 2021 (Section 19.1.1). Every control in steps 2–5 worked and none applied, because the application was outside both SSO and provisioning. Enterprise One's response is structural, not procedural: applications with customer data must federate to C-01 and support SCIM deprovisioning (or sit behind C-19) before they go live; the manual-removal report escalates past an absent owner after 24 hours; and C-29 alerts on any successful sign-in by an identity whose HR status is terminated, wherever the log comes from.

## 19.6 Failure modes

### 19.6.1 Operational failure modes

| Failure | Why it happens | Effect | Mitigation |
|---|---|---|---|
| Provisioning token expired or revoked | Long-lived token rotated on one side only | Silent stop of all provisioning, including leavers | Monitor provisioning success per app; alert on 401 |
| Partial SCIM support | App ignores PATCH paths or group endpoints | Memberships not removed | Conformance tests before onboarding; reconciliation |
| Matching failures | `userName` changed, no `externalId` | Duplicate accounts | Stable `externalId`; match before create |
| Rate limits | Bulk joiner waves (reorganisations) | Delays; partial updates | Backoff; batching; priority for leavers |
| HR data errors | Wrong termination date or department | Premature removal or wrong access | Validation rules; grace and approval for mass changes |
| Leaver not propagated | App outside SCIM (no API, shadow IT) | Orphaned accounts | Reconciliation and access reviews; SSO-only access paths |
| Session survives deactivation | App does not end sessions on `active: false` | Leaver keeps working until session ends | Revocation hook; CAEP; short sessions |

*Table 19.4 — Operational failure modes — SCIM and Identity Provisioning.*

### 19.6.2 Common mistakes

- Treating federation as a substitute for deprovisioning.
- Movers that add the new access without removing the old.
- Matching users by e-mail or display name.
- One SCIM token reused across applications, stored in a wiki.
- Allowing the SCIM client to set privileged roles in applications without policy.
- Concatenating filter values into database queries.
- No monitoring that provisioning is still running.

## 19.7 Trade-offs

### 19.7.1 Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| Account creation | SCIM pre-provisioning · JIT | SCIM where access must exist or end independently of sign-in | Integration per app |
| Provisioner | IdP · IGA | IGA for apps with entitlements needing approval and review; IdP for birthright SaaS | IGA licences and connectors |
| Deactivate vs delete | `active: false` then delete · immediate delete | Deactivate first (audit, data ownership), delete after retention | Data retention handling |
| Push vs pull | Push (SCIM) · reconciliation reads · events | Push plus periodic reconciliation | Read access to apps |
| Channel authentication | Long-lived bearer token · OAuth client credentials · mTLS | Client credentials with short tokens or mTLS where the app supports it | App support varies |
| Pagination | Index · cursor (RFC 9865) | Cursor for large, changing directories | Service-provider support |

*Table 19.5 — Design decisions — SCIM and Identity Provisioning.*

### 19.7.2 Comparison with alternatives

LDAP synchronisation and proprietary connectors predate SCIM and still serve on-premises applications (Chapter 18). JIT provisioning through federation (Chapter 17) needs no API but cannot deprovision. Shared Signals (Chapter 40A) complement SCIM: SCIM changes state, CAEP and RISC announce events — session revoked, credential changed — that receivers act on immediately. RFC 9967 also lets SCIM itself emit provisioning changes as Security Event Tokens.

### 19.7.3 When not to use it

SCIM is the right interface for keeping accounts in step with an authoritative source. It is the wrong tool, or not enough, in these situations:

- **As the revocation mechanism.** SCIM changes the account's state; it does not end the sessions, access tokens, refresh tokens, personal access tokens or OAuth grants that already exist. A leaver deactivated by SCIM can keep working in an open session for hours. Pair deactivation with session and token revocation at the IdP and CAEP events (Section 19.5.4).
- **Applications that only need federated sign-in and hold no per-user state worth governing.** For a low-risk portal, just-in-time accounts created at first federated sign-in, plus SCIM or events only to disable, avoid an integration with little benefit (Section 19.5.2, "JIT plus SCIM deprovisioning").
- **Fine-grained entitlements inside complex applications.** SCIM's Group resource carries memberships, not an application's internal permission model. Where entitlements need approval, separation-of-duty checks and certification, provision through IGA connectors and govern them in IGA (Chapter 42); use SCIM groups only for coarse roles.
- **Inbound SCIM from partners without verified domains and scoped tokens.** A partner that can create users in your IdP can create anyone, including users in your own domain. Restrict inbound provisioning to the partner's namespace and authenticate it with mTLS or short-lived OAuth tokens, not long-lived bearer tokens (Section 19.7.1).
- **HR as an authoritative source for non-employees.** Contractors, service accounts and agents are not in HR; forcing them into it creates fake employees. Use the vendor-management system with mandatory end dates for contractors and owner-of-record registries for non-human identities (Chapters 3, 29).
- **Immediate deletion on termination.** It destroys audit evidence, orphans data and jobs the leaver owned, and makes rehire and legal hold harder. Deactivate first, transfer ownership, delete after the retention period (Section 19.7.1).

## 19.8 Production reality

### 19.8.1 Architecture at Enterprise One

- **Authoritative source (C-12).** The HR system drives joiners, movers and leavers for employees; contractors come from the vendor-management system with mandatory end dates.
- **IGA (C-11).** Computes birthright and requested access, runs approvals and reviews (Chapter 42), and provisions internal applications through SCIM services (C-37).
- **IdP push (C-01).** Entra ID provisions SCIM-capable SaaS applications and IAM Identity Center (C-09); each application has its own provisioning credential, stored in the secrets manager and rotated.
- **Leavers.** Termination triggers deactivation in every SCIM-connected application within 15 minutes and the end of every session within one minute (illustrative targets, Section 47.8.2), session and refresh-token revocation at the IdPs, CAEP session-revoked events through C-30, and a report of accounts in non-SCIM applications for manual removal.
- **Reconciliation.** Nightly reads of all SCIM-capable applications detect accounts without an HR record (orphans) and entitlements without an approval.

### 19.8.2 Operations and monitoring

Per application: provisioning success and error rates, time from HR event to completion (especially leavers), drift found by reconciliation, accounts with privileged roles created outside IGA, and SCIM token age. Treat a provisioning outage for an application as a security incident if leavers are pending.

## 19.9 Security

| Category | Content |
|---|---|
| Assets | Provisioning credentials; identity data (personal data); group memberships that grant access |
| Threat actors | Attackers who steal a SCIM token; malicious or compromised IdP/IGA administrators; leavers; insiders editing HR data |
| Entry points | SCIM endpoints of every application; IdP/IGA provisioning configuration; HR feeds |
| Trust boundaries | TB-2W (workforce plane); SaaS boundaries |
| Attack scenarios | Rogue administrator creation with a stolen token (Elevation of privilege); data harvesting via broad GET (Information disclosure); filter injection (Tampering / Information disclosure); suppressing leaver events (Elevation of privilege); HR record tampering to create accounts (Spoofing) |
| Preventive controls | Per-app scoped credentials, mTLS or short-lived tokens; service-provider authorization on which attributes and roles the client may set; parsed filters; HR change approvals; least privilege for provisioning admins |
| Detective controls | Provisioning audit logs; alerts on privileged-role creation via SCIM; reconciliation drift; leaver SLA breaches (Chapter 53) |
| Recovery | Rotate provisioning credentials; replay HR state; remove rogue accounts; revoke sessions (Chapter 56) |

*Table 19.6 — Security considerations — SCIM and Identity Provisioning.*

## 19.10 Practice

### 19.10.1 Practical implementation: Lab 46

Lab 46 (`labs/lab-46-scim-jml/`) implements a SCIM service provider and an HR sync client using only the Python standard library. Its 16 tests cover creation with `meta` and ETags, case-insensitive uniqueness, client attempts to set `id` or `groups`, 401 and 403, filter operators and logic including extension attributes, an injection attempt that stays a literal, malformed filters returning `invalidFilter`, pagination, deactivation triggering session revocation, stale ETags, read-only attributes in PATCH and PUT, group membership changes and cleanup on delete, non-existent members, Bulk with `bulkId` references and its size limit, and an idempotent joiner-mover-leaver cycle in which the mover loses the old department's group. The SCIM service runs in-process; Chapter 41 extends this lab. Run `make test`.

### 19.10.2 Exercises

1. Add `/ServiceProviderConfig` to Lab 46, advertising PATCH, Bulk limits, filter `maxResults` and supported authentication schemes.
2. Implement RFC 9865-style cursor pagination in Lab 46's list endpoint and explain the consistency it gives over `startIndex`.
3. Add a policy to the service provider so that the SCIM client may not add members to groups marked privileged. Where should that policy live?
4. Write the leaver runbook for an application that supports SCIM deactivation but does not end active sessions.
5. Design reconciliation for 200 SaaS applications: frequency, matching rules, what counts as drift, and who acts on it.

### 19.10.3 Investigation

Read Block, Inc.'s Form 8-K of April 2022 on the Cash App Investing incident: a former employee downloaded reports with information on about 8.2 million current and former customers on 10 December 2021, reports they had regularly accessed in their past job, after employment had ended. Using only the filing's facts and this chapter, identify which lifecycle controls (leaver deprovisioning, session and token revocation, access to reporting systems outside SSO, reconciliation, monitoring of bulk downloads) would each have prevented or detected the download, and which evidence an auditor would ask for to show that such controls operate.

### 19.10.4 Architecture challenge

Enterprise One must prove to its regulator that every leaver loses access to all 250 business applications within four hours, including 60 applications without SCIM. Design the provisioning and evidence architecture: which applications are provisioned by the IdP, by IGA or by events; how non-SCIM applications are covered (SSO-only access, connectors, manual tasks with deadlines); how sessions and tokens are revoked; and how the evidence (per leaver, per application, timestamps) is produced and retained.

### 19.10.5 Review questions

1. What are SCIM's main endpoints and what does each do?
2. What is the difference between `id` and `externalId`, and which should the client use for matching?
3. Why must a mover flow remove access as well as add it?
4. What must happen besides `active: false` when someone leaves?
5. Why must a service provider parse filters rather than concatenate them into queries?
6. What does RFC 9865 add to SCIM?

## Key takeaways

- Provisioning is the lifecycle; federation is only the moment of sign-in.
- Identities flow from the authoritative source outward; reconcile drift back.
- Movers remove old access; leavers lose accounts, sessions and tokens together.
- SCIM credentials are administrator credentials: scope, rotate and monitor them.
- Parse SCIM filters and enforce attribute mutability on the service provider.

## Further reading

- RFC 7644 §3 — the SCIM protocol operations, filters, PATCH and errors that Lab 46 implements.
- RFC 7643 §4 and §8 — the User, Group and enterprise schemas with worked JSON examples.
- Block, Inc., Form 8-K (April 2022) — a short primary account of what a missed leaver costs.

## Official references

- IETF, RFC 7642 *SCIM: Definitions, Overview, Concepts, and Requirements*, Informational [RFC7642]; RFC 7643 *SCIM: Core Schema* [RFC7643]; RFC 7644 *SCIM: Protocol* [RFC7644].
- IETF, RFC 9865 *Cursor-Based Pagination of SCIM Resources*, Proposed Standard, October 2025 [RFC9865].
- IETF, RFC 9967 *SCIM Profile for Security Event Tokens*, Proposed Standard, May 2026 [RFC9967]; RFC 9944 *Device Schema Extensions to the SCIM Model*, Proposed Standard, May 2026 [RFC9944].
- IETF SCIM working group documents, https://datatracker.ietf.org/wg/scim/documents/ [IETF-SCIM-WG].
- Block, Inc., Form 8-K, April 2022 (Cash App Investing incident) [BLOCK-8K-2022].
