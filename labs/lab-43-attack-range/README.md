# Lab 43 — Safe identity attack range (Chapter 54)

> **Deliberately vulnerable — laboratory use only.** Everything runs in-process against lab-owned objects. Nothing opens a network connection, uses a real credential corpus or can be pointed at a real service (LAB_STRATEGY §9).

**Objective.** Demonstrate, then defeat, the identity attacks of Chapter 54: password spraying and credential stuffing, MFA fatigue, adversary-in-the-middle phishing, Kerberoasting and pass-the-hash (teaching models), JWT attacks, OAuth redirect abuse, refresh-token and access-token theft, confused deputy, Golden SAML-style issuer compromise and a CI federation supply-chain weakness. Each attack is paired with its control and, where one exists, the Lab 35 detection.

**Prerequisites.** Labs 05, 07, 22, 35, 38 present (imported, not modified); `lxml`/`signxml` for Lab 07.

**Structure.**

| Path | Content |
|---|---|
| `src/attack_range.py` | toy password IdP with lockout and denylist; spray and stuffing drivers; MFA fatigue model; AiTM vs WebAuthn origin binding; Kerberoasting and pass-the-hash teaching models; lenient redirect matcher (vulnerable); Golden SAML-style forging against Lab 07's SP; CI trust policies for Lab 22's evaluator |
| `tests/test_range.py` | 15 tests |

**Commands.** `make test`, `make clean`. **Expected output.** `Ran 15 tests … OK`.

**Attack ↔ control ↔ detection.**

| Attack | Shown failing | Control that holds | Detection |
|---|---|---|---|
| Spray | finds 2 weak accounts; lockout never reached | denylist at password set | Lab 35 ITDR-01 (test) |
| Stuffing | 3 reused passwords accepted | breached-password screening | ITDR-01 pattern |
| MFA fatigue | push approved at 7 prompts | number matching, passkeys | ITDR-02 |
| AiTM | OTP relayed | WebAuthn origin binding | — |
| Kerberoasting (model) | weak service password cracked offline | 120-character managed secret, AES-only | ITDR-04 |
| Pass-the-hash (model) | hash alone authenticates | protocol retirement, credential isolation | — |
| JWT attacks | 3 forgeries accepted by Lab 38's vulnerable validator | Lab 38's hardened validator | — |
| Redirect prefix match | code sent to attacker URL | exact matching (Lab 05) | — |
| Refresh replay | — | rotation + family revocation (Lab 05) | ITDR-06 |
| Stolen DPoP-bound token | — | proof of possession (Lab 05) | — |
| Confused deputy | — | audience check | — |
| Golden SAML-style | SP accepts the forged assertion | key in HSM; issuance correlation | ITDR-05 (test) |
| CI trust wildcard | other repository assumes the role | exact `sub` condition | — |

**Limits.** Kerberoasting and pass-the-hash are models of the weakness (fast password-derived key; hash-as-secret), not Kerberos or NTLM. No live directory, no phishing infrastructure.

**Cleanup.** `make clean`.

**Deviation from the lab plan (recorded).** LAB_STRATEGY plans an isolated Docker network with lab targets (Samba AD, Keycloak). No container runtime is available, so the range is in-process and reuses earlier labs' components; the Kerberos parts are teaching models. Closure: rerun the Kerberoasting and spray steps against Lab 49's Samba AD on an isolated network.
