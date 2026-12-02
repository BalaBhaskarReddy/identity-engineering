---
chapter: "4A"
title: "Cryptographic Foundations for Identity Engineering"
part: "I"
status: COMPLETE
version: 0.4.2
standards_checked: 2026-11-12
depth: Full
omitted_template_sections:
  - "10 Detailed message exchanges: message formats belong to the protocol chapters (12, 12A, 13–16, 31); this chapter covers the primitives they use"
enterprise_one_elements: [C-01, C-03, C-07, C-22, C-25, C-26, AP-04, AP-09, AZ-13, TB-2W, TB-2C, TB-7, TB-9, C-08, C-18, C-21, C-27, TB-3]
labs: ["37"]
code: [labs/lab-37-crypto-workbench/python/workbench.py, labs/lab-37-crypto-workbench/python/teaching_ecdsa.py, labs/lab-37-crypto-workbench/python/teaching_sha256.py, labs/lab-37-crypto-workbench/python/teaching_mt.py, labs/lab-37-crypto-workbench/java/CryptoWorkbench.java]
independent_review: "passed 2026-11-21 (delta review of the ten-part restructure)"
structure: ten-part
editorial_rules: 2026-11-23
revision_note: "0.4.0 retrofits the editorial rules of 2026-11-23 (Section 4A.2.1 Where this sits with Figure 4A.0 (CD-1); new Section 4A.5.3 walkthrough of one signed token from key custody to verification with rotation-failure and algorithm-confusion branches; Section 4A.7.4 When not to use it; Foundations subsections renumbered; 0.3.1 archived in archive/ch04a-v0.3.1-rules/)"
---

# Chapter 4A — Cryptographic Foundations for Identity Engineering

## Chapter overview

Almost every control in this book ends in a cryptographic operation. A passkey is a key pair and a signature. An ID token is a signed JSON object. A session cookie is a MAC or an authenticated ciphertext. Mutual TLS is a handshake built from key agreement and signatures. A SPIFFE identity is a certificate or a signed token. When identity systems fail, the cryptography itself is rarely broken; it is **misused** — the wrong primitive, a repeated nonce, a predictable token, a verifier that lets the message choose its own algorithm, a key that outlives its purpose or lives in the wrong place.

This chapter gives identity engineers the working knowledge they need to make and review those decisions. It is not a cryptography textbook: it explains what each primitive **provides and does not provide**, what an identity system uses it for, which standards define it, and how it is misused. It then covers the life of keys — generation, protection, rotation, revocation — and the questions of algorithm identifiers, negotiation and agility that determine whether a system can move to new algorithms. It closes with an introduction to the post-quantum threat model; the migration itself is Chapter 60A.

Lab 37 is a workbench of fifteen Python experiments and eight Java checks. Each is labelled for what it shows: some *demonstrate failures* — a forged MAC, a predicted token, a recovered private key, an edited ciphertext, a man in the middle — in a safe, self-contained form against locally generated keys; others only *show correct practice*. The demonstrations matter because seeing a misuse fail is the fastest way to recognize it in a design review.

## Learning objectives

After studying this chapter you will be able to:

1. State the security goals — confidentiality, integrity, authenticity, non-repudiation — and identify which primitive provides each, and which does not.
2. Explain randomness, hash functions, MACs, authenticated encryption, key derivation, signatures, key agreement and key encapsulation at the level needed to choose and review them.
3. Say precisely what a digital signature proves and what a relying party must still check.
4. Describe how public keys are validated and anchored, how keys are generated and protected, and how they are rotated and revoked.
5. Explain algorithm identifiers, negotiation and cryptographic agility, and why a verifier must not let the message choose its algorithm.
6. Explain the post-quantum threat to identity systems and the current NIST and IETF standards for it.
7. Recognize the common cryptographic misuse patterns in identity systems and demonstrate several of them (Lab 37).

## 4A.1 Why

### 4A.1.1 Historical background

Identity systems have always borrowed their cryptography from elsewhere, and their history is partly a history of that borrowing going wrong.

**Symmetric beginnings.** Kerberos (Chapter 1) was built entirely on symmetric cryptography: every principal shared a long-term key with the key distribution center, and tickets were encrypted under service keys. The model is efficient but places every key in one place, which is why the KDC's own key (the `krbtgt` key in Active Directory) remains one of the most valuable secrets in an enterprise (Chapter 18).

**Public-key cryptography.** Diffie and Hellman's 1976 paper introduced public-key key agreement; RSA followed in 1977. Public-key cryptography made it possible for a party to *verify* without being able to *sign* — the property that federation depends on. Every SAML assertion, OIDC ID token and X.509 certificate relies on it.

**Misuse in the wild.** Many of the failures this chapter teaches have names. Bleichenbacher's 1998 attack showed that error messages from RSA PKCS #1 v1.5 decryption could be used as an oracle to decrypt messages. In 2010 researchers demonstrated that a games console's firmware-signing key could be recovered because its ECDSA implementation reused the same per-signature nonce. In 2015 several JSON Web Token (JWT) libraries were found to accept tokens whose header said `alg: none`, or to verify an HMAC using an RSA public key as the secret, because they took the algorithm from the token. In 2017 a practical SHA-1 collision was published. In April 2022, CVE-2022-21449 ("psychic signatures") showed that Java 15 to 18 accepted ECDSA signatures with both values set to zero for any message and key — breaking JWT, SAML and WebAuthn verification in affected runtimes until the April 2022 Critical Patch Update.

**Standards for the next transition.** In August 2024 NIST published its first post-quantum standards: FIPS 203 (ML-KEM), FIPS 204 (ML-DSA) and FIPS 205 (SLH-DSA). In March 2025 NIST selected HQC as a second key-encapsulation algorithm based on different mathematics, with a draft standard planned and a final standard expected in 2027 [NIST-HQC-2025]. SP 800-227, *Recommendations for Key-Encapsulation Mechanisms*, was published in September 2025 [NIST-SP-800-227], and NIST IR 8547, the transition timeline for quantum-vulnerable algorithms, was finalized in October 2026 [NIST-IR-8547]. The IETF has followed with identifiers and protocol integrations — ML-DSA in X.509 (RFC 9881), ML-KEM in X.509 (RFC 9935), ML-DSA for JOSE and COSE (RFC 9964, May 2026) and hybrid key agreement for TLS 1.3 (RFC 10024, August 2026). FIPS 206 (FN-DSA, based on Falcon) had no published public draft at the time of writing.

### 4A.1.2 Problems being solved

- **Primitives are chosen by name, not by property.** Teams "add encryption" where they needed authenticity, or "sign" where they needed confidentiality, because the difference between the primitives is not visible in the API names.
- **Misuse is easy and silent.** A repeated nonce, a predictable token or an unchecked algorithm produces systems that work perfectly in testing and fail only under attack.
- **Keys outlive their design.** Signing keys are created once, copied into configuration and never rotated, so rotation — when it is finally needed during an incident — has never been rehearsed.
- **Algorithms cannot be changed.** Algorithm names are hard-coded in clients, schemas and databases, so a deprecated algorithm stays in use for years after it should have been replaced. The post-quantum transition will test every identity system on exactly this point.

## 4A.2 Foundations

### 4A.2.1 Where this sits

<!-- html-figure: ch04a-where -->
<!-- static-only -->
![Figure 4A.0 — Where cryptographic keys and trust anchors sit in the Enterprise One ecosystem (CD-1)](../../diagrams/canonical/CD-1.svg)

Highlighted in the interactive edition: HSM / KMS (C-26); Private PKI (C-25); SPIRE (C-22); Workforce IdP (C-01); Customer IdP / AS (C-03); MFA and passkeys (C-08); Secrets mgmt (C-27); API gateway (C-18); Service mesh (C-21).
<!-- /static-only -->

*Figure 4A.0 — Where cryptographic keys and trust anchors sit in the Enterprise One ecosystem (CD-1).*

Figure 4A.0 highlights where Enterprise One's keys live and where they are used. Key custody is the HSM/KMS layer C-26 behind trust boundary TB-9 (Chapter 35), which holds the offline root of the private PKI C-25 (Chapter 31); C-25 anchors the X.509-SVIDs that SPIRE C-22 issues to workloads (Chapter 32) and the service mesh C-21 verifies on every call (Chapter 36). Token-signing keys belong to the issuers: the workforce IdP C-01 (vendor-held) and the customer IdP C-03 (self-operated, with a recorded custody exception), whose public keys reach relying parties as JWKS documents and are checked by the API gateway C-18 and every resource server across TB-3 (Chapters 12A, 16). Authenticator keys are the users' own: passkeys registered with MFA and passkey services C-08 never leave the user's authenticator (Chapter 8). Secrets management C-27 holds the remaining symmetric secrets — client secrets, cookie and session keys (Chapter 35). Every later chapter's signature, MAC, certificate or encrypted cookie uses a primitive defined here; this chapter says which primitive, with which parameters, and how the key behind it is bound to an identity.

### 4A.2.2 Before you read

- **Chapter 2** — what a signature can and cannot prove about accountability.
- Basic familiarity with what encryption and hashing are for; no mathematics beyond that is assumed. Lab 37 lets you run every primitive.

### 4A.2.3 Key terms

*Table 4A.1 — Core terms*

| Term | Meaning in this book |
|---|---|
| Security strength | The approximate work, in bits, to break an algorithm with a given key size: 128 bits means about 2^128 operations. NIST SP 800-57 Part 1 maps algorithms and key sizes to strengths |
| Nonce | A value that must not repeat for a given key (number used once). Some algorithms also need it to be unpredictable |
| Key pair | A private key, kept secret, and its public key, which can be shared |
| Trust anchor | A public key or certificate accepted without further validation, from which trust in other keys is derived |
| Cryptoperiod | The time span during which a key is authorized for use (SP 800-57 Part 1) |
| Key encapsulation mechanism (KEM) | Algorithms (key generation, encapsulation, decapsulation) by which a sender produces a shared secret and a ciphertext that only the holder of the private key can turn into the same secret |
| AEAD | Authenticated encryption with associated data: encryption that also authenticates the ciphertext and additional, unencrypted context |
| Domain separation | Ensuring that a key or output produced for one purpose cannot be used for another, for example by binding a purpose label into key derivation |
| Cryptographic agility | The ability to change algorithms and keys without redesigning the system |
| Hybrid | A scheme that combines a traditional and a post-quantum algorithm, designed so that an attacker must break both (RFC 9794 terminology); the guarantee depends on how the outputs are combined |

## 4A.3 Mental models

### 4A.3.1 Cryptography moves trust, it does not create it

A signature transfers trust from a key to a message; encryption transfers confidentiality from a key to data. Everything rests on who controls the key.

**Rule:** for every cryptographic control, ask first where the key lives and who can use it.

### 4A.3.2 Algorithms are rarely the weak point; usage is

Identity breaches involving cryptography almost always come from misuse — accepting `alg: none`, reusing nonces, trusting the key in the message, never rotating — not from broken primitives.

**Rule:** pin algorithms to keys, use maintained libraries, and test the misuse cases (Lab 37).

### 4A.3.3 Every key has a lifecycle

Generation, storage, use, rotation, revocation and destruction must each be designed; a key without a rotation plan is a future outage or breach.

**Rule:** no key goes into production without its rotation and emergency-revocation procedure written down.

The security goals and the limits of signatures below are the two models every later chapter relies on.

### 4A.3.4 Security goals

**Confidentiality** means only intended parties can read data. **Integrity** means any change is detected — including deliberate change, which requires that the check value itself cannot be replaced: a digest stored beside the data can simply be recomputed by whoever changes it. **Authenticity** means the data came from whom it claims to come from — and identity engineers must distinguish two kinds. With a *shared key* (a MAC or AEAD), any holder of the key could have produced the data, so authenticity holds only between the key holders. With a *private key* (a signature), anyone with the public key can verify that the holder of the private key produced it, which is what lets a relying party trust an identity provider it shares no secret with.

**Non-repudiation** is often attributed to signatures, but a signature provides only the technical half: evidence that a particular private key signed particular bytes. Whether a *person or organization* can be held to that act depends on who controlled the key — whether it was generated and kept in hardware, whether others could use it, how it was bound to the signer, and what policy governed it. An HSM-held key that an entire operations team can invoke supports little non-repudiation; a passkey on a user's own device supports more. Three further facts matter. A signature shows that signing happened *at some time*; showing that it happened before a key was revoked or compromised needs trusted time-stamping or a protected audit record. A WebAuthn assertion commits to a payment only if the relying party derives the challenge from the transaction details and requires user verification — a security key has no display, so "what the user saw" is the relying party's own interface (Chapters 8 and 15). And evidence kept for years outlives the post-quantum timeline in Section 4A.9.2: an approval signed with a quantum-vulnerable algorithm and retained into the late 2030s may need re-protecting (Chapter 60A). Enterprise One's payment approvals (AZ-13: AAL3 at or above an illustrative 25,000 EUR; Chapter 2) therefore rely on hardware-bound keys, transaction-bound challenges and time-stamped audit evidence around the signature, not on the signature alone.

Interactive Figure 4A.1 maps the goals to the primitives that provide them, and records for each primitive what it does *not* provide.

<!-- html-figure: ch04a-goals -->
<!-- static-only -->
*Figure 4A.1 — Security goals and the primitives that provide them. Interactive in the HTML edition.*

| Primitive | Examples | Provides | Does not provide | Identity uses | Lab 37 (failure demonstrated / practice shown) |
|---|---|---|---|---|---|
| Random bit generator | OS cryptographically secure generator (CSPRNG); SP 800-90A/B/C constructions | Unpredictability | Gives no protection by itself; a predictable generator undermines every key, nonce and token derived from it | Session identifiers, authorization codes, PKCE verifiers, reset tokens, nonces, key generation | E04 (failure) |
| Hash function | SHA-256, SHA-384, SHA3-256 | Integrity — only when the digest itself is protected — signed, MACed or obtained over an authenticated channel | No key, so no authenticity: anyone who changes the data can recompute the digest. H(secret ‖ message) is not a MAC (SHA-256 and SHA-512 allow length extension; use HMAC or KMAC regardless) | PKCE S256 challenge, certificate and JWK thumbprints, `at_hash` inside a signed ID token, audit-log chaining | E02 (failure); E01 (practice) |
| Message authentication code | HMAC-SHA-256, KMAC (SHA-3-based) | Integrity; Authenticity between parties sharing a key | Cannot convince a third party: every key holder could have produced the tag. No confidentiality | Signed session cookies, HS256 tokens inside one service, webhook signatures, TOTP (HMAC-based) | E02 (HMAC resists the extension); E03, J06 (practice: constant-time API, timing not measured) |
| Authenticated encryption (AEAD) | AES-GCM, ChaCha20-Poly1305 | Confidentiality; Integrity; Authenticity between parties sharing a key | Fails badly if a nonce repeats under one key; does not hide message length; key holders can forge | Encrypted cookies and refresh tokens, JWE content encryption, TLS record protection, secrets at rest | E06, E14 (failure); E05, J05 (practice) |
| Key derivation function | HKDF; password-based: Argon2id, PBKDF2 | Unpredictability — derived keys are as unpredictable as the input secret | Cannot add entropy: a weak input stays weak (password KDFs only slow guessing down) | Per-purpose keys from one secret, TLS key schedule, password storage (Chapter 6) | E07 (practice) |
| Digital signature | ECDSA, EdDSA, RSA-PSS, ML-DSA | Integrity; Authenticity verifiable by anyone | Does not prove freshness, audience, intent or who presents the signed data; no confidentiality | ID tokens and JWT access tokens, SAML assertions, WebAuthn assertions, certificates, code and policy-bundle signing | E08, E09, E10, E13, J04 (failure); E12, J01–J03 (practice) |
| Key agreement and key encapsulation | ECDH, X25519, ML-KEM, DHKEM | Key establishment | Does not authenticate the peer by itself: combine with signatures or certificates, or a man in the middle agrees keys with both sides | TLS 1.3 handshakes (hybrid X25519MLKEM768 in RFC 10024), JWE key agreement, hybrid public-key encryption (HPKE) | E15 (failure); E11, J07, J08 (practice) |
<!-- /static-only -->

**Rule:** name the security goal a control must provide before choosing the primitive, and remember what each primitive does not provide.

### 4A.3.5 What a digital signature proves

A valid signature proves that **the holder of a specific private key signed these exact bytes** at some time. It does not prove:

- **freshness** — the same signed bytes verify tomorrow (Lab 37 E08 replays a signed assertion; the other items below are not demonstrated in the lab);
- **audience** — the bytes say who they are for only if the relying party checks the audience claim;
- **who presents them** — a bearer token is equally valid in an attacker's hands, unless it is sender-constrained (DPoP or mTLS, Chapter 14);
- **intent** — the signer may not have understood what they signed, which is why WebAuthn signs over data that includes the relying party's identity and why transaction approvals bind the challenge to, and display, what is being approved (Chapters 8, 15 and 20);
- **that the key still belongs to the signer** — the key may have been rotated, revoked or stolen.

Every protocol in this book therefore surrounds the signature with checks a relying party must make: issuer, audience, expiry and not-before, nonce or token identifier, and binding to the presenter. Chapter 12A lists them for JWTs, Chapter 12 for SAML and Chapter 8 for WebAuthn.

**Rule:** a valid signature is evidence about bytes and a key, nothing more; freshness, audience, presenter and intent come from the checks around it.

## 4A.4 Mechanics

### 4A.4.1 Randomness

Keys, nonces, salts, session identifiers, authorization codes, PKCE verifiers and reset tokens all need values an attacker cannot predict. NIST's SP 800-90 series specifies how to produce them: deterministic random bit generator mechanisms (SP 800-90A), entropy sources (SP 800-90B) and, since September 2025, complete random bit generator constructions (SP 800-90C) [NIST-SP-800-90C]. In practice applications should not build any of this: they should use the operating system's cryptographically secure pseudorandom number generator (CSPRNG) through the language's designated interface — `secrets` or `os.urandom` in Python, `java.security.SecureRandom` in Java — and never a general-purpose generator.

The difference is not academic. Python's `random` module uses the Mersenne Twister, which is designed for simulation: after observing 624 consecutive 32-bit outputs, anyone can reconstruct its state and predict all later outputs. Lab 37 experiment E04 does exactly that, predicting the next "random" 128-bit reset token. Two other randomness failures recur in identity systems: virtual machines and containers cloned from a snapshot that start with the same generator state, and tokens that are random but too short (an eight-digit code has only about 27 bits of entropy and must be protected by attempt limits rather than by its unpredictability; Chapters 7 and 11).

### 4A.4.2 Hash functions

A cryptographic hash function maps any input to a fixed-size digest such that it is infeasible to find an input with a given digest (preimage resistance), a second input with the same digest as a given one (second-preimage resistance), or any two inputs with the same digest (collision resistance). The approved families are SHA-2 (FIPS 180-4: SHA-256, SHA-384, SHA-512 and truncated variants) and SHA-3 (FIPS 202). A change of one input bit changes about half of the output bits (Lab 37 E01).

Identity systems use hashes for PKCE's S256 code challenge (Chapter 13), for certificate and JSON Web Key thumbprints, for the `at_hash` and `c_hash` claims in ID tokens (Chapter 16) and for chaining audit records so that deletions are detectable (Chapter 2).

A hash has **no key**, so it provides no authenticity, and it protects integrity only when the digest itself is protected: anyone who changes the data can recompute it. Each identity use above works because the digest arrives authentically — `at_hash` inside a signed token, the PKCE challenge sent before the verifier, a thumbprint compared with a trusted value. Storing data beside its own SHA-256 in a cookie protects nothing. Two misuses follow. First, SHA-256(secret ‖ message) is not a message authentication code: the Merkle–Damgård structure of SHA-256 and SHA-512 lets anyone who knows the digest and the length extend the message and compute a valid digest for the longer message without knowing the secret (Lab 37 E02 forges `…&role=admin`, and shows the same attack failing against HMAC). Truncated variants (SHA-384, SHA-512/256) and SHA-3 resist length extension, but the rule is the same for all of them: authenticate with HMAC or KMAC. Second, a hash of a low-entropy value — a password, a phone number, a short code — can be reversed by guessing; password storage needs a deliberately slow, salted password hashing function (Chapter 6). SHA-1 must not be used where collision resistance matters; a practical collision was published in 2017.

### 4A.4.3 Message authentication codes

A MAC takes a secret key and a message and produces a tag; only holders of the key can produce or verify valid tags. **HMAC** (RFC 2104, FIPS 198-1) builds a MAC from a hash function and is immune to length extension; **KMAC** (KECCAK Message Authentication Code, NIST SP 800-185) is the SHA-3-based equivalent. Identity uses include signed session cookies (Chapter 10), webhook signatures, HMAC-based one-time passwords (RFC 4226 and RFC 6238; Chapter 7) and the `HS256` JOSE algorithm, which is appropriate only when the issuer and the verifier are the same party or share a key deliberately (Chapter 12A).

Two rules apply. Verify tags with a **constant-time comparison** (`hmac.compare_digest`, `MessageDigest.isEqual`), because an ordinary byte comparison that stops at the first difference can leak, through timing, how much of a guessed tag is correct. (Lab 37 E03 and J06 use these APIs; they show the correct practice but do not measure timing.) And remember that a MAC proves nothing to a third party: every key holder could have produced the tag, so a MAC shared between an IdP and fifty applications lets any of the fifty forge assertions for the others.

### 4A.4.4 Symmetric encryption and AEAD

Modern systems should use **authenticated encryption with associated data**: AES in Galois/Counter Mode (AES-GCM, NIST SP 800-38D) or ChaCha20-Poly1305 (RFC 8439). AEAD encrypts the plaintext and authenticates both the ciphertext and *associated data* — context that is not secret but must not be changed or swapped, such as the audience a token is meant for. Decryption either returns the original plaintext or fails; it never returns modified data (Lab 37 E05 and J05 flip a bit and change the associated data; both are rejected).

AEAD has one non-negotiable requirement: **a nonce must never repeat under the same key**. If it does, AES-GCM leaks the XOR of the two plaintexts — Lab 37 E06 recovers one encrypted session object from another — and exposes the key used for authentication, allowing forgeries. For random 96-bit nonces, SP 800-38D limits a key to 2^32 encryptions so that the chance of a repeat stays negligible; high-volume systems use counters, derive a fresh key per message or context, or use constructions that tolerate nonce reuse better (Chapter 35).

Encryption without authentication — AES in cipher block chaining (CBC) or counter (CTR) mode alone, or electronic codebook (ECB) mode — should not appear in new identity systems. Lab 37 E14 edits an AES-CTR-encrypted session object from `"role":"viewer"` to `"role":"admin "` without the key, and decryption returns the attacker's text with no error. Unauthenticated CBC decryption with distinguishable padding errors is the classic *padding oracle*, the symmetric cousin of Bleichenbacher's attack (not demonstrated in the lab).

### 4A.4.5 Key derivation

A key derivation function turns one secret into one or more keys. **HKDF** (RFC 5869) works in two steps: *extract* concentrates the entropy of input keying material (for example a Diffie–Hellman shared secret) into a pseudorandom key, optionally using a salt; *expand* produces as many output keys as needed, each bound to an `info` label. The label is the tool for **domain separation**: keys derived for `session-cookie` and `csrf-token` from the same secret are unrelated, so compromise or misuse of one does not affect the other (Lab 37 E07). TLS 1.3's key schedule is built from HKDF; NIST specifies equivalent KDFs in SP 800-56C (key establishment) and SP 800-108 (from an existing key).

A KDF cannot create entropy. HKDF over a password produces a key that is exactly as guessable as the password. Password-based key derivation and storage — Argon2id, scrypt, PBKDF2 — are deliberately expensive to slow guessing down and are the subject of Chapter 6.

### 4A.4.6 Asymmetric cryptography: RSA, ECDSA and EdDSA

**RSA** (RFC 8017) provides both signatures and encryption. For signatures, RSASSA-PSS is the modern scheme; RSASSA-PKCS1-v1_5 signatures remain widely deployed (JOSE `RS256`) and are not broken when verified correctly. RSA *encryption* with PKCS #1 v1.5 padding should not be used in new designs because of padding-oracle attacks; RSA-OAEP is the replacement, and key agreement or KEMs are usually better choices. RSA keys of 2048 bits provide about 112 bits of security strength; 3072 bits provide about 128.

**ECDSA** (FIPS 186-5; curves in SP 800-186) produces small signatures — 64 bytes for P-256 when the two values *r* and *s* are concatenated, as JOSE does (`ES256`), or a slightly longer DER encoding in X.509. ECDSA needs a fresh secret nonce *k* for every signature. If two signatures share *k*, simple algebra recovers the private key (Section 4A.10.1, Listing 4A.1); if *k* is merely biased, lattice techniques can recover it from many signatures. FIPS 186-5 also approves deterministic ECDSA, which derives *k* from the key and message as in RFC 6979, removing the dependence on a good generator at signing time. ECDSA signatures are also **malleable**: if (*r*, *s*) is valid, so is (*r*, *n* − *s*) (Lab 37 E10, J04). A system must therefore never use a signature value as a unique identifier, a replay-cache key or a database key.

**EdDSA** (RFC 8032; approved in FIPS 186-5) with Ed25519 is deterministic by design, has fast, constant-time implementations and 64-byte signatures with 32-byte public keys. In JOSE, RFC 9864 (October 2025) deprecates the polymorphic `EdDSA` algorithm identifier in favour of fully specified identifiers such as `Ed25519` [RFC9864]. WebAuthn authenticators commonly use ES256 or EdDSA (Chapter 8).

Every verifier must check the inputs it is given: ECDSA values must lie in the range 1 to *n* − 1, and public keys must be valid points on the expected curve. Java's failure to check the first rule is CVE-2022-21449, which Lab 37 turns into a regression test (E10, J03).

### 4A.4.7 Key agreement and key encapsulation

**Key agreement** lets two parties derive a shared secret from their own private key and the other's public key: elliptic-curve Diffie–Hellman (ECDH) with NIST curves, or **X25519** (RFC 7748). TLS 1.3 uses ephemeral key agreement in every handshake; JWE can use ECDH-ES for key agreement with a recipient's public key.

A **key encapsulation mechanism** has the same purpose with a different shape: the sender uses the recipient's public key to *encapsulate*, producing a shared secret and a ciphertext; the recipient *decapsulates* the ciphertext with its private key to obtain the same secret. SP 800-227 sets out how KEMs must be used — including how to combine the outputs of two KEMs in a hybrid without weakening either — and FIPS 203 specifies **ML-KEM**, the module-lattice KEM NIST recommends for general use, in three parameter sets (ML-KEM-512, -768 and -1024) [NIST-FIPS-203][NIST-SP-800-227]. Java added a KEM API in JDK 21 (JEP 452), with DHKEM (the Diffie–Hellman-based KEM of RFC 9180) as its first algorithm; OpenJDK added ML-KEM and ML-DSA in JDK 24 (JEPs 496 and 497) and a KDF API, with HKDF, in JDK 25 (JEP 510). Lab 37 exercises X25519, DHKEM and ML-KEM-768 (E11, J07, J08 — correct practice).

Neither key agreement nor a KEM **authenticates** the other party. An attacker in the middle can agree a key with each side; Lab 37 E15 shows Mallory sharing one X25519 key with Alice and another with Bob, while each believes it is talking to the other. Authentication comes from somewhere else — a signature over the handshake, a certificate, a pre-shared key — and identity engineers should ask, of every key exchange, what binds the peer's public key to the identity they think they are talking to.

### 4A.4.8 Key generation, storage and hardware protection

Keys must be generated from an approved random source, inside the boundary that will protect them, and with the size and algorithm the policy requires. Where they are stored determines who can misuse them:

- **Hardware security modules** and cloud **key management services** generate keys that never leave the device in plaintext; applications send data to be signed or decrypted and receive results. FIPS 140-3 validation describes the assurance of a module. Enterprise One's CA keys (C-25), policy-bundle and code-signing keys and envelope keys live in its key custody service (C-26), a separate trust boundary (TB-9, AP-09; Chapter 35). Token-signing keys are a harder case, covered in Section 4A.8.1: the workforce IdP is a vendor service whose keys the vendor holds, and the self-operated Keycloak issuers keep their keys in their own key providers.
- **Platform authenticators** — TPMs, secure enclaves, security keys — hold user and device keys, which is what makes passkeys and device-bound credentials resistant to theft (Chapters 8, 9 and 31A).
- **Software keystores** and files are acceptable for low-value or short-lived keys, provided access is restricted and the keys are rotated automatically. Short-lived workload keys issued by SPIRE are an example (Chapter 32).

Non-exportability limits theft but not **misuse**: an attacker with access to the signing API can request signatures without ever seeing the key. Key custody therefore includes authorization of signing requests and logs of key use that can be reconciled with the application's own records (Chapter 4, Section 4.6.2; Chapter 56).

Use one key for one purpose. A key that signs tokens should not also decrypt data or sign certificates, and a key for one environment should not be used in another; the JWK `use` and `key_ops` parameters and the X.509 key-usage extension express these limits.

### 4A.4.9 Algorithm identifiers and negotiation

Every signed or encrypted object names its algorithm: `alg` and `enc` in JOSE (RFC 7518, RFC 9864), integer identifiers in COSE, object identifiers in X.509 and CMS, and code points for signature algorithms and key-exchange groups in TLS. Names make negotiation and migration possible, but they also invite a dangerous shortcut: **letting the message decide how it is verified**. A verifier that reads `alg` from a token header and uses it has handed the attacker the choice — `none`, or `HS256` with the RSA public key as the HMAC secret.

The correct pattern is to bind the algorithm to the **key**: each trusted key is registered with exactly one algorithm, the header is used only to select the key (by `kid`), and a header `alg` that differs from the key's algorithm is rejected (RFC 8725 §3.1; Lab 37 E13, Listing 4A.2). A global allow-list of asymmetric algorithms is a weaker minimum: it blocks `none` and HMAC confusion but still lets one key be used with more than one algorithm. Lab 01's teaching verifier (Chapter 4, Listing 4.1) combines a per-issuer allow-list with the key's own algorithm; Chapter 12A gives the full rule. Negotiation should happen in configuration and metadata — an authorization server's `token_endpoint_auth_signing_alg_values_supported`, a relying party's registered `id_token_signed_response_alg` — not message by message.

Negotiated protocols must also resist **downgrade**: TLS 1.3 signs the handshake transcript so an attacker cannot strip stronger options, and identity protocols should not offer weak algorithms "for compatibility" in the same configuration as strong ones.

### 4A.4.10 Cryptographic agility

Agility is the ability to change algorithms without a redesign. It requires: algorithm identifiers carried with data and keys; key stores and schemas that tolerate larger keys and signatures; verifiers that can hold keys for several algorithms at once during a transition; configuration rather than code for algorithm choice; and an **inventory** of where each algorithm and key is used — sometimes called a cryptographic bill of materials. It does not mean supporting every algorithm; each additional algorithm is attack surface. Enterprise One's policy is a short allow-list per use, reviewed annually and whenever NIST or the IETF changes a status (Chapter 60A).

## 4A.5 End-to-end flows

### 4A.5.1 Public-key validation and trust anchors

A signature is only as meaningful as the relying party's reason to believe the public key belongs to the claimed signer. Identity systems use three patterns.

**Certificate path validation** (RFC 5280): a certificate binds a name to a public key and is signed by an issuer; the relying party builds a chain to a **trust anchor** it already holds and checks each signature, validity period, name constraints, key usage and revocation status (Chapter 31).

**Keys from authenticated metadata**: an OIDC relying party fetches the provider's metadata and JWKS over HTTPS from a configured issuer URL, so its trust in the signing keys derives from its configuration of the issuer and from the Web PKI that authenticates the HTTPS connection (Chapter 16). OpenID Federation replaces that configuration with signed statements chained to a trust anchor (Chapter 20).

**Pinned keys**: the relying party is configured with the key itself — as SAML metadata often is, and as SPIFFE trust bundles are (Chapter 32).

Figure 4A.2 shows the checks a relying party makes when it validates a JWT access token whose key comes from a JWKS.

```mermaid
flowchart TD
    T["Token arrives with header kid and alg"] --> I{"Issuer is one this resource server trusts?"}
    I -- no --> R1["Reject"]
    I -- yes --> K{"kid found in that issuer's current JWKS?"}
    K -- no --> F["Refresh JWKS once, with rate limit"]
    F --> K2{"kid found now?"}
    K2 -- no --> R2["Reject"]
    K2 -- yes --> A
    K -- yes --> A{"alg equals the algorithm registered for this key, and key use is sig?"}
    A -- no --> R3["Reject: never let the token choose"]
    A -- yes --> Y{"Marked as an access token? at+jwt header, or the issuer's documented marker"}
    Y -- no --> R6["Reject: an ID token or other JWT is not an access token"]
    Y -- yes --> S{"Signature valid?"}
    S -- no --> R4["Reject"]
    S -- yes --> C{"aud, exp, nbf, and binding checks pass?"}
    C -- no --> R5["Reject"]
    C -- yes --> OK["Accept and pass claims to the decision point"]
```
<!-- html-figure: ch04a-mmd-1 -->

*Figure 4A.2 — Validating a JWT access token (RFC 9068) against a trusted issuer's keys, as Enterprise One's resource servers behind the API gateway do for tokens from the customer IdP (C-03). The key's algorithm and use (`use=sig`) are fixed by the key, not by the token; the token-type check stops an ID token or other JWT from the same issuer being accepted as an access token — RFC 9068 issuers set the header `typ` to `at+jwt`, while Keycloak (C-03) marks access tokens with the payload claim `typ: Bearer`, so the resource server checks the marker its issuer actually uses (Chapter 4, Listing 4.1); JWKS refresh on an unknown `kid` is rate-limited so an attacker cannot force constant refetching.*

A key named or carried in the message must never be trusted *as the issuer's key*. A relying party that fetches a key from wherever the `jku` or `x5u` header says lets the attacker supply the key that verifies the attacker's signature, and turns the verifier into a server-side request forgery tool; RFC 8725 allows these headers only against an allowlist bound to the configured issuer. An `x5c` certificate chain is legitimate when it is path-validated to a configured trust anchor (as in device attestation), and a header `jwk` is legitimate only where the protocol binds it separately — a DPoP proof's key is trusted because the access token's `cnf.jkt` names it (Chapters 12A and 14).

### 4A.5.2 Key rotation and revocation

NIST SP 800-57 Part 1 describes the **states** a key passes through and recommends a **cryptoperiod** for each type of key. Interactive Figure 4A.3 applies the states to the token-signing key of an issuer Enterprise One operates itself, such as the customer IdP (C-03); a vendor-operated issuer such as the workforce IdP rotates its own keys (Section 4A.8.1).

<!-- html-figure: ch04a-lifecycle -->
<!-- static-only -->
*Figure 4A.3 — States of a self-operated issuer's signing key (C-03). Interactive in the HTML edition.*

| State (SP 800-57 Part 1) | Meaning for a self-operated issuer's signing key | Enterprise One practice |
|---|---|---|
| Pre-activation | Generated (by the issuer's key provider, or inside C-26 where the product supports external custody); not yet used to sign. | Publish the public key in the JWKS before first use, so relying parties' caches already hold it. Keep one such standby key published at all times. |
| Active | Signs new ID tokens and access tokens; its kid appears in token headers. | One active signing key per algorithm per issuer; rotate on a schedule, not only after incidents. |
| Deactivated | No longer signs. Its public key stays in the JWKS so tokens it signed still verify. | Where the product supports it, destroy the private key now — verification needs only the public key (Keycloak keeps a passive key pair until the key is deleted, so for C-03 deletion follows promptly after the last token expires). Keep publishing the public key for the longest token lifetime plus the relying parties' JWKS cache time. |
| Destroyed | The private key has ceased to exist; once the last token it signed has expired, the public key leaves the JWKS. | Record destruction in the key inventory; key-use logs are kept for audit. |
| Suspended | Temporarily not used (for example during an investigation) and may be reactivated. | Rare for signing keys; usually treated as compromised instead if misuse is suspected. |
| Compromised | The private key may be known to an attacker. Every token it signed — and any it is still used to forge — is suspect. | Remove from the JWKS and metadata at once; activate the pre-published standby key; flush caches of Enterprise One-operated relying parties; notify external relying parties out of band (SAML service providers need manual certificate replacement); revoke sessions and refresh tokens. The exposure window is the slowest external cache (Chapter 56). |
<!-- /static-only -->

Rotation of a signing key is safe only if relying parties learn the new key before tokens signed with it arrive, and keep the old key until tokens signed with it have expired. Figure 4A.4 shows the sequence that achieves both. Two practices make rotation — and emergencies — easier: always keep a **standby key** published before it is needed, and serve the JWKS with a short `Cache-Control: max-age` while requiring relying parties to refresh, rate-limited, when they meet an unknown `kid`.

```mermaid
sequenceDiagram
    autonumber
    participant KP as Key provider or custody
    participant IdP as Issuer (C-03)
    participant J as JWKS endpoint
    participant RP as Relying party (caches JWKS)
    IdP->>KP: Generate standby key K2
    IdP->>J: Publish K1 (active) and K2 (standby)
    Note over RP: At least one JWKS cache period - RP now holds K2
    IdP->>KP: Sign new tokens with K2 (kid = K2)
    IdP->>KP: Deactivate K1 (destroy its private key where supported)
    RP->>RP: Tokens signed with K1 or K2 both verify (public keys)
    IdP->>KP: Generate next standby key K3
    IdP->>J: Publish K1, K2 and K3
    Note over IdP,RP: Longest token lifetime plus cache period after the switch
    IdP->>J: Remove K1 (Keycloak: delete the passive key pair)
```
<!-- html-figure: ch04a-mmd-2 -->

*Figure 4A.4 — Rotating the customer IdP's (C-03) token-signing key without breaking relying parties. Where the product supports it, the private key is destroyed as soon as it stops signing, because verification needs only the public key; the public key stays published until tokens it signed have expired. Keycloak keeps a deactivated key as a passive key *pair* until the key is deleted, so for C-03 the private key survives until the final removal step — part of the custody exception in Table 4A.6. In an emergency (K1 compromised) K1 is removed at once and the pre-published standby key takes over, so relying parties that already hold it keep working.*

**Revocation** is the emergency version. For certificates it is signalled by CRLs and OCSP, or avoided by making certificates short-lived (the CA/Browser Forum's schedule reduces public TLS certificate validity to 47 days by 2029; Chapter 31). For JWKS-published keys, it means removal from the JWKS and metadata, a cache flush for the relying parties Enterprise One operates, and out-of-band notice to everyone else. Third-party and partner relying parties keep trusting a cached key until their own cache expires, and SAML service providers configured with a certificate keep it until an administrator replaces it — so the real exposure window is set by the slowest external relying party, not by the issuer (Chapter 4, Section 4.5.2). Short JWKS cache lifetimes and a pre-published standby key shorten that window. For tokens already issued, it means revoking sessions and refresh tokens and, where supported, sending Shared Signals events (Chapter 40A).

### 4A.5.3 One signed token, from key custody to verification: a complete walkthrough

Sections 4A.5.1 and 4A.5.2 describe validation and rotation separately. This walkthrough follows one customer access token through every cryptographic operation it depends on, naming the component that performs each (flow AF-04; the token formats are Chapter 12A's, the binding Chapter 14's).

1. **Key generation.** The customer IdP C-03 holds an active ES256 signing key `K2` and a published standby key `K3`, generated by its Keycloak key provider (the recorded exception to signing inside C-26; Section 4A.8.1). The private keys never leave the key provider; the public keys are in C-03's JWKS.
2. **Key publication.** The JWKS is served over HTTPS. The API gateway C-18 trusts it because C-18 is configured with C-03's issuer URL and the TLS connection is authenticated by the Web PKI (Section 4A.5.1) — the trust in `K2` is derived, not pinned.
3. **Holder key.** The customer's mobile app generates its own P-256 key pair in the platform keystore and sends the public key in a DPoP proof with its token request (Chapter 14). C-03 computes the key's thumbprint and binds the token to it in `cnf.jkt`.
4. **Signing.** C-03 builds the token's header (`alg: ES256`, `kid: K2`, the access-token type marker) and claims (issuer, subject, audience, expiry, scope, `cnf`), and signs header and payload with `K2`. ECDSA needs a fresh, secret nonce for every signature; the library supplies it (Table 4A.3, ECDSA nonce reuse).
5. **Transport.** The app sends the token to the gateway inside TLS 1.3, whose key exchange is hybrid X25519MLKEM768 where both ends support it (Table 4A.4), together with a new DPoP proof signed by its own private key over the method, URL, time and a hash of the access token.
6. **Verification at the edge.** C-18 runs the checks of Figure 4A.2: issuer trusted; `kid` found in the cached JWKS; `alg` equal to the algorithm registered for `K2` — the token does not get to choose; access-token marker present; signature valid; audience, expiry and not-before valid. It then verifies the DPoP proof's signature with the key in the proof's header, and accepts that key only because its thumbprint equals the token's `cnf.jkt`.
7. **Service-to-service.** C-18 forwards the request to the accounts service over mutual TLS. Both ends present X.509-SVIDs issued by SPIRE C-22, whose intermediate is signed by an issuing CA of the private PKI C-25, whose root sits offline in C-26. Each side validates the other's chain to the trust bundle — a pinned anchor, not a fetched one (Chapter 32).
8. **Records.** C-03 logs the issuance with `kid` and token identifier; C-18 logs the verification outcome with `kid`. If `K2` is ever reported compromised, those two fields identify every token it signed and every request it admitted (Section 4A.5.2, Chapter 56).

**Failure branch 1 — rotation without a standby key.** An operator activates a newly generated key `K4` immediately, without publishing it first. Tokens signed with `K4` reach C-18 while C-18's cached JWKS still lacks it. Step 6 finds no `kid`, refreshes the JWKS once (rate-limited) and, if the refreshed document contains `K4`, recovers; external relying parties that do not refresh on an unknown `kid` reject every new token until their cache expires. A routine rotation becomes an outage — the reason Figure 4A.4 publishes the next key one cache period before it signs.

**Failure branch 2 — algorithm confusion.** An attacker sends a token with header `alg: HS256` and an HMAC computed using C-03's *public* RSA key bytes as the secret — an attack that works against verifiers that let the token's `alg` select the verification routine. At step 6, C-18 compares `alg` with the algorithm registered for the key named by `kid` and rejects the token before any signature check runs (Figure 4A.2, R3). The defence is not cleverness in the verifier but a binding made in advance: the key, not the message, decides the algorithm.

## 4A.6 Failure modes

### 4A.6.1 Operational failure modes

*Table 4A.2 — Failure modes of cryptographic operations*

| Failure | Effect | Mitigation |
|---|---|---|
| New signing key used before relying parties fetch it | Valid tokens rejected | Publish before use; wait one cache period; keep a standby key published |
| Signing key compromised | Attacker mints valid tokens until every relying party drops the key | Remove at once; switch to the pre-published standby key; flush own caches; notify external relying parties; short JWKS cache lifetimes |
| Old key removed while its tokens are live | Valid sessions fail | Keep for the longest token lifetime plus cache period |
| Key custody (HSM, KMS or key provider) unavailable | No new tokens can be signed | Redundant custody; short outage tolerance by token lifetime |
| Library upgrade changes accepted encodings | Interoperability failures with some signers | Test against partner and authenticator samples before rollout |
| Clock skew | Validity checks fail or pass wrongly | Time synchronization; small explicit leeway |
| Oversized post-quantum tokens | Headers, cookies or URLs exceed limits | Measure; use references or token exchange; hybrid in TLS first |

### 4A.6.2 Misuse patterns in identity systems

*Table 4A.3 — Cryptographic misuse patterns in identity systems*

| Misuse | Consequence | Correct practice | Lab 37 | Chapter |
|---|---|---|---|---|
| Tokens, codes or session identifiers from a general-purpose generator | Values can be predicted | OS CSPRNG via `secrets` or `SecureRandom` | E04 (demonstrated) | 10, 13 |
| SHA-256(secret ‖ data) as a MAC | Length-extension forgery | HMAC or KMAC | E02 (demonstrated) | 12A |
| Non-constant-time tag or token comparison | Timing leak allows guessing | `compare_digest`, `MessageDigest.isEqual` | E03, J06 (practice only; timing not measured) | 10 |
| Repeated AEAD nonce | Plaintext and authentication key exposed | Counters, per-message keys, invocation limits | E06 (plaintext exposure demonstrated) | 10, 35 |
| ECDSA nonce reused or biased | Private key recovered | Library or deterministic nonces; EdDSA | E09 (reuse demonstrated) | 8, 12A |
| Missing range checks on signature values | Forgery (CVE-2022-21449) | Patched, maintained libraries; regression tests | E10, J03 (regression test: rejection shown) | 12A |
| Signature value used as a unique identifier | Duplicates via malleability | Use `jti` or a hash of the signed content | E10, J04 (demonstrated) | 12A, 15 |
| Algorithm taken from the message (`alg=none`, HS/RS confusion) | Forgery | Algorithm bound to the key | E13 (demonstrated, and fix shown) | 12A |
| Key fetched from a URL in the message (`jku`, `x5u`) | Attacker supplies the verifying key; server-side request forgery | Keys from trusted configuration; allowlist bound to the issuer | — | 12A |
| One key for several purposes or environments | Cross-protocol and cross-environment attacks | One key, one purpose; HKDF labels | E07 (practice) | 35 |
| Signing keys exportable or in source code | Theft and forgery | Key custody, non-exportable keys | — | 35, 56 |
| Unauthenticated encryption (CBC, CTR, ECB) or RSA PKCS #1 v1.5 encryption | Silent tampering; padding oracles | AEAD; OAEP or KEMs | E14 (CTR tampering demonstrated); E05 (AEAD practice); padding oracles not demonstrated | 12A |
| Key exchange without peer authentication | Man in the middle | Authenticate handshakes with certificates or signatures | E15 (demonstrated) | 31 |

### 4A.6.3 Common mistakes and anti-patterns

- Asking "is it encrypted?" when the question is "can it be changed or forged?".
- Using HMAC-signed tokens between organizations, so every verifier could forge.
- Treating a valid signature as proof of a valid session, without checking audience, expiry and binding.
- Generating identifiers with `random`, `Math.random` or time-based values.
- Writing one's own JWT, SAML or ECDSA verification instead of using a maintained library — and then not testing the library's edge cases.
- Rotating keys only during incidents.
- Using one signing key for every environment, or for both tokens and certificates.
- Hard-coding algorithm names in database columns and APIs with no room for longer keys and signatures.
- Postponing post-quantum planning because "quantum computers are years away", while recording traffic today that must stay confidential for decades.

## 4A.7 Trade-offs

### 4A.7.1 Selecting primitives

*Table 4A.4 — Default choices for common identity needs at Enterprise One*

| Need | Default | Acceptable alternative | Avoid |
|---|---|---|---|
| Token signatures across organizations | ES256 for parties that register it, with an RS256 key also published (OpenID Connect requires RS256 support and uses it when a client registered no algorithm) | PS256, Ed25519 | HS256 between parties, `none` |
| Token signatures inside one service | HMAC-SHA-256 | ES256 | Unkeyed hashes |
| Session cookie protection | AES-256-GCM or HMAC-SHA-256 | ChaCha20-Poly1305 | Unauthenticated encryption |
| Encrypting tokens (JWE) | ECDH-ES with A256GCM | RSA-OAEP-256 | RSA1_5 |
| Random identifiers and codes | 128 bits or more from the OS CSPRNG | — | General-purpose generators |
| Password storage | Argon2id (Chapter 6) | scrypt, PBKDF2 where required | Fast hashes |
| Key establishment in TLS | Hybrid X25519MLKEM768 (RFC 10024) | X25519 or P-256 ECDHE where a peer lacks hybrid support | Static RSA key transport |
| Long-lived trust anchors (new) | ECDSA P-384 with validity ending by 2035 and a planned ML-DSA (RFC 9881) or composite (RFC 10073) successor (Chapter 60A) | — | Any quantum-vulnerable algorithm for an anchor valid past 2035 without a planned successor |

### 4A.7.2 Comparison of signature algorithms for identity tokens

*Table 4A.5 — Signature algorithms for identity tokens*

| Algorithm (JOSE) | Public key | Signature | Deterministic | Notes |
|---|---:|---:|---|---|
| ES256 | 65 bytes | 64 bytes | No (unless RFC 6979) | Widely supported; nonce quality critical; malleable |
| Ed25519 (formerly `EdDSA`) | 32 bytes | 64 bytes | Yes | Fast; fully specified identifier from RFC 9864; support still uneven in enterprise products |
| PS256 | 384 bytes (RSA-3072) | 384 bytes | No (salted) | Modern RSA signature scheme |
| RS256 | 384 bytes (RSA-3072) | 384 bytes | Yes | Universal support; PKCS #1 v1.5 signature padding |
| ML-DSA-44 / -65 / -87 (RFC 9964) | 1,312 / 1,952 / 2,592 | 2,420 / 3,309 / 4,627 | Optional (hedged by default) | Post-quantum; large; JOSE and COSE identifiers published May 2026 |

Sizes are from Lab 37 (Figure 4A.5). RSA sizes depend on the modulus; 3072 bits is shown.

### 4A.7.3 Architecture decision guidance

For every cryptographic decision in an identity design, record:

1. Which security goal is needed, and which primitive provides it (Figure 4A.1)?
2. Which standard specifies the algorithm, and what is its status?
3. Where is the key generated and held, and who can use it?
4. How is the algorithm bound to the key, and how is the key bound to the identity it represents?
5. What is the cryptoperiod, and how is rotation done without breaking relying parties?
6. How would the system move to a different algorithm, including a post-quantum one?
7. Which test proves the misuse patterns in Table 4A.3 do not apply?

### 4A.7.4 When not to use it

Cryptography is the mechanism of almost every identity control, and the most common error is reaching for more of it, or for a fancier form of it, than the problem needs:

- **Asymmetric signatures inside one service.** A session cookie or state parameter that the same service writes and reads needs a MAC (HMAC-SHA-256) or authenticated encryption, not a JWT signed with ES256: the signature costs more, publishes a verification key nobody else needs, and invites the algorithm-confusion bugs of Table 4A.3. Use asymmetric signatures only when the verifier is a different party from the signer (Table 4A.4).
- **Encrypting tokens (JWE) to hide claims from the client.** If a token carries data the client should not see, the better fix is usually to not put it there: use an opaque reference token with introspection (Chapters 12A, 15), or keep the data server-side. JWE adds key distribution for every recipient and a second class of validation errors.
- **An HSM for every key.** External custody is right for issuer signing keys and CA roots (AP-09). For per-instance TLS keys of short-lived workloads, an HSM round trip per handshake and a custody ceremony per key are the wrong trade: short lifetimes and automatic rotation (SVIDs with hour-scale lifetimes) bound the exposure better than custody would (Chapter 32).
- **Designing your own construction.** Combining primitives in a new way — a custom token format, "encrypt then sign" with ad-hoc framing, a home-made key-derivation scheme — is where the misuse patterns of Table 4A.3 come from. Use a standard construction (JOSE, COSE, TLS, HPKE) through a maintained library, even when it seems heavier than needed. The teaching implementations in Lab 37 exist to show *why*, and carry a banner saying never to deploy them.
- **Post-quantum algorithms everywhere, now.** ML-DSA signatures are tens of times larger than ECDSA (Table 4A.5), which matters for tokens in headers and cookies. Migrate long-lived trust anchors and harvest-now-decrypt-later key establishment first (hybrid key exchange in TLS); short-lived token signatures can follow when products and verifiers support the new identifiers (Chapter 60A).

## 4A.8 Production reality

### 4A.8.1 Architecture: Enterprise One's cryptographic estate

Enterprise One records every key class in a key inventory with its purpose, algorithm, custody and rotation. The inventory separates keys by **who controls them**. For a vendor-operated service, the vendor chooses the algorithm, holds the key and rotates it on its own schedule; Enterprise One's controls are on the relying-party side. For self-operated issuers, Enterprise One sets the policy — but its products do not all support external key custody. Table 4A.6 is an extract. Algorithms are the current choices; cryptoperiods are **illustrative policy values** for this book's fictional organization, not recommendations for any other.

*Table 4A.6 — Extract of Enterprise One's key inventory (illustrative)*

| Key class | Purpose | Algorithm | Custody | Cryptoperiod (illustrative) | Rotation mechanism | Chapter |
|---|---|---|---|---|---|---|
| Workforce IdP token-signing keys (C-01, Microsoft Entra ID) | Sign ID tokens, access tokens, SAML assertions | Chosen by the vendor | **Vendor-held**; Enterprise One cannot place them in C-26 | Set by the vendor, with no guaranteed interval | Vendor rolls keys and publishes them in its metadata; Enterprise One's relying parties pin the issuer, refresh keys from metadata, and alert on new `kid`s; assurance from the vendor's attestations | 16, 17 |
| Customer IdP token-signing keys (C-03, Keycloak) | Sign customer ID and access tokens | RS256 for relying parties that registered no algorithm (required by OpenID Connect); ES256 for those that registered it | Keycloak key provider (database or keystore) — **accepted exception** to signing in custody (Keycloak has no native HSM key provider; HSM vendors' key-provider plugins would close it), with compensating controls: administrative separation, database encryption under C-26 keys, signing-log reconciliation (Chapter 57). Passive (deactivated) keys remain full key pairs until deleted, so deletion follows the last token's expiry promptly | 90 days active; standby key always published | Realm key rotation with overlap (Figures 4A.3 and 4A.4) | 16, 57 |
| M2M authorization server keys (C-07, Keycloak) | Sign access tokens for partner clients | ES256 (RS256 where partners require it) | As C-03 | 90 days active | As C-03 | 34 |
| Partner client keys | `private_key_jwt` client authentication to C-07 | ES256 | Partner's keystore or KMS | 1 year (partner-held) | Partner's JWKS URL with overlap | 13, 34 |
| Enterprise One workload credentials | Workload-to-AS and workload-to-workload authentication | ECDSA P-256 (SVIDs) | SPIRE-issued, short-lived; no long-lived keys (AP-04) | Minutes to hours (automatic) | SPIRE rotation | 32–34 |
| Session and cookie keys | HMAC and AEAD for session state | HMAC-SHA-256; AES-256-GCM | KMS-wrapped data keys | 30 days, or 2^32 encryptions under random nonces, whichever comes first | Key ring with key identifiers | 10 |
| Private CA intermediate keys (C-25) | Issue workload and device certificates | ECDSA P-384 | C-26 HSM, dual control | 3 years | New intermediate before expiry | 31 |
| Root CA key (C-25) | Trust anchor for the private PKI | ECDSA P-384, ending by 2035; post-quantum successor planned | Offline HSM, dual control | Until 2035 at the latest (IR 8547) | Planned ceremony; ML-DSA or composite root (60A) | 31, 60A |
| SPIRE intermediate keys (C-22) | Sign X.509-SVIDs and JWT-SVIDs | ECDSA P-256 | SPIRE server, chained to C-25 | Hours to days (automatic) | SPIRE rotation and trust bundle | 32 |
| Payment approval keys | Workforce approvals at or above 25,000 EUR (AZ-13; illustrative threshold) | Passkeys on hardware security keys | User-held hardware | Device lifetime | Re-registration | 2, 8, 22, 27 |

Three architectural rules follow. **Signing happens in custody where the product allows it**: CA, policy-bundle and code-signing keys sign through C-26, and every exception (the Keycloak issuers) is listed with its compensating controls; vendor-held keys are managed through relying-party controls instead. **Every signed artefact carries a key identifier**, so rotation and emergency removal are possible without guessing which key was used. **Algorithms come from policy**, recorded in the inventory and enforced by configuration — including the interoperability defaults protocols impose — so that Chapter 60A's migration can be planned key class by key class.

### 4A.8.2 Cryptographic agility at Enterprise One

Agility is built into the platform rather than each application. The self-operated issuers publish keys of more than one algorithm in their JWKS — RS256 and ES256 routinely, more during transitions; resource servers verify through a shared library configured with per-issuer key sets and per-key algorithms (the pattern of Listing 4A.2); and the key inventory records, for every key class, whether a post-quantum or hybrid alternative is available and tested. For TLS between Enterprise One's own services, hybrid key agreement is enabled where both endpoints support it (Chapter 60A, Lab 41).

### 4A.8.3 Operations and monitoring

Operations teams should be able to answer, for every key class in the inventory: where the key is, who can use it, when it was created and last rotated, when it must next rotate, which algorithm it uses and which relying parties trust it. The useful signals are: key-use volume by key compared with issuance volume; new keys appearing in JWKS, metadata or trust bundles; tokens with an unknown `kid` or an unexpected `alg`; certificate and key expiry within the alert window; and library or runtime versions with known cryptographic vulnerabilities. Running Lab 37's checks in the build pipeline of each identity service turns some of these into tests (Lab 37's README in the companion repository explains how); the runtime signals feed the detections of Chapter 53.

## 4A.9 Security

### 4A.9.1 Security threat model

*Table 4A.7 — Threats to cryptographic assets in identity systems*

| Category | Content |
|---|---|
| **Assets** | Signing keys of IdPs, authorization servers and CAs; session and cookie keys; client private keys; random number generators; key inventory and policies |
| **Threat actors** | External attackers forging tokens; insiders with access to signing APIs; supply-chain attackers altering libraries; future adversaries with quantum computers decrypting recorded traffic |
| **Entry points** | Signing and decryption APIs of key custody; configuration of algorithms and trusted keys; JWKS and metadata endpoints; library updates; random generators in cloned images |
| **Trust boundaries** | TB-9 key custody; TB-2W and TB-2C identity planes; TB-7 partner keys |
| **Attack scenarios** (STRIDE category) | Signing-key theft or misuse (Spoofing, Elevation of privilege); nonce reuse leading to key recovery (Spoofing) or decryption (Information disclosure); algorithm confusion (Spoofing, Tampering); predictable tokens (Spoofing); verifier bugs such as CVE-2022-21449 (Spoofing); downgrade to weak algorithms (Tampering); harvest now, decrypt later (Information disclosure); signing-service outage (Denial of service) |
| **Preventive controls** | Non-exportable keys; authorization of signing requests; algorithm bound to key; maintained libraries; CSPRNG for all secrets; AEAD with nonce discipline; short cryptoperiods; hybrid key establishment |
| **Detective controls** | Reconciliation of key-use logs with issuance logs; alerts on new keys, algorithms or trusted issuers; tokens with an unknown `kid` or unexpected `alg` (detections in Chapter 53); regression tests such as Lab 37 in each runtime's build pipeline |
| **Recovery** | Emergency key removal, switch to the standby key, cache flush for own relying parties and notice to external ones; session and refresh-token revocation; re-issuance of certificates; incident procedures (Chapter 56) |

### 4A.9.2 The post-quantum threat model

A sufficiently large quantum computer running Shor's algorithm would break RSA, finite-field Diffie–Hellman and elliptic-curve cryptography — every algorithm in Sections 4A.4.6 and 4A.4.7 except ML-KEM (that is, RSA, ECDSA, EdDSA, ECDH and X25519). ML-KEM, ML-DSA and SLH-DSA are designed to resist it. Grover's algorithm gives only a quadratic speed-up against symmetric keys and hashes; NIST continues to accept AES-128, and AES-256 with SHA-256 or larger leaves a wide margin, so symmetric algorithms are not the urgent part of the migration.

For identity systems the two halves of the threat have different timing:

- **Confidentiality is threatened now.** Data encrypted today using quantum-vulnerable key establishment can be recorded and decrypted later ("harvest now, decrypt later"). Identity data with long confidentiality needs — identity documents from proofing, biometric templates, customer records — benefits from post-quantum or hybrid key establishment early. Hybrid TLS key agreement such as X25519MLKEM768 (RFC 10024) is the first step and needs no change to certificates.
- **Authentication is threatened later, but its infrastructure changes slowly.** A forged signature requires a quantum computer at the time of the attack, so short-lived tokens signed today are not at risk. Long-lived trust anchors are: root CA keys, firmware and code-signing keys, and device identities in hardware with lifetimes of ten years or more (Chapters 31 and 31A). So is signed *evidence* retained for years, such as payment approvals (Section 4A.3.4). Standards for post-quantum certificates exist but are young: ML-DSA identifiers for X.509 are standardized (RFC 9881), composite ML-DSA certificates were published as RFC 10073 (Proposed Standard) in November 2026 [RFC10073], and relying-party support in products is still limited (Chapter 60A). Post-quantum signatures are also far larger, as Interactive Figure 4A.5 shows from Lab 37's measurements.

<!-- html-figure: ch04a-sizes -->
<!-- static-only -->
*Figure 4A.5 — Measured key, signature and ciphertext sizes in bytes (Lab 37, cryptography 50.0.1). Interactive in the HTML edition.*

| Algorithm | Use | Public key | Signature, ciphertext or peer value | Base64url characters for a JWS signature | Source |
|---|---|---:|---:|---:|---|
| Ed25519 | signature | 32 | 64 | 86 | RFC 8032; FIPS 186-5 |
| ECDSA P-256 | signature | 65 | 64 | 86 | FIPS 186-5 (JWS form: r and s concatenated, RFC 7518) |
| RSA-3072 (PSS) | signature | 384 | 384 | 512 | RFC 8017 (public key shown as modulus bytes) |
| ML-DSA-44 | signature | 1312 | 2420 | 3227 | FIPS 204 |
| ML-DSA-65 | signature | 1952 | 3309 | 4412 | FIPS 204 |
| ML-DSA-87 | signature | 2592 | 4627 | 6170 | FIPS 204 |
| X25519 | key establishment | 32 | 32 | — | RFC 7748 (second value: the peer's public value) |
| ML-KEM-768 | key establishment | 1184 | 1088 | — | FIPS 203 (second value: ciphertext) |
| ML-KEM-1024 | key establishment | 1568 | 1568 | — | FIPS 203 (second value: ciphertext) |
<!-- /static-only -->

An ML-DSA-44 signature adds about 3,200 base64url characters to a JWT; an ML-DSA-65 signature about 4,400. Tokens carried in cookies, HTTP headers or URLs, and certificate chains sent in every TLS handshake, will feel this. NIST IR 8547 sets the transition timeline: all quantum-vulnerable public-key algorithms — not only those at 112-bit strength, as the 2024 draft proposed — are deprecated after 2030 and disallowed after 2035 [NIST-IR-8547]. Any classical key whose validity extends past 2035, such as a new ten-year root, therefore needs a planned post-quantum successor. Chapter 60A plans Enterprise One's migration.

## 4A.10 Practice

### 4A.10.1 Practical implementation: Lab 37

Lab 37 (`labs/lab-37-crypto-workbench/`) runs fifteen Python experiments with the `cryptography` package and eight checks against the JDK's own providers. Each experiment reports PASS only when the behaviour matches what this chapter states, and each is labelled for what it shows — *demonstrates failure* or *shows correct practice* — so the lab doubles as a regression test that can run in the build pipeline of every runtime an identity service uses.

Three experiments use teaching modules marked **Deliberately vulnerable — laboratory use only.** — SHA-256 length extension, Mersenne Twister state recovery and ECDSA with a caller-chosen nonce — and every result they produce is checked with the real library. Listing 4A.1 is the heart of the nonce-reuse experiment: the algebra that turns two signatures with the same nonce into the private key.

*Listing 4A.1 — ECDSA nonce reuse (excerpt of `labs/lab-37-crypto-workbench/python/teaching_ecdsa.py`; Python 3.13, `cryptography` 50.0.1 used for checking). Deliberately vulnerable — laboratory use only.*

```python
def sign_with_k(d: int, msg: bytes, k: int):
    """ECDSA signature (r, s) with a caller-chosen nonce k. Deliberately unsafe."""
    r = mul(k)[0] % N
    s = pow(k, N - 2, N) * (z(msg) + r * d) % N
    if r == 0 or s == 0:
        raise ValueError("degenerate signature; choose another k")
    return r, s

def recover_key(msg1: bytes, sig1, msg2: bytes, sig2) -> int:
    """Recover the private key from two signatures that share r (i.e. the same nonce k).

    s1 - s2 = k^-1 (z1 - z2)  =>  k = (z1 - z2) / (s1 - s2);  d = (s1 k - z1) / r   (all mod n)
    """
    (r1, s1), (r2, s2) = sig1, sig2
    if r1 != r2:
        raise ValueError("signatures do not share a nonce")
    k = (z(msg1) - z(msg2)) * pow(s1 - s2, N - 2, N) % N
    return (s1 * k - z(msg1)) * pow(r1, N - 2, N) % N
```

In experiment E09 the recovered key signs a new message ("approve payment 9999 to attacker"), and the real library's verifier accepts it under the victim's public key. Listing 4A.2 contrasts the defensive pattern from Section 4A.4.9 — the key carries its algorithm, and the message only selects the key — with a naive verifier that trusts the header. Experiment E13 forges two tokens, one with `alg=none` and one with an HMAC keyed with the public key; the naive verifier accepts both and the pinned verifier refuses both, while still verifying genuine `Ed25519` and `ES256` JWS signatures (the latter in the 64-byte *r* ‖ *s* form).

*Listing 4A.2 — Algorithm pinned to the key, and the naive alternative (excerpt of `labs/lab-37-crypto-workbench/python/workbench.py`; Python 3.13, `cryptography` 50.0.1). `verify_naive` is deliberately vulnerable — laboratory use only; `verify_pinned` is teaching code, not a complete JWS implementation.*

```python
class PinnedKey:
    """A verification key that carries the one algorithm it may be used with."""
    def __init__(self, kid, alg, key):
        self.kid, self.alg, self.key = kid, alg, key

def verify_pinned(keys, header, data, sig):
    """Verify with the key named by header['kid']; the algorithm comes from the key, not the message."""
    k = keys.get(header.get("kid"))
    if k is None or header.get("alg") != k.alg:
        return False
    if k.alg == "Ed25519":                         # fully specified JOSE identifier (RFC 9864)
        return _verifies(lambda: k.key.verify(sig, data))
    if k.alg == "ES256":                           # JWS form: 64 bytes, r || s (RFC 7518 section 3.4)
        if len(sig) != 64:
            return False
        der = encode_dss_signature(int.from_bytes(sig[:32], "big"), int.from_bytes(sig[32:], "big"))
        return _verifies(lambda: k.key.verify(der, data, ec.ECDSA(hashes.SHA256())))
    return False

def verify_naive(public_keys, header, data, sig):
    """Deliberately vulnerable -- laboratory use only. Trusts the header's alg, as early JWT libraries did."""
    alg = header.get("alg")
    if alg == "none":
        return True
    if alg == "HS256":                             # uses the public key bytes as an HMAC secret
        # (raw Ed25519 bytes here; the historical attacks used the PEM text of an RSA public key)
        secret = public_keys[header["kid"]].public_bytes(*RAW)
        return hmac.compare_digest(hmac.new(secret, data, hashlib.sha256).digest(), sig)
    return False
```

The validated runs (2026-11-12) are recorded in the lab's `expected/` directory: 15 of 15 Python experiments behaved as described on `cryptography` 50.0.1 with Python 3.13.18, and 8 of 8 Java checks on OpenJDK 21.0.12.1. Two Java results are worth noting. J03 confirms that the patched runtime rejects the all-zero ECDSA signature in both DER and fixed-length forms. J04 confirms that this JDK accepts the malleable twin signature (*r*, *n* − *s*); that is permitted by the standard, which is exactly why a signature must not be used as an identifier. The runtime has no ML-KEM or ML-DSA, so the Java part uses DHKEM to show the KEM API; the Python part exercises the post-quantum algorithms.

### 4A.10.2 Exercises

1. **Lab 37.** Run the lab. Then add an experiment that shows what happens when a 6-digit one-time code is generated correctly but has no attempt limit: how many guesses does an attacker need on average?
2. **Primitive choice.** For each of these, name the primitive and justify it: a cookie that stores a user's language preference; a cookie that stores the session's user ID; a token passed from an IdP to a partner's application; a reset link sent by email.
3. **Rotation drill.** Using Lab 01's Keycloak realm, add a second signing key, make it active, and show with `validate.py` that tokens signed by both keys verify during the overlap and that tokens signed by the removed key fail afterwards.
4. **Post-quantum sizing.** Estimate the size of an Enterprise One access token signed with ES256 and with ML-DSA-65, and identify every place in the request path where size limits could be exceeded.

### 4A.10.3 Investigation

Study a real JWT validation flaw (for example an `alg` confusion or `kid` injection CVE in a JWT library). Reproduce the faulty check in Lab 37's terms, identify which rule from this chapter it broke, and show the corrected validation step from Figure 4A.2.

### 4A.10.4 Architecture challenge

Plan Enterprise One's migration of token signing from RSA-2048 to ECDSA P-256 and, later, to a post-quantum or hybrid scheme: which issuers move first, how JWKS publication and caching are handled, how relying parties that only support RS256 are accommodated, and what measurements (token sizes, verification latency) decide the timing.

### 4A.10.5 Review questions

1. Why does a MAC not provide non-repudiation, and why does a signature provide only part of it?
2. Why is SHA-256(secret ‖ message) not a MAC, and what should be used instead?
3. What happens if an AES-GCM nonce is repeated under the same key?
4. What does HKDF's `info` parameter achieve?
5. How can two ECDSA signatures reveal a private key, and which two defences remove the risk?
6. Name four things a valid signature does not prove.
7. Why must a verifier not take the algorithm from the token header? What does it do instead?
8. What is CVE-2022-21449, and which check was missing?
9. Why are root CA keys more urgent than access-token signing keys in a post-quantum migration, while TLS key establishment is more urgent than both?
10. What is cryptographic agility, and what does an inventory contribute to it?

## Key takeaways

- Choose primitives by the property needed: hashes for integrity without keys, MACs and AEAD for authenticity between key holders, signatures for authenticity anyone can verify, KEMs and key agreement for establishing keys.
- Most failures are misuse: predictable randomness, repeated nonces, unkeyed hashes as MACs, algorithms chosen by the message, missing input checks.
- A signature proves who signed which bytes — not freshness, audience, presenter or intent; relying parties must check the rest.
- Keys need custody, a purpose, a cryptoperiod, an identifier and a rehearsed rotation.
- Bind the algorithm to the key, keep an inventory, and design for larger keys and signatures: the post-quantum transition has begun with ML-KEM, ML-DSA and hybrid TLS, and NIST's timeline disallows quantum-vulnerable public-key algorithms after 2035.

## Further reading

- NIST SP 800-57 Part 1 Rev. 5, *Recommendation for Key Management: General* — key states, cryptoperiods and security strengths. A sixth revision was in public draft at the time of writing.
- NIST SP 800-227, *Recommendations for Key-Encapsulation Mechanisms* — KEM properties, use and hybrid combination.
- RFC 8725, *JSON Web Token Best Current Practices* — the verification rules this chapter's misuse table relies on.
- Neil Madden, "CVE-2022-21449: Psychic Signatures in Java" (2022) — a clear account of how one missing check broke ECDSA verification.

## Official references

Status checked on 2026-11-12. Full entries are in the bibliography.

*Table 4A.8 — Official references*

| Key | Reference | Status |
|---|---|---|
| [NIST-FIPS-180-4] | Secure Hash Standard (SHS), FIPS 180-4, August 2015 | FIPS (final) |
| [NIST-FIPS-202] | SHA-3 Standard, FIPS 202, August 2015 | FIPS (final) |
| [NIST-FIPS-198-1] | The Keyed-Hash Message Authentication Code (HMAC), FIPS 198-1, July 2008 | FIPS (final) |
| [NIST-FIPS-186-5] | Digital Signature Standard (DSS), FIPS 186-5, February 2023 | FIPS (final) |
| [NIST-SP-800-186] | Recommendations for Discrete Logarithm-based Cryptography: Elliptic Curve Domain Parameters, February 2023 | NIST Final |
| [NIST-FIPS-203] | Module-Lattice-Based Key-Encapsulation Mechanism Standard, FIPS 203, August 2024 | FIPS (final) |
| [NIST-FIPS-204] | Module-Lattice-Based Digital Signature Standard, FIPS 204, August 2024 | FIPS (final) |
| [NIST-FIPS-205] | Stateless Hash-Based Digital Signature Standard, FIPS 205, August 2024 | FIPS (final) |
| [NIST-SP-800-38D] | Recommendation for Block Cipher Modes of Operation: GCM and GMAC, November 2007 | NIST Final |
| [NIST-SP-800-57-1R5] | Recommendation for Key Management: Part 1 — General, Rev. 5, May 2020 (Rev. 6 initial public draft, December 2025) | NIST Final (Rev. 5) |
| [NIST-SP-800-90A-R1] | Recommendation for Random Number Generation Using Deterministic Random Bit Generators, Rev. 1, June 2015 | NIST Final |
| [NIST-SP-800-90B] | Recommendation for the Entropy Sources Used for Random Bit Generation, January 2018 | NIST Final |
| [NIST-SP-800-90C] | Recommendation for Random Bit Generator (RBG) Constructions, September 2025 | NIST Final |
| [NIST-SP-800-56C-R2] | Recommendation for Key-Derivation Methods in Key-Establishment Schemes, Rev. 2, August 2020 | NIST Final |
| [NIST-SP-800-108-R1] | Recommendation for Key Derivation Using Pseudorandom Functions, Rev. 1, August 2022 | NIST Final |
| [NIST-SP-800-185] | SHA-3 Derived Functions: cSHAKE, KMAC, TupleHash and ParallelHash, December 2016 | NIST Final |
| [NIST-FIPS-140-3] | Security Requirements for Cryptographic Modules, FIPS 140-3, March 2019 | FIPS (final) |
| [NIST-SP-800-131A-R2] | Transitioning the Use of Cryptographic Algorithms and Key Lengths, Rev. 2, March 2019 (Rev. 3 initial public draft, October 2024) | NIST Final (Rev. 2) |
| [NIST-SP-800-227] | Recommendations for Key-Encapsulation Mechanisms, September 2025 | NIST Final |
| [NIST-IR-8547] | Transition to Post-Quantum Cryptography Standards, final 27 October 2026 | NIST IR (final) |
| [NIST-HQC-2025] | NIST selects HQC as fifth algorithm for post-quantum encryption, 11 March 2025 (NIST IR 8545) | Selection; draft standard pending |
| [RFC2104] | HMAC: Keyed-Hashing for Message Authentication, February 1997 | Informational |
| [RFC5869] | HMAC-based Extract-and-Expand Key Derivation Function (HKDF), May 2010 | Informational |
| [RFC7748] | Elliptic Curves for Security, January 2016 | Informational |
| [RFC8017] | PKCS #1: RSA Cryptography Specifications Version 2.2, November 2016 | Informational |
| [RFC8032] | Edwards-Curve Digital Signature Algorithm (EdDSA), January 2017 | Informational |
| [RFC8439] | ChaCha20 and Poly1305 for IETF Protocols, June 2018 | Informational |
| [RFC6979] | Deterministic Usage of DSA and ECDSA, August 2013 | Informational |
| [RFC4226] / [RFC6238] | HOTP, December 2005; TOTP, May 2011 | Informational |
| [RFC9068] | JSON Web Token (JWT) Profile for OAuth 2.0 Access Tokens, October 2021 | Proposed Standard |
| [RFC9180] | Hybrid Public Key Encryption (HPKE), February 2022 | Informational |
| [RFC5280] | Internet X.509 PKI Certificate and CRL Profile, May 2008 | Proposed Standard |
| [RFC7518] | JSON Web Algorithms (JWA), May 2015 | Proposed Standard |
| [RFC8725] | JSON Web Token Best Current Practices, February 2020 | BCP 225 |
| [RFC9864] | Fully-Specified Algorithms for JOSE and COSE, October 2025 | Proposed Standard |
| [RFC9964] | ML-DSA for JOSE and COSE, May 2026 | Proposed Standard |
| [RFC9881] | Algorithm Identifiers for ML-DSA in X.509, October 2025 | Proposed Standard |
| [RFC10073] | Composite ML-DSA for Use in X.509 Public Key Infrastructure, November 2026 | Proposed Standard |
| [RFC9935] | Algorithm Identifiers for ML-KEM in X.509, March 2026 | Proposed Standard |
| [RFC9794] | Terminology for Post-Quantum Traditional Hybrid Schemes, June 2025 | Informational |
| [RFC10024] | Post-Quantum Traditional (PQ/T) Hybrid Key Agreement Mechanisms for TLS 1.3, August 2026 | Proposed Standard |
| [CVE-2022-21449] | Oracle Java SE ECDSA signature verification, April 2022 | NVD entry |
| [JEP-452] | OpenJDK: Key Encapsulation Mechanism API (JDK 21) | OpenJDK JEP (delivered) |
| [JEP-496] / [JEP-497] | OpenJDK: ML-KEM and ML-DSA (JDK 24) | OpenJDK JEPs (delivered) |
| [JEP-510] | OpenJDK: Key Derivation Function API (JDK 25) | OpenJDK JEP (delivered) |
