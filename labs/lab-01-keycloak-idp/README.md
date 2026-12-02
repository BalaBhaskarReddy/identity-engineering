# Lab 01 — Build an identity provider using Keycloak

**Chapter:** 4 · **Environment:** local (L) · **Status:** validated on 2026-11-13 with Keycloak 26.8.2 on OpenJDK 21 (distribution path): 15 live checks and 13 offline verifier tests pass, and `make down-local` stops the server. Revised after independent review (v0.2.0).

**Deviations from the lab strategy (recorded):** the container path (`make up`) has not been executed in the authoring environment (no container runtime), and this first lab runs over plain HTTP on the loopback interface, not TLS; the shared TLS base stack arrives in later labs. Both must be closed before the chapter is published.

All passwords, keys and domains in this lab are **illustrative**, generated locally by `make init`, and must not be reused anywhere else.

## 1. Objective

After this lab you can demonstrate, on a running identity provider, the separation of logical roles described in Chapter 4:

- two **separate identity planes** — a workforce realm and a customer realm — with different issuers and signing keys (AP-02);
- a **confidential client** that authenticates with an asymmetric key (`private_key_jwt`) and receives an **audience-restricted** access token for one API;
- a **public browser client** that must use the authorization code flow with PKCE and cannot use the password grant;
- a **resource-server-side token check** (algorithm bound to the key, signature, token type, issuer, audience, lifetime) and the attacks it stops — each asserted with the reason for rejection.

## 2. Prerequisites

- Chapters 2, 3 and 4 (roles, identity types, trust relationships).
- No earlier lab. This lab runs on its own; the shared base stack with TLS and `*.enterprise-one.test` names is introduced in later labs.

## 3. Architecture

```mermaid
flowchart LR
    subgraph KC["Keycloak 26.8.2 - lab IdP and authorization server"]
        WF["Realm e1-workforce<br/>issuer + signing keys (stands in for the workforce plane, C-01)"]
        CU["Realm e1-customers<br/>issuer + signing keys (customer plane, C-03)"]
    end
    RS["Reporting service<br/>confidential client, private_key_jwt"]
    HR["HR portal<br/>public client, code + PKCE"]
    MOB["Mobile app<br/>public client, code + PKCE"]
    V["Validator<br/>plays the reports API (resource server)"]
    RS -- "client credentials + signed client assertion" --> WF
    WF -- "access token, aud = reports API" --> RS
    RS -- "token" --> V
    V -. "JWKS" .-> WF
    HR -. "authorization code + PKCE" .-> WF
    MOB -. "authorization code + PKCE" .-> CU
```

## 4. Required software

| Software | Version | Notes |
|---|---|---|
| Keycloak | 26.8.2 | Downloaded by `make up-local`, or the container image |
| Java | 21 or later | Distribution path only |
| Python | 3.11 or later, with `cryptography` | `pip install cryptography` |
| Docker Engine with Compose v2, or Podman | pin at build | Container path only |
| GNU Make | 4.x | |

## 5. Directory structure

```text
lab-01-keycloak-idp/
├── README.md
├── Makefile
├── compose.yaml                     container path: Keycloak + PostgreSQL
├── realms/
│   ├── e1-workforce.template.json   realm-as-code (placeholders filled by make init)
│   └── e1-customers.template.json
├── src/
│   ├── e1lab.py                     JWT verifier and client-assertion builder (teaching code)
│   ├── init_lab.py                  generates key pair, test password, realm files
│   └── show_token.py                prints a decoded access token
├── tests/
│   ├── validate.py                  live positive and negative checks (needs the running server)
│   ├── test_verifier.py             offline tests of the verifier (expiry, crit, typ, algorithm binding)
│   ├── validate.sh
│   └── wait_ready.py
├── expected/
│   ├── validate-output.txt
│   └── decoded-access-token.json
└── .generated/                      git-ignored: keys, .env, rendered realms, Keycloak download
```

## 6. Complete configuration

**Workforce realm** (`realms/e1-workforce.template.json`, summarized):

| Setting | Value | Why |
|---|---|---|
| `accessTokenLifespan` | 300 s | Short-lived access tokens (Chapter 14) |
| `passwordPolicy` | `length(15) and notUsername` | Single-factor minimum from NIST SP 800-63B-4; real workforce sign-in uses passkeys (Lab 04) |
| `registrationAllowed` | false | Workforce identities come from HR, not self-registration |
| `bruteForceProtected` | true | Online guessing protection |
| Client `e1-hr-portal` | public; standard flow only; `pkce.code.challenge.method = S256`; exact redirect URI | Browser app: authorization code with PKCE (Chapters 13, 46) |
| Client `e1-reporting-service` | confidential; service account only; `clientAuthenticatorType = client-jwt`; public key supplied as a JWKS; `token.endpoint.auth.signing.alg = ES256`; default client scopes `basic` only (Keycloak adds `service_account` itself); `fullScopeAllowed = false`; audience mapper `https://api.enterprise-one.test/reports` | Asymmetric client authentication; one audience; no unnecessary scopes or roles |
| Client `e1-hr-portal` | also `fullScopeAllowed = false` | Tokens carry only the roles a scope grants |
| User `asha` | password generated by `make init` | Used only to show that the password grant is refused |

**Customer realm** (`realms/e1-customers.template.json`): separate realm, self-registration allowed with email as username, `e1-mobile-app` as a public client with PKCE, a private-use URI scheme redirect (Chapter 46) and `fullScopeAllowed = false`. `verifyEmail` is set to `false` **only because the lab has no mail server**. With email as username and no verification, an attacker can register a victim's address before the victim does (pre-account hijacking); production requires verification (Chapters 11 and 48).

**One realm server, one administrator.** The two realms separate issuers, keys and configuration, but share a server and the master-realm administrator `lab-admin`. Production separates the planes with separate deployments and administrators (Chapter 57).

**Realm-as-code.** The templates are the source of truth. `make init` renders them into `.generated/import/`, and Keycloak imports them at start (`--import-realm`). Changes are made in the templates and re-imported, not by clicking in the admin console.

## 7. Source code

- `src/e1lab.py` — `client_assertion()` builds an RFC 7523 client assertion (`iss` = `sub` = client ID, `aud` = the issuer identifier as the sole audience, `jti`, 60-second lifetime) signed with ES256 and explicitly typed `client-authentication+jwt`, as RFC 10070 (November 2026, updating RFC 7523) recommends. Keycloak 26.8.2 accepts it — and still accepts the token endpoint URL as the audience, which RFC 10070 says MUST NOT be used. `verify_access_token()` checks the algorithm against the issuer's allow-list, rejects unknown `crit` headers, finds the key by `kid`, requires the algorithm to match the key, verifies the signature, checks that it is an access token (Keycloak marks this with the payload claim `typ: "Bearer"`; an RFC 9068 issuer uses the header `typ: at+jwt`), then checks issuer, audience and numeric `exp`/`nbf`. It remains teaching code; Chapter 12A covers what maintained libraries check.
- `src/init_lab.py` — generates a P-256 key pair, the client's public JWKS and a random test password, and renders the realm files. Every generated file — key, `lab.json`, `.env` and the rendered realm files (which contain the test password) — is written with mode 0600. For the container path, `make init` records the host user's UID in `.env` and `compose.yaml` runs Keycloak as that UID (group 0), so the container can read the owner-only realm files. Executed by the author on 2026-11-23 (WSL2 on Windows, Docker): `make validate` 15/15 passed and `make test` 13/13 passed against Keycloak 26.8.2 with PostgreSQL. If the import fails with a permission error on another host, check the UID in `.env`.
- `tests/validate.py` — the live checks in §10 and §11.
- `tests/test_verifier.py` — offline tests with throw-away keys for the checks a live token cannot exercise: expiry, not-yet-valid, `crit`, ID token used as an access token, algorithm/key mismatch, non-numeric `exp`, bad ES256 signature length.

## 8. Commands

Distribution path (validated):

```sh
make init          # keys, password, realm files, .generated/.env
make up-local      # downloads Keycloak 26.8.2 if needed (SHA-1 checked), starts it on port 8080, records its PID
make validate      # live checks
make test          # offline verifier tests
make token         # optional: print a decoded access token
make down-local    # stops the recorded process and waits until it has exited
make clean-local   # stop and delete .generated/
```

Container path:

```sh
make init
make up            # Keycloak + PostgreSQL via Docker Compose
make validate
make down
```

## 9. Expected output

`expected/validate-output.txt` holds a full validation run. A decoded access token (`expected/decoded-access-token.json`, random values replaced):

```json
{
  "header": { "alg": "RS256", "typ": "JWT", "kid": "<realm signing key id>" },
  "claims": {
    "iss": "http://localhost:8080/realms/e1-workforce",
    "aud": "https://api.enterprise-one.test/reports",
    "azp": "e1-reporting-service",
    "client_id": "e1-reporting-service",
    "typ": "Bearer",
    "scope": "",
    "exp": "<epoch seconds>", "iat": "<epoch seconds>", "jti": "<random>",
    "sub": "<service account user id>",
    "clientHost": "127.0.0.1", "clientAddress": "127.0.0.1"
  }
}
```

Notice three things. The audience is exactly the reports API, because the client's default scopes were reduced to `basic` (Keycloak adds `service_account`, which emits `client_id`, `clientHost` and `clientAddress`). With the realm's default scopes attached, the token also carried an `account` audience: the `roles` scope's audience-resolve mapper adds the audience of every client whose roles the user holds, and Keycloak gives every service-account user the `account` client's default roles. The `sub` is the identifier of Keycloak's *service account user* for the client, not the client ID. And Keycloak adds `clientHost` and `clientAddress` claims for service-account tokens; an API should not use them for authorization.

## 10. Validation

`make validate` (or `tests/validate.sh`) runs these positive checks:

1. The two realms have different issuers.
2. The two realms share no key material (compared by RSA modulus or EC point, not only by `kid`).
3. The reporting service obtains a token with `private_key_jwt`.
4. The token verifies — algorithm, signature, type, issuer, audience and lifetime — and its lifetime is at most 300 seconds.

`make test` runs 13 offline verifier tests; all must pass.

## 11. Security checks

Each of these must **fail**, and `validate.py` reports PASS when it does:

| Attempt | Expected result |
|---|---|
| Present the token to a different API (wrong audience) | Rejected: `audience … does not include …` |
| Validate the token with the customer realm's keys | Rejected: `signing key not found` |
| Validate the token for the customer issuer with the **workforce** keys | Rejected: `issuer … is not …` (the issuer check itself) |
| Change the payload (audience), keep the signature | Rejected: `signature invalid` |
| Strip the signature and set `alg` to `none` | Rejected: `algorithm 'none' not allowed` |
| Replay a client assertion with the same `jti` | Keycloak returns `invalid_client` |
| Authenticate the private-key client with **the secret Keycloak stores for it** (read through the admin API), by Basic and by POST | Keycloak returns `invalid_client`: the authenticator type, not the absence of a secret, is the control |
| Use the password grant with the HR portal | Keycloak returns `unauthorized_client` |
| Start an authorization request for the HR portal without PKCE | Redirect with `error=invalid_request` (missing `code_challenge_method`) |
| Use an unregistered redirect URI | HTTP 400, no redirect to the attacker's URI |

## 12. Troubleshooting

| Symptom | Fix |
|---|---|
| `make up-local` reports Keycloak not ready | Check `.generated/keycloak.log`; Java 21 or later is required; port 8080 must be free |
| `invalid_client` on the first token request | The realm was imported with a different key: run `make init` again only together with a fresh Keycloak data directory (delete `.generated/keycloak-26.8.2/data`) |
| Realm changes have no effect | Import uses the strategy "ignore existing": restart with a fresh data directory or volume |
| `ModuleNotFoundError: cryptography` | `pip install cryptography` |
| `sha1sum: WARNING: 1 computed checksum did NOT match` | Download corrupted or altered: delete `.generated/kc.zip` and retry. The checksum comes from the same release page, so it detects corruption, not a compromised release |
| Stored-secret check fails with "bootstrap admin token refused" | The server was started with a different `.env`; restart with the current one |

## 13. Cleanup

- Distribution path: `make clean-local` (stops the server and deletes `.generated/`: keys, passwords, Keycloak download and its data).
- Container path: `make clean` removes containers, the PostgreSQL volume and `.generated/`.
- Verify: `curl -s localhost:8080` fails to connect; `docker volume ls | grep e1-lab01` returns nothing.
