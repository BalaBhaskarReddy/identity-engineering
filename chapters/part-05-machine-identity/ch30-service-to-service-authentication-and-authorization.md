---
chapter: "30"
title: "Service-to-Service Authentication and Authorization"
part: "V"
status: COMPLETE
version: 0.2.2
standards_checked: 2026-11-23
depth: Focused
omitted_template_sections:
  - "SVID issuance and attestation: Chapter 32"
  - "Mesh enforcement of service policies: Chapter 36"
  - "Gateway (north-south) enforcement: Chapter 45"
enterprise_one_elements: [C-03, C-15, C-17, C-18, C-20, C-21, C-22, C-25, C-26, C-29, C-38, AP-01, AP-06, AP-07, TB-3, TB-4, TB-9, AF-09, AF-12, AZ-01, AZ-02, AZ-06, LF-06, R-07]
labs: ["23"]
code: [labs/lab-23-service-to-service/src/s2s.py]
independent_review: "passed 2026-11-23"
structure: ten-part
editorial_rules: 2026-11-23
revision_note: "0.2.0 applies the independent review of 2026-11-23 (ch30-independent-review.md) and retrofits the editorial rules of 2026-11-23: Section 30.2.1 Where this sits with Figure 30.0 (CD-6); Section 30.5.3, the flagship walkthrough FS-05 (service-to-service call with workload identity) with a compromised-service failure branch; Section 30.7.3 When not to use it, including the mTLS-is-not-authorization and OAuth-is-not-universal corrections; Foundations subsections renumbered; 0.1.0 archived in archive/ch30-v0.1.0-prereview/"
---

# Chapter 30 — Service-to-Service Authentication and Authorization

## Chapter overview

Inside a microservice architecture most requests are made by software to software. A customer's payment enters through the API gateway once and then crosses half a dozen internal services, each of which must decide whether to act. Two questions arise at every hop, and they are different: *which workload is calling me?* and *on whose behalf, for which transaction?* Network location answered the first question badly for decades; the user's access token, forwarded from service to service, answered the second dangerously. This chapter builds the modern answer: workload identities authenticated with mutual TLS (or signed workload tokens), service authorization on those identities, and request context propagated with purpose-built tokens.

Lab 23 runs three services on real TLS 1.3 sockets with X.509-SVIDs from Lab 21's SPIRE model and propagates a transaction token through the call chain, with tests for the attacks the design must stop.

## Learning objectives

After studying this chapter you will be able to:

1. Explain why network location is not service identity and what replaces it.
2. Compare mutual TLS, signed workload tokens and HTTP message signatures for service authentication.
3. Separate workload authorization ("may this service call me?") from transaction authorization ("may this request do this?").
4. Choose between forwarding, exchanging and transaction tokens for propagating user context, and explain the confused deputy risk.
5. Design trust boundaries and federation between service trust domains.
6. Implement and test SVID-based mTLS with Txn-Token propagation.

## 30.1 Why

### 30.1.1 Historical background

The first internal service architectures trusted the network: anything inside the data centre perimeter could call anything else, sometimes with a shared password in configuration. Firewalls and VLANs segmented that trust, but a segment is not an identity — every process in it looks the same to its neighbours — and lateral movement after a single compromise became the defining pattern of large breaches. Service-oriented architectures added WS-Security and SAML tokens between services; web APIs replaced them with API keys and, later, OAuth access tokens forwarded downstream.

The modern design came from large platform operators. Google's internal system (described publicly in the BeyondProd paper, December 2019) authenticated every service with a platform-issued identity and mutual TLS and treated the network as hostile; SPIFFE (accepted into the CNCF sandbox in March 2018 and graduated in September 2022) generalised the identity format; service meshes (Chapter 36) made mutual TLS between workloads the default. For user context, OAuth token exchange (RFC 8693, January 2020) provided a standard way to obtain a downstream token, and the IETF OAuth working group's Transaction Tokens draft (draft-ietf-oauth-transaction-tokens-11, July 2026, Internet-Draft (WG)) defines short-lived tokens that carry the subject and transaction context through a call chain inside one trust domain. The IETF WIMSE working group is standardising workload-to-workload authentication across systems: workload credentials, a workload proof token, mutual TLS and HTTP message signatures, all still Internet-Drafts.

### 30.1.2 Problems being solved

- **Service identity** that survives IP reuse, autoscaling and multi-cluster deployment.
- **Mutual authentication** so that both caller and callee know whom they talk to.
- **Credential distribution** to thousands of short-lived workloads without secrets in images.
- **Service authorization** that is least-privilege at the level of individual services and operations.
- **Context propagation** so that the fifth service in a chain still knows the customer, the transaction and its limits — and cannot be tricked into acting with authority it was not given.
- **Containment** of a compromised service (R-07).

## 30.2 Foundations

### 30.2.1 Where this sits

<!-- html-figure: ch30-where -->
<!-- static-only -->
![Figure 30.0 — Where service-to-service authentication sits in the machine identity architecture (CD-6)](../../diagrams/canonical/CD-6.svg)

Highlighted in the interactive edition: payments-api; ledger; SPIRE agent; SPIRE server (C-22); Private PKI (C-25); HSM / KMS (C-26).
<!-- /static-only -->

*Figure 30.0 — Where service-to-service authentication sits in the machine identity architecture (CD-6).*


Figure 30.0 highlights the path of a service-to-service call in the runtime trust domain TB-4: two workloads (`payments-api` and `ledger`) holding X.509-SVIDs delivered by the per-node SPIRE agent, the SPIRE server C-22 that attests nodes and signs SVIDs (AF-09; Chapter 32), and the private PKI C-25 and HSM/KMS C-26 that anchor its signing key in key custody TB-9 (Chapter 31). The call itself is AF-12: mutual TLS carries the peer's SPIFFE ID, and the `Txn-Token` header carries the customer and the transaction. Three neighbours sit on the authorization diagram CD-5 rather than on this one: the API gateway C-18, where the customer's access token from C-03 is validated and stops (AZ-01, TB-3; Chapters 14 and 45); the token exchange and Txn-Token service C-17, which turns that token into a Txn-Token for the trust domain (Chapter 15); and the enforcement points that decide on what arrives — the mesh C-21 on the peer SPIFFE ID (AZ-06; Chapter 36) and the service with the policy decision service C-15 on the transaction (AZ-02; Chapter 27). Every hop's decision record goes to the logging pipeline C-38 and the SIEM C-29 with the same `txn` identifier. This chapter owns flagship scenario FS-05 — a service-to-service call with workload identity — walked through in Section 30.5.3; Chapters 32 and 36 extend it.

### 30.2.2 Before you read

- **Chapter 15** — token exchange (RFC 8693), actor claims, delegation chains.
- **Chapter 14** — sender-constrained tokens (mTLS-bound, DPoP).
- **Chapter 27** — PEP and PDP placement, layered enforcement.
- **Chapters 31 and 32** — X.509 and SPIFFE mechanics, which this chapter uses.

### 30.2.3 Key terms

| Term | Meaning |
|---|---|
| Service identity | The identity of a workload, independent of network address; at Enterprise One a SPIFFE ID such as `spiffe://prod.enterprise-one.example/ns/payments/sa/ledger`. |
| East-west traffic | Requests between services inside the runtime plane, as opposed to north-south traffic through the edge. |
| Trust domain | The administrative boundary within which one authority issues workload identities (TB-4). |
| Workload authorization | A decision on the calling workload's identity: may `payments-api` call `ledger`'s `post-entry`? (AZ-06). |
| Transaction authorization | A decision on the request's subject and context: may this customer's payment of this amount be posted? |
| Token propagation | Passing user or request context downstream: forwarding, exchanging, or issuing transaction tokens. |
| Transaction token (Txn-Token) | A short-lived JWT (`typ` `txntoken+jwt`) issued by a trust domain's Transaction Token Service (TTS), carrying subject, scope and immutable transaction context through the call chain. |
| Confused deputy | A service that uses its own authority on behalf of a caller who should not have it. |

*Table 30.1 — Service-to-service terms.*

## 30.3 Mental models

### 30.3.1 Two questions at every hop

A service receiving a request must answer *who is calling* (a workload) and *for whom and for what* (a subject and a transaction). Neither answer substitutes for the other. A valid peer identity does not mean the request is legitimate — a compromised `payments-api` is still `payments-api`. A valid user token does not mean the caller is the service that should be presenting it — anyone who obtained the token can present it.

**Rule:** authorize every inbound request on both the authenticated peer workload and the propagated transaction context, and log both.

### 30.3.2 The network is not an identity

IP addresses are reused within seconds in an autoscaled cluster, shared behind proxies and NAT, and spoofable within a compromised segment. Network policy remains useful as a coarse outer layer — it reduces reachable surface — but authentication must be cryptographic and bound to a workload identity.

**Rule:** never grant access based on source address alone inside the runtime plane; use network policy only to narrow what identity-based authorization then decides.

### 30.3.3 Narrow as you go, never widen

Context propagated down a call chain may be narrowed at each hop (fewer scopes, a single resource) but never widened. Token exchange and transaction tokens are mechanisms for narrowing; forwarding the original user token is not, because every downstream service receives the full authority the user granted to the client, and any of them can replay it anywhere it is accepted.

**Rule:** do not forward the inbound user access token beyond the first resource server; derive a narrower, audience-restricted token for each downstream purpose.

### 30.3.4 Trust domains are blast-radius boundaries

A trust domain's issuer can mint any identity in it. Production and non-production must therefore be separate trust domains (Enterprise One: `prod.enterprise-one.example`, `nonprod.enterprise-one.example`), and identities from another domain are accepted only through explicit federation with explicit authorization.

**Rule:** treat a foreign trust domain's identities as external callers — federate bundles deliberately and authorize foreign SPIFFE IDs explicitly, never by trust-domain wildcard.

## 30.4 Mechanics

### 30.4.1 Service identity

A service identity must be issued by an authority both sides trust, bound to a key the workload holds, short-lived and rotated automatically, and expressive enough for policy. SPIFFE IDs satisfy this when issued as X.509-SVIDs (exactly one URI SAN carrying the SPIFFE ID; leaf `cA` false; key usage `digitalSignature`; both `serverAuth` and `clientAuth` if extended key usage is present) or as JWT-SVIDs (`sub` the SPIFFE ID, `aud` required, `exp` required). Kubernetes service account tokens are also workload identities, but their audience and issuer are cluster-specific; Enterprise One uses them only to bootstrap other credentials (Chapters 32 and 33).

### 30.4.2 Mutual authentication

| Mechanism | Proves | Strengths | Limits |
|---|---|---|---|
| mTLS with X.509-SVIDs | Both peers hold keys for their SVIDs | Transport-level, no application changes with a mesh; confidentiality included; channel-bound | Terminates at proxies and load balancers: identity of the original caller lost across L7 hops |
| JWT-SVID or other workload token as bearer | Caller obtained a token for this audience | Survives proxies; simple | Bearer: replayable within lifetime and audience; needs TLS |
| Workload Proof Token (WIMSE draft) | Caller holds the key bound to its workload credential, for this request | Proof of possession at application layer | Internet-Draft (draft-ietf-wimse-wpt-02); little deployment |
| HTTP message signatures (RFC 9421, WIMSE profile) | Caller signed these request components | Survives proxies; integrity of selected fields | WIMSE profile still a draft (draft-ietf-wimse-http-signature-09, AD Evaluation) |

*Table 30.2 — Service authentication mechanisms.*

In SPIFFE-style mTLS, the client validates the server's chain against the trust bundle and then checks the server's **SPIFFE ID**, not a DNS name — a ledger client wants to talk to `.../sa/ledger`, wherever it runs. The server validates the client's chain and extracts the client's SPIFFE ID for authorization. Lab 23's client refuses to send anything until the server's ID matches (Listing 30.1's caller), and its server authorizes the peer before reading the Txn-Token.

### 30.4.3 Credential distribution

Workloads obtain their SVIDs from a node-local agent over the SPIFFE Workload API, which by specification does not authenticate callers directly; the agent attests them out of band from kernel and orchestrator facts (Chapter 32). The private key is generated by the agent or workload and never leaves the node; SVIDs are rotated well before expiry, and libraries (go-spiffe, java-spiffe, py-spiffe) or a mesh proxy (Envoy via SDS, Chapter 36) reload them without restarts. Distribution by copying certificates into images or Kubernetes Secrets defeats the purpose and is prohibited at Enterprise One.

### 30.4.4 Service authorization

Workload authorization (AZ-06) is expressed as an allowlist of caller SPIFFE IDs per operation, enforced in the mesh (Istio AuthorizationPolicy `principals`, Chapter 36) and, for sensitive operations, again in the service. Transaction authorization happens in the service with the PDP (AZ-02, Chapter 27), using the subject and context from the Txn-Token. Listing 30.1 shows Lab 23's decision function: peer first, then Txn-Token verification, required scope, and a limit check on immutable transaction context.

*Listing 30.1 — A service PEP that authorizes peer workload and transaction separately (excerpt of `labs/lab-23-service-to-service/src/s2s.py`; Python 3.13; teaching code)*

```python
def decide(self, peer: str, msg: dict) -> dict:
    if peer not in self.allowed_peers:                                     # workload-level (AZ-06)
        raise Denied(f"peer {peer} not allowed to call {self.name}")
    txn = self.tts.verify(msg.get("Txn-Token", ""))                         # transaction-level context
    if self.required_scope not in txn["scope"].split():
        raise Denied(f"Txn-Token scope lacks {self.required_scope}")
    if self.limit:                                                         # fail closed: no amount, no pass
        try:
            amount = float(txn["tctx"]["amount"])
        except (KeyError, TypeError, ValueError):
            raise Denied("transaction context has no valid amount") from None
        if not amount <= self.limit:                                       # also refuses NaN
            raise Denied("amount above this service's limit")
    self.audit.append({"peer": peer, "sub": txn["sub"], "txn": txn["txn"], "op": msg.get("op")})
    if self.downstream:
        target_port, target_id = self.downstream
        return call(self.svid, self.bundle, target_port, target_id, {"op": "post-entry", "Txn-Token": msg["Txn-Token"]})
    return {"ok": True, "by": self.name, "sub": txn["sub"], "txn": txn["txn"]}
```

### 30.4.5 Token propagation

| Pattern | Downstream receives | Audience | Risk | Use at Enterprise One |
|---|---|---|---|---|
| Forward the user's access token | The client's full grant | The first API's audience | Replay against any service accepting that audience; downstream services gain user authority | Never beyond the first resource server |
| Token exchange per hop (RFC 8693) | A new token for the downstream audience, optional `act` | Downstream service | AS load and latency per hop; nested `act` | At trust-boundary crossings and for partner APIs (C-17) |
| Transaction token (draft) | `txntoken+jwt` with `sub`, `scope`, `tctx`, `rctx`, `txn`, `req_wl` | The trust domain | Bearer within the domain for minutes | Inside `prod.enterprise-one.example` (AF-12) |
| JWT-SVID | The calling workload's identity only | One downstream service | Bearer; no user context | Across L7 proxies where mTLS identity is lost |

*Table 30.3 — Token propagation patterns.*

A Txn-Token is obtained by an edge workload from the trust domain's TTS with an RFC 8693 token-exchange request (`grant_type` `urn:ietf:params:oauth:grant-type:token-exchange`, `requested_token_type` `urn:ietf:params:oauth:token-type:txn_token`, `audience` the trust domain, `scope`, `subject_token`, and recommended `request_context` and `request_details`). The token's required claims are `iat`, `aud` (the trust domain), `exp`, `txn` (a unique transaction identifier), `sub`, `scope` and `req_wl` (the requesting workload); `tctx` (immutable transaction context) and `rctx` (request context) are recommended. It travels in the `Txn-Token` HTTP header, not in `Authorization`. A replacement Txn-Token may narrow but must not expand permitted actions and must not change `txn`, `sub` or `aud`; lifetimes should be minutes or less.

An illustrative Txn-Token payload from Lab 23 (generated with a throw-away key; *illustrative value — not a real credential*):

```json
{"iat": 1795430000, "aud": "prod.enterprise-one.example", "exp": 1795430060,
 "txn": "3f6c1e0b9a7d42e8c5b1a0f9", "sub": "cust-4711", "scope": "payments:post",
 "req_wl": "spiffe://prod.enterprise-one.example/ns/edge/sa/gateway",
 "tctx": {"amount": "120.00", "account": "a-200"}, "rctx": {"client_ip": "198.51.100.7"}}
```

| Claim | Meaning |
|---|---|
| `aud` | The trust domain; services in another domain must reject it |
| `txn` | One identifier for the whole call chain — the join key for audit |
| `sub` | The customer, as known inside the trust domain |
| `scope` | The narrowest purpose, set by the TTS (not necessarily the client's scope) |
| `req_wl` | The workload that requested the token (here the gateway) |
| `tctx` | Immutable transaction facts downstream services may rely on |
| `rctx` | Environmental request facts |

*Table 30.4 — Transaction token claims used in Lab 23.*

### 30.4.6 Delegated service access and federation

When a service must act for a user in another trust domain or at a partner, token exchange at the boundary produces a token for that audience with `act` naming the service (Chapter 15). Service identity federation between SPIFFE trust domains exchanges trust bundles (Chapter 32) so that mTLS can authenticate foreign workloads; authorization must then name foreign SPIFFE IDs explicitly. Federation to cloud providers uses JWT-SVIDs or Kubernetes tokens as OIDC assertions (Chapter 33).

### 30.4.7 Microservice trust boundaries

Enterprise One draws service trust boundaries at the trust domain (TB-4), at the namespace (team ownership; default-deny mesh policy per namespace), and around high-value services (payments, ledger, key management) that re-check authorization in-service even when the mesh has allowed the call. The token boundary TB-3 separates tokens issued to clients by the identity plane from tokens used inside the runtime plane: external access tokens stop at the first API; Txn-Tokens never leave the trust domain.

## 30.5 End-to-end flows

### 30.5.1 A payment through three services (AF-12)

Figure 30.1 is the sequence implemented in Lab 23.

```mermaid
sequenceDiagram
    autonumber
    participant GW as Gateway (edge)
    participant TTS as Txn-Token Service
    participant PAY as payments-api
    participant LED as ledger
    Note over GW: Customer access token validated (AZ-01)
    GW->>TTS: Token exchange over mTLS - subject_token, audience prod trust domain, scope payments:post, request_details
    Note over TTS: Requester must be an edge workload, scope within subject token
    TTS-->>GW: Txn-Token (typ txntoken+jwt, txn, sub, tctx amount 120.00)
    GW->>PAY: mTLS (SVID gateway) + Txn-Token header
    Note over PAY: Peer gateway allowed, Txn-Token valid, scope payments:post
    PAY->>LED: mTLS (SVID payments-api) + same Txn-Token
    Note over LED: Peer payments-api allowed, amount within ledger limit
    LED-->>PAY: posted (txn id)
    PAY-->>GW: accepted
    Note over LED: Attack point - reporting service with a valid SVID is refused by peer policy
    Note over LED: Attack point - forwarded customer access token refused (typ at+jwt)
```
<!-- html-figure: ch30-mmd-1 -->

*Figure 30.1 — A payment through gateway, payments-api and ledger with SVID mTLS at each hop and a transaction token carrying subject and context (AF-12, AZ-06, TB-4).*

### 30.5.2 Stepping through the attacks

Figure 30.2 is interactive in the HTML edition: the normal flow, then four attacks the design stops.

<!-- html-figure: ch30-call-chain -->
<!-- static-only -->
*Figure 30.2 — Lab 23's call chain and four attacks: a valid but unauthorized peer, a forwarded user token, a tampered transaction context and an authentic but over-limit amount. Interactive in the HTML edition.*

| Step | Normal | Attack |
|---|---|---|
| 1 | Gateway exchanges the customer token for a Txn-Token | Reporting service (valid SVID) calls ledger directly → peer not allowed |
| 2 | Gateway → payments-api over mTLS; peer and Txn-Token checked | payments-api forwards the customer access token → `typ` `at+jwt` rejected |
| 3 | payments-api → ledger with the same Txn-Token | Amount in `tctx` changed in transit → signature fails |
| 4 | Ledger checks its own limit on `tctx.amount` and posts | 25,000 EUR payment → ledger's limit denies even though the chain is authentic |
| 5 | One `txn` identifier in every audit record | Every refusal logged with peer SPIFFE ID and reason |
<!-- /static-only -->

### 30.5.3 FS-05 — a service-to-service call with workload identity: a complete walkthrough

This is the book's flagship walkthrough of a service-to-service call (FS-05). A customer pays 120.00 EUR from account `a-200` in the mobile app; the request crosses the API gateway, `payments-api` and `ledger` in production cluster A. Figure 30.1 shows the message sequence; the steps below say what each component checks and why.

1. **Node attestation (C-20 → C-22).** Before any workload runs, the SPIRE agent on each EKS node proves which node it is to the SPIRE server with a projected service account token (the `k8s_psat` node attestor) and receives its own agent SVID. The server signs under an intermediate chained to the services issuing CA of the private PKI C-25, whose keys are held in C-26 (TB-9; Chapters 31 and 32).
2. **Workload attestation and SVID issuance (AF-09).** When the `payments-api` pod starts, its Envoy sidecar asks the agent for credentials over the Workload API socket (SDS). The Workload API does not authenticate callers with secrets; the agent identifies the calling process from the kernel, asks the kubelet for its pod's namespace and service account, matches the registration entry that the service catalogue created (LF-06), and returns an X.509-SVID for `spiffe://prod.enterprise-one.example/ns/payments/sa/payments-api` together with the trust bundle. The private key never leaves the node; the agent rotates the SVID at half its lifetime. The gateway, the TTS and `ledger` obtain their SVIDs in the same way.
3. **Edge admission (C-18, AZ-01).** The app calls `POST /payments` at the API gateway C-18 with its DPoP-bound access token from the customer authorization server C-03 (FS-04, Chapter 14). The gateway checks signature, issuer, audience, expiry, the DPoP proof and the scope. The customer's token stops here: it is never sent into the runtime plane (TB-3).
4. **Txn-Token issuance (C-17).** The gateway sends an RFC 8693 token-exchange request to the Txn-Token service C-17 over mTLS with its own SVID: the customer token as `subject_token`, `requested_token_type` `urn:ietf:params:oauth:token-type:txn_token`, `audience` `prod.enterprise-one.example`, `scope` `payments:post` and the amount and account as request details. The TTS accepts requests only from edge workloads' SPIFFE IDs, checks that the scope is within the customer's grant, and returns a 60-second Txn-Token (`typ` `txntoken+jwt`) with a fresh `txn`, `sub` `cust-4711`, `req_wl` the gateway and the amount and account in the immutable `tctx`. It logs the issuance with the `txn`.
5. **Hop 1: gateway → `payments-api` (C-21, AZ-06).** The gateway opens mutual TLS to `payments-api`'s sidecar. Each side validates the other's chain against the trust bundle; the gateway also checks that the server's SPIFFE ID is `payments-api`'s, not merely that the certificate chains to the bundle. The receiving sidecar evaluates the mesh AuthorizationPolicy generated from the catalogue: the gateway's identity may call `POST /payments`; everything else in the namespace is denied by default.
6. **Transaction authorization in `payments-api` (AZ-02, C-15).** The service verifies the Txn-Token — signature with the TTS key, `typ`, `aud` equal to its own trust domain, expiry — and the `payments:post` scope, then asks the policy decision service C-15 (AuthZEN) whether `cust-4711` may pay from `a-200`, with the amount from `tctx`. The PDP checks account ownership against the system of record and permits (FS-07, Chapter 27).
7. **Hop 2: `payments-api` → `ledger`.** `payments-api` calls `ledger`'s `post-entry` over mTLS with its own SVID and the *same* Txn-Token. `ledger`'s sidecar allows only `payments-api` for that operation; because `ledger` is a high-value service it also re-checks the peer SPIFFE ID in-service (as reported by its own proxy; Chapter 36 explains why such a header must never be accepted from the network) and applies its own limit to `tctx.amount`, independent of every earlier decision (Section 30.4.7).
8. **Result and records (C-38 → C-29).** `ledger` posts the entry and the responses return along the chain. Every hop has logged the peer SPIFFE ID, `sub`, `txn`, operation and decision; mesh access logs and PDP decision records carry the same `txn`, so the logging pipeline C-38 can reassemble the transaction, and the SIEM C-29 watches for call-graph edges that are not in the catalogue and for spikes of peer denials.

**Failure branch — a compromised service with a valid identity.** An attacker gains code execution in `reporting` (namespace `analytics`), which holds a perfectly valid SVID. (a) It calls `ledger`'s `post-entry` directly: the mTLS handshake *succeeds* — authentication works exactly as designed — and `ledger`'s sidecar refuses the request because `reporting` is not in the operation's allowlist; the denial is logged with the peer SPIFFE ID and C-29 alerts on a new call-graph edge. This is why mTLS alone is not authorization: it told `ledger` precisely who was calling, and only the policy said no. (b) It asks the TTS for a Txn-Token to impersonate a customer: refused, because `reporting` is not an edge workload. (c) It adds an `X-User-Id` header: ignored, because services take the subject only from a verified Txn-Token. Containment: responders delete `reporting`'s registration entries so that its SVID cannot be renewed — the current one stays valid until it expires (one hour by default) — and add a mesh deny policy for its SPIFFE ID immediately (Chapter 56). A separate operational failure ends the same way: if the SPIRE agent on a node is unreachable for longer than the SVIDs' remaining lifetime, handshakes from that node fail closed (Table 30.5).

## 30.6 Failure modes

### 30.6.1 Operational failure modes

| Failure | Cause | Effect | Mitigation |
|---|---|---|---|
| SVID expiry | Agent unreachable longer than SVID lifetime | Handshakes fail across the node | Lifetimes longer than agent outage budget; HA SPIRE; alerts on rotation failures |
| Bundle mismatch | Trust bundle not yet propagated after CA rotation | Peers reject each other | Overlapping bundles (Chapter 35); bundle distribution before issuance from new keys |
| TTS outage | Edge cannot mint Txn-Tokens | New transactions fail | TTS replicas per cluster; fail closed for payments (AP-07) |
| Clock skew | Node clocks drift | Short-lived tokens rejected or accepted late | NTP monitoring; small leeway (seconds) |
| L7 proxy terminates mTLS | Ingress or gateway in the path | Downstream sees the proxy's identity | JWT-SVID or message signatures across the hop; proxy forwards no caller-asserted identity headers |
| Policy drift | Mesh allowlists edited by hand | Unexpected denies or allows | Policies generated from the service catalogue; tests in CI (Lab 24) |

*Table 30.5 — Operational failure modes of service-to-service security.*

### 30.6.2 Common mistakes

- Trusting an `X-User-Id` or `X-Forwarded-Client-Cert` header that any caller can set.
- Forwarding the customer's access token to every internal service.
- Authenticating services with mTLS and then authorizing on the trust domain alone ("anything in prod may call me").
- Using DNS hostname verification for workload identities that move between hosts.
- One Txn-Token audience shared by production and non-production.
- Accepting a JWT-SVID with a trust-domain-wide audience (the JWT-SVID specification discourages broad audiences).

## 30.7 Trade-offs

### 30.7.1 Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| Service authentication | Mesh mTLS · library mTLS · JWT-SVID · message signatures | Mesh mTLS by default; library mTLS where no mesh; JWT-SVID across L7 proxies | Mesh operations; library adoption |
| Where to enforce workload authorization | Mesh only · service only · both | Mesh for all; service as well for payments, ledger, keys | Duplicate policy maintenance |
| User context propagation | Forward · exchange per hop · Txn-Token | Txn-Token inside the domain; exchange at boundaries | TTS operation; draft standard |
| Trust domain layout | One per environment · per cluster · per business unit | One per environment (ADR-003 evaluated in Chapter 32) | Federation complexity if split |
| Txn-Token lifetime | Seconds · minutes | 60 seconds for synchronous paths; replacement tokens for long chains | Replacement calls |

*Table 30.6 — Service-to-service design decisions.*

### 30.7.2 Comparison with alternatives

Network segmentation alone is cheaper to run but cannot distinguish two workloads on the same segment. API keys between services are easy to adopt and impossible to govern at scale. Per-hop OAuth token exchange gives every hop a properly scoped, audience-restricted token and works across organisations, at the price of an authorization server call per hop; transaction tokens trade that per-hop cost for a domain-wide audience, which is acceptable only within one trust domain with strong workload authentication. Enterprise One combines them: mTLS identity everywhere, Txn-Tokens inside the domain, exchange at its edges.

### 30.7.3 When not to use it

- **mTLS as the authorization decision.** Mutual TLS authenticates the peer; it does not decide whether the peer may perform this operation, and accepting "any certificate from our CA" or "anything in `prod`" turns every compromised service into a skeleton key (Chapter 31; the failure branch of Section 30.5.3). Use mTLS for identity and add a per-operation allowlist on the peer SPIFFE ID, plus transaction authorization where the request carries a subject.
- **Transaction tokens across trust domains or organisations.** A Txn-Token's audience is one trust domain and its key is known only there; sending it to a partner or another domain leaks a domain-wide bearer token. At those boundaries use token exchange (RFC 8693) for an audience-restricted token naming the partner API (Chapter 15).
- **Transaction tokens for asynchronous or long-running work.** A message consumed from a queue an hour later finds its 60-second Txn-Token expired, and long chains of replacement tokens weaken the "minutes or less" property. Authorize the job when it is enqueued, carry a signed job record with the subject and purpose, and let the consumer act with its own workload identity, authorized for that job type.
- **OAuth client credentials for east-west calls inside one trust domain.** A client secret or key per service plus an authorization-server round trip adds a credential to manage and an availability dependency without adding identity that SVID mTLS does not already provide (Chapter 34). Use OAuth where the callee is in another administrative domain or needs scopes issued by an authorization server.
- **JWT-SVIDs as bearer tokens where mTLS reaches end to end.** A bearer JWT can be replayed within its lifetime to its audience; use it only to cross L7 proxies that terminate TLS, with the narrowest audience, and prefer mTLS elsewhere.
- **HTTP message signatures or workload proof tokens as the default today.** RFC 9421 is a standard, but the WIMSE profiles are drafts with little deployment (Table 30.2); adopt them where untrusted intermediaries must be crossed and both ends are under your control, not as a general replacement for mTLS.
- **The full SPIRE, mesh and TTS stack for a handful of services.** For three services owned by one team, a platform's own identity (cloud IAM roles, a mesh's default CA) or library mTLS with cert-manager certificates is cheaper to run and easier to get right; the Enterprise One design pays off with hundreds of services, many teams and regulated transactions.

## 30.8 Production reality

### 30.8.1 Architecture at Enterprise One

- **Identity:** SPIRE (C-22) issues X.509-SVIDs and JWT-SVIDs per workload; trust domains per environment (TB-4).
- **Transport:** Istio (C-21) enforces STRICT mTLS mesh-wide; workloads outside the mesh use go-spiffe or java-spiffe.
- **Workload authorization:** mesh AuthorizationPolicies generated from the service catalogue, default deny per namespace (AZ-06); payments, ledger and key services re-check peers in-service.
- **Context:** the token exchange and Txn-Token service (C-17) issues 60-second Txn-Tokens to edge workloads only; external access tokens stop at the first API (TB-3).
- **Transaction authorization:** in-service PEPs call the PDP (C-15) with subject and `tctx` (AZ-02).

### 30.8.2 Operations, monitoring and performance

mTLS handshakes with ECDSA P-256 keys add little latency on persistent connections; meshes reuse connections, so per-request cost is dominated by policy evaluation. Txn-Token issuance adds one round trip at the edge per transaction; verification downstream is a local signature check. Monitor: handshake failures by reason (unknown CA, expired, name mismatch), peer-denied counts per service pair, Txn-Token rejections by reason (`typ`, audience, expiry, signature), TTS latency and error rate, and call-graph edges not in the catalogue. Every service logs the peer SPIFFE ID, `sub` and `txn`, so that one transaction can be traced across the chain.

## 30.9 Security

| Category | Content |
|---|---|
| Assets | Workload keys and SVIDs; trust bundles; TTS signing keys; Txn-Tokens in flight; service authorization policies |
| Threat actors | Attacker with code execution in one service; malicious insider deploying a rogue workload; attacker on the network path |
| Entry points | Compromised pods; mis-registered workloads; L7 proxies; headers; TTS endpoint |
| Trust boundaries | TB-3 (identity plane to runtime), TB-4 (trust domains), namespace boundaries |
| Attack scenarios | Lateral movement from a compromised service (Elevation of privilege); replay of a forwarded user token (Spoofing); forged identity header behind a proxy (Spoofing); tampered transaction context (Tampering); cross-environment token reuse (Elevation); TTS abuse by non-edge workload (Elevation) |
| Preventive controls | SVID mTLS; peer allowlists per operation; Txn-Tokens with domain audience and short lifetime; edge-only TTS access; separate trust domains |
| Detective controls | Peer-denied and token-rejected alerts; new call-graph edges; one `txn` with unexpected services (Chapter 53) |
| Recovery | Delete the compromised workload's registration entries; rotate TTS keys; tighten policies (Chapter 56) |

*Table 30.7 — Service-to-service threat model.*

## 30.10 Practice

### 30.10.1 Practical implementation: Lab 23

Lab 23 (`labs/lab-23-service-to-service/`) obtains X.509-SVIDs for four workloads from Lab 21's SPIRE teaching model, runs `payments-api` and `ledger` as TLS 1.3 servers requiring client SVIDs, and propagates a Txn-Token minted by a Transaction Token Service that only accepts requests from the gateway. 11 tests cover the end-to-end chain with one `txn`, an authenticated but unauthorized peer, a forwarded access token, a tampered `tctx`, the ledger's own limit, a token for another trust domain, expiry and non-replacement of expired tokens, scope non-expansion in replacement tokens, TTS requester restriction, and server authentication by SPIFFE ID. SVIDs come from a teaching model of SPIRE (Chapter 32), messages are JSON lines rather than HTTP, and the TTS identifies requesters by an argument rather than by its own mTLS endpoint. Run `make test`.

### 30.10.2 Exercises

1. Add a JWT-SVID hop through an L7 proxy to Lab 23: the proxy terminates mTLS, and `ledger` must authenticate `payments-api` from a JWT-SVID with `aud` set to the ledger's SPIFFE ID.
2. Make the TTS an mTLS service and derive `req_wl` from the requester's peer certificate rather than from an argument.
3. Implement replacement Txn-Token issuance with a counter that limits how many times a chain may extend a token's lifetime.
4. Write the catalogue-to-policy generator: from a YAML list of allowed service edges, produce the allowlists Lab 23's services use, and a test that fails when an edge is missing.
5. Add a decision log to `ledger` recording peer, `sub`, `txn`, decision and reason, and query it for all hops of one transaction.

### 30.10.3 Investigation

In 2023 the actor Microsoft calls Storm-0558 used a Microsoft account (MSA) consumer signing key, issued in 2016, to forge tokens that Exchange Online accepted for enterprise mailboxes. The Cyber Safety Review Board's report (April 2024) found that the key's planned retirement in 2021 had been delayed and manual rotation paused, that Microsoft's common OpenID Connect metadata listed both consumer and enterprise signing keys while its SDKs had not been updated to distinguish the key types, so that enterprise systems could accept a consumer key, and that 22 enterprise organisations and 503 related personal accounts were accessed; the State Department detected the intrusion from MailItemsAccessed logs on 15–16 June 2023. Analyse the token-validation side of the incident as a service-to-service problem: which check (issuer, key-to-issuer binding, audience, tenant) would have stopped a token signed by the wrong authority; why "the library validates it" is not a design control; how a Txn-Token's `aud` pinned to a trust domain and a TTS key known only to that domain apply the same lesson; and what monitoring a resource server needs so that, like the State Department, it can see anomalous access by valid-looking tokens.

### 30.10.4 Architecture challenge

Enterprise One will expose its ledger to a newly acquired bank whose services run in their own Kubernetes clusters with their own SPIRE deployment (`acquired-bank.example`). Design the integration: federation of trust bundles, which foreign SPIFFE IDs may call which ledger operations, how the acquired bank's user context reaches the ledger (exchange at the boundary, transaction tokens on each side, or both), how audit joins transactions across the two domains, and how the trust is revoked if the acquired bank's issuer is compromised.

### 30.10.5 Review questions

1. What are the two questions every service must answer about an inbound request, and why can neither substitute for the other?
2. Why must SPIFFE-style mTLS clients check the server's SPIFFE ID rather than its DNS name?
3. Compare forwarding a user token, token exchange per hop and transaction tokens.
4. Which Txn-Token claims are required by draft -11, and why is `aud` the trust domain?
5. What happens to caller identity when an L7 proxy terminates mTLS, and how do you restore it?
6. Why must production and non-production be separate trust domains?

## Key takeaways

- Authenticate the calling workload cryptographically and separately authorize the transaction it carries.
- SPIFFE IDs in X.509-SVIDs make mTLS identity independent of network location; check IDs, not host names.
- Do not forward user access tokens; exchange at boundaries and use short-lived transaction tokens inside a trust domain.
- Narrow context at every hop; never widen it.
- Trust domains bound the blast radius; federate explicitly and authorize foreign identities by name.

## Further reading

- IETF, *Transaction Tokens* (draft-ietf-oauth-transaction-tokens-11) — the token format, TTS and security considerations.
- IETF WIMSE documents — architecture, workload credentials, proof tokens, mTLS and HTTP signature profiles.
- Google, *BeyondProd* (December 2019) — the design rationale for identity-based service security at platform scale.
- Cyber Safety Review Board, *Review of the Summer 2023 Microsoft Exchange Online Intrusion* (April 2024).

## Official references

- IETF, *Transaction Tokens*, draft-ietf-oauth-transaction-tokens-11, Internet-Draft (WG), July 2026, work in progress [I-D.oauth-transaction-tokens].
- IETF RFC 8693, *OAuth 2.0 Token Exchange*, Proposed Standard, January 2020 [RFC8693].
- SPIFFE, *X509-SVID*, *JWT-SVID*, *SPIFFE Workload API* and *Workload Endpoint* specifications, accessed 2026-11-23 [SPIFFE-STD].
- IETF WIMSE WG, *WIMSE Workload Credentials* (draft-ietf-wimse-workload-creds-03), *WIMSE Workload Proof Token* (draft-ietf-wimse-wpt-02), *Workload Authentication Using Mutual TLS* (draft-ietf-wimse-mutual-tls-03), *Workload-to-Workload Authentication with HTTP Signatures* (draft-ietf-wimse-http-signature-09), Internet-Drafts (WG), work in progress [I-D.wimse-workload-creds].
- IETF RFC 9421, *HTTP Message Signatures*, Proposed Standard, February 2024 [RFC9421].
- Cyber Safety Review Board, *Review of the Summer 2023 Microsoft Exchange Online Intrusion*, released April 2024 [INC-2024-CSRB-M365].
