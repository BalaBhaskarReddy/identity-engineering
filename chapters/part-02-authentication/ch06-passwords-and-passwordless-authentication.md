---
chapter: "6"
title: "Passwords and Passwordless Authentication"
part: "II"
status: COMPLETE
version: 0.3.2
standards_checked: 2026-11-13
depth: Focused
omitted_template_sections:
  - "Detailed message exchanges: passwords travel inside protocols owned by Chapters 12-16"
  - "Passkey ceremonies: Chapter 8; recovery: Chapter 11"
  - "Production deployment and scalability: Chapters 57 and 60"
enterprise_one_elements: [C-01, C-03, C-04, C-26, AP-03, TB-2C, C-05, C-08, C-38, C-29, AF-04]
labs: ["02"]
code: [labs/lab-02-password-auth/src/pwauth.py]
independent_review: "passed 2026-11-21"
structure: ten-part
editorial_rules: 2026-11-23
revision_note: "0.3.0 retrofits the editorial rules of 2026-11-23 (Section 6.2.1 Where this sits with Figure 6.0 (CD-3); new Section 6.5.3 walkthrough of a password-plus-OTP sign-in with a credential-stuffing failure branch; Section 6.7.3 When not to use it, including the passkeys-are-not-magic correction; Foundations subsections renumbered; 0.2.1 archived in archive/ch06-v0.2.1-rules/)"
---

# Chapter 6 — Passwords and Passwordless Authentication

## Chapter overview

Passwords are still the most common authenticator and the most attacked. Microsoft reports that over 97 percent of the identity attacks it observed in its 2025 reporting year originated from mass password-guessing attempts [MS-MDDR-2025]. This chapter does two things. It sets out how to handle passwords correctly where they remain: storage, policy, screening and defences against guessing at scale. It then explains how to architect a move away from them — passwordless authentication — without opening new weaknesses in recovery. Lab 02 implements every rule.

## Learning objectives

After studying this chapter you will be able to:

1. Store passwords with a memory-hard, salted password hashing function at current parameters, and migrate legacy hashes.
2. Apply the NIST SP 800-63B-4 password rules and explain why they replaced composition rules and forced rotation.
3. Defend against credential stuffing and password spraying without enabling lockout abuse.
4. Screen passwords against breach corpora without disclosing them.
5. Design a passwordless architecture and the recovery path it needs.

## 6.1 Why

### 6.1.1 Historical background

Early systems stored passwords in clear or encrypted. Morris and Thompson's 1979 paper on Unix password security introduced the core ideas still in use: hash rather than encrypt, add a salt, and make the function deliberately slow. Purpose-built password hashing functions followed: bcrypt (1999), PBKDF2 (PKCS #5, now RFC 8018), scrypt (2009; RFC 7914) and Argon2, winner of the Password Hashing Competition in 2015 (RFC 9106, 2021).

Policy moved the other way. Composition rules and 90-day rotation spread in the 2000s. They produced predictable patterns ("Summer2026!") and more resets, and research and breach data showed little security benefit. NIST SP 800-63-3 (2017) dropped both. SP 800-63-4 (2025) made the change normative and raised the single-factor minimum to 15 characters.

### 6.1.2 Problems being solved

- **Offline cracking after a breach.** Fast hashes let an attacker test billions of guesses per second against stolen records.
- **Reuse.** Users reuse passwords; one breach feeds credential stuffing everywhere.
- **Spraying.** A few common passwords tried against many accounts slip under per-account limits.
- **Policy that backfires.** Composition and rotation rules make passwords more predictable, not less.

## 6.2 Foundations

### 6.2.1 Where this sits

<!-- html-figure: ch06-where -->
<!-- static-only -->
![Figure 6.0 — Where passwords and passwordless methods sit in the authentication architecture (CD-3)](../../diagrams/canonical/CD-3.svg)

Highlighted in the interactive edition: Person; Authenticator; Browser or app; Workforce IdP (C-01); Customer IdP (C-03); Credential store (C-04); MFA, passkeys (C-08); Proofing, recovery.
<!-- /static-only -->

*Figure 6.0 — Where passwords and passwordless methods sit in the authentication architecture (CD-3).*

Figure 6.0 highlights the part of the authentication architecture where a typed secret, or its replacement, is checked. The claimant's authenticator is a password (with an OTP device for AAL2) or a passwordless method; the verifier is the customer IdP C-03 for customers, holding Argon2id records in the customer identity store C-04 with the pepper key in HSM/KMS C-26 (Chapter 4A), or the vendor-operated workforce IdP C-01, where passwords are a fallback only (AP-03). The second factor and passkeys are verified through MFA and passkey services C-08 (Chapters 7, 8). Downstream, the verifier's result becomes an assertion and a session exactly as in Chapter 5 (Chapters 10, 16); the guessing defences of Section 6.4.4 feed failure events through the logging pipeline C-38 to SIEM/ITDR C-29, where spraying and stuffing are detected (Chapter 53). The side door is recovery (Chapter 11): whatever a user falls back to when a password is forgotten or a passkey is lost is, in practice, the strongest thing an attacker has to beat.

### 6.2.2 Before you read

- **Chapter 4A** — hash functions, salts, memory-hard key derivation (Argon2id, scrypt) and HMAC.
- **Chapter 5** — authenticator types and AAL; a password is a single-factor "memorized secret".

### 6.2.3 Key terms

| Term | Meaning |
|---|---|
| Password hashing function | A deliberately slow, salted function for storing password verifiers: Argon2id, scrypt, bcrypt, PBKDF2 |
| Salt | A unique random value stored with each hash, so equal passwords produce different records and precomputation fails |
| Pepper | A secret added to every password before hashing, kept outside the database (for example in a KMS), so a stolen database alone cannot be cracked |
| Credential stuffing | Trying username–password pairs leaked from other services |
| Password spraying | Trying a few common passwords against many accounts |
| Blocklist | Passwords the verifier refuses: common, context-specific (product or company name) and breached values |
| k-anonymity range query | A lookup that sends only a short hash prefix and receives all suffixes sharing it, so the service never learns the password |

*Table 6.1 — Key terms — Passwords and Passwordless Authentication.*

## 6.3 Mental models

### 6.3.1 The verifier stores a puzzle, not the password

What sits in the database is the output of a deliberately slow, salted, memory-hard function. A breach gives attackers a puzzle per user; the cost of the function sets how many guesses per second they get.

**Rule:** tune the hash so an offline attacker pays heavily per guess, and add a pepper kept outside the database.

### 6.3.2 Two attackers, two defences

The online attacker guesses through the login form and is stopped by throttling; the offline attacker has stolen the hashes and is slowed only by the hash cost and the password's strength.

**Rule:** throttle online, slow offline — and screen out passwords both attackers try first (breached and common lists).

### 6.3.3 Length beats rules

Composition rules produce `Password1!`; length and blocklists produce passwords attackers do not try early.

**Rule:** require length, screen against breached passwords, and impose no composition or periodic-change rules.

### 6.3.4 Passwordless means no shared secret anywhere

"Passwordless" that emails a magic link or texts a code still relies on a secret delivered over another channel. True passwordless (passkeys) removes the shared secret entirely.

**Rule:** judge a passwordless design by what an attacker must steal or relay, not by whether the user types something.

## 6.4 Mechanics

### 6.4.1 Storing passwords

Store a verifier, never the password: the output of a password hashing function, with its salt and parameters. The choice of function, by OWASP's Password Storage Cheat Sheet:

| Function | Use | Minimum parameters (OWASP) | Notes |
|---|---|---|---|
| Argon2id | Default for new systems | m = 19 MiB, t = 2, p = 1 (or an equivalent memory–time trade-off) | Memory-hard; RFC 9106 |
| scrypt | When Argon2id is unavailable | N = 2^17, r = 8, p = 1 | Memory-hard; RFC 7914 |
| bcrypt | Legacy systems | Work factor 10 or more | Inputs beyond 72 bytes are ignored |
| PBKDF2-HMAC-SHA-256 | Where FIPS 140 validation is required | 600,000 iterations | Not memory-hard; RFC 8018, NIST SP 800-132 |

*Table 6.2 — Storing passwords.*

RFC 9106 itself recommends far larger settings where hardware allows (2 GiB with one pass, or 64 MiB with three passes and four lanes); OWASP's figures are minimums. Benchmark on production hardware and choose the highest cost the sign-in latency budget allows. Store records in a self-describing format, such as the PHC string `$argon2id$v=19$m=19456,t=2,p=1$<salt>$<hash>`, so parameters can be raised later.

A **pepper** adds a second secret. Lab 02 applies it as an HMAC before hashing, with the key held in key custody (C-26), so a database dump alone cannot be attacked offline. Rotating a pepper requires rehashing at sign-in, like any parameter change.

**Migration.** Do not force a mass reset to change algorithms. Verify the old record at the next successful sign-in, then replace it with a new one (Lab 02 does this for PBKDF2 and scrypt). For records of users who never return, wrap the old hash inside the new function (hash the legacy hash) and verify through both.

### 6.4.2 Password policy under NIST SP 800-63B-4

- **Length:** at least 15 characters when the password is the only factor, at least 8 when it is used in multi-factor authentication. Verifiers should accept at least 64 characters.
- **No composition rules** and **no periodic changes**. Force a change only on evidence of compromise.
- **Blocklist screening** against common, expected and breached values, with a reason the user can act on.
- **All printable characters and spaces,** with Unicode normalization so the same password typed on different keyboards verifies.
- **No hints and no knowledge-based questions** ("first pet").
- **Password managers and autofill** must be allowed, and pasting should be, because they make long, unique passwords practical.
- **Rate limiting** of failed attempts.

Listing 6.1 shows the policy check in Lab 02. It has no composition rule: length, blocklist, username and breach screening carry the weight.

*Listing 6.1 — New-password policy (excerpt of `labs/lab-02-password-auth/src/pwauth.py`; Python 3.13, `cryptography` 50.0.1; teaching code)*

```python
def check_new_password(password: str, *, used_with_mfa: bool, username: str,
                       blocklist: set[str], breached: "BreachChecker | None" = None) -> None:
    """Raise PolicyError with a user-facing reason; no composition rules (NIST SP 800-63B-4)."""
    # Normalise once and run every check on the same string (review: length was checked on NFKC, the rest on raw).
    normalised = unicodedata.normalize("NFKC", password)
    n = len(normalised)
    minimum = MIN_LEN_WITH_MFA if used_with_mfa else MIN_LEN_SINGLE_FACTOR
    if n < minimum:
        raise PolicyError(f"use at least {minimum} characters")
    if n > MAX_LEN_ACCEPTED:
        raise PolicyError(f"use at most {MAX_LEN_ACCEPTED} characters")
    folded = normalised.casefold()
    name = unicodedata.normalize("NFKC", username).casefold().strip()
    if folded in blocklist or (name and name in folded):  # an empty username would match every password
        raise PolicyError("this password is too common or contains your username")
    if breached is not None and any(breached.is_breached(c) for c in dict.fromkeys((normalised, password))):
        raise PolicyError("this password has appeared in a data breach; choose another")
```

### 6.4.3 Breached-password screening

Screening against breach corpora stops the passwords attackers try first. To check without disclosing the password, the Pwned Passwords range API takes the first five hexadecimal characters of the SHA-1 hash and returns every hash suffix that shares the prefix, with counts; the client compares locally. Padding of responses can be requested, so response size does not reveal how many suffixes matched. An organization can also host the corpus itself. Lab 02 uses an offline range source and checks that only prefixes leave the verifier.

### 6.4.4 Defending against guessing at scale

Credential stuffing and spraying evade per-account limits by spreading guesses. Combine:

- **Per-account throttling** with exponential delay after a few failures, never permanent lockout (Chapter 5, Section 5.6.1).
- **Per-source budgets** across accounts, by IP address, network, device fingerprint or client, to slow spraying (Lab 02 throttles one source after 20 failures across 25 accounts).
- **Breach screening at sign-in,** not only at password change, with a forced reset when a current password appears in a new corpus.
- **Uniform failures,** and a dummy hash computation for unknown accounts so timing does not reveal which accounts exist.
- **Risk signals and MFA** for anomalous attempts (Chapter 7), and detection of spraying patterns (Chapter 53).

```mermaid
flowchart TD
    A["Sign-in attempt"] --> T{"Within account and source budgets?"}
    T -- no --> X["Generic 'try later'; log"]
    T -- yes --> L{"Account exists?"}
    L -- no --> D["Verify against a dummy hash"] --> F["Generic failure; count failure"]
    L -- yes --> V{"Password verifies?"}
    V -- no --> F
    V -- yes --> B{"Password now in a breach corpus?"}
    B -- yes --> R["Require change after MFA"]
    B -- no --> H{"Record uses current parameters?"}
    H -- no --> U["Rehash with Argon2id"] --> S
    H -- yes --> S["Continue to the next factor or session"]
```
<!-- html-figure: ch06-mmd-1 -->

*Figure 6.1 — Password verification at Enterprise One's customer IdP (C-03, TB-2C). Every failure path returns the same message; throttling precedes any lookup.*

## 6.5 End-to-end flows

### 6.5.1 Password sign-in at the customer IdP

Figure 6.1 (Section 6.4.4) shows the verification flow: throttle first, then look up the account (or a dummy record for unknown usernames), verify the hash in constant time, upgrade legacy hashes on success, and return one uniform failure message. Section 6.5.2 shows where this flow is heading: the same IdP offering a passkey first and the password only as a fallback.

### 6.5.2 Passwordless architecture

"Passwordless" means no shared secret the user types. The methods are not equal:

| Method | Phishing-resistant | Notes |
|---|---|---|
| Passkeys (FIDO2/WebAuthn) | Yes | The target architecture (Chapter 8) |
| Smart cards and certificate-based sign-in | Yes | Common for the workforce and government (Chapter 31) |
| Email magic links or one-time codes | No | The mailbox becomes the authenticator; links can be relayed or intercepted |
| Push approval as the only factor | No | Out-of-band, vulnerable to fatigue and relay (Chapter 7) |

*Table 6.3 — Passwordless architecture.*

A passwordless rollout succeeds or fails on **recovery**. If losing a passkey falls back to an email link, the email account is the real authenticator. Enterprise One requires two registered passkeys for the workforce, offers recovery codes to customers, and reserves identity re-proofing for high-risk recoveries (Chapter 11). During migration, keep the password as an option rather than the default, measure its use, and remove it per population once alternatives are proven.

### 6.5.3 A password sign-in, end to end: a complete walkthrough

A customer who has not yet enrolled a passkey signs in to the web banking site with password and authenticator-app code (flow AF-04, fallback path). Each step names the component that acts; Figure 6.1 is steps 3–7.

1. **Request.** The browser follows the site's OpenID Connect redirect to the customer IdP C-03 and submits username and password over TLS on C-03's own page. Nothing of the password ever reaches the relying party.
2. **Normalisation.** C-03 normalises the password (Unicode NFKC) exactly as it did at registration, so a correct password typed on another keyboard still verifies (Section 6.6.1).
3. **Throttle first.** Before any lookup, C-03 checks two budgets: failures for this account, and failures from this source across all accounts (Lab 02 throttles a source after 20 failures across 25 accounts). Both are within budget.
4. **Lookup.** C-03 fetches the account's record from the customer identity store C-04. Had the username not existed, C-03 would verify against a dummy record of the same cost, so timing and message do not reveal it (Section 6.4.4).
5. **Verify.** C-03 computes the pepper HMAC of the normalised password with a key held in HSM/KMS C-26, then runs the algorithm the record names — here PBKDF2, because this is an old record, a migrated user's last remnant — with the record's salt and parameters, and compares in constant time.
6. **Screen and upgrade.** The password verifies. C-03 checks it against the breach corpus — locally, and through the k-anonymity range API by SHA-1 prefix only — and finds no match; because the record's parameters are out of date, it rehashes the password with current Argon2id parameters and writes the new record to C-04 (Section 6.4.1).
7. **Second factor.** The password alone is AAL1. C-03, through MFA and passkey services C-08, asks for her TOTP code and verifies it within a one-step window, refusing a code already used (Chapter 7).
8. **Result.** C-03 records the outcome with `amr` showing password and OTP, sets AAL2, and issues the assertion and session of Chapter 5, Section 5.5.2, steps 6–7. It then offers passkey enrolment, which would make the next sign-in phishing-resistant (Section 6.5.2).
9. **Telemetry.** Every attempt — success, failure, throttle, screening hit, rehash — goes to the logging pipeline C-38; SIEM/ITDR C-29 keeps per-source and unknown-account ratios (Section 6.8.2).

**Failure branch — a credential-stuffing campaign.** A botnet replays 400,000 username–password pairs from another site's breach, a few attempts per account, from thousands of residential IP addresses. Per-account throttling barely engages, because each account sees one or two attempts. What catches it: per-source budgets slow the noisiest sources at step 3; the *ratio of unknown-account failures* rises sharply, because a breach list from another site contains many usernames that do not exist here, and C-29 alerts on it; and for the accounts whose reused password does verify at step 5, breach screening at step 6 finds the password in the public corpus and forces a change after MFA. Because Enterprise One accepts customer passwords only together with an OTP (Section 6.8.1), a correctly guessed password still stops at step 7 unless the attacker also holds the victim's OTP device — stuffing becomes a source of detection signals rather than of takeovers. Had the customer enrolled a passkey, there would have been no password to replay at all.

## 6.6 Failure modes

### 6.6.1 Operational failure modes

| Failure | Why it happens | Effect | Mitigation |
|---|---|---|---|
| Hash cost too high for peak load | Argon2id memory/time tuned on an idle host | Login latency, CPU or memory exhaustion, self-inflicted DoS | Load-test the parameters; rate-limit before hashing |
| Hash cost too low | Defaults from years ago, never revisited | Offline cracking becomes cheap after a breach | Review parameters yearly; rehash at sign-in |
| Breach-API outage | External k-anonymity service unavailable | Registrations or password changes blocked | Fail open with a local blocklist and re-check later |
| Pepper loss | Pepper key deleted or rotated without versioning | Nobody can sign in | Versioned peppers held in a KMS; rehash on next login |
| Lockout abuse | Hard lockout after N failures | Attackers lock out victims at will | Exponential backoff and per-source limits instead |
| Unicode mismatch | Normalisation differs between registration and login | Users cannot sign in with a correct password | Normalise (NFKC) consistently on both paths |

*Table 6.4 — Operational failure modes — Passwords and Passwordless Authentication.*

### 6.6.2 Common mistakes

- Fast hashes (SHA-256, MD5) or unsalted records for passwords.
- Composition rules and forced periodic changes.
- Blocking paste or password managers.
- Hard lockout as the only control.
- Different messages for unknown accounts and wrong passwords.
- bcrypt with long passphrases, unaware that it ignores bytes after 72.
- Passwordless sign-in with an email-link recovery path.

## 6.7 Trade-offs

### 6.7.1 Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| Hash function | Argon2id · scrypt · PBKDF2 (FIPS contexts) · bcrypt (legacy) | Argon2id by default; PBKDF2 where FIPS-validated primitives are mandated | Memory cost per login; PBKDF2 needs very high iteration counts |
| Pepper | None · HMAC pepper in KMS/HSM | Pepper for any high-value user base | Key management and availability dependency |
| Breach screening | Local list · k-anonymity API · both | Both: local list always, API when available | External dependency; privacy review |
| Minimum length | 15 single-factor / 8 within MFA (SP 800-63B-4) · stricter | NIST values as the floor | Longer minimums raise support calls |
| Passwordless path | Magic links/OTP · passkeys | Passkeys; codes only as recovery or fallback | Device support; migration time |

*Table 6.5 — Design decisions — Passwords and Passwordless Authentication.*

### 6.7.2 Password managers

Password managers make unique, long passwords practical and resist phishing partially, because they autofill only on the matching origin. Verifiers should not block pasting or autofill. Passkey-capable managers also become passkey providers, and the security of synced passkeys rests on the manager's account security (Chapter 8).

### 6.7.3 When not to use it

Passwords remain in every estate, and "passwordless" is sold as their cure. Both are wrong choices in specific places:

- **A password as the only authenticator for anything above AAL1.** A 15-character minimum, screening and Argon2id stop offline cracking and most stuffing; they do nothing against a real-time phishing relay. For payments, administration and personal-data changes, use a passkey or require a second factor at the verifier (Chapters 5, 7).
- **Running your own password store when an IdP exists.** Every application that stores passwords adds a breach target and a migration problem. Store passwords in one place — the population's IdP — and federate (Chapter 16). Lab 02's verifier is the IdP's job, not each application's.
- **Email magic links or emailed codes as "passwordless" for valuable accounts.** The mailbox becomes the authenticator, with the mailbox provider's recovery as its recovery. They are acceptable for low-value accounts and as a recovery *notification*; use passkeys where the account matters (Section 6.5.2).
- **Passkeys as a complete answer — they are not magic.** A passkey removes the shared secret and resists phishing, but (1) a *synced* passkey is only as safe as the platform account that syncs it: whoever takes over that account, or its recovery, receives the passkey; (2) losing every device sends the user to recovery, and if recovery is an email link or a help-desk call, *that* is the real authenticator and the takeover path (Chapter 11); (3) shared, old or managed devices, and users who move between ecosystems, still meet gaps that force a fallback; and (4) a passkey protects sign-in, not the session cookie issued afterwards (Chapter 10). Chapter 8 develops the full correction.
- **A pepper without a key you can keep available.** A lost or unversioned pepper key locks every user out (Section 6.6.1, "Pepper loss"). Skip the pepper for low-value systems that cannot operate a KMS-held key reliably; strong hashing alone is the baseline.
- **Argon2id where FIPS 140-validated primitives are mandatory.** Use PBKDF2-HMAC-SHA-256 at a high iteration count instead (Section 6.4.1), and accept that it is not memory-hard.

## 6.8 Production reality

### 6.8.1 Architecture at Enterprise One

| Plane | Password role | Storage | Screening |
|---|---|---|---|
| Workforce (C-01, Entra ID) | Fallback only; passkeys are the default (AP-03) | Vendor-managed | Vendor's banned-password list plus Enterprise One terms |
| Customers (C-03, store C-04) | Accepted with OTP; passkeys offered at registration | Argon2id at or above OWASP minimum, pepper in C-26 (customer IdP configuration, Chapter 57) | Breach corpus at registration, change and sign-in |

*Table 6.6 — Architecture at Enterprise One.*

### 6.8.2 Operations and monitoring

Watch failure rates by source and by account, the ratio of unknown-account failures (a stuffing signal), breach-screening hits, the share of legacy hash records remaining, and password versus passkey sign-ins. Benchmark hashing cost after hardware changes, and raise parameters as capacity allows.

## 6.9 Security

| Threat (STRIDE) | Control |
|---|---|
| Offline cracking of a stolen database (Information disclosure → Spoofing) | Argon2id at tuned parameters; pepper outside the database |
| Credential stuffing and spraying (Spoofing) | Breach screening, per-account and per-source throttling, MFA, detection |
| Lockout abuse (Denial of service) | Throttling with expiry instead of permanent lockout |
| Account enumeration (Information disclosure) | Uniform failures, dummy hash |
| Recovery takeover (Elevation of privilege) | Recovery at the assurance of the credential it replaces (Chapter 11) |

*Table 6.7 — Threats and controls — Passwords and Passwordless Authentication.*

## 6.10 Practice

### 6.10.1 Practical implementation: Lab 02

Lab 02 (`labs/lab-02-password-auth/`) implements the policy check, Argon2id storage with PHC records and an optional pepper, legacy PBKDF2 and scrypt verification with upgrade on sign-in, k-anonymity breach screening against an offline range source, and a throttled sign-in with uniform failures. Its 10 tests pass on Python 3.13.18 with `cryptography` 50.0.1. The planned Spring Security variant is recorded as a deviation; Spring Security's `Argon2PasswordEncoder` takes the same memory, iteration and parallelism parameters.

### 6.10.2 Exercises

1. **Lab 02.** Add a bcrypt legacy format (via a library of your choice) and show that two passphrases sharing their first 72 bytes verify against each other's record — then migrate such records to Argon2id at the next sign-in and explain why ad hoc pre-hashing is risky.
2. **Benchmark.** Measure Argon2id at m = 19, 46 and 64 MiB on your hardware, and choose parameters for a 250 ms budget at expected peak sign-ins.
3. **Policy review.** Rewrite your organisation's password policy to SP 800-63B-4 and list every rule you removed and why.

### 6.10.3 Investigation

Read a published post-mortem of a large password-database breach (the hashing scheme is usually reported). Estimate how long cracking would take for 8-, 12- and 15-character passwords under that scheme versus Argon2id at OWASP minimum parameters, and identify which of this chapter's controls would have changed the outcome.

### 6.10.4 Architecture challenge

Enterprise One inherits 3 million customer records hashed with unsalted SHA-1 from an acquired brand. Design the migration: wrapping the old hashes immediately, rehashing at sign-in, forcing resets for accounts in breach corpora, handling customers who never sign in again, and the timeline after which remaining legacy records are disabled.

### 6.10.5 Review questions

1. Why is a salt not enough without a slow function, and a slow function not enough without a salt?
2. What does a pepper protect against that a salt does not?
3. State the SP 800-63B-4 minimum lengths and explain the difference.
4. How does a k-anonymity range query avoid disclosing the password?
5. Why does per-account throttling not stop password spraying?
6. Why is an email magic link passwordless but not phishing-resistant?

## Key takeaways

- Argon2id at no less than OWASP's minimum (19 MiB, t = 2, p = 1), salted, with a pepper in key custody; migrate legacy hashes at sign-in.
- Length, blocklists and breach screening — not composition rules or rotation.
- Throttle by account and by source; never let failures reveal whether an account exists.
- Passwordless is only as strong as its recovery path.

## Further reading

- NIST SP 800-63B-4, password requirements — the normative source for every rule in Section 6.4.2, with SHALL and SHOULD distinguished.
- OWASP, *Password Storage Cheat Sheet* — current minimum parameters and the upgrade strategies of Section 6.4.1.
- RFC 9106, *Argon2* — the parameter choices behind Argon2id, including the larger recommended settings.
- Morris and Thompson, "Password Security: A Case History" (Communications of the ACM, 1979) — the origin of salting and deliberately slow hashing.

## Official references

Status checked on 2026-11-13.

| Key | Reference | Status |
|---|---|---|
| [NIST-SP-800-63-4] | NIST SP 800-63B-4, *Authentication and Authenticator Management*, July 2025 | NIST Final |
| [RFC9106] | Argon2 Memory-Hard Function for Password Hashing and Proof-of-Work Applications, September 2021 | Informational |
| [RFC7914] | The scrypt Password-Based Key Derivation Function, August 2016 | Informational |
| [RFC8018] | PKCS #5: Password-Based Cryptography Specification Version 2.1, January 2017 | Informational |
| [NIST-SP-800-132] | Recommendation for Password-Based Key Derivation, December 2010 | NIST Final |
| [OWASP-PWSTORAGE] | OWASP Password Storage Cheat Sheet (accessed 2026-11-13) | Community guidance |
| [HIBP-PWNED] | Have I Been Pwned, Pwned Passwords range API | Service documentation |
| [MS-MDDR-2025] | Microsoft Digital Defense Report 2025 | Industry report |

*Table 6.8 — Official references — Passwords and Passwordless Authentication.*
