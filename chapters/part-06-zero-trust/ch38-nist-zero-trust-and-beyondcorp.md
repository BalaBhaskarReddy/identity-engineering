---
chapter: "38"
title: "NIST Zero Trust and BeyondCorp"
part: "VI"
status: COMPLETE
version: 0.1.3
standards_checked: 2026-11-23
depth: Focused
omitted_template_sections:
  - "Zero Trust principles and maturity models: Chapter 37"
  - "Network deployment (ZTNA, SDP, microsegmentation): Chapter 39"
  - "Signals and re-evaluation in depth: Chapters 40 and 40A"
  - "SP 800-207A service-mesh model: summarised here, applied in Chapter 36"
enterprise_one_elements: [C-01, C-05, C-11, C-13, C-14, C-15, C-18, C-19, C-21, C-25, C-29, C-30, C-31, C-32, C-38, AP-01, AP-06, AP-07, TB-0, TB-6, TB-8, AF-01, AF-08, AZ-12, R-07]
labs: ["27"]
code: [labs/lab-27-zt-pe-pa-pep/src/zt.py, labs/lab-27-zt-pe-pa-pep/policy/zt.rego]
independent_review: "passed 2026-11-23"
structure: ten-part
editorial_rules: 2026-11-23
---

# Chapter 38 — NIST Zero Trust and BeyondCorp

## Chapter overview

Two documents shaped how the industry builds Zero Trust. Google's BeyondCorp articles, from 2014 onwards, showed a large enterprise removing its privileged corporate network and putting every internal application behind an access proxy that decided on the user and the device. NIST Special Publication 800-207 (2020) abstracted that experience, and others, into vendor-neutral vocabulary: a **policy engine** that decides, a **policy administrator** that acts on the decision, **policy enforcement points** that open and close the path, the **information sources** the engine relies on, a **trust algorithm**, and a set of **deployment models** for where the pieces sit.

This chapter explains each of these components and how they interact, maps them onto Enterprise One, and compares the deployment models. It reads BeyondCorp as the worked example behind the abstraction: device inventory, device certificates, an unprivileged network, an access proxy and an access control engine. Lab 27 builds the three NIST components with a real OPA policy engine. The investigation analyses Cloudflare's November 2023 incident, in which credentials that should have been rotated met an architecture that limited what they could reach.

## Learning objectives

After studying this chapter you will be able to:

1. Explain the roles of the policy engine, policy administrator and policy enforcement point, and why SP 800-207 separates them.
2. Describe the policy decision process and the variants of the trust algorithm.
3. Map SP 800-207's information sources to Enterprise One's systems.
4. Compare the three approaches and four deployment models of SP 800-207 and choose one for a given resource.
5. Identify BeyondCorp's components and their counterparts in SP 800-207.
6. Build and test a PE/PA/PEP chain (Lab 27).

## 38.1 Why

### 38.1.1 Historical background

Chapter 37 traced Zero Trust from de-perimeterisation to the federal mandates. Two steps in that history are this chapter's subject, and each answered the limits of what came before.

**BeyondCorp** answered the question "can an enterprise actually work without a trusted network?". Google began the programme in 2011 and described it in six USENIX *;login:* articles, the first — Rory Ward and Betsy Beyer's "BeyondCorp: A New Approach to Enterprise Security" — in December 2014, followed by "Design to Deployment at Google", "The Access Proxy", "Migrating to BeyondCorp: Maintaining Productivity While Improving Security", "The User Experience" and "Building a Healthy Fleet". Its principles were three: network location does not determine access; access is granted on what is known about the user and the device; all access is authenticated, authorized and encrypted. Its limitation as a model for others was that it was one company's system, described in that company's terms.

**NIST SP 800-207**, *Zero Trust Architecture* (August 2020), answered the next question: "what are the parts, in words every vendor and agency can share?". It defines Zero Trust and a Zero Trust architecture, states seven tenets (Table 37.2), names the logical components and their information sources, describes approaches and deployment models, and discusses the trust algorithm, threats and migration. It is deliberately conceptual: it does not specify protocols or products. NIST's National Cybersecurity Center of Excellence filled that gap with SP 1800-35, *Implementing a Zero Trust Architecture*, finalised in June 2025 with 19 example implementations built with 24 industry collaborators and mapped to the NIST Cybersecurity Framework and SP 800-53. For cloud-native applications, SP 800-207A (September 2023) describes access control for cloud-native applications with service meshes (Chapter 36).

### 38.1.2 Problems being solved

- **Shared vocabulary** for architects, auditors and vendors: what decides, what enforces, what informs.
- **Separation of decision from enforcement**, so that policy is central and enforcement is close to resources (AP-06).
- **A model of inputs**: which systems the decision depends on, and therefore which systems are security-critical.
- **Choices of deployment** for different resources, from web applications to legacy protocols and unmanaged devices.

## 38.2 Foundations

### 38.2.1 Where this sits

<!-- html-figure: ch38-where -->
<!-- static-only -->
![Figure 38.0 — Where the NIST SP 800-207 logical components sit in the Zero Trust reference architecture (CD-7)](../../diagrams/canonical/CD-7.svg)

Highlighted in the interactive edition: Policy engine (C-15); Policy administrator; Policy enforcement (C-19); Identity management (C-01); Device posture (C-31); PKI (C-25); Data access policy (C-14); Activity logs (C-38); Threat intelligence / SIEM (C-29); Enterprise resource.
<!-- /static-only -->

*Figure 38.0 — Where the NIST SP 800-207 logical components sit in the Zero Trust reference architecture (CD-7).*

Canonical diagram CD-7 *is* SP 800-207's logical architecture with Enterprise One's systems in each box, and Figure 38.0 highlights its decision machinery. The **policy engine** is Enterprise One's policy decision service C-15 (OPA and Cedar behind an AuthZEN interface; Chapters 26–27), evaluating policies authored and tested in the policy administration repository C-14 (Chapter 25). The **policy administrator** — a role rather than a product at Enterprise One — is split between the session logic of the access proxy C-19 and the control channels to the other PEPs: the API gateway C-18 (Chapter 45) and the mesh C-21 via istiod (Chapter 36). The **information sources** are identity management C-01 with HR status from IGA C-11 (Part VII), device posture from C-31 (Chapter 31A), certificates from the PKI C-25 (Chapter 31), the risk engine C-05 (Chapter 40), activity logs C-38 and threat intelligence and detections from SIEM/ITDR C-29 (Chapter 55). The PE's revocation decisions reach PEPs at other organisations through the Shared Signals hub C-30 (Chapter 40A). This chapter's walkthrough (Section 38.5.3) follows an engineer through the enclave-based deployment model to a legacy on-premises host across TB-6.

### 38.2.2 Before you read

- **Chapter 37** — Zero Trust principles and SP 800-207's tenets.
- **Chapter 27** — PEP and PDP, fail modes, decision logs.
- **Chapter 25** — policy as code (the trust algorithm is a policy).
- **Chapter 31A** — device identity and posture, 802.1X.

### 38.2.3 Key terms

| Term | Meaning (after NIST SP 800-207) |
|---|---|
| Subject | A user, application or device requesting access to a resource. |
| Enterprise resource | Data source or computing service: application, API, data store, administrative interface. |
| Policy engine (PE) | Makes and logs the decision to grant, deny or revoke access to a resource for a subject. |
| Policy administrator (PA) | Establishes or shuts down the communication path between subject and resource by commanding PEPs; may generate session-specific credentials. |
| Policy enforcement point (PEP) | Enables, monitors and terminates connections between subject and resource. |
| Policy decision point (PDP) | The PE and PA together. |
| Trust algorithm | The process the PE uses to grant or deny access, from policy and inputs. |
| Control plane / data plane | The network used by PE, PA and PEPs to communicate / the network carrying application traffic. |
| Implicit trust zone | The area behind a PEP where entities are trusted to the level of that PEP's last check. |

*Table 38.1 — NIST SP 800-207 terms.*

## 38.3 Mental models

### 38.3.1 The engine decides, the administrator acts, the enforcement point holds the door

The separation is the point. The PE knows policy and inputs but touches no traffic. The PEP touches traffic but knows no policy. The PA translates between them: it turns "grant for 30 minutes" into a credential and a configured path, and "revoke" into a torn-down session. Each can be scaled, secured and audited on its own terms.

**Rule:** never let a PEP make policy decisions, and never let a policy engine sit in the data path; keep the PA as the only component that changes what PEPs allow.

### 38.3.2 The trust algorithm is only as good as its freshest input

The trust algorithm is a policy over inputs. An input that is wrong or old makes a correct algorithm produce a wrong decision. Every information source is therefore part of the security architecture, with its own integrity, availability and freshness requirements.

**Rule:** give every PE input an owner, a freshness limit and a defined behaviour when it is missing — and treat missing as deny for sensitive resources.

### 38.3.3 The deployment model is a decision about where the implicit trust zone ends

Behind every PEP is an implicit trust zone: the PEP checked the request, and whatever is behind it trusts that check. A device agent shrinks the zone to the device; a gateway in front of one application shrinks it to the application; an enclave gateway leaves a whole segment behind it.

**Rule:** choose the deployment model by how large an implicit trust zone you can accept behind each PEP, and make the zone smaller over time.

### 38.3.4 BeyondCorp's root is the device inventory

BeyondCorp decided on users *and devices*, and the device side needed a source of truth: an inventory consolidated from many systems, and per-device certificates whose keys the device could not give away. Without the inventory there is nothing to infer trust from.

**Rule:** before deciding on device trust, have an inventory you trust and a device credential that cannot be copied.

## 38.4 Mechanics

### 38.4.1 The policy engine

The PE makes the decision to grant, deny or revoke access for a subject to a resource, using enterprise policy and inputs from external sources, and logs it. At Enterprise One it is C-15: OPA and Cedar replicas evaluating signed policy bundles (Chapters 25–27). Three properties matter:

- **Statelessness about sessions.** The PE evaluates; it does not hold the sessions it created. The PA does.
- **Revocation as a decision.** "Revoke" is a PE output like "grant" — produced when the PA asks again after an input changed (Section 38.5.1).
- **Logged reasons.** Each decision is logged with inputs, policy version and reasons, as Chapter 27's decision log requires.

### 38.4.2 The policy administrator

The PA executes the PE's decision by establishing or shutting down the communication path between subject and resource through commands to PEPs; SP 800-207 notes that it may generate session-specific authentication tokens or credentials. In Lab 27, the PA issues a signed session credential bound to subject, device, resource and the PEP, with the lifetime the PE chose, and keeps a table of live sessions so it can ask the PE again when a signal arrives. Products implement the PA under many names — session manager, connector controller, istiod pushing configuration — and in many products the PE and PA are one service. What matters is that the *path-changing* function is one place, audited, and that it can revoke as well as grant.

### 38.4.3 The policy enforcement point

The PEP enables, monitors and terminates connections between subject and resource. SP 800-207 notes it may be broken into a client side (an agent on a laptop) and a resource side (a gateway in front of the resource). Enterprise One has four kinds: the identity-aware proxy C-19 for workforce web access (Chapter 39), the API gateway C-18 for APIs (Chapter 45), the mesh proxies C-21 for services (Chapter 36) and the PAM session gateway C-13 for privileged sessions (Chapter 43). Each holds a verification key or configuration from the PA and nothing more.

### 38.4.4 The policy decision process and the trust algorithm

The decision process is a loop. A subject's request reaches a PEP; the PEP forwards it to the PA, which asks the PE; the PE gathers inputs and evaluates the **trust algorithm**; the PA configures the PEP or refuses; the PEP enforces; and the loop runs again when the session expires or an input changes.

SP 800-207 groups the trust algorithm's inputs into five categories — the access request itself, a subject database (the "who"), an asset database (the known status of each device), resource requirements, and threat intelligence — and describes two pairs of variants: **criteria-based** algorithms grant only when every required attribute is met, while **score-based** algorithms grant when a weighted confidence level passes a threshold; **singular** algorithms evaluate each request alone, while **contextual** ones also consider the subject's recent history. Enterprise One uses a criteria-based, contextual algorithm: criteria keep decisions explainable to users and auditors, and context (recent denials, impossible travel) catches abuse that a single request does not show. A risk *score* from the risk engine C-05 is one input among the criteria (Chapter 40), never the decision. Listing 38.1 is the core of Lab 27's trust algorithm.

*Listing 38.1 — Criteria-based, contextual trust algorithm (excerpt of `labs/lab-27-zt-pe-pa-pep/policy/zt.rego`; Rego v1, evaluated by OPA 1.22.4; teaching policy, thresholds illustrative).*

```rego
# Conditions are written positively ("not <fact holds>") so an absent attribute adds a reason instead of
# leaving the rule undefined and the request allowed (Chapters 23 and 26: negative conditions fail open).
reasons contains "subject is not an active employee" if not input.subject.hr_status == "active"

reasons contains "subject lacks the resource's entitlement" if {
	not input.resource.required_group in input.subject.groups
}

reasons contains "unknown resource sensitivity" if not sensitivity_rank[input.resource.sensitivity]

reasons contains "device is not managed" if {
	rank >= 2
	not input.device.managed
}

reasons contains "device is not compliant" if {
	rank >= 2
	input.device.managed
	not input.device.compliant
}

posture_fresh if input.now - input.device.posture_as_of <= 3600

reasons contains "device posture is stale or missing" if not posture_fresh

reasons contains "device certificate is not valid" if {
	rank >= 3
	not input.device.cert_valid
}

reasons contains "source address is on a threat-intelligence block list" if {
	input.env.ip_reputation == "malicious"
}

# Contextual criterion: recent history of the subject, from activity logs.
reasons contains "too many recent denials for this subject" if input.env.recent_denials >= 5

reasons contains "impossible travel since the previous session" if input.env.impossible_travel

allow if {
	count(reasons) == 0
	input.subject.aal >= required_aal[input.resource.sensitivity]
}

obligations contains "step_up:aal3" if {
	count(reasons) == 0
	input.subject.aal < required_aal[input.resource.sensitivity]
}
```

Two details are deliberate. The policy collects *reasons* rather than returning a bare boolean, so the PEP can tell the user what to fix and the log shows why. And an assurance shortfall is an *obligation* (`step_up:aal3`), not a reason: the subject is not refused but asked to authenticate more strongly, as Chapter 7's step-up and RFC 9470 describe.

### 38.4.5 Information sources

SP 800-207 lists the data sources that feed the PE: a continuous diagnostics and mitigation (CDM) system, an industry compliance system, threat intelligence feeds, network and system activity logs, data access policies, an enterprise PKI, an ID management system and a security information and event management (SIEM) system. Table 38.2 maps them to Enterprise One.

| SP 800-207 information source | Enterprise One system | What the PE uses from it | Freshness (illustrative) |
|---|---|---|---|
| CDM system | Device management C-31 (Chapter 31A) | Managed, compliant, patch age, EDR health, attestation | 1 hour; stale = unknown |
| Industry compliance system | Policy repository C-14 (PCI DSS scope, data residency rules) | Which policies apply to a resource | Per policy release |
| Threat intelligence feeds | SIEM/ITDR C-29 feeds | Address and domain reputation, known-bad indicators | Minutes |
| Network and system activity logs | Logging pipeline C-38 | Recent denials, impossible travel, new devices | Minutes |
| Data access policies | Policy repository C-14 → C-15 bundles (Chapter 25) | The rules themselves | Per release; signed bundles |
| Enterprise PKI | Private PKI C-25 (Chapter 31) | Device and workload certificate validity, revocation | Per CRL/OCSP interval |
| ID management system | Workforce IdP C-01, IGA C-11 (Part VII) | Identity, groups, HR status, authentication strength | Seconds (token) / 1 day (HR) |
| SIEM system | SIEM/ITDR C-29, risk engine C-05 | User and session risk level | Minutes, pushed as signals |

*Table 38.2 — SP 800-207 information sources and their Enterprise One counterparts.*

The table doubles as a dependency list: each row is a system whose compromise or outage changes access decisions, so each sits inside the architecture's threat model (Section 38.9).

### 38.4.6 Enterprise resources, identity systems and device security

SP 800-207's first tenet treats every data source and computing service as a resource. The practical consequence is an **inventory of resources** with owners, sensitivity and the PEP that guards each (Section 37.8.1); a resource missing from the inventory has no policy and, usually, no PEP. **Identity systems** supply the subject side: SP 800-207 expects the enterprise to know its subjects and their attributes, which is the work of Parts II, III and VII. **Device security** supplies the asset side: the fifth tenet asks the enterprise to monitor the integrity and posture of all owned and associated assets, which BeyondCorp implemented with its device inventory and per-device certificates (Section 38.4.8) and Enterprise One with C-31 and TPM-backed certificates (Chapter 31A).

### 38.4.7 Network architecture, approaches and deployment models

SP 800-207 separates a **control plane** — the network over which PE, PA and PEPs communicate — from the **data plane** that carries application traffic; the two are logically separate, and the PEP is the only component that accesses the PA as part of a business flow. It describes three **approaches** — enhanced identity governance, micro-segmentation, and network infrastructure with software-defined perimeters — and four **deployment models**. Table 38.3 compares them with Enterprise One's use.

| Deployment model (SP 800-207 §3.2) | Where the PEP sits | Implicit trust zone behind it | Enterprise One use |
|---|---|---|---|
| Device agent/gateway-based | Agent on the device + gateway in front of each resource | The resource only | Managed laptops to thick-client and SSH resources via C-19's gateway (Section 38.5.3) |
| Enclave-based | Gateway in front of a segment of resources | The whole enclave | Legacy on-premises systems (TB-6) and devices that cannot authenticate; transitional |
| Resource portal-based | A portal or proxy in front of resources, no agent on the device | The resource behind the portal | Workforce web applications through C-19; contractors and unmanaged devices with limited access |
| Device application sandboxing | Sandboxed application on the device + resource-side PEP | The resource; the device's other applications are excluded | Not used today; considered for contractor laptops |

*Table 38.3 — SP 800-207 deployment models and where Enterprise One uses each.*

The approaches are not alternatives so much as emphases: Enterprise One's architecture is **enhanced identity governance** (decisions on identity and attributes) for users and services, with **micro-segmentation** (Chapter 39, Lab 30) inside clusters and around legacy enclaves.

### 38.4.8 BeyondCorp's components

The 2014 article names the components Google built. Each has a counterpart in SP 800-207 and at Enterprise One:

| BeyondCorp component | Role | SP 800-207 counterpart | Enterprise One |
|---|---|---|---|
| Device Inventory Database (with a meta-inventory) | Source of truth about devices | CDM system | C-31 |
| Device identity: per-device certificates in a TPM or qualified store | Unforgeable device credential | Enterprise PKI | C-25 with TPM keys (Chapter 31A) |
| User and Group Database; Single Sign-On | Subject identity and authentication | ID management system | C-01, C-11 |
| Unprivileged network; 802.1X with RADIUS | No network is privileged; network access still authenticated | (Network infrastructure) | 802.1X via C-32 (AF-08) |
| Internet-facing Access Proxy; public DNS entries | Every application reached through the proxy | PEP (resource portal) | C-19 |
| Trust inference for devices and users | Derives trust levels from inventory and signals | Part of the PE's inputs | C-15 inputs, C-05 |
| Access Control Engine; pipeline into it | Evaluates per-request policy with the inferred trust | PE (+ PA) | C-15 |

*Table 38.4 — BeyondCorp's components mapped to SP 800-207 and Enterprise One.*

The later articles add what any adopter meets: the access proxy became a shared front end for many services with one codebase supporting a web proxy and an SSH gateway, a common logging point, and faster, more consistent policy changes; migration needed traffic analysis and simulation of the unprivileged network before cut-over. Google later offered the model commercially; the product names have changed over time, and this book does not depend on them.

## 38.5 End-to-end flows

### 38.5.1 The decision loop in Lab 27

Figure 38.2 is interactive in the HTML edition: a grant, then re-evaluation and revocation, across the five SP 800-207 roles.

<!-- html-figure: ch38-pe-pa-pep -->
<!-- static-only -->
*Figure 38.2 — SP 800-207 components in action: a grant, then re-evaluation and revocation. Interactive in the HTML edition.*

| Step | Grant | Re-evaluate and revoke |
|---|---|---|
| 1 | Subject requests ops-console with device certificate and ID token | Session in use |
| 2 | PEP forwards the access request to the PA | Device management reports not-compliant (signal) |
| 3 | PA asks the PE | PA asks the PE again for every live session of the subject |
| 4 | PE gathers HR status, groups, posture, IP reputation, recent denials | PE: deny, device is not compliant |
| 5 | Trust algorithm: all criteria hold; AAL2 suffices; decision logged | PA tells the PEP to tear down the session |
| 6 | PE returns grant with a 1,800-second lifetime | Next request refused with a reason |
| 7 | PA issues a session credential bound to subject, device, resource and PEP | — |
| 8 | PEP admits requests until expiry, then sends the subject back to the PA | — |
<!-- /static-only -->

Listing 38.2 is the PA's re-evaluation: it never decides itself; it asks the PE and acts on the answer.

*Listing 38.2 — The policy administrator re-evaluates live sessions on a signal (excerpt of `labs/lab-27-zt-pe-pa-pep/src/zt.py`; Python 3.13; teaching code).*

```python
def reevaluate(self, sub: str, now: float) -> list[tuple[str, list]]:
    """A signal about `sub` arrived (Chapter 40): ask the PE again for each live session; revoke the denied ones."""
    torn = []
    for sid, s in list(self.sessions.items()):
        if s["sub"] != sub:
            continue
        d = self.pe.decide(sub, s["device"], s["resource"], s["src_ip"], now)
        if not d["allow"]:
            self.peps[s["pep"]].tear_down(sid)
            del self.sessions[sid]
            torn.append((sid, d["reasons"]))
    return torn
```

### 38.5.2 Choosing the model per resource

Enterprise One assigns a deployment model when a resource enters the inventory: web applications get the resource-portal model through C-19; thick clients, SSH and database tools from managed laptops get the device-agent/gateway model; systems that cannot sit behind either — an on-premises reporting cluster with its own protocols, building management controllers — go into an enclave with a gateway and a retirement or replacement date.

### 38.5.3 An engineer reaches a legacy host through the gateway model: a complete walkthrough

A data engineer needs a shell on `rpt-07`, a host in the on-premises reporting enclave (TB-6), to restart a stuck batch job. The host runs SSH only. This walkthrough maps every step to an SP 800-207 role.

1. **Subject and device (subject).** The engineer works on a managed laptop with a TPM-backed device certificate (C-25, Chapter 31A); the device agent — Enterprise One's access client — is installed and signed in with her workforce identity from C-01 (passkey, AF-01).
2. **Request (client-side PEP).** She runs `ssh rpt-07`. The access client intercepts the connection: `rpt-07` has no route from her laptop; the only reachable endpoint is the SSH gateway of the access proxy C-19 at the enclave's edge. The agent presents the device certificate and a short-lived access token that C-01 issued to the access client with the gateway as its audience — not her ID token, which is addressed to the client and is not an access credential (Chapter 16).
3. **Forward to the PA (resource-side PEP → PA).** The gateway authenticates the device certificate and validates the token (signature, issuer, audience, expiry), then asks C-19's session service (the PA) for a session to `rpt-07` as user `svc-batch-ops` — the unprivileged operations account her team uses on the host. Root and other administrative access to enclave hosts does not use this path: it is privileged access through the PAM session gateway C-13 (Chapter 43).
4. **Decision (PA → PE → sources).** The PA asks the policy decision service C-15. The PE gathers: from C-01 and C-11, that she is active and in `reporting-ops`; from C-31, that her laptop is managed and compliant with posture 20 minutes old; from C-29, that her source address is clean; from C-38, no recent denials. `rpt-07` is classified *confidential*: all criteria hold at AAL2. Decision: grant for 60 minutes (illustrative), logged with policy version.
5. **Session credential (PA).** The PA issues a short-lived SSH user certificate for `svc-batch-ops`, valid for 60 minutes, bound to her identity in the certificate's key ID, signed by the enclave's SSH certificate authority, whose key is held in KMS (C-26). It configures the gateway to allow her session to `rpt-07` on port 22 only.
6. **Enforcement (PEP).** The gateway opens a connection to `rpt-07` and proxies her SSH session; `rpt-07` trusts only certificates from the enclave CA (no static keys in `authorized_keys`). The session is logged at the gateway: who, which device, which host, start and end.
7. **Work and expiry.** She restarts the job. After 60 minutes the certificate expires; a new connection goes back through steps 2–5.
8. **Records (C-38 → C-29).** The decision, the certificate issuance (serial, key ID, validity) and the gateway's session record go to C-38 and C-29, where the access review for `reporting-ops` (Chapter 42) can see actual use.

**Failure branch — the implicit trust zone behind the enclave gateway.** The enclave model leaves a segment behind the PEP, and that is where it fails. Suppose `rpt-07` itself is compromised through an unpatched service. From `rpt-07`, the attacker can reach every other host in the enclave on any port — the gateway sees none of that traffic, because it does not cross the gateway. Enterprise One's controls address exactly this: hosts in the enclave accept SSH only from the gateway's address and only with enclave CA certificates, so a stolen key or a shell on one host does not authenticate to another; host firewalls inside the enclave allow only the flows in the service catalogue (micro-segmentation, Chapter 39); and the enclave has a retirement date. A second, operational failure is a stale input: if C-31 had not reported for six hours, step 4 would treat posture as unknown and deny — which is correct, and is why the help desk can see the reason in the denial.

## 38.6 Failure modes

### 38.6.1 Operational failure modes

| Failure | Cause | Effect | Mitigation |
|---|---|---|---|
| PE unavailable | Replica outage, bundle failure | No new sessions (fail closed) | Replicas near PEPs; last-known-good bundles; documented fail mode (AP-07) |
| PA cannot reach a PEP | Control-plane network failure | Revocations not applied | Bounded session lifetimes; PEP refuses to extend sessions without PA contact |
| Input source stale or down | Posture, HR or threat feed lag | Wrong decisions | Freshness limits; stale = unknown = deny for sensitive resources |
| PE/PA merged in a product without revocation | Product only grants | Sessions run to expiry after signals | Require revocation APIs in procurement |
| Control plane reachable from data plane | Flat management network | Attackers query or tamper with PE/PA | Separate control plane; authenticate PEP–PA channels |

*Table 38.5 — Operational failure modes of the SP 800-207 components.*

### 38.6.2 Common mistakes

- Building a PEP that embeds policy logic, so policy changes need software releases.
- A trust algorithm that returns only allow/deny, leaving users and the help desk guessing.
- Score-based algorithms with thresholds nobody can explain.
- Treating the enclave model as the end state.
- Mapping products to SP 800-207 boxes without checking that the PA can revoke.

## 38.7 Trade-offs

### 38.7.1 Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| PE/PA separation | Separate services · one service | Separate where several PEP types share a PE (Enterprise One); one service in a single product | Separate: more components; merged: revocation often weaker |
| Trust algorithm | Criteria · score · hybrid | Criteria with a risk score as one input (Enterprise One) | Pure scores are hard to audit |
| Evaluation | Singular · contextual | Contextual for interactive users; singular for high-volume service calls | Contextual needs fresh activity data |
| Deployment model per resource | Agent/gateway · enclave · portal · sandbox | Portal for web; agent/gateway for non-web from managed devices; enclave only for what cannot do better | Agents need managed devices; enclaves keep implicit trust |
| Session credential | Signed token · mTLS session · SSH certificate | Matches the protocol the PEP fronts | Key custody for each issuing key |

*Table 38.6 — SP 800-207 component and deployment decisions.*

### 38.7.2 Comparison with alternatives

SP 800-207 is a reference model, not a protocol: it competes with nothing and is used alongside CISA's maturity model (planning), SP 1800-35 (worked implementations), SP 800-207A (service meshes) and vendor architectures. BeyondCorp is one realisation, strongest for web access from managed devices. The Cloud Security Alliance's Software-Defined Perimeter specification is another realisation of the network-infrastructure approach (Chapter 39).

### 38.7.3 When not to use it

SP 800-207's model fits almost any enterprise; the wrong uses are in *how* it is applied.

- **As a certification checklist.** SP 800-207 is conceptual; there is nothing to certify against, and mapping products to boxes does not show that decisions are explicit or continuous. Use SP 1800-35's example implementations and Chapter 37's coverage measures to assess an architecture.
- **Separate PE and PA services in a small deployment.** For one PEP type and one product, splitting the decision and administration functions into separate services adds failure points without benefit; use the product's integrated decision service, provided it can revoke.
- **Score-based trust algorithms for decisions that must be explained.** For regulated access (payment approval, customer data), use criteria; use scores as one input, as Enterprise One does with C-05.
- **The device-agent model for devices you do not manage.** Contractors' and partners' laptops cannot take an agent; use the resource-portal model with limited, browser-only access (Chapter 39), or sandboxing.
- **The resource-portal model for non-web protocols.** A web proxy cannot carry SSH, database protocols or thick clients; use an agent/gateway, not a protocol-translation hack.
- **The enclave model as a destination.** Enclaves keep a perimeter inside; use them for what cannot authenticate (Section 37.7.3), with a retirement date for everything else.

## 38.8 Production reality

### 38.8.1 Architecture at Enterprise One

- **PE:** C-15 replicas per region with signed bundles from C-14; decision logs with reasons and policy versions to C-38.
- **PA:** session services of C-19 (web and SSH gateway), istiod for the mesh, gateway configuration for C-18, PAM's session broker for privileged access (Chapter 43); all revocation-capable, all driven by C-15 decisions and by signals from C-30.
- **PEPs:** C-19, C-18, C-21, C-13; resource inventory records one PEP per resource.
- **Inputs:** Table 38.2, each with an owner and freshness limit.
- **Deployment models:** Table 38.3; the reporting enclave has a 2028 retirement date (illustrative).

### 38.8.2 Operations and monitoring

Monitor PE latency and error rate per PEP; the fraction of decisions made with stale inputs; PA revocation latency (signal to torn-down session); sessions extended without PA contact (should be zero); denials by reason (a sudden rise in "posture stale" means a feed problem, not a user problem). Test the loop end to end with synthetic subjects whose inputs are changed on a schedule.

## 38.9 Security

| Category | Content |
|---|---|
| Assets | Policies and bundles; PE and PA; PA signing keys; input sources; PEP configuration |
| Threat actors | External attacker with a foothold; insider with policy-repository access; compromised input source |
| Entry points | Control-plane network; policy repository; input feeds; PEPs exposed to subjects |
| Trust boundaries | Control plane ↔ data plane; PEP ↔ resource (implicit trust zone); TB-6 for enclaves |
| Attack scenarios | Poisoned input (posture or threat feed) changes decisions (Tampering); PA key theft forges sessions (Spoofing); denial of service on the PE (Denial of service); lateral movement inside an enclave (Elevation) |
| Preventive controls | Signed bundles; authenticated control channels; KMS-held PA keys; freshness limits; small implicit trust zones |
| Detective controls | Decision logs; input-source integrity monitoring; sessions without PA records |
| Recovery | Roll back bundles; rotate PA keys; revoke sessions in bulk (Chapter 56) |

*Table 38.7 — Threat model of the SP 800-207 components.*

## 38.10 Practice

### 38.10.1 Practical implementation: Lab 27

Lab 27 (`labs/lab-27-zt-pe-pa-pep/`) implements the PE as a Rego trust algorithm evaluated by the real OPA binary, the PA as a Python component that issues EdDSA session credentials bound to subject, device, resource and PEP, and a PEP that verifies them; data sources are in-memory systems of record. 8 Rego and 10 Python tests cover grants, device and assurance criteria, binding, expiry, re-evaluation and revocation on a signal, threat intelligence, contextual history, forgery and engine failure. The PE, PA and PEP run in-process rather than as a Kubernetes deployment with a mesh. Run `make tools`, `make opa-test` and `make test`.

### 38.10.2 Exercises

1. Change Lab 27's trust algorithm to a score-based one (weights per criterion, threshold per sensitivity). Which test outcomes change, and which decisions become harder to explain?
2. Add an input for impossible travel computed from the activity log, and a test.
3. Add a second PEP and show that a credential issued for one is refused by the other.
4. Make the PA refuse to grant when the PE's decision log write fails. Argue whether that is the right fail mode.
5. Classify ten resources you know by SP 800-207 deployment model, with the implicit trust zone each leaves.

### 38.10.3 Investigation

On 1 February 2024 Cloudflare published its account of an intrusion between 14 and 24 November 2023. The attacker used one access token and three service account credentials taken in the October 2023 Okta compromise (Chapter 40), which Cloudflare had failed to rotate because they were mistakenly believed to be unused. With them it accessed Cloudflare's Atlassian Confluence, Jira and Bitbucket, viewed 120 code repositories and downloaded 76, reached a segmented AWS environment with no access to the global network or customer data, and failed in attempts to reach Okta, the Cloudflare dashboard and a non-production console server in São Paulo. Cloudflare attributed the limits on lateral movement to access controls, firewall rules and hardware security keys enforced through its own Zero Trust tools; it rotated more than 5,000 production credentials, triaged 4,893 systems, reimaged its global network and replaced the São Paulo hardware, and attributed the attack to a nation-state actor. Analyse: which SP 800-207 input was missing when the unrotated credentials were used (who decided they were unused, and from what data?); which deployment model the denied systems sat behind; why service-account credentials passed controls that stopped interactive access; what a PE input for "credential last rotated before a known compromise" would look like; and how Shared Signals (Chapter 40A) from Okta to its customers could have shortened the window.

### 38.10.4 Architecture challenge

Enterprise One wants one policy engine to serve four PEP types (proxy, gateway, mesh, PAM) across two regions. Design the PE/PA split: where policies are evaluated (central, regional, embedded), how PEP-specific inputs (mesh peer identity, proxy device certificate, PAM ticket) reach the PE, which component holds each PA key, how revocation reaches each PEP type and within what time, how the system behaves when a region loses contact with the policy repository, and how you would test that a policy change produces the same decision at every PEP.

### 38.10.5 Review questions

1. What does each of the PE, PA and PEP do, and which two form the PDP?
2. What is the difference between criteria-based and score-based, and between singular and contextual, trust algorithms?
3. Name SP 800-207's information sources and one Enterprise One counterpart for each.
4. Name the four deployment models and the implicit trust zone each leaves.
5. Which BeyondCorp components correspond to the PE, the PEP and the CDM system?
6. Why must the PA be able to revoke as well as grant?

## Key takeaways

- SP 800-207 separates deciding (PE), acting (PA) and enforcing (PEP); keep policy out of PEPs and the PE out of the data path.
- The trust algorithm is a policy over inputs; every input source is security-critical and needs a freshness limit.
- Deployment models differ in the implicit trust zone they leave behind the PEP; enclaves are transitional.
- BeyondCorp is the worked example: device inventory and certificates, an unprivileged network, an access proxy and an access control engine.
- A PA that cannot revoke turns continuous verification into "decide once".

## Further reading

- NIST SP 800-207, Sections 3 (logical components, approaches, deployment models, trust algorithm) and 7 (migration).
- R. Ward and B. Beyer, "BeyondCorp: A New Approach to Enterprise Security", *;login:* 39(6), December 2014; and "BeyondCorp: The Access Proxy", *;login:*, 2016.
- NIST SP 1800-35, *Implementing a Zero Trust Architecture*, June 2025 — the example builds.
- Cloudflare, "Thanksgiving 2023 security incident", 1 February 2024.

## Official references

- NIST SP 800-207, *Zero Trust Architecture*, NIST Final, August 2020 [NIST-SP-800-207].
- NIST SP 800-207A, NIST Final, September 2023 [NIST-SP-800-207A].
- NIST SP 1800-35, *Implementing a Zero Trust Architecture*, NIST Final, June 2025 [NIST-SP-1800-35].
- R. Ward, B. Beyer, "BeyondCorp: A New Approach to Enterprise Security", USENIX *;login:* 39(6), December 2014 [BEYONDCORP-2014].
- B. Spear, B. Beyer, L. Cittadini, M. Saltonstall, "BeyondCorp: The Access Proxy", USENIX *;login:*, 2016 [BEYONDCORP-PROXY].
- Cloudflare, *Thanksgiving 2023 security incident*, 1 February 2024 [CLOUDFLARE-2023].
