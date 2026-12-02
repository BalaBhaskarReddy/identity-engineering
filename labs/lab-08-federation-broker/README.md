# Lab 08 — Federation broker: two upstream IdPs, home realm discovery, linking and claim mapping

**Chapter:** 17 · **Environment:** local (L) · **Status:** validated on 2026-11-21 — Python 3.13, PyJWT 2.15.0, cryptography 50.0.1, 13 tests pass.

**Deviation from the lab plan (recorded):** the plan configured Keycloak identity brokering with two upstream IdPs (building on Labs 06 and 07). Docker images cannot be pulled in the authoring sandbox, so this version models the broker's decisions in Python: upstream assertions are JWTs standing in for ID tokens or SAML assertions that the broker's protocol adapters have already validated (Labs 06 and 07 cover those validations). A Keycloak realm-as-code variant is deferred. Teaching code: no HTTP, no metadata fetching, in-memory stores. Domains, groups and subjects are illustrative; keys are generated per run.

## 1. Objective

- **Home realm discovery** by verified e-mail domain, with exactly one authoritative IdP per domain.
- **Issuer and domain authority**: an assertion must verify against the selected IdP's key and issuer, and an IdP may assert only users in its own domains.
- **Linking** by (IdP alias, upstream `sub`) with just-in-time provisioning; never by e-mail, so a recycled address does not inherit an account.
- **Attribute release and role mapping as allowlists**; **assurance capped** at each partner's trust level; unknown `acr` values treated as the lowest level.
- **Downstream token** issued by the broker naming the upstream IdP.
- **Lifecycle**: off-boarding disables discovery and assertions and ends existing sessions; key rollover from updated metadata.

## 2. Structure and commands

```text
lab-08-federation-broker/
├── Makefile
├── README.md
├── src/broker_lab.py       Broker, Upstream, UpstreamIdP (test double)
└── tests/test_broker.py    13 tests
```

```sh
cd labs/lab-08-federation-broker
pip install PyJWT cryptography
make test     # Ran 13 tests ... OK
make clean
```

## 3. Security checks

| Test | What a failure would mean |
|---|---|
| Domain overlap, foreign domain assertion | One partner can sign in as another partner's users |
| Assertion from the wrong IdP | Cross-IdP confusion (the federation version of mix-up) |
| Linking by (IdP, `sub`) not e-mail | Account takeover through recycled or attacker-set addresses |
| Role allowlist, claim filtering | Partner administrators grant themselves Enterprise One privileges; over-release of personal data |
| Assurance cap | A partner's self-declared AAL3 unlocks high-value actions |
| Off-boarding, key rollover | Terminated partners keep access; outages at certificate rollover |
