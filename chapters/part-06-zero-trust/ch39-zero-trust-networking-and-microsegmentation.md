---
chapter: "39"
title: "Zero Trust Networking and Microsegmentation"
part: "VI"
status: COMPLETE
version: 0.1.3
standards_checked: 2026-11-23
depth: Focused
omitted_template_sections:
  - "SP 800-207 components and deployment models: Chapter 38"
  - "Service mesh mechanics (PeerAuthentication, AuthorizationPolicy evaluation): Chapter 36"
  - "API gateway enforcement: Chapter 45"
  - "Device network access with 802.1X: Chapter 31A"
enterprise_one_elements: [C-01, C-06, C-10, C-11, C-15, C-18, C-19, C-20, C-21, C-22, C-31, C-32, C-38, C-29, AP-01, AP-07, TB-0, TB-4, TB-5, TB-6, AF-01, AF-03, AF-06, AF-08, AF-12, AZ-06, R-07]
labs: ["26", "30"]
code: [labs/lab-26-identity-aware-proxy/src/iap.py, labs/lab-30-mesh-zero-trust/src/generate.py]
independent_review: "passed 2026-11-23"
structure: ten-part
editorial_rules: 2026-11-23
---

# Chapter 39 — Zero Trust Networking and Microsegmentation

## Chapter overview

Zero Trust removes network location as a reason for access, but networks do not disappear. Packets still flow north-south between users and applications and east-west between services; something still decides which flows are possible at all. This chapter is about the network side of Zero Trust: how segmentation narrows what is reachable, how identity-aware proxies and zero trust network access (ZTNA) replace the VPN for users, how microsegmentation and service meshes govern traffic inside, and where software-defined perimeters and secure access service edge (SASE) fit.

Its central claim is that the network and identity layers do different jobs. Network controls make things *unreachable*, which shrinks the attack surface and the blast radius; identity controls make the *decision*. Lab 26 builds an identity-aware proxy that requires a device certificate and an ID token and strips spoofable headers; Lab 30 generates default-deny mesh and network policy from the service catalogue and shows what network policy cannot do on its own. The investigation analyses the exploitation of Ivanti Connect Secure remote-access appliances in 2024 — the perimeter device as the target.

## Learning objectives

After studying this chapter you will be able to:

1. Distinguish network segmentation, microsegmentation and identity-based authorization, and say what each can and cannot enforce.
2. Explain how an identity-aware proxy works and why backends must trust only the proxy.
3. Compare VPN, ZTNA, software-defined perimeters and SASE.
4. Design north-south and east-west controls for a cloud-native estate.
5. Write default-deny network and mesh policy generated from a service catalogue.
6. Explain why remote-access appliances and connectors must be treated as perimeter devices.

## 39.1 Why

### 39.1.1 Historical background

Networks were segmented long before Zero Trust: DMZs between the internet and internal networks, VLANs per department, firewalls between data-centre zones. Each segment was a small perimeter with the same weakness as the large one — inside it, everything could reach everything — and firewall rules were written in addresses and ports, which say nothing about who is connecting. Remote users joined via **VPNs** that placed their device on an internal network, often a large one.

Three ideas then moved the network towards identity. **Software-defined perimeters** (SDP), specified by the Cloud Security Alliance — whose expanded version 2.0 appeared in March 2022 — hid services behind a controller that authenticates and authorizes a client before any connection to the service is possible. **Identity-aware access proxies**, as in BeyondCorp (Chapter 38), put every internal web application behind a proxy that decides per request on user and device. And the industry term **zero trust network access** (ZTNA) came to describe products that broker per-application access instead of network access; Gartner's 2019 introduction of **secure access service edge** (SASE) folded ZTNA together with other network security functions into cloud-delivered services. Inside data centres and clusters, **microsegmentation** — host-based firewalls, then Kubernetes network policies and service meshes — narrowed east-west traffic towards per-workload rules.

### 39.1.2 Problems being solved

- **Lateral movement** across flat networks after one compromise (R-07).
- **Remote access without network access**: users need applications, not subnets.
- **Exposed remote-access appliances** that terminate trust for whole networks.
- **East-west traffic decided by address**, which cannot tell two workloads apart.
- **Consistent policy** across offices, clouds, clusters and SaaS.

## 39.2 Foundations

### 39.2.1 Where this sits

<!-- html-figure: ch39-where -->
<!-- static-only -->
![Figure 39.0 — Where Zero Trust networking and microsegmentation sit in the Zero Trust reference architecture (CD-7)](../../diagrams/canonical/CD-7.svg)

Highlighted in the interactive edition: Subject on device; Edge filtering; Policy enforcement (C-19); Enterprise resource; Policy administrator; Device posture (C-31).
<!-- /static-only -->

*Figure 39.0 — Where Zero Trust networking and microsegmentation sit in the Zero Trust reference architecture (CD-7).*

Figure 39.0 highlights the path a packet takes in canonical diagram CD-7: from the subject's device through **edge filtering** at TB-0 (DDoS protection, WAF, rate limits — retained, as Chapter 37 insists), to the **policy enforcement point**, and only then to the resource. For workforce users that PEP is the identity-aware proxy C-19, which authenticates the device by its certificate from device management C-31 (Chapter 31A) and the user by an ID token from the workforce IdP C-01 (AF-01), and asks the policy engine C-15 through the policy administrator (Chapter 38). For partners and customers calling APIs the PEP is the gateway C-18 (Chapter 45). Inside the EKS clusters C-20, east-west traffic between services crosses two layers: Kubernetes network policy narrows reachability, and the mesh C-21 decides on SPIFFE identities issued by SPIRE C-22 (AF-12, AZ-06; Chapters 32 and 36). Office networks authenticate devices with 802.1X via network access control C-32 (AF-08), and AWS account boundaries TB-5 with security groups segment cloud networks (C-10). Legacy Kerberos applications (AF-03, Chapter 18) are reached through C-19 rather than the VPN as they are modernised. Decisions go to C-38 and C-29. This chapter also carries Chapter 37's correction that Zero Trust does not eliminate perimeter controls (Section 39.7.3).

### 39.2.2 Before you read

- **Chapter 37** — principles; **Chapter 38** — PE, PA, PEP and deployment models.
- **Chapter 36** — mesh identity and authorization policies.
- **Chapter 31A** — device certificates and 802.1X.
- **Chapter 16** — OIDC sign-in at a relying party (the proxy is one).

### 39.2.3 Key terms

| Term | Meaning |
|---|---|
| North-south traffic | Traffic between clients outside a zone and services inside it (users to applications, partners to APIs). |
| East-west traffic | Traffic between services inside the environment. |
| Network segmentation | Dividing a network into zones with controlled flows between them (VLANs, subnets, VPCs, firewalls). |
| Microsegmentation | Segmentation down to individual workloads, usually with policy expressed in workload labels or identities rather than addresses. |
| Identity-aware proxy (IAP) | A reverse proxy that authenticates users and devices and authorizes each request before forwarding it to an application (C-19). |
| ZTNA | Zero trust network access: per-application access brokered after authentication and authorization, instead of network-level access. |
| Software-defined perimeter (SDP) | CSA architecture in which a controller authorizes clients before they can connect to otherwise unreachable services. |
| SASE | Secure access service edge: network security functions (including ZTNA) delivered as cloud services close to users. |
| Connector | An outbound-only component inside a private network that lets a ZTNA service reach applications without inbound ports. |
| NetworkPolicy | Kubernetes resource that selects pods by labels and allows ingress/egress flows; pods selected by no policy accept all traffic. |

*Table 39.1 — Zero Trust networking terms.*

## 39.3 Mental models

### 39.3.1 Unreachable is a control; reachable is not a permission

Making a service unreachable removes it from the attack surface: no exploit, no credential stuffing, no reconnaissance. Making it reachable grants nothing — the decision is still needed. Networks are excellent at the first job and unable to do the second.

**Rule:** use the network to make everything unreachable except through a PEP; use identity at the PEP to decide.

### 39.3.2 North-south at the proxy, east-west at the workload

User traffic converges on a few entry points where a proxy can authenticate devices and users. Service traffic is many-to-many and fast; the decision belongs at the receiving workload, on the caller's workload identity.

**Rule:** put user decisions at the identity-aware proxy or gateway and service decisions at the receiving workload's proxy or library; never route east-west traffic through a central chokepoint to make a decision.

### 39.3.3 Name segments by identity, not by address

Addresses change with every pod, autoscaling event and cloud migration; identities do not. A rule "payments-api may call ledger" survives redeployment; "10.4.2.0/24 may reach 10.4.7.15:8080" does not, and it admits whatever happens to have the address.

**Rule:** write east-west policy in workload identities (SPIFFE IDs, labels bound to service accounts), and treat address-based rules as an outer layer.

### 39.3.4 Every connector is a perimeter device

ZTNA connectors, VPN concentrators, identity-aware proxies and SASE points of presence terminate connections from the internet and hold credentials for what is behind them. They are attractive targets precisely because they are trusted.

**Rule:** patch, monitor and harden every internet-facing access component as a tier-0 system, and limit what each one can reach behind it.

### 39.3.5 Two layers, two failure modes

Network policy fails open when nothing selects a workload; identity policy fails when the identity is stolen or the policy is wrong. Together they fail only when both fail.

**Rule:** run network default-deny and identity default-deny together, generated from the same catalogue, so that neither has to be perfect.

## 39.4 Mechanics

### 39.4.1 Network segmentation

Classic segmentation divides networks into zones — subnets and VLANs on premises, VPCs and subnets in clouds — and controls flows between zones with firewalls or security groups. It remains valuable for three reasons: it bounds blast radius when identity controls fail, it keeps regulated environments (cardholder data, the administration plane TB-8) in scope boundaries auditors recognise, and it protects systems that cannot authenticate at all (Chapter 37, Section 37.7.3). Its limits are coarseness (a zone contains many workloads) and the address-based rule language.

### 39.4.2 Microsegmentation

Microsegmentation applies policy per workload. On hosts it is a host firewall managed centrally; in Kubernetes it is **NetworkPolicy**, which selects pods by labels and allows ingress and egress flows by pod and namespace labels, IP blocks and ports. Two semantics matter: a pod selected by no policy accepts all traffic, and policies are additive allow-lists — so default deny is a policy that selects every pod in a namespace and allows nothing, plus allow policies per flow (Lab 30). Some network plugins, such as Cilium, derive a numeric identity from workload labels and enforce on it, which narrows but does not remove the gap between a label and a cryptographic identity. In clouds, security groups that reference other security groups (rather than addresses) are a form of microsegmentation by role.

The limit of all of these is the same: they decide on labels, addresses or groups that an attacker with deployment rights, or a compromised workload carrying the right label, can satisfy. Lab 30's test shows it: a pod carrying `app: payments-api` passes the network policy towards the ledger; only the mesh's check of its SPIFFE ID refuses it.

### 39.4.3 Software-defined perimeter

The CSA's SDP architecture separates a **controller** from **initiating hosts** (clients) and **accepting hosts** (services). An initiating host authenticates to the controller, which applies policy and tells the accepting hosts to admit that client; until then the accepting hosts accept no connections from it, so services are invisible to unauthorised clients. The specification protects connections to its components with **single packet authorization** (SPA): a controller or accepting host answers nothing until it has received a valid, cryptographically protected packet from the client, and version 2.0 revised the recommended SPA message format, adding a nonce and a timestamp so that a captured packet cannot be replayed. SDP is SP 800-207's "network infrastructure and software defined perimeters" approach made concrete (Chapter 38); many ZTNA products follow its shape.

### 39.4.4 Identity-aware proxies

An identity-aware proxy is a reverse proxy that is also an OIDC relying party and a PEP. For each request it establishes the device's identity (a client certificate, or posture reported by an agent), the user's identity (an ID token or session from the IdP), evaluates policy for the route, and forwards to the application with an assertion of who the user is. Three implementation details decide whether it is secure:

1. **Default deny for unknown routes**: a new application is unreachable until it has a policy.
2. **Header hygiene**: any identity header the client sends must be stripped before forwarding; otherwise a client can claim to be anyone.
3. **Backends trust only the proxy**: the application must refuse requests that did not come through the proxy — by accepting only a signed, short-lived, audience-restricted assertion from it, and ideally by being unreachable except from the proxy.

Listing 39.1 is Lab 26's route policy.

*Listing 39.1 — Identity-aware proxy policy: route, device certificate, ID token, device ownership and compliance, group (excerpt of `labs/lab-26-identity-aware-proxy/src/iap.py`; Python 3.13; teaching code).*

```python
def evaluate(self, path: str, token: str | None, device_cn: str | None, now: float) -> tuple[dict | None, str]:
    r = self.route(path)
    if r is None:
        return None, "no route: default deny"
    if not device_cn:
        return None, "no device certificate"
    if not token:
        return None, "no ID token: redirect to sign-in"
    try:
        c = jwt.decode(token, self.idp_key, algorithms=["EdDSA"], audience=self.audience, issuer=self.issuer,
                       options={"require": ["exp", "iat", "sub", "auth_time"]})
    except jwt.ExpiredSignatureError:
        return None, "ID token expired: redirect to sign-in"
    except jwt.InvalidTokenError as e:
        return None, f"ID token rejected: {type(e).__name__}"
    if now - c["auth_time"] > self.max_auth_age:
        return None, "authentication too old: reauthenticate"
    dev = self.devices.get(device_cn)
    if dev is None or dev.get("owner") != c["sub"]:
        return None, "device is not registered to this user"
    if r.get("require_compliant") and not dev.get("compliant"):
        return None, "device is not compliant"
    if r["group"] not in c.get("groups", []):
        return None, "user lacks the application's group"
    return {**r, "sub": c["sub"], "email": c.get("email"), "groups": c.get("groups", []), "device": device_cn}, "allowed"
```

Two checks are easy to miss: the device must be registered to the *same* user as the token (a stolen device certificate with someone else's token is refused), and authentication older than eight hours requires a fresh sign-in even when the token itself is valid (illustrative limit).

### 39.4.5 ZTNA

ZTNA products broker per-application access. Their common architecture has a cloud or on-premises broker that authenticates users (federated to the IdP) and evaluates policy, **connectors** inside private networks that make outbound-only connections to the broker so that applications need no inbound ports, and optionally an **agent** on managed devices that carries non-web protocols and reports posture. Agentless access through a browser suits unmanaged devices and contractors (SP 800-207's resource-portal model); agent-based access suits managed devices and thick clients (the device-agent/gateway model). ZTNA differs from a VPN in what the user receives: a session to one application rather than an address on a network.

### 39.4.6 SASE

SASE bundles network security functions — ZTNA, secure web gateways, cloud access security brokers, firewall as a service — with wide-area networking, delivered from a provider's points of presence close to users. For identity, the relevant facts are that the SASE provider becomes a PEP (and often a PA) for traffic it carries, that it must be federated to the enterprise IdP and fed device posture, and that it sees decrypted traffic for the functions that inspect content. Those are trust decisions about a supplier, to be weighed against the operational benefits.

### 39.4.7 North-south and east-west security

| Aspect | North-south (users, partners → applications) | East-west (service → service) |
|---|---|---|
| Typical PEP | Identity-aware proxy C-19; API gateway C-18 | Mesh proxy C-21 or library at the receiving workload |
| Subject identity | User (ID token, session) + device certificate | Workload SPIFFE ID (X.509-SVID) |
| Decision granularity | Per session or per request | Per call |
| Network layer | Edge filtering; applications unreachable except through the PEP | NetworkPolicy default deny; security groups by role |
| Typical failure | Header spoofing; direct backend access; stale sessions | Allow-by-exclusion; PERMISSIVE mode; label impostors |
| Enterprise One labs | Lab 26 | Labs 24 and 30 |

*Table 39.2 — North-south and east-west controls compared.*

### 39.4.8 Cloud network identity and workload isolation

Clouds add identity to networks in two ways. Network constructs can reference identity-like groupings — security groups referencing security groups, firewall rules on service accounts or tags — which is microsegmentation by role. And service-to-service calls can carry cloud identity directly — signed requests with workload credentials (Chapter 33) — which moves the decision from the network to the receiving service. Workload **isolation** uses the strongest boundary the platform offers for the risk: separate AWS accounts for production, non-production and security tooling (TB-5), separate clusters for workloads with different trust levels, namespaces with default-deny policy for teams within a cluster, and sandboxed runtimes for untrusted code. Isolation is not authorization, but it decides how far a failure of authorization can spread.

### 39.4.9 Network policy enforcement from the catalogue

Default deny breaks real dependencies unless the allowed flows are known. Enterprise One generates both layers from its service catalogue — the same source that drives SPIRE registration and mesh policy (Chapters 32 and 36). Lab 30's generator emits, per namespace, a mesh `allow-nothing` and a Kubernetes default-deny ingress policy, and per callee one mesh ALLOW naming each caller's SPIFFE principal, methods and paths, and one NetworkPolicy ingress rule naming each caller's namespace and pod labels and the callee's port. Its tests prove the policy equals the catalogue: every edge allowed, every other pair denied.

*Listing 39.2 — Generating default-deny mesh and network policy from the service catalogue (excerpt of `labs/lab-30-mesh-zero-trust/src/generate.py`; Python 3.13; teaching code).*

```python
def generate(cat: dict) -> tuple[list[dict], list[dict]]:
    td, svcs = cat["trust_domain"], {s["name"]: s for s in cat["services"]}
    namespaces = sorted({s["namespace"] for s in svcs.values()})
    mesh = [{"apiVersion": "security.istio.io/v1", "kind": "PeerAuthentication",
             "metadata": {"name": "default", "namespace": "istio-system"}, "spec": {"mtls": {"mode": "STRICT"}}}]
    net = []
    for ns in namespaces:
        mesh.append({"apiVersion": "security.istio.io/v1", "kind": "AuthorizationPolicy",
                     "metadata": {"name": "allow-nothing", "namespace": ns}, "spec": {}})
        net.append({"apiVersion": "networking.k8s.io/v1", "kind": "NetworkPolicy",
                    "metadata": {"name": "default-deny-ingress", "namespace": ns},
                    "spec": {"podSelector": {}, "policyTypes": ["Ingress"]}})
    by_target: dict[str, list] = {}
    for e in cat["edges"]:
        if e["from"] not in svcs or e["to"] not in svcs:
            raise ValueError(f"edge {e} names a service that is not in the catalogue")
        by_target.setdefault(e["to"], []).append(e)
    for target, edges in sorted(by_target.items()):
        t = svcs[target]
        rules = [{"from": [{"source": {"principals": [principal(td, svcs[e["from"]])]}}],
                  "to": [{"operation": {"methods": e["methods"], "paths": e["paths"]}}]} for e in edges]
        mesh.append({"apiVersion": "security.istio.io/v1", "kind": "AuthorizationPolicy",
                     "metadata": {"name": f"{target}-catalogue", "namespace": t["namespace"]},
                     "spec": {"selector": {"matchLabels": {"app": target}}, "action": "ALLOW", "rules": rules}})
        net.append({"apiVersion": "networking.k8s.io/v1", "kind": "NetworkPolicy",
                    "metadata": {"name": f"{target}-ingress", "namespace": t["namespace"]},
                    "spec": {"podSelector": {"matchLabels": {"app": target}}, "policyTypes": ["Ingress"],
                             "ingress": [{"from": [{"namespaceSelector": {"matchLabels": {"kubernetes.io/metadata.name": svcs[e["from"]]["namespace"]}},
                                                    "podSelector": {"matchLabels": {"app": e["from"]}}} for e in edges],
                                          "ports": [{"protocol": "TCP", "port": t["port"]}]}]}})
    return mesh, net
```

## 39.5 End-to-end flows

### 39.5.1 Layers on one path

Figure 39.1 shows the layers a contractor's request crosses, north-south then east-west.

```mermaid
flowchart LR
    D["Contractor laptop<br/>device cert + proxy session (OIDC)"] --> E["Edge (TB-0)<br/>DDoS, WAF, rate limits"]
    E --> P["Identity-aware proxy C-19<br/>device + user + route policy"]
    P -- "signed assertion, aud vendor-portal" --> A["vendor-portal<br/>accepts only proxy assertions"]
    subgraph K["EKS cluster C-20, trust domain TB-4"]
        A -- "mTLS SVID" --> NP{"NetworkPolicy<br/>namespace + labels + port"}
        NP --> M{"Mesh policy at callee<br/>SPIFFE ID + method + path"}
        M --> S["supplier-records"]
    end
    P -.-> PE["Policy engine C-15"]
    P -.-> L["Decision logs C-38"]
    M -.-> L
```
<!-- html-figure: ch39-mmd-1 -->

*Figure 39.1 — The layers on one path: edge filtering, the identity-aware proxy (north-south), then network policy and mesh identity policy inside the cluster (east-west). Each layer narrows; the proxy and the mesh decide.*

### 39.5.2 Access architectures compared

Figure 39.2 is interactive in the HTML edition: four access architectures against six situations.

<!-- html-figure: ch39-access-models -->
<!-- static-only -->
*Figure 39.2 — Four network access architectures against six situations. Interactive in the HTML edition.*

| Situation | VPN, flat network | VPN + segmentation | ZTNA / identity-aware proxy | Proxy + identity microsegmentation |
|---|---|---|---|---|
| Stolen password and MFA fatigue | Exposed | Limited | Limited | Contained |
| Exploited remote-access appliance | Exposed | Exposed | Limited | Limited |
| Malware on a managed laptop scans hosts | Exposed | Limited | Contained | Contained |
| Contractor needs one application | Exposed | Limited | Contained | Contained |
| Compromised service calls the ledger | Exposed | Limited | Exposed | Contained |
| Volumetric DDoS on public endpoints | Limited | Limited | Limited | Limited |
<!-- /static-only -->

The last row is the point of Section 39.7.3: no access architecture removes the need for edge DDoS protection.

### 39.5.3 A contractor reaches one application, which calls one service: a complete walkthrough

A contractor from a supplier maintains Enterprise One's vendor-management portal for six weeks. She uses her own company's laptop, which Enterprise One enrolls in a light-touch device-management profile that issues a device certificate and reports posture (Chapter 31A). Her identity is a contractor identity in C-01, created by her Enterprise One sponsor through IGA C-11 with an end date six weeks ahead (Chapter 41); because she works on Enterprise One's own systems she is workforce, not a partner user of partner-facing applications (AF-06 through the broker C-06, Chapter 17). She enrolled a passkey on her laptop at onboarding.

1. **Edge (TB-0).** Her browser requests `vendor-portal.enterprise-one.example`. The name resolves to the proxy's public address; the edge filters the request (DDoS protection, WAF, rate limits). The portal's pods have no public address.
2. **Device (C-19 ← C-31).** C-19 requires a client certificate from the device CA; her laptop presents one issued at enrollment. C-19 looks the device up: registered to her contractor identity, compliant, posture 30 minutes old.
3. **User (C-19 ↔ C-01).** C-19 has no session for her, so it redirects to C-01 (OpenID Connect, AF-01); she signs in with her passkey and C-19, as relying party, receives an ID token carrying her contractor identity, the group `vendor-portal-contractors` and `auth_time`, and sets its own session cookie.
4. **Decision (C-19 → C-15).** The route `/` of `vendor-portal` requires the contractor group, a compliant device and an end date on the contractor identity in the future. The policy engine grants for 30 minutes (illustrative); C-19 records the decision with reasons.
5. **Forward (C-19 → vendor-portal).** C-19 strips every `X-E1-*` header she sent, mints a 60-second assertion for audience `vendor-portal` with her identity and device, and forwards. The portal verifies the assertion's signature, issuer, audience and expiry; it would refuse a request without one (Lab 26).
6. **East-west call (vendor-portal → supplier-records).** The portal needs her supplier's records. Its sidecar opens mutual TLS to `supplier-records` with the portal's SVID (AF-12). The packets pass the namespace's NetworkPolicy, because a rule admits pods labelled `app: vendor-portal` from the `procurement` namespace on port 8080 (Lab 30).
7. **Mesh decision (AZ-06).** At `supplier-records`' proxy, the mesh checks the caller's SPIFFE ID, method and path against the ALLOW policy generated from the catalogue: `vendor-portal` may `GET /suppliers/*`. Allowed. The service itself then restricts the records to her supplier, using the user context the portal passes in a transaction token (Chapter 30).
8. **Records (C-38 → C-29).** The proxy decision, the mesh decision and the service's data-scoping decision go to C-38 and C-29, joined by the request's trace identifier.
9. **End of engagement.** Six weeks later the contractor identity reaches its end date; C-11 disables it in C-01 and the leaver signals end her sessions (Chapter 41). Her next request fails at step 3 or 4; the device profile is retired by C-31.

She never received a network address inside Enterprise One, and nothing except the portal was reachable from her laptop.

**Failure branch — the side doors.** Two failures are common enough to design against. (a) *The direct path.* During a migration someone exposes the portal's service through an internal load balancer "for testing", reachable from the corporate network. An insider sends a request with `X-E1-User: procurement-admin`. Because the portal accepts only a signed proxy assertion for its audience, the header means nothing and the request is refused (Lab 26's test); a portal that trusted the header would have granted administrator access to anyone on that network. (b) *The label impostor.* An engineer with deploy rights in `procurement` runs a debug pod labelled `app: vendor-portal`. It passes the NetworkPolicy in step 6, because network policy decides on labels. It fails in step 7, because its SPIFFE ID is its own service account's, not the portal's (Lab 30's test). Each failure was stopped by the *other* layer — which is why both exist.

## 39.6 Failure modes

### 39.6.1 Operational failure modes

| Failure | Cause | Effect | Mitigation |
|---|---|---|---|
| Proxy or broker outage | Single region, capacity | Users cut off from applications | Multi-region PEPs; break-glass path for operations (Chapter 43) |
| Connector compromise | Internet-facing or outbound connector exploited | Attacker reaches what the connector can reach | Patch within days; limit connector reach; monitor connector behaviour |
| Default deny breaks traffic | Flows missing from the catalogue | Outages; teams disable policy | Observe mode first; generate from the catalogue; test equality (Lab 30) |
| Policy drift | Hand edits to network rules | Unreviewed reachability | Policy as code; reconcile running state with generated state |
| Unselected pods | No NetworkPolicy selects new pods | Pods accept all traffic | Namespace default-deny created with the namespace |
| Posture feed delay | Device management lag | Wrong device decisions at the proxy | Freshness limits (Lab 28) |

*Table 39.3 — Operational failure modes of Zero Trust networking.*

### 39.6.2 Common mistakes

- Applications reachable both through the proxy and directly.
- Trusting identity headers from the network instead of signed assertions.
- Allow rules by address range for east-west traffic.
- Treating NetworkPolicy as workload identity.
- Leaving the VPN in place "for now" without a list of what still needs it.
- Not patching ZTNA connectors and proxies as urgently as VPN appliances.

## 39.7 Trade-offs

### 39.7.1 Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| User remote access | VPN · ZTNA (agent) · identity-aware proxy (agentless) | Proxy for web apps; ZTNA agent for thick clients from managed devices; VPN only for a listed legacy residue | Agents need managed devices; proxies only carry HTTP |
| Broker location | Self-hosted · SASE/ZTNA service | Self-hosted where data must not transit a third party; service where coverage of many locations matters | Supplier sees traffic; self-hosting is operational load |
| East-west enforcement | Network policy · mesh identity policy · both | Both, generated from one catalogue (Enterprise One) | Two layers to operate |
| Segmentation granularity | Zone · namespace · workload | Workload for production services; zones for what cannot authenticate | Catalogue accuracy required |
| Rollout | Enforce at once · observe then enforce | Observe (audit mode, flow logs) first, then enforce per namespace | Slower, safer |

*Table 39.4 — Zero Trust networking decisions.*

### 39.7.2 Comparison with alternatives

A VPN gives network access, so security depends on everything reachable behind it; ZTNA and identity-aware proxies give application access. SDP and ZTNA overlap heavily — SDP is a specification, ZTNA a product category. Microsegmentation by network policy and by mesh are complementary (Section 39.3.5). SASE is a delivery model for these functions rather than a different architecture.

### 39.7.3 When not to use it

Zero Trust does not eliminate perimeter controls (Section 37.7.3); the point applies with special force to networking, where "Zero Trust" is often sold as the end of firewalls. The situations below are where ZTNA or microsegmentation is the wrong choice, or the wrong choice alone.

- **Removing edge protection.** The proxy, the broker and every public endpoint need DDoS protection, WAF and rate limits in front of them. Keep the edge (TB-0); Zero Trust changes what happens after it.
- **Protocols the proxy cannot carry well.** Real-time media, some UDP-based industrial protocols and legacy client-server applications work poorly through per-application brokers. Keep a narrowly scoped VPN or an enclave with a gateway (Chapter 38) for those, with a list and an owner.
- **Network engineering and infrastructure administration.** Engineers who manage routers, hypervisors and storage need network-level access by the nature of the job. Give it through privileged access paths — PAM session gateways and jump hosts on the administration plane (TB-8; Chapter 43) — not through ZTNA policies stretched to cover subnets.
- **Microsegmentation without a catalogue.** Default deny without an accurate list of flows breaks production and gets switched off. Where no catalogue exists, start with flow observation and zone-level segmentation; enforce per workload only once the generated policy matches observed traffic.
- **Latency- or throughput-critical east-west paths.** Storage replication, market-data feeds and similar flows may not tolerate extra proxy hops. Use library mTLS with SPIFFE identities and zone segmentation rather than a sidecar on every hop (Chapter 36, Section 36.7.3).
- **SASE where data may not transit the provider.** Inspection services see decrypted traffic. Where regulation or contracts forbid that for certain data, keep those flows on self-hosted PEPs or exclude them from inspection, and record the decision.
- **Segmentation as a substitute for identity.** A segment is still an implicit trust zone. Use it as the outer layer under identity-based decisions, never as the decision.

## 39.8 Production reality

### 39.8.1 Architecture at Enterprise One

- **Workforce access:** C-19 in two regions; device certificates required; agentless for web applications, agent for SSH and thick clients (Chapter 38, Section 38.5.3); the VPN serves a listed residue of 14 legacy applications (illustrative) with retirement dates.
- **Offices:** 802.1X on wired and wireless networks (AF-08); office networks have no privileged access to anything.
- **Clusters:** STRICT mTLS and `allow-nothing` per namespace; NetworkPolicy default deny per namespace; both generated from the service catalogue in CI (Lab 30 pattern); egress through controlled gateways.
- **Cloud:** separate AWS accounts per environment (TB-5); security groups reference roles, not addresses; no public addresses on workloads except through the edge.
- **Legacy enclave:** on-premises reporting systems behind the SSH gateway (Chapter 38) with host firewalls.

### 39.8.2 Operations and monitoring

Monitor: requests reaching applications without a proxy assertion (should be zero); applications with a public address outside the edge; NetworkPolicy and mesh policy drift from generated state; flows denied per namespace after each rollout; connector and proxy versions against advisories (patch window measured in days); VPN usage by application (to retire it).

## 39.9 Security

| Category | Content |
|---|---|
| Assets | Proxy and connector credentials; assertion signing keys; network and mesh policy; the catalogue |
| Threat actors | External attackers targeting internet-facing access components; insiders with deploy rights; compromised workloads |
| Entry points | Proxy, broker, connectors, VPN appliances; internal load balancers; the policy repository |
| Trust boundaries | TB-0 edge; proxy ↔ backend; namespace and cluster boundaries in TB-4; account boundaries TB-5 |
| Attack scenarios | Appliance or connector exploitation (Elevation of privilege); header spoofing via a direct path (Spoofing); label impostor pod (Spoofing); policy tampering (Tampering); DDoS on the proxy (Denial of service) |
| Preventive controls | Edge filtering; device certificates; signed proxy assertions; default deny at network and identity layers; generated policy |
| Detective controls | Direct-access attempts; drift detection; new east-west edges; appliance integrity checks |
| Recovery | Rebuild compromised appliances from known-good images; rotate credentials they held; revoke sessions (Chapter 56) |

*Table 39.5 — Zero Trust networking threat model.*

## 39.10 Practice

### 39.10.1 Practical implementation: Labs 26 and 30

**Lab 26** (`labs/lab-26-identity-aware-proxy/`) is an identity-aware proxy over real TLS 1.3 that requires a device certificate (no certificate, no TLS session), validates an EdDSA ID token, checks device ownership and compliance and the route's group, strips client identity headers and forwards with a 60-second signed assertion that backends require. 10 tests. The proxy is a Python teaching proxy rather than Envoy or oauth2-proxy, and it accepts a bearer ID token instead of running the OIDC redirect flow. **Lab 30** (`labs/lab-30-mesh-zero-trust/`) generates mesh and NetworkPolicy default deny from the catalogue and proves equality with Lab 24's checker and teaching model; 7 tests, including the label impostor. The generated policies are checked and modelled, not applied to a cluster. Run `make test` in each.

### 39.10.2 Exercises

1. Add a route to Lab 26 that allows non-compliant devices in a "limited" mode (read-only, no downloads) and pass the mode in the assertion.
2. Extend Lab 30 with egress policy: the ledger may call nothing; `payments-api` may call only `fraud-scoring` and `ledger`.
3. Make Lab 26's backend reachable only from the proxy by binding it to a Unix socket or a separate interface. Which test becomes redundant, and why keep it anyway?
4. Write the list of Enterprise One applications that still need the VPN (invent ten) with, for each, the replacement access path and its blocker.
5. Design the observation phase for microsegmentation of a namespace with no catalogue: which data, for how long, and what decides it is safe to enforce.

### 39.10.3 Investigation

On 10 January 2024 Ivanti disclosed two vulnerabilities in Ivanti Connect Secure and Ivanti Policy Secure gateways: CVE-2023-46805, an authentication bypass in the web component, and CVE-2024-21887, a command injection in the web components that an authenticated administrator could use to run arbitrary commands; used together, the first removes the authentication the second requires. CISA's Emergency Directive 24-01 required federal agencies to apply Ivanti's mitigation by 22 January 2024 and run Ivanti's external integrity checker, describing widespread and active exploitation by multiple threat actors who captured credentials, dropped web shells, moved laterally and limited the checker's effectiveness. Supplemental Direction V1 (31 January 2024) required agencies to disconnect all affected products by 11:59 PM on 2 February, to factory-reset and rebuild them before reconnecting, and to assume domain accounts were compromised — resetting passwords twice, revoking Kerberos tickets and cloud tokens; V2 (9 February) added CVE-2024-22024 and warned that a sophisticated actor might keep persistence that survives a factory reset. Analyse: why a remote-access appliance is a tier-0 system (Section 39.3.4); what the appliance could reach and which credentials it held, and how that explains the directive's instructions about domain accounts and cloud tokens; how the blast radius would differ behind an identity-aware proxy with outbound-only connectors and per-application policy; which detection signals (Chapter 55) would show appliance compromise; and why "replace the VPN with ZTNA" does not end the class of risk.

### 39.10.4 Architecture challenge

Enterprise One will retire its VPN within a year. Design the transition: inventory method for what uses the VPN and how; per-application target (proxy, agent/gateway, enclave, SaaS replacement); the device-posture requirements per class of user (employee, contractor, partner); how the remaining legacy protocols are handled; how internet-facing access components are hardened, monitored and patched; the cut-over plan by population; and the rollback criteria.

### 39.10.5 Review questions

1. What can network controls enforce, and what can they not?
2. Name the three implementation details that make an identity-aware proxy secure.
3. How does ZTNA differ from a VPN in what the user receives?
4. What happens to a Kubernetes pod that no NetworkPolicy selects?
5. Why can network policy not replace mesh identity policy? Give Lab 30's example.
6. Why are connectors and remote-access appliances tier-0 systems?

## Key takeaways

- The network makes things unreachable; identity decides. Use both, generated from one catalogue.
- Identity-aware proxies need default-deny routes, header stripping and backends that trust only signed proxy assertions.
- ZTNA gives application access, not network access; SASE is a delivery model, SDP a specification of the same idea.
- East-west policy belongs at the receiving workload, in workload identities; network policy is the outer layer.
- Every internet-facing access component is a perimeter device and a tier-0 system — and edge DDoS protection stays.

## Further reading

- NIST SP 800-207, Section 3.1.3 (network infrastructure and software-defined perimeters) and Section 3.2 (deployment models).
- Cloud Security Alliance, *Software-Defined Perimeter (SDP) Specification v2.0*, March 2022.
- Kubernetes documentation, *Network Policies*.
- CISA, *Emergency Directive 24-01* and its supplemental directions, January–February 2024.

## Official references

- NIST SP 800-207, *Zero Trust Architecture*, NIST Final, August 2020 [NIST-SP-800-207].
- Cloud Security Alliance, *Software-Defined Perimeter (SDP) Specification v2.0*, 10 March 2022 [CSA-SDP-2].
- CISA, *ED 24-01: Mitigate Ivanti Connect Secure and Ivanti Policy Secure Vulnerabilities*, January 2024, with Supplemental Directions V1 (31 January 2024) and V2 (9 February 2024) [CISA-ED-24-01].
- Kubernetes, *Network Policies*, accessed 2026-11-23 [K8S-NETPOL].
