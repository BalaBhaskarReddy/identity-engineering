PLAN = {
 "file": "chapters/part-01-foundations/ch04a-cryptographic-foundations-for-identity-engineering.md",
 "ch": "4A", "version": "0.3.0", "status": "TECHNICAL REVIEW",
 "front": ["4A.1", "4A.2"], "back": ["4A.19", "4A.20", "4A.21"],
 "parts": [
  ["4A.3", "4A.4"],
  ["NEW:found", "4A.5"],
  ["NEW:models", "4A.6.1", "4A.6.9"],
  ["4A.6:intro", "4A.6.2", "4A.6.3", "4A.6.4", "4A.6.5", "4A.6.6", "4A.6.7", "4A.6.8", "4A.6.11", "4A.6.13", "4A.6.14"],
  ["4A.6.10", "4A.6.12"],
  ["4A.13", "4A.6.16", "4A.15"],
  ["4A.9", "4A.14", "4A.16"],
  ["4A.7", "4A.8", "4A.12"],
  ["4A.10", "4A.6.15"],
  ["4A.11", "4A.17", "NEW:practice", "4A.18"],
 ],
 "new": {
"found": """
### Before you read

- **Chapter 2** — what a signature can and cannot prove about accountability.
- Basic familiarity with what encryption and hashing are for; no mathematics beyond that is assumed. Lab 37 lets you run every primitive.
""",
"models": """
### Cryptography moves trust, it does not create it

A signature transfers trust from a key to a message; encryption transfers confidentiality from a key to data. Everything rests on who controls the key.

**Rule:** for every cryptographic control, ask first where the key lives and who can use it.

### Algorithms are rarely the weak point; usage is

Identity breaches involving cryptography almost always come from misuse — accepting `alg: none`, reusing nonces, trusting the key in the message, never rotating — not from broken primitives.

**Rule:** pin algorithms to keys, use maintained libraries, and test the misuse cases (Lab 37).

### Every key has a lifecycle

Generation, storage, use, rotation, revocation and destruction must each be designed; a key without a rotation plan is a future outage or breach.

**Rule:** no key goes into production without its rotation and emergency-revocation procedure written down.

The security goals and the limits of signatures below are the two models every later chapter relies on.
""",
"practice": """
### Investigation

Study a real JWT validation flaw (for example an `alg` confusion or `kid` injection CVE in a JWT library). Reproduce the faulty check in Lab 37's terms, identify which rule from this chapter it broke, and show the corrected validation step from Figure 4A.2.

### Architecture challenge

Plan Enterprise One's migration of token signing from RSA-2048 to ECDSA P-256 and, later, to a post-quantum or hybrid scheme: which issuers move first, how JWKS publication and caching are handled, how relying parties that only support RS256 are accommodated, and what measurements (token sizes, verification latency) decide the timing.
""",
 },
}
