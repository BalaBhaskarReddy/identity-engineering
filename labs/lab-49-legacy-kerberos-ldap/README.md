# Lab 49 — Legacy directory lab: Kerberos and LDAP (teaching model)

**Chapters:** 18 (and reuse in 44) · **Environment:** local (L) · **Status:** validated on 2026-11-21 — Python 3.13, cryptography 50.0.1, 12 tests pass; extended for Chapter 44 on 2026-11-23 with a **real OpenLDAP slapd 2.6.10** (Ubuntu package) and ldap3 2.9.1 — 20 tests pass (12 + 8).

**Deviation from the lab plan (recorded):** the plan used a Samba AD domain controller with Kerberos clients. Container images cannot be pulled in the authoring sandbox, so this version is a **teaching model**: it reproduces who holds which key and what each Kerberos ticket is encrypted with, using JSON sealed with AES-GCM and PBKDF2 as a stand-in for Kerberos string-to-key. **It is not Kerberos** — no ASN.1, no real encryption types, no PAC, no FAST — and nothing here interoperates with a KDC. The Samba AD variant (with real Kerberoasting detection via event logs) is deferred until the compose path can run. The offline-guessing demonstrations run only against keys the lab itself generated. Realm, accounts and passwords are illustrative.

## 1. Objective

- **Kerberos exchanges**: AS exchange with encrypted-timestamp pre-authentication, TGS exchange with an authenticator, AP exchange at a service that holds its own key, clock-skew limit and replay cache.
- **Attacks shown on the model**: AS-REP roasting of an account without pre-authentication; Kerberoasting of a service account with a human-chosen password (and its failure against a random, managed key); a golden ticket minted with the krbtgt key; tampered TGTs; tickets for another service.
- **LDAP**: RFC 4515 filter escaping versus string concatenation; refusal of simple binds without TLS and of empty passwords (an unauthenticated bind under RFC 4513).

## 2. Structure and commands

```text
lab-49-legacy-kerberos-ldap/
├── Makefile
├── README.md
├── src/kerberos_model.py   KDC, Service, Client, offline_guess, forge_tgt (teaching model)
├── src/ldap_safe.py        escape_filter_value, user_filter, simple_bind
└── tests/test_legacy.py    12 tests
```

```sh
cd labs/lab-49-legacy-kerberos-ldap
pip install cryptography
make test     # Ran 12 tests ... OK
make clean
```

## 3. Security checks

| Test | What it shows |
|---|---|
| Pre-authentication, AS-REP roasting | Without pre-auth anyone obtains material for offline password guessing |
| Kerberoasting weak vs managed key | Service tickets are encrypted with the service account's key; random keys (gMSA-style) defeat guessing |
| Golden ticket | The krbtgt key is the realm: whoever holds it is every user |
| Skew, replay, wrong service, tampered TGT | The checks a KDC and a service perform on every ticket |
| Filter escaping, binds | LDAP injection; plaintext passwords; empty-password "logins" |

## Chapter 44 extension (2026-11-23): a real directory

`src/directory.py` builds and starts a real **OpenLDAP slapd 2.6.10** (Ubuntu 24.04 package `slapd`, with `ldap-utils`) on a loopback port, with a CA and server certificate, random passwords and an illustrative tree generated into `.generated/` at test time (removed afterwards). `tests/test_directory.py` (8 tests, skipped when slapd is absent) checks the controls of Chapter 44 against that server with the ldap3 client and `ldapwhoami`:

| Test | What a failure would mean |
|---|---|
| Simple bind without TLS refused (`confidentialityRequired`, `security simple_bind=128`); StartTLS bind succeeds | Passwords cross the network in clear |
| Anonymous search returns nothing | Anyone on the network enumerates users, groups and administrators |
| `userPassword` never readable | Offline cracking of hashes by any user |
| Filter injection with `*` enumerates every account; RFC 4515 escaping (Lab 49's `escape_filter_value`) returns nothing | Applications built by string concatenation leak or bypass authentication |
| Help desk resets staff passwords but not tier-0 administrators' (`insufficientAccessRights`) | Help-desk compromise becomes domain compromise (the tiering violation of Chapter 44) |
| Help desk cannot add itself to `tier0-admins`; a tier-0 administrator can change groups | Privilege escalation through group membership |
| DN with an empty password refused (`unwilling to perform`) | Unauthenticated binds accepted as logins (RFC 4513 §5.1.2) |
| Service account cannot modify entries | A read-only integration account becomes a write path |

Commands: `make tools` (installs slapd and ldap-utils with apt if missing, and ldap3 with pip), then `make test`.

**Deviation (recorded):** OpenLDAP instead of Samba AD or Active Directory; the tiering is expressed in OpenLDAP ACLs. Kerberos remains the teaching model above. The drafting run found that libldap canonicalises `localhost` to the host name during TLS name checks, so the generated certificate names both.

## Change log

- **2026-11-24.** `ldapwhoami -ZZ` failed with `connect error (-11)` on WSL (author's run): libldap replaces `localhost` with the host's canonical FQDN before checking the server certificate, and WSL's `/etc/hosts` makes that FQDN differ from the short host name, which was the only other name in the certificate. The certificate now also names `socket.getfqdn()` and the `AI_CANONNAME` result (`local_names()` in `src/directory.py`). Reproduced in the sandbox by adding a WSL-style `127.0.1.1 <host>.<domain> <host>` line; the old code failed exactly as on the author's machine, the new code passes with and without it. Listing 44.1 (the slapd configuration) is unchanged.
- **2026-11-24.** Directory group `cn=dept-treasury` renamed `cn=dept-treasury-ops` to match FS-01 across the book. 20 tests.
