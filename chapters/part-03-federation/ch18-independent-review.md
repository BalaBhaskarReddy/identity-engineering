# Chapter 18 — Independent technical review

**Chapter reviewed:** `ch18-legacy-and-network-authentication-protocols.md` v0.1.0 · **Review date:** 2026-11-21 · **Reviewer:** independent (did not draft the chapter)
**Scope:** full chapter; Mermaid Figure 18.1; Interactive Figure 18.2 (generated) and static table; Listing 18.1 and Lab 49 (12 tests, teaching model); ◐ items (register C18-04, C18-05).

## 1. Verdict

**APPROVE WITH MINOR REVISIONS.** Accurate on Kerberos exchanges and the keys behind them, the attack catalogue (Kerberoasting, AS-REP roasting, golden/silver tickets, pass-the-hash, relay), LDAP bind semantics and escaping, RADIUS/TACACS+ weaknesses, and the 2026 Microsoft changes (verified earlier: C18-01, C18-02). Lab 49 is clearly labelled as a teaching model; 12 tests pass; Listing 18.1 verbatim; Figure 18.2 regenerates unchanged. Counts: **Critical 0 · Major 0 · Minor 2 · Nit 2**.

## 2. Findings

| ID | Sev. | Location | Finding | Required fix |
|---|---|---|---|---|
| R18-01 | Minor | §18.5.1 modernisation; §18.8.1 | The identity-aware proxy C-19 is said to obtain Kerberos tickets to backends through constrained delegation. That is a capability of some commercial proxies (e.g. Microsoft Entra application proxy); ENTERPRISE_ONE §4 lists C-19 as Envoy/oauth2-proxy in the labs, which do not provide it. | State the product dependency. |
| R18-02 | Minor | Back matter | No *Further reading*. | Add (with the BlastRADIUS paper). |
| R18-03 | Nit | §18.1.1, §18.4.1, §18.4.3, §18.4.5, §18.10.3 | ◐ on RFC dates, the five-minute skew, armoring naming, PKINIT, LDAP signing guidance and BlastRADIUS details. Verified (RFC Editor records; Microsoft ADV190023; USENIX Security 2024 paper and Cloudflare write-up). | Mark ✔ or cite. |
| R18-04 | Nit | §18.4.4; uncaptioned tables | NTLMv1 change details remain ◐ (worded as "announced changes"; peripheral). | Keep; Phase 6 for tables. |

Probe points: Kerberos skew — RFC 4120 leaves the value to policy, five minutes is the conventional and AD default (text now says so); KB5073381 dates — the chapter already flags Microsoft's own inconsistency (C18-02); RFC 9887 track — the chapter does not claim one; Message-Authenticator — stated as the mitigation, consistent with the paper. E1: C-02, C-13, C-19, C-32, AF-03, AF-08, TB-6, TB-8 used correctly.

## 3. Claims verified

| Claim | Outcome | Source |
|---|---|---|
| Kerberos, LDAP, RADIUS, TACACS+ RFC numbers, dates and statuses | ✔ | RFC Editor records |
| BlastRADIUS mechanism and mitigation | ✔ | usenix.org/conference/usenixsecurity24/presentation/goldberg; blog.cloudflare.com/radius-udp-vulnerable-md5-attack |
| NTLM phases; RC4 default change | ✔ (C18-01, C18-02) | register |

## 4. Claims not verifiable

NTLMv1 change specifics and proxy KCD product behaviour (peripheral, product-specific).
