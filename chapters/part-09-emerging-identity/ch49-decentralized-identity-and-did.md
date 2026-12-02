---
chapter: "49"
title: "Decentralized Identity and DID"
part: "IX"
status: COMPLETE
version: 1.0.1
standards_checked: 2026-11-23
depth: Focused
omitted_template_sections:
  - "Verifiable credential data model, issuance and presentation protocols: Chapter 50"
  - "Privacy techniques (unlinkability, zero-knowledge proofs): Chapter 51"
  - "Key custody and HSM operations: Chapter 35"
enterprise_one_elements: [C-03, C-36, C-26, C-38, C-29, P-CUST, WALLET, EXTISS, TLIST, TB-2C, AF-18]
labs: ["32 (part A)"]
code: [labs/lab-32-verifiable-credentials/src/did.py]
independent_review: "passed 2026-11-23"
structure: ten-part
editorial_rules: 2026-11-23
---

# Chapter 49 — Decentralized Identity and DID

## Chapter overview

Every identifier in the book so far belongs to someone else: an e-mail address to a mail provider, a `sub` to an identity provider, a certificate's subject to a certificate authority, a SPIFFE ID to a trust domain. If the provider closes the account, changes its policy or is compromised, the identifier and everything attached to it go with it. Decentralized identifiers (DIDs) are an attempt to give a subject an identifier it controls cryptographically — resolvable to public keys and service endpoints without asking a central registry for permission.

This chapter explains DIDs as the W3C standardised them: the syntax, DID documents, verification methods and relationships, DID methods and resolution, and key management. It then corrects the most persistent belief in the field: **decentralized identity does not eliminate trust**. A DID says that whoever holds a key controls an identifier; it does not say who that is, whether they are entitled to issue a credential, or whether the method's infrastructure — DNS, a web server, a blockchain, a governance body — can be trusted. Trust moves; it does not disappear. Lab 32 (part A) resolves `did:key` and `did:web` identifiers. The investigation analyses the 2022 Ronin bridge theft, in which a "decentralized" system was compromised because five of nine validator keys were, in practice, under one organisation's influence.

## Learning objectives

After studying this chapter you will be able to:

1. Explain what a DID is, how it differs from other identifiers, and what problem it solves.
2. Read a DID document: verification methods, verification relationships, services.
3. Compare DID methods by where their trust comes from: key-only, web, ledger.
4. Resolve `did:key` and `did:web` identifiers and validate the result.
5. Design key management for DIDs: rotation, recovery and compromise.
6. Explain why decentralized identity relocates trust rather than removing it, and where Enterprise One should and should not use DIDs.

## 49.1 Why

### 49.1.1 Historical background

Digital identifiers have always been **issued by someone**. Directory distinguished names belonged to an organisation's directory; e-mail addresses to a domain; OpenID Connect subjects to an OP (`iss` + `sub`, Chapter 16); X.509 subjects to a CA (Chapter 31). Each model works, and each gives the issuer power: it can revoke, reassign, observe use and go out of business.

Attempts to give individuals portable identifiers came in waves. **PGP's web of trust** (1990s) let people publish keys and vouch for each other, with no central authority — and showed that most people cannot manage keys or evaluate trust paths. **User-centric identity** (OpenID 1.0, information cards, mid-2000s) let users choose their provider, but the identifier still belonged to the provider. **Blockchain-anchored identifiers** (from the mid-2010s) used public ledgers as registries that no single party controlled. The W3C standardised the common core as **Decentralized Identifiers (DIDs) v1.0**, a Recommendation of 19 July 2022; **DID v1.1** reached Candidate Recommendation Snapshot on 5 March 2026, with exit dependent on the DID Resolution specification; and **Controlled Identifiers v1.0**, a Recommendation of 15 May 2025, generalised the document model, of which a DID document is now described as an extension.

Each wave fixed part of the previous problem — independence from a single provider — and inherited the hard part: someone still has to decide which keys, issuers and methods to believe.

### 49.1.2 Problems being solved

- **Provider lock-in of identifiers**: losing the account loses the identity.
- **Global correlation by default**: the same identifier presented everywhere.
- **Key discovery without a central registry**: finding a subject's current public keys from its identifier alone.
- **Portable issuer identity**: an issuer that can be identified and verified without being enrolled in every verifier's federation.

## 49.2 Foundations

### 49.2.1 Where this sits

<!-- html-figure: ch49-where -->
<!-- static-only -->
![Figure 49.0 — Where decentralized identifiers sit in the federation trust architecture (CD-4)](../../diagrams/canonical/CD-4.svg)

Highlighted in the interactive edition: Customer; External issuers; Customer wallet; VC issuer / verifier (C-36); Trust lists; Customer IdP / OP (C-03); HSM / KMS (C-26).
<!-- /static-only -->

*Figure 49.0 — Where decentralized identifiers sit in the federation trust architecture (CD-4).*

In canonical diagram CD-4, DIDs live in the wallet branch added for Part IX. External issuers — a professional body, a government, a bank — may identify themselves with DIDs and sign credentials with keys listed in their DID documents; a customer's wallet may use a DID (or simply a key) to bind credentials to the holder. Enterprise One's verifier C-36 resolves an issuer's DID to keys, but accepts those keys only if the issuer appears in the **trust lists** that Enterprise One's governance maintains — this is where "decentralized" meets accountability. Verified claims then reach the customer IdP C-03 for onboarding (AF-18, Chapter 50), inside the customer identity plane TB-2C. If Enterprise One itself issues credentials, its issuer keys live in HSM/KMS C-26 (Chapter 35) whatever DID method publishes them. Resolution failures, unknown issuers and signature failures go to C-38 and C-29.

### 49.2.2 Before you read

- **Chapter 4A** — public-key signatures and key types.
- **Chapter 31** — PKI and trust anchors, for comparison.
- **Chapter 20** — OpenID Federation, another way to distribute trust.

### 49.2.3 Key terms

| Term | Meaning |
|---|---|
| DID | A URI of the form `did:<method>:<method-specific-id>` that resolves to a DID document (W3C DID). |
| DID document | A document listing verification methods, verification relationships and services for a DID; an extension of a controlled identifier document. |
| DID method | The specification of how a DID of one method is created, resolved, updated and deactivated. |
| DID resolution | Obtaining a DID document (and metadata) from a DID. |
| Verification method | A public key (or similar) with an identifier, type and controller. |
| Verification relationship | The purposes a verification method is authorized for: `authentication`, `assertionMethod`, `keyAgreement`, `capabilityInvocation`, `capabilityDelegation`. |
| Controller | The entity authorized to change a DID document. |
| Trust list | A governed list of issuers (and their keys or identifiers) that a verifier accepts for a purpose. |

*Table 49.1 — Decentralized identifier terms.*

## 49.3 Mental models

### 49.3.1 A DID proves control, not identity

Resolving a DID and verifying a signature proves that the signer controls a key listed for that DID. It says nothing about the name of the person or organisation behind it, their authority to issue anything, or their honesty.

**Rule:** treat a DID as an authenticated pseudonym; bind it to a real-world entity only through a trusted credential or registry.

### 49.3.2 Decentralization relocates trust

Every DID method rests on something: a key alone (`did:key`), DNS and TLS and a web server (`did:web`), a ledger's consensus and its operators, a governance framework. The question is never "is it decentralized?" but "whom must I trust, for what, and what happens when they fail?"

**Rule:** for each DID method, write down its trust roots and failure modes before accepting it.

### 49.3.3 Methods differ more than DIDs do

The DID syntax is uniform; the properties are not. `did:key` cannot be rotated or deactivated; `did:web` can be changed by whoever controls the domain, with no history; ledger methods have history but depend on the ledger. Accepting "any DID" means accepting the weakest method.

**Rule:** accept DID methods by allow-list, per use case.

### 49.3.4 Key management is the hard part, again

Self-control of identifiers is self-control of keys: generation, protection, rotation, backup, recovery, compromise. The problems PKI solved with CAs and revocation, and federation solved with IdP operations, reappear for every holder.

**Rule:** design recovery and compromise handling before issuing a single DID-bound credential.

## 49.4 Mechanics

### 49.4.1 Centralized versus decentralized identity

| Model | Identifier issued by | Keys resolved via | Revocation and change | Trust root |
|---|---|---|---|---|
| Directory / IdP | The organisation | The IdP (JWKS, metadata) | Instant, by the provider | The provider |
| X.509 PKI | A CA | The certificate chain | CRL/OCSP, expiry | Root CAs in trust stores |
| Federation | Each IdP | Metadata, OpenID Federation chains | Metadata updates | Federation operator, trust anchor |
| DID (`did:web`) | The domain controller | HTTPS fetch of `did.json` | Overwrite the document | DNS, TLS PKI, web server operator |
| DID (`did:key`) | The key holder | Derived from the identifier | None (new key = new DID) | The key itself |
| DID (ledger methods) | The key holder via a ledger | Ledger read | Ledger update, with history | Ledger consensus and operators |

*Table 49.2 — Where trust comes from in each identifier model.*

### 49.4.2 Decentralized Identifiers and W3C DID Core

A DID has three parts: the scheme `did`, a method name of lower-case letters and digits, and a method-specific identifier. DID URLs add paths, queries and fragments: `did:web:issuer.example#key-1` names a verification method in the document. DID 1.0 is the Recommendation; DID 1.1 is a Candidate Recommendation Snapshot (5 March 2026) that aligns DID documents with Controlled Identifiers v1.0 and is not expected to advance until its implementation and DID Resolution exit criteria are met. The catalogue records both.

### 49.4.3 DID documents

A DID document must have an `id` equal to the DID; everything else is optional: `controller`, `alsoKnownAs`, `verificationMethod`, the verification relationships `authentication`, `assertionMethod`, `keyAgreement`, `capabilityInvocation`, `capabilityDelegation`, and `service`.

```json
{
  "@context": ["https://www.w3.org/ns/did/v1", "https://w3id.org/security/multikey/v1"],
  "id": "did:web:register.accountants.example",
  "verificationMethod": [{
    "id": "did:web:register.accountants.example#k-2026",
    "type": "Multikey",
    "controller": "did:web:register.accountants.example",
    "publicKeyMultibase": "zDnae...illustrative"
  }],
  "assertionMethod": ["did:web:register.accountants.example#k-2026"],
  "authentication": ["did:web:register.accountants.example#k-2026"]
}
```

The second context defines `Multikey` and `publicKeyMultibase`; the DID v1.0 context alone does not, so a JSON-LD processor would not recognise the verification method without it.

(Illustrative values — not a real key. DID 1.0 context shown.)

Verification relationships are authorization within the document: a key listed only under `authentication` may prove control of the DID in a login, but must not be accepted as the signer of a credential, which requires `assertionMethod`. Lab 32 refuses exactly that (`test_only_assertion_method_keys_sign_credentials`).

### 49.4.4 DID methods

Hundreds of methods are registered; three families matter for Enterprise One:

- **`did:key`** — the identifier *is* an encoded public key: a varint-encoded multicodec prefix (code `0xed`, bytes `0xed 0x01`, for Ed25519; code `0x1200`, bytes `0x80 0x24`, for a compressed P-256 key) plus the key, multibase base58btc-encoded with a `z` prefix, so Ed25519 DIDs start `did:key:z6Mk` and P-256 DIDs `did:key:zDn` (Lab 32 round-trips both). The document is derived, not fetched. There is no rotation, update or deactivation: a new key is a new DID. It is specified in *The did:key Method v0.9*, a W3C Credentials Community Group draft, not a W3C Recommendation; the specification states that the method supports neither updating nor deactivating the document.
- **`did:web`** — the identifier names a web location. Resolution replaces `:` with `/`, percent-decodes a port, prepends `https://`, appends `/.well-known` if there is no path, appends `/did.json`, fetches it over HTTPS and verifies that the document's `id` matches; the specification recommends DNS over HTTPS and DNSSEC, defines no key history, and specifies no authentication for writing the document. Trust in a `did:web` is trust in the domain's DNS, its TLS certificate and its web server.
- **Ledger-based methods** — documents anchored on a blockchain or other verifiable data registry, with update history. They add the ledger's consensus, availability and governance to the trust roots.

### 49.4.5 DID resolution

Resolution takes a DID and options and returns a DID document plus resolution metadata (errors — DID Core 1.0 named them `invalidDid` and `notFound`, which Lab 32 follows; the DID Resolution draft expresses them as `INVALID_DID` and `NOT_FOUND` error types) and document metadata (created, updated, deactivated). The W3C DID Resolution specification defines the abstract functions; DID 1.1's exit criteria cite it as "v0.3", and it has since been published as *DID Resolution v1.0*, a W3C Candidate Recommendation Draft of 20 November 2026 — not yet a Recommendation; in practice verifiers use a local resolver per allowed method or a hosted "universal resolver". A hosted resolver is a new trusted third party: it can lie, and it sees every resolution. Lab 32's `did:web` resolver transforms the identifier, fetches through an injected fetcher, and refuses a document whose `id` does not equal the DID — the check that stops a compromised path from returning another DID's document.

*Listing 49.1 — did:web resolution: the URL transformation and the id check (excerpt of `labs/lab-32-verifiable-credentials/src/did.py`; Python 3.13; teaching code).*

```python
def did_web_url(did: str) -> str:
    """did:web:example.com -> https://example.com/.well-known/did.json;
    did:web:example.com:users:alice -> https://example.com/users/alice/did.json; %3A encodes a port."""
    if not did.startswith("did:web:"):
        raise ResolutionError("invalidDid: not did:web")
    parts = did[len("did:web:"):].split(":")
    host = unquote(parts[0])
    path = "/".join(parts[1:])
    return f"https://{host}/{path}/did.json" if path else f"https://{host}/.well-known/did.json"
```

### 49.4.6 Key management

DID key management has four problems, each with a method-specific answer. **Protection**: issuer keys belong in HSMs or KMS (Chapter 35) regardless of method; holder keys in wallet secure elements (Chapter 9). **Rotation**: `did:web` replaces the document (no history; verifiers holding old signatures must have recorded old keys); ledger methods append updates; `did:key` cannot rotate. **Recovery**: a lost holder key cannot be recovered cryptographically — recovery is re-issuance of credentials to a new key after re-proofing (Chapter 11), which needs an issuer that knows the person. **Compromise**: the controller updates or deactivates the document if it can; credentials signed with the compromised key must be revoked through their status mechanism (Chapter 50), because verifiers cannot otherwise tell old good signatures from new bad ones.

### 49.4.7 Trust models

A verifier needs three answers, and DIDs provide only the first: (1) **which key** signed this — resolved from the DID; (2) **who** controls that DID — from a credential, a registry entry or out-of-band verification; (3) **whether that entity is authorised** to make this kind of statement — from a trust list or governance framework (the EU trusted lists for qualified trust service providers and wallet ecosystems, a professional register, an OpenID Federation trust mark, Chapter 20). Enterprise One's verifier keeps a trust list per credential type naming accepted issuers by DID *and* pinned key identifiers, reviewed by the owner of each use case.

### 49.4.8 DID security and privacy

Security: method infrastructure (DNS hijack and certificate mis-issuance for `did:web`; consensus capture for ledgers), resolver integrity, key theft, document tampering without history, and confusion between verification relationships. Privacy: a DID reused across verifiers is a correlation handle; ledger anchoring makes metadata permanent and public; resolution reveals to the domain or resolver who is being verified. For people, the privacy-preserving default is a fresh, pairwise identifier or key per relationship — or no DID at all, only a key bound in the credential (Chapter 51). Public, stable DIDs suit organisations, whose identity is meant to be public.

### 49.4.9 Practical use cases

DIDs earn their place where an issuer must be identifiable to many verifiers who do not share a federation: professional bodies, regulators, universities, supply-chain organisations. They are rarely the right identifier for individuals, for whom a holder key bound into a credential is enough. In the European Digital Identity Wallet architecture, issuers are trusted through trusted lists and certificates rather than through any particular DID method (Chapter 50); Enterprise One therefore treats DID support as one input to its verifier, not as its trust model.

## 49.5 End-to-end flows

### 49.5.1 Resolution and trust in one figure

Figure 49.1 is interactive in the HTML edition: resolving a `did:web` issuer, a domain hijack, and the trust-list check.

<!-- html-figure: ch49-trust -->
<!-- static-only -->
*Figure 49.1 — The trust triangle: what a DID resolves, and what governance must still decide. Interactive in the HTML edition.*

| Question | Answered by | Who you trust | When it fails |
|---|---|---|---|
| Which key signed? | DID resolution | Method infrastructure (DNS + TLS + web server; ledger; the key) | Hijacked domain serves the attacker's key |
| Who controls the DID? | Credential, registry or out-of-band check | The registry or the issuer of that credential | Self-asserted names accepted |
| May they issue this? | Trust list / governance framework | The list operator | List out of date or not checked |
<!-- /static-only -->

### 49.5.2 A business loan with an accountant's credential: a complete walkthrough

Enterprise One's business-lending team accepts a "certified accountant" credential instead of a wet-signed letter: a sole trader applying for a loan presents her accountant's attestation of last year's turnover, issued by Northbridge Accountants (illustrative), whose professional body publishes a register of members (flow AF-18 pattern; decision AZ-02). The accountant's firm identifies itself as `did:web:northbridge.example`.

1. **Presentation (wallet → C-36).** The applicant's wallet presents a turnover attestation (an SD-JWT VC, Chapter 50) whose `iss` is `did:web:northbridge.example`, with the holder-binding proof for this request.
2. **Method allow-list (C-36).** C-36 accepts `did:web` and `did:key` for issuers of this credential type; the method is allowed.
3. **Resolution (C-36).** C-36 transforms the DID to `https://northbridge.example/.well-known/did.json`, fetches it with DNS over HTTPS and strict TLS, and checks that the document's `id` equals the DID (Listing 49.1).
4. **Key selection (C-36).** The credential header names `#k-2026`; C-36 finds it under `assertionMethod` (not merely `authentication`).
5. **Trust list (C-36).** C-36's trust list for "turnover attestation" contains `did:web:northbridge.example`, added after Enterprise One verified the firm's membership in the professional body's register, with the pinned key identifier `#k-2026` and its key thumbprint. The resolved key matches the pin.
6. **Credential checks.** Signature, validity period, status (not revoked), holder binding, requested claims (Chapter 50). All pass.
7. **Decision (lending service → C-15, AZ-02).** The lending policy accepts the attested turnover as evidence up to its limit; the application proceeds.
8. **Records (C-38).** C-36 logs the DID, resolved key thumbprint, trust-list entry and version, and the decision — enough to re-verify later even if `did.json` changes.
9. **Final state.** One application supported by a verified attestation from an issuer Enterprise One has decided to trust; no account at the issuer was needed, and the firm can be verified by any lender with the same governance check.

**Attack branch — the issuer's domain is hijacked.** An attacker takes over `northbridge.example`'s DNS through a compromised registrar account, obtains a certificate, and publishes a `did.json` with its own key under `assertionMethod`, then issues fake turnover attestations. Steps 2–4 succeed: the attacker's document is a perfectly valid `did:web` resolution. Step 5 stops it: the resolved key does not match the pinned thumbprint, so C-36 refuses and raises an alert for "issuer key changed outside the change process". Northbridge's legitimate key rotations go through a re-verification step that updates the pin. Without the pin, `did:web` would have offered no defence at all — the trust root was DNS.

**Failure branch — a holder's `did:key` is compromised.** If the applicant had bound credentials to a `did:key` and lost the device, nothing can deactivate the DID; the issuer must revoke the credentials bound to that key through its status list and re-issue to a new key after re-proofing (Chapter 50).

## 49.6 Failure modes

### 49.6.1 Operational failure modes

| Failure | Cause | Effect | Mitigation |
|---|---|---|---|
| Resolution outage | Issuer web server or ledger unavailable | Verification fails | Cache resolved documents with bounded TTL; pinned keys for trusted issuers |
| Silent key change | `did:web` document overwritten | Old signatures unverifiable; new key unvetted | Record resolved keys; pin keys in trust lists; change process with issuers |
| Hosted resolver failure or compromise | Third-party resolver | Wrong documents | Local resolvers for allowed methods |
| Unsupported method | Wallet or issuer uses an unknown method | Verification fails | Publish accepted methods; negotiate at onboarding |
| Lost holder key | Device loss | Credentials unusable | Re-proofing and re-issuance; batch issuance to multiple keys where allowed |

*Table 49.3 — Operational failure modes of DID-based trust.*

### 49.6.2 Common mistakes

- Accepting any DID method a wallet presents.
- Treating a resolved DID as proof of who the issuer is.
- Using `authentication` keys to verify credentials.
- Using one public DID for an individual across all verifiers.
- Relying on a hosted universal resolver in production without understanding what it is trusted for.
- Anchoring personal data or credential hashes on public ledgers.

## 49.7 Trade-offs

### 49.7.1 Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| Issuer identifier | X.509 certificate · `did:web` · ledger DID · OpenID Federation entity | X.509 or Federation where an ecosystem mandates them (EUDI: trusted lists and certificates); `did:web` for organisations outside such ecosystems | Ecosystem alignment |
| Holder binding | Key in credential (`cnf`) · `did:key` · other DID | Key in credential for people; DIDs only when a protocol requires them | Wallet support |
| Resolution | Local resolver per method · hosted resolver | Local for production | Implementation effort |
| Issuer trust | Resolve only · resolve + trust list + key pin | Always trust list + pin for decisions that matter | Governance effort |
| Ledger use | None · anchoring | None for Enterprise One today | — |

*Table 49.4 — Decentralized identifier decisions.*

### 49.7.2 Decentralized identity does not eliminate trust

This is the belief correction this chapter owns, and Chapter 50 repeats it for wallets. A verifier of a DID-signed credential still trusts: the **issuer** (to have checked the facts it attests); the **governance** that put the issuer on a trust list; the **method infrastructure** (DNS and the web PKI for `did:web`, the ledger and its operators for ledger methods, nothing but the key for `did:key` — which is why `did:key` cannot be revoked); the **resolver**; the **wallet** that holds keys and shows consent (Chapter 50); and the **holder's key management**. What decentralization removes is a single party able to revoke or observe *every* identifier, and the need for a bilateral federation agreement with every issuer. Those are real benefits — stated with their conditions — but "trustless identity" is a contradiction in terms. The Ronin investigation (Section 49.10.3) shows the same principle in a blockchain system: nominal distribution of keys meant little when one organisation could reach five of nine.

### 49.7.3 When not to use it

- **Workforce and customer sign-in.** Use OIDC with passkeys (Chapters 8, 16); DIDs add resolution and key-management burdens without improving authentication, and DID-based login has little platform support.
- **Service and workload identity.** Use SPIFFE or cloud workload identity (Chapters 32, 33); attestation and short-lived certificates do what DIDs would, with mature tooling.
- **Issuers inside an ecosystem that defines trust differently.** EUDI Wallet issuers are trusted through trusted lists and certificates; use those rather than adding a DID layer that no relying party in the ecosystem checks.
- **Public, stable DIDs for individuals.** Use per-relationship keys bound in credentials; a stable DID is a correlation handle (Chapter 51).
- **Anything that writes personal data to a ledger.** Erasure is impossible; use off-ledger storage and status lists.
- **As a substitute for governance.** If nobody maintains a trust list, a DID verification proves only that a key signed something.

## 49.8 Production reality

### 49.8.1 Architecture at Enterprise One

- **C-36 verifier**: local resolvers for `did:web` and `did:key`; DNS over HTTPS; strict TLS; document caching for 1 hour (illustrative); per-credential-type trust lists with DIDs and pinned key thumbprints, owned by business owners and reviewed quarterly.
- **Enterprise One as issuer** (Chapter 50): issuer keys in KMS C-26; published through the mechanism each ecosystem expects (X.509 with `x5c` for EUDI-aligned credentials; JWT VC issuer metadata for SD-JWT VC); a `did:web` only where partners require it.
- **Holders**: no DIDs required; holder binding by key in the credential.

### 49.8.2 Operations and monitoring

Metrics: resolution latency and failures by method; resolved-key changes against pins (every change is investigated); trust-list size and review dates; presentations from unknown issuers; cached documents older than their TTL.

## 49.9 Security

| Category | Content |
|---|---|
| Assets | Issuer and holder keys; DID documents; trust lists and pins; resolution infrastructure |
| Threat actors | Attackers hijacking DNS or web servers; compromised ledger operators; malicious resolvers; holders with stolen keys; rogue issuers |
| Entry points | `did.json` hosting; DNS and registrar accounts; resolvers; trust-list administration |
| Trust boundaries | Between Enterprise One and external issuers; between verifier and resolver; TB-2C |
| Attack scenarios | Domain hijack serves attacker key (Spoofing); hosted resolver lies (Spoofing); `authentication` key accepted as issuer key (Elevation of privilege); trust-list tampering (Tampering); correlation through stable DIDs (Information disclosure); validator/key concentration (Spoofing — Section 49.10.3) |
| Preventive controls | Method allow-lists; local resolution with DoH and TLS; `id` and relationship checks; trust lists with key pins; HSM-held issuer keys |
| Detective controls | Key-change alerts; unknown-issuer presentations; resolution anomalies (Chapter 53) |
| Recovery | Remove issuer from trust list; revoke credentials via status; re-pin after re-verification (Chapter 56) |

*Table 49.5 — DID threat model.*

## 49.10 Practice

### 49.10.1 Practical implementation: Lab 32 (part A)

Lab 32 (`labs/lab-32-verifiable-credentials/`) part A implements `did:key` encoding and resolution for Ed25519 and P-256 (multicodec, base58btc), `did:web` URL transformation and resolution against an injected fetcher with the `id` check, and `assertionMethod` key selection. Four of its 13 tests cover part A. Part B (Chapter 50) issues and verifies credentials. Run `make tools && make test`.

### 49.10.2 Exercises

1. Add key pinning to Lab 32: the verifier keeps a trust list of DIDs with key thumbprints and refuses a resolved key that does not match.
2. Extend `resolve_web` to record every resolved document with a timestamp, and verify a credential signed before a key rotation.
3. Encode an X25519 key as `did:key` (multicodec `0xec01`) and explain why it may appear under `keyAgreement` only.
4. Write the trust model (Table 49.2 style) for a ledger-based DID method you know: consensus, operators, history, privacy.
5. List the trusted third parties in a "self-sovereign" wallet product you can inspect.

### 49.10.3 Investigation

On 23 March 2022 an attacker withdrew 173,600 ETH and 25.5 million USDC from the Ronin bridge used by the Axie Infinity game, discovered by Sky Mavis on 29 March. Withdrawals required signatures from five of nine validators. According to Ronin's post-mortem, Sky Mavis controlled four validators — "not enough to forge withdrawals" — but after one employee was compromised by spear-phishing the attacker reached Sky Mavis's validator nodes, and obtained the fifth signature through a gas-free RPC node: in November 2021 the Axie DAO had allowlisted Sky Mavis to sign transactions on its behalf, an arrangement discontinued in December 2021 whose access was never revoked. The FBI attributed the attack to the Lazarus Group; Sky Mavis increased the validator set and adopted measures including a zero-trust model. Analyse: how many independent parties the 5-of-9 threshold really required; where an unrevoked delegation sat in Table 49.2's terms; what the lesson means for "decentralized" identity trust lists and key governance (Section 49.7.2); and which identity controls from earlier chapters — phishing-resistant authentication (Chapter 8), delegation with expiry and revocation (Chapter 28), privileged access management (Chapter 43) — would have broken the chain.

### 49.10.4 Architecture challenge

A consortium of 30 European lenders wants a shared way to verify accountants' and auditors' attestations without a central database. Design the trust model: issuer identifiers (DIDs, certificates or OpenID Federation), the governance body and its trust list, key rotation and compromise procedures, revocation, how verifiers stay in sync, privacy for the businesses attested, and what happens when the governance body itself is compromised.

### 49.10.5 Review questions

1. What does resolving a DID and verifying a signature prove, and what does it not?
2. Name the five verification relationships and which one authorizes credential signing.
3. What do you trust when you resolve a `did:web`?
4. Why can a `did:key` not be revoked, and what replaces revocation?
5. Why should individuals not use one public DID everywhere?
6. Explain "decentralized identity does not eliminate trust" with three concrete trusted parties.

## Key takeaways

- A DID is an identifier its controller proves with keys; it is not a statement of who the controller is.
- DID documents list keys by purpose; only `assertionMethod` keys sign credentials.
- Methods differ in trust roots: the key alone, DNS and the web, or a ledger and its operators.
- Decentralized identity relocates trust to issuers, governance, method infrastructure, resolvers and wallets; it never removes it.
- Pin issuer keys in governed trust lists; record resolved documents.
- For people, prefer per-relationship keys in credentials over stable public DIDs.

## Further reading

- W3C, *Decentralized Identifiers (DIDs) v1.0* (Recommendation, 2022) and *v1.1* (Candidate Recommendation Snapshot, 5 March 2026).
- W3C, *Controlled Identifiers v1.0* (Recommendation, 15 May 2025).
- W3C CCG, *did:web Method Specification* — resolution and security considerations.
- Ronin, *Back to Building: Ronin Security Breach Postmortem*, 2022.

## Official references

- W3C, *Decentralized Identifiers (DIDs) v1.0*, Recommendation, 19 July 2022 [W3C-DID-1.0].
- W3C, *Decentralized Identifiers (DIDs) v1.1*, Candidate Recommendation Snapshot, 5 March 2026 [W3C-DID-1.1].
- W3C, *Controlled Identifiers v1.0*, Recommendation, 15 May 2025 [W3C-CID-1.0].
- W3C Credentials Community Group, *did:web Method Specification*, accessed 2026-11-23 [W3C-CCG-DID-WEB].
- W3C Credentials Community Group, *The did:key Method v0.9*, draft, accessed 2026-11-23 [W3C-CCG-DID-KEY].
- W3C, *Decentralized Identifier Resolution (DID Resolution) v1.0*, Candidate Recommendation Draft, 20 November 2026 [W3C-DID-RESOLUTION].
- Ronin Network, *Back to Building: Ronin Security Breach Postmortem*, 2022 [RONIN-2022].
