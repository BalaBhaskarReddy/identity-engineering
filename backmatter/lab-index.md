# Laboratory index

The book's 51 laboratories. Each runs locally with `make test`; real engines are used where they install (OPA, OpenFGA, Cedar, FreeRADIUS, swtpm, OpenLDAP, the official MCP SDK, pyca/cryptography's ML-KEM and ML-DSA), and a labelled teaching model elsewhere — each lab's README records its deviations from the lab plan. Setup and the full run are described in [How to use this book](how-to-use.html#running-the-labs). 647 test methods in total; all pass with `make -C labs test` (the Terraform checks need a terraform binary, and one Lab 21 check needs root: `make test-other-uid`).

| Lab | Title | Chapters | Tests | Folder |
|---|---|---|---|---|
| 01 | Build an identity provider using Keycloak | Chapter [4](ch04.html) | 13 | `labs/lab-01-keycloak-idp` |
| 02 | Password authentication done properly | Chapter [6](ch06.html) | 12 | `labs/lab-02-password-auth` |
| 03 | MFA, number matching and step-up | Chapter [7](ch07.html) | 8 | `labs/lab-03-mfa-stepup` |
| 04 | WebAuthn relying party and software authenticator | Chapter [8](ch08.html) | 14 | `labs/lab-04-webauthn-rp` |
| 05 | OAuth 2.0 authorization code with PKCE, and its hardening | Chapter [13](ch13.html) (core) and 14 (hardening; also introduces Lab 18's Private Key JWT) | 27 | `labs/lab-05-oauth-code-pkce` |
| 06 | OpenID Connect relying party: ID tokens, JWKS caching, UserInfo, back-channel logout | Chapter [16](ch16.html) | 16 | `labs/lab-06-oidc-rp` |
| 07 | SAML 2.0 Web Browser SSO: minimal IdP, hardened SP | Chapter [12](ch12.html) | 17 | `labs/lab-07-saml-sso` |
| 08 | Federation broker: two upstream IdPs, home realm discovery, linking and claim mapping | Chapter [17](ch17.html) | 13 | `labs/lab-08-federation-broker` |
| 09 | Sessions after login: BFF, rotation, device binding and revocation | Chapter [10](ch10.html) | 14 | `labs/lab-09-sessions-bff` |
| 10 | RBAC with hierarchies and separation of duty | Chapter [22](ch22.html) | 14 | `labs/lab-10-rbac` |
| 11 | ABAC with Open Policy Agent | Chapter [23](ch23.html) | 9 | `labs/lab-11-abac-opa` |
| 12 | Relationship-based access control with OpenFGA | Chapter [24](ch24.html) | 5 | `labs/lab-12-rebac-openfga` |
| 13 | Open Policy Agent and Rego: tests, coverage and signed bundles | Chapter [26](ch26.html) | 9 | `labs/lab-13-opa-rego` |
| 14 | Cedar authorization with schema validation | Chapter [26](ch26.html) | 9 | `labs/lab-14-cedar` |
| 15 | A centralized policy decision service with an AuthZEN interface | Chapter [27](ch27.html) | 15 | `labs/lab-15-authzen-pdp` |
| 16 | Fine-grained API authorization | Chapter [45](ch45.html) | 17 | `labs/lab-16-api-authorization` |
| 17 | Client credentials OAuth for machine-to-machine access | Chapter [34](ch34.html) | 11 | `labs/lab-17-client-credentials` |
| 18 | Private Key JWT client authentication with key rotation | Chapter [34](ch34.html) (introduced in Chapter [14](ch14.html)'s Lab 05) | 7 | `labs/lab-18-private-key-jwt` |
| 19 | Mutual TLS between services | Chapter [31](ch31.html) | 10 | `labs/lab-19-mtls-services` |
| 20 | A certificate authority laboratory: root, issuing CA, CSR profiles, CRL and OCSP | Chapter [31](ch31.html) | 12 | `labs/lab-20-ca-pki` |
| 21 | SPIFFE and SPIRE: attestation, SVIDs, bundles and federation | Chapter [32](ch32.html) | 11 | `labs/lab-21-spire` |
| 22 | AWS EKS workload identity: EKS Pod Identity, IRSA and CI/CD federation (Terraform) | Chapter [33](ch33.html) | 10 | `labs/lab-22-eks-workload-identity` |
| 23 | Service-to-service authentication: SVID mTLS and transaction-token propagation | Chapter [30](ch30.html) | 13 | `labs/lab-23-service-to-service` |
| 24 | Istio strict mTLS and authorization policies | Chapter [36](ch36.html) | 12 | `labs/lab-24-istio-mtls` |
| 25 | Automated credential rotation with overlap | Chapter [35](ch35.html) | 10 | `labs/lab-25-rotation` |
| 26 | Identity-aware access proxy (C-19) with device certificates | Chapter [39](ch39.html) | 10 | `labs/lab-26-identity-aware-proxy` |
| 27 | Zero Trust logical components: policy engine, policy administrator, enforcement point | Chapter [38](ch38.html) | 10 | `labs/lab-27-zt-pe-pa-pep` |
| 28 | Device-aware access policy | Chapter [40](ch40.html) | 8 | `labs/lab-28-device-aware-access` |
| 29 | Dynamic authorization: risk-driven session re-evaluation | Chapter [40](ch40.html) | 8 | `labs/lab-29-session-reevaluation` |
| 30 | Service mesh Zero Trust: default deny generated from the service catalogue | Chapter [39](ch39.html) (extends Lab 24 of Chapter [36](ch36.html)) | 7 | `labs/lab-30-mesh-zero-trust` |
| 31 | OpenID Federation: trust anchor, intermediate, leaves, trust marks | Chapter [20](ch20.html) | 11 | `labs/lab-31-openid-federation` |
| 32 | DID resolution, and verifiable credential issuance and verification | Chapters [49](ch49.html) and [50](ch50.html) | 15 | `labs/lab-32-verifiable-credentials` |
| 33 | Secure AI agent identity | Chapter [52](ch52.html) | 8 | `labs/lab-33-agent-identity` |
| 34 | Delegated agent authorization: token exchange with actor claims | Chapter [52](ch52.html) | 10 | `labs/lab-34-agent-delegation` |
| 35 | Identity threat detection | Chapter [53](ch53.html) | 11 | `labs/lab-35-itdr` |
| 36 | Device identity and attestation: TPM-backed certificate, EST enrollment, EAP-TLS | Chapter [31A](ch31a.html) | 12 | `labs/lab-36-device-identity` |
| 37 | Cryptographic workbench for identity engineers | Chapter [4A](ch04a.html) | 9 | `labs/lab-37-crypto-workbench` |
| 38 | JWT and JOSE: build, validate and break | Chapter [12A](ch12a.html) | 21 | `labs/lab-38-jwt-jose` |
| 39 | Shared Signals: transmitter, receiver, CAEP session revocation | Chapter [40A](ch40a.html) | 14 | `labs/lab-39-shared-signals` |
| 40 | Securing an MCP server and an MCP gateway | Chapter [52A](ch52a.html) | 15 | `labs/lab-40-mcp-security` |
| 41 | Post-quantum migration workbench: hybrid key agreement, an ML-DSA test PKI, ML-DSA JWS and a crypto inventory | Chapter [60A](ch60a.html) | 12 | `labs/lab-41-pqc` |
| 42 | Cloud-native identity reference deployment | Chapters [58](ch58.html) and [59](ch59.html) | 13 | `labs/lab-42-cloud-native-reference` |
| 43 | Safe identity attack range | Chapter [54](ch54.html) | 15 | `labs/lab-43-attack-range` |
| 44 | Identity telemetry pipeline and audit evidence | Chapter [55](ch55.html) | 13 | `labs/lab-44-identity-telemetry` |
| 45 | Signing-key compromise and IdP recovery drill | Chapters [56](ch56.html) and [60](ch60.html) | 19 | `labs/lab-45-key-compromise-drill` |
| 46 | SCIM 2.0 service provider and joiner-mover-leaver automation | Chapter [19](ch19.html) (SCIM) and 41 (lifecycle; to be extended there) | 25 | `labs/lab-46-scim-jml` |
| 47 | Just-in-time privileged access with vaulting and session recording | Chapter [43](ch43.html) | 9 | `labs/lab-47-jit-pam` |
| 48 | SPA with a Backend-for-Frontend (RFC 10017) and native redirect URIs (RFC 8252) | Chapter [46](ch46.html) | 14 | `labs/lab-48-spa-bff` |
| 49 | Legacy directory lab: Kerberos and LDAP (teaching model) | Chapter [18](ch18.html) (and reuse in 44) | 20 | `labs/lab-49-legacy-kerberos-ldap` |
| 50 | Token exchange and cross-domain identity chaining | Chapter [15](ch15.html) | 18 | `labs/lab-50-token-exchange` |
| 51 | Multi-tenant identity and tenant-scoped authorization | Chapter [48](ch48.html) | 12 | `labs/lab-51-multi-tenant` |
