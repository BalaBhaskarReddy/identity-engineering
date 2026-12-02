# Lab 45 — Signing-key compromise and IdP recovery drill (Chapters 56 and 60)

**Objective.** Measure how long a stolen signing key keeps working after an emergency rotation, for four relying-party behaviours (TTL cache; TTL plus refetch on unknown `kid`; plus a key-revoked push; pinned certificate, with and without "keeps previous"); show why some relying parties need the key rotated twice; check a recovery plan against its dependency order; and (Chapter 60) rehearse scheduled rotation.

**Prerequisites.** Python 3.11+, PyJWT and cryptography (present). Chapters 12A, 35, 40A, 56.

**Structure.**

| Path | Content |
|---|---|
| `src/drill.py` | `Issuer` (ES256 keys, JWKS, scheduled and emergency rotation, refresh families); relying parties `TtlCacheRP`, `KidMissRP`, `PushRP`, `PinnedRP`; `exposure()`; `RECOVERY_DEPENDENCIES`, `check_plan()`, `recovery_order()` |
| `tests/test_drill.py` | 11 tests (Chapter 56) |
| `src/operations.py` | Chapter 60: claim `parity()` between old and new IdP per application, `plan_waves()` and `wave_decision()` (pilot → early → general → privileged, rollback gates), two-Region `IdPDeployment.failover()` with key placement and session replication, capacity helpers (`peak_rps`, `storm_rps`, `instances_needed`) |
| `tests/test_operations.py` | 8 tests (Chapter 60) |

**Commands.** `make test`, `make clean`. **Expected output.** `Ran 19 tests … OK` (11 for Chapter 56, 8 for Chapter 60).

**Security checks.** 24-hour JWKS caches trust the stolen key for about a day after rotation (`test_ttl_cache_keeps_trusting_stolen_key_until_expiry`); refetch-on-unknown-kid does not shorten removal (`test_kid_miss_refetch_does_not_shorten_removal`); a push closes the window (`test_push_closes_the_window`); "keeps previous" relying parties need two rotations (`test_retains_previous_requires_rotating_twice`); restoring trust before the second rotation is rejected (`test_restoring_trust_before_double_rotation_is_rejected`).

**Chapter 60 checks.** Parity finds lost groups and changed subject formats before cutover (`test_parity_finds_group_and_name_format_changes`); waves gate on error rate and open parity items (`test_wave_gates`); a Region without a usable, published signing key cannot issue after failover (`test_region_without_usable_key_cannot_issue`); without session replication every user re-authenticates (`test_no_session_replication_means_everyone_signs_in_again`); a re-authentication storm needs several times normal capacity (`test_storm_dwarfs_normal_peak`).

**Limits.** Simulated clock; relying parties model behaviours, not products. The key-revoked push is an Enterprise One-defined event carried on the SSF stream, not a CAEP event type.

**Cleanup.** `make clean`. Keys exist only in memory.

**Deviation from the lab plan (recorded).** LAB_STRATEGY lists "key rotation, JWKS cache behaviour, session revocation" against Lab 06's RP and Lab 39's SSF. The drill uses its own issuer and relying-party models in-process (deterministic clock) instead of HTTP services. Closure: run the same timeline against Keycloak (Lab 01) with Lab 06's RP and Lab 39's receiver.
