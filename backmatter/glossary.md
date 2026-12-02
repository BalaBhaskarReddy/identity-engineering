# Glossary

Definitions as used in this book. *Owner* is the chapter that teaches the term in full; other chapters apply it and refer back. Acronyms are expanded in [Acronyms](acronyms.html); where each term is used is in the [Subject index](subject-index.html).

## A

**Access certification** — A review in which a manager or entitlement owner confirms or revokes access; designed well it fails closed and shows usage and justification. *Owner:* 42.

**Access chain** — The five functions every protected request passes through, in order: identification, authentication, authorization (decision), enforcement and accountability. Omitting any one produces a distinct failure. *Owner:* 2.

**Access control** — The combination of an authorization decision and its enforcement that permits or denies a principal's operation on a resource. *Owner:* 21. *Contrast:* authorization (the decision alone).

**Access delta** — The access to add and remove when an identity's attributes change; for a mover, old birthright is removed and requested access must be re-justified. *Owner:* 41.

**Access token** — A credential presented by an OAuth client to a resource server to access protected resources; it represents an authorization granted to the client. Its format (JWT or opaque) is not prescribed by RFC 6749. *Owner:* 13. *Contrast:* ID token; refresh token.

**Account linking** — Associating a federated identity (IdP, upstream subject) with a local account; safe linking requires authentication to both identities, never e-mail matching. *Owner:* 17.

**Accountability** — The property that actions can be traced to the principal responsible for them, supported by authentication, audit logging and tamper-evident records. *Owner:* 2.

**Accounting** — Recording the use of resources (sessions, volumes, calls), the third function of the AAA triad; originally for billing. *Owner:* 2. *Contrast:* auditing; accountability.

**Actor** — In a delegated action, the principal actually performing the action on behalf of the subject; represented in tokens by the `act` claim of RFC 8693. *Owner:* [2](ch02.html), 15. *Contrast:* subject.

**Actor claim (act)** — The JWT claim naming the party acting for the subject (RFC 8693), nested for delegation chains. *Owner:* 52.

**Agent identity (AI agent)** — The identity of software that decides which actions to take for a person or organization; modelled in this book as the agent's own identity plus a bounded delegation. Enterprise One's agents use a workload identity plus a delegated token naming subject and actor; partner-operated agents arrive as the partner's OAuth client with partner-asserted agent claims, under an organization-level delegation. *Owner:* [3](ch03.html), 52.

**AKP** — Algorithm Key Pair: the JOSE/COSE key type for ML-DSA keys (RFC 9964). *Owner:* [60](ch60.html)A.

**Alternating-user rotation** — Rotation of a database credential between two users, so that the credential being changed is never the one in use. *Owner:* 35.

**Ambient mode** — Istio's sidecar-less data plane: a per-node ztunnel for mTLS and L4 policy, and optional waypoint proxies for L7 policy. *Owner:* 36.

**API identity** — The identifier of a protected resource, used as the audience of tokens issued for it; described by protected resource metadata (RFC 9728). *Owner:* [3](ch03.html), 45.

**App attestation** — A platform service (Apple App Attest, Google Play Integrity) attesting that requests come from a genuine app instance on a device passing integrity checks; a risk signal, not user authentication. *Owner:* 46.

**Applicant / subscriber / claimant** — NIST SP 800-63-4 roles of one subject: being identity-proofed (applicant), enrolled with a CSP (subscriber), and attempting to authenticate (claimant). *Owner:* 2.

**Application identity** — The registration of software with an identity provider or authorization server (an OAuth client or SAML service provider), distinct from the workload that runs it. *Owner:* [3](ch03.html), 13.

**Architecture review board (ARB)** — The body that reviews significant identity architecture changes against defined triggers and accepts or rejects ADRs. *Owner:* 62.

**Assertion** — A package of claims made by an issuer about a subject, typically signed (e.g. a SAML assertion, an ID token). *Owner:* [12](ch12.html) (SAML), 12A (JWT).

**Assurance level** — A category describing the strength of a process: IAL (identity proofing), AAL (authentication), FAL (federation), as defined in NIST SP 800-63-4. *Owner:* [2](ch02.html), 5.

**Attestation** — Evidence produced by an entity (authenticator, device, workload, wallet) about its own properties, signed by a key whose provenance a verifier can evaluate. In the IETF RATS architecture (RFC 9334), an Attester produces Evidence that a Verifier appraises. *Owner:* [31A](ch31a.html) (general), 8 (WebAuthn), 32 (workload).

**Attestation key (AK)** — A restricted TPM signing key that signs only TPM-generated structures such as quotes and key certifications; bound to the endorsement key by credential activation. *Owner:* [31](ch31.html)A.

**Attested credential** — A credential issued after the issuing platform verifies properties of the workload or device (where and what it is), rather than after the requester presents a secret. *Owner:* 29.

**Attribute** — A characteristic of an entity (role, department, account, clearance), used in identification and authorization; only as reliable as its source and path. *Owner:* [2](ch02.html), 23.

**Attribute authority** — The system authoritative for an attribute used in authorization (HR for employment status, the data catalogue for classification); attributes are trusted only from it or from its signed assertions. *Owner:* 23.

**Attribute-based access control (ABAC)** — Authorization by rules over attributes of the subject, resource, action and environment (NIST SP 800-162). *Owner:* 23. *Contrast:* RBAC, ReBAC.

**Authenticated encryption (AEAD)** — Encryption that also authenticates the ciphertext and associated, unencrypted data, so that decryption either returns the original plaintext or fails. AES-GCM and ChaCha20-Poly1305 are examples; a nonce must never repeat under one key. *Owner:* [4](ch04.html)A.

**Authentication** — The process of verifying that a claimant controls one or more authenticators bound to a subscriber account or identity. *Owner:* 5. *Contrast:* identification; identity proofing; authorization.

**Authenticator** — Something the claimant possesses and controls (for example a passkey, a hardware key, an OTP device, a memorized secret) used to authenticate. *Owner:* 5.

**Authorization** — The decision whether a principal may perform an action on a resource in a context. *Owner:* 21. *Contrast:* access enforcement; OAuth authorization (delegation of access to a client).

**Authorization code** — A short-lived, single-use value the authorization server returns through the browser, which the client exchanges for tokens on the back channel; bound to the client, redirect URI and PKCE challenge. *Owner:* 13.

**Authorization request** — The four inputs of an authorization decision: subject, action, resource and context, each with identifiers and attributes; the shape adopted by the OpenID AuthZEN Authorization API 1.0. *Owner:* 21.

**Authorization server (AS)** — The OAuth 2.0 role that issues access tokens to clients after authenticating the resource owner and obtaining authorization. *Owner:* 13.

**AuthorizationPolicy (Istio)** — Istio resource with an action (ALLOW, DENY, AUDIT, CUSTOM) and rules over source, operation and conditions, evaluated CUSTOM, then DENY, then ALLOW. *Owner:* 36.

**AuthZEN Authorization API** — The OpenID Foundation's standard PEP-to-PDP interface (Authorization API 1.0, OpenID Final, January 2026): evaluation and batch evaluation of subject, action, resource and context requests returning boolean decisions, plus search APIs and PDP metadata. *Owner:* 27.

## B

**Back-channel logout** — OpenID Connect logout in which the OP POSTs a signed logout token (`typ: logout+jwt`, no `nonce`) directly to each RP, which ends the sessions with the given `sid` or `sub`. *Owner:* 16.

**Backend-for-Frontend (BFF)** — A server-side component on an application's own origin that is the OAuth client and proxies API calls, so that the browser holds only a session cookie (RFC 10017). *Owner:* 46.

**Bearer token** — A token that grants access to any party in possession of it, without proof of possession of a key. *Owner:* 13. *Contrast:* sender-constrained token.

**Birthright access** — Access granted automatically from HR attributes such as department and job, without a request. *Owner:* 41.

**Blueprint (identity)** — The complete, maintained description of an identity architecture: views, populations, deployment, decisions, boundaries, flows, threats, operations and roadmap. *Owner:* 64.

**Break-glass** — Emergency access independent of the systems it recovers, tested on a schedule. *Owner:* 60.

**Break-glass account** — A highly privileged emergency account, normally unused, protected and monitored, for recovery when normal administrative paths fail. *Owner:* 43.

**Broken object level authorization (BOLA)** — Accepting a valid token's request for an object the subject may not access; OWASP API1:2023. *Owner:* 45.

**Broken Object Level Authorization (BOLA)** — An API flaw in which the server does not check that the caller may act on the specific object identified in the request (OWASP API1:2023). *Owner:* [21](ch21.html), 45. *See:* broken function level authorization (API5:2023).

**Bundle endpoint** — An HTTPS endpoint publishing a trust domain's SPIFFE bundle for federation, authenticated with the https_web or https_spiffe profile. *Owner:* 32.

## C

**Capability (authorization)** — A token whose possession grants specific rights; attenuable capabilities (Macaroons, Biscuit) let holders add restrictions but not remove them. *Owner:* 28.

**Capability ceiling** — The maximum set of tools and actions an agent may ever perform, fixed at registration. *Owner:* 52.

**Cedar** — An authorization policy language and engine with permit and forbid policies over principal, action, resource and context, schema validation and formally verified semantics; CNCF Sandbox project. *Owner:* 26.

**Certificate-bound access token** — An access token carrying cnf with x5t#S256, the thumbprint of the client certificate used in mutual TLS; resource servers accept it only over mTLS with that certificate (RFC 8705 §3). *Owner:* 34.

**CIBA** — Client-Initiated Backchannel Authentication: the client asks the OP to authenticate a user on a separate authentication device, then obtains tokens by poll, ping or push. *Owner:* 20.

**CIEM** — Cloud infrastructure entitlement management: inventory and right-sizing of effective cloud permissions against their use. *Owner:* 58.

**Claim** — A statement about a subject asserted by an issuer, typically a name/value pair in a token. *Owner:* [12](ch12.html)A.

**Claim parity** — Equivalence of the claims an application receives from an old and a new IdP for the same user; checked for lost and gained access before migration waves. *Owner:* 60.

**Claimed https redirect** — An https redirect URI that the operating system routes only to an app with a verified association with the domain (RFC 8252 §7.2). *Owner:* 46.

**Client (OAuth)** — An application that requests access to protected resources on behalf of a resource owner or on its own behalf. A client has its own identity (`client_id`) distinct from any user. *Owner:* 13.

**Client credentials grant** — The OAuth 2.0 grant (RFC 6749 §4.4) in which a confidential client obtains an access token on its own behalf; no refresh token should be issued. *Owner:* 34.

**Client hijacking** — Malicious script using a legitimate browser client while the page is open, which a BFF does not prevent (RFC 10017). *Owner:* 46.

**Client ID Metadata Document (CIMD)** — A JSON document at an HTTPS URL that serves as an OAuth client's client_id (IETF draft); preferred client registration in MCP. *Owner:* [52](ch52.html)A.

**Coarse admission** — Gateway checks that need no business data — token, audience, scope, client, rate (AZ-01). *Owner:* 45.

**Combining algorithm** — The rule that resolves several applicable authorization rules with different effects (deny-overrides, permit-overrides, first-applicable; Cedar's forbid-wins with default deny). *Owner:* 25.

**Confidential client / public client** — A confidential client can authenticate to the authorization server using credentials it can keep secret; a public client cannot (e.g. a browser SPA, a native app). *Owner:* 13.

**Configuration trust** — A trust relationship in which a component applies whatever configuration it is given — a policy bundle, a broker's partner list, a provisioning feed. Tampered configuration is applied faithfully everywhere it is loaded. *Owner:* 4.

**Confused deputy** — A privileged component that is tricked into misusing its authority on behalf of a less-privileged party. *Owner:* [52](ch52.html) (agents), 15 (token exchange), 54 (attacks).

**Consent record** — A governed record of an owner's or data subject's agreement — grantee, scope, purpose, time, expiry, evidence and status — to which consent-based grants are linked. *Owner:* 28.

**Consistency token (zookie, ZedToken)** — An opaque token encoding a snapshot position of a relationship store; checks evaluated at least as fresh as the token cannot miss earlier ACL changes. *Owner:* 24.

**Context enrichment** — Adding trusted attributes from systems of record to an authorization request before evaluation, discarding caller-supplied values the policy relies on. *Owner:* 27.

**Continuous access evaluation** — Re-evaluating an established session or token against changed conditions (risk, revocation, posture) during its lifetime rather than only at issuance. *Owner:* [40](ch40.html); protocols in 40A.

**Control plane (identity) / data plane** — The identity control plane establishes principals, issues and revokes credentials, defines and evaluates authorization policy, and distributes the results as tokens, certificates, policies and signals. The data plane (gateways, meshes, applications, cloud APIs) enforces those results on each request. *Owner:* [1](ch01.html); developed in 4 and 37.

**Credential** — An object or data structure that authoritatively binds an identity, via an identifier and optionally attributes, to at least one authenticator. In verifiable-credential contexts, a set of claims issued about a subject. *Owner:* [5](ch05.html); 50 for verifiable credentials.

**Credential activation** — The TPM2_MakeCredential / TPM2_ActivateCredential protocol by which a verifier proves that an attestation key resides in the same TPM as a given endorsement key. *Owner:* [31](ch31.html)A.

**Credential ladder** — This book's ordering of non-human credentials from copyable static secrets to attested, short-lived and sender-constrained credentials (Table 29.3). *Owner:* 29.

**Credential maturity** — Two attributes recorded for each credential of a non-human identity: *kind* (administered static secret; platform-managed secret; long-lived key pair; short-lived credential issued by a platform after verification) and *binding* (bearer; proof of possession of a key; proof of possession of a non-exportable hardware key). Improving it never changes the identity's type. *Owner:* 3.

**Credential service provider (CSP)** — In NIST SP 800-63-4, the entity that establishes subscriber accounts and binds authenticators to them; it may also perform identity proofing. *Owner:* [2](ch02.html), 11.

**Cryptographic agility** — The ability to change cryptographic algorithms, parameters and keys in a system without redesigning it. *Owner:* [4A](ch04a.html); applied in 60A.

**Cryptoperiod** — The time span during which a specific key is authorized for use (NIST SP 800-57 Part 1). *Owner:* [4A](ch04a.html), 35.

## D

**Decentralized identifier (DID)** — A URI of the form did:method:id, controlled by whoever holds the keys listed in its DID document; proves control of a key, not who the controller is. *Owner:* 49.

**Decentralized Identifier (DID)** — A URI that resolves to a DID document containing verification methods and service endpoints, designed so that the controller can manage it without a centralized registry (W3C DID Core). *Owner:* 49.

**Decision debt** — Architecture decisions that have been made but not recorded with their requirements, rejected options and reopening conditions; a class of identity debt. *Owner:* 62.

**Decision diff** — The set of requests whose authorization decision changes between two policy versions, computed on recorded or synthetic inputs before rollout. *Owner:* 25.

**Delegated administration** — Tenant administrators managing users and settings of their own tenant only; provider staff get tenant-granted, time-boxed access. *Owner:* 48.

**Delegation** — Granting a party authority to act on another's behalf within defined limits. *Owner:* 28.

**Delegation (token exchange)** — A token-exchange result that keeps the subject and records the acting party in the `act` claim (RFC 8693); contrast impersonation, which records no actor. *Owner:* 15.

**Deployable service** — Something that runs, scales and fails as a unit. Deciding which logical roles share a deployable service decides which share a failure domain. *Owner:* 4. *Contrast:* logical role.

**Deployment model (SP 800-207)** — Where the policy enforcement point sits relative to subjects and resources: device agent/gateway-based, enclave-based, resource portal-based, or device application sandboxing; each leaves a different implicit trust zone behind the PEP. *Owner:* 38.

**Device identity** — The identity of a physical endpoint (laptop, phone, appliance, IoT device). Its key may be bound to hardware (IEEE 802.1AR DevIDs, TPM- or enclave-backed certificates) or not; that is its credential maturity, not its type. *Owner:* [3](ch03.html), [31](ch31.html)A. *Contrast:* machine identity (host); workload identity.

**DID document** — The document a DID resolves to: verification methods, verification relationships (authentication, assertionMethod, keyAgreement, capabilityInvocation, capabilityDelegation) and services. *Owner:* 49.

**Digital Credentials Query Language (DCQL)** — The JSON query syntax of OpenID4VP 1.0 by which a verifier requests credentials and claims. *Owner:* 50.

**Digital Identity Acceptance Statement** — The NIST SP 800-63-4 record of the assurance levels selected for an online service, the tailoring applied and its rationale; an output of DIRM. *Owner:* 2.

**Digital Identity Risk Management (DIRM)** — The NIST SP 800-63-4 process for selecting IAL, AAL and FAL: define the service; assess impact; select initial levels; tailor and document; continuously evaluate. *Owner:* 2.

**Domain separation** — Ensuring that a key or output produced for one purpose cannot be used for another, for example through distinct HKDF `info` labels. *Owner:* [4](ch04.html)A.

**DPoP (Demonstrating Proof of Possession)** — An OAuth mechanism (RFC 9449) that binds tokens to a client-held key by requiring a signed proof JWT on each request. *Owner:* 14.

**Dynamic secret** — A credential generated on request with a lease and revoked when the lease ends or is revoked. *Owner:* 35.

## E

**East-west traffic** — Requests between services inside the runtime plane, as opposed to north-south traffic through the edge. *Owner:* 30.

**Eligible assignment** — A privileged role a user may activate after the required steps (authentication, justification, approval) but does not hold until then. *Owner:* 43.

**Enterprise access model** — Microsoft's privileged access framework generalising the AD tier model into control, management and data/workload planes plus user and application access. *Owner:* [43](ch43.html), 44.

**Entitlement** — A permission or role actually held by a subject; the governance view of authorization. *Owner:* [21](ch21.html), 42.

**Entity** — Something that exists and can be distinguished: a person, organization, device, workload or agent. One entity may have many identities (ISO/IEC 24760-1). *Owner:* 2.

**Envelope encryption** — Encrypting data with a data key that is itself encrypted by a key held in KMS or an HSM. *Owner:* 35.

**Eviction** — Removing every persistence mechanism an attacker created (authenticators, grants, credentials, federation changes). *Owner:* 56.

**Evidence pack** — A versioned query result per control, with counts, sample record hashes and an integrity proof. *Owner:* 55.

**Exit cost** — The work required to replace the product behind a platform capability. *Owner:* 57.

**Explicit trust** — Access granted by a decision with named inputs (subject, device, resource, context) and a record, as opposed to implicit trust from network location. *Owner:* 37.

**Explicit typing (JWT)** — Declaring the kind of JWT in the `typ` header (for example `at+jwt`, `logout+jwt`) so that one kind cannot be accepted as another (RFC 8725 §3.11). *Owner:* [12](ch12.html)A.

**Exposure window** — Time between compromise and the last moment a stolen artefact or key is still accepted. *Owner:* 56.

## F

**Fail-open / fail-closed** — Enforcement behaviour when no authorization decision can be obtained: permit (fail-open) or deny (fail-closed); Enterprise One requires an explicit choice per enforcement point (AP-07). *Owner:* 27.

**Federated identity credential** — In Microsoft Entra ID, an issuer, subject and audience triple on an application or managed identity that allows tokens from an external IdP to be exchanged for Entra tokens. *Owner:* 33.

**Federated identity credential (FIC)** — Microsoft Entra trust that accepts an external issuer's token, matched exactly on issuer, subject and audience, as a credential for an app or user-assigned managed identity. *Owner:* 58.

**Federation** — A trust relationship across administrative domains in which one party (relying party/service provider) accepts identity assertions from another (identity provider). *Owner:* 17. *Contrast:* single sign-on.

**Federation assurance level (FAL)** — NIST SP 800-63C grading of the assertion protocol's strength (FAL1–FAL3). *Owner:* 17.

**Federation broker** — A component that is a relying party to one or more upstream identity providers and an identity provider to downstream relying parties. It creates *transitive trust* and must bind each upstream issuer to the subjects it may assert. Also called identity broker or proxy IdP. *Owner:* [17](ch17.html) (introduced in 4).

## G

**Golden SAML** — Forging SAML assertions with a stolen IdP token-signing key (ATT&CK T1606.002); every relying-party check passes. *Owner:* 54.

**Golden ticket** — A Kerberos TGT forged with a stolen `krbtgt` key, valid for any user the attacker names. *Owner:* 18.

**Grant (OAuth)** — The credential a client presents at the token endpoint to obtain tokens: authorization code, client credentials, device code, refresh token, or an extension grant such as token exchange. *Owner:* 13.

## H

**Halyard** — The synthetic incident used throughout Part X: spray, MFA fatigue, Kerberoasting, partner IdP key theft, forged SAML, token replay and an agent misuse attempt. *Owner:* 53.

**Harvest now, decrypt later (HNDL)** — Recording encrypted traffic to decrypt it once its key agreement can be broken. *Owner:* [60](ch60.html)A.

**Hash chain (log)** — A log store in which each record's hash includes the previous hash, so edits break every later link; seals detect truncation. *Owner:* 55.

**Home realm discovery (HRD)** — Selecting which identity provider should authenticate a user, typically by verified e-mail domain. *Owner:* 17.

**Horizon board** — The book's classification of emerging technologies as standardised, drafted or speculative, with dated statuses and indicators that would change a forecast. *Owner:* 63.

**Human identity** — An identity whose subject is a person: workforce, consumer, partner or privileged. *Owner:* 3.

**Hybrid (cryptography)** — A scheme combining a traditional and a post-quantum algorithm so that an attacker must break both; terminology from RFC 9794. X25519MLKEM768 (RFC 10024) is a hybrid key agreement for TLS 1.3. *Owner:* [60A](ch60a.html) (introduced in 4A).

**Hybrid identity** — Identities that exist in an on-premises directory and a cloud directory, kept consistent by one-way synchronisation. *Owner:* 44.

## I

**ID token** — A JWT issued by an OpenID Provider to a relying party asserting the authentication of an end-user. It is intended for the client, not for resource servers. *Owner:* 16. *Contrast:* access token.

**Identification** — Presenting a claimed identity (an identifier) without proving it. *Owner:* 2.

**Identifier** — A data value that represents one identity within a scope. Authorization and audit records should use stable, never-reassigned identifiers. *Owner:* 2. *Contrast:* identity; attribute.

**Identity** — A set of attributes that uniquely describes a subject within a given context. *Owner:* 2.

**Identity architecture governance** — The decision rights, processes and records by which an identity architecture is changed and kept true; broader than IGA, which governs access. *Owner:* 62.

**Identity Assertion JWT Authorization Grant (ID-JAG)** — A JWT issued by an enterprise IdP through token exchange and redeemed with the jwt-bearer grant at another authorization server (IETF draft); basis of MCP enterprise-managed authorization. *Owner:* [52](ch52.html)A.

**Identity chaining** — Cross-domain pattern in which domain A's AS issues a JWT authorization grant for domain B's AS, which validates it, maps the subject and issues its own token. *Owner:* [15](ch15.html), 47.

**Identity debt** — Deferred work in the identity architecture whose cost grows while deferred: unrecorded decisions, legacy protocols, phishable or static credentials, unowned identities, uncertified entitlements, permanent exceptions, quantum-vulnerable trust anchors. *Owner:* 62.

**Identity owner** — The accountable team (with a named technical contact) for a non-human identity: approves its permissions, answers its reviews and retires it. *Owner:* 29.

**Identity platform** — The shared identity capabilities an enterprise runs, with owners, standard interfaces and objectives. *Owner:* 57.

**Identity proofing** — The process of establishing that a subject is who they claim to be, usually at enrollment, by collecting, validating and verifying evidence. *Owner:* 11. *Contrast:* authentication.

**Identity propagation** — Carrying who started a request and who acted on it across service hops, as verifiable tokens rather than headers. *Owner:* 47.

**Identity provider (IdP)** — A system that authenticates principals and issues assertions about them to relying parties. *Owner:* 4.

**Identity-aware proxy (IAP)** — A reverse proxy that authenticates users and devices and authorizes each request before forwarding it to an application with a signed assertion; Enterprise One's C-19. *Owner:* 39.

**IDevID / LDevID** — IEEE 802.1AR initial (manufacturer-installed) and locally significant (operator-issued) device identifiers. *Owner:* [31](ch31.html)A.

**Implicit trust zone** — The area behind a policy enforcement point in which entities are trusted to the level of that PEP's last check (NIST SP 800-207). *Owner:* 38.

**Indirect prompt injection** — Instructions embedded in content an agent processes, which the model follows; treated in this book as an authorization problem. *Owner:* 52.

**Injection attack (biometric)** — Feeding synthetic or replayed media into a capture pipeline so that it bypasses the camera; detected by injection-attack detection tested, for example, to CEN/TS 18099. *Owner:* 11.

**Introspection** — A protected endpoint at which a resource server queries the authorization server for the state and metadata of a token (RFC 7662). *Owner:* 15.

**Issuance correlation** — Comparing the artefacts a relying party accepted with the issuer's own issuance records; a mismatch reveals forged tokens or assertions. *Owner:* 53.

**Issuance profile** — A CA's fixed rules for a certificate class (EKU, lifetime, allowed names) applied whatever a CSR requests. *Owner:* 31.

**ITDR** — Identity threat detection and response: detections, correlation and response expressed in identity terms (accounts, credentials, sessions, tokens, issuers, grants, agents). *Owner:* 53.

## J

**Joiner-mover-leaver (JML)** — The lifecycle events — hire, change of role, departure — that provisioning implements; movers must lose old access, leavers lose accounts, sessions and tokens. *Owner:* [19](ch19.html), 41.

**Just-in-time (JIT) access** — Privilege activated for a bounded period on request, with approval or policy, instead of held permanently. *Owner:* 43.

**Just-in-Time (JIT) access** — Granting privileges only when needed, for a bounded time, typically after approval, and revoking them automatically. *Owner:* [28](ch28.html); operations in 43.

**JWK / JWKS** — JSON Web Key (RFC 7517), a JSON representation of a cryptographic key; a JWK Set is a JSON object containing an array of keys, commonly published by issuers for signature verification. *Owner:* [12](ch12.html)A.

**JWS / JWE** — JSON Web Signature (a signed or MACed object, RFC 7515) / JSON Web Encryption (an encrypted object, RFC 7516); compact serializations have three and five dot-separated parts. *Owner:* [12](ch12.html)A.

**JWT (JSON Web Token)** — A compact, URL-safe representation of claims (RFC 7519), secured as a JWS or JWE. *Owner:* [12](ch12.html)A. *Contrast:* opaque token.

## K

**Kerberoasting** — Requesting Kerberos service tickets for accounts with SPNs and guessing the service account's password offline from the ticket encryption; defeated by long random (managed) service keys. *Owner:* 18.

**Key binding JWT (KB-JWT)** — The holder's signed proof, over the verifier's nonce and audience, of possession of the key named in an SD-JWT's cnf claim (RFC 9901). *Owner:* 50.

**Key custody** — The protection of private keys, and the performance of operations with them, by a dedicated service (HSM or KMS) that does not release the keys to the systems requesting signatures. A separate trust boundary at Enterprise One (AP-09, TB-9). *Owner:* [31](ch31.html), [35](ch35.html) (introduced in 4).

**Key encapsulation mechanism (KEM)** — A set of algorithms (key generation, encapsulation, decapsulation) by which a sender uses a recipient's public key to produce a shared secret and a ciphertext from which only the private-key holder can recover the same secret (NIST SP 800-227). ML-KEM (FIPS 203) is the post-quantum example. *Owner:* [4](ch04.html)A.

**Key risk indicator (KRI)** — A measure that gives early warning of growing exposure (for example orphaned identities or standing privileged accounts). *Owner:* 62.

**Key trust** — A trust relationship in which a party accepts what is signed by a key it has been configured to trust — a JWKS, federation metadata, a CA certificate. A stolen or misused key lets an attacker speak as the key holder to everyone who trusts it. *Owner:* 4.

## L

**Lease** — The validity period of a dynamic secret, renewable up to a maximum TTL and revocable individually or by path prefix. *Owner:* 35.

**Least privilege** — Granting only the permissions necessary for a task, for only as long as needed. *Owner:* 37.

**Legal hold** — Suspension of deletion for records relevant to an incident or dispute. *Owner:* 55.

**Logical role** — A responsibility in an identity architecture — such as identity provider, authorization server, resource server or policy decision point — independent of the product or deployable service that implements it. One product commonly plays several roles. *Owner:* 4.

## M

**Machine identity** — In this book, the identity of a host: a server or operating-system instance, physical or virtual. Hardware key protection does not change the type. Many vendors use the term for all certificates and keys or as a synonym of non-human identity. *Owner:* [3](ch03.html), 31. *Contrast:* device identity; workload identity.

**Metadata policy** — OpenID Federation rules in subordinate statements that constrain or set subordinate metadata; merged from the anchor down and applied to the leaf. *Owner:* 20.

**MFA fatigue** — Flooding a user with push prompts until one is approved (ATT&CK T1621). *Owner:* 54.

**Microsegmentation** — Segmentation down to individual workloads, with policy expressed in labels or identities rather than addresses; enforced by host firewalls, network policies or service meshes. *Owner:* 39.

**Mix-up attack** — An attack on clients that use several authorization servers, in which a response or code from one AS is sent to another; defended by RFC 9207 `iss` checking. *Owner:* 14.

**Mutual TLS (mTLS)** — TLS in which both client and server authenticate with certificates. *Owner:* 31.

## N

**New enemy problem** — In a replicated authorization system, a user removed from an ACL sees content created after the removal because a check used an older snapshot (Zanzibar, 2019). *Owner:* 24.

**NHI inventory** — The authoritative register of non-human identities with owner, purpose, credential, permissions, usage and lifecycle state. *Owner:* 29.

**Non-human identity (NHI)** — Any identity not belonging to a person: applications, services, workloads, devices, automation, API clients and AI agents. *Owner:* 29.

**Non-repudiation** — Evidence that prevents a party from credibly denying an action, typically achieved with digital signatures over records plus trustworthy key custody and time-stamping. Signatures alone do not provide it if key custody is weak. *Owner:* [2](ch02.html), [4](ch04.html)A.

**Nonce** — A value used at most once for a given key. Some algorithms (AEAD) need only uniqueness; others (ECDSA's per-signature value k) also need secrecy and unpredictability. Distinct from the OIDC `nonce` parameter, which binds an ID token to a request (Chapter [16](ch16.html)). *Owner:* [4](ch04.html)A.

**NTLM relay** — Forwarding an NTLM challenge-response between a victim and a target server so the attacker is authenticated as the victim; defeated by signing and channel binding. *Owner:* 18.

## O

**Obligation (authorization)** — An action the enforcement point must perform for a permit to stand, such as logging, masking or requiring step-up (XACML 3.0 term). *Owner:* [21](ch21.html), 27. *Contrast:* advice (optional).

**OCSF** — Open Cybersecurity Schema Framework: a vendor-neutral event schema (e.g. Authentication class 3002). *Owner:* 55.

**OCSP stapling** — A TLS server attaching a fresh OCSP response for its own certificate to the handshake. *Owner:* 31.

**Opaque token** — A token whose content is not interpretable by the recipient; the recipient resolves it (for example by introspection). *Owner:* [12](ch12.html)A. *Contrast:* JWT.

**Orphan account** — An account in a target system with no corresponding active identity in the authoritative source. *Owner:* 41.

**Owner of record** — The accountable person linked to a non-human identity, whose own leaver event triggers review of everything they own. *Owner:* [3](ch03.html), 29.

## P

**Pairwise identifier** — A subject identifier that differs for each relying party, preventing correlation across parties (e.g. pairwise `sub` in OpenID Connect). *Owner:* [16](ch16.html), 51.

**Pairwise subject identifier** — A `sub` value that differs for the same user at each RP or sector, preventing correlation across RPs. *Owner:* 16.

**Parser differential** — Two components (for example a gateway and a service) interpreting the same request differently, letting a request bypass a policy written for one interpretation. *Owner:* 27.

**Passkey** — A FIDO discoverable credential (a WebAuthn public-key credential) used for passwordless authentication; it may be synced across a user's devices by a credential provider or bound to a single device. *Owner:* 8.

**Password spraying** — Trying a few common passwords against many accounts to stay under lockout (ATT&CK T1110.003). *Owner:* 54.

**Path validation** — The RFC 5280 §6 algorithm that checks a certificate chain from a trust anchor to a leaf: signatures, validity, basic and name constraints, key usage and policy. *Owner:* 31.

**Paved road** — The default, supported way for an application to consume platform capabilities; designed to be faster than any alternative. *Owner:* 57.

**PeerAuthentication** — Istio resource setting the mTLS mode (STRICT, PERMISSIVE, DISABLE, UNSET) for the mesh, a namespace, a workload or a port. *Owner:* 36.

**Phishing resistance** — The property that an authentication protocol cannot be completed with an attacker-controlled verifier, typically achieved by binding the authentication output to the verifier's origin or channel. *Owner:* 5.

**PKCE (Proof Key for Code Exchange)** — An OAuth extension (RFC 7636) binding an authorization code to the client instance that requested it via a code verifier and code challenge. *Owner:* 14.

**Pod certificates** — Kubernetes-native X.509 issuance to pods via PodCertificateRequest and projected volumes; GA in 1.37. *Owner:* 59.

**Policy administrator (PA)** — SP 800-207 component that establishes or shuts down the communication path between subject and resource by commanding PEPs, and may generate session-specific credentials; with the policy engine it forms the PDP. *Owner:* 38.

**Policy as code** — Authorization policy kept as versioned, tested and reviewed source files, built into signed artefacts and distributed to decision points. *Owner:* 25.

**Policy bundle** — A versioned, usually signed package of policies and data distributed to policy decision points (OPA bundles). *Owner:* [25](ch25.html), 26.

**Policy Decision Point (PDP)** — The component that evaluates policy and returns an authorization decision. *Owner:* 27.

**Policy Enforcement Point (PEP)** — The component that intercepts an access request, requests a decision from a PDP and enforces it. *Owner:* 27.

**Policy engine (PE)** — SP 800-207 component that decides, and logs, whether to grant, deny or revoke a subject's access to a resource, using policy and external inputs. *Owner:* 38.

**Policy Information Point (PIP) / Policy Administration Point (PAP)** — The PIP supplies attributes for decisions; the PAP manages policies. *Owner:* 27.

**PQ/T hybrid** — A scheme combining post-quantum and traditional algorithms, secure if either component is (e.g. X25519MLKEM768, RFC 10024). *Owner:* [60](ch60.html)A.

**Predicate proof** — A proof of a statement about an attribute (for example age over 18) instead of disclosure of the attribute. *Owner:* 51.

**Principal** — Any entity that can be authenticated and authorized: a person, workload, device, service or agent, or an organization acting through them. *Owner:* [2](ch02.html), 3.

**Private Key JWT** — Client authentication with a JWT signed by the client's private key; after RFC 10070 its audience is the AS issuer identifier alone. *Owner:* [14](ch14.html), 34.

**Privileged access** — Access that can change security configuration, access other identities' data, or bypass normal controls. *Owner:* 43.

**Privileged access workstation (PAW)** — A hardened, managed device used only for administration, never for e-mail or general browsing. *Owner:* 43.

**Privileged identity** — A dedicated account carrying administrative authority, separate from the person's everyday account (NIST SP 800-53 AC-6(2)). *Owner:* [3](ch03.html), 43.

**Profile (standards)** — A specification that constrains other specifications for a use case so that independent implementations interoperate securely (for example FAPI 2.0, HAIP). *Owner:* 61.

**Projected service account token** — A Kubernetes token issued through the TokenRequest API for a pod, with audience and expiry, mounted in a projected volume and rotated by the kubelet; bound to the pod. *Owner:* 33.

**Protected resource metadata** — A JSON document in which a resource server names its resource identifier, trusted authorization servers, scopes and token methods (RFC 9728). *Owner:* 45.

**Pushed Authorization Request (PAR)** — Sending authorization request parameters to the AS on the authenticated back channel and referencing them by a one-time `request_uri` (RFC 9126). *Owner:* 14.

## Q

**Quote (TPM)** — An attestation-key signature over selected PCR values and a verifier-supplied nonce. *Owner:* [31](ch31.html)A.

## R

**Re-authentication storm** — Load created when many users must sign in at once after failover or mass revocation. *Owner:* 60.

**Realm (Keycloak)** — In Keycloak, an isolated configuration space with its own users, clients, signing keys and issuer. Used in Lab 01 to model Enterprise One's separate workforce and customer planes. *Owner:* [4](ch04.html), 57.

**Reconciliation** — Comparing what target systems contain with what the lifecycle and governance model says they should contain, reporting orphans and drift. *Owner:* 41.

**Reconciliation (provisioning)** — Reading account state back from target systems and correcting drift from the authoritative source. *Owner:* [19](ch19.html), 41.

**Redirect URI** — The client endpoint to which the authorization server returns the authorization response; must exactly match a registered value. *Owner:* [13](ch13.html), 14.

**Reference monitor** — The concept (Anderson, 1972) of a mechanism that mediates every access by a subject to an object and is always invoked, tamper-proof and verifiable; realized today as policy enforcement points. *Owner:* [2](ch02.html), 27.

**Refresh token** — A credential presented only to the authorization server to obtain new access tokens. *Owner:* 13.

**Refresh token rotation** — Issuing a new refresh token on every use and invalidating the old one; presentation of an invalidated token revokes the whole token family. *Owner:* 13.

**Registration entry (SPIRE)** — A SPIRE server record mapping selectors, under a parent agent or node set, to a SPIFFE ID with TTLs and federation settings; an authorization policy for issuance. *Owner:* 32.

**Rego** — Open Policy Agent's declarative policy language over JSON input and data; Rego v1 syntax is the default since OPA 1.0. *Owner:* 26.

**Relation tuple** — A stored relationship fact `object#relation@subject`, the unit of data in Zanzibar-style systems. *Owner:* 24.

**Relationship-based access control (ReBAC)** — Authorization derived from stored relationships between subjects and objects (ownership, membership, sharing, containment), evaluated by traversing a graph under an authorization model. *Owner:* 24.

**Relying party (RP)** — An entity that relies on an assertion or authentication result from another party (OIDC RP; WebAuthn RP). *Owner:* 4.

**Resource control policy (RCP)** — AWS Organizations policy capping what can be done to resources in the organisation, regardless of caller. *Owner:* 58.

**Resource server (RS)** — The OAuth role hosting protected resources and accepting access tokens. *Owner:* 13.

**Revocation latency** — The time from a decision to revoke a permission until the last copy of it (tokens, sessions, caches, capabilities) stops working. *Owner:* 28.

**Rich Authorization Request (RAR)** — An `authorization_details` array of typed objects describing specific access (for example one payment) in OAuth requests and tokens (RFC 9396). *Owner:* 15.

**Role (RBAC)** — A named job function that bundles permissions; users are assigned roles and activate them in sessions (ANSI INCITS 359). *Owner:* 22.

**Role explosion** — Growth in the number of roles because roles encode attributes such as location, tenant or resource. *Owner:* 22.

**Role hierarchy** — A partial order on roles in which senior roles inherit the permissions of junior roles. *Owner:* 22.

**Role mining** — Analysis of existing entitlement assignments to propose candidate roles; useful as a suggestion, dangerous as a definition. *Owner:* 42.

**Role session** — Temporary AWS credentials issued by STS for an assumed role, with a name, optional tags and an expiry. *Owner:* 33.

**Runtime dependency** — A relationship in which a component needs a live answer from another to proceed — a decision from a PDP, a new SVID from SPIRE. An outage stops every dependent once its cached answers expire. *Owner:* 4.

## S

**SCIM** — System for Cross-domain Identity Management: JSON schemas (RFC 7643) and a REST protocol (RFC 7644) for provisioning users and groups. *Owner:* 19.

**Scope (OAuth)** — A string indicating the extent of access requested by a client and granted by the authorization server. Scopes describe what a client may request, not a complete access-control decision. *Owner:* [13](ch13.html); contrasted with access-control decisions in 21.

**Security Event Token (SET)** — A JWT (RFC 8417) describing a security event, used by the Shared Signals Framework. *Owner:* [40](ch40.html)A.

**Security strength** — The approximate amount of work, expressed in bits, needed to break a cryptographic algorithm or system with a given key size; for example RSA-3072 and P-256 provide about 128 bits (NIST SP 800-57 Part 1). *Owner:* [4](ch04.html)A.

**Selector (SPIRE)** — A verified property of a node or workload (for example k8s:sa:ledger, unix:uid:1001) used to match registration entries. *Owner:* 32.

**Sender-constrained token** — A token usable only by a party that proves possession of a bound key (e.g. via DPoP or mTLS). *Owner:* 14.

**Separation of duties (SoD)** — A constraint preventing a single principal from holding conflicting permissions (static SoD) or exercising them in the same session or transaction (dynamic SoD). *Owner:* [22](ch22.html); governance in 42.

**Service account** — In this book, an account record created for software in an identity store (directory, database, SaaS tenant or cluster), whatever its credential maturity. Microsoft uses the term for user accounts that give services a security context (including managed service accounts); Google Cloud and Kubernetes for the principals workloads run as. *Owner:* [3](ch03.html), 29. *Contrast:* workload identity.

**Service provider (SP)** — The SAML role that consumes assertions from an identity provider. *Owner:* 12.

**Session** — The state that persists a principal's authenticated context across multiple interactions. *Owner:* 10.

**Session tags** — Key-value attributes attached to an AWS role session, usable in policies as aws:PrincipalTag/<key>; EKS Pod Identity adds cluster, namespace, service account and pod tags. *Owner:* 33.

**Shadow evaluation** — Evaluating a candidate policy or engine alongside the enforced one and logging disagreements, without enforcing the candidate. *Owner:* [25](ch25.html), 27.

**Shared Signals Framework (SSF)** — OpenID specification (Final, 2025) for streams of Security Event Tokens between transmitters and receivers: metadata discovery, stream management, subjects, verification, push and poll delivery. *Owner:* [40](ch40.html)A.

**Short-lived certificate** — A certificate whose lifetime is short enough that it need not be revoked; in the public Web PKI under CA/B Forum ballot SC-063, at most 7 days for certificates issued from 15 March 2026. *Owner:* 31.

**Single sign-on (SSO)** — A user experience in which one authentication event grants access to multiple applications. SSO can be implemented with or without federation. *Owner:* 17.

**Skip-on-error (Cedar)** — Cedar's evaluation rule that a policy whose condition raises an error is ignored and the error reported; an erroring forbid therefore does not deny. *Owner:* 26.

**SPIFFE ID / SVID** — A SPIFFE ID is a URI (`spiffe://<trust-domain>/<path>`) naming a workload; an SVID (SPIFFE Verifiable Identity Document) is the credential carrying it: X.509-SVID, JWT-SVID, or the incubating WIT-SVID profile of the WIMSE workload identity token. *Owner:* 32.

**Staging labels** — Version markers in AWS Secrets Manager — AWSPENDING, AWSCURRENT, AWSPREVIOUS — that drive staged rotation. *Owner:* 35.

**Staleness** — The effect of a cache continuing to act on old facts — keys, decisions, sessions — after they have changed or been revoked. Every cache trades freshness for availability. *Owner:* 4.

**Staleness bound** — The maximum age of cached identity or policy data at the point of use; on a request path the longest bound is the revocation delay. *Owner:* 47.

**Standards and regulatory watch** — An inventory of the specifications and regulations an architecture depends on, with dated statuses, dependents, triggers and owners. *Owner:* 61.

**Static / dynamic separation of duty (SSD / DSD)** — RBAC constraints that forbid assigning (SSD) or activating in one session (DSD) n or more roles from a conflicting set. Neither constrains individual transactions. *Owner:* 22.

**Status list** — A compressed bit array signed by an issuer giving the revocation or suspension status of many credentials by index (Token Status List; Bitstring Status List). *Owner:* 50.

**Step-up challenge** — A resource server's 401 response with error insufficient_user_authentication and acr_values and/or max_age (RFC 9470), telling the client what authentication the authorization server must provide. *Owner:* [7](ch07.html), 40.

**Stream (SSF)** — A configured subscription between an SSF transmitter and receiver: issuer, audience, events, subjects, delivery method and status. *Owner:* [40](ch40.html)A.

**Structured authentication configuration** — kube-apiserver `AuthenticationConfiguration` (apiserver.config.k8s.io/v1) defining JWT authenticators with CEL claim rules and mappings; stable since Kubernetes 1.34. *Owner:* 59.

**Subject** — The entity a token, assertion or policy statement is about (`sub`). *Owner:* [12A](ch12a.html), 21.

## T

**Tenant context** — The verified tenant identifier attached to a request and checked at every authorization decision and data access. *Owner:* 48.

**Tenant resolution** — Determining a request's tenant from verified data — issuer, signed tenant claim or client registration — never from typed or client-set values. *Owner:* 48.

**Tier 0** — The systems and accounts that control identity itself — domain controllers, synchronisation, PAM, identity administrators and their workstations. *Owner:* 44.

**Token exchange** — An OAuth grant (RFC 8693) in which a client presents one token to obtain another with different audience, scope or subject/actor composition. *Owner:* 15.

**Token passthrough** — Forwarding a token received by one server to another service; forbidden by the MCP authorization specification. *Owner:* [52](ch52.html)A.

**Tool poisoning** — Hidden instructions in an MCP tool's metadata that steer the model; with rug pulls and shadowing, a tool supply-chain risk. *Owner:* [52](ch52.html)A.

**Transaction token** — A short-lived signed JWT that carries user or workload identity and authorization context through a call chain within a trust domain (IETF Internet-Draft). *Owner:* 30.

**Transitive trust** — Trust that a party extends to others because a party it trusts trusts them, as when applications behind a federation broker accept the broker's assertions about partner users. A compromise upstream reaches every party downstream. *Owner:* 4. *Contrast:* key trust; configuration trust; runtime dependency.

**Trust algorithm** — The process a policy engine uses to grant or deny access from policy and inputs; criteria-based or score-based, singular or contextual (NIST SP 800-207). *Owner:* 38.

**Trust anchor** — An authoritative key or certificate that a verifier accepts without further validation and from which trust in other keys is derived. *Owner:* [4A](ch04a.html), 31. *Note:* in OpenID Federation a *Trust Anchor* is an entity (whose keys anchor trust chains), not a key.

**Trust authority** — A component whose keys or statements others anchor trust on: a certificate authority, the signing authority of a SPIFFE trust domain, an OpenID Federation Trust Anchor. *Owner:* 4.

**Trust boundary** — A line across which the level of trust in data or principals changes, so that inputs crossing it must be authenticated and validated. Identified as `TB-x` in the reference architecture. *Owner:* 4.

**Trust chain (OpenID Federation)** — A sequence of signed entity statements from a leaf's Entity Configuration through Subordinate Statements to a trust anchor's configuration, each verified with keys vouched for by the next. *Owner:* 20.

**Trust domain** — A set of systems under a common administrative authority and set of trust anchors (SPIFFE, WIMSE). *Owner:* 32.

**Trust domain alias** — A previous trust domain that mesh policies treat as equivalent to the current one during a trust-domain migration. *Owner:* 36.

**Trust list** — A governed list of issuers and their keys or certificates that a verifier accepts for a purpose; the governance decentralized identity still needs. *Owner:* 49.

**Trust mark** — A signed statement (`application/trust-mark+jwt`) that an entity meets criteria named by `trust_mark_type`, accepted only from issuers the trust anchor authorises. *Owner:* 20.

**Trust restoration** — Re-enabling a trust relationship after all prerequisites that could re-compromise it are met. *Owner:* 56.

## U

**Unlinkability** — The property that two uses of an identity cannot be recognised as the same subject. *Owner:* 51.

**UserInfo endpoint** — OAuth-protected OIDC endpoint returning claims about the authenticated user; its `sub` must equal the ID token's. *Owner:* 16.

## V

**ValidatingAdmissionPolicy** — Kubernetes in-process admission rules written in CEL; generally available since 1.30. *Owner:* 59.

**Verifiable credential** — A tamper-evident set of claims about a subject, signed by an issuer, held by the holder and presented to verifiers. *Owner:* 50.

**Verifiable Credential (VC)** — A tamper-evident credential whose authorship can be cryptographically verified (W3C VC Data Model; also SD-JWT VC and ISO mdoc formats). *Owner:* 50.

**Verifier** — The function that checks the validity of authenticators presented by a claimant; a role of the CSP or IdP. *Owner:* 5.

## W

**Wallet (digital identity)** — Software (and often hardware-backed key storage) that holds credentials and presents them to verifiers under the holder's control. *Owner:* 50.

**Workload** — Software executing for a specific purpose, possibly as multiple instances (container, function, VM process). *Owner:* 29.

**Workload identity** — An identifier for running software, issued by a workload identity platform after it verifies the workload (SPIFFE ID, WIMSE identifier, cloud role session, CI job token), conveyed by short-lived credentials that are still bearer secrets unless key-bound. *Owner:* [3](ch03.html), [29](ch29.html), [32](ch32.html), 33. *Contrast:* service account; application identity.

**Workload identity federation** — A cloud accepting another platform's workload token, pinned by issuer, subject and audience, in exchange for short-lived local credentials. *Owner:* 47.

**Workload OAuth** — A workload authenticating to an authorization server with a platform-issued credential (JWT-SVID, X.509-SVID, Kubernetes token) instead of a registered secret or key. *Owner:* 34.

## Z

**Zero standing privilege (ZSP)** — No account holds privilege until it is activated for a bounded time. *Owner:* 43.

**Zero Trust** — A security model in which no implicit trust is granted based on network location or asset ownership; every access request is authenticated, authorized and continuously evaluated against policy (NIST SP 800-207). *Owner:* 37.

**ZTNA** — Zero trust network access: per-application access brokered after authentication and authorization, instead of network-level access. *Owner:* 39.
