---
chapter: "32"
title: "SPIFFE and SPIRE"
part: "V"
status: COMPLETE
version: 0.2.2
standards_checked: 2026-11-23
depth: Focused
omitted_template_sections:
  - "Using SVIDs between services: Chapter 30"
  - "SVIDs in the mesh (Envoy SDS, Istio integration): Chapter 36"
  - "SVIDs for AWS access (OIDC federation of JWT-SVIDs): Chapter 33"
enterprise_one_elements: [C-20, C-21, C-22, C-25, C-26, C-29, C-35, C-38, AP-04, AP-09, TB-4, TB-7, TB-9, AF-09, AF-12, LF-06, LF-10, ADR-003]
labs: ["21"]
code: [labs/lab-21-spire/src/spire_model.py]
independent_review: "passed 2026-11-23"
structure: ten-part
editorial_rules: 2026-11-23
revision_note: "0.2.0 applies the independent review of 2026-11-23 (ch32-independent-review.md: Figure 32.1 component identifier corrected; unverifiable SPIFFE start year removed; SPIRE 1.16.0 and CSI driver verified; upstream-authority rotation nuance) and retrofits the editorial rules of 2026-11-23: Section 32.2.1 Where this sits with Figure 32.0 (CD-6); Section 32.5.3 extending FS-05 with the issuance walkthrough and a node-compromise failure branch; Section 32.7.3 When not to use it; Foundations subsections renumbered; 0.1.0 archived in archive/ch32-v0.1.0-prereview/"
---

# Chapter 32 — SPIFFE and SPIRE

## Chapter overview

SPIFFE (the Secure Production Identity Framework For Everyone) is a set of specifications for workload identity: a URI naming scheme (the SPIFFE ID), two credential formats (X.509-SVID and JWT-SVID), a trust bundle format, a node-local API through which workloads receive their credentials without presenting any secret (the Workload API), and federation between trust domains. SPIRE (the SPIFFE Runtime Environment) is the reference implementation: a server that holds the trust domain's signing keys and registration entries, and agents on every node that attest the node and the workloads on it. Both are CNCF graduated projects (September 2022).

This chapter explains the specifications and SPIRE's architecture — trust domains, node attestation, workload attestation, SVID issuance and rotation, bundles and federation — and decides Enterprise One's trust-domain layout (ADR-003). Lab 21 is a labelled teaching model of SPIRE whose Workload API attests callers with real kernel credentials and whose SVIDs are validated with the SPIFFE project's own library.

## Learning objectives

After studying this chapter you will be able to:

1. Describe the SPIFFE specifications and how they fit together.
2. Construct valid SPIFFE IDs and explain the X.509-SVID and JWT-SVID rules.
3. Explain SPIRE's server, agent, node attestation and workload attestation, and how registration entries authorize issuance.
4. Describe the Workload API's security model and why it does not authenticate callers directly.
5. Explain trust bundles, federation and bundle endpoint profiles.
6. Design a production SPIRE deployment: trust domains, nesting, HA, key custody and registration automation.

## 32.1 Why

### 32.1.1 Historical background

Every platform once invented its own workload identity: Kerberos service principals, cloud instance roles, Kubernetes service accounts, mesh-issued certificates. None worked across platforms, and most bootstrapped from a secret. SPIFFE was created to define one portable identity and a way to deliver it by attestation instead of secrets — solving what its community calls the "bottom turtle" problem: the first credential must come from something the platform can verify about the workload, not from another credential. The project joined the CNCF sandbox in March 2018, became incubating in June 2020 and graduated in September 2022. SPIRE releases on a regular cadence; release 1.16.0 added, among other things, experimental WIT-SVID support for the WIMSE workload identity token and a `kmip` key manager (from the release notes). The IETF WIMSE working group is defining workload identifiers and credentials for multi-system environments in a way designed to interoperate with SPIFFE (Internet-Drafts).

### 32.1.2 Problems being solved

- **A portable workload name** that does not depend on IP addresses, hosts or one platform.
- **Secretless bootstrap:** workloads receive credentials without holding a secret first.
- **Short-lived, automatically rotated credentials** for mTLS and application-level tokens.
- **Authorization of issuance:** only the right workload on the right node receives a given identity.
- **Interoperation across trust domains** and organisations.

## 32.2 Foundations

### 32.2.1 Where this sits

<!-- html-figure: ch32-where -->
<!-- static-only -->
![Figure 32.0 — Where SPIFFE and SPIRE sit in the machine identity architecture (CD-6)](../../diagrams/canonical/CD-6.svg)

Highlighted in the interactive edition: SPIRE agent; SPIRE server (C-22); payments-api; ledger; Private PKI (C-25); HSM / KMS (C-26); On-prem workload.
<!-- /static-only -->

*Figure 32.0 — Where SPIFFE and SPIRE sit in the machine identity architecture (CD-6).*


Figure 32.0 highlights SPIRE's place in the machine identity architecture. The SPIRE server C-22 signs SVIDs for the production trust domain TB-4 under an intermediate certified by the services issuing CA of the private PKI C-25, whose key is in C-26 (TB-9; Chapter 31). On every node a SPIRE agent attests itself to the server — EKS nodes with projected service account tokens, on-premises hosts with TPM DevIDs (Chapter 31A) — and then attests the workloads that call its Workload API, delivering X.509-SVIDs, JWT-SVIDs and trust bundles to workloads such as `payments-api` and `ledger` (AF-09). What crosses outward: X.509-SVIDs are presented in mutual TLS between services, by Envoy through the agent's SDS (AF-12; Chapters 30 and 36, mesh C-21 on CD-5); JWT-SVIDs cross L7 proxies and can be presented as OIDC-style assertions to cloud federation (Chapter 33); bundles cross trust-domain boundaries only through explicit federation (TB-7 for partners). What arrives inward: registration entries from the service catalogue pipeline (LF-06) and agent registrations (LF-10) for AI agents, which receive their workload identity here before any delegation is added (C-35; Chapters 52 and 52A). SPIRE's issuance and registration logs go to C-38 and C-29. This chapter extends flagship scenario FS-05 (Section 30.5.3) with the issuance side in Section 32.5.3.

### 32.2.2 Before you read

- **Chapter 31** — X.509, path validation, CA hierarchies.
- **Chapter 30** — how services use SVIDs.
- **Chapter 31A** — attestation roles (RATS) and TPM evidence, which SPIRE node attestors can use.

### 32.2.3 Key terms

| Term | Meaning |
|---|---|
| Trust domain | The identity namespace of one issuing authority, named like `prod.enterprise-one.example`. |
| SPIFFE ID | `spiffe://<trust-domain>/<path>`; the path's meaning is the operator's choice. |
| SVID | SPIFFE Verifiable Identity Document: an X.509-SVID (certificate with the SPIFFE ID as its only URI SAN) or a JWT-SVID (JWT with the SPIFFE ID as `sub`). |
| Trust bundle | The public keys of a trust domain's authorities: X.509 CA certificates and JWT signing keys, in a JWK Set. |
| Workload API | The node-local gRPC API from which workloads fetch SVIDs and bundles. |
| Workload Endpoint | Where the Workload API is served (a Unix domain socket or named pipe) and its security requirements. |
| Node attestation | Proving an agent's node identity to the SPIRE server (join token, cloud instance documents, Kubernetes PSAT, TPM DevID, x509pop, …). |
| Workload attestation | The agent determining a caller's properties (selectors) from the kernel and orchestrator. |
| Registration entry | A server record mapping selectors under a parent (an agent or node set) to a SPIFFE ID, with TTLs and federation. |
| Selector | A property of a node or workload, such as `unix:uid:1001` or `k8s:sa:ledger`. |

*Table 32.1 — SPIFFE and SPIRE terms.*

## 32.3 Mental models

### 32.3.1 Identity is issued for what the platform can verify

A SPIRE identity is the conclusion of two attestations: the server verifies the node (from platform evidence) and the agent verifies the workload (from kernel and orchestrator facts). A registration entry is a policy statement: "a process with these verified properties, on a node with these verified properties, is `spiffe://.../sa/ledger`." The strength of the identity is the strength of the weakest selector.

**Rule:** register entries with selectors that only the intended workload can satisfy — namespace and service account, image digest or binary path — never with a selector shared by many workloads.

### 32.3.2 The Workload API trusts the kernel, not the caller

The Workload API deliberately has no authentication: a workload with no secrets cannot authenticate. Instead the agent asks the kernel who is calling (process ID, user, executable) and the orchestrator what that process is (pod, namespace, service account). The security of the scheme therefore depends on the node: a root-level compromise of a node can obtain every identity that node is authorized for — and no others.

**Rule:** treat each node's set of authorized entries as its blast radius; keep it minimal and harden nodes accordingly.

### 32.3.3 Bundles are the trust; SVIDs are the claims

An SVID is useless without the bundle that verifies it. Rotating a CA, federating with a partner or revoking trust are all bundle operations, distributed to every workload over the same Workload API that delivers SVIDs. Mis-managing the bundle is how an outage or an over-broad trust happens.

**Rule:** distribute new bundle keys before they sign anything, keep each foreign bundle tied to its trust domain, and never merge bundles.

### 32.3.4 Short lifetimes replace revocation

X.509-SVIDs default to a one-hour TTL in SPIRE and rotate automatically; there is no CRL to check. A stolen SVID expires within the hour; a compromised workload loses its identity when its registration entry is deleted and its current SVID expires.

**Rule:** keep SVID lifetimes short enough that expiry is the revocation mechanism, and design availability (agent caching, server HA) around that lifetime.

## 32.4 Mechanics

### 32.4.1 The SPIFFE ID

A SPIFFE ID is `spiffe://` plus a trust domain name (lowercase letters, digits, dots, hyphens and underscores; no port, user information or percent-encoding; at most 255 bytes) plus a path of segments using letters, digits, dots, hyphens and underscores, with no empty, `.` or `..` segments, no trailing slash, and no query or fragment. Implementations must support IDs up to 2,048 bytes. The trust domain is case-insensitive (and should be created lowercase); the path is case-sensitive. Trust domain names are not globally unique, so operators should use a registered domain as a suffix. Enterprise One's convention follows the Kubernetes layout Istio also uses: `spiffe://prod.enterprise-one.example/ns/<namespace>/sa/<service-account>`; agents and non-Kubernetes workloads use `/spire/agent/...` and `/host/<name>/<service>` paths.

### 32.4.2 SVIDs

An **X.509-SVID** carries exactly one URI SAN with the SPIFFE ID (validators reject more than one); a leaf has `cA` false, key usage `digitalSignature` and not `keyCertSign` or `cRLSign`, and, if extended key usage is present, both `serverAuth` and `clientAuth`. Signing certificates have `cA` true and `keyCertSign`, and if they carry a SPIFFE ID it has no path. Path validation follows RFC 5280. A **JWT-SVID** is a JWS-compact JWT whose `sub` is the SPIFFE ID, with a required `aud` (one value strongly recommended; trust-domain-wide audiences discouraged) and a required `exp`; `alg` must be one of RS/ES/PS 256/384/512 and `typ`, if present, `JWT` or `JOSE`. JWT-SVIDs are bearer tokens: they are for hops where mTLS identity is lost (Chapter 30), with short lifetimes and narrow audiences.

### 32.4.3 Trust bundles

A SPIFFE bundle is a JWK Set: each X.509 authority as a JWK with `use` `x509-svid` and exactly one certificate in `x5c` (no `kid`), each JWT signing key with `use` `jwt-svid` and a `kid`; consumers use only entries with those `use` values. Lab 21's server emits this format and a test checks it. The bundle also carries a sequence number and a refresh hint used in federation (Section 32.4.7).

### 32.4.4 SPIRE architecture

Figure 32.1 shows SPIRE at Enterprise One.

```mermaid
flowchart TB
    subgraph TB9["TB-9 key custody"]
        UP["Upstream authority<br/>services issuing CA C-25, key in HSM or KMS C-26"]
    end
    subgraph TD["TB-4 trust domain prod.enterprise-one.example"]
        ROOT["Root SPIRE server pair<br/>platform cluster, datastore, registration API"]
        S1["Nested SPIRE server<br/>prod-a"]
        S2["Nested SPIRE server<br/>prod-b"]
        A1["SPIRE agents on prod-a nodes<br/>k8s_psat node attestation"]
        A2["SPIRE agents on prod-b nodes"]
        A3["SPIRE agents on on-prem hosts<br/>tpm_devid or x509pop"]
        W1["Workloads<br/>Workload API on a Unix socket, k8s and unix attestors"]
    end
    UP --> ROOT
    ROOT --> S1
    ROOT --> S2
    ROOT --> A3
    S1 --> A1
    S2 --> A2
    A1 --> W1
    CAT["Service catalogue pipeline LF-06"] -- "registration entries" --> ROOT
    ROOT -. "bundle endpoint https_spiffe" .-> PARTNER["Partner trust domain"]
    NP["nonprod.enterprise-one.example<br/>separate servers, never federated into prod"]
```
<!-- html-figure: ch32-mmd-1 -->

*Figure 32.1 — Enterprise One's SPIRE deployment: one production trust domain with a root server pair and nested servers per cluster, an upstream authority in key custody, agents per node, registration entries from the service catalogue, and a separate non-production trust domain (ADR-003).*

The **server** holds the trust domain's signing keys (managed by a key manager plugin — `disk`, `memory`, `aws_kms`, `hashicorp_vault`, `kmip`), optionally chained to an **upstream authority** (`disk`, `aws_pca`, `awssecret`, `gcp_cas`, `vault`, `spire`, `cert-manager`), stores registration entries and attested nodes in a datastore, and signs SVIDs. Its defaults are a one-hour X.509-SVID TTL (`default_x509_svid_ttl`) and a 24-hour CA TTL (`ca_ttl`). **Agents** run on every node, attest to the server, receive the entries they are authorized for, attest workloads, generate keys, obtain SVIDs and serve the Workload API — and, on the same socket, Envoy's Secret Discovery Service (SDS) for meshes (Chapter 36). **Nested** SPIRE servers attest to a parent server as if they were agents and act as servers for their own agents, so that one trust domain can span clusters and regions without every agent talking to one server.

### 32.4.5 Node attestation

| Attestor | Evidence | Use at Enterprise One |
|---|---|---|
| `join_token` | A server-generated, single-use token (default TTL 600 s) | Labs; break-glass bootstrap only |
| `k8s_psat` | A projected service account token of the agent's pod, validated against the cluster's API | EKS nodes (agent DaemonSet) |
| `aws_iid` | AWS instance identity document | Non-Kubernetes EC2 hosts |
| `azure_imds`, `azure_msi`, `gcp_iit` | Cloud instance identity documents | Not used |
| `tpm_devid` | TPM-resident DevID certificate and credential activation (Chapter 31A) | On-premises servers |
| `x509pop` | Proof of possession of a key for a certificate from a configured CA | On-premises fallback |
| `sshpop` | Proof of possession of an SSH host key certified by a CA | Not used |

*Table 32.2 — SPIRE server node attestors.*

A node attestor produces an agent SPIFFE ID — for join tokens `spiffe://<td>/spire/agent/join_token/<token>`, which Lab 21 reproduces — and node selectors that registration entries can target (for example, all agents in cluster `prod-a`).

### 32.4.6 Workload attestation and registration

The agent's built-in workload attestors are `unix`, `k8s`, `docker`, `systemd` and `slurm`. When a process connects to the Workload API socket, the agent reads its credentials from the kernel and, for Kubernetes, asks the kubelet about the pod; the selectors (`k8s:ns:payments`, `k8s:sa:ledger`, `unix:uid:1001`, image identifiers) are matched against the registration entries the agent holds. Listing 32.1 is Lab 21's attestor, which uses the kernel's `SO_PEERCRED` and `/proc` exactly as the `unix` attestor's principle requires.

*Listing 32.1 — Workload attestation from kernel credentials (excerpt of `labs/lab-21-spire/src/spire_model.py`; Python 3.13; teaching model)*

```python
def attest(conn: socket.socket) -> set[str]:
    pid, uid, gid = struct.unpack("3i", conn.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, struct.calcsize("3i")))
    selectors = {f"unix:uid:{uid}", f"unix:gid:{gid}"}
    try:
        selectors.add(f"unix:path:{os.readlink(f'/proc/{pid}/exe')}")
    except OSError:
        pass
    return selectors
```

The Workload Endpoint specification requires a Unix domain socket (TCP only where the server can strongly authenticate the caller by network-level assertion), forbids requiring TLS, forbids direct client authentication, and requires the gRPC metadata header `workload.spiffe.io: true`, rejecting requests without it with `InvalidArgument`; the socket address is passed in `SPIFFE_ENDPOINT_SOCKET` as `unix:///path` or `tcp://IP:port`. The header exists so that requests that did not come from a SPIFFE client — a browser or a server-side request forgery — are refused. The Workload API's RPCs are `FetchX509SVID`, `FetchX509Bundles` and `FetchJWTBundles` (server streams that resend the full set on every change) and `FetchJWTSVID` and `ValidateJWTSVID` (request/response).

Registration entries are created through the server API by automation — at Enterprise One from the service catalogue (LF-06) — with SPIFFE ID, parent ID, selectors, X.509 and JWT TTLs, optional DNS names and `federates_with`. Because an entry says which agent (parent) may obtain an identity, the server must check, at signing time, that the requesting agent is entitled to the entry; Section 32.10.3 analyses a SPIRE vulnerability where that check could be bypassed.

### 32.4.7 Rotation

SPIRE's default is to rotate X.509-SVIDs at half of their lifetime; an optional `availability_target` rotates when the remaining lifetime reaches a target of at least 24 hours (useful for long SVID lifetimes) and applies only if the grace period is at least 12 hours. Each rotation generates a new key. Lab 21 implements the half-lifetime policy and a test checks that the second SVID has a new key. CA rotation is a bundle operation: the server prepares the next CA key, publishes it in the bundle before using it, then switches — the same overlap discipline Chapter 35 applies to every credential. With an upstream authority, as at Enterprise One, the bundle's X.509 anchor is the upstream root, so routine rotation of the SPIRE servers' intermediate CAs does not change what relying parties trust (Section 31.5.3); JWT signing keys still roll through the bundle.

### 32.4.8 Federation

Federation lets workloads in one trust domain authenticate SVIDs from another. Each side configures, out of band, the foreign trust domain name, its **bundle endpoint** URL and the endpoint **profile** — these "cannot be securely inferred from each other" — and then polls the endpoint at the bundle's `spiffe_refresh_hint` (five minutes recommended if unset). The `https_web` profile authenticates the endpoint with a Web PKI certificate; `https_spiffe` requires the endpoint to present an X.509-SVID with a configured SPIFFE ID, bootstrapped with an operator-supplied bundle. Relationships are one-way (mutual authentication needs one in each direction), bundles from different trust domains must never be merged, the trust domain name must never be derived from the URL, and new keys should be published three to five refresh intervals before use. In SPIRE, registration entries list the trust domains whose bundles their workloads receive (`federates_with`); Lab 21 shows a partner bundle delivered only to entries that federate with the partner, and a partner SVID that verifies with that bundle but not with the local CA.

## 32.5 End-to-end flows

### 32.5.1 From node boot to a rotated SVID (AF-09)

Figure 32.2 is interactive in the HTML edition and follows Lab 21 from node attestation to federation, with an attack mode.

<!-- html-figure: ch32-spire-flow -->
<!-- static-only -->
*Figure 32.2 — Node attestation, registration, workload attestation, SVID issuance, rotation and federation in Lab 21, and four attacks. Interactive in the HTML edition.*

| Step | Normal flow | Attack and outcome |
|---|---|---|
| 1 | Agent presents a single-use join token; server issues the agent SVID `.../spire/agent/join_token/<token>` | Token reused or older than 600 s → refused |
| 2 | Catalogue pipeline creates the ledger entry: parent = this agent, selector `unix:uid:<uid>` | Entry for another trust domain → refused |
| 3 | Ledger process connects to the socket; agent reads SO_PEERCRED: uid, gid, executable | Process running as another uid → no identity |
| 4 | Request carries `workload.spiffe.io: true` | Missing header → InvalidArgument |
| 5 | Agent generates a key, server signs the SVID with the entry's SPIFFE ID; py-spiffe validates it | Another agent asks for this entry → not authorized (CVE-2021-27098 class) |
| 6 | After half the TTL the agent rotates with a new key | — |
| 7 | Federating entries receive the partner bundle | Non-federating entries receive none |
<!-- /static-only -->

### 32.5.2 A pod on EKS

On `prod-a`, the SPIRE agent DaemonSet attests with `k8s_psat` to the nested server. The ledger pod's container connects to the agent socket mounted into the pod (Enterprise One uses the SPIFFE CSI driver, `spiffe/spiffe-csi`, so that pods never mount host paths directly); the agent asks the kubelet about the calling process's pod and obtains `k8s:ns:payments`, `k8s:sa:ledger` and the image digest; the entry `spiffe://prod.enterprise-one.example/ns/payments/sa/ledger` matches; the SVID is delivered to the Envoy sidecar over SDS and to the application through go-spiffe. Chapter 33 uses a JWT-SVID or the pod's projected token for AWS; Chapter 36 uses the X.509-SVID in the mesh.

### 32.5.3 FS-05 extended — issuing `ledger`'s identity: a complete walkthrough

Section 30.5.3 (FS-05) starts once workloads hold SVIDs. This walkthrough is the issuance side for `ledger` in cluster `prod-a`, from the catalogue record to a rotated SVID in Envoy.

1. **Registration (catalogue pipeline → root SPIRE server, LF-06).** When the `ledger` catalogue record is approved, the pipeline — the only identity allowed to call the server's registration API — creates an entry: SPIFFE ID `spiffe://prod.enterprise-one.example/ns/payments/sa/ledger`, parent = the node set of `prod-a` agents, selectors `k8s:ns:payments`, `k8s:sa:ledger` and the image digest, X.509 TTL one hour. The entry linter in CI has rejected namespace-only selectors. The server's audit log records who created the entry and from which catalogue revision.
2. **Server chain (C-25 → C-22).** The root SPIRE server pair holds an intermediate certified by the services issuing CA, with its key in AWS KMS; the nested server for `prod-a` holds an intermediate certified by the root servers (Section 31.5.3). The bundle's X.509 anchor is the Enterprise One root.
3. **Node attestation.** The agent DaemonSet pod on a new `prod-a` node presents its projected service account token to the nested server (`k8s_psat`); the server validates it against the cluster and issues an agent SVID. The agent receives only the entries whose parent includes it.
4. **Socket delivery.** The `ledger` pod is scheduled; the SPIFFE CSI driver mounts the agent's Workload API socket into the pod, so that no container mounts a host path.
5. **Workload attestation.** Envoy in the pod opens the socket with the `workload.spiffe.io: true` header; the agent reads the caller's process from the kernel and asks the kubelet for the pod, obtaining the namespace, service account and image digest selectors. All selectors of the `ledger` entry match; a process in another pod on the same node would match a different entry or none.
6. **Issuance.** The agent generates a key, sends a CSR to the nested server, which checks that this agent is entitled to the entry (the check behind Section 32.10.3) and signs a one-hour X.509-SVID. The agent delivers the SVID, its chain and the bundle to Envoy over SDS; the application process can fetch a JWT-SVID for a named audience when it must cross an L7 proxy.
7. **Use.** Envoy presents the SVID in mutual TLS to `payments-api` and validates peers against the bundle; the call continues as steps 5–8 of Section 30.5.3.
8. **Rotation and records.** At half the lifetime the agent rotates with a new key and pushes it over SDS without restarting Envoy. Issuance metrics per SPIFFE ID and per agent go to C-38; C-29 alerts on SVIDs issued for an ID whose entry names a different parent, on rotation failures and on registration changes not made by the pipeline.

**Failure branch — root on one node.** An attacker escapes a container and gains root on a `prod-a` node. Because the Workload API trusts the kernel, the attacker can impersonate any process on that node and obtain *every* identity the node's agent is authorized for — `ledger` included, if a `ledger` replica can run there — but nothing else: entries parented to other nodes, other clusters or the non-production domain are out of reach (Section 32.3.2). Detection: SVIDs for an ID fetched by an unexpected process, or used from a pod that the catalogue does not list. Recovery: cordon the node, evict its agent so that it cannot renew, and remember that the SVIDs already issued remain valid until they expire — one hour by default — while mesh deny policies close the gap. Prevention narrows the blast radius ahead of time: high-value workloads run on dedicated node pools, so few entries are parented to any one node.

## 32.6 Failure modes

### 32.6.1 Operational failure modes

| Failure | Cause | Effect | Mitigation |
|---|---|---|---|
| Server unavailable | Outage, datastore failure | No new SVIDs; workloads fail when current SVIDs expire | HA servers; agents cache SVIDs; TTL longer than recovery objective |
| Agent unavailable | Crash, node pressure | Workloads on the node cannot rotate | DaemonSet restart; alerts on rotation failures |
| Bundle propagation lag | CA rotation or federation update | Peers reject new SVIDs | Publish keys several refresh intervals before use |
| Upstream CA expiry | Intermediate not renewed | Server cannot mint new CA | Monitor upstream chain; automate renewal |
| Over-broad entries | Selectors shared by many workloads | Identities issued to the wrong workload | Entry linting in the pipeline; required selector sets |
| Datastore growth | Stale attested nodes and entries | Slow server, wrong entitlements | Pruning; entry lifecycle tied to the catalogue |

*Table 32.3 — Operational failure modes of SPIRE.*

### 32.6.2 Common mistakes

- Registering entries with only a namespace selector, so every pod in it obtains the identity.
- Exposing the Workload API socket to all containers by mounting host paths.
- Using join tokens in production pipelines and storing them like passwords.
- Merging bundles of different trust domains into one trust store.
- Making non-production and production one trust domain "to keep it simple".
- Using JWT-SVIDs with trust-domain-wide audiences.

## 32.7 Trade-offs

### 32.7.1 Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| Trust domains (ADR-003) | One per environment with nested servers · one per cluster with federation | One production domain with nested servers (Enterprise One) for uniform policy; per-cluster domains where clusters belong to different organisations | Nesting operations vs federation operations and per-domain policy |
| Upstream authority | Self-signed SPIRE CA · enterprise issuing CA (aws_pca, vault, disk) | Enterprise issuing CA with key in KMS/HSM (AP-09) | CA availability dependency |
| Node attestation on EKS | k8s_psat · aws_iid | k8s_psat (binds to cluster identity) | Requires API server reachability |
| Workload API delivery | Host path mount · SPIFFE CSI driver | CSI driver | Additional component |
| SVID lifetime | Minutes · 1 hour (default) · longer with availability target | One hour; longer only for workloads that cannot rotate often | Renewal load vs exposure |
| Identity source for the mesh | SPIRE · Istio CA | SPIRE (one namespace with non-mesh workloads) | Integration effort (Chapter 36) |

*Table 32.4 — SPIFFE/SPIRE design decisions.*

**Decision recorded (ADR-003, accepted in this chapter):** one production trust domain, `prod.enterprise-one.example`, with a root SPIRE server pair in the platform cluster chained to the services issuing CA, nested servers in `prod-a` and `prod-b`, `k8s_psat` for EKS nodes and `tpm_devid` for on-premises hosts; `nonprod.enterprise-one.example` separate and never federated into production; partner trust domains federated one-way with `https_spiffe` and explicit authorization (Chapter 30).

### 32.7.2 Comparison with alternatives

Kubernetes service account tokens are a workload identity but scoped to one cluster's issuer and not usable as TLS certificates. Mesh CAs (Istio's built-in CA) issue SPIFFE-format identities but only to meshed workloads. Cloud-provider identities (Chapter 33) authenticate to that provider's APIs, not to each other. SPIRE spans them at the cost of running a critical identity service; for a single-cluster, mesh-only estate, the mesh CA can be sufficient.

### 32.7.3 When not to use it

- **A single cluster with a service mesh and nothing outside it.** Istio's built-in CA already issues SPIFFE-format identities to meshed workloads; running SPIRE adds a critical service with no new capability. Adopt SPIRE when non-mesh workloads, several clusters, on-premises hosts or federation need one identity namespace (Section 32.7.2).
- **Only to call a cloud provider's APIs.** If a workload's only need is AWS, Azure or Google Cloud access, the platform's own workload identity (Chapter 33) is simpler and is what the provider's policies evaluate; JWT-SVID federation into a cloud is worth it when the same workloads also need cross-platform identity.
- **Nodes you do not control.** Workload attestation trusts the kernel and the orchestrator of the node. On shared nodes administered by another party, or serverless platforms where you cannot run an agent, SPIRE's attestation proves little; use the platform's identity or a per-tenant node pool.
- **JWT-SVIDs as general-purpose API tokens.** A JWT-SVID names a workload and nothing else — no user, scope or transaction — and is a bearer token. For calls that need delegated user context or cross into another organisation, use transaction tokens inside the domain or OAuth token exchange at the boundary (Chapters 30 and 15).
- **One trust domain across organisations or across production and non-production.** A trust domain's issuer can mint any identity in it; spanning organisations or environments puts all of them in one blast radius. Use separate domains and one-way federation with explicit authorization of foreign IDs.
- **Join tokens as a production bootstrap.** A join token is a bearer secret, which is exactly what SPIRE exists to avoid; use platform node attestors (`k8s_psat`, `aws_iid`, `tpm_devid`) and keep join tokens for labs and break-glass.

## 32.8 Production reality

### 32.8.1 Architecture at Enterprise One

- **Servers:** root pair in the platform cluster with a PostgreSQL datastore and `aws_kms` key manager; upstream authority = services issuing CA; nested servers per production cluster; registration API restricted to the catalogue pipeline's identity.
- **Agents:** DaemonSets with `k8s_psat`; on-premises agents with `tpm_devid`; SPIFFE CSI driver for pods.
- **Entries:** generated from the service catalogue with namespace, service account and image digest selectors; linted in CI; deleted with the catalogue entry (LF-06).
- **Consumers:** Istio via SDS (Chapter 36), go-spiffe and java-spiffe for non-mesh services, AWS via EKS Pod Identity (Chapter 33).

### 32.8.2 Operations, monitoring and performance

Monitor SVID issuance rate and latency, rotation failures per agent, attested agents versus nodes, entries per agent (blast radius), bundle sequence numbers across clusters, upstream chain expiry, and datastore health. Agents cache SVIDs and bundles, so a short server outage is invisible to workloads; an outage longer than half the SVID TTL starts to fail rotations. SVID signing is cheap (one ECDSA signature); the scaling limits are datastore queries and agent synchronisation, which nesting distributes.

## 32.9 Security

| Category | Content |
|---|---|
| Assets | Server signing keys and upstream CA; registration entries; agent SVIDs; Workload API sockets; bundles |
| Threat actors | Attacker with code execution in a pod; attacker with root on a node; insider with registration API access; compromised partner trust domain |
| Entry points | Workload API socket; server API; node attestation; bundle endpoints |
| Trust boundaries | TB-4 (trust domain), TB-9 (key custody), node ↔ server, workload ↔ agent |
| Attack scenarios | Rogue registration entry grants an identity (Elevation of privilege); node compromise obtains the node's identities (Spoofing); agent requests SVIDs for entries it does not parent (Elevation — Section 32.10.3); SSRF to the Workload API (Spoofing — blocked by the header); federation bundle substitution (Spoofing) |
| Preventive controls | Restricted registration API; selector linting; minimal entries per node; mandatory header; `https_spiffe` federation; key manager in KMS/HSM; patching |
| Detective controls | Registration change audit; issuance anomalies per SPIFFE ID; SVIDs used from unexpected nodes (Chapter 53) |
| Recovery | Delete entries; evict agents; rotate the CA and push bundles; terminate federation (Chapter 56) |

*Table 32.5 — SPIFFE/SPIRE threat model.*

## 32.10 Practice

### 32.10.1 Practical implementation: Lab 21

Lab 21 (`labs/lab-21-spire/`) is a labelled teaching model of SPIRE: a server with join-token node attestation, registration entries, X.509-SVID and JWT-SVID signing and SPIFFE bundles; an agent serving the Workload API on a Unix domain socket and attesting callers with `SO_PEERCRED` and `/proc`. 11 tests cover single-use and expiring join tokens, SVIDs validated with py-spiffe 0.4.0, denial for another uid (a real second process), the mandatory header, JWT-SVID audiences, the parent check behind CVE-2021-27098, trust-domain-scoped entries, rotation with new keys, rejection of an SVID with two URI SANs by py-spiffe, bundle format and federation. The lab is a teaching model of SPIRE: JSON lines instead of gRPC, one process, and join-token attestation only. Run `make tools` and `make test`.

### 32.10.2 Exercises

1. Add a `k8s`-style attestor to Lab 21 that reads selectors from a file standing in for the kubelet, and show why namespace-only entries are over-broad.
2. Implement a bundle endpoint over HTTPS for Lab 21's server and make the partner server poll it, honouring `spiffe_refresh_hint` and the sequence number.
3. Implement CA rotation in Lab 21: publish the next CA in the bundle, wait one refresh interval, switch issuance, and test that peers accept SVIDs throughout.
4. Write an entry linter: reject entries without a service-account selector, entries whose parent is a whole cluster for privileged IDs, and entries naming another trust domain.
5. Run the same scenarios against real SPIRE 1.15 or 1.16 with the `join_token` node attestor and `unix` workload attestor, and compare behaviours.

### 32.10.3 Investigation

SPIRE security advisory GHSA-h746-rm5q-8mgq (CVE-2021-27098, published 21 May 2021, CVSS 8.1) reported that specially crafted requests to the `FetchX509SVID` RPC of the SPIRE server's legacy Node API could result in the issuance of an X.509 certificate with a URI SAN for a SPIFFE ID the agent was not authorized to distribute. Exploitation required a valid agent certificate authorized for at least one SPIFFE ID, and the requested ID had to be in the same trust domain; no workaround existed, and fixes shipped in 0.8.5, 0.9.4, 0.10.2, 0.11.3 and 0.12.1. Analyse: which authorization check failed (compare Lab 21's `sign_x509_svid`); why a compromised node with a legitimate agent was the necessary starting point; what the blast radius was relative to Section 32.3.2's model; why the identity namespace check ("same trust domain") was still enforced; and which monitoring (SVIDs issued for IDs whose entries name a different parent) would have detected exploitation.

### 32.10.4 Architecture challenge

Enterprise One's acquired bank (Chapter 30's challenge) runs its own SPIRE deployment. Decide between federating `acquired-bank.example` with Enterprise One's production domain and migrating its workloads into `prod.enterprise-one.example`. Cover: naming collisions, registration-entry migration, a period in which workloads hold SVIDs in both domains, mesh trust-domain aliases (Chapter 36), AWS role mappings (Chapter 33), and how to terminate the old domain safely.

### 32.10.5 Review questions

1. What are the syntax rules for a SPIFFE ID's trust domain and path?
2. Why must an X.509-SVID carry exactly one URI SAN?
3. Why does the Workload API not authenticate its callers, and what replaces authentication?
4. What is the purpose of the `workload.spiffe.io` header?
5. What do node attestation and workload attestation each establish?
6. Why must federation configuration name the trust domain, endpoint URL and profile explicitly?

## Key takeaways

- SPIFFE defines a portable workload identity; SPIRE issues it by node and workload attestation, without bootstrap secrets.
- A registration entry is an authorization policy; selectors must be specific to the workload.
- The Workload API trusts the kernel and orchestrator, so each node's entries are its blast radius.
- Bundles carry the trust; distribute new keys before use and never merge domains.
- Short SVID lifetimes replace revocation; design availability around them.

## Further reading

- SPIFFE community, *Solving the Bottom Turtle* — the design rationale for SPIFFE and SPIRE.
- SPIFFE standards repository — SPIFFE ID, X509-SVID, JWT-SVID, Workload API, Workload Endpoint, Trust Domain and Bundle, Federation.
- SPIRE documentation — server and agent configuration references and plugin lists.

## Official references

- SPIFFE, *SPIFFE ID*, *X509-SVID*, *JWT-SVID*, *SPIFFE Workload API*, *SPIFFE Workload Endpoint*, *SPIFFE Federation* specifications, accessed 2026-11-23 [SPIFFE-STD], [SPIFFE-ID].
- SPIRE, *Configuring SPIRE Server* and *Configuring SPIRE Agent*, documentation accessed 2026-11-23 [SPIRE-DOCS].
- SPIRE security advisory GHSA-h746-rm5q-8mgq (CVE-2021-27098), 21 May 2021 [SPIRE-GHSA-2021-27098].
- CNCF, *SPIFFE and SPIRE Projects Graduate*, 20 September 2022 [CNCF-SPIFFE-GRAD].
- IETF, *Workload Identifier*, draft-ietf-wimse-identifier-04, Internet-Draft (WG), 23 October 2026, work in progress [I-D.wimse-identifier].
