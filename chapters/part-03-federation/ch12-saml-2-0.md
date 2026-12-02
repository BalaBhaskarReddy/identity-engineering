---
chapter: "12"
title: "SAML 2.0"
part: "III"
status: COMPLETE
version: 0.3.2
standards_checked: 2026-11-21
depth: Focused
omitted_template_sections:
  - "Enhanced Client or Proxy (ECP), Artifact Resolution and SOAP bindings: summarised only"
  - "Federation metadata aggregation and trust frameworks (eduGAIN, InCommon): Chapter 17"
  - "Golden SAML and IdP signing-key compromise response: Chapters 54 and 56"
  - "Production deployment and scalability: Chapters 57 and 60"
enterprise_one_elements: [C-01, C-06, AF-02, AF-06, TB-2W, TB-7, TB-9, C-38, C-29, TB-0]
labs: ["07"]
code: [labs/lab-07-saml-sso/src/saml_lab.py]
independent_review: "passed 2026-11-21"
structure: ten-part
editorial_rules: 2026-11-23
revision_note: "0.3.0 retrofits the editorial rules of 2026-11-23 (Section 12.1.1 names the proprietary web-SSO predecessors and their limits; Section 12.2.1 Where this sits with Figure 12.0 (CD-4); new Section 12.5.3 walkthrough of SP-initiated SSO to an internal SP (AF-02) with signature-wrapping and Golden SAML failure branches; Section 12.7.3 When not to use it; Foundations subsections renumbered; 0.2.1 archived in archive/ch12-v0.2.1-rules/)"
---

# Chapter 12 — SAML 2.0

## Chapter overview

The Security Assertion Markup Language 2.0, an OASIS Standard since March 2005, is the federation protocol of the enterprise. OpenID Connect has replaced it for new consumer and mobile work, but workforce single sign-on to SaaS applications, partner portals, government and education federations, and many banking B2B integrations still run on SAML in 2026, and they will for years. An architect therefore needs to read a SAML response, configure a service provider correctly and, above all, know where SAML implementations break: almost every serious SAML vulnerability is a gap between *what was signed* and *what was read*.

This chapter covers the architecture (assertions, protocols, bindings, profiles, metadata), XML Signature and Encryption as SAML uses them, SP- and IdP-initiated single sign-on, Single Logout, and the attack classes that keep recurring. Lab 07 builds a minimal IdP and a hardened SP and attacks it.

## Learning objectives

After studying this chapter you will be able to:

1. Name SAML's four building blocks and how assertions, protocols, bindings and profiles combine in Web Browser SSO.
2. Read a SAML Response and say which element each validation check applies to.
3. Configure an SP: metadata, pinned signing certificate, ACS URL, audience, NameID format, signing and encryption requirements.
4. Explain SP-initiated and IdP-initiated SSO and the risks of unsolicited responses.
5. Explain XML signature wrapping, comment injection, parser differentials and XXE, and the defences against each.

## 12.1 Why

### 12.1.1 Historical background

Before SAML, web single sign-on was sold as proprietary web access management: an agent on each web server and a session cookie scoped to the organisation's DNS domain. It worked inside one company and one vendor's product, and stopped at both boundaries — a partner or a hosted application in another domain could not read the cookie, and each vendor's protocol interoperated only with itself. SAML was created to carry the authentication result across those boundaries in a signed, standard message. SAML 1.0 (2002) and 1.1 (2003) came from OASIS's Security Services Technical Committee; the Liberty Alliance's ID-FF and Internet2's Shibboleth added federation and privacy features, and SAML 2.0 (March 2005) merged the three. SAML became the default for enterprise SSO through the 2000s and 2010s — and the subject of a long line of security research: in 2012 Somorovsky and colleagues found critical XML signature wrapping vulnerabilities in 11 of the 14 major SAML frameworks they analysed; in 2018 Duo Security showed that XML comments inside a NameID let attackers truncate identities in several libraries; in 2024 and 2025 ruby-saml suffered critical signature bypasses (CVE-2024-45409, then CVE-2025-25291 and CVE-2025-25292), the latter caused by using two different XML parsers during signature verification.

### 12.1.2 Problems being solved

- **Cross-domain single sign-on** for browsers: one authentication at an IdP gives access to many SPs in other organisations, without sharing passwords.
- **Attribute exchange**: roles, entitlements and identifiers sent with the authentication, under the IdP's signature.
- **Trust at scale**: metadata documents publish endpoints and keys so that hundreds of partners can federate without bilateral configuration of each detail.

## 12.2 Foundations

### 12.2.1 Where this sits

<!-- html-figure: ch12-where -->
<!-- static-only -->
![Figure 12.0 — Where SAML 2.0 sits in the federation trust architecture (CD-4)](../../diagrams/canonical/CD-4.svg)

Highlighted in the interactive edition: Employee; Workforce IdP (C-01); Vendor key custody; SaaS applications; Internal apps; Partner user; Partner IdP; Federation broker (C-06); Partner portals.
<!-- /static-only -->

*Figure 12.0 — Where SAML 2.0 sits in the federation trust architecture (CD-4).*

Figure 12.0 highlights the two places Enterprise One still speaks SAML. Inside, the workforce IdP C-01 (Entra ID) is the SAML identity provider for SaaS applications and internal service providers that do not support OpenID Connect (flow AF-02, TB-2W); its signing keys are vendor-held, so SPs pin certificates published in C-01's metadata. At the partner boundary TB-7, the federation broker C-06 is a SAML service provider to partner IdPs that only speak SAML and re-issues OIDC tokens to partner portals (AF-06; Chapter 17). What crosses each edge is a signed `<Assertion>` inside a `<Response>`, carried by the browser with the HTTP-POST binding; what anchors it is metadata — entity IDs, endpoints and certificates — exchanged in advance (Section 12.4.3). Upstream of C-01 is authentication (Part II): SAML only conveys its result in `AuthnContextClassRef`. Downstream, each SP turns the assertion into its own session (Chapter 10); provisioning of the accounts the assertions refer to is SCIM's job (Chapter 19). Chapter 17 places SAML in the full federation picture, including the flagship SaaS walkthrough FS-03; Chapter 16 is the OpenID Connect alternative; Chapter 12A covers the JSON token formats that replace XML signatures there.

### 12.2.2 Before you read

- **Chapter 2** — identity, authentication and authorization as separate functions; SAML carries the result of authentication across organisations.
- **Chapter 4A** — signatures and certificates; XML Signature applies them to documents.
- **Chapter 10** — sessions; a SAML assertion is a one-time proof that the SP turns into its own session.

### 12.2.3 Key terms

| Term | Meaning |
|---|---|
| IdP / SP | Identity provider (asserting party) / service provider (relying party) |
| Assertion | Signed statements about a subject: authentication, attributes, authorization decisions |
| Binding | How a message travels: HTTP-Redirect, HTTP-POST, HTTP-Artifact, SOAP |
| Profile | A use case combining assertions, protocols and bindings (Web Browser SSO, Single Logout) |
| Metadata | XML describing an entity's ID, endpoints and certificates |
| ACS | Assertion Consumer Service: the SP endpoint that receives responses |
| C14N | Canonicalization: the normalisation applied before signing XML |

*Table 12.1 — Key terms — SAML 2.0.*

## 12.3 Mental models

### 12.3.1 The browser is a courier, not a trusted party

Every SAML message in Web Browser SSO passes through the user's browser, which can read and change it.

**Rule:** anything the SP relies on must be inside a signature it verifies.

### 12.3.2 Signed is not the same as read

XML lets the element you verified and the element you read be different nodes. Every major SAML vulnerability exploits that gap.

**Rule:** verify, then process only the node the verifier returns — never re-query the original document.

### 12.3.3 Trust lives in metadata

Keys and endpoints come from metadata exchanged out of band, not from the message.

**Rule:** pin the IdP signing certificate and the SP's ACS URLs from metadata; ignore `KeyInfo` and unregistered URLs.

### 12.3.4 An assertion is a ticket, not a session

The SP consumes an assertion once and creates its own session; replaying the ticket must fail.

**Rule:** short validity, `InResponseTo`, a replay cache — and session rules from Chapter 10 afterwards.

## 12.4 Mechanics

### 12.4.1 Architecture: four building blocks

| Block | What it defines | Examples |
|---|---|---|
| **Assertions** | Statements an IdP (asserting party) makes about a subject | Authentication, attribute and authorization decision statements |
| **Protocols** | Request/response messages | AuthnRequest/Response, LogoutRequest/LogoutResponse, ArtifactResolve, AttributeQuery |
| **Bindings** | How messages travel over transports | HTTP-Redirect, HTTP-POST, HTTP-Artifact, SOAP |
| **Profiles** | Combinations of the above for a use case | Web Browser SSO, Single Logout, ECP |

*Table 12.2 — Architecture: four building blocks.*

Plus **metadata**, an XML document per entity listing its entity ID, endpoints, supported bindings and certificates. The relying party is the **service provider (SP)**; the asserting party is the **identity provider (IdP)**.

### 12.4.2 Assertions and statements

An assertion carries an Issuer, an optional signature, a Subject (a `NameID` plus one or more `SubjectConfirmation` elements), Conditions (validity window, audience restriction, optionally `OneTimeUse`), and statements:

- **Authentication statement** (`AuthnStatement`): when and how the subject authenticated (`AuthnInstant`, `AuthnContextClassRef`) and a `SessionIndex` for logout.
- **Attribute statement**: named attributes with values.
- **Authorization decision statement**: whether the subject may perform an action on a resource. Defined but rarely used; authorisation moved to XACML and later to policy engines (Part IV).

The NameID format matters for privacy and stability: **persistent** (an opaque, pairwise identifier per SP), **transient** (a new value each session), or **emailAddress** (readable but changes when people change names, and correlatable across SPs). Prefer persistent pairwise identifiers for account linking.

### 12.4.3 Metadata

Metadata is where trust lives. An SP's metadata gives its entity ID, ACS URLs with bindings and index, NameID formats and its own signing and encryption certificates; the IdP's gives SSO and SLO endpoints and the **signing certificates the SP must use**. Rules: exchange metadata out of band or fetch it over TLS and verify its own signature (aggregated federation metadata is signed by the federation operator); pin the IdP signing certificate from metadata and never accept a certificate from the message's `KeyInfo`; publish the next certificate before rolling over; and reject ACS URLs in an AuthnRequest that are not in the SP's registered metadata (otherwise an IdP can be made to post assertions to an attacker).

### 12.4.4 XML Signature and XML Encryption

SAML signs with W3C XML Signature, usually **enveloped** signatures over the Response, the Assertion, or both, with a `Reference` pointing to the element's `ID`, **exclusive canonicalization** so that the signed element can move between documents, and RSA-SHA256 or ECDSA-SHA256. SHA-1 must be refused. Canonicalization (C14N) is where complexity hides: it normalises namespaces, whitespace and attribute order, and it discards comments — which is why a comment inside a NameID changes what a naive parser reads without changing the signature.

**What to require.** The SP must require a valid signature over every assertion it uses (a signed Response with an unsigned Assertion is acceptable only if the SP processes the assertion as part of the verified Response tree); and it must continue processing *only the element the verifier returns as signed*, never re-query the original document. Figure 12.1 shows what the signature covers and how wrapping exploits the difference.

<!-- html-figure: ch12-anatomy -->
<!-- static-only -->
*Figure 12.1 — Anatomy of a SAML Response and a signature-wrapping attack. Interactive in the HTML edition.*

| Element | SP check |
|---|---|
| Response `Destination`, `InResponseTo` | Equals the ACS URL; matches a pending AuthnRequest |
| Response `Issuer`, `Status` | IdP entity ID; Success |
| Assertion `ds:Signature` | Valid with the certificate pinned from metadata; `Reference` covers this Assertion |
| Assertion `Issuer` | IdP entity ID (read from the signed element) |
| Subject `NameID`, bearer `SubjectConfirmationData` | NameID read after canonicalization; Recipient = ACS URL, NotOnOrAfter, InResponseTo |
| `Conditions` | Time window with small skew; Audience = SP entity ID |
| `AuthnStatement`, `AttributeStatement` | Assurance mapping and attribute filtering by agreement |
| Attack: extra unsigned Assertion | Exactly one assertion; process only the signed element |
<!-- /static-only -->

**XML Encryption** protects assertions or attributes from the browser and from anyone who sees the POST. Use XML Encryption 1.1 with AES-GCM: the older AES-CBC mode is vulnerable to padding-oracle style attacks published by Jager and Somorovsky at ACM CCS 2011, *How to Break XML Encryption*. Encrypt to the SP's encryption certificate from its metadata; decryption happens before signature verification of the inner assertion, which must still be signed.

Listing 12.1 shows the SP's entry point in Lab 07: refuse DTDs, check the envelope, require exactly one assertion, verify with the pinned certificate, and hand only the signed element to the remaining checks.

*Listing 12.1 — Consuming a SAML Response (excerpt of `labs/lab-07-saml-sso/src/saml_lab.py`; Python 3.13; teaching code; signature verification delegated to signxml)*

```python
def consume(self, saml_response_b64: str, now: float) -> dict:
    raw = base64.b64decode(saml_response_b64, validate=True)
    # The parser configuration (PARSER: no DTD loading, no entity resolution, no network) is the real XXE control.
    # The byte test is a cheap early refusal that UTF-16 input bypasses, so the parsed tree is checked as well.
    if b"<!DOCTYPE" in raw or b"<!ENTITY" in raw:
        raise SamlError("DTDs are not allowed")
    try:
        doc = etree.fromstring(raw, PARSER)
    except etree.XMLSyntaxError as exc:
        raise SamlError(f"malformed XML: {exc}") from exc
    if doc.getroottree().docinfo.internalDTD is not None or doc.getroottree().docinfo.doctype:
        raise SamlError("DTDs are not allowed")
    if doc.tag != f"{{{NS['samlp']}}}Response":
        raise SamlError("not a SAML Response")
    # Destination and Status sit on the Response envelope, which is unsigned when only the Assertion is signed:
    # early refusals only. The binding checks (Recipient, InResponseTo) are read from the signed assertion.
    if doc.get("Destination") != self.acs_url:
        raise SamlError("wrong Destination")
    code = doc.find("samlp:Status/samlp:StatusCode", NS)
    if code is None or code.get("Value") != SUCCESS:
        raise SamlError("IdP returned an error status")
    if doc.find(".//saml:EncryptedAssertion", NS) is not None:
        raise SamlError("EncryptedAssertion: decrypt with the SP's key before validation (not implemented in this lab)")
    assertions = doc.findall(".//saml:Assertion", NS)
    if len(assertions) != 1:
        raise SamlError("exactly one assertion required")
    # Verify the signature with the pinned certificate and continue ONLY with what the signature covers.
    try:
        result = XMLVerifier().verify(etree.tostring(assertions[0]), x509_cert=self.idp_cert_pem, expect_references=1,
                                      parser=PARSER)
    except (InvalidSignature, InvalidInput) as exc:            # bad, missing or malformed signature
        raise SamlError(f"assertion signature invalid: {exc}") from exc
    a = result.signed_xml
    if a.tag != f"{{{NS['saml']}}}Assertion":
        raise SamlError("signature does not cover an Assertion")
    return self._check_assertion(a, doc.get("InResponseTo"), now)
```

`_check_assertion` then reads the bearer `SubjectConfirmationData` from the signed assertion: `Recipient` must equal the ACS URL, and its `InResponseTo` must match a pending `AuthnRequest`. The envelope's `InResponseTo` is only cross-checked against it, because the envelope is unsigned when only the assertion is signed. The lab refuses an `EncryptedAssertion` rather than decrypting it; a production SP decrypts with its own key (Section 12.4.4) and then applies the same checks to the decrypted assertion.

## 12.5 End-to-end flows

### 12.5.1 Protocols, bindings and profiles

The Web Browser SSO profile uses an `AuthnRequest` sent by **HTTP-Redirect** (deflated, base64-encoded in the URL, signed with query parameters) and a `Response` returned by **HTTP-POST** (an auto-submitting HTML form, because responses are too large for URLs). The **HTTP-Artifact** binding sends a short reference instead and lets the SP fetch the message over a back channel (SOAP), keeping the assertion out of the browser. Figure 12.2 plays both variants of SSO.

<!-- html-figure: ch12-sso -->
<!-- static-only -->
*Figure 12.2 — SP-initiated and IdP-initiated Web Browser SSO. Interactive in the HTML edition.*

| Step | From → to | Message | Binding |
|---|---|---|---|
| 1 | Browser → SP | Request for protected page | — |
| 2 | SP → browser → IdP | AuthnRequest (ID, Issuer, ACS URL), RelayState | HTTP-Redirect, query-string signature |
| 3 | IdP | Authenticate user or reuse IdP session | — |
| 4 | IdP → browser → SP | Response with signed Assertion | HTTP-POST to ACS |
| 5 | SP | Validate; create SP session; redirect to RelayState | — |
| IdP-initiated | IdP → browser → SP | Unsolicited Response (no InResponseTo); steps 1–2 absent | HTTP-POST |
<!-- /static-only -->

**IdP-initiated SSO** starts at the IdP (a portal tile). It is convenient but the response is unsolicited: the SP cannot link it to a request, which enables login CSRF (an attacker posts their own valid response so the victim works inside the attacker's account) and widens the window for replayed responses. Prefer SP-initiated flows started from the portal link; where IdP-initiated SSO is required, enable it per IdP and keep strict replay caching and short validity. Lab 07 refuses unsolicited responses unless configured.

### 12.5.2 Single Logout

Single Logout (SLO) ends the IdP session and the sessions at every SP that used it. The IdP sends a `LogoutRequest` naming the NameID and `SessionIndex` to each SP, by front channel (browser redirects in sequence) or back channel (SOAP), and collects `LogoutResponse` messages. Front-channel SLO breaks as soon as one SP is unreachable or the user closes the tab, and browser third-party cookie restrictions make iframe variants unreliable (Chapter 10). Treat SAML SLO as best effort: keep SP sessions short, and use back-channel mechanisms or Shared Signals/CAEP for revocation that matters. Figure 12.3 shows the SP-initiated sequence.

```mermaid
sequenceDiagram
    autonumber
    participant B as Browser
    participant S1 as SP 1 (where the user clicked logout)
    participant I as IdP
    participant S2 as SP 2
    B->>S1: click "Sign out"
    S1->>S1: end local session
    S1-->>B: redirect with LogoutRequest (NameID, SessionIndex)
    B->>I: LogoutRequest
    I->>I: find all SPs in this IdP session
    I-->>B: redirect with LogoutRequest for SP 2
    B->>S2: LogoutRequest
    S2->>S2: end session for SessionIndex
    S2-->>B: redirect with LogoutResponse
    B->>I: LogoutResponse from SP 2
    I->>I: end IdP session
    I-->>B: redirect with LogoutResponse for SP 1
    B->>S1: LogoutResponse (status Success or PartialLogout)
```
<!-- html-figure: ch12-mmd-1 -->

*Figure 12.3 — SP-initiated Single Logout over the front channel. If any hop fails, the user may remain signed in elsewhere; the IdP reports PartialLogout.*

### 12.5.3 SP-initiated SSO to an internal application: a complete walkthrough

An employee opens the internal treasury reporting application, a Java service provider built on Spring Security SAML2, which trusts the workforce IdP C-01 (flow AF-02). The SaaS version of this journey, with provisioning and conditional access, is flagship scenario FS-03 in Chapter 17; this walkthrough stays at the level of the SAML messages and the checks on them (Figures 12.1 and 12.2).

1. **Protected request.** The browser requests `https://treasury-reports.enterprise-one.example/` with no SP session. The SP creates an `AuthnRequest` with a fresh `ID`, its entity ID as `Issuer` and its Assertion Consumer Service (ACS) URL, stores the `ID` as pending, and redirects the browser to C-01's SSO endpoint with the HTTP-Redirect binding (deflated, base64-encoded, signed query string) plus a `RelayState` naming the requested page.
2. **IdP checks the request.** C-01 looks up the SP's entity ID in its configuration, verifies the request signature with the SP's registered certificate, and confirms that the ACS URL is one registered for that SP. An unknown ACS URL is refused — otherwise the IdP could be made to post an assertion to an attacker.
3. **Authentication.** C-01 reuses the employee's existing session or authenticates her with her device-bound passkey (Chapter 8, FS-02), and applies Conditional Access (Chapter 40).
4. **Assertion.** C-01 builds a `Response` containing one `Assertion`: `Issuer` = C-01's entity ID; `Subject` with a persistent pairwise `NameID` and bearer `SubjectConfirmationData` (Recipient = the ACS URL, `InResponseTo` = the request `ID`, `NotOnOrAfter` a few minutes ahead); `Conditions` with a short time window and `AudienceRestriction` = the SP's entity ID; an `AuthnStatement` with the authentication context; and an `AttributeStatement` with the groups agreed for this SP. It signs the assertion with its vendor-held key (RSA-SHA256, exclusive canonicalization), and returns it in an auto-submitting HTML form to the ACS URL (HTTP-POST).
5. **SP validation**, in the order of Listing 12.1 and Figure 12.1: DTDs refused; `Destination` equals the ACS URL and `InResponseTo` matches the pending request, which is then consumed; exactly one assertion; its signature valid with the certificate pinned from C-01's metadata, with SHA-1 refused; from here on only the element the verifier returned as signed is read — `Issuer`, `NameID` after canonicalization, Recipient, `NotOnOrAfter`, `Conditions`, `Audience`; the assertion `ID` is recorded in a replay cache until it expires.
6. **Session.** The SP maps the NameID to its local account (provisioned through SCIM, Chapter 19), maps groups to roles (Chapter 22), creates its own session with a `__Host-` cookie (Chapter 10) and redirects to the `RelayState` page.
7. **Records.** C-01 logs the issuance (SP, NameID, assertion ID); the SP logs the validation outcome with the assertion ID. Both reach SIEM/ITDR C-29 through the logging pipeline C-38, where assertions issued per user per hour and assertions with no matching sign-in are watched (Section 12.8.2).

**Failure branch 1 — signature wrapping.** An attacker with a legitimate low-privilege account captures her own valid `Response`, inserts a second, unsigned assertion naming a treasury administrator, and moves the signed assertion where a naive library would still find it for verification but not for processing. At step 5 the check "exactly one assertion" refuses the document; a library that skipped that check would still read identity only from the element the verifier returned as signed, so the forged assertion is never read (Figure 12.1, attack row). The refusal is logged with the account that submitted it.

**Failure branch 2 — Golden SAML.** If an attacker obtains a signing key the SP trusts — for a self-hosted IdP, by compromising its key store; for C-01, a vendor incident — he can sign any assertion for any user and skip steps 1–3 entirely, posting an unsolicited response. This SP refuses unsolicited responses (no matching `InResponseTo`), which forces the attacker to start a real SP-initiated flow, but the signature checks of step 5 all pass. Detection at step 7 — an assertion accepted by the SP with no matching issuance at C-01 — is the control that remains, followed by certificate replacement in every SP's metadata (Chapter 4A, Section 4A.5.2; Chapter 56).

## 12.6 Failure modes

### 12.6.1 Operational failure modes

| Failure | Why it happens | Effect | Mitigation |
|---|---|---|---|
| Signing certificate expiry | IdP certificate expires without rollover | All SSO to the SP fails | Monitor expiry; publish the next certificate in metadata before switching |
| Metadata drift | Endpoints or keys changed on one side only | Signature or endpoint errors | Automated metadata refresh with signature checks; change notifications |
| Clock skew | Unsynchronised servers | Assertions rejected as not yet valid or expired | NTP; small allowed skew (minutes) |
| NameID change | Email-based NameID after a name change | Duplicate or orphaned accounts | Persistent, immutable identifiers |
| Partial Single Logout | One SP unreachable, tab closed | User still signed in elsewhere | Short SP sessions; back-channel revocation |
| Large responses | Many attributes or groups | Proxy or browser POST limits exceeded | Filter attributes per SP; group claims by reference |

*Table 12.3 — Operational failure modes — SAML 2.0.*

### 12.6.2 Common mistakes

- Verifying a signature, then reading the assertion by XPath from the original document.
- Trusting the certificate in `KeyInfo`.
- Accepting unsigned assertions when the Response is signed, without processing within the verified tree.
- Leaving IdP-initiated SSO enabled everywhere.
- Using email NameIDs as permanent account keys.
- Allowing SHA-1 or AES-CBC.
- Parsing SAML with DTDs enabled.
- Treating front-channel SLO as reliable revocation.

## 12.7 Trade-offs

### 12.7.1 Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| Protocol for a new integration | SAML · OpenID Connect | OIDC for new and mobile integrations; SAML where the partner or SaaS only supports it | Running two protocols |
| SSO initiation | SP-initiated · IdP-initiated | SP-initiated; IdP-initiated only per partner that needs portal tiles | Login CSRF and replay exposure for IdP-initiated |
| What to sign | Assertion · Response · both | Always the assertion; both where partners expect it | — |
| Encryption | None (TLS only) · XML Encryption (AES-GCM) | Encrypt when attributes are personal or sensitive, or pass through third parties | Key management; debugging is harder |
| Binding for responses | HTTP-POST · HTTP-Artifact | POST by default; Artifact to keep assertions out of the browser | Back-channel connectivity |
| NameID | Persistent · transient · email | Persistent pairwise | Account linking needs care |

*Table 12.4 — Design decisions — SAML 2.0.*

### 12.7.2 Comparison with OpenID Connect

OIDC (Chapter 16) carries the same idea — an IdP vouching for a user to a relying party — with JSON tokens, simpler signatures (JWS, Chapter 12A), mobile and API support, and dynamic discovery. SAML keeps its place through installed base, rich attribute exchange and mature federation metadata (Chapter 17).

### 12.7.3 When not to use it

SAML is mature and widely deployed; it is also the federation protocol with the worst security record in libraries. Do not choose it in these cases:

- **New integrations where both sides support OpenID Connect.** OIDC gives the same SSO with JSON tokens and JWS signatures that are far harder to get wrong than XML Signature with canonicalization, plus discovery and mobile support (Section 12.7.2, Chapter 16). Enterprise One uses SAML only where a SaaS or partner supports nothing else (Section 12.8.1).
- **Mobile apps and APIs.** SAML's bindings assume a browser and HTML forms; the Enhanced Client or Proxy profile exists but is rarely supported. Use OAuth 2.0 and OIDC (Chapters 13–16).
- **API authorization.** A SAML assertion is an authentication statement for a browser session, not an access token. Using it as a bearer credential for API calls (or the SAML bearer grant, RFC 7522, outside narrow legacy bridges) carries a large, long-lived, replayable artefact to places that should see an audience-restricted, short-lived token (Chapter 15 for token exchange).
- **Hand-written SAML processing.** Signature wrapping, comment truncation and parser differentials have broken mature libraries repeatedly (Section 12.1.1). If you must consume SAML, use a maintained library, one parser, exactly one assertion and only the signed element (Listing 12.1) — never your own XML signature code.
- **IdP-initiated SSO as the default.** Unsolicited responses enable login CSRF and widen replay windows (Section 12.5.1). Enable it only per SP that requires portal tiles.
- **Single Logout as the revocation mechanism.** Front-channel SLO is fragile across many SPs and browsers that block third-party cookies (Section 12.5.2). Use short SP sessions, and Shared Signals where SPs can receive them (Chapter 40A).

## 12.8 Production reality

### 12.8.1 Architecture at Enterprise One

- **Workforce SaaS (C-01, TB-2W).** Microsoft Entra ID is the SAML IdP for SaaS applications that do not support OIDC. Each enterprise application uses SP-initiated SSO, a persistent or immutable-ID NameID, signed assertions with SHA-256, and certificate rollover notices to application owners. IdP-initiated tiles are allowed only for applications that require them.
- **Partner portals (C-06, TB-7).** The Keycloak broker acts as SAML SP towards partner IdPs that only speak SAML, and re-issues OIDC tokens internally (protocol translation, Chapter 17). Partner metadata is fetched over TLS, signature-checked, and changes require approval.
- **Encryption.** Assertions to external SPs carrying customer or employee attributes are encrypted with AES-GCM.
- **Key custody (TB-9).** Entra holds its signing keys (vendor-held, Chapter 4); Keycloak's SAML signing keys follow the recorded exception and are rotated annually with overlapping certificates.
- **Libraries.** Internal Java SPs use Spring Security SAML2 (OpenSAML underneath), kept current; no hand-written XML signature code anywhere.

### 12.8.2 Operations and monitoring

Track certificate expiry for every IdP and SP relationship, metadata changes, signature and audience failures per partner, unsolicited-response volumes, and assertions issued per user per hour at the IdP (a Golden SAML or misissuance signal). Library versions belong in the vulnerability management inventory: SAML library CVEs are frequently critical.

## 12.9 Security

| Threat | Control | Residual risk |
|---|---|---|
| Forged or modified assertion | Signature with pinned certificate; process signed element only | Library bugs (keep current) |
| Signature wrapping / parser differential | Maintained library; one parser; exactly-one-assertion; DTDs off | Undiscovered differentials |
| Stolen IdP signing key (Golden SAML) | HSM or vendor-held keys; issuance logging and anomaly detection | Detection lag |
| Replay and login CSRF | InResponseTo, replay cache, short validity, SP-initiated | IdP-initiated apps |
| Assertion disclosure in browser | HTTPS; XML Encryption (AES-GCM) for sensitive attributes; Artifact binding where needed | Logs that capture POST bodies |
| Rogue ACS URL | ACS URLs only from registered metadata | Metadata tampering (sign metadata) |
| Stale sessions after logout | Short SP sessions; CAEP/back-channel revocation | Front-channel SLO failures |

*Table 12.5 — Threats and controls — SAML 2.0.*

### 12.9.1 SAML security vulnerabilities

| Class | How it works | Defence |
|---|---|---|
| Signature wrapping (XSW) | Insert a forged unsigned element; the signature still verifies over the genuine one, the SP reads the forged one | Exactly one assertion; process only the verifier's signed output; schema validation; maintained library |
| Parser differentials | Two parsers (or verifier and reader) see different trees — DOCTYPE or namespace tricks (ruby-saml CVE-2025-25291/25292) | One parser for verify and read; refuse DTDs; keep the library current |
| Comment injection | `<NameID>alice@bank.example<!---->.evil.test</NameID>` canonicalizes to the full value but naive text extraction returns the prefix | Read text from the canonicalized signed element; reject comments in identifiers |
| Missing or optional signature checks | SP accepts unsigned assertions, or any signature, or a certificate from `KeyInfo` | Require signatures; pin the IdP certificate from metadata |
| XXE and entity expansion | DTDs read local files, reach internal URLs or exhaust memory | Disable DTDs and external entities in the parser |
| Replay | A captured response is posted again | Short validity, `InResponseTo`, assertion ID cache |
| Audience / Recipient confusion | An assertion for SP A is accepted by SP B | Check Audience and Recipient against this SP |
| Login CSRF via unsolicited responses | Attacker's valid response posted into the victim's browser | SP-initiated flows; IdP-initiated only where needed |
| Weak algorithms, CBC encryption | SHA-1 signatures, AES-CBC padding oracles | RSA/ECDSA with SHA-256; AES-GCM |
| Golden SAML | Stolen IdP signing key mints assertions for any user | HSM-held signing keys, monitoring of token issuance (Chapters 4A, 54) |

*Table 12.6 — SAML security vulnerabilities.*

## 12.10 Practice

### 12.10.1 Practical implementation: Lab 07

Lab 07 (`labs/lab-07-saml-sso/`) contains a minimal IdP that signs assertions with signxml (exclusive C14N, RSA-SHA256) and an SP that applies the checks of Section 12.4.4. Its 15 tests cover SP- and IdP-initiated SSO and attack each check: tampered attribute, attacker-signed and unsigned assertions, signature wrapping, comment injection, XXE, wrong audience and destination, expiry, replay, unsolicited responses, mismatched InResponseTo and error status. The recorded deviation: the plan used Spring Security SAML2 with Keycloak; this version is Python so every check is visible. Run `make test`.

### 12.10.2 Exercises

1. Extend Lab 07's IdP to sign the Response as well as the Assertion, and add a test where the Response signature is valid but the Assertion was swapped. Which check catches it?
2. Write the SP metadata (entity ID, ACS with HTTP-POST binding, signing and encryption certificates) for an Enterprise One partner portal, and list what the partner's IdP must check against it.
3. Add a NotBefore check that rejects assertions issued more than five minutes in the future, and justify the clock-skew value.
4. Read the GitHub Security Lab write-up of CVE-2025-25291 and explain why using one parser for both verification and extraction prevents it.
5. Design the certificate rollover for Keycloak's SAML signing key across 40 partner SPs without downtime.

### 12.10.3 Investigation

Study CVE-2025-25291 using GitHub Security Lab's write-up. Draw the two parse trees the library built, mark the node that was verified and the node that was read, and explain which single design rule from Section 12.3.2 would have made the bug impossible.

### 12.10.4 Architecture challenge

Enterprise One's Keycloak broker federates with 60 corporate customers' IdPs over SAML for its treasury portal, each with its own certificates, attribute names and NameID choices. Design the onboarding and operation of these federations: metadata intake and validation, attribute mapping to internal roles, certificate rollover without outages, per-partner IdP-initiated policy, and the monitoring that detects a partner IdP sending unexpected roles.

### 12.10.5 Review questions

1. What are SAML's four building blocks, and which combination is Web Browser SSO?
2. Why does the AuthnRequest use HTTP-Redirect and the Response HTTP-POST?
3. What does exclusive canonicalization make possible, and what does canonicalization do to comments?
4. How does signature wrapping work, and what two SP rules defeat it?
5. Why is IdP-initiated SSO riskier than SP-initiated SSO?
6. Why is front-channel Single Logout unreliable?

## Key takeaways

- SAML is still the workforce and B2B federation workhorse; know it well enough to configure and audit it.
- Trust comes from metadata: pin the IdP's signing certificate and registered ACS URLs.
- Verify, then use only what was signed; require exactly one assertion and refuse DTDs.
- Prefer SP-initiated SSO, persistent pairwise NameIDs, SHA-256 signatures and AES-GCM encryption.
- Use a maintained library, keep it patched, and treat SLO as best effort.

## Further reading

- OASIS, SAML 2.0 *Profiles* §4.1 (Web Browser SSO) and *Core* §2–3 — the processing rules behind the checks in Figure 12.1.
- Somorovsky et al., *On Breaking SAML* (USENIX Security 2012) — the systematic study of signature wrapping.
- GitHub Security Lab's ruby-saml write-up (March 2025) — a modern parser-differential bypass, used in Section 12.10.3.

## Official references

- OASIS, *Security Assertion Markup Language (SAML) V2.0* (Core, Bindings, Profiles, Metadata), OASIS Standard, March 2005 [OASIS-SAML2].
- W3C, *XML Signature Syntax and Processing Version 1.1*; *XML Encryption Syntax and Processing Version 1.1*; *Exclusive XML Canonicalization* [W3C-XMLDSIG-11] [W3C-XMLENC-11] [W3C-EXC-C14N].
- Somorovsky, J., et al., *On Breaking SAML: Be Whoever You Want to Be*, USENIX Security 2012 [Somorovsky2012SAML]; Jager, T., Somorovsky, J., *How to Break XML Encryption*, ACM CCS 2011 [Jager2011XMLENC].
- GitHub Security Lab, *Sign in as anyone: Bypassing SAML SSO authentication with parser differentials*, March 2025 [GHSL-RUBYSAML-2025].
- Duo Security, XML comment handling vulnerabilities in SAML libraries, February 2018 [DUO-SAML-2018].
