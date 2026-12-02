# Lab 47 — Just-in-time privileged access with vaulting and session recording

**Chapter:** 43 · **Environment:** local (L) · **Status:** validated on 2026-11-23 — Python 3.13, cryptography 50 (AES-256-GCM, Ed25519), real pseudo-terminal sessions (`pty`); 9 tests pass.

**Deviation from the lab plan (recorded):** the plan named Vault/OpenBao and recorded SSH sessions. Neither Vault nor OpenBao can be downloaded here, and an SSH server is not part of the lab environment, so the PAM platform is Python teaching code: the vault encrypts credentials with AES-256-GCM under an in-memory key; sessions run a real command in a real pseudo-terminal and are recorded in the asciicast v2 format with a hash chain and an Ed25519 signature. The managed "database host" is an in-memory target. Accounts, roles and periods are illustrative; no secret is written to disk.

## 1. Objective

- **Zero standing privilege:** users are *eligible* for roles; access exists only between approval and expiry.
- **Activation rules:** AAL3, justification, change ticket, a duration within the role's maximum, approval by an authorised approver who is not the requester.
- **Vaulting:** credentials onboarded with a random password nobody sees; checkout only under an active grant and only once at a time; rotation on check-in, so a checked-out password never works twice.
- **Command limits (JEA-style):** each role has an allow-list of commands.
- **Session recording:** asciicast v2 with a hash chain over every line and a signed final hash; any edit is detected.
- **Break-glass:** no approval, one hour, critical alert, review due within 24 hours, credentials rotated after use.

## 2. Structure and commands

```text
lab-47-jit-pam/
├── Makefile
├── README.md
├── src/pam.py          Target, Vault, Eligibility, Grant, Broker, Recorder
└── tests/test_pam.py   9 tests
```

```sh
cd labs/lab-47-jit-pam
make test     # Ran 9 tests ... OK
```

## 3. Security checks

| Test | What a failure would mean |
|---|---|
| No standing privilege; automatic expiry | Administrator accounts are permanently privileged — the first target of every intrusion |
| AAL3, maximum duration, justification and ticket | Elevation from a phished session, for days, without a reason anyone can audit |
| Self-approval and unauthorised approver refused | One compromised account elevates itself |
| Checkout under grant; rotation on check-in | Passwords copied during one task work forever |
| Revoked grant cannot check out | Revocation stops nothing |
| Recording in a real PTY; verification | No evidence of what was done |
| Tampering detected | An attacker with administrator rights edits the evidence |
| Command outside the allow-list refused | "Just enough administration" is just administration |
| Break-glass alerts, review, expiry, rotation | Emergency access becomes the normal path |

## 4. Limits

No SSH or RDP proxying, no network isolation of targets, no HSM for the vault key, no workflow engine; approvals are method calls. The recording key lives in memory; production recorders sign with keys in KMS/HSM (C-26) and write to append-only storage.
