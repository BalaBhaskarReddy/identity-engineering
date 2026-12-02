---
chapter: "20"
title: "Advanced Federation and Financial-Grade Identity"
part: "III"
status: COMPLETE
version: 0.2.3
standards_checked: 2026-11-21
depth: Focused
omitted_template_sections:
  - "OpenID Federation for wallets and verifiable credentials: Chapter 50"
  - "Regulatory requirements (PSD2/PSD3, open-banking rules) in depth: Chapter 61"
  - "FAPI conformance testing in practice: Appendix F"
  - "Production scaling of federation infrastructure: Chapter 57"
enterprise_one_elements: [C-03, C-06, C-07, C-17, C-26, TB-7, TB-9, AF-05, AF-13, C-08, C-15, C-18, C-38, C-29, AF-06, AZ-11]
labs: ["31"]
code: [labs/lab-31-openid-federation/src/federation_lab.py]
independent_review: "passed 2026-11-21"
structure: ten-part
editorial_rules: 2026-11-23
revision_note: "0.2.0 retrofits the editorial rules of 2026-11-23 (Section 20.2.1 Where this sits with Figure 20.0 (CD-4); new Section 20.5.3 walkthrough of a call-centre payment approved through CIBA with a social-engineering failure branch; Section 20.7.3 When not to use it; Foundations subsections renumbered; 0.1.1 archived in archive/ch20-v0.1.1-rules/)"
---

# Chapter 20 — Advanced Federation and Financial-Grade Identity

## Chapter overview

Two problems remain at the edge of Part III. The first is **trust at scale**: bilateral metadata exchange and signed aggregates (Chapter 17) do not scale to ecosystems of thousands of banks, fintechs, universities or wallet providers that must discover and trust each other dynamically, with policy set by a federation operator. **OpenID Federation** answers it with signed, hierarchical statements that a relying party resolves into a **trust chain** to an anchor it trusts. The second is **assurance for high-value APIs**: open banking, payments and health data need more than a good OAuth profile — they need a fixed, formally analysed profile with conformance tests. **FAPI 2.0** provides it, and **CIBA** adds decoupled authentication, in which the user approves on a different device from the one that started the transaction.

This chapter explains OpenID Federation's entity statements, trust chains, metadata policy and trust marks, the difference between versions 1.0 and 1.1, the FAPI 2.0 Security Profile, Attacker Model and Message Signing, CIBA, and how they combine into high-assurance federation. Lab 31 implements trust-chain resolution with metadata policy and trust marks.

## Learning objectives

After studying this chapter you will be able to:

1. Explain entity configurations, subordinate statements and trust chains, and validate a chain.
2. Apply OpenID Federation metadata policy and explain how it lets an operator enforce a profile.
3. Explain trust marks and who may issue them.
4. Summarise the FAPI 2.0 Security Profile, Attacker Model and Message Signing, and their status.
5. Trace a CIBA flow in poll, ping and push modes and identify its risks.
6. Design high-assurance federation for a financial ecosystem.

## 20.1 Why

### 20.1.1 Historical background

Multilateral SAML federations solved trust at scale for research and education with signed metadata aggregates, but aggregates grow large, update slowly and express policy poorly (Chapter 17). OpenID Federation started as a draft in the OpenID Connect working group in 2016 and became **OpenID Federation 1.0**, an OpenID Final Specification, after a vote in February 2026; **OpenID Federation 1.1** followed in 2026, carrying over the protocol-independent functionality of 1.0 without adding features, while OpenID Connect and OAuth-specific material moved to **OpenID Federation for OpenID Connect 1.1**. It is used in research-and-education pilots and national ecosystems, and wallet ecosystems are adopting it for issuer and verifier trust (Chapter 50).

Open banking produced the first financial-grade profile: **FAPI 1.0** Baseline and Advanced became Final in March 2021. Formal analysis of FAPI found attacks that shaped later work [Fett2019FAPI]. **FAPI 2.0** was redesigned around an explicit attacker model: the **Security Profile** and **Attacker Model** became Final in February 2025, and **FAPI 2.0 Message Signing** was approved as Final in September 2025. **CIBA** (Client-Initiated Backchannel Authentication Core 1.0) became Final in September 2021.

### 20.1.2 Problems being solved

- **Dynamic trust among thousands of parties** without pairwise configuration or giant aggregates.
- **Operator-enforced policy**: the federation, not each member, says which algorithms, grants and authentication methods are allowed.
- **Verifiable certifications**: "this provider passed FAPI conformance" or "is a licensed payment institution" as machine-checkable statements.
- **A tested security profile** for APIs that move money or sensitive data.
- **Decoupled approval**: a call-centre agent, a point-of-sale terminal or an agent starts a transaction; the customer approves on their own phone.

## 20.2 Foundations

### 20.2.1 Where this sits

<!-- html-figure: ch20-where -->
<!-- static-only -->
![Figure 20.0 — Where OpenID Federation, FAPI 2.0 and CIBA sit in the federation trust architecture (CD-4)](../../diagrams/canonical/CD-4.svg)

Highlighted in the interactive edition: Federation trust anchor; Partner IdP; Partner user; Federation broker (C-06); Customer IdP / OP (C-03); HSM / KMS (C-26); Partner portals; Customer; Customer apps.
<!-- /static-only -->

*Figure 20.0 — Where OpenID Federation, FAPI 2.0 and CIBA sit in the federation trust architecture (CD-4).*

Figure 20.0 highlights two extensions of the federation architecture for a regulated ecosystem. At the top, a **federation trust anchor** — the national financial federation, with Enterprise One's banking association as intermediate — replaces pairwise metadata exchange: partner IdPs and OPs, and Enterprise One itself as a leaf, publish signed Entity Configurations, and the federation broker C-06 resolves trust chains to decide whom to trust and with what metadata policy (AF-06; TB-7). Federation entity keys are held in HSM/KMS C-26, separate from token-signing keys (Chapter 4A). On the customer side, the customer authorization server C-03 runs the FAPI 2.0 Security Profile for confidential open-finance clients — a fixed selection of Chapter 14's mechanisms (PAR, PKCE, asymmetric client authentication, sender-constrained tokens, `iss`) — and acts as the CIBA OpenID Provider when a call-centre agent initiates a payment that the customer approves on her phone (AF-05). Partner systems reach Enterprise One's APIs through the M2M authorization server C-07 under the same profile (AF-13, Chapter 34). Upstream are Chapters 16–17 (OIDC and brokering); the payment decision itself is AZ-11 (Chapters 15, 27).

### 20.2.2 Before you read

- **Chapter 12A** — JWS and explicit typing; every federation statement is a typed JWT.
- **Chapter 14** — PAR, PKCE, DPoP, mTLS, `private_key_jwt`, RFC 9207: FAPI 2.0 is a fixed selection of them.
- **Chapter 17** — federation topologies and trust establishment.

### 20.2.3 Key terms

| Term | Meaning |
|---|---|
| Entity | A federation participant identified by an HTTPS URL (entity identifier) |
| Entity Configuration | An entity's self-signed statement about itself at `/.well-known/openid-federation` |
| Subordinate Statement | A superior's signed statement about a subordinate: its keys, metadata policy, constraints |
| Trust Anchor (TA) | An entity whose keys a relying party has obtained out of band and trusts |
| Intermediate | An entity between a trust anchor and leaves |
| Trust chain | Sequence of statements from a leaf's configuration to a trust anchor's configuration |
| Metadata policy | Operator rules that constrain or set subordinate metadata |
| Trust mark | A signed statement that an entity meets some criteria, from an authorised issuer |
| FAPI 2.0 | OpenID Foundation financial-grade API security profiles |
| CIBA | Client-Initiated Backchannel Authentication: decoupled authentication flow |

*Table 20.1 — Key terms — Advanced Federation and Financial-Grade Identity.*

## 20.3 Mental models

### 20.3.1 Trust is a path, not a list

A relying party does not keep a list of every trusted provider. It keeps a few trust anchors and accepts any entity that can show a valid path of signed statements to one of them.

**Rule:** trust an entity only through a chain you validated yourself, ending at an anchor you configured out of band.

### 20.3.2 The superior vouches for the subordinate's keys

An entity's own configuration says what keys it has; only its superior's statement makes those keys trusted. A hijacked web server can publish any configuration, but cannot obtain the superior's signature.

**Rule:** verify every entity's statements with the keys its superior vouched for, never with the keys it asserts about itself.

### 20.3.3 Policy flows down, and can only narrow

Each level of the hierarchy can constrain the metadata of those below; conflicts make the chain invalid.

**Rule:** apply the merged policy of the whole chain to the leaf's metadata before using any of it.

### 20.3.4 A profile is only as strong as its weakest optional feature

FAPI's value is that it removes options: every party implements the same secure subset and proves it with conformance tests.

**Rule:** for high-value APIs, adopt a fixed profile and test conformance, rather than assembling options yourself.

## 20.4 Mechanics

### 20.4.1 Entity statements

Every OpenID Federation statement is a JWT with `typ: entity-statement+jwt`; statements with another `typ` must be rejected. Required claims are `iss`, `sub`, `iat`, `exp` and, in almost all cases, `jwks`. An **Entity Configuration** has `iss` = `sub` = the entity identifier, is signed with one of its own keys and may carry `metadata` (per entity type, for example `openid_provider`, `openid_relying_party`, `oauth_authorization_server`, `federation_entity`), `authority_hints` (its superiors' identifiers; absent for trust anchors), `trust_marks` and, from trust anchors, `trust_mark_issuers` and `trust_mark_owners`. A **Subordinate Statement** is issued by a superior about a subordinate (`iss` ≠ `sub`) and carries the subordinate's `jwks`, optional `metadata_policy`, `metadata_policy_crit`, `constraints` and `source_endpoint`. Superiors publish subordinate statements at their `federation_fetch_endpoint`; other endpoints include `federation_list_endpoint`, `federation_resolve_endpoint`, trust-mark status, list and issuance endpoints, and `federation_historical_keys_endpoint`.

### 20.4.2 Trust chains and their validation

To trust an entity, a resolver fetches its Entity Configuration, follows `authority_hints` upward, fetching each superior's configuration and the superior's subordinate statement about the entity below, until it reaches a configured trust anchor. The chain runs from the leaf's configuration through the subordinate statements to the trust anchor's configuration. Validation checks each adjacent pair — `iss` of one statement equals `sub` of the next — and that each statement is signed with a key in the `jwks` of the next statement; the trust anchor's configuration is self-signed and verified with keys obtained out of band. Per statement: explicit `typ`, no `none` algorithm, `kid` matching a vouched-for key, signature, `sub`, `iat`/`exp`, and `crit` handling. **Constraints** in subordinate statements limit what lies below: `max_path_length` (number of intermediates), `naming_constraints` (`permitted` and `excluded` names) and `allowed_entity_types` (OpenID Federation 1.1 §6.2). Listing 20.1 is Lab 31's resolver.

*Listing 20.1 — Trust chain validation and policy application (excerpt of `labs/lab-31-openid-federation/src/federation_lab.py`; Python 3.13; teaching code)*

```python
def resolve(self, leaf_id: str, now) -> dict:
    """Build a chain leaf -> ... -> trust anchor, validate it bottom-up, apply metadata policy, return resolved metadata."""
    leaf_token, leaf = self._ec(leaf_id, now)
    chain = self._walk(leaf_id, leaf, now, [], set())
    if chain is None:
        raise FederationError("no valid trust chain to a configured trust anchor")
    # Validate from the trust anchor downwards: each subordinate statement is verified with the superior's keys;
    # the leaf's own configuration must be signed with a key its immediate superior vouched for.
    policies, path_len = [], len(chain) - 1
    for i, (sub_id, stmt_token, superior_id) in enumerate(reversed(chain)):
        sup_keys = self.anchors[superior_id] if superior_id in self.anchors else self._verified_keys[superior_id]
        st = verify_statement(stmt_token, sup_keys, now, expect_sub=sub_id)
        if st["iss"] != superior_id:
            raise FederationError("iss of subordinate statement is not the superior")
        max_len = st.get("constraints", {}).get("max_path_length")
        remaining = max(0, len(chain) - 2 - i)                 # intermediates between this subject and the leaf
        if max_len is not None and remaining > max_len:
            raise FederationError(f"max_path_length {max_len} exceeded")
        self._verified_keys[sub_id] = st["jwks"]
        policies.append(st.get("metadata_policy", {}))
    leaf_claims = verify_statement(leaf_token, self._verified_keys[leaf_id], now, expect_sub=leaf_id)
    merged = merge_policies(policies)
    metadata = apply_policy(leaf_claims.get("metadata", {}), merged)
    return {"metadata": metadata, "trust_anchor": chain[-1][2], "intermediates": path_len,
            "trust_marks": self._trust_marks(leaf_claims, chain[-1][2], now)}
```

▲ **Attack points.** Verifying a leaf's configuration with its own `jwks` lets anyone who controls the leaf's web server (or DNS) inject keys; the leaf must be verified with the keys its superior vouched for. Following `authority_hints` without depth and loop limits lets a malicious entity exhaust the resolver. Fetching URLs from statements exposes the resolver to server-side request forgery; resolvers restrict schemes and destinations.

### 20.4.3 Metadata policy

A subordinate statement's `metadata_policy` constrains the subordinate's metadata per entity type and parameter with operators `value`, `add`, `default`, `one_of`, `subset_of`, `superset_of` and `essential`; additional operators may be defined and are then listed in `metadata_policy_crit`. Policies are **merged** from the trust anchor down — `subset_of` lists intersect, `value` must agree, and conflicts invalidate the chain — and the merged policy is **applied** to the leaf's metadata. A financial federation can thereby force every OP to support only `private_key_jwt` and `tls_client_auth`, require PAR, and forbid the implicit grant, without trusting each member to configure itself correctly. Figure 20.1 animates resolution and policy.

### 20.4.4 Trust marks

A **trust mark** is a signed JWT (media type `application/trust-mark+jwt`) whose `trust_mark_type` claim names what it certifies — for example "passed FAPI 2.0 conformance" or "licensed payment institution in jurisdiction X" — with the required claims `iss`, `sub`, `trust_mark_type` and `iat`, and optional `exp` (a mark without it does not expire), `logo_uri`, `ref` and `delegation` (OpenID Federation 1.1 §7.1). Entities carry trust marks in their configuration; a relying party accepts a mark only if the trust anchor lists its issuer in `trust_mark_issuers` for that type, the mark is for this subject and unexpired, and, where the status endpoint is used, still active. Trust marks separate the authority that admits an entity from the authorities that certify properties of it.

### 20.4.5 OpenID Federation 1.0 and 1.1

**1.1** restructured the specification: the protocol-independent trust framework (statements, chains, policy, trust marks, endpoints) stays in OpenID Federation 1.1, without new functionality relative to 1.0, while protocol-specific material — entity types such as `openid_provider` and `openid_relying_party`, automatic and explicit client registration — moved to **OpenID Federation for OpenID Connect 1.1**. The split lets other protocols — wallets, verifiable credentials — use the trust framework without inheriting OIDC specifics. New deployments should implement 1.1 and the relevant protocol profile.

### 20.4.6 FAPI 2.0: Security Profile, Attacker Model, Message Signing

The **FAPI 2.0 Attacker Model** states which attackers the profile defends against — web attackers, network attackers, attackers who can read authorization requests or responses, steal tokens from logs, or operate malicious authorization servers or clients in multi-AS settings — and the security goals: authorization, authentication and session integrity. The **Security Profile** (Final, 22 February 2025) is a fixed selection of Chapter 14's mechanisms that, under that model, meets the goals (summarised from the Final text; consult it for the complete list):

| Area | FAPI 2.0 Security Profile (summary) |
|---|---|
| Authorization requests | PAR required (the AS rejects requests without it; `request_uri` lifetime under 600 seconds); authorization code flow only (`response_type=code`); PKCE with S256 |
| Clients | Confidential clients only — public clients are out of scope — authenticating with `private_key_jwt` or mTLS |
| Tokens | Sender-constrained access tokens: mTLS (RFC 8705) or DPoP (RFC 9449) |
| Responses | Issuer identification (RFC 9207 `iss`), checked by the client; authorization codes valid for at most 60 seconds |
| Refresh tokens | Refresh-token rotation not used except in extraordinary circumstances (tokens are already sender-constrained) |
| Cryptography | JWT algorithms PS256, ES256 or EdDSA (Ed25519), never `none`; RSA keys of at least 2048 bits; TLS 1.2 or later with BCP 195 cipher suites, HSTS on browser endpoints |

*Table 20.2 — FAPI 2.0: Security Profile, Attacker Model, Message Signing.*

**FAPI 2.0 Message Signing** adds non-repudiation where regulation needs it: signed authorization requests (JAR), signed authorization responses (JARM), signed introspection responses and HTTP message signatures for resource requests and responses. Conformance tests and certification exist for both documents. Enterprise One's profile in Chapter 14 is deliberately close to the Security Profile, which makes certification a configuration and testing exercise rather than a redesign.

### 20.4.7 CIBA and decoupled authentication

In **CIBA**, the client (a *consumption device*, such as a call-centre application or a payment terminal) asks the OP to authenticate a user who is not at that device. The client POSTs to the `backchannel_authentication_endpoint`, authenticated, with `scope=openid …`, a hint identifying the user (`login_hint`, `id_token_hint` or `login_hint_token`), an optional `binding_message` shown on both devices and optionally a `user_code`. The OP returns an `auth_req_id` and contacts the user's *authentication device* (their banking app) out of band. The request must carry exactly one of the three hints. Tokens are delivered in one of three modes, fixed at client registration: **poll** (the client polls the token endpoint with `grant_type=urn:openid:params:grant-type:ciba` and the `auth_req_id`), **ping** (the OP calls the client's notification endpoint, then the client fetches tokens) or **push** (the OP delivers tokens to the client's endpoint) (CIBA Core 1.0). In poll mode the client waits at least `interval` seconds (default 5) and slows down by at least 5 seconds on `slow_down`. Figure 20.2 shows poll mode.

▲ **Attack points.** CIBA starts from a hint, so anyone who knows a customer's identifier can trigger approval requests — a push-fatigue and social-engineering vector (Chapter 7). Defences: authenticate and authorize clients strictly, rate-limit per user, show a `binding_message` that names the transaction and the requester, require user verification on the authentication device, and bind approval to transaction details with RAR (Chapter 15).

## 20.5 End-to-end flows

### 20.5.1 Resolving a partner bank's OP through a federation

<!-- html-figure: ch20-trustchain -->
<!-- static-only -->
*Figure 20.1 — Trust chain resolution and metadata policy in OpenID Federation. Interactive in the HTML edition.*

| Step | Action | Result |
|---|---|---|
| 1 | RP fetches the partner OP's Entity Configuration | Claims, `authority_hints` = [intermediate] — not yet trusted |
| 2 | RP fetches the intermediate's configuration and its subordinate statement about the OP | OP's keys as vouched for by the intermediate; intermediate's policy |
| 3 | RP fetches the trust anchor's configuration and its statement about the intermediate | Intermediate's keys; anchor's policy and `max_path_length` |
| 4 | RP verifies the anchor's configuration with out-of-band keys, then each statement top-down | Valid chain |
| 5 | RP merges policies and applies them to the OP's metadata | Implicit grant and shared secrets removed; PAR required |
| 6 | RP checks trust marks against the anchor's `trust_mark_issuers` | FAPI 2.0 conformance mark accepted |
<!-- /static-only -->

### 20.5.2 Decoupled payment approval with CIBA

Enterprise One's call centre can initiate a payment for a customer who calls in; the customer approves it in the banking app (AF-05 variant).

```mermaid
sequenceDiagram
    autonumber
    participant CC as Call-centre app (CIBA client)
    participant OP as C-03 OpenID Provider
    participant App as Customer banking app
    participant API as Payments API
    CC->>OP: POST /bc-authorize (private_key_jwt, login_hint, binding_message, authorization_details)
    OP->>OP: authenticate client, rate-limit per customer
    OP-->>CC: auth_req_id, expires_in, interval
    OP->>App: push notification, approval request
    App->>App: show binding message and payment, passkey with user verification
    CC->>OP: POST /token grant_type ciba, auth_req_id
    OP-->>CC: 400 authorization_pending
    App->>OP: approve (signed with device key)
    CC->>OP: POST /token grant_type ciba, auth_req_id
    OP-->>CC: ID token + access token (DPoP-bound, RAR for this payment)
    CC->>API: POST /payments with DPoP
    API-->>CC: 201 Created
    Note over App,OP: a denial returns access_denied, expiry returns expired_token
```
<!-- html-figure: ch20-mmd-1 -->

*Figure 20.2 — CIBA in poll mode for a call-centre-initiated payment (C-03; AF-05). The binding message and RAR tie the approval on the customer's device to this transaction.*

### 20.5.3 A call-centre payment approved on the customer's phone: a complete walkthrough

Figure 20.2 in numbered steps, across every component it touches (flow AF-05, decision AZ-11). A customer phones the call centre to pay a supplier invoice of 4,800 EUR; the agent initiates the payment, and the customer approves it in her banking app.

1. **Agent and client.** The agent works in the call-centre application, a confidential CIBA client of the customer OpenID Provider C-03 registered for poll mode, authenticating with `private_key_jwt` (Chapter 14). The agent herself is signed in through the workforce IdP C-01; her identity travels in the application's own audit trail, not in the customer's token.
2. **Backchannel authentication request.** The application POSTs to C-03's `backchannel_authentication_endpoint` with `scope=openid`, a `login_hint` identifying the customer, a `binding_message` such as "CC-7Q4 pay 4,800 EUR to Nordwerk GmbH", and `authorization_details` of type `payment_initiation` with amount, currency and payee (RAR, Chapter 15).
3. **OP checks.** C-03 authenticates the client, checks that it may request `payment_initiation`, applies the per-customer rate limit, and returns `auth_req_id`, `expires_in` and `interval`.
4. **Out-of-band approval request.** C-03 sends a push notification to the customer's banking app — her *authentication device* — which fetches the pending request and shows the binding message and the payment details from the RAR object. The agent reads the same binding message to her on the phone.
5. **User verification.** The customer checks that the code and payee match what the agent said, approves, and verifies with her fingerprint; the app signs the approval with its hardware-bound key (Chapter 9, Section 9.5.2) and passkey user verification (AF-05).
6. **Polling.** Meanwhile the application polls C-03's token endpoint with `grant_type=urn:openid:params:grant-type:ciba` and the `auth_req_id`, no more often than `interval`; until the approval arrives it receives `authorization_pending`.
7. **Tokens.** After approval, C-03 returns an ID token and a DPoP-bound access token carrying the `authorization_details` of exactly this payment.
8. **Payment.** The application calls the payments API with the token and a DPoP proof. The API gateway C-18 validates token and proof (Chapter 14); the payments service introspects the token (Section 15.8.1), checks that the requested payment equals the RAR object, and asks the policy decision service C-15 for the AZ-11 decision; the payment executes.
9. **Records.** C-03 logs the CIBA request with client, agent reference, binding message and outcome; the app logs the approval; the payments service logs the execution against the RAR object; SIEM/ITDR C-29 joins them through the logging pipeline C-38, so a later dispute can show who initiated, who approved and what exactly was approved.

**Failure branch — the fraudster on the phone.** A fraudster who has bought the customer's personal details calls the call centre pretending to be her and asks for a payment to his own account. Steps 1–4 run: the request is real and the approval prompt arrives on the genuine customer's phone, unexpected. The design now depends on what the prompt shows. Because it shows the binding message and "pay 4,800 EUR to *the fraudster's payee*", and because she is not on a call with the bank, she denies; C-03 returns `access_denied` to the polling client, and the agent's screen shows the denial while the fraudster is still on the line — a strong fraud signal sent to C-29. Had the prompt said only "Approve request from Enterprise One?", a tired customer might have approved, exactly as in MFA fatigue (Chapter 7). A fraudster who instead triggers many requests to wear her down hits the per-customer rate limit at step 3. CIBA's security therefore rests on details outside the protocol's minimum: binding messages that name the transaction, RAR, user verification and rate limits (Section 20.4.7).

## 20.6 Failure modes

### 20.6.1 Operational failure modes

| Failure | Why it happens | Effect | Mitigation |
|---|---|---|---|
| Trust anchor key rollover | Anchor rotates keys; RPs hold old keys | Every chain fails | Publish next keys in advance; out-of-band distribution of anchor keys with overlap |
| Statement expiry | Subordinate statements not refreshed | Members drop out of the federation | Monitoring of statement lifetimes; automated re-issuance |
| Resolution latency | Deep chains, slow endpoints | Slow first contact | Cache chains until the earliest `exp`; resolve endpoints |
| Policy conflict | Intermediate policy contradicts anchor | Chains invalid for a whole branch | Policy testing in the operator's CI before publication |
| Trust-mark status endpoint down | Issuer outage | Marks cannot be checked | Cache with short TTL; decide fail-open or fail-closed per mark type |
| CIBA notification failure | Push service outage or app uninstalled | Approvals never arrive | Fallback channels; clear expiry; client-side retry with new request |
| FAPI conformance drift | Product upgrade changes defaults | Silent loss of a requirement | Conformance suite in CI; periodic recertification |

*Table 20.3 — Operational failure modes — Advanced Federation and Financial-Grade Identity.*

### 20.6.2 Common mistakes

- Verifying an entity with the keys in its own configuration.
- Treating `authority_hints` as proof of membership.
- Ignoring metadata policy and using the leaf's self-declared metadata.
- Accepting trust marks from any issuer.
- Claiming "FAPI compliance" without running conformance tests.
- CIBA without rate limits or binding messages.
- Mixing FAPI 1.0 Advanced hybrid-flow assumptions into FAPI 2.0 deployments.

## 20.7 Trade-offs

### 20.7.1 Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| Ecosystem trust | Bilateral · broker · SAML aggregate · OpenID Federation | OpenID Federation for dynamic, multi-party ecosystems with an operator | Resolver implementation; operator governance |
| Version | OpenID Federation 1.0 · 1.1 + protocol profile | 1.1 for new deployments | Library support may lag |
| Certification signal | Contract only · trust marks | Trust marks where an authority certifies (regulator, conformance body) | Issuer operation; status checks |
| API profile | Own OAuth profile · FAPI 2.0 Security Profile · + Message Signing | FAPI 2.0 for payments and open-finance APIs; Message Signing where non-repudiation is required | Client onboarding effort; signing infrastructure |
| Sender-constraining in FAPI | mTLS · DPoP | mTLS for server-to-server partners with PKI; DPoP where TLS termination makes mTLS hard | See Chapter 14 |
| Decoupled authentication | CIBA poll · ping · push | Poll for simplicity; ping to reduce polling; push only where the profile allows it | Endpoint exposure for ping and push |

*Table 20.4 — Design decisions — Advanced Federation and Financial-Grade Identity.*

### 20.7.2 Comparison with alternatives

SAML metadata aggregates (Chapter 17) remain simpler where a community already runs them. Proprietary open-banking directories with software statements (Chapter 15) offer registration and certification in one central service; OpenID Federation distributes the same functions across a hierarchy with cryptographic verification. For decoupled authentication, push-approval features of commercial IdPs exist but are proprietary; CIBA standardises the client side.

### 20.7.3 When not to use it

These mechanisms exist for multi-party, regulated ecosystems. Outside those conditions they are usually the wrong choice:

- **OpenID Federation for a handful of partners.** Trust chains, intermediates, trust marks and a resolver are machinery for ecosystems with an operator and many parties. With five strategic partners, bilateral metadata (Chapter 17) is simpler to operate and easier to audit; join a federation when one exists for your sector, rather than building one.
- **The FAPI 2.0 Security Profile for public clients.** The profile is written for confidential clients and excludes public clients (Section 20.4.6); the customer mobile app keeps the Chapter 14 profile (Section 20.8.1). Do not claim FAPI conformance for a client the profile does not cover.
- **Message Signing where nobody needs non-repudiation.** Signed requests and responses add keys, verification code and storage of evidence; use them where a regulator or contract requires proof of what was sent, and rely on TLS, PAR and sender-constrained tokens otherwise.
- **CIBA when the user is already on the device that initiates the request.** A redirect-based authorization code flow is simpler and gives the user the context on the same screen. CIBA is for a *different* device or channel — call centre, branch, point of sale (Section 20.5.2).
- **CIBA without a binding message and transaction details.** An approval prompt that says only "Approve sign-in?" can be triggered by a fraudster and approved by a tired customer — the decoupled version of MFA fatigue (Chapter 7). Show the binding message and the RAR details, require user verification, and rate-limit per customer (Section 20.5.3).
- **Trust marks as authorization.** A trust mark says that an authority certified an entity (for example, FAPI conformance); it does not say what that entity may access at Enterprise One. Access decisions still come from client registration, scopes and policy (Chapters 15, 27).

## 20.8 Production reality

### 20.8.1 Architecture at Enterprise One

- **Open-finance APIs (C-03, C-07).** For the confidential clients of open-finance APIs, the customer and partner authorization servers run the FAPI 2.0 Security Profile (the customer mobile app is a public client, outside the profile's scope, and keeps the Chapter 14 profile): PAR, PKCE, `private_key_jwt` or mTLS, DPoP or mTLS-bound tokens, `iss` in responses; Message Signing for payment initiation where regulators require non-repudiation. Conformance tests run in CI on every authorization-server release.
- **Federation membership (TB-7).** Enterprise One joins a national financial federation as a leaf under an intermediate operated by its banking association, publishing its Entity Configuration and accepting partner OPs and RPs through trust-chain resolution in the broker (C-06), with chains cached until expiry. Trust anchor keys are configured out of band and reviewed at each anchor rollover.
- **Keys (TB-9).** Federation entity keys are distinct from token-signing keys and held in C-26 (federation signing is low-volume and suits HSM custody, unlike the Keycloak token keys recorded as an exception in Chapter 4A).
- **CIBA.** Call-centre and branch payment initiation use CIBA poll mode with binding messages, RAR, per-customer rate limits and passkey approval in the app (AF-05).

### 20.8.2 Operations and monitoring

Monitor chain resolution failures by reason, statement lifetimes and upcoming expiries, anchor and intermediate key changes, trust-mark validity, FAPI conformance results per release, CIBA requests per customer and denial rates (a spike suggests abuse), and approval latency.

## 20.9 Security

| Category | Content |
|---|---|
| Assets | Trust anchor and intermediate keys; entity keys; metadata policy; trust marks; CIBA approval channel |
| Threat actors | Rogue federation members; attackers controlling a member's web server or DNS; compromised intermediates; fraudsters triggering CIBA requests |
| Entry points | `/.well-known/openid-federation`, fetch and resolve endpoints; CIBA endpoints; authentication-device notifications |
| Trust boundaries | TB-7 (partners and federation), TB-9 (keys) |
| Attack scenarios | Key injection via hijacked configuration (Spoofing); fake membership via forged `authority_hints` (Spoofing); policy bypass by using self-declared metadata (Elevation of privilege); counterfeit trust marks (Spoofing); resolver SSRF and resource exhaustion (Denial of service); CIBA approval fatigue (Spoofing) |
| Preventive controls | Superior-vouched keys; top-down validation; policy merge and apply; trust-mark issuer authorisation; depth, loop and URL limits; FAPI 2.0 profile; CIBA rate limits, binding messages, RAR, user verification |
| Detective controls | Resolution failure telemetry; key-change alerts; CIBA anomaly detection (Chapter 53) |
| Recovery | Intermediate removes a member (no subordinate statement); anchor key rollover; trust-mark revocation via status (Chapter 56) |

*Table 20.5 — Security considerations — Advanced Federation and Financial-Grade Identity.*

## 20.10 Practice

### 20.10.1 Practical implementation: Lab 31

Lab 31 (`labs/lab-31-openid-federation/`) implements a trust anchor, an intermediate, leaves and a trust-mark issuer. Its 11 tests cover resolution through an intermediate with merged policy (implicit grant and client secrets removed, PAR required), an untrusted anchor, a leaf whose key was swapped (refused because its superior vouched for another key), a removed subordinate, an expired subordinate statement, `max_path_length`, `one_of` violations, policy conflicts between levels, a missing `essential` parameter, and trust marks accepted only from the authorised issuer, for the right subject and unexpired. The lab implements the protocol-independent core in-process. Run `make test`.

### 20.10.2 Exercises

1. Add `superset_of` to Lab 31's policy merge and apply functions, with tests for conflicts.
2. Implement chain caching keyed by leaf and anchor, expiring at the earliest `exp` in the chain.
3. Write the metadata policy a banking federation's trust anchor should publish for `openid_provider` and `openid_relying_party` entities to enforce the FAPI 2.0 Security Profile.
4. Compare the CIBA poll, ping and push modes for Enterprise One's branch terminals: endpoints exposed, latency and failure handling.
5. List the FAPI 2.0 Security Profile requirements Enterprise One's Chapter 14 profile already meets and those it would need to change.

### 20.10.3 Investigation

Read Fett, Hosseyni and Küsters' formal security analysis of the OpenID Financial-grade API [Fett2019FAPI]. Identify the attacks the analysis found against FAPI 1.0 as then specified, the assumptions (attacker capabilities) under which they work, and the changes they motivated. Then compare with the FAPI 2.0 Attacker Model: which of those attacker capabilities became explicit assumptions, and which FAPI 2.0 requirements address them? What does this suggest about writing an attacker model before writing a profile?

### 20.10.4 Architecture challenge

A national open-finance scheme asks Enterprise One to help design its trust infrastructure for 400 banks and 1,500 licensed third-party providers, replacing a central directory with OpenID Federation. Design the hierarchy (anchor, intermediates per sector or country), who operates which entity, the metadata policy that enforces FAPI 2.0, the trust marks (licence status from the regulator, conformance from a certification body) and their status checks, key ceremonies and rollover for the anchor, removal of a provider whose licence is withdrawn within one hour, and the migration from the existing directory without downtime.

### 20.10.5 Review questions

1. What is the difference between an Entity Configuration and a Subordinate Statement?
2. Why must a leaf's statements be verified with the keys its superior vouched for?
3. How does metadata policy let a federation operator enforce a security profile?
4. Who may issue trust marks, and how does a relying party know?
5. What changed between OpenID Federation 1.0 and 1.1?
6. Name four requirements of the FAPI 2.0 Security Profile and the attack each addresses.
7. What risks does CIBA introduce, and how are they mitigated?

## Key takeaways

- OpenID Federation turns trust into verifiable paths from leaves to anchors configured out of band.
- Superiors vouch for subordinates' keys; policy flows down and narrows; trust marks certify properties.
- Implement 1.1 with the relevant protocol profile; validate chains top-down and apply merged policy.
- FAPI 2.0 is a fixed, attacker-model-driven OAuth profile with conformance tests; Message Signing adds non-repudiation.
- CIBA decouples approval from initiation; bind it to the transaction and rate-limit it.

## Further reading

- OpenID Foundation, *FAPI 2.0 Attacker Model* and *Security Profile* — read the attacker model first; the profile is its consequence.
- OpenID Federation 1.1, §4–§7 — statements, trust chains, metadata policy and trust marks, the basis of Lab 31.
- Fett, Hosseyni and Küsters, *An Extensive Formal Security Analysis of the OpenID Financial-grade API* (IEEE S&P 2019).

## Official references

- OpenID Foundation, *OpenID Federation 1.1*, OpenID Final [OIDF-FED-1.1]; *OpenID Federation 1.0*, OpenID Final, 2026 [OIDF-FED-1.0]; *OpenID Federation for OpenID Connect 1.1*, OpenID Final [OIDF-FED-CONNECT-1.1].
- OpenID Foundation, *FAPI 2.0 Security Profile*, OpenID Final, February 2025 [OIDF-FAPI2-SP]; *FAPI 2.0 Attacker Model* [OIDF-FAPI2-AM]; *FAPI 2.0 Message Signing*, OpenID Final, September 2025 [OIDF-FAPI2-MS].
- OpenID Foundation, *OpenID Connect Client-Initiated Backchannel Authentication Flow — Core 1.0*, OpenID Final, September 2021 [OIDF-CIBA].
- Fett, D., Hosseyni, P., Küsters, R., *An Extensive Formal Security Analysis of the OpenID Financial-grade API*, IEEE S&P 2019 [Fett2019FAPI].
