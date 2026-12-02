PLAN = {
 "file": "chapters/part-02-authentication/ch06-passwords-and-passwordless-authentication.md",
 "ch": "6", "version": "0.2.0", "status": "TECHNICAL REVIEW",
 "front": ["6.1", "6.2"], "back": ["6.14", "6.15"],
 "parts": [
  ["6.3", "6.4"],
  ["NEW:found", "6.5"],
  ["NEW:models"],
  ["6.6:intro", "6.6.1", "6.6.2", "6.6.3", "6.6.4"],
  ["NEW:flow", "6.6.5"],
  ["NEW:fail", "6.11"],
  ["NEW:trade", "6.6.6"],
  ["6.7", "6.10"],
  ["6.8="],
  ["6.9", "6.12", "NEW:practice", "6.13"],
 ],
 "new": {
"found": """
### Before you read

- **Chapter 4A** — hash functions, salts, memory-hard key derivation (Argon2id, scrypt) and HMAC.
- **Chapter 5** — authenticator types and AAL; a password is a single-factor "memorized secret".
""",
"models": """
### The verifier stores a puzzle, not the password

What sits in the database is the output of a deliberately slow, salted, memory-hard function. A breach gives attackers a puzzle per user; the cost of the function sets how many guesses per second they get.

**Rule:** tune the hash so an offline attacker pays heavily per guess, and add a pepper kept outside the database.

### Two attackers, two defences

The online attacker guesses through the login form and is stopped by throttling; the offline attacker has stolen the hashes and is slowed only by the hash cost and the password's strength.

**Rule:** throttle online, slow offline — and screen out passwords both attackers try first (breached and common lists).

### Length beats rules

Composition rules produce `Password1!`; length and blocklists produce passwords attackers do not try early.

**Rule:** require length, screen against breached passwords, and impose no composition or periodic-change rules.

### Passwordless means no shared secret anywhere

"Passwordless" that emails a magic link or texts a code still relies on a secret delivered over another channel. True passwordless (passkeys) removes the shared secret entirely.

**Rule:** judge a passwordless design by what an attacker must steal or relay, not by whether the user types something.
""",
"flow": """
### Password sign-in at the customer IdP

Figure 6.1 (Section {{6.4.4}}) shows the verification flow: throttle first, then look up the account (or a dummy record for unknown usernames), verify the hash in constant time, upgrade legacy hashes on success, and return one uniform failure message. Section {{6.5.2}} shows where this flow is heading: the same IdP offering a passkey first and the password only as a fallback.
""",
"fail": """
### Operational failure modes

| Failure | Why it happens | Effect | Mitigation |
|---|---|---|---|
| Hash cost too high for peak load | Argon2id memory/time tuned on an idle host | Login latency, CPU or memory exhaustion, self-inflicted DoS | Load-test the parameters; rate-limit before hashing |
| Hash cost too low | Defaults from years ago, never revisited | Offline cracking becomes cheap after a breach | Review parameters yearly; rehash at sign-in |
| Breach-API outage | External k-anonymity service unavailable | Registrations or password changes blocked | Fail open with a local blocklist and re-check later |
| Pepper loss | Pepper key deleted or rotated without versioning | Nobody can sign in | Versioned peppers held in a KMS; rehash on next login |
| Lockout abuse | Hard lockout after N failures | Attackers lock out victims at will | Exponential backoff and per-source limits instead |
| Unicode mismatch | Normalisation differs between registration and login | Users cannot sign in with a correct password | Normalise (NFKC) consistently on both paths |
""",
"trade": """
### Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| Hash function | Argon2id · scrypt · PBKDF2 (FIPS contexts) · bcrypt (legacy) | Argon2id by default; PBKDF2 where FIPS-validated primitives are mandated | Memory cost per login; PBKDF2 needs very high iteration counts |
| Pepper | None · HMAC pepper in KMS/HSM | Pepper for any high-value user base | Key management and availability dependency |
| Breach screening | Local list · k-anonymity API · both | Both: local list always, API when available | External dependency; privacy review |
| Minimum length | 15 single-factor / 8 within MFA (SP 800-63B-4) · stricter | NIST values as the floor | Longer minimums raise support calls |
| Passwordless path | Magic links/OTP · passkeys | Passkeys; codes only as recovery or fallback | Device support; migration time |
""",
"practice": """
### Investigation

Read a published post-mortem of a large password-database breach (the hashing scheme is usually reported). Estimate how long cracking would take for 8-, 12- and 15-character passwords under that scheme versus Argon2id at OWASP minimum parameters, and identify which of this chapter's controls would have changed the outcome.

### Architecture challenge

Enterprise One inherits 3 million customer records hashed with unsalted SHA-1 from an acquired brand. Design the migration: wrapping the old hashes immediately, rehashing at sign-in, forcing resets for accounts in breach corpora, handling customers who never sign in again, and the timeline after which remaining legacy records are disabled.
""",
 },
}
