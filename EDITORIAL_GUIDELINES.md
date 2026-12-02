# EDITORIAL GUIDELINES — Identity Engineering

**Status:** PROPOSED (Phase 1) · **Version:** 0.3.0 · **Date:** 2026-11-12 · ten-part structure adopted 2026-11-21 (§3) · five editorial rules adopted 2026-11-23 (§3A; previous version archived as `archive/EDITORIAL_GUIDELINES-pre-rules-2026-11-23.md`)

These guidelines bind every chapter, lab, diagram and appendix. They implement §§3, 6, 12, 14 and 15 of the authoring instruction and add the concrete conventions needed to keep 70 chapters consistent.

---

## 1. Voice and register

- Write as an advanced textbook and engineering reference: precise, explanatory, neutral. Third person or inclusive first person plural ("we validate the signature") — never second-person marketing ("you'll love").
- **Prose carries reasoning.** Use tables for comparison, diagrams for architecture and flows, code blocks for implementation. A section made only of bullet points is a draft, not a finished section.
- Explain *why* before *how*. Each protocol section opens with the problem it solves and the threat it addresses.
- No vendor promotion. Products are named when they are the implementation used in a lab or a widely deployed reference; capabilities are described neutrally with their limitations.
- Avoid unsupported superlatives ("most secure", "industry standard") unless a cited source supports the claim.

## 2. Terminology discipline

### 2.1 Mandatory distinctions

The following pairs are never used interchangeably. The first use in each chapter of either term in a pair links to its glossary entry.

| Pair | Rule of thumb |
|---|---|
| Identification / authentication | Identification is a *claim* of who; authentication is *verification* of that claim. |
| Authentication / authorization | Authentication establishes a principal; authorization decides what that principal may do. |
| Authentication / identity proofing | Proofing binds a real-world identity to a digital one at enrollment; authentication re-verifies control of a credential later. |
| Federation / SSO | Federation is a trust relationship across administrative domains; SSO is a user experience that may or may not use federation. |
| Authorization (decision) / access enforcement | A PDP decides; a PEP enforces. A decision that is not enforced is not access control. |
| Access token / ID token | An access token is for a resource server; an ID token is for the client (relying party) and must never be sent to an API as authorization. |
| Access token / refresh token | Refresh tokens are presented only to the authorization server. |
| JWT / opaque token | A format distinction, not a security level distinction. |
| Authentication assurance / authorization confidence | AAL describes the strength of authentication; authorization confidence describes the reliability of the inputs to a decision. |
| User identity / application identity | An OAuth client identity is not a user identity, even when the client acts for a user. |
| Workload identity / device identity | A workload is software executing for a purpose; a device is hardware. They may be attested together but are distinct principals. |
| Identity management / access management | Lifecycle of identities and attributes versus run-time control of access. |
| Authentication protocol / authorization framework | OIDC and SAML authenticate; OAuth 2.0 delegates authorization. |
| Cryptographic authentication / cryptographic authorization | Proving possession of a key authenticates the key holder; it does not by itself grant access to a resource. |

### 2.2 Preferred terms

| Use | Do not use (except when quoting) |
|---|---|
| principal (general), subject (in a token or policy) | "user" when the principal may be non-human |
| authorization server (OAuth), OpenID Provider (OIDC), identity provider (generic, SAML) | "auth server" |
| relying party (OIDC, WebAuthn), service provider (SAML), client (OAuth) | "app" when the role matters |
| resource server | "backend" when the role matters |
| sender-constrained token | "bound token" without saying to what |
| passkey (a discoverable FIDO credential, synced or device-bound — state which) | "passkey" for any WebAuthn credential |
| Internet-Draft | "RFC draft", "proposed RFC" |
| allowlist / denylist | whitelist / blacklist |

Product names follow vendor capitalization (Microsoft Entra ID, Amazon EKS, AWS IAM Identity Center). Former names are given once in parentheses when historically relevant (Microsoft Entra ID, formerly Azure Active Directory).

### 2.3 Acronyms

Every acronym is expanded on first use **in each chapter**, then used consistently. All acronyms are recorded in `ACRONYMS.md`. Acronyms that are themselves protocol names (OAuth, SAML) are expanded once in the chapter that owns them and thereafter in the first use per chapter.

## 3. Chapter template — the ten-part philosophy (adopted 2026-11-21)

The author adopted one structural philosophy for all of his technical books. Every chapter is organised into ten numbered parts, always with the same numbers, so that `NN.4` is always Mechanics and `NN.9` always Security, in every chapter:

| # | Part | Question it answers | Absorbs these sections of the spec's 30-section template (§12) |
|---|---|---|---|
| NN.1 | **Why** | Why does this exist? | 3 Historical background, 4 Problems being solved |
| NN.2 | **Foundations** | What must the reader understand first? | Prerequisites box (chapters to read first), 5 Core terminology |
| NN.3 | **Mental models** | Which abstractions make it understandable? | New: 3–5 core models, each ending in a one-line rule |
| NN.4 | **Mechanics** | How does it work internally? | 6 Technical foundations, 8 Internal components, 9 Protocol operation, 11 Data formats, 12 Cryptographic foundations, 13 Trust model |
| NN.5 | **End-to-end flows** | What happens in real scenarios? | 10 Detailed message exchanges, worked scenarios, sequence and animated figures |
| NN.6 | **Failure modes** | How does it fail, and why? | 22 Failure modes (operational: clocks, keys, outages, partial state), 24 Common mistakes and anti-patterns |
| NN.7 | **Trade-offs** | What must engineers decide? | 23 Comparison with alternatives, 25 Architecture decision guidance (decision table: options, choose when, cost) |
| NN.8 | **Production reality** | How does it work in real environments? | 7 Architecture, 15 Enterprise architecture patterns (Enterprise One), 19 Production deployment, 20 Monitoring, 21 Performance and scalability |
| NN.9 | **Security** | What are the risks and attack surfaces? | 16 Security threat model, 17 Attack scenarios, 18 Defensive controls |
| NN.10 | **Practice** | How does the reader build skill? | 14 Practical implementation, 26 Hands-on laboratory, exercises, one **investigation** (analyse a real incident, CVE or trace), one **architecture challenge** (open design problem), 27 Review questions |

Unnumbered front and back matter: **Chapter overview** and **Learning objectives** before NN.1; **Key takeaways**, **Further reading** and **Official references** after NN.10.

Rules:

- Security is also woven through: attack points are flagged inside Mechanics and End-to-end flows (and in figures), while NN.9 consolidates the threat model.
- Subsections are numbered `NN.P.M` within their part. A part with nothing genuine to say is kept short rather than padded; a part is never omitted silently — if it is folded into another, the front matter records it.
- Every Mental model ends with a rule in bold (*Rule:* …). Every Trade-offs part contains at least one decision table.
- Chapters written before 2026-11-21 were restructured into this form; their pre-restructure versions are archived under `archive/chNN-vX.Y.Z/`.

Each chapter file begins with a metadata block:

```yaml
---
chapter: "14"
title: "Modern OAuth 2.0 Security"
part: "III"
status: DRAFTING            # NOT STARTED | RESEARCHING | DRAFTING | TECHNICAL REVIEW | REVISION REQUIRED | COMPLETE
version: 0.3.0
standards_checked: 2026-11-12
omitted_template_sections: []   # e.g. ["Performance and scalability: covered in 15.8.4"]
structure: ten-part             # the 2026-11-21 philosophy
enterprise_one_elements: [C-03, TB-2, AF-04]
labs: [lab-05]
---
```

## 3A. Editorial rules (adopted 2026-11-23)

The author added five strict rules on top of the ten-part structure. They bind every chapter, new or retrofitted, and are enforced by Gate 11 of `QUALITY_CHECKLIST.md`. A chapter that breaks one of them fails review regardless of its other merits.

### 3A.1 Rule 1 — every chapter has a clear reason to exist

A reader must be able to find, in fixed places, the answers to eight questions:

| Question | Where it is answered |
|---|---|
| Why does this topic exist? | NN.1 Why, opening subsection |
| What problem does it solve? | NN.1 Why |
| What did the industry use before, and what were its limitations? | NN.1 Why (history is told as a sequence of problems and the limits of each answer, not as a list of dates) |
| What are the fundamental concepts? | NN.2 Foundations and NN.3 Mental models |
| How does it work internally? | NN.4 Mechanics |
| How does it interact with the rest of identity? | NN.2 **Where this sits** (Rule 2) and NN.8 Production reality |
| Where should it be used? | NN.7 Trade-offs, decision table |
| Where should it **not** be used? | NN.7 Trade-offs, **When not to use it** (Rule 5) |

An applier chapter (one that uses a concept owned elsewhere) answers the first three questions for its own subject in one or two paragraphs and links to the owner for the rest.

### 3A.2 Rule 2 — protocols are never disconnected islands

OAuth, OIDC, SAML, JWT, SCIM, mTLS, SPIFFE, Kerberos, FIDO and every other technology are always placed in the same recurring enterprise architecture: Enterprise One (`reference-architecture/ENTERPRISE_ONE.md`, Chapter 4).

- **NN.2 opens with a "Where this sits" subsection** (`NN.2.1 Where this sits`). It contains (a) the relevant canonical diagram (Rule 3) with the chapter's region highlighted, produced by the highlight API (`RESUME_NOTES.md`, "Canonical diagrams"); and (b) one paragraph naming what the technology connects to — by Enterprise One component (`C-xx`), trust boundary (`TB-x`) and flow (`AF-xx`, `AZ-xx`) identifiers — and which chapters cover each neighbour. The "Before you read" box follows it.
- Every protocol is shown inside at least one Enterprise One flow, together with the other components that flow touches, before it is shown in isolation.
- When a chapter mentions a neighbouring technology, it says how the two meet (which token, assertion, certificate or event crosses between them) rather than only naming it.
- The chapter metadata `enterprise_one_elements` lists every component, boundary and flow the chapter depicts.

### 3A.3 Rule 3 — reuse the canonical diagrams

A fixed set of nine canonical identity diagrams recurs throughout the book. Chapters **highlight or augment** portions of them; they do not invent new architecture pictures.

| ID | Canonical diagram | What it shows | HTML source | Primary users |
|---|---|---|---|---|
| CD-1 | Enterprise identity ecosystem | All Enterprise One identity components, trust boundaries and principal populations on one page | `canon-cd1.html` | Ch 1, 4 and every chapter's orientation |
| CD-2 | Human identity lifecycle | The fourteen lifecycle steps (Section 1.3.5.3) and the systems that perform them for a workforce identity: HR, IGA, directories, IdP, provisioning, applications, signals | `canon-cd2.html` | Ch 2, 11, 19, 41, 42 |
| CD-3 | Authentication architecture | Principal, authenticator, client, verifier/IdP, risk engine, credential store, session and token issuance to relying parties | `canon-cd3.html` | Part II, Ch 16 |
| CD-4 | Federation trust architecture | Partner and external IdPs, broker, internal IdPs, relying parties and SaaS, metadata and key trust, cloud federation | `canon-cd4.html` | Part III |
| CD-5 | Authorization decision and enforcement architecture | PAP, PDP, PIPs, relationship store, token services, PEPs at gateway, mesh, service and MCP gateway, decision logs | `canon-cd5.html` | Part IV, Ch 30, 45 |
| CD-6 | Machine identity architecture | PKI and key custody, SPIRE, clusters and mesh, cloud workload federation, M2M authorization server, CI/CD, secrets, devices | `canon-cd6.html` | Part V |
| CD-7 | Zero Trust reference architecture | NIST SP 800-207 logical components mapped to Enterprise One: subject and device, PEPs, policy engine and administrator, signal sources — with the perimeter controls that remain | `canon-cd7.html` | Part VI |
| CD-8 | Enterprise identity platform | The identity platform as layered capabilities (governance, access, authorization, workload identity, custody, detection, enforcement) and the teams and consumers it serves | `canon-cd8.html` | Part XI, Ch 57, 64 |
| CD-9 | Identity attack surface | Where identity attacks enter Enterprise One: phishing and AiTM, session and token theft, consent and integration abuse, federation key theft, Kerberos attacks, recovery fraud, NHI secret leaks, workload impersonation, policy tampering, agent tool misuse, privileged compromise | `canon-cd9.html` | Ch 1, every NN.9, Part X |

Rules:

- **One source.** The diagrams are defined once, in `publication/html/figures/src/canonical.py` (nodes with stable Enterprise One identifiers, trust-boundary groups, labelled edges, one description per node). The full figures are collected on the "Canonical diagrams" page of the HTML edition and as SVG in `diagrams/canonical/` for print.
- **Highlight, do not redraw.** A chapter shows its region of a canonical diagram with a highlight variant (one line in `canonical.py`'s chapter list). Chapter-specific notes may be attached to highlighted nodes.
- **Extend the canonical set, not a local copy.** If a needed component or edge is missing, add it to `canonical.py` (and record the refinement in `ENTERPRISE_ONE.md` §13) so every later chapter sees it.
- **New pictures are allowed only for what the canonical diagrams do not depict:** message sequences, data structures, decision trees, timelines, state machines, comparisons and attack walk-throughs. Even these use Enterprise One names and identifiers.
- **Numbering.** The "Where this sits" figure is numbered **Figure NN.0** in every chapter, so that adding it does not renumber existing figures; its caption names the canonical diagram (for example "Figure 8.0 — Where FIDO2 and passkeys sit in the authentication architecture (CD-3)").

### 3A.4 Rule 4 — every major technology has an end-to-end flow

- **NN.5 End-to-end flows contains at least one complete numbered walkthrough** that crosses *all* involved components, from the triggering event to the final state — including the token or assertion at each hop, the check performed at each verifier, the decision and its enforcement, and the audit record or signal emitted. Each step names the Enterprise One component (`C-xx`) that acts. At least one failure or attack branch is walked through as well.
- A sequence diagram may accompany the walkthrough, but does not replace it: the numbered prose explains *why* each step happens.
- The ten flagship scenarios below are each owned by one chapter, which must contain the complete walkthrough; other chapters refer to it rather than repeating it, and later chapters extend it.

| # | Flagship scenario | Owner now | Extended later in | Canonical diagrams crossed | Enterprise One flows |
|---|---|---|---|---|---|
| FS-01 | A new employee joins (joiner: HR record to first sign-in) | Ch 19 | Ch 41 | CD-2, CD-1 | C-12 → C-11 → C-01/C-02 → C-37; enrollment via C-08; AF-01 |
| FS-02 | Passkey sign-in | Ch 8 | Ch 16 (as part of OIDC sign-in) | CD-3 | AF-04, AF-01 |
| FS-03 | Accessing an enterprise SaaS application through federation | Ch 17 | Ch 12, 48 | CD-4 | AF-01, AF-02, AF-06 |
| FS-04 | A mobile app calls a backend API | Ch 14 | Ch 45, 46 | CD-3, CD-5 | AF-04, AZ-01, AZ-02 |
| FS-05 | Service-to-service call with workload identity | Ch 30 | Ch 32, 36 | CD-6, CD-5 | AF-09, AF-12, AZ-06 |
| FS-06 | A Kubernetes workload obtains identity and calls an external service | Ch 33 | Ch 59 | CD-6 | AF-10, AZ-07 |
| FS-07 | An authorization engine evaluates a request | Ch 27 | Ch 26, 45 | CD-5 | AZ-02 |
| FS-08 | An employee leaves and access is revoked everywhere | Ch 19 | Ch 41, 40A | CD-2, CD-7 | AZ-12 |
| FS-09 | A compromised refresh token is detected and revoked | Ch 10 (token-family mechanics in Ch 13) | Ch 53, 56 | CD-3, CD-9 | AF-04, AZ-12 |
| FS-10 | An AI agent acts for a user under delegated permissions | Ch 28 | Ch 52, 52A | CD-5, CD-6 | AF-15, AF-16, AZ-09 |

### 3A.5 Rule 5 — brutal honesty about trade-offs

- **NN.7 Trade-offs contains a "When not to use it" subsection** (the last subsection of NN.7). It lists the situations in which the technology is the wrong choice — at least three where they genuinely exist — and for each says what to use instead and why. A technology with no such situations is suspicious: say so explicitly and explain why.
- Claims of superiority are stated with their conditions ("DPoP is better than bearer tokens *when* the client can protect a key"). Costs — operational, cognitive, performance, migration, vendor lock-in — are stated alongside benefits.
- The following corrections of common beliefs are mandatory in the chapters named, and must not be contradicted elsewhere:

| Belief to correct | Must appear in |
|---|---|
| Passkeys are not magic (recovery, synced-credential custody, account takeover through the recovery path, device and ecosystem limits) | Ch 8 (also Ch 6, 11) |
| OAuth is not universal for machines (mTLS, SPIFFE, cloud-native federation and signed requests are often better) | Ch 34 (also Ch 29, 30) |
| JWTs are not automatically better than opaque tokens (revocation, size, leakage of claims, validation mistakes) | Ch 12A (also Ch 13, 15) |
| Decentralized identity does not eliminate trust (issuers, trust lists, wallets and governance remain) | Ch 49 (also Ch 50) |
| Zero Trust does not eliminate perimeter controls (edge filtering, segmentation and DDoS protection remain) | Ch 37 (also Ch 39) |
| mTLS does not solve authorization (it authenticates the peer; the decision is still needed) | Ch 31 (also Ch 30, 36) |
| RBAC is not obsolete (most entitlements are still best expressed as roles) | Ch 22 |
| ABAC is not always simpler (attribute quality, explainability and testing costs) | Ch 23 |
| A service mesh is not always required (libraries, gateways and SPIFFE without a mesh) | Ch 36 |
| Agent identity is not solved by a service account (the delegating human, scope and accountability are lost) | Ch 52 (also Ch 28, 29) |

### 3A.6 Template additions

```text
NN.2 Foundations
  NN.2.1 Where this sits        <- canonical diagram highlight (Figure NN.0) + one paragraph of neighbours
  NN.2.2 Before you read        <- the existing prerequisites box
  ...
NN.5 End-to-end flows
  NN.5.1 <Scenario>: a complete walkthrough   <- numbered steps across every component, plus a failure branch
NN.7 Trade-offs
  ...decision table...
  NN.7.k When not to use it     <- situations, what to use instead, why
```

Chapters retrofitted to these rules record `editorial_rules: 2026-11-23` in their metadata block.

## 4. Protocol explanation format

Every major protocol uses the six-part format of §6 of the authoring instruction (architecture, protocol flow, actual message examples, cryptographic explanation, security analysis, implementation). Additional rules:

- **Sequence diagrams** show every participant, every HTTP request and response with method and path, important headers and parameters, every token or assertion exchange, every cryptographic verification step (as a self-message `Note over` or activation) and at least one error path.
- **Message examples** are complete enough to be parsed. Each field is explained in a table immediately following the example.
- **Line wrapping** of long values in HTTP examples follows the RFC convention and is stated: `(line breaks for display only)`.

## 5. Illustrative values and secrets

- Domains: `enterprise-one.example` for Enterprise One public names; `*.enterprise-one.test` for local laboratory names; `example.com`, `example.org`, `example.net` for third parties (reserved per RFC 2606 and RFC 6761).
- IP addresses: documentation ranges only (`192.0.2.0/24`, `198.51.100.0/24`, `203.0.113.0/24`, `2001:db8::/32`).
- AWS account IDs: `111111111111`, `222222222222`, etc.
- Every key, secret, token and certificate shown in the text is marked with a comment or caption: **"Illustrative value — not a real credential."** Private keys are never printed in full; examples generate keys at lab run time.
- Example JWTs are generated by the lab code with throw-away keys, and the generating command is shown.
- Example personal data uses obviously fictitious names.

## 6. Standards status vocabulary

Every citation of a specification states its status using exactly one of these labels, as of the `standards_checked` date in the chapter metadata:

| Label | Meaning |
|---|---|
| **Internet Standard** / **Proposed Standard** | IETF Standards Track RFC at that maturity. |
| **BCP** | IETF Best Current Practice (state the BCP number). |
| **Informational RFC** / **Experimental RFC** | Non-standards-track RFCs. |
| **Internet-Draft (WG)** | Adopted working-group draft; cite as "work in progress" with draft name and revision. |
| **Internet-Draft (individual)** | Non-adopted draft. |
| **In RFC Editor queue** | IESG-approved, not yet published; number not yet assigned (do not guess a number). |
| **OpenID Final** / **OpenID Implementer's Draft** / **OpenID WG Draft** | OpenID Foundation status. |
| **W3C Recommendation** / **Candidate Recommendation** / **Working Draft** / **Group Note** | W3C maturity. |
| **NIST Final** / **NIST Draft** | NIST publication status (FIPS, SP, IR). |
| **ISO/IEC published** | Include the year. |
| **OASIS Standard** | — |
| **Vendor feature** | A product capability; not a standard. State the product and version. |
| **Deprecated / Obsoleted / Historic** | State what replaces it. |

Never write "the latest version" without a date. Never invent an RFC number for a document that has not been published.

## 7. Citation format

- In text: specification short name plus identifier on first mention, e.g. "OAuth 2.0 Demonstrating Proof of Possession (DPoP, RFC 9449, Proposed Standard)". Subsequent mentions may use "RFC 9449" or "DPoP".
- Section-level citations use the specification's own numbering: "RFC 9700 §4.1.1".
- Every chapter ends with **Further reading** (curated, annotated) and **Official references** (all normative sources cited, with URL and access date).
- Bibliography entries follow the format in `BIBLIOGRAPHY.md` §1 and receive a stable key, e.g. `[RFC9449]`, `[OIDF-FAPI2-SP]`, `[NIST-SP-800-63B-4]`.

## 8. Diagrams

- Source format: **Mermaid**, stored in `diagrams/chNN-<slug>.mmd` and embedded in the chapter. Diagrams too complex for Mermaid are drawn in a text-based tool with source committed alongside an exported SVG.
- Diagram identifiers: `Figure NN.M` with a caption stating what the diagram shows and which Enterprise One elements it depicts.
- Trust boundaries are drawn as Mermaid `subgraph` blocks labelled with the boundary identifier (`TB-1 … TB-n`) defined in `reference-architecture/ENTERPRISE_ONE.md`.
- Consistent participant names in sequence diagrams: `Browser`, `Client`, `AS` (authorization server), `OP` (OpenID Provider), `IdP`, `SP`, `RP`, `RS` (resource server), `PEP`, `PDP`, `Agent`, `SPIRE Server`, `SPIRE Agent`, `Workload`.
- Every diagram must render with the pinned Mermaid CLI version in the publication pipeline before a chapter can pass the Diagrams gate.
- **Architecture context comes from the canonical diagrams (§3A.3).** A chapter does not draw its own architecture picture of Enterprise One; it uses a highlight variant of CD-1 … CD-9.
- **HTML edition of Mermaid figures.** In the HTML edition every Mermaid block is replaced by a generated interactive figure in the book's visual style (sequence diagrams with step-through; flowcharts with hover and connection tracing). The Mermaid source stays in the chapter as the print figure and the single source of truth: the pipeline (`publication/html/figures/src/mmd_extract.mjs` → `mermaid_figs.json` → `mmdfigs.py`) parses it, and `mmdfigs.py` inserts `<!-- html-figure: chNN-mmd-K -->` directly after the block. After editing a Mermaid block, re-run the pipeline (`RESUME_NOTES.md`, "Mermaid figure pipeline"). The figure keeps the Mermaid figure's number; the caption line after the block remains the caption.

### 8.1 Interactive figures (HTML edition)

- **Where to use them.** Use an interactive figure where motion or stepping carries meaning a static diagram cannot: message order in a protocol, a token's validity over time, the propagation of a revocation, an attack path through trust relationships, the effect of choosing between designs. Do not animate decoration.
- **Source.** Each figure is one file, `publication/html/figures/chNN-<name>.html`, containing a `<figure class="ifig">` with an inline script that uses the shared helpers in `assets/book.js`. It is placed with `<!-- html-figure: chNN-<name> -->` in the chapter. If the directive follows a Mermaid block, the Mermaid block is the print figure and is replaced in the HTML edition; otherwise a static fallback (table or diagram) is written between `<!-- static-only -->` and `<!-- /static-only -->`.
- **Complete at rest.** Before any interaction the figure shows its full content and a summary in its panel. Animation adds sequence; it never hides information.
- **Accessible.** Every control is a real button with a label; state is announced through an `aria-live` panel; the SVG has `role="img"` and an `aria-label` stating the figure's claim; `prefers-reduced-motion` replaces motion with instant state changes.
- **Same claims as the text.** A figure never states a fact the chapter does not; illustrative timings are labelled as such.
- **Numbering.** Interactive figures share the chapter's figure numbering, in document order, with the badge "Interactive figure NN.M".
- **Validation.** Before a chapter passes the Diagrams gate, its page is built and its figure scripts run without errors in a headless DOM, and every control is exercised once.

## 9. Security analysis format

Every major technology includes the threat-model table from §10 of the authoring instruction:

| Category | Content |
|---|---|
| Assets | What needs protection |
| Threat actors | Who could attack it, with capabilities |
| Entry points | Where attacks originate |
| Trust boundaries | Where trust is established (use `TB-x` identifiers) |
| Attack scenarios | How it could fail — STRIDE category for each |
| Preventive controls | How it is secured |
| Detective controls | How misuse is identified (link to detections in Ch 53) |
| Recovery | How trust is restored (link to playbooks in Ch 56) |

Where relevant, attack scenarios carry MITRE ATT&CK technique identifiers and OWASP ASVS 5.0 requirement identifiers in the `v5.0.0-<id>` form recommended by the ASVS project.

## 10. Code and infrastructure

- Languages: Java (Spring Boot), Go and Python, per §8 of the instruction. Each listing states language, version and file path in the repository.
- All listings are excerpts of files that exist in `code/`, `terraform/` or `kubernetes/` and are exercised by tests or lab validation.
- Code that is intentionally incomplete or insecure (for example, to demonstrate an attack in a lab) is marked with a banner: **"Deliberately vulnerable — laboratory use only."**
- Code presented as a production pattern must handle errors, validate inputs, avoid logging secrets, and use maintained libraries rather than hand-rolled cryptography.
- Terraform: provider versions pinned; no credentials in code; state backends documented; `terraform validate` and a policy check (for example, OPA/Conftest) pass.
- Kubernetes manifests: explicit `securityContext`, no `latest` image tags, resource requests/limits, least-privilege RBAC.

## 11. Architecture Decision Records

ADRs use the template in `ARCHITECTURE_DECISIONS.md` §1 and are stored as `adr/ADR-NNN-<slug>.md`. An ADR number is never reused. Superseded ADRs remain with status `Superseded by ADR-NNN`.

## 12. Cross-references

- Form: "see Section 14.4" for section references; "Chapter 14" for chapter references; "Figure 14.2", "Table 14.3", "Listing 14.5", "Lab 5".
- Every cross-reference is recorded in `CROSS_REFERENCES.md` §3.
- An applier chapter never re-explains an owned concept beyond one orienting sentence.

## 13. Files, versions and preservation

- Chapter files: `chapters/part-NN-<slug>/chNN-<slug>.md` (supplementary chapters `ch04a-…`, `ch12a-…`).
- Semantic version in each chapter's metadata. A revision after COMPLETE increments the minor version and records the change in the chapter's change log.
- Completed work is never overwritten without preservation: before a substantive rewrite, the prior version is copied to `archive/chNN-<slug>-vX.Y.Z.md`.
