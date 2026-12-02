---
chapter: "36"
title: "Service Mesh Identity and Security"
part: "V"
status: COMPLETE
version: 0.2.2
standards_checked: 2026-11-23
depth: Focused
omitted_template_sections:
  - "Mesh traffic management and observability beyond security: outside this book's scope"
  - "SVID issuance: Chapter 32; service-to-service design: Chapter 30"
  - "Gateway (north-south) enforcement and ext_authz: Chapter 45"
enterprise_one_elements: [C-14, C-15, C-18, C-20, C-21, C-22, C-25, C-29, C-38, AP-01, AP-06, AP-07, TB-4, AF-09, AF-12, AZ-01, AZ-02, AZ-06, R-07, ADR-003]
labs: ["24"]
code: [labs/lab-24-istio-mtls/src/mesh_policy.py]
independent_review: "passed 2026-11-23"
structure: ten-part
editorial_rules: 2026-11-23
revision_note: "0.2.0 applies the independent review of 2026-11-23 (ch36-independent-review.md: all previously unverified items confirmed — Envoy and Istio origins, trust-domain alias semantics, ISTIO-SECURITY-2026-008 details) and retrofits the editorial rules of 2026-11-23: Section 36.2.1 Where this sits with Figure 36.0 (CD-5); Section 36.5.3 extending FS-05 at the proxies with a configured-but-not-applied failure branch; Section 36.7.3 When not to use it, the owned mesh-is-not-always-required correction; Foundations subsections renumbered; 0.1.0 archived in archive/ch36-v0.1.0-prereview/"
---

# Chapter 36 — Service Mesh Identity and Security

## Chapter overview

A service mesh moves service-to-service security out of application code and into infrastructure: proxies beside or beneath every workload terminate mutual TLS with workload certificates, enforce authorization policies, validate JWTs, and report telemetry, all configured centrally by a control plane. Done well, it gives every call in a cluster an authenticated peer identity and a policy decision without a line of application code. Done carelessly, it gives a false sense of security — permissive modes left on, policies that allow by exclusion, path rules that a different parser reads differently.

This chapter explains mesh architecture (control plane and data plane; Istio's sidecar and ambient modes; Envoy and its Secret Discovery Service), workload identity and certificate issuance in the mesh, peer authentication, request authentication, authorization policies and their evaluation order, trust-domain migration, certificate rotation, multi-cluster identity, and the mesh's place in Zero Trust (NIST SP 800-207A). Lab 24 validates Istio manifests and evaluates requests against a teaching model of Istio's documented semantics, including the bug class of a November 2026 Istio security bulletin.

## Learning objectives

After studying this chapter you will be able to:

1. Describe mesh control and data planes, and Istio's sidecar and ambient data planes.
2. Explain how mesh workloads obtain identities (istiod CA or SPIRE via SDS) and how they rotate.
3. Configure PeerAuthentication modes and precedence, including port-level settings.
4. Write AuthorizationPolicies that default-deny and allow by identity, and explain CUSTOM/DENY/ALLOW evaluation.
5. Combine RequestAuthentication with authorization to require end-user tokens.
6. Plan trust-domain migration and multi-cluster identity.

## 36.1 Why

### 36.1.1 Historical background

Large platforms built service-to-service security into shared libraries; meshes generalised the idea with sidecar proxies. Envoy (open-sourced by Lyft in September 2016) became the common data plane, configured dynamically through its xDS APIs — including the Secret Discovery Service (SDS), which delivers certificates and keys to the proxy at run time. Istio (announced with release 0.1 in May 2017 by Google, IBM and Lyft) added a control plane that issues SPIFFE-format workload identities, distributes them over SDS, and translates high-level security resources into Envoy configuration. Linkerd and Cilium offer alternative meshes with their own identity mechanisms.

Sidecars cost resources and complicate operations, so Istio introduced **ambient mode**: a per-node proxy (ztunnel) provides mTLS and layer-4 policy, and optional per-namespace or per-service **waypoint** proxies provide layer-7 policy; traffic between them uses an HTTP-CONNECT-based tunnel (HBONE). Ambient mode reached general availability in Istio 1.24 in November 2024, and ambient multi-network multicluster reached beta in 2026. Istio's supported releases on 23 November 2026 are 1.32 (9 November 2026), 1.31 (27 August 2026) and 1.30 (14 May 2026). NIST SP 800-207A (September 2023) describes service-mesh-based access control as a Zero Trust model for cloud-native applications. The security bulletins are the other part of the history: the mesh is a policy engine parsing requests, and parsing differences — paths, fragments, method case, internal addresses — have repeatedly produced bypasses (Chapter 27; Section 36.10.3).

### 36.1.2 Problems being solved

- **Uniform mTLS** between workloads without application changes.
- **Identity-based authorization** at every hop (AZ-06), default deny.
- **Certificate distribution and rotation** to thousands of short-lived pods.
- **End-user token validation** close to the workload.
- **Consistent policy** across clusters and teams, managed as code.

## 36.2 Foundations

### 36.2.1 Where this sits

<!-- html-figure: ch36-where -->
<!-- static-only -->
![Figure 36.0 — Where service mesh identity and security sit in the authorization architecture (CD-5)](../../diagrams/canonical/CD-5.svg)

Highlighted in the interactive edition: Service mesh (C-21); Service; Policy decision (C-15); Policy administration (C-14); API gateway (C-18); Decision log (C-38); SIEM / ITDR (C-29).
<!-- /static-only -->

*Figure 36.0 — Where service mesh identity and security sit in the authorization architecture (CD-5).*


Figure 36.0 places the service mesh C-21 where it acts: as an enforcement point of the authorization architecture, beside the API gateway C-18 at the edge and the services themselves. The mesh's policies are authored as code in the policy repository — Enterprise One generates them from the service catalogue and checks them in CI (C-14; Chapter 25) — and istiod turns them into Envoy configuration; each receiving proxy then decides on the peer's SPIFFE ID, method and path (AZ-06), and, for the few policies that need business context, asks the policy decision service C-15 through a CUSTOM ext_authz call (Chapter 27). Behind it, the service still makes the transaction decision from the Txn-Token (AZ-02; Chapter 30). Decisions and denials go to C-38 and C-29. The mesh's *identity* comes from the machine identity architecture (CD-6, Figure 32.0): SPIRE agents deliver X.509-SVIDs to Envoy over SDS under the production trust domain TB-4 (AF-09; Chapter 32), anchored in the private PKI (Chapter 31). The customer's access token, validated at C-18 (AZ-01), can be validated again by RequestAuthentication at edge-facing services, but it is never the identity of a hop. This chapter extends flagship scenario FS-05 (Section 30.5.3) at the proxies in Section 36.5.3, and argues in Section 36.7.3 that a service mesh is not always required.

### 36.2.2 Before you read

- **Chapter 30** — service-to-service authentication and authorization; the two questions at every hop.
- **Chapter 32** — SPIFFE IDs, SVIDs, SDS from the SPIRE agent.
- **Chapter 27** — layered enforcement; parser differentials.
- **Chapter 31** — mutual TLS.

### 36.2.3 Key terms

| Term | Meaning |
|---|---|
| Control plane | Components that configure the proxies and issue identities (istiod). |
| Data plane | Proxies that carry and enforce traffic: Envoy sidecars, or ztunnel and waypoints in ambient mode. |
| SDS | Envoy's Secret Discovery Service: certificates and keys delivered dynamically to the proxy. |
| PeerAuthentication | Istio resource setting the mTLS mode (STRICT, PERMISSIVE, DISABLE, UNSET) for the mesh, a namespace, a workload or a port. |
| RequestAuthentication | Istio resource defining JWT validation rules for end-user tokens. |
| AuthorizationPolicy | Istio resource with an action (ALLOW, DENY, AUDIT, CUSTOM) and rules over source, operation and conditions. |
| `source.principal` | The peer's identity from mTLS, written without the `spiffe://` prefix: `prod.enterprise-one.example/ns/payments/sa/payments-api`. |
| `request.auth.principal` | The end-user identity from a validated JWT (issuer/subject). |
| Trust domain alias | A previous trust domain that policies treat as equivalent during migration. |

*Table 36.1 — Service mesh security terms.*

## 36.3 Mental models

### 36.3.1 The proxy is the PEP; the mesh is the PAP

Every request passes a proxy that terminates mTLS, knows the peer's identity, and evaluates policy pushed from the control plane. The proxy is a policy enforcement point in exactly Chapter 27's sense, and the mesh's configuration repository is a policy administration point: changes to it are changes to authorization, to be reviewed, tested (Lab 24) and audited.

**Rule:** manage mesh security resources as policy code, with tests and review, generated where possible from the service catalogue.

### 36.3.2 PERMISSIVE is a migration state, not a configuration

PERMISSIVE accepts both mTLS and plaintext. Plaintext requests carry no peer identity, so principal-based policies deny them — but policies that do not mention principals (allow by path, by namespace absence, or no policy at all) admit them. A namespace left PERMISSIVE after migration is an unauthenticated side door.

**Rule:** run STRICT mesh-wide, use PERMISSIVE only for a bounded migration with a removal date, and alert on plaintext traffic.

### 36.3.3 Default deny, allow by identity

With no AuthorizationPolicy, Istio allows every request. With at least one ALLOW policy selecting a workload, requests must match one; DENY policies are evaluated before ALLOW and win. The safe pattern is a namespace-wide `allow-nothing` (an ALLOW policy with an empty spec) plus narrow ALLOW policies naming principals, methods and paths.

**Rule:** start every namespace with `allow-nothing`, allow by `principals` and operation, and never allow by exclusion (`notPrincipals`, `notPaths`).

### 36.3.4 The mesh authenticates the hop, not the user

mTLS tells the proxy which *workload* is calling. The end user, if any, must arrive in a token validated by RequestAuthentication — which, by design, accepts requests that carry no token at all. Requiring a user is a separate authorization rule.

**Rule:** pair every RequestAuthentication with an AuthorizationPolicy that requires a request principal where a user is expected.

## 36.4 Mechanics

### 36.4.1 Architecture: control plane and data plane

Figure 36.1 shows Enterprise One's mesh.

```mermaid
flowchart LR
    subgraph CP["Control plane"]
        ISTIOD["istiod<br/>config translation, xDS"]
        REPO["Policy repository<br/>generated from service catalogue"]
    end
    subgraph TB4["TB-4 trust domain prod.enterprise-one.example"]
        subgraph N1["Node"]
            SA["SPIRE Agent<br/>Workload API and SDS"]
            E1["Envoy sidecar<br/>payments-api"]
            E2["Envoy sidecar<br/>ledger"]
            ZT["ztunnel (ambient)<br/>L4 mTLS for ambient namespaces"]
        end
        WP["waypoint proxy<br/>L7 policy for ambient services"]
    end
    REPO --> ISTIOD
    ISTIOD -- "listeners, routes, RBAC filters" --> E1
    ISTIOD -- "config" --> E2
    ISTIOD -- "config" --> ZT
    SA -- "SDS X.509-SVID and bundle" --> E1
    SA -- "SDS" --> E2
    E1 -- "mTLS with SVIDs, AuthorizationPolicy at ledger" --> E2
    ZT -- "HBONE mTLS" --> WP
    ISTIOD -. "telemetry and decisions" .-> SIEM["SIEM C-29"]
```
<!-- html-figure: ch36-mmd-1 -->

*Figure 36.1 — Enterprise One's Istio mesh (C-21): istiod configures sidecars, ztunnel and waypoints from the policy repository; SPIRE agents deliver X.509-SVIDs over SDS (ADR-003); every hop is mTLS with authorization at the receiving proxy (AZ-06, TB-4).*

**istiod** watches Kubernetes and Istio resources and pushes Envoy configuration over xDS. In **sidecar mode**, each pod's Envoy enforces both layer-4 and layer-7 policy. In **ambient mode**, ztunnel on each node carries mTLS and layer-4 authorization, and waypoints apply layer-7 policy (methods, paths, JWT claims) for services that need it; policies that need layer-7 attributes must be attached to a waypoint.

### 36.4.2 Workload identity and certificates

By default, istiod acts as a CA: the Istio agent in each pod generates a private key and a CSR, sends the CSR with the pod's credentials to istiod, istiod validates and signs it, and the agent delivers the certificate and key to Envoy over SDS, monitoring expiry and repeating the process for rotation. Identities are SPIFFE IDs derived from the Kubernetes service account, `spiffe://<trust-domain>/ns/<namespace>/sa/<service-account>`. Enterprise One instead configures the mesh to obtain identities from SPIRE: the SPIRE agent serves SDS on its Workload API socket and Envoy processes are attested as workloads, so meshed and non-meshed workloads share one identity namespace (ADR-003). Istio's CA can also chain to an enterprise intermediate; the key point either way is that the issuing key is part of TB-9.

### 36.4.3 Peer authentication

PeerAuthentication sets the mTLS mode: **STRICT** (mTLS only), **PERMISSIVE** (mTLS or plaintext), **DISABLE**, or **UNSET** (inherit; a mesh-wide policy with UNSET means PERMISSIVE). The narrowest policy applies — workload-specific, then namespace, then mesh (the policy named `default` in the root namespace, `istio-system`); workload policies can set different modes per port (`portLevelMtls`) for ports the workload declares; only one mesh-wide and one namespace-wide policy is honoured, and among several matching workload policies the oldest is used. Enterprise One's mesh-wide policy:

*Listing 36.1 — Mesh-wide STRICT mTLS (`labs/lab-24-istio-mtls/manifests/good/peer-authentication.yaml`; Istio security API v1; validated by Lab 24's checker, not applied).*

```yaml
# Mesh-wide STRICT mTLS: a PeerAuthentication named default in the root namespace applies to every workload.
apiVersion: security.istio.io/v1
kind: PeerAuthentication
metadata:
  name: default
  namespace: istio-system
spec:
  mtls:
    mode: STRICT
```

### 36.4.4 Request authentication

RequestAuthentication defines JWT rules — issuer, JWKS location, audiences — for a workload. Requests with an invalid token are rejected; requests **without** a token are accepted; the validated identity appears as `request.auth.principal` and claims as `request.auth.claims[...]` for authorization. Lab 24's payments API therefore pairs it with a DENY policy whose rule matches `notRequestPrincipals: ["*"]` — any request without a valid token — and a test shows that removing the DENY policy admits token-less requests.

### 36.4.5 Authorization policies

An AuthorizationPolicy selects workloads (or, in ambient mode, targets a waypoint or service), has an action, and lists rules of `from` (source: `principals`, `requestPrincipals`, `namespaces`, IP blocks, and their `not` forms), `to` (operation: hosts, ports, methods, paths, and their `not` forms) and `when` (conditions on attributes such as JWT claims). Evaluation is **CUSTOM**, then **DENY**, then **ALLOW**: a matching CUSTOM or DENY denies; if any ALLOW policy selects the workload, the request must match one; with no policies the request is allowed; AUDIT only logs. Listing 36.2 is Lab 24's teaching model of that evaluation.

*Listing 36.2 — Teaching model of PeerAuthentication and AuthorizationPolicy evaluation (excerpt of `labs/lab-24-istio-mtls/src/mesh_policy.py`; Python 3.13; teaching model, not Envoy)*

```python
def decide(docs: list[dict], req: Request, trust_domain: str = "prod.enterprise-one.example",
           aliases: tuple = ()) -> tuple[bool, str]:
    mode = mtls_mode(docs, req)
    if mode == "STRICT" and not req.mtls:
        return False, "connection rejected: STRICT mTLS and the client sent plaintext"
    if not req.mtls:
        req.peer = None                                                  # no peer identity without mTLS
    if req.jwt == "invalid":
        return False, "401: invalid JWT rejected by RequestAuthentication"
    alias_map = {a: trust_domain for a in aliases}
    policies = [d for d in docs if d["kind"] == "AuthorizationPolicy" and _selected(d, req)]
    for d in policies:
        if (d.get("spec") or {}).get("action") == "DENY" and any(_rule_matches(r, req, alias_map) for r in d["spec"].get("rules", [])):
            return False, f"denied by DENY policy {d['metadata']['name']}"
    allows = [d for d in policies if (d.get("spec") or {}).get("action", "ALLOW") == "ALLOW"]
    if not allows:
        return True, "allowed: no ALLOW policy selects this workload"
    for d in allows:
        if any(_rule_matches(r, req, alias_map) for r in (d.get("spec") or {}).get("rules", [])):
            return True, f"allowed by {d['metadata']['name']}"
    return False, "denied: no ALLOW policy matched"
```

Lab 24's checker flags the patterns the bulletins and Section 36.3 warn against: ALLOW by `notPrincipals`, path-based DENY (fragile to normalisation differences, Chapter 27), `principals: ["*"]` in ALLOW, principals from untrusted domains, unknown fields (a misspelt `method` silently matches nothing), and missing mesh-wide STRICT or namespace default deny.

### 36.4.6 Trust-domain migration and multi-cluster identity

Changing a mesh's trust domain — for example from the default `cluster.local` to `prod.enterprise-one.example` — changes every principal string. Istio's mesh configuration lets operators list **trust domain aliases**: identities in the trust domain and in each alias "will be treated the same in the Istio mesh", so policies naming either domain match peers presenting either (Istio MeshConfig reference and trust-domain migration task); Istio's task also recommends writing policy principals with `cluster.local` as a pointer to the current trust domain; the migration is: add the new trust domain with the old one as alias, reissue workload certificates under the new domain, update policies, then remove the alias. Lab 24 shows an old-domain principal denied without the alias and allowed with it. For **multi-cluster** meshes, clusters must share a root of trust (a common root CA, or a common SPIRE trust domain with nested servers as in Chapter 32) so that workloads in different clusters can validate each other; cross-network traffic passes through east-west gateways, which must not become a way around workload identity (Section 36.10.3).

### 36.4.7 Certificate rotation

Workload certificates are short-lived and rotated by the agent (Istio agent or SPIRE agent) before expiry and pushed over SDS without restarting Envoy. Root and intermediate rotation is a trust-bundle rollover (Chapter 35): distribute the new root to all proxies, switch issuance, remove the old root. Istio's bulletin ISTIO-SECURITY-2026-008 (21 October 2026) responded to the disclosure, on 20 October 2026, that the private keys of eight eMudhra intermediate CA certificates (including Sectigo cross-signs) were compromised: fixed releases (1.31.3, 1.30.7 and an exceptional 1.29.10) update the CA bundles the proxies use, and the bulletin notes that Envoy, Go and ztunnel do not enforce Certificate Transparency. The proxies' trust stores for outbound TLS are therefore part of the mesh's security configuration and need the same governance as its policies.

## 36.5 End-to-end flows

### 36.5.1 A call from payments-api to ledger (AF-12)

Figure 36.2 is interactive in the HTML edition and follows one request through the mesh, then five ways the mesh is bypassed or misconfigured.

<!-- html-figure: ch36-mesh-path -->
<!-- static-only -->
*Figure 36.2 — A request through sidecar proxies with STRICT mTLS and authorization, and five misconfigurations. Interactive in the HTML edition.*

| Step | Normal request | Misconfiguration and outcome |
|---|---|---|
| 1 | payments-api sends POST /entries to ledger; its sidecar intercepts | Pod without a sidecar sends plaintext → STRICT rejects the connection |
| 2 | Sidecar presents payments-api's SVID; ledger's sidecar validates it against the bundle | Namespace left PERMISSIVE → plaintext accepted, no principal; only principal-based rules protect it |
| 3 | DENY policies: analytics namespace? no | ALLOW with `notPrincipals` → every other identity allowed, including new ones |
| 4 | ALLOW policies: `ledger-post-entries` matches principal, method, path | Misspelt `method` field → rule matches nothing (Lab 24 checker: unknown field) |
| 5 | Request reaches ledger, which still checks the Txn-Token (Chapter 30) | Port-level STRICT ignored for a PERMISSIVE workload (ISTIO-SECURITY-2026-009) → plaintext on a protected port |
<!-- /static-only -->

### 36.5.2 Adopting STRICT in a namespace

The platform team inventories plaintext traffic into `payments` from mesh telemetry, moves the remaining clients into the mesh, sets the namespace PERMISSIVE with an expiry date only where necessary, adds `allow-nothing` and catalogue-generated ALLOW policies in audit-first fashion (AUDIT action or shadow evaluation), then switches to STRICT and removes the PERMISSIVE policy. Lab 24's checker runs on every change and fails the pipeline if a production namespace contains PERMISSIVE.

### 36.5.3 FS-05 at the proxies — from catalogue edge to enforced decision: a complete walkthrough

Section 30.5.3 (FS-05) states that `ledger`'s sidecar allows only `payments-api` for `post-entry`. This walkthrough follows that rule from the service catalogue to the decision, using Lab 24's manifests.

1. **Catalogue edge (service catalogue → C-14).** The catalogue records that `payments-api` may call `ledger` with `POST /entries`. The policy generator in the repository turns the edge into the AuthorizationPolicy `ledger-post-entries` (ALLOW, principal `prod.enterprise-one.example/ns/payments/sa/payments-api`, method `POST`, path `/entries`); the namespace already carries `allow-nothing`, and `ledger-deny-analytics` denies the analytics namespace by identity.
2. **Checks in CI (Lab 24 checker).** The change is rejected if any production namespace is PERMISSIVE, if an ALLOW uses `notPrincipals` or `principals: ["*"]`, if a principal names an untrusted domain, or if a field is unknown — a misspelt `method` would otherwise match nothing and silently deny or, in a DENY, silently allow. A reviewer from the owning team approves.
3. **Rollout (istiod → proxies).** After merge, istiod translates the policies into Envoy RBAC filter configuration and pushes it over xDS to `ledger`'s sidecar; new policies are first applied with the AUDIT action or in shadow, then enforced (Section 36.5.2). Configuration-sync status per proxy is monitored.
4. **Identity at both ends (AF-09).** Both sidecars hold X.509-SVIDs delivered by the SPIRE agent over SDS (Section 32.5.3); the mesh-wide PeerAuthentication `default` is STRICT.
5. **Connection.** `payments-api`'s sidecar opens mutual TLS to `ledger`'s; `ledger`'s proxy validates the client SVID against the bundle and extracts the principal. A plaintext connection would be refused here, before any policy runs.
6. **Evaluation at `ledger`'s proxy (AZ-06).** CUSTOM policies first (none for this route), then DENY (`ledger-deny-analytics` does not match), then ALLOW: because `ledger-post-entries` selects the workload, the request must match one ALLOW rule — principal, method and path all match. The request is forwarded to `ledger` with the peer identity.
7. **In-service decision.** `ledger` re-checks the peer and authorizes the transaction from the Txn-Token and its own limit (Section 30.5.3, step 7). The mesh never saw the amount.
8. **Records (C-38 → C-29).** The proxy's access log records source and destination principals, method, path, response code and the matching policy; denials are counted per principal pair; C-29 alerts on any plaintext connection, on new principal-to-service edges and on denial spikes.

**Failure branch — a protection that is configured but not applied.** Three cases show why every step above is checked rather than assumed. (a) *A namespace left PERMISSIVE* after a migration: a pod outside the mesh sends plaintext; there is no principal, so principal-based ALLOW rules do not match and `allow-nothing` still denies — but any rule written on namespaces, IP blocks or paths alone would have admitted it. Step 2's checker exists to keep PERMISSIVE out of production. (b) *A product bug*: in ISTIO-SECURITY-2026-009, a port-level STRICT setting was skipped in ambient mode for workloads whose own mode was PERMISSIVE or DISABLE, so plaintext reached a port the configuration protected (Section 36.10.3). Configuration review could not catch it; telemetry (step 8's plaintext alert), patching within the supported window, and `ledger`'s own checks in step 7 limited it. (c) *An ambient service with layer-7 rules but no waypoint*: ztunnel enforces only layer 4, so a method-and-path rule is not enforced as written; the checker flags layer-7 rules on ambient services without a waypoint (Table 36.2). In every case the defence that held was a second, independent layer — which is why the mesh is never the only authorization for payments.

## 36.6 Failure modes

### 36.6.1 Operational failure modes

| Failure | Cause | Effect | Mitigation |
|---|---|---|---|
| Certificate issuance outage | istiod or SPIRE unavailable | New pods cannot start serving; rotations fail | HA control plane; certificate lifetimes above outage budget |
| Policy push lag | Large configuration, slow xDS | Stale policy at some proxies | Monitor config sync; staged rollout |
| Default deny breaks traffic | Missing ALLOW for a real dependency | Outages after rollout | Generate policies from the catalogue; AUDIT first |
| Trust-domain migration mismatch | Policies updated before certificates, or alias removed early | Denials across services | Alias during migration; telemetry gates |
| Sidecar not injected | Namespace label missing | Pod outside the mesh | Admission policy requiring injection or ambient enrolment |
| Ambient L7 policy without waypoint | Policy uses methods/paths on ztunnel-only service | Policy not enforced as intended | Checker for L7 rules on ambient services; attach waypoints |

*Table 36.2 — Operational failure modes of mesh security.*

### 36.6.2 Common mistakes

- Leaving PERMISSIVE on after migration.
- Relying on RequestAuthentication to "require a JWT".
- ALLOW policies by exclusion (`notPrincipals`, `notPaths`), or DENY lists over paths.
- Trusting identity headers (`X-Forwarded-Client-Cert`) set by applications rather than by the proxy.
- Treating mesh authorization as sufficient for payments; the service must still check transaction context (Chapter 30).
- One trust domain shared by production and non-production clusters.

## 36.7 Trade-offs

### 36.7.1 Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| Data plane | Sidecar · ambient | Ambient for new namespaces with L4-dominant policy; sidecar where per-pod L7 policy and mature tooling matter (Enterprise One's choice: ambient for channels and analytics, sidecar for payments in 2027) | Ambient: waypoint design; sidecar: resources |
| Identity source | istiod CA · istiod CA chained to enterprise PKI · SPIRE via SDS | SPIRE where non-mesh workloads need the same identities (ADR-003) | Integration and operations |
| Authorization location | Mesh only · mesh + service | Mesh for workload authorization; service for transaction authorization | Two policy layers |
| Policy authoring | Hand-written · generated from catalogue | Generated, reviewed, tested | Generator maintenance |
| External authorization | Mesh RBAC · CUSTOM with ext_authz to the PDP | CUSTOM for policies needing PDP context (Chapter 27) | Latency; PDP availability |

*Table 36.3 — Service mesh security decisions.*

### 36.7.2 Comparison with alternatives

Library-based mTLS (go-spiffe, java-spiffe) gives the same identity without proxies but requires every team to integrate and keep libraries current. Network policies (Kubernetes NetworkPolicy, Cilium) enforce L3/L4 reachability, not workload identity. Linkerd offers a simpler mesh with automatic mTLS; Cilium can provide identity-aware policy in the kernel; Istio offers the broadest policy model. A mesh does not replace application authorization: it answers "may this workload call this endpoint?", not "may this customer move this money?".

### 36.7.3 When not to use it

A service mesh is not always required. A mesh is one way to deliver workload identity, mTLS and per-hop policy; the identity and the policy are the requirements, not the proxies.

- **A small estate or a single team.** For a handful of services, library mTLS with SPIFFE (go-spiffe, java-spiffe) or with cert-manager certificates, plus authorization in the services, gives the same guarantees without a control plane, sidecars or waypoints to operate and patch. A mesh pays off when many teams, languages and services need uniform policy.
- **North-south traffic only.** If the requirement is to authenticate and authorize callers at the edge, an API gateway (C-18; Chapter 45) is the enforcement point; a mesh adds nothing for traffic that never goes east-west.
- **Workloads that cannot be meshed.** Batch jobs on VMs, databases, managed cloud services and third-party appliances sit outside the mesh. Give them SPIFFE identities through SPIRE agents (Chapter 32) or platform identity (Chapter 33); do not stretch the mesh with PERMISSIVE exceptions to reach them.
- **The mesh as the transaction or business authorization layer.** Mesh policies see principals, methods, paths and token claims; they do not see amounts, account ownership or relationships. Use the service and the PDP for those decisions (Chapters 27 and 30) — mTLS and peer policy do not solve authorization of the request itself (Chapter 31).
- **Network policy as a substitute.** Kubernetes NetworkPolicy and similar L3/L4 controls narrow reachability, but cannot tell two workloads on the same address range apart; keep them as an outer layer under identity-based policy, not as the identity layer.
- **Ambient mode where layer-7 policy is needed everywhere.** If most services need method, path or claim rules, ambient mode requires a waypoint for each of them, and the saving over sidecars shrinks while the design gains a failure mode (layer-7 rules silently unenforced without a waypoint). Use sidecars there, as Enterprise One does for payments.

## 36.8 Production reality

### 36.8.1 Architecture at Enterprise One

- **Mesh (C-21):** Istio on all production clusters; STRICT mesh-wide; `allow-nothing` in every namespace; ALLOW policies generated from the service catalogue; DENY policies by identity for known-bad sources.
- **Identity:** SPIRE via SDS (C-22), trust domain `prod.enterprise-one.example`; non-production in its own domain; aliases only during migrations.
- **Users:** RequestAuthentication for customer tokens at edge-facing services, with DENY for missing tokens; Txn-Tokens inside (Chapter 30).
- **PDP integration:** CUSTOM ext_authz to the PDP (C-15) for the few policies needing business context, with fail-closed for payments (AP-07).
- **Change control:** Lab 24-style checks in CI; staged rollout; AUDIT before enforce.

### 36.8.2 Operations, monitoring and performance

Monitor plaintext connections (should be zero under STRICT), RBAC denials by source and destination principal, policy sync status, certificate expiry and rotation errors at proxies, and new principal-to-service edges. Sidecars add per-hop latency and memory; ambient reduces per-pod overhead, with waypoints adding a hop only for services that need L7 policy. Track Istio security bulletins and patch within the supported release window.

## 36.9 Security

| Category | Content |
|---|---|
| Assets | Workload keys and certificates; mesh CA or SPIRE keys; policy repository; istiod; proxies |
| Threat actors | Attacker in a pod; attacker with namespace-level Kubernetes rights; insider changing policies; external attacker exploiting proxy parsing bugs |
| Entry points | Pods outside the mesh; PERMISSIVE ports; gateways; policy repository; istiod APIs |
| Trust boundaries | TB-4 (trust domain), namespace boundaries, control plane ↔ data plane |
| Attack scenarios | Plaintext through PERMISSIVE (Spoofing); parser differential bypass of path rules (Elevation of privilege); allow-by-exclusion admits new workloads (Elevation); gateway routing bypasses authorization (Elevation — Section 36.10.3); policy tampering (Tampering) |
| Preventive controls | STRICT; default deny; allow by principal; checker in CI; patched releases; separate trust domains |
| Detective controls | Plaintext and denial telemetry; new edges; policy change audit (Chapter 53) |
| Recovery | Revert policy; rotate CA; isolate namespaces (Chapter 56) |

*Table 36.4 — Service mesh threat model.*

## 36.10 Practice

### 36.10.1 Practical implementation: Lab 24

Lab 24 (`labs/lab-24-istio-mtls/`) provides Istio manifests — mesh-wide STRICT, namespace `allow-nothing`, ledger ALLOW by principal and operation, DENY by namespace, RequestAuthentication with a DENY for missing tokens, mesh config with a trust-domain alias — and a deliberately vulnerable set. A checker validates them; a teaching model evaluates a request matrix. 12 tests. The manifests are validated and modelled by default; `make kind-mesh` applies them to Istio 1.32 on a local kind cluster. Run `make test`.

### 36.10.2 Exercises

1. Add an ambient-mode variant: attach the ledger's L7 policy to a waypoint (`targetRefs`) and extend the checker to flag L7 rules on services without one.
2. Model `when` conditions on `request.auth.claims[acr]` and require `aal2` for `POST /payments`.
3. Write the generator from a service-catalogue YAML of allowed edges to AuthorizationPolicies, with a test that every catalogue edge is allowed and nothing else.
4. Add a CUSTOM policy calling the PDP via ext_authz in the model, with fail-closed behaviour when the PDP is down.
5. Plan the trust-domain migration from `cluster.local` to `prod.enterprise-one.example` for a cluster of 60 services, with telemetry gates for each phase.

### 36.10.3 Investigation

Istio's bulletin ISTIO-SECURITY-2026-009 (6 November 2026, CVSS 8.2) fixed ambient-mode bypasses in Istio 1.30.0–1.30.7 and 1.31.0–1.31.3 (fixed in 1.30.8 and 1.31.4): an operator-precedence error caused a port-level STRICT PeerAuthentication to be skipped, so plaintext traffic could reach a port that required mTLS, in meshes with a mesh-wide STRICT policy and a workload mode of PERMISSIVE or DISABLE; a second issue made `ipBlocks`, `notIpBlocks` and `source.ip` match the Envoy internal listener address instead of the client for waypoints and HBONE-receiving sidecars, so DENY rules on those fields could fail open (workaround: `remoteIpBlocks` and `remote.ip`). For comparison, ISTIO-SECURITY-2021-006 (11 May 2021, CVE-2021-31921, CVSS 10) allowed external clients to reach unexpected services, bypassing authorization, through gateways using `AUTO_PASSTHROUGH` routing. Analyse: why the safe configuration (mesh-wide STRICT) did not protect the port in the 2026 case; why Lab 24 tests the precedence explicitly and what a test matrix for every PeerAuthentication combination would look like; why identity-based rules (`principals`) were not affected by the IP-matching flaw while IP-based DENY rules were; why gateways are part of the authorization surface; and how the in-service checks of Chapter 30 limit the impact of any mesh-level bypass.

### 36.10.4 Architecture challenge

Enterprise One will connect its two production clusters in different regions into one multi-cluster mesh with ambient mode for most namespaces and sidecars for payments. Design identity and security for it: the shared trust domain and SPIRE topology, east-west gateways and their authorization, which policies run on ztunnel and which on waypoints, how a single policy repository targets both data planes, how to test policy equivalence across clusters, and how to roll out a CA rotation without downtime.

### 36.10.5 Review questions

1. What are the four PeerAuthentication modes and how is the applicable policy chosen?
2. Why does a PERMISSIVE namespace remain dangerous even with principal-based ALLOW policies elsewhere?
3. In what order are AuthorizationPolicy actions evaluated, and what happens when no policy selects a workload?
4. Why does RequestAuthentication not require a token, and how do you require one?
5. How do trust domain aliases support migration?
6. What changes between sidecar and ambient mode for where L7 policy is enforced?

## Key takeaways

- The mesh proxy is a PEP and the mesh configuration a PAP: manage it as tested policy code.
- STRICT mesh-wide; PERMISSIVE only for bounded migrations.
- Default deny per namespace; allow by principal and operation; never by exclusion.
- RequestAuthentication validates tokens but does not require them; add a DENY for missing principals.
- Meshes authenticate workloads; services still authorize transactions — and bulletins show why both layers matter.

## Further reading

- Istio documentation — *Security* concepts, PeerAuthentication, RequestAuthentication, AuthorizationPolicy and trust domain migration.
- Istio security bulletins — read 2021-006, 2021-008 and 2026-009 together.
- NIST SP 800-207A — Zero Trust access control for cloud-native applications with service meshes.
- SPIRE documentation — SDS integration for Envoy.

## Official references

- Istio, *Security* (concepts), accessed 2026-11-23 [ISTIO-SECURITY-CONCEPTS].
- Istio, *Supported Releases*, accessed 2026-11-23 [ISTIO-RELEASES].
- Istio, *Fast, Secure, and Simple: Istio's Ambient Mode Reaches General Availability in v1.24*, November 2024 [ISTIO-AMBIENT-GA].
- Istio, *ISTIO-SECURITY-2026-009*, 6 November 2026; *ISTIO-SECURITY-2021-006* (CVE-2021-31921), 11 May 2021 [ISTIO-2026-009], [ISTIO-2021-006].
- NIST SP 800-207A, *A Zero Trust Architecture Model for Access Control in Cloud-Native Applications in Multi-Location Environments*, NIST Final, September 2023 [NIST-SP-800-207A].
- SPIRE, *Configuring SPIRE Agent* (SDS), accessed 2026-11-23 [SPIRE-DOCS].
