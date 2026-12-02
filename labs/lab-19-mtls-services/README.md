# Lab 19 — Mutual TLS between services

**Chapter:** 31 · **Environment:** local (L) · **Status:** validated on 2026-11-23 — Python 3.13 `ssl` (OpenSSL 3.0.13), Lab 20's CA; 10 tests pass.

**Deviation from the lab plan (recorded):** the plan named step-ca and Java/Go services. Certificates come from Lab 20's CA (step-ca not obtainable in the authoring environment); the services are small Python TLS servers. The TLS 1.3 handshakes, certificate validation and CRL checking are real OpenSSL behaviour on loopback sockets.

## 1. Objective

- Run a ledger service that requires TLS 1.3 client certificates from the Enterprise One issuing CA, optionally with CRL checking.
- Authenticate the client in the handshake; then **authorize** the caller from its SAN against a per-operation allowlist.
- Show the client verifying the server's name, and compute the RFC 8705 `x5t#S256` thumbprint used in certificate-bound tokens.

## 2. Structure and commands

```text
lab-19-mtls-services/
├── Makefile
├── README.md
├── src/mtls.py          server_context, client_context, MtlsService (authorize by SAN), call
└── tests/test_mtls.py   10 tests (imports ../lab-20-ca-pki/src/ca.py)
```

```sh
cd labs/lab-19-mtls-services
make test       # Ran 10 tests ... OK
```

## 3. Security checks

| Test | What a failure would mean |
|---|---|
| Mutual authentication and authorization succeed | — (baseline) |
| Valid certificate, operation not allowed → DENY | Authentication treated as authorization |
| No client certificate → handshake fails | mTLS is optional in practice |
| Certificate from an untrusted CA → "unable to get local issuer certificate" | Any CA's certificates accepted |
| Server-only certificate as client → "unsuitable certificate purpose" | EKU not enforced for client authentication |
| Expired client certificate → "expired" | Lifetimes not enforced |
| Revoked client certificate with CRL → "revoked" | Revocation ignored |
| Wrong server name → client refuses | Server impersonation possible |
| TLS 1.2 client refused | Protocol downgrade |
| Thumbprint is 43-character base64url | Certificate binding for tokens computed wrongly |

## 4. Limits

One request per connection, no HTTP; no OCSP stapling; the server reads CRLs at start-up only (production reloads them; Chapter 35).
