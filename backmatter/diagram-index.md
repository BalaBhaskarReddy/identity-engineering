# Architecture diagram index

The nine canonical diagrams that recur throughout the book, then every figure by chapter. Figure N.0 in each chapter is its *Where this sits* view of a canonical diagram. *Interactive* figures can be stepped through or explored in the HTML edition.

220 figures in 70 chapters.

## Canonical diagrams

- **CD-1** — [Enterprise identity ecosystem](canonical.html)
- **CD-2** — [Human identity lifecycle](canonical.html)
- **CD-3** — [Authentication architecture](canonical.html)
- **CD-4** — [Federation trust architecture](canonical.html)
- **CD-5** — [Authorization decision and enforcement architecture](canonical.html)
- **CD-6** — [Machine identity architecture](canonical.html)
- **CD-7** — [Zero Trust reference architecture](canonical.html)
- **CD-8** — [Enterprise identity platform](canonical.html)
- **CD-9** — [Identity attack surface](canonical.html)

## Figures by chapter

### [Chapter 1 — Introduction to Digital Identity](ch01.html)

- **Figure 1.0** — Where the subject of this book sits: the Enterprise One identity ecosystem (CD-1).
- **Figure 1.1** — Identity lifecycle steps (Section 1.3.5.3) exploited in each incident of Table 1.1. Step 5 is marked wherever the attacker authenticated with stolen or weakly protected credentials. Interactive in the HTML edition.
- **Figure 1.2** — Selected milestones in the five stages of digital identity. The stages overlap in time: cloud-native milestones begin in 2010, while web federation was still developing. Zero Trust milestones are in Section 1.3.5.1 and post-quantum milestones in Section 1.1.5. Sources for each milestone are given in Sections 1.1.4.1–1.1.4.5.
- **Figure 1.3** — Exposure after revocation under three designs (illustrative). The third design assumes the API is a signal receiver that can map the event to the tokens it holds; if delivery fails, token lifetime remains the backstop. Real exposure also depends on caches at each enforcement point, and shorter tokens increase refresh load on the authorization server. Interactive in the HTML edition.
- **Figure 1.4** — Layers of a modern identity architecture. The control plane issues and decides; the data plane enforces; the assurance loop feeds what happens back into decisions.
- **Figure 1.5** — Enterprise One context (a population-level simplification of canonical diagram CD-1, Figure 1.0, which is the authoritative component view): five populations of principals, a control plane split by population (workforce IdP C-01, customer identity C-03, partner broker C-06, workload identity C-22, authorization C-15), and a data plane that enforces decisions (API gateway C-18, access proxy C-19). Agents hold their own workload identity plus delegated tokens from the workforce or customer plane (AP-11). TB labels refer to the trust boundaries in Appendix A.

### [Chapter 2 — Identity, Authentication, Authorization and Accountability](ch02.html)

- **Figure 2.0** — Where the access chain and the identity lifecycle sit in the human identity lifecycle (CD-2).
- **Figure 2.1** — The access chain for one payment approval, and the failure that results from removing each link. Interactive in the HTML edition.
- **Figure 2.2** — Roles in the NIST SP 800-63-4 federated model. The same subject is an applicant during proofing, a subscriber once enrolled, and a claimant when authenticating. The relying party performs authorization and enforcement on the assertion it receives.
- **Figure 2.3** — Assurance targets for six Enterprise One transactions. Interactive in the HTML edition.
- **Figure 2.4** — Lifecycle mechanisms by principal type at Enterprise One (abridged). Interactive in the HTML edition.
- **Figure 2.5** — Delegation with both principals visible. The resource server can apply policy to the actor as well as the subject, and the audit record attributes the action to both.

### [Chapter 3 — Types of Digital Identity](ch03.html)

- **Figure 3.0** — Where the twelve identity types sit: populations and the planes that issue their identities (CD-1).
- **Figure 3.1** — Twelve identity types at Enterprise One. Interactive in the HTML edition.
- **Figure 3.2** — Which part of Enterprise One issues or governs each identity type. Workforce, customer and partner identities live in separate planes (AP-02), with privileged accounts in the workforce plane behind PAM; non-human types are issued by Active Directory, registries, the PKI, device management and workload identity platforms; Enterprise One's agents combine a workload identity with delegated tokens, while partner-operated agents arrive as partner OAuth clients. Every non-human identity has an owner of record linked to the HR system.
- **Figure 3.3** — Decision tree for classifying one identity. Classify each identity of an entity separately: the payments service's SPIFFE ID is a workload identity, its OAuth client registration an application identity, and its resource identifier an API identity.

### [Chapter 4 — Identity Architecture and Ecosystem](ch04.html)

- **Figure 4.0** — Where the logical roles of identity architecture sit in the Enterprise One ecosystem (CD-1).
- **Figure 4.1** — Logical roles played by Enterprise One's identity-plane components (selection). Interactive in the HTML edition.
- **Figure 4.2** — Principal trust relationships at Enterprise One (simplified): an overlay of relationship kinds on the components of canonical diagram CD-1 (Figure 4.0), which remains the authoritative component view; components are grouped by the trust boundary each component sits behind (Appendix A). The identity-aware proxy and API gateway are shown at the edge (TB-0) although they serve the workforce and customer planes respectively. Arrows point from the party trusted to the party that relies on it, and each is labelled with one of the kinds in Table 4.2. The partner broker feeds partner portals and, for specific partner cases, both identity planes. The workforce IdP's signing key is held by its vendor; the private public key infrastructure (PKI) signs through key custody. The upstream CA for SPIRE is shown as the private PKI; Chapter 32 discusses the alternatives.
- **Figure 4.3** — Roles touched by one workforce sign-in and one API call (C-01, C-15; TB-2W). The IdP and authorization server are one product but two roles; the portal is both a relying party (for the ID token) and an OAuth client (for the access token); the API is a resource server and an enforcement point. The PKCE verifier travels on the back-channel token request, which is why an intercepted code alone is useless (Chapter 13).
- **Figure 4.4** — Failure propagation for ten failures at Enterprise One. Interactive in the HTML edition.

### [Chapter 4A — Cryptographic Foundations for Identity Engineering](ch04a.html)

- **Figure 4A.0** — Where cryptographic keys and trust anchors sit in the Enterprise One ecosystem (CD-1).
- **Figure 4A.1** — Security goals and the primitives that provide them. Interactive in the HTML edition.
- **Figure 4A.2** — Validating a JWT access token (RFC 9068) against a trusted issuer's keys, as Enterprise One's resource servers behind the API gateway do for tokens from the customer IdP (C-03). The key's algorithm and use (`use=sig`) are fixed by the key, not by the token; the token-type check stops an ID token or other JWT from the same issuer being accepted as an access token — RFC 9068 issuers set the header `typ` to `at+jwt`, while Keycloak (C-03) marks access tokens with the payload claim `typ: Bearer`, so the resource server checks the marker its issuer actually uses (Chapter 4, Listing 4.1); JWKS refresh on an unknown `kid` is rate-limited so an attacker cannot force constant refetching.
- **Figure 4A.3** — States of a self-operated issuer's signing key (C-03). Interactive in the HTML edition.
- **Figure 4A.4** — Rotating the customer IdP's (C-03) token-signing key without breaking relying parties. Where the product supports it, the private key is destroyed as soon as it stops signing, because verification needs only the public key; the public key stays published until tokens it signed have expired. Keycloak keeps a deactivated key as a passive key *pair* until the key is deleted, so for C-03 the private key survives until the final removal step — part of the custody exception in Table 4A.6. In an emergency (K1 compromised) K1 is removed at once and the pre-published standby key takes over, so relying parties that already hold it keep working.
- **Figure 4A.5** — Measured key, signature and ciphertext sizes in bytes (Lab 37, cryptography 50.0.1). Interactive in the HTML edition.

### [Chapter 5 — Authentication Fundamentals](ch05.html)

- **Figure 5.0** — Where authentication sits in the authentication architecture (CD-3).
- **Figure 5.1** — Authenticator combinations, the highest AAL each can reach, and phishing resistance. Interactive in the HTML edition.

### [Chapter 6 — Passwords and Passwordless Authentication](ch06.html)

- **Figure 6.0** — Where passwords and passwordless methods sit in the authentication architecture (CD-3).
- **Figure 6.1** — Password verification at Enterprise One's customer IdP (C-03, TB-2C). Every failure path returns the same message; throttling precedes any lookup.

### [Chapter 7 — Multi-Factor and Adaptive Authentication](ch07.html)

- **Figure 7.0** — Where multi-factor and adaptive authentication sit in the authentication architecture (CD-3).
- **Figure 7.1** — Step-up for a customer payment at Enterprise One (C-03, TB-2C) using RFC 9470. The `acr` values are illustrative Enterprise One identifiers.

### [Chapter 8 — FIDO2, WebAuthn, CTAP and Passkeys](ch08.html)

- **Figure 8.0** — Where FIDO2, WebAuthn and passkeys sit in the authentication architecture (CD-3).
- **Figure 8.1** — WebAuthn registration and authentication ceremonies. Each challenge is generated by the relying party, stored server-side and accepted once.

### [Chapter 9 — Biometrics and Hardware-Backed Authentication](ch09.html)

- **Figure 9.0** — Where biometrics and hardware-backed keys sit in the authentication architecture (CD-3).
- **Figure 9.1** — Match-on-device biometric verification unlocking a passkey. Interactive in the HTML edition.
- **Figure 9.2** — Threshold trade-off with an illustrative model (impostor scores N(30, 8), genuine N(75, 8), presentation attacks N(58, 10)). Interactive in the HTML edition.
- **Figure 9.3** — Key storage locations and what device malware can do. Interactive in the HTML edition.
- **Figure 9.4** — Hardware key enrolment with attestation. The server stores the public key only after it has checked the attested properties.

### [Chapter 10 — Sessions, Cookies and Authentication State After Login](ch10.html)

- **Figure 10.0** — Where sessions, cookies and authentication state sit in the authentication architecture (CD-3).
- **Figure 10.1** — Sign-in through a backend-for-frontend. The BFF is a confidential OAuth client; the browser holds only a session cookie. Host names are illustrative.
- **Figure 10.2** — What each architecture concedes to four attacks. Interactive in the HTML edition.
- **Figure 10.3** — Device Bound Session Credentials, simplified. The registration header follows Chrome's DBSC documentation; in Chrome the refresh challenge is a 403 carrying `Secure-Session-Challenge`, answered with `Secure-Session-Response`; proof format omitted.

### [Chapter 11 — Identity Proofing, Enrollment and Recovery](ch11.html)

- **Figure 11.0** — Where identity proofing, enrollment and recovery sit in the authentication architecture (CD-3).
- **Figure 11.1** — Evidence combinations and the IAL they can reach (simplified from SP 800-63A-4). Interactive in the HTML edition.
- **Figure 11.2** — Remote unattended proofing with attack points (dashed). Each control box maps to an SP 800-63A-4 requirement.
- **Figure 11.3** — Recovery by what the user still holds, with Enterprise One policy additions. Interactive in the HTML edition.

### [Chapter 12 — SAML 2.0](ch12.html)

- **Figure 12.0** — Where SAML 2.0 sits in the federation trust architecture (CD-4).
- **Figure 12.1** — Anatomy of a SAML Response and a signature-wrapping attack. Interactive in the HTML edition.
- **Figure 12.2** — SP-initiated and IdP-initiated Web Browser SSO. Interactive in the HTML edition.
- **Figure 12.3** — SP-initiated Single Logout over the front channel. If any hop fails, the user may remain signed in elsewhere; the IdP reports PartialLogout.

### [Chapter 12A — Tokens and Assertions: JWT and the JOSE Family](ch12a.html)

- **Figure 12A.0** — Where JWTs and the JOSE family sit in the authentication architecture (CD-3).
- **Figure 12A.1** — JWT validation order at a resource server (Lab 38's `JwtValidator`). Steps C–F use only the header and local configuration; no claim is read before step G.
- **Figure 12A.2** — Issuing, validating and rotating at Enterprise One (C-03 → C-18 across TB-3). Publishing the next key before using it lets caches pick it up without failures; old keys remain published until every token they signed has expired.
- **Figure 12A.3** — The JWT attack catalogue against three validators. Interactive in the HTML edition.

### [Chapter 13 — OAuth 2.0 Architecture and Fundamentals](ch13.html)

- **Figure 13.0** — Where OAuth 2.0 sits in the authorization decision and enforcement architecture (CD-5).
- **Figure 13.1** — OAuth roles and channels at Enterprise One (AF-04): a protocol view of the components highlighted in Figure 13.0 (CD-5), which remains the architecture view. The browser is the front channel; the token request is a direct back channel; the gateway validates JWT access tokens with keys from the AS (Chapter 12A).
- **Figure 13.2** — OAuth grants: authorization code with PKCE, device authorization and client credentials. Interactive in the HTML edition.
- **Figure 13.3** — Refresh-token family lifecycle (Lab 05 implements rotation and reuse detection). Access tokens already issued stay valid until they expire, which is why their lifetime is short.

### [Chapter 14 — Modern OAuth 2.0 Security](ch14.html)

- **Figure 14.0** — Where modern OAuth security sits in the authentication architecture (CD-3).
- **Figure 14.1** — The hardened authorization code flow for Enterprise One's mobile app (AF-04, C-03 → C-18 across TB-1 and TB-3). Each artifact is bound: request to client (PAR), code to verifier (PKCE) and key (`dpop_jkt`), response to issuer (`iss`), tokens to key (`cnf.jkt`).
- **Figure 14.2** — OAuth attacks against three deployment profiles. Interactive in the HTML edition.

### [Chapter 15 — Advanced OAuth Capabilities](ch15.html)

- **Figure 15.0** — Where token exchange, RAR, introspection and identity chaining sit in the authorization architecture (CD-5).
- **Figure 15.1** — Revocation reaches resource servers that introspect immediately; resource servers that validate JWTs locally accept the token until it expires or a revocation signal arrives.
- **Figure 15.2** — Delegation by token exchange and cross-domain identity chaining. Interactive in the HTML edition.

### [Chapter 16 — OpenID Connect](ch16.html)

- **Figure 16.0** — Where OpenID Connect sits in the federation trust architecture (CD-4).
- **Figure 16.1** — OpenID Connect sign-in: authorization code flow, and the historical implicit flow. Interactive in the HTML edition.
- **Figure 16.2** — RP-initiated logout followed by back-channel logout at Enterprise One's customer OP (C-03). Unlike front-channel logout, delivery does not depend on the browser, but an unreachable RP still needs retries and a bounded session lifetime.

### [Chapter 17 — Enterprise Federation and Single Sign-On](ch17.html)

- **Figure 17.0** — Where enterprise federation and single sign-on sit in the federation trust architecture (CD-4).
- **Figure 17.1** — Brokered SP-initiated sign-in with protocol translation (AF-06; C-06 across TB-7). The application trusts one issuer; the broker carries the trust decisions about Acme.
- **Figure 17.2** — Bilateral, brokered and multilateral federation compared on six operational and security properties. Interactive in the HTML edition.

### [Chapter 18 — Legacy and Network Authentication Protocols](ch18.html)

- **Figure 18.0** — Where Kerberos, NTLM, LDAP and RADIUS sit in the Enterprise One ecosystem (CD-1).
- **Figure 18.1** — NTLM relay. The attacker never learns the password or hash; it forwards the challenge-response between victim and target. Binding the authentication to the session (signing, channel binding) defeats it; removing NTLM removes it.
- **Figure 18.2** — Kerberos exchanges and the attacks on them. Interactive in the HTML edition.

### [Chapter 19 — SCIM and Identity Provisioning](ch19.html)

- **Figure 19.0** — Where SCIM and provisioning sit in the human identity lifecycle (CD-2).
- **Figure 19.1** — Provisioning at Enterprise One (TB-2W): the data flows between the components highlighted in Figure 19.0 (CD-2), which remains the architecture view. Identities flow outward from HR through IGA and the IdP; reconciliation flows back; leaver events also travel as revocation signals.
- **Figure 19.2** — Joiner, mover and leaver as SCIM operations. Interactive in the HTML edition.

### [Chapter 20 — Advanced Federation and Financial-Grade Identity](ch20.html)

- **Figure 20.0** — Where OpenID Federation, FAPI 2.0 and CIBA sit in the federation trust architecture (CD-4).
- **Figure 20.1** — Trust chain resolution and metadata policy in OpenID Federation. Interactive in the HTML edition.
- **Figure 20.2** — CIBA in poll mode for a call-centre-initiated payment (C-03; AF-05). The binding message and RAR tie the approval on the customer's device to this transaction.

### [Chapter 21 — Authorization Fundamentals](ch21.html)

- **Figure 21.0** — Where authorization sits: the decision and enforcement architecture (CD-5).
- **Figure 21.1** — The policy lifecycle (top) and the entitlement lifecycle (bottom) meet at the decision point. Decision logs feed both policy improvement and access reviews.
- **Figure 21.2** — Six Enterprise One authorization questions answered by access control lists, RBAC, ABAC, ReBAC and the combined design. Interactive in the HTML edition.

### [Chapter 22 — Role-Based Access Control](ch22.html)

- **Figure 22.0** — Where role-based access control sits in the human identity lifecycle (CD-2).
- **Figure 22.1** — The payments-operations role hierarchy of Lab 10 (arrows point from senior to junior role; seniors inherit). Dotted lines are separation-of-duty constraints: approver and auditor may never be assigned together (SSD, which also catches supervisors through inheritance); initiator and approver may be held together but not activated in one session (DSD).
- **Figure 22.2** — Separation-of-duty controls compared: none, static (SSD), dynamic (DSD), and DSD plus object-level checks at the PDP. Interactive in the HTML edition.

### [Chapter 23 — Attribute-Based Access Control](ch23.html)

- **Figure 23.0** — Where attribute-based access control sits in the authorization architecture (CD-5).
- **Figure 23.1** — ABAC at Enterprise One: the attribute flows between the components highlighted in Figure 23.0 (CD-5), which remains the architecture view. Policies come from the PAP; attributes come from their authorities through PIPs, or arrive in validated tokens. The PEP supplies identifiers, not trusted resource attributes.
- **Figure 23.2** — ABAC evaluation of a payment approval: attributes from authorities, a deny with a step-up obligation, and the permit after step-up; second mode shows forged and stale attributes. Interactive in the HTML edition.

### [Chapter 24 — Relationship-Based Access Control](ch24.html)

- **Figure 24.0** — Where relationship-based access control sits in the authorization architecture (CD-5).
- **Figure 24.1** — Lab 12's relationship graph. Ravi reaches the statement through his household; Mei through a time-bound delegation; Kim reaches the contract through its parent folder, on which she is a viewer, but not the folder above that.
- **Figure 24.2** — Evaluating `check(user:ravi, can_view, statement:s-2026-10)` by graph traversal, and the adviser's expired grant. Interactive in the HTML edition.

### [Chapter 25 — Policy-Based Authorization](ch25.html)

- **Figure 25.0** — Where policy-based authorization sits in the authorization architecture (CD-5).
- **Figure 25.1** — Enterprise One's policy pipeline (C-14 to C-15): reviewed changes are tested, signed, evaluated in shadow, rolled out by canary, and every decision records the bundle revision.
- **Figure 25.2** — Six conflicting-rule situations under four combining approaches. Interactive in the HTML edition.

### [Chapter 26 — Modern Authorization Engines](ch26.html)

- **Figure 26.0** — Where authorization engines sit in the decision and enforcement architecture (CD-5).
- **Figure 26.1** — Engine families against six requirements: attribute rules, large relationship graphs, analysability, non-authorization policy, standard PEP interface, and in-process latency. Interactive in the HTML edition.

### [Chapter 27 — Authorization Architecture and Enforcement](ch27.html)

- **Figure 27.0** — Where authorization architecture and enforcement sit: the full decision and enforcement architecture (CD-5).
- **Figure 27.1** — Layered enforcement for a customer API call. Outer layers reject cheaply what they can; the object-level decision is made in the service with the PDP; the data layer limits bulk access. Every layer emits decision telemetry.
- **Figure 27.2** — A request through PEP, PDP, PIP and decision log in Lab 15, and the PEP's behaviour when the PDP is unreachable. Interactive in the HTML edition.

### [Chapter 28 — Advanced Authorization and Delegation](ch28.html)

- **Figure 28.0** — Where advanced authorization and delegation sit in the authorization architecture (CD-5).
- **Figure 28.1** — Delegated access from consent to revocation. The grant carries its consent identifier and expiry; withdrawal deletes the tuple, records the withdrawal, and signals the adviser portal through the Shared Signals hub (a privately defined event type: CAEP 1.0 has none for withdrawn grants) to drop cached decisions.
- **Figure 28.2** — Standing role, JIT elevation, capability token and consented delegation compared on leakage, emergency revocation, audit, least privilege, offline verification and forgotten grants. Interactive in the HTML edition.

### [Chapter 29 — Non-Human Identity Engineering](ch29.html)

- **Figure 29.0** — Where non-human identity governance sits: every issuer and holder of machine credentials (CD-6).
- **Figure 29.1** — The non-human identity lifecycle at Enterprise One. Creation and retirement are bound to the systems that create and delete the workload (LF-06, LF-07, LF-10); reviews feed back into authorization; owner changes trigger a review rather than orphaning the identity.
- **Figure 29.2** — Credential designs for non-human identities against six NHI incidents. Interactive in the HTML edition.

### [Chapter 30 — Service-to-Service Authentication and Authorization](ch30.html)

- **Figure 30.0** — Where service-to-service authentication sits in the machine identity architecture (CD-6).
- **Figure 30.1** — A payment through gateway, payments-api and ledger with SVID mTLS at each hop and a transaction token carrying subject and context (AF-12, AZ-06, TB-4).
- **Figure 30.2** — Lab 23's call chain and four attacks: a valid but unauthorized peer, a forwarded user token, a tampered transaction context and an authentic but over-limit amount. Interactive in the HTML edition.

### [Chapter 31 — PKI, X.509 and Mutual TLS](ch31.html)

- **Figure 31.0** — Where PKI, X.509 and mutual TLS sit in the machine identity architecture (CD-6).
- **Figure 31.1** — Enterprise One's private PKI: an offline root in the HSM (TB-9), constrained issuing CAs per purpose, and short-lived leaves. SPIRE uses the services issuing CA as its upstream authority, so that CA allows two further CA levels — the root SPIRE server and the nested cluster servers (Chapter 32).
- **Figure 31.2** — Certificate validation steps against seven test certificates from Lab 20, showing where each failure is caught. Interactive in the HTML edition.
- **Figure 31.3** — TLS 1.3 mutual authentication. The server's CertificateRequest invites the client certificate; each side proves key possession with CertificateVerify over the handshake transcript; authorization follows authentication.

### [Chapter 31A — Device Identity, Attestation and Network Access](ch31a.html)

- **Figure 31A.0** — Where device identity, attestation and network access sit in the machine identity architecture (CD-6).
- **Figure 31A.1** — Attested enrollment of a TPM-backed device certificate and 802.1X EAP-TLS admission (AF-08, LF-11). The verifier, the CA and the RADIUS server are separate relying parties of the device's identity.
- **Figure 31A.2** — Attested enrollment in Lab 36 and the forgeries it rejects. Interactive in the HTML edition.

### [Chapter 32 — SPIFFE and SPIRE](ch32.html)

- **Figure 32.0** — Where SPIFFE and SPIRE sit in the machine identity architecture (CD-6).
- **Figure 32.1** — Enterprise One's SPIRE deployment: one production trust domain with a root server pair and nested servers per cluster, an upstream authority in key custody, agents per node, registration entries from the service catalogue, and a separate non-production trust domain (ADR-003).
- **Figure 32.2** — Node attestation, registration, workload attestation, SVID issuance, rotation and federation in Lab 21, and four attacks. Interactive in the HTML edition.

### [Chapter 33 — Cloud Workload Identity](ch33.html)

- **Figure 33.0** — Where cloud workload identity sits in the machine identity architecture (CD-6).
- **Figure 33.1** — EKS Pod Identity (AF-10): the EKS Auth service vouches for the pod and tags the session; IRSA, noted at the end, has the pod present its own token to STS. TB-4 to TB-5.
- **Figure 33.2** — Four trust-policy configurations against six requesters, as evaluated by Lab 22. Interactive in the HTML edition.

### [Chapter 34 — Machine-to-Machine OAuth](ch34.html)

- **Figure 34.0** — Where machine-to-machine OAuth sits in the machine identity architecture (CD-6).
- **Figure 34.1** — Partner M2M access (AF-13, TB-7): mTLS client authentication at the AS, an opaque certificate-bound token, and introspection with binding enforcement at the gateway.
- **Figure 34.2** — Client authentication methods against six machine-to-machine threats. Interactive in the HTML edition.

### [Chapter 35 — Secrets and Credential Lifecycle Management](ch35.html)

- **Figure 35.0** — Where secrets and credential lifecycle management sit in the machine identity architecture (CD-6).
- **Figure 35.1** — Secrets and keys at Enterprise One: key custody in HSM and KMS (TB-9), secret stores encrypted under KMS, distribution to pods through ESO or direct leases, certificates from cert-manager, CI/CD without stored cloud keys, and scanning feeding the SIEM.
- **Figure 35.2** — Staged rotation of a database credential with alternating users, and the outage window of single-user rotation. Interactive in the HTML edition.

### [Chapter 36 — Service Mesh Identity and Security](ch36.html)

- **Figure 36.0** — Where service mesh identity and security sit in the authorization architecture (CD-5).
- **Figure 36.1** — Enterprise One's Istio mesh (C-21): istiod configures sidecars, ztunnel and waypoints from the policy repository; SPIRE agents deliver X.509-SVIDs over SDS (ADR-003); every hop is mTLS with authorization at the receiving proxy (AZ-06, TB-4).
- **Figure 36.2** — A request through sidecar proxies with STRICT mTLS and authorization, and five misconfigurations. Interactive in the HTML edition.

### [Chapter 37 — Zero Trust Principles](ch37.html)

- **Figure 37.0** — Where Zero Trust principles sit: the whole Zero Trust reference architecture (CD-7).
- **Figure 37.1** — One decision at the edge versus a decision at every resource. In the perimeter model everything behind the VPN is reachable; in Zero Trust each resource has its own enforcement point fed by a policy engine, and edge filtering remains in front.
- **Figure 37.2** — Enterprise One against the CISA Zero Trust Maturity Model 2.0 (five pillars, three cross-cutting capabilities, four stages). Interactive in the HTML edition; the stage descriptions are the book's illustration.

### [Chapter 38 — NIST Zero Trust and BeyondCorp](ch38.html)

- **Figure 38.0** — Where the NIST SP 800-207 logical components sit in the Zero Trust reference architecture (CD-7).
- **Figure 38.2** — SP 800-207 components in action: a grant, then re-evaluation and revocation. Interactive in the HTML edition.

### [Chapter 39 — Zero Trust Networking and Microsegmentation](ch39.html)

- **Figure 39.0** — Where Zero Trust networking and microsegmentation sit in the Zero Trust reference architecture (CD-7).
- **Figure 39.1** — The layers on one path: edge filtering, the identity-aware proxy (north-south), then network policy and mesh identity policy inside the cluster (east-west). Each layer narrows; the proxy and the mesh decide.
- **Figure 39.2** — Four network access architectures against six situations. Interactive in the HTML edition.

### [Chapter 40 — Continuous Authentication and Authorization](ch40.html)

- **Figure 40.0** — Where continuous authentication and authorization sit in the Zero Trust reference architecture (CD-7).
- **Figure 40.1** — Step-up after re-evaluation: the risk engine's medium-risk signal makes the resource ask the policy again; the RFC 9470 challenge tells the client exactly what the authorization server must provide.
- **Figure 40.2** — Continuous evaluation in a live session: a device falls out of compliance, then risk rises. Interactive in the HTML edition.

### [Chapter 40A — Shared Signals: SSF, CAEP and RISC](ch40a.html)

- **Figure 40A.0** — Where the Shared Signals Framework sits in the human identity lifecycle (CD-2).
- **Figure 40A.1** — Stream setup: discovery, keys, creation, subjects and a verification round trip. The receiver checks that the metadata's issuer is the one it asked for, and that the verification event echoes its state.
- **Figure 40A.2** — Delivering a CAEP event over SSF: push, poll, and five attacks. Interactive in the HTML edition.

### [Chapter 41 — Identity Lifecycle Management](ch41.html)

- **Figure 41.0** — Where identity lifecycle management sits in the human identity lifecycle (CD-2).
- **Figure 41.1** — Workforce identity states at Enterprise One. Each transition is driven by an HR event; the mover loop recomputes access; rehire before purge reactivates the same identity with birthright only.
- **Figure 41.2** — Joiner, mover, leave and leaver: the access deltas at each lifecycle event. Interactive in the HTML edition.

### [Chapter 42 — Identity Governance and Administration](ch42.html)

- **Figure 42.0** — Where identity governance and administration sits in the human identity lifecycle (CD-2).
- **Figure 42.1** — The life of a requested entitlement: eligibility and SoD before approval, approvals by sensitivity, provisioning, then review or expiry. Timeouts and missing decisions end in refusal or revocation.
- **Figure 42.2** — Three governance designs against six findings. Interactive in the HTML edition.

### [Chapter 43 — Privileged Access Management](ch43.html)

- **Figure 43.0** — Where privileged access management sits in the enterprise identity platform (CD-8).
- **Figure 43.2** — Just-in-time elevation through PAM: normal, emergency activation and five attacks. Interactive in the HTML edition.

### [Chapter 44 — Directory Services and Enterprise Identity](ch44.html)

- **Figure 44.0** — Where directory services sit in the enterprise identity platform (CD-8).
- **Figure 44.1** — Hybrid identity at Enterprise One: IGA provisions AD only where AD is needed; synchronisation flows one way into Entra ID, scoped and with password hash synchronisation; cloud administrators are cloud-only; PAM administers both.
- **Figure 44.2** — Directory designs against six attack paths. Interactive in the HTML edition.

### [Chapter 45 — API Authentication and Authorization](ch45.html)

- **Figure 45.0** — Where API authentication and authorization sit in the authorization architecture (CD-5).
- **Figure 45.1** — An API request through gateway and service: permit, BOLA attempt and wrong-audience replay. Interactive in the HTML edition.
- **Figure 45.2** — Gateway-only, gateway plus service decisions, and the full design against six API failures. Interactive in the HTML edition.

### [Chapter 46 — Browser, Mobile, SPA and BFF Security](ch46.html)

- **Figure 46.0** — Where browser and mobile client security sits in the authentication architecture (CD-3).
- **Figure 46.1** — BFF login with PAR, PKCE and RFC 9207, and API calls through the BFF (C-03, C-18, TB-1, TB-3).
- **Figure 46.2** — Three client designs against six client-side attacks. Interactive in the HTML edition.

### [Chapter 47 — Distributed Systems and Multi-Cloud Identity](ch47.html)

- **Figure 47.0** — Where distributed and multi-cloud identity sits in the enterprise identity ecosystem (CD-1).
- **Figure 47.1** — Identity across hops: Txn-Tokens inside the trust domain, identity chaining to a partner, workload federation to another cloud. Interactive in the HTML edition.
- **Figure 47.2** — Four identity-propagation designs against six distributed failures. Interactive in the HTML edition.

### [Chapter 48 — Multi-Tenant Identity and B2B Security](ch48.html)

- **Figure 48.0** — Where multi-tenant identity and B2B security sit in the federation trust architecture (CD-4).
- **Figure 48.1** — Tenant resolution, token validation and tenant-scoped authorization: partner sign-in, an any-tenant token, and time-boxed support access. Interactive in the HTML edition.

### [Chapter 49 — Decentralized Identity and DID](ch49.html)

- **Figure 49.0** — Where decentralized identifiers sit in the federation trust architecture (CD-4).
- **Figure 49.1** — The trust triangle: what a DID resolves, and what governance must still decide. Interactive in the HTML edition.

### [Chapter 50 — Verifiable Credentials and Digital Identity Wallets](ch50.html)

- **Figure 50.0** — Where verifiable credentials and wallets sit in the federation trust architecture (CD-4).
- **Figure 50.1** — OpenID4VP presentation of a PID and OpenID4VCI issuance of Enterprise One's credential (C-36, C-26, AF-18).
- **Figure 50.2** — Credential lifecycle: issuance with proof of possession, selective presentation with key binding, revocation through a status list. Interactive in the HTML edition.

### [Chapter 51 — Privacy-Preserving Identity](ch51.html)

- **Figure 51.0** — Where privacy-preserving identity sits in the authentication architecture (CD-3).
- **Figure 51.1** — Three identity designs against six privacy risks. Interactive in the HTML edition.

### [Chapter 52 — AI Agent Identity and Autonomous Authorization](ch52.html)

- **Figure 52.0** — Where AI agent identity sits in the enterprise identity ecosystem (CD-1).
- **Figure 52.1** — Agent delegation chain: user → agent → tool → API with actor claims, consent, approval and revocation. Interactive in the HTML edition.
- **Figure 52.2** — Service account, user impersonation and delegation with actor claims against six situations. Interactive in the HTML edition.

### [Chapter 52A — Agent Protocol Security: MCP, Agent-to-Agent Trust and Enterprise-Managed Authorization](ch52a.html)

- **Figure 52A.0** — Where MCP and agent protocol security sit in the authorization architecture (CD-5).
- **Figure 52A.1** — MCP authorization through Enterprise One's gateway: RFC 9728 discovery, CIMD, PKCE with resource and RFC 9207, audience-bound token (C-34, C-01, C-17, AF-17).
- **Figure 52A.2** — MCP authorization with attack toggles. Interactive in the HTML edition.

### [Chapter 53 — Identity Threat Detection and Response](ch53.html)

- **Figure 53.0** — Where identity threat detection and response sits in the enterprise identity platform (CD-8).
- **Figure 53.1** — The Halyard incident through the detections: found, per-IP thresholds, no partner context. Interactive in the HTML edition.
- **Figure 53.2** — What each detection approach sees in the Halyard incident. Interactive in the HTML edition.

### [Chapter 54 — Identity Attacks and Exploitation Techniques](ch54.html)

- **Figure 54.0** — Where identity attacks enter Enterprise One (CD-9).
- **Figure 54.1** — Ten identity attacks against three Enterprise One configurations (Lab 43). Interactive in the HTML edition.
- **Figure 54.2** — Golden SAML-style forgery: a genuine signature on an assertion the IdP never issued. Interactive in the HTML edition.

### [Chapter 55 — Identity Security Monitoring and Audit](ch55.html)

- **Figure 55.0** — Where identity monitoring and audit evidence sit in the enterprise identity platform (CD-8).
- **Figure 55.1** — From raw identity log to audit evidence: normal, tampering, a silent source. Interactive in the HTML edition.
- **Figure 55.2** — An evidence request: query, chain and seal verification, independent recomputation, and the failure path.

### [Chapter 56 — Identity Incident Response and Recovery](ch56.html)

- **Figure 56.0** — Where identity incident response acts on the attack surface (CD-9).
- **Figure 56.1** — Recovering from a partner IdP signing-key compromise: right order, trust restored too early, rotated once. Interactive in the HTML edition.
- **Figure 56.2** — How long a stolen signing key keeps working after rotation (Lab 45). Interactive in the HTML edition.

### [Chapter 57 — Building an Enterprise Identity Platform](ch57.html)

- **Figure 57.0** — The enterprise identity platform assembled: every capability layer of Enterprise One (CD-8).
- **Figure 57.1** — Build, buy or adopt cloud-native: Enterprise One's capability decisions. Interactive in the HTML edition.
- **Figure 57.2** — Onboarding an API onto the identity platform: the paved road and the side road. Interactive in the HTML edition.

### [Chapter 58 — Cloud Identity Architecture](ch58.html)

- **Figure 58.0** — Where cloud identity sits in the machine identity architecture (CD-6).
- **Figure 58.1** — One workload, three clouds: federation instead of secrets, with two failure modes. Interactive in the HTML edition.

### [Chapter 59 — Kubernetes and Cloud-Native Identity Reference Architecture](ch59.html)

- **Figure 59.0** — Where the Kubernetes identity reference architecture sits in the machine identity architecture (CD-6).
- **Figure 59.1** — A deployment and a request through the Kubernetes identity reference architecture. Interactive in the HTML edition.
- **Figure 59.2** — A CI deployment and the pod's first credentials: authentication, RBAC, admission, projected token, SVID and Pod Identity, with the admission refusal.

### [Chapter 60 — Identity Platform Operations, Migration and Resilience](ch60.html)

- **Figure 60.0** — Where identity platform operations, migration and resilience act on the enterprise identity platform (CD-8).
- **Figure 60.1** — Migrating Halden from AD FS to C-01: waves with gates, and a rollback. Interactive in the HTML edition.
- **Figure 60.2** — Customer IdP (C-03) designs against five failures (Lab 45). Interactive in the HTML edition.

### [Chapter 60A — Post-Quantum Migration for Identity Infrastructure](ch60a.html)

- **Figure 60A.0** — Where post-quantum migration touches the enterprise identity platform (CD-8).
- **Figure 60A.1** — Hybrid key agreement in TLS 1.3: the handshake, a downgrade, and harvest-now-decrypt-later. Interactive in the HTML edition.
- **Figure 60A.2** — Enterprise One's cryptographic inventory, classified and placed in waves (Lab 41). Interactive in the HTML edition.

### [Chapter 61 — Identity Standards and Regulatory Frameworks](ch61.html)

- **Figure 61.0** — Where standards and regulation bind the enterprise identity ecosystem (CD-1).
- **Figure 61.1** — The identity standards map, status as of 24 November 2026. Interactive in the HTML edition (filter by body).
- **Figure 61.2** — Requirement themes mapped onto Enterprise One controls, by framework. Interactive in the HTML edition (choose a framework).
- **Figure 61.3** — A regulatory change through Enterprise One: from the agreed PSR text to audited evidence (steps after 24 November 2026 are illustrative).

### [Chapter 62 — Enterprise Identity Governance and Architecture Maturity](ch62.html)

- **Figure 62.0** — Where identity governance, ownership and maturity measurement act on the enterprise identity platform (CD-8).
- **Figure 62.1** — Enterprise One's self-assessment against the book's identity architecture maturity model: November 2026 and target end-2028. Interactive in the HTML edition.
- **Figure 62.2** — The ARB triage decision tree: which changes need a design note and an ADR.

### [Chapter 63 — Future of Authentication and Authorization](ch63.html)

- **Figure 63.0** — Where the emerging standards and threats of the next five years touch the enterprise identity ecosystem (CD-1).
- **Figure 63.1** — The horizon board: what is standardised, drafted or speculative, by topic (November 2026). Interactive in the HTML edition (filter by topic).
- **Figure 63.2** — A deepfake-assisted recovery attempt: wallet route, injection detected, and detector missed. Interactive in the HTML edition.

### [Chapter 64 — The Complete Enterprise Identity Blueprint](ch64.html)

- **Figure 64.0** — The complete Enterprise One identity blueprint on the platform view: every capability highlighted (CD-8).
- **Figure 64.1** — The blueprint explorer: the ten flagship scenarios traced across the capability layers of the final architecture. Interactive in the HTML edition.
- **Figure 64.2** — The roadmap by maturity dimension: what each phase completes. Interactive in the HTML edition (choose a phase).
