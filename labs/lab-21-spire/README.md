# Lab 21 — SPIFFE and SPIRE: attestation, SVIDs, bundles and federation

**Chapter:** 32 · **Environment:** local (L; planned K) · **Status:** validated on 2026-11-23 — Python 3.13, cryptography 50.0.1, PyJWT 2.15.0, py-spiffe 0.4.0 (validation); 11 tests pass.

**Deviation from the lab plan (recorded):** the plan named real SPIRE on kind. SPIRE release binaries and Go modules could not be downloaded in the authoring environment (no container runtime or cluster either), so this is a **labelled teaching model** of SPIRE. What is real: the Workload API is served on a Unix domain socket and callers are attested with the kernel's `SO_PEERCRED` credentials and `/proc/<pid>/exe` (a test runs a second process as uid 65534 and shows it receives no identity); X.509-SVIDs and JWT-SVIDs are real certificates and JWTs, and the tests validate them with the SPIFFE project's own Python library (py-spiffe). What is simplified: JSON lines instead of gRPC; an in-process server call instead of the SPIRE Server API; join-token node attestation only; no datastore, no upstream authority, no HA. Closure: run the same scenarios against SPIRE 1.15/1.16 with the `join_token` node attestor and `unix` workload attestor when binaries are available.

## 1. Objective

- **Node attestation** with single-use, expiring join tokens; agent SPIFFE ID `spiffe://<td>/spire/agent/join_token/<token>`.
- **Registration entries** (SPIFFE ID, parent ID, selectors, TTLs, federates-with) limited to the server's trust domain.
- **Workload attestation** by kernel credentials: selectors `unix:uid:`, `unix:gid:`, `unix:path:`; the mandatory `workload.spiffe.io: true` header.
- **Issuance:** X.509-SVIDs (one URI SAN, new key per SVID, SPIFFE ID from the entry not the CSR) and audience-bound JWT-SVIDs; an agent may only obtain SVIDs for entries it parents (the check behind CVE-2021-27098).
- **Rotation** at half of the TTL (lab policy), **bundles** in SPIFFE format, and **federation** delivering a partner bundle only to entries that federate with it.

## 2. Structure and commands

```text
lab-21-spire/
├── Makefile
├── README.md
├── src/spire_model.py   SpireServer, SpireAgent (Workload API on a Unix socket), workload_call
└── tests/test_spire.py  11 tests
```

```sh
cd labs/lab-21-spire
make tools      # once: installs py-spiffe 0.4.0
make test       # Ran 11 tests ... OK  (the uid test needs root to drop privileges)
```

## 3. Security checks

| Test | What a failure would mean |
|---|---|
| Join token single use and expiry | A captured token attests unlimited rogue agents |
| Attested workload's SVID parses and validates with py-spiffe | SVIDs that real SPIFFE libraries would reject |
| uid 65534 receives no identity | Any local process can obtain any workload's SVID |
| Missing `workload.spiffe.io` header rejected | Browser-originated or SSRF requests reach the Workload API |
| JWT-SVID validated for the right audience, rejected for another; empty audience refused | Tokens replayable across services |
| Agent cannot sign for an entry it does not parent | One compromised node can mint any identity (CVE-2021-27098 class) |
| Entries outside the trust domain refused | A server asserts identities for domains it does not own |
| Rotation at half TTL with a new key | Long-lived keys; reuse of keys across SVIDs |
| SVID with two URI SANs rejected by py-spiffe | Ambiguous identities accepted |
| Bundle format: x509-svid without kid, jwt-svid with kid | Bundles other implementations cannot consume |
| Federated bundle only for federating entries; partner SVID verifies with it, not with the local CA | Foreign identities trusted everywhere |

## 4. Limits

Single node, single process; `unix:path` selector depends on `/proc`; no Kubernetes attestor; no SVID hints, no CRL in bundles, no bundle endpoint over HTTPS (federation bundles are passed in-process).

## Change log

- **2026-11-24.** `test_kernel_attestation_denies_other_uid` starts a client as uid 65534, which only root can do; as a normal user it errored (author's WSL run). It is now skipped for non-root users with that reason, and `make test-other-uid` runs it via `sudo` with the active (venv) Python. Verified as non-root (11 run, 1 skipped) and via the sudo target (1 run, OK).
- **2026-11-24 (second fix).** Through `sudo`, the dropped-privilege client still failed on the author's machine: it was started with the venv's interpreter under `/home/<user>` (mode 0750 on Ubuntu 24.04), which uid 65534 cannot reach. The client needs only `json` and `socket`, so it now runs the base interpreter (`sys._base_executable`). Reproduced in the sandbox with a venv under a 0750 home (PermissionError before, OK after); the full lab and `make test-other-uid` pass.
