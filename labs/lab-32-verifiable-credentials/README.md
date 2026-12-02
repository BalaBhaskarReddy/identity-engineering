# Lab 32 — DID resolution, and verifiable credential issuance and verification (Chapters 49 and 50)

**Objective.** Part A (Chapter 49): resolve `did:key` and `did:web` identifiers to DID documents and see where trust actually comes from. Part B (Chapter 50): issue an SD-JWT VC to a wallet with an OpenID4VCI-shaped pre-authorized-code flow, present selected claims to a verifier with an OpenID4VP-shaped request (DCQL, nonce, `direct_post`), verify issuer trust, key binding, requested claims and revocation status, and observe the correlation that batch issuance removes.

**Structure.**

| Path | Content |
|---|---|
| `src/did.py` | `did:key` encoding and resolution (Ed25519 and P-256 multicodec, base58btc); `did:web` URL transformation and resolution against an injected "web"; `assertionMethod` key selection |
| `src/vc.py` | Token Status List (1 bit, ZLIB, `statuslist+jwt`); issuer with credential offer, token, nonce and credential endpoints (`openid4vci-proof+jwt`), batch issuance; wallet; verifier with DCQL, trust list, KB-JWT nonce/audience and status checks |
| `tests/test_vc.py` | 13 tests (unittest) asserting reasons |

SD-JWT issuance, holder presentation (KB-JWT) and verification use the IETF reference implementation **`sd-jwt` 0.10.4** (openwallet-foundation-labs, RFC 9901) with `jwcrypto`; JWTs around it use PyJWT.

**Commands.** `make tools` (pip installs `sd-jwt==0.10.4`), `make test`, `make clean`.

**Security checks.**

| Check | Test |
|---|---|
| `did:key` round trip; `zDn…`/`z6Mk…` prefixes | `test_did_key_round_trip_ed25519_and_p256` |
| `did:web` → HTTPS URL rules; document `id` must equal the DID | `test_did_web_url_transformation`, `test_did_web_document_must_match_the_did` |
| Only `assertionMethod` keys sign credentials | `test_only_assertion_method_keys_sign_credentials` |
| Pre-authorized code needs the transaction code; proof nonce single-use | `test_wrong_tx_code_refused`, `test_proof_nonce_is_single_use` |
| Only requested claims disclosed | `test_selective_disclosure_reveals_only_requested_claims` |
| Replay refused (state and nonce); copied credential without the holder key refused | `test_replayed_presentation_refused`, `test_holder_binding_requires_the_wallet_key` |
| Issuer must be on the trust list | `test_untrusted_issuer_refused` |
| Missing requested claim refused | `test_missing_requested_claim_refused` |
| Revocation via status list | `test_revocation_through_status_list` |
| One credential is linkable across verifiers; batch-issued credentials are not (by issuer signature) | `test_same_credential_is_linkable_batch_is_not` |

**Limits.** No HTTP, no request objects (JAR), no response encryption, no Digital Credentials API, no wallet or key attestation, no mdoc, no HAIP profile checks, no `did:web` TLS. The verifier's trust list is a dictionary. The status list is a teaching implementation of draft-ietf-oauth-status-list (revision -21; in the RFC Editor queue), not a conformance-tested one.

**Deviation from the lab plan (recorded).** LAB_STRATEGY lists "Issuer, wallet simulator, verifier". All three exist, in process rather than as services; OpenID4VCI and OpenID4VP are modelled at the message-shape level while the SD-JWT cryptography is the reference library. `didkit` was not used (not needed for `did:key`/`did:web`).
