# Chapter 40 — Independent technical review

**Chapter reviewed:** `ch40-continuous-authentication-and-authorization.md` v0.1.0 · **Review date:** 2026-11-23 · **Reviewer:** independent (did not draft the chapter)
**Scope:** full chapter; Figure 40.0 (`ch40-where`, CD-7), Mermaid Figure 40.1, interactive Figure 40.2 (`ch40-reevaluation`) and static table; Listings 40.1 (Rego) and 40.2 (Python); Labs 28 (8 Rego + 8 Python) and 29 (8); register C40-01…C40-03, C7-01; Gate 11.

## 1. Verdict

**APPROVE WITH MINOR REVISIONS.** Microsoft CAE facts were re-read on Microsoft Learn and are accurate: the five critical events, IP-location enforcement at Exchange Online, SharePoint Online, Teams and Graph, up to 28-hour tokens in CAE sessions, up to 15 minutes' event propagation with instant IP enforcement, only IP-based named locations enforced (not country locations or MFA trusted IPs), claims challenges, and the one-hour default token lifetime for non-CAE clients. CAEP 1.0's eight event types and their claims (Table 40.2), RFC 9470's `insufficient_user_authentication` with `acr_values`/`max_age` (Table 40.3, Figure 40.1) and the Okta October 2023 investigation match their sources. Listing 40.1 verbatim from `device.rego` (script check); Listing 40.2 verbatim (listing.py). Counts: **Critical 0 · Major 0 · Minor 2 · Nit 1**.

## 2. Findings

| ID | Sev. | Location | Finding | Fix |
|---|---|---|---|---|
| R40-01 | Minor | §40.5.3 step 2 | "C-19 sees the cookie but no client certificate … the TLS handshake has already failed" is self-contradictory: with mandatory client certificates the handshake fails before any HTTP request, so the proxy never sees the cookie. | Reworded: C-19 never sees the cookie. |
| R40-02 | Minor | §40.4.5 | Strict location enforcement presented as a mode without status; Microsoft Learn lists it as Public Preview. | "in public preview when checked" added (Gate 3: vendor feature status). |
| R40-03 | Nit | Figure 40.1 | Risk engine shown sending the CAEP event straight to the resource server; at Enterprise One events travel through the hub C-30. | Label "via hub C-30"; re-rendered. |

Probe points: workforce lifetimes in 40.8.1 (10-minute access tokens, 8-hour `auth_time`) are labelled illustrative and do not conflict with Chapters 10 and 13 (SP 800-63B-4's AAL2 limit is looser); the SaaS tenant as a `session-presented` transmitter is stated as Enterprise One's assumption; the RISC `sessions-revoked` deprecation is correct. Tables 40.1–40.6 in reading order.

## 3. Claims verified

| Claim | Outcome | Source |
|---|---|---|
| Entra CAE critical events, 28 h, 15 min, IP-only named locations, claims challenge, 1 h default | ✔ re-verified 2026-11-23 | learn.microsoft.com concept-continuous-access-evaluation |
| Strict location enforcement is Public Preview | ✔ verified 2026-11-23 | same page |
| CAEP 1.0 Final, eight events and claims | ✔ (C40-01) | openid.net CAEP 1.0 final |
| RFC 9470, September 2023 | ✔ (C7-01) | rfc-editor.org |
| Okta support-system incident (28 Sep–17 Oct 2023, 134 customers, 5 hijacked, HAR files, service account in personal Chrome profile) | ✔ (C40-03) | sec.okta.com, 3 Nov 2023 |

## 4. Claims not verifiable

None outstanding.
