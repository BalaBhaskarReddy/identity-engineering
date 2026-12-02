# Lab 37 — Cryptographic workbench for identity engineers

**Chapter:** 4A · **Environment:** local (L) · **Status:** validated on 2026-11-12 — Python 3.13.18 with `cryptography` 50.0.1 (15/15 experiments, 9 tests) and OpenJDK 21.0.12.1 (8/8 checks plus one informational line). Revised after independent review (v0.2.0).

Every key, secret and message in this lab is generated per run or is obviously illustrative. The three `teaching_*.py` modules and `verify_naive` in `workbench.py` are **Deliberately vulnerable — laboratory use only.** They implement unsafe constructions so their failures can be shown; they must never be used to protect anything. All results they produce are checked with the real library or `hashlib`.

## 1. Objective

After this lab you can show, with running code, the properties Chapter 4A relies on and the misuse patterns it warns about:

- what hashes, MACs, AEAD, KDFs, signatures, key agreement and key encapsulation each provide (E01, E03, E05, E07, E11, E12, J01–J08 — these *show correct practice*);
- why `SHA-256(secret || message)` is not a MAC (E02), why `random` is not a token generator (E04), why an AEAD nonce must never repeat (E06), why unauthenticated encryption can be edited without the key (E14), and why key exchange without peer authentication admits a man in the middle (E15) — these *demonstrate failures*;
- that a signature does not prove freshness: a replayed assertion still verifies (E08);
- how reusing an ECDSA nonce discloses the private key (E09), why `r = s = 0` must be rejected (E10, J03 — CVE-2022-21449) and why ECDSA signatures are malleable (E10, J04);
- why the verification algorithm must come from the key, not from the message: a naive verifier accepts `alg=none` and HS256-with-public-key forgeries, a pinned verifier refuses them (E13);
- how much larger post-quantum keys and signatures are (E12 and the measured sizes behind Figure 4A.5).

Each experiment prints its kind — `[demonstrates failure]` or `[shows correct practice]`. E03 and J06 only use the constant-time comparison APIs; they do not measure timing, and a plain `==` would also pass them.

## 2. Prerequisites

Chapter 4A §4A.4. Basic Python and Java. No network access is needed after installation.

## 3. Architecture

There is no service to deploy. The Python runner (`python/run.py`) executes fifteen experiments from `python/workbench.py`; the Java program (`java/CryptoWorkbench.java`) runs eight checks against the JDK's own providers. Each experiment returns `ok` only when the behaviour matches what the chapter states, so the lab doubles as a regression test for the runtime you run it on.

## 4. Required software

| Software | Version validated | Notes |
|---|---|---|
| Python | 3.13.18 | 3.10 or later expected to work (not tested) |
| `cryptography` | 50.0.1 | ML-KEM and ML-DSA need a release that exposes `mlkem` and `mldsa` (`pip install --upgrade cryptography`) |
| JDK | OpenJDK 21.0.12.1 | Source launcher; `javax.crypto.KEM` needs JDK 21. ML-KEM and ML-DSA are reported, not required (OpenJDK 24+, or a vendor backport) |
| GNU Make | any | optional |

## 5. Directory structure

```text
lab-37-crypto-workbench/
├── Makefile
├── README.md
├── python/
│   ├── run.py               report runner; --sizes FILE writes measured sizes
│   ├── workbench.py         experiments E01–E15, size measurement; verify_naive is deliberately vulnerable
│   ├── teaching_ecdsa.py    deliberately vulnerable: P-256 signing with a chosen nonce (E09)
│   ├── teaching_sha256.py   deliberately vulnerable: SHA-256 length extension (E02)
│   └── teaching_mt.py       deliberately vulnerable: Mersenne Twister state recovery (E04)
├── java/
│   └── CryptoWorkbench.java checks J01–J09
├── tests/
│   └── test_workbench.py    unittest suite
└── expected/
    ├── python-output.txt
    ├── java-output.txt
    └── sizes.json           data for Figure 4A.5
```

## 6. Complete configuration

None. Parameters are fixed in code and chosen to match the chapter: P-256 with SHA-256, Ed25519, RSA-3072 with PSS, AES-256-GCM with 96-bit nonces and 128-bit tags, HKDF-SHA-256, X25519, ML-KEM-768 and ML-KEM-1024, ML-DSA-44, -65 and -87.

## 7. Source code

All source is in this directory. Excerpts appear in Chapter 4A as Listings 4A.1 (E09) and 4A.2 (E13).

## 8. Commands

```bash
cd labs/lab-37-crypto-workbench
python3 -m pip install --upgrade cryptography   # if needed
make python        # fifteen experiments
make java          # eight checks + PQ availability
make test          # unittest suite
make sizes         # regenerate expected/sizes.json
```

## 9. Expected output

`expected/python-output.txt` and `expected/java-output.txt` contain complete runs. Values that depend on randomness (for example the number of bits changed in E01, or the DER signature length in J02) vary between runs; all PASS/FAIL results must match.

```text
E09 PASS  [demonstrates failure] ECDSA nonce reuse: two signatures with the same k reveal the private key
      private_key_recovered: True
      forgery_accepted_by_real_verifier: True
...
15/15 experiments behaved as described
```

## 10. Validation

- `make python` ends with `15/15 experiments behaved as described` and exits 0.
- `make java` ends with `all Java checks behaved as described` and exits 0.
- `make test` reports 9 tests, OK. The tests also check the teaching modules against `hashlib` and the real ECDSA verifier, and the measured ML-KEM and ML-DSA sizes against FIPS 203 and FIPS 204.

### Running the workbench in a build pipeline

Chapter 4A suggests running these checks against every runtime an identity service uses. `make python` and
`make java` exit non-zero when any experiment does not behave as the chapter states, so either can run as a pipeline
step inside each runtime image (for example `make -C labs/lab-37-crypto-workbench python` in the image that runs a
Python service, `make ... java` where a JDK is present). A failure means the runtime's cryptography differs from what
the book assumes — for example, a library that accepts an algorithm it should refuse — and should stop the build.

## 11. Security checks

| Check | What a failure would mean |
|---|---|
| E10 / J03 `r = s = 0` rejected | The runtime is vulnerable to CVE-2022-21449-class forgery: **stop and patch** |
| E13 pinned verifier refuses `alg=none` and HS256 confusion | The verification pattern trusts the message to choose its own algorithm |
| E02 HMAC rejects the extended message | — (the naive construction is expected to accept it) |
| E05 / J05 tamper and context change rejected | The AEAD is not authenticating ciphertext or associated data |
| E02 (naive half) / E04 / E06 / E09 / E13 (naive half) / E14 / E15 succeed | These experiments demonstrate failures of *misuse*; success means the misuse is as dangerous as the chapter says |

If J04 ever reports `twin accepted: false`, your provider enforces low-S signatures; that is a stricter, valid policy, but signatures from other signers may then be rejected — record it rather than "fixing" it.

## 12. Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `ImportError: cannot import name 'mlkem'` | `cryptography` too old | Upgrade `cryptography` |
| `error: cannot find symbol ... KEM` when launching the Java file | JDK earlier than 21 (`javax.crypto.KEM` is new in JDK 21) | Use JDK 21 or later |
| E01 fails very rarely | Statistical bound (80–176 bits of 256) | Re-run; investigate only if repeated |

## 13. Cleanup

`make clean` removes Python caches. Nothing else is written outside `expected/`.
