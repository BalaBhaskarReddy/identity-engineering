PLAN = {
 "file": "chapters/part-02-authentication/ch09-biometrics-and-hardware-backed-authentication.md",
 "ch": "9", "version": "0.2.0", "status": "TECHNICAL REVIEW",
 "front": ["9.1", "9.2"], "back": ["9.13", "9.14"],
 "parts": [
  ["9.3", "9.4"],
  ["NEW:found"],
  ["NEW:models"],
  ["9.5:intro", "9.5.1", "9.5.2", "9.5.3", "9.5.4", "9.5.5", "9.5.6"],
  ["9.5.7"],
  ["NEW:fail", "9.10"],
  ["NEW:trade"],
  ["9.6", "9.9"],
  ["9.7="],
  ["9.8", "9.11", "NEW:practice", "9.12"],
 ],
 "new": {
"found": """
### Before you read

- **Chapter 4A** — key pairs, signatures and certificates; attestation is a certificate chain.
- **Chapter 5** — what counts as a factor; a biometric is "something you are" but only as part of multi-factor.
- **Chapter 8** — passkeys; this chapter explains what protects the passkey's private key on the device.

### Key terms

| Term | Meaning |
|---|---|
| Template | Features extracted from enrolment samples; compared with a probe at each use |
| FMR / FNMR | False match and false non-match rates of the comparator |
| PAD | Presentation attack detection (liveness) |
| TEE / secure element | Isolated execution mode of the main processor / separate tamper-resistant chip |
| Key attestation | Hardware-signed statement that a key is hardware-resident and non-exportable |
""",
"models": """
### A biometric is a local gate, not a secret

Faces are public and fingerprints are left on glasses. What makes biometrics safe is where they are checked: on the device, inside a secure environment, unlocking a key that never leaves it.

**Rule:** never send biometric samples or templates to a server for routine authentication.

### One threshold, two errors — and attacks are a third axis

Raising the threshold trades false matches for false non-matches. Spoofs are neither; they are defeated by liveness and a secure sensor path.

**Rule:** judge a biometric system by FMR *and* spoof acceptance, never by FMR alone.

### Hardware changes theft into misuse

A copied key works anywhere for ever; a hardware key can only be misused on the device while the attacker controls it.

**Rule:** make keys non-exportable and bind every use to user verification.

### Trust what you can attest

Non-exportability is only useful to a server if it can be proven. Attestation records where a key lives; authorisation can then depend on it.

**Rule:** store each key's attested security level and let high-value actions require the stronger levels.
""",
"fail": """
### Operational failure modes

| Failure | Why it happens | Effect | Mitigation |
|---|---|---|---|
| Biometric lockout | Wet fingers, masks, injuries, ageing | Users fall back to PIN; frustration | Fallback PIN of adequate strength; re-enrolment |
| Demographic performance gaps | Training data imbalance | Some groups rejected more often | Require vendor demographic testing; monitor rejection rates |
| TPM or firmware vulnerability | Vendor flaw in key generation or isolation | Keys on affected models weak or extractable | Track advisories; identify models from stored attestation; force re-enrolment |
| Attestation root rotation or revocation | Vendor changes roots, revokes a batch | Enrolments fail or bad keys accepted | Scheduled root and status-list refresh |
| Device replacement | New phone, new laptop | Device-bound keys lost | Second credential; smooth re-enrolment path |
| StrongBox unavailable | Many devices only have a TEE | App fails if StrongBox is mandatory | Fallback to TEE with a recorded lower security level |
""",
"trade": """
### Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| Local gesture | Biometric · PIN · both | Biometric for convenience with PIN fallback; PIN-only security keys for administrators | Biometric hardware cost; inclusion |
| Key storage | TEE · secure element/StrongBox · TPM · security key | SE/TPM for payment approval; security keys for AAL3 | Device coverage; hardware cost |
| Require attestation | Yes · no | Yes for workforce and customer app keys that authorise payments; no for consumer passkeys | Root maintenance; privacy (model identification) |
| Android biometric class | Class 3 only · Class 2 allowed | Class 3 for anything that releases keys | Excludes some low-end devices |
| Central biometric storage | Never · only for proofing with template protection | Never for authentication | Central templates are a permanent breach liability |
""",
"practice": """
### Investigation

Find a published attack on a consumer biometric system (for example a research demonstration of fingerprint spoofing from a photograph, or a 2D face-unlock bypass). Classify it as a presentation or injection attack, identify which certification metric (FMR, SAR/IAPAR) would have predicted it, and state which architectural control in Section {{9.4.2}} would have contained it.

### Architecture challenge

Enterprise One's customer app must approve payments up to 100,000 EUR (illustrative) on phones ranging from flagships to five-year-old budget Android devices. Design the key-storage and biometric policy per device capability (StrongBox, TEE-only, no Class 3 biometrics), the attestation checks, the per-level payment limits, and the experience for customers whose devices qualify only for the lowest level.
""",
 },
}
