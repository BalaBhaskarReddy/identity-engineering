# Lab 36 — Device identity and attestation: TPM-backed certificate, EST enrollment, EAP-TLS

**Chapter:** 31A · **Environment:** local (L) · **Status:** validated on 2026-11-23 — Ubuntu 24.04 packages swtpm 0.7.3, tpm2-tools 5.6, tpm2-openssl 1.2.0, FreeRADIUS 3.2.5, eapoltest (wpa_supplicant) 2.10; Python 3.13, cryptography 50.0.1; Lab 20's CA; 12 tests pass (8 TPM and enrollment, 4 EAP-TLS).

**Deviations from the lab plan (recorded):**
1. **EK certificate chain not validated.** A real device's EK comes with a manufacturer certificate; swtpm can create one with a local CA, but the lab instead pre-registers the EK public key (as UEM would after validating the manufacturer chain). Credential activation then proves the AK is in the TPM holding that EK.
2. **Attestation endpoint is not part of EST.** RFC 7030 defines `/cacerts` and `/simpleenroll` (implemented); the `/attest/challenge` and `/attest/evidence` endpoints are a labelled teaching design that yields a one-time enrollment code bound to the attested key.
3. **EAP-TLS supplicant uses a software-held key.** wpa_supplicant 2.10 recognises TPM2-wrapped keys but loads them only through the legacy `tpm2` OpenSSL engine; with the tpm2-tss engine installed the handshake produced an invalid CertificateVerify signature in this environment ("bad signature" in the FreeRADIUS log). The EAP-TLS tests therefore use device certificates issued by the same issuing function with a software key; the TPM-resident key is exercised for CSR signing and a direct signature check. Closure: retry with a supplicant build using OpenSSL providers.
4. **Interoperability finding:** tpm2-openssl 1.2.0 encodes `ecdsa-with-SHA256` in CSRs with explicit NULL parameters; the strict `cryptography` parser rejects such CSRs, so the enrollment service verifies proof of possession and extracts the key with OpenSSL (Chapter 31A §31A.6.2).

## 1. Objective

- **Device (real software TPM):** EK, restricted AK, a non-exportable P-256 device key at a persistent handle; PCR 7 extended with an illustrative Secure Boot event; credential activation; quote over a verifier nonce; TPM2_Certify of the device key by the AK; CSR and signatures made inside the TPM via the tpm2 provider.
- **Verifier:** registered-device check; AK attribute check (restricted, fixedTPM, sign); `tpm2_makecredential` (offline) bound to the registered EK and the computed AK name; `tpm2_checkquote` with the nonce; PCR 7 against the golden value; certify signature and certified name equal to the device key's computed name; key attributes (fixedTPM, fixedParent, sensitiveDataOrigin, not restricted).
- **EST over HTTPS:** `/.well-known/est/cacerts` (PKCS#7), `/.well-known/est/simpleenroll` (base64 PKCS#10 in, PKCS#7 certs-only out) with a single-use, attestation-bound code; names from the registration, key from the CSR.
- **802.1X EAP-TLS:** real FreeRADIUS with `check_cert_cn` and `check_crl`, real `eapol_test`.

## 2. Structure and commands

```text
lab-36-device-identity/
├── Makefile
├── README.md
├── src/tpm_device.py   SoftTpmDevice (swtpm + tpm2-tools + tpm2-openssl)
├── src/enroll.py       TPM structure parsing, Verifier, EnrollmentService (EST-shaped HTTPS), issue_device_certificate
├── src/eap.py          FreeRADIUS configuration from distribution defaults; Radius; eapol()
└── tests/test_device.py 12 tests (skipped with a reason if the packages are missing)
```

```sh
cd labs/lab-36-device-identity
sudo make tools     # IE_LAB36=1: apt-get install swtpm swtpm-tools tpm2-tools tpm2-openssl freeradius eapoltest
make test           # Ran 12 tests ... OK  (runs FreeRADIUS as root on 127.0.0.1:18121-18124, 18141)
```

## 3. Security checks

| Test | What a failure would mean |
|---|---|
| Full attested enrollment; certificate chains to the device CA; TPM signature verifies with it; code single-use | Certificates issued without proof that the key is TPM-resident, or enrollment codes replayable |
| cacerts returns PKCS#7 | Clients cannot bootstrap trust in the issuing CA |
| Unregistered device refused | Any TPM can enroll |
| AK from another TPM cannot activate the credential | An attacker presents evidence from a TPM they control |
| Old-nonce quote rejected | Recorded evidence replayed |
| Wrong Secure Boot state (PCR 7) rejected | Devices with tampered boot chains get network access |
| Certify of a different key rejected | A software key passes as TPM-resident |
| simpleenroll without code → 401; CSR for a software key → 400 | Attestation decoupled from the issued key |
| EAP-TLS: valid device accepted; identity ≠ certificate CN rejected; revoked device rejected (CRL); unknown CA rejected | Network admission without a valid, current device identity |

## 4. Limits

PCR policy checks only PCR 7 against one golden value (production uses event-log appraisal and reference values, Chapter 31A); no EK certificate validation; no RADIUS authorization policy beyond identity/CN and revocation (VLAN assignment and posture are discussed in the chapter); EAP-TLS runs over TLS 1.2 with FreeRADIUS defaults (TLS 1.3 per RFC 9190 is a configuration option of the server and supplicant).

## Change log

- **2026-11-24.** Ubuntu installs `/etc/freeradius/3.0` readable only by root and the `freerad` group, so as a normal user `eap.configure` failed with PermissionError (author's WSL run). The EAP-TLS tests now skip with an actionable reason when the directory is unreadable. Verified in the sandbox as a non-root user: without the group, 4 skipped; with `sudo usermod -aG freerad $USER` and a new shell, all 12 pass. FreeRADIUS already ran as the invoking user (the user/group switch is removed); the docstring now says so instead of "runs as root".
