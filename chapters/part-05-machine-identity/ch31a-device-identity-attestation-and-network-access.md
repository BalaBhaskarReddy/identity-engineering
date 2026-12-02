---
chapter: "31A"
title: "Device Identity, Attestation and Network Access"
part: "V"
status: COMPLETE
version: 0.2.2
standards_checked: 2026-11-23
depth: Focused
omitted_template_sections:
  - "TPM internals, biometrics and platform authenticators: Chapter 9"
  - "Device posture in access decisions and continuous evaluation: Chapters 39 and 40"
  - "MDM/UEM product operations: product-neutral, outside this book's scope"
enterprise_one_elements: [C-01, C-19, C-25, C-26, C-29, C-30, C-31, C-32, C-38, AP-01, AP-03, TB-6, TB-8, TB-9, AF-01, AF-07, AF-08, AZ-12, LF-11]
labs: ["36"]
code: [labs/lab-36-device-identity/src/enroll.py, labs/lab-36-device-identity/src/tpm_device.py, labs/lab-36-device-identity/src/eap.py]
independent_review: "passed 2026-11-23"
structure: ten-part
editorial_rules: 2026-11-23
revision_note: "0.2.0 applies the independent review of 2026-11-23 (ch31a-independent-review.md: all previously unverified items confirmed — 802.1X-2001, SCEP origin wording corrected, EAT claim names, RFC 5758 §3.2, fast roaming; EK-versus-IDevID nuance) and retrofits the editorial rules of 2026-11-23: Section 31A.2.1 Where this sits with Figure 31A.0 (CD-6); Section 31A.5.3, a complete walkthrough from procurement to admission and retirement with a stolen-laptop and cloned-key failure branch; Section 31A.7.3 When not to use it; Foundations subsections renumbered; 0.1.0 archived in archive/ch31a-v0.1.0-prereview/"
---

# Chapter 31A — Device Identity, Attestation and Network Access

## Chapter overview

A device is hardware: a laptop, a phone, a server, a branch router, a badge reader. It is a principal distinct from the people who use it and the workloads that run on it (Chapter 3), and Zero Trust architectures make it a first-class input to access decisions — "is this request coming from a managed, healthy Enterprise One laptop?" Answering that requires three things: a device identity whose private key cannot be copied, evidence about the device's state that a verifier can appraise, and enforcement points that use both — from the Wi-Fi access point (IEEE 802.1X with EAP-TLS) to the identity-aware proxy.

This chapter covers device identifiers (IEEE 802.1AR DevIDs, TPM-backed certificates), the IETF RATS attestation architecture (RFC 9334) and the Entity Attestation Token (RFC 9711), enrollment protocols (EST, SCEP), and network access control with 802.1X and EAP-TLS. Lab 36 drives a real software TPM with tpm2-tools: credential activation, a PCR quote over a nonce, certification of a TPM-resident key, an EST-shaped enrollment over HTTPS, and EAP-TLS against a real FreeRADIUS server.

## Learning objectives

After studying this chapter you will be able to:

1. Distinguish device identity from user and workload identity, and IDevID from LDevID.
2. Explain the TPM keys used for device identity (EK, AK, device key) and what each proves.
3. Describe the RATS roles — attester, verifier, relying party, endorser, reference value provider — and the evidence/attestation result distinction.
4. Design certificate enrollment with EST (and know when SCEP appears), binding issuance to attestation.
5. Explain IEEE 802.1X and EAP-TLS and how a RADIUS server authorizes network access.
6. Use device identity and posture as inputs to Zero Trust access decisions without over-trusting them.

## 31A.1 Why

### 31A.1.1 Historical background

Network access control began with physical ports: whoever could plug in was trusted. IEEE 802.1X (first published as 802.1X-2001; current revision 802.1X-2020) introduced port-based authentication — a switch or access point (the authenticator) relays an EAP conversation between the device (the supplicant) and an authentication server, usually RADIUS. EAP-TLS (RFC 5216, March 2008; for TLS 1.3, RFC 9190, February 2022) became the strongest common method: mutual certificate authentication, no passwords. But certificates whose keys sat in software could be copied to another machine, and enterprises often issued them per user rather than per device.

Hardware roots of trust closed the gap. The TPM (Trusted Computing Group; TPM 2.0 Library specification version 185, March 2026) holds keys that cannot be exported and can report the device's boot measurements in signed quotes. IEEE 802.1AR (2018) standardised device identifiers: an IDevID installed by the manufacturer and LDevIDs issued by the operator. The IETF RATS working group produced an architecture for remote attestation (RFC 9334, January 2023, Informational) and the Entity Attestation Token (EAT, RFC 9711, April 2025, Proposed Standard). Enrollment protocols evolved from SCEP — the enrolment protocol sponsored by Cisco Systems, widely implemented long before it was published as Informational RFC 8894 in September 2020 — to EST (RFC 7030, October 2013). Zero Trust made device state an authorization input (NIST SP 800-207; Chapters 38–40), and managed-device certificates issued by unified endpoint management (UEM) became the norm.

### 31A.1.2 Problems being solved

- **Uncopyable device identity:** a credential that proves *this* hardware, not a copy of a file.
- **Evidence of state:** boot integrity, OS version, encryption, management status — reported in a way a verifier can trust.
- **Automated enrollment and renewal** for tens of thousands of devices.
- **Network admission** that keeps unknown or unhealthy devices off internal networks.
- **Posture for access decisions** beyond the network: applications and proxies asking about the device.

## 31A.2 Foundations

### 31A.2.1 Where this sits

<!-- html-figure: ch31a-where -->
<!-- static-only -->
![Figure 31A.0 — Where device identity, attestation and network access sit in the machine identity architecture (CD-6)](../../diagrams/canonical/CD-6.svg)

Highlighted in the interactive edition: Managed device; Device management (C-31); Network access (C-32); Private PKI (C-25); HSM / KMS (C-26).
<!-- /static-only -->

*Figure 31A.0 — Where device identity, attestation and network access sit in the machine identity architecture (CD-6).*


Figure 31A.0 highlights the device column of the machine identity architecture. A managed laptop or phone holds a key that never leaves its TPM or secure enclave; device management C-31 registers the device's endorsement key against its serial number, has the device's evidence appraised and obtains a certificate for that key from the device issuing CA of the private PKI C-25, whose key is held in C-26 inside key custody TB-9 (LF-11; Chapter 31). The device then presents that certificate in EAP-TLS to network access control C-32 — the RADIUS server behind the access points and switches of the on-premises network TB-6 — which admits it to a segment (AF-08). Three neighbours consume the same device identity without appearing on this diagram: the workforce IdP C-01, which receives compliance from C-31 and puts device claims into sign-in decisions (AF-01; Chapters 16 and 40); the identity-aware access proxy C-19, which can require the device certificate in mutual TLS (Chapter 39); and the Shared Signals hub C-30, which carries compliance changes as CAEP events (AZ-12; Chapter 40A). Privileged access workstations add boot-state attestation for the privileged administration plane TB-8 (AF-07; Chapter 43). CD-7 (Part VI) places the device among the Zero Trust signal sources. The device is never the user: a person still authenticates on it with a passkey (Chapter 8), and the device's identity is evidence about where the request comes from.

### 31A.2.2 Before you read

- **Chapter 9** — TPMs and secure enclaves as authenticator hardware; key attestation.
- **Chapter 31** — CAs, CSRs, path validation, CRLs, TLS client authentication.
- **Chapter 3** — device versus workload identity.

### 31A.2.3 Key terms

| Term | Meaning |
|---|---|
| Device identity | A credential bound to hardware, used to authenticate the device itself. |
| IDevID / LDevID | IEEE 802.1AR initial (manufacturer-installed) and locally significant (operator-issued) device identifiers. |
| Endorsement key (EK) | A TPM key whose public part (often with a manufacturer certificate) identifies the TPM; it decrypts but does not sign. |
| Attestation key (AK) | A restricted TPM signing key that signs only TPM-generated structures (quotes, certifications). |
| Platform Configuration Register (PCR) | A TPM register extended with hashes of measured boot components; its value summarises the boot chain. |
| Quote | An AK signature over selected PCR values and a verifier-supplied nonce. |
| Credential activation | A TPM protocol proving that an AK is in the same TPM as a given EK. |
| Attester / verifier / relying party | RATS roles: produces evidence / appraises it / consumes the attestation result. |
| EST | Enrollment over Secure Transport (RFC 7030): certificate enrollment over HTTPS. |
| 802.1X supplicant / authenticator / authentication server | Device / switch or access point / RADIUS server. |
| EAP-TLS | EAP method running a TLS handshake with mutual certificate authentication. |

*Table 31A.1 — Device identity terms.*

## 31A.3 Mental models

### 31A.3.1 A device identity is only as strong as where its key lives

A device certificate proves possession of a private key. If the key is a file, the certificate identifies "whoever has the file". If the key is generated inside a TPM with attributes that forbid export, the certificate identifies that TPM — and therefore that device — provided the CA verified the key's residency before issuing.

**Rule:** issue device certificates only for keys proven to be hardware-resident and non-exportable, and record how residency was proven.

### 31A.3.2 Evidence is not a verdict

The device produces evidence (quotes, event logs, claims); a verifier appraises it against endorsements and reference values and produces an attestation result; the relying party (the RADIUS server, the proxy, the CA) acts on the result under its own policy. Mixing these roles — letting a relying party parse raw evidence, or trusting a device's self-reported "compliant: true" — collapses the trust model.

**Rule:** separate attester, verifier and relying party, and let relying parties consume signed attestation results, not raw device claims.

### 31A.3.3 Freshness is part of the claim

A quote without a nonce proves the device *was* in that state at some time. Replayed evidence is the oldest attestation attack. Every appraisal must bind evidence to a fresh challenge (nonce) or a trusted timestamp, and results must carry an expiry.

**Rule:** bind every attestation to a verifier-chosen nonce and give every attestation result a short validity.

### 31A.3.4 Network admission is a coarse gate

802.1X decides whether a device may join a network segment; it cannot decide whether a user may open a payment record. In a Zero Trust architecture the network gate reduces exposure, but every application still authenticates the user and evaluates device posture at request time (Chapter 39).

**Rule:** use 802.1X to keep unknown devices off internal networks, and never treat network admission as authorization to applications.

## 31A.4 Mechanics

### 31A.4.1 Device identifiers

An **IDevID** is installed at manufacture: a key in the device's secure element or TPM and a certificate from the manufacturer's CA, naming model and serial number. It proves "this is a genuine device of this make and serial" for its lifetime. An **LDevID** is issued by the operator, usually during enrollment authenticated by the IDevID, and carries the operator's names and policies; it can be renewed, revoked and replaced. For PCs without a manufacturer-installed TPM-resident IDevID (the TCG defines one in *TPM 2.0 Keys for Device Identity and Attestation*), the EK certificate is the manufacturer evidence — it identifies the TPM, not the platform's model and serial, which is why Enterprise One registers EKs against serials from procurement data — and the LDevID is the device certificate UEM (C-31) obtains from Enterprise One's device issuing CA (Chapter 31). Device identifiers should be device-specific (serial, asset tag), never a user's name: a user signs in to a device, the device authenticates as itself.

### 31A.4.2 TPM keys and what they prove

| Key | Created | Can do | Proves |
|---|---|---|---|
| Endorsement key (EK) | Derived from a manufacturer seed; certificate from the TPM vendor | Decrypt (credential activation); not sign | "A genuine TPM from this manufacturer" |
| Attestation key (AK) | By the device, under the endorsement hierarchy | Sign only TPM-generated structures (restricted) | "Statements signed by the TPM holding that EK" — after credential activation |
| Device (identity) key | By the device, typically under the storage hierarchy | Sign TLS handshakes, CSRs | "Possession of a key that, if certified, is non-exportable" |

*Table 31A.2 — TPM keys for device identity.*

Credential activation (TPM2_MakeCredential by the verifier, TPM2_ActivateCredential by the TPM) encrypts a secret to the EK, bound to the AK's name; only the TPM holding that EK, with that AK loaded, can recover it. TPM2_Certify then has the AK sign a statement containing the device key's name — a hash of its public area, including attributes such as `fixedTPM`, `fixedParent` and `sensitiveDataOrigin` — proving the key was generated in this TPM and cannot leave it. A quote (TPM2_Quote) has the AK sign selected PCR values and the verifier's nonce. Lab 36 performs all three with tpm2-tools against swtpm and verifies them on the server with offline tools and parsing of the TPM structures. Listing 31A.1 is the verifier's appraisal.

*Listing 31A.1 — Appraisal of TPM evidence before enrollment (excerpt of `labs/lab-36-device-identity/src/enroll.py`; Python 3.13; tpm2-tools 5.6; teaching code)*

```python
def appraise(self, sid: str, activated_hex: str, quote: dict, certify: dict, device_key_public_hex: str) -> dict:
    s = self.sessions.pop(sid, None)                                   # one attempt per challenge
    if s is None:
        raise AppraisalFailed("unknown or used attestation session")
    if bytes.fromhex(activated_hex) != s["secret"]:
        raise AppraisalFailed("credential activation failed: AK is not in the TPM holding the registered EK")
    d = s["dir"]
    for k in ("msg", "sig", "pcrs"):
        with open(f"{d}/q.{k}", "wb") as f:
            f.write(bytes.fromhex(quote[k]))
    with open(f"{d}/ak.pem", "w") as f:
        f.write(s["ak_pem"])
    r = self.run("tpm2_checkquote", "-u", f"{d}/ak.pem", "-m", f"{d}/q.msg", "-s", f"{d}/q.sig", "-f", f"{d}/q.pcrs",
                 "-g", "sha256", "-q", s["nonce"])
    if r.returncode != 0:
        raise AppraisalFailed("quote verification failed (signature, nonce or PCR digest)")
    m = re.search(r"^\s+7\s*:\s*0x([0-9A-Fa-f]+)", r.stdout, re.M)
    if not m or m.group(1).lower() != self.golden_pcr7:
        raise AppraisalFailed("PCR 7 does not match the approved Secure Boot state")
    key = parse_public(bytes.fromhex(device_key_public_hex))
    if not has(key["attributes"], "fixedTPM", "fixedParent", "sensitiveDataOrigin", "sign") or has(key["attributes"], "restricted"):
        raise AppraisalFailed("device key must be a TPM-generated, non-exportable, unrestricted signing key")
    attest = bytes.fromhex(certify["attest"])
    try:
        s["ak"]["key"].verify(bytes.fromhex(certify["sig"]), attest, ec.ECDSA(hashes.SHA256()))
    except Exception:
        raise AppraisalFailed("certify signature is not from the attested AK") from None
    if parse_certify(attest) != key["name"]:
        raise AppraisalFailed("AK certified a different key")
    return {"serial": s["serial"], "device_key": key["key"]}
```

### 31A.4.3 The RATS architecture

RFC 9334 names the roles: the **attester** (the device) produces **evidence**; the **verifier** appraises evidence using **endorsements** (from the manufacturer — for example, that an EK belongs to a genuine TPM) and **reference values** (from a reference value provider — for example, expected PCR values for the approved firmware and boot loader) under an appraisal policy, and produces an **attestation result**; the **relying party** uses the result. Two topologies differ in who carries what: in the **passport model** the attester obtains a result from the verifier and presents it to the relying party; in the **background-check model** the attester sends evidence to the relying party, which asks the verifier. EAT (RFC 9711) defines a token format (CWT or JWT) for attestation evidence and results with claims such as a nonce (`eat_nonce` — the JWT `nonce` claim must not be used because it cannot carry several nonces), a universal entity identifier (`ueid`), and software and security-state claims such as `swname`, `oemboot` and `dbgstat` (RFC 9711 §4). In Lab 36 the enrollment service acts as relying party and verifier together, in the background-check model, for the narrow purpose of deciding whether to issue a certificate.

### 31A.4.4 Enrollment: EST and SCEP

EST (RFC 7030) runs over HTTPS. A client fetches the CA certificates (`GET /.well-known/est/cacerts`, a base64 PKCS#7 certs-only response), submits a base64 PKCS#10 CSR to `/.well-known/est/simpleenroll` and receives a PKCS#7 containing its certificate; `/simplereenroll` renews with the existing certificate as TLS client credential; `/csrattrs` tells the client what the CA wants in the CSR. Initial enrollment must be authenticated somehow — by an IDevID TLS client certificate, HTTP authentication with a one-time credential, or out-of-band approval. SCEP (RFC 8894, Informational) predates EST, uses a shared challenge password and PKCS#7 over HTTP, and survives because many MDM and network products support it; its challenge password is a bearer secret, so it is weaker unless each password is single-use and bound to a device.

Lab 36 binds EST enrollment to attestation: the device first passes appraisal at a teaching endpoint (not part of RFC 7030) and receives a single-use enrollment code; `simpleenroll` requires that code with the device serial and refuses a CSR whose public key is not the key the AK certified. The CA takes names from the registration (serial number, URI SAN `urn:enterprise-one:device:<serial>`), never from the CSR.

### 31A.4.5 IEEE 802.1X and EAP-TLS

Figure 31A.1 shows enrollment and network admission together.

```mermaid
sequenceDiagram
    autonumber
    participant Dev as Device (TPM)
    participant UEM as UEM C-31
    participant EST as Enrollment service (verifier + RA)
    participant CA as Device issuing CA C-25
    participant AP as Access point (authenticator)
    participant RAD as RADIUS C-32
    UEM->>EST: Register device serial with EK public key (from manufacturer data)
    Dev->>EST: Attestation challenge request (serial, AK public area)
    EST-->>Dev: Credential blob bound to EK and AK name + nonce
    Dev->>EST: Activated secret + quote(PCR 0,7, nonce) + certify(device key) + key public area
    Note over EST: Appraise - secret matches, quote valid for nonce, PCR 7 golden, key TPM-resident
    EST-->>Dev: Single-use enrollment code
    Dev->>EST: POST /.well-known/est/simpleenroll (CSR signed in TPM, Basic serial:code)
    EST->>CA: Issue for registered serial, key from CSR, EKU clientAuth
    CA-->>Dev: PKCS#35;7 certs-only (device certificate)
    Dev->>AP: EAPOL-Start
    AP->>RAD: RADIUS Access-Request carrying EAP-TLS
    Note over Dev,RAD: TLS handshake inside EAP - server cert to device, device cert to server
    Note over RAD: Chain to device CA, CRL check, identity equals certificate CN
    RAD-->>AP: Access-Accept (optionally VLAN and policy attributes)
    AP-->>Dev: EAP-Success, port authorized
    Note over RAD: Error path - revoked, unknown CA or wrong identity gives Access-Reject
```
<!-- html-figure: ch31a-mmd-1 -->

*Figure 31A.1 — Attested enrollment of a TPM-backed device certificate and 802.1X EAP-TLS admission (AF-08, LF-11). The verifier, the CA and the RADIUS server are separate relying parties of the device's identity.*

In 802.1X the supplicant speaks EAP over LAN (EAPOL) to the authenticator, which encapsulates EAP in RADIUS to the authentication server; the port stays closed except for EAPOL until the server returns Access-Accept. EAP-TLS runs a TLS handshake inside EAP: the server presents its certificate (the supplicant must validate it and its name — a supplicant that accepts any server certificate gives its credentials to a rogue access point's server), and the device presents its certificate. The RADIUS server validates the chain against the device CA only, checks revocation, and applies authorization policy: Lab 36's FreeRADIUS configuration requires that the EAP identity equal the certificate's common name (`check_cert_cn`) and checks CRLs (`check_crl`); production adds VLAN assignment and posture attributes from UEM. RFC 9190 specifies EAP-TLS with TLS 1.3, which encrypts the device certificate in transit; Lab 36 runs with the FreeRADIUS default, TLS 1.2.

### 31A.4.6 Device posture in access decisions

Beyond the network, applications and proxies ask about the device at request time. Mechanisms include: the device certificate presented in mTLS to an identity-aware proxy (C-19); device claims in tokens from the workforce IdP, derived from UEM compliance; platform attestation APIs (Chapter 9); and continuous signals over the Shared Signals Framework when compliance changes (Chapter 40A). Posture is evidence with a timestamp; policies should require freshness (for example, compliance evaluated within the last hour) and fail closed for privileged access (AF-07).

## 31A.5 End-to-end flows

### 31A.5.1 Enrolling a new laptop (LF-11)

Figure 31A.2 is interactive in the HTML edition and steps through Lab 36's enrollment, with an attack mode for the seven forgeries the verifier rejects.

<!-- html-figure: ch31a-enrollment -->
<!-- static-only -->
*Figure 31A.2 — Attested enrollment in Lab 36 and the forgeries it rejects. Interactive in the HTML edition.*

| Step | Normal enrollment | Attack and refusal |
|---|---|---|
| 1 | UEM registers serial LAPTOP-0001 with its EK public key | Unregistered device → "device is not registered" |
| 2 | Verifier sends a credential blob for EK + AK name, and a nonce | AK from another TPM → activation fails in that TPM |
| 3 | Device returns the activated secret, a quote over PCR 0 and 7 with the nonce, and a certification of its device key | Quote over an old nonce → "quote verification failed" |
| 4 | Verifier: PCR 7 equals the Secure Boot reference value | Secure Boot disabled → "PCR 7 does not match" |
| 5 | Certified name equals the device key's name; attributes fixedTPM, fixedParent, sensitiveDataOrigin | Certification of another key → "AK certified a different key" |
| 6 | EST simpleenroll with the single-use code; CSR key equals attested key | Software-key CSR → "CSR key is not the attested TPM-resident key" |
| 7 | Device certificate: serial from registration, EKU clientAuth, one year | Reused code → "unknown, used or foreign enrollment code" |
<!-- /static-only -->

### 31A.5.2 Joining the corporate Wi-Fi (AF-08)

The laptop associates with the `E1-Corp` SSID; the access point starts 802.1X; the supplicant runs EAP-TLS with identity `LAPTOP-0001` and the TPM-backed certificate; the RADIUS server validates the chain to the device CA, checks the CRL, matches identity and CN, queries UEM for compliance and returns Access-Accept with the corporate VLAN — or a remediation VLAN if compliance is stale. Lab 36 runs the RADIUS part with real FreeRADIUS and `eapol_test`: a valid device is accepted; a mismatched identity, a revoked certificate and a certificate from an unknown CA are rejected.

### 31A.5.3 A laptop from procurement to network admission and retirement: a complete walkthrough

The walkthrough follows laptop `LAPTOP-0001` through LF-11 and AF-08, naming each component and the record it leaves. Steps 3–7 are what Lab 36 runs; the others are Enterprise One's production design around it.

1. **Registration (procurement → C-31).** The purchase order's serial number and the TPM's EK public key (from the manufacturer's delivery data) are loaded into UEM C-31, which registers them with the enrollment service. A device that is not registered cannot enroll, whatever evidence it presents.
2. **First boot and management enrollment (C-31).** The user signs in with a passkey on the provisioning network; UEM installs its profile, including the supplicant configuration that pins the RADIUS server's CA and name (Table 31A.3).
3. **Key creation (device TPM).** The device creates a restricted attestation key under its EK and a non-exportable signing key with `fixedTPM`, `fixedParent` and `sensitiveDataOrigin`; neither private key ever exists outside the TPM.
4. **Challenge (enrollment service as verifier).** The device sends its serial and AK public area; the verifier returns a credential blob made with TPM2_MakeCredential to the registered EK and the AK's name, and a fresh nonce. The challenge is single-use.
5. **Evidence (device TPM).** The TPM recovers the secret with TPM2_ActivateCredential, quotes PCRs 0 and 7 over the nonce with the AK, and certifies the device key with TPM2_Certify. The device sends all three with the key's public area.
6. **Appraisal (verifier).** Listing 31A.1: the secret proves the AK is in the registered TPM; `tpm2_checkquote` checks the AK signature, the nonce and the PCR digest; PCR 7 is compared with the Secure Boot reference value; the certified name must equal the device key's name and its attributes must forbid export. The verifier records the result (serial, EK, AK, PCR 7, decision) and issues a single-use enrollment code. Any failure is recorded with its reason and sent to the logging pipeline C-38; a spike of one reason is a SIEM C-29 alert (Section 31A.8.2).
7. **Certificate issuance (EST → C-25, C-26).** The device posts a CSR signed inside the TPM to `/.well-known/est/simpleenroll` with the code. The enrollment service refuses any CSR whose key is not the attested key, and the device issuing CA signs with its HSM-held key a one-year certificate whose names come from the registration — serial and `urn:enterprise-one:device:LAPTOP-0001` — with EKU `clientAuth`. The CA's issuance log records serial number, device and appraisal reference.
8. **Network admission (AF-08, C-32).** On `E1-Corp` the access point opens 802.1X; the supplicant validates the RADIUS server's certificate and name, then presents its device certificate in EAP-TLS, signing the handshake with the TPM key. RADIUS validates the chain to the device CA only, checks the CRL (fetched every 15 minutes), requires the EAP identity to equal the certificate's name, asks UEM for compliance and returns Access-Accept with the corporate VLAN. The accounting record names device, port and time.
9. **Use beyond the network.** At sign-in, C-01 receives the device's compliance from C-31 and the access proxy C-19 can require the device certificate; neither treats network admission as authorization (Section 31A.3.4).
10. **Renewal and retirement.** At two-thirds of the lifetime UEM renews through `simplereenroll` with the current certificate. When the laptop is retired or reported lost, UEM revokes the certificate, removes the EK registration and wipes the device; the next CRL makes RADIUS reject it, and the CAEP device-compliance event revokes sessions that relied on it (Chapter 40A).

**Failure branch — a stolen laptop and a cloned credential.** A laptop is stolen from a car. The thief cannot copy the device key: it is `fixedTPM`, so a disk image or memory dump yields nothing that authenticates elsewhere. On the laptop itself, the device would still pass EAP-TLS until revocation — device identity proves *which* device, not *who* holds it — so step 10's revocation is the control, and the user's passkey is still needed for every application. Suppose instead an insider tries to enroll a software key extracted from a lab machine under a registered serial: step 6 fails at "AK certified a different key" or step 7 at "CSR key is not the attested TPM-resident key", and the appraisal failure is logged against the serial. The case the design cannot catch by itself is a flaw in the TPM: TPM-Fail (Section 31A.10.3) showed that timing leakage could reveal a "non-exportable" key, so the inventory records TPM vendor and firmware, and a vulnerable firmware triggers revocation and re-enrollment even though no export was observed.

## 31A.6 Failure modes

### 31A.6.1 Operational failure modes

| Failure | Cause | Effect | Mitigation |
|---|---|---|---|
| Firmware update changes PCRs | New boot components measured | Healthy devices fail appraisal | Reference values published before rollout; event-log appraisal instead of single golden PCRs |
| TPM cleared or replaced | Repair, owner clear | Device key lost; device cannot authenticate | Re-enrollment workflow; UEM records EK changes |
| CRL stale at RADIUS | CRL fetch failed | Revoked devices admitted, or all rejected under hard-fail | CRL monitoring; fail-closed with a remediation network |
| Certificate expiry across the fleet | Renewal not automated | Mass Wi-Fi outage | EST re-enrollment at 2/3 lifetime; expiry dashboards |
| Supplicant misconfiguration | Server validation disabled or wrong CA | Credentials exposed to rogue access points | UEM-managed supplicant profiles pinning the server CA and name |
| Clock skew on new devices | No time before network access | Certificates "not yet valid" | Backdated `notBefore`; time from a trusted source at first boot |

*Table 31A.3 — Operational failure modes of device identity.*

### 31A.6.2 Common mistakes

- Issuing "device" certificates whose keys are software files, or exporting keys during imaging.
- Treating a device's self-reported compliance as attestation.
- Accepting quotes without nonces, or appraising PCRs without reference values.
- Using user certificates for network access, so that a user's laptop and home PC are indistinguishable.
- Supplicants that do not validate the RADIUS server certificate.
- Parsing differences between components: in Lab 36, tpm2-openssl 1.2.0 produced CSRs whose `ecdsa-with-SHA256` AlgorithmIdentifier carries explicit NULL parameters, which RFC 5758 §3.2 says must be omitted ("the encoding MUST omit the parameters field"); Python's `cryptography` rejects such CSRs while OpenSSL accepts them (observed 2026-11-23). Enrollment services must test with the CSRs their real clients produce.

## 31A.7 Trade-offs

### 31A.7.1 Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| Key protection | Software · TPM / secure enclave · smart card | TPM for managed PCs; platform keystore (StrongBox, Secure Enclave) for mobiles | Platform-specific enrollment paths |
| Enrollment protocol | EST · SCEP · vendor API · ACME (device attestation drafts) | EST where supported; SCEP only with single-use, device-bound challenges | SCEP weaker; EST support varies |
| Attestation depth | Key residency only · plus boot state · plus runtime posture | Residency for all devices; boot state for privileged workstations | Reference value management |
| Network access method | EAP-TLS · PEAP with passwords · MAC authentication bypass | EAP-TLS for managed devices; MAC bypass only for constrained IoT on isolated segments | PKI and supplicant management |
| Certificate lifetime | Months · one year · multi-year | One year with EST renewal and CRL hard-fail | Renewal reliability |

*Table 31A.4 — Device identity decisions.*

### 31A.7.2 Comparison with alternatives

Pre-shared Wi-Fi keys are simple and indistinguishable across devices; PEAP-MSCHAPv2 relies on passwords and is open to credential capture when supplicants are misconfigured; MAC authentication bypass identifies nothing but a spoofable address. Agent-based posture checks without hardware keys report state but cannot prove the reporter is the device. TPM-backed certificates with attestation cost PKI and UEM integration and give the only uncopyable device identity in common enterprise use.

### 31A.7.3 When not to use it

- **802.1X admission as authorization.** Network admission decides which segment a device reaches; it does not decide whether a user may open a payment record, and an admitted device can be carrying an attacker (Section 31A.3.4). Use it to shrink exposure; decide access per request at the identity-aware proxy or application with user authentication and fresh posture (Chapters 39 and 40).
- **EAP-TLS with managed certificates for unmanaged and guest devices.** Bring-your-own and visitor devices cannot be enrolled with attested keys without becoming managed. Put them on an isolated guest network and give them access to corporate applications only through the identity-aware proxy with phishing-resistant user authentication.
- **Boot-state attestation for the whole fleet.** Golden PCR values break with every firmware and boot-loader update and produce failures that train operators to ignore them. Require key-residency attestation for every device, and boot-state appraisal (preferably event-log based) only where the risk justifies the reference-value work — privileged access workstations.
- **TPM-based identity for constrained IoT.** Cameras and badge readers often have no TPM and no supplicant worth trusting. Use a manufacturer IDevID with EST where it exists; otherwise MAC authentication bypass on an isolated segment with tight egress rules, and treat the device as unidentified (Section 31A.10.4).
- **SCEP with a shared, reusable challenge password.** A static challenge is a bearer secret for the whole fleet. Use EST; where only SCEP is supported, issue a single-use, device-bound challenge per enrollment.
- **A device certificate as user authentication, or posture as the only signal.** The device is not the person: a stolen, unlocked laptop authenticates perfectly as itself. Combine device identity with user authentication on every request; posture qualifies a user's access, it does not replace it.

## 31A.8 Production reality

### 31A.8.1 Architecture at Enterprise One

- **Devices:** ~17,000 managed devices; TPM-backed device certificates for Windows and Linux laptops; platform-keystore certificates for mobiles; all from the device issuing CA (C-25), whose key is in the HSM (C-26, TB-9).
- **Enrollment:** UEM (C-31) registers devices with EK data from procurement and enrolls certificates over EST with key-residency attestation; boot-state attestation for privileged access workstations (TB-8).
- **Network:** RADIUS (C-32) with EAP-TLS for corporate Wi-Fi and wired ports; CRLs fetched every 15 minutes with hard-fail into a remediation VLAN; IoT on isolated segments (TB-6).
- **Posture:** compliance signals from UEM to the workforce IdP (C-01) and the identity-aware proxy (C-19); CAEP device-compliance events (Chapter 40A).

### 31A.8.2 Operations, monitoring and performance

Monitor enrollment success and failure reasons (appraisal failures by type are a security signal — a spike in "PCR 7 mismatch" may be a firmware rollout or an attack), certificate expiry across the fleet, CRL freshness at each RADIUS server, EAP-TLS reject reasons, and devices authenticating from unexpected sites. EAP-TLS adds a TLS handshake per association; fast roaming mechanisms — PMK caching and IEEE 802.11r-2008 fast BSS transition — let a device move between access points without repeating the full 802.1X/EAP exchange.

## 31A.9 Security

| Category | Content |
|---|---|
| Assets | Device keys and certificates; EK registrations; reference values; device CA key; RADIUS policy |
| Threat actors | Attackers with a stolen or cloned device; insiders enrolling unmanaged devices; rogue access point operators; firmware-level attackers |
| Entry points | Enrollment endpoints; supplicant configuration; network ports; firmware update channels |
| Trust boundaries | TB-6 (on-premises networks), TB-9 (device CA key), device ↔ verifier |
| Attack scenarios | Key export or software key passed as hardware (Spoofing); replayed or forged evidence (Spoofing); unregistered device enrollment (Elevation); rogue RADIUS server harvesting credentials (Information disclosure); TPM side channels recovering keys (Information disclosure — Section 31A.10.3) |
| Preventive controls | TPM-resident keys with certification; EK registration; nonces; reference values; single-use enrollment codes; supplicant server pinning; patched TPM firmware |
| Detective controls | Appraisal failure monitoring; duplicate device identities; EAP rejects; devices seen at two sites simultaneously (Chapter 53) |
| Recovery | Revoke device certificate; remove EK registration; re-enroll after repair; firmware patch campaigns (Chapter 56) |

*Table 31A.5 — Device identity threat model.*

## 31A.10 Practice

### 31A.10.1 Practical implementation: Lab 36

Lab 36 (`labs/lab-36-device-identity/`) uses swtpm 0.7.3, tpm2-tools 5.6 and tpm2-openssl 1.2.0 to create an EK, a restricted AK and a non-exportable device key; performs credential activation, a PCR quote over a nonce and TPM2_Certify; creates a CSR inside the TPM; and enrolls it through an EST-shaped HTTPS service that appraises the evidence first. A second test class runs EAP-TLS with real FreeRADIUS 3.2.5 and `eapol_test`. 12 tests. Simplifications: the EK certificate chain is not validated (the EK is pre-registered); the attestation endpoint is a teaching design outside RFC 7030; and the EAP-TLS supplicant uses a software-held device key. Run `sudo make tools` once, then `make test`.

### 31A.10.2 Exercises

1. Add EK certificate validation: create an EK certificate with swtpm's local CA, and make the verifier validate it against a "manufacturer" root before accepting a registration.
2. Replace the single golden PCR 7 value with appraisal of the TPM event log against a list of approved Secure Boot database entries.
3. Implement `/.well-known/est/simplereenroll` authenticated by the existing device certificate over TLS client authentication.
4. Add a RADIUS reply attribute assigning a VLAN by device class, and a test that a device with stale compliance gets the remediation VLAN.
5. Express Lab 36's attestation result as an EAT (RFC 9711) JWT signed by the verifier, and make the enrollment service consume the result rather than the evidence (passport model).

### 31A.10.3 Investigation

In 2019 researchers disclosed TPM-Fail (CVE-2019-11090 for Intel firmware TPM, CVE-2019-16863 for STMicroelectronics TPMs; USENIX Security 2020): timing variation in ECDSA signature generation leaked enough information about nonces for lattice techniques to recover private keys, including — in a demonstrated attack — a VPN server's authentication key over the network. Analyse: which TPM property the attack violated (non-exportability holds only if signing does not leak the key); why the EK, AK and device key are affected differently; how a fleet operator would find affected devices (TPM vendor and firmware in the inventory, attestation of firmware versions); what re-enrollment is required after a firmware fix and why the old certificates must be revoked even though no key was exported; and why constant-time implementations and certification programmes are part of the hardware root of trust.

### 31A.10.4 Architecture challenge

Enterprise One will deploy 3,000 branch IoT devices (cameras, badge readers) without TPMs, some with manufacturer IDevIDs and some with none. Design their identity and network access: enrollment for devices with IDevIDs (an 802.1AR-based EST bootstrap), what to do for devices without any hardware identity, network segmentation and MAC authentication bypass limits, certificate lifetimes, monitoring for cloned identities, and the decommissioning process.

### 31A.10.5 Review questions

1. What is the difference between an IDevID and an LDevID?
2. What does credential activation prove, and why is it needed before trusting an AK?
3. Why must a quote include a verifier-chosen nonce?
4. Name the RATS roles and the difference between evidence and an attestation result.
5. How does EST initial enrollment authenticate the client, and how did Lab 36 bind it to attestation?
6. Why must an 802.1X supplicant validate the RADIUS server's certificate?

## Key takeaways

- A device identity is only as strong as its key's residency; prove residency before issuing.
- Separate attester, verifier and relying party; consume attestation results, not raw claims.
- Freshness (nonces, short-lived results) is part of every attestation.
- EST with attestation-bound enrollment issues device certificates whose names come from registration.
- 802.1X with EAP-TLS keeps unknown devices off the network; applications still decide access on every request.

## Further reading

- IETF RFC 9334 — the RATS architecture's roles, models and security considerations.
- Trusted Computing Group, *TPM 2.0 Library* (Part 1: Architecture) — credential protection and attestation.
- IEEE 802.1AR-2018 — device identity concepts for network equipment.
- Moghimi et al., *TPM-FAIL: TPM meets Timing and Lattice Attacks*, USENIX Security 2020.

## Official references

- IETF RFC 9334, *Remote ATtestation procedureS (RATS) Architecture*, Informational, January 2023 [RFC9334].
- IETF RFC 9711, *The Entity Attestation Token (EAT)*, Proposed Standard, April 2025 [RFC9711].
- IETF RFC 7030, *Enrollment over Secure Transport*, Proposed Standard, October 2013 [RFC7030].
- IETF RFC 8894, *Simple Certificate Enrolment Protocol*, Informational, September 2020 [RFC8894].
- IETF RFC 5216, *The EAP-TLS Authentication Protocol*, Proposed Standard, March 2008 [RFC5216].
- IETF RFC 9190, *EAP-TLS 1.3: Using the Extensible Authentication Protocol with TLS 1.3*, Proposed Standard, February 2022 [RFC9190].
- IEEE 802.1X-2020, *Port-Based Network Access Control* [IEEE-802.1X-2020].
- IEEE 802.1AR-2018, *Secure Device Identity* [IEEE-802.1AR-2018].
- Trusted Computing Group, *TPM 2.0 Library*, Version 185, March 2026 [TCG-TPM2-LIB].
- IETF RFC 5758, *Internet X.509 PKI: Additional Algorithms and Identifiers for DSA and ECDSA*, Proposed Standard, January 2010 [RFC5758].
