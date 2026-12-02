# Chapter 34 — Independent technical review

**Chapter reviewed:** `ch34-machine-to-machine-oauth.md` v0.1.0 · **Review date:** 2026-11-23 · **Reviewer:** independent (did not draft the chapter)
**Scope:** full chapter; Mermaid Figure 34.1; Interactive Figure 34.2 (`ch34-client-auth`) and static table; Listing 34.1; Labs 17 (11 tests) and 18 (7 tests); ◐ items in the review record (RFC 6749 §4.4.3, RFC 8705 §2.1 metadata names, RFC 8707 `invalid_target`, FAPI 2.0 client authentication); register C34-01, R44-09, C14-01; Gate 11.

## 1. Verdict

**APPROVE WITH MINOR REVISIONS.** The client credentials grant, error codes, client authentication methods (including RFC 10070's sole-audience rule for client assertions), certificate-bound tokens, resource indicators, rotation patterns and bounded JWKS refresh are correct; the Salesloft Drift investigation matches GTIG's report. All four ◐ RFC details were confirmed against the RFC Editor texts; the FAPI 2.0 statement matches Chapter 20's verified summary. Two consistency errors with Enterprise One were found. Listing 34.1 verbatim; Labs 17 and 18 pass; Mermaid 1/1. Counts: **Critical 0 · Major 0 · Minor 3 · Nit 1**.

## 2. Findings

| ID | Sev. | Location | Finding | Required fix |
|---|---|---|---|---|
| R34-01 | Minor | §34.8.1 | "partner certificates issued by Enterprise One's partner CA": no partner CA exists in Enterprise One's PKI (Figure 31.1: services, devices, Roles Anywhere). Issuing partner certificates from an internal CA would also put partners under the shared root that internal relying parties trust (Section 31.4.1). | Partners use their own CA, registered in a separate partner trust store, matched by registered SAN. |
| R34-02 | Minor | §34.4.7 | Object-level partner check labelled AZ-10, which is partner delegated administration in the partner portal; the accounts API's object-level decision is AZ-02 at C-15. | Use AZ-02 / C-15. |
| R34-03 | Minor | Front matter | `enterprise_one_elements` omits C-11, C-15, C-25, C-26, C-29, C-38, AP-02, TB-3, AZ-01, AZ-02. | Extend. |
| R34-04 | Nit | §34.4.1 (◐) | RFC quotations unverified. | Verified: RFC 6749 §4.4.3 "A refresh token SHOULD NOT be included"; RFC 8707 `invalid_target` definition; RFC 8705 §2.1.2 metadata names and §2.2.2 `x5c` registration. Quote and mark ✔. |

Probe points: `client_secret_jwt` correctly flagged as requiring a recoverable secret; Lab 17 binds tokens whenever mTLS was used and has a strict RS that refuses unbound tokens; DPoP is correctly offered where mTLS terminates before the API; GNAP is described as having little deployment. Tables 34.1–34.6 in order.

## 3. Claims verified

| Claim | Outcome | Source |
|---|---|---|
| RFC 6749 §4.4.3: refresh token SHOULD NOT be included | ✔ verified 2026-11-23 | rfc-editor.org/rfc/rfc6749 |
| RFC 8705 §2.1.2 `tls_client_auth_subject_dn`, `_san_dns`, `_san_uri`, `_san_ip`, `_san_email`; §2.2.2 `x5c` in `jwks`/`jwks_uri`; §3.1 `cnf.x5t#S256` | ✔ verified 2026-11-23 | rfc-editor.org/rfc/rfc8705 |
| RFC 8707 `invalid_target` | ✔ verified 2026-11-23 | rfc-editor.org/rfc/rfc8707 |
| FAPI 2.0: `private_key_jwt` or mTLS; sender-constrained tokens | ✔ (Chapter 20 verification) | openid.net FAPI 2.0 Security Profile |
| RFC 10070 audience rules | ✔ (R44-09) | rfc-editor.org |
| Salesloft Drift / UNC6395 | ✔ (C34-01) | cloud.google.com GTIG blog |

## 4. Claims not verifiable

None outstanding.
