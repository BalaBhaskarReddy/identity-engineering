# Lab 25 — Automated credential rotation with overlap

**Chapter:** 35 · **Environment:** local (L; planned K) · **Status:** validated on 2026-11-23 — Python 3.13, cryptography 50.0.1, PyJWT 2.15.0, Python `ssl`; Labs 19 and 20 for certificates and TLS; 9 tests pass.

**Deviation from the lab plan (recorded):** the plan used cert-manager, Vault/OpenBao and External Secrets Operator on a Kubernetes cluster. None can run in the authoring environment (no cluster, no container runtime, release downloads blocked). The lab implements the *rotation logic* those tools automate — renewal timing, trust-bundle rollover order, the four-step staged secret rotation used by AWS Secrets Manager rotation functions, lease-based dynamic credentials, signing-key publication and retirement — and exercises certificate rollover over real TLS. Closure: repeat the scenarios with cert-manager, OpenBao and ESO in Lab 42's cluster (Chapter 59).

## 1. Objective

- **Certificates:** renew at two-thirds of the lifetime with per-instance jitter.
- **Trust bundles:** roll a root in three phases (add new trust → switch servers → remove old trust) and show the failure when the order is wrong.
- **Database secrets:** alternating-user rotation through `createSecret` → `setSecret` → `testSecret` → `finishSecret` with `AWSPENDING`/`AWSCURRENT`/`AWSPREVIOUS`; consumers that cache and re-read on failure; abort when the current credential is already broken; idempotent steps.
- **Dynamic credentials:** leases that expire on their own, renew only up to a maximum TTL, and can be revoked by prefix during an incident.
- **Signing keys:** publish before use, sign with the active key, keep retired keys verifiable only for the longest token lifetime.
- **Leak scanning:** patterns plus entropy, with the book's "illustrative" marker as allowlist.

## 2. Structure and commands

```text
lab-25-rotation/
├── Makefile
├── README.md
├── src/rotation.py          renewal_due, AlternatingUserRotation, CachingConsumer, DynamicCredentials, SigningKeyRing, scan
└── tests/test_rotation.py   9 tests (TLS rollover uses Labs 19 and 20)
```

```sh
cd labs/lab-25-rotation
make test       # Ran 9 tests ... OK
```

## 3. Security checks

| Test | What a failure would mean |
|---|---|
| Renewal at 2/3 with jitter | Mass expiry or synchronised renewal storms |
| Bundle rollover in order; wrong order fails | Outages that push teams to stop rotating CAs |
| Alternating users keep cached consumers working | Rotation outages |
| Failed `testSecret` leaves `AWSCURRENT` unchanged | A broken credential promoted to current |
| Rotation refuses when `AWSCURRENT` is broken | Rotation hides an out-of-band change |
| `createSecret` idempotent | Retries create diverging versions |
| Leases expire, renew within max TTL, revoke by prefix | Dynamic credentials that live forever, or cannot be revoked in bulk |
| Signing key published before use; retired key valid only for max token lifetime | Tokens rejected during rotation, or retired keys trusted indefinitely |
| Scanner finds key IDs, private key blocks, high-entropy assignments; ignores marked examples | Leaks undetected, or alert fatigue |

## 4. Limits

In-memory database and secret store; no KMS or HSM; the scanner is illustrative (production uses maintained scanners with provider verification, Chapter 35).
