# Lab 02 — Password authentication done properly

**Chapter:** 6 · **Environment:** local (L) · **Status:** validated on 2026-11-13 — Python 3.13.18 with `cryptography` 50.0.1, 10 tests pass.

**Deviation from the lab plan (recorded):** the plan named Spring Security password encoders. This version is Python only, to save effort; the same parameters apply to Spring Security's `Argon2PasswordEncoder` and are discussed in Chapter 6, Section 6.6.2. All passwords in the lab are illustrative test strings.

## 1. Objective

Show, with running code, the password rules of Chapter 6:

- Argon2id storage in PHC format at OWASP's minimum parameters (19 MiB, 2 iterations, 1 lane), a unique salt per password and an optional pepper;
- transparent upgrade of legacy PBKDF2 and scrypt records on the next successful sign-in;
- NIST SP 800-63B-4 rules: 15 characters when the password is the only factor, 8 when it is one factor of MFA, no composition rules, Unicode normalization, blocklist and breached-password screening;
- k-anonymity screening — only a 5-character SHA-1 prefix leaves the verifier;
- the same failure message, and comparable timing, for an unknown account and a wrong password;
- throttling with exponential delay per account and a budget per source, instead of hard lockout.

## 2. Prerequisites and software

Chapter 6; Chapter 4A §4A.4.5 (KDFs). Python 3.10 or later (validated on 3.13.18) and `cryptography` 44 or later (validated on 50.0.1; Argon2id support).

## 3. Structure

```text
lab-02-password-auth/
├── Makefile
├── README.md
├── src/pwauth.py          policy, hashing, legacy upgrade, breach screening, throttled sign-in
└── tests/test_pwauth.py   10 tests
```

## 4. Commands and expected output

```sh
cd labs/lab-02-password-auth
make test      # Ran 10 tests ... OK  (about 2 s: each Argon2id hash costs about 30 ms here)
make clean
```

## 5. Security checks (each test must pass)

| Check | What a failure would mean |
|---|---|
| Records start `$argon2id$v=19$m=19456,t=2,p=1$` and differ for the same password | Weak parameters or a missing or reused salt |
| A peppered record does not verify without the pepper | The pepper is not actually applied |
| PBKDF2 and scrypt records verify and are replaced with Argon2id | Legacy users stuck on old hashes |
| Unknown account and wrong password give identical results and similar timing | Account enumeration |
| The fifth failure delays the account, the delay expires, and the right password then works | Lockout abuse, or no throttling |
| A spray across 25 accounts from one source is throttled after 20 attempts | No defence against password spraying |
| Breach checks send only 5-character prefixes | Password hashes leaving the verifier |

## 6. Troubleshooting

`ImportError: Argon2id` means `cryptography` is older than 44: upgrade it. A timing-test failure on a heavily loaded machine can be a false alarm: re-run once.
