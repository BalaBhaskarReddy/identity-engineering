# LOCAL VALIDATION — checks for the author's machine

**Status:** ACTIVE · **Version:** 0.1.0 · **Date:** 2026-11-24 · **For:** the author's workstation (WSL2 Ubuntu with Docker on Windows; project at `/mnt/d/Books/identity-engineering`)

Everything below could not be done in the authoring sandbox (no container daemon, no Kubernetes, `releases.hashicorp.com` and GitHub release downloads blocked, no sign-in to paywalled or account-gated sources). Each item comes from a record in the project: a recorded deviation in `labs/LAB_STRATEGY.md` ("Recorded deviations"), a lab README, a skipped test, `RESUME_NOTES.md` "Pending items", a review disposition or a ◐ row in `RESEARCH_REGISTER.md`.

**Priorities.** **P1** — blocks a claim the book makes (a listing or configuration never run against the real tool, or a cited text not read in the primary source). **P2** — confirms that a recorded deviation is reasonable (the lab models a real product that can run locally). **P3** — nice to have.

**"Needs tooling — we can build it together."** Some checks need files that do not exist yet in the repository (a Kind cluster configuration, a Compose file for a product, a test harness pointed at a real server). Those items say so. Nothing for them was built in this run; no make target is listed that does not exist in the lab's Makefile.

**Make targets that exist** (checked 2026-11-24): every lab has `test` and `clean` except Lab 01, which has `init up up-local fetch-local validate test token down down-local clean-local clean`; `tools` exists in Labs 11–30, 32–36, 39–45, 47, 49, 51; `validate` exists in Labs 01, 22 and 42; `opa-test` in 11, 13, 16, 27, 28, 29; `fga-test` in 12, 51; `fixtures` in 44; `pki` in 41; `python`, `java`, `sizes`, `all` in 37.

**Baseline in the sandbox (2026-11-24, re-run in a clean Python 3.12.3 venv via `make -C labs test`):** all 51 labs — 631 tests, all pass; 2 skipped, both for a missing `terraform` binary (Lab 22 `test_terraform_fmt_and_validate_if_available`; Lab 42 `test_terraform_validate`).

---

## Summary

| ID | Priority | Chapter / lab | Title | Needs tooling |
|---|---|---|---|---|
| LV-00 | done | all / all labs | Full rerun of every lab — **passed on the author's machine 2026-11-24** (51/51, 631 tests, 3 expected skips) | — |
| LV-01 | done | 4 / Lab 01 | Docker Compose path — **validated by the author 2026-11-23** | — |
| LV-02 | done | 33 / Lab 22 | `terraform fmt` and `terraform validate` for Listing 33.1 — **passed on the author's machine 2026-11-24** (aws 6.74.0) | — |
| LV-03 | done | 58, 59 / Lab 42 | `terraform validate` for Listing 58.1 and the reference Terraform — **passed on the author's machine 2026-11-24** (aws 6.74.0, google 8.12.0, azurerm 5.15.0) | — |
| LV-04 | done | 59 / Lab 42 | ValidatingAdmissionPolicy (Listing 59.2) on a real API server — **passed 2026-11-24** on Kubernetes v1.37.0 (6/6) | done |
| LV-05 | done | 59 / Lab 42 | Structured authentication configuration (Listing 59.1) on a real API server — **passed 2026-11-24** on Kubernetes v1.37.0 (9/9) after the `dyn()` fix | done |
| LV-06 | done | 36 / Lab 24 | Istio PeerAuthentication (Listing 36.1) applied to Istio 1.32 — **behaviour confirmed 2026-11-24** (Istio 1.32.0, Kubernetes v1.37.0); script's sidecar check fixed, clean re-run optional | done |
| LV-07 | P1 — parked 2026-11-24 (sheet ready) | 55, 61 / — | SOC 2 Trust Services Criteria text (register C55-06) | No (sign-in) |
| LV-08 | P2 — parked 2026-11-24 (sheet ready) | 3, 41, 55, 61 / — | PCI DSS v4.0.1 requirement numbers against the official PDF | No (licence acceptance) |
| LV-09 | done | 60A / Lab 41 | Real TLS 1.3 handshake with X25519MLKEM768 — **passed 2026-11-24** (OpenSSL 3.5.9, 3/3) | — |
| LV-10 | P2 | 32, 33, 52 / Labs 21, 23, 33 | SPIRE server and agent binaries instead of the teaching model | **Yes** |
| LV-11 | P2 | 36, 39, 59 / Labs 24, 30, 42 | Generated mesh policies and Lab 42 CRD manifests on a Kind cluster with Istio, SPIRE, ESO, cert-manager | **Yes** |
| LV-12 | P2 | 24, 48 / Labs 12, 51 | OpenFGA server instead of `fga model test` only | **Yes** |
| LV-13 | P2 | 45 / Lab 16 | Envoy with `ext_authz` in front of the real OPA policy | **Yes** |
| LV-14 | P2 | 39 / Lab 26 | Envoy or oauth2-proxy with Lab 01's Keycloak instead of the Python proxy | **Yes** |
| LV-15 | P2 | 34 / Lab 17 | Client credentials against a Keycloak realm (Lab 01) | **Yes** |
| LV-16 | P2 | 17 / Lab 08 | Keycloak identity brokering with two upstream IdPs | **Yes** |
| LV-17 | P3 | 53, 55 / Labs 44, 35 | OTLP to a collector and an OpenSearch index; ITDR rules as SIEM queries | **Yes** |
| LV-18 | P3 | 56 / Lab 45 | Key-compromise timeline against Keycloak, Lab 06's RP and Lab 39's receiver | **Yes** |
| LV-19 | P3 | 18, 44, 54 / Labs 49, 43 | Samba AD domain controller; spray and roasting on an isolated network | **Yes** |
| LV-20 | P3 | 31, 35, 43 / Labs 19, 20, 25, 47 | step-ca, cert-manager, OpenBao and an SSH session gateway | **Yes** |
| LV-21 | P3 | 31A / Lab 36 | EK certificate chain and a TPM-backed EAP-TLS supplicant | **Yes** |
| LV-22 | P3 | 40A / Lab 39 | Interoperability with a vendor SSF transmitter | **Yes** (and a vendor tenant) |
| LV-23 | P3 | 50, 52A / Labs 32, 40 | EUDI reference stack (HAIP) and a deployed MCP gateway | **Yes** |
| LV-24 | P3 | 6–17, 22, 46 / Labs 02–10, 31, 38, 48, 50 | Java, Spring and Go variants named in the lab plan | **Yes** |
| LV-25 | P3 | 4 / Lab 01 | Lab 01 over TLS on the shared base stack | **Yes** |
| LV-26 | P3 | 4 / Lab 01 | Record Docker Engine and Compose versions in the Lab 01 README | No |
| LV-27 | P3 | 61 / — | DPDP Rules, 2025 Gazette notification date (register RV12-03) | No |

Counts: LV-00 plus 27 items — 1 done, **6 P1**, **9 P2**, **11 P3**.

---

## LV-00 — Full rerun of every lab (DONE 2026-11-24)

- **What and why.** Gate 10 asks that labs run end to end from a clean environment. Your first run (2026-11-24) stopped at `make tools` in 35 labs because Ubuntu 24.04 refuses system-wide `pip install` (PEP 668), and Labs 02, 07, 37, 38 had no install step at all. The labs now use one virtual environment outside the repository (`~/.venvs/identity-engineering`), created from the pinned `labs/requirements.txt`. The same procedure was rehearsed in a clean Python 3.12.3 environment with an empty home directory; it also exposed and fixed a Lab 23 bug that only shows on Python 3.12. The second run (non-root user under WSL) failed Labs 21, 36 and 49; all three were reproduced in the sandbox as a non-root user (and, for Lab 49, with WSL's host-name layout) and fixed.
- **Prerequisites.** Python 3.12 or later with venv support (`sudo apt-get install -y python3-venv` on Ubuntu); `curl`; network access to github.com (OPA, OpenFGA CLI) and PyPI. The apt packages for Labs 36 and 49 (`swtpm swtpm-tools tpm2-tools tpm2-openssl freeradius eapoltest slapd ldap-utils`) — already installed on your machine. Optional: Terraform (LV-02) to run the two skipped tests.
- **One-time permission for Lab 36.** FreeRADIUS's distribution configuration (`/etc/freeradius/3.0`) is readable only by root and the `freerad` group; Lab 36 copies it. Join the group once: `sudo usermod -aG freerad $USER`, then **close the terminal and open a new WSL shell** before running the labs (or run `wsl --shutdown` from Windows and reopen). Group membership only applies to new logins, and under WSL a new terminal tab is not a new login — use `wsl --shutdown` (or `wsl --terminate <distro>`) from Windows; in the same shell you can instead run `sg freerad -c 'make -C labs test'`. Check with `id -nG | grep -w freerad`. Without it, Lab 36's four EAP-TLS tests are skipped with that instruction as the reason.
- **Commands** (from `/mnt/d/Books/identity-engineering`):

  ```sh
  make -C labs setup     # once: creates ~/.venvs/identity-engineering, installs requirements.txt, fetches OPA and fga
  make -C labs test      # every lab: make tools (if present) + make test, one summary line per lab
  make -C labs lab LAB=lab-23-service-to-service   # rerun a single lab
  (source ~/.venvs/identity-engineering/bin/activate && make -C labs/lab-21-spire test-other-uid)   # Lab 21's root-only check, via sudo
  ```

  Full per-lab logs go to `~/ie-labs-logs/<date>/<lab>.log`, so a failure can be diagnosed from the log rather than from a filtered summary.
- **Pass.** The last lines read `labs passed: 51, labs failed: 0, Python tests run: 631, skipped: 3` as a normal user: Labs 22 and 42 without Terraform, and Lab 21's other-UID attestation check, which needs root and is run separately by `make test-other-uid` (pass: `Ran 1 test ... OK`). With Terraform installed, 1 skipped. If Lab 36 shows `skipped=4`, the freerad group step has not taken effect in that shell. OPA and OpenFGA model tests run inside `make test` of Labs 11–16, 28 and 51 and are not counted in the 631.
- **Record.** `PROGRESS.md` §2 totals line and a §4 changelog entry (date, machine, Python version, counts); paste the summary lines back (see the end of this file).

> **Before any item below:** activate the labs' environment in your shell — `source ~/.venvs/identity-engineering/bin/activate` — so `python3` and `pip` in the lab Makefiles are the venv's. (`make -C labs ...` does this for you; running `make` inside a lab directory does not.)

## LV-01 — Lab 01 Docker Compose path (DONE)

- **Done 2026-11-23 by the author** (WSL2, Docker): `make validate` 15/15, `make test` 13/13; Chapter 4 COMPLETE v0.4.1 (`PROGRESS.md` §4, `RESUME_NOTES.md` "Pending items"). Nothing to do; see LV-26 for the optional version record.

---

## P1 — blocks a claim the book makes

### LV-02 — Lab 22: `terraform fmt` and `terraform validate` (Chapter 33, Listing 33.1)

- **What and why.** Listing 33.1 (EKS Pod Identity association) is captioned "parsed and checked by Lab 22, not applied". The Terraform was parsed with python-hcl2 because the `terraform` binary could not be downloaded (`LAB_STRATEGY` deviation row 22; skipped test `test_terraform_fmt_and_validate_if_available`).
- **Prerequisites.** Terraform ≥ 1.16.0 (`terraform/good/versions.tf` `required_version`), network access to registry.terraform.io for `hashicorp/aws ~> 6.0`. No AWS credentials are needed for `validate`.
- **Commands** (from `labs/lab-22-eks-workload-identity`):

  ```sh
  terraform version
  make validate
  make test
  make clean
  ```

- **Pass.** `make validate` ends with `Success! The configuration is valid.` and `terraform fmt -check` prints nothing; `make test` ends `OK` with no `skipped`.
- **Record.** Lab 22 README status line; `LAB_STRATEGY.md` deviation row 22 (closure column: "validate done <date>, Terraform <version>"); `chapters/part-05-machine-identity/ch33-review.md` (new dated line). `terraform plan` in a sandbox account stays open (needs AWS).

### LV-03 — Lab 42: `terraform validate` (Chapters 58 and 59, Listing 58.1) — DONE 2026-11-24

- **What and why.** Listing 58.1 (Google Workload Identity Federation and an Entra federated identity credential) and the EKS identity Terraform were checked against provider documentation only (register C58-05, RV10 rows; `LAB_STRATEGY` row 42; skipped test `test_terraform_validate`). The 2026-11-24 review changed an azurerm argument (`user_assigned_identity_id`) from documentation; only `terraform validate` with the real providers confirms it.
- **Prerequisites.** Terraform ≥ 1.9.0 (`terraform/reference/versions.tf`); network access to registry.terraform.io for `hashicorp/aws ~> 6.0`, `hashicorp/google ~> 8.0`, `hashicorp/azurerm ~> 5.0`. No cloud credentials.
- **Commands** (from `labs/lab-42-cloud-native-reference`):

  ```sh
  make validate
  make test
  make clean
  ```

- **Pass.** `Success! The configuration is valid.`, no `fmt` diff; `make test` ends `OK` with 13 tests and no `skipped`. If validation reports an unsupported argument, paste the message: it decides a correction to Listing 58.1.
- **Record.** Lab 42 README; `LAB_STRATEGY.md` row 42; register row C58-05 (append "terraform validate <date>"); `chapters/part-11-enterprise-implementation/ch58-review.md`.

### LV-04 — Lab 42: the admission policy on a real API server (Chapter 59, Listing 59.2) — DONE 2026-11-24

- **What and why.** Listing 59.2 (ValidatingAdmissionPolicy with CEL) was evaluated with cel-python in the lab, never by a Kubernetes API server.
- **Tooling (built 2026-11-24, not yet run on a real cluster).** `make kind-admission` → `kind/lv04-admission.sh`: creates a throwaway kind cluster, applies `k8s/admission-policy.yaml` unchanged, and submits five pods with `--dry-run=server` (admission runs; nothing is pulled or scheduled): default service account, token automount left on, image by tag (each must be refused with its own rule's message), a compliant pod (admitted), and a violating pod in an unbound namespace (admitted — binding scope).
- **Prerequisites.** Docker, `kind`, `kubectl`; node image Kubernetes ≥ 1.30 (`KIND_NODE_IMAGE=kindest/node:v1.xx.y` to override).
- **Command** (from `labs/lab-42-cloud-native-reference`): `make kind-admission` (`KEEP=1` keeps the cluster).
- **Pass.** `LV-04 admission policy (Listing 59.2): 6 passed, 0 failed`.
- **Record.** Lab 42 README ("Validated on a real API server", Kubernetes version printed at the end); `ch59-review.md`.

### LV-05 — Lab 42: structured authentication configuration (Chapter 59, Listing 59.1) — DONE 2026-11-24

- **What and why.** Listing 59.1 (`apiserver.config.k8s.io/v1` AuthenticationConfiguration, including the `claims.email_verified` rule) has never been loaded by a kube-apiserver.
- **Tooling (built 2026-11-24, not yet run on a real cluster).** `make kind-authn` → `kind/lv05-authn.sh` with `kind/authn_fixture.py` and `kind/issuer.py`:
  1. generates a lab CA, an issuer TLS certificate and one ES256 key per issuer into `~/.cache/identity-engineering/kind-authn/` (Linux side, outside the book: bind-mounting a `/mnt/d` path into Docker broke the first run's working directory), plus discovery documents and JWKS for **both** issuers in the listing;
  2. starts a test issuer container (`python:3.12-slim`, name `ie-issuer`) on the kind Docker network;
  3. gives the API server the listing via `--authentication-config` — the generated file is Listing 59.1 with only `issuer.discoveryURL` and `issuer.certificateAuthority` added (documented fields; the discovery document's `issuer` equals `issuer.url`), by patching the control-plane static pod manifest;
  4. presents minted tokens to `kubectl auth whoami` with no client certificate: `ok` → `oidc:ana@enterprise-one.example` in `oidc:k8s-readers`; `unverified`, `aal2`, `long-lived`, `wrong-aud` → Unauthorized; CI `ci-ok` → `ci:repo:…:environment:production` in `ci:deployers`; `ci-other` → Unauthorized. Each refused token differs from the accepted one in exactly one claim.
  Rehearsed in the sandbox without Docker: issuer served discovery and JWKS over TLS (strict verification); all seven tokens verified against the served keys; Lab 42's own CEL evaluator gives the same accept/refuse outcome for all seven; the manifest patch is idempotent and refuses to combine with `--oidc-*` flags. If the API server rejects the configuration, the script prints its log tail — that is the finding LV-05 exists to surface.
- **Prerequisites.** Docker, `kind`, `kubectl`; node image Kubernetes ≥ 1.34 (`WAIT_SECONDS` raises the 240 s restart wait; on failure the cluster is kept for inspection); the labs venv active (`source ~/.venvs/identity-engineering/bin/activate`).
- **Command** (from `labs/lab-42-cloud-native-reference`): `make kind-authn`.
- **Pass.** `LV-05 structured authentication (Listing 59.1): 9 passed, 0 failed` (8 if the node image has no `curl` for the reachability probe).
- **Record.** Lab 42 README; `LAB_STRATEGY.md` row 42; `ch59-review.md`.

### LV-06 — Lab 24: Listing 36.1 on Istio 1.32 (Chapter 36) — DONE 2026-11-24 (behaviour)

- **What and why.** Listing 36.1 (mesh-wide STRICT PeerAuthentication) was checked by Lab 24's teaching model of Istio's semantics, never applied to Istio.
- **Tooling (built 2026-11-24, not yet run on a real cluster).** `make kind-mesh` → `kind/lv06-mesh.sh` and `kind/workloads.yaml`: downloads istioctl `ISTIO_VERSION` (default 1.32.0; Istio 1.32, released 9 Nov 2026, supports Kubernetes 1.33–1.37) from GitHub releases into `.generated/bin`, installs Istio (minimal profile) into a kind cluster, deploys a web server and a client in a meshed namespace and a client in a plain namespace (`nginx:stable`, `curlimages/curl:latest`), measures plain → mesh before and after applying `manifests/good/peer-authentication.yaml` unchanged.
- **Prerequisites.** Docker, `kind`, `kubectl`, `curl`, `tar`; node image Kubernetes 1.33–1.37 (the script warns outside that range).
- **Command** (from `labs/lab-24-istio-mtls`): `make kind-mesh`.
- **Pass.** `LV-06 mesh-wide STRICT mTLS (Listing 36.1): 7 passed, 0 failed` — notably "plain -> mesh (plaintext accepted while PERMISSIVE): 200" before, and "plain -> mesh refused" after, with mesh → mesh still 200.
- **Record.** Lab 24 README; `LAB_STRATEGY.md` row 24; `chapters/part-05-machine-identity/ch36-review.md`.

### LV-07 — SOC 2 Trust Services Criteria text (Chapters 55 and 61; register C55-06)

- **What and why.** Table 55.3 and Tables 61.4–61.5 cite CC6.1–CC6.3, CC7.2 and CC7.3. Their wording came from secondary renderings; the AICPA text needs a (free) account sign-in (register C55-06, RV10-13: ◐ accepted with note).
- **Prerequisites.** An AICPA & CIMA account; the document "2017 Trust Services Criteria for Security, Availability, Processing Integrity, Confidentiality, and Privacy (With Revised Points of Focus — 2022)".
- **Steps.** Use `LOCAL_VALIDATION-LV07-LV08-sheet.md` (generated by `tools/compliance_sheet.py`: every SOC 2 citation in the chapters — 7 IDs, with location and the book's wording) and tick E/M/W against the official text. If you cannot download the AICPA document, a copy held by your compliance team or SOC 2 auditor serves equally.
- **Pass.** Each paraphrase matches the criterion's meaning; note any criterion number that should change.
- **Record.** Register rows C55-06 and RV10-13 (marker ◐ → ✔ with date), `ch55-review.md`, `ch61-review.md`.

---

## P2 — confirms that a recorded deviation is reasonable

### LV-08 — PCI DSS v4.0.1 requirement numbers (Chapters 3, 41, 55, 61)

- **What and why.** Requirement numbers and wording (7.2.2, 7.2.4, 7.2.5.1, 8.2.4–8.2.6, 8.4.1–8.4.2, 8.6.1–8.6.3, 10.2.1.x, 10.7.2) were taken from consistent secondary sources because the PCI SSC document library requires accepting a licence (register C3-10 ◐, C41-02, C55-01).
- **Prerequisites.** PCI DSS v4.0.1 PDF from the PCI SSC document library.
- **Steps.** Use `LOCAL_VALIDATION-LV07-LV08-sheet.md` (PCI DSS section: every requirement number the chapters cite — 30 IDs across Chapters 3, 10, 41–43, 53, 55 and 61, including 7.2.2 and 8.6.1–8.6.3 from Table 61.5) and tick E/M/W. If the PCI SSC library is not reachable from your machine, your organisation's QSA or compliance team will hold v4.0.1.
- **Pass.** All numbers exist with the described meaning.
- **Record.** Register rows C3-10, C41-02, C55-01; `ch61-review.md`.

### LV-09 — Lab 41: a real hybrid TLS handshake (Chapter 60A) — DONE 2026-11-24

- **What and why.** Lab 41 models the RFC 10024 key share outside TLS because the sandbox's system OpenSSL is 3.0.13 (`LAB_STRATEGY` row 41, closure "`openssl s_client/s_server -groups X25519MLKEM768` with OpenSSL ≥ 3.5").
- **Tooling (built 2026-11-24).** `make tls-hybrid` → `docker/lv09-hybrid-tls.sh`: runs server and client inside a throwaway container with OpenSSL ≥ 3.5 (default `alpine:3.24`; Alpine 3.22+ packages OpenSSL 3.5.x; override `OPENSSL_IMAGE`). Three handshakes against a server restricted to X25519MLKEM768: **A** client restricted to X25519MLKEM768 (must complete, group reported); **B** client offering only x25519 (must fail); **C** client with OpenSSL's default groups (informational). The test key and certificate live only in the container's `/tmp`.
- **Prerequisites.** Docker; the container must reach the Alpine package mirror (`apk add openssl`). Progress is printed per step and every step has a timeout. On the author's WSL Docker, `apk` could not resolve the Alpine mirror (neither on the default bridge nor on a user-defined network) until a resolver was named: run with `DOCKER_RUN_ARGS='--dns 1.1.1.1'`.
- **Command** (from `labs/lab-41-pqc`): `make tls-hybrid`.
- **Pass.** `LV-09 hybrid TLS 1.3 handshake (Chapter 60A): 3 passed, 0 failed`; paste the printed A and C lines (wording varies by OpenSSL version).
- **Record.** Lab 41 README; `LAB_STRATEGY.md` row 41; `ch60a-review.md`.

### LV-10 — Labs 21, 23, 33: SPIRE binaries (Chapters 32, 30, 52)

- **What and why.** Lab 21 is a labelled teaching model (real Unix-socket Workload API, SO_PEERCRED attestation, SVIDs checked with py-spiffe); closure "Run with SPIRE 1.15/1.16 binaries (join_token + unix attestors), then on kind". Labs 23 and 33 inherit it.
- **Needs tooling — we can build it together.** SPIRE server and agent configuration files for a local trust domain, a registration script, and a test that fetches an SVID with py-spiffe from the real agent socket.
- **Prerequisites.** SPIRE 1.15 or 1.16 release binaries (GitHub releases), Python as for LV-00.
- **Pass (once built).** Real agent issues an X.509-SVID for the registered unix selector; Lab 21's validation tests pass against it; a process with another UID gets nothing.
- **Record.** Lab 21 README; `LAB_STRATEGY.md` rows 21, 23, 33.

### LV-11 — Labs 24, 30, 42: manifests on a cluster (Chapters 36, 39, 59)

- **What and why.** Lab 30's generated AuthorizationPolicy/NetworkPolicy and Lab 42's `k8s/spire-mesh.yaml`, `k8s/secrets-certs.yaml`, `k8s/workload.yaml` are checked by teaching evaluators only (`LAB_STRATEGY` rows 24, 30, 42: "Apply to Kubernetes ≥ 1.34 with SPIRE, Istio 1.32, ESO, cert-manager").
- **Needs tooling — we can build it together.** A Kind recipe installing the SPIRE controller manager, Istio 1.32, External Secrets Operator and cert-manager CRDs, then `kubectl apply --dry-run=server` for each manifest and a short behavioural test. Extends LV-06.
- **Pass (once built).** All manifests accepted by the API server with the CRDs installed; the generated mesh policy denies the call the teaching model denies.
- **Record.** Lab 24, 30 and 42 READMEs; `LAB_STRATEGY.md` rows 24, 30, 42.

### LV-12 — Labs 12 and 51: an OpenFGA server (Chapters 24, 48)

- **What and why.** The authorization models are tested with the real OpenFGA engine through `fga model test` (`make fga-test`), but consistency tokens are a labelled Python teaching model (`LAB_STRATEGY` rows 12, 51: "Run against an OpenFGA server when containers are available").
- **Needs tooling — we can build it together.** A Compose file for an OpenFGA server and a test that writes the lab's tuples and checks the same queries over the API.
- **Prerequisites.** Docker; OpenFGA CLI 0.9.0 (installed by `make tools`).
- **Pass (once built).** The server's answers equal the `fga model test` expectations.
- **Record.** Lab 12 and 51 READMEs; `LAB_STRATEGY.md` rows 12, 51.

### LV-13 — Lab 16: Envoy with `ext_authz` (Chapter 45)

- **What and why.** The gateway PEP is Python; the decision uses the real OPA 1.22.4 policy (`LAB_STRATEGY` row 16: "Envoy + ext_authz when binaries can be obtained").
- **Needs tooling — we can build it together.** An Envoy configuration with the `ext_authz` filter calling OPA (or OPA-Envoy), and a script replaying the lab's allow/deny cases.
- **Pass (once built).** The same 9 Rego decisions are enforced by Envoy.
- **Record.** Lab 16 README; `LAB_STRATEGY.md` row 16.

### LV-14 — Lab 26: Envoy or oauth2-proxy with Keycloak (Chapter 39)

- **What and why.** The identity-aware proxy is a Python teaching proxy that takes a bearer ID token instead of running the OIDC redirect flow (`LAB_STRATEGY` row 26).
- **Needs tooling — we can build it together.** A Compose file adding oauth2-proxy (or Envoy's OAuth2 filter) in front of a test app, using Lab 01's Keycloak realm.
- **Prerequisites.** Docker; Lab 01 running (`make init && make up` in Lab 01).
- **Pass (once built).** Unauthenticated requests are redirected to Keycloak; after sign-in the app receives identity headers; a disabled user is refused.
- **Record.** Lab 26 README; `LAB_STRATEGY.md` row 26.

### LV-15 — Lab 17: client credentials against Keycloak (Chapter 34)

- **What and why.** Lab 17 uses a Python teaching authorization server over HTTPS (`LAB_STRATEGY` row 17: "Repeat against a Keycloak client-credentials realm when containers are available"). Lab 01 already has a confidential client and `make token`.
- **Needs tooling — we can build it together.** A Lab 17 test mode that points its client at Lab 01's Keycloak token endpoint (Private Key JWT client authentication) and checks audience and lifetime.
- **Prerequisites.** Docker; Lab 01 running.
- **Pass (once built).** Tokens issued by Keycloak pass Lab 17's resource-server checks; a wrong audience is refused.
- **Record.** Lab 17 README; `LAB_STRATEGY.md` row 17.

### LV-16 — Lab 08: Keycloak identity brokering (Chapter 17)

- **What and why.** The broker's decisions are modelled in Python because Docker images could not be pulled (Lab 08 README, recorded deviation).
- **Needs tooling — we can build it together.** A Keycloak realm export with two upstream IdPs (one OIDC, one SAML) and home-realm discovery, plus a script that signs in through each.
- **Prerequisites.** Docker; Lab 01's Keycloak version (26.8.2).
- **Pass (once built).** Each upstream user lands in the broker with the mapped attributes; an unknown domain is refused.
- **Record.** Lab 08 README; `ch17-review.md`.

---

## P3 — nice to have

### LV-17 — Labs 44 and 35: collector, OpenSearch and SIEM queries (Chapters 53, 55)
- **What and why.** Lab 44 uses the real OpenTelemetry SDK with an in-memory exporter and a hash-chained evidence store instead of OpenSearch; Lab 35's rules are Python (`LAB_STRATEGY` rows 44, 35). **Needs tooling — we can build it together:** OTLP collector and OpenSearch in Compose, an index template, and the ITDR rules as queries. **Pass:** the synthetic Halyard fixtures (`make fixtures` in Lab 44) produce the same detections. **Record:** Lab 44 and 35 READMEs; `LAB_STRATEGY.md` rows 35, 44.

### LV-18 — Lab 45: key-compromise timeline against real components (Chapter 56)
- **What and why.** Issuer and relying parties are models on a simulated clock (`LAB_STRATEGY` row 45). **Needs tooling:** scripts driving Keycloak key rotation (Lab 01), Lab 06's RP and Lab 39's receiver. **Pass:** JWKS refetch and revocation timings within the chapter's stated bounds. **Record:** Lab 45 README; row 45.

### LV-19 — Labs 49 and 43: Samba AD (Chapters 18, 44, 54)
- **What and why.** Lab 49 runs a real OpenLDAP slapd but Kerberos is a teaching model; Lab 43's roasting and pass-the-hash are labelled models (`LAB_STRATEGY` rows 49, 43). **Needs tooling:** a Samba AD DC container on an isolated Docker network and the lab's checks pointed at it. **Pass:** Kerberoasting succeeds only against the weak service account; tiered ACLs hold. **Record:** Lab 49 and 43 READMEs; rows 43, 49.

### LV-20 — Labs 19, 20, 25, 47: step-ca, cert-manager, OpenBao, SSH gateway (Chapters 31, 35, 43)
- **What and why.** Python CA and TLS services, rotation logic and a teaching PAM vault stand in for step-ca, cert-manager/Vault/OpenBao/ESO and an SSH gateway (`LAB_STRATEGY` rows 19–20, 25, 47). **Needs tooling** (Compose or Kind recipes). **Pass:** the same issuance, rotation and check-out tests pass against the real products. **Record:** each lab README; the corresponding rows.

### LV-21 — Lab 36: EK certificate chain and TPM-backed supplicant (Chapter 31A)
- **What and why.** EK pre-registered without an EK certificate chain; EAP-TLS supplicant uses a software key because wpa_supplicant's TPM engine path failed (`LAB_STRATEGY` row 36). **Needs tooling:** swtpm with an EK certificate (or a hardware TPM under WSL2 if exposed) and a supplicant built with OpenSSL provider support. **Pass:** attestation validates the EK chain; EAP-TLS with the TPM-held key succeeds. **Record:** Lab 36 README; row 36.

### LV-22 — Lab 39: vendor SSF interoperability (Chapter 40A)
- **What and why.** Transmitter and receiver are Python (`LAB_STRATEGY` row 39: "Interoperability test against a vendor SSF transmitter"). **Needs tooling** and a vendor tenant that offers an SSF transmitter. **Pass:** the receiver accepts and verifies the vendor's SETs (CAEP `session-revoked`). **Record:** Lab 39 README; row 39.

### LV-23 — Labs 32 and 40: EUDI reference stack and a deployed MCP gateway (Chapters 50, 52A)
- **What and why.** In-process protocol shapes around the real `sd-jwt` library (row 32: "HAIP conformance when an EUDI reference stack can run"); MCP gateway checks as a library (row 40: "Deployed gateway proxy and an authorization server"). **Needs tooling.** **Pass:** issuance and presentation interoperate with the reference wallet; the gateway enforces the same checks as a proxy. **Record:** Lab 32 and 40 READMEs; rows 32, 40.

### LV-24 — Java, Spring and Go variants (Labs 02–10, 31, 38, 48, 50)
- **What and why.** The lab plan named Spring Security, Spring Authorization Server, java-webauthn-server or webauthn4j, Nimbus JOSE+JWT, Go RPs and a Spring BFF; each README records a Python-only deviation. (Lab 37's Java part already runs: `make java`.) **Needs tooling:** the Java lab track does not exist yet. **Pass:** each Java variant passes the same test vectors as the Python lab. **Record:** each lab README; `LAB_STRATEGY.md` rows 10, 48 and the plan table §8.

### LV-25 — Lab 01 over TLS (Chapter 4)
- **What and why.** Lab 01 runs over plain HTTP on loopback (`LAB_STRATEGY` row 01, Principle 4: "Move to the shared TLS base stack before publication"). **Needs tooling:** the shared TLS base stack (`labs/_base/`, LAB_STRATEGY §3.2) is not built. **Pass:** `make validate` 15/15 over HTTPS. **Record:** Lab 01 README; row 01.

### LV-26 — Record Docker and Compose versions for Lab 01 (Chapter 4)
- **What and why.** The Lab 01 README's software table lists "Docker Engine with Compose v2, or Podman — pin at build"; your 2026-11-23 run can fix the versions.
- **Commands:** `docker version --format '{{.Server.Version}}'` and `docker compose version`.
- **Pass:** two version strings. **Record:** Lab 01 README "Required software" table and status line.

### LV-27 — DPDP Rules, 2025 notification date (Chapter 61)
- **What and why.** Chapter 61 states "notified Nov 2025 (Gazette 13 Nov 2025 per legal commentary)"; the PIB backgrounder says 14 November and the Gazette itself was not fetched (register RV12-03, ◐ accepted with note).
- **Steps.** Search the e-Gazette of India (egazette.gov.in) for "Digital Personal Data Protection Rules, 2025" and note the G.S.R. number and date.
- **Pass:** the Gazette date. **Record:** register RV12-03 and catalogue row "India DPDP"; `ch61-review.md`.

---

## How to report back

For each item you run, paste one of:

- the `make test` summary lines (`Ran N tests …` and `OK` / `OK (skipped=…)` / `FAILED (…)`) — for LV-00, the whole log file from the loop is fine;
- the full terminal output of the commands (for `terraform validate`, `kubectl`, `openssl`), including any error text verbatim;
- for document checks (LV-07, LV-08, LV-27), the criterion or requirement numbers that differ from the book, with the page number.

Add the item ID, the date, and the tool versions printed. Do not paste secrets, tokens, generated keys or `.generated/` contents. I will update the lab READMEs, `LAB_STRATEGY.md`, the register rows and the review files from what you send.
