PLAN = {
 "file": "chapters/part-03-federation/ch12-saml-2-0.md",
 "ch": "12", "version": "0.2.0", "status": "TECHNICAL REVIEW",
 "front": ["12.1", "12.2"], "back": ["12.13", "12.14"],
 "parts": [
  ["12.3", "12.4"],
  ["NEW:found"],
  ["NEW:models"],
  ["12.5:intro", "12.5.1", "12.5.2", "12.5.4", "12.5.5"],
  ["12.5.3", "12.5.6"],
  ["NEW:fail", "12.10"],
  ["NEW:trade"],
  ["12.6", "12.9"],
  ["12.7=", "12.5.7"],
  ["12.8", "12.11", "NEW:practice", "12.12"],
 ],
 "new": {
"found": """
### Before you read

- **Chapter 2** — identity, authentication and authorization as separate functions; SAML carries the result of authentication across organisations.
- **Chapter 4A** — signatures and certificates; XML Signature applies them to documents.
- **Chapter 10** — sessions; a SAML assertion is a one-time proof that the SP turns into its own session.

### Key terms

| Term | Meaning |
|---|---|
| IdP / SP | Identity provider (asserting party) / service provider (relying party) |
| Assertion | Signed statements about a subject: authentication, attributes, authorization decisions |
| Binding | How a message travels: HTTP-Redirect, HTTP-POST, HTTP-Artifact, SOAP |
| Profile | A use case combining assertions, protocols and bindings (Web Browser SSO, Single Logout) |
| Metadata | XML describing an entity's ID, endpoints and certificates |
| ACS | Assertion Consumer Service: the SP endpoint that receives responses |
| C14N | Canonicalization: the normalisation applied before signing XML |
""",
"models": """
### The browser is a courier, not a trusted party

Every SAML message in Web Browser SSO passes through the user's browser, which can read and change it.

**Rule:** anything the SP relies on must be inside a signature it verifies.

### Signed is not the same as read

XML lets the element you verified and the element you read be different nodes. Every major SAML vulnerability exploits that gap.

**Rule:** verify, then process only the node the verifier returns — never re-query the original document.

### Trust lives in metadata

Keys and endpoints come from metadata exchanged out of band, not from the message.

**Rule:** pin the IdP signing certificate and the SP's ACS URLs from metadata; ignore `KeyInfo` and unregistered URLs.

### An assertion is a ticket, not a session

The SP consumes an assertion once and creates its own session; replaying the ticket must fail.

**Rule:** short validity, `InResponseTo`, a replay cache — and session rules from Chapter 10 afterwards.
""",
"fail": """
### Operational failure modes

| Failure | Why it happens | Effect | Mitigation |
|---|---|---|---|
| Signing certificate expiry | IdP certificate expires without rollover | All SSO to the SP fails | Monitor expiry; publish the next certificate in metadata before switching |
| Metadata drift | Endpoints or keys changed on one side only | Signature or endpoint errors | Automated metadata refresh with signature checks; change notifications |
| Clock skew | Unsynchronised servers | Assertions rejected as not yet valid or expired | NTP; small allowed skew (minutes) |
| NameID change | Email-based NameID after a name change | Duplicate or orphaned accounts | Persistent, immutable identifiers |
| Partial Single Logout | One SP unreachable, tab closed | User still signed in elsewhere | Short SP sessions; back-channel revocation |
| Large responses | Many attributes or groups | Proxy or browser POST limits exceeded | Filter attributes per SP; group claims by reference |
""",
"trade": """
### Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| Protocol for a new integration | SAML · OpenID Connect | OIDC for new and mobile integrations; SAML where the partner or SaaS only supports it | Running two protocols |
| SSO initiation | SP-initiated · IdP-initiated | SP-initiated; IdP-initiated only per partner that needs portal tiles | Login CSRF and replay exposure for IdP-initiated |
| What to sign | Assertion · Response · both | Always the assertion; both where partners expect it | — |
| Encryption | None (TLS only) · XML Encryption (AES-GCM) | Encrypt when attributes are personal or sensitive, or pass through third parties | Key management; debugging is harder |
| Binding for responses | HTTP-POST · HTTP-Artifact | POST by default; Artifact to keep assertions out of the browser | Back-channel connectivity |
| NameID | Persistent · transient · email | Persistent pairwise | Account linking needs care |

### Comparison with OpenID Connect

OIDC (Chapter 16) carries the same idea — an IdP vouching for a user to a relying party — with JSON tokens, simpler signatures (JWS, Chapter 12A), mobile and API support, and dynamic discovery. SAML keeps its place through installed base, rich attribute exchange and mature federation metadata (Chapter 17).
""",
"practice": """
### Investigation

Study CVE-2025-25291 using GitHub Security Lab's write-up. Draw the two parse trees the library built, mark the node that was verified and the node that was read, and explain which single design rule from Section {{12.3.2}} would have made the bug impossible.

### Architecture challenge

Enterprise One's Keycloak broker federates with 60 corporate customers' IdPs over SAML for its treasury portal, each with its own certificates, attribute names and NameID choices. Design the onboarding and operation of these federations: metadata intake and validation, attribute mapping to internal roles, certificate rollover without outages, per-partner IdP-initiated policy, and the monitoring that detects a partner IdP sending unexpected roles.
""",
 },
}
