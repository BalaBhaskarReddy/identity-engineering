---
chapter: "50"
title: "Verifiable Credentials and Digital Identity Wallets"
part: "IX"
status: COMPLETE
version: 1.0.2
standards_checked: 2026-11-23
depth: Focused
omitted_template_sections:
  - "DIDs and DID resolution: Chapter 49"
  - "Unlinkability, zero-knowledge proofs and anonymous credentials: Chapter 51"
  - "Identity proofing and assurance levels (IAL, SUPERIOR evidence): Chapter 11"
  - "OAuth mechanics reused by OpenID4VCI (PAR, PKCE, DPoP): Chapters 13-14"
enterprise_one_elements: [C-03, C-04, C-05, C-26, C-36, C-38, C-29, P-CUST, WALLET, EXTISS, TLIST, TB-2C, AF-18, AF-04, AZ-02]
labs: ["32"]
code: [labs/lab-32-verifiable-credentials/src/vc.py]
independent_review: "passed 2026-11-23"
structure: ten-part
editorial_rules: 2026-11-23
---

# Chapter 50 — Verifiable Credentials and Digital Identity Wallets

## Chapter overview

A verifiable credential is a signed statement about a subject, issued by one party, held by the subject in a wallet, and presented to anyone who needs it — a government's statement that a person exists and is over 18, a bank's statement that an account belongs to her, an accountant's statement of a firm's turnover. The verifier checks the issuer's signature and the holder's possession of a key, and learns only the claims the holder chooses to disclose. The issuer need not be online, need not know the verifier, and — done well — cannot tell when or where its credential was used.

The model is old (it is what a passport is); the standards and the wallets are new. The W3C Verifiable Credentials Data Model 2.0 became a Recommendation in May 2025; OpenID for Verifiable Credential Issuance (OpenID4VCI) and OpenID for Verifiable Presentations (OpenID4VP) became OpenID Final specifications in 2025; SD-JWT is RFC 9901; and the European Digital Identity Wallet must be offered by every EU Member State from the end of 2026. This chapter explains the roles, the data models (W3C VC, SD-JWT VC, ISO mdoc), issuance and presentation protocols, selective disclosure, wallets and their attestation, revocation and status lists, the credential lifecycle and the privacy properties — and repeats Chapter 49's correction: wallets do not eliminate trust. Lab 32 issues, presents and verifies SD-JWT VCs with the IETF reference library and a token status list. The investigation analyses the forged EU Digital COVID Certificates of 2021, validly signed credentials that showed what revocation design is for.

## Learning objectives

After studying this chapter you will be able to:

1. Describe the issuer–holder–verifier model and the trust each role must establish.
2. Compare the W3C VC Data Model 2.0, SD-JWT VC and ISO mdoc formats.
3. Walk through OpenID4VCI issuance and OpenID4VP presentation with DCQL.
4. Explain selective disclosure in SD-JWT and its limits.
5. Design revocation with token status lists or bitstring status lists.
6. Place wallets, wallet attestation, HAIP and the EUDI Wallet ecosystem in Enterprise One's onboarding.

## 50.1 Why

### 50.1.1 Historical background

Before wallets, a relying party that needed attested facts had three options, each with a limit. **Documents** — passports, utility bills, payslips — are presented as images and judged by people or machines; they can be forged, and generative AI makes judging them an arms race (Chapter 11). **Data brokers and verification APIs** check claims against a provider's database in real time; the provider sees every check and becomes a surveillance point. **Federation** (Chapter 17) lets an identity provider assert claims to a relying party during sign-in; the IdP must be online, learns which relying party the user visits, and each relying party must be federated with it.

Verifiable credentials take the passport's properties into the digital world: the issuer signs once, the holder keeps the credential, the verifier checks the signature offline from the issuer. Early efforts (W3C VC Data Model 1.0 in 2019, many ledger-based ecosystems) proved the concept but fragmented on formats and protocols. The current generation converged: the **VC 2.0 family** — Data Model 2.0, Data Integrity 1.0 with EdDSA and ECDSA cryptosuites, Securing VCs using JOSE and COSE, Controlled Identifiers 1.0 and Bitstring Status List 1.0 — became W3C Recommendations on 15 May 2025; **SD-JWT** became RFC 9901 in November 2025; **OpenID4VP 1.0** became Final on 9 July 2025 and **OpenID4VCI 1.0** on 16 September 2025; the **HAIP 1.0** profile tying them together for high assurance became Final on 24 December 2025. Regulation supplied adoption: eIDAS 2.0 (Regulation (EU) 2024/1183) requires each Member State to provide an EU Digital Identity Wallet by the end of 2026, and relying parties required to use strong user authentication, including banks, must accept it on request from December 2027.

### 50.1.2 Problems being solved

- **Forgeable evidence**: images of documents judged by fallible checks.
- **Phone-home verification**: issuers or brokers learning every use of a person's data.
- **Over-disclosure**: a whole document shown to prove one fact.
- **Re-proofing everywhere**: every relying party repeating the same identity checks.
- **Unverifiable organisation claims**: accreditation, licences and attestations shared as PDFs.

## 50.2 Foundations

### 50.2.1 Where this sits

<!-- html-figure: ch50-where -->
<!-- static-only -->
![Figure 50.0 — Where verifiable credentials and wallets sit in the federation trust architecture (CD-4)](../../diagrams/canonical/CD-4.svg)

Highlighted in the interactive edition: Customer; External issuers; Customer wallet; VC issuer / verifier (C-36); Trust lists; Customer IdP / OP (C-03); HSM / KMS (C-26); Customer apps.
<!-- /static-only -->

*Figure 50.0 — Where verifiable credentials and wallets sit in the federation trust architecture (CD-4).*

In canonical diagram CD-4, the wallet branch sits beside federation. External issuers — national PID providers, driving-licence authorities, banks — issue credentials into the customer's wallet with OpenID4VCI. At onboarding (AF-18) the customer app hands the customer to Enterprise One's verifier C-36, which sends an OpenID4VP request; the wallet presents selected claims of an SD-JWT VC or mdoc, and C-36 verifies the issuer against **trust lists** (EU trusted lists for PID providers, IACA certificates for mDLs, Enterprise One's own lists for other issuers), the holder binding, the requested claims and the status. Verified claims flow to the customer IdP C-03 to create the account and its credentials in the customer identity store C-04 (Chapters 6, 11, 16), with the risk engine C-05 taking the credential's assurance as a signal. Enterprise One also issues its own account-holder credential from C-36, signing with keys in HSM/KMS C-26 (Chapter 35). All inside the customer plane TB-2C; logs go to C-38 and C-29.

### 50.2.2 Before you read

- **Chapter 49** — DIDs and the trust triangle.
- **Chapter 11** — identity proofing; wallets as SUPERIOR evidence.
- **Chapters 12A, 14** — JOSE; PAR, PKCE, DPoP.

### 50.2.3 Key terms

| Term | Meaning |
|---|---|
| Verifiable credential (VC) | A tamper-evident set of claims about a subject, issued and signed by an issuer. |
| Verifiable presentation | Data derived from one or more credentials, shared by the holder with a verifier, usually bound to the request. |
| Issuer / holder / verifier | The roles that sign, keep and check credentials. |
| SD-JWT | A JWT with salted, hashed claims that the holder can disclose selectively (RFC 9901). |
| SD-JWT VC | A credential format on SD-JWT with `vct` type and `dc+sd-jwt` media type (IETF draft). |
| mdoc / mDL | The ISO/IEC 18013-5 data model and the mobile driving licence built on it. |
| Key binding (KB-JWT) | Proof by the holder of possession of the key named in the credential's `cnf`, bound to a nonce and audience. |
| DCQL | Digital Credentials Query Language, the query syntax of OpenID4VP 1.0. |
| Status list | A compressed bit array, published and signed by the issuer, indicating revocation or suspension per credential index. |
| PID | Person identification data, the core identity credential of the EUDI Wallet. |
| Wallet attestation | A statement by the wallet provider about the wallet instance, used to authenticate the wallet to issuers. |

*Table 50.1 — Verifiable credential terms.*

## 50.3 Mental models

### 50.3.1 Issuer, holder, verifier: the triangle of trust

The verifier trusts the issuer to have checked the facts and to protect its signing key; the issuer trusts the wallet to protect the holder key; the holder trusts the wallet to show what is requested and to ask before disclosing. Every edge needs governance.

**Rule:** a verifier accepts an issuer because a governed trust list says so, not because a signature verifies.

### 50.3.2 Selective disclosure hides values, not the credential

SD-JWT lets the holder reveal some claims and keep others hidden; the issuer's signature and the always-visible claims are the same every time the credential is shown, so two verifiers comparing notes can link the presentations.

**Rule:** disclose the minimum, and use batch-issued, single-use credentials where linkability matters (Chapter 51).

### 50.3.3 Possession is proven per request

A credential copied from a backup is worthless if the verifier requires a key-binding proof over its nonce and its identifier, made with a key that never leaves the wallet's secure hardware.

**Rule:** require holder binding with a fresh nonce and the verifier's own identifier as audience.

### 50.3.4 Revocation must be private and possible

If verifiers ask the issuer about each credential, the issuer learns every use; if nothing can be asked, nothing can be revoked. Status lists answer for thousands of credentials at once.

**Rule:** publish status in lists large enough to hide the credential being checked; assign indices unpredictably.

## 50.4 Mechanics

### 50.4.1 The Verifiable Credentials Data Model

The W3C VC Data Model 2.0 defines a JSON-LD data model: `@context`, `type` (including `VerifiableCredential`), `issuer`, `validFrom`/`validUntil`, `credentialSubject`, optional `credentialStatus` and `credentialSchema`, secured either with embedded proofs (Data Integrity with EdDSA or ECDSA cryptosuites) or as an enveloping JOSE or COSE object. Selective disclosure in this model uses cryptosuites designed for it (ECDSA-SD, or BBS, which Chapter 51 covers). Many European and enterprise deployments instead use **SD-JWT VC** or **ISO mdoc**, which are profiled by HAIP; Enterprise One's verifier supports SD-JWT VC and mdoc, and W3C VCs from partners that require them.

### 50.4.2 Issuer

The issuer proofs the subject (or already knows them as a customer), creates the credential, signs it with a key it protects and publishes the key (X.509 `x5c` chain, JWT VC issuer metadata at `/.well-known/jwt-vc-issuer`, or a DID, Chapter 49) and its status list. For SD-JWT VC, `vct` is required; `iss`, `nbf`, `exp`, `cnf`, `vct`, `vct#integrity`, `aka_vcts` and `status` must not be selectively disclosable; `cnf` is required if key binding is supported. Issuer key compromise is catastrophic: every credential it signed becomes doubtful (Section 50.10.3), so issuer keys live in HSMs and each issuing system has its own key.

### 50.4.3 Holder and wallet

The holder is usually the subject; the wallet is software on a phone (or a cloud service with device-bound access) that stores credentials and keys, displays requests, asks for consent and creates presentations. Wallet quality is a security property: whether keys are in secure hardware, whether the request's verifier is shown truthfully, whether the wallet discloses more than asked. This is why issuers and ecosystems require **wallet attestation** — a statement by the wallet provider about the wallet instance, used for client authentication at the issuer — and **key attestation**, proving the holder key is hardware-protected (both required by HAIP for issuance).

### 50.4.4 Verifier

The verifier requests exactly the claims it needs, authenticates itself to the wallet (signed requests with an X.509-based client identifier, or a registered identity), and checks: issuer trusted for this credential type; signature; validity period; status; holder binding over its nonce and client identifier; requested claims present; and, for SD-JWT, that every disclosure's digest appears in the signed payload. In the EUDI ecosystem wallet-relying parties are registered under Commission Implementing Regulation (EU) 2025/848 of 6 May 2025 "as regards the registration of wallet-relying parties" (EUR-Lex), and the ARF has wallets, relying parties and issuers retrieve trust anchors from trusted lists and lists of trusted entities.

### 50.4.5 Credential issuance: OpenID4VCI

OpenID4VCI 1.0 (Final, 16 September 2025) builds issuance on OAuth. The issuer publishes metadata at `/.well-known/openid-credential-issuer` with `credential_configurations_supported`. Issuance starts either in the wallet (authorization code flow) or with a **credential offer** from the issuer — `credential_issuer`, `credential_configuration_ids`, and `grants` with `authorization_code` or the pre-authorized code grant `urn:ietf:params:oauth:grant-type:pre-authorized_code`, optionally protected by a transaction code (`tx_code`) sent through a second channel. The wallet obtains an access token, fetches a `c_nonce` from the optional nonce endpoint, and calls the credential endpoint with a `credential_configuration_id` (or `credential_identifier`) and `proofs` — for example a `jwt` proof of possession of the holder key over the nonce, with `typ` `openid4vci-proof+jwt` in the specification's example. Deferred and notification endpoints are optional. HAIP narrows this for high assurance: authorization code flow, PAR, PKCE with S256, DPoP, wallet attestation for client authentication and key attestation for the holder key.

### 50.4.6 Credential presentation: OpenID4VP and DCQL

OpenID4VP 1.0 (Final, 9 July 2025) is an OAuth-style request from verifier to wallet. The request carries `client_id` — with a **client identifier prefix** that says how to authenticate the verifier: `redirect_uri:` (unsigned requests only), `x509_san_dns:`, `x509_hash:`, `decentralized_identifier:`, `verifier_attestation:`, `openid_federation:` — a fresh `nonce`, a `response_mode` such as `direct_post` or the encrypted `direct_post.jwt` with a `response_uri`, and a **DCQL** query: a `credentials` array of queries, each with an `id`, a `format` (`dc+sd-jwt`, `mso_mdoc`), `meta` constraints (for SD-JWT VC, `vct_values`), `claims` by `path`, and optional `trusted_authorities` and `credential_sets` for alternatives. Signed request objects (RFC 9101) use `typ` `oauth-authz-req+jwt`. The response's `vp_token` is keyed by the DCQL query identifiers. HAIP requires DCQL, signed requests with the `x509_hash` prefix, `direct_post.jwt` for the redirect flow and `dc_api.jwt` with the browser API.

```json
{
  "client_id": "x509_hash:Uvo3HtuIxuhC92rShpgqcT3YXwrqRxWEviRiA0OZszk",
  "response_type": "vp_token",
  "response_mode": "direct_post.jwt",
  "response_uri": "https://verify.enterprise-one.example/vp",
  "nonce": "n-0S6_WzA2Mj",
  "dcql_query": {
    "credentials": [{
      "id": "pid",
      "format": "dc+sd-jwt",
      "meta": {"vct_values": ["urn:eudi:pid:1"]},
      "claims": [{"path": ["age_equal_or_over", "18"]}, {"path": ["family_name"]}, {"path": ["given_name"]}]
    }]
  }
}
```

(Illustrative values. The `vct` value and claim paths are examples; real PID types are defined by the ecosystem.)

### 50.4.7 Credential verification and selective disclosure: SD-JWT and SD-JWT VC

In SD-JWT (RFC 9901) the issuer replaces each disclosable claim with the hash of a **disclosure** — a base64url-encoded array of salt, name and value — and signs the payload containing the hashes (`_sd`) and `_sd_alg`. The issued form is the JWT followed by `~`-separated disclosures. The holder presents the JWT with only the chosen disclosures, followed by a **KB-JWT** signed with the key in `cnf`, containing the verifier's nonce and audience and a hash over the presentation. The verifier checks the signature, recomputes each disclosure's hash and finds it in the payload, and verifies the KB-JWT. Decoy digests can hide how many claims exist. SD-JWT VC (draft revision -27, 16 November 2026, in IESG evaluation — work in progress, no RFC number) adds the `typ` `dc+sd-jwt`, the `vct` type identifier with optional type metadata, rules on which claims may be selectively disclosable, issuer-key discovery by JWT VC issuer metadata or `x5c`, and the recommendation that `status` be checked using the Token Status List.

*Listing 50.1 — The verifier's checks: trust list, typ, SD-JWT signature and KB-JWT (reference library), type, expiry, requested claims, status (excerpt of `labs/lab-32-verifiable-credentials/src/vc.py`; Python 3.13, sd-jwt 0.10.4; teaching code).*

```python
def verify(self, response: dict, now: float) -> dict:
    req = self.pending.pop(response.get("state"), None)
    if req is None:
        raise VCError("unknown or replayed state")
    q = req["dcql_query"]["credentials"][0]
    presentation = response["vp_token"][q["id"]][0]
    unverified = json.loads(b64u_dec(presentation.split("~")[0].split(".")[1]))
    issuer_key = self.trust_list.get(unverified.get("iss"))
    if issuer_key is None:
        raise VCError("issuer not on the trust list")
    if json.loads(b64u_dec(presentation.split(".")[0])).get("typ") != "dc+sd-jwt":
        raise VCError("not an SD-JWT VC (typ)")
    try:
        payload = SDJWTVerifier(presentation, lambda iss, hdr: issuer_key, expected_aud=self.client_id,
                                expected_nonce=req["nonce"]).get_verified_payload()
    except Exception as exc:                                    # signature, disclosure digest or KB-JWT failure
        raise VCError(f"presentation invalid: {exc}") from exc
    if payload["vct"] not in q["meta"]["vct_values"]:
        raise VCError("credential type not requested")
    if payload["exp"] <= now:
        raise VCError("credential expired")
    found = {"/".join(map(str, c["path"])): claim_at(payload, c["path"]) for c in q["claims"]}
    missing = [k for k, v in found.items() if v is MISSING]
    if missing:
        raise VCError(f"requested claims not disclosed: {missing}")
    st = payload["status"]["status_list"]
    if status_of(self.status_fetch(st["uri"]), issuer_key, st["idx"], st["uri"], now) != 0:
        raise VCError("credential revoked (status list)")
    return found
```

**ISO mdoc.** ISO/IEC 18013-5:2021 defines the mobile driving licence and the mdoc data model: CBOR-encoded data elements in namespaces, a Mobile Security Object (MSO) signed by the issuing authority that contains digests of each element, device-key binding, and proximity presentation over NFC, BLE or Wi-Fi Aware; ISO/IEC TS 18013-7:2025 adds online presentation, including with OpenID4VP and the Digital Credentials API. Selective disclosure in mdoc works like SD-JWT — digests of salted elements — in CBOR/COSE. Issuers are trusted through IACA (issuing authority CA) certificates distributed in trust lists. HAIP refers to the second edition of ISO/IEC 18013-5; at the time of writing ISO lists that edition as a Draft International Standard in the enquiry phase (ISO/IEC DIS 18013-5, edition 2, to replace the 2021 edition), so ISO/IEC 18013-5:2021 remains the published standard.

### 50.4.8 Digital identity wallets and the EUDI ecosystem

A wallet ecosystem needs more than formats: certified wallet providers, PID providers, attestation providers, relying-party registration, trusted lists, conformance testing and liability rules. The European Digital Identity Wallet's Architecture and Reference Framework (ARF) reached version 3.0.0 on 23 July 2026; its release notes describe alignment with the latest amending implementing regulations, a new Functional Conformance Assessment Framework (Section 7.5), relying-party services, and trust-anchor retrieval from trusted lists (ETSI TS 119 612) and lists of trusted entities (LoTEs, ETSI TS 119 602) (ARF release page). In browsers, the **W3C Digital Credentials API** lets a web page request a credential from the platform's wallets through `navigator.credentials.get` with a digital-credential request, with OpenID4VP or ISO 18013-7 as the protocol inside; it is a W3C Working Draft (latest seen July 2026), and HAIP defines the `dc_api.jwt` response mode for it.

### 50.4.9 Revocation and status

Two list formats dominate. The IETF **Token Status List** (draft-ietf-oauth-status-list, revision -21, IESG-approved and in the RFC Editor queue) encodes each credential's status in 1, 2, 4 or 8 bits of a byte array, compresses it with DEFLATE in ZLIB format, and publishes it as a signed JWT (`typ` `statuslist+jwt`) or CWT; a credential carries `status.status_list` with `idx` and `uri`. The W3C **Bitstring Status List v1.0** (Recommendation, 15 May 2025) does the same for W3C VCs. HAIP requires the Token Status List for SD-JWT VC status, with the list token's signing key in `x5c`, and requires each credential to have its own unpredictable index. Privacy comes from size: a verifier fetching a list of 100,000 entries reveals only that it is checking *some* credential from that issuer. Short-lived credentials re-issued often are the alternative to revocation for some types.

*Listing 50.2 — Reading one credential's status from a Token Status List (excerpt of `labs/lab-32-verifiable-credentials/src/vc.py`; teaching code).*

```python
def status_of(status_token: str, issuer_key: JWK, index: int, expected_uri: str, now: float) -> int:
    if jwt.get_unverified_header(status_token).get("typ") != "statuslist+jwt":
        raise VCError("status list token has wrong typ")
    claims = jwt.decode(status_token, issuer_key.export_to_pem(), algorithms=["ES256"],
                        options={"verify_exp": False, "verify_iat": False})
    if claims["sub"] != expected_uri:
        raise VCError("status list token is for another list")
    if claims["exp"] <= now:
        raise VCError("status list token expired")
    bits = claims["status_list"]["bits"]
    if bits not in (1, 2, 4, 8):
        raise VCError("status list bits must be 1, 2, 4 or 8")
    raw = zlib.decompress(b64u_dec(claims["status_list"]["lst"]))
    if not 0 <= index < len(raw) * 8 // bits:                  # an index outside the list is an error, not "valid"
        raise VCError("status index outside the status list")
    position = index * bits                                    # least significant bits first within each byte
    return (raw[position // 8] >> (position % 8)) & ((1 << bits) - 1)
```

### 50.4.10 Credential lifecycle

Offer → issuance (with proofing, wallet and key attestation) → storage → presentation (many times) → status changes (suspension, revocation) → expiry → re-issuance (new keys, possibly batch) → deletion by the holder. Enterprise One's own account-holder credential is issued after onboarding, valid for one year (illustrative), batch-issued as ten single-use copies, suspended when the account is frozen and revoked at closure; the customer can delete it, which ends nothing at Enterprise One — the account and its passkey remain the primary credential (Chapter 8).

### 50.4.11 Privacy considerations

Wallets improve privacy only when every layer cooperates: the verifier asks for the minimum (an age predicate rather than a birthdate); the wallet shows the verifier's registered identity and the requested claims; credentials are batch-issued so that presentations cannot be linked by the issuer signature (Lab 32 demonstrates the linkage); status checks do not phone home; and issuers do not learn presentations. Verifier collusion, wallet telemetry and over-asking remain risks. Chapter 51 treats unlinkability and zero-knowledge alternatives.

## 50.5 End-to-end flows

### 50.5.1 Issuance and presentation

Figure 50.1 shows OpenID4VCI issuance of Enterprise One's account credential and an OpenID4VP presentation of a national PID.

```mermaid
sequenceDiagram
    participant Wallet
    participant Issuer as C-36 Issuer (Enterprise One)
    participant Verifier as C-36 Verifier
    participant PIDP as PID provider (external)
    Note over Wallet,PIDP: Presentation of a national PID at onboarding (AF-18)
    Verifier->>Wallet: OpenID4VP request (x509_hash client_id, nonce, DCQL, direct_post.jwt)
    Note over Wallet: show verifier identity and requested claims, user consents
    Wallet->>Verifier: POST response_uri: vp_token {pid: SD-JWT VC + disclosures + KB-JWT}
    Note over Verifier: trust list (PID provider), signature, disclosure digests, KB-JWT nonce and aud
    Verifier->>PIDP: GET status list (cached, many credentials)
    PIDP-->>Verifier: statuslist+jwt
    alt revoked or untrusted
        Verifier-->>Wallet: rejected
    end
    Note over Wallet,Issuer: Issuance of the account-holder credential (OpenID4VCI)
    Issuer-->>Wallet: credential offer (pre-authorized_code, tx_code)
    Wallet->>Issuer: token request (pre-authorized_code, tx_code, wallet attestation)
    Issuer-->>Wallet: access token
    Wallet->>Issuer: nonce request
    Issuer-->>Wallet: c_nonce
    Wallet->>Issuer: credential request (proofs.jwt over c_nonce, key attestation)
    Note over Issuer: verify proof, nonce single-use, sign with KMS key (C-26)
    Issuer-->>Wallet: credentials (batch, dc+sd-jwt)
```
<!-- html-figure: ch50-mmd-1 -->

*Figure 50.1 — OpenID4VP presentation of a PID and OpenID4VCI issuance of Enterprise One's credential (C-36, C-26, AF-18).*

### 50.5.2 The credential lifecycle in one figure

Figure 50.2 is interactive in the HTML edition: issuance, a selective presentation, and revocation.

<!-- html-figure: ch50-lifecycle -->
<!-- static-only -->
*Figure 50.2 — Credential lifecycle: issuance with proof of possession, selective presentation with key binding, revocation through a status list. Interactive in the HTML edition.*

| Step | Issuance | Presentation | Revocation |
|---|---|---|---|
| 1 | Offer with pre-authorized code and tx_code | Request: DCQL for age_over_18 and account_holder, nonce | Account frozen at Enterprise One |
| 2 | Token; c_nonce | Wallet shows verifier and claims; consent | Issuer sets bit idx in status list |
| 3 | Proof of possession over c_nonce | SD-JWT + 2 disclosures + KB-JWT | New status list token published |
| 4 | Batch of SD-JWT VCs bound to holder key | Verifier checks signature, digests, KB-JWT, status | Next presentation: bit = 1 → rejected |
<!-- /static-only -->

### 50.5.3 A customer opens an account with her wallet: a complete walkthrough

Marta, a customer in an EU Member State, opens an Enterprise One current account on her phone using her national EUDI Wallet (flow AF-18; then AF-04). Each step names the component that acts.

1. **Start (customer app → C-36).** The app's onboarding screen offers "Verify with your digital identity wallet" first and document-plus-selfie as fallback (Chapter 11). Marta chooses the wallet.
2. **Request (C-36).** C-36 creates a signed OpenID4VP request (client identifier prefix `x509_hash`, its registered relying-party certificate), a fresh `nonce`, response mode `direct_post.jwt`, and a DCQL query for the PID: given name, family name, birth date, nationality and address — the claims anti-money-laundering rules require — and nothing else. On the same device the app invokes the wallet through the Digital Credentials API where supported, or the HAIP custom scheme otherwise.
3. **Consent (wallet).** The wallet verifies the request signature and the verifier's registration, shows "Enterprise One Bank requests: name, birth date, nationality, address" and asks Marta to confirm with her device unlock.
4. **Presentation (wallet → C-36).** The wallet creates an SD-JWT VC presentation of one batch-issued PID copy with five disclosures and a KB-JWT over the nonce and client identifier, encrypts the response to C-36's key and posts it to the `response_uri`.
5. **Verification (C-36).** C-36 decrypts; checks the issuer against the EU trusted list for PID providers (pinned per issuing state); verifies the signature, every disclosure digest and the KB-JWT; checks `vct`, validity and the requested claims; and fetches the PID provider's status list (cached for ten minutes, illustrative) — status 0.
6. **Assurance and risk (C-36 → C-05 → C-03).** The PID gives identity evidence at SUPERIOR strength (Chapter 11); C-05 combines it with device signals; C-03 creates the customer account in C-04 with verified attributes and their provenance (issuer, credential type, presentation time).
7. **Authenticator (C-03, C-08).** Marta creates a passkey for Enterprise One (Chapter 8). The wallet proved who she is; the passkey will prove it is her from now on.
8. **Issuance (C-36 issuer).** Enterprise One offers its own account-holder credential (OpenID4VCI, pre-authorized code with a `tx_code` shown in the app). The wallet authenticates with its wallet attestation, proves possession of a hardware key with key attestation, and receives ten single-use SD-JWT VCs signed with Enterprise One's KMS key (C-26), each with its own unpredictable status index.
9. **Records (C-38).** Logs record the verification result, issuer, credential type, status-list version, and the issuance — not the disclosed values, which go only into the customer record.
10. **Final state.** An account opened from issuer-signed data in minutes, no document image stored, a passkey for sign-in, and a credential Marta can present to others (for example a landlord) without Enterprise One learning when.

**Attack branch — a copied credential.** Malware on another of Marta's devices copied a backup containing her PID credential (not the hardware key). An attacker attempts onboarding at step 4 with it. The KB-JWT must be signed with the key named in `cnf`; the attacker's key does not match, and the SD-JWT library refuses the presentation (Lab 32, `test_holder_binding_requires_the_wallet_key`). The failure is logged as a holder-binding failure for that issuer and credential type; C-29 alerts on repeated failures for one credential.

**Failure branch — the PID was revoked an hour ago.** Marta reported her phone stolen yesterday and her PID provider revoked the PID on that device. Presentation from the stolen phone would fail at step 5 on the status list — provided C-36's cache is shorter than the revocation delay Enterprise One accepts. The status cache bound is therefore a policy decision, recorded beside the anti-money-laundering procedure.

## 50.6 Failure modes

### 50.6.1 Operational failure modes

| Failure | Cause | Effect | Mitigation |
|---|---|---|---|
| Trusted-list fetch fails | List endpoint unavailable | Issuers unverifiable | Cache with bounded age; alert on age |
| Status list unavailable | Issuer outage | Revocation unknown | Policy per credential type: refuse, or accept within cache age |
| Issuer key rotation | New signing certificate | Credentials from new key refused | Trust anchors, not leaf keys, in lists; monitor |
| Wallet without required features | Older wallet, no key attestation | Issuance refused | Fallback issuance at lower assurance, or none |
| Request too large or over-asking | DCQL asks for unnecessary claims | Users refuse; regulator findings | Purpose-based claim sets, reviewed |
| Format mismatch | Wallet holds mdoc, verifier asks SD-JWT VC | Presentation impossible | DCQL `credential_sets` with alternatives |

*Table 50.2 — Operational failure modes of credential ecosystems.*

### 50.6.2 Common mistakes

- Verifying the signature but not the issuer's place on a trust list.
- Accepting presentations without key binding, or with a KB-JWT whose nonce or audience is not checked.
- Asking for a birth date when an age predicate suffices.
- Status indices assigned sequentially (they leak issuance order and allow correlation).
- One long-lived credential presented everywhere.
- Treating the wallet credential as the ongoing authenticator instead of enrolling one.

## 50.7 Trade-offs

### 50.7.1 Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| Credential format | W3C VC (Data Integrity / JOSE-COSE) · SD-JWT VC · mdoc | SD-JWT VC and mdoc for EUDI/HAIP ecosystems; W3C VC where partners require JSON-LD | Several verifier stacks |
| Presentation channel | Redirect (custom scheme) · Digital Credentials API · proximity | DC API in browsers where available; redirect fallback; proximity for in-person | Platform differences |
| Revocation | Token Status List · Bitstring Status List · short-lived credentials | Status lists for long-lived; short validity for high-churn | Hosting; privacy sizing |
| Enterprise One as issuer | No · yes | Yes for account-holder proof customers share with third parties | Issuer operations, liability |
| Verifier caching | None · bounded | Bounded per credential type | Revocation delay |

*Table 50.3 — Verifiable credential decisions.*

### 50.7.2 Wallets do not eliminate trust

Chapter 49 owns this correction; it applies with full force to wallets. A verifier of a wallet presentation trusts the **issuer** (its proofing and key protection), the **trust list operator** and the governance behind it (national supervisory bodies, the EU trusted lists, accreditation schemes), the **wallet provider** (that keys are in hardware and consent screens are truthful — hence wallet certification and attestation), the **holder's device**, and its own **status freshness**. What wallets remove is the issuer's online involvement and visibility of each use, and the verifier's need to judge images. Those are large gains, achieved by moving trust into governance that must be operated and audited.

### 50.7.3 When not to use it

- **Authenticating returning customers.** Use passkeys (Chapter 8); presenting a PID at every sign-in over-discloses and adds friction. Use the wallet for onboarding, recovery and step-up proofing.
- **Internal workforce authorization.** Use the workforce IdP and IGA-governed roles (Chapters 22, 42); a credential in an employee's wallet cannot be revoked as fast as a group membership and adds nothing for internal access.
- **Facts that change constantly.** Use an API with OAuth (a balance, a real-time risk score); credentials suit facts that are stable for months.
- **Ecosystems without governance.** If no trust list or accreditation exists for an issuer type, a credential proves only that someone signed it; use bilateral federation or document verification until governance exists.
- **Replacing proofing assurance you cannot verify.** A self-issued or low-assurance credential is not IAL2 evidence because it arrived in a wallet; check the issuer's assurance.

## 50.8 Production reality

### 50.8.1 Architecture at Enterprise One

- **C-36 verifier:** OpenID4VP per HAIP (signed requests with `x509_hash`, DCQL, `direct_post.jwt`, `dc_api.jwt`); SD-JWT VC and mdoc; EU trusted lists and IACA lists cached with alerting; status caches of 10 minutes (illustrative); claim sets per purpose approved by compliance.
- **C-36 issuer:** OpenID4VCI with authorization code + PAR + DPoP for wallet-initiated issuance and pre-authorized code with `tx_code` from the app; wallet and key attestation required; signing keys in KMS C-26 with `x5c` chains; Token Status List with random indices and lists of 100,000 entries; batch of ten.
- **Integration:** C-03 consumes verified attributes with provenance; C-05 uses assurance; passkey enrolment immediately after.

### 50.8.2 Operations and monitoring

Metrics: presentations by issuer and outcome; holder-binding failures; status-list fetch age; trusted-list age; issuance by wallet provider and attestation outcome; claims requested per purpose against the approved set; time from account freeze to status-list publication (target under 5 minutes, illustrative).

## 50.9 Security

| Category | Content |
|---|---|
| Assets | Issuer signing keys; holder keys; status lists; trust lists; verified attributes |
| Threat actors | Fraudsters with copied credentials; insiders or attackers misusing issuing systems; malicious verifiers over-asking; compromised wallets |
| Entry points | Issuance endpoints; issuing back-office systems; verifier request channel; status and trust list publication |
| Trust boundaries | TB-2C; between Enterprise One and external issuers, wallet providers and trust list operators |
| Attack scenarios | Issuer key or issuing-system misuse produces valid forgeries (Spoofing — Section 50.10.3); credential replay without binding (Spoofing); verifier impersonation to harvest claims (Information disclosure); status-list rollback (Tampering); correlation across verifiers (Information disclosure) |
| Preventive controls | HSM issuer keys; issuing-system access control and records of every issued credential; key binding with nonce and audience; signed requests and RP registration; signed, short-lived status lists; batch issuance |
| Detective controls | Issuance anomalies (volume, unusual attributes); holder-binding failures; status-list age (Chapter 53) |
| Recovery | Revoke via status; remove issuer from trust list; rotate issuer key and re-issue (Chapter 56) |

*Table 50.4 — Verifiable credential threat model.*

## 50.10 Practice

### 50.10.1 Practical implementation: Lab 32

Lab 32 (`labs/lab-32-verifiable-credentials/`) part B issues SD-JWT VCs with the IETF reference implementation `sd-jwt` 0.10.4 through an OpenID4VCI-shaped flow (offer, pre-authorized code with `tx_code`, nonce endpoint, `openid4vci-proof+jwt` proof, batch issuance), presents them through an OpenID4VP-shaped request (DCQL, nonce, `direct_post`) with key binding, and verifies trust list, `typ`, signature and disclosures, KB-JWT, type, expiry, claims and a Token Status List. 13 tests (nine for part B). The protocols run in-process, without JAR, encryption, the Digital Credentials API, mdoc or wallet attestation. Run `make tools && make test`.

### 50.10.2 Exercises

1. Add an `age_over_18`-only request to Lab 32 and assert that the birth date never appears in the response.
2. Make the status index random and sparse in Lab 32 and measure the list size needed to hide a credential among 10,000 issued.
3. Add `credential_sets` to the verifier so it accepts either the PID or Enterprise One's credential.
4. Map Enterprise One's onboarding to the EU's relying-party registration: what must be registered and who approves it?
5. Write the verifier's policy for an unavailable status list for three credential types.

### 50.10.3 Investigation

In late October 2021 EU Digital COVID Certificates in the names of "Adolf Hitler", "SpongeBob" and others circulated with valid signatures; they were signed with several issuers' keys, mostly North Macedonian, also French and Polish. The cause was unclear at first: Eric Rescorla's analysis of 29 October 2021 distinguished a leaked private key from a compromised issuing system, noted that the system did not appear to contain a revocation mechanism for individual certificates, and that key compromise would leave revoking the signing key — invalidating every legitimate certificate it had signed — as the only clean remedy. North Macedonia's health ministry attributed its fake certificates to an attack on its system by third parties and re-generated certificates to annul them. Analyse: why valid signatures proved nothing about the facts; what an issuing-system compromise means for any credential ecosystem (Section 50.9); how per-credential status lists (Section 50.4.9) and records of every issued credential would have allowed targeted revocation; what the trade-off between revoking a key and revoking credentials means for Enterprise One's issuer design (one key per issuing system, batch sizes, validity periods); and how verifiers should behave while an issuer's trustworthiness is in doubt.

### 50.10.4 Architecture challenge

Enterprise One will let business customers present a "verified director" credential issued by national business registers in five countries, and will issue its own "account in good standing" credential that suppliers can verify. Design both sides: trust lists and governance per country, formats and protocols, verifier claim sets, issuer key management and status, privacy (what the supplier learns), revocation timing when a director resigns or an account is frozen, and the fallback when a country has no issuer.

### 50.10.5 Review questions

1. What does each of issuer, holder and verifier trust, and why?
2. How does SD-JWT hide undisclosed claims, and what remains linkable?
3. What does a KB-JWT bind to, and which attack does it stop?
4. What is a DCQL query, and why does it help privacy?
5. How does a Token Status List preserve privacy while enabling revocation?
6. Why do wallets not eliminate trust? Name four trusted parties.

## Key takeaways

- Credentials move attestation from online federation to issuer signatures checked offline; the issuer need not see each use.
- SD-JWT VC and mdoc dominate wallet ecosystems; W3C VC 2.0 serves JSON-LD ecosystems; HAIP profiles the high-assurance set.
- OpenID4VCI issues with OAuth and proof of possession; OpenID4VP presents with DCQL, nonce and key binding.
- Status lists revoke at scale without phoning home; unpredictable indices and large lists protect privacy.
- Verifiers must check issuers against governed trust lists: wallets relocate trust, they do not remove it.
- Use wallets for onboarding and attested facts; use passkeys for signing in.

## Further reading

- W3C, *Verifiable Credentials Data Model v2.0* and the VC 2.0 family (Recommendations, 15 May 2025).
- OpenID Foundation, *OpenID for Verifiable Credential Issuance 1.0*, *OpenID for Verifiable Presentations 1.0*, *HAIP 1.0*.
- RFC 9901, *Selective Disclosure for JSON Web Tokens*; draft-ietf-oauth-sd-jwt-vc-27; draft-ietf-oauth-status-list-21.
- E. Rescorla, *The EU vaccine passport compromise and how to (maybe) fix it*, Educated Guesswork, 29 October 2021.

## Official references

- W3C, *Verifiable Credentials Data Model v2.0*, Recommendation, 15 May 2025 [W3C-VCDM-2.0].
- W3C, *Bitstring Status List v1.0*, Recommendation, 15 May 2025 [W3C-BSL].
- OpenID Foundation, *OpenID for Verifiable Credential Issuance 1.0*, Final, 16 September 2025 [OIDF-OID4VCI].
- OpenID Foundation, *OpenID for Verifiable Presentations 1.0*, Final, 9 July 2025 [OIDF-OID4VP].
- OpenID Foundation, *OpenID4VC High Assurance Interoperability Profile 1.0*, Final, 24 December 2025 [OIDF-HAIP].
- RFC 9901, *Selective Disclosure for JSON Web Tokens*, November 2025 [RFC9901].
- IETF, *SD-JWT-based Verifiable Digital Credentials (SD-JWT VC)*, draft-ietf-oauth-sd-jwt-vc-27, 16 November 2026, in IESG evaluation, work in progress [I-D.oauth-sd-jwt-vc].
- IETF, *Token Status List*, draft-ietf-oauth-status-list-21, in RFC Editor queue [I-D.oauth-status-list].
- ISO/IEC 18013-5:2021 [ISO-18013-5] (second edition at DIS stage, accessed 2026-11-23); ISO/IEC TS 18013-7:2025 [ISO-18013-7].
- W3C, *Digital Credentials*, Working Draft, accessed 2026-11-23 [W3C-DC-API].
- Regulation (EU) 2024/1183 [EU-2024-1183].
- European Commission, *EUDI Wallet Architecture and Reference Framework* v3.0.0, release of 23 July 2026, github.com/eu-digital-identity-wallet/eudi-doc-architecture-and-reference-framework, accessed 2026-11-23 [EUDI-ARF-3.0].
- Commission Implementing Regulation (EU) 2025/848 of 6 May 2025 as regards the registration of wallet-relying parties [EU-2025-848].
- Biometric Update, *Conformance framework for EU digital identity wallets arrives with ARF v3.0*, 28 July 2026 [BIOMETRICUPDATE-ARF3-2026].
- E. Rescorla, *The EU vaccine passport compromise and how to (maybe) fix it*, 29 October 2021 [RESCORLA-DCC-2021].
