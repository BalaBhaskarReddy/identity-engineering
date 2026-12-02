# Identity Engineering — laboratories

Companion code for the book *Identity Engineering*. Repository: <https://github.com/BalaBhaskarReddy/identity-engineering>.
The book itself is published at <https://balabhaskarreddy.github.io/identity-engineering/>.

All passwords, keys, domains and account numbers in these labs are **illustrative**. Keys and certificates are generated
locally into each lab's `.generated/` folder (or `~/.cache/identity-engineering/`), are never committed, and must not be
reused anywhere else. Attack code is labelled *deliberately vulnerable — laboratory use only* and runs only against
objects the lab itself creates.

## Requirements

- Linux, or WSL2 on Windows, with `make` and Python 3.12 or later with `venv`.
- Optional, for the real-engine targets listed below: Docker, kind and kubectl; Terraform; `sudo` for the labs that
  install system packages (Labs 36 and 49).

## Running

```bash
make -C labs setup      # creates ~/.venvs/identity-engineering and installs labs/requirements.txt (pinned versions)
make -C labs test       # runs every lab; per-lab logs in ~/ie-labs-logs/<date>/
make -C labs lab LAB=lab-06-oidc-rp   # one lab
```

Each lab folder has its own README (objective, prerequisites, architecture, steps, expected results and the
differences between the lab and a production deployment) and its own `Makefile` (`make test`, and `make tools`
where the lab needs an external binary).

## Teaching models and real engines

The labs are written in Python so that every reader can run all of them on one workstation without cloud accounts.
Most are **teaching models**: they implement the protocol or control the chapter teaches, small enough to read, with
tests that show each attack refused for a stated reason. Where a production engine matters, a lab runs it:

| What runs for real | Labs and targets |
|---|---|
| Keycloak 26.8 (container or distribution) | Lab 01 (`make up`, `make test`) |
| Open Policy Agent (`opa test`, bundles) | Labs 11, 13, 16, 27, 28, 29 (`make tools`, `make opa-test`) |
| OpenFGA CLI (embedded engine) | Labs 12, 51 (`make tools`, `make fga-test`) |
| Cedar (through the cedarpy bindings) | Lab 14 |
| TLS 1.3 and mTLS (Python `ssl`, OpenSSL) and X.509 (pyca/cryptography) | Labs 19, 20, 23, 26, 36 |
| swtpm, tpm2-tools, FreeRADIUS and EAP-TLS | Lab 36 (`sudo make tools`) |
| OpenLDAP `slapd` | Lab 49 (`make tools`) |
| XML Signature (signxml), SD-JWT (sd-jwt), MCP SDK, OpenTelemetry SDK | Labs 07, 32, 40, 44 |
| Terraform `fmt` and `validate` (nothing is applied) | Labs 22 and 42 (`make validate`) |
| Kubernetes structured authentication and admission policy on kind | Lab 42 (`make kind-authn`, `make kind-admission`) |
| Istio 1.32 strict mTLS and authorization on kind | Lab 24 (`make kind-mesh`) |
| OpenSSL 3.5 hybrid X25519MLKEM768 TLS handshake in a container | Lab 41 (`make tls-hybrid`) |

The book's reference stack for applications is Java with Spring Security; the labs model the same decisions in Python.
SPIRE (Lab 21), Kerberos (Lab 49) and the Kubernetes API server's authenticator (Lab 42's default tests) are teaching
models; the kind targets above run the Kubernetes and Istio parts against real clusters.

## Book chapters and labs

The lab index of the book (Back matter → Lab index) maps every lab to its chapters, tests and Enterprise One elements.

## Licence

Everything in this repository, including the labs, is dedicated to the public domain under CC0 1.0 Universal (see `LICENSE`
at the repository root). The book and labs are AI generated: use them with caution.
