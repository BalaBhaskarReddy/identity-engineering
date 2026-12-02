---
chapter: "27"
title: "Authorization Architecture and Enforcement"
part: "IV"
status: COMPLETE
version: 0.2.2
standards_checked: 2026-11-23
depth: Focused
omitted_template_sections:
  - "Gateway and API-level enforcement (Envoy ext_authz, Lab 16): Chapter 45"
  - "Service-mesh authorization policies: Chapter 36"
  - "Zero Trust policy engine and administrator (SP 800-207): Chapter 38"
enterprise_one_elements: [C-14, C-15, C-16, C-18, C-19, C-21, C-29, C-38, AP-06, AP-07, AP-08, AZ-01, AZ-02, AZ-06, AZ-13, C-03, C-05, C-11, C-34, AZ-09]
labs: ["15"]
code: [labs/lab-15-authzen-pdp/src/pdp_service.py, labs/lab-15-authzen-pdp/src/pep.py]
independent_review: "passed 2026-11-23"
structure: ten-part
editorial_rules: 2026-11-23
revision_note: "0.2.0 retrofits the editorial rules of 2026-11-23 (Section 27.2.1 Where this sits with Figure 27.0 (CD-5); new Section 27.5.3 flagship walkthrough FS-07 (an authorization engine evaluates a request) with PDP-outage and malformed-response failure branches; Section 27.7.3 When not to use it; Foundations subsections renumbered; 0.1.1 archived in archive/ch27-v0.1.1-rules/)"
---

# Chapter 27 — Authorization Architecture and Enforcement

## Chapter overview

Policies and engines decide; architecture decides whether those decisions are actually applied, everywhere, fast enough and with evidence. This chapter is about the four authorization functions as deployed components — the policy enforcement point (PEP), policy decision point (PDP), policy administration point (PAP) and policy information point (PIP) — and the engineering questions between them: how a PEP asks for a decision, how policies and data reach the PDP, how requests are enriched with trusted context, when decisions may be cached, what happens when the PDP cannot answer, how enforcement is distributed across gateways, meshes, services and data layers, and how the whole system is observed.

The OpenID Foundation's AuthZEN Authorization API 1.0 (Final, January 2026) gives PEPs a standard interface to any PDP; Lab 15 builds an AuthZEN-shaped decision service in front of the Cedar and OPA policies of Labs 13 and 14, with context enrichment, shadow evaluation, decision logs and a PEP with explicit fail modes.

## Learning objectives

After studying this chapter you will be able to:

1. Describe the responsibilities and trust relationships of PEP, PDP, PAP and PIP.
2. Use the AuthZEN evaluation and batch evaluation APIs correctly, including short-circuit semantics and request identifiers.
3. Design context enrichment so that trusted facts come from systems of record.
4. Decide when and how to cache decisions without creating revocation gaps.
5. Choose fail-open, fail-closed or degraded behaviour per decision and justify it.
6. Design layered enforcement and authorization observability for a distributed system.

## 27.1 Why

### 27.1.1 Historical background

The PEP/PDP split appeared in the IETF's policy framework (RFC 2753, January 2000) and in XACML's reference architecture, which assembled it with the PIP and PAP (Chapter 21). NIST SP 800-162 (ABAC, §2.4.3) and SP 800-207 (Zero Trust, August 2020) adopted the same split, the latter breaking the PDP into a policy engine and a policy administrator (SP 800-207 §3). For two decades every product defined its own PEP-to-PDP protocol; the OpenID AuthZEN working group standardised one: the Authorization API 1.0 defines an evaluation request of subject, action, resource and context, a boolean decision with optional context, batch evaluation with selectable semantics, search APIs and PDP metadata at `/.well-known/authzen-configuration`.

Meanwhile enforcement multiplied. A request now crosses a CDN, an API gateway, a service mesh, one or more services and a database; each can enforce part of the decision, and each can disagree with the others about what the request *is*. Several of the most instructive authorization vulnerabilities are not policy errors at all but enforcement points that parsed a request differently from the service behind them (Section 27.10.3).

### 27.1.2 Problems being solved

- **Complete mediation** across many paths and layers.
- **A standard, testable interface** between enforcement and decision.
- **Trusted inputs** — the PDP must decide on facts, not on what the caller asserts.
- **Latency and availability** — decisions on every request without making the PDP a single point of failure.
- **Explicit failure behaviour** — the system's behaviour when it cannot decide is itself policy.
- **Evidence** — every decision traceable to inputs, policy version and enforcement point.

## 27.2 Foundations

### 27.2.1 Where this sits

<!-- html-figure: ch27-where -->
<!-- static-only -->
![Figure 27.0 — Where authorization architecture and enforcement sit: the full decision and enforcement architecture (CD-5)](../../diagrams/canonical/CD-5.svg)

Highlighted in the interactive edition: Authorization server (C-03); Caller; API gateway (C-18); Access proxy (C-19); Service mesh (C-21); Service; MCP gateway (C-34); Policy administration (C-14); Policy decision (C-15); ReBAC store (C-16); Risk engine (C-05); Systems of record; Decision log (C-38); SIEM / ITDR (C-29).
<!-- /static-only -->

*Figure 27.0 — Where authorization architecture and enforcement sit: the full decision and enforcement architecture (CD-5).*

Figure 27.0 is the whole of canonical diagram CD-5, because this chapter is about how its parts fit. Enforcement points stand in four places — the API gateway C-18 (AZ-01), the identity-aware proxy C-19, the service mesh C-21 (AZ-06) and the services (AZ-02, AZ-13), plus the MCP gateway C-34 for agent tool calls (AZ-09, Chapter 52A) — and call the policy decision service C-15 through an AuthZEN-shaped API. C-15 loads signed policy from policy administration C-14 (Chapter 25), pulls facts from policy information points — systems of record, the relationship store C-16 (Chapter 24), IGA C-11 and the risk engine C-05 (Chapters 22, 23) — and writes decision records to the logging pipeline C-38 for SIEM/ITDR C-29 (Chapters 53, 55). The caller's identity arrives in a token issued by the authorization server C-03 or exchanged at C-17 (Chapters 13–15) and validated by the PEP (Chapter 12A). This chapter owns flagship scenario FS-07, an authorization engine evaluating a request, walked through in Section 27.5.3; Chapter 26 extends it inside the engines and Chapter 45 at the API layer.

### 27.2.2 Before you read

- **Chapter 21** — the four functions and the four-input request.
- **Chapter 25** — policy pipeline, versions and decision diffs.
- **Chapter 26** — engines and their placements; Labs 13 and 14.
- **Chapter 2, Section 2.4.6** — the reference monitor's three requirements.

### 27.2.3 Key terms

| Term | Meaning |
|---|---|
| PEP | Component in the request path that builds the authorization request, enforces the decision and obligations, and fails safely |
| PDP | Component that evaluates policy and returns a decision |
| PIP | Source of attributes and relationships used to enrich requests |
| PAP | Where policy is authored, reviewed and published |
| Context enrichment | Adding trusted attributes (owner, classification, risk) to a request before evaluation |
| Decision cache | Stored decisions reused for identical requests within a time-to-live |
| Fail-open / fail-closed | Permit / deny when no decision can be obtained |
| Degraded mode | Restricted operation (for example, reads only) during PDP unavailability |
| Shadow evaluation | Evaluating a second policy or engine without enforcing it, to compare decisions |
| Parser differential | Two components interpreting the same request (path, header, body) differently |

*Table 27.1 — Enforcement architecture terms.*

## 27.3 Mental models

### 27.3.1 The PEP decides what is asked

The PDP can only judge the question the PEP builds. If the PEP names the wrong resource, omits the action's parameters, or normalises the path differently from the service, a correct policy produces a wrong outcome.

**Rule:** build the authorization request from the same parsed representation the resource will act on, after normalisation, and test PEP and service with the same malicious inputs.

### 27.3.2 Trust flows from systems of record, not from callers

Subject properties come from validated tokens and directories; resource properties from the system that stores the resource. Anything the caller sends is a claim to be checked, not a fact to be evaluated.

**Rule:** enrich at the PEP or PDP from authoritative sources and discard caller-supplied attributes that the policy relies on.

### 27.3.3 A cached decision is a decision about the past

A cached permit outlives every change that happened after it was made: a revoked share, a frozen account, a new policy. Caching trades revocation latency for performance.

**Rule:** cache inputs before decisions; cache decisions only with short TTLs, keyed by the full request and policy version, and never for high-risk actions.

### 27.3.4 Failure behaviour is policy

"What happens when the PDP is down" is an authorization decision taken in advance. Leaving it to library defaults means somebody else made it.

**Rule:** document a fail mode for every enforcement point and action class; fail closed for writes, payments and privileged operations (AP-07).

### 27.3.5 Layers complement, they do not substitute

The gateway knows tokens, the mesh knows workloads, the service knows objects, the data layer knows rows. Each catches what the others cannot see; none can do another's job.

**Rule:** enforce at every layer what that layer can know, and never let an outer layer's check stand in for an inner layer's object-level decision.

## 27.4 Mechanics

### 27.4.1 Policy enforcement point

A PEP intercepts the request, authenticates the caller (or relies on authentication done upstream), maps the request to an action and resource, gathers or forwards context, calls the PDP (or a local engine), enforces the decision and any obligations, and records what it did. PEPs come in four shapes: **gateway** PEPs (C-18, AZ-01: token, audience, scope, client — coarse), **proxy** PEPs (C-19 for workforce web access), **mesh** PEPs (C-21, AZ-06: workload identity, method, path), and **in-service** PEPs (AZ-02, AZ-13: the object-level decision). Listing 27.1 is Lab 15's PEP client.

*Listing 27.1 — A PEP with explicit fail modes and a bounded cache (excerpt of `labs/lab-15-authzen-pdp/src/pep.py`; Python 3.13; teaching code)*

```python
def authorize(self, subject: dict, action: str, resource: dict, context: dict | None = None) -> tuple[bool, str]:
    """Returns (allowed, how): how is 'pdp', 'cache', 'fail-open' or 'fail-closed'."""
    key = json.dumps([subject, action, resource, context or {}], sort_keys=True)
    hit = self.cache.get(key)
    if hit and self.clock() - hit[1] < self.cache_ttl:
        return hit[0], "cache"
    body = {"subject": subject, "action": {"name": action}, "resource": resource}
    if context:
        body["context"] = context
    try:
        decision = self._post("/access/v1/evaluation", body).get("decision") is True
    except (urllib.error.URLError, OSError, ValueError, json.JSONDecodeError):
        if action in self.fail_open_actions:
            return True, "fail-open"
        return False, "fail-closed"
    if self.cache_ttl > 0:
        self.cache[key] = (decision, self.clock())
    return decision, "pdp"
```

Note `.get("decision") is True`: anything other than an explicit boolean `true` — a missing field, a string, an error object — is a deny. A response that is not a JSON object, or that does not echo the request identifier, is treated as no decision and falls to the route's fail mode (`_post` raises `ValueError`); a Lab 15 test feeds the PEP non-object and non-boolean responses and checks that none permits a transfer.

### 27.4.2 Policy decision point and the AuthZEN API

The AuthZEN Authorization API 1.0 normative binding is HTTPS with JSON. A single evaluation is `POST /access/v1/evaluation` with `subject` (`type`, `id`, optional `properties`), `resource` (`type`, `id`, optional `properties`), `action` (`name`, optional `properties`) and optional `context`; the response has a boolean `decision` and an optional `context` whose content is an implementation concern. Batch evaluation (`POST /access/v1/evaluations`) carries an `evaluations` array, with top-level `subject`, `action`, `resource` and `context` acting as defaults that items override, and `options.evaluations_semantic` set to `execute_all` (default), `deny_on_first_deny` or `permit_on_first_permit`; results come back in request order, and the specification's examples show short-circuited responses ending at the deciding evaluation. Individual failures in a batch are reported as `decision: false` with error details in that item's `context`; transport-level 4xx and 5xx codes apply to the whole payload. A PEP may send a request identifier (`X-Request-ID` recommended) and the PDP must return it. PDP metadata at `/.well-known/authzen-configuration` lists `policy_decision_point`, `access_evaluation_endpoint` and optional endpoints, including search endpoints for subjects, resources and actions.

Lab 15's service implements the evaluation, batch and metadata endpoints with this shape: an illustrative request and response follow.

```http
POST /access/v1/evaluation HTTP/1.1
Host: pdp.enterprise-one.test
Authorization: Bearer illustrative-pep-credential-not-a-real-secret
X-Request-ID: rid-frozen
Content-Type: application/json

{"subject": {"type": "Customer", "id": "c-1"},
 "action": {"name": "transfer"},
 "resource": {"type": "Account", "id": "a-200"},
 "context": {"amount": 10, "acr": "aal2"}}

HTTP/1.1 200 OK
X-Request-ID: rid-frozen
Content-Type: application/json

{"decision": false, "context": {"id": "6f0e…"}}
```

*(Illustrative values — the bearer value is not a real credential; production PEPs authenticate with mTLS or workload identity, Chapter 30.)*

▲ **Attack point.** An unauthenticated PDP is an oracle: anyone can map who may do what. Lab 15 rejects unauthenticated PEPs with 401, and Enterprise One binds PDP replicas to loopback or mTLS.

### 27.4.3 Policy administration and policy retrieval

The PAP (C-14) publishes signed bundles (Chapter 25). PDPs **retrieve** policy by pulling bundles on a schedule, receiving pushes from a control plane, or loading them at start-up; whichever the mechanism, each PDP verifies signatures against pinned keys, rejects older revisions than the one it runs (anti-rollback), reports the active revision, and refuses to serve — or serves fail-closed — when it holds no valid policy. Lab 13 showed OPA refusing tampered and foreign-key bundles; Lab 15's decision log records the active Cedar policy hash and OPA bundle revision with every decision.

### 27.4.4 Policy information point and context enrichment

Enrichment can happen in the PEP (push) or the PDP (pull). Lab 15 enriches in the PDP: given only identifiers, it loads the account's owner, delegates, branch, frozen flag and limit from the accounts record and the employee's roles and branch from the directory, and discards caller-supplied `properties`; a request in which Mallory claims to own the account is denied. Context that only the caller can know (the amount being requested, the declared purpose) is accepted but filtered per action. PIPs need their own engineering: timeouts, caching within freshness limits (Chapter 23), authentication of the PDP to the PIP, and least-privilege data access — a PDP that can read every customer record is a high-value target.

### 27.4.5 Decision caching

Caching happens at three levels: the PEP caches decisions (Lab 15's client, TTL-bounded and keyed by the full request), the PDP caches attributes and compiled policy, and relationship engines cache sub-results (Chapter 24). Rules for decision caches:

- Key by everything that influences the decision: subject, action, resource, context — and policy version, so that a new bundle invalidates.
- Bound TTLs by the revocation latency the business accepts; seconds for customer data, zero for payments and privileged actions.
- Never cache denials longer than permits without reason (it causes confusing user experiences after a grant), and never cache errors as decisions.
- Invalidate on events where possible: a share revoked, an account frozen, a user disabled (Chapter 28).

Lab 15's PEP cache is keyed by the request only; adding the policy version is exercise 1 of Section 27.10.2.

### 27.4.6 Fail-open versus fail-closed

| Mode | Behaviour when no decision | Use for | Risk |
|---|---|---|---|
| Fail-closed | Deny | Writes, payments, privileged operations, personal data exports (AZ-02 writes, AZ-13) | Availability coupled to the PDP |
| Fail-open | Permit | Rarely: low-risk reads where unavailability causes more harm, with alerting | Outage or attack on the PDP becomes open access |
| Degraded | Permit a reduced set (reads from cache, no writes) | Customer read paths during PDP incidents | Complexity; stale cached permits |
| Local fallback | Evaluate with a local replica and last good bundle | Default for Enterprise One sidecars | Bundle staleness, bounded by maximum age |

*Table 27.2 — Fail modes.*

Lab 15's PEP fails closed by default and fails open only for actions explicitly listed — never for `transfer` — and its tests prove both. Enterprise One's AP-07 requires every enforcement point to document its fail mode; payment and privileged paths fail closed.

▲ **Attack point.** If an attacker can make the PDP slow (oversized requests, expensive reverse queries), a fail-open PEP turns a denial-of-service into an authorization bypass.

### 27.4.7 Distributed enforcement

Figure 27.1 shows the enforcement layers for a customer request at Enterprise One and what each can decide.

```mermaid
flowchart LR
    C["Customer app"] --> GW["API gateway C-18<br/>AZ-01: token, audience, scope, client"]
    GW --> MESH["Mesh sidecar C-21<br/>AZ-06: workload identity, method, path"]
    MESH --> SVC["Accounts service PEP<br/>AZ-02: object-level via PDP"]
    SVC --> PDP["PDP replica C-15<br/>Cedar primary, OPA shadow"]
    PDP --> REL["Relationship store C-16<br/>AZ-03 sharing"]
    SVC --> DATA["Data layer<br/>row filters by tenant and owner"]
    PDP --> LOG["Decision logs C-38 to SIEM C-29"]
    GW --> LOG
    MESH --> LOG
```
<!-- html-figure: ch27-mmd-1 -->

*Figure 27.1 — Layered enforcement for a customer API call. Outer layers reject cheaply what they can; the object-level decision is made in the service with the PDP; the data layer limits bulk access. Every layer emits decision telemetry.*

Two disciplines keep layers consistent. **Canonicalisation:** all layers normalise paths, methods and identifiers the same way, or the inner layer re-checks what the outer layer assumed. **Identity propagation:** the subject, actor and authentication context travel with the request (tokens, transaction tokens; Chapters 15 and 30), so the inner PEP decides on the same subject the outer PEP authenticated.

### 27.4.8 Authorization observability

Every decision should produce a structured record: decision identifier, request identifier, PEP, subject and actor identifiers, action, resource identifier, decision, determining policies or reasons, policy version, latency, and fail mode used if any. Lab 15's log adds the shadow engine's result. Personal properties do not belong in decision logs; identifiers do, so that investigators can join with other sources under access control. From these records come the operational metrics (latency, error rate, deny rate by reason), security detections (enumeration, sudden permit spikes after a policy change, fail-open events) and audit evidence (who could and did access what, under which policy).

## 27.5 End-to-end flows

### 27.5.1 One request through PEP, PIP, PDP and logs

Figure 27.2 steps through Lab 15: a transfer from a frozen account, then the same PEP during a PDP outage.

<!-- html-figure: ch27-pep-pdp -->
<!-- static-only -->
*Figure 27.2 — A request through PEP, PDP, PIP and decision log in Lab 15, and the PEP's behaviour when the PDP is unreachable. Interactive in the HTML edition.*

| Step | Normal flow | PDP outage |
|---|---|---|
| 1 | Accounts service PEP receives `transfer` from a-200 | Same request shape, account a-100 |
| 2 | PEP sends AuthZEN evaluation with `X-Request-ID` | Connection refused or timeout |
| 3 | PDP authenticates the PEP; validates the request shape | — |
| 4 | PIP enrichment: owner c-1, frozen true, limit 5,000 (caller properties ignored) | — |
| 5 | Cedar: owner-transfer permits, frozen-no-transfer forbids → deny | — |
| 6 | OPA shadow evaluates the same facts → deny; no mismatch | — |
| 7 | Decision log: ids, deny, `frozen-no-transfer`, policy hash, bundle revision | PEP logs fail-closed event |
| 8 | PDP returns `{"decision": false}` with the same `X-Request-ID` | `transfer` fails closed; `read` fails open only if listed |
<!-- /static-only -->

### 27.5.2 A statements page with batch evaluation

The statements page shows 20 documents. Instead of 20 round trips, the PEP sends one `evaluations` request with the subject and action as defaults and 20 resources, using `execute_all`; the PDP returns 20 decisions in order and the page renders only permitted rows. For an all-or-nothing operation (export a bundle of statements), the PEP uses `deny_on_first_deny` and stops at the first refusal.

### 27.5.3 Flagship scenario FS-07 — an authorization engine evaluates a request: a complete walkthrough

This is the book's reference walkthrough of an authorization decision (flagship scenario FS-07); Chapter 26 extends it inside the engines (Section 26.5.3) and Chapter 45 at the API layer. A customer transfers 300 EUR from her account `a-100` in the mobile app (decisions AZ-01 and AZ-02). Each step names the component that acts; Lab 15 implements steps 4–10.

1. **Token.** The app holds a DPoP-bound access token issued by the customer authorization server C-03 after a passkey sign-in (Chapter 14, FS-04); the token names the customer `c-1`, the client, the payments-and-accounts audience, scope and `acr` `aal2`.
2. **Coarse admission (AZ-01).** The API gateway C-18 validates token and proof and checks audience, scope and client for the route. It knows nothing about account `a-100` and does not try to.
3. **The PEP identifies the decision.** The accounts service receives `POST /accounts/a-100/transfers`. Its shared PEP library maps the route to action `transfer` on resource `Account a-100` and looks up the route's fail mode in its manifest: *closed* (Section 27.8.1). It does not cache decisions for transfers.
4. **AuthZEN request.** The PEP sends an evaluation request to its local C-15 replica: subject `{type: Customer, id: c-1}`, action `{name: transfer}`, resource `{type: Account, id: a-100}`, context `{amount: 300, acr: aal2}`, with a fresh `X-Request-ID` and the PEP's own credential (Section 27.4.2).
5. **PDP checks the caller and the shape.** C-15 authenticates the PEP — only registered PEPs may ask — and validates the request: subject, resource and action present with their required members; context an object.
6. **Enrichment from systems of record.** C-15 replaces whatever the caller said about the subject and resource with facts from the policy information points: from the accounts system of record, owner `c-1`, delegates, transfer limit 5,000 EUR, `frozen: false`; from the relationship store C-16 for delegated access when relevant (Chapter 24). From the context it keeps only the members allowed for this action (`amount`, `acr`). Caller-supplied resource properties are ignored by design (Section 27.4.4).
7. **Evaluation.** Cedar, the primary engine, evaluates the AZ-02 policy set loaded from the signed bundle of revision *r* (Chapter 25): `owner-transfer` permits, no forbid applies — **permit** (Section 26.5.3). Any evaluation error would turn the result into a deny.
8. **Shadow.** The OPA shadow evaluates the same enriched facts with the Rego version; it also permits. A mismatch would be logged as a shadow divergence, not enforced.
9. **Decision record.** C-15 writes a decision record: decision ID, the PEP's request ID, the PEP, subject, action, resource, decision, determining policy, policy hash and bundle revision, and the shadow result — to the logging pipeline C-38 and on to SIEM/ITDR C-29 (AP-08).
10. **Response and enforcement.** C-15 returns `{"decision": true, "context": {"id": …}}` with the same `X-Request-ID`. The PEP checks that the identifier is its own and that the body is a JSON object, executes the transfer, and logs its enforcement with the decision ID — so the PEP's record and the PDP's record join.

**Failure branch 1 — the PDP is unreachable.** The local replica has crashed and a fallback replica times out. At step 4 the PEP gets no answer. Because the route's fail mode is *closed*, the transfer is refused with a retryable error, and the PEP emits a fail-closed event — a first-class security and availability event at C-29. A `read` of the account list on another route that the manifest lists as fail-open would be allowed and logged as fail-open; nothing is fail-open unless declared (Figure 27.2, outage column). The bound on the outage is the replica design: local replicas with the last good bundle, and payment routes that refuse once the bundle is older than 24 hours (Section 27.8.1).

**Failure branch 2 — an answer that is not a decision.** A misconfigured proxy between PEP and PDP returns `200 OK` with an HTML error page, or a response from another request. At step 10 the PEP's checks fail: the body is not a JSON object, or the `X-Request-ID` is not the one it sent. The PEP treats it as *no decision* and applies the route's fail mode — closed — rather than looking for a `decision` field in whatever arrived (Lab 15's test for non-object responses). A PEP that read "anything not explicitly `false`" as a permit would have turned an infrastructure fault into an authorization bypass.

## 27.6 Failure modes

### 27.6.1 Operational failure modes

| Failure | Why it happens | Effect | Mitigation |
|---|---|---|---|
| PDP latency spikes | Load, slow PIPs, expensive policies | Timeouts; fail mode triggered | Local replicas, batch APIs, PIP caching, timeouts sized to budget |
| Parser differential | PEP and service normalise differently | Policy bypass (Section 27.10.3) | One canonical form; same tests on PEP and service; re-check inside |
| Cache staleness | Long TTLs | Revoked access persists | Short TTLs, event invalidation, policy version in key |
| Bundle skew | Some replicas behind | Inconsistent decisions | Revision reporting; alert; maximum bundle age |
| Missing enforcement | New endpoint, batch job, admin tool | Unmediated access | Route inventory; default-deny at gateway for unknown routes; tests per route |
| Log loss | Collector backpressure | Evidence gaps | Buffered asynchronous shipping; gap alerts |

*Table 27.3 — Operational failure modes of enforcement architecture.*

### 27.6.2 Common mistakes

- Treating the gateway's scope check as the authorization decision.
- PEPs that forward caller-supplied attributes to the PDP as facts.
- Library defaults that fail open on timeout.
- Caching permits for minutes on payment paths.
- PDP APIs reachable without authentication.
- Decision logs without policy versions or request identifiers — or with full personal data.
- Different path normalisation in gateway, mesh and service.

## 27.7 Trade-offs

### 27.7.1 Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| PEP–PDP interface | AuthZEN · engine-native API · library call | AuthZEN for services that call a PDP over the network; library for in-process engines | Adapter per engine |
| Enrichment | PEP push · PDP pull | PDP pull when many PEPs share sources; PEP push when the service already holds the record | PDP data access · PEP complexity |
| Caching | None · PEP decision cache · input cache | Input caching by default; decision caching for high-volume, low-risk reads | Revocation latency |
| Fail mode | Closed · open · degraded · local fallback | Local fallback plus fail-closed for writes and payments; degraded reads for customer views | Availability vs exposure |
| Shadow evaluation | Off · sampled · full | Sampled continuously, full during policy or engine migrations | PDP load |
| Batch | Per-item calls · batch API | Batch for lists and multi-object operations | PEP code changes |

*Table 27.4 — Enforcement architecture decisions.*

### 27.7.2 Comparison with alternatives

Embedding authorization entirely in services avoids a PDP dependency but loses consistency and evidence (Chapter 25). Putting all authorization at the gateway gives central control but no object-level knowledge — the classic cause of BOLA. Service meshes enforce workload-to-workload policy well and user-to-object policy poorly. The layered design costs more components; it is the only one in which each decision is made where the facts are.

### 27.7.3 When not to use it

A layered architecture of PEPs and a shared PDP is the right design for an estate with many services, several enforcement layers and auditors. Parts of it are wrong in some places:

- **A network PDP call on the hottest paths.** A sidecar or remote call per request adds latency and a dependency; where a service makes thousands of decisions per second on stable policy, embed the engine as a library with the same bundles and decision logging (Table 27.4; Chapter 26).
- **Decision caching for writes, payments or privileged actions.** A cached permit outlives a revocation. Cache inputs, or decisions for low-risk reads only, with short lifetimes (Section 27.8.1).
- **Fail-open as a default.** Fail-open is a per-action decision that must be declared, reviewed and logged — never for writes or payments (AP-07). If nobody can name the actions that may fail open, none may.
- **The PDP pulling every attribute itself.** PDP pull is right when many PEPs share sources; for a service that already holds the record, pushing it avoids giving the PDP broad read access to every system of record (Table 27.4). Each PIP grant widens the PDP's blast radius.
- **AuthZEN over the network for in-process engines.** The API standardises PEP–PDP calls; it is not a reason to put a network hop in front of a library that could be called directly.
- **The mesh as the user-to-object PEP.** Mesh policy is good at "which workload may call which" and poor at "which customer may read which account"; keep object-level decisions in the service (Section 27.7.2; Chapter 36).
- **Shadow evaluation at full volume permanently.** Running a second engine on every request doubles PDP load; sample continuously and go to full shadow only during policy or engine migrations (Table 27.4).

## 27.8 Production reality

### 27.8.1 Architecture at Enterprise One

- **PEPs:** gateway C-18 (AZ-01), identity-aware proxy C-19, mesh C-21 (AZ-06), in-service PEPs using a shared client library implementing AuthZEN calls, request identifiers, fail modes from a per-route manifest, and short decision caches for reads only.
- **PDPs:** C-15 replicas as sidecars or node-local daemons with the same AuthZEN API, Cedar primary and OPA where existing policies require it; C-16 for relationships, called by C-15 as a PIP. Local fallback with last good bundle; maximum bundle age 24 hours, after which payment and privileged routes fail closed.
- **PIPs:** accounts and payments records, directory and HR, device management, risk engine — each with a freshness limit and a PDP service identity with read-only, field-limited access.
- **Evidence (AP-08):** every PEP and PDP emits decision records to C-38 and on to C-29; fail-open and fail-closed events are first-class security events.

### 27.8.2 Operations, monitoring and performance

Dashboards per route: decision latency (p50, p99), PDP error and timeout rates, fail-mode activations, deny rate by reason, cache hit ratio, shadow mismatch rate, bundle revision distribution. Load-test the PDP fleet at peak page-render load with batch calls. Run chaos tests that stop PDP replicas and confirm each route's documented fail mode.

## 27.9 Security

| Category | Content |
|---|---|
| Assets | PEP configuration and route manifests, PDP APIs, PIP data access, decision caches, decision logs |
| Threat actors | External attackers probing routes; insiders querying the PDP; compromised services; attackers causing PDP slowness |
| Entry points | Every route; PDP and PIP APIs; cache invalidation channels; log pipeline |
| Trust boundaries | TB-0 (edge), TB-3 (tokens into runtime), TB-4 (service to PDP and PIP) |
| Attack scenarios | Parser differential bypass (Elevation of privilege); forged attributes forwarded as facts (Tampering); PDP as oracle (Information disclosure); induced timeouts with fail-open (Elevation); stale cached permits after revocation (Elevation); log tampering (Repudiation) |
| Preventive controls | Canonicalisation; enrichment from systems of record; authenticated PDP; fail-closed by default; bounded caches; signed policy |
| Detective controls | Fail-mode alerts; shadow mismatches; enumeration detection; per-route coverage checks |
| Recovery | Flush caches; roll back bundles; patch PEPs; replay decision logs to scope impact |

*Table 27.5 — Enforcement architecture threat model.*

## 27.10 Practice

### 27.10.1 Practical implementation: Lab 15

Lab 15 (`labs/lab-15-authzen-pdp/`) runs an AuthZEN-shaped decision service — metadata, single and batch evaluation with all three semantics, `X-Request-ID` echo, PEP authentication, request validation — that enriches requests from systems of record, decides with Cedar (Lab 14), evaluates OPA with Lab 13's signed bundle in shadow, and logs every decision with policy versions and no personal properties. A PEP client fails closed by default, fails open only for listed reads, and caches within a TTL. 15 tests. The PDP is a Python teaching service over loopback HTTP with illustrative PEP credentials, not a conformance-tested AuthZEN implementation. Run `make tools`, then `make test`.

### 27.10.2 Exercises

1. Add the policy version to the PEP's cache key using a response `context` field, and show that a bundle change invalidates cached decisions.
2. Implement `permit_on_first_permit` for a "can the user see *any* of these accounts?" check and write the test.
3. Write the per-route fail-mode manifest for Enterprise One's accounts API and a test that fails if a route is missing.
4. Add hash chaining to Lab 15's decision log (Chapter 2's audit chain) and verify it after a simulated tampering.
5. Design a canonicalisation test suite (encoded slashes, dot segments, fragments, case, duplicate parameters) that runs against gateway, mesh and service.

### 27.10.3 Investigation

Istio's security bulletin ISTIO-SECURITY-2021-008 (CVE-2021-39156, 24 August 2021, CVSS 8.1) described how a URI path containing a fragment (`#` and what follows) could bypass path-based authorization: with a DENY policy for `/user/profile`, a request to `/user/profile#section1` passed the policy and reached the backend, where the path was normalised to `/user/profile%23section1`. Affected were Istio releases before 1.9.8, 1.10.0 to 1.10.3 and 1.11.0, for meshes using DENY policies with `operation.paths` or ALLOW policies with `operation.notPaths`; the fix strips the fragment before authorization and routing and depends on an Envoy fix (CVE-2021-32779). Analyse: why this is a PEP problem rather than a policy problem; why DENY lists over paths are fragile compared with ALLOW lists; which mental model in Section 27.3 it violates; how the canonicalisation tests of exercise 5 would have caught it; and why the accounts service's own object-level check (AZ-02) limits the impact of any mesh-level bypass.

### 27.10.4 Architecture challenge

Enterprise One wants to expose an AuthZEN-compatible PDP to selected partners so that partner applications can ask "may this Enterprise One customer, via our app, see this account?" before calling APIs. Design it: authentication of partner PEPs, what the response may reveal, rate limiting and enumeration defences, whether search APIs are exposed, how decisions relate to the partner's OAuth grants (Chapter 15) and consent (Chapter 28), fail modes on the partner side, and the evidence each party keeps.

### 27.10.5 Review questions

1. What are the responsibilities of PEP, PDP, PIP and PAP, and where does each run at Enterprise One?
2. What do `execute_all`, `deny_on_first_deny` and `permit_on_first_permit` mean in AuthZEN batch evaluation?
3. Why must the PDP ignore caller-supplied resource properties used by the policy?
4. When is decision caching acceptable, and what must the cache key include?
5. Why can a fail-open PEP turn a denial-of-service into an authorization bypass?
6. What fields does a useful decision log record contain, and which should it omit?

## Key takeaways

- The PEP determines the question; build it from the canonical request and trusted facts.
- AuthZEN standardises the PEP–PDP call: subject, action, resource, context in; boolean decision out; batch with explicit semantics.
- Enrich from systems of record; cache inputs before decisions; keep decision caches short and versioned.
- Fail modes are policy: closed for writes, payments and privileged actions.
- Enforce in layers, each on what it can know, and log every decision with its policy version.

## Further reading

- OpenID Foundation, *Authorization API 1.0* — sections on the evaluation and evaluations APIs, transport and metadata.
- NIST SP 800-207, Section 3 — the logical components of Zero Trust architecture and their relation to PEP and PDP.
- Istio security bulletins 2021 — several path-normalisation issues worth reading together.

## Official references

- OpenID Foundation, *Authorization API 1.0*, OpenID Final, January 2026 [OIDF-AUTHZEN].
- NIST SP 800-207, *Zero Trust Architecture*, August 2020 [NIST-SP-800-207].
- NIST SP 800-162 [NIST-SP-800-162].
- IETF RFC 2753, *A Framework for Policy-based Admission Control*, Informational, January 2000 [RFC2753].
- Istio, *ISTIO-SECURITY-2021-008* (CVE-2021-39156), 24 August 2021 [ISTIO-2021-008].
- OWASP API Security Top 10 2023 [OWASP-API-2023].
