# BIBLIOGRAPHY — Identity Engineering

**Status:** STRUCTURE + SEED (Phase 1) · **Version:** 0.1.0 · **Date:** 2026-11-12

---

## 1. Entry format

Every source has a stable citation key used in chapters (`[KEY]`) and one entry here. Entries are grouped by category and sorted by key.

```text
[KEY]  Author(s) or Body. "Title". Identifier, Status, Publisher/Venue, Date.
       URL. Accessed YYYY-MM-DD. Chapters: n, n.
```

Key conventions:

| Source type | Key pattern | Example |
|---|---|---|
| RFC | `RFCnnnn` | `[RFC9449]` |
| BCP (when the BCP, not a single RFC, is meant) | `BCPnnn` | `[BCP212]` |
| Internet-Draft | `I-D.<wg>-<short>` | `[I-D.oauth-v2-1]` |
| OpenID Foundation | `OIDF-<SHORT>` | `[OIDF-FAPI2-SP]` |
| W3C | `W3C-<SHORT>` | `[W3C-WEBAUTHN-3]` |
| NIST | `NIST-<SERIES>-<NUMBER>` | `[NIST-SP-800-63B-4]` |
| ISO/IEC | `ISO-<NUMBER>-<YEAR>` | `[ISO-27001-2022]` |
| FIDO | `FIDO-<SHORT>` | `[FIDO-CTAP21]` |
| Paper | `<FirstAuthor><Year><Word>` | `[Pang2019Zanzibar]` |
| Vendor documentation | `VENDOR-<PRODUCT>-<TOPIC>` | `[AWS-EKS-PODID]` |
| Incident report | `INC-<YEAR>-<SHORT>` | `[INC-2024-CSRB-M365]` |

Rules: status and access date are mandatory for every specification; Internet-Drafts include the revision cited; URLs point to the official source, never a mirror.

---

## 2. Seed entries

The following entries are seeded from the Phase 1 research. Full metadata (authors, exact dates) is completed when the citing chapter is researched. Status and dates verified in Phase 1 are taken from `STANDARDS_CATALOGUE.md`.

### 2.1 IETF

```text
[RFC6749]  Hardt, D., Ed. "The OAuth 2.0 Authorization Framework". RFC 6749, Proposed Standard, IETF, Oct 2012.
           https://www.rfc-editor.org/rfc/rfc6749. Chapters: 13, 14, 15.
[RFC9700]  Lodderstedt, T., Bradley, J., Labunets, A., Fett, D. "Best Current Practice for OAuth 2.0 Security".
           RFC 9700, BCP, IETF, Jan 2025. https://www.rfc-editor.org/rfc/rfc9700. Chapters: 14 and all OAuth chapters.
[RFC9846]  Rescorla, E. "The Transport Layer Security (TLS) Protocol Version 1.3". RFC 9846, Proposed Standard,
           IETF, Jul 2026. https://www.rfc-editor.org/rfc/rfc9846. Accessed 2026-11-12. Chapters: 31, 60A.
[RFC9901]  Fett, D., Yasuda, K., Campbell, B. "Selective Disclosure for JSON Web Tokens". RFC 9901, Proposed Standard,
           IETF, Nov 2025. https://www.rfc-editor.org/rfc/rfc9901. Accessed 2026-11-12. Chapters: 50, 51.
[RFC10017] Parecki, A., De Ryck, P., Waite, D. "OAuth 2.0 for Browser-Based Applications". RFC 10017, BCP 212,
           IETF, Aug 2026. https://www.rfc-editor.org/rfc/rfc10017. Accessed 2026-11-12. Chapters: 46, 10.
[RFC10024] Kwiatkowski, K., Kampanakis, P., Westerbaan, B. E., Stebila, D. "Post-Quantum Traditional (PQ/T) Hybrid
           Key Agreement Mechanisms for TLS 1.3". RFC 10024, Proposed Standard, IETF, Aug 2026.
           https://www.rfc-editor.org/rfc/rfc10024. Accessed 2026-11-12. Chapters: 60A, 31.
[I-D.oauth-v2-1]  Hardt, D., Parecki, A., Lodderstedt, T. "The OAuth 2.1 Authorization Framework".
           draft-ietf-oauth-v2-1-17, Internet-Draft (WG; work in progress), IETF, 31 Oct 2026.
           https://datatracker.ietf.org/doc/draft-ietf-oauth-v2-1/. Accessed 2026-11-21. Chapters: 13, 14, 52A.
```

### 2.2 OpenID Foundation

```text
[OIDF-FAPI2-SP]  Fett, D., Tonge, D., Heenan, J. "FAPI 2.0 Security Profile". OpenID Final Specification, Feb 2025.
           https://openid.net/specs/fapi-security-profile-2_0-final.html. Accessed 2026-11-12. Chapters: 20, 14.
[OIDF-FED-1.0]  "OpenID Federation 1.0". OpenID Final Specification, Feb 2026.
           https://openid.net/specs/openid-federation-1_0-final.html. Accessed 2026-11-12. Chapter: 20.
[OIDF-OID4VCI]  Lodderstedt, T., Yasuda, K., Looker, T., Bastian, P. "OpenID for Verifiable Credential Issuance 1.0".
           OpenID Final Specification, Sep 2025. https://openid.net/specs/openid-4-verifiable-credential-issuance-1_0-final.html.
           Accessed 2026-11-12. Chapter: 50.
[OIDF-SSF]  Tulshibagwale, A., et al. "OpenID Shared Signals Framework Specification 1.0". OpenID Final Specification,
           Aug 2025. https://openid.net/specs/openid-sharedsignals-framework-1_0-final.html. Accessed 2026-11-12. Chapter: 40A.
[OIDF-AUTHZEN]  "Authorization API 1.0". OpenID Final Specification (AuthZEN WG), 2026.
           https://openid.net/specs/authorization-api-1_0.html. Accessed 2026-11-12. Chapters: 26, 27.
```

### 2.3 W3C, NIST, FIDO, ISO

```text
[W3C-WEBAUTHN-3]  "Web Authentication: An API for accessing Public Key Credentials — Level 3". W3C Recommendation,
           25 Aug 2026. https://www.w3.org/TR/webauthn-3/. Accessed 2026-11-12. Chapter: 8.
[W3C-VCDM-2.0]  (alias of [W3C-VCDM-2]; retained for Phase 1 references) "Verifiable Credentials Data Model v2.0". W3C Recommendation, 15 May 2025.
           https://www.w3.org/TR/vc-data-model-2.0/. Chapter: 50.
[W3C-DID-1.1]  "Decentralized Identifiers (DIDs) v1.1". W3C Candidate Recommendation Snapshot, 5 Mar 2026.
           https://www.w3.org/TR/did-1.1/. Accessed 2026-11-12. Chapter: 49.
[NIST-SP-800-63-4]  NIST. "Digital Identity Guidelines". SP 800-63-4, Final, 31 Jul 2025.
           https://doi.org/10.6028/NIST.SP.800-63-4. Accessed 2026-11-12. Chapters: 5, 11, 61.
[NIST-FIPS-203]  NIST. "Module-Lattice-Based Key-Encapsulation Mechanism Standard". FIPS 203, Final, 13 Aug 2024.
           https://csrc.nist.gov/pubs/fips/203/final. Chapter: 60A.
```

### 2.4 Papers and incident reports (to be completed during chapter research)

```text
[Fett2016OAuth]  Fett, D., Küsters, R., Schmitz, G. "A Comprehensive Formal Security Analysis of OAuth 2.0".
           ACM CCS 2016. Chapter: 13, 14.
[Fett2017OIDC]  Fett, D., Küsters, R., Schmitz, G. "The Web SSO Standard OpenID Connect: In-Depth Formal Security
           Analysis and Security Guidelines". IEEE CSF 2017. Chapter: 16.
[Fett2019FAPI]  Fett, D., Hosseyni, P., Küsters, R. "An Extensive Formal Security Analysis of the OpenID
           Financial-grade API". IEEE S&P 2019. Chapter: 20.
[Somorovsky2012SAML]  Somorovsky, J., et al. "On Breaking SAML: Be Whoever You Want to Be". USENIX Security 2012.
           Chapter: 12.
[Jager2011XMLENC] Jager, T., Somorovsky, J. "How to Break XML Encryption". ACM CCS 2011.
           https://nds.rub.de/research/publications/breaking-xml-encryption. Accessed 2026-11-21. Chapters: 12.
[Pang2019Zanzibar]  Pang, R., et al. "Zanzibar: Google's Consistent, Global Authorization System". USENIX ATC 2019.
           Chapter: 24.
[Bonneau2012Quest]  Bonneau, J., Herley, C., van Oorschot, P. C., Stajano, F. "The Quest to Replace Passwords".
           IEEE S&P 2012. Chapter: 5, 6.
[Barbosa2021FIDO2]  Barbosa, M., et al. "Provable Security Analysis of FIDO2". CRYPTO 2021. Chapter: 8.
[Georgiev2012Dangerous]  Georgiev, M., et al. "The Most Dangerous Code in the World: Validating SSL Certificates in
           Non-Browser Software". ACM CCS 2012. Chapter: 31.
[Greshake2023Injection]  Greshake, K., et al. "Not What You've Signed Up For: Compromising Real-World LLM-Integrated
           Applications with Indirect Prompt Injection". 2023. Chapter: 52.
[INC-2024-CSRB-M365]  Cyber Safety Review Board. Review of the Summer 2023 Microsoft Exchange Online Intrusion. 2024.
           Chapters: 12A, 56.
```

### 2.5 Added for Chapter 1 (Wave 1)

```text
[Morris1979Password]  Morris, R., Thompson, K. "Password Security: A Case History". Communications of the ACM 22(11),
           Nov 1979. Chapter: 1, 6.
[Steiner1988Kerberos]  Steiner, J., Neuman, C., Schiller, J. "Kerberos: An Authentication Service for Open Network
           Systems". USENIX Winter Conference, 1988. Chapters: 1, 18.
[Ward2014BeyondCorp]  Ward, R., Beyer, B. "BeyondCorp: A New Approach to Enterprise Security". ;login: 39(6), Dec 2014.
           Chapters: 1, 38.
[VZ-DBIR-2026]  Verizon. "2026 Data Breach Investigations Report". Industry report. Chapter: 1. (Re-verify figures
           against the full report at copy-edit.)
[MS-MDDR-2025]  Microsoft. "Microsoft Digital Defense Report 2025" (Jul 2024 – Jun 2025). Chapter: 1.
[CS-GTR-2026]  CrowdStrike. "2026 Global Threat Report". https://www.crowdstrike.com/en-us/global-threat-report/.
           Chapter: 1.
[CYBERARK-2026]  Palo Alto Networks (which acquired CyberArk, Feb 2026). "2026 Identity Security Landscape"
           (survey, n = 2,930 cybersecurity leaders; machine-identity ratio includes AI agents). URL to re-confirm (now under paloaltonetworks.com).
           https://www.cyberark.com/threat-landscape/. Chapters: 1, 29.
[CISA-AA21-008A]  CISA. "Detecting Post-Compromise Threat Activity in Microsoft Cloud Environments". AA21-008A,
           8 Jan 2021. Chapters: 1, 12, 54.
[CISA-AA23-320A]  CISA, FBI. "Scattered Spider". AA23-320A, Nov 2023 (updated Jul 2025).
           https://www.cisa.gov/news-events/cybersecurity-advisories/aa23-320a. Chapters: 1, 11, 54.
[OKTA-2023]  Okta. Root cause analysis of unauthorized access to Okta's support case management system, 3 Nov 2023.
           https://sec.okta.com/articles/2023/11/unauthorized-access-oktas-support-case-management-system-root-cause/.
           Chapters: 1, 10, 38, 40, 56.
[MS-MIDNIGHT-2024]  Microsoft Threat Intelligence. "Midnight Blizzard: Guidance for responders on nation-state attack",
           25 Jan 2024. https://www.microsoft.com/en-us/security/blog/2024/01/25/midnight-blizzard-guidance-for-responders-on-nation-state-attack/.
           Chapters: 1, 15, 54.
[MANDIANT-UNC5537]  Mandiant. "UNC5537 Targets Snowflake Customer Instances for Data Theft and Extortion", 10 Jun 2024.
           https://cloud.google.com/blog/topics/threat-intelligence/unc5537-snowflake-data-theft-extortion. Chapters: 1, 6, 53.
[UBER-2022]  Uber Technologies. Security update, 19 Sep 2022 (Exhibit 99.1 to Form 8-K).
           https://www.sec.gov/Archives/edgar/data/1543151/000155278122000558/e22427_ex99-1.htm. Chapters: 1, 7, 37 (also uber.com/newsroom/security-update).
[GTIG-UNC6395]  Google Threat Intelligence Group. Report on Salesloft Drift OAuth token abuse (UNC6395), 26 Aug 2025,
           updated 28 Aug 2025. Chapters: 1, 15, 29.
[FIDO-2026]  FIDO Alliance. Authenticate 2026 announcements and Passkey Index, Oct 2026. Chapters: 1, 8.
[NIST-NCCOE-AGENT-2026]  NIST NCCoE. "Accelerating the Adoption of Software and Artificial Intelligence Agent Identity and Authorization",
           concept paper, 5 Feb 2026. https://csrc.nist.gov/pubs/other/2026/02/05/accelerating-the-adoption-of-software-and-ai-agent/ipd.
           Chapters: 1, 3, 52.
[NIST-IR-8547]  NIST. "Transition to Post-Quantum Cryptography Standards". IR 8547, Final, 27 Oct 2026.
           https://csrc.nist.gov/pubs/ir/8547/final. Chapters: 1, 4A, 60A.
[OMB-M-22-09]  OMB. "Moving the U.S. Government Toward Zero Trust Cybersecurity Principles". M-22-09, 26 Jan 2022.
           Chapters: 1, 37.
[CISA-ZTMM-2]  CISA. "Zero Trust Maturity Model", Version 2.0, Apr 2023. Chapters: 1, 37.
```

### 2.6 Added for Chapter 2 (Wave 1)

```text
[Lampson1971Protection]  Lampson, B. "Protection". Proc. 5th Princeton Conf. on Information Sciences and Systems, 1971;
           reprinted ACM SIGOPS Operating Systems Review 8(1), Jan 1974. Chapters: 2, 21.
[Anderson1972Planning]  Anderson, J. P. "Computer Security Technology Planning Study". ESD-TR-73-51, USAF Electronic
           Systems Division, Oct 1972. Chapters: 2, 27.
[Saltzer1975Protection]  Saltzer, J., Schroeder, M. "The Protection of Information in Computer Systems". Proceedings of
           the IEEE 63(9), Sep 1975. Chapters: 2, 21, 22.
[DoD-TCSEC]  US Department of Defense. "Trusted Computer System Evaluation Criteria". DoD 5200.28-STD, Dec 1985.
           Historical. Chapter: 2.
[Hardy1988Deputy]  Hardy, N. "The Confused Deputy (or why capabilities might have been invented)". ACM SIGOPS Operating
           Systems Review 22(4), Oct 1988. Chapters: 2, 15, 52.
[RFC2904]  Vollbrecht, J. et al. "AAA Authorization Framework". RFC 2904, Aug 2000. Informational. Chapters: 2, 18.
[ISO-24760-1-2025]  ISO/IEC 24760-1:2025 (Ed. 3, Sep 2025) "Information security, cybersecurity and privacy protection —
           A framework for identity management — Part 1: Core concepts and terminology". Supersedes 2019. Chapters: 2, 3.
[RFC2866]  Rigney, C. "RADIUS Accounting". RFC 2866, Jun 2000. Informational. Chapters: 2, 18.
[RFC3161]  Adams, C. et al. "Internet X.509 PKI Time-Stamp Protocol (TSP)". RFC 3161, Aug 2001. Chapters: 2, 4A.
[Kohnfelder1999Threats]  Kohnfelder, L., Garg, P. "The threats to our products". Microsoft Interface, 1 Apr 1999.
           Chapters: 2, 54.
[OMB-M-04-04]  OMB. "E-Authentication Guidance for Federal Agencies". M-04-04, Dec 2003. Historical. Chapter: 2.
[EU-910-2014]  Regulation (EU) No 910/2014 (eIDAS), as amended by Regulation (EU) 2024/1183. Chapters: 2, 50.
[PCI-DSS-4.0.1]  PCI Security Standards Council. "Payment Card Industry Data Security Standard" v4.0.1, Jun 2024.
           Chapters: 2, 61.
```

### 2.7 Added after the independent reviews of Chapters 1 and 2 (2026-11-12)

All accessed 2026-11-12. RFC URLs follow the RFC Editor's canonical pattern.

```text
[RFC1510]  Kohl, J., Neuman, C. "The Kerberos Network Authentication Service (V5)". RFC 1510, Sep 1993. Obsoleted by
           RFC 4120; Historic (RFC 6649). https://www.rfc-editor.org/rfc/rfc1510. Chapters: 1, 18.
[RFC1487]  Yeong, W., Howes, T., Kille, S. "X.500 Lightweight Directory Access Protocol". RFC 1487, Jul 1993.
           Obsoleted by RFC 1777. https://www.rfc-editor.org/rfc/rfc1487. Chapter: 1.
[RFC2865]  Rigney, C. et al. "Remote Authentication Dial In User Service (RADIUS)". RFC 2865, Draft Standard, Jun 2000.
           https://www.rfc-editor.org/rfc/rfc2865. Chapters: 1, 18.
[RFC4120]  Neuman, C. et al. "The Kerberos Network Authentication Service (V5)". RFC 4120, Proposed Standard, Jul 2005.
           https://www.rfc-editor.org/rfc/rfc4120. Chapters: 1, 18.
[RFC4511]  Sermersheim, J., Ed. "Lightweight Directory Access Protocol (LDAP): The Protocol". RFC 4511, Proposed
           Standard, Jun 2006. https://www.rfc-editor.org/rfc/rfc4511. Chapters: 1, 44.
[RFC4949]  Shirey, R. "Internet Security Glossary, Version 2". RFC 4949 (FYI 36), Informational, Aug 2007.
           https://www.rfc-editor.org/rfc/rfc4949. Chapters: 2 and throughout.
[RFC5849]  Hammer-Lahav, E., Ed. "The OAuth 1.0 Protocol". RFC 5849, Informational, Apr 2010.
           https://www.rfc-editor.org/rfc/rfc5849. Chapters: 1, 13.
[RFC6750]  Jones, M., Hardt, D. "The OAuth 2.0 Authorization Framework: Bearer Token Usage". RFC 6750, Proposed
           Standard, Oct 2012. https://www.rfc-editor.org/rfc/rfc6750. Chapters: 1, 13, 14.
[RFC8176]  Jones, M., Hunt, P., Nadalin, A. "Authentication Method Reference Values". RFC 8176, Proposed Standard,
           Jun 2017. https://www.rfc-editor.org/rfc/rfc8176. Chapters: 2, 7, 16.
[RFC8693]  Jones, M. et al. "OAuth 2.0 Token Exchange". RFC 8693, Proposed Standard, Jan 2020.
           https://www.rfc-editor.org/rfc/rfc8693. Chapters: 2, 15, 52.
[RFC9470]  Bertocci, V., Campbell, B. "OAuth 2.0 Step Up Authentication Challenge Protocol". RFC 9470, Proposed
           Standard, Sep 2023. https://www.rfc-editor.org/rfc/rfc9470. Chapters: 2, 7.
[I-D.wimse-arch]  IETF WIMSE WG. "Workload Identity in a Multi System Environment (WIMSE) Architecture".
           draft-ietf-wimse-arch-08, Internet-Draft (work in progress), Jul 2026.
           https://datatracker.ietf.org/doc/draft-ietf-wimse-arch/. Chapters: 1, 29, 30.
[ITU-X509]  ITU-T. Recommendation X.509, first edition 1988 (current edition per ITU-T).
           https://www.itu.int/rec/T-REC-X.509. Chapters: 1, 31.
[OASIS-SAML2]  OASIS. "Security Assertion Markup Language (SAML) V2.0". OASIS Standard, Mar 2005.
           https://docs.oasis-open.org/security/saml/v2.0/. Chapters: 1, 12.
[OIDF-OIDC-CORE]  Sakimura, N. et al. "OpenID Connect Core 1.0 incorporating errata set 2". OpenID Final.
           https://openid.net/specs/openid-connect-core-1_0.html. Chapters: 1, 16.
[W3C-WEBAUTHN-1]  W3C. "Web Authentication: An API for accessing Public Key Credentials Level 1". W3C Recommendation,
           4 Mar 2019 (superseded). https://www.w3.org/TR/2019/REC-webauthn-1-20190304/. Chapters: 1, 8.
[W3C-VCDM-2]  W3C. "Verifiable Credentials Data Model v2.0". W3C Recommendation, May 2025.
           https://www.w3.org/TR/vc-data-model-2.0/. Chapters: 1, 49.
[NIST-SP-800-207]  Rose, S. et al. "Zero Trust Architecture". NIST SP 800-207, Final, Aug 2020.
           https://doi.org/10.6028/NIST.SP.800-207. Chapters: 1, 37, 38.
[NIST-SP-800-63A-4]  NIST. "Digital Identity Guidelines: Identity Proofing and Enrollment". SP 800-63A-4, Final,
           Jul 2025. https://doi.org/10.6028/NIST.SP.800-63A-4. Chapters: 2, 11.
[NIST-SP-800-63C-4]  NIST. "Digital Identity Guidelines: Federation and Assertions". SP 800-63C-4, Final, Jul 2025.
           https://doi.org/10.6028/NIST.SP.800-63C-4. Chapters: 2, 17.
[MCP-2026-07-28]  Model Context Protocol. Specification, revision 2026-07-28 (published protocol revision; not a
           standards-body specification). https://modelcontextprotocol.io/specification/2026-07-28. Chapters: 1, 52A.
[MS-ADTS]  Microsoft. "[MS-ADTS]: Active Directory Technical Specification". Open specification.
           https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/. Chapters: 1, 44.
[MS-NLMP]  Microsoft. "[MS-NLMP]: NT LAN Manager (NTLM) Authentication Protocol". Open specification.
           https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-nlmp/. Chapters: 1, 18.
[OWASP-NHI-2025]  OWASP. "Non-Human Identities Top 10" (2025). https://owasp.org/www-project-non-human-identities-top-10/.
           Chapters: 2, 3, 29.
[JERICHO-2004]  The Open Group. Jericho Forum (work from about 2003, launched 2004; dissolved 2013). No stable
           official URL; cite The Open Group's archived Jericho Forum publications. Chapters: 1, 37.
[Kindervag2010]  Kindervag, J. "No More Chewy Centers: Introducing the Zero Trust Model of Information Security".
           Forrester Research, 2010 (subscription). Title matched to secondary listings only. Chapters: 1, 37.
```

**Still to complete (R1-27, ◐):** verified URLs for [VZ-DBIR-2026], [MS-MDDR-2025], [CISA-AA21-008A], [GTIG-UNC6395] (full URL), [FIDO-2026] (two pages), [CISA-ZTMM-2], [OMB-M-22-09], [CYBERARK-2026], [Morris1979Password], [Steiner1988Kerberos], [Ward2014BeyondCorp], and the historical papers added for Chapter 2.

### 2.8 Added for Chapter 3 (2026-11-12)

All accessed 2026-11-12.

```text
[OWASP-NHI-2025]  (see §2.7) NHI1:2025 Improper Offboarding; NHI2 Secret Leakage; NHI3 Vulnerable Third-Party NHI;
           NHI4 Insecure Authentication; NHI5 Overprivileged NHI; NHI6 Insecure Cloud Deployment Configurations;
           NHI7 Long-Lived Secrets; NHI8 Environment Isolation; NHI9 NHI Reuse; NHI10 Human Use of NHI.
[SPIFFE-ID]  SPIFFE project. "SPIFFE ID" specification. https://github.com/spiffe/spiffe/blob/main/standards/SPIFFE-ID.md.
           Chapters: 3, 32.
[K8S-SA]  Kubernetes documentation. "Service Accounts" (concepts) and "Managing Service Accounts" (v1.37).
           https://kubernetes.io/docs/concepts/security/service-accounts/. Chapters: 3, 33.
[K8S-APISERVER]  Kubernetes documentation. "kube-apiserver" command-line reference (--service-account-extend-token-expiration).
           https://kubernetes.io/docs/reference/command-line-tools-reference/kube-apiserver/. Chapters: 3, 33.
[AWS-EKS-SA]  Amazon Web Services. "Service accounts", Amazon EKS User Guide (extended token expiry, stale-token annotation).
           https://docs.aws.amazon.com/eks/latest/userguide/service-accounts.html. Chapters: 3, 33.
[IEEE-802.1AR-2018]  IEEE. "IEEE Standard for Local and Metropolitan Area Networks — Secure Device Identity".
           IEEE Std 802.1AR-2018; ML-DSA amendment P802.1AReg approved, in pre-publication editing; maintenance revision P802.1AR-2018-Rev drafting. https://1.ieee802.org/security/802-1ar/.
           Chapters: 3, 31A.
[RFC9334]  Birkholz, H. et al. "Remote ATtestation procedureS (RATS) Architecture". RFC 9334, Informational, Jan 2023.
           https://www.rfc-editor.org/rfc/rfc9334. Chapters: 3, 31A, 32.
[RFC9711]  Lundblade, L., Mandyam, G., O'Donoghue, J., Wallace, C. "The Entity Attestation Token (EAT)". RFC 9711,
           Proposed Standard, Apr 2025. https://www.rfc-editor.org/rfc/rfc9711. Chapters: 3, 31A.
[RFC7591]  Richer, J., Ed. et al. "OAuth 2.0 Dynamic Client Registration Protocol". RFC 7591, Proposed Standard, Jul 2015.
           https://www.rfc-editor.org/rfc/rfc7591. Chapters: 3, 13.
[RFC7523]  Jones, M., Campbell, B., Mortimore, C. "JSON Web Token (JWT) Profile for OAuth 2.0 Client Authentication and
           Authorization Grants". RFC 7523, Proposed Standard, May 2015. https://www.rfc-editor.org/rfc/rfc7523. Chapters: 3, 14, 34.
[RFC8705]  Campbell, B. et al. "OAuth 2.0 Mutual-TLS Client Authentication and Certificate-Bound Access Tokens".
           RFC 8705, Proposed Standard, Feb 2020. https://www.rfc-editor.org/rfc/rfc8705. Chapters: 3, 14, 34.
[RFC8707]  Campbell, B., Bradley, J., Tschofenig, H. "Resource Indicators for OAuth 2.0". RFC 8707, Proposed Standard,
           Feb 2020. https://www.rfc-editor.org/rfc/rfc8707. Chapters: 3, 14, 45.
[RFC9728]  Jones, M.B., Hunt, P., Parecki, A. "OAuth 2.0 Protected Resource Metadata". RFC 9728, Proposed Standard,
           Apr 2025. https://www.rfc-editor.org/rfc/rfc9728. Chapters: 3, 45, 52A.
[MS-SVC-ACCOUNTS]  Microsoft Learn. "Understand service accounts" (Active Directory Domain Services).
           https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-service-accounts. Chapters: 3, 44.
[MS-GMSA]  Microsoft Learn. "Group Managed Service Accounts overview".
           https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-managed-service-accounts/group-managed-service-accounts/group-managed-service-accounts-overview.
           Chapters: 3, 44.
[NIST-SP-800-53r5]  NIST. "Security and Privacy Controls for Information Systems and Organizations". SP 800-53 Rev. 5,
           Final (with updates). https://doi.org/10.6028/NIST.SP.800-53r5. Chapters: 3, 22, 43, 61.
[GDPR]  Regulation (EU) 2016/679 (General Data Protection Regulation). https://eur-lex.europa.eu/eli/reg/2016/679/oj.
           Chapters: 3, 51.
[W3C-DID-1.0]  W3C. "Decentralized Identifiers (DIDs) v1.0". W3C Recommendation, 19 Jul 2022.
           https://www.w3.org/TR/did-1.0/. Chapters: 3, 49.
[W3C-DID-1.1]  W3C. "Decentralized Identifiers (DIDs) v1.1". Candidate Recommendation Snapshot, 5 Mar 2026.
           https://www.w3.org/TR/2026/CR-did-1.1-20260305/. Chapters: 3, 49.
[EU-2024-2979]  Commission Implementing Regulation (EU) 2024/2979 (integrity and core functionalities of European Digital
           Identity Wallets), entered into force 24 Dec 2024; see also 2024/2981 (certification), same date. https://eur-lex.europa.eu/eli/reg_impl/2024/2979/oj. Chapters: 3, 50.
[RFC10070]  "Updates to OAuth 2.0 JSON Web Token (JWT) Client Authentication and Assertion-Based Authorization Grants".
           RFC 10070, Proposed Standard, Nov 2026 (updates RFC 7521, 7522, 7523, 9126; formerly draft-ietf-oauth-rfc7523bis).
           https://www.rfc-editor.org/rfc/rfc10070. Accessed 2026-11-13. Chapters: 3, 4, 13, 14, 34.
[EU-2024-1183]  Regulation (EU) 2024/1183 amending Regulation (EU) No 910/2014 (European Digital Identity Framework),
           in force 20 May 2024. https://eur-lex.europa.eu/eli/reg/2024/1183/oj. Chapters: 3, 50.
```

---

### 2.9 Added for Chapter 4 (2026-11-12)

```text
[OASIS-XACML-3]  Rissanen, E., Ed. "eXtensible Access Control Markup Language (XACML) Version 3.0". OASIS Standard,
           22 Jan 2013 (with later errata). https://docs.oasis-open.org/xacml/3.0/. Accessed 2026-11-12. Chapters: 4, 26, 27.
[RFC8414]  Jones, M., Sakimura, N., Bradley, J. "OAuth 2.0 Authorization Server Metadata". RFC 8414, Proposed Standard,
           Jun 2018. https://www.rfc-editor.org/rfc/rfc8414. Chapters: 4, 13.
[RFC9207]  Meyer zu Selhausen, K., Fett, D. "OAuth 2.0 Authorization Server Issuer Identification". RFC 9207, Proposed
           Standard, Mar 2022. https://www.rfc-editor.org/rfc/rfc9207. Chapters: 4, 14.
[RFC7643]  Hunt, P., Ed., et al. "System for Cross-domain Identity Management: Core Schema". RFC 7643, Proposed Standard,
           Sep 2015. https://www.rfc-editor.org/rfc/rfc7643. Chapters: 4, 19.
[RFC7644]  Hunt, P., Ed., et al. "System for Cross-domain Identity Management: Protocol". RFC 7644, Proposed Standard,
           Sep 2015. https://www.rfc-editor.org/rfc/rfc7644. Chapters: 4, 19.
[KEYCLOAK-26.8]  Keycloak project. "Keycloak 26.8 documentation and release notes" (26.8.0 released 1 Oct 2026; 26.8.2 on
           5 Nov 2026). https://www.keycloak.org/documentation. Accessed 2026-11-12. Chapters: 4, 57; Lab 01.
```

### 2.10 Added for Chapter 4A (2026-11-12)

```text
[NIST-FIPS-180-4]  NIST. "Secure Hash Standard (SHS)". FIPS 180-4, Final, Aug 2015.
           https://csrc.nist.gov/pubs/fips/180-4/upd1/final. Accessed 2026-11-12. Chapters: 4A.
[NIST-FIPS-202]  NIST. "SHA-3 Standard: Permutation-Based Hash and Extendable-Output Functions". FIPS 202, Final, Aug 2015.
           https://csrc.nist.gov/pubs/fips/202/final. Accessed 2026-11-12. Chapters: 4A.
[NIST-FIPS-198-1]  NIST. "The Keyed-Hash Message Authentication Code (HMAC)". FIPS 198-1, Final, Jul 2008.
           https://csrc.nist.gov/pubs/fips/198-1/final. Accessed 2026-11-12. Chapters: 4A.
[NIST-FIPS-186-5]  NIST. "Digital Signature Standard (DSS)". FIPS 186-5, Final, Feb 2023.
           https://csrc.nist.gov/pubs/fips/186-5/final. Accessed 2026-11-12. Chapters: 4A, 8, 12A.
[NIST-SP-800-186]  NIST. "Recommendations for Discrete Logarithm-based Cryptography: Elliptic Curve Domain Parameters". SP 800-186, Final, Feb 2023.
           https://csrc.nist.gov/pubs/sp/800/186/final. Accessed 2026-11-12. Chapters: 4A.
[NIST-FIPS-204]  NIST. "Module-Lattice-Based Digital Signature Standard". FIPS 204, Final, 13 Aug 2024.
           https://csrc.nist.gov/pubs/fips/204/final. Accessed 2026-11-12. Chapters: 4A, 60A.
[NIST-FIPS-205]  NIST. "Stateless Hash-Based Digital Signature Standard". FIPS 205, Final, 13 Aug 2024.
           https://csrc.nist.gov/pubs/fips/205/final. Accessed 2026-11-12. Chapters: 4A, 60A.
[NIST-SP-800-38D]  Dworkin, M. "Recommendation for Block Cipher Modes of Operation: Galois/Counter Mode (GCM) and GMAC". SP 800-38D, Final, Nov 2007.
           https://csrc.nist.gov/pubs/sp/800/38/d/final. Accessed 2026-11-12. Chapters: 4A, 35.
[NIST-SP-800-57-1R5]  Barker, E. "Recommendation for Key Management: Part 1 – General". SP 800-57 Part 1 Rev. 5, Final, May 2020. (Rev. 6 initial public draft, 5 Dec 2025.)
           https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final. Accessed 2026-11-12. Chapters: 4A, 35.
[NIST-SP-800-90C]  Barker, E., Kelsey, J., McKay, K., Roginsky, A., Sönmez Turan, M. "Recommendation for Random Bit Generator (RBG) Constructions". SP 800-90C, Final, Sep 2025.
           https://csrc.nist.gov/pubs/sp/800/90/c/final. Accessed 2026-11-12. Chapters: 4A.
[NIST-SP-800-131A-R2]  Barker, E., Roginsky, A. "Transitioning the Use of Cryptographic Algorithms and Key Lengths". SP 800-131A Rev. 2, Final, Mar 2019. (Rev. 3 initial public draft, 21 Oct 2024.)
           https://csrc.nist.gov/pubs/sp/800/131/a/r2/final. Accessed 2026-11-12. Chapters: 4A, 60A.
[NIST-SP-800-227]  Alagic, G., et al. "Recommendations for Key-Encapsulation Mechanisms". SP 800-227, Final, Sep 2025.
           https://csrc.nist.gov/pubs/sp/800/227/final. Accessed 2026-11-12. Chapters: 4A, 60A.
[NIST-HQC-2025]  NIST. "NIST Selects HQC as Fifth Algorithm for Post-Quantum Encryption". News release, 11 Mar 2025; selection report NIST IR 8545.
           https://www.nist.gov/news-events/news/2025/03/nist-selects-hqc-fifth-algorithm-post-quantum-encryption. Accessed 2026-11-12. Chapters: 4A, 60A.
[RFC2104]  Krawczyk, H., Bellare, M., Canetti, R. "HMAC: Keyed-Hashing for Message Authentication". RFC 2104, Informational, Feb 1997.
           https://www.rfc-editor.org/rfc/rfc2104. Accessed 2026-11-12. Chapters: 4A.
[RFC5869]  Krawczyk, H., Eronen, P. "HMAC-based Extract-and-Expand Key Derivation Function (HKDF)". RFC 5869, Informational, May 2010.
           https://www.rfc-editor.org/rfc/rfc5869. Accessed 2026-11-12. Chapters: 4A.
[RFC7748]  Langley, A., Hamburg, M., Turner, S. "Elliptic Curves for Security". RFC 7748, Informational, Jan 2016.
           https://www.rfc-editor.org/rfc/rfc7748. Accessed 2026-11-12. Chapters: 4A.
[RFC8017]  Moriarty, K., Ed., et al. "PKCS #1: RSA Cryptography Specifications Version 2.2". RFC 8017, Informational, Nov 2016.
           https://www.rfc-editor.org/rfc/rfc8017. Accessed 2026-11-12. Chapters: 4A, 12A.
[RFC8032]  Josefsson, S., Liusvaara, I. "Edwards-Curve Digital Signature Algorithm (EdDSA)". RFC 8032, Informational, Jan 2017.
           https://www.rfc-editor.org/rfc/rfc8032. Accessed 2026-11-12. Chapters: 4A, 8.
[RFC8439]  Nir, Y., Langley, A. "ChaCha20 and Poly1305 for IETF Protocols". RFC 8439, Informational, Jun 2018.
           https://www.rfc-editor.org/rfc/rfc8439. Accessed 2026-11-12. Chapters: 4A.
[RFC6979]  Pornin, T. "Deterministic Usage of the Digital Signature Algorithm (DSA) and Elliptic Curve Digital Signature Algorithm (ECDSA)". RFC 6979, Informational, Aug 2013.
           https://www.rfc-editor.org/rfc/rfc6979. Accessed 2026-11-12. Chapters: 4A.
[RFC5280]  Cooper, D., et al. "Internet X.509 Public Key Infrastructure Certificate and Certificate Revocation List (CRL) Profile". RFC 5280, Proposed Standard, May 2008.
           https://www.rfc-editor.org/rfc/rfc5280. Accessed 2026-11-12. Chapters: 4A, 31.
[RFC7518]  Jones, M. "JSON Web Algorithms (JWA)". RFC 7518, Proposed Standard, May 2015.
           https://www.rfc-editor.org/rfc/rfc7518. Accessed 2026-11-12. Chapters: 4A, 12A.
[RFC8725]  Sheffer, Y., Hardt, D., Jones, M. "JSON Web Token Best Current Practices". RFC 8725, BCP 225, Feb 2020.
           https://www.rfc-editor.org/rfc/rfc8725. Accessed 2026-11-12. Chapters: 4A, 12A.
[RFC9864]  Jones, M.B., Steele, O. "Fully-Specified Algorithms for JSON Object Signing and Encryption (JOSE) and CBOR Object Signing and Encryption (COSE)". RFC 9864, Proposed Standard, Oct 2025.
           https://www.rfc-editor.org/rfc/rfc9864. Accessed 2026-11-12. Chapters: 4A, 12A.
[RFC9964]  Prorock, M., Steele, O. "ML-DSA for JSON Object Signing and Encryption (JOSE) and CBOR Object Signing and Encryption (COSE)". RFC 9964, Proposed Standard, May 2026.
           https://www.rfc-editor.org/rfc/rfc9964. Accessed 2026-11-12. Chapters: 4A, 12A, 60A.
[RFC9881]  Massimo, J., Kampanakis, P., Turner, S., Westerbaan, B. E. "Internet X.509 Public Key Infrastructure — Algorithm Identifiers for the Module-Lattice-Based Digital Signature Algorithm (ML-DSA)". RFC 9881, Proposed Standard, Oct 2025.
           https://www.rfc-editor.org/rfc/rfc9881. Accessed 2026-11-12. Chapters: 4A, 60A.
[RFC10073] Ounsworth, M., Gray, J., Pala, M., Klaußner, J., Fluhrer, S. "Composite Module-Lattice-Based Digital Signature Algorithm (ML-DSA) for Use in X.509 Public Key Infrastructure". RFC 10073, Proposed Standard, Nov 2026.
           https://www.rfc-editor.org/rfc/rfc10073. Accessed 2026-11-21. Chapters: 4A, 60A.
[RFC9935]  "Internet X.509 Public Key Infrastructure — Algorithm Identifiers for the Module-Lattice-Based Key-Encapsulation Mechanism (ML-KEM)". RFC 9935, Proposed Standard, Mar 2026.
           https://www.rfc-editor.org/rfc/rfc9935. Accessed 2026-11-12. Chapters: 4A, 60A.
[RFC9794]  Driscoll, F., Parsons, M., Hale, B. "Terminology for Post-Quantum Traditional Hybrid Schemes". RFC 9794, Informational, Jun 2025.
           https://www.rfc-editor.org/rfc/rfc9794. Accessed 2026-11-12. Chapters: 4A, 60A.
[CVE-2022-21449]  NIST NVD. "CVE-2022-21449" (Oracle Java SE ECDSA signature verification; CVSS 3 7.5); Madden, N. "CVE-2022-21449: Psychic Signatures in Java", 19 Apr 2022.
           https://nvd.nist.gov/vuln/detail/CVE-2022-21449 ; https://neilmadden.blog/2022/04/19/psychic-signatures-in-java/. Accessed 2026-11-12. Chapters: 4A, 12A.
[JEP-452]  OpenJDK. JEP 452 "Key Encapsulation Mechanism API" (JDK 21).
           https://openjdk.org/jeps/452. Accessed 2026-11-12. Chapters: 4A; Lab 37.
[NIST-SP-800-90A-R1]  Barker, E., Kelsey, J. "Recommendation for Random Number Generation Using Deterministic Random Bit Generators". SP 800-90A Rev. 1, Final, Jun 2015.
           https://csrc.nist.gov/pubs/sp/800/90/a/r1/final. Accessed 2026-11-12. Chapters: 4A.
[NIST-SP-800-90B]  Sönmez Turan, M., et al. "Recommendation for the Entropy Sources Used for Random Bit Generation". SP 800-90B, Final, Jan 2018.
           https://csrc.nist.gov/pubs/sp/800/90/b/final. Accessed 2026-11-12. Chapters: 4A.
[NIST-SP-800-56C-R2]  Barker, E., Chen, L., Davis, R. "Recommendation for Key-Derivation Methods in Key-Establishment Schemes". SP 800-56C Rev. 2, Final, Aug 2020.
           https://csrc.nist.gov/pubs/sp/800/56/c/r2/final. Accessed 2026-11-12. Chapters: 4A.
[NIST-SP-800-108-R1]  Chen, L. "Recommendation for Key Derivation Using Pseudorandom Functions". SP 800-108 Rev. 1, Final, Aug 2022 (updated Feb 2024).
           https://csrc.nist.gov/pubs/sp/800/108/r1/upd1/final. Accessed 2026-11-12. Chapters: 4A.
[NIST-SP-800-185]  Kelsey, J., Chang, S., Perlner, R. "SHA-3 Derived Functions: cSHAKE, KMAC, TupleHash and ParallelHash". SP 800-185, Final, Dec 2016.
           https://csrc.nist.gov/pubs/sp/800/185/final. Accessed 2026-11-12. Chapters: 4A.
[NIST-FIPS-140-3]  NIST. "Security Requirements for Cryptographic Modules". FIPS 140-3, Final, Mar 2019.
           https://csrc.nist.gov/pubs/fips/140-3/final. Accessed 2026-11-12. Chapters: 4A.
[RFC4226]  M'Raihi, D., et al. "HOTP: An HMAC-Based One-Time Password Algorithm". RFC 4226, Informational, Dec 2005.
           https://www.rfc-editor.org/rfc/rfc4226. Accessed 2026-11-12. Chapters: 4A.
[RFC6238]  M'Raihi, D., et al. "TOTP: Time-Based One-Time Password Algorithm". RFC 6238, Informational, May 2011.
           https://www.rfc-editor.org/rfc/rfc6238. Accessed 2026-11-12. Chapters: 4A.
[RFC9068]  Bertocci, V. "JSON Web Token (JWT) Profile for OAuth 2.0 Access Tokens". RFC 9068, Proposed Standard, Oct 2021.
           https://www.rfc-editor.org/rfc/rfc9068. Accessed 2026-11-12. Chapters: 4A.
[RFC9180]  Barnes, R., Bhargavan, K., Lipp, B., Wood, C. "Hybrid Public Key Encryption". RFC 9180, Informational, Feb 2022.
           https://www.rfc-editor.org/rfc/rfc9180. Accessed 2026-11-12. Chapters: 4A.
[JEP-496]  OpenJDK. JEP 496 "Quantum-Resistant Module-Lattice-Based Key Encapsulation Mechanism" (JDK 24).
           https://openjdk.org/jeps/496. Accessed 2026-11-12. Chapters: 4A.
[JEP-497]  OpenJDK. JEP 497 "Quantum-Resistant Module-Lattice-Based Digital Signature Algorithm" (JDK 24).
           https://openjdk.org/jeps/497. Accessed 2026-11-12. Chapters: 4A.
[JEP-510]  OpenJDK. JEP 510 "Key Derivation Function API" (JDK 25; preview as JEP 478 in JDK 24).
           https://openjdk.org/jeps/510. Accessed 2026-11-12. Chapters: 4A.
```

### 2.11 Added after the independent reviews of Chapters 4 and 4A (2026-11-13)

```text
[OIDF-FED-1.1]  "OpenID Federation 1.1"; "OpenID Federation for OpenID Connect 1.1". OpenID Final Specifications, 2026
           (vote 21 Apr - 5 May 2026). https://openid.net/specs/openid-federation-1_1-final.html. Accessed 2026-11-13. Chapters: 4, 20.
[RFC2753]  Yavatkar, R., Pendarakis, D., Guerin, R. "A Framework for Policy-based Admission Control". RFC 2753,
           Informational, Jan 2000. https://www.rfc-editor.org/rfc/rfc2753. Chapters: 2, 4, 21, 27.
[RFC7636]  Sakimura, N., Ed., Bradley, J., Agarwal, N. "Proof Key for Code Exchange by OAuth Public Clients". RFC 7636,
           Proposed Standard, Sep 2015. https://www.rfc-editor.org/rfc/rfc7636. Chapters: 4, 13.
[MS-ENTRA-KEYROLL]  Microsoft. "Signing key rollover in the Microsoft identity platform". Microsoft Learn.
           https://learn.microsoft.com/entra/identity-platform/signing-key-rollover. Accessed 2026-11-13. Chapters: 4, 4A.
[SPIRE-SERVER-CONF]  SPIFFE project. "SPIRE Server configuration reference" (default_x509_svid_ttl 1h; default_jwt_svid_ttl 5m).
           https://spiffe.io/docs/latest/deploying/spire_server/. Accessed 2026-11-13. Chapters: 4, 32.
```

### 2.12 Added for Part II (2026-11-13)

```text
[RFC9106]  Biryukov, A., Dinu, D., Khovratovich, D., Josefsson, S. "Argon2 Memory-Hard Function for Password Hashing and
           Proof-of-Work Applications". RFC 9106, Informational, Sep 2021. https://www.rfc-editor.org/rfc/rfc9106. Chapters: 6.
[RFC7914]  Percival, C., Josefsson, S. "The scrypt Password-Based Key Derivation Function". RFC 7914, Informational,
           Aug 2016. https://www.rfc-editor.org/rfc/rfc7914. Chapters: 6.
[RFC8018]  Moriarty, K., Ed., Kaliski, B., Rusch, A. "PKCS #5: Password-Based Cryptography Specification Version 2.1".
           RFC 8018, Informational, Jan 2017. https://www.rfc-editor.org/rfc/rfc8018. Chapters: 6.
[NIST-SP-800-132]  Sönmez Turan, M., et al. "Recommendation for Password-Based Key Derivation: Part 1: Storage
           Applications". SP 800-132, Final, Dec 2010. https://csrc.nist.gov/pubs/sp/800/132/final. Chapters: 6.
[OWASP-PWSTORAGE]  OWASP. "Password Storage Cheat Sheet" (Argon2id m=19 MiB, t=2, p=1 minimum).
           https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html. Accessed 2026-11-13. Chapters: 6.
[HIBP-PWNED]  Hunt, T. "Pwned Passwords" range API (k-anonymity, 5-character SHA-1 prefix; optional padding).
           https://haveibeenpwned.com/API/v3#PwnedPasswords. Accessed 2026-11-13. Chapters: 6.
[MorrisThompson1979]  Morris, R., Thompson, K. "Password Security: A Case History". Communications of the ACM 22(11), 1979.
           Chapters: 6.
[FIDO-CTAP]  FIDO Alliance. "Client to Authenticator Protocol (CTAP)". https://fidoalliance.org/specifications/.
           Accessed 2026-11-13. Version not cited (◐). Chapters: 8.
[FIDO-MDS]  FIDO Alliance. "FIDO Metadata Service". https://fidoalliance.org/metadata/. Accessed 2026-11-13. Chapters: 8.
[FIDO-CXF]  FIDO Alliance. "Credential Exchange Format" v1.0, Proposed Standard (errata version 9 March 2026).
           https://fidoalliance.org/specifications/. Accessed 2026-11-13. Chapters: 8.
[FIDO-CXP]  FIDO Alliance. "Credential Exchange Protocol", Working Draft (last draft Oct 2024).
           https://fidoalliance.org/specifications/. Accessed 2026-11-13. Chapters: 8.
[RFC9052]  Schaad, J. "CBOR Object Signing and Encryption (COSE): Structures and Process". RFC 9052, Internet Standard,
           Aug 2022. https://www.rfc-editor.org/rfc/rfc9052. Chapters: 8.
[RFC8949]  Bormann, C., Hoffman, P. "Concise Binary Object Representation (CBOR)". RFC 8949, Internet Standard,
           Dec 2020. https://www.rfc-editor.org/rfc/rfc8949. Chapters: 8.
[ISO-19795-1]  ISO/IEC 19795-1:2021 "Biometric performance testing and reporting — Part 1: Principles and framework". Chapters: 9.
[ISO-30107-3]  ISO/IEC 30107-3:2023 "Biometric presentation attack detection — Part 3: Testing and reporting" (edition per SP 800-63A-4, C11-01). Chapters: 9, 11.
[ISO-24745]  ISO/IEC 24745 "Biometric information protection" (edition ◐). Chapters: 9, 11.
[FIDO-BIOREQ]  FIDO Alliance. "Biometrics Requirements" v4.1 (final, 6 Jan 2025); v5.0 review draft (1 Sep 2026).
           https://fidoalliance.org/specs/biometric/requirements/Biometrics-Requirements-v5.0-rd02-20260901.html.
           Accessed 2026-11-13. Chapters: 9.
[AOSP-BIOMETRIC]  Android Open Source Project. "Measure biometric unlock security". https://source.android.com/security/biometric/measure.
           Accessed 2026-11-13. Chapters: 9.
[APPLE-PLATSEC]  Apple. "Apple Platform Security" and "Face ID Security" (2017). https://support.apple.com/guide/security/.
           Accessed 2026-11-13 (figures confirmed from 2017–2019 editions; current edition ◐). Chapters: 9.
[TCG-TPM2-LIB]  Trusted Computing Group. "Trusted Platform Module 2.0 Library Specification", Version 185, March 2026.
           https://trustedcomputinggroup.org/resource/tpm-library-specification/. Accessed 2026-11-13. Chapters: 9.
[EU-2018-389]  Commission Delegated Regulation (EU) 2018/389 (regulatory technical standards for strong customer authentication
           and common and secure open standards of communication). https://eur-lex.europa.eu/eli/reg_del/2018/389/oj. Chapters: 9.
[RFC9449]  Fett, D., Campbell, B., Bradley, J., Lodderstedt, T., Jones, M., Waite, D. "OAuth 2.0 Demonstrating Proof of
           Possession (DPoP)". RFC 9449, Proposed Standard, Sep 2023. https://www.rfc-editor.org/rfc/rfc9449. Chapters: 10, 14.
[RFC6265]  Barth, A. "HTTP State Management Mechanism". RFC 6265, Proposed Standard, Apr 2011; revision in progress as
           draft-ietf-httpbis-rfc6265bis (status ◐). https://www.rfc-editor.org/rfc/rfc6265. Chapters: 10.
[RFC8417]  Hunt, P., Ed., Jones, M., Denniss, W., Ansari, M. "Security Event Token (SET)". RFC 8417, Proposed Standard,
           Jul 2018. https://www.rfc-editor.org/rfc/rfc8417. Chapters: 10, 40A.
[RFC9493]  Backman, A., Ed., Scurtescu, M., Jain, P. "Subject Identifiers for Security Event Tokens". RFC 9493, Proposed
           Standard, Dec 2023. https://www.rfc-editor.org/rfc/rfc9493. Chapters: 10, 40A.
[GOOGLE-DBSC-2026]  Ackerman, B., Rubery, D., Ehinger, G. "Protecting Cookies with Device Bound Session Credentials".
           Google Security Blog, 9 Apr 2026. https://blog.google/security/protecting-cookies-with-device-bound-session-credentials/.
           Chapters: 10.
[OIDC-LOGOUT]  OpenID Foundation. "OpenID Connect Back-Channel Logout 1.0", "Front-Channel Logout 1.0", "RP-Initiated
           Logout 1.0" (Final status and dates ◐). https://openid.net/developers/specs/. Chapters: 10, 16.
[OIDF-CAEP]  Cappalli, T., Tulshibagwale, A. "OpenID Continuous Access Evaluation Profile 1.0". OpenID Final Specification,
           2025. https://openid.net/specs/openid-caep-1_0-final.html (URL ◐). Chapters: 10, 40A.
[OIDF-RISC]  "OpenID RISC Profile Specification 1.0" (RISC: Risk Incident Sharing and Coordination). OpenID Final Specification, August 2025 (approved 29 August 2025). https://openid.net/specs/openid-risc-1_0-final.html. Chapters: 10, 40, 40A. Title checked 2026-11-23.
[SPYCLOUD-2026]  SpyCloud. "2026 Identity Exposure Report" (8.6 billion session cookies and artefacts recaptured in 2025).
           https://spycloud.com/newsroom/annual-identity-exposure-report-2026. Accessed 2026-11-13. Chapters: 10.
[FLARE-2026]  Flare. "2026 State of Enterprise Infostealer Exposure" (1.17 million logs with credentials and session cookies).
           Accessed 2026-11-13 via secondary coverage. Chapters: 10.
[CEN-TS-18099]  CEN/TS 18099:2024 "Biometric data injection attack detection". CEN/TC 224, approved 13 Oct 2024 for provisional
           application (BSI PD CEN/TS 18099:2024, 30 Nov 2024). Chapters: 9, 11.
[ISO-19795-10]  ISO/IEC 19795-10:2024 "Biometric performance testing and reporting — Part 10: Quantifying biometric system
           performance variation across demographic groups". Chapters: 11.
[ETSI-TS-119461]  ETSI TS 119 461 V2.1.1 (2025-02) "Policy and security requirements for trust service components providing identity
           proofing of trust service subjects". https://www.etsi.org/deliver/etsi_ts/119400_119499/119461/02.01.01_60/ts_119461v020101p.pdf.
           Chapters: 11.
[ENISA-RIDP-2024]  ENISA. "Remote ID Proofing — Good Practices", 12 Mar 2024. https://www.enisa.europa.eu/publications/remote-id-proofing-good-practices.
           Chapters: 11.
[FIDO-IDV]  FIDO Alliance. Document Authenticity (2022) and Face Verification (2024) certification programmes.
           https://fidoalliance.org/certification/. Accessed 2026-11-14. Chapters: 11.
[FIDO-VDC-2025]  FIDO Alliance. "Passkeys and Verifiable Digital Credentials" white paper, 22 Sep 2025.
           https://fidoalliance.org/wp-content/uploads/2025/09/FIDO-White-Paper-passkeys-and-verifiable-digital-credentials.pdf. Chapters: 11.
[EU-2024-1624]  Regulation (EU) 2024/1624 (Anti-Money Laundering Regulation, AMLR), applies from 10 Jul 2027.
           https://eur-lex.europa.eu/eli/reg/2024/1624/oj/eng. Chapters: 11, 61.
[EBA-GL-2022-15]  EBA. "Guidelines on the use of remote customer onboarding solutions" EBA/GL/2022/15, applies from 2 Oct 2023.
           Chapters: 11.
[RBI-KYC-2025]  Reserve Bank of India. "(Commercial Banks – Know Your Customer) Directions, 2025", RBI/DOR/2025-26/169, 28 Nov 2025
           (consolidated 1 Oct 2026). https://www.rbi.org.in/Scripts/BS_ViewMasDirections.aspx?id=13141. Chapters: 11.
[US-CIP]  31 CFR 1020.220 "Customer identification program requirements for banks".
           https://www.ecfr.gov/current/title-31/subtitle-B/chapter-X/part-1020/subpart-B/section-1020.220. Chapters: 11.
[FINCEN-DEEPFAKE-2024]  FinCEN. FIN-2024-Alert004 "Fraud Schemes Involving Deepfake Media Targeting Financial Institutions", 13 Nov 2024.
           https://www.fincen.gov/sites/default/files/shared/FinCEN-Alert-DeepFakes-Alert508FINAL.pdf. Chapters: 11.
[ISO-18013-5]  ISO/IEC 18013-5:2021 "Mobile driving licence (mDL) application" (second edition at DIS stage, https://www.iso.org/standard/91081.html, accessed 2026-11-23). Chapters: 11, 50.
[ISO-18013-7]  ISO/IEC TS 18013-7:2025 (2nd ed., 29 May 2025) "mDL add-on functions" (presentation over the internet). Technical
           Specification. Chapters: 11, 50.
[TU-2026H2]  TransUnion. "H2 2026 Top Fraud Trends" press release, 22 Oct 2026 ($2.4B synthetic-identity exposure as of 30 Jun 2026).
           Chapters: 11.
[IC3-2025]  FBI IC3. "2025 Internet Crime Report". https://www.ic3.gov/AnnualReport/Reports/2025_IC3Report.pdf. Chapters: 11.
[W3C-XMLDSIG-11]  W3C. "XML Signature Syntax and Processing Version 1.1". W3C Recommendation, Apr 2013. https://www.w3.org/TR/xmldsig-core1/.
           Chapters: 12.
[W3C-XMLENC-11]  W3C. "XML Encryption Syntax and Processing Version 1.1". W3C Recommendation, Apr 2013. https://www.w3.org/TR/xmlenc-core1/.
           Chapters: 12.
[W3C-EXC-C14N]  W3C. "Exclusive XML Canonicalization Version 1.0". W3C Recommendation, Jul 2002. https://www.w3.org/TR/xml-exc-c14n/.
           Chapters: 12.
[GHSL-RUBYSAML-2025]  GitHub Security Lab. "Sign in as anyone: Bypassing SAML SSO authentication with parser differentials", Mar 2025
           (CVE-2025-25291, CVE-2025-25292). https://github.blog/security/sign-in-as-anyone-bypassing-saml-sso-authentication-with-parser-differentials/.
           Chapters: 12.
[DUO-SAML-2018]  Duo Security. Disclosure of XML comment-handling authentication bypasses in multiple SAML libraries (CVE-2017-11427
           and related), Feb 2018 (◐ URL not re-checked). Chapters: 12.
[RFC7515]  Jones, M., Bradley, J., Sakimura, N. "JSON Web Signature (JWS)". RFC 7515, Proposed Standard, May 2015.
           https://www.rfc-editor.org/rfc/rfc7515. Chapters: 12A.
[RFC7516]  Jones, M., Hildebrand, J. "JSON Web Encryption (JWE)". RFC 7516, Proposed Standard, May 2015.
           https://www.rfc-editor.org/rfc/rfc7516. Chapters: 12A.
[RFC7517]  Jones, M. "JSON Web Key (JWK)". RFC 7517, Proposed Standard, May 2015. https://www.rfc-editor.org/rfc/rfc7517.
           Chapters: 12A, 16.
[RFC7519]  Jones, M., Bradley, J., Sakimura, N. "JSON Web Token (JWT)". RFC 7519, Proposed Standard, May 2015.
           https://www.rfc-editor.org/rfc/rfc7519. Chapters: 12A, all token chapters.
[RFC7638]  Jones, M., Sakimura, N. "JSON Web Key (JWK) Thumbprint". RFC 7638, Proposed Standard, Sep 2015.
           https://www.rfc-editor.org/rfc/rfc7638. Chapters: 12A, 14.
[RFC7800]  Jones, M., Bradley, J., Tschofenig, H. "Proof-of-Possession Key Semantics for JSON Web Tokens (JWTs)". RFC 7800,
           Proposed Standard, Apr 2016. https://www.rfc-editor.org/rfc/rfc7800. Chapters: 12A, 14.
[RFC8392]  "CBOR Web Token (CWT)". RFC 8392, Proposed Standard, May 2018 (authors not recorded here).
           https://www.rfc-editor.org/rfc/rfc8392. Chapters: 12A.
[I-D.oauth-rfc8725bis]  "JSON Web Token Best Current Practices". draft-ietf-oauth-rfc8725bis-10, Internet-Draft, in RFC Editor
           queue (IESG-approved; no RFC number assigned as of 2026-11-21). https://datatracker.ietf.org/doc/draft-ietf-oauth-rfc8725bis/.
           Accessed 2026-11-21. Chapters: 12A.
[RFC8628]  Denniss, W., Bradley, J., Jones, M., Tschofenig, H. "OAuth 2.0 Device Authorization Grant". RFC 8628, Proposed
           Standard, Aug 2019. https://www.rfc-editor.org/rfc/rfc8628. Chapters: 13.
[RFC9126]  Lodderstedt, T., Campbell, B., Sakimura, N., Tonge, D., Skokan, F. "OAuth 2.0 Pushed Authorization Requests".
           RFC 9126, Proposed Standard, Sep 2021 (updated by RFC 10070). https://www.rfc-editor.org/rfc/rfc9126. Chapters: 14, 15, 20.
[RFC9101]  Sakimura, N., Bradley, J., Jones, M. "The OAuth 2.0 Authorization Framework: JWT-Secured Authorization Request
           (JAR)". RFC 9101, Proposed Standard, Aug 2021. https://www.rfc-editor.org/rfc/rfc9101. Chapters: 14, 20.
[OIDF-JARM]  OpenID Foundation. "JWT Secured Authorization Response Mode for OAuth 2.0 (JARM)". OpenID Final, Nov 2022 (◐ month).
           https://openid.net/specs/oauth-v2-jarm.html. Chapters: 14, 20.
[RFC8471]  Popov, A., Ed., et al. "The Token Binding Protocol Version 1.0". RFC 8471, Proposed Standard, Oct 2018 (historical;
           not broadly deployed by browsers). https://www.rfc-editor.org/rfc/rfc8471. Chapters: 14.
[DETECTIFY-DIRTY-DANCING-2022]  Rosén, F. "Account hijacking using 'dirty dancing' in sign-in OAuth-flows". Detectify Labs,
           Jul 2022. https://labs.detectify.com/writeups/account-hijacking-using-dirty-dancing-in-sign-in-oauth-flows/. Accessed
           2026-11-21. Chapters: 14.
[RFC9396]  Lodderstedt, T., Richer, J., Campbell, B. "OAuth 2.0 Rich Authorization Requests". RFC 9396, Proposed Standard,
           May 2023. https://www.rfc-editor.org/rfc/rfc9396. Chapters: 15, 20.
[RFC7662]  Richer, J., Ed. "OAuth 2.0 Token Introspection". RFC 7662, Proposed Standard, Oct 2015.
           https://www.rfc-editor.org/rfc/rfc7662. Chapters: 12A, 15.
[RFC9701]  "JSON Web Token (JWT) Response for OAuth Token Introspection". RFC 9701, Proposed Standard, Jan 2025 (authors not
           recorded here). https://www.rfc-editor.org/rfc/rfc9701. Chapters: 15.
[RFC7009]  Lodderstedt, T., Ed., Dronia, S., Scurtescu, M. "OAuth 2.0 Token Revocation". RFC 7009, Proposed Standard, Aug 2013.
           https://www.rfc-editor.org/rfc/rfc7009. Chapters: 15.
[RFC7521]  "Assertion Framework for OAuth 2.0 Client Authentication and Authorization Grants". RFC 7521, Proposed Standard,
           May 2015 (updated by RFC 10070). https://www.rfc-editor.org/rfc/rfc7521. Chapters: 14, 15.
[RFC9635]  Richer, J., Ed., Imbault, F. "Grant Negotiation and Authorization Protocol (GNAP)". RFC 9635, Proposed Standard,
           Oct 2024. https://www.rfc-editor.org/rfc/rfc9635. Chapters: 15.
[I-D.oauth-identity-chaining]  "OAuth Identity and Authorization Chaining Across Domains". draft-ietf-oauth-identity-chaining-17,
           Internet-Draft in RFC Editor queue (no RFC number as of 2026-11-21). https://datatracker.ietf.org/doc/draft-ietf-oauth-identity-chaining/.
           Chapters: 15, 47.
[I-D.oauth-attestation-client-auth]  "OAuth 2.0 Attestation-Based Client Authentication". draft-ietf-oauth-attestation-based-client-auth-12,
           Internet-Draft (WG), Oct 2026. https://datatracker.ietf.org/doc/draft-ietf-oauth-attestation-based-client-auth/. Chapters: 15, 50.
[I-D.oauth-cimd]  "OAuth Client ID Metadata Document". draft-ietf-oauth-client-id-metadata-document, Internet-Draft (WG),
           revision -03 observed Nov 2026 (⚠ catalogue). https://datatracker.ietf.org/doc/draft-ietf-oauth-client-id-metadata-document/. Chapters: 15, 52A.
[MOLLEMA-ACTOR-2025]  Mollema, D. "One Token to rule them all - obtaining Global Admin in every Entra ID tenant via Actor tokens".
           Sep 2025. https://dirkjanm.io/obtaining-global-admin-in-every-entra-id-tenant-with-actor-tokens/. Accessed 2026-11-21.
           Chapters: 15.
[OIDF-OIDC-DISCOVERY]  OpenID Foundation. "OpenID Connect Discovery 1.0" (incorporating errata). OpenID Final.
           https://openid.net/specs/openid-connect-discovery-1_0.html. Chapters: 16.
[OIDF-OIDC-REGISTRATION]  OpenID Foundation. "OpenID Connect Dynamic Client Registration 1.0" (incorporating errata). OpenID Final.
           https://openid.net/specs/openid-connect-registration-1_0.html. Chapters: 16.
[OIDF-OIDC4IDA]  OpenID Foundation. "OpenID Connect for Identity Assurance 1.0"; "Claims Registration 1.0"; "Identity Assurance
           Schema Definition 1.0". OpenID Final (month ◐). https://openid.net/wg/ekyc-ida/specifications/. Chapters: 11, 16.
[DESCOPE-NOAUTH-2023]  Descope. nOAuth disclosure, Jun 2023. https://descope.com/blog/post/noauth. Accessed 2026-11-21. Chapters: 16.
[MSRC-NOAUTH-2023]  Microsoft Security Response Center. "Potential Risk of Privilege Escalation in Azure AD Applications". Jun 2023.
           https://msrc.microsoft.com/blog/2023/06/potential-risk-of-privilege-escalation-in-azure-ad-applications/. Chapters: 16.
[MS-EMAIL-CLAIM]  Microsoft. "Migrate away from using email claims for user identification or authorization". Microsoft Learn.
           https://learn.microsoft.com/entra/identity-platform/migrate-off-email-claim-authorization. Accessed 2026-11-21. Chapters: 16.
[RFC6113]  Hartman, S., Zhu, L. "A Generalized Framework for Kerberos Pre-Authentication". RFC 6113, Proposed Standard, Apr 2011.
           https://www.rfc-editor.org/rfc/rfc6113. Chapters: 18.
[RFC4556]  Zhu, L., Tung, B. "Public Key Cryptography for Initial Authentication in Kerberos (PKINIT)". RFC 4556, Proposed Standard,
           Jun 2006. https://www.rfc-editor.org/rfc/rfc4556. Chapters: 18.
[RFC4513]  Harrison, R., Ed. "Lightweight Directory Access Protocol (LDAP): Authentication Methods and Security Mechanisms". RFC 4513,
           Proposed Standard, Jun 2006. https://www.rfc-editor.org/rfc/rfc4513. Chapters: 18, 44.
[RFC4515]  Smith, M., Ed., Howes, T. "LDAP: String Representation of Search Filters". RFC 4515, Proposed Standard, Jun 2006.
           https://www.rfc-editor.org/rfc/rfc4515. Chapters: 18.
[RFC6614]  Winter, S., McCauley, M., Venaas, S., Wierenga, K. "Transport Layer Security (TLS) Encryption for RADIUS". RFC 6614,
           Experimental, May 2012. https://www.rfc-editor.org/rfc/rfc6614. Chapters: 18.
[I-D.radext-radiusdtls-bis]  "RadSec: RADIUS over TLS and DTLS". draft-ietf-radext-radiusdtls-bis-18, Internet-Draft (WG), Sep 2026.
           https://datatracker.ietf.org/doc/draft-ietf-radext-radiusdtls-bis/. Chapters: 18.
[RFC8907]  Dahm, T., Ota, A., Medway Gash, D.C., Carrel, D., Grant, L. "The Terminal Access Controller Access-Control System Plus
           (TACACS+) Protocol". RFC 8907, Informational, Sep 2020. https://www.rfc-editor.org/rfc/rfc8907. Chapters: 18.
[RFC9887]  "Terminal Access Controller Access-Control System Plus (TACACS+) over TLS 1.3". RFC 9887, Dec 2025 (authors and status
           category not recorded here, ◐). https://www.rfc-editor.org/rfc/rfc9887. Chapters: 18.
[MS-NTLM-2026]  Microsoft. "Advancing Windows security: Disabling NTLM by default". Windows IT Pro Blog, 2026.
           https://techcommunity.microsoft.com/blog/windows-itpro-blog/advancing-windows-security-disabling-ntlm-by-default/4489526.
           Accessed 2026-11-21. Chapters: 18, 44.
[MS-KB5073381]  Microsoft. "How to manage Kerberos KDC usage of RC4 for service account ticket issuance changes related to
           CVE-2026-20833". KB5073381. https://support.microsoft.com/kb/5073381. Accessed 2026-11-21. Chapters: 18, 44.
[BLASTRADIUS-2024]  BlastRADIUS (CVE-2024-3596). https://blastradius.fail/; Cloudflare, "RADIUS/UDP vulnerable to improved MD5
           collision attack", Jul 2024, https://blog.cloudflare.com/radius-udp-vulnerable-md5-attack. Accessed 2026-11-21. Chapters: 18.
[RFC7642]  Li, K., Ed., Hunt, P., Khasnabish, B., Nadalin, A., Zeltsan, Z. "System for Cross-domain Identity Management: Definitions,
           Overview, Concepts, and Requirements". RFC 7642, Informational, Sep 2015. https://www.rfc-editor.org/rfc/rfc7642. Chapters: 19.
[RFC9865]  "Cursor-Based Pagination of System for Cross-domain Identity Management (SCIM) Resources". RFC 9865, Proposed Standard,
           Oct 2025 (updates RFC 7643, RFC 7644; authors not recorded here). https://www.rfc-editor.org/rfc/rfc9865. Chapters: 19.
[RFC9967]  "System for Cross-Domain Identity Management (SCIM) Profile for Security Event Tokens (SETs)". RFC 9967, Proposed Standard,
           May 2026 (updates RFC 7643, RFC 7644). https://www.rfc-editor.org/rfc/rfc9967. Accessed 2026-11-21. Chapters: 19, 40A.
[RFC9944]  Shahzad, M., Iqbal, H., Lear, E. "Device Schema Extensions to the System for Cross-Domain Identity Management (SCIM) Model".
           RFC 9944, Proposed Standard, May 2026. https://www.rfc-editor.org/rfc/rfc9944. Accessed 2026-11-21. Chapters: 19, 31A.
[IETF-SCIM-WG]  IETF SCIM Working Group documents. https://datatracker.ietf.org/wg/scim/documents/. Accessed 2026-11-21. Chapters: 19.
[BLOCK-8K-2022]  Block, Inc. Form 8-K, Apr 2022 (Cash App Investing). https://www.sec.gov/Archives/edgar/data/1512673/000119312522095215/d343042d8k.htm.
           Accessed 2026-11-21. Chapters: 19, 41.
[OIDF-FED-CONNECT-1.1]  OpenID Foundation. "OpenID Federation for OpenID Connect 1.1". OpenID Final, 2026.
           https://openid.net/specs/openid-federation-connect-1_1-final.html. Chapters: 20.
[OIDF-FAPI2-AM]  OpenID Foundation. "FAPI 2.0 Attacker Model". OpenID Final, Feb 2025.
           https://openid.net/specs/fapi-attacker-model-2_0-final.html. Chapters: 14, 20.
[OIDF-FAPI2-MS]  OpenID Foundation. "FAPI 2.0 Message Signing". OpenID Final, approved Sep 2025.
           https://openid.net/specs/fapi-message-signing-2_0-final.html. Chapters: 20.
[OIDF-CIBA]  OpenID Foundation. "OpenID Connect Client-Initiated Backchannel Authentication Flow - Core 1.0". OpenID Final, 2021 (◐ month).
           https://openid.net/specs/openid-client-initiated-backchannel-authentication-core-1_0.html. Chapters: 7, 20.
[OWASP-API-2023]  OWASP. "OWASP API Security Top 10 2023". https://owasp.org/API-Security/editions/2023/en/0x11-t10/.
           Accessed 2026-11-23. Chapters: 21, 27, 45.
[NIST-SP-800-162]  Hu, V. C. et al. "Guide to Attribute Based Access Control (ABAC) Definition and Considerations". NIST SP 800-162,
           Final, Jan 2014 (includes updates as of 2 Aug 2019). https://csrc.nist.gov/pubs/sp/800/162/upd2/final. Chapters: 21, 23.
[NYDFS-FIRSTAM-2023]  New York State Department of Financial Services. Consent order, First American Title Insurance Company, Nov 2023.
           https://www.dfs.ny.gov/system/files/documents/2024/10/ea20231127_co_first_american.pdf. Accessed 2026-11-23. Chapters: 21.
[INCITS-359]  ANSI INCITS 359-2004, "Information Technology — Role Based Access Control"; revised as INCITS 359-2012 (R2017).
           https://webstore.ansi.org/standards/incits/incits3592012. Chapters: 22.
[Ferraiolo1992RBAC]  Ferraiolo, D., Kuhn, D. R. "Role-Based Access Controls". 15th National Computer Security Conference, 1992. Chapters: 22.
[Ferraiolo2001RBAC]  Ferraiolo, D., Sandhu, R., Gavrila, S., Kuhn, D. R., Chandramouli, R. "Proposed NIST Standard for Role-Based
           Access Control". ACM TISSEC 4(3), 2001. Chapters: 22.
[SOCGEN-2008]  Société Générale. Reports of the Special Committee of the Board and General Inspection on the 2008 trading loss.
           https://www.societegenerale.com/sites/default/files/pressrelase/report-part-3.pdf. Accessed 2026-11-23. Chapters: 22.
[NIST-SP-800-205]  Hu, V. C., Kuhn, D. R., Ferraiolo, D. F., Voas, J. "Attribute Considerations for Access Control Systems". NIST SP 800-205,
           Final, Jun 2019. https://csrc.nist.gov/pubs/sp/800/205/final. Chapters: 23.
[NIST-SP-800-178]  Ferraiolo, D. et al. "A Comparison of Attribute Based Access Control (ABAC) Standards for Data Service Applications:
           XACML and NGAC". NIST SP 800-178, Final, 2016 (◐ month). https://csrc.nist.gov/pubs/sp/800/178/final. Chapters: 23.
[OPA-DOCS]  Open Policy Agent documentation (OPA 1.x; Rego v1). https://www.openpolicyagent.org/docs. Accessed 2026-11-23. Chapters: 23, 26, 27.
[OCC-CAPONE-2020]  Office of the Comptroller of the Currency. Consent order and USD 80 million civil money penalty, Capital One, Aug 2020.
           Reported by CIO Dive, https://www.ciodive.com/news/capital-one-breach-penalty/583063/. Accessed 2026-11-23. Chapters: 23.
[OPENFGA-DOCS]  OpenFGA documentation (modeling, query consistency, CLI model testing). https://openfga.dev/docs. Accessed 2026-11-23.
           Chapters: 24, 26.
[CNCF-OPENFGA-2025]  CNCF. "OpenFGA becomes a CNCF incubating project". 11 Nov 2025.
           https://www.cncf.io/blog/2025/11/11/openfga-becomes-a-cncf-incubating-project/. Chapters: 24.
[SPICEDB-CONSISTENCY]  AuthZed. "API consistency" (SpiceDB). https://authzed.com/docs/reference/api-consistency. Accessed 2026-11-23. Chapters: 24.
[CVE-2024-31452]  OpenFGA authorization bypass (Check, ListObjects; models with exclusion or intersection), v1.5.0-1.5.2, fixed in 1.5.3.
           https://osv.dev/vulnerability/CVE-2024-31452. Published 16 Apr 2024. Chapters: 24.
[Fong2011ReBAC]  Fong, P. W. L. "Relationship-Based Access Control: Protection Model and Policy Language". ACM CODASPY 2011. Chapters: 24.
[CEDAR-DOCS]  Cedar policy language documentation and specification. https://docs.cedarpolicy.com/. Accessed 2026-11-23. Chapters: 25, 26.
[AWS-CEDAR-CNCF-2025]  AWS Open Source Blog. "Cedar joins CNCF as a Sandbox project". 15 Dec 2025.
           https://aws.amazon.com/blogs/opensource/cedar-joins-cncf-as-a-sandbox-project. Chapters: 25, 26.
[AWS-AVP-GA-2023]  AWS. "Amazon Verified Permissions is now generally available". What's New, 13 Jun 2023.
           https://aws.amazon.com/about-aws/whats-new/2023/06/amazon-verified-permissions-generally-available. Chapters: 26.
[Cutler2024Cedar]  Cutler, J. W. et al. "Cedar: A New Language for Expressive, Fast, Safe, and Analyzable Authorization". OOPSLA 2024
           (◐ venue); arXiv:2403.04651. Chapters: 25, 26.
[UPGUARD-POWERAPPS-2021]  UpGuard. "By Design: How Default Permissions on Microsoft Power Apps Exposed Millions". 22 Aug 2021.
           https://www.upguard.com/breaches/power-apps. Chapters: 25.
[TENABLE-CVE-2024-8260]  Tenable Research. "CVE-2024-8260: SMB Force-Authentication Vulnerability in OPA Could Lead to Credential
           Leakage". 22 Oct 2024. https://www.tenable.com/blog/cve-2024-8260-smb-force-authentication-vulnerability-in-opa-could-lead-to-credential-leakage.
           Chapters: 26.
[ISTIO-2021-008]  Istio. "ISTIO-SECURITY-2021-008" (CVE-2021-39156). 24 Aug 2021.
           https://istio.io/latest/news/security/istio-security-2021-008/. Chapters: 27.
[KANTARA-UMA2]  Kantara Initiative. "User-Managed Access (UMA) 2.0 Grant for OAuth 2.0 Authorization"; "Federated Authorization for
           UMA 2.0". Kantara Initiative Recommendation (2018, ◐ month). https://docs.kantarainitiative.org/uma/. Chapters: 28.
[I-D.oauth-transaction-tokens]  Tulshibagwale, A. et al. "Transaction Tokens". draft-ietf-oauth-transaction-tokens-11, Internet-Draft (WG),
           work in progress, 30 Jul 2026. https://datatracker.ietf.org/doc/draft-ietf-oauth-transaction-tokens/. Chapters: 28, 30.
[Birgisson2014Macaroons]  Birgisson, A., Politz, J. G., Erlingsson, Ú., Taly, A., Vrable, M., Lentczner, M. "Macaroons: Cookies with
           Contextual Caveats for Decentralized Authorization in the Cloud". NDSS 2014. Chapters: 28.
[WIZ-MS-SAS-2023]  Wiz Research. "38TB of data accidentally exposed by Microsoft AI researchers". 18 Sep 2023.
           https://www.wiz.io/blog/38-terabytes-of-private-data-accidentally-exposed-by-microsoft-ai-researchers. Chapters: 28.
[NIST-IR-8587]  NIST. "Protecting Tokens and Assertions from Forgery, Theft, and Misuse: Implementation Recommendations for Agencies
           and Cloud Service Providers". NIST IR 8587, NIST Final, Sep 2026. https://csrc.nist.gov/news/2026/protecting-tokens-and-assertions-nist-ir-8587.
           Accessed 2026-11-23. Chapters: 29, 35.
[I-D.wimse-workload-identity-practices]  IETF WIMSE WG. "Workload Identity Practices". draft-ietf-wimse-workload-identity-practices-08, Internet-Draft (WG),
           intended Informational, work in progress, 30 Oct 2026. https://datatracker.ietf.org/doc/draft-ietf-wimse-workload-identity-practices/. Chapters: 29, 33.
[I-D.wimse-workload-creds]  IETF WIMSE WG. "WIMSE Workload Credentials" (draft-ietf-wimse-workload-creds-03, 30 Oct 2026); "WIMSE Workload Proof Token"
           (draft-ietf-wimse-wpt-02); "Workload Authentication Using Mutual TLS" (draft-ietf-wimse-mutual-tls-03); "WIMSE Workload-to-Workload
           Authentication with HTTP Signatures" (draft-ietf-wimse-http-signature-09, AD Evaluation). Internet-Drafts (WG), work in progress.
           https://datatracker.ietf.org/wg/wimse/documents/. Accessed 2026-11-23. Chapters: 30, 32.
[GITHUB-ACTIONS-OIDC]  GitHub. "OpenID Connect reference" (GitHub Actions OIDC token claims and subject customization). Vendor documentation.
           https://docs.github.com/en/actions/reference/security/oidc. Accessed 2026-11-23. Chapters: 29, 33.
[INC-2025-TJ-ACTIONS]  CISA. "Supply Chain Compromise of Third-Party GitHub Action, tj-actions/changed-files (CVE-2025-30066)". 18 Mar 2025.
           https://www.cisa.gov/news-events/alerts/2025/03/18/supply-chain-compromise-third-party-github-action-cve-2025-30066. Chapters: 29.
[CNCF-SPIFFE-GRAD]  CNCF. "SPIFFE and SPIRE Projects Graduate from Cloud Native Computing Foundation Incubator". 20 Sep 2022.
           https://www.cncf.io/announcements/2022/09/20/spiffe-and-spire-projects-graduate-from-cloud-native-computing-foundation-incubator/. Chapters: 29, 32.
[SPIFFE-STD]  SPIFFE Project. "X509-SVID", "JWT-SVID", "SPIFFE Workload API", "SPIFFE Workload Endpoint", "SPIFFE Trust Domain and Bundle",
           "SPIFFE Federation". CNCF project specifications. https://github.com/spiffe/spiffe/tree/main/standards. Accessed 2026-11-23. Chapters: 30, 32.
[RFC9421]  Backman, A., Richer, J., Sporny, M. "HTTP Message Signatures". RFC 9421, Proposed Standard, Feb 2024.
           https://www.rfc-editor.org/rfc/rfc9421. Chapters: 30.
[RFC6960]  Santesson, S. et al. "X.509 Internet Public Key Infrastructure Online Certificate Status Protocol - OCSP". RFC 6960, Proposed Standard,
           Jun 2013. https://www.rfc-editor.org/rfc/rfc6960. Chapters: 31.
[RFC8555]  Barnes, R. et al. "Automatic Certificate Management Environment (ACME)". RFC 8555, Proposed Standard, Mar 2019.
           https://www.rfc-editor.org/rfc/rfc8555. Chapters: 31, 35.
[RFC9773]  Gable, A. "Automated Certificate Management Environment (ACME) Renewal Information (ARI) Extension". RFC 9773, Proposed Standard,
           Jun 2025. https://www.rfc-editor.org/rfc/rfc9773. Chapters: 31, 35.
[RFC9525]  Saint-Andre, P., Salz, R. "Service Identity in TLS". RFC 9525, Proposed Standard, Nov 2023. https://www.rfc-editor.org/rfc/rfc9525.
           Chapters: 31.
[CABF-SC063]  CA/Browser Forum. "Ballot SC-063 v4: Make OCSP Optional, Require CRLs, and Incentivize Automation". Passed Jul 2023.
           https://cabforum.org/2023/07/14/ballot-sc063v4-make-ocsp-optional-require-crls-and-incentivize-automation/. Accessed 2026-11-23. Chapters: 31.
[CABF-SC081]  CA/Browser Forum. "Ballot SC-081v3: Introduce Schedule of Reducing Validity and Data Reuse Periods". Passed 11 Apr 2025.
           https://cabforum.org/. Chapters: 31, 35.
[LE-OCSP-END]  Let's Encrypt. "Ending OCSP Support in 2025". 5 Dec 2024. https://letsencrypt.org/2024/12/05/ending-ocsp/. Accessed 2026-11-23. Chapters: 31.
[LE-SHORTLIVED-GA]  Let's Encrypt. "6-day and IP Address Certificates are Generally Available". 15 Jan 2026.
           https://letsencrypt.org/2026/01/15/6day-and-ip-general-availability. Accessed 2026-11-23. Chapters: 31, 35.
[RFC7030]  Pritikin, M., Yee, P., Harkins, D. "Enrollment over Secure Transport". RFC 7030, Proposed Standard, Oct 2013.
           https://www.rfc-editor.org/rfc/rfc7030. Chapters: 31A.
[RFC8894]  Gutmann, P. "Simple Certificate Enrolment Protocol". RFC 8894, Informational, Sep 2020. https://www.rfc-editor.org/rfc/rfc8894. Chapters: 31A.
[RFC5216]  Simon, D., Aboba, B., Hurst, R. "The EAP-TLS Authentication Protocol". RFC 5216, Proposed Standard, Mar 2008.
           https://www.rfc-editor.org/rfc/rfc5216. Chapters: 31A.
[RFC9190]  Preuß Mattsson, J., Sethi, M. "EAP-TLS 1.3: Using the Extensible Authentication Protocol with TLS 1.3". RFC 9190, Proposed Standard,
           Feb 2022. https://www.rfc-editor.org/rfc/rfc9190. Chapters: 31A.
[RFC5758]  Dang, Q. et al. "Internet X.509 Public Key Infrastructure: Additional Algorithms and Identifiers for DSA and ECDSA". RFC 5758,
           Proposed Standard, Jan 2010. https://www.rfc-editor.org/rfc/rfc5758. Chapters: 31A.
[IEEE-802.1X-2020]  IEEE. "IEEE Standard for Local and Metropolitan Area Networks — Port-Based Network Access Control". IEEE 802.1X-2020.
           https://standards.ieee.org/. Chapters: 31A.
[Moghimi2020TPMFail]  Moghimi, D., Sunar, B., Eisenbarth, T., Heninger, N. "TPM-FAIL: TPM meets Timing and Lattice Attacks". USENIX Security 2020.
           https://www.usenix.org/conference/usenixsecurity20/presentation/moghimi-tpm. Chapters: 31A.
[SPIRE-DOCS]  SPIFFE Project. "Configuring SPIRE Server"; "Configuring SPIRE Agent". SPIRE documentation.
           https://spiffe.io/docs/latest/deploying/. Accessed 2026-11-23. Chapters: 32, 36.
[SPIRE-GHSA-2021-27098]  SPIFFE Project. "GHSA-h746-rm5q-8mgq: SPIRE Server legacy Node API FetchX509SVID authorization bypass" (CVE-2021-27098). 21 May 2021.
           https://osv.dev/vulnerability/GHSA-h746-rm5q-8mgq. Chapters: 32.
[I-D.wimse-identifier]  IETF WIMSE WG. "Workload Identifier". draft-ietf-wimse-identifier-04, Internet-Draft (WG), work in progress, 23 Oct 2026.
           https://datatracker.ietf.org/doc/draft-ietf-wimse-identifier/. Chapters: 32.
[AWS-EKS-PODID]  AWS. "Amazon EKS User Guide — EKS Pod Identity" (role trust policy, session tags/ABAC, target IAM roles). Vendor documentation.
           https://docs.aws.amazon.com/eks/latest/userguide/pod-identities.html. Accessed 2026-11-23. Chapters: 33.
[AWS-EKS-PODID-XACCT]  AWS. "Amazon EKS Pod Identity simplifies the experience for cross-account access". What's New, Jun 2025.
           https://aws.amazon.com/about-aws/whats-new/2025/06/amazon-eks-pod-identity-cross-account-access. Chapters: 33.
[MS-ENTRA-WIF]  Microsoft. "Workload identity federation" (Microsoft Entra Workload ID). Vendor documentation.
           https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation. Accessed 2026-11-23. Chapters: 33.
[GCP-WIF]  Google Cloud. "Workload Identity Federation". Vendor documentation. https://docs.cloud.google.com/iam/docs/workload-identity-federation.
           Accessed 2026-11-23. Chapters: 33, 47.
[AWS-IMDSV2-2019]  AWS Security Blog. "Add defense in depth against open firewalls, reverse proxies, and SSRF vulnerabilities with enhancements to
           the EC2 Instance Metadata Service". Nov 2019. https://aws.amazon.com/blogs/security/defense-in-depth-open-firewalls-reverse-proxies-ssrf-vulnerabilities-ec2-instance-metadata-service/. Chapters: 33.
[INC-2025-SALESLOFT-DRIFT]  Google Threat Intelligence Group. "Widespread Data Theft Targets Salesforce Instances via Salesloft Drift". Aug 2025 (updated 28 Aug 2025).
           https://cloud.google.com/blog/topics/threat-intelligence/data-theft-salesforce-instances-via-salesloft-drift. Chapters: 29, 34.
[AWS-SM-ROTATION]  AWS. "Lambda rotation functions", AWS Secrets Manager User Guide. Vendor documentation.
           https://docs.aws.amazon.com/secretsmanager/latest/userguide/rotate-secrets_lambda-functions.html. Accessed 2026-11-23. Chapters: 35.
[CNCF-CERTMANAGER-GRAD]  CNCF. "Cloud Native Computing Foundation Announces cert-manager Graduation". 12 Nov 2024.
           https://www.cncf.io/announcements/2024/11/12/cloud-native-computing-foundation-announces-cert-manager-graduation/. Chapters: 35.
[OPENBAO-RELEASES]  OpenSSF. "Announcing OpenBao v2.6". 6 Aug 2026. https://openssf.org/blog/2026/08/06/announcing-openbao-v2-6/; InfoQ,
           "OpenBao 2.7" (news, Nov 2026), https://infoq.com/news/2026/11/vault-fork-openbao-27; OpenBao, "Release notes 2.7.0"
           (2.7.0 released 23 Sep 2026; 2.7.3 19 Nov 2026), https://openbao.org/community/release-notes/2-7-0/. Accessed 2026-11-23. Chapters: 35.
[INC-2023-CIRCLECI]  CircleCI. "CircleCI incident report for January 4, 2023 security incident". Jan 2023. https://circleci.com/blog/jan-4-2023-incident-report.
           Chapters: 29, 35.
[ISTIO-SECURITY-CONCEPTS]  Istio. "Security" (concepts). Project documentation. https://istio.io/latest/docs/concepts/security/. Accessed 2026-11-23. Chapters: 36.
[ISTIO-RELEASES]  Istio. "Supported Releases". https://istio.io/latest/docs/releases/supported-releases/. Accessed 2026-11-23. Chapters: 36.
[ISTIO-AMBIENT-GA]  Istio. "Fast, Secure, and Simple: Istio's Ambient Mode Reaches General Availability in v1.24". Nov 2024.
           https://istio.io/blog/2024/ambient-reaches-ga/. Chapters: 36.
[ISTIO-2026-009]  Istio. "ISTIO-SECURITY-2026-009". 6 Nov 2026. https://istio.io/latest/news/security/istio-security-2026-009/. Chapters: 36.
[ISTIO-2021-006]  Istio. "ISTIO-SECURITY-2021-006" (CVE-2021-31921). 11 May 2021. https://istio.io/latest/news/security/istio-security-2021-006/. Chapters: 36.
[NIST-SP-800-207A]  Chandramouli, R., Butcher, Z. "A Zero Trust Architecture Model for Access Control in Cloud-Native Applications in Multi-Location
           Environments". NIST SP 800-207A, NIST Final, Sep 2023. https://csrc.nist.gov/pubs/sp/800/207/a/final. Chapters: 36, 38.
[DOD-ZT-STRATEGY]  US Department of Defense CIO. "DoD Zero Trust Strategy". Nov 2022. https://dodcio.defense.gov/Portals/0/Documents/Library/DoD-ZTStrategy.pdf. Chapters: 37.
[NIST-SP-1800-35]  NIST NCCoE. "Implementing a Zero Trust Architecture". NIST SP 1800-35, Final, Jun 2025.
           https://csrc.nist.gov/pubs/sp/1800/35/final. Chapters: 37, 38.
[BEYONDCORP-2014]  Ward, R., Beyer, B. "BeyondCorp: A New Approach to Enterprise Security". USENIX ;login: 39(6), Dec 2014.
           https://www.usenix.org/publications/login/dec14/ward. Chapters: 1, 37, 38.
[BEYONDCORP-PROXY]  Spear, B., Beyer, B., Cittadini, L., Saltonstall, M. "BeyondCorp: The Access Proxy". USENIX ;login:, 2016.
           https://research.google/pubs/beyondcorp-the-access-proxy/. Chapters: 38.
[CLOUDFLARE-2023]  Cloudflare. "Thanksgiving 2023 security incident". 1 Feb 2024. https://blog.cloudflare.com/thanksgiving-2023-security-incident/. Chapters: 38.
[CSA-SDP-2]  Cloud Security Alliance. "Software-Defined Perimeter (SDP) Specification v2.0". 10 Mar 2022.
           https://cloudsecurityalliance.org/artifacts/software-defined-perimeter-zero-trust-specification-v2/. Chapters: 39.
[CISA-ED-24-01]  CISA. "ED 24-01: Mitigate Ivanti Connect Secure and Ivanti Policy Secure Vulnerabilities", Jan 2024; Supplemental Directions V1
           (31 Jan 2024) and V2 (9 Feb 2024). https://www.cisa.gov/news-events/directives/ed-24-01-mitigate-ivanti-connect-secure-and-ivanti-policy-secure-vulnerabilities. Chapters: 39.
[K8S-NETPOL]  Kubernetes. "Network Policies". Accessed 2026-11-23. https://kubernetes.io/docs/concepts/services-networking/network-policies/. Chapters: 39.
[MS-CAE]  Microsoft. "Continuous access evaluation". Microsoft Learn, accessed 2026-11-23.
           https://learn.microsoft.com/en-us/entra/identity/conditional-access/concept-continuous-access-evaluation. Chapters: 40.
[RFC8935]  Backman, A., Ed., Jones, M., Ed., Scurtescu, M., Ansari, M., Nadalin, A. "Push-Based Security Event Token (SET) Delivery Using HTTP".
           RFC 8935, Proposed Standard, Nov 2020. https://www.rfc-editor.org/rfc/rfc8935. Chapters: 40A.
[RFC8936]  Backman, A., Ed., Jones, M., Ed., Scurtescu, M., Ansari, M., Nadalin, A. "Poll-Based Security Event Token (SET) Delivery Using HTTP".
           RFC 8936, Proposed Standard, Nov 2020. https://www.rfc-editor.org/rfc/rfc8936. Chapters: 40A.
[CIRCLECI-2023]  CircleCI. "CircleCI incident report for January 4, 2023 security incident". Jan 2023.
           https://circleci.com/blog/jan-4-2023-incident-report/. Chapters: 40A.
[RFC4510]  Zeilenga, K., Ed. "Lightweight Directory Access Protocol (LDAP): Technical Specification Road Map". RFC 4510, Proposed Standard,
           Jun 2006. https://www.rfc-editor.org/rfc/rfc4510. Chapters: 18, 44.
[OCC-2020-101]  Office of the Comptroller of the Currency. "OCC Assesses $80 Million Civil Money Penalty Against Capital One". News Release 2020-101,
           6 Aug 2020. https://www.occ.treas.gov/news-issuances/news-releases/2020/nr-occ-2020-101.html. Chapters: 42.
[DOJ-CAPITALONE-2019]  US Attorney's Office, W.D. Washington. "Seattle Tech Worker Arrested for Data Theft Involving Large Financial Services Company".
           29 Jul 2019. https://www.justice.gov/usao-wdwa/pr/seattle-tech-worker-arrested-data-theft-involving-large-financial-services-company. Chapters: 42.
[MS-PIM]  Microsoft. "What is Microsoft Entra Privileged Identity Management?". Microsoft Learn, accessed 2026-11-23.
           https://learn.microsoft.com/en-us/entra/id-governance/privileged-identity-management/pim-configure. Chapters: 43, 44.
[MS-JEA]  Microsoft. "Just Enough Administration". Microsoft Learn, accessed 2026-11-23.
           https://learn.microsoft.com/en-us/powershell/scripting/security/remoting/jea/overview. Chapters: 43.
[LASTPASS-2023]  LastPass. "Security Incident Update and Recommended Actions". 1 Mar 2023.
           https://blog.lastpass.com/posts/security-incident-update-recommended-actions. Chapters: 43.
[MS-EAM]  Microsoft. "Enterprise access model". Microsoft Learn, accessed 2026-11-23.
           https://learn.microsoft.com/en-us/security/privileged-access-workstations/privileged-access-access-model. Chapters: 43, 44.
[MS-CLOUD-SYNC]  Microsoft. "What is Microsoft Entra Cloud Sync?". Microsoft Learn, accessed 2026-11-23.
           https://learn.microsoft.com/en-us/entra/identity/hybrid/cloud-sync/what-is-cloud-sync. Chapters: 44.
[MS-HYBRID-AUTHN]  Microsoft. "Choose the right authentication method for your Microsoft Entra hybrid identity solution". Microsoft Learn,
           accessed 2026-11-23. https://learn.microsoft.com/en-us/entra/identity/hybrid/connect/choose-ad-authn. Chapters: 44.
[MS-CVE-2020-1472]  Microsoft. "How to manage the changes in Netlogon secure channel connections associated with CVE-2020-1472". Accessed 2026-11-23.
           https://support.microsoft.com/en-us/topic/how-to-manage-the-changes-in-netlogon-secure-channel-connections-associated-with-cve-2020-1472-f7e8cc17-0309-1d6a-304e-5ba73cd1a11e. Chapters: 44.
[CISA-ED-20-04]  CISA. "ED 20-04: Mitigate Netlogon Elevation of Privilege Vulnerability from August 2020 Patch Tuesday". 18 Sep 2020.
           https://www.cisa.gov/emergency-directive-20-04. Chapters: 44.
[SECURA-ZEROLOGON]  Secura (T. Tervoort). "Zerologon: instantly become domain admin by subverting Netlogon cryptography (CVE-2020-1472)". 11 Sep 2020.
           https://www.secura.com/blog/zero-logon. Chapters: 44.
[RFC8252]  Denniss, W., Bradley, J. "OAuth 2.0 for Native Apps". RFC 8252, BCP 212, Oct 2017.
       https://www.rfc-editor.org/rfc/rfc8252. Accessed 2026-11-23. Chapters: 46.

[OAIC-OPTUS-2025]  Office of the Australian Information Commissioner. "Australian Information Commissioner takes civil penalty action against Optus".
       https://www.oaic.gov.au/news/media-centre/australian-information-commissioner-takes-civil-penalty-action-against-optus. Accessed 2026-11-23. Chapters: 45.

[ITNEWS-OPTUS-2024]  iTnews. "Optus breach allegedly enabled by access control coding error". 20 Jun 2024.
       https://www.itnews.com.au/news/optus-breach-allegedly-enabled-by-access-control-coding-error-608985. Accessed 2026-11-23. Chapters: 45.

[APPLE-APPATTEST]  Apple. "Establishing your app's integrity" (DeviceCheck / App Attest). Developer documentation.
       https://developer.apple.com/documentation/devicecheck/establishing-your-app-s-integrity. Accessed 2026-11-23. Chapters: 46.

[GOOGLE-PLAY-INTEGRITY]  Google. "Integrity verdicts" (Play Integrity API). Android Developers.
       https://developer.android.com/google/play/integrity/verdicts. Accessed 2026-11-23. Chapters: 46.

[ANDROID-APPLINKS]  Google. "Verify App Links". Android Developers.
       https://developer.android.com/training/app-links/verify-applinks. Accessed 2026-11-23. Chapters: 46.

[SALT-EXPO-2023]  Salt Security (A. Carmel). "A New OAuth Vulnerability That May Impact Hundreds of Online Services" (CVE-2023-28131). 24 May 2023.
       https://salt.security/blog/a-new-oauth-vulnerability-that-may-impact-hundreds-of-online-services. Accessed 2026-11-23. Chapters: 46.

[AWS-CONFUSED-DEPUTY]  AWS. "The confused deputy problem". IAM User Guide.
       https://docs.aws.amazon.com/IAM/latest/UserGuide/confused-deputy.html. Accessed 2026-11-23. Chapters: 47.

[MS-WIF]  Microsoft. "Workload identity federation". Microsoft Learn.
       https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation. Accessed 2026-11-23. Chapters: 47.

[CSA-SALESLOFT-2025]  Cloud Security Alliance (republishing Darktrace). "Unpacking the Salesloft Incident", citing Google Threat Intelligence Group.
       https://cloudsecurityalliance.org/articles/unpacking-the-salesloft-incident. Accessed 2026-11-23. Chapters: 47.

[GTIG-SALESLOFT-2025]  Google Threat Intelligence Group. "Widespread Data Theft Targets Salesforce Instances via Salesloft Drift". cloud.google.com threat-intelligence blog, August 2025, updated 28 August 2025. Accessed 2026-11-23. Chapters: 47.

[MS-CLAIMS-VALIDATION]  Microsoft. "Secure applications and APIs by validating claims". Microsoft Learn.
       https://learn.microsoft.com/entra/identity-platform/claims-validation. Accessed 2026-11-23. Chapters: 48.

[KEYCLOAK-26]  Keycloak project. "Keycloak 26.0.0 released". 4 Oct 2024.
       https://www.keycloak.org/2024/10/keycloak-2600-released. Accessed 2026-11-23. Chapters: 48.

[WIZ-BINGBANG-2023]  Wiz Research. "BingBang: AAD misconfiguration led to Bing.com results manipulation and account takeover". 29 Mar 2023.
       https://www.wiz.io/blog/azure-active-directory-bing-misconfiguration. Accessed 2026-11-23. Chapters: 48.
[W3C-CID-1.0]  W3C. "Controlled Identifiers v1.0". W3C Recommendation, 15 May 2025
       https://www.w3.org/TR/cid-1.0/. Accessed 2026-11-23. Chapters: 49, 50.

[W3C-CCG-DID-WEB]  W3C Credentials Community Group. "did:web Method Specification". CCG specification (not a W3C Recommendation)
       https://w3c-ccg.github.io/did-method-web/. Accessed 2026-11-23. Chapters: 49.

[W3C-CCG-DID-KEY]  W3C Credentials Community Group. "The did:key Method v0.9". CCG draft (not a W3C Recommendation)
       https://w3c-ccg.github.io/did-key-spec/. Accessed 2026-11-23. Chapters: 49.

[W3C-DID-RESOLUTION]  W3C. "Decentralized Identifier Resolution (DID Resolution) v1.0". Candidate Recommendation Draft, 20 November 2026
       https://www.w3.org/TR/did-resolution/. Accessed 2026-11-23. Chapters: 49.

[RONIN-2022]  Ronin Network. "Back to Building: Ronin Security Breach Postmortem". 2022
       https://roninchain.com/blog/posts/back-to-building-ronin-security-breach-6513cc78a5edc1001b03c364. Accessed 2026-11-23. Chapters: 49.

[W3C-BSL]  W3C. "Bitstring Status List v1.0". W3C Recommendation, 15 May 2025
       https://www.w3.org/TR/vc-bitstring-status-list/. Accessed 2026-11-23. Chapters: 50.

[OIDF-OID4VP]  OpenID Foundation. "OpenID for Verifiable Presentations 1.0". OpenID Final, 9 Jul 2025
       https://openid.net/specs/openid-4-verifiable-presentations-1_0.html. Accessed 2026-11-23. Chapters: 50.

[OIDF-HAIP]  OpenID Foundation. "OpenID4VC High Assurance Interoperability Profile 1.0". OpenID Final, 24 Dec 2025
       https://openid.net/specs/openid4vc-high-assurance-interoperability-profile-1_0-final.html. Accessed 2026-11-23. Chapters: 50.

[I-D.oauth-sd-jwt-vc]  IETF OAuth WG. "SD-JWT-based Verifiable Digital Credentials (SD-JWT VC)". draft-ietf-oauth-sd-jwt-vc-27, Internet-Draft (WG), 16 Nov 2026, in IESG evaluation, work in progress
       https://datatracker.ietf.org/doc/draft-ietf-oauth-sd-jwt-vc/. Accessed 2026-11-23. Chapters: 50.

[I-D.oauth-status-list]  IETF OAuth WG. "Token Status List (TSL)". draft-ietf-oauth-status-list-21, in RFC Editor queue (Proposed Standard intended)
       https://datatracker.ietf.org/doc/draft-ietf-oauth-status-list/. Accessed 2026-11-23. Chapters: 50.

[W3C-DC-API]  W3C. "Digital Credentials". W3C Working Draft (latest seen July 2026)
       https://www.w3.org/TR/digital-credentials/. Accessed 2026-11-23. Chapters: 50.

[RESCORLA-DCC-2021]  Rescorla, E. "The EU vaccine passport compromise and how to (maybe) fix it". Educated Guesswork, 29 Oct 2021
       https://educatedguesswork.org/posts/eu-vaccine-passport-leak/. Accessed 2026-11-23. Chapters: 50.

[BIOMETRICUPDATE-ARF3-2026]  Biometric Update. "Conformance framework for EU digital identity wallets arrives with ARF v3.0". 28 Jul 2026
       https://www.biometricupdate.com/202607/conformance-framework-for-eu-digital-identity-wallets-arrives-with-arf-v3-0. Accessed 2026-11-23. Chapters: 50.

[EUDI-ARF-3.0]  European Commission. "EUDI Wallet Architecture and Reference Framework", v3.0.0, release of 23 Jul 2026
       https://github.com/eu-digital-identity-wallet/eudi-doc-architecture-and-reference-framework/releases. Accessed 2026-11-23. Chapters: 50.

[EU-2025-848]  Commission Implementing Regulation (EU) 2025/848 of 6 May 2025 laying down rules for the application of Regulation (EU) No 910/2014 as regards the registration of wallet-relying parties
       https://eur-lex.europa.eu/eli/reg_impl/2025/848/oj/eng. Accessed 2026-11-23. Chapters: 50.

[IN-DPDP-2023]  Government of India. "Digital Personal Data Protection Act, 2023" and "Digital Personal Data Protection Rules, 2025" (notified 13 Nov 2025; secondary: Hogan Lovells analysis)
       https://www.hoganlovells.com/en/publications/indias-digital-personal-data-protection-act-2023-brought-into-force-. Accessed 2026-11-23. Chapters: 51.

[I-D.irtf-cfrg-bbs]  IRTF CFRG. "The BBS Signature Scheme". draft-irtf-cfrg-bbs-signatures-12, Internet-Draft (IRTF), Sep 2026, work in progress
       https://datatracker.ietf.org/doc/draft-irtf-cfrg-bbs-signatures/. Accessed 2026-11-23. Chapters: 51.

[FORTUNE-TEA-2025]  Fortune. "Tea app hacked; images leaked online" (company statement). 26 Jul 2025
       https://fortune.com/2025/07/26/tea-app-hack-images-online-leaks-users-selfies/. Accessed 2026-11-23. Chapters: 51.

[OIDF-AGENTIC-AI-2025]  OpenID Foundation. "Identity Management for Agentic AI: The new frontier of authorization, authentication, and security for an AI agent world". Whitepaper, Oct 2025 (arXiv 2510.25819)
       https://openid.net/new-whitepaper-tackles-ai-agent-identity-challenges/. Accessed 2026-11-23. Chapters: 52.

[OWASP-AGENTIC-2026]  OWASP GenAI Security Project. "OWASP Top 10 for Agentic Applications" (ASI01–ASI10). 9 Dec 2025
       https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/. Accessed 2026-11-23. Chapters: 52.

[AIM-ECHOLEAK-2025]  Aim Labs. "EchoLeak: The First Real-World Zero-Click Prompt Injection Exploit in a Production LLM System" (CVE-2025-32711). arXiv 2509.10540
       https://arxiv.org/abs/2509.10540. Accessed 2026-11-23. Chapters: 52.

[MCP-EMA]  Model Context Protocol. "Enterprise-Managed Authorization" extension (io.modelcontextprotocol/enterprise-managed-authorization)
       https://modelcontextprotocol.io/extensions/auth/enterprise-managed-authorization. Accessed 2026-11-23. Chapters: 52A.

[I-D.oauth-id-jag]  IETF OAuth WG. "Identity Assertion JWT Authorization Grant". draft-ietf-oauth-identity-assertion-authz-grant-06, Internet-Draft (WG), 31 Oct 2026, work in progress
       https://datatracker.ietf.org/doc/draft-ietf-oauth-identity-assertion-authz-grant/. Accessed 2026-11-23. Chapters: 52A.

[LF-A2A-2026]  Linux Foundation. "A2A Protocol Surpasses 150 Organizations, Lands in Major Cloud Platforms and Sees Enterprise Production Use in First Year". 9 Apr 2026
       https://www.linuxfoundation.org/press/a2a-protocol-surpasses-150-organizations-lands-in-major-cloud-platforms-and-sees-enterprise-production-use-in-first-year. Accessed 2026-11-23. Chapters: 52A.

[OLIGO-MCP-INSPECTOR-2025]  Oligo Security. "Critical RCE Vulnerability in Anthropic MCP Inspector (CVE-2025-49596)". 27 Jun 2025
       https://www.oligo.security/blog/critical-rce-vulnerability-in-anthropic-mcp-inspector-cve-2025-49596. Accessed 2026-11-23. Chapters: 52A.

[INVARIANT-TPA-2025]  Invariant Labs. "MCP Security Notification: Tool Poisoning Attacks". 1 Apr 2025
       https://invariantlabs.ai/blog/mcp-security-notification. Accessed 2026-11-23. Chapters: 52A.

[INVARIANT-GITHUB-MCP-2025]  Invariant Labs. "GitHub MCP Exploited: Accessing private repositories via MCP". 26 May 2025
       https://invariantlabs.ai/blog/mcp-github-vulnerability. Accessed 2026-11-23. Chapters: 52A.

[REGISTER-ASANA-2025]  The Register. "Asana MCP server bug". 18 Jun 2025
       https://theregister.com/2025/06/18/asana_mcp_server_bug/. Accessed 2026-11-23. Chapters: 52A.

[MS-MIDNIGHT-2024]  Microsoft Threat Intelligence. "Midnight Blizzard: Guidance for responders on nation-state attack". 25 Jan 2024 (updated 5 and 13 Feb 2024)
       https://www.microsoft.com/en-us/security/blog/2024/01/25/midnight-blizzard-guidance-for-responders-on-nation-state-attack/. Accessed 2026-11-24. Chapters: 53.

[CISA-AA23-320A]  CISA, FBI. "Scattered Spider" (Cybersecurity Advisory AA23-320A). 16 Nov 2023, revised 29 Jul 2025
       https://www.cisa.gov/news-events/cybersecurity-advisories/aa23-320a. Accessed 2026-11-24. Chapters: 53, 54.

[MITRE-ATTACK-V20]  MITRE. "ATT&CK Enterprise" (content v20.1), Credential Access TA0006 and technique pages
       https://attack.mitre.org/. Accessed 2026-11-24. Chapters: 53, 54.

[MS-ADFS-AUDIT]  Microsoft. "Auditing enhancements to AD FS in Windows Server"
       https://learn.microsoft.com/windows-server/identity/ad-fs/technical-reference/auditing-enhancements-to-ad-fs-in-windows-server. Accessed 2026-11-24. Chapters: 53, 55.

[MS-ENTRA-LOGS]  Microsoft. "What are the identity logs you can stream to an endpoint?"
       https://learn.microsoft.com/entra/identity/monitoring-health/concept-diagnostic-settings-logs-options. Accessed 2026-11-24. Chapters: 53, 55.

[KC-EVENTTYPE-26.8]  Keycloak. "Enum Class EventType" (26.8.2 API documentation)
       https://www.keycloak.org/docs-api/26.8.2/javadocs/org/keycloak/events/EventType.html. Accessed 2026-11-24. Chapters: 53.

[CSRB-MEO-2024]  Cyber Safety Review Board. "Review of the Summer 2023 Microsoft Exchange Online Intrusion". Mar 2024 (released Apr 2024)
       https://www.cisa.gov/sites/default/files/2024-04/CSRB_Review_of_the_Summer_2023_MEO_Intrusion_Final_508c.pdf. Accessed 2026-11-24. Chapters: 53, 55.

[OKTA-RCA-2023]  Okta Security. "Unauthorized Access to Okta's Support Case Management System: Root Cause and Remediation". Nov 2023
       https://sec.okta.com/articles/2023/11/unauthorized-access-oktas-support-case-management-system-root-cause/. Accessed 2026-11-24. Chapters: 54.

[MANDIANT-UNC5537-2024]  Mandiant (Google Cloud). "UNC5537 Targets Snowflake Customer Instances for Data Theft and Extortion". 10 Jun 2024
       https://cloud.google.com/blog/topics/threat-intelligence/unc5537-snowflake-data-theft-extortion. Accessed 2026-11-24. Chapters: 54.

[CIRCLECI-2023]  CircleCI. "CircleCI incident report for January 4, 2023 security incident". Jan 2023
       https://circleci.com/blog/jan-4-2023-incident-report. Accessed 2026-11-24. Chapters: 54, 56.

[CYBERARK-GOLDENSAML-2017]  CyberArk. "Golden SAML: Newly Discovered Attack Technique Forges Authentication to Cloud Apps". 2017
       https://www.cyberark.com/threat-research-blog/golden-saml-newly-discovered-attack-technique-forges-authentication-cloud-apps/. Accessed 2026-11-24. Chapters: 54.

[MS-PCI-REQ10]  Microsoft. "Microsoft Entra ID and PCI-DSS Requirement 10" (quotes PCI DSS requirement text)
       https://learn.microsoft.com/entra/standards/pci-requirement-10. Accessed 2026-11-24. Chapters: 55.

[EU-RTS-2024-1774]  European Commission. Commission Delegated Regulation (EU) 2024/1774 (RTS on ICT risk management framework). OJ L, 25 Jun 2024
       https://eur-lex.europa.eu/eli/reg_del/2024/1774/oj. Accessed 2026-11-24. Chapters: 55.

[EU-RTS-2025-301]  European Commission. Commission Delegated Regulation (EU) 2025/301 (content and time limits for major ICT-related incident reports). 2025
       https://eur-lex.europa.eu/eli/reg_del/2025/301/oj. Accessed 2026-11-24. Chapters: 55.

[OCSF-1.7]  Open Cybersecurity Schema Framework. Schema 1.7.0
       https://schema.ocsf.io/. Accessed 2026-11-24 (via docs.tenzir.com rendering). Chapters: 55.

[MS-ADFS-EMERGENCY]  Microsoft. "Emergency rotation of the AD FS certificates"
       https://learn.microsoft.com/entra/identity/hybrid/connect/how-to-connect-emergency-ad-fs-certificate-rotation. Accessed 2026-11-24. Chapters: 56.

[CISA-CM0050]  CISA. Eviction Strategies Tool, countermeasure CM0050 "Reset Kerberos Ticket Granting Ticket (KRBTGT) Password Twice"
       https://www.cisa.gov/eviction-strategies-tool/info-countermeasures/CM0050. Accessed 2026-11-24. Chapters: 56.

[AWS-RCP-2024]  AWS. "Introducing resource control policies (RCPs) to centrally restrict access to AWS resources". Nov 2024
       https://aws.amazon.com/about-aws/whats-new/2024/11/resource-control-policies-restrict-access-aws-resources. Accessed 2026-11-24. Chapters: 58.

[AWS-OUTBOUND-FED]  AWS. "Federating AWS Identities to external services" (IAM User Guide)
       https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_providers_outbound.html. Accessed 2026-11-24. Chapters: 58.

[MS-FIC-OVERVIEW]  Microsoft. "Overview of federated identity credentials in Microsoft Entra ID" (Microsoft Graph)
       https://learn.microsoft.com/graph/api/resources/federatedidentitycredentials-overview. Accessed 2026-11-24. Chapters: 58.

[GCP-WIF-CLOUDS]  Google Cloud. "Configure Workload Identity Federation with AWS or Azure VMs"
       https://docs.cloud.google.com/iam/docs/workload-identity-federation-with-other-clouds. Accessed 2026-11-24. Chapters: 58.

[K8S-AUTHN]  Kubernetes. "Authenticating" (structured authentication configuration, stable since v1.34)
       https://kubernetes.io/docs/reference/access-authn-authz/authentication/. Accessed 2026-11-24. Chapters: 59.

[K8S-PODCERT-2026]  Kubernetes blog. "Kubernetes v1.37: Pod Certificates and Cluster Trust Bundles". 28 Aug 2026
       https://kubernetes.io/blog/2026/08/28/kubernetes-v1-37-pod-certificates-and-cluster-trust-bundles/. Accessed 2026-11-24. Chapters: 59.

[K8S-VAP-GA-2024]  Kubernetes blog. "Validating Admission Policy Is Generally Available". 24 Apr 2024
       https://kubernetes.io/blog/2024/04/24/validating-admission-policy-ga/. Accessed 2026-11-24. Chapters: 59.

[SPIRE-CM-V1ALPHA1]  SPIFFE. spire-controller-manager API v1alpha1 (ClusterSPIFFEID)
       https://pkg.go.dev/github.com/spiffe/spire-controller-manager/api/v1alpha1. Accessed 2026-11-24. Chapters: 59.

[MS-ENTRA-BACKUP-AUTH]  Microsoft. "Microsoft Entra backup authentication system"
       https://learn.microsoft.com/entra/architecture/backup-authentication-system. Accessed 2026-11-24. Chapters: 57, 60.

[MS-OKTA-MIGRATION]  Microsoft. "Tutorial: Migrate Okta federation to Microsoft Entra ID-managed authentication"
       https://learn.microsoft.com/entra/identity/enterprise-apps/migrate-okta-federation. Accessed 2026-11-24. Chapters: 60.

[MS-STAGED-ROLLOUT]  Microsoft. "Migrate to cloud authentication using Staged Rollout"
       https://learn.microsoft.com/entra/identity/hybrid/connect/how-to-connect-staged-rollout. Accessed 2026-11-24. Chapters: 60.

[NSA-CNSA2-FAQ]  NSA. "The Commercial National Security Algorithm Suite 2.0 and Quantum Computing FAQ", version 2.0. Apr 2024
       https://media.defense.gov/2022/Sep/07/2003071836/-1/-1/1/CSI_CNSA_2.0_FAQ_.PDF. Accessed 2026-11-24. Chapters: 60A.

[I-D.tls-mldsa]  IETF TLS WG. "Use of ML-DSA in TLS 1.3". draft-ietf-tls-mldsa-06, Internet-Draft (WG), 11 Sep 2026, work in progress
       https://datatracker.ietf.org/doc/draft-ietf-tls-mldsa/. Accessed 2026-11-24. Chapters: 60A.

[I-D.jose-pq-composite-sigs]  IETF JOSE WG. Composite ML-DSA signatures for JOSE and COSE (draft name draft-ietf-jose-pq-composite-sigs; title as on datatracker). draft-ietf-jose-pq-composite-sigs-06, Internet-Draft (WG), 20 Oct 2026, work in progress
       https://datatracker.ietf.org/doc/draft-ietf-jose-pq-composite-sigs/. Accessed 2026-11-24. Chapters: 60A.

[AWS-KMS-MLDSA-2025]  AWS. "AWS KMS adds support for post-quantum ML-DSA digital signatures". Jun 2025
       https://aws.amazon.com/about-aws/whats-new/2025/06/aws-kms-post-quantum-ml-dsa-digital-signatures. Accessed 2026-11-24. Chapters: 60A.

[OPENSSL-3.5]  OpenSSL Project. "OpenSSL 3.5 Series Release Notes". Apr 2025
       https://openssl-library.org/news/openssl-3.5-notes. Accessed 2026-11-24. Chapters: 60A.

-- Added for Part XII (Chapters 61–64), 2026-11-24 --

[IETF-WG-SPICE]  IETF SPICE WG (Secure Patterns for Internet CrEdentials). Working-group documents (draft-ietf-spice-sd-cwt-09, -oidc-cwt-07, -glue-id-10, -vdcarch-02)
       https://datatracker.ietf.org/wg/spice/documents/. Accessed 2026-11-24. Chapters: 61, 63.

[IETF-WG-SCIM]  IETF SCIM WG. Working-group documents (RFC 7643, 7644, 9865, 9944, 9967; drafts)
       https://datatracker.ietf.org/wg/scim/documents/. Accessed 2026-11-24. Chapters: 61, 63.

[RFC9865]  IETF. "Cursor-Based Pagination of System of Cross-domain Identity Management (SCIM) Resources". RFC 9865, Proposed Standard, Oct 2025
       https://www.rfc-editor.org/rfc/rfc9865. Accessed 2026-11-24. Chapters: 61.

[OIDF-IPSIE-SPECS]  OpenID Foundation IPSIE WG. Specifications page (WG drafts only; page dated 1 Jul 2026)
       https://openid.net/wg/ipsie/specifications/. Accessed 2026-11-24. Chapters: 61, 63.

[FIDO-SPECS-DOWNLOAD]  FIDO Alliance. Specifications download (CTAP 2.2 PS 2025-07-14; CTAP 2.3 PS 2026-02-26; Credential Exchange)
       https://fidoalliance.org/specifications/download/. Accessed 2026-11-24. Chapters: 61, 63.

[FIDO-PASSKEY-INDEX-2026]  FIDO Alliance. "Passkey Index 2026". 15 Oct 2026
       https://fidoalliance.org/passkey-index-2026/. Accessed 2026-11-24. Chapters: 63.

[FIDO-7BN-2026]  FIDO Alliance. "7 billion passkeys and counting: the next chapter of passwordless authentication". 15 Oct 2026
       https://fidoalliance.org/7-billion-passkeys-and-counting-the-next-chapter-of-passwordless-authentication/. Accessed 2026-11-24. Chapters: 63.

[NIST-CSWP-29]  NIST. "The NIST Cybersecurity Framework (CSF) 2.0". NIST CSWP 29, NIST Final, 26 Feb 2024
       https://nvlpubs.nist.gov/nistpubs/CSWP/NIST.CSWP.29.pdf. Accessed 2026-11-24. Chapters: 61, 62.

[NIST-SP-800-53-R5]  NIST. "Security and Privacy Controls for Information Systems and Organizations". SP 800-53 Rev. 5 (release 5.2.0, 27 Aug 2025)
       https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final. Accessed 2026-11-24. Chapters: 61.

[CISA-ZTMM-2]  CISA. "Zero Trust Maturity Model, Version 2.0". Apr 2023
       https://www.cisa.gov/news-events/alerts/2023/04/11/cisa-releases-zero-trust-maturity-model-version-2. Accessed 2026-11-24. Chapters: 62.

[MS-CISA-ZTMM-IDENTITY]  Microsoft Learn. "CISA Zero Trust Maturity Model — Identity pillar" (rendering of functions and stage descriptions)
       https://learn.microsoft.com/en-us/security/zero-trust/cisa-zero-trust-maturity-model-identity. Accessed 2026-11-24. Chapters: 62.

[ISO-29115-DIS]  ISO/IEC JTC 1/SC 27. ISO/IEC DIS 29115, Entity authentication assurance framework (stage 40.00, 5 Nov 2026), as recorded by the Institute for Standardization of Serbia
       https://iss.rs/en/project/show/iso:proj:89526. Accessed 2026-11-24. Chapters: 61.

[KANTARA-SAC-63-4]  Biometric Update. "Kantara updates digital identity certification criteria for latest NIST revision". 17 Jul 2026
       https://www.biometricupdate.com/202607/kantara-updates-digital-identity-certification-criteria-for-latest-nist-revision. Accessed 2026-11-24. Chapters: 61.

[PCISSC-RFC-2026]  PCI SSC. "Request for Comments: PCI Data Security Standard (PCI DSS) v4.0.1". 2026
       https://blog.pcisecuritystandards.org/request-for-comments-pci-data-security-standard-pci-dss-v4.0.1. Accessed 2026-11-24. Chapters: 61.

[EC-EUDI-REG]  European Commission. "European Digital Identity Regulation"
       https://digital-strategy.ec.europa.eu/en/policies/eudi-regulation. Accessed 2026-11-24. Chapters: 61, 63.

[LAW-PSD3-AG-2026]  Addleshaw Goddard. "PSD3: a new era for EU payment services regulation". Sep 2026
       https://www.addleshawgoddard.com/en/insights/insights-briefings/2026/financial-regulation/financial-regulation-in-the-know-payments-september-2026/psd3-new-era-eu-payment-services-regulation/. Accessed 2026-11-24. Chapters: 61.

[LAW-PSD3-ALSTON-2026]  Alston & Bird. PSD3/PSR advisory. 20 Oct 2026
       https://www.alston.com/en/insights/publications/2026/10/psd3-psr-europe-business-operations. Accessed 2026-11-24. Chapters: 61.

[RBI-AUTH-DIR-2025]  Reserve Bank of India. "Authentication Mechanisms for Digital Payment Transactions Directions, 2025" (summarised by KPMG India, 10 Dec 2025)
       https://kpmg.com/in/en/insights/2025/12/reserve-bank-of-india-rbi-authentication-mechanisms-for-digital-payment-transactions-directions-2025.html. Accessed 2026-11-24. Chapters: 61.

[IN-DPDP-RULES-2025]  AZB & Partners. "Update: India's Digital Personal Data Protection framework comes into effect". 19 Nov 2025
       https://www.azbpartners.com/bank/update-indias-digital-personal-data-protection-framework-comes-into-effect/. Accessed 2026-11-24. Chapters: 61.

[FINCEN-2024-ALERT004]  FinCEN. "FinCEN Issues Alert on Fraud Schemes Involving Deepfake Media Targeting Financial Institutions". FIN-2024-Alert004, 13 Nov 2024
       https://fincen.gov/news/news-releases/fincen-issues-alert-fraud-schemes-involving-deepfake-media-targeting-financial. Accessed 2026-11-24. Chapters: 11, 63.
```

### 2.13 RFCs added from the RFC index (2026-11-24)

Cited in the chapters without a bibliography entry until the RFC index was generated. Title and status verified on the IETF Datatracker (2026-11-24); publication dates not recorded here.

```text
[RFC1777]  "Lightweight Directory Access Protocol". RFC 1777, Historic. https://www.rfc-editor.org/rfc/rfc1777.
           Title and status: IETF Datatracker, accessed 2026-11-24. Chapters: 1.
[RFC2058]  "Remote Authentication Dial In User Service (RADIUS)". RFC 2058, Proposed Standard. https://www.rfc-editor.org/rfc/rfc2058.
           Title and status: IETF Datatracker, accessed 2026-11-24. Chapters: 1.
[RFC2138]  "Remote Authentication Dial In User Service (RADIUS)". RFC 2138, Proposed Standard. https://www.rfc-editor.org/rfc/rfc2138.
           Title and status: IETF Datatracker, accessed 2026-11-24. Chapters: 1.
[RFC2903]  "Generic AAA Architecture". RFC 2903, Experimental. https://www.rfc-editor.org/rfc/rfc2903.
           Title and status: IETF Datatracker, accessed 2026-11-24. Chapters: 2.
[RFC3962]  "Advanced Encryption Standard (AES) Encryption for Kerberos 5". RFC 3962, Proposed Standard. https://www.rfc-editor.org/rfc/rfc3962.
           Title and status: IETF Datatracker, accessed 2026-11-24. Chapters: 18.
[RFC4512]  "Lightweight Directory Access Protocol (LDAP): Directory Information Models". RFC 4512, Proposed Standard. https://www.rfc-editor.org/rfc/rfc4512.
           Title and status: IETF Datatracker, accessed 2026-11-24. Chapters: 44.
[RFC4519]  "Lightweight Directory Access Protocol (LDAP): Schema for User Applications". RFC 4519, Proposed Standard. https://www.rfc-editor.org/rfc/rfc4519.
           Title and status: IETF Datatracker, accessed 2026-11-24. Chapters: 44.
[RFC6649]  "Deprecate DES, RC4-HMAC-EXP, and Other Weak Cryptographic Algorithms in Kerberos". RFC 6649, BCP. https://www.rfc-editor.org/rfc/rfc6649.
           Title and status: IETF Datatracker, accessed 2026-11-24. Chapters: 1.
[RFC7250]  "Using Raw Public Keys in Transport Layer Security (TLS) and Datagram Transport Layer Security (DTLS)". RFC 7250, Proposed Standard. https://www.rfc-editor.org/rfc/rfc7250.
           Title and status: IETF Datatracker, accessed 2026-11-24. Chapters: 31.
[RFC8037]  "CFRG Elliptic Curve Diffie-Hellman (ECDH) and Signatures in JSON Object Signing and Encryption (JOSE)". RFC 8037, Proposed Standard. https://www.rfc-editor.org/rfc/rfc8037.
           Title and status: IETF Datatracker, accessed 2026-11-24. Chapters: 12A.
```

## 3. Bibliography by chapter

Populated in Phase 3: each chapter's Official references and Further reading sections are generated from the entries here.
