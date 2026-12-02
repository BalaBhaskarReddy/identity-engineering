# TABLE OF CONTENTS — Identity Engineering

**Status:** GENERATED from the chapters by `tools/book_index.py` · **Date:** 2026-12-02 · 70 chapters in 12 parts · 428 numbered tables · 63 listings

Conventions:

- **Chapter numbers are final.** The published (HTML) edition keeps the authoring numbers, including the inserted chapters 4A, 12A, 31A, 40A, 52A and 60A; the Phase 1 plan to renumber for print was dropped (decision 2026-11-24: stable page URLs, and every cross-reference in the text already uses these numbers).
- Every chapter follows the ten-part structure (Why · Foundations · Mental models · Mechanics · End-to-end flows · Failure modes · Trade-offs · Production reality · Security · Practice; `EDITORIAL_GUIDELINES.md` §3). Sections and their subsections are listed; page = file in the HTML edition.
- Regenerate after any heading change: `python3 tools/book_index.py`.

---

## Front matter

- Title page and chapter list — `index.html`
- Preface — `frontmatter/preface.md` (`preface.html`)
- How to use this book, with reading paths and notation and conventions — `frontmatter/how-to-use.md` (`how-to-use.html`)
- Prerequisites — `frontmatter/prerequisites.md` (`prerequisites.html`)
- Protocol primer: OAuth 2.0, OpenID Connect and JWTs — `frontmatter/primer.md` (`primer.html`)
- Detailed contents (generated from this file) — `contents.html`
- Copyright and publication information — `frontmatter/copyright.md` (`copyright.html`)

---

## Part I — Foundations of Digital Identity

### Chapter 1 — Introduction to Digital Identity

*COMPLETE v0.5.3 · exercises · page `ch01.html`*

- 1.1 Why
  - 1.1.1 The problem: trust has lost its anchor
  - 1.1.2 What the evidence says — and what it does not
  - 1.1.3 The incident record: attacks that outlived authentication
  - 1.1.4 The evolution of digital identity
  - 1.1.5 The future of digital identity
- 1.2 Foundations
  - 1.2.1 Where this sits
  - 1.2.2 Before you read
  - 1.2.3 How this book is organized
  - 1.2.4 The canonical diagrams used in this book
- 1.3 Mental models
  - 1.3.1 Identity is a control plane
  - 1.3.2 Every principal is an identity — not only people
  - 1.3.3 Authentication is a moment; access is a continuing decision
  - 1.3.4 Roles, not products
  - 1.3.5 Identity as a security control plane
- 1.4 Mechanics
  - 1.4.1 Layers of an identity architecture
  - 1.4.2 Logical roles versus products
  - 1.4.3 Human and non-human identities in one architecture
- 1.5 End-to-end flows
  - 1.5.1 One request through the layers
- 1.6 Failure modes
  - 1.6.1 How identity programmes fail
  - 1.6.2 Common misconceptions and anti-patterns
- 1.7 Trade-offs
  - 1.7.1 The decisions this book equips you to make
  - 1.7.2 When not to use it
- 1.8 Production reality
  - 1.8.1 Profile
  - 1.8.2 Principles
  - 1.8.3 Context
- 1.9 Security
  - 1.9.1 The identity attack surface
- 1.10 Practice
  - 1.10.1 Exercises
  - 1.10.2 Investigation
  - 1.10.3 Architecture challenge
  - 1.10.4 Review questions

### Chapter 2 — Identity, Authentication, Authorization and Accountability

*COMPLETE v0.4.2 · exercises · page `ch02.html`*

- 2.1 Why
  - 2.1.1 Historical background
  - 2.1.2 Problems being solved
- 2.2 Foundations
  - 2.2.1 Where this sits
  - 2.2.2 Before you read
  - 2.2.3 Key terms
- 2.3 Mental models
  - 2.3.1 Five functions, never one
  - 2.3.2 Assurance is three numbers, not one
  - 2.3.3 Every action has a subject and an actor
  - 2.3.4 Architecture: the access chain
- 2.4 Mechanics
  - 2.4.1 Entities, identities, identifiers and attributes
  - 2.4.2 Identification
  - 2.4.3 Authentication
  - 2.4.4 Identity proofing is not authentication
  - 2.4.5 Authorization
  - 2.4.6 Enforcement and the reference monitor
  - 2.4.7 Access-control models in one paragraph
  - 2.4.8 Accounting, auditing and accountability
  - 2.4.9 What a signature proves: non-repudiation and cryptographic authorization
  - 2.4.10 Trust establishment
  - 2.4.11 Identity assurance
- 2.5 End-to-end flows
  - 2.5.1 The identity lifecycle
  - 2.5.2 Delegation and the actor problem
  - 2.5.3 The access chain for one request: a complete walkthrough
- 2.6 Failure modes
  - 2.6.1 Operational failure modes
  - 2.6.2 Common mistakes and anti-patterns
- 2.7 Trade-offs
  - 2.7.1 Comparison with alternative models
  - 2.7.2 Architecture decision guidance
  - 2.7.3 When not to use it
- 2.8 Production reality
  - 2.8.1 Enterprise architecture patterns
  - 2.8.2 Production deployment considerations
  - 2.8.3 Monitoring and observability
- 2.9 Security
  - 2.9.1 Security threat model
  - 2.9.2 Attack scenarios
  - 2.9.3 Defensive controls
- 2.10 Practice
  - 2.10.1 Practical implementation
  - 2.10.2 Exercises
  - 2.10.3 Investigation
  - 2.10.4 Architecture challenge
  - 2.10.5 Review questions

### Chapter 3 — Types of Digital Identity

*COMPLETE v0.4.2 · exercises · page `ch03.html`*

- 3.1 Why
  - 3.1.1 Historical background
  - 3.1.2 Problems being solved
- 3.2 Foundations
  - 3.2.1 Where this sits
  - 3.2.2 Before you read
  - 3.2.3 Key terms
- 3.3 Mental models
  - 3.3.1 A type is a bundle of lifecycle, credential and assurance decisions
  - 3.3.2 Every non-human identity needs a human owner
  - 3.3.3 The type decides which plane issues the credential
  - 3.3.4 Dimensions of classification
- 3.4 Mechanics
  - 3.4.1 Workforce identity
  - 3.4.2 Consumer identity
  - 3.4.3 Partner identity
  - 3.4.4 Privileged identity
  - 3.4.5 Application identity
  - 3.4.6 Service accounts
  - 3.4.7 Machine identity
  - 3.4.8 Device identity
  - 3.4.9 Workload identity
  - 3.4.10 API identity
  - 3.4.11 AI agent identity
  - 3.4.12 Decentralized identity
  - 3.4.13 Architecture: identity types and the planes that issue them
  - 3.4.14 Assurance by identity type
- 3.5 End-to-end flows
  - 3.5.1 Lifecycle by identity type
  - 3.5.2 Classifying a principal
  - 3.5.3 One service, several identities: a complete walkthrough
- 3.6 Failure modes
  - 3.6.1 How identity typing fails in practice
  - 3.6.2 Common mistakes and anti-patterns
- 3.7 Trade-offs
  - 3.7.1 Decisions
  - 3.7.2 When not to use it
- 3.8 Production reality
  - 3.8.1 Enterprise architecture patterns
  - 3.8.2 Operations and monitoring
- 3.9 Security
  - 3.9.1 Security threat model
  - 3.9.2 Attack scenarios
- 3.10 Practice
  - 3.10.1 Practical implementation: an inventory that knows about types
  - 3.10.2 Exercises
  - 3.10.3 Investigation
  - 3.10.4 Architecture challenge
  - 3.10.5 Review questions

### Chapter 4 — Identity Architecture and Ecosystem

*COMPLETE v0.4.4 · Lab 01 · page `ch04.html`*

- 4.1 Why
  - 4.1.1 Historical background
  - 4.1.2 Problems being solved
- 4.2 Foundations
  - 4.2.1 Where this sits
  - 4.2.2 Before you read
  - 4.2.3 Key terms
- 4.3 Mental models
  - 4.3.1 Roles, not products
  - 4.3.2 Trust is a directed graph with keys on the edges
  - 4.3.3 Decide in the control plane, enforce in the data plane
  - 4.3.4 Design for bounded failure
- 4.4 Mechanics
  - 4.4.1 Sources, directories and credential stores
  - 4.4.2 Verifiers and identity providers
  - 4.4.3 Authorization servers and resource servers
  - 4.4.4 Brokers
  - 4.4.5 Decision and enforcement points
  - 4.4.6 Trust authorities and key custody
  - 4.4.7 Signals
  - 4.4.8 Mapping Enterprise One's components to roles
  - 4.4.9 Deployable services and failure domains
  - 4.4.10 Kinds of trust relationship
- 4.5 End-to-end flows
  - 4.5.1 One request, many roles
  - 4.5.2 Following a failure
- 4.6 Failure modes
  - 4.6.1 Operational failure modes
  - 4.6.2 Designing for bounded failure
  - 4.6.3 Common mistakes and anti-patterns
- 4.7 Trade-offs
  - 4.7.1 Comparison: products versus roles
  - 4.7.2 Architecture decision guidance
  - 4.7.3 When not to use it
- 4.8 Production reality
  - 4.8.1 Architecture patterns
  - 4.8.2 Operations and monitoring
- 4.9 Security
- 4.10 Practice
  - 4.10.1 Practical implementation: Lab 01
  - 4.10.2 Exercises
  - 4.10.3 Investigation
  - 4.10.4 Architecture challenge
  - 4.10.5 Review questions

### Chapter 4A — Cryptographic Foundations for Identity Engineering

*COMPLETE v0.4.2 · Lab 37 · page `ch04a.html`*

- 4A.1 Why
  - 4A.1.1 Historical background
  - 4A.1.2 Problems being solved
- 4A.2 Foundations
  - 4A.2.1 Where this sits
  - 4A.2.2 Before you read
  - 4A.2.3 Key terms
- 4A.3 Mental models
  - 4A.3.1 Cryptography moves trust, it does not create it
  - 4A.3.2 Algorithms are rarely the weak point; usage is
  - 4A.3.3 Every key has a lifecycle
  - 4A.3.4 Security goals
  - 4A.3.5 What a digital signature proves
- 4A.4 Mechanics
  - 4A.4.1 Randomness
  - 4A.4.2 Hash functions
  - 4A.4.3 Message authentication codes
  - 4A.4.4 Symmetric encryption and AEAD
  - 4A.4.5 Key derivation
  - 4A.4.6 Asymmetric cryptography: RSA, ECDSA and EdDSA
  - 4A.4.7 Key agreement and key encapsulation
  - 4A.4.8 Key generation, storage and hardware protection
  - 4A.4.9 Algorithm identifiers and negotiation
  - 4A.4.10 Cryptographic agility
- 4A.5 End-to-end flows
  - 4A.5.1 Public-key validation and trust anchors
  - 4A.5.2 Key rotation and revocation
  - 4A.5.3 One signed token, from key custody to verification: a complete walkthrough
- 4A.6 Failure modes
  - 4A.6.1 Operational failure modes
  - 4A.6.2 Misuse patterns in identity systems
  - 4A.6.3 Common mistakes and anti-patterns
- 4A.7 Trade-offs
  - 4A.7.1 Selecting primitives
  - 4A.7.2 Comparison of signature algorithms for identity tokens
  - 4A.7.3 Architecture decision guidance
  - 4A.7.4 When not to use it
- 4A.8 Production reality
  - 4A.8.1 Architecture: Enterprise One's cryptographic estate
  - 4A.8.2 Cryptographic agility at Enterprise One
  - 4A.8.3 Operations and monitoring
- 4A.9 Security
  - 4A.9.1 Security threat model
  - 4A.9.2 The post-quantum threat model
- 4A.10 Practice
  - 4A.10.1 Practical implementation: Lab 37
  - 4A.10.2 Exercises
  - 4A.10.3 Investigation
  - 4A.10.4 Architecture challenge
  - 4A.10.5 Review questions

## Part II — Modern Authentication Engineering

### Chapter 5 — Authentication Fundamentals

*COMPLETE v0.3.3 · exercises · page `ch05.html`*

- 5.1 Why
  - 5.1.1 Historical background
  - 5.1.2 Problems being solved
- 5.2 Foundations
  - 5.2.1 Where this sits
  - 5.2.2 Before you read
  - 5.2.3 Key terms
- 5.3 Mental models
  - 5.3.1 Authentication is evidence, not identity
  - 5.3.2 Factors are about independence
  - 5.3.3 Phishing resistance is a property of the protocol
  - 5.3.4 Assurance is a ceiling, not a guarantee
- 5.4 Mechanics
  - 5.4.1 Factors and authenticator types
  - 5.4.2 Authenticator assurance levels
  - 5.4.3 Phishing resistance
  - 5.4.4 Authentication protocols and boundaries
- 5.5 End-to-end flows
  - 5.5.1 The credential lifecycle
  - 5.5.2 A sign-in, end to end
- 5.6 Failure modes
  - 5.6.1 Errors and failure handling
  - 5.6.2 Operational failure modes
  - 5.6.3 Common mistakes
- 5.7 Trade-offs
  - 5.7.1 Decisions
  - 5.7.2 Usability, accessibility and inclusion
  - 5.7.3 When not to use it
- 5.8 Production reality
  - 5.8.1 Architecture at Enterprise One
  - 5.8.2 Operations and monitoring
- 5.9 Security
- 5.10 Practice
  - 5.10.1 Exercises
  - 5.10.2 Investigation
  - 5.10.3 Architecture challenge
  - 5.10.4 Review questions

### Chapter 6 — Passwords and Passwordless Authentication

*COMPLETE v0.3.2 · Lab 02 · page `ch06.html`*

- 6.1 Why
  - 6.1.1 Historical background
  - 6.1.2 Problems being solved
- 6.2 Foundations
  - 6.2.1 Where this sits
  - 6.2.2 Before you read
  - 6.2.3 Key terms
- 6.3 Mental models
  - 6.3.1 The verifier stores a puzzle, not the password
  - 6.3.2 Two attackers, two defences
  - 6.3.3 Length beats rules
  - 6.3.4 Passwordless means no shared secret anywhere
- 6.4 Mechanics
  - 6.4.1 Storing passwords
  - 6.4.2 Password policy under NIST SP 800-63B-4
  - 6.4.3 Breached-password screening
  - 6.4.4 Defending against guessing at scale
- 6.5 End-to-end flows
  - 6.5.1 Password sign-in at the customer IdP
  - 6.5.2 Passwordless architecture
  - 6.5.3 A password sign-in, end to end: a complete walkthrough
- 6.6 Failure modes
  - 6.6.1 Operational failure modes
  - 6.6.2 Common mistakes
- 6.7 Trade-offs
  - 6.7.1 Decisions
  - 6.7.2 Password managers
  - 6.7.3 When not to use it
- 6.8 Production reality
  - 6.8.1 Architecture at Enterprise One
  - 6.8.2 Operations and monitoring
- 6.9 Security
- 6.10 Practice
  - 6.10.1 Practical implementation: Lab 02
  - 6.10.2 Exercises
  - 6.10.3 Investigation
  - 6.10.4 Architecture challenge
  - 6.10.5 Review questions

### Chapter 7 — Multi-Factor and Adaptive Authentication

*COMPLETE v0.3.3 · Lab 03 · page `ch07.html`*

- 7.1 Why
  - 7.1.1 Historical background
  - 7.1.2 Problems being solved
- 7.2 Foundations
  - 7.2.1 Where this sits
  - 7.2.2 Before you read
  - 7.2.3 Key terms
- 7.3 Mental models
  - 7.3.1 A second factor that can be relayed is a speed bump
  - 7.3.2 The user is part of the protocol — design for tired users
  - 7.3.3 Adaptive authentication decides *when*, not *whether*
  - 7.3.4 Assurance belongs to the action, not the session
- 7.4 Mechanics
  - 7.4.1 One-time passwords
  - 7.4.2 SMS and voice codes
  - 7.4.3 Push approval and number matching
  - 7.4.4 Adaptive authentication
- 7.5 End-to-end flows
  - 7.5.1 Step-up and RFC 9470
  - 7.5.2 Adaptive sign-in and payment step-up: a complete walkthrough
- 7.6 Failure modes
  - 7.6.1 Operational failure modes
  - 7.6.2 Common mistakes
- 7.7 Trade-offs
  - 7.7.1 Decisions
  - 7.7.2 When not to use it
- 7.8 Production reality
  - 7.8.1 Architecture at Enterprise One
  - 7.8.2 Operations and monitoring
- 7.9 Security
- 7.10 Practice
  - 7.10.1 Practical implementation: Lab 03
  - 7.10.2 Exercises
  - 7.10.3 Investigation
  - 7.10.4 Architecture challenge
  - 7.10.5 Review questions

### Chapter 8 — FIDO2, WebAuthn, CTAP and Passkeys

*COMPLETE v0.3.2 · Lab 04 · page `ch08.html`*

- 8.1 Why
  - 8.1.1 Historical background
  - 8.1.2 Problems being solved
- 8.2 Foundations
  - 8.2.1 Where this sits
  - 8.2.2 Before you read
  - 8.2.3 Key terms
- 8.3 Mental models
  - 8.3.1 The browser is the notary
  - 8.3.2 One key pair per site, public half only on the server
  - 8.3.3 The gesture unlocks; the key authenticates
  - 8.3.4 Where the key lives decides recovery and assurance
- 8.4 Mechanics
  - 8.4.1 Architecture
  - 8.4.2 Public-key credentials and authenticator data
  - 8.4.3 Origin binding and the RP ID
  - 8.4.4 Relying-party verification
  - 8.4.5 Attestation and the FIDO Metadata Service
  - 8.4.6 Synced and device-bound passkeys
  - 8.4.7 WebAuthn Level 3 changes
- 8.5 End-to-end flows
  - 8.5.1 The ceremonies
  - 8.5.2 The passkey lifecycle
  - 8.5.3 Flagship scenario FS-02 — passkey sign-in: a complete walkthrough
- 8.6 Failure modes
  - 8.6.1 Operational failure modes
  - 8.6.2 Common mistakes
- 8.7 Trade-offs
  - 8.7.1 Decisions
  - 8.7.2 Comparison with alternatives
  - 8.7.3 When not to use it
- 8.8 Production reality
  - 8.8.1 Architecture at Enterprise One
  - 8.8.2 Operations and monitoring
- 8.9 Security
- 8.10 Practice
  - 8.10.1 Practical implementation: Lab 04
  - 8.10.2 Exercises
  - 8.10.3 Investigation
  - 8.10.4 Architecture challenge
  - 8.10.5 Review questions

### Chapter 9 — Biometrics and Hardware-Backed Authentication

*COMPLETE v0.3.2 · exercises · page `ch09.html`*

- 9.1 Why
  - 9.1.1 Historical background
  - 9.1.2 Problems being solved
- 9.2 Foundations
  - 9.2.1 Where this sits
  - 9.2.2 Before you read
  - 9.2.3 Key terms
- 9.3 Mental models
  - 9.3.1 A biometric is a local gate, not a secret
  - 9.3.2 One threshold, two errors — and attacks are a third axis
  - 9.3.3 Hardware changes theft into misuse
  - 9.3.4 Trust what you can attest
- 9.4 Mechanics
  - 9.4.1 Modalities
  - 9.4.2 Templates and match-on-device
  - 9.4.3 Errors and the threshold
  - 9.4.4 Liveness and presentation attack detection
  - 9.4.5 Certification and policy thresholds
  - 9.4.6 Hardware that holds keys
- 9.5 End-to-end flows
  - 9.5.1 Key attestation
  - 9.5.2 Approving a payment with a hardware-bound app key: a complete walkthrough
- 9.6 Failure modes
  - 9.6.1 Operational failure modes
  - 9.6.2 Common mistakes
- 9.7 Trade-offs
  - 9.7.1 Decisions
  - 9.7.2 When not to use it
- 9.8 Production reality
  - 9.8.1 Architecture at Enterprise One
  - 9.8.2 Operations and monitoring
- 9.9 Security
- 9.10 Practice
  - 9.10.1 Practical implementation
  - 9.10.2 Exercises
  - 9.10.3 Investigation
  - 9.10.4 Architecture challenge
  - 9.10.5 Review questions

### Chapter 10 — Sessions, Cookies and Authentication State After Login

*COMPLETE v0.3.3 · Lab 09 · page `ch10.html`*

- 10.1 Why
  - 10.1.1 Historical background
  - 10.1.2 Problems being solved
- 10.2 Foundations
  - 10.2.1 Where this sits
  - 10.2.2 Before you read
  - 10.2.3 Key terms
- 10.3 Mental models
  - 10.3.1 Authentication is a moment; the session is the asset
  - 10.3.2 Bearer state works for whoever holds it
  - 10.3.3 Secrets the page can read belong to every script on the page
  - 10.3.4 Three layers, three lifetimes
- 10.4 Mechanics
  - 10.4.1 Three layers of state
  - 10.4.2 Cookies done properly
  - 10.4.3 Where to keep tokens: RFC 10017
  - 10.4.4 Lifetimes, idle limits and reauthentication
  - 10.4.5 Binding sessions to the device
  - 10.4.6 Mobile apps and APIs
- 10.5 End-to-end flows
  - 10.5.1 Logout and revocation across single sign-on
  - 10.5.2 A day in a session
  - 10.5.3 Flagship scenario FS-09 — a compromised refresh token is detected and revoked: a complete walkthrough
- 10.6 Failure modes
  - 10.6.1 Operational failure modes
  - 10.6.2 Common mistakes
- 10.7 Trade-offs
  - 10.7.1 Decisions
  - 10.7.2 When not to use it
- 10.8 Production reality
  - 10.8.1 Architecture at Enterprise One
  - 10.8.2 Operations and monitoring
- 10.9 Security
- 10.10 Practice
  - 10.10.1 Practical implementation: Lab 09
  - 10.10.2 Exercises
  - 10.10.3 Investigation
  - 10.10.4 Architecture challenge
  - 10.10.5 Review questions

### Chapter 11 — Identity Proofing, Enrollment and Recovery

*COMPLETE v0.3.2 · exercises · page `ch11.html`*

- 11.1 Why
  - 11.1.1 Historical background
  - 11.1.2 Problems being solved
- 11.2 Foundations
  - 11.2.1 Where this sits
  - 11.2.2 Before you read
  - 11.2.3 Key terms
- 11.3 Mental models
  - 11.3.1 Proofing is the root of every later authentication
  - 11.3.2 Verify signatures, not pictures
  - 11.3.3 Recovery is authentication by another name
  - 11.3.4 The help desk is a protocol with a human in it
- 11.4 Mechanics
  - 11.4.1 The SP 800-63A-4 model
  - 11.4.2 Biometrics and documents in proofing
  - 11.4.3 Injection attacks and deepfakes
  - 11.4.4 Digital evidence: wallets and mobile driving licences
- 11.5 End-to-end flows
  - 11.5.1 Enrollment: binding authenticators
  - 11.5.2 Recovery
  - 11.5.3 The help desk
  - 11.5.4 Recovering a high-value account that lost everything: a complete walkthrough
- 11.6 Failure modes
  - 11.6.1 Operational failure modes
  - 11.6.2 Common mistakes
- 11.7 Trade-offs
  - 11.7.1 Decisions
  - 11.7.2 When not to use it
- 11.8 Production reality
  - 11.8.1 Regulation for fintech onboarding
  - 11.8.2 Architecture at Enterprise One
  - 11.8.3 Operations and monitoring
- 11.9 Security
- 11.10 Practice
  - 11.10.1 Practical implementation
  - 11.10.2 Exercises
  - 11.10.3 Investigation
  - 11.10.4 Architecture challenge
  - 11.10.5 Review questions

## Part III — Federation and Authentication Protocols

### Chapter 12 — SAML 2.0

*COMPLETE v0.3.2 · Lab 07 · page `ch12.html`*

- 12.1 Why
  - 12.1.1 Historical background
  - 12.1.2 Problems being solved
- 12.2 Foundations
  - 12.2.1 Where this sits
  - 12.2.2 Before you read
  - 12.2.3 Key terms
- 12.3 Mental models
  - 12.3.1 The browser is a courier, not a trusted party
  - 12.3.2 Signed is not the same as read
  - 12.3.3 Trust lives in metadata
  - 12.3.4 An assertion is a ticket, not a session
- 12.4 Mechanics
  - 12.4.1 Architecture: four building blocks
  - 12.4.2 Assertions and statements
  - 12.4.3 Metadata
  - 12.4.4 XML Signature and XML Encryption
- 12.5 End-to-end flows
  - 12.5.1 Protocols, bindings and profiles
  - 12.5.2 Single Logout
  - 12.5.3 SP-initiated SSO to an internal application: a complete walkthrough
- 12.6 Failure modes
  - 12.6.1 Operational failure modes
  - 12.6.2 Common mistakes
- 12.7 Trade-offs
  - 12.7.1 Decisions
  - 12.7.2 Comparison with OpenID Connect
  - 12.7.3 When not to use it
- 12.8 Production reality
  - 12.8.1 Architecture at Enterprise One
  - 12.8.2 Operations and monitoring
- 12.9 Security
  - 12.9.1 SAML security vulnerabilities
- 12.10 Practice
  - 12.10.1 Practical implementation: Lab 07
  - 12.10.2 Exercises
  - 12.10.3 Investigation
  - 12.10.4 Architecture challenge
  - 12.10.5 Review questions

### Chapter 12A — Tokens and Assertions: JWT and the JOSE Family

*COMPLETE v0.2.2 · Lab 38 · page `ch12a.html`*

- 12A.1 Why
  - 12A.1.1 Historical background
  - 12A.1.2 Problems being solved
- 12A.2 Foundations
  - 12A.2.1 Where this sits
  - 12A.2.2 Before you read
  - 12A.2.3 Key terms
- 12A.3 Mental models
  - 12A.3.1 A JWT is a letter with a seal, not a sealed envelope
  - 12A.3.2 The header is the attacker's input
  - 12A.3.3 Every JWT kind needs its own lock
  - 12A.3.4 Self-contained means hard to take back
- 12A.4 Mechanics
  - 12A.4.1 JSON Web Signature
  - 12A.4.2 JSON Web Algorithms
  - 12A.4.3 JSON Web Encryption
  - 12A.4.4 JSON Web Keys, key sets and thumbprints
  - 12A.4.5 JWT claims and explicit typing
  - 12A.4.6 The validation algorithm
  - 12A.4.7 CBOR, COSE and CWT
- 12A.5 End-to-end flows
  - 12A.5.1 An access token from issuance to use, with key rotation
  - 12A.5.2 Attacks against a validator
  - 12A.5.3 One access token from issuance to revocation: a complete walkthrough
- 12A.6 Failure modes
  - 12A.6.1 Operational failure modes
  - 12A.6.2 Common mistakes
- 12A.7 Trade-offs
  - 12A.7.1 Decisions
  - 12A.7.2 Comparison with alternatives
  - 12A.7.3 When not to use it
- 12A.8 Production reality
  - 12A.8.1 Architecture at Enterprise One
  - 12A.8.2 Operations and monitoring
- 12A.9 Security
  - 12A.9.1 JWT attack catalogue
- 12A.10 Practice
  - 12A.10.1 Practical implementation: Lab 38
  - 12A.10.2 Exercises
  - 12A.10.3 Investigation
  - 12A.10.4 Architecture challenge
  - 12A.10.5 Review questions

### Chapter 13 — OAuth 2.0 Architecture and Fundamentals

*COMPLETE v0.2.2 · Lab 05 · page `ch13.html`*

- 13.1 Why
  - 13.1.1 Historical background
  - 13.1.2 Problems being solved
- 13.2 Foundations
  - 13.2.1 Where this sits
  - 13.2.2 Before you read
  - 13.2.3 Key terms
- 13.3 Mental models
  - 13.3.1 A valet key, not a master key
  - 13.3.2 Front channel for consent, back channel for tokens
  - 13.3.3 The authorization server is the only party that knows everything
  - 13.3.4 OAuth is delegation, not authentication
- 13.4 Mechanics
  - 13.4.1 Architecture and roles
  - 13.4.2 Client types and registration
  - 13.4.3 Client authentication
  - 13.4.4 The authorization code grant with PKCE
  - 13.4.5 Other grants
  - 13.4.6 Scopes, resources and access tokens
  - 13.4.7 Refresh tokens
  - 13.4.8 Authorization server metadata
- 13.5 End-to-end flows
  - 13.5.1 The grants step by step
  - 13.5.2 Token lifecycle
  - 13.5.3 The web banking BFF calls an API: a complete walkthrough
- 13.6 Failure modes
  - 13.6.1 Operational failure modes
  - 13.6.2 Common mistakes
- 13.7 Trade-offs
  - 13.7.1 Decisions
  - 13.7.2 Comparison with alternatives
  - 13.7.3 When not to use it
- 13.8 Production reality
  - 13.8.1 Architecture at Enterprise One
  - 13.8.2 Operations and monitoring
- 13.9 Security
- 13.10 Practice
  - 13.10.1 Practical implementation: Lab 05
  - 13.10.2 Exercises
  - 13.10.3 Investigation
  - 13.10.4 Architecture challenge
  - 13.10.5 Review questions

### Chapter 14 — Modern OAuth 2.0 Security

*COMPLETE v0.2.2 · Lab 05, Lab 18 (introduced) · page `ch14.html`*

- 14.1 Why
  - 14.1.1 Historical background
  - 14.1.2 Problems being solved
- 14.2 Foundations
  - 14.2.1 Where this sits
  - 14.2.2 Before you read
  - 14.2.3 Key terms
- 14.3 Mental models
  - 14.3.1 Every artifact must be bound to its rightful holder
  - 14.3.2 Move parameters out of the front channel
  - 14.3.3 Prove possession, do not present secrets
  - 14.3.4 Validate the response, not just the token
- 14.4 Mechanics
  - 14.4.1 PKCE
  - 14.4.2 Redirect URI security and authorization response validation
  - 14.4.3 PAR and JAR
  - 14.4.4 DPoP
  - 14.4.5 Mutual TLS: client authentication and certificate-bound tokens
  - 14.4.6 Client authentication with Private Key JWT
  - 14.4.7 The Security BCP and OAuth 2.1
- 14.5 End-to-end flows
  - 14.5.1 The hardened mobile flow
  - 14.5.2 Attacks against three profiles
  - 14.5.3 Flagship scenario FS-04 — a mobile app calls a backend API: a complete walkthrough
- 14.6 Failure modes
  - 14.6.1 Operational failure modes
  - 14.6.2 Common mistakes
- 14.7 Trade-offs
  - 14.7.1 Decisions
  - 14.7.2 Comparison with alternatives
  - 14.7.3 When not to use it
- 14.8 Production reality
  - 14.8.1 Architecture at Enterprise One
  - 14.8.2 Operations and monitoring
- 14.9 Security
- 14.10 Practice
  - 14.10.1 Practical implementation: Lab 05 (hardening)
  - 14.10.2 Exercises
  - 14.10.3 Investigation
  - 14.10.4 Architecture challenge
  - 14.10.5 Review questions

### Chapter 15 — Advanced OAuth Capabilities

*COMPLETE v0.2.3 · Lab 50 · page `ch15.html`*

- 15.1 Why
  - 15.1.1 Historical background
  - 15.1.2 Problems being solved
- 15.2 Foundations
  - 15.2.1 Where this sits
  - 15.2.2 Before you read
  - 15.2.3 Key terms
- 15.3 Mental models
  - 15.3.1 Exchange, never forward
  - 15.3.2 Authority narrows as it travels
  - 15.3.3 Scopes name kinds of access, RAR names the transaction
  - 15.3.4 The domain that owns the resource decides
- 15.4 Mechanics
  - 15.4.1 Token exchange (RFC 8693)
  - 15.4.2 On-behalf-of and delegation patterns
  - 15.4.3 Resource indicators and Rich Authorization Requests
  - 15.4.4 Introspection, JWT introspection responses and revocation
  - 15.4.5 Client registration at scale
  - 15.4.6 Client assertions and attestation-based client authentication
  - 15.4.7 Protected resource metadata
  - 15.4.8 Cross-domain authorization and identity chaining
  - 15.4.9 GNAP as an alternative
- 15.5 End-to-end flows
  - 15.5.1 A customer-facing agent pays a bill
  - 15.5.2 Identity chaining to a partner bank: a complete walkthrough
- 15.6 Failure modes
  - 15.6.1 Operational failure modes
  - 15.6.2 Common mistakes
- 15.7 Trade-offs
  - 15.7.1 Decisions
  - 15.7.2 Comparison with alternatives
  - 15.7.3 When not to use it
- 15.8 Production reality
  - 15.8.1 Architecture at Enterprise One
  - 15.8.2 Operations and monitoring
- 15.9 Security
- 15.10 Practice
  - 15.10.1 Practical implementation: Lab 50
  - 15.10.2 Exercises
  - 15.10.3 Investigation
  - 15.10.4 Architecture challenge
  - 15.10.5 Review questions

### Chapter 16 — OpenID Connect

*COMPLETE v0.2.3 · Lab 06 · page `ch16.html`*

- 16.1 Why
  - 16.1.1 Historical background
  - 16.1.2 Problems being solved
- 16.2 Foundations
  - 16.2.1 Where this sits
  - 16.2.2 Before you read
  - 16.2.3 Key terms
- 16.3 Mental models
  - 16.3.1 Access token for the API, ID token for the client
  - 16.3.2 The ID token answers four questions
  - 16.3.3 Identity is (issuer, subject)
  - 16.3.4 There are two sessions, and logout must reach both
- 16.4 Mechanics
  - 16.4.1 Architecture
  - 16.4.2 The authentication request
  - 16.4.3 The ID token and its validation
  - 16.4.4 Claims, scopes and UserInfo
  - 16.4.5 Flows: code, and the history of implicit and hybrid
  - 16.4.6 Discovery, JWKS and dynamic registration
  - 16.4.7 Session management and logout
- 16.5 End-to-end flows
  - 16.5.1 Signing in
  - 16.5.2 Logging out everywhere
  - 16.5.3 A workforce sign-in with OpenID Connect: a complete walkthrough
- 16.6 Failure modes
  - 16.6.1 Operational failure modes
  - 16.6.2 Common mistakes
- 16.7 Trade-offs
  - 16.7.1 Decisions
  - 16.7.2 Comparison with alternatives
  - 16.7.3 When not to use it
- 16.8 Production reality
  - 16.8.1 Architecture at Enterprise One
  - 16.8.2 Operations and monitoring
- 16.9 Security
- 16.10 Practice
  - 16.10.1 Practical implementation: Lab 06
  - 16.10.2 Exercises
  - 16.10.3 Investigation
  - 16.10.4 Architecture challenge
  - 16.10.5 Review questions

### Chapter 17 — Enterprise Federation and Single Sign-On

*COMPLETE v0.2.3 · Lab 08 · page `ch17.html`*

- 17.1 Why
  - 17.1.1 Historical background
  - 17.1.2 Problems being solved
- 17.2 Foundations
  - 17.2.1 Where this sits
  - 17.2.2 Before you read
  - 17.2.3 Key terms
- 17.3 Mental models
  - 17.3.1 Federation is outsourced authentication, not outsourced authorization
  - 17.3.2 Every IdP is authoritative for some users and none of the others
  - 17.3.3 A broker concentrates trust and risk
  - 17.3.4 Federations end
- 17.4 Mechanics
  - 17.4.1 Federation architectures
  - 17.4.2 Trust establishment
  - 17.4.3 Cross-domain authentication: SP-initiated and IdP-initiated
  - 17.4.4 Identity brokering and federation gateways
  - 17.4.5 Home realm discovery and multiple identity providers
  - 17.4.6 Account linking
  - 17.4.7 B2B federation
  - 17.4.8 Federation lifecycle and trust management
- 17.5 End-to-end flows
  - 17.5.1 A partner user signs in through the broker
  - 17.5.2 Trust topologies compared
  - 17.5.3 Flagship scenario FS-03 — accessing an enterprise SaaS application through federation: a complete walkthrough
- 17.6 Failure modes
  - 17.6.1 Operational failure modes
  - 17.6.2 Common mistakes
- 17.7 Trade-offs
  - 17.7.1 Decisions
  - 17.7.2 Comparison with alternatives
  - 17.7.3 When not to use it
- 17.8 Production reality
  - 17.8.1 Architecture at Enterprise One
  - 17.8.2 Operations and monitoring
- 17.9 Security
- 17.10 Practice
  - 17.10.1 Practical implementation: Lab 08
  - 17.10.2 Exercises
  - 17.10.3 Investigation
  - 17.10.4 Architecture challenge
  - 17.10.5 Review questions

### Chapter 18 — Legacy and Network Authentication Protocols

*COMPLETE v0.2.3 · Lab 49 · page `ch18.html`*

- 18.1 Why
  - 18.1.1 Historical background
  - 18.1.2 Problems being solved
- 18.2 Foundations
  - 18.2.1 Where this sits
  - 18.2.2 Before you read
  - 18.2.3 Key terms
- 18.3 Mental models
  - 18.3.1 Kerberos is a ticket office with symmetric keys
  - 18.3.2 A password-derived key is a password
  - 18.3.3 NTLM proves possession of a hash, to anyone, for anything
  - 18.3.4 Network AAA protocols trusted the network
- 18.4 Mechanics
  - 18.4.1 Kerberos: KDC, TGTs and service tickets
  - 18.4.2 Active Directory
  - 18.4.3 LDAP and LDAPS
  - 18.4.4 NTLM and its security limitations
  - 18.4.5 RADIUS
  - 18.4.6 TACACS+
- 18.5 End-to-end flows
  - 18.5.1 Kerberos, and the attacks on it
  - 18.5.2 Modernising a legacy application
  - 18.5.3 A legacy application behind the access proxy: a complete walkthrough
- 18.6 Failure modes
  - 18.6.1 Operational failure modes
  - 18.6.2 Common mistakes
- 18.7 Trade-offs
  - 18.7.1 Decisions
  - 18.7.2 Comparison with alternatives
  - 18.7.3 When not to use it
- 18.8 Production reality
  - 18.8.1 Architecture at Enterprise One
  - 18.8.2 Operations and monitoring
- 18.9 Security
- 18.10 Practice
  - 18.10.1 Practical implementation: Lab 49
  - 18.10.2 Exercises
  - 18.10.3 Investigation
  - 18.10.4 Architecture challenge
  - 18.10.5 Review questions

### Chapter 19 — SCIM and Identity Provisioning

*COMPLETE v0.2.3 · Lab 46 · page `ch19.html`*

- 19.1 Why
  - 19.1.1 Historical background
  - 19.1.2 Problems being solved
- 19.2 Foundations
  - 19.2.1 Where this sits
  - 19.2.2 Before you read
  - 19.2.3 Key terms
- 19.3 Mental models
  - 19.3.1 Provisioning is the lifecycle; federation is the moment
  - 19.3.2 The source of truth flows one way
  - 19.3.3 Deprovisioning is not finished when the account is disabled
  - 19.3.4 The provisioning channel is a privileged channel
- 19.4 Mechanics
  - 19.4.1 SCIM architecture and endpoints
  - 19.4.2 Schemas: Users, Groups and extensions
  - 19.4.3 Filters, sorting and pagination
  - 19.4.4 PATCH and Bulk
  - 19.4.5 Errors
- 19.5 End-to-end flows
  - 19.5.1 Provisioning, deprovisioning and synchronisation
  - 19.5.2 Integration patterns
  - 19.5.3 Flagship scenario FS-01 — a new employee joins: a complete walkthrough
  - 19.5.4 Flagship scenario FS-08 — an employee leaves and access is revoked everywhere: a complete walkthrough
- 19.6 Failure modes
  - 19.6.1 Operational failure modes
  - 19.6.2 Common mistakes
- 19.7 Trade-offs
  - 19.7.1 Decisions
  - 19.7.2 Comparison with alternatives
  - 19.7.3 When not to use it
- 19.8 Production reality
  - 19.8.1 Architecture at Enterprise One
  - 19.8.2 Operations and monitoring
- 19.9 Security
- 19.10 Practice
  - 19.10.1 Practical implementation: Lab 46
  - 19.10.2 Exercises
  - 19.10.3 Investigation
  - 19.10.4 Architecture challenge
  - 19.10.5 Review questions

### Chapter 20 — Advanced Federation and Financial-Grade Identity

*COMPLETE v0.2.3 · Lab 31 · page `ch20.html`*

- 20.1 Why
  - 20.1.1 Historical background
  - 20.1.2 Problems being solved
- 20.2 Foundations
  - 20.2.1 Where this sits
  - 20.2.2 Before you read
  - 20.2.3 Key terms
- 20.3 Mental models
  - 20.3.1 Trust is a path, not a list
  - 20.3.2 The superior vouches for the subordinate's keys
  - 20.3.3 Policy flows down, and can only narrow
  - 20.3.4 A profile is only as strong as its weakest optional feature
- 20.4 Mechanics
  - 20.4.1 Entity statements
  - 20.4.2 Trust chains and their validation
  - 20.4.3 Metadata policy
  - 20.4.4 Trust marks
  - 20.4.5 OpenID Federation 1.0 and 1.1
  - 20.4.6 FAPI 2.0: Security Profile, Attacker Model, Message Signing
  - 20.4.7 CIBA and decoupled authentication
- 20.5 End-to-end flows
  - 20.5.1 Resolving a partner bank's OP through a federation
  - 20.5.2 Decoupled payment approval with CIBA
  - 20.5.3 A call-centre payment approved on the customer's phone: a complete walkthrough
- 20.6 Failure modes
  - 20.6.1 Operational failure modes
  - 20.6.2 Common mistakes
- 20.7 Trade-offs
  - 20.7.1 Decisions
  - 20.7.2 Comparison with alternatives
  - 20.7.3 When not to use it
- 20.8 Production reality
  - 20.8.1 Architecture at Enterprise One
  - 20.8.2 Operations and monitoring
- 20.9 Security
- 20.10 Practice
  - 20.10.1 Practical implementation: Lab 31
  - 20.10.2 Exercises
  - 20.10.3 Investigation
  - 20.10.4 Architecture challenge
  - 20.10.5 Review questions

## Part IV — Authorization Engineering

### Chapter 21 — Authorization Fundamentals

*COMPLETE v0.2.1 · exercises · page `ch21.html`*

- 21.1 Why
  - 21.1.1 Historical background
  - 21.1.2 Problems being solved
- 21.2 Foundations
  - 21.2.1 Where this sits
  - 21.2.2 Before you read
  - 21.2.3 Key terms
- 21.3 Mental models
  - 21.3.1 Every check is a function of four inputs
  - 21.3.2 Decide in one place, enforce in many
  - 21.3.3 Absence of a permit is a deny
  - 21.3.4 Coarse at the edge, fine at the resource
  - 21.3.5 Authorization is a lifecycle, not a line of code
- 21.4 Mechanics
  - 21.4.1 The authorization request
  - 21.4.2 Permissions, policies and decisions
  - 21.4.3 Decision and enforcement: PEP, PDP, PIP, PAP
  - 21.4.4 The authorization lifecycle
  - 21.4.5 Centralized and distributed authorization
- 21.5 End-to-end flows
  - 21.5.1 One request, four models
  - 21.5.2 Layered enforcement of a payment approval: a complete walkthrough
- 21.6 Failure modes
  - 21.6.1 Operational failure modes
  - 21.6.2 Common mistakes
- 21.7 Trade-offs
  - 21.7.1 Decisions
  - 21.7.2 Comparison with alternatives
  - 21.7.3 When not to use it
- 21.8 Production reality
  - 21.8.1 Architecture at Enterprise One
  - 21.8.2 Operations and monitoring
- 21.9 Security
- 21.10 Practice
  - 21.10.1 Practical implementation
  - 21.10.2 Exercises
  - 21.10.3 Investigation
  - 21.10.4 Architecture challenge
  - 21.10.5 Review questions

### Chapter 22 — Role-Based Access Control

*COMPLETE v0.2.2 · Lab 10 · page `ch22.html`*

- 22.1 Why
  - 22.1.1 Historical background
  - 22.1.2 Problems being solved
- 22.2 Foundations
  - 22.2.1 Where this sits
  - 22.2.2 Before you read
  - 22.2.3 Key terms
- 22.3 Mental models
  - 22.3.1 A role is a job function, not a person or a resource
  - 22.3.2 Two administrative acts, two owners
  - 22.3.3 Separation of duty on roles is not separation of duty on transactions
  - 22.3.4 A group is a set of users; a role is a set of permissions bound to users
- 22.4 Mechanics
  - 22.4.1 Core RBAC
  - 22.4.2 Role hierarchies
  - 22.4.3 Constraints: static and dynamic separation of duty
  - 22.4.4 Users, groups and the identity provider
  - 22.4.5 Static and dynamic RBAC
  - 22.4.6 Enterprise RBAC
- 22.5 End-to-end flows
  - 22.5.1 From hire to approval: a complete walkthrough
  - 22.5.2 Comparing separation-of-duty controls
- 22.6 Failure modes
  - 22.6.1 Operational failure modes
  - 22.6.2 Common mistakes
- 22.7 Trade-offs
  - 22.7.1 Decisions
  - 22.7.2 Comparison with alternatives
  - 22.7.3 When not to use it
- 22.8 Production reality
  - 22.8.1 Architecture at Enterprise One
  - 22.8.2 Operations and monitoring
- 22.9 Security
- 22.10 Practice
  - 22.10.1 Practical implementation: Lab 10
  - 22.10.2 Exercises
  - 22.10.3 Investigation
  - 22.10.4 Architecture challenge
  - 22.10.5 Review questions

### Chapter 23 — Attribute-Based Access Control

*COMPLETE v0.2.1 · Lab 11 · page `ch23.html`*

- 23.1 Why
  - 23.1.1 Historical background
  - 23.1.2 Problems being solved
- 23.2 Foundations
  - 23.2.1 Where this sits
  - 23.2.2 Before you read
  - 23.2.3 Key terms
- 23.3 Mental models
  - 23.3.1 Whoever writes an attribute writes policy
  - 23.3.2 Every attribute has one authority
  - 23.3.3 Missing is not false
  - 23.3.4 Freshness is a security property
  - 23.3.5 Context makes decisions perishable
- 23.4 Mechanics
  - 23.4.1 ABAC architecture
  - 23.4.2 Subject attributes
  - 23.4.3 Resource attributes
  - 23.4.4 Action attributes
  - 23.4.5 Environment attributes
  - 23.4.6 Attribute authorities and attribute quality
  - 23.4.7 Policy evaluation
  - 23.4.8 Context-aware authorization
- 23.5 End-to-end flows
  - 23.5.1 High-value approval with step-up
  - 23.5.2 Analyst on an unmanaged device: a complete walkthrough
- 23.6 Failure modes
  - 23.6.1 Operational failure modes
  - 23.6.2 Common mistakes
- 23.7 Trade-offs
  - 23.7.1 Decisions
  - 23.7.2 Comparison with alternatives
  - 23.7.3 When not to use it
- 23.8 Production reality
  - 23.8.1 Architecture at Enterprise One
  - 23.8.2 Operations, monitoring and performance
- 23.9 Security
- 23.10 Practice
  - 23.10.1 Practical implementation: Lab 11
  - 23.10.2 Exercises
  - 23.10.3 Investigation
  - 23.10.4 Architecture challenge
  - 23.10.5 Review questions

### Chapter 24 — Relationship-Based Access Control

*COMPLETE v0.2.2 · Lab 12 · page `ch24.html`*

- 24.1 Why
  - 24.1.1 Historical background
  - 24.1.2 Problems being solved
- 24.2 Foundations
  - 24.2.1 Where this sits
  - 24.2.2 Before you read
  - 24.2.3 Key terms
- 24.3 Mental models
  - 24.3.1 Permissions are paths in a graph
  - 24.3.2 Data plus model, never one without the other
  - 24.3.3 Relationships for structure, conditions for circumstances
  - 24.3.4 Order matters: a check must see every change that preceded the content
- 24.4 Mechanics
  - 24.4.1 Relationship graphs and tuples
  - 24.4.2 Object relationships and hierarchical authorization
  - 24.4.3 Graph-based permission evaluation
  - 24.4.4 Zanzibar architecture
  - 24.4.5 Tuple-based authorization in practice
  - 24.4.6 Consistency models
  - 24.4.7 Scaling relationship-based access control
- 24.5 End-to-end flows
  - 24.5.1 Checking a shared statement
  - 24.5.2 Sharing and revoking at Enterprise One (AZ-03): a complete walkthrough
- 24.6 Failure modes
  - 24.6.1 Operational failure modes
  - 24.6.2 Common mistakes
- 24.7 Trade-offs
  - 24.7.1 Decisions
  - 24.7.2 Comparison with alternatives
  - 24.7.3 When not to use it
- 24.8 Production reality
  - 24.8.1 Architecture at Enterprise One
  - 24.8.2 Operations, monitoring and performance
- 24.9 Security
- 24.10 Practice
  - 24.10.1 Practical implementation: Lab 12
  - 24.10.2 Exercises
  - 24.10.3 Investigation
  - 24.10.4 Architecture challenge
  - 24.10.5 Review questions

### Chapter 25 — Policy-Based Authorization

*COMPLETE v0.2.1 · exercises · page `ch25.html`*

- 25.1 Why
  - 25.1.1 Historical background
  - 25.1.2 Problems being solved
- 25.2 Foundations
  - 25.2.1 Where this sits
  - 25.2.2 Before you read
  - 25.2.3 Key terms
- 25.3 Mental models
  - 25.3.1 Policy is code that grants access
  - 25.3.2 Test decisions, not lines
  - 25.3.3 Conflicts are design decisions
  - 25.3.4 Every PDP must know which policy it runs
- 25.4 Mechanics
  - 25.4.1 Policy models
  - 25.4.2 Policy languages
  - 25.4.3 Policy administration
  - 25.4.4 Policy evaluation
  - 25.4.5 Policy versioning
  - 25.4.6 Policy distribution
  - 25.4.7 Dynamic policies
  - 25.4.8 Policy conflicts
- 25.5 End-to-end flows
  - 25.5.1 Changing the AAL3 threshold
  - 25.5.2 A bad bundle
  - 25.5.3 A policy change from pull request to production: a complete walkthrough
- 25.6 Failure modes
  - 25.6.1 Operational failure modes
  - 25.6.2 Common mistakes
- 25.7 Trade-offs
  - 25.7.1 Decisions
  - 25.7.2 Comparison with alternatives
  - 25.7.3 When not to use it
- 25.8 Production reality
  - 25.8.1 Architecture at Enterprise One
  - 25.8.2 Operations and monitoring
- 25.9 Security
- 25.10 Practice
  - 25.10.1 Practical implementation
  - 25.10.2 Exercises
  - 25.10.3 Investigation
  - 25.10.4 Architecture challenge
  - 25.10.5 Review questions

### Chapter 26 — Modern Authorization Engines

*COMPLETE v0.2.2 · Lab 13, Lab 14 · page `ch26.html`*

- 26.1 Why
  - 26.1.1 Historical background
  - 26.1.2 Problems being solved
- 26.2 Foundations
  - 26.2.1 Where this sits
  - 26.2.2 Before you read
  - 26.2.3 Key terms
- 26.3 Mental models
  - 26.3.1 A general engine versus an authorization language
  - 26.3.2 The engine is part of the reference monitor
  - 26.3.3 Move the policy to the data, or the data to the policy
  - 26.3.4 Latency budget decides placement
- 26.4 Mechanics
  - 26.4.1 Open Policy Agent
  - 26.4.2 Rego
  - 26.4.3 Cedar
  - 26.4.4 XACML
  - 26.4.5 Zanzibar-style engines
  - 26.4.6 Centralized engines, embedded authorization and decision services
  - 26.4.7 Performance and caching
  - 26.4.8 Distributed policy evaluation
- 26.5 End-to-end flows
  - 26.5.1 One policy, two engines
  - 26.5.2 Choosing an engine
  - 26.5.3 One request inside the engines: a complete walkthrough
- 26.6 Failure modes
  - 26.6.1 Operational failure modes
  - 26.6.2 Common mistakes
- 26.7 Trade-offs
  - 26.7.1 Decisions
  - 26.7.2 Comparison with alternatives
  - 26.7.3 When not to use it
- 26.8 Production reality
  - 26.8.1 Architecture at Enterprise One
  - 26.8.2 Operations, monitoring and performance
- 26.9 Security
- 26.10 Practice
  - 26.10.1 Practical implementation: Labs 13 and 14
  - 26.10.2 Exercises
  - 26.10.3 Investigation
  - 26.10.4 Architecture challenge
  - 26.10.5 Review questions

### Chapter 27 — Authorization Architecture and Enforcement

*COMPLETE v0.2.2 · Lab 15 · page `ch27.html`*

- 27.1 Why
  - 27.1.1 Historical background
  - 27.1.2 Problems being solved
- 27.2 Foundations
  - 27.2.1 Where this sits
  - 27.2.2 Before you read
  - 27.2.3 Key terms
- 27.3 Mental models
  - 27.3.1 The PEP decides what is asked
  - 27.3.2 Trust flows from systems of record, not from callers
  - 27.3.3 A cached decision is a decision about the past
  - 27.3.4 Failure behaviour is policy
  - 27.3.5 Layers complement, they do not substitute
- 27.4 Mechanics
  - 27.4.1 Policy enforcement point
  - 27.4.2 Policy decision point and the AuthZEN API
  - 27.4.3 Policy administration and policy retrieval
  - 27.4.4 Policy information point and context enrichment
  - 27.4.5 Decision caching
  - 27.4.6 Fail-open versus fail-closed
  - 27.4.7 Distributed enforcement
  - 27.4.8 Authorization observability
- 27.5 End-to-end flows
  - 27.5.1 One request through PEP, PIP, PDP and logs
  - 27.5.2 A statements page with batch evaluation
  - 27.5.3 Flagship scenario FS-07 — an authorization engine evaluates a request: a complete walkthrough
- 27.6 Failure modes
  - 27.6.1 Operational failure modes
  - 27.6.2 Common mistakes
- 27.7 Trade-offs
  - 27.7.1 Decisions
  - 27.7.2 Comparison with alternatives
  - 27.7.3 When not to use it
- 27.8 Production reality
  - 27.8.1 Architecture at Enterprise One
  - 27.8.2 Operations, monitoring and performance
- 27.9 Security
- 27.10 Practice
  - 27.10.1 Practical implementation: Lab 15
  - 27.10.2 Exercises
  - 27.10.3 Investigation
  - 27.10.4 Architecture challenge
  - 27.10.5 Review questions

### Chapter 28 — Advanced Authorization and Delegation

*COMPLETE v0.2.1 · exercises · page `ch28.html`*

- 28.1 Why
  - 28.1.1 Historical background
  - 28.1.2 Problems being solved
- 28.2 Foundations
  - 28.2.1 Where this sits
  - 28.2.2 Before you read
  - 28.2.3 Key terms
- 28.3 Mental models
  - 28.3.1 Delegated authority is an intersection
  - 28.3.2 Every grant needs an end
  - 28.3.3 Revocation is a distributed systems problem
  - 28.3.4 Consent is a record, not a checkbox
  - 28.3.5 A decision you cannot reproduce did not happen
- 28.4 Mechanics
  - 28.4.1 Fine-grained authorization
  - 28.4.2 Delegated permissions
  - 28.4.3 Consent
  - 28.4.4 Just-in-time authorization
  - 28.4.5 Time-bound permissions and capabilities
  - 28.4.6 Dynamic authorization and attribute propagation
  - 28.4.7 Permission revocation
  - 28.4.8 Continuous authorization
  - 28.4.9 Authorization decision auditability
- 28.5 End-to-end flows
  - 28.5.1 An agent pays a bill with bounded delegation
  - 28.5.2 Comparing grant designs
  - 28.5.3 Flagship scenario FS-10 — an AI agent acts for a user under delegated permissions: a complete walkthrough
- 28.6 Failure modes
  - 28.6.1 Operational failure modes
  - 28.6.2 Common mistakes
- 28.7 Trade-offs
  - 28.7.1 Decisions
  - 28.7.2 Comparison with alternatives
  - 28.7.3 When not to use it
- 28.8 Production reality
  - 28.8.1 Architecture at Enterprise One
  - 28.8.2 Operations and monitoring
- 28.9 Security
- 28.10 Practice
  - 28.10.1 Practical implementation
  - 28.10.2 Exercises
  - 28.10.3 Investigation
  - 28.10.4 Architecture challenge
  - 28.10.5 Review questions

## Part V — Machine and Workload Identity

### Chapter 29 — Non-Human Identity Engineering

*COMPLETE v0.2.1 · exercises · page `ch29.html`*

- 29.1 Why
  - 29.1.1 Historical background
  - 29.1.2 Problems being solved
- 29.2 Foundations
  - 29.2.1 Where this sits
  - 29.2.2 Before you read
  - 29.2.3 Key terms
- 29.3 Mental models
  - 29.3.1 An NHI is a credential, a permission set and an owner
  - 29.3.2 Prefer proving where you run to presenting what you know
  - 29.3.3 Lifecycle events come from deployments, not from HR
  - 29.3.4 One workload, one identity
- 29.4 Mechanics
  - 29.4.1 Kinds of non-human identity
  - 29.4.2 The NHI lifecycle
  - 29.4.3 The credential ladder
  - 29.4.4 The NHI inventory
  - 29.4.5 Ownership and governance
  - 29.4.6 Risks: the OWASP Non-Human Identities Top 10 (2025)
- 29.5 End-to-end flows
  - 29.5.1 Onboarding a new microservice (LF-06)
  - 29.5.2 A CI/CD pipeline deploying to AWS (AF-14)
  - 29.5.3 A pipeline identity from request to retirement: a complete walkthrough
- 29.6 Failure modes
  - 29.6.1 Operational failure modes
  - 29.6.2 Common mistakes
- 29.7 Trade-offs
  - 29.7.1 Decisions
  - 29.7.2 Comparison with alternatives
  - 29.7.3 When not to use it
- 29.8 Production reality
  - 29.8.1 Architecture at Enterprise One
  - 29.8.2 Operations, monitoring and performance
- 29.9 Security
- 29.10 Practice
  - 29.10.1 Practical implementation
  - 29.10.2 Exercises
  - 29.10.3 Investigation
  - 29.10.4 Architecture challenge
  - 29.10.5 Review questions

### Chapter 30 — Service-to-Service Authentication and Authorization

*COMPLETE v0.2.2 · Lab 23 · page `ch30.html`*

- 30.1 Why
  - 30.1.1 Historical background
  - 30.1.2 Problems being solved
- 30.2 Foundations
  - 30.2.1 Where this sits
  - 30.2.2 Before you read
  - 30.2.3 Key terms
- 30.3 Mental models
  - 30.3.1 Two questions at every hop
  - 30.3.2 The network is not an identity
  - 30.3.3 Narrow as you go, never widen
  - 30.3.4 Trust domains are blast-radius boundaries
- 30.4 Mechanics
  - 30.4.1 Service identity
  - 30.4.2 Mutual authentication
  - 30.4.3 Credential distribution
  - 30.4.4 Service authorization
  - 30.4.5 Token propagation
  - 30.4.6 Delegated service access and federation
  - 30.4.7 Microservice trust boundaries
- 30.5 End-to-end flows
  - 30.5.1 A payment through three services (AF-12)
  - 30.5.2 Stepping through the attacks
  - 30.5.3 FS-05 — a service-to-service call with workload identity: a complete walkthrough
- 30.6 Failure modes
  - 30.6.1 Operational failure modes
  - 30.6.2 Common mistakes
- 30.7 Trade-offs
  - 30.7.1 Decisions
  - 30.7.2 Comparison with alternatives
  - 30.7.3 When not to use it
- 30.8 Production reality
  - 30.8.1 Architecture at Enterprise One
  - 30.8.2 Operations, monitoring and performance
- 30.9 Security
- 30.10 Practice
  - 30.10.1 Practical implementation: Lab 23
  - 30.10.2 Exercises
  - 30.10.3 Investigation
  - 30.10.4 Architecture challenge
  - 30.10.5 Review questions

### Chapter 31 — PKI, X.509 and Mutual TLS

*COMPLETE v0.2.2 · Lab 19, Lab 20 · page `ch31.html`*

- 31.1 Why
  - 31.1.1 Historical background
  - 31.1.2 Problems being solved
- 31.2 Foundations
  - 31.2.1 Where this sits
  - 31.2.2 Before you read
  - 31.2.3 Key terms
- 31.3 Mental models
  - 31.3.1 A certificate is a signed claim with conditions
  - 31.3.2 Trust flows down; constraints flow down with it
  - 31.3.3 Revocation is a race you usually lose
  - 31.3.4 Authentication is not authorization
- 31.4 Mechanics
  - 31.4.1 CA hierarchy
  - 31.4.2 The X.509 certificate
  - 31.4.3 Certificate signing requests and issuance profiles
  - 31.4.4 Path validation
  - 31.4.5 Revocation: CRL and OCSP
  - 31.4.6 TLS 1.3 with client authentication
  - 31.4.7 Lifecycle and automated renewal
- 31.5 End-to-end flows
  - 31.5.1 Issuing and using a service certificate
  - 31.5.2 Revoking after a key compromise
  - 31.5.3 The chain beneath a workload handshake: a complete walkthrough
- 31.6 Failure modes
  - 31.6.1 Operational failure modes
  - 31.6.2 Common mistakes
- 31.7 Trade-offs
  - 31.7.1 Decisions
  - 31.7.2 Comparison with alternatives
  - 31.7.3 When not to use it
- 31.8 Production reality
  - 31.8.1 Architecture at Enterprise One
  - 31.8.2 Operations, monitoring and performance
- 31.9 Security
- 31.10 Practice
  - 31.10.1 Practical implementation: Labs 20 and 19
  - 31.10.2 Exercises
  - 31.10.3 Investigation
  - 31.10.4 Architecture challenge
  - 31.10.5 Review questions

### Chapter 31A — Device Identity, Attestation and Network Access

*COMPLETE v0.2.2 · Lab 36 · page `ch31a.html`*

- 31A.1 Why
  - 31A.1.1 Historical background
  - 31A.1.2 Problems being solved
- 31A.2 Foundations
  - 31A.2.1 Where this sits
  - 31A.2.2 Before you read
  - 31A.2.3 Key terms
- 31A.3 Mental models
  - 31A.3.1 A device identity is only as strong as where its key lives
  - 31A.3.2 Evidence is not a verdict
  - 31A.3.3 Freshness is part of the claim
  - 31A.3.4 Network admission is a coarse gate
- 31A.4 Mechanics
  - 31A.4.1 Device identifiers
  - 31A.4.2 TPM keys and what they prove
  - 31A.4.3 The RATS architecture
  - 31A.4.4 Enrollment: EST and SCEP
  - 31A.4.5 IEEE 802.1X and EAP-TLS
  - 31A.4.6 Device posture in access decisions
- 31A.5 End-to-end flows
  - 31A.5.1 Enrolling a new laptop (LF-11)
  - 31A.5.2 Joining the corporate Wi-Fi (AF-08)
  - 31A.5.3 A laptop from procurement to network admission and retirement: a complete walkthrough
- 31A.6 Failure modes
  - 31A.6.1 Operational failure modes
  - 31A.6.2 Common mistakes
- 31A.7 Trade-offs
  - 31A.7.1 Decisions
  - 31A.7.2 Comparison with alternatives
  - 31A.7.3 When not to use it
- 31A.8 Production reality
  - 31A.8.1 Architecture at Enterprise One
  - 31A.8.2 Operations, monitoring and performance
- 31A.9 Security
- 31A.10 Practice
  - 31A.10.1 Practical implementation: Lab 36
  - 31A.10.2 Exercises
  - 31A.10.3 Investigation
  - 31A.10.4 Architecture challenge
  - 31A.10.5 Review questions

### Chapter 32 — SPIFFE and SPIRE

*COMPLETE v0.2.2 · Lab 21 · page `ch32.html`*

- 32.1 Why
  - 32.1.1 Historical background
  - 32.1.2 Problems being solved
- 32.2 Foundations
  - 32.2.1 Where this sits
  - 32.2.2 Before you read
  - 32.2.3 Key terms
- 32.3 Mental models
  - 32.3.1 Identity is issued for what the platform can verify
  - 32.3.2 The Workload API trusts the kernel, not the caller
  - 32.3.3 Bundles are the trust; SVIDs are the claims
  - 32.3.4 Short lifetimes replace revocation
- 32.4 Mechanics
  - 32.4.1 The SPIFFE ID
  - 32.4.2 SVIDs
  - 32.4.3 Trust bundles
  - 32.4.4 SPIRE architecture
  - 32.4.5 Node attestation
  - 32.4.6 Workload attestation and registration
  - 32.4.7 Rotation
  - 32.4.8 Federation
- 32.5 End-to-end flows
  - 32.5.1 From node boot to a rotated SVID (AF-09)
  - 32.5.2 A pod on EKS
  - 32.5.3 FS-05 extended — issuing `ledger`'s identity: a complete walkthrough
- 32.6 Failure modes
  - 32.6.1 Operational failure modes
  - 32.6.2 Common mistakes
- 32.7 Trade-offs
  - 32.7.1 Decisions
  - 32.7.2 Comparison with alternatives
  - 32.7.3 When not to use it
- 32.8 Production reality
  - 32.8.1 Architecture at Enterprise One
  - 32.8.2 Operations, monitoring and performance
- 32.9 Security
- 32.10 Practice
  - 32.10.1 Practical implementation: Lab 21
  - 32.10.2 Exercises
  - 32.10.3 Investigation
  - 32.10.4 Architecture challenge
  - 32.10.5 Review questions

### Chapter 33 — Cloud Workload Identity

*COMPLETE v0.2.2 · Lab 22 · page `ch33.html`*

- 33.1 Why
  - 33.1.1 Historical background
  - 33.1.2 Problems being solved
- 33.2 Foundations
  - 33.2.1 Where this sits
  - 33.2.2 Before you read
  - 33.2.3 Key terms
- 33.3 Mental models
  - 33.3.1 A trust policy is an authorization policy on tokens
  - 33.3.2 The platform vouches; the policy decides
  - 33.3.3 Sessions are the unit of attribution
  - 33.3.4 One environment, one account, one issuer
- 33.4 Mechanics
  - 33.4.1 IAM roles, STS and the AssumeRole family
  - 33.4.2 Kubernetes service account tokens
  - 33.4.3 IRSA
  - 33.4.4 EKS Pod Identity
  - 33.4.5 Trust policy evaluation
  - 33.4.6 CI/CD federation
  - 33.4.7 Azure and Google Cloud
  - 33.4.8 Cross-account, cross-cloud and on-premises
- 33.5 End-to-end flows
  - 33.5.1 A pod reading statements with EKS Pod Identity (AF-10)
  - 33.5.2 Testing trust policies
  - 33.5.3 FS-06 — a Kubernetes workload obtains identity and calls an external service: a complete walkthrough
- 33.6 Failure modes
  - 33.6.1 Operational failure modes
  - 33.6.2 Common mistakes
- 33.7 Trade-offs
  - 33.7.1 Decisions
  - 33.7.2 Comparison with alternatives
  - 33.7.3 When not to use it
- 33.8 Production reality
  - 33.8.1 Architecture at Enterprise One
  - 33.8.2 Operations, monitoring and performance
- 33.9 Security
- 33.10 Practice
  - 33.10.1 Practical implementation: Lab 22
  - 33.10.2 Exercises
  - 33.10.3 Investigation
  - 33.10.4 Architecture challenge
  - 33.10.5 Review questions

### Chapter 34 — Machine-to-Machine OAuth

*COMPLETE v0.2.3 · Lab 17, Lab 18 · page `ch34.html`*

- 34.1 Why
  - 34.1.1 Historical background
  - 34.1.2 Problems being solved
- 34.2 Foundations
  - 34.2.1 Where this sits
  - 34.2.2 Before you read
  - 34.2.3 Key terms
- 34.3 Mental models
  - 34.3.1 The client is the principal
  - 34.3.2 Keys over secrets, bound tokens over bearer tokens
  - 34.3.3 Rotation is a two-credential state
  - 34.3.4 Tokens are for one audience
- 34.4 Mechanics
  - 34.4.1 The client credentials grant
  - 34.4.2 Client authentication methods
  - 34.4.3 Workload OAuth
  - 34.4.4 Certificate-bound tokens
  - 34.4.5 Client registration and lifecycle
  - 34.4.6 Credential rotation
  - 34.4.7 Token exchange and service authorization
- 34.5 End-to-end flows
  - 34.5.1 A partner settlement system calling the accounts API (AF-13)
  - 34.5.2 Comparing authentication methods
  - 34.5.3 A partner's settlement system from onboarding to offboarding: a complete walkthrough
- 34.6 Failure modes
  - 34.6.1 Operational failure modes
  - 34.6.2 Common mistakes
- 34.7 Trade-offs
  - 34.7.1 Decisions
  - 34.7.2 Comparison with alternatives
  - 34.7.3 When not to use it
- 34.8 Production reality
  - 34.8.1 Architecture at Enterprise One
  - 34.8.2 Operations, monitoring and performance
- 34.9 Security
- 34.10 Practice
  - 34.10.1 Practical implementation: Labs 17 and 18
  - 34.10.2 Exercises
  - 34.10.3 Investigation
  - 34.10.4 Architecture challenge
  - 34.10.5 Review questions

### Chapter 35 — Secrets and Credential Lifecycle Management

*COMPLETE v0.2.2 · Lab 25 · page `ch35.html`*

- 35.1 Why
  - 35.1.1 Historical background
  - 35.1.2 Problems being solved
- 35.2 Foundations
  - 35.2.1 Where this sits
  - 35.2.2 Before you read
  - 35.2.3 Key terms
- 35.3 Mental models
  - 35.3.1 The best secret is the one you do not have
  - 35.3.2 Rotation is a state machine with an overlap
  - 35.3.3 Keys that sign trust belong in hardware
  - 35.3.4 A leaked secret is revoked, not hidden
- 35.4 Mechanics
  - 35.4.1 Architecture
  - 35.4.2 Distribution patterns
  - 35.4.3 Credential issuance and dynamic secrets
  - 35.4.4 Rotation of static secrets
  - 35.4.5 Certificate, trust-bundle and key rotation
  - 35.4.6 HSM integration and cloud KMS
  - 35.4.7 CI/CD and Kubernetes secrets
  - 35.4.8 Leakage prevention and the machine identity inventory
- 35.5 End-to-end flows
  - 35.5.1 Rotating a database password without an outage
  - 35.5.2 Responding to a leaked API key
  - 35.5.3 A database credential from storage to emergency rotation: a complete walkthrough
- 35.6 Failure modes
  - 35.6.1 Operational failure modes
  - 35.6.2 Common mistakes
- 35.7 Trade-offs
  - 35.7.1 Decisions
  - 35.7.2 Comparison with alternatives
  - 35.7.3 When not to use it
- 35.8 Production reality
  - 35.8.1 Architecture at Enterprise One
  - 35.8.2 Operations, monitoring and performance
- 35.9 Security
- 35.10 Practice
  - 35.10.1 Practical implementation: Lab 25
  - 35.10.2 Exercises
  - 35.10.3 Investigation
  - 35.10.4 Architecture challenge
  - 35.10.5 Review questions

### Chapter 36 — Service Mesh Identity and Security

*COMPLETE v0.2.2 · Lab 24 · page `ch36.html`*

- 36.1 Why
  - 36.1.1 Historical background
  - 36.1.2 Problems being solved
- 36.2 Foundations
  - 36.2.1 Where this sits
  - 36.2.2 Before you read
  - 36.2.3 Key terms
- 36.3 Mental models
  - 36.3.1 The proxy is the PEP; the mesh is the PAP
  - 36.3.2 PERMISSIVE is a migration state, not a configuration
  - 36.3.3 Default deny, allow by identity
  - 36.3.4 The mesh authenticates the hop, not the user
- 36.4 Mechanics
  - 36.4.1 Architecture: control plane and data plane
  - 36.4.2 Workload identity and certificates
  - 36.4.3 Peer authentication
  - 36.4.4 Request authentication
  - 36.4.5 Authorization policies
  - 36.4.6 Trust-domain migration and multi-cluster identity
  - 36.4.7 Certificate rotation
- 36.5 End-to-end flows
  - 36.5.1 A call from payments-api to ledger (AF-12)
  - 36.5.2 Adopting STRICT in a namespace
  - 36.5.3 FS-05 at the proxies — from catalogue edge to enforced decision: a complete walkthrough
- 36.6 Failure modes
  - 36.6.1 Operational failure modes
  - 36.6.2 Common mistakes
- 36.7 Trade-offs
  - 36.7.1 Decisions
  - 36.7.2 Comparison with alternatives
  - 36.7.3 When not to use it
- 36.8 Production reality
  - 36.8.1 Architecture at Enterprise One
  - 36.8.2 Operations, monitoring and performance
- 36.9 Security
- 36.10 Practice
  - 36.10.1 Practical implementation: Lab 24
  - 36.10.2 Exercises
  - 36.10.3 Investigation
  - 36.10.4 Architecture challenge
  - 36.10.5 Review questions

## Part VI — Zero Trust Architecture

### Chapter 37 — Zero Trust Principles

*COMPLETE v0.1.2 · exercises · page `ch37.html`*

- 37.1 Why
  - 37.1.1 Traditional perimeter security
  - 37.1.2 Evolution of Zero Trust
  - 37.1.3 Problems being solved
- 37.2 Foundations
  - 37.2.1 Where this sits
  - 37.2.2 Before you read
  - 37.2.3 Key terms
- 37.3 Mental models
  - 37.3.1 Location is not a credential
  - 37.3.2 Every access is a decision with inputs and a record
  - 37.3.3 Assume breach: design for the second step
  - 37.3.4 Zero Trust is a property of decisions, not a product
  - 37.3.5 Move enforcement to the resource, keep filtering at the edge
- 37.4 Mechanics
  - 37.4.1 Never trust, always verify
  - 37.4.2 Identity-centric security
  - 37.4.3 Explicit trust and the trust algorithm
  - 37.4.4 Least privilege
  - 37.4.5 Continuous verification
  - 37.4.6 Zero Trust components and tenets
  - 37.4.7 Zero Trust maturity
- 37.5 End-to-end flows
  - 37.5.1 Where Zero Trust shows up in Enterprise One's flows
  - 37.5.2 The same request from two places
  - 37.5.3 Workforce access to the operations console: a complete walkthrough
- 37.6 Failure modes
  - 37.6.1 Operational failure modes
  - 37.6.2 Common mistakes
- 37.7 Trade-offs
  - 37.7.1 Decisions
  - 37.7.2 Comparison with alternatives
  - 37.7.3 When not to use it
- 37.8 Production reality
  - 37.8.1 Architecture at Enterprise One
  - 37.8.2 Operations and measurement
- 37.9 Security
- 37.10 Practice
  - 37.10.1 Practical implementation
  - 37.10.2 Exercises
  - 37.10.3 Investigation
  - 37.10.4 Architecture challenge
  - 37.10.5 Review questions

### Chapter 38 — NIST Zero Trust and BeyondCorp

*COMPLETE v0.1.3 · Lab 27 · page `ch38.html`*

- 38.1 Why
  - 38.1.1 Historical background
  - 38.1.2 Problems being solved
- 38.2 Foundations
  - 38.2.1 Where this sits
  - 38.2.2 Before you read
  - 38.2.3 Key terms
- 38.3 Mental models
  - 38.3.1 The engine decides, the administrator acts, the enforcement point holds the door
  - 38.3.2 The trust algorithm is only as good as its freshest input
  - 38.3.3 The deployment model is a decision about where the implicit trust zone ends
  - 38.3.4 BeyondCorp's root is the device inventory
- 38.4 Mechanics
  - 38.4.1 The policy engine
  - 38.4.2 The policy administrator
  - 38.4.3 The policy enforcement point
  - 38.4.4 The policy decision process and the trust algorithm
  - 38.4.5 Information sources
  - 38.4.6 Enterprise resources, identity systems and device security
  - 38.4.7 Network architecture, approaches and deployment models
  - 38.4.8 BeyondCorp's components
- 38.5 End-to-end flows
  - 38.5.1 The decision loop in Lab 27
  - 38.5.2 Choosing the model per resource
  - 38.5.3 An engineer reaches a legacy host through the gateway model: a complete walkthrough
- 38.6 Failure modes
  - 38.6.1 Operational failure modes
  - 38.6.2 Common mistakes
- 38.7 Trade-offs
  - 38.7.1 Decisions
  - 38.7.2 Comparison with alternatives
  - 38.7.3 When not to use it
- 38.8 Production reality
  - 38.8.1 Architecture at Enterprise One
  - 38.8.2 Operations and monitoring
- 38.9 Security
- 38.10 Practice
  - 38.10.1 Practical implementation: Lab 27
  - 38.10.2 Exercises
  - 38.10.3 Investigation
  - 38.10.4 Architecture challenge
  - 38.10.5 Review questions

### Chapter 39 — Zero Trust Networking and Microsegmentation

*COMPLETE v0.1.3 · Lab 26, Lab 30 · page `ch39.html`*

- 39.1 Why
  - 39.1.1 Historical background
  - 39.1.2 Problems being solved
- 39.2 Foundations
  - 39.2.1 Where this sits
  - 39.2.2 Before you read
  - 39.2.3 Key terms
- 39.3 Mental models
  - 39.3.1 Unreachable is a control; reachable is not a permission
  - 39.3.2 North-south at the proxy, east-west at the workload
  - 39.3.3 Name segments by identity, not by address
  - 39.3.4 Every connector is a perimeter device
  - 39.3.5 Two layers, two failure modes
- 39.4 Mechanics
  - 39.4.1 Network segmentation
  - 39.4.2 Microsegmentation
  - 39.4.3 Software-defined perimeter
  - 39.4.4 Identity-aware proxies
  - 39.4.5 ZTNA
  - 39.4.6 SASE
  - 39.4.7 North-south and east-west security
  - 39.4.8 Cloud network identity and workload isolation
  - 39.4.9 Network policy enforcement from the catalogue
- 39.5 End-to-end flows
  - 39.5.1 Layers on one path
  - 39.5.2 Access architectures compared
  - 39.5.3 A contractor reaches one application, which calls one service: a complete walkthrough
- 39.6 Failure modes
  - 39.6.1 Operational failure modes
  - 39.6.2 Common mistakes
- 39.7 Trade-offs
  - 39.7.1 Decisions
  - 39.7.2 Comparison with alternatives
  - 39.7.3 When not to use it
- 39.8 Production reality
  - 39.8.1 Architecture at Enterprise One
  - 39.8.2 Operations and monitoring
- 39.9 Security
- 39.10 Practice
  - 39.10.1 Practical implementation: Labs 26 and 30
  - 39.10.2 Exercises
  - 39.10.3 Investigation
  - 39.10.4 Architecture challenge
  - 39.10.5 Review questions

### Chapter 40 — Continuous Authentication and Authorization

*COMPLETE v0.1.3 · Lab 28, Lab 29 · page `ch40.html`*

- 40.1 Why
  - 40.1.1 Historical background
  - 40.1.2 Problems being solved
- 40.2 Foundations
  - 40.2.1 Where this sits
  - 40.2.2 Before you read
  - 40.2.3 Key terms
- 40.3 Mental models
  - 40.3.1 A token is a cached decision
  - 40.3.2 Re-evaluate on change, not on a timer
  - 40.3.3 Not every change is a sign-out
  - 40.3.4 A signal is an input, not a verdict
  - 40.3.5 The newest fact wins
- 40.4 Mechanics
  - 40.4.1 Continuous access evaluation
  - 40.4.2 Contextual identity
  - 40.4.3 Risk-based access
  - 40.4.4 Device posture
  - 40.4.5 Location and behavioural context
  - 40.4.6 Session re-evaluation
  - 40.4.7 Dynamic authorization
  - 40.4.8 Identity risk signals
  - 40.4.9 Continuous trust assessment
  - 40.4.10 Policy enforcement, revocation and re-authentication
- 40.5 End-to-end flows
  - 40.5.1 The step-up round trip
  - 40.5.2 Two changes in a live session
  - 40.5.3 A hijacked workforce session is detected mid-session: a complete walkthrough
- 40.6 Failure modes
  - 40.6.1 Operational failure modes
  - 40.6.2 Common mistakes
- 40.7 Trade-offs
  - 40.7.1 Decisions
  - 40.7.2 Comparison with alternatives
  - 40.7.3 When not to use it
- 40.8 Production reality
  - 40.8.1 Architecture at Enterprise One
  - 40.8.2 Operations and monitoring
- 40.9 Security
- 40.10 Practice
  - 40.10.1 Practical implementation: Labs 28 and 29
  - 40.10.2 Exercises
  - 40.10.3 Investigation
  - 40.10.4 Architecture challenge
  - 40.10.5 Review questions

### Chapter 40A — Shared Signals: SSF, CAEP and RISC

*COMPLETE v0.1.3 · Lab 39 · page `ch40a.html`*

- 40A.1 Why
  - 40A.1.1 Historical background
  - 40A.1.2 Problems being solved
- 40A.2 Foundations
  - 40A.2.1 Where this sits
  - 40A.2.2 Before you read
  - 40A.2.3 Key terms
- 40A.3 Mental models
  - 40A.3.1 A SET is a signed statement of fact, not a command
  - 40A.3.2 A stream is a contract
  - 40A.3.3 Validate, persist, then acknowledge
  - 40A.3.4 Subjects are a privacy decision
  - 40A.3.5 Silence is not safety
- 40A.4 Mechanics
  - 40A.4.1 The Security Event Token
  - 40A.4.2 Subject identifiers
  - 40A.4.3 Transmitter configuration metadata
  - 40A.4.4 Stream management
  - 40A.4.5 Verification and stream-updated events
  - 40A.4.6 Push delivery (RFC 8935)
  - 40A.4.7 Poll delivery (RFC 8936)
  - 40A.4.8 Receiver validation
  - 40A.4.9 CAEP and RISC events
  - 40A.4.10 Neighbours: back-channel logout and SCIM events
- 40A.5 End-to-end flows
  - 40A.5.1 Setting up a stream
  - 40A.5.2 Delivering events, and attacks on delivery
  - 40A.5.3 FS-08 across organisations — the leaver's signals: a complete walkthrough
- 40A.6 Failure modes
  - 40A.6.1 Operational failure modes
  - 40A.6.2 Common mistakes
- 40A.7 Trade-offs
  - 40A.7.1 Decisions
  - 40A.7.2 Comparison with alternatives
  - 40A.7.3 When not to use it
- 40A.8 Production reality
  - 40A.8.1 Architecture at Enterprise One
  - 40A.8.2 Operations and monitoring
- 40A.9 Security
- 40A.10 Practice
  - 40A.10.1 Practical implementation: Lab 39
  - 40A.10.2 Exercises
  - 40A.10.3 Investigation
  - 40A.10.4 Architecture challenge
  - 40A.10.5 Review questions

## Part VII — Enterprise Identity Management

### Chapter 41 — Identity Lifecycle Management

*COMPLETE v0.1.3 · Lab 46 · page `ch41.html`*

- 41.1 Why
  - 41.1.1 Historical background
  - 41.1.2 Problems being solved
- 41.2 Foundations
  - 41.2.1 Where this sits
  - 41.2.2 Before you read
  - 41.2.3 Key terms
- 41.3 Mental models
  - 41.3.1 The lifecycle is a state machine with one driver
  - 41.3.2 Each attribute has exactly one authoritative source
  - 41.3.3 A mover is a leaver and a joiner at once
  - 41.3.4 Disabled is not deprovisioned, and deprovisioned is not deleted
  - 41.3.5 Reconciliation is the safety net, not provisioning
- 41.4 Mechanics
  - 41.4.1 Identity states and transitions
  - 41.4.2 HR-driven identity
  - 41.4.3 Attribute synchronisation
  - 41.4.4 Account creation
  - 41.4.5 The mover's access delta
  - 41.4.6 Account suspension
  - 41.4.7 Deprovisioning and purge
  - 41.4.8 Access reviews and entitlement management
  - 41.4.9 Lifecycle automation and the identities HR does not know
- 41.5 End-to-end flows
  - 41.5.1 Joiner and leaver: what this chapter adds to FS-01 and FS-08
  - 41.5.2 The lifecycle in one figure
  - 41.5.3 A treasury analyst moves to payments operations: a complete walkthrough
- 41.6 Failure modes
  - 41.6.1 Operational failure modes
  - 41.6.2 Common mistakes
- 41.7 Trade-offs
  - 41.7.1 Decisions
  - 41.7.2 Comparison with alternatives
  - 41.7.3 When not to use it
- 41.8 Production reality
  - 41.8.1 Architecture at Enterprise One
  - 41.8.2 Operations and monitoring
- 41.9 Security
- 41.10 Practice
  - 41.10.1 Practical implementation: Lab 46 (extended)
  - 41.10.2 Exercises
  - 41.10.3 Investigation
  - 41.10.4 Architecture challenge
  - 41.10.5 Review questions

### Chapter 42 — Identity Governance and Administration

*COMPLETE v0.1.2 · exercises · page `ch42.html`*

- 42.1 Why
  - 42.1.1 Historical background
  - 42.1.2 Problems being solved
- 42.2 Foundations
  - 42.2.1 Where this sits
  - 42.2.2 Before you read
  - 42.2.3 Key terms
- 42.3 Mental models
  - 42.3.1 Governance decides who should hold access; authorization decides each request
  - 42.3.2 A decision is only as good as the reviewer's information
  - 42.3.3 Prevent at request time, detect at review time
  - 42.3.4 Roles are a product with an owner
  - 42.3.5 Evidence is a by-product, not a project
- 42.4 Mechanics
  - 42.4.1 IGA architecture
  - 42.4.2 Entitlement governance
  - 42.4.3 Access requests
  - 42.4.4 Approval workflows
  - 42.4.5 Separation of duties
  - 42.4.6 Access certification
  - 42.4.7 Role mining
  - 42.4.8 Policy compliance
  - 42.4.9 Audit evidence
  - 42.4.10 Governance automation
- 42.5 End-to-end flows
  - 42.5.1 From request to revocation
  - 42.5.2 Governance designs compared
  - 42.5.3 Granting and governing the payment-approver role: a complete walkthrough
- 42.6 Failure modes
  - 42.6.1 Operational failure modes
  - 42.6.2 Common mistakes
- 42.7 Trade-offs
  - 42.7.1 Decisions
  - 42.7.2 Comparison with alternatives
  - 42.7.3 When not to use it
- 42.8 Production reality
  - 42.8.1 Architecture at Enterprise One
  - 42.8.2 Operations and monitoring
- 42.9 Security
- 42.10 Practice
  - 42.10.1 Practical implementation
  - 42.10.2 Exercises
  - 42.10.3 Investigation
  - 42.10.4 Architecture challenge
  - 42.10.5 Review questions

### Chapter 43 — Privileged Access Management

*COMPLETE v0.1.3 · Lab 47 · page `ch43.html`*

- 43.1 Why
  - 43.1.1 Historical background
  - 43.1.2 Problems being solved
- 43.2 Foundations
  - 43.2.1 Where this sits
  - 43.2.2 Before you read
  - 43.2.3 Key terms
- 43.3 Mental models
  - 43.3.1 Privilege is an event, not an attribute
  - 43.3.2 The administrator should never know the password
  - 43.3.3 The workstation is part of the privilege
  - 43.3.4 Break-glass must be loud, rare and tested
  - 43.3.5 Protect the control plane first
- 43.4 Mechanics
  - 43.4.1 PAM architecture
  - 43.4.2 Privileged accounts
  - 43.4.3 Privileged sessions and workstations
  - 43.4.4 Credential vaulting
  - 43.4.5 Just-in-time access
  - 43.4.6 Just-Enough Administration
  - 43.4.7 Session recording
  - 43.4.8 Break-glass accounts
  - 43.4.9 Privileged identity lifecycle
  - 43.4.10 Administrative access monitoring
- 43.5 End-to-end flows
  - 43.5.1 The elevation in one figure
  - 43.5.2 Standing versus eligible
  - 43.5.3 A database administrator fixes the ledger at night: a complete walkthrough
- 43.6 Failure modes
  - 43.6.1 Operational failure modes
  - 43.6.2 Common mistakes
- 43.7 Trade-offs
  - 43.7.1 Decisions
  - 43.7.2 Comparison with alternatives
  - 43.7.3 When not to use it
- 43.8 Production reality
  - 43.8.1 Architecture at Enterprise One
  - 43.8.2 Operations and monitoring
- 43.9 Security
- 43.10 Practice
  - 43.10.1 Practical implementation: Lab 47
  - 43.10.2 Exercises
  - 43.10.3 Investigation
  - 43.10.4 Architecture challenge
  - 43.10.5 Review questions

### Chapter 44 — Directory Services and Enterprise Identity

*COMPLETE v0.1.3 · Lab 49 · page `ch44.html`*

- 44.1 Why
  - 44.1.1 Historical background
  - 44.1.2 Problems being solved
- 44.2 Foundations
  - 44.2.1 Where this sits
  - 44.2.2 Before you read
  - 44.2.3 Key terms
- 44.3 Mental models
  - 44.3.1 The directory is a database of trust
  - 44.3.2 Tier 0 is anything that can control the directory
  - 44.3.3 Directories are targets of the source of truth
  - 44.3.4 Federate instead of binding
  - 44.3.5 Groups are policy
- 44.4 Mechanics
  - 44.4.1 Active Directory
  - 44.4.2 Microsoft Entra ID
  - 44.4.3 LDAP directories
  - 44.4.4 Directory synchronisation
  - 44.4.5 Identity federation and hybrid identity
  - 44.4.6 Enterprise directory design
  - 44.4.7 Group management
  - 44.4.8 Directory security
  - 44.4.9 Identity source of truth
  - 44.4.10 Enterprise identity modernisation
- 44.5 End-to-end flows
  - 44.5.1 Hybrid identity at Enterprise One
  - 44.5.2 Directory designs against attack paths
  - 44.5.3 A group change and a help-desk call: a complete walkthrough
- 44.6 Failure modes
  - 44.6.1 Operational failure modes
  - 44.6.2 Common mistakes
- 44.7 Trade-offs
  - 44.7.1 Decisions
  - 44.7.2 Comparison with alternatives
  - 44.7.3 When not to use it
- 44.8 Production reality
  - 44.8.1 Architecture at Enterprise One
  - 44.8.2 Operations and monitoring
- 44.9 Security
- 44.10 Practice
  - 44.10.1 Practical implementation: Lab 49 (extended)
  - 44.10.2 Exercises
  - 44.10.3 Investigation
  - 44.10.4 Architecture challenge
  - 44.10.5 Review questions

## Part VIII — Application, API and Distributed Identity

### Chapter 45 — API Authentication and Authorization

*COMPLETE v1.0.2 · Lab 16 · page `ch45.html`*

- 45.1 Why
  - 45.1.1 Historical background
  - 45.1.2 Problems being solved
- 45.2 Foundations
  - 45.2.1 Where this sits
  - 45.2.2 Before you read
  - 45.2.3 Key terms
- 45.3 Mental models
  - 45.3.1 The token answers "who"; only the API can answer "may"
  - 45.3.2 Every API validates as if it were the only check
  - 45.3.3 Audience is the API's name tag
  - 45.3.4 An API key is a password for an application
  - 45.3.5 Deny decisions are data
- 45.4 Mechanics
  - 45.4.1 API security architecture
  - 45.4.2 Gateway identity and OAuth-protected APIs
  - 45.4.3 JWT validation at the resource server
  - 45.4.4 Opaque tokens and introspection
  - 45.4.5 API scopes and audience validation
  - 45.4.6 Protected resource metadata (RFC 9728)
  - 45.4.7 API authorization: object, function and property
  - 45.4.8 Token exchange at API boundaries
  - 45.4.9 Rate limiting and API security policies
  - 45.4.10 API security monitoring
- 45.5 End-to-end flows
  - 45.5.1 The request in one figure
  - 45.5.2 Gateway and service, side by side
  - 45.5.3 A mobile app reads an account and pays: a complete walkthrough
- 45.6 Failure modes
  - 45.6.1 Operational failure modes
  - 45.6.2 Common mistakes
- 45.7 Trade-offs
  - 45.7.1 Decisions
  - 45.7.2 Comparison with alternatives
  - 45.7.3 When not to use it
- 45.8 Production reality
  - 45.8.1 Architecture at Enterprise One
  - 45.8.2 Operations and monitoring
- 45.9 Security
- 45.10 Practice
  - 45.10.1 Practical implementation: Lab 16
  - 45.10.2 Exercises
  - 45.10.3 Investigation
  - 45.10.4 Architecture challenge
  - 45.10.5 Review questions

### Chapter 46 — Browser, Mobile, SPA and BFF Security

*COMPLETE v1.0.2 · Lab 48 · page `ch46.html`*

- 46.1 Why
  - 46.1.1 Historical background
  - 46.1.2 Problems being solved
- 46.2 Foundations
  - 46.2.1 Where this sits
  - 46.2.2 Before you read
  - 46.2.3 Key terms
- 46.3 Mental models
  - 46.3.1 Anything script can read, script can steal
  - 46.3.2 A BFF moves the attack, it does not abolish it
  - 46.3.3 The redirect URI is where the code goes
  - 46.3.4 Attestation says "genuine app", not "legitimate user"
  - 46.3.5 Logout ends grants, not screens
- 46.4 Mechanics
  - 46.4.1 Client types and their trust properties
  - 46.4.2 Traditional web applications
  - 46.4.3 Single-page applications and RFC 10017
  - 46.4.4 The Backend-for-Frontend in detail
  - 46.4.5 Native mobile applications
  - 46.4.6 Desktop applications
  - 46.4.7 Secure token storage
  - 46.4.8 Mobile device security and app attestation
  - 46.4.9 Deep linking and redirect URI security
  - 46.4.10 Application logout
- 46.5 End-to-end flows
  - 46.5.1 The BFF login and API call
  - 46.5.2 Client designs against six attacks
  - 46.5.3 A customer uses web banking through the BFF: a complete walkthrough
  - 46.5.4 The mobile app: extending FS-04
- 46.6 Failure modes
  - 46.6.1 Operational failure modes
  - 46.6.2 Common mistakes
- 46.7 Trade-offs
  - 46.7.1 Decisions
  - 46.7.2 Comparison with alternatives
  - 46.7.3 When not to use it
- 46.8 Production reality
  - 46.8.1 Architecture at Enterprise One
  - 46.8.2 Operations and monitoring
- 46.9 Security
- 46.10 Practice
  - 46.10.1 Practical implementation: Lab 48
  - 46.10.2 Exercises
  - 46.10.3 Investigation
  - 46.10.4 Architecture challenge
  - 46.10.5 Review questions

### Chapter 47 — Distributed Systems and Multi-Cloud Identity

*COMPLETE v1.0.1 · exercises · page `ch47.html`*

- 47.1 Why
  - 47.1.1 Historical background
  - 47.1.2 Problems being solved
- 47.2 Foundations
  - 47.2.1 Where this sits
  - 47.2.2 Before you read
  - 47.2.3 Key terms
- 47.3 Mental models
  - 47.3.1 Identity is part of the request, not part of the network
  - 47.3.2 Each hop needs exactly the authority for the next hop
  - 47.3.3 Every cache is a revocation delay
  - 47.3.4 Federate trust, do not copy credentials
  - 47.3.5 Consistency is chosen per decision
- 47.4 Mechanics
  - 47.4.1 Distributed identity architecture
  - 47.4.2 Identity and token propagation patterns
  - 47.4.3 Cross-service authorization
  - 47.4.4 Cross-account trust
  - 47.4.5 Multi-cloud identity
  - 47.4.6 Multi-region identity
  - 47.4.7 Distributed policy engines
  - 47.4.8 Identity caching and revocation propagation
  - 47.4.9 Resilience
  - 47.4.10 Identity consistency
  - 47.4.11 Distributed tracing and audit correlation
  - 47.4.12 Cross-domain chaining and transaction tokens in practice
- 47.5 End-to-end flows
  - 47.5.1 A request across domains in one figure
  - 47.5.2 Propagation designs against failures
  - 47.5.3 A payment crosses Regions and a partner: a complete walkthrough
- 47.6 Failure modes
  - 47.6.1 Operational failure modes
  - 47.6.2 Common mistakes
- 47.7 Trade-offs
  - 47.7.1 Decisions
  - 47.7.2 Comparison with alternatives
  - 47.7.3 When not to use it
- 47.8 Production reality
  - 47.8.1 Architecture at Enterprise One
  - 47.8.2 Operations and monitoring
- 47.9 Security
- 47.10 Practice
  - 47.10.1 Practical implementation
  - 47.10.2 Exercises
  - 47.10.3 Investigation
  - 47.10.4 Architecture challenge
  - 47.10.5 Review questions

### Chapter 48 — Multi-Tenant Identity and B2B Security

*COMPLETE v1.0.2 · Lab 51 · page `ch48.html`*

- 48.1 Why
  - 48.1.1 Historical background
  - 48.1.2 Problems being solved
- 48.2 Foundations
  - 48.2.1 Where this sits
  - 48.2.2 Before you read
  - 48.2.3 Key terms
- 48.3 Mental models
  - 48.3.1 The tenant is a security principal, not a column
  - 48.3.2 Trust the issuer you configured, not the issuer that signed
  - 48.3.3 Mutable claims are display data
  - 48.3.4 Administration is a tenant-scoped permission
  - 48.3.5 A tenant has a lifecycle
- 48.4 Mechanics
  - 48.4.1 Multi-tenant identity architecture
  - 48.4.2 Tenant isolation and resolution
  - 48.4.3 Tenant-specific identity providers
  - 48.4.4 Tenant-specific authorization
  - 48.4.5 B2B federation and cross-organisation trust
  - 48.4.6 Delegated administration
  - 48.4.7 Tenant onboarding
  - 48.4.8 Tenant lifecycle
  - 48.4.9 Data isolation
  - 48.4.10 Enterprise partner access and Enterprise One as a SaaS tenant
- 48.5 End-to-end flows
  - 48.5.1 Tenant isolation in one figure
  - 48.5.2 A partner is onboarded, used, suspended and terminated: a complete walkthrough
  - 48.5.3 Extending FS-03: Enterprise One as a tenant
- 48.6 Failure modes
  - 48.6.1 Operational failure modes
  - 48.6.2 Common mistakes
- 48.7 Trade-offs
  - 48.7.1 Decisions
  - 48.7.2 Comparison with alternatives
  - 48.7.3 When not to use it
- 48.8 Production reality
  - 48.8.1 Architecture at Enterprise One
  - 48.8.2 Operations and monitoring
- 48.9 Security
- 48.10 Practice
  - 48.10.1 Practical implementation: Lab 51
  - 48.10.2 Exercises
  - 48.10.3 Investigation
  - 48.10.4 Architecture challenge
  - 48.10.5 Review questions

## Part IX — Decentralized and Emerging Identity

### Chapter 49 — Decentralized Identity and DID

*COMPLETE v1.0.1 · Lab 32 (part A) · page `ch49.html`*

- 49.1 Why
  - 49.1.1 Historical background
  - 49.1.2 Problems being solved
- 49.2 Foundations
  - 49.2.1 Where this sits
  - 49.2.2 Before you read
  - 49.2.3 Key terms
- 49.3 Mental models
  - 49.3.1 A DID proves control, not identity
  - 49.3.2 Decentralization relocates trust
  - 49.3.3 Methods differ more than DIDs do
  - 49.3.4 Key management is the hard part, again
- 49.4 Mechanics
  - 49.4.1 Centralized versus decentralized identity
  - 49.4.2 Decentralized Identifiers and W3C DID Core
  - 49.4.3 DID documents
  - 49.4.4 DID methods
  - 49.4.5 DID resolution
  - 49.4.6 Key management
  - 49.4.7 Trust models
  - 49.4.8 DID security and privacy
  - 49.4.9 Practical use cases
- 49.5 End-to-end flows
  - 49.5.1 Resolution and trust in one figure
  - 49.5.2 A business loan with an accountant's credential: a complete walkthrough
- 49.6 Failure modes
  - 49.6.1 Operational failure modes
  - 49.6.2 Common mistakes
- 49.7 Trade-offs
  - 49.7.1 Decisions
  - 49.7.2 Decentralized identity does not eliminate trust
  - 49.7.3 When not to use it
- 49.8 Production reality
  - 49.8.1 Architecture at Enterprise One
  - 49.8.2 Operations and monitoring
- 49.9 Security
- 49.10 Practice
  - 49.10.1 Practical implementation: Lab 32 (part A)
  - 49.10.2 Exercises
  - 49.10.3 Investigation
  - 49.10.4 Architecture challenge
  - 49.10.5 Review questions

### Chapter 50 — Verifiable Credentials and Digital Identity Wallets

*COMPLETE v1.0.2 · Lab 32 · page `ch50.html`*

- 50.1 Why
  - 50.1.1 Historical background
  - 50.1.2 Problems being solved
- 50.2 Foundations
  - 50.2.1 Where this sits
  - 50.2.2 Before you read
  - 50.2.3 Key terms
- 50.3 Mental models
  - 50.3.1 Issuer, holder, verifier: the triangle of trust
  - 50.3.2 Selective disclosure hides values, not the credential
  - 50.3.3 Possession is proven per request
  - 50.3.4 Revocation must be private and possible
- 50.4 Mechanics
  - 50.4.1 The Verifiable Credentials Data Model
  - 50.4.2 Issuer
  - 50.4.3 Holder and wallet
  - 50.4.4 Verifier
  - 50.4.5 Credential issuance: OpenID4VCI
  - 50.4.6 Credential presentation: OpenID4VP and DCQL
  - 50.4.7 Credential verification and selective disclosure: SD-JWT and SD-JWT VC
  - 50.4.8 Digital identity wallets and the EUDI ecosystem
  - 50.4.9 Revocation and status
  - 50.4.10 Credential lifecycle
  - 50.4.11 Privacy considerations
- 50.5 End-to-end flows
  - 50.5.1 Issuance and presentation
  - 50.5.2 The credential lifecycle in one figure
  - 50.5.3 A customer opens an account with her wallet: a complete walkthrough
- 50.6 Failure modes
  - 50.6.1 Operational failure modes
  - 50.6.2 Common mistakes
- 50.7 Trade-offs
  - 50.7.1 Decisions
  - 50.7.2 Wallets do not eliminate trust
  - 50.7.3 When not to use it
- 50.8 Production reality
  - 50.8.1 Architecture at Enterprise One
  - 50.8.2 Operations and monitoring
- 50.9 Security
- 50.10 Practice
  - 50.10.1 Practical implementation: Lab 32
  - 50.10.2 Exercises
  - 50.10.3 Investigation
  - 50.10.4 Architecture challenge
  - 50.10.5 Review questions

### Chapter 51 — Privacy-Preserving Identity

*COMPLETE v1.0.1 · exercises · page `ch51.html`*

- 51.1 Why
  - 51.1.1 Historical background
  - 51.1.2 Problems being solved
- 51.2 Foundations
  - 51.2.1 Where this sits
  - 51.2.2 Before you read
  - 51.2.3 Key terms
- 51.3 Mental models
  - 51.3.1 Data you do not collect cannot be breached
  - 51.3.2 Privacy fails at the weakest correlation handle
  - 51.3.3 Prove the predicate, not the attribute
  - 51.3.4 Fraud controls are processing too
- 51.4 Mechanics
  - 51.4.1 Data minimisation and attribute disclosure
  - 51.4.2 Selective disclosure
  - 51.4.3 Zero-knowledge proofs and anonymous credentials
  - 51.4.4 Unlinkability and identity correlation
  - 51.4.5 Privacy-preserving authentication
  - 51.4.6 Privacy-enhancing technologies
  - 51.4.7 GDPR and DPDP considerations
  - 51.4.8 Privacy versus fraud prevention
  - 51.4.9 Age assurance
- 51.5 End-to-end flows
  - 51.5.1 Correlation in one figure
  - 51.5.2 A customer pays later at a partner merchant: a complete walkthrough
- 51.6 Failure modes
  - 51.6.1 Operational failure modes
  - 51.6.2 Common mistakes
- 51.7 Trade-offs
  - 51.7.1 Decisions
  - 51.7.2 Comparison with alternatives
  - 51.7.3 When not to use it
- 51.8 Production reality
  - 51.8.1 Architecture at Enterprise One
  - 51.8.2 Operations and monitoring
- 51.9 Security
- 51.10 Practice
  - 51.10.1 Practical implementation
  - 51.10.2 Exercises
  - 51.10.3 Investigation
  - 51.10.4 Architecture challenge
  - 51.10.5 Review questions

### Chapter 52 — AI Agent Identity and Autonomous Authorization

*COMPLETE v1.0.2 · Lab 33, Lab 34 · page `ch52.html`*

- 52.1 Why
  - 52.1.1 Historical background
  - 52.1.2 Problems being solved
- 52.2 Foundations
  - 52.2.1 Where this sits
  - 52.2.2 Before you read
  - 52.2.3 Key terms
- 52.3 Mental models
  - 52.3.1 An agent is a delegate, not a user and not a service
  - 52.3.2 Authority is the intersection, not the union
  - 52.3.3 Treat the model as untrusted input processing
  - 52.3.4 The more irreversible, the more human
  - 52.3.5 Every agent has an owner and an end
- 52.4 Mechanics
  - 52.4.1 Identity of AI agents
  - 52.4.2 Agent registration
  - 52.4.3 Agent authentication
  - 52.4.4 Agent authorization and delegated human authority
  - 52.4.5 Agent-to-agent trust
  - 52.4.6 Machine credentials and short-lived credentials
  - 52.4.7 Tool invocation authorization and capability-based permissions
  - 52.4.8 Agent privilege boundaries
  - 52.4.9 Human approval and escalation
  - 52.4.10 Agent identity lifecycle
  - 52.4.11 Agent activity auditing
  - 52.4.12 Autonomous workload identity and prompt injection as an authorization problem
- 52.5 End-to-end flows
  - 52.5.1 Delegation in one figure
  - 52.5.2 Authority models compared
  - 52.5.3 FS-10 extended: an employee's assistant prepares a supplier payment run
- 52.6 Failure modes
  - 52.6.1 Operational failure modes
  - 52.6.2 Common mistakes
- 52.7 Trade-offs
  - 52.7.1 Decisions
  - 52.7.2 Agent identity is not solved by a service account
  - 52.7.3 When not to use it
- 52.8 Production reality
  - 52.8.1 Architecture at Enterprise One
  - 52.8.2 Operations and monitoring
- 52.9 Security
- 52.10 Practice
  - 52.10.1 Practical implementation: Labs 33 and 34
  - 52.10.2 Exercises
  - 52.10.3 Investigation
  - 52.10.4 Architecture challenge
  - 52.10.5 Review questions

### Chapter 52A — Agent Protocol Security: MCP, Agent-to-Agent Trust and Enterprise-Managed Authorization

*COMPLETE v1.0.2 · Lab 40 · page `ch52a.html`*

- 52A.1 Why
  - 52A.1.1 Historical background
  - 52A.1.2 Problems being solved
- 52A.2 Foundations
  - 52A.2.1 Where this sits
  - 52A.2.2 Before you read
  - 52A.2.3 Key terms
- 52A.3 Mental models
  - 52A.3.1 An MCP server is just a resource server — and that is the point
  - 52A.3.2 A token is a promise to one audience
  - 52A.3.3 Tool metadata is code that runs in the model
  - 52A.3.4 Organisations, not individuals, decide enterprise access
- 52A.4 Mechanics
  - 52A.4.1 MCP architecture: hosts, clients, servers, transports
  - 52A.4.2 Specification versioning and the 2026-07-28 revision
  - 52A.4.3 MCP authorization: the OAuth 2.1 profile
  - 52A.4.4 Client registration: CIMD, pre-registration and dynamic registration
  - 52A.4.5 Token audience binding and the token passthrough anti-pattern
  - 52A.4.6 Enterprise-managed authorization for MCP
  - 52A.4.7 Agent-to-agent protocols and their trust models
  - 52A.4.8 Tool and server supply-chain risk
- 52A.5 End-to-end flows
  - 52A.5.1 The MCP authorization flow
  - 52A.5.2 Attacks against the flow
  - 52A.5.3 FS-10 at the protocol level: an employee's assistant uses internal and external MCP servers
- 52A.6 Failure modes
  - 52A.6.1 Operational failure modes
  - 52A.6.2 Common mistakes
- 52A.7 Trade-offs
  - 52A.7.1 Decisions
  - 52A.7.2 Comparison with alternatives
  - 52A.7.3 When not to use it
- 52A.8 Production reality
  - 52A.8.1 Architecture at Enterprise One: the MCP gateway pattern
  - 52A.8.2 Operations and monitoring
- 52A.9 Security
- 52A.10 Practice
  - 52A.10.1 Practical implementation: Lab 40
  - 52A.10.2 Exercises
  - 52A.10.3 Investigation
  - 52A.10.4 Architecture challenge
  - 52A.10.5 Review questions

## Part X — Identity Threat Modelling and Security Operations

### Chapter 53 — Identity Threat Detection and Response

*COMPLETE v1.0.1 · Lab 35 · page `ch53.html`*

- 53.1 Why
  - 53.1.1 The problem: attackers log in
  - 53.1.2 What came before, and why it was not enough
  - 53.1.3 Problems being solved
- 53.2 Foundations
  - 53.2.1 Where this sits
  - 53.2.2 Before you read
  - 53.2.3 Key terms
- 53.3 Mental models
  - 53.3.1 The attacker's session is made of your evidence
  - 53.3.2 Detect on the target, not the source
  - 53.3.3 Absence is evidence
  - 53.3.4 Every alert spends attention
  - 53.3.5 Detection is a control that fails silently
- 53.4 Mechanics
  - 53.4.1 Identity attack surfaces
  - 53.4.2 Identity telemetry
  - 53.4.3 Authentication anomaly detection
  - 53.4.4 Credential compromise detection
  - 53.4.5 Token misuse detection
  - 53.4.6 Privilege escalation detection
  - 53.4.7 Federation and issuer anomalies
  - 53.4.8 Behavioural analytics and its limits
  - 53.4.9 Identity threat intelligence
  - 53.4.10 SIEM integration and correlation
  - 53.4.11 Response: closing the loop
- 53.5 End-to-end flows
  - 53.5.1 The Halyard incident in one figure
  - 53.5.2 Halyard: a complete walkthrough
  - 53.5.3 What Chapters 54–56 add
- 53.6 Failure modes
  - 53.6.1 Operational failure modes
  - 53.6.2 Common mistakes
- 53.7 Trade-offs
  - 53.7.1 Decisions
  - 53.7.2 Comparison with alternatives
  - 53.7.3 When not to use it
- 53.8 Production reality
  - 53.8.1 Architecture at Enterprise One
  - 53.8.2 Detection engineering lifecycle
  - 53.8.3 Partners and subsidiaries
  - 53.8.4 Metrics
- 53.9 Security
- 53.10 Practice
  - 53.10.1 Practical implementation: Lab 35
  - 53.10.2 Exercises
  - 53.10.3 Investigation: Midnight Blizzard against Microsoft (2024)
  - 53.10.4 Architecture challenge
  - 53.10.5 Review questions

### Chapter 54 — Identity Attacks and Exploitation Techniques

*COMPLETE v1.0.1 · Lab 43 · page `ch54.html`*

- 54.1 Why
  - 54.1.1 The attack moved to identity
  - 54.1.2 What came before, and its limits
  - 54.1.3 Problems being solved
- 54.2 Foundations
  - 54.2.1 Where this sits
  - 54.2.2 Before you read
  - 54.2.3 Key terms
- 54.3 Mental models
  - 54.3.1 Obtain, forge or misuse
  - 54.3.2 Bearer artefacts are cash
  - 54.3.3 Whoever holds the issuer key is the issuer
  - 54.3.4 Chains have a cheapest link
  - 54.3.5 A demonstration is not a defence
- 54.4 Mechanics
  - 54.4.1 Password spraying and credential stuffing
  - 54.4.2 Phishing and adversary-in-the-middle
  - 54.4.3 MFA fatigue and help-desk social engineering
  - 54.4.4 Session hijacking, token theft and replay
  - 54.4.5 Golden SAML and issuer-key theft
  - 54.4.6 Kerberos and NTLM attacks
  - 54.4.7 OAuth redirect attacks and consent phishing
  - 54.4.8 JWT attacks
  - 54.4.9 Certificate compromise
  - 54.4.10 Confused deputies
  - 54.4.11 Privilege escalation
  - 54.4.12 Supply-chain attacks against workloads
  - 54.4.13 Summary
- 54.5 End-to-end flows
  - 54.5.1 Ten attacks, three configurations
  - 54.5.2 Golden SAML-style forgery, step by step
  - 54.5.3 Halyard from the attacker's side: a complete walkthrough
- 54.6 Failure modes
  - 54.6.1 How defences fail
  - 54.6.2 Common mistakes
- 54.7 Trade-offs
  - 54.7.1 Decisions
  - 54.7.2 Comparison with alternatives
  - 54.7.3 When not to use it
- 54.8 Production reality
  - 54.8.1 Enterprise One's adversary emulation programme
  - 54.8.2 Prioritisation
- 54.9 Security
- 54.10 Practice
  - 54.10.1 Practical implementation: Lab 43
  - 54.10.2 Exercises
  - 54.10.3 Investigation: the Okta support-system intrusion (2023)
  - 54.10.4 Architecture challenge
  - 54.10.5 Review questions

### Chapter 55 — Identity Security Monitoring and Audit

*COMPLETE v1.0.1 · Lab 44 · page `ch55.html`*

- 55.1 Why
  - 55.1.1 The problem: accountability needs records that hold up
  - 55.1.2 What came before, and its limits
  - 55.1.3 Problems being solved
- 55.2 Foundations
  - 55.2.1 Where this sits
  - 55.2.2 Before you read
  - 55.2.3 Key terms
- 55.3 Mental models
  - 55.3.1 A record is evidence only if it is five things
  - 55.3.2 One schema, many dialects
  - 55.3.3 Identity logs are personal data
  - 55.3.4 Evidence is a query, not a folder
  - 55.3.5 Missing evidence is a finding, not a gap to explain away
- 55.4 Mechanics
  - 55.4.1 What to log, by category
  - 55.4.2 A common event schema
  - 55.4.3 Collection and transport
  - 55.4.4 Integrity
  - 55.4.5 Time
  - 55.4.6 SIEM integration and dashboards
  - 55.4.7 Detection engineering and alert correlation
  - 55.4.8 Audit evidence: mapping records to controls
  - 55.4.9 Retention and privacy
  - 55.4.10 Incident forensics
- 55.5 End-to-end flows
  - 55.5.1 From raw record to evidence
  - 55.5.2 An evidence request
  - 55.5.3 Halyard: from alerts to evidence and deadlines — a complete walkthrough
- 55.6 Failure modes
  - 55.6.1 Operational failure modes
  - 55.6.2 Common mistakes
- 55.7 Trade-offs
  - 55.7.1 Decisions
  - 55.7.2 Comparison with alternatives
  - 55.7.3 When not to use it
- 55.8 Production reality
  - 55.8.1 Architecture at Enterprise One
  - 55.8.2 Operations
  - 55.8.3 Cost
- 55.9 Security
- 55.10 Practice
  - 55.10.1 Practical implementation: Lab 44
  - 55.10.2 Exercises
  - 55.10.3 Investigation: Storm-0558 and the logs that were there
  - 55.10.4 Architecture challenge
  - 55.10.5 Review questions

### Chapter 56 — Identity Incident Response and Recovery

*COMPLETE v1.0.1 · Lab 45 · page `ch56.html`*

- 56.1 Why
  - 56.1.1 The problem: identity outlives the intrusion
  - 56.1.2 What came before, and its limits
  - 56.1.3 Problems being solved
- 56.2 Foundations
  - 56.2.1 Where this sits
  - 56.2.2 Before you read
  - 56.2.3 Key terms
- 56.3 Mental models
  - 56.3.1 Revoking a credential does not revoke what it issued
  - 56.3.2 Contain by cutting edges, not by chasing artefacts
  - 56.3.3 Restore trust last, in dependency order
  - 56.3.4 The attacker is watching the response
  - 56.3.5 Rotate twice where systems remember once
- 56.4 Mechanics
  - 56.4.1 Incident classification
  - 56.4.2 Credential compromise and account takeover
  - 56.4.3 Signing-key compromise (token issuers)
  - 56.4.4 Certificate and CA compromise
  - 56.4.5 Identity provider compromise
  - 56.4.6 Emergency revocation and token invalidation at scale
  - 56.4.7 Trust-relationship recovery
  - 56.4.8 Forensic investigation
  - 56.4.9 Disaster recovery for identity
  - 56.4.10 Lessons learned
- 56.5 End-to-end flows
  - 56.5.1 Recovery order in one figure
  - 56.5.2 Halyard: containment and recovery — a complete walkthrough
- 56.6 Failure modes
  - 56.6.1 Operational failure modes
  - 56.6.2 Common mistakes
- 56.7 Trade-offs
  - 56.7.1 Decisions
  - 56.7.2 Comparison with alternatives
  - 56.7.3 When not to use it
- 56.8 Production reality
  - 56.8.1 Playbooks and roles
  - 56.8.2 Relying-party inventory
  - 56.8.3 Out-of-band and break-glass
- 56.9 Security
- 56.10 Practice
  - 56.10.1 Practical implementation: Lab 45
  - 56.10.2 Exercises
  - 56.10.3 Investigation: CircleCI (January 2023)
  - 56.10.4 Architecture challenge
  - 56.10.5 Review questions

## Part XI — Enterprise Implementation and Reference Architectures

### Chapter 57 — Building an Enterprise Identity Platform

*COMPLETE v1.0.1 · exercises · page `ch57.html`*

- 57.1 Why
  - 57.1.1 The problem: identity assembled application by application
  - 57.1.2 What came before, and its limits
  - 57.1.3 Problems being solved
- 57.2 Foundations
  - 57.2.1 Where this sits
  - 57.2.2 Before you read
  - 57.2.3 Key terms
- 57.3 Mental models
  - 57.3.1 Capabilities, not products
  - 57.3.2 The platform is a product with customers
  - 57.3.3 Every edge carries one kind of artefact
  - 57.3.4 Separate what must fail separately
  - 57.3.5 Build where you are different, buy where you are not
- 57.4 Mechanics
  - 57.4.1 The capability map
  - 57.4.2 Build, buy or adopt
  - 57.4.3 Identity provider selection
  - 57.4.4 Authentication architecture
  - 57.4.5 Federation architecture and the broker
  - 57.4.6 Authorization architecture
  - 57.4.7 Directory integration
  - 57.4.8 Identity lifecycle
  - 57.4.9 Audit and compliance
  - 57.4.10 Enterprise integration patterns
  - 57.4.11 Reference ADRs
- 57.5 End-to-end flows
  - 57.5.1 The flagship scenarios on the platform
  - 57.5.2 Onboarding an API
  - 57.5.3 A settlement API for partners, across the whole platform: a complete walkthrough
- 57.6 Failure modes
  - 57.6.1 Platform failure modes
  - 57.6.2 Common mistakes
- 57.7 Trade-offs
  - 57.7.1 Decisions
  - 57.7.2 Comparison with alternatives
  - 57.7.3 When not to use it
- 57.8 Production reality
  - 57.8.1 Teams and ownership
  - 57.8.2 Objectives
  - 57.8.3 Roadmap
- 57.9 Security
- 57.10 Practice
  - 57.10.1 Practical implementation: exercises over the labs
  - 57.10.2 Exercises
  - 57.10.3 Investigation: a test tenant outside the platform
  - 57.10.4 Architecture challenge
  - 57.10.5 Review questions

### Chapter 58 — Cloud Identity Architecture

*COMPLETE v1.0.1 · Lab 42 (Terraform part) · page `ch58.html`*

- 58.1 Why
  - 58.1.1 The problem: three identity systems, one enterprise
  - 58.1.2 What came before, and its limits
  - 58.1.3 Problems being solved
- 58.2 Foundations
  - 58.2.1 Where this sits
  - 58.2.2 Before you read
  - 58.2.3 Key terms
- 58.3 Mental models
  - 58.3.1 Each cloud is a relying party of your IdP
  - 58.3.2 A workload's identity travels as a token, never as a key
  - 58.3.3 Trust policies are where federation goes wrong
  - 58.3.4 Guardrails bound, they do not grant
  - 58.3.5 Effective permissions are what matter
- 58.4 Mechanics
  - 58.4.1 The three identity models
  - 58.4.2 AWS identity architecture
  - 58.4.3 Microsoft Azure identity architecture
  - 58.4.4 Google Cloud identity architecture
  - 58.4.5 Multi-account and multi-subscription identity
  - 58.4.6 Cloud federation for humans
  - 58.4.7 Workload identity and cross-cloud trust
  - 58.4.8 Cloud authorization
  - 58.4.9 Cloud security monitoring
- 58.5 End-to-end flows
  - 58.5.1 One workload, three clouds
  - 58.5.2 The reporting export and an administrator's change: a complete walkthrough
- 58.6 Failure modes
  - 58.6.1 Operational failure modes
  - 58.6.2 Common mistakes
- 58.7 Trade-offs
  - 58.7.1 Decisions
  - 58.7.2 Comparison with alternatives
  - 58.7.3 When not to use it
- 58.8 Production reality
  - 58.8.1 Enterprise One's cloud identity estate
  - 58.8.2 Operations
- 58.9 Security
- 58.10 Practice
  - 58.10.1 Practical implementation: Lab 42's Terraform and Lab 22
  - 58.10.2 Exercises
  - 58.10.3 Investigation: the Snowflake customer-instance campaign (2024)
  - 58.10.4 Architecture challenge
  - 58.10.5 Review questions

### Chapter 59 — Kubernetes and Cloud-Native Identity Reference Architecture

*COMPLETE v1.0.2 · Lab 42 · page `ch59.html`*

- 59.1 Why
  - 59.1.1 The problem: many identities, one cluster
  - 59.1.2 What came before, and its limits
  - 59.1.3 Problems being solved
- 59.2 Foundations
  - 59.2.1 Where this sits
  - 59.2.2 Before you read
  - 59.2.3 Key terms
- 59.3 Mental models
  - 59.3.1 The service account is the workload's name everywhere
  - 59.3.2 The API server is a relying party with its own policy
  - 59.3.3 Admission is identity policy at birth
  - 59.3.4 Tokens should be minted for one audience
  - 59.3.5 The reference is code, and code is tested
- 59.4 Mechanics
  - 59.4.1 The Kubernetes identity model
  - 59.4.2 Human and pipeline authentication: structured authentication configuration
  - 59.4.3 Service-account security
  - 59.4.4 Workload identity: one name, four credentials
  - 59.4.5 EKS identity: IRSA and EKS Pod Identity
  - 59.4.6 SPIFFE/SPIRE, Istio and Envoy
  - 59.4.7 Certificate management
  - 59.4.8 External Secrets
  - 59.4.9 Policy enforcement: admission as identity policy
  - 59.4.10 Terraform implementation
- 59.5 End-to-end flows
  - 59.5.1 A deployment and a request
  - 59.5.2 payments-api from commit to call: a complete walkthrough
- 59.6 Failure modes
  - 59.6.1 Operational failure modes
  - 59.6.2 Common mistakes
- 59.7 Trade-offs
  - 59.7.1 Decisions
  - 59.7.2 Comparison with alternatives
  - 59.7.3 When not to use it
- 59.8 Production reality
  - 59.8.1 Architecture at Enterprise One
  - 59.8.2 Operations
  - 59.8.3 Upgrades and deprecations
- 59.9 Security
- 59.10 Practice
  - 59.10.1 Practical implementation: Lab 42
  - 59.10.2 Exercises
  - 59.10.3 Investigation: IngressNightmare (CVE-2025-1974) and a service account that could read every Secret
  - 59.10.4 Architecture challenge
  - 59.10.5 Review questions

### Chapter 60 — Identity Platform Operations, Migration and Resilience

*COMPLETE v1.0.1 · Lab 45 · page `ch60.html`*

- 60.1 Why
  - 60.1.1 The problem: the dependency of everything
  - 60.1.2 What came before, and its limits
  - 60.1.3 Problems being solved
- 60.2 Foundations
  - 60.2.1 Where this sits
  - 60.2.2 Before you read
  - 60.2.3 Key terms
- 60.3 Mental models
  - 60.3.1 A Region you cannot sign tokens in is a Region you cannot fail over to
  - 60.3.2 Publish before you sign; retire after the last token expires
  - 60.3.3 Break-glass must not depend on the glass
  - 60.3.4 A migration is an authorization change
  - 60.3.5 The storm is the design load
- 60.4 Mechanics
  - 60.4.1 Identity platform availability and high availability
  - 60.4.2 Multi-Region architecture
  - 60.4.3 Disaster recovery
  - 60.4.4 Backup and restore
  - 60.4.5 Key management
  - 60.4.6 Signing-key rotation
  - 60.4.7 Certificate lifecycle
  - 60.4.8 Token revocation at operational scale
  - 60.4.9 Performance, scalability and capacity planning
  - 60.4.10 Break-glass access
  - 60.4.11 Migration strategies
  - 60.4.12 Testing identity systems
  - 60.4.13 Operational maturity
  - 60.4.14 Cost optimisation
- 60.5 End-to-end flows
  - 60.5.1 The Halden migration in one figure
  - 60.5.2 Resilience designs compared
  - 60.5.3 Halden from AD FS to C-01: a complete walkthrough
- 60.6 Failure modes
  - 60.6.1 Operational failure modes
  - 60.6.2 Common mistakes
- 60.7 Trade-offs
  - 60.7.1 Decisions
  - 60.7.2 Comparison with alternatives
  - 60.7.3 When not to use it
- 60.8 Production reality
  - 60.8.1 Operating model
  - 60.8.2 Drills
  - 60.8.3 Migration programme
- 60.9 Security
- 60.10 Practice
  - 60.10.1 Practical implementation: Lab 45
  - 60.10.2 Exercises
  - 60.10.3 Investigation: a signing key that outlived its era
  - 60.10.4 Architecture challenge
  - 60.10.5 Review questions

### Chapter 60A — Post-Quantum Migration for Identity Infrastructure

*COMPLETE v1.0.1 · Lab 41 · page `ch60a.html`*

- 60A.1 Why
  - 60A.1.1 The problem: two clocks
  - 60A.1.2 What came before, and its limits
  - 60A.1.3 Problems being solved
- 60A.2 Foundations
  - 60A.2.1 Where this sits
  - 60A.2.2 Before you read
  - 60A.2.3 Key terms
- 60A.3 Mental models
  - 60A.3.1 Confidentiality has a past; signatures have a present
  - 60A.3.2 Hybrid is insurance against two kinds of failure
  - 60A.3.3 Bytes are the migration
  - 60A.3.4 Agility is configuration plus inventory
  - 60A.3.5 Dates are policy, not physics
- 60A.4 Mechanics
  - 60A.4.1 The standards, and their status
  - 60A.4.2 Hybrid key agreement in TLS 1.3
  - 60A.4.3 Post-quantum X.509 and TLS authentication
  - 60A.4.4 Post-quantum JOSE and COSE
  - 60A.4.5 SAML and XML Signature
  - 60A.4.6 HSM, KMS and library readiness
  - 60A.4.7 FIDO and passkeys
  - 60A.4.8 Cryptographic inventory
  - 60A.4.9 Migration sequencing
  - 60A.4.10 Interoperability and fallback detection
  - 60A.4.11 Policy timelines
  - 60A.4.12 Enterprise One's roadmap
- 60A.5 End-to-end flows
  - 60A.5.1 The hybrid handshake, a downgrade, and harvest-now-decrypt-later
  - 60A.5.2 The inventory in waves
  - 60A.5.3 Wave 1 at the edge, and a first post-quantum chain: a complete walkthrough
- 60A.6 Failure modes
  - 60A.6.1 Operational failure modes
  - 60A.6.2 Common mistakes
- 60A.7 Trade-offs
  - 60A.7.1 Decisions
  - 60A.7.2 Comparison with alternatives
  - 60A.7.3 When not to use it
- 60A.8 Production reality
  - 60A.8.1 Programme
  - 60A.8.2 Telemetry
  - 60A.8.3 Testing
- 60A.9 Security
- 60A.10 Practice
  - 60A.10.1 Practical implementation: Lab 41
  - 60A.10.2 Exercises
  - 60A.10.3 Investigation: a hybrid handshake trace
  - 60A.10.4 Architecture challenge
  - 60A.10.5 Review questions

## Part XII — Standards, Governance and the Future

### Chapter 61 — Identity Standards and Regulatory Frameworks

*COMPLETE v1.0.1 · exercises · page `ch61.html`*

- 61.1 Why
  - 61.1.1 The problem: many documents, one architecture
  - 61.1.2 What came before, and its limits
  - 61.1.3 Problems being solved
- 61.2 Foundations
  - 61.2.1 Where this sits
  - 61.2.2 Before you read
  - 61.2.3 Key terms
- 61.3 Mental models
  - 61.3.1 Standards say how; regulation says what, and who answers for it
  - 61.3.2 Status is a dated fact, not a property
  - 61.3.3 Interoperability happens in profiles
  - 61.3.4 Map obligations to controls, not controls to obligations
  - 61.3.5 A certificate is evidence of a test, not of security
- 61.4 Mechanics
  - 61.4.1 The standards bodies and what their labels mean
  - 61.4.2 The standards map, November 2026
  - 61.4.3 Assurance frameworks
  - 61.4.4 Security management and control frameworks
  - 61.4.5 Regulation for a payments and lending firm
  - 61.4.6 Tracking standards and regulation
  - 61.4.7 Mapping requirements to controls
  - 61.4.8 Where the book's earlier chapters stand against this map
- 61.5 End-to-end flows
  - 61.5.1 A regulatory change through Enterprise One: a complete walkthrough
  - 61.5.2 One control, many citations
- 61.6 Failure modes
  - 61.6.1 Operational failure modes
  - 61.6.2 Common mistakes
- 61.7 Trade-offs
  - 61.7.1 Decisions
  - 61.7.2 Comparison with alternatives
  - 61.7.3 When not to use it
- 61.8 Production reality
  - 61.8.1 Ownership at Enterprise One
  - 61.8.2 Measurement
  - 61.8.3 Supplier management
- 61.9 Security
- 61.10 Practice
  - 61.10.1 Practical implementation: exercises
  - 61.10.2 Exercises
  - 61.10.3 Investigation: the status history of one specification
  - 61.10.4 Architecture challenge
  - 61.10.5 Review questions

### Chapter 62 — Enterprise Identity Governance and Architecture Maturity

*COMPLETE v1.0.2 · exercises · page `ch62.html`*

- 62.1 Why
  - 62.1.1 The problem: architecture decays without owners
  - 62.1.2 What came before, and its limits
  - 62.1.3 Problems being solved
- 62.2 Foundations
  - 62.2.1 Where this sits
  - 62.2.2 Before you read
  - 62.2.3 Key terms
- 62.3 Mental models
  - 62.3.1 Governance decides who decides
  - 62.3.2 An identity without an owner is debt
  - 62.3.3 A decision not recorded is a decision that will be made again
  - 62.3.4 Maturity is per capability and must be evidenced
  - 62.3.5 Measure outcomes, and expect gaming
- 62.4 Mechanics
  - 62.4.1 The governance operating model
  - 62.4.2 Ownership and the RACI
  - 62.4.3 Control frameworks and risk management
  - 62.4.4 Architecture review and the ADR practice
  - 62.4.5 Identity debt
  - 62.4.6 Maturity models: what they measure, and the book's own
  - 62.4.7 KPIs and KRIs
  - 62.4.8 Audit readiness
  - 62.4.9 Enterprise One's self-assessment
- 62.5 End-to-end flows
  - 62.5.1 A partner agent asks for write access: a complete walkthrough
- 62.6 Failure modes
  - 62.6.1 Operational failure modes
  - 62.6.2 Common mistakes
- 62.7 Trade-offs
  - 62.7.1 Decisions
  - 62.7.2 Comparison with alternatives
  - 62.7.3 When not to use it
- 62.8 Production reality
  - 62.8.1 Cadence and reporting
  - 62.8.2 Tooling
  - 62.8.3 People
- 62.9 Security
- 62.10 Practice
  - 62.10.1 Practical implementation: exercises on the book's own records
  - 62.10.2 Exercises
  - 62.10.3 Investigation: Storm-0558 as a governance failure
  - 62.10.4 Architecture challenge
  - 62.10.5 Review questions

### Chapter 63 — Future of Authentication and Authorization

*COMPLETE v1.0.1 · exercises · page `ch63.html`*

- 63.1 Why
  - 63.1.1 The problem: architecture lasts longer than predictions
  - 63.1.2 What came before, and its limits
  - 63.1.3 Problems being solved
- 63.2 Foundations
  - 63.2.1 Where this sits
  - 63.2.2 Before you read
  - 63.2.3 Key terms and evidence classes
- 63.3 Mental models
  - 63.3.1 Deployment and standards overtake each other
  - 63.3.2 Every stronger credential moves the attack to recovery
  - 63.3.3 Authorization is becoming continuous and external
  - 63.3.4 Agents are delegation at machine speed
  - 63.3.5 Cryptographic change takes a decade
- 63.4 Mechanics: the outlook by topic
  - 63.4.1 Passkeys: ubiquity and the synced-credential trade-off
  - 63.4.2 Account recovery: the new weakest link
  - 63.4.3 Identity proofing under deepfakes and injection
  - 63.4.4 Verifiable credentials and wallets
  - 63.4.5 Agentic authorization
  - 63.4.6 Workload identity standardisation
  - 63.4.7 Continuous authorization
  - 63.4.8 Externalised authorization and policy as code
  - 63.4.9 Post-quantum cryptography
  - 63.4.10 The next steps of federation
  - 63.4.11 Privacy-preserving authentication
  - 63.4.12 The horizon in one figure
- 63.5 End-to-end flows
  - 63.5.1 A deepfake-assisted recovery attempt in 2027: a complete walkthrough
  - 63.5.2 Adopting a draft: ID-JAG for enterprise agents
- 63.6 Failure modes
  - 63.6.1 Failure modes of adopting the future
  - 63.6.2 Common mistakes
- 63.7 Trade-offs
  - 63.7.1 Decisions
  - 63.7.2 Comparison with alternatives
  - 63.7.3 When not to use it
- 63.8 Production reality
  - 63.8.1 The horizon review at Enterprise One
  - 63.8.2 Budget and capacity
  - 63.8.3 Telemetry as the source of truth
- 63.9 Security
- 63.10 Practice
  - 63.10.1 Practical implementation: exercises over the labs
  - 63.10.2 Exercises
  - 63.10.3 Investigation: FinCEN's deepfake alert against Enterprise One's proofing
  - 63.10.4 Architecture challenge
  - 63.10.5 Review questions

### Chapter 64 — The Complete Enterprise Identity Blueprint

*COMPLETE v1.0.3 · exercises · page `ch64.html`*

- 64.1 Why
  - 64.1.1 The problem: correct parts, incoherent whole
  - 64.1.2 What came before, and its limits
  - 64.1.3 Problems being solved
- 64.2 Foundations
  - 64.2.1 Where this sits
  - 64.2.2 Before you read
  - 64.2.3 Key terms
- 64.3 Mental models
  - 64.3.1 One architecture, nine views
  - 64.3.2 Flows, not boxes, prove an architecture
  - 64.3.3 Boundaries are where trust is checked
  - 64.3.4 Every decision has an owner and a record
  - 64.3.5 The blueprint is a product, not a document
- 64.4 Mechanics: the blueprint
  - 64.4.1 The nine views assembled
  - 64.4.2 Populations and identities
  - 64.4.3 Deployment model
  - 64.4.4 Technology decisions and the ADR register
  - 64.4.5 Security boundaries and trust relationships
  - 64.4.6 Data flows
  - 64.4.7 Operational model
  - 64.4.8 The consolidated threat model
- 64.5 End-to-end flows
  - 64.5.1 The ten flagship scenarios through the final architecture
  - 64.5.2 Jon leaves while his assistant is working: a complete walkthrough
- 64.6 Failure modes
  - 64.6.1 Cross-cutting failure modes
  - 64.6.2 Common mistakes
- 64.7 Trade-offs
  - 64.7.1 The blueprint's major decisions
  - 64.7.2 Comparison with alternatives
  - 64.7.3 When not to use it
- 64.8 Production reality: the implementation roadmap
  - 64.8.1 Phases and exit criteria
  - 64.8.2 What makes the roadmap credible
  - 64.8.3 Funding and capacity
- 64.9 Security
- 64.10 Practice
  - 64.10.1 Capstone project
  - 64.10.2 Final architecture challenge
  - 64.10.3 Investigation: two intrusions against the final blueprint
  - 64.10.4 Review questions

---

## Back matter

Generated by `tools/book_matter.py` from the project files: Glossary (`glossary.html`) · Acronyms (`acronyms.html`) · Standards index (`standards.html`) · RFC index (`rfc-index.html`) · Architecture diagram index (`diagram-index.html`) · Laboratory index (`lab-index.html`) · Bibliography (`bibliography.html`) · Subject index (`subject-index.html`).

## Appendices

- Appendix A — Enterprise One reference architecture (generated from `reference-architecture/ENTERPRISE_ONE.md`; `appendix-a.html`).
- Appendix B — Canonical diagrams CD-1 to CD-9 (`appendices/canonical-diagrams.md`; `canonical.html`).
- Appendix C — Architecture decision records ADR-001 to ADR-022 (generated from `ARCHITECTURE_DECISIONS.md` and `adr/`; `appendix-c.html`).
