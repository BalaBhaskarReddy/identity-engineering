---
chapter: "47"
title: "Distributed Systems and Multi-Cloud Identity"
part: "VIII"
status: COMPLETE
version: 1.0.1
standards_checked: 2026-11-23
depth: Focused
omitted_template_sections:
  - "Token exchange and identity chaining mechanics: Chapter 15"
  - "Transaction tokens and service-to-service authorization: Chapter 30"
  - "SPIFFE federation and trust domains: Chapter 32 (ADR-003)"
  - "Cloud workload identity inside AWS: Chapter 33"
  - "Hands-on laboratory: exercises only (mechanisms in Labs 23, 50, 15 and 39)"
enterprise_one_elements: [C-01, C-03, C-05, C-07, C-10, C-14, C-15, C-16, C-17, C-18, C-21, C-22, C-23, C-29, C-30, C-38, SVC, TB-3, TB-4, TB-5, TB-7, AF-04, AF-10, AF-12, AF-13, AZ-02, AZ-06, AZ-07, AZ-11, AZ-12, AP-04, AP-06, AP-07]
labs: []
code: []
independent_review: "passed 2026-11-23"
structure: ten-part
editorial_rules: 2026-11-23
---

# Chapter 47 — Distributed Systems and Multi-Cloud Identity

## Chapter overview

A single request at Enterprise One can touch an API gateway in Region A, three services in two clusters, a ledger replica in Region B, a partner's fraud service, an AWS account for storage and a Microsoft-hosted reporting API. Identity has to travel with that request: who started it, which client, which services acted on it, under which policy, with which delegation — and it has to be checked at each hop by components that do not share a database, a clock or a cloud. When identity is lost or forged in transit, authorization becomes guesswork; when revocation does not travel, a leaver's or a stolen token's power outlives the decision that ended it.

This chapter is about identity as a distributed systems problem. It sets out the four ways to propagate identity across services, how to authorize across services and trust domains, how federation replaces stored credentials between clouds and accounts, how policy and identity data are distributed and cached, how revocation propagates and how long it takes, what stays consistent and what cannot, and how traces and audit records are correlated across all of it. It applies the mechanisms of Chapters 15, 30, 32 and 33 rather than re-deriving them. There is no new laboratory; the exercises reuse Labs 15, 23, 39 and 50. The investigation analyses the 2025 Salesloft Drift campaign, in which OAuth tokens held by one integration were used to export data from hundreds of other organisations' Salesforce instances.

## Learning objectives

After studying this chapter you will be able to:

1. Compare four patterns for propagating identity across services and choose one per boundary.
2. Authorize across services and trust domains without confused deputies.
3. Design cross-account and multi-cloud trust with federation instead of stored keys.
4. Distribute policies and identity data, and state each cache's staleness bound.
5. Design revocation propagation with a measurable worst-case delay.
6. Correlate traces and audit records across services, regions and clouds.

## 47.1 Why

### 47.1.1 Historical background

In a monolith, identity was a variable: the web tier authenticated the user, stored the principal in the session, and every function called afterwards could read it. Distribution broke this. **Service-oriented architectures** sent requests between applications with a shared service account and, at best, a username in a header — the receiver trusted the network and the caller's word. **Microservices** multiplied the hops; teams either forwarded the user's access token everywhere (every service could replay it anywhere it was accepted) or dropped the user entirely and relied on service identity (no service could tell whose request it was). **Multi-account and multi-cloud** estates added a third problem: credentials to call another account or cloud were long-lived keys stored as secrets.

Each answer fixed the last one's worst flaw. Mutual TLS and workload identity gave services real identities (SPIFFE, Chapter 32). Token exchange (RFC 8693, 2020) let a service obtain a token for the next audience while preserving the subject and recording the actor (Chapter 15). Transaction tokens — an IETF working-group draft, revision -11 of July 2026 — carry immutable request context inside a trust domain (Chapter 30). Identity and authorization chaining across domains (draft-ietf-oauth-identity-chaining, revision -17, in the RFC Editor queue) carries it across. Cloud providers built workload identity federation so that a workload proves itself with a token from its own platform and receives short-lived credentials in another. The remaining hard problems are not protocol gaps; they are distributed-systems properties — caches, clocks, partitions, propagation delays — which this chapter treats as design inputs.

### 47.1.2 Problems being solved

- **Lost context**: a downstream service cannot tell which user or client started a request.
- **Over-powered propagation**: a user's token forwarded everywhere can be replayed anywhere.
- **Confused deputies**: a service uses its own broad privilege on behalf of a caller who lacked it.
- **Stored cross-cloud credentials**: long-lived keys connecting accounts, clouds and partners.
- **Stale decisions**: caches of tokens, keys, policies and attributes that outlive revocation.
- **Uncorrelated evidence**: logs in five systems that cannot be joined into one story.

## 47.2 Foundations

### 47.2.1 Where this sits

<!-- html-figure: ch47-where -->
<!-- static-only -->
![Figure 47.0 — Where distributed and multi-cloud identity sits in the enterprise identity ecosystem (CD-1)](../../diagrams/canonical/CD-1.svg)

Highlighted in the interactive edition: Partners; Workloads; Customer IdP / AS (C-03); M2M auth server (C-07); API gateway (C-18); Policy decision (C-15); Token exchange (C-17); Service mesh (C-21); Microservices; SPIRE (C-22); EKS Pod Identity (C-23); AWS IAM / STS (C-10); Logging pipeline (C-38); SIEM / ITDR (C-29); Shared Signals (C-30).
<!-- /static-only -->

*Figure 47.0 — Where distributed and multi-cloud identity sits in the enterprise identity ecosystem (CD-1).*

In canonical diagram CD-1, distributed identity is the set of paths by which identity crosses Enterprise One's internal boundaries. A request enters at the API gateway C-18 with a token from C-03 or C-07 (Chapter 45). Inside the runtime trust domain `prod.enterprise-one.example` (TB-4), services authenticate each other with SVIDs from SPIRE C-22 over the mesh C-21 (AF-12, AZ-06; Chapters 30–32, 36) and carry request context in transaction tokens minted by C-17. Across domains — a partner's API (TB-7) or another identity domain — C-17 performs token exchange and identity chaining (Chapter 15). Across AWS accounts (TB-5), workloads obtain role sessions from AWS IAM/STS C-10 through EKS Pod Identity C-23 (AF-10, AZ-07; Chapter 33); across clouds, workload identity federation trusts a token from Enterprise One's own issuers. Policies are authored centrally and evaluated close to each service by C-15 replicas (AP-06; Chapters 26–27). Revocation travels as CAEP and Enterprise One events through the Shared Signals hub C-30 (AZ-12; Chapter 40A). Every hop writes to the logging pipeline C-38 with a shared trace and transaction identifier, and SIEM/ITDR C-29 joins them (Chapter 53).

### 47.2.2 Before you read

- **Chapter 15** — token exchange, `act`, identity chaining.
- **Chapter 30** — transaction tokens and service-to-service authorization (FS-05).
- **Chapter 32** — SPIFFE trust domains and federation.
- **Chapter 33** — cloud workload identity in AWS.

### 47.2.3 Key terms

| Term | Meaning |
|---|---|
| Identity propagation | Carrying who started a request, and who acted on it, across hops. |
| Token propagation | Forwarding or deriving tokens from hop to hop. |
| Transaction token (Txn-Token) | A short-lived, signed token carrying immutable request context inside one trust domain (draft-ietf-oauth-transaction-tokens). |
| Identity chaining | Obtaining a token in another domain from a token in this one via an authorization grant (draft-ietf-oauth-identity-chaining). |
| Workload identity federation | A cloud accepting another platform's workload token in exchange for short-lived local credentials. |
| Confused deputy | A privileged component tricked into using its privilege for a caller who lacks it. |
| Staleness bound | The maximum age of cached identity or policy data at the point of use. |
| Revocation propagation delay | Time from a revocation decision to the last enforcement point refusing. |

*Table 47.1 — Distributed identity terms.*

## 47.3 Mental models

### 47.3.1 Identity is part of the request, not part of the network

Where a request came from (an internal subnet, a mesh, a VPC) says nothing about whose request it is. Identity travels as signed, audience-restricted data, checked at each hop.

**Rule:** every hop receives identity as a verifiable token and its own caller's authenticated identity — never as an unsigned header.

### 47.3.2 Each hop needs exactly the authority for the next hop

A token that works everywhere is a skeleton key. Each hop should hold authority whose audience is the next service and whose content is the original request's — no wider.

**Rule:** derive, do not forward: exchange or mint per hop, narrowing audience and scope.

### 47.3.3 Every cache is a revocation delay

JWT validity, introspection caches, JWKS caches, policy bundles, attribute caches and session caches each keep yesterday's truth for a while. The system's revocation delay is the longest of them on the path.

**Rule:** write down the staleness bound of every cache on a request path and sum them into the revocation SLO.

### 47.3.4 Federate trust, do not copy credentials

A secret copied into another account, cloud or partner is a second copy to protect, rotate and revoke. Federation lets the other side verify your platform's statement about your workload instead.

**Rule:** cross a trust boundary with a short-lived token the other side can verify, never with a stored key it must keep.

### 47.3.5 Consistency is chosen per decision

Distributed systems cannot be both always available and always consistent under partition. Identity is no exception: a payment approval needs fresh data; a product catalogue read does not.

**Rule:** classify each authorization decision by the staleness it can tolerate, and fail closed where it cannot.

## 47.4 Mechanics

### 47.4.1 Distributed identity architecture

Enterprise One separates three planes. The **identity plane** issues: C-01, C-03, C-07, C-17, SPIRE C-22, AWS STS C-10. The **runtime plane** verifies and enforces: C-18, mesh C-21, services, C-15 replicas. The **signal plane** propagates change: C-30, C-38, C-29. Distribution is achieved by giving the runtime plane everything it needs to verify locally — public keys, trust bundles, policy bundles, short-lived tokens — and by bounding how long that local copy may be trusted.

### 47.4.2 Identity and token propagation patterns

| Pattern | What travels | Strength | Weakness | Use at Enterprise One |
|---|---|---|---|---|
| Forward the user's access token | The client's token, unchanged | Simple; subject preserved | Audience too broad or replay anywhere it is accepted; services see full scopes | Never beyond the first service |
| Service identity only | mTLS peer identity | No user tokens inside | Downstream cannot tell whose request it is; confused deputy | Only for system jobs with no user |
| Token exchange per hop (RFC 8693) | A new token per audience with `sub` and `act` | Audience and scope narrowed; actor chain recorded | AS call per hop; latency | Crossing domains and partners (TB-7) |
| Transaction token (Txn-Token) | Signed request context inside the trust domain | Immutable context; no user token inside; cheap to verify | One trust domain only; draft standard | Default inside `prod.enterprise-one.example` |

*Table 47.2 — Identity propagation patterns.*

In every pattern, the receiving service authenticates its *immediate* caller by SVID over mTLS and reads the *originating* context from a token. Two identities, two questions: "who is calling me?" (the peer) and "on whose behalf, for what?" (the context). Chapter 30's FS-05 walks one hop in full; this chapter is about many hops and many domains.

### 47.4.3 Cross-service authorization

At each service the decision combines both identities: the mesh authorization policy decides whether the peer may call this method at all (AZ-06), and the service decides whether this request context permits this action on this object (AZ-02). A ledger service asked by the payments service to post an entry checks that the caller is `spiffe://prod.enterprise-one.example/ns/payments/sa/payments-api` and that the Txn-Token's context names a payment the customer authorized. Neither check is sufficient alone: the mesh check without context makes the payments service a confused deputy; the context check without peer authentication lets any workload replay a Txn-Token it observed.

### 47.4.4 Cross-account trust

Within AWS (TB-5), cross-account access is a role in the target account whose trust policy names the source principal, with conditions. Two confused-deputy defences are standard. For third parties assuming a role on a customer's behalf, AWS documents the external ID: the third party generates a unique value per customer and the customer's trust policy requires it (`sts:ExternalId`), so another customer cannot make the third party assume your role. For AWS services acting on your resources, AWS recommends conditions on `aws:SourceArn`, `aws:SourceAccount`, `aws:SourceOrgID` or `aws:SourceOrgPaths`. Enterprise One's own workloads cross accounts with EKS Pod Identity sessions and session tags (Chapter 33); no IAM user keys exist for cross-account access (AP-04).

### 47.4.5 Multi-cloud identity

Each major cloud accepts external workload tokens. Google Cloud's Workload Identity Federation accepts X.509 client certificates, AWS, Azure, Active Directory, deployment pipelines and any OIDC or SAML 2.0 provider; maps attributes with CEL expressions; restricts with attribute conditions (Google notes this prevents credentials meant for another platform being used, a confused-deputy defence); and exchanges the credential at its Security Token Service following OAuth 2.0 token exchange, with direct resource access preferred over service-account impersonation. Microsoft Entra workload identity federation lets a managed identity or app registration trust tokens from an external OIDC issuer — GitHub Actions, any Kubernetes cluster, Google Cloud, AWS and SPIFFE/SPIRE among the documented scenarios — whose `issuer`, `subject` and `audience` must match the federated credential exactly.

Enterprise One uses this from AWS outwards today, with two trusts (Listing 58.1): Google Cloud trusts the AWS role of its regulatory-reporting workload, and Entra ID trusts that workload's EKS service-account token, whose federated credential names the exact subject `system:serviceaccount:reporting:reporting-export`. Presenting a JWT-SVID from SPIRE instead (its OIDC discovery document and keys published for the purpose; Chapter 32) is the same pattern with a SPIFFE ID as subject. The design rule is the same everywhere: the trusting side pins issuer, subject and audience, and never accepts "any workload from that issuer".

### 47.4.6 Multi-region identity

With two Regions (E1-A2), identity must keep working when one is lost. Issuers publish keys that both Regions trust; tokens issued in Region A validate in Region B without a call back. SPIRE uses one trust domain with nested servers per Region, so SVIDs from `prod-a` and `prod-b` share a trust bundle (ADR-003, Chapter 32). Customer IdP availability across Regions — active-active or active-passive — is decided in Chapter 60; this chapter's requirement is that *validation* never depends on the other Region, and that *revocation* reaches both.

### 47.4.7 Distributed policy engines

Policy is authored once in C-14 and distributed as signed bundles to C-15 replicas next to services (AP-06; Chapter 26). Data the policy needs — roles, relationships, account ownership — is either pushed with the bundle (bounded staleness, the bundle's refresh interval), fetched from a PIP at decision time (fresh, but a dependency), or carried in tokens (as fresh as the token). Relationship data from OpenFGA C-16 is queried live with a consistency preference where staleness matters (Chapter 24). Every decision logs the bundle revision so that a decision can be reproduced later.

### 47.4.8 Identity caching and revocation propagation

Table 47.3 lists every cache on a typical Enterprise One request path and its bound.

| Cache | Holds | Bound (illustrative) | Revocation reaches it by |
|---|---|---|---|
| JWT access token | Claims until `exp` | 5 min | Expiry; CAEP-driven session end for the client |
| Introspection cache | Active result | 5 s for payment and administrative APIs, ≤ 30 s elsewhere; never past `exp` | Expiry |
| JWKS cache | Signing keys | 10 min; refetch on unknown `kid` | Key removal + expiry |
| SVID | Workload identity | 1 h, rotated at half-life | Entry deletion + expiry; trust-bundle change |
| Txn-Token | Request context | 60 s | Expiry (single request) |
| Policy bundle | Policies and pushed data | 60 s polling | Next bundle |
| Session (BFF, proxy) | Sign-in state | Until CAEP event or idle limit | CAEP `session-revoked` (seconds) |
| Cloud role session | AWS credentials | 1 h | Session revocation policy (deny by issue time) |

*Table 47.3 — Caches on the request path and their staleness bounds.*

Revocation propagation therefore has two speeds. **Push** — CAEP events through C-30 to session holders (BFFs, the access proxy, SaaS) — ends sessions in seconds. **Pull** — expiry of short-lived tokens and caches — bounds the rest by the longest lifetime on the path. Enterprise One's leaver objectives (one minute for CAEP receivers, fifteen minutes for all sessions and tokens; FS-08, Chapter 19) are exactly these two speeds.

### 47.4.9 Resilience

Identity components fail like any other. The design principles: validation is local (keys and bundles cached, no issuer call per request); issuance is replicated per Region; caches refresh ahead of expiry and serve stale data only within stated bounds; and each enforcement point's behaviour when its dependency is down is documented (AP-07). Payment and privileged paths fail closed; low-risk reads may serve from cache. A circuit breaker in front of the PDP that "fails open to keep the site up" is a policy decision, not an engineering detail, and needs an owner's signature.

### 47.4.10 Identity consistency

Distributed identity data is eventually consistent: the HR system, the directory, the IdP, SCIM targets, relationship stores and policy bundles converge at different speeds. Three practices keep this safe. **Monotonic revocation**: removals propagate faster than grants (CAEP push for removals; normal provisioning for grants). **Versioned decisions**: tokens carry issuance time and decisions carry bundle revisions, so a stale decision can be recognised. **Read-your-writes where it matters**: after a sharing change, the service that made it queries the relationship store with a consistency token or at full consistency (Chapter 24, RR-03).

### 47.4.11 Distributed tracing and audit correlation

A trace identifier (W3C Trace Context `traceparent`, propagated by OpenTelemetry) joins spans; it is not a security identifier and can be forged by a caller. Audit correlation therefore uses identifiers that come from verified tokens: the Txn-Token's `txn` claim, the access token's `jti`, the exchanged token's `act` chain and the SVID of each peer. Enterprise One's logging schema (AP-08) records, at every hop: trace ID, `txn`, subject, actor chain, peer SPIFFE ID, decision and policy revision. C-29 joins on `txn`, using the trace ID only as a hint.

### 47.4.12 Cross-domain chaining and transaction tokens in practice

Inside the trust domain, C-17 mints a Txn-Token when the request enters (at the gateway or the first service) from the validated access token; every service verifies it and none can change it (Chapter 30). Leaving the domain — to a partner's fraud service — the payments service asks C-17 for a JWT authorization grant whose audience is the partner's authorization server; the partner AS validates it (issuer trusted, audience exactly itself, one-time use, subject mapped) and issues its own access token for its API (Chapter 15, Lab 50). The partner never sees an Enterprise One access token, and Enterprise One never holds a partner credential beyond its client authentication.

## 47.5 End-to-end flows

### 47.5.1 A request across domains in one figure

Figure 47.1 is interactive in the HTML edition: inside one trust domain, across to a partner, and across clouds.

<!-- html-figure: ch47-chain -->
<!-- static-only -->
*Figure 47.1 — Identity across hops: Txn-Tokens inside the trust domain, identity chaining to a partner, workload federation to another cloud. Interactive in the HTML edition.*

| Step | Inside the trust domain | To a partner (TB-7) | To another cloud |
|---|---|---|---|
| 1 | Gateway validates access token | Payments asks C-17 for a JWT grant (aud = partner AS) | Workload fetches a JWT-SVID (aud = Entra) |
| 2 | C-17 mints Txn-Token (`txn`, `sub`, context) | Partner AS validates issuer, audience, `jti` once, subject map | Entra checks issuer, subject, audience of the federated credential |
| 3 | Payments → ledger over mTLS (SVID) + Txn-Token | Partner AS issues its own access token | Entra issues an access token for the reporting API |
| 4 | Ledger: mesh policy (peer) + context policy | Payments calls partner API | Workload calls the API |
<!-- /static-only -->

### 47.5.2 Propagation designs against failures

Figure 47.2 compares four propagation designs.

<!-- html-figure: ch47-propagation -->
<!-- static-only -->
*Figure 47.2 — Four identity-propagation designs against six distributed failures. Interactive in the HTML edition.*

| Failure | Forward user token | Service identity only | Exchange per hop | Txn-Token + SVID + exchange at edges |
|---|---|---|---|---|
| Compromised internal service replays tokens elsewhere | Exposed | Limited | Limited | Blocked |
| Downstream needs to know the user | Works | Lost | Works | Works |
| Confused deputy | Limited | Exposed | Blocked | Blocked |
| Partner receives Enterprise One tokens | Exposed | Not applicable | Blocked | Blocked |
| Audit across hops | Limited | Exposed | Works | Works |
| AS latency on every hop | None | None | High | Low (edges only) |
<!-- /static-only -->

### 47.5.3 A payment crosses Regions and a partner: a complete walkthrough

A customer pays 2,000 EUR to a new payee at 10:02. The payments service runs in `prod-a` (Region A); because of a maintenance window, the ledger's write leader is in `prod-b` (Region B); a partner, FraudScore (an illustrative TB-7 partner), scores new-payee payments (flows AF-04, AF-12, AF-13; decisions AZ-01, AZ-02, AZ-06, AZ-11).

1. **Entry (C-18, Region A).** The app's DPoP-bound access token is validated at the gateway (Chapter 45). C-18 asks C-17 for a Txn-Token: `txn` = `7f3c…` (illustrative), `sub` = the customer, `scope` = `payments:initiate`, `rctx` with the client and source address, `tctx` with the payment's amount and payee hash, audience the trust domain, 60-second life.
2. **Payments service (prod-a).** It authenticates the gateway's SVID over mTLS (mesh policy, AZ-06), verifies the Txn-Token and asks the local C-15 replica (bundle revision 212) whether this customer may pay this payee: permit, subject to a fraud score for new payees.
3. **Chaining to the partner (C-17 → FraudScore AS).** The payments service requests from C-17 a JWT authorization grant whose audience is FraudScore's AS, carrying the customer's pseudonymous partner identifier (not the internal subject) and the scope `score:payment`. C-17 checks that the payments service may chain to this partner for this scope. FraudScore's AS validates the grant — issuer trusted, audience exactly itself, `jti` unused, subject mappable — and issues its own five-minute access token, bound to the payments service's mTLS client certificate.
4. **Partner call.** The payments service calls FraudScore's API with that token and the payment features; the response is a score of 0.12 (illustrative) and a signed response identifier.
5. **Cross-Region hop (prod-a → prod-b).** The payments service calls the ledger in `prod-b` over the mesh. Both clusters share the trust domain `prod.enterprise-one.example` (nested SPIRE servers), so the ledger authenticates the payments SVID with the same bundle. The Txn-Token travels unchanged; it validates in Region B with keys cached from C-17's JWKS — no call to Region A.
6. **Ledger decision (prod-b).** The mesh admits the payments service to `POST /entries` (AZ-06); the ledger's policy checks that the entry's amount and payee hash equal the Txn-Token's `tctx` (AZ-02). Permit; the entry is posted.
7. **Records.** Every hop logs `txn`, subject, peer SPIFFE ID, decision and bundle revision; the partner call logs the grant's `jti` and FraudScore's response identifier. C-29 joins them on `txn`.
8. **Final state.** One payment; no Enterprise One access token left the trust domain; the partner holds a five-minute token for its own API; the Txn-Token expired a minute later.

**Failure branch — the customer's session is revoked mid-flight.** At 10:02:30 C-05 flags the customer's account as taken over and C-03 revokes her sessions; C-30 emits CAEP `session-revoked`. The BFF and gateway drop the session in seconds (push). The payment already in flight is bounded by the Txn-Token's 60-second life and by the ledger's check that the Txn-Token is fresh; the five-minute DPoP access token on the attacker's phone is refused at the gateway because the gateway is a CAEP receiver and refuses tokens carrying the revoked session's identifier — Enterprise One's access tokens carry the session's `sid` for this purpose, a deployment choice rather than an RFC 9068 requirement (Chapter 40). The worst case is the sum Table 47.3 predicts: an in-flight request completes; no new one starts.

**Failure branch — Region A is lost.** At 10:05 Region A fails. Tokens and Txn-Tokens issued before the failure still validate in Region B (keys are cached and published in both Regions); new Txn-Tokens are minted by C-17's Region B replica. The JWKS cache's ten-minute bound is the reason key rotation is never performed during a Region failover (Chapter 60 owns the procedure).

## 47.6 Failure modes

### 47.6.1 Operational failure modes

| Failure | Cause | Effect | Mitigation |
|---|---|---|---|
| Key rotation during partition | Region cannot fetch new JWKS | Valid tokens refused | Publish new keys before use; overlap periods; freeze rotation during failover |
| Bundle distribution stalls | Policy server unreachable | Old policy keeps deciding | Bundle age metric; fail closed for writes past a maximum age |
| Clock skew between Regions | NTP failure | Short-lived tokens refused or accepted too long | Monitored time sync; leeway ≤ 30 s |
| Partner AS outage | Partner failure | Dependent flows stop | Timeouts and documented fallback (manual review for new payees) |
| Federation trust drift | Issuer keys or subject format change | Cross-cloud calls fail | Monitor federation errors; pin by stable identifiers |
| Revocation event loss | SSF delivery failure | Sessions outlive revocation until expiry | Acknowledged delivery, retries, stream health checks (Chapter 40A) |

*Table 47.4 — Operational failure modes of distributed identity.*

### 47.6.2 Common mistakes

- Forwarding the customer's access token to every internal service and to partners.
- Trusting `X-User` headers inside the mesh.
- Cross-cloud trust that accepts any subject from an issuer (any repository, any cluster, any workload).
- Unbounded caches of introspection results or attributes.
- Treating trace IDs as proof of anything.
- A revocation SLO that ignores the longest-lived token on the path.

## 47.7 Trade-offs

### 47.7.1 Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| Propagation inside the trust domain | Forward token · service identity · exchange per hop · Txn-Token | Txn-Token + SVID (default) | Txn-Token service; draft standard |
| Crossing to partners | Share credentials · exchange · identity chaining | Identity chaining with sender-constrained partner tokens | Partner AS integration |
| Cross-cloud | Stored keys · workload identity federation | Federation, pinned issuer/subject/audience | Issuer availability; mapping design |
| Policy data | Pushed in bundles · fetched live · in tokens | Bundles for slow-changing data; live for relationships and money | Staleness vs dependency |
| Token lifetime | Long + revocation checks · short + no checks | Short (≤ 5 min) with push revocation for sessions | Refresh load |
| Multi-region validation | Call home · local keys | Local keys in both Regions | Key-distribution discipline |

*Table 47.5 — Distributed identity decisions.*

### 47.7.2 Comparison with alternatives

A service mesh alone provides peer identity and coarse policy but no request context (Chapter 36). An API gateway at every internal boundary centralises checks but adds hops and a single point of failure. Shared session stores across services recreate the monolith's session at network scale and its blast radius with it. GNAP (RFC 9635) offers a different delegation model but has no deployment base at Enterprise One's scale (Chapter 15).

### 47.7.3 When not to use it

- **Token exchange on every internal hop.** Inside one trust domain use Txn-Tokens and SVIDs; an AS round-trip per hop adds latency and an availability dependency without adding authority information.
- **Transaction tokens across organisations.** They are scoped to one trust domain; use identity chaining (RFC 8693 + JWT authorization grant) with the partner's own AS.
- **Workload identity federation that trusts a whole issuer.** Pin subjects (repository and environment, namespace and service account, SPIFFE ID); if you cannot, use a dedicated issuer or keep the integration out of production.
- **Multi-cloud for its own sake.** Every additional cloud is a new identity plane with its own policies and logs; when one cloud meets the need, federation to SaaS APIs is cheaper than running workloads in a second cloud.
- **Long-lived tokens with distributed revocation lists.** A revocation list replicated to every service is a consistency problem you created; prefer short-lived tokens plus push revocation for sessions.

## 47.8 Production reality

### 47.8.1 Architecture at Enterprise One

- **Inside `prod.enterprise-one.example`:** SVIDs (1 h) over mTLS; Txn-Tokens (60 s) minted at the edge by C-17; C-15 replicas with signed bundles (60 s polling); OpenFGA for relationships.
- **Partners:** identity chaining via C-17 with each partner's AS where supported; otherwise client credentials at C-07 with mTLS-bound tokens (AF-13; Chapter 34). No Enterprise One tokens leave the trust domain.
- **AWS accounts:** EKS Pod Identity and session tags; SCPs and permission boundaries (Chapter 33). External-ID conditions on the few third-party roles.
- **Other clouds and SaaS APIs:** workload identity federation from SPIRE JWT-SVIDs, pinned per SPIFFE ID; Entra for Microsoft-hosted APIs.
- **Signals:** C-30 streams to the gateway, BFFs, access proxy and SaaS tenants.

### 47.8.2 Operations and monitoring

Metrics: worst-case revocation delay measured weekly by a synthetic leaver (target ≤ 1 min for sessions, ≤ 15 min for everything); bundle age per replica; JWKS cache misses on unknown `kid`; Txn-Token verification failures by service; federation token exchanges by subject (an unknown subject is an incident); share of internal requests carrying a valid Txn-Token (target 100%); cross-Region validation errors during failover tests.

## 47.9 Security

| Category | Content |
|---|---|
| Assets | Tokens and Txn-Tokens in flight; signing keys and trust bundles; federation configurations; policy bundles |
| Threat actors | Attacker in one compromised service; malicious or compromised partner or integration; insider with cloud console access |
| Entry points | Internal service APIs; token-exchange endpoints; federation trust configurations; integrations holding OAuth tokens |
| Trust boundaries | TB-4 runtime; TB-5 accounts; TB-7 partners; cloud-to-cloud federation |
| Attack scenarios | Token replay from a compromised service (Spoofing); confused deputy across accounts (Elevation of privilege); forged context headers (Tampering); over-broad federation (Spoofing); stolen integration tokens used for bulk export (Information disclosure — Section 47.10.3); stale-cache use after revocation (Elevation) |
| Preventive controls | Per-hop audience; Txn-Tokens; peer authentication; external IDs and source conditions; pinned federation subjects; short lifetimes; push revocation |
| Detective controls | Unknown federation subjects; Txn-Token verification failures; bulk export from integration identities; revocation-delay probes (Chapter 53) |
| Recovery | Revoke integration tokens and client registrations; rotate signing keys; tighten federation; replay audit by `txn` (Chapter 56) |

*Table 47.6 — Distributed identity threat model.*

## 47.10 Practice

### 47.10.1 Practical implementation

There is no dedicated laboratory for this chapter. The mechanisms are in earlier labs: Txn-Token propagation over SVID mTLS (Lab 23), token exchange and identity chaining between two authorization servers (Lab 50), a PDP with signed bundles and fail modes (Lab 15), and SSF event delivery (Lab 39).

### 47.10.2 Exercises

1. Combine Labs 23 and 50: a service receives a Txn-Token, then chains to Lab 50's AS B for a partner call. Assert that the partner never receives the Txn-Token or the user's access token.
2. Fill in Table 47.3 for a request path you know, and compute its worst-case revocation delay.
3. Write a Google Cloud attribute condition and an Entra federated credential that each accept exactly one GitHub Actions environment (or one SPIFFE ID) and nothing else.
4. Extend Lab 15's PDP to log bundle revisions and write a script that replays a logged decision.
5. Design a synthetic-leaver test that measures revocation propagation across both Regions.

### 47.10.3 Investigation

Google Threat Intelligence Group and Mandiant attributed to UNC6395 a campaign that, from 8 August 2025 until at least 18 August, used compromised OAuth tokens associated with the Salesloft Drift integration to access customers' Salesforce instances, export data from objects such as Cases, Accounts, Users and Opportunities, and search it for further credentials such as AWS access keys, passwords and Snowflake-related access tokens; on 20 August Salesloft, with Salesforce, revoked all active access and refresh tokens for the Drift application, and on 28 August GTIG stated that the compromise was not exclusive to the Salesforce integration and advised treating every token stored in or connected to the Drift platform as potentially compromised. GTIG was also reported to be aware of more than 700 potentially affected organisations (secondary sources; the advisory itself gives no number). Analyse: where the integration's tokens sat in Table 47.2's terms (a third party holding long-lived delegated tokens to many organisations); what bounded the damage and what did not (revocation was a single global action, but only on 20 August, twelve days after the activity began); which controls from Sections 47.4.2–47.4.8 would have reduced the blast radius (sender-constrained tokens bound to the integration's infrastructure, per-customer token isolation, short-lived tokens obtained by exchange, IP restrictions, bulk-export detection on integration identities); and why secrets found inside exported business data turned one breach into many.

### 47.10.4 Architecture challenge

Enterprise One acquires a lending company that runs on Google Cloud with its own Okta tenant and wants a customer to see loans and accounts in one app within six months. Design the identity integration: which side is the customer IdP; how services in each cloud call each other (federation, chaining, or Txn-Tokens across a joint trust domain); how policies and relationship data are shared; how revocation propagates in both directions; and how audit records are joined.

### 47.10.5 Review questions

1. What two identities does a receiving service check, and why both?
2. Why should a Txn-Token not cross into a partner's domain?
3. What does the AWS external ID prevent?
4. Name four caches on a request path and the revocation each delays.
5. Why is a trace ID not an audit identifier?
6. What must a workload identity federation configuration pin?

## Key takeaways

- Identity is part of the request: authenticate the peer, verify the context, at every hop.
- Derive authority per hop — Txn-Tokens inside the trust domain, exchange and chaining across domains — never forward a user token everywhere.
- Cross accounts and clouds with federation pinned to issuer, subject and audience; no stored keys.
- Every cache is a revocation delay: list them, bound them, and measure the sum.
- Push revocation for sessions, short lifetimes for everything else; fail closed where staleness is unacceptable.
- Correlate audit on verified identifiers (`txn`, `jti`, `act`, SPIFFE IDs), not on trace IDs.

## Further reading

- draft-ietf-oauth-transaction-tokens-11 and draft-ietf-oauth-identity-chaining-17 (work in progress).
- AWS IAM User Guide, *The confused deputy problem*.
- Google Cloud, *Workload Identity Federation*; Microsoft Learn, *Workload identity federation*.
- Google Threat Intelligence Group, *Widespread Data Theft Targets Salesforce Instances via Salesloft Drift*, August 2025 (updated 28 August 2025).

## Official references

- RFC 8693, *OAuth 2.0 Token Exchange*, January 2020 [RFC8693].
- IETF, *Transaction Tokens*, draft-ietf-oauth-transaction-tokens-11, July 2026, work in progress [I-D.oauth-transaction-tokens].
- IETF, *OAuth Identity and Authorization Chaining Across Domains*, draft-ietf-oauth-identity-chaining-17, July 2026, in RFC Editor queue [I-D.oauth-identity-chaining].
- AWS, *The confused deputy problem*, IAM User Guide, accessed 2026-11-23 [AWS-CONFUSED-DEPUTY].
- Google Cloud, *Workload Identity Federation*, accessed 2026-11-23 [GCP-WIF].
- Microsoft, *Workload identity federation*, Microsoft Learn, accessed 2026-11-23 [MS-WIF].
- Google Threat Intelligence Group, *Widespread Data Theft Targets Salesforce Instances via Salesloft Drift*, cloud.google.com threat-intelligence blog, August 2025, updated 28 August 2025, accessed 2026-11-23 [GTIG-SALESLOFT-2025].
- Cloud Security Alliance (republishing Darktrace), *Unpacking the Salesloft Incident*, accessed 2026-11-23, citing Google Threat Intelligence Group [CSA-SALESLOFT-2025].
