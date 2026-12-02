---
chapter: "31"
title: "PKI, X.509 and Mutual TLS"
part: "V"
status: COMPLETE
version: 0.2.2
standards_checked: 2026-11-23
depth: Focused
omitted_template_sections:
  - "Cryptographic primitives and post-quantum certificates: Chapters 4A and 60A"
  - "Certificate-bound OAuth tokens in depth: Chapters 14 and 34"
  - "Rotation automation (cert-manager, renewal pipelines): Chapter 35"
enterprise_one_elements: [C-18, C-21, C-22, C-24, C-25, C-26, C-28, C-29, C-31, C-32, C-38, AP-09, AP-10, TB-0, TB-4, TB-6, TB-9, AF-08, AF-09, AF-11, AF-12, AF-13, AZ-06, R-12]
labs: ["19", "20"]
code: [labs/lab-20-ca-pki/src/ca.py, labs/lab-19-mtls-services/src/mtls.py]
independent_review: "passed 2026-11-23"
structure: ten-part
editorial_rules: 2026-11-23
revision_note: "0.2.0 applies the independent review of 2026-11-23 (ch31-independent-review.md: Figure 31.1 path-length correction for SPIRE below the services CA; shared-root trust clarified; EKU-in-CA caveat; revocation-set facts) and retrofits the editorial rules of 2026-11-23: Section 31.2.1 Where this sits with Figure 31.0 (CD-6); Section 31.5.3, a complete walkthrough of the chain beneath a workload handshake with a wrong-population failure branch; Section 31.7.3 When not to use it, including the mTLS-does-not-solve-authorization correction; Foundations subsections renumbered; 0.1.0 archived in archive/ch31-v0.1.0-prereview/"
---

# Chapter 31 — PKI, X.509 and Mutual TLS

## Chapter overview

Public key infrastructure binds names to keys so that a party who has never met another can verify it. Every TLS connection, every mutual-TLS service call, every device on the corporate Wi-Fi and every SPIFFE SVID depends on it. This chapter explains the parts: certificate authorities and their hierarchy, the X.509 certificate and its extensions, certificate signing requests, path validation, revocation with CRLs and OCSP and the industry's turn away from OCSP towards short-lived certificates, the TLS 1.3 handshake with client authentication, and the lifecycle that keeps it all from expiring at 3 a.m.

Lab 20 builds a private CA with root, issuing CA, issuance profiles, CRLs and an OCSP responder, and cross-checks validation failures with `openssl verify`; Lab 19 runs mutual TLS 1.3 between two services on real sockets and separates authentication from authorization.

## Learning objectives

After studying this chapter you will be able to:

1. Describe the trust model of a CA hierarchy and the role of root, intermediate and issuing CAs.
2. Read an X.509 certificate's fields and extensions and explain how each affects validation.
3. Explain RFC 5280 path validation and the separate step of revocation checking.
4. Compare CRLs, OCSP, OCSP stapling and short-lived certificates, and explain the 2023–2026 changes in the public Web PKI.
5. Walk through a TLS 1.3 handshake with client certificate authentication.
6. Design a private PKI with issuance profiles and automated renewal.

## 31.1 Why

### 31.1.1 Historical background

The X.509 standard (ITU-T Recommendation X.509, first edition November 1988) defined certificates for the X.500 directory; the IETF profiled version 3 certificates for the Internet, most recently in RFC 5280 (May 2008, Proposed Standard). The Web PKI grew around TLS: browser and operating-system vendors maintain root programmes, and the CA/Browser Forum's Baseline Requirements govern publicly trusted TLS certificates. Its history is a sequence of failures and tightening. In 2011 the Dutch CA DigiNotar was breached and issued more than 500 fraudulent certificates, including one for `*.google.com` used against users in Iran; browsers removed its roots and the company went bankrupt (Section 31.10.3). Certificate Transparency followed, making issuance publicly auditable.

Revocation never worked well. CRLs grew large; OCSP added latency and leaked browsing to the CA; browsers soft-failed when responders were unreachable. The industry has since moved to shorter lifetimes. CA/Browser Forum ballot SC-063 (2023) made OCSP optional for CAs, required CRLs, and introduced short-lived certificates (initially at most 10 days, at most 7 days for certificates issued from 15 March 2026) that need not be revoked. Let's Encrypt removed OCSP URLs from its certificates on 7 May 2025 and turned off its responders on 6 August 2025, citing privacy and simplicity. Ballot SC-081v3 (April 2025) reduces the maximum validity of public TLS certificates to 200 days from 15 March 2026, 100 days from 15 March 2027 and 47 days from 15 March 2029. Let's Encrypt made 160-hour certificates generally available in January 2026 through an ACME profile named `shortlived`, and plans to shorten its default from 90 to 45 days over the next few years. TLS 1.3 itself was revised: RFC 9846 (July 2026) obsoletes RFC 8446.

### 31.1.2 Problems being solved

- **Binding names to keys** for parties with no prior relationship.
- **Scalable trust:** relying parties trust a handful of roots instead of every key.
- **Delegated issuance with limits:** issuing CAs constrained by path length, name constraints and policy.
- **Withdrawing trust** when keys are compromised or names change hands.
- **Mutual authentication** for services and devices without shared secrets.
- **Operating it** without outages as lifetimes shrink (R-12).

## 31.2 Foundations

### 31.2.1 Where this sits

<!-- html-figure: ch31-where -->
<!-- static-only -->
![Figure 31.0 — Where PKI, X.509 and mutual TLS sit in the machine identity architecture (CD-6)](../../diagrams/canonical/CD-6.svg)

Highlighted in the interactive edition: HSM / KMS (C-26); Private PKI (C-25); SPIRE server (C-22); cert-manager (C-28); Device management (C-31); IAM Roles Anywhere (C-24); On-prem workload; payments-api; ledger.
<!-- /static-only -->

*Figure 31.0 — Where PKI, X.509 and mutual TLS sit in the machine identity architecture (CD-6).*


Figure 31.0 highlights the parts of the machine identity architecture that rest on X.509. The private PKI C-25 — an offline root whose key is held in the HSM pair C-26 inside key custody TB-9 — certifies one issuing CA per purpose. The services CA is the upstream authority of the SPIRE server C-22, which signs the X.509-SVIDs that workloads such as `payments-api` and `ledger` present to each other in mutual TLS (AF-09, AF-12, TB-4; Chapters 30 and 32); it also issues, through cert-manager C-28, the certificates of ingress endpoints and other non-SPIFFE workloads (Chapter 35). The device CA issues TPM-backed certificates requested by device management C-31 for 802.1X (AF-08; Chapter 31A). A third CA is the trust anchor of IAM Roles Anywhere C-24, which exchanges an on-premises workload's certificate for AWS role credentials (AF-11, TB-6; Chapter 33). Outside this diagram, the public edge (TB-0) uses certificates from a public CA under the CA/Browser Forum's rules, and certificate-bound access tokens carry the thumbprint of a client certificate to resource servers (RFC 8705; Chapters 14 and 34). Mutual TLS gives every relying party an authenticated peer name; what that peer may do is decided afterwards by the mesh and the services (AZ-06; Chapters 30 and 36).

### 31.2.2 Before you read

- **Chapter 4A** — signatures, key types, hash functions, key management.
- **Chapter 14** — mTLS client authentication and certificate-bound tokens (RFC 8705).
- **Chapter 3** — what a workload, device and service identity are.

### 31.2.3 Key terms

| Term | Meaning |
|---|---|
| Certificate authority (CA) | An entity that signs certificates binding subject names to public keys. |
| Root CA / trust anchor | A self-signed CA certificate a relying party trusts directly. |
| Intermediate (issuing) CA | A CA certified by another CA; issuing CAs sign end-entity certificates. |
| End-entity (leaf) certificate | A certificate for a server, client, device or workload; not a CA. |
| Certificate signing request (CSR) | A PKCS #10 request: subject, public key, requested extensions, signed by the private key (proof of possession). |
| Path validation | The RFC 5280 §6 algorithm checking a chain from leaf to trust anchor. |
| CRL | A signed list of revoked serial numbers with `thisUpdate`/`nextUpdate`. |
| OCSP | Online Certificate Status Protocol (RFC 6960): a signed status for one certificate. |
| OCSP stapling | The server attaches a fresh OCSP response to its handshake. |
| Short-lived certificate | A certificate whose lifetime is short enough that it need not be revoked. |
| Mutual TLS (mTLS) | TLS in which the client also authenticates with a certificate. |

*Table 31.1 — PKI terms.*

## 31.3 Mental models

### 31.3.1 A certificate is a signed claim with conditions

A certificate says: "the issuer asserts that this public key belongs to this name, for these purposes, during this period, under these constraints." Every field is a condition the relying party must evaluate; a certificate that verifies cryptographically but fails one condition — wrong purpose, wrong name, expired — is not valid for this use.

**Rule:** validate every condition — chain, signature, validity, constraints, purpose (EKU), name and revocation — with a maintained library, never with hand-written checks.

### 31.3.2 Trust flows down; constraints flow down with it

A root trusts an intermediate only as far as the intermediate's certificate allows: `pathLenConstraint` limits further CAs, name constraints limit names, EKU limits purposes. The relying party enforces those limits; a CA operator's mistake in a constrained CA is caught at validation. Path length and name constraints are part of RFC 5280 path validation; an EKU in a CA certificate is not defined there as a constraint, but many validators (and the CA/Browser Forum's profile) treat it as one, so a private PKI that relies on it must test its own relying parties.

**Rule:** constrain every intermediate to the minimum (path length, names, purposes) and keep the root offline.

### 31.3.3 Revocation is a race you usually lose

A revoked certificate is still accepted by every relying party that has not yet fetched fresh status — up to a CRL's `nextUpdate`, an OCSP response's validity, or forever if checks soft-fail. Short lifetimes bound the exposure without the relying party doing anything.

**Rule:** prefer short-lived certificates with automated renewal; use revocation where lifetimes must be long, and fail closed where the risk warrants it.

### 31.3.4 Authentication is not authorization

A successful mTLS handshake proves the peer holds the key for a certificate issued by a trusted CA. It does not say what the peer may do. Lab 19's service accepts any valid client certificate from the Enterprise One CA and then refuses operations the caller is not listed for.

**Rule:** after the handshake, authorize on the certificate's identity (SAN, SPIFFE ID), and keep the set of trusted CAs for client authentication as small as possible.

## 31.4 Mechanics

### 31.4.1 CA hierarchy

Figure 31.1 shows Enterprise One's private PKI (C-25).

```mermaid
flowchart TB
    subgraph TB9["TB-9 key custody"]
        ROOT["Offline root CA<br/>key in HSM C-26, dual control<br/>15-20 years"]
    end
    ROOT --> ISS1["Issuing CA - services and mTLS<br/>pathLen 2 for SPIRE CAs, name constraints enterprise-one.example"]
    ROOT --> ISS2["Issuing CA - devices<br/>pathLen 0, EKU clientAuth"]
    ROOT --> ISS3["Issuing CA - IAM Roles Anywhere trust anchor<br/>pathLen 0"]
    ISS1 --> LEAF1["Server and client certificates<br/>30-90 days, ACME or cert-manager C-28"]
    ISS2 --> LEAF2["TPM-backed device certificates<br/>via EST from UEM C-31"]
    ISS3 --> LEAF3["On-prem workload certificates<br/>AF-11"]
    ISS1 -. "CRL every 24 h, OCSP optional" .-> RP["Relying parties"]
    SPIRE["SPIRE upstream authority C-22"] --> ISS1
```
<!-- html-figure: ch31-mmd-1 -->

*Figure 31.1 — Enterprise One's private PKI: an offline root in the HSM (TB-9), constrained issuing CAs per purpose, and short-lived leaves. SPIRE uses the services issuing CA as its upstream authority, so that CA allows two further CA levels — the root SPIRE server and the nested cluster servers (Chapter 32).*

The root signs only intermediates and CRLs for intermediates, in a ceremony with dual control (AP-09). Issuing CAs are separated by purpose so that a compromise or policy change in one does not affect the others. Path length is set per purpose: the device and Roles Anywhere CAs issue only leaves (`pathLenConstraint` 0), but the services CA carries `pathLenConstraint` 2, because SPIRE servers are themselves CAs below it — the root SPIRE server and, under it, the nested server in each production cluster (ADR-003). A `pathLenConstraint` of 0 there would make every SVID chain fail validation at basic constraints.

Separation by issuing CA does not by itself keep relying parties apart. A relying party whose trust store holds the root accepts a valid chain from *any* issuing CA under it, so each relying party enforces its population after path validation: the mesh accepts only X.509-SVIDs — exactly one SPIFFE URI SAN in its own trust domain (Chapter 32) — and network access control accepts only chains through the device CA (Chapter 31A). Name constraints on each issuing CA back this up, and relying parties that can anchor on an issuing CA instead of the root should do so.

### 31.4.2 The X.509 certificate

| Field or extension | Purpose | Validation consequence |
|---|---|---|
| `serialNumber` | Unique per issuer; revocation key | Looked up in CRL or OCSP |
| `issuer`, `subject` | Names of signer and subject | Chain building matches issuer to subject |
| `validity` (`notBefore`, `notAfter`) | Lifetime | Outside the window → invalid |
| `subjectPublicKeyInfo` | The key being certified | Verifies the peer's handshake signature |
| `basicConstraints` (critical) | `cA` flag and `pathLenConstraint` | Leaves must not be CAs; path length bounds depth |
| `keyUsage` (critical) | `digitalSignature`, `keyCertSign`, `cRLSign`, … | Key used only for listed operations |
| `extendedKeyUsage` | `serverAuth`, `clientAuth`, … | Purpose must match use (a client certificate cannot serve) |
| `subjectAltName` | DNS names, IP addresses, URIs (SPIFFE IDs), e-mail | Identity is taken from SANs, not from the CN (RFC 9525) |
| `nameConstraints` (CA only) | Permitted and excluded name subtrees | Leaves below must comply |
| `authorityKeyIdentifier` / `subjectKeyIdentifier` | Key identifiers | Chain building across rollover |
| `cRLDistributionPoints`, `authorityInfoAccess` | Where to fetch CRL, OCSP, issuer | Revocation and chain completion |

*Table 31.2 — X.509 fields that drive validation.*

### 31.4.3 Certificate signing requests and issuance profiles

A CSR (PKCS #10) carries a subject, a public key and requested extensions, signed with the private key — proof that the requester holds it. It does not authorize anything: the CA decides what to issue from a **profile** and the requester's registration, ignoring requested extensions it does not allow. Lab 20's profiles fix EKU and maximum lifetime per class (`server` 90 days, `client` 30 days, `workload` 1 day), copy only SANs from the CSR after checking them against the names the registration may request, and ignore a requested `cA` flag (a test proves the issued certificate has `cA` false). In ACME (RFC 8555), the CA checks control of each DNS name before issuing; private CAs need an equivalent registration check — for workloads, attestation (Chapter 32); for devices, enrollment with device evidence (Chapter 31A).

### 31.4.4 Path validation

RFC 5280 §6 path validation, as implemented in Lab 20 through the `cryptography` library's verifier, checks for each certificate from the trust anchor down: signature by the next certificate's key; validity at the validation time; issuer and subject name chaining; basic constraints and path length; key usage; name constraints; and policy. For the leaf, the application additionally checks extended key usage for the intended purpose and the peer's name (server name for TLS clients; SAN or SPIFFE ID for authorization). Listing 31.1 is Lab 20's validator; note that revocation is a separate loop after path validation.

*Listing 31.1 — Path validation followed by explicit revocation checking (excerpt of `labs/lab-20-ca-pki/src/ca.py`; Python 3.13; cryptography 50.0.1; teaching code)*

```python
def validate_chain(leaf: x509.Certificate, intermediates: list[x509.Certificate], roots: list[x509.Certificate],
                   now: dt.datetime, purpose: str, dns_name: str | None = None,
                   crls: list[x509.CertificateRevocationList] = (), require_crl: bool = False) -> list[x509.Certificate]:
    """RFC 5280 path validation (signature, validity, basic constraints, name constraints, EKU, name),
    then revocation against the supplied CRLs. Returns the validated chain or raises ValueError with the reason.
    require_crl=False soft-fails when no CRL is supplied for an issuer (short-lived certificates, Chapter 32);
    require_crl=True hard-fails instead (long-lived device certificates, Chapter 31A)."""
    policy = PolicyBuilder().store(Store(roots)).time(now)
    try:
        if purpose == "server":
            chain = policy.build_server_verifier(x509.DNSName(dns_name)).verify(leaf, intermediates)
        else:
            chain = policy.build_client_verifier().verify(leaf, intermediates).chain
    except VerificationError as exc:
        raise ValueError(f"path validation failed: {exc}") from exc
    for cert, issuer in zip(chain, chain[1:]):
        crl = next((c for c in crls if c.issuer == issuer.subject), None)
        if crl is None:
            if require_crl:
                raise ValueError("no CRL for the issuer: revocation status unknown")
            continue                                             # soft-fail: stated, never silent by accident
        if not crl.is_signature_valid(issuer.public_key()):
            raise ValueError("CRL signature invalid")
        if crl.next_update_utc and crl.next_update_utc < now:
            raise ValueError("CRL is past its nextUpdate: revocation status unknown")
        if crl.get_revoked_certificate_by_serial_number(cert.serial_number) is not None:
            raise ValueError(f"certificate {cert.serial_number:x} is revoked")
    return chain
```

Interactive Figure 31.2 lets the reader toggle common failures and see which step rejects each.

<!-- html-figure: ch31-chain-validation -->
<!-- static-only -->
*Figure 31.2 — Certificate validation steps against seven test certificates from Lab 20, showing where each failure is caught. Interactive in the HTML edition.*

| Certificate | Fails at | Lab 20 test (and `openssl verify` message) |
|---|---|---|
| Valid server certificate | — | `test_valid_chain_accepted_by_both_validators` |
| Expired | Validity | `test_expired_certificate_rejected` ("certificate has expired") |
| Client certificate used as server | Extended key usage | `test_client_certificate_cannot_act_as_server` ("unsuitable certificate purpose") |
| Wrong host name | Name match | `test_name_mismatch_rejected` ("hostname mismatch") |
| Intermediate not supplied | Chain building | `test_missing_intermediate_and_untrusted_root_rejected` |
| Sub-CA below a pathLen 0 CA | Basic constraints | `test_path_length_constraint_enforced` |
| Name outside a constrained CA | Name constraints | `test_name_constraints_enforced` |
| Revoked (CRL) | Revocation | `test_crl_revocation_and_staleness` ("certificate revoked") |
<!-- /static-only -->

### 31.4.5 Revocation: CRL and OCSP

A CRL is signed by the issuer (or a delegated CRL issuer), lists revoked serials with dates and reasons, and states `nextUpdate`; after `nextUpdate` the relying party does not know the status — Lab 20 rejects with "revocation status unknown" rather than silently accepting. When no CRL is supplied for an issuer at all, Listing 31.1 soft-fails by default (the right choice for short-lived certificates, Chapter 32) and hard-fails with `require_crl=True`, which a relying party should set for long-lived certificates such as device certificates (Chapter 31A). OCSP (RFC 6960) answers for one certificate with `good`, `revoked` or `unknown`, signed by the CA or a delegated responder, valid between `thisUpdate` and `nextUpdate`; a nonce prevents replay of old responses. Lab 20's responder and checker implement these checks, and `openssl ocsp` verifies the response independently.

| Mechanism | Freshness | Privacy | Availability coupling | Status in the public Web PKI (2026) |
|---|---|---|---|---|
| CRL | Up to `nextUpdate` (SC-063: new CRL within 24 h of a revocation) | Good | CRL distribution point | Required |
| OCSP | Up to response validity | Poor (CA sees each lookup) | Responder online | Optional; Let's Encrypt ended it in 2025 |
| OCSP stapling | As OCSP | Good | Server fetches | Declining with OCSP |
| Browser-pushed revocation sets (Chrome CRLSets, Firefox CRLite) | Vendor update cycle (CRLSets daily) | Good | Browser vendor | CRLSets: a curated subset of revocations; CRLite: comprehensive, on for all Firefox desktop users since Firefox 137 |
| Short-lived certificates | Lifetime (≤ 7 days from 15 Mar 2026 under SC-063) | Good | Issuer for renewal | Optional; 160-hour Let's Encrypt profile |

*Table 31.3 — Revocation mechanisms.*

For private PKIs the same logic applies, with one difference: the relying parties are yours, so you can require hard-fail CRL checking where lifetimes are long (device certificates, Chapter 31A) and use hour-scale lifetimes where automation exists (SVIDs, Chapter 32).

### 31.4.6 TLS 1.3 with client authentication

Figure 31.3 shows the TLS 1.3 handshake (RFC 9846) with a certificate request, as used by Lab 19.

```mermaid
sequenceDiagram
    autonumber
    participant C as Client (payments)
    participant S as Server (ledger)
    C->>S: ClientHello - key_share, supported_versions 1.3, signature_algorithms, server_name
    S-->>C: ServerHello - key_share (handshake keys derived)
    S-->>C: EncryptedExtensions
    S-->>C: CertificateRequest - signature_algorithms, certificate_authorities (optional)
    S-->>C: Certificate (ledger chain) + CertificateVerify + Finished
    Note over C: Validate server chain, EKU serverAuth, name ledger.enterprise-one.test
    C->>S: Certificate (payments chain) + CertificateVerify + Finished
    Note over S: Validate client chain against client-auth trust store, EKU clientAuth, CRL if configured
    Note over S: Authorize - SAN payments.enterprise-one.test allowed for post-entry?
    C->>S: Application data (encrypted)
    Note over C,S: Error path - no client certificate or untrusted chain gives a certificate_required or bad_certificate alert
```
<!-- html-figure: ch31-mmd-2 -->

*Figure 31.3 — TLS 1.3 mutual authentication. The server's CertificateRequest invites the client certificate; each side proves key possession with CertificateVerify over the handshake transcript; authorization follows authentication.*

TLS 1.3 encrypts the certificates (unlike TLS 1.2), so passive observers do not see client identities. The client's `CertificateVerify` signs the transcript, binding the certificate to this handshake — the property RFC 8705 uses for certificate-bound access tokens, whose `cnf` claim carries `x5t#S256`, the base64url SHA-256 thumbprint of the client certificate (Lab 19 computes it; Chapter 34 uses it).

### 31.4.7 Lifecycle and automated renewal

A certificate's life is: key generation (on the device, in the workload, or in an HSM — never at the CA for someone else), CSR, registration check, issuance, deployment, monitoring, renewal before expiry, and revocation or expiry. ACME (RFC 8555) automates it for DNS names; the ACME Renewal Information extension (ARI, RFC 9773, June 2025) lets a CA tell clients when to renew, including early renewal before a mass revocation. In clusters, cert-manager (C-28) runs the same loop against ACME, private CAs or Vault; SPIRE runs it for SVIDs; EST does it for devices (Chapter 31A). Renewal at about two-thirds of the lifetime, with jitter, leaves time to recover from failures. Chapter 35 builds rotation with overlapping validity (Lab 25).

## 31.5 End-to-end flows

### 31.5.1 Issuing and using a service certificate

The ledger service's pod generates a P-256 key, creates a CSR for `ledger.enterprise-one.test`, and cert-manager submits it to the issuing CA under the `server` profile; the CA checks the requester's registration allows that name, issues a 30-day certificate with EKU `serverAuth`, and cert-manager stores it for the pod. The payments service obtains a `client` certificate the same way. When payments connects (Figure 31.3), each side validates the other; ledger's server context trusts only the services issuing CA for client authentication, requires a client certificate, and checks the CRL; after the handshake ledger authorizes `payments.enterprise-one.test` for `post-entry`. Lab 19 runs exactly this, and shows six ways it fails: no client certificate, an untrusted CA, a server-only certificate used as a client, an expired certificate, a revoked certificate, and a wrong server name.

### 31.5.2 Revoking after a key compromise

A ledger node is compromised. Operations revoke its certificate (reason `keyCompromise`); the issuing CA publishes a new CRL immediately (SC-063's 24-hour rule is the public-PKI ceiling; Enterprise One publishes within minutes); OCSP, where deployed, answers `revoked` at once. Relying parties with cached CRLs still accept the certificate until they refresh — the reason Enterprise One keeps service certificates at 30 days or less and SVIDs at one hour.

### 31.5.3 The chain beneath a workload handshake: a complete walkthrough

Section 30.5.3 (FS-05) follows a payment through `payments-api` and `ledger`; this walkthrough follows the certificates beneath one of its hops, from the root ceremony to the authorization decision.

1. **Root ceremony (C-26, TB-9).** Two custodians activate the offline root's key in the on-premises HSM and sign the services issuing CA's certificate: `cA` true, `pathLenConstraint` 2, key usage `keyCertSign` and `cRLSign`, name constraints for DNS names and URIs under `enterprise-one.example` and `enterprise-one.test`, and the CRL distribution point of the root's quarterly CRL. The ceremony record and the HSM's key-use log are retained as audit evidence (AP-09).
2. **SPIRE's upstream intermediate (C-25 → C-22).** The root SPIRE server generates its CA key with its key manager and, through its upstream authority plugin, has the services issuing CA sign a CA certificate for it with the server's CA lifetime (24 hours by default). The nested servers in `prod-a` and `prod-b` obtain their CA certificates from the root SPIRE server in the same way. The issuing CA logs each signature.
3. **SVID issuance (AF-09).** The agent on `ledger`'s node returns an X.509-SVID signed by the `prod-a` server's CA: `cA` false, key usage `digitalSignature` (critical), extended key usage `serverAuth` and `clientAuth`, exactly one URI SAN `spiffe://prod.enterprise-one.example/ns/payments/sa/ledger`, lifetime one hour. With it comes the chain of intermediates and the trust bundle, whose anchor is the Enterprise One root.
4. **Handshake (TLS 1.3, RFC 9846).** `payments-api`'s proxy connects; `ledger`'s proxy sends a CertificateRequest. Each side sends its `Certificate` message — the leaf plus the `prod-a` server CA, the root SPIRE server CA and the services issuing CA — and a `CertificateVerify` signature over the handshake transcript, proving possession of the leaf key for this connection (Figure 31.3).
5. **Path validation (relying party).** `ledger`'s proxy builds the path leaf → `prod-a` CA → root SPIRE server CA → services issuing CA → root and checks, at each level, the signature, the validity period, `cA` and path length (the services CA's `pathLenConstraint` 2 allows exactly the two SPIRE CAs below it), key usage and name constraints (the URI's host, `prod.enterprise-one.example`, falls under `enterprise-one.example`); then extended key usage `clientAuth` on the leaf. It does not fetch a CRL: one-hour SVIDs make revocation unnecessary (Section 31.4.5).
6. **SPIFFE checks and authorization (AZ-06).** The proxy then applies the SPIFFE rules — exactly one URI SAN, trust domain equal to its own — and hands the peer SPIFFE ID to authorization: only `payments-api` may call `post-entry` (Chapter 36). Path validation said who the peer is; this step decides what it may do.
7. **Records (C-38 → C-29).** Proxies count handshake failures by reason (unknown CA, expired, constraint violation); the issuing CA, the SPIRE servers and the HSM log every signature. The SIEM alerts on an issuance spike at any CA and on constraint-violation failures, which indicate either a misconfigured CA or a forged chain.
8. **Renewal.** The agent renews the SVID at half its lifetime; the SPIRE servers renew their CA certificates from their upstream before expiry. The trust anchor does not change, so no relying party has to do anything.

**Failure branch — a valid certificate from the wrong population.** An attacker enrols a rogue device and obtains a genuine TPM-backed certificate from the device CA (Chapter 31A), then presents it to `ledger` as a client certificate. Step 5 *succeeds*: the chain is valid up to the same Enterprise One root, and the certificate carries `clientAuth`. Step 6 refuses it: the certificate has no SPIFFE URI SAN in `prod.enterprise-one.example`, so it is not an SVID, and no authorization policy names it. The refusal is logged as a SPIFFE-validation failure and correlated with the device's enrolment record. Had `ledger` authorized on "valid chain to our root" — the mistake listed in Section 31.6.2 — the device would have been accepted. The operational twin of this branch is a constraint error: if the services issuing CA had been issued with `pathLenConstraint` 0, step 5 would fail for every SVID in the trust domain at once, which is why CA profiles are tested against real SVID chains before a ceremony.

## 31.6 Failure modes

### 31.6.1 Operational failure modes

| Failure | Cause | Effect | Mitigation |
|---|---|---|---|
| Certificate expiry | Manual renewal forgotten | Outage (R-12) | Automation; ARI; expiry monitoring at 30/14/7 days and in CT logs for public names |
| Intermediate expiry or rollover | Chains not updated | Validation failures on some clients | Overlapping intermediates; serve full chains; test old clients |
| CRL too large or stale | Long lifetimes, many revocations | Slow validation; unknown status | Short lifetimes; partitioned CRLs; monitor `nextUpdate` |
| OCSP responder outage | Responder down | Soft-fail clients accept anything; hard-fail clients fail | CRLs; stapling; short-lived certificates |
| Clock skew | Device or VM clock wrong | Valid certificates rejected (not yet valid / expired) | NTP; small `notBefore` backdating at issuance (Lab 20 backdates 5 minutes) |
| Root rollover | New root not in all trust stores | Clients reject new chains | Cross-signing; distribute the new root years ahead |

*Table 31.4 — Operational failure modes of PKI.*

### 31.6.2 Common mistakes

- Disabling verification "temporarily" (`verify=False`, `InsecureSkipVerify`), which becomes permanent.
- Matching identity on the CN instead of SANs, or with substring matching.
- Trusting the whole public Web PKI for client authentication to internal services.
- Generating private keys centrally and distributing them.
- Unconstrained issuing CAs that can issue for any name or purpose.
- Soft-failing revocation for high-value client authentication.
- Treating a valid client certificate as authorization.

## 31.7 Trade-offs

### 31.7.1 Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| Private CA platform | Cloud private CA · step-ca · Vault/OpenBao PKI · in-house | Cloud private CA for AWS workloads and IAM Roles Anywhere; step-ca in labs; OpenBao where on-prem | Cost per certificate; operations |
| Hierarchy depth | Root → issuing · root → policy → issuing | Two tiers for Enterprise One | More tiers add constraint points and failure points |
| Leaf lifetime | Hours · days · months | Hours for SVIDs; 30 days for services; one year for TPM-backed devices with CRLs | Renewal load versus revocation dependence |
| Revocation | CRL · OCSP · none (short-lived) | Short-lived where automation exists; CRL hard-fail for devices | Distribution and availability |
| Key algorithm | ECDSA P-256 · RSA-3072 · Ed25519 · ML-DSA (future) | P-256 today; hybrid or ML-DSA when supported (Chapter 60A) | Interoperability |
| mTLS termination | At each service · at the mesh · at a gateway | Mesh for east-west; gateway for partners (C-18) | Identity lost at terminating hops |

*Table 31.5 — PKI design decisions.*

### 31.7.2 Comparison with alternatives

Pre-shared keys and bearer tokens avoid PKI operations but do not scale to thousands of peers and cannot prove possession across a handshake. Raw public keys (RFC 7250) avoid certificates when peers are provisioned out of band, at the cost of building your own key distribution. SPIFFE keeps X.509 but replaces DNS names with workload URIs and hour-scale lifetimes, removing most revocation needs. For people, passkeys (Chapter 8) replaced client certificates in browsers because enrollment and portability were simpler; for machines and devices, certificates remain the best general mechanism.

### 31.7.3 When not to use it

- **mTLS as authorization.** A successful handshake proves that the peer holds a key certified by a CA you trust; it says nothing about what the peer may do, and a trust store holding a shared root accepts every population under it (Section 31.5.3). This is the correction this chapter owns: mutual TLS does not solve authorization. Use it to authenticate, then decide on the certificate's identity (SAN or SPIFFE ID) with an explicit policy — in the mesh (Chapter 36), the service (Chapter 30) or the PDP (Chapter 27).
- **Client certificates for people in browsers.** Enrolment, renewal, portability across devices and the browser's certificate-selection prompts made client certificates a poor user experience and a support burden; for workforce and customer sign-in, use passkeys (Chapter 8). Smart cards remain where regulation requires them.
- **A private PKI for a handful of internal endpoints.** Running a root ceremony, issuing CAs, revocation and monitoring for three services costs more than it protects. Use a managed private CA, a mesh's built-in CA, or platform identity (Chapter 33) until the population justifies a PKI of your own.
- **Revocation as the primary control.** CRLs and OCSP are slow, fragile and, for OCSP, privacy-leaking; relying on them for long-lived certificates means accepting a window you do not control. Where automation exists, use short-lived certificates (hours to days) and treat revocation as the exception path for long-lived device certificates.
- **The public Web PKI for internal client authentication.** Trusting public roots for client certificates lets any domain holder anywhere authenticate to you, and public lifetimes are falling to 47 days by 2029. Use a private CA with a minimal client-authentication trust store.
- **Certificates where a raw key or a platform token suffices.** Between two peers provisioned together (an appliance and its controller), raw public keys (RFC 7250) avoid a CA; for calls into a cloud provider, the platform's workload federation (Chapter 33) is simpler than issuing and anchoring certificates — IAM Roles Anywhere exists for workloads that have no platform token.

## 31.8 Production reality

### 31.8.1 Architecture at Enterprise One

- **Root:** offline, key in the on-premises HSM pair (C-26), ceremonies with two custodians, CRL for intermediates re-signed quarterly (TB-9, AP-09).
- **Issuing CAs:** services and mTLS (constrained to `enterprise-one.example` and `enterprise-one.test`), devices (client authentication only), and the IAM Roles Anywhere trust anchor (AF-11), each with its own CRL and audit log.
- **Automation:** cert-manager (C-28) in clusters, SPIRE (C-22) for SVIDs with the services CA as upstream authority, EST via UEM for devices, ACME with a public CA for TB-0 names.
- **Policy:** lifetimes per class; no central key generation; SANs only; CT monitoring for every public name under `enterprise-one.example`; algorithm inventory for crypto agility (AP-10).

### 31.8.2 Operations, monitoring and performance

Monitor expiries by class, renewal failures, CRL publication age and size, OCSP latency where used, handshake failure reasons, and issuance volume per CA (a spike can mean a compromised registration). As public lifetimes fall towards 47 days (2029), every manual renewal becomes an outage risk; the inventory of certificates — where each is deployed, who owns it, how it renews — is the control (R-12). TLS 1.3 full handshakes with P-256 cost one ECDHE and two signatures per side; session resumption and connection reuse make mTLS cheap on east-west paths.

## 31.9 Security

| Category | Content |
|---|---|
| Assets | Root and issuing CA keys; issuance profiles and registration data; trust stores; private keys of leaves; CRLs and OCSP keys |
| Threat actors | Attackers seeking a trusted certificate for a name they do not own; insiders misusing CA access; network attackers attempting interception |
| Entry points | CA APIs and enrollment endpoints; registration processes; trust store management; disabled verification in clients |
| Trust boundaries | TB-9 (key custody), TB-0 (public edge), TB-4 (runtime trust domains) |
| Attack scenarios | CA compromise issuing rogue certificates (Spoofing); enrollment abuse obtaining a certificate for another name (Spoofing); revoked certificate accepted due to soft-fail (Elevation); client verification disabled (Spoofing); CA key extraction (Information disclosure) |
| Preventive controls | Offline root in HSM; constrained intermediates; registration checks; short lifetimes; strict validation libraries; minimal client-auth trust stores |
| Detective controls | CT monitoring; issuance anomaly alerts; handshake failure trends; CA audit logs (Chapter 53) |
| Recovery | Revoke and reissue; distrust a compromised intermediate; root rollover plan (Chapter 56) |

*Table 31.6 — PKI threat model.*

## 31.10 Practice

### 31.10.1 Practical implementation: Labs 20 and 19

Lab 20 (`labs/lab-20-ca-pki/`) builds an offline-style root and a constrained issuing CA with the `cryptography` library, issues from CSRs under profiles, publishes CRLs and runs an OCSP responder with nonces; 11 tests cover a valid chain, expiry, wrong EKU, name mismatch, missing intermediate and untrusted root, path length, name constraints, CSR profile refusals, an ignored `cA` request, CRL revocation and staleness, and OCSP good/revoked/replay/stale — cross-checked with `openssl verify` and `openssl ocsp`. Lab 19 (`labs/lab-19-mtls-services/`) runs mTLS 1.3 on loopback sockets with Lab 20 certificates; 10 tests cover mutual authentication, authenticated-but-unauthorized, missing, untrusted, server-only, expired and revoked client certificates, server name verification, TLS 1.2 refusal and the RFC 8705 thumbprint. The CAs are built with Python `cryptography` and OpenSSL rather than step-ca; the TLS stack is real. Run `make test` in each.

### 31.10.2 Exercises

1. Add a second issuing CA to Lab 20 and show that Lab 19's server, trusting only the first, rejects clients from the second.
2. Implement a delegated OCSP responder certificate (EKU `OCSPSigning`) and update `check_ocsp` to accept it only when issued by the CA.
3. Simulate an intermediate rollover: issue leaves from a new intermediate and show which clients fail if servers do not send the new chain.
4. Measure Lab 19's handshake time with and without CRL checking for a CRL of 100,000 entries.
5. Write a monitor that reads every certificate in a directory and reports those within 14 days of expiry, grouped by issuer.

### 31.10.3 Investigation

DigiNotar, a Dutch certificate authority trusted by browsers and used by the Dutch government, was breached in 2011. The attacker issued more than 500 fraudulent certificates; a rogue `*.google.com` certificate was used for interception, and Fox-IT's investigation ("Operation Black Tulip") found that more than 99 percent of the OCSP requests for it came from Iran, involving around 300,000 Iranian IP addresses. Browsers distrusted DigiNotar's roots and the company was declared bankrupt on 20 September 2011. Analyse: why revocation of individual certificates was not enough; which controls (offline roots, separation of CA systems, issuance logging, Certificate Transparency, name constraints, CAA) would have prevented or exposed the issuance; why OCSP logs became the evidence of the victims' location — and what that says about OCSP's privacy; and how Enterprise One's separation of issuing CAs by purpose limits the blast radius of an issuing-CA compromise.

### 31.10.4 Architecture challenge

Enterprise One must reissue every service certificate within 24 hours after discovering that an issuing CA's key may have been exposed. Design the procedure and the architecture that makes it possible: inventory, a standby issuing CA already in trust stores, ARI-style early-renewal signalling to automation, ordering of trust-store updates and reissuance, verification that old certificates are no longer presented, and the communication plan for partners that pin the old intermediate.

### 31.10.5 Review questions

1. What does `pathLenConstraint` 0 on an issuing CA prevent?
2. Why is revocation checking a separate step from path validation?
3. What changed in the public Web PKI under SC-063 and SC-081v3, and why?
4. What does the client's CertificateVerify message prove in TLS 1.3?
5. Why must a CA ignore extensions requested in a CSR that its profile does not allow?
6. Why should a successful mTLS handshake be followed by an authorization decision?

## Key takeaways

- A certificate is a signed claim with conditions; validate all of them with maintained libraries.
- Keep roots offline and constrain intermediates by path length, names and purpose.
- Revocation is slow and fragile; short-lived certificates with automation bound exposure — and the public Web PKI is moving that way.
- TLS 1.3 mutual authentication proves key possession; authorization must follow.
- Lifetimes are shrinking; inventory and automated renewal are now availability controls.

## Further reading

- RFC 5280 §6 — the path validation algorithm.
- CA/Browser Forum ballots SC-063 and SC-081v3 — the rationale for optional OCSP and shorter lifetimes.
- Let's Encrypt, *Ending OCSP Support in 2025* and *6-day and IP Address Certificates Generally Available* (January 2026).
- Fox-IT, *Black Tulip* report on the DigiNotar breach (2012).

## Official references

- IETF RFC 5280, *Internet X.509 PKI Certificate and CRL Profile*, Proposed Standard, May 2008 [RFC5280].
- IETF RFC 6960, *X.509 Internet PKI Online Certificate Status Protocol — OCSP*, Proposed Standard, June 2013 [RFC6960].
- IETF RFC 9846, *The Transport Layer Security (TLS) Protocol Version 1.3*, Proposed Standard, July 2026 (obsoletes RFC 8446) [RFC9846].
- IETF RFC 8555, *Automatic Certificate Management Environment (ACME)*, Proposed Standard, March 2019 [RFC8555].
- IETF RFC 9773, *ACME Renewal Information (ARI) Extension*, Proposed Standard, June 2025 [RFC9773].
- IETF RFC 8705, *OAuth 2.0 Mutual-TLS Client Authentication and Certificate-Bound Access Tokens*, Proposed Standard, February 2020 [RFC8705].
- IETF RFC 9525, *Service Identity in TLS*, Proposed Standard, November 2023 [RFC9525].
- CA/Browser Forum, *Ballot SC-063 v4: Make OCSP Optional, Require CRLs, and Incentivize Automation*, July 2023 [CABF-SC063].
- CA/Browser Forum, *Ballot SC-081v3*, April 2025 [CABF-SC081].
- Let's Encrypt, *Ending OCSP Support in 2025*, 5 December 2024; *6-day and IP Address Certificates Generally Available*, 15 January 2026 [LE-OCSP-END], [LE-SHORTLIVED-GA].
