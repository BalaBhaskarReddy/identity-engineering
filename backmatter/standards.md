# Standards index

Every standard, specification and framework the book relies on, grouped by family, with status and publication date as checked during writing (status as of November 2026). *Ch*: chapters that use it (bold: the chapter that teaches it). *V*: ✔ verified against the primary source; ◐ from consistent secondary sources or not re-checked; ⚠ volatile — an Internet-Draft, a specification under active revision, or a status not confirmed from a primary source; re-check before relying on it (see [How to use this book](how-to-use.html#notation-and-conventions)). Status abbreviations: PS Proposed Standard, BCP Best Current Practice, Info Informational, I-D Internet-Draft.


### 2.1 OAuth 2.0 family (IETF)

| ID | Title | Status | Published | URL | Ch | V |
|---|---|---|---|---|---|---|
| RFC 6749 | The OAuth 2.0 Authorization Framework | PS | Oct 2012 | https://www.rfc-editor.org/rfc/rfc6749 | **[13](ch13.html)**, [14](ch14.html), [15](ch15.html) | ✔ (number, status, date; Part V 2026-11-23) |
| RFC 6750 | The OAuth 2.0 Authorization Framework: Bearer Token Usage | PS | Oct 2012 | https://www.rfc-editor.org/rfc/rfc6750 | **[13](ch13.html)**, [45](ch45.html) | ◐ |
| RFC 6819 | OAuth 2.0 Threat Model and Security Considerations | Info | Jan 2013 | https://www.rfc-editor.org/rfc/rfc6819 | **[14](ch14.html)** | ◐ |
| RFC 7009 | OAuth 2.0 Token Revocation | PS | Aug 2013 | https://www.rfc-editor.org/rfc/rfc7009 | **[15](ch15.html)**, [56](ch56.html) | ◐ |
| RFC 7521 | Assertion Framework for OAuth 2.0 Client Authentication and Authorization Grants | PS | May 2015 | https://www.rfc-editor.org/rfc/rfc7521 | **[14](ch14.html)**, [34](ch34.html) | ◐ |
| RFC 7522 | SAML 2.0 Profile for OAuth 2.0 Client Authentication and Authorization Grants | PS | May 2015 | https://www.rfc-editor.org/rfc/rfc7522 | [15](ch15.html), [17](ch17.html) | ◐ |
| RFC 7523 | JWT Profile for OAuth 2.0 Client Authentication and Authorization Grants | PS | May 2015 | https://www.rfc-editor.org/rfc/rfc7523 | **[14](ch14.html)**, [15](ch15.html), [34](ch34.html) | ✔ (number, status, date; Part V 2026-11-23) |
| RFC 7591 | OAuth 2.0 Dynamic Client Registration Protocol | PS | Jul 2015 | https://www.rfc-editor.org/rfc/rfc7591 | **[15](ch15.html)**, [52A](ch52a.html) | ◐ |
| RFC 7592 | OAuth 2.0 Dynamic Client Registration Management Protocol | Experimental | Jul 2015 | https://www.rfc-editor.org/rfc/rfc7592 | [15](ch15.html) | ◐ |
| RFC 7636 | Proof Key for Code Exchange by OAuth Public Clients (PKCE) | PS | Sep 2015 | https://www.rfc-editor.org/rfc/rfc7636 | **[14](ch14.html)**, [46](ch46.html) | ◐ |
| RFC 7662 | OAuth 2.0 Token Introspection | PS | Oct 2015 | https://www.rfc-editor.org/rfc/rfc7662 | **[15](ch15.html)**, [45](ch45.html) | ◐ |
| RFC 8252 | OAuth 2.0 for Native Apps | BCP 212 | Oct 2017 | https://www.rfc-editor.org/rfc/rfc8252 | **[46](ch46.html)** | ✔ (BCP 212 membership; §6, §7.1–7.3, §8.3, §8.12 verified) |
| RFC 8414 | OAuth 2.0 Authorization Server Metadata | PS | Jun 2018 | https://www.rfc-editor.org/rfc/rfc8414 | **[13](ch13.html)**, [16](ch16.html) | ◐ |
| RFC 8628 | OAuth 2.0 Device Authorization Grant | PS | Aug 2019 | https://www.rfc-editor.org/rfc/rfc8628 | **[13](ch13.html)**, [46](ch46.html) | ◐ |
| RFC 8693 | OAuth 2.0 Token Exchange | PS | Jan 2020 | https://www.rfc-editor.org/rfc/rfc8693 | **[15](ch15.html)**, [30](ch30.html), [34](ch34.html), [47](ch47.html), [52](ch52.html) | ✔ (number, status, date; Part V 2026-11-23) |
| RFC 8705 | OAuth 2.0 Mutual-TLS Client Authentication and Certificate-Bound Access Tokens | PS | Feb 2020 | https://www.rfc-editor.org/rfc/rfc8705 | **[14](ch14.html)**, [31](ch31.html), [34](ch34.html) | ✔ (number, status, date; Part V 2026-11-23) |
| RFC 8707 | Resource Indicators for OAuth 2.0 | PS | Feb 2020 | https://www.rfc-editor.org/rfc/rfc8707 | **[15](ch15.html)**, [45](ch45.html), [52A](ch52a.html) | ◐ |
| RFC 9068 | JSON Web Token (JWT) Profile for OAuth 2.0 Access Tokens | PS | Oct 2021 | https://www.rfc-editor.org/rfc/rfc9068 | **[12A](ch12a.html)**, [45](ch45.html) | ◐ |
| RFC 9101 | The OAuth 2.0 Authorization Framework: JWT-Secured Authorization Request (JAR) | PS | Aug 2021 | https://www.rfc-editor.org/rfc/rfc9101 | **[14](ch14.html)**, [20](ch20.html) | ◐ |
| RFC 9126 | OAuth 2.0 Pushed Authorization Requests (PAR) | PS | Sep 2021 | https://www.rfc-editor.org/rfc/rfc9126 | **[14](ch14.html)**, [15](ch15.html), [20](ch20.html) | ◐ |
| RFC 9207 | OAuth 2.0 Authorization Server Issuer Identification | PS | Mar 2022 | https://www.rfc-editor.org/rfc/rfc9207 | **[14](ch14.html)**, [52A](ch52a.html) | ◐ |
| RFC 9396 | OAuth 2.0 Rich Authorization Requests (RAR) | PS | May 2023 | https://www.rfc-editor.org/rfc/rfc9396 | **[15](ch15.html)**, [20](ch20.html), [28](ch28.html) | ◐ |
| RFC 9449 | OAuth 2.0 Demonstrating Proof of Possession (DPoP) | PS | Sep 2023 | https://www.rfc-editor.org/rfc/rfc9449 | **[14](ch14.html)**, [46](ch46.html) | ◐ |
| RFC 9470 | OAuth 2.0 Step Up Authentication Challenge Protocol | PS | Sep 2023 | https://www.rfc-editor.org/rfc/rfc9470 | **[7](ch07.html)**, [45](ch45.html) | ◐ |
| RFC 9635 | Grant Negotiation and Authorization Protocol (GNAP) | PS | Oct 2024 | https://www.rfc-editor.org/rfc/rfc9635 | **[15](ch15.html)**, [28](ch28.html) | ✔ (2026-11-23) |
| RFC 9700 | Best Current Practice for OAuth 2.0 Security | BCP 240 | Jan 2025 | https://www.rfc-editor.org/rfc/rfc9700 | **[14](ch14.html)**, all OAuth chapters | ✔ (number) ◐ (BCP no.) |
| RFC 9701 | JSON Web Token (JWT) Response for OAuth Token Introspection | PS | Jan 2025 | https://www.rfc-editor.org/rfc/rfc9701 | **[15](ch15.html)** | ◐ |
| RFC 9728 | OAuth 2.0 Protected Resource Metadata | PS | Apr 2025 | https://www.rfc-editor.org/rfc/rfc9728 | **[15](ch15.html)**, [45](ch45.html), [52A](ch52a.html) | ✔ (Apr 2025, fields and §3.3/§5.1 verified) |
| RFC 10017 | OAuth 2.0 for Browser-Based Applications | BCP 212 | Aug 2026 | https://www.rfc-editor.org/rfc/rfc10017 | **[46](ch46.html)**, [10](ch10.html) | ✔ |
| draft-ietf-oauth-v2-1 | The OAuth 2.1 Authorization Framework | Internet-Draft (WG); revision -17 dated 2026-10-31, WG Document, IESG state I-D Exists (checked 2026-11-21) | — | https://datatracker.ietf.org/doc/draft-ietf-oauth-v2-1/ | **[14](ch14.html)**, [13](ch13.html), [52A](ch52a.html) | ⚠ |
| draft-ietf-oauth-identity-chaining | OAuth Identity and Authorization Chaining Across Domains | IESG-approved; in RFC Editor queue (revision -17, 2026-07-19; re-checked 2026-11-21) | — | https://datatracker.ietf.org/doc/draft-ietf-oauth-identity-chaining/ | **[15](ch15.html)**, [47](ch47.html) | ⚠ |
| draft-ietf-oauth-transaction-tokens | Transaction Tokens | Internet-Draft (WG); revision -11 (30 Jul 2026); WG state Waiting for Write-Up, IESG I-D Exists (checked 2026-11-23) | — | https://datatracker.ietf.org/doc/draft-ietf-oauth-transaction-tokens/ | **[30](ch30.html)**, [47](ch47.html) | ⚠ |
| draft-ietf-oauth-client-id-metadata-document | OAuth Client ID Metadata Document | Internet-Draft (WG); revision -03 (Nov 2026) | — | https://datatracker.ietf.org/doc/draft-ietf-oauth-client-id-metadata-document/ | **[15](ch15.html)**, [52A](ch52a.html) | ⚠ |
| draft-ietf-oauth-attestation-based-client-auth | OAuth 2.0 Attestation-Based Client Authentication | Internet-Draft (WG); revision -12 (Oct 2026), WG consensus, awaiting write-up | — | https://datatracker.ietf.org/doc/draft-ietf-oauth-attestation-based-client-auth/ | **[15](ch15.html)**, [50](ch50.html) | ⚠ |
| RFC 10070 | Updates to OAuth 2.0 JWT Client Authentication and Assertion-Based Authorization Grants (issuer as sole `aud`; token endpoint MUST NOT be used; `client-authentication+jwt` typing SHOULD); updates RFC 7521, 7522, 7523, 9126 | PS | Nov 2026 | https://www.rfc-editor.org/rfc/rfc10070 | **[14](ch14.html)**, [3](ch03.html), [4](ch04.html), [13](ch13.html), [34](ch34.html) | ✔ |
| RFC 8471–8473 | Token Binding Protocol; TLS extension; Token Binding over HTTP | PS (minimal deployment; historical context only) | Oct 2018 | https://www.rfc-editor.org/rfc/rfc8471 | [14](ch14.html) | ◐ |

### 2.2 JOSE, JWT and token formats (IETF)

| ID | Title | Status | Published | URL | Ch | V |
|---|---|---|---|---|---|---|
| RFC 7515 | JSON Web Signature (JWS) | PS | May 2015 | https://www.rfc-editor.org/rfc/rfc7515 | **[12A](ch12a.html)** | ◐ |
| RFC 7516 | JSON Web Encryption (JWE) | PS | May 2015 | https://www.rfc-editor.org/rfc/rfc7516 | **[12A](ch12a.html)** | ◐ |
| RFC 7517 | JSON Web Key (JWK) | PS | May 2015 | https://www.rfc-editor.org/rfc/rfc7517 | **[12A](ch12a.html)**, [16](ch16.html) | ◐ |
| RFC 7518 | JSON Web Algorithms (JWA) | PS | May 2015 | https://www.rfc-editor.org/rfc/rfc7518 | **[12A](ch12a.html)** | ◐ |
| RFC 7519 | JSON Web Token (JWT) | PS | May 2015 | https://www.rfc-editor.org/rfc/rfc7519 | **[12A](ch12a.html)** | ◐ |
| RFC 7638 | JSON Web Key (JWK) Thumbprint | PS | Sep 2015 | https://www.rfc-editor.org/rfc/rfc7638 | **[12A](ch12a.html)**, [14](ch14.html) | ◐ |
| RFC 7800 | Proof-of-Possession Key Semantics for JSON Web Tokens | PS | Apr 2016 | https://www.rfc-editor.org/rfc/rfc7800 | **[12A](ch12a.html)**, [50](ch50.html) | ◐ |
| RFC 8176 | Authentication Method Reference Values | PS | Jun 2017 | https://www.rfc-editor.org/rfc/rfc8176 | **[16](ch16.html)**, [7](ch07.html) | ◐ |
| RFC 8725 | JSON Web Token Best Current Practices | BCP 225 | Feb 2020 | https://www.rfc-editor.org/rfc/rfc8725 | **[12A](ch12a.html)** | ◐ |
| draft-ietf-oauth-rfc8725bis | JSON Web Token Best Current Practices (obsoletes RFC 8725, updates RFC 7519) | In RFC Editor queue; revision -10 (Aug 2026); no RFC number as of 2026-11-21 | — | https://datatracker.ietf.org/doc/draft-ietf-oauth-rfc8725bis/ | **[12A](ch12a.html)** | ✔ |
| RFC 8392 | CBOR Web Token (CWT) | PS | May 2018 | https://www.rfc-editor.org/rfc/rfc8392 | [12A](ch12a.html), [50](ch50.html) | ◐ |
| RFC 9052 | CBOR Object Signing and Encryption (COSE): Structures and Process | Internet Standard | Aug 2022 | https://www.rfc-editor.org/rfc/rfc9052 | [12A](ch12a.html), [8](ch08.html), [50](ch50.html) | ◐ |
| RFC 9901 | Selective Disclosure for JSON Web Tokens (SD-JWT) | PS | Nov 2025 | https://www.rfc-editor.org/rfc/rfc9901 | **[50](ch50.html)**, [51](ch51.html) | ✔ |
| draft-ietf-oauth-sd-jwt-vc | SD-JWT-based Verifiable Digital Credentials (SD-JWT VC) | Internet-Draft (WG); revision -27 (16 Nov 2026), IESG Evaluation::AD Followup; media type `application/dc+sd-jwt` | — | https://datatracker.ietf.org/doc/draft-ietf-oauth-sd-jwt-vc/ | **[50](ch50.html)** | ✔ (re-checked 2026-11-23) |
| draft-ietf-oauth-status-list | Token Status List (TSL) | IESG-approved as Proposed Standard; in RFC Editor queue (revision -21, 21 Jun 2026; no RFC number on 2026-11-23) | — | https://datatracker.ietf.org/doc/draft-ietf-oauth-status-list/ | **[50](ch50.html)** | ✔ |

### 2.3 OpenID Foundation specifications

| ID | Title | Status | Published | URL | Ch | V |
|---|---|---|---|---|---|---|
| OIDC Core | OpenID Connect Core 1.0 incorporating errata set 2 | OpenID Final | Dec 2023 (errata 2) | https://openid.net/specs/openid-connect-core-1_0.html | **[16](ch16.html)** | ◐ |
| OIDC Discovery | OpenID Connect Discovery 1.0 | OpenID Final | 2014 (errata updates) | https://openid.net/specs/openid-connect-discovery-1_0.html | **[16](ch16.html)** | ◐ |
| OIDC Registration | OpenID Connect Dynamic Client Registration 1.0 | OpenID Final | 2014 (errata updates) | https://openid.net/specs/openid-connect-registration-1_0.html | **[16](ch16.html)** | ◐ |
| OIDC Session | OpenID Connect Session Management 1.0 | OpenID Final | Sep 2022 | https://openid.net/specs/openid-connect-session-1_0.html | **[16](ch16.html)**, [10](ch10.html) | ◐ |
| OIDC Front-Channel Logout | OpenID Connect Front-Channel Logout 1.0 | OpenID Final | Sep 2022 | https://openid.net/specs/openid-connect-frontchannel-1_0.html | **[16](ch16.html)** | ◐ |
| OIDC Back-Channel Logout | OpenID Connect Back-Channel Logout 1.0 | OpenID Final | Sep 2022 | https://openid.net/specs/openid-connect-backchannel-1_0.html | **[16](ch16.html)** | ◐ |
| OIDC RP-Initiated Logout | OpenID Connect RP-Initiated Logout 1.0 | OpenID Final | Sep 2022 | https://openid.net/specs/openid-connect-rpinitiated-1_0.html | **[16](ch16.html)** | ◐ |
| ISO/IEC 26131:2024 et seq. | OpenID Connect specifications published as ISO/IEC standards | ISO/IEC published | 2024 | https://www.iso.org/ | [16](ch16.html), [61](ch61.html) | ◐ |
| OIDC4IDA | OpenID Connect for Identity Assurance 1.0 (and Claims Registration, Schema) | OpenID Final (month ◐) | — | https://openid.net/wg/ekyc-ida/ | **[16](ch16.html)**, [11](ch11.html) | ⚠ |
| CIBA Core | OpenID Connect Client-Initiated Backchannel Authentication Flow — Core 1.0 | OpenID Final | Sep 2021 | https://openid.net/specs/openid-client-initiated-backchannel-authentication-core-1_0.html | **[20](ch20.html)** | ◐ |
| FAPI 1.0 | Financial-grade API Security Profile 1.0 — Part 1: Baseline; Part 2: Advanced | OpenID Final | Mar 2021 | https://openid.net/wg/fapi/specifications/ | [20](ch20.html) | ✔ |
| FAPI 2.0 SP | FAPI 2.0 Security Profile | OpenID Final | Feb 2025 | https://openid.net/specs/fapi-security-profile-2_0-final.html | **[20](ch20.html)**, [14](ch14.html) | ✔ |
| FAPI 2.0 AM | FAPI 2.0 Attacker Model | OpenID Final | Feb 2025 | https://openid.net/specs/fapi-attacker-model-2_0-final.html | **[20](ch20.html)** | ✔ |
| FAPI 2.0 MS | FAPI 2.0 Message Signing | OpenID Final | Sep 2025 (approval published 26 Sep 2025) | https://openid.net/wg/fapi/specifications/ | **[20](ch20.html)** | ✔ (Final) ◐ (month) |
| JARM | JWT Secured Authorization Response Mode for OAuth 2.0 | OpenID Final | Nov 2022 | https://openid.net/specs/oauth-v2-jarm.html | **[14](ch14.html)** | ◐ |
| OIDFed 1.0 | OpenID Federation 1.0 | OpenID Final | Feb 2026 (vote 3–17 Feb 2026) | https://openid.net/specs/openid-federation-1_0-final.html | **[20](ch20.html)** | ✔ |
| OIDFed 1.1 | OpenID Federation 1.1 (core trust framework, split from protocol-specific profiles) | OpenID Final | 2026 | https://openid.net/specs/openid-federation-1_1-final.html | **[20](ch20.html)** | ✔ |
| OIDFed-Connect 1.1 | OpenID Federation for OpenID Connect 1.1 | OpenID Final | 2026 | https://openid.net/specs/openid-federation-connect-1_1-final.html | **[20](ch20.html)** | ✔ |
| OID4VCI | OpenID for Verifiable Credential Issuance 1.0 | OpenID Final | Sep 2025 | https://openid.net/specs/openid-4-verifiable-credential-issuance-1_0-final.html | **[50](ch50.html)** | ✔ |
| OID4VP | OpenID for Verifiable Presentations 1.0 | OpenID Final | Jul 2025 | https://openid.net/specs/openid-4-verifiable-presentations-1_0-final.html | **[50](ch50.html)** | ✔ |
| HAIP | OpenID4VC High Assurance Interoperability Profile 1.0 | OpenID Final | Dec 2025 | https://openid.net/specs/openid4vc-high-assurance-interoperability-profile-1_0-final.html | **[50](ch50.html)** | ✔ |
| SIOPv2 | Self-Issued OpenID Provider v2 | OpenID WG Draft | — | https://openid.net/specs/openid-connect-self-issued-v2-1_0.html | [50](ch50.html) | ⚠ |
| SSF | OpenID Shared Signals Framework Specification 1.0 | OpenID Final | Aug 2025 | https://openid.net/specs/openid-sharedsignals-framework-1_0-final.html | **[40A](ch40a.html)** | ✔ |
| CAEP | OpenID Continuous Access Evaluation Profile 1.0 | OpenID Final | Aug 2025 | https://openid.net/specs/openid-caep-1_0-final.html | **[40A](ch40a.html)**, [40](ch40.html) | ✔ |
| RISC | OpenID RISC Profile Specification 1.0 | OpenID Final | Aug 2025 | https://openid.net/specs/openid-risc-1_0-final.html | **[40A](ch40a.html)** | ✔ |
| AuthZEN API | Authorization API 1.0 (OpenID AuthZEN WG) | OpenID Final | Jan 2026 (vote 23 Dec 2025 – 6 Jan 2026) | https://openid.net/specs/authorization-api-1_0.html | **[26](ch26.html)**, [27](ch27.html) | ✔ |
| IPSIE | Interoperability Profiling for Secure Identity in the Enterprise (SL1–SL3, AL1–AL3 levels) | OpenID WG drafts only — no Implementer's Draft or Final (specifications page dated 1 Jul 2026) | — | https://openid.net/wg/ipsie/specifications/ | [4](ch04.html), [57](ch57.html), [61](ch61.html) | ✔ (status; re-checked 2026-11-24) |

### 2.4 Security events (IETF)

| ID | Title | Status | Published | URL | Ch | V |
|---|---|---|---|---|---|---|
| RFC 8417 | Security Event Token (SET) | PS | Jul 2018 | https://www.rfc-editor.org/rfc/rfc8417 | **[40A](ch40a.html)** | ✔ (rfc-editor.org, 2026-11-23) |
| RFC 8935 | Push-Based Security Event Token (SET) Delivery Using HTTP | PS | Nov 2020 | https://www.rfc-editor.org/rfc/rfc8935 | **[40A](ch40a.html)** | ✔ (rfc-editor.org, 2026-11-23) |
| RFC 8936 | Poll-Based Security Event Token (SET) Delivery Using HTTP | PS | Nov 2020 | https://www.rfc-editor.org/rfc/rfc8936 | **[40A](ch40a.html)** | ✔ (rfc-editor.org, 2026-11-23) |
| RFC 9493 | Subject Identifiers for Security Event Tokens | PS | Dec 2023 | https://www.rfc-editor.org/rfc/rfc9493 | **[40A](ch40a.html)** | ✔ (rfc-editor.org, 2026-11-23) |

### 2.5 SAML, WS-* and OASIS

| ID | Title | Status | Published | URL | Ch | V |
|---|---|---|---|---|---|---|
| SAML 2.0 | Security Assertion Markup Language (SAML) V2.0 (Core, Bindings, Profiles, Metadata, Authentication Context, Conformance) | OASIS Standard | Mar 2005 (approved errata later) | https://docs.oasis-open.org/security/saml/v2.0/ | **[12](ch12.html)**, [17](ch17.html) | ◐ |
| XMLDSig | XML Signature Syntax and Processing (Second Edition) | W3C Recommendation | Jun 2008 | https://www.w3.org/TR/xmldsig-core/ | **[12](ch12.html)** | ◐ |
| XMLEnc | XML Encryption Syntax and Processing Version 1.1 | W3C Recommendation | Apr 2013 | https://www.w3.org/TR/xmlenc-core1/ | **[12](ch12.html)** | ◐ |
| WS-Federation 1.2 | Web Services Federation Language Version 1.2 | OASIS Standard | May 2009 | https://docs.oasis-open.org/wsfed/federation/v1.2/ | [12](ch12.html), [17](ch17.html) | ◐ |
| XACML 3.0 | eXtensible Access Control Markup Language Version 3.0 | OASIS Standard (Errata 01 published 2017) | Jan 2013 | https://docs.oasis-open.org/xacml/3.0/ | **[26](ch26.html)**, [27](ch27.html) | ✔ (status) |
| KMIP | Key Management Interoperability Protocol (current version) | OASIS Standard | — | https://www.oasis-open.org/committees/kmip/ | [35](ch35.html) | ◐ |

### 2.6 Authentication: FIDO, W3C, OTP and passwords

| ID | Title | Status | Published | URL | Ch | V |
|---|---|---|---|---|---|---|
| WebAuthn L3 | Web Authentication: An API for accessing Public Key Credentials — Level 3 | W3C Recommendation (REC-webauthn-3-20260825) | 25 Aug 2026 | https://www.w3.org/TR/webauthn-3/ | **[8](ch08.html)** | ✔ |
| WebAuthn L2 | Web Authentication Level 2 | W3C Recommendation (superseded by L3) | 8 Apr 2021 | https://www.w3.org/TR/webauthn-2/ | [8](ch08.html) | ✔ |
| WebAuthn L4 | Web Authentication Level 4 | Chartered work (WG charter 2026–2028); no FPWD at research date | — | https://www.w3.org/2026/09/wg-webauthn-charter.html | [8](ch08.html), [63](ch63.html) | ✔ |
| CTAP 2.1 | Client to Authenticator Protocol (CTAP) v2.1 | FIDO Proposed Standard | Jun 2021 | https://fidoalliance.org/specifications/ | **[8](ch08.html)** | ◐ |
| CTAP 2.2 / 2.3 | Client to Authenticator Protocol (CTAP) v2.2 and v2.3 (v2.3.1 Working Draft 2026-05-29) | FIDO Proposed Standard (2.2: 2025-07-14; 2.3: 2026-02-26) | Jul 2025 / Feb 2026 | https://fidoalliance.org/specifications/download/ | **[8](ch08.html)**, [61](ch61.html), [63](ch63.html) | ✔ |
| FIDO MDS | FIDO Metadata Service and Metadata Statement Format (v3.x) | FIDO specification | — | https://fidoalliance.org/metadata/ | **[8](ch08.html)** | ◐ |
| FIDO CXP/CXF | Credential Exchange Format 1.0 (Proposed Standard, document dated 2026-03-09) and Credential Exchange Protocol 1.0 (Working Draft, 2024-10-03); download page text calls both early review drafts | FIDO Proposed Standard (CXF) / Working Draft (CXP) | Mar 2026 / Oct 2024 | https://fidoalliance.org/specifications/download-credential-exchange-specifications/ | **[8](ch08.html)**, [61](ch61.html), [63](ch63.html) | ✔ |
| RFC 4226 | HOTP: An HMAC-Based One-Time Password Algorithm | Info | Dec 2005 | https://www.rfc-editor.org/rfc/rfc4226 | **[7](ch07.html)** | ◐ |
| RFC 6238 | TOTP: Time-Based One-Time Password Algorithm | Info | May 2011 | https://www.rfc-editor.org/rfc/rfc6238 | **[7](ch07.html)** | ◐ |
| RFC 9106 | Argon2 Memory-Hard Function for Password Hashing and Proof-of-Work Applications | Info | Sep 2021 | https://www.rfc-editor.org/rfc/rfc9106 | **[6](ch06.html)** | ◐ |
| RFC 7914 | The scrypt Password-Based Key Derivation Function | Info | Aug 2016 | https://www.rfc-editor.org/rfc/rfc7914 | **[6](ch06.html)** | ◐ |
| RFC 8018 | PKCS #5: Password-Based Cryptography Specification Version 2.1 (PBKDF2) | Info | Jan 2017 | https://www.rfc-editor.org/rfc/rfc8018 | **[6](ch06.html)** | ◐ |
| RFC 6265 | HTTP State Management Mechanism (cookies); RFC 6265bis in progress | PS (bis: Internet-Draft) | Apr 2011 | https://www.rfc-editor.org/rfc/rfc6265 | **[10](ch10.html)** | ◐ / ⚠ (bis) |
| W3C DC API | Digital Credentials API | W3C Working Draft (latest seen Jul 2026) | — | https://www.w3.org/TR/digital-credentials/ | **[50](ch50.html)** | ✔ |

### 2.7 Directories, provisioning and legacy network authentication

| ID | Title | Status | Published | URL | Ch | V |
|---|---|---|---|---|---|---|
| RFC 7642 | SCIM: Definitions, Overview, Concepts, and Requirements | Info | Sep 2015 | https://www.rfc-editor.org/rfc/rfc7642 | **[19](ch19.html)** | ◐ |
| RFC 7643 | SCIM: Core Schema | PS | Sep 2015 | https://www.rfc-editor.org/rfc/rfc7643 | **[19](ch19.html)** | ◐ |
| RFC 7644 | SCIM: Protocol | PS | Sep 2015 | https://www.rfc-editor.org/rfc/rfc7644 | **[19](ch19.html)** | ◐ |
| RFC 9865 | Cursor-Based Pagination of SCIM Resources (updates RFC 7643, RFC 7644) | PS | Oct 2025 | https://www.rfc-editor.org/rfc/rfc9865 | **[19](ch19.html)** | ✔ |
| RFC 9967 | SCIM Profile for Security Event Tokens (updates RFC 7643, RFC 7644) | PS | May 2026 | https://www.rfc-editor.org/rfc/rfc9967 | **[19](ch19.html)**, [40A](ch40a.html), [41](ch41.html) | ✔ (RFC Editor, 2026-11-21) |
| RFC 9944 | Device Schema Extensions to the SCIM Model | PS | May 2026 | https://www.rfc-editor.org/rfc/rfc9944 | **[19](ch19.html)**, [31A](ch31a.html) | ✔ (RFC Editor, 2026-11-21) |
| RFC 4120 | The Kerberos Network Authentication Service (V5) | PS | Jul 2005 | https://www.rfc-editor.org/rfc/rfc4120 | **[18](ch18.html)** | ◐ |
| RFC 4556 | Public Key Cryptography for Initial Authentication in Kerberos (PKINIT) | PS | Jun 2006 | https://www.rfc-editor.org/rfc/rfc4556 | **[18](ch18.html)** | ◐ |
| RFC 6113 | A Generalized Framework for Kerberos Pre-Authentication (FAST) | PS | Apr 2011 | https://www.rfc-editor.org/rfc/rfc6113 | **[18](ch18.html)** | ◐ |
| RFC 4510 | LDAP: Technical Specification Road Map (RFC 4511–4519) | PS | Jun 2006 | https://www.rfc-editor.org/rfc/rfc4510 | [18](ch18.html), **[44](ch44.html)** | ✔ (rfc-editor.org, 2026-11-23) |
| RFC 4511 | LDAP: The Protocol | PS | Jun 2006 | https://www.rfc-editor.org/rfc/rfc4511 | **[18](ch18.html)**, [44](ch44.html) | ✔ (date via RFC 4510 road map, 2026-11-23) |
| RFC 4513 | LDAP: Authentication Methods and Security Mechanisms | PS | Jun 2006 | https://www.rfc-editor.org/rfc/rfc4513 | **[18](ch18.html)**, [44](ch44.html) | ✔ (date via RFC 4510 road map, 2026-11-23) |
| RFC 2865 | Remote Authentication Dial In User Service (RADIUS) | Draft Standard | Jun 2000 | https://www.rfc-editor.org/rfc/rfc2865 | **[18](ch18.html)**, [31A](ch31a.html) | ◐ |
| RFC 6614 | Transport Layer Security (TLS) Encryption for RADIUS | Experimental (successor work in IETF RADEXT) | May 2012 | https://www.rfc-editor.org/rfc/rfc6614 | [18](ch18.html) | ◐ / ⚠ (successor) |
| RFC 8907 | The Terminal Access Controller Access-Control System Plus (TACACS+) Protocol | Info | Sep 2020 | https://www.rfc-editor.org/rfc/rfc8907 | **[18](ch18.html)** | ◐ |
| RFC 9887 | TACACS+ over TLS 1.3 | Published RFC (Dec 2025; category ◐) | Dec 2025 | https://www.rfc-editor.org/rfc/rfc9887 | [18](ch18.html) | ⚠ |
| MS-NLMP | [MS-NLMP]: NT LAN Manager (NTLM) Authentication Protocol | Microsoft Open Specification (vendor) | — | https://learn.microsoft.com/openspecs/windows_protocols/ms-nlmp/ | **[18](ch18.html)** | ◐ |
| MS-KILE | [MS-KILE]: Kerberos Protocol Extensions | Microsoft Open Specification (vendor) | — | https://learn.microsoft.com/openspecs/windows_protocols/ms-kile/ | [18](ch18.html), [54](ch54.html) | ◐ |

### 2.8 PKI, TLS and cryptography (IETF)

| ID | Title | Status | Published | URL | Ch | V |
|---|---|---|---|---|---|---|
| RFC 5280 | Internet X.509 PKI Certificate and CRL Profile | PS | May 2008 | https://www.rfc-editor.org/rfc/rfc5280 | **[31](ch31.html)** | ✔ (number, status, date; Part V 2026-11-23) |
| RFC 6960 | X.509 Internet PKI Online Certificate Status Protocol (OCSP) | PS | Jun 2013 | https://www.rfc-editor.org/rfc/rfc6960 | **[31](ch31.html)** | ✔ (number, status, date; Part V 2026-11-23) |
| RFC 9162 | Certificate Transparency Version 2.0 | Experimental | Dec 2021 | https://www.rfc-editor.org/rfc/rfc9162 | **[31](ch31.html)** | ◐ |
| RFC 8555 | Automatic Certificate Management Environment (ACME) | PS | Mar 2019 | https://www.rfc-editor.org/rfc/rfc8555 | **[31](ch31.html)**, [35](ch35.html) | ✔ (number, status, date; Part V 2026-11-23) |
| RFC 9773 | ACME Renewal Information (ARI) Extension | PS | Jun 2025 | https://www.rfc-editor.org/rfc/rfc9773 | **[31](ch31.html)**, [35](ch35.html) | ✔ |
| RFC 7030 | Enrollment over Secure Transport (EST) | PS | Oct 2013 | https://www.rfc-editor.org/rfc/rfc7030 | **[31A](ch31a.html)** | ✔ (number, status, date; Part V 2026-11-23) |
| RFC 8894 | Simple Certificate Enrolment Protocol (SCEP) | Info | Sep 2020 | https://www.rfc-editor.org/rfc/rfc8894 | **[31A](ch31a.html)** | ◐ |
| RFC 9846 | The Transport Layer Security (TLS) Protocol Version 1.3 (obsoletes RFC 8446 and RFC 5246) | PS | Jul 2026 | https://www.rfc-editor.org/rfc/rfc9846 | **[31](ch31.html)**, [14](ch14.html), [60A](ch60a.html) | ✔ |
| RFC 8446 | The Transport Layer Security (TLS) Protocol Version 1.3 | Obsoleted by RFC 9846 | Aug 2018 | https://www.rfc-editor.org/rfc/rfc8446 | [31](ch31.html) (history) | ✔ (obsoleted) |
| RFC 9325 | Recommendations for Secure Use of TLS and DTLS | BCP 195 | Nov 2022 | https://www.rfc-editor.org/rfc/rfc9325 | **[31](ch31.html)**, [20](ch20.html) | ◐ |
| RFC 9525 | Service Identity in TLS | PS | Nov 2023 | https://www.rfc-editor.org/rfc/rfc9525 | **[31](ch31.html)** | ◐ |
| RFC 5869 | HMAC-based Extract-and-Expand Key Derivation Function (HKDF) | Info | May 2010 | https://www.rfc-editor.org/rfc/rfc5869 | **[4A](ch04a.html)** | ◐ |
| RFC 8032 | Edwards-Curve Digital Signature Algorithm (EdDSA) | Info | Jan 2017 | https://www.rfc-editor.org/rfc/rfc8032 | **[4A](ch04a.html)** | ◐ |
| RFC 7748 | Elliptic Curves for Security (X25519, X448) | Info | Jan 2016 | https://www.rfc-editor.org/rfc/rfc7748 | **[4A](ch04a.html)** | ◐ |
| RFC 9794 | Terminology for Post-Quantum Traditional Hybrid Schemes | Info | 2025 | https://www.rfc-editor.org/rfc/rfc9794 | **[60A](ch60a.html)** | ✔ (cited by RFC 10024) ◐ (date) |
| RFC 9954 | Hybrid key exchange in TLS 1.3 (framework) | Info | Jul 2026 | https://www.rfc-editor.org/rfc/rfc9954 | **[60A](ch60a.html)** | ✔ (existence, cited by RFC 10024) ◐ (title) |
| RFC 10024 | Post-Quantum Traditional (PQ/T) Hybrid Key Agreement Mechanisms for TLS 1.3 (X25519MLKEM768, SecP256r1MLKEM768, SecP384r1MLKEM1024) | PS | Aug 2026 | https://www.rfc-editor.org/rfc/rfc10024 | **[60A](ch60a.html)**, [31](ch31.html) | ✔ |
| RFC 9881 | Internet X.509 PKI — Algorithm Identifiers for ML-DSA | PS | Oct 2025 | https://www.rfc-editor.org/rfc/rfc9881 | **[60A](ch60a.html)**, [31](ch31.html) | ✔ |
| RFC 9935 | Internet X.509 PKI — Algorithm Identifiers for ML-KEM | PS | Mar 2026 | https://www.rfc-editor.org/rfc/rfc9935 | **[60A](ch60a.html)** | ✔ |
| RFC 9964 | ML-DSA for JSON Object Signing and Encryption (JOSE) and CBOR Object Signing and Encryption (COSE) (AKP key type; ML-DSA-44/65/87) | PS | May 2026 (published 19 May 2026) | https://www.rfc-editor.org/rfc/rfc9964 | **[60A](ch60a.html)**, [12A](ch12a.html), [4A](ch04a.html) | ✔ (Datatracker history, 2026-11-12) |
| RFC 10073 | Composite ML-DSA for Use in X.509 Public Key Infrastructure (was draft-ietf-lamps-pq-composite-sigs-19) | PS | Nov 2026 (published 6 Nov 2026) | https://www.rfc-editor.org/rfc/rfc10073 | **[60A](ch60a.html)**, [4A](ch04a.html) | ✔ (Datatracker history and RFC Editor, 2026-11-21) |
| draft-ietf-tls-mldsa | Use of ML-DSA in TLS 1.3 (signature schemes 0x0904–0x0906) | Internet-Draft (WG), intended Informational | -06, 11 Sep 2026 | https://datatracker.ietf.org/doc/draft-ietf-tls-mldsa/ | [60A](ch60a.html) | ✔ |
| draft-ietf-jose-pq-composite-sigs | Composite ML-DSA (with ECDSA/EdDSA) for JOSE and COSE | Internet-Draft (WG) | -06, 20 Oct 2026 | https://datatracker.ietf.org/doc/draft-ietf-jose-pq-composite-sigs/ | [60A](ch60a.html) | ✔ |
| draft-ietf-cose-pqc-kem | ML-KEM for COSE (replaces draft-ietf-jose-pqc-kem, last -06 Jul 2026) | Internet-Draft (WG) | 2026 | https://datatracker.ietf.org/doc/draft-ietf-cose-pqc-kem/ | [60A](ch60a.html) | ◐ (successor revision not checked) |
| CNSA 2.0 | NSA Commercial National Security Algorithm Suite 2.0 and Quantum Computing FAQ v2.0 (category timelines; NSS quantum-resistant by 2035) | US NSA guidance | Apr 2024 | https://media.defense.gov/2022/Sep/07/2003071836/-1/-1/1/CSI_CNSA_2.0_FAQ_.PDF | [60A](ch60a.html) | ✔ |
| draft-ietf-tls-mldsa | ML-DSA in TLS 1.3 | Internet-Draft (WG); reported in WGLC May 2026 | — | https://datatracker.ietf.org/doc/draft-ietf-tls-mldsa/ | **[60A](ch60a.html)** | ⚠ |
| draft-ietf-cose-falcon | FN-DSA for JOSE and COSE | Internet-Draft (WG) | — | https://datatracker.ietf.org/doc/draft-ietf-cose-falcon/ | [60A](ch60a.html) | ⚠ |
| RFC 9334 | Remote ATtestation procedureS (RATS) Architecture | Info | Jan 2023 | https://www.rfc-editor.org/rfc/rfc9334 | **[31A](ch31a.html)**, [32](ch32.html) | ✔ (number, status, date; Part V 2026-11-23) |
| RFC 9711 | The Entity Attestation Token (EAT) | PS | Apr 2025 | https://www.rfc-editor.org/rfc/rfc9711 | **[31A](ch31a.html)** | ✔ |
| CA/B SC-081v3 | Ballot SC-081v3: schedule of reducing TLS certificate validity and data reuse periods (200 days from 15 Mar 2026; 100 days from 15 Mar 2027; 47 days from 15 Mar 2029) | CA/Browser Forum Baseline Requirements ballot (passed 11 Apr 2025) | Apr 2025 | https://cabforum.org/ | **[31](ch31.html)**, [35](ch35.html), [60](ch60.html) | ✔ |

### 2.9 NIST publications

| ID | Title | Status | Published | URL | Ch | V |
|---|---|---|---|---|---|---|
| SP 800-63-4 | Digital Identity Guidelines (base volume; Digital Identity Risk Management) | NIST Final | 31 Jul 2025 | https://csrc.nist.gov/pubs/sp/800/63/4/final | **[5](ch05.html)**, [11](ch11.html), [61](ch61.html) | ✔ |
| SP 800-63A-4 | Identity Proofing and Enrollment | NIST Final | 31 Jul 2025 | https://csrc.nist.gov/pubs/sp/800/63/A/4/final | **[11](ch11.html)** | ✔ |
| SP 800-63B-4 | Authentication and Authenticator Management | NIST Final | 31 Jul 2025 | https://pages.nist.gov/800-63-4/sp800-63b.html | **[5](ch05.html)**, [6](ch06.html), [7](ch07.html), [8](ch08.html) | ✔ |
| SP 800-63C-4 | Federation and Assertions | NIST Final | 31 Jul 2025 | https://pages.nist.gov/800-63-4/sp800-63c.html | **[17](ch17.html)**, [20](ch20.html) | ✔ |
| SP 800-207 | Zero Trust Architecture | NIST Final | Aug 2020 | https://csrc.nist.gov/pubs/sp/800/207/final | **[38](ch38.html)** | ✔ (nvlpubs PDF, 2026-11-23) |
| SP 800-207A | A Zero Trust Architecture Model for Access Control in Cloud-Native Applications in Multi-Location Environments | NIST Final | Sep 2023 | https://csrc.nist.gov/pubs/sp/800/207/a/final | **[38](ch38.html)**, [36](ch36.html) | ✔ (Final, Sep 2023; CSRC) |
| SP 1800-35 | Implementing a Zero Trust Architecture | NIST Final | Jun 2025 | https://csrc.nist.gov/pubs/sp/1800/35/final | **[38](ch38.html)**, [37](ch37.html) | ✔ (nist.gov news 11 Jun 2025) |
| SP 800-162 | Guide to Attribute Based Access Control (ABAC) Definition and Considerations | NIST Final (updated) | Jan 2014 (includes updates as of 2 Aug 2019) | https://csrc.nist.gov/pubs/sp/800/162/upd2/final | **[23](ch23.html)** | ✔ |
| SP 800-205 | Attribute Considerations for Access Control Systems | NIST Final | Jun 2019 | https://csrc.nist.gov/pubs/sp/800/205/final | [23](ch23.html) | ✔ |
| SP 800-57 Pt1 Rev5 | Recommendation for Key Management: Part 1 — General (key states, cryptoperiods, security strengths). Rev 6 initial public draft 5 Dec 2025, comments to 5 Feb 2026; no final found at research date | NIST Final (Rev 5) | May 2020 | https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final | **[4A](ch04a.html)**, [35](ch35.html) | ✔ |
| FIPS 186-5 | Digital Signature Standard (DSS) | NIST Final | Feb 2023 | https://csrc.nist.gov/pubs/fips/186-5/final | **[4A](ch04a.html)** | ◐ |
| FIPS 140-3 | Security Requirements for Cryptographic Modules | NIST Final | Mar 2019 | https://csrc.nist.gov/pubs/fips/140-3/final | [9](ch09.html), [35](ch35.html) | ◐ |
| FIPS 203 | Module-Lattice-Based Key-Encapsulation Mechanism Standard (ML-KEM) | NIST Final | 13 Aug 2024 | https://csrc.nist.gov/pubs/fips/203/final | **[60A](ch60a.html)**, [4A](ch04a.html) | ✔ |
| FIPS 204 | Module-Lattice-Based Digital Signature Standard (ML-DSA) | NIST Final | 13 Aug 2024 | https://csrc.nist.gov/pubs/fips/204/final | **[60A](ch60a.html)** | ✔ |
| FIPS 205 | Stateless Hash-Based Digital Signature Standard (SLH-DSA) | NIST Final | 13 Aug 2024 | https://csrc.nist.gov/pubs/fips/205/final | **[60A](ch60a.html)** | ✔ |
| FIPS 206 | FFT over NTRU-Lattice-Based Digital Signature Algorithm (FN-DSA) | In development — **no initial public draft as of October 2026** per NIST PQC forum (supersedes v0.1.0 entry, which relied on secondary sources) | — | https://csrc.nist.gov/projects/post-quantum-cryptography | **[60A](ch60a.html)** | ✔ (status) |
| HQC | Hamming Quasi-Cyclic KEM (backup KEM; selected 11 Mar 2025) | Selected; draft standard not yet public | Mar 2025 (selection) | https://csrc.nist.gov/projects/post-quantum-cryptography | [60A](ch60a.html) | ◐ |
| SP 800-227 | Recommendations for Key-Encapsulation Mechanisms | NIST Final | 18 Sep 2025 | https://csrc.nist.gov/pubs/sp/800/227/final | **[4A](ch04a.html)**, [60A](ch60a.html) | ✔ |
| IR 8547 | Transition to Post-Quantum Cryptography Standards — deprecates all quantum-vulnerable public-key algorithms after 2030, disallows after 2035 (stricter than the 2024 draft) | NIST Final | 27 Oct 2026 | https://csrc.nist.gov/pubs/ir/8547/final | **[60A](ch60a.html)**, [4A](ch04a.html), [1](ch01.html) | ✔ |
| SP 800-131A Rev 2 / Rev 3 | Transitioning the Use of Cryptographic Algorithms and Key Lengths | Rev 2 NIST Final (Mar 2019); Rev 3 initial public draft (Oct 2024) | Mar 2019 / Oct 2024 | https://csrc.nist.gov/pubs/sp/800/131/a/r2/final | **[4A](ch04a.html)** | ✔ |
| SP 800-186 | Recommendations for Discrete Logarithm-based Cryptography: Elliptic Curve Domain Parameters | NIST Final | Feb 2023 | https://csrc.nist.gov/pubs/sp/800/186/final | [4A](ch04a.html) | ✔ |
| SP 800-90C | Recommendation for Random Bit Generator (RBG) Constructions (RBG1, RBG2, RBG3, RBGC) | NIST Final | 25 Sep 2025 | https://csrc.nist.gov/pubs/sp/800/90/c/final | **[4A](ch04a.html)** | ✔ |
| SP 800-38D | Recommendation for Block Cipher Modes of Operation: Galois/Counter Mode (GCM) and GMAC | NIST Final | Nov 2007 | https://csrc.nist.gov/pubs/sp/800/38/d/final | **[4A](ch04a.html)**, [35](ch35.html) | ◐ |
| FIPS 180-4 | Secure Hash Standard (SHS) | NIST Final | Aug 2015 | https://csrc.nist.gov/pubs/fips/180-4/upd1/final | **[4A](ch04a.html)** | ◐ |
| FIPS 202 | SHA-3 Standard: Permutation-Based Hash and Extendable-Output Functions | NIST Final | Aug 2015 | https://csrc.nist.gov/pubs/fips/202/final | **[4A](ch04a.html)** | ◐ |
| FIPS 198-1 | The Keyed-Hash Message Authentication Code (HMAC) | NIST Final | Jul 2008 | https://csrc.nist.gov/pubs/fips/198-1/final | **[4A](ch04a.html)** | ◐ |
| RFC 2104 | HMAC: Keyed-Hashing for Message Authentication | Info | Feb 1997 | https://www.rfc-editor.org/rfc/rfc2104 | **[4A](ch04a.html)** | ◐ |
| RFC 8017 | PKCS #1: RSA Cryptography Specifications Version 2.2 | Info | Nov 2016 | https://www.rfc-editor.org/rfc/rfc8017 | **[4A](ch04a.html)**, [12A](ch12a.html) | ◐ |
| RFC 8439 | ChaCha20 and Poly1305 for IETF Protocols | Info | Jun 2018 | https://www.rfc-editor.org/rfc/rfc8439 | **[4A](ch04a.html)** | ◐ |
| RFC 6979 | Deterministic Usage of the Digital Signature Algorithm (DSA) and ECDSA | Info | Aug 2013 | https://www.rfc-editor.org/rfc/rfc6979 | **[4A](ch04a.html)** | ◐ |
| RFC 9864 | Fully-Specified Algorithms for JOSE and COSE (deprecates polymorphic `EdDSA`; defines `Ed25519`, `Ed448`) | PS | Oct 2025 | https://www.rfc-editor.org/rfc/rfc9864 | **[12A](ch12a.html)**, [4A](ch04a.html), [8](ch08.html) | ✔ |
| RFC 9180 | Hybrid Public Key Encryption (HPKE) | Info | Feb 2022 | https://www.rfc-editor.org/rfc/rfc9180 | **[4A](ch04a.html)**, [60A](ch60a.html) | ◐ |
| RFC 2753 | A Framework for Policy-based Admission Control (origin of PEP/PDP terms) | Info | Jan 2000 | https://www.rfc-editor.org/rfc/rfc2753 | **[4](ch04.html)**, [27](ch27.html) | ✔ (reviewer-checked) |
| NCCoE agent identity | Accelerating the Adoption of Software and AI Agent Identity and Authorization (concept paper) | Concept paper — not guidance (comments closed 2 Apr 2026) | 5 Feb 2026 | https://csrc.nist.gov/pubs/other/2026/02/05/accelerating-the-adoption-of-software-and-ai-agent/ipd | **[52](ch52.html)**, [1](ch01.html) | ✔ |
| CSF 2.0 | Cybersecurity Framework 2.0 (NIST CSWP 29): Govern added; category PR.AA; Tiers Partial, Risk Informed, Repeatable, Adaptive | NIST Final | 26 Feb 2024 | https://nvlpubs.nist.gov/nistpubs/CSWP/NIST.CSWP.29.pdf | [61](ch61.html), [62](ch62.html) | ✔ |
| SP 800-53 Rev5 | Security and Privacy Controls for Information Systems and Organizations (current release 5.2.0, 27 Aug 2025) | NIST Final | Sep 2020; release 5.2.0 Aug 2025 | https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final | [61](ch61.html), [62](ch62.html) | ✔ |

### 2.10 Workload identity (CNCF, IETF WIMSE, cloud providers)

| ID | Title | Status | Published | URL | Ch | V |
|---|---|---|---|---|---|---|
| SPIFFE | SPIFFE standards: SPIFFE ID, X509-SVID, JWT-SVID, WIT-SVID (Incubating; profiles the WIMSE Workload Identity Token draft), Workload Endpoint, Workload API, Trust Domain and Bundle, Federation | CNCF graduated project specifications (no version numbering; cite commit/date) | — | https://github.com/spiffe/spiffe/tree/main/standards | **[32](ch32.html)**, [36](ch36.html), [59](ch59.html) | ◐ |
| draft-ietf-wimse-arch | Workload Identity in a Multi System Environment (WIMSE) Architecture | Internet-Draft (WG); revision -09 (16 Nov 2026) | — | https://datatracker.ietf.org/doc/draft-ietf-wimse-arch/ | **[29](ch29.html)**, [30](ch30.html), [32](ch32.html) | ✔ |
| draft-ietf-wimse-identifier | Workload Identifier | Internet-Draft (WG); revision -04 (23 Oct 2026, per Ch 3 reviewer); intended Standards Track | — | https://datatracker.ietf.org/doc/draft-ietf-wimse-identifier/ | **[32](ch32.html)**, [29](ch29.html) | ⚠ |
| draft-ietf-wimse-workload-creds / -wpt / -mutual-tls / -http-signature / -workload-identity-practices | WIMSE credential and protocol documents (draft-ietf-wimse-s2s-protocol is no longer listed among WG documents) | Internet-Drafts (WG): workload-creds -03 (30 Oct 2026); wpt -02; mutual-tls -03; http-signature -08 (submitted to IESG); workload-identity-practices -08 (IETF Last Call to 13 Nov 2026) — per Ch 3 independent review, re-check at Chapter 30 | — | https://datatracker.ietf.org/wg/wimse/documents/ | **[30](ch30.html)**, [32](ch32.html) | ◐ |
| Kubernetes SA tokens | Kubernetes service accounts and projected service account tokens (bound, audience-scoped, time-limited) | Vendor/project documentation (Kubernetes 1.37 current at research date) | — | https://kubernetes.io/docs/concepts/security/service-accounts/ | **[33](ch33.html)**, [59](ch59.html) | ✔ (version; content) |
| K8s structured authentication | AuthenticationConfiguration (apiserver.config.k8s.io/v1): JWT authenticators with CEL rules | Project documentation; stable since v1.34 | 2025 | https://kubernetes.io/docs/reference/access-authn-authz/authentication/ | **[59](ch59.html)** | ✔ |
| K8s ValidatingAdmissionPolicy | CEL admission policies (admissionregistration.k8s.io/v1) | Project feature; GA v1.30 | Apr 2024 | https://kubernetes.io/docs/reference/access-authn-authz/validating-admission-policy/ | **[59](ch59.html)** | ✔ |
| K8s pod certificates | PodCertificateRequest and ClusterTrustBundle | Project feature; GA v1.37 | Aug 2026 | https://kubernetes.io/blog/2026/08/28/kubernetes-v1-37-pod-certificates-and-cluster-trust-bundles/ | **[59](ch59.html)** | ✔ |
| AWS STS / IRSA / EKS Pod Identity / IAM Roles Anywhere | AWS workload credential mechanisms | Vendor feature | — | https://docs.aws.amazon.com/IAM/latest/UserGuide/ | **[33](ch33.html)**, [58](ch58.html), [59](ch59.html) | ✔ (IRSA, Pod Identity:; Roles Anywhere ◐) |
| Azure Workload ID | Microsoft Entra Workload ID; workload identity federation; managed identities | Vendor feature | — | https://learn.microsoft.com/entra/workload-id/ | **[33](ch33.html)**, [58](ch58.html) | ✔ |
| Google WIF | Google Cloud Workload Identity Federation | Vendor feature | — | https://docs.cloud.google.com/iam/docs/workload-identity-federation | **[33](ch33.html)**, [58](ch58.html) | ✔ |
| SPIRE | SPIFFE Runtime Environment (server, agent, plugins) | CNCF graduated (Sep 2022); 1.16.0 latest observed, 1.15.x pinned in labs | — | https://spiffe.io/docs/latest/ | **[32](ch32.html)**, [36](ch36.html) | ✔ (1.16.0 date ◐) |
| Istio | Istio service mesh (sidecar and ambient) | Vendor/project; supported 1.30–1.32 (1.32: 9 Nov 2026); ambient GA in 1.24 | — | https://istio.io/latest/docs/releases/supported-releases/ | **[36](ch36.html)** | ✔ |
| Transaction Tokens (content) | draft-ietf-oauth-transaction-tokens-11 claims, request parameters, Txn-Token header | Internet-Draft (WG) | Jul 2026 | https://datatracker.ietf.org/doc/draft-ietf-oauth-transaction-tokens/ | **[30](ch30.html)** | ✔ |
| IETF SPICE drafts | Secure Patterns for Internet CrEdentials: draft-ietf-spice-sd-cwt-09 (AD Evaluation), -oidc-cwt-07 (Last Call Requested), -glue-id-10, -vdcarch-02; no RFC | Internet-Drafts (WG) | 2026 | https://datatracker.ietf.org/wg/spice/documents/ | [61](ch61.html), [63](ch63.html) | ✔ |
| RFC 9865 | Cursor-Based Pagination of SCIM Resources (updates RFC 7643, 7644) | PS | Oct 2025 | https://www.rfc-editor.org/rfc/rfc9865 | [19](ch19.html), [61](ch61.html) | ✔ (datatracker WG page) |

### 2.11 Decentralized identity and verifiable credentials

| ID | Title | Status | Published | URL | Ch | V |
|---|---|---|---|---|---|---|
| DID 1.0 | Decentralized Identifiers (DIDs) v1.0 | W3C Recommendation | 19 Jul 2022 | https://www.w3.org/TR/did-1.0/ | **[49](ch49.html)** | ✔ |
| DID 1.1 | Decentralized Identifiers (DIDs) v1.1 | W3C Candidate Recommendation Snapshot | 5 Mar 2026 | https://www.w3.org/TR/did-1.1/ | **[49](ch49.html)** | ✔ |
| DID Resolution | Decentralized Identifier Resolution (DID Resolution) v1.0 | W3C Candidate Recommendation Draft (DID 1.1 exit criteria still cite "v0.3") | 20 Nov 2026 | https://www.w3.org/TR/did-resolution/ | **[49](ch49.html)** | ✔ (checked 2026-11-23) |
| did:key | The did:key Method v0.9 | W3C CCG draft (not on the Recommendation track) | — | https://w3c-ccg.github.io/did-key-spec/ | **[49](ch49.html)** | ✔ (checked 2026-11-23) |
| CID 1.0 | Controlled Identifiers v1.0 | W3C Recommendation | 15 May 2025 | https://www.w3.org/TR/cid-1.0/ | **[49](ch49.html)** | ✔ |
| VCDM 2.0 | Verifiable Credentials Data Model v2.0 | W3C Recommendation | 15 May 2025 | https://www.w3.org/TR/vc-data-model-2.0/ | **[50](ch50.html)** | ✔ |
| VC-JOSE-COSE | Securing Verifiable Credentials using JOSE and COSE | W3C Recommendation | May 2025 | https://www.w3.org/TR/vc-jose-cose/ | **[50](ch50.html)** | ◐ |
| VC-DI | Verifiable Credential Data Integrity 1.0 | W3C Recommendation | May 2025 | https://www.w3.org/TR/vc-data-integrity/ | **[50](ch50.html)** | ◐ |
| BSL | Bitstring Status List v1.0 | W3C Recommendation | 15 May 2025 | https://www.w3.org/TR/vc-bitstring-status-list/ | **[50](ch50.html)** | ✔ |
| ISO/IEC 18013-5 | Personal identification — ISO-compliant driving licence — Part 5: Mobile driving licence (mDL) application | ISO/IEC published (second edition at DIS stage, ISO project 91081, checked 2026-11-23) | 2021 | https://www.iso.org/standard/69084.html | **[50](ch50.html)** | ✔ |
| ISO/IEC 18013-7 | Mobile driving licence — Part 7: add-on functions (online presentation) | ISO/IEC TS 18013-7:2025 (Technical Specification) | 2025 | https://www.iso.org/ | **[50](ch50.html)** | ✔ |
| EUDI ARF | European Digital Identity Wallet Architecture and Reference Framework | EU technical framework; v3.0.0 (mid-2026, per Biometric Update 28 Jul 2026 ◐) | — | https://github.com/eu-digital-identity-wallet/eudi-doc-architecture-and-reference-framework | **[50](ch50.html)**, [61](ch61.html) | ⚠ |

### 2.12 Authorization models and engines

| ID | Title | Status | Published | URL | Ch | V |
|---|---|---|---|---|---|---|
| ANSI INCITS 359 | Information Technology — Role Based Access Control | ANSI standard (2004; revision INCITS 359-2012, reaffirmed R2017) | 2004/2012 | https://webstore.ansi.org/standards/incits/incits3592012 | **[22](ch22.html)** | ✔ (2012 revision, 2026-11-23) |
| Zanzibar | Pang et al., "Zanzibar: Google's Consistent, Global Authorization System", USENIX ATC 2019 | Peer-reviewed paper | Jul 2019 | https://www.usenix.org/conference/atc19/presentation/pang | **[24](ch24.html)**, [26](ch26.html) | ✔ (abstract figures, 2026-11-23) |
| OPA / Rego | Open Policy Agent and the Rego language (v1.x; Rego v1 syntax default since OPA 1.0; v1.22.4 used in Labs 11, 13, 15; maintainers joined Apple Aug 2025, project remains in CNCF) | CNCF graduated project | — | https://www.openpolicyagent.org/docs | **[26](ch26.html)** | ✔ (2026-11-23) |
| Cedar | Cedar policy language specification and SDK (4.x; open-sourced May 2023; specification formally verified in Lean) | CNCF Sandbox project (announced 15 Dec 2025); AWS-originated; used by Amazon Verified Permissions (GA 13 Jun 2023) | — | https://docs.cedarpolicy.com/ | **[26](ch26.html)** | ✔ (2026-11-23) |
| OpenFGA | Zanzibar-inspired relationship-based authorization engine (OpenFGA CLI 0.9.0 used in Lab 12) | CNCF Incubating project (Nov 2025) | — | https://openfga.dev/ | **[24](ch24.html)**, [26](ch26.html) | ✔ (2026-11-23) |
| UMA 2.0 | User-Managed Access (UMA) 2.0 Grant for OAuth 2.0 Authorization; Federated Authorization for UMA 2.0 | Kantara Initiative Recommendation (2018; month ◐) | 2018 | https://docs.kantarainitiative.org/uma/ | **[28](ch28.html)** | ◐ (date) |

*(AuthZEN Authorization API 1.0, XACML 3.0 and GNAP are listed in §2.3, §2.5 and §2.1.)*

### 2.13 AI agent protocols

| ID | Title | Status | Published | URL | Ch | V |
|---|---|---|---|---|---|---|
| MCP 2026-07-28 | Model Context Protocol specification, revision 2026-07-28 (stateless core; authorization based on OAuth 2.1 drafts, RFC 9728 protected resource metadata, Client ID Metadata Documents preferred over Dynamic Client Registration) | Current protocol revision; project governed under the Linux Foundation's Agentic AI Foundation | 28 Jul 2026 | https://modelcontextprotocol.io/specification/2026-07-28 | **[52A](ch52a.html)**, [52](ch52.html) | ✔ |
| MCP EMA extension | Enterprise-Managed Authorization (`io.modelcontextprotocol/enterprise-managed-authorization`; ID-JAG) | MCP authorization extension | — | https://modelcontextprotocol.io/extensions/auth/enterprise-managed-authorization | **[52A](ch52a.html)** | ✔ |
| draft-ietf-oauth-identity-assertion-authz-grant | Identity Assertion JWT Authorization Grant (ID-JAG) | Internet-Draft (WG), revision -06, 31 Oct 2026, Standards Track intended | — | https://datatracker.ietf.org/doc/draft-ietf-oauth-identity-assertion-authz-grant/ | **[52A](ch52a.html)** | ✔ |
| MCP earlier revisions | 2025-11-25, 2025-06-18, 2025-03-26, 2024-11-05 | Superseded protocol revisions | — | https://modelcontextprotocol.io/specification/versioning | [52A](ch52a.html) | ✔ |
| A2A | Agent2Agent protocol | Linux Foundation project; v1.0 first stable specification; signed Agent Cards | v1.0 (2026; exact date not stated in LF release of 9 Apr 2026) | https://github.com/a2aproject/A2A | **[52A](ch52a.html)** | ✔ |

### 2.14 Governance, compliance, regulation and security frameworks

| ID | Title | Status | Published | URL | Ch | V |
|---|---|---|---|---|---|---|
| ISO/IEC 27001:2022 | Information security management systems — Requirements | ISO/IEC published | 2022 | https://www.iso.org/standard/27001 | **[61](ch61.html)** | ✔ (year from the designation; RV12) |
| ISO/IEC 27002:2022 | Information security controls | ISO/IEC published | 2022 | https://www.iso.org/standard/75652.html | **[61](ch61.html)** | ✔ (clause numbers and titles from the published table of contents, 3rd ed. 2022-02;) |
| ISO/IEC 29115:2013 | Entity authentication assurance framework; revision registered as ISO/IEC DIS 29115 (stage 40.00, 5 Nov 2026, JTC 1/SC 27) | ISO/IEC published (2013); revision at DIS | 2013 | https://www.iso.org/standard/45138.html | **[61](ch61.html)**, [5](ch05.html) | ✔ (revision stage via national-body record); 2013 edition ◐ |
| ISO/IEC 24760-1 | A framework for identity management — Part 1: Core concepts and terminology (Ed. 3; supersedes 2019) | ISO/IEC published | 2025-09 | https://www.iso.org/standard/87485.html | **[61](ch61.html)**, [2](ch02.html) | ✔ |
| ISO/IEC 29146 | A framework for access management (confirm current edition) | ISO/IEC published | — | https://www.iso.org/ | [61](ch61.html), [21](ch21.html) | ⚠ |
| ISO/IEC 29100 | Privacy framework | ISO/IEC published (amended) | 2011 | https://www.iso.org/ | [51](ch51.html), [61](ch61.html) | ◐ |
| SOC 2 | AICPA Trust Services Criteria (2017, revised points of focus 2022) | AICPA framework | 2017/2022 | https://www.aicpa-cima.com/ | **[61](ch61.html)**, [55](ch55.html) | ◐ (criterion titles CC6.1–CC6.3, CC7.2–CC7.3 from secondary renderings) |
| PCI DSS v4.0.1 | Payment Card Industry Data Security Standard v4.0.1 (future-dated v4.x requirements effective 31 Mar 2025; PCI SSC request for comments on next iteration ran 3 Jun – 20 Jul 2026) | PCI SSC standard | 11 Jun 2024 | https://www.pcisecuritystandards.org/document_library/ | **[61](ch61.html)**, [6](ch06.html), [7](ch07.html), [43](ch43.html) | ✔ |
| GDPR | Regulation (EU) 2016/679 | EU law | 2016 (applies 2018) | https://eur-lex.europa.eu/eli/reg/2016/679/oj | **[61](ch61.html)**, [51](ch51.html) | ✔ (EUR-Lex: entry into force 24 May 2016; applies 25 May 2018 per Art 99(2); RV12) |
| eIDAS 2.0 | Regulation (EU) 2024/1183 amending Regulation (EU) No 910/2014 (European Digital Identity Framework) | EU law | 2024 | https://eur-lex.europa.eu/eli/reg/2024/1183/oj | **[61](ch61.html)**, [50](ch50.html) | ◐ |
| PSD2 RTS SCA | Commission Delegated Regulation (EU) 2018/389 — strong customer authentication and common and secure communication | EU law (in force; successor PSR pending, see next row) | 2018 | https://eur-lex.europa.eu/eli/reg_del/2018/389/oj | **[61](ch61.html)**, [7](ch07.html), [20](ch20.html) | ✔ (EUR-Lex: adopted 27 Nov 2017, applies 14 Sep 2019; RV12) |
| PSD3 / PSR | Third Payment Services Directive and Payment Services Regulation | Provisional agreement; agreed texts published by the Council 23 Apr 2026; Council first-reading position adopted 29 Oct 2026 (voting result ST-15154-2026-INIT for the PSR; Commission communication COM(2026) 609 of 3 Nov 2026); Parliament second reading and OJ publication outstanding (none found 24 Nov 2026); most requirements 21 months after entry into force | — | Council ST-8222-2026-INIT / ST-8221-2026-INIT | **[61](ch61.html)** | ✔ (Council documents, primary;) |
| AMLR | Regulation (EU) 2024/1624 (anti-money laundering) | EU law, applies from 10 Jul 2027 | 2024 | https://eur-lex.europa.eu/eli/reg/2024/1624/oj | **[11](ch11.html)**, [61](ch61.html) | ✔ (C11 rows) |
| RBI digital payment authentication | Reserve Bank of India (Authentication Mechanisms for Digital Payment Transactions) Directions, 2025 | Issued 25 Sep 2025; compliance from 1 Apr 2026 | 2025 | https://rbi.org.in/Scripts/NotificationUser.aspx?Id=12898 | [61](ch61.html) | ✔ (rbi.org.in, primary;) |
| India DPDP | Digital Personal Data Protection Act, 2023 and DPDP Rules, 2025 | Rules notified Nov 2025 (Gazette 13 Nov 2025 per legal commentary; PIB backgrounder says 14 Nov); consent managers 13 Nov 2026; substantive obligations 13 May 2027 | 2023 / 2025 | https://www.meity.gov.in/ | [61](ch61.html) | ✔ (secondary; PIB backgrounder; gazette not fetched —) |
| Kantara SAC (800-63-4) | Kantara Initiative Service Assessment Criteria for SP 800-63A-4 (Mar 2026), 63B-4 and base (Jul 2026); 63C-4 in development | Kantara criteria | 2026 | https://kantarainitiative.org/ | [61](ch61.html) | ✔ (secondary) |
| DORA | Regulation (EU) 2022/2554 — Digital Operational Resilience Act (applies from 17 Jan 2025) | EU law | 2022 | https://eur-lex.europa.eu/eli/reg/2022/2554/oj | **[61](ch61.html)**, [55](ch55.html), [60](ch60.html) | ✔ (Arts 9(4)(c),(d), 10(1), 12(1), 19(1) wording) |
| DORA RTS ICT risk management | Commission Delegated Regulation (EU) 2024/1774 — Art 20 identity management, Art 21 access control | EU law | Jun 2024 | https://eur-lex.europa.eu/eli/reg_del/2024/1774/oj | [55](ch55.html), [61](ch61.html) | ✔ (secondary rendering) |
| DORA RTS incident reporting | Commission Delegated Regulation (EU) 2025/301 — Art 5 time limits (4 h/24 h, 72 h, one month) | EU law | 2025 | https://eur-lex.europa.eu/eli/reg_del/2025/301/oj | [55](ch55.html), [61](ch61.html) | ✔ (secondary rendering) |
| NIS2 | Directive (EU) 2022/2555 | EU law | 2022 | https://eur-lex.europa.eu/eli/dir/2022/2555/oj | [61](ch61.html), [55](ch55.html) | ✔ (Arts 21(2)(i),(j), 23(4) text) |
| OCSF | Open Cybersecurity Schema Framework 1.7.0 (IAM category 3: classes 3001–3006; 6003 API Activity; 2004 Detection Finding) | Open-source schema | 1.7.0 | https://schema.ocsf.io/ | **[55](ch55.html)**, [53](ch53.html) | ✔ (secondary rendering) |
| OWASP ASVS 5.0.0 | Application Security Verification Standard 5.0.0 (17 chapters; new standalone chapters for self-contained tokens and OAuth/OIDC) | OWASP Flagship standard | May 2025 | https://github.com/OWASP/ASVS | **[61](ch61.html)**, all | ✔ |
| OWASP API Top 10 | OWASP API Security Top 10 — 2023 edition | OWASP project | 2023 | https://owasp.org/API-Security/ | **[45](ch45.html)**, [61](ch61.html) | ✔ (all ten entries) |
| MITRE ATT&CK | ATT&CK Enterprise matrix (content v20.1 cited in Part X; technique IDs per) | MITRE knowledge base | v20 (2026) | https://attack.mitre.org/ | **[54](ch54.html)**, [53](ch53.html) | ✔ |
| OWASP NHI Top 10 | OWASP Non-Human Identities Top 10 — 2025 (NHI1 Improper Offboarding … NHI10 Human Use of NHI) | OWASP project | 2025 | https://owasp.github.io/www-project-non-human-identities-top-10/2025/top-10-2025/ | **[29](ch29.html)**, [3](ch03.html), [42](ch42.html) | ✔ |
| OMB M-22-09 | Moving the U.S. Government Toward Zero Trust Cybersecurity Principles | US federal policy memorandum | 26 Jan 2022 | https://www.whitehouse.gov/omb/ | [1](ch01.html), [37](ch37.html), [61](ch61.html) | ✔ |
| CISA ZTMM v2.0 | Zero Trust Maturity Model, Version 2.0 | US federal guidance | Apr 2023 | https://www.cisa.gov/zero-trust-maturity-model | [1](ch01.html), [37](ch37.html), [62](ch62.html) | ✔ (pillar "Networks" per CMS and Microsoft renderings; CISA press release writes "Network";) |
| DoD ZT Strategy | DoD Zero Trust Strategy (7 pillars, 45 capabilities, 152 activities; target level 2027, advanced 2032) | US DoD strategy | Nov 2022 | https://dodcio.defense.gov/Portals/0/Documents/Library/DoD-ZTStrategy.pdf | [37](ch37.html) | ✔ (secondary) |
| CSA SDP v2.0 | Software-Defined Perimeter Specification v2.0 | CSA specification | Mar 2022 | https://cloudsecurityalliance.org/artifacts/software-defined-perimeter-zero-trust-specification-v2/ | [39](ch39.html) | ✔ (date) |

### 2.15 General and editorial references

| ID | Title | Status | Published | URL | Ch | V |
|---|---|---|---|---|---|---|
| RFC 4949 | Internet Security Glossary, Version 2 | Info | Aug 2007 | https://www.rfc-editor.org/rfc/rfc4949 | [2](ch02.html), Glossary | ◐ |
| RFC 2606 | Reserved Top Level DNS Names | BCP 32 | Jun 1999 | https://www.rfc-editor.org/rfc/rfc2606 | Editorial (example domains) | ◐ |
| RFC 6761 | Special-Use Domain Names (`.test`) | PS | Feb 2013 | https://www.rfc-editor.org/rfc/rfc6761 | Editorial, labs | ◐ |
| RFC 7942 | Improving Awareness of Running Code: The Implementation Status Section | BCP 205 | Jul 2016 | https://www.rfc-editor.org/rfc/rfc7942 | Research method | ◐ |
| RFC 9110 | HTTP Semantics | Internet Standard | Jun 2022 | https://www.rfc-editor.org/rfc/rfc9110 | [13](ch13.html), [45](ch45.html) | ◐ |
| RFC 1510 / RFC 1487 / RFC 2058 / RFC 1492 | Historical: Kerberos V5 (1993); X.500 Lightweight Directory Access Protocol (1993); RADIUS (1997); TACACS (1993) | Obsoleted / historical | 1993–1997 | https://www.rfc-editor.org/ | [1](ch01.html), [18](ch18.html) | ✔ |
| RFC 2903 / RFC 2904 | Generic AAA Architecture (Experimental); AAA Authorization Framework (Informational) | Experimental / Info | Aug 2000 | https://www.rfc-editor.org/rfc/rfc2904 | [2](ch02.html) | ✔ |
| RFC 6733 | Diameter Base Protocol (obsoletes RFC 3588) | PS | Oct 2012 | https://www.rfc-editor.org/rfc/rfc6733 | [2](ch02.html), [18](ch18.html) | ✔ |


## Standards dependencies

### 3.1 The OAuth and OpenID stack

```mermaid
flowchart BT
    TLS["TLS 1.3<br/>RFC 9846"]
    JOSE["JOSE<br/>RFC 7515-7519"]
    OAUTH["OAuth 2.0<br/>RFC 6749 / 6750"]
    BCP["OAuth Security BCP<br/>RFC 9700"]
    PKCE["PKCE<br/>RFC 7636"]
    META["AS metadata RFC 8414<br/>RS metadata RFC 9728"]
    SC["Sender-constraining<br/>DPoP RFC 9449, mTLS RFC 8705"]
    REQ["PAR RFC 9126<br/>JAR RFC 9101, RAR RFC 9396"]
    TX["Token exchange<br/>RFC 8693"]
    OIDC["OpenID Connect Core 1.0"]
    FAPI["FAPI 2.0 Security Profile"]
    OIDF["OpenID Federation 1.0/1.1"]
    VCI["OpenID4VCI / OpenID4VP"]
    HAIP["HAIP 1.0"]
    SDJWT["SD-JWT RFC 9901<br/>SD-JWT VC draft"]
    O21["OAuth 2.1 draft"]
    MCP["MCP authorization<br/>2026-07-28"]
    CHAIN["Identity chaining draft"]

    JOSE --> OAUTH
    TLS --> OAUTH
    OAUTH --> BCP
    PKCE --> BCP
    OAUTH --> META
    OAUTH --> SC
    OAUTH --> REQ
    OAUTH --> TX
    OAUTH --> OIDC
    JOSE --> OIDC
    BCP --> FAPI
    SC --> FAPI
    REQ --> FAPI
    OIDC --> FAPI
    OIDC --> OIDF
    JOSE --> OIDF
    OAUTH --> VCI
    SDJWT --> VCI
    VCI --> HAIP
    FAPI --> HAIP
    OIDF --> HAIP
    BCP --> O21
    PKCE --> O21
    O21 --> MCP
    META --> MCP
    TX --> CHAIN
```

### 3.2 Other key dependency chains

| Specification | Normatively builds on |
|---|---|
| SSF 1.0 / CAEP 1.0 / RISC 1.0 | SET (RFC 8417), SET delivery (RFC 8935, 8936), Subject Identifiers (RFC 9493), JWT (RFC 7519) |
| SPIFFE X509-SVID / JWT-SVID / WIT-SVID | X.509 (RFC 5280), JWT/JWS (RFC 7519, 7515); WIT-SVID profiles the WIMSE workload identity token draft |
| WIMSE architecture | SPIFFE concepts, Transaction Tokens draft, RATS (RFC 9334) |
| Transaction Tokens | Token Exchange (RFC 8693), JWT (RFC 7519) |
| Identity chaining | Token Exchange (RFC 8693), JWT bearer grant (RFC 7523) |
| RFC 10024 hybrid TLS | TLS 1.3 (RFC 9846), hybrid framework (RFC 9954), FIPS 203 |
| WebAuthn L3 | CTAP 2.x (authenticator side), COSE (RFC 9052) |
| SD-JWT VC | SD-JWT (RFC 9901), JWT (RFC 7519), PoP semantics (RFC 7800, updated by the draft) |
| HAIP 1.0 | OpenID4VCI, OpenID4VP, SD-JWT VC, ISO/IEC 18013-5, FAPI 2.0 Security Profile, attestation-based client authentication |
| FAPI 2.0 Security Profile | RFC 9700, PKCE, PAR, DPoP or mTLS, RFC 9207, TLS BCP 195 |
| MCP authorization 2026-07-28 | OAuth 2.1 draft, RFC 9728, RFC 8414, RFC 8707, Client ID Metadata Documents draft |

---

## 4. Watchlist — specifications likely to change during authoring

Re-check these at the start of every wave in which a dependent chapter is written.

| Item | Watch for | Affects |
|---|---|---|
| OAuth 2.1 | WG Last Call, IESG approval, RFC publication | 13, 14, 52A |
| Token Status List; Identity chaining | RFC number assignment (both in RFC Editor queue) | 15, 47, 50 |
| SD-JWT VC | WGLC, RFC publication | 50 |
| Transaction Tokens | WGLC outcome | 30, 47 |
| Client ID Metadata Documents | Maturity; adoption beyond MCP | 15, 52A |
| WIMSE drafts | Identifier, workload credentials, WPT, mutual TLS and HTTP signature progression | 29, 30, 32 |
| FIPS 206 (FN-DSA) | Initial public draft, then final (NIST has signalled fixed-point arithmetic requirement) | 60A |
| ML-DSA in TLS; composite signatures; CA/B Forum PQC ballots | RFC publication; Web PKI acceptance | 31, 60A |
| WebAuthn Level 4 | First Public Working Draft | 8, 63 |
| DID 1.1, DID Resolution | Recommendation | 49 |
| MCP | Next revision; enterprise-managed authorization extension | 52, 52A |
| PCI DSS | Next version following the 2026 request for comments (no target date announced at 2026-11-24) | 61 |
| PSD3 / PSR | Official Journal publication; EBA SCA guidelines within 18 months of entry into force | 61 |
| ISO/IEC 29115 | FDIS and publication of the revision | 5, 61 |
| IPSIE | First Implementer's Draft | 57, 61, 63 |
| OIDC for Identity Assurance | Final status | 11, 16 |
| CTAP 2.2, CXP/CXF | Final status | 8 |
| EUDI ARF / eIDAS implementing acts | Versions | 50, 61 |

---
