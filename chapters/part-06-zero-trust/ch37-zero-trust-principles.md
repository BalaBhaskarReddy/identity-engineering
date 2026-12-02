---
chapter: "37"
title: "Zero Trust Principles"
part: "VI"
status: COMPLETE
version: 0.1.2
standards_checked: 2026-11-23
depth: Focused
omitted_template_sections:
  - "NIST SP 800-207 components, deployment models and BeyondCorp in depth: Chapter 38"
  - "Network segmentation, ZTNA and SASE: Chapter 39"
  - "Continuous evaluation mechanics and Shared Signals: Chapters 40 and 40A"
  - "Hands-on laboratory: exercises only (the mechanisms are built in Labs 26-30 and 39)"
enterprise_one_elements: [C-01, C-05, C-08, C-13, C-14, C-15, C-18, C-19, C-21, C-25, C-29, C-30, C-31, C-32, C-38, AP-01, AP-03, AP-07, AP-08, TB-0, TB-4, TB-6, TB-8, AF-01, AF-08, AZ-12, AZ-13, R-01, R-07]
labs: []
code: []
independent_review: "passed 2026-11-23"
structure: ten-part
editorial_rules: 2026-11-23
---

# Chapter 37 — Zero Trust Principles

## Chapter overview

For thirty years enterprise security was organised around a boundary: a firewall at the edge, a virtual private network for people outside it, and a broad assumption that whatever was inside could be trusted. Zero Trust is the name for abandoning that assumption. It does not mean trusting nothing; it means that no access is granted because of *where* a request comes from, and that every access decision is made explicitly — on the identity of the subject, the state of its device, the sensitivity of the resource and the context of the request — and kept under review for as long as the access lasts.

This chapter explains why the perimeter model failed, how the idea evolved from the Jericho Forum through Forrester, Google's BeyondCorp and NIST SP 800-207 to the US federal mandates, and what its principles mean in engineering terms: never trust, always verify; identity-centric security; explicit trust; least privilege; continuous verification. It introduces the components every Zero Trust architecture has and the maturity models used to plan the journey, and it owns one correction the rest of the book relies on: **Zero Trust does not eliminate perimeter controls.** Chapter 38 then takes the NIST architecture apart, Chapter 39 the network, Chapter 40 continuous evaluation and Chapter 40A the signals that drive it.

## Learning objectives

After studying this chapter you will be able to:

1. Explain the assumptions of perimeter security and the attacks that exploit them.
2. Trace the evolution of Zero Trust from de-perimeterisation to NIST SP 800-207 and the federal mandates.
3. State the principles — never trust, always verify; explicit trust; least privilege; continuous verification — as engineering requirements.
4. Name the logical components of a Zero Trust architecture and map them to Enterprise One.
5. Use the CISA Zero Trust Maturity Model to describe a current state and a target.
6. Say which perimeter controls remain under Zero Trust, and why.

## 37.1 Why

### 37.1.1 Traditional perimeter security

The perimeter model grew up with the corporate network. Applications ran in the company's data centre; employees worked at desks wired into the same network; the firewall at the edge separated "inside" from "outside". Security effort went into the boundary — firewall rules, intrusion detection, later web application firewalls — and remote users were brought *inside* with a VPN. Once a connection was inside, most systems accepted it with little more than a password, and many internal services (file shares, databases, management interfaces, Kerberos and LDAP) assumed that being reachable at all meant being legitimate.

Three changes broke the model, each a problem the perimeter could not answer:

- **The inside became untrustworthy.** Phishing, malware and stolen credentials put attackers on internal networks routinely. Once there, the flat network let them move laterally: scan, find a management interface or a credential in a script, escalate. The perimeter had concentrated defence at the one point the attacker had already passed.
- **The inside dissolved.** Software-as-a-service, cloud platforms, mobile devices, contractors and partners put users and resources outside the boundary. Hair-pinning everything through a VPN to reach SaaS was slow, and many resources simply were not behind the firewall any more.
- **The perimeter devices became targets.** VPN concentrators and remote-access gateways are internet-facing systems that terminate trust for the whole network. Their vulnerabilities — Chapter 39 investigates the Ivanti Connect Secure exploitation of 2024 — gave attackers the network in one step.

### 37.1.2 Evolution of Zero Trust

The answer was assembled in stages, each responding to the limits of the last.

- **De-perimeterisation (2004).** The Jericho Forum, working under The Open Group, argued that the network boundary was eroding and that protection had to move to data and applications (Section 1.3.5.1). It named the problem but left the architecture open.
- **"Zero Trust" (2010).** Forrester analyst John Kindervag's 2010 report *No More Chewy Centers: Introducing the Zero Trust Model of Information Security* gave the idea its name: treat all traffic as untrusted, inspect and log it, enforce least privilege. Its emphasis was network segmentation around valuable data.
- **BeyondCorp (2011 onwards).** Google's internal programme, begun in 2011 and described in a series of six articles in USENIX *;login:* from December 2014, removed the privileged corporate network altogether: access depends on what is known about the user and the device, not on network location, and all access is authenticated, authorized and encrypted. It showed the model working at scale, with an access proxy in front of every internal application (Chapter 38).
- **NIST SP 800-207 (August 2020).** NIST's *Zero Trust Architecture* turned the idea into vendor-neutral vocabulary: seven tenets, a policy engine, a policy administrator and policy enforcement points, deployment models and a trust algorithm. It is the reference the rest of this part uses.
- **Mandates and maturity models (2022–2023).** OMB memorandum M-22-09 (26 January 2022) required US federal agencies to meet specific Zero Trust goals by the end of fiscal year 2024 — among them enterprise-managed identities, phishing-resistant MFA, MFA enforced at the application layer rather than through network authentication such as a VPN, and treating applications as internet-connected. CISA's Zero Trust Maturity Model 2.0 (April 2023) and the US Department of Defense Zero Trust Strategy (November 2022) gave organisations staged targets.

The arc matters for engineering: Zero Trust started as a network idea (segment and inspect) and became an identity idea (decide on who and what, per request). Modern architectures need both, in that order of importance.

### 37.1.3 Problems being solved

- **Lateral movement** after an initial compromise (risk R-07).
- **Credential and session theft** that turns one stolen secret into broad access (R-01).
- **Access from anywhere** to resources that live anywhere, without hair-pinning through a VPN.
- **Over-broad standing access** — "on the network" or "in the group" as a permanent entitlement.
- **Invisible decisions** — access that happened because nothing said no, with no record of why.

## 37.2 Foundations

### 37.2.1 Where this sits

<!-- html-figure: ch37-where -->
<!-- static-only -->
![Figure 37.0 — Where Zero Trust principles sit: the whole Zero Trust reference architecture (CD-7)](../../diagrams/canonical/CD-7.svg)

Highlighted in the interactive edition: Subject on device; Edge filtering; Policy enforcement (C-19); Enterprise resource; Policy engine (C-15); Policy administrator; Identity management (C-01); Device posture (C-31); PKI (C-25); Data access policy (C-14); Activity logs (C-38); Threat intelligence / SIEM (C-29).
<!-- /static-only -->

*Figure 37.0 — Where Zero Trust principles sit: the whole Zero Trust reference architecture (CD-7).*

Zero Trust is not a component; it is a property of how all of Enterprise One's access decisions are made, so Figure 37.0 highlights the whole of canonical diagram CD-7. A subject on a device reaches an enterprise resource only through a **policy enforcement point** — for workforce web access the identity-aware proxy C-19 (Chapter 39), for APIs the gateway C-18 (Chapter 45), for service-to-service calls the mesh C-21 (Chapter 36). Each PEP is configured by the **policy administrator**, which acts on decisions of the **policy engine** C-15 (Chapter 38; the decision service of Chapters 26–27). The engine decides from identity management C-01 (Part II), device posture from device management C-31 (Chapter 31A), certificates from the PKI C-25 (Chapter 31), data access policy authored in C-14 (Chapter 25), activity logs from C-38 and threat intelligence and detections from C-29 (Chapter 55). Signals between these systems travel over the Shared Signals hub C-30 (Chapter 40A) and drive continuous re-evaluation (AZ-12, Chapter 40). In front of everything, **edge filtering** at TB-0 — DDoS protection, web application firewall, TLS termination, rate limits — remains, and Section 37.7.3 explains why Zero Trust does not remove it. Every Enterprise One flow crosses this picture; the walkthrough in Section 37.5.3 follows workforce access to the operations console (AF-01, AZ-13).

### 37.2.2 Before you read

- **Chapter 2** — identification, authentication, authorization and accountability as separate questions.
- **Chapter 4** — Enterprise One, its components (C-xx), trust boundaries (TB-x) and principles (AP-xx).
- **Chapter 27** — policy enforcement and decision points, and their fail modes.
- **Chapter 31A** — device identity and posture.

### 37.2.3 Key terms

| Term | Meaning |
|---|---|
| Perimeter model | Security based on a network boundary; access inside it is implicitly trusted. |
| Implicit trust | Access granted because of an attribute nobody decided on — usually network location. |
| Explicit trust | Access granted by a decision with named inputs (subject, device, resource, context) and a record. |
| Zero Trust (ZT) | Security paradigm that removes implicit trust based on network location and decides each access explicitly and continuously (NIST SP 800-207). |
| Zero Trust architecture (ZTA) | An enterprise's plan and infrastructure built on Zero Trust principles. |
| Policy enforcement point (PEP) | Component that enables, monitors and terminates connections between a subject and a resource. |
| Policy decision point (PDP) | In SP 800-207, the policy engine and policy administrator together. |
| Assume breach | Design principle: plan as if an attacker is already inside, and limit what one compromise yields. |
| Microsegmentation | Dividing the environment into small zones, each reachable only through enforcement (Chapter 39). |
| ZTNA | Zero trust network access: per-application access through a broker or proxy instead of network access (Chapter 39). |

*Table 37.1 — Zero Trust terms.*

## 37.3 Mental models

### 37.3.1 Location is not a credential

A network address says where a packet came from, not who sent it or whether the device is healthy. The office network contains compromised laptops; the café contains legitimate employees. Granting access because a request came from 10.0.0.0/8 is granting access to whoever got there.

**Rule:** never let network location be the reason access is granted; at most, let it be one input that can lower trust.

### 37.3.2 Every access is a decision with inputs and a record

In the perimeter model, much access happened because nothing said no. Zero Trust requires that every access to a resource passes a point that asks a question — *may this subject, on this device, do this to this resource, now?* — and records the answer and the inputs. "Explicit" means the inputs are named and the decision is reproducible.

**Rule:** if you cannot say which component decided an access, and on which inputs, the access was implicitly trusted.

### 37.3.3 Assume breach: design for the second step

Initial compromise is a matter of time. What an architecture controls is the second step — where the attacker can go next. Every design question becomes: when this credential, device or service is compromised, what else does it reach, and for how long?

**Rule:** measure a design by its blast radius and its time-to-revoke, not by how hard the first step is.

### 37.3.4 Zero Trust is a property of decisions, not a product

No product makes an enterprise Zero Trust; products provide enforcement points, policy engines and signals. The property comes from coverage (every resource behind enforcement), inputs (identity, device, context), and dynamics (decisions revisited when inputs change). A ZTNA product in front of ten applications while two hundred others sit on a flat network is a better VPN, not Zero Trust.

**Rule:** judge Zero Trust by the fraction of access paths that pass an explicit, continuous decision, not by the tools bought.

### 37.3.5 Move enforcement to the resource, keep filtering at the edge

Zero Trust moves the *access decision* close to the resource, where identity and context are known. It does not move volumetric attacks, malformed traffic or reconnaissance away from the edge; those are still cheapest to stop before they reach anything that decides.

**Rule:** decide at the resource; filter at the edge; never confuse the two.

## 37.4 Mechanics

### 37.4.1 Never trust, always verify

"Never trust, always verify" is a slogan; as a requirement it means four things:

1. **Authenticate every subject**, human or workload, with the strongest credential the population can use — passkeys for the workforce (AP-03, Chapter 8), SVIDs for workloads (Chapter 32) — and never infer identity from the network.
2. **Authenticate the device**, not just the user: a device certificate bound to hardware (Chapter 31A) and posture from device management.
3. **Authorize every access** to a resource at an enforcement point, per session or per request, against policy.
4. **Encrypt and authenticate every connection**, internal ones included (SP 800-207's second tenet; Section 37.4.6).

Figure 37.1 contrasts the two models' decision points.

```mermaid
flowchart LR
    subgraph PER["Perimeter model"]
        U1["User on laptop"] -- "VPN: password + OTP" --> FW["VPN / firewall<br/>one decision at the edge"]
        FW --> NET["Internal network<br/>implicitly trusted"]
        NET --> A1["App A"]
        NET --> A2["App B"]
        NET --> DB["Database"]
    end
    subgraph ZT["Zero Trust"]
        U2["User + device identity"] --> EDGE["Edge filtering<br/>DDoS, WAF (kept)"]
        EDGE --> PEP1["PEP per app<br/>decision per session"]
        PEP1 --> B1["App A"]
        PE["Policy engine<br/>identity, device, context"] -.-> PEP1
        PE -.-> PEP2["PEP at service<br/>decision per call"]
        B1 --> PEP2 --> DB2["Database"]
    end
```
<!-- html-figure: ch37-mmd-1 -->

*Figure 37.1 — One decision at the edge versus a decision at every resource. In the perimeter model everything behind the VPN is reachable; in Zero Trust each resource has its own enforcement point fed by a policy engine, and edge filtering remains in front.*

### 37.4.2 Identity-centric security

If location is not the basis for access, identity is: Enterprise One's first architecture principle states that "identity is the control plane" — every access path, human or non-human, is authenticated and authorized explicitly (AP-01). Three consequences follow. First, **identity systems become critical infrastructure**: an outage of the workforce IdP C-01 stops work, and a compromise of it is total, so Chapter 43's privileged access controls (PAM, C-13) apply to the identity plane first. Second, **every principal needs an identity**, including workloads, devices and agents (Chapters 29–32, 31A, 52); a service that calls another anonymously is a perimeter assumption in disguise. Third, **identity quality is security**: stale group memberships and orphaned accounts (Chapter 41) become policy inputs, so lifecycle discipline is a Zero Trust control.

### 37.4.3 Explicit trust and the trust algorithm

An explicit decision needs a policy, inputs and an algorithm that combines them. SP 800-207 calls the combining logic the **trust algorithm** and distinguishes criteria-based algorithms (every condition must hold) from score-based ones (a weighted confidence must exceed a threshold), and singular evaluation (each request alone) from contextual evaluation (recent history counts). Chapter 38 builds one (Lab 27). The engineering point here is that explicit trust has a cost: inputs must be available, fresh and correct, and every input source becomes part of the security architecture. A device posture feed that is a day old is an implicit-trust hole of one day.

### 37.4.4 Least privilege

Least privilege predates Zero Trust (Chapter 21); Zero Trust applies it in three dimensions:

- **Scope** — access to one application, one API operation, one dataset, not to a network or a broad role (Chapters 22–24).
- **Time** — access for a session, or just in time for a task, rather than standing (Chapter 43; SP 800-207's third tenet grants access per session).
- **Path** — only the minimum reachability: the application, not the subnet it runs in (Chapter 39).

Least privilege is where most programmes stall, because it requires knowing what access is needed. The practical sequence is to make access *visible* (decision logs), then *removable* (governance, Chapter 42), then *narrow*.

### 37.4.5 Continuous verification

A decision made at sign-in describes the world at sign-in. Continuous verification means the decision is revisited when its inputs change: a device falls out of compliance, the user's risk rises, the account is disabled, the session is used from somewhere new. It needs two mechanisms: **bounded lifetimes** (sessions and tokens that must be renewed, Chapters 10 and 13) and **signals** that trigger re-evaluation before expiry (Chapters 40 and 40A). Enterprise One's objective for its leaver flow — sessions at signal receivers end within a minute of the event, everything else within 15 minutes (illustrative, FS-08) — is a continuous-verification requirement stated as a number.

### 37.4.6 Zero Trust components and tenets

SP 800-207 states seven tenets. Table 37.2 restates them and shows how Enterprise One meets each.

| # | SP 800-207 tenet (short form) | Enterprise One realisation |
|---|---|---|
| 1 | All data sources and computing services are resources | Every application, API, cluster service, data store and administrative interface is inventoried with an owner and a PEP (Section 37.8.1) |
| 2 | All communication is secured regardless of network location | TLS 1.3 at the edge and to every internal application, office network included; mTLS with SVIDs inside clusters (AF-12). 802.1X on office networks (AF-08) authenticates devices to the network but does not by itself protect traffic, so it is not relied on here |
| 3 | Access to individual resources is granted on a per-session basis | Proxy sessions bounded by sensitivity (30 minutes for confidential applications, illustrative); short-lived tokens |
| 4 | Access is determined by dynamic policy (identity, application, asset state, behavioural and environmental attributes) | C-15 decides on identity, device posture, risk and context (Chapters 38, 40) |
| 5 | The enterprise monitors the integrity and security posture of all owned and associated assets | Device management C-31 with attested device identity (Chapter 31A); workload attestation (Chapter 32) |
| 6 | Authentication and authorization are dynamic and strictly enforced before access is allowed | Passkeys and step-up (Chapters 7–8); re-evaluation on signals (AZ-12) |
| 7 | The enterprise collects as much information as possible about assets, network and communications to improve its posture | Common identity telemetry to C-29 (AP-08); decision logs C-38 |

*Table 37.2 — The seven tenets of NIST SP 800-207 and their realisation at Enterprise One.*

The logical components are the same in every architecture: subjects and devices; enforcement points in front of resources; a policy engine and a policy administrator; and the information sources the engine draws on. Figure 37.0 is that picture for Enterprise One; Chapter 38 explains each component.

### 37.4.7 Zero Trust maturity

Nobody becomes Zero Trust in one project. Maturity models describe the journey so that a programme can state where it is and what comes next.

**CISA's Zero Trust Maturity Model 2.0** (April 2023) organises capabilities into five **pillars** — Identity, Devices, Networks, Applications and Workloads, Data — and three **cross-cutting capabilities** — Visibility and Analytics, Automation and Orchestration, Governance — each assessed across four **stages**: Traditional, Initial, Advanced and Optimal. The US **Department of Defense Zero Trust Strategy** (November 2022) uses seven pillars (User; Device; Applications and Workloads; Data; Network; Automation and Orchestration; Visibility and Analytics) spanning 45 capabilities and 152 activities divided between "target-level" and "advanced-level" Zero Trust, with target level due by 2027 and advanced level by 2032. Sources differ on the split: DoD officials describe 91 target-level activities as the required minimum, while Microsoft's DoD guidance counts 92 target and 60 advanced; the totals agree. NIST's practice guide SP 1800-35 (June 2025) complements both with 19 example implementations built from commercial products (Chapter 38).

Figure 37.2 places Enterprise One's capabilities against the CISA stages. It is an illustration for this book, not CISA's text: the model's value lies in forcing the same question for every pillar — *what would the next stage require here?* — and in showing that an organisation is never at one stage everywhere.

<!-- html-figure: ch37-ztmm -->
<!-- static-only -->
*Figure 37.2 — Enterprise One against the CISA Zero Trust Maturity Model 2.0 (five pillars, three cross-cutting capabilities, four stages). Interactive in the HTML edition; the stage descriptions are the book's illustration.*

| Pillar or capability | Traditional | Initial | Advanced | Optimal |
|---|---|---|---|---|
| Identity | Passwords + SMS; annual reviews | SSO; MFA, phishing-resistant for admins | Passkeys; risk-based step-up; event revocation | Continuous risk evaluation; no standing privilege |
| Devices | Spreadsheet inventory | Enrolled; compliance reported | Compliance in every decision; TPM-backed certificates | Posture re-evaluated mid-session |
| Networks | Flat network behind VPN | First segments | Identity-aware proxy; mesh mTLS | No implicit network trust anywhere |
| Applications and workloads | Network-reachable, own logins | New apps federate | SPIFFE IDs; per-call authorization | Every app behind a PEP with decision logs |
| Data | Paper classification | Labels on sensitive stores | ABAC at the data layer | Per-request decisions on data attributes |
| Visibility and analytics | Per-system logs | Common schema in SIEM | Correlated ITDR detections | Signals drive automated response |
| Automation and orchestration | Tickets | HR-driven JML | Policy as code; automated deprovisioning | Automated, tested revocation and recovery |
| Governance | Documents | Written per-app policy | Owned, expiring exceptions | Measured coverage and drift |
<!-- /static-only -->

Enterprise One's own baseline, recorded for this book, is Initial to Advanced in Identity and Applications, Initial in Networks (the VPN still serves a legacy list) and Advanced in Visibility; the gaps drive the programme in Section 37.8.1.

## 37.5 End-to-end flows

### 37.5.1 Where Zero Trust shows up in Enterprise One's flows

Every Enterprise One flow already contains Zero Trust elements described in earlier chapters: workforce sign-in with device-bound passkeys (AF-01, Chapter 16), device network access with TPM-backed certificates (AF-08, Chapter 31A), service calls with SVIDs and per-hop authorization (AF-12, AZ-06, Chapters 30 and 36), session revocation on signals (AZ-12, Chapter 10). Zero Trust is what connects them: each of these decisions uses identity rather than location, and each is revisited.

### 37.5.2 The same request from two places

An operations analyst opens the payments operations console at 09:00 from the office and at 20:00 from home. In a perimeter design the two requests take different paths — the office one straight in, the home one through the VPN — and are trusted differently. In Enterprise One both take the identical path below, and the only difference the policy engine sees is the network context, which may lower trust but never raises it.

### 37.5.3 Workforce access to the operations console: a complete walkthrough

The analyst approves high-value payments in the operations console (AZ-13, Chapter 22's separation-of-duty case). This walkthrough follows her evening request from the laptop to the console and back, naming each component.

1. **Device identity (C-31, C-25).** Her laptop is enrolled in device management C-31 and holds a device certificate whose key is in its TPM, issued by Enterprise One's private PKI C-25 (Chapter 31A). Device management last reported its posture — managed, compliant, disk encrypted, endpoint protection healthy — ten minutes ago.
2. **Edge filtering (TB-0).** Her browser resolves the console's name to the access proxy's public address. The request passes the edge: DDoS protection, web application firewall rules and rate limits filter it before any identity component sees it. Nothing behind the proxy has a public address.
3. **Device authentication at the PEP (C-19).** The identity-aware proxy C-19 terminates TLS and requires a client certificate from the device CA (Lab 26). Her laptop presents its certificate; a laptop without one cannot even complete the TLS handshake.
4. **User authentication (C-01, C-08).** C-19 has no session for her, so it redirects the browser to the workforce IdP C-01 (OpenID Connect, AF-01). She signs in with her device-bound passkey (C-08, Chapter 8); C-01 issues an ID token with `acr` at AAL2, her groups and `auth_time`.
5. **Decision (C-15 as policy engine).** C-19 asks the policy decision service for a decision about subject, device, resource and context. The engine gathers inputs — HR status and groups from identity management, posture from C-31, the source address's reputation from threat intelligence in C-29, her recent denials from the activity log — and evaluates the trust algorithm (Chapter 38, Lab 27). Everything holds, but approving payments at or above 25,000 EUR needs AAL3 (illustrative threshold): the decision is *allow*, with the obligation to step up when she opens an approval at that level.
6. **Session (policy administrator → C-19).** The policy administrator turns the decision into a per-session credential for this proxy, bound to her, this device and this application, valid for 30 minutes (illustrative for a confidential application). The console becomes reachable — for her, from this laptop, and nothing else does.
7. **Application and step-up.** She opens an approval of 40,000 EUR. The console's own call to C-15 for AZ-13 returns *step-up to AAL3*; she touches her hardware security key; the approval is checked for separation of duties (the initiator is not the approver) and recorded.
8. **Continuous verification (AZ-12).** At 20:20 endpoint protection on the laptop stops. Device management sends a CAEP `device-compliance-change` event through the Shared Signals hub C-30 (Chapter 40A); the policy administrator re-evaluates her live session, the engine now denies, and C-19 ends the session at her next request (Chapter 40, Lab 29).
9. **Records (C-38 → C-29).** Every decision — the proxy's, the console's, the re-evaluation — goes with its inputs and policy version to the logging pipeline C-38 and on to SIEM/ITDR C-29, where it is evidence for the next access review (Chapter 42) and input for detections (Chapter 55).

At 09:00 from the office the steps are the same. The office network authenticates her laptop with 802.1X (AF-08) before giving it an address, but that grants network access only — the console is still reached through C-19 and the same decision.

**Failure branch — the stolen password and the tired thumb.** An attacker buys her password from an infostealer log and, from his own laptop, triggers repeated sign-in prompts hoping she will approve one — the pattern of the Uber breach of 2022 (Section 37.10.3). In the perimeter model one approved push gives him the VPN and the network. Here he fails earlier and more often: at step 3 his laptop has no device certificate, so the TLS handshake to C-19 fails before any sign-in; even with her laptop's certificate copied, the key is in her TPM and cannot be exported; and her passkey does not use push approvals at all. Suppose instead he compromises a *managed* laptop of another employee. Then step 5 is his obstacle: that employee is not in the operations group, and the console is not network-reachable from the laptop, so there is nothing to scan. The residual risk is a compromised managed laptop of an *authorised* user — which is why steps 7 and 8 exist: high-value actions need a fresh hardware-key gesture, and a device that stops reporting healthy loses its session. Zero Trust did not prevent the initial compromise; it limited what each compromise yielded.

## 37.6 Failure modes

### 37.6.1 Operational failure modes

| Failure | Cause | Effect | Mitigation |
|---|---|---|---|
| Policy engine outage | PDP unavailable or slow | Nobody can start sessions (fail-closed) or everyone can (fail-open) | Replicated PDPs near PEPs; documented fail modes per resource class (AP-07; Chapter 27) |
| Stale inputs | Posture or HR feed delayed | Decisions on yesterday's facts: leavers admitted, healthy devices refused | Freshness limits on every input; treat stale as unknown (Lab 28) |
| Over-blocking | Policy stricter than real work | Users route around controls; exceptions pile up | Shadow mode before enforcement; decision logs reviewed with users |
| Signal lag | Events delayed or lost | Revocation slower than the objective | Bounded lifetimes as a backstop; stream verification (Chapter 40A) |
| Coverage gaps | Legacy applications left on the network | Attackers use the one path without a PEP | Inventory of access paths; deadline for legacy exceptions |
| Identity plane compromise | IdP or PDP administrators compromised | Every decision is the attacker's | Privileged access controls on the identity plane first (Chapter 43) |

*Table 37.3 — Operational failure modes of Zero Trust architectures.*

### 37.6.2 Common mistakes

- Buying a ZTNA product and declaring the programme done while most applications remain network-reachable.
- Removing edge filtering or DDoS protection because "the perimeter is dead".
- Treating "inside the office" as a trusted zone in policy (implicit trust re-introduced as a condition).
- Using device posture reported by the client itself rather than by device management.
- Making every policy change a sign-out, so users learn to ignore re-authentication — or making none.
- Forgetting machines: workloads, service accounts and agents left with network-based trust.

## 37.7 Trade-offs

### 37.7.1 Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| Starting point | Identity first (SSO, phishing-resistant MFA, device identity) · network first (segmentation) | Identity first almost always: it covers SaaS and remote work, and network segmentation without identity only moves the trust boundary | Network debt remains for a while |
| Enforcement placement | Gateway/proxy in front of apps · in the application · in the mesh | Proxy for workforce web apps; gateway for APIs; mesh for services; in-app for business decisions (Chapter 27) | Several PEP types to operate |
| Decision granularity | Per session · per request | Per session for interactive apps with bounded lifetimes; per request for APIs and high-risk actions | Per request costs latency and PDP capacity |
| Trust algorithm | Criteria-based · score-based | Criteria-based for explainability and audit; scores only as one input (risk level) | Scores are hard to explain to users and auditors |
| Fail mode | Fail closed · fail open with limits | Closed for privileged and payment paths (AP-07); bounded open for low-risk reading during PDP outage | Availability versus exposure |
| Legacy applications | Proxy them · enclave them · replace them | Proxy where HTTP; enclave (network segment + jump host) for protocols a proxy cannot carry; replace on the roadmap | Enclaves keep a perimeter inside |

*Table 37.4 — Zero Trust programme decisions.*

### 37.7.2 Comparison with alternatives

The alternative to Zero Trust is not "no security"; it is defence concentrated at boundaries. Boundaries still have a place — between Enterprise One and the internet, between production and non-production, around operational technology — but as additional layers, not as the reason access is granted. Network segmentation without identity (Forrester's original emphasis) narrows reachability but cannot tell a legitimate workload from an impostor at the same address (Lab 30). Identity without device posture admits stolen sessions on attacker machines. The combination is what SP 800-207 describes.

### 37.7.3 When not to use it

**Zero Trust does not eliminate perimeter controls.** Zero Trust removes implicit trust *based on location*; it does not remove the need to filter, absorb and segment traffic. The situations below are where "apply Zero Trust" is the wrong answer, or the wrong answer on its own.

- **As a replacement for edge protection.** Volumetric DDoS, malformed traffic, credential-stuffing floods and scanning are stopped most cheaply at the edge (TB-0): DDoS protection, WAF, rate limits, bot defence. Policy engines and proxies are themselves services that need this protection. Keep the edge; it filters, it does not grant.
- **Devices that cannot carry identity.** Operational technology, building systems, printers and some medical or industrial equipment cannot authenticate or report posture. Use the enclave-based model SP 800-207 itself describes — a network segment whose only entry is a gateway PEP — with 802.1X or MAC-based network access control (Chapter 31A) and a jump host for administration. That is a perimeter, deliberately, around what cannot do better.
- **Segmentation as a second layer.** Production versus non-production, cardholder data environments and the privileged administration plane (TB-8) keep network boundaries as defence in depth and because standards expect them (PCI DSS scoping). Zero Trust decides access inside and across them; it does not justify collapsing them.
- **Isolated and air-gapped systems.** For systems whose security comes from having no network path at all (offline root CAs, Chapter 31), adding connectivity so that a policy engine can reach them reduces security. Physical and procedural controls are the right model there.
- **Small organisations building their own.** For a few dozen people on SaaS, the Zero Trust outcome — SSO with phishing-resistant MFA, managed devices, conditional access — is bought as features of an identity provider and device management. Building a policy engine and proxies is cost without benefit.
- **As a product category.** "Zero Trust" on a datasheet is not an architecture. Where a purchase is justified as "becoming Zero Trust", measure instead which access paths it puts behind an explicit, continuous decision (Section 37.3.4).

As a principle — decide explicitly, do not trust location — Zero Trust has no situation where it is wrong; the costs are in the implementation, and they are stated in Table 37.4.

## 37.8 Production reality

### 37.8.1 Architecture at Enterprise One

Enterprise One runs Zero Trust as a programme with five workstreams, sequenced identity first:

- **Identity:** passkeys for the workforce (done), phishing-resistant MFA for all administrators (done), continuous risk evaluation (in progress, Chapter 40).
- **Devices:** all workforce devices managed and TPM-attested (Chapter 31A); posture as a decision input (Lab 28).
- **Access paths:** an inventory of every access path to every resource, each with an owner, a PEP and a decision log. Workforce web applications move behind C-19; the VPN remains for a shrinking list of legacy thick-client applications, each with a retirement date.
- **Services:** STRICT mTLS and default-deny identity policy in every production namespace (Chapters 36 and 39, Lab 30).
- **Signals:** Shared Signals between IdPs, device management, SIEM and receivers (Chapter 40A); leaver objectives as in FS-08.

Edge filtering (CDN, WAF, DDoS protection) and network segmentation between production, non-production and the administration plane remain, and are listed in the programme as retained controls rather than as debt.

### 37.8.2 Operations and measurement

What is measured is what changes: the fraction of access paths behind a PEP; the fraction of decisions using device posture; median time from a signal to enforcement; the number and age of policy exceptions; access paths still relying on network location (the VPN list); and denials per user per week (a high number means policy is wrong, not that users are bad). Decision logs are retained as audit evidence (Chapter 55) and detection input (Chapter 53).

## 37.9 Security

| Category | Content |
|---|---|
| Assets | Resources and data; identity systems; policy engine and administrator; device and workload credentials |
| Threat actors | External attackers with stolen credentials or sessions; malware on endpoints; malicious insiders; compromised suppliers and SaaS tenants |
| Entry points | Internet-facing PEPs and remote-access appliances; IdP sign-in; help-desk recovery; legacy access paths without a PEP |
| Trust boundaries | TB-0 edge; TB-4 runtime trust domains; TB-6 on-premises ↔ cloud; TB-8 administration plane |
| Attack scenarios | Lateral movement on a flat network (Elevation of privilege); session or token replay from another device (Spoofing); MFA fatigue (Spoofing); exploitation of a remote-access appliance (Elevation); policy or signal tampering (Tampering) |
| Preventive controls | Device-bound credentials; per-application PEPs; least privilege by scope, time and path; edge filtering; segmentation of what cannot authenticate |
| Detective controls | Decision logs; impossible-travel and new-device detections; signal-to-enforcement latency monitoring |
| Recovery | Revoke sessions by signal; rotate credentials; isolate segments (Chapter 56) |

*Table 37.5 — Zero Trust threat model.*

## 37.10 Practice

### 37.10.1 Practical implementation

This chapter has no laboratory of its own; its principles are implemented in Lab 27 (policy engine, administrator and enforcement point, Chapter 38), Lab 26 (identity-aware proxy) and Lab 30 (default-deny mesh policy, Chapter 39), Labs 28–29 (device-aware policy and session re-evaluation, Chapter 40) and Lab 39 (Shared Signals, Chapter 40A).

### 37.10.2 Exercises

1. List every access path to one application you know — users, administrators, APIs, batch jobs, backups. Mark which pass an explicit decision and which rely on network location.
2. Rewrite three firewall rules from a real or invented rule set as identity-based policies (subject, device, resource, action, context). Which rule cannot be rewritten, and why?
3. Score Enterprise One's Networks pillar against the CISA stages and write the three changes that would move it one stage.
4. For the walkthrough in Section 37.5.3, state for each step what happens if that component is unavailable, and whether Enterprise One should fail open or closed there.
5. Write the policy for a contractor who needs one internal web application for six weeks, from her own laptop.

### 37.10.3 Investigation

In September 2022 Uber disclosed a breach in which, by its own account, an attacker likely bought an external contractor's corporate password after malware infected the contractor's personal device, then repeatedly tried to sign in, triggering two-factor approval requests; the contractor eventually accepted one. The attacker then accessed several other employee accounts, obtaining elevated permissions to tools including G-Suite and Slack, posted in a company-wide Slack channel, changed an internal DNS configuration, and accessed an internal finance tool and the company's HackerOne dashboard; Uber attributed the attack to an actor affiliated with Lapsus$ and stated it found no evidence of access to production systems or sensitive user data. Analyse: which step depended on an implicit trust decision; what a device certificate requirement (Section 37.5.3, step 3) and a phishing-resistant authenticator would have changed; why "several other employee accounts" were reachable from one contractor account and which least-privilege dimension (scope, time, path) failed; which signals could have triggered re-evaluation during the attack (Chapter 40); and which perimeter controls were irrelevant to it and which remained useful.

### 37.10.4 Architecture challenge

Enterprise One acquires a 400-person software company that runs on a flat office network, a VPN, an on-premises Active Directory, a self-hosted Git server and a mix of SaaS tools, with contractors on personal laptops. Design the first eighteen months of its Zero Trust journey: the order of workstreams and why, what stays as a perimeter control and for how long, how the acquired directory and devices join Enterprise One's identity and device planes (Chapters 41 and 44), which applications go behind C-19 first, how contractors are handled without managed devices, and the metrics that would show progress to the risk committee.

### 37.10.5 Review questions

1. What assumption does the perimeter model make, and which three changes broke it?
2. How did the meaning of Zero Trust shift between Kindervag's report and NIST SP 800-207?
3. What does "explicit trust" require that "implicit trust" does not?
4. Name the three dimensions in which Zero Trust applies least privilege.
5. Name CISA ZTMM 2.0's pillars, cross-cutting capabilities and stages.
6. Which perimeter controls remain under Zero Trust, and why?

## Key takeaways

- Zero Trust removes implicit trust based on network location; it does not mean trusting nothing.
- Every access is an explicit decision with named inputs — identity, device, resource, context — and a record.
- Least privilege applies to scope, time and path; continuous verification needs bounded lifetimes and signals.
- Maturity models (CISA ZTMM 2.0, DoD) are planning tools; Zero Trust is measured by coverage of access paths.
- Zero Trust does not eliminate perimeter controls: edge filtering, DDoS protection and segmentation of what cannot authenticate remain.

## Further reading

- NIST SP 800-207, *Zero Trust Architecture* — Sections 2 (tenets) and 3 (logical components).
- R. Ward and B. Beyer, "BeyondCorp: A New Approach to Enterprise Security", USENIX *;login:*, December 2014.
- CISA, *Zero Trust Maturity Model*, Version 2.0, April 2023.
- OMB M-22-09, *Moving the U.S. Government Toward Zero Trust Cybersecurity Principles*, 26 January 2022.

## Official references

- NIST SP 800-207, *Zero Trust Architecture*, NIST Final, August 2020 [NIST-SP-800-207].
- CISA, *Zero Trust Maturity Model*, Version 2.0, April 2023 [CISA-ZTMM-2].
- Office of Management and Budget, Memorandum M-22-09, 26 January 2022 [OMB-M-22-09].
- US Department of Defense CIO, *DoD Zero Trust Strategy*, November 2022 [DOD-ZT-STRATEGY].
- J. Kindervag, *No More Chewy Centers: Introducing the Zero Trust Model of Information Security*, Forrester Research, 2010 [Kindervag2010].
- Uber, *Security update*, 16 September 2022 (updated 19 September 2022) [UBER-2022].
