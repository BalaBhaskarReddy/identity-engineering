---
chapter: "60A"
title: "Post-Quantum Migration for Identity Infrastructure"
part: "XI"
status: COMPLETE
version: 1.0.1
standards_checked: 2026-11-24
depth: Full
omitted_template_sections:
  - "Post-quantum algorithm internals (lattices, KEM security notions): Chapter 4A"
  - "Long-range outlook on quantum computing and identity: Chapter 63"
enterprise_one_elements: [C-01, C-03, C-06, C-07, C-08, C-10, C-18, C-19, C-21, C-22, C-25, C-26, C-27, C-28, C-35, TB-0, TB-4, TB-7, TB-9, AF-02, AF-04, AF-12, AF-13, LF-09, AP-09, AP-10]
labs: ["41"]
code: [labs/lab-41-pqc/src/pqc.py, labs/lab-41-pqc/data/inventory.json]
structure: ten-part
editorial_rules: 2026-11-23
independent_review: "passed 2026-11-24"
---

# Chapter 60A — Post-Quantum Migration for Identity Infrastructure

## Chapter overview

Identity runs on public-key cryptography: TLS handshakes that protect credentials and tokens in transit, certificates that identify services and devices, signatures on JWTs and SAML assertions, passkey attestations, CA hierarchies. A cryptographically relevant quantum computer — one large enough to run Shor's algorithm against the key sizes in use — would break RSA, elliptic-curve Diffie–Hellman and ECDSA. Nobody can say when, or whether, such a machine will exist. What is known is that recorded traffic can be decrypted later, that trust anchors live for decades, that standards and products for the replacements now exist, and that migrating an estate's cryptography takes years.

This chapter is the migration engineering. It sorts identity assets by what a quantum adversary could do to them and when it would matter; states precisely which post-quantum standards are final, which are published RFCs and which are still drafts; explains hybrid key agreement in TLS 1.3, post-quantum certificates and post-quantum JOSE/COSE at the byte level; measures what they cost in Lab 41 with real ML-KEM and ML-DSA; and sets Enterprise One's roadmap: transport first, then long-lived trust anchors, then token signing (ADR-020).

## Learning objectives

After studying this chapter you will be able to:

1. Distinguish harvest-now-decrypt-later from forge-later risk, and classify identity assets by each.
2. State the status, as of November 2026, of FIPS 203, 204, 205 and 206, SP 800-227, NIST IR 8547, RFC 10024, RFC 9881, RFC 9935, RFC 10073, RFC 9964 and the relevant Internet-Drafts.
3. Explain the X25519MLKEM768 hybrid key exchange byte layout and why a hybrid is secure if either component is.
4. Quantify the size impact of ML-DSA and ML-KEM on handshakes, certificate chains and tokens.
5. Build a cryptographic inventory and sequence the migration, with HSM, KMS, library and partner readiness as gates.
6. Make JWT, SAML, X.509 PKI, HSMs and FIDO authenticators crypto-agile, and detect fallback.

## 60A.1 Why

### 60A.1.1 The problem: two clocks

Quantum risk to identity runs on two clocks. The **confidentiality clock** starts now: an adversary who records today's TLS sessions can decrypt them once it can break their key agreement. Anything in those sessions that is still valuable then — customer records, long-lived refresh tokens, partner contracts, the passwords some users still send — is exposed. This is *harvest now, decrypt later*. The **authenticity clock** starts when the machine exists: a signature can be forged only after the attacker can compute the private key, and the forgery is useful only if relying parties still trust that key. Short-lived JWTs signed today are worthless to a future forger; a root CA certificate valid until 2045 is not.

### 60A.1.2 What came before, and its limits

**Algorithm migrations by deprecation deadline.** Previous transitions — away from MD5 and SHA-1 signatures, from 1024-bit RSA, from TLS 1.0 — took years to a decade, driven by deadlines and broken by long tails of devices and partners. *Limit:* each was a one-off scramble, because algorithms were hard-coded and nobody had an inventory.

**Crypto-agility as a slogan.** Protocols carried algorithm identifiers, but implementations, key stores, hardware and configuration did not change easily. *Limit:* agility existed in the specification, not in the estate.

**Waiting for certainty.** *Limit:* the confidentiality clock does not wait; trust anchors issued now outlive the uncertainty.

### 60A.1.3 Problems being solved

1. Protect recorded traffic against future decryption (transport first).
2. Prevent long-lived trust anchors from becoming forgeable within their lifetime.
3. Migrate token and assertion signing without breaking hundreds of relying parties.
4. Make algorithms configuration, with an inventory (AP-10), so this migration and the next are routine.
5. Meet policy deadlines (NIST IR 8547; CNSA 2.0 for national-security suppliers) with evidence.

## 60A.2 Foundations

### 60A.2.1 Where this sits

<!-- html-figure: ch60a-where -->
<!-- static-only -->
![Figure 60A.0 — Where post-quantum migration touches the enterprise identity platform (CD-8)](../../diagrams/canonical/CD-8.svg)

Highlighted in the interactive edition: API gateway (C-18); Access proxy (C-19); Service mesh (C-21); Workforce IdP (C-01); Customer IdP / AS (C-03); Federation broker (C-06); M2M auth server (C-07); SPIRE (C-22); HSM / KMS (C-26); Private PKI (C-25); cert-manager (C-28); Secrets mgmt (C-27); AWS IAM (C-10).
<!-- /static-only -->

*Figure 60A.0 — Where post-quantum migration touches the enterprise identity platform (CD-8).*

In canonical diagram CD-8, post-quantum migration touches three layers. **Enforcement and transport**: TLS at the API gateway C-18 and the access proxy C-19 at the internet edge (TB-0; Chapter 31) and mutual TLS in the mesh C-21 and to partners (TB-4, TB-7; AF-12, AF-13; Chapters 34, 36) carry key agreement — the harvest-now-decrypt-later exposure. **Custody**: the HSM/KMS C-26 must generate and use ML-DSA and ML-KEM keys; the private PKI C-25, cert-manager C-28 and SPIRE C-22 must issue post-quantum certificates (TB-9; Chapters 31, 32, 35). **Access**: the IdPs C-01, C-03, C-06 and C-07 sign tokens and assertions (AF-02, AF-04; Chapters 12, 12A) that relying parties must be able to verify; passkeys at C-08 depend on authenticators (Chapter 8). AWS IAM C-10 signs session credentials and, with KMS, offers ML-DSA signing to Enterprise One's own applications. What crosses each edge changes size and algorithm identifier: larger key shares in TLS handshakes, larger certificates in chains, larger signatures in JWTs and assertions.

### 60A.2.2 Before you read

- **Chapter 4A** — post-quantum primitives (ML-KEM, ML-DSA, SLH-DSA), KEMs and the transition timeline.
- **Chapter 31** — X.509, chains and TLS.
- **Chapter 12A** — JWS and algorithm handling.
- **Chapter 60** — key inventory and rotation.

### 60A.2.3 Key terms

| Term | Meaning |
|---|---|
| CRQC | Cryptographically relevant quantum computer: one able to break deployed public-key algorithms. |
| Harvest now, decrypt later (HNDL) | Recording encrypted traffic today to decrypt it once key agreement can be broken. |
| Forge later | Forging signatures once private keys can be computed; matters only while the key is still trusted. |
| ML-KEM | Module-Lattice-Based Key-Encapsulation Mechanism (FIPS 203). |
| ML-DSA | Module-Lattice-Based Digital Signature Algorithm (FIPS 204). |
| SLH-DSA | Stateless Hash-Based Digital Signature Algorithm (FIPS 205). |
| FN-DSA | FFT over NTRU-Lattice-Based Digital Signature Algorithm (planned FIPS 206). |
| PQ/T hybrid | A scheme combining a post-quantum and a traditional algorithm so that it remains secure if either is. |
| Composite signature | A single signature object combining ML-DSA with a traditional algorithm (RFC 10073 for X.509). |
| AKP | Algorithm Key Pair: the JOSE/COSE key type for ML-DSA keys (RFC 9964). |

*Table 60A.1 — Post-quantum terms.*

## 60A.3 Mental models

### 60A.3.1 Confidentiality has a past; signatures have a present

A key exchange recorded today can be attacked tomorrow; a signature can only be forged when the forger exists, and only matters while someone still trusts the key. That asymmetry orders the migration: key agreement first, long-lived signatures next, short-lived signatures last.

**Rule:** migrate what protects secrets with a long life first; migrate what signs short-lived objects last.
### 60A.3.2 Hybrid is insurance against two kinds of failure

ML-KEM is young; X25519 is old and well studied. A hybrid key exchange concatenates both shared secrets into the key schedule, so an attacker must break both — the classical part against today's cryptanalysis and implementation bugs, the post-quantum part against tomorrow's quantum computer.

**Rule:** deploy post-quantum key agreement as a hybrid until the post-quantum component has the classical one's track record.
### 60A.3.3 Bytes are the migration

The algorithms are fast; their outputs are large. An ML-DSA certificate chain is about twelve times the size of an ECDSA chain (Lab 41: 11,890 versus 962 bytes for leaf and issuing CA); an ML-DSA-65 access token is about thirteen times an ES256 token (4,677 versus 343 bytes). Everything that assumed small handshakes, headers and cookies breaks first.

**Rule:** plan the migration around sizes — handshakes, headers, cookies, certificate stores — not around CPU.
### 60A.3.4 Agility is configuration plus inventory

An estate is agile when algorithms are chosen by configuration (allow-lists per relying party, key types per CA profile, TLS groups per listener) and when someone knows where every key and algorithm is.

**Rule:** if changing an algorithm needs a code release, the system is not agile; if nobody can list the keys, the estate is not.
### 60A.3.5 Dates are policy, not physics

Nobody knows when a CRQC will exist. NIST's transition timeline and the NSA's CNSA 2.0 dates are policy decisions that organisations must meet regardless.

**Rule:** plan to policy deadlines and asset lifetimes, not to predictions of quantum hardware.
## 60A.4 Mechanics

### 60A.4.1 The standards, and their status

| Item | Status (as of 2026-11-24) | Use at Enterprise One |
|---|---|---|
| FIPS 203 ML-KEM | NIST Final, 13 Aug 2024 | Key agreement (hybrid in TLS) |
| FIPS 204 ML-DSA | NIST Final, 13 Aug 2024 | Signatures: certificates, tokens, code |
| FIPS 205 SLH-DSA | NIST Final, 13 Aug 2024 | Conservative option for roots and firmware |
| FIPS 206 FN-DSA | No draft published: NIST stated on 13 April 2026 that it had no concrete release date for the draft, and as of 24 November 2026 no initial public draft was found | Not used until final |
| SP 800-227 | NIST Final, 18 Sep 2025 — recommendations for KEMs, including hybrid combiners | Combiner and KEM usage guidance |
| HQC | Selected 11 Mar 2025 as an additional KEM; draft standard not yet public | Watch |
| NIST IR 8547 | Final, October 2026; quantum-vulnerable public-key algorithms deprecated after 2030, disallowed after 2035 (earlier federal deadlines in Section 60A.4.11) | Programme deadline |
| RFC 9954 | Hybrid key exchange in TLS 1.3 (framework), July 2026 | Background |
| RFC 10024 | Proposed Standard, Aug 2026: X25519MLKEM768, SecP256r1MLKEM768, SecP384r1MLKEM1024 for TLS 1.3 | Wave 1 |
| RFC 9881 | Proposed Standard, Oct 2025: ML-DSA algorithm identifiers in X.509 | Wave 2 |
| RFC 9935 | Proposed Standard, Mar 2026: ML-KEM algorithm identifiers in X.509 | KEM certificates (rare in identity) |
| RFC 10073 | Proposed Standard, Nov 2026: composite ML-DSA for X.509 | Wave 2 option |
| RFC 9964 | Proposed Standard, May 2026: ML-DSA for JOSE and COSE (AKP key type) | Wave 3 |
| draft-ietf-tls-mldsa-06 | Internet-Draft (WG), Sep 2026, intended Informational: ML-DSA signature schemes 0x0904–0x0906 for TLS 1.3 | Wave 2 (TLS authentication) |
| draft-ietf-jose-pq-composite-sigs-06 | Internet-Draft (WG), Oct 2026: composite ML-DSA with ECDSA or EdDSA for JOSE/COSE | Watch |
| draft-ietf-cose-pqc-kem-01 (replaces draft-ietf-jose-pqc-kem, last revision -06) | Internet-Draft (COSE WG), 23 Nov 2026: ML-KEM for COSE only; JOSE coverage dropped | Watch (encrypted tokens) |
| draft-ietf-lamps-fn-dsa-certificates | Internet-Draft (WG), May 2026 | Watch, after FIPS 206 |

*Table 60A.2 — Post-quantum standards relevant to identity, with status. RFC numbers and dates as verified in the research register (§2.19 and earlier rows); Internet-Drafts are work in progress.*

### 60A.4.2 Hybrid key agreement in TLS 1.3

RFC 10024 defines three hybrid groups for TLS 1.3. For **X25519MLKEM768** (NamedGroup 4588, `0x11EC`) the client's `key_share` is the ML-KEM-768 encapsulation key (1,184 bytes) followed by its X25519 share (32 bytes) — 1,216 bytes; the server's share is the ML-KEM ciphertext (1,088 bytes) followed by its X25519 share — 1,120 bytes; and the shared secret is the ML-KEM shared secret followed by the X25519 shared secret, 64 bytes, which enters the TLS 1.3 key schedule exactly where an (EC)DHE secret would. RFC 10024 notes that this order is reversed from RFC 9954's naming convention for historical reasons, and that in **SecP256r1MLKEM768** (4587, `0x11EB`) the ECDHE share and secret come first, for FIPS reasons.

*Listing 60A.1 — The server side of X25519MLKEM768: encapsulate to the client's ML-KEM key, compute X25519, and concatenate in RFC 10024 order (excerpt of `labs/lab-41-pqc/src/pqc.py`; Python 3.13, cryptography 50.0.1 with OpenSSL 4.0.2; teaching code — not a TLS stack).*

```python
def server_respond(client_wire: bytes) -> tuple[bytes, bytes]:
    """Server key_share: ML-KEM ciphertext (1088) || X25519 share (32); shared secret: ML-KEM ss || X25519 ss."""
    if len(client_wire) != 1216:
        raise ValueError("bad X25519MLKEM768 client share length")
    ek, xpub = client_wire[:1184], client_wire[1184:]
    ss_kem, ct = mlkem.MLKEM768PublicKey.from_public_bytes(ek).encapsulate()
    xs = x25519.X25519PrivateKey.generate()
    ss_x = xs.exchange(x25519.X25519PublicKey.from_public_bytes(xpub))
    return ct + xs.public_key().public_bytes_raw(), ss_kem + ss_x
```

Lab 41 checks the sizes (1,216; 1,120; 64), that the ML-KEM secret comes first, and that a tampered ciphertext gives a different secret (ML-KEM's implicit rejection) rather than an error an attacker could probe.

Deployment state matters as much as the RFC. OpenSSL 3.5 (April 2025) added ML-KEM, ML-DSA and SLH-DSA; pyca/cryptography 50.0.1 wheels bundle OpenSSL 4.0.2 with ML-KEM and ML-DSA, while the system OpenSSL 3.0.13 of Ubuntu 24.04, used by Python's `ssl` module, has neither — a realistic picture of an estate where libraries are ahead of operating systems. Lab 41 therefore models the handshake in Python, and its `make tls-hybrid` target runs a real X25519MLKEM768 handshake with OpenSSL 3.5 in a container.

### 60A.4.3 Post-quantum X.509 and TLS authentication

RFC 9881 defines the algorithm identifiers for ML-DSA in X.509 certificates and CRLs; Lab 41's chain shows them (`2.16.840.1.101.3.4.3.18` for ML-DSA-65 signatures, `…3.19` for ML-DSA-87). RFC 9935 does the same for ML-KEM public keys — certificates for KEM keys, which identity rarely needs. RFC 10073 defines composite ML-DSA, in which one certificate carries an ML-DSA and a traditional key and one signature combines both — a hybrid for signatures. For TLS authentication with ML-DSA certificates, draft-ietf-tls-mldsa defines signature schemes `mldsa44` (0x0904), `mldsa65` (0x0905) and `mldsa87` (0x0906); it is an Internet-Draft, so TLS server authentication with ML-DSA is not yet standardised.

Lab 41 issues a three-level chain — ML-DSA-87 root, ML-DSA-65 issuing CA, ML-DSA-44 workload leaf with a SPIFFE URI SAN — validates it, refuses the wrong anchor and a substituted intermediate, and measures it: 11,890 bytes for leaf plus issuing CA, against 962 bytes for the same chain in ECDSA P-256. Every full TLS handshake with mutual authentication carries two such chains.

| Object | Classical (ECDSA P-256 / X25519) | Post-quantum | Source |
|---|---|---|---|
| Signature | 64 bytes (raw r‖s) | ML-DSA-44 2,420; ML-DSA-65 3,309; ML-DSA-87 4,627 | FIPS 204; Lab 41 |
| Public key | 65 bytes (uncompressed point) | ML-DSA-44 1,312; -65 1,952; -87 2,592 | FIPS 204; Lab 41 |
| Key share (client / server) | 32 / 32 | X25519MLKEM768: 1,216 / 1,120 | RFC 10024; Lab 41 |
| Chain sent in TLS (leaf + issuing) | 962 bytes | 11,890 bytes | Lab 41 |
| Access token (same claims) | 343 bytes (ES256) | 4,677 bytes (ML-DSA-65) | Lab 41 |

*Table 60A.3 — Size impact on identity artefacts.*

### 60A.4.4 Post-quantum JOSE and COSE

RFC 9964 registers ML-DSA for JOSE and COSE: JOSE `alg` values `ML-DSA-44`, `ML-DSA-65` and `ML-DSA-87`; COSE algorithm values -48, -49 and -50; a new key type, AKP (Algorithm Key Pair; COSE key type 7), for which `alg` is required and the public key is `pub`; and the rule that the private key is the 32-byte seed. Lab 41 signs JWS access tokens with ML-DSA-65 and an AKP JWK, and its validator takes the algorithm from the key — which, in AKP, must declare it — and from a per-relying-party allow-list, never from the header (the lesson of Chapter 12A applied to new algorithms). Composite JOSE signatures (ML-DSA with ES256, ES384, Ed25519 or Ed448) are a working-group draft; ML-KEM for COSE encryption is a working-group draft. Enterprise One does not deploy either yet.

What a 4.7 kB access token means: HTTP header limits at proxies and servers (commonly configured in kilobytes), cookie limits (RFC 6265 asks browsers to support at least 4,096 bytes per cookie, so a JWT in a cookie no longer fits), token-in-URL patterns, and log volume. Enterprise One's BFF pattern (Chapter 46) keeps tokens out of browsers, and its opaque-token API classes (Table 45.5) keep them small on the wire; JWT access tokens to the mobile app are the class most affected.

### 60A.4.5 SAML and XML Signature

SAML assertions are signed with XML Signature algorithm URIs. As of 24 November 2026, no published OASIS or W3C specification or RFC assigning ML-DSA identifiers for XML Signature was found. The nearest is an individual Internet-Draft, draft-eastlake-rfc9231bis-xmlsec-uris-11 (19 November 2026), which proposes URIs such as `http://www.w3.org/2026/08/xmldsig-more#ml-dsa-65`; as an individual draft it has no formal standing and its identifiers may change. SAML's post-quantum path is therefore uncertain, which is one more reason for ADR-002's preference for OIDC and for Enterprise One's plan to move SAML relying parties to OIDC where they support it before Wave 3. For SaaS providers that remain SAML-only, the migration depends on the provider.

### 60A.4.6 HSM, KMS and library readiness

| Component | Readiness (November 2026) | Gate |
|---|---|---|
| AWS KMS | ML-DSA signing keys supported (announced June 2025) | Wave 2/3 signing keys in KMS available |
| On-premises HSMs (offline root, C-25) | Vendor firmware dependent; not yet confirmed for Enterprise One's models (open procurement item) | Wave 2 blocker until firmware certified |
| OpenSSL | 3.5 (April 2025) adds ML-KEM, ML-DSA, SLH-DSA | Edge and mesh TLS libraries upgraded |
| Java | JDK 24: ML-KEM (JEP 496) and ML-DSA (JEP 497) | Spring-based services |
| Python | pyca/cryptography with OpenSSL ≥ 3.5 / 4.x (Lab 41) | Tooling |
| SPIRE, cert-manager, Keycloak | Algorithm support per release; not yet tested by Enterprise One | Wave 2/3 integration tests |
| Browsers | Hybrid key agreement depends on browser versions; Enterprise One measures negotiated groups at C-18 | Wave 1 telemetry |
| FIDO authenticators | See Section 60A.4.7 | Not in scope before Wave 3 |

*Table 60A.4 — Readiness of Enterprise One's cryptographic dependencies.*

### 60A.4.7 FIDO and passkeys

WebAuthn negotiates algorithms by COSE algorithm identifier in `pubKeyCredParams`, and RFC 9964's COSE values give ML-DSA identifiers that a relying party could list. An individual Internet-Draft (draft-vitap-ml-dsa-webauthn) describes ML-DSA for WebAuthn. Authenticators must implement it in hardware. As of 24 November 2026, no generally available ML-DSA passkey authenticator was found; one security-key vendor opened a public beta of a post-quantum key with ML-DSA passkeys on 3 November 2026, stated to be for testing and evaluation, not production use. A passkey signature is verified once, at sign-in, so a recorded assertion is worth nothing later. The key pair is the risk: it lives for years, and anyone who holds its public key when a CRQC exists can derive the private key and sign in from then on. Public keys are not secret material — they travel in the registration response and sit in the relying party's credential store — so recorded registration traffic over classical TLS, or a breached credential database, would yield them. The controls that matter now are post-quantum key exchange on registration paths (Section 60A.4.2), protecting the credential store, and re-registering passkeys with ML-DSA once authenticators support it. Enterprise One's relying parties are configured to accept ML-DSA identifiers when authenticators appear (agility), and passkeys stay in the last wave.

### 60A.4.8 Cryptographic inventory

The inventory records, for every key and protocol endpoint: asset, use (key exchange or signature), algorithms, secrecy lifetime of protected data, trust lifetime of signed objects, dependencies (libraries, hardware, partners, vendors) and which dependencies do not yet support post-quantum algorithms. Lab 41 classifies the illustrative inventory of Enterprise One: key exchange protecting data with five or more years of secrecy is harvest-now-decrypt-later (Wave 1); signatures trusted for five or more years are long-lived trust anchors (Wave 2); short-lived signatures are forge-later with a short window (Wave 3); blockers are named — on-premises HSM firmware for the root, partners' TLS stacks for AF-13, vendors for C-01 and SaaS SAML.

### 60A.4.9 Migration sequencing

**Wave 1 — transport (now).** Hybrid X25519MLKEM768 at C-18 and C-19 for clients that offer it (hybrid-preferred), on the mesh and internal mTLS (hybrid-required once all workloads' libraries support it), and to partners as they upgrade. No certificate changes are needed: key agreement and authentication are independent in TLS 1.3.

**Wave 2 — long-lived trust anchors.** A new ML-DSA (or composite, RFC 10073) offline root and issuing CAs in a parallel hierarchy; agent code signing (C-35) with ML-DSA keys in AWS KMS; relying parties trust both hierarchies during transition. Gate: HSM firmware for the offline root.

**Wave 3 — short-lived signing.** IdP token signing (C-03, C-07; C-01 vendor-dependent) with ML-DSA under RFC 9964 once relying-party libraries accept AKP keys; SAML relying parties moved to OIDC or waiting on providers; SPIRE SVIDs with ML-DSA after the trust domain's CA moves.

### 60A.4.10 Interoperability and fallback detection

Hybrid deployment fails in two ways that look alike: a peer that does not support the group (ordinary fallback) and an attacker or middlebox that removes it (downgrade). TLS 1.3's transcript protection prevents an attacker from silently changing the negotiated group between compliant peers, but cannot help when a peer genuinely lacks support or a middlebox terminates TLS. Enterprise One therefore measures and enforces: C-18 logs the negotiated group per connection (Wave 1 telemetry); internal paths use a hybrid-required policy that fails closed (Lab 41 `test_downgrade_fails_closed_under_hybrid_policy`); partner connections are tracked per partner with a migration date.

### 60A.4.11 Policy timelines

NIST IR 8547 (final, October 2026) sets the US federal transition: quantum-vulnerable public-key algorithms deprecated after 2030 and disallowed after 2035. The final report also notes that these dates do not alter earlier deadlines for the most sensitive federal systems: Executive Order 14412 and OMB memorandum M-26-15 require post-quantum key establishment by 31 December 2030 and post-quantum digital signatures by 31 December 2031 for high-value assets and high-impact systems. The NSA's CNSA 2.0 FAQ (version 2.0, April 2024) states that NSA intends all national security systems to be quantum-resistant by 2035, consistent with NSM-10, with category timelines including: software and firmware signing — support and prefer by 2025, exclusively by 2030; web browsers, servers and cloud services — 2025 and 2033; traditional networking equipment — 2026 and 2030; operating systems — 2027 and 2033; niche equipment — 2030 and 2033; custom applications and legacy equipment updated or replaced by 2033. Enterprise One is not a national-security system, but its suppliers' roadmaps follow these dates, and its regulators reference NIST.

### 60A.4.12 Enterprise One's roadmap

| Year | Milestone |
|---|---|
| 2026 | Inventory complete (AP-10); Wave 1 at C-18/C-19 for capable clients; Lab 41 test PKI; ADR-020 |
| 2027 | Mesh and internal mTLS hybrid-required; partner hybrid for 50% of AF-13 traffic; HSM firmware procurement |
| 2028 | Parallel ML-DSA (or composite) hierarchy; agent code signing on ML-DSA; relying parties accept AKP keys |
| 2029–2030 | Token signing migration for C-03, C-07; SAML relying parties on OIDC or provider-migrated; classical-only key agreement removed internally |
| 2031–2035 | Classical signatures retired from trust anchors; meet IR 8547 disallowance |

*Table 60A.5 — Enterprise One's post-quantum roadmap (illustrative dates).*

## 60A.5 End-to-end flows

### 60A.5.1 The hybrid handshake, a downgrade, and harvest-now-decrypt-later

Figure 60A.1 is interactive in the HTML edition.

<!-- html-figure: ch60a-hybrid -->
<!-- static-only -->
*Figure 60A.1 — Hybrid key agreement in TLS 1.3: the handshake, a downgrade, and harvest-now-decrypt-later. Interactive in the HTML edition.*

| Step | Hybrid | Downgrade | Harvest now, decrypt later |
|---|---|---|---|
| 1 | Client share ek(1184) ‖ x25519(32), group 0x11EC | Client offers hybrid and X25519 | Classical handshake today |
| 2 | Server share ct(1088) ‖ x25519(32) | Middlebox drops large ClientHello or strips the group | Adversary stores ciphertext |
| 3 | Secret = ML-KEM ss ‖ X25519 ss | X25519 only | Hypothetical CRQC later |
| 4 | Recorded traffic stays confidential | Policy: preferred → log; required → abort | Stored sessions decrypted |
<!-- /static-only -->

### 60A.5.2 The inventory in waves

Figure 60A.2 shows Lab 41's classification of the illustrative inventory.

<!-- html-figure: ch60a-waves -->
<!-- static-only -->
*Figure 60A.2 — Enterprise One's cryptographic inventory, classified and placed in waves (Lab 41). Interactive in the HTML edition.*

| Asset | Risk and wave |
|---|---|
| Edge TLS (C-18) | HNDL: wave 1 |
| Mesh mTLS (C-21) | HNDL: wave 1 |
| Partner API mTLS (AF-13) | HNDL: wave 1, blocked by partner stacks |
| Offline root CA (C-25) | Trust anchor: wave 2, blocked by HSM firmware |
| SPIRE CA (C-22) | Short-lived: wave 3 |
| Workforce IdP signing (C-01) | Wave 3, vendor-dependent |
| Customer AS signing (C-03) | Wave 3, RP libraries |
| SAML to SaaS (AF-02) | Wave 3, SaaS-dependent |
| Customer passkeys (C-08) | Wave 3, authenticator-dependent |
| Agent code signing | Trust anchor: wave 2 (AWS KMS ML-DSA) |
<!-- /static-only -->

### 60A.5.3 Wave 1 at the edge, and a first post-quantum chain: a complete walkthrough

This walkthrough takes the customer mobile app's sign-in and API path (AF-04; FS-04, owner Chapter 14) through Wave 1, and the payments service's workload certificate through Wave 2's test PKI.

1. **Inventory entry (AP-10).** The inventory lists C-18's public listener: key exchange X25519 (ECDHE), certificate ECDSA P-256, protects access tokens, refresh tokens and customer account data whose secrecy lifetime is longer than five years → harvest-now-decrypt-later, Wave 1.
2. **Library readiness (C-18).** The Envoy-based gateway is upgraded to a build whose TLS library supports X25519MLKEM768; the listener's group preference becomes `X25519MLKEM768, X25519`; certificates are unchanged.
3. **Canary and measurement.** 1% of traffic goes to the canary. C-18 logs the negotiated group per connection: about the share of clients whose platforms offer the hybrid group negotiate it; the rest negotiate X25519. Handshake size grows by about 2.3 kB (client 1,216 versus 32 bytes of key share; server 1,120 versus 32); latency at p99 is unchanged within noise (illustrative).
4. **Mobile app (AF-04).** The app's networking stack offers the hybrid group on platform versions that support it; its sign-in (code flow with PKCE and PAR at C-03) and DPoP-bound API calls (Chapter 14) now run over hybrid-protected sessions. Nothing in OAuth, OIDC or DPoP changes: they ride above TLS.
5. **Internal paths (C-21).** Mesh workloads are rebuilt with the upgraded TLS library; once telemetry shows 100% hybrid for a namespace, its policy changes to hybrid-required (fail closed).
6. **Partner exception (AF-13).** Three partners' TLS stacks cannot negotiate the hybrid group; their connections stay classical, are listed in the partner register with a migration date, and are excluded from the hybrid-required policy by explicit configuration.
7. **Wave 2 rehearsal: test PKI (Lab 41).** The PKI team builds an ML-DSA-87 test root, an ML-DSA-65 issuing CA and an ML-DSA-44 leaf for `spiffe://prod.enterprise-one.example/ns/payments/sa/payments-api`, validates the chain and measures it (11,890 bytes for leaf plus issuing CA). The result feeds the decision between pure ML-DSA and composite certificates for the production hierarchy and the HSM procurement requirement.
8. **Wave 3 rehearsal: tokens.** The CIAM team signs test access tokens with ML-DSA-65 (4,677 bytes) and finds which relying parties fail: two internal services that store the access token in a cookie and one proxy with a header limit. They become pre-requisites for Wave 3.
9. **Final state.** Customer and internal traffic is protected against harvest-now-decrypt-later where clients support it; every exception is named; the PKI and token waves have measured constraints instead of assumptions.

**Failure branch — the middlebox.** After the gateway change, a corporate customer reports that the app fails behind their network. Their TLS-inspecting proxy cannot handle the larger ClientHello and drops the connection instead of negotiating X25519. Because the public listener is hybrid-*preferred*, the fix is on the client side: the app retries with classical key agreement after a failure on a fresh connection, and logs the event. Had the app been configured hybrid-required for public paths, those customers would have been locked out; this is why Enterprise One requires hybrid only on paths it controls end to end.

**Failure branch — a premature token migration.** A team enables ML-DSA signing for an internal API's tokens before Wave 3. A legacy single-page application that stored the token in a cookie breaks: the token exceeds 4,096 bytes, the per-cookie minimum RFC 6265 asks browsers to support and, in practice, the limit many enforce. The BFF pattern (Chapter 46) would have avoided it; the change is rolled back, and the application is added to the Wave 3 prerequisites.

## 60A.6 Failure modes

### 60A.6.1 Operational failure modes

| Failure | Cause | Consequence | Mitigation |
|---|---|---|---|
| Large ClientHello dropped | Middleboxes, old load balancers | Connection failures | Hybrid-preferred on public paths; telemetry; vendor upgrades |
| Header or cookie overflow | ML-DSA tokens | Requests rejected | BFF; opaque tokens; raise limits deliberately |
| Chain too large for constrained clients | ML-DSA chains | Handshake failures on devices | Composite or classical chains for constrained segments; shorter chains |
| HSM lacks algorithm | Firmware | Wave 2 blocked | Procurement gate; parallel hierarchy in KMS for non-root use |
| Library mismatch | Some services on old TLS libraries | Hybrid-required breaks calls | Measure per namespace before enforcing |
| Draft change | Implementations of drafts change | Interop breaks | Deploy RFCs; test drafts only in labs |
| Side-channel or implementation bug | New code | Key leakage | Hybrid (classical still protects); validated modules |

*Table 60A.6 — Post-quantum migration failure modes.*

### 60A.6.2 Common mistakes

- **Starting with token signing.** It is the least urgent and the most disruptive.
- **Deploying pure ML-KEM where hybrid is available.** It removes the insurance of the classical component.
- **Implementing Internet-Drafts in production.** Codepoints and formats can change.
- **Measuring CPU instead of bytes.**
- **No inventory.** The migration cannot be planned without it.

## 60A.7 Trade-offs

### 60A.7.1 Decisions

| Decision | Options | Enterprise One's choice | Cost |
|---|---|---|---|
| Key agreement | Classical; hybrid; pure ML-KEM | Hybrid X25519MLKEM768 (RFC 10024) | Larger handshakes |
| Certificate signatures | ML-DSA; composite (RFC 10073); SLH-DSA | Composite or ML-DSA for the new hierarchy (decided at Wave 2 after HSM evaluation); SLH-DSA considered for the offline root | Size; HSM support |
| ML-DSA level | 44, 65, 87 | 87 root, 65 issuing, 44 leaves (Lab 41) | Larger roots, smaller leaves |
| Token signing | Wait; ML-DSA now; composite JOSE | Wait for Wave 3 with agile configuration | Forge-later window accepted for short-lived tokens |
| FN-DSA | Adopt early; wait | Wait for final FIPS 206 | None now |

*Table 60A.7 — Post-quantum decisions (ADR-020).*

### 60A.7.2 Comparison with alternatives

Pure post-quantum deployments remove the classical component and its future obsolescence but put all trust in younger algorithms and implementations. Composite signatures keep both and double the verification and size; separate parallel hierarchies keep each simple but require relying parties to trust two. SLH-DSA rests only on hash functions — the most conservative assumption — at the cost of much larger, slower signatures, which suits rarely used roots and firmware, not high-volume tokens.

### 60A.7.3 When not to use it

- **ML-DSA for short-lived access tokens today.** The forge-later window of a five-minute token is minutes; the size cost is immediate. Use agile configuration and wait for Wave 3.
- **Hybrid-required on public internet paths.** Clients and middleboxes you do not control will fail; prefer hybrid, measure, and require it only end to end.
- **FN-DSA before FIPS 206 is final.** No final standard, and its signing is harder to implement safely; use ML-DSA.
- **SLH-DSA for high-volume signing.** Its signatures are large and slow to produce; keep it for roots and firmware.
- **Building your own hybrid combiner or KEM integration.** Use the RFC 10024 groups in a maintained TLS library; Lab 41's combiner is a teaching model.

## 60A.8 Production reality

### 60A.8.1 Programme

A cryptography programme owner (in the identity platform's custody team, Chapter 57) maintains the inventory, the roadmap and the exceptions register; each wave has an owner, gates and telemetry. Procurement includes post-quantum requirements: HSMs (ML-DSA and ML-KEM in certified firmware), load balancers and proxies (hybrid groups, larger ClientHello), IdP vendors (ML-DSA token signing roadmap), and partners (contractual migration dates for AF-13).

### 60A.8.2 Telemetry

C-18, C-19 and mesh proxies report negotiated groups and signature algorithms to C-38; dashboards show the share of hybrid sessions per path, partner and client platform. Certificate inventories report algorithms per CA. Token signing keys report algorithm per issuer.

### 60A.8.3 Testing

Lab 41-style tests in CI for every component that parses or produces certificates and tokens: accept ML-DSA where configured, refuse it where not, never take the algorithm from untrusted headers, handle the sizes. Interoperability testing with partners before each wave's enforcement.

## 60A.9 Security

| Category | Content |
|---|---|
| Assets | Recorded traffic; trust anchors; signing keys; the inventory |
| Threat actors | Nation-state adversaries recording traffic for future decryption; future forgers; ordinary attackers exploiting new implementation bugs or downgrades |
| Entry points | Network paths (recording); classical-only connections; immature implementations; misconfigured algorithm allow-lists |
| Trust boundaries | TB-0 (edge); TB-4 (mesh); TB-7 (partners); TB-9 (custody) |
| Attack scenarios | Harvest-now-decrypt-later of classical sessions (Information disclosure); downgrade via middlebox or misconfiguration (Tampering); forged signatures under long-lived classical anchors after a CRQC (Spoofing); implementation flaws in new algorithms (any) |
| Preventive controls | Hybrid key agreement; hybrid-required internally; parallel PQ hierarchy; validated libraries; allow-lists from configuration |
| Detective controls | Negotiated-group telemetry; inventory drift; certificate and key algorithm reports |
| Recovery | Crypto-agile configuration to switch algorithms; parallel hierarchies to drop one; Chapter 56 for compromised keys |

*Table 60A.8 — Post-quantum threat model.*

## 60A.10 Practice

### 60A.10.1 Practical implementation: Lab 41

Lab 41 (`labs/lab-41-pqc/`) uses real ML-KEM-768 and ML-DSA from pyca/cryptography 50.0.1 (OpenSSL 4.0.2). Its 12 tests cover the RFC 10024 key-share layout and combiner, downgrade policy, an ML-DSA X.509 chain with RFC 9881 identifiers and its size, RFC 9964 ML-DSA JWS with an algorithm allow-list, and inventory classification with blockers. `make pki` writes the test chain's certificates (no private keys) to `.generated/`. Deviation (recorded): no TLS handshake (system OpenSSL 3.0.13 lacks ML-KEM); no composite certificates (not supported by the library).

### 60A.10.2 Exercises

1. Add SecP256r1MLKEM768 to Lab 41 with RFC 10024's order (ECDHE first) and a test that would catch the order being swapped.
2. Extend `classify()` with a "secrecy years" estimate for refresh tokens of 30, 90 and 365 days. Does any token class move into Wave 1's urgency?
3. Write the relying-party configuration (algorithm allow-lists per issuer) that lets C-03 move to ML-DSA-65 one API class at a time.
4. Propose the production root: pure ML-DSA-87, composite ML-DSA with ECDSA (RFC 10073), or SLH-DSA. Argue from Table 60A.3 sizes, HSM readiness and the root's lifetime.

### 60A.10.3 Investigation: a hybrid handshake trace

This investigation is a trace you capture yourself, not a reported incident. With an OpenSSL 3.5 or later client (`openssl s_client -connect <host>:443 -groups X25519MLKEM768 -trace`; `-trace` needs an OpenSSL build with SSL tracing enabled — otherwise use `-msg` or a packet capture in Wireshark), capture a TLS 1.3 handshake to a public service that supports the group, or run a local `openssl s_server` with the same option. In the trace: (a) find the `key_share` extension and confirm the 1,216-byte client share and 1,120-byte server share of RFC 10024; (b) find the supported groups list and the negotiated group codepoint (`0x11EC`); (c) repeat with `-groups X25519` and compare the ClientHello size; (d) explain what a recording adversary gains in each case. Record your own measurements; do not rely on figures from this chapter.

### 60A.10.4 Architecture challenge

The partner network (AF-13) has 500 partners with heterogeneous TLS stacks; 40 terminate TLS on appliances their vendors will not update before 2029. Design Enterprise One's policy: what is required, what is preferred, which data may flow over classical-only partner connections, how you detect downgrade, and what the contract says. Record it as an amendment to ADR-020.

### 60A.10.5 Review questions

1. Why is key agreement migrated before short-lived signatures?
2. Give the byte layout and secret order of X25519MLKEM768, and how SecP256r1MLKEM768 differs.
3. Which of FIPS 203, 204, 205 and 206 are final, and what is the status of the fourth?
4. What does RFC 9964 define, and why must an AKP key declare its algorithm?
5. Name three places where ML-DSA's sizes break existing assumptions.
6. What are the CNSA 2.0 dates for web browsers, servers and cloud services?

## Key takeaways

- Two clocks: confidentiality is at risk now (harvest-now-decrypt-later); signatures only while trusted.
- Sequence: hybrid key agreement first, long-lived trust anchors next, short-lived token signing last (ADR-020).
- FIPS 203–205 are final; as of 24 November 2026 no public draft of FIPS 206 was found; RFC 10024, 9881, 9935, 10073 and 9964 are published; JOSE composite, TLS ML-DSA and COSE KEM are drafts.
- Bytes are the migration: chains ~12×, tokens ~13× larger.
- Agility is configuration plus inventory; measure negotiated algorithms and fail closed only where you control both ends.

## Further reading

- NIST, FIPS 203, 204, 205 (13 August 2024) and SP 800-227 (18 September 2025).
- RFC 10024 — hybrid key agreement for TLS 1.3; RFC 9964 — ML-DSA for JOSE and COSE.
- NSA, "The Commercial National Security Algorithm Suite 2.0 and Quantum Computing FAQ" (version 2.0, April 2024).
- Chapter 4A for the algorithms; Chapter 63 for the longer-term outlook.

## Official references

- NIST FIPS 203, 204, 205 — https://csrc.nist.gov/pubs/fips/203/final, …/204/final, …/205/final.
- NIST SP 800-227 — https://csrc.nist.gov/pubs/sp/800/227/final.
- NIST IR 8547, "Transition to Post-Quantum Cryptography Standards" (final, October 2026) — https://nvlpubs.nist.gov/nistpubs/ir/2026/NIST.IR.8547.pdf (accessed 2026-11-24).
- NIST PQC forum, "FIPS 206 Status Update" thread (latest reply 13 April 2026) — https://groups.google.com/a/list.nist.gov/g/pqc-forum/c/1HXzjlMUU6Y (accessed 2026-11-24).
- RFC 10024, RFC 9954, RFC 9881, RFC 9935, RFC 10073, RFC 9964 — https://www.rfc-editor.org/.
- draft-ietf-tls-mldsa-06; draft-ietf-jose-pq-composite-sigs-06; draft-ietf-cose-pqc-kem-01; draft-ietf-lamps-fn-dsa-certificates; draft-eastlake-rfc9231bis-xmlsec-uris-11 (individual); draft-vitap-ml-dsa-webauthn (individual) — https://datatracker.ietf.org/ (Internet-Drafts, work in progress; accessed 2026-11-24).
- NSA, CNSA 2.0 FAQ v2.0 — https://media.defense.gov/2022/Sep/07/2003071836/-1/-1/1/CSI_CNSA_2.0_FAQ_.PDF (accessed 2026-11-24).
- AWS, "AWS KMS adds support for post-quantum ML-DSA digital signatures" (June 2025) — https://aws.amazon.com/about-aws/whats-new/2025/06/aws-kms-post-quantum-ml-dsa-digital-signatures (accessed 2026-11-24).
- OpenSSL 3.5 release notes — https://openssl-library.org/news/openssl-3.5-notes (accessed 2026-11-24).
- RFC 6265 (HTTP State Management Mechanism, Proposed Standard) §6.1 — "At least 4096 bytes per cookie" — https://www.rfc-editor.org/rfc/rfc6265 (accessed 2026-11-24).
