# Lab 48 — SPA with a Backend-for-Frontend (RFC 10017) and native redirect URIs (RFC 8252) (Chapter 46)

**Objective.** Show why Enterprise One's web banking app keeps OAuth tokens in a Backend-for-Frontend (BFF) rather than in the browser, what the BFF must still defend (CSRF, login CSRF, logout that ends the grant), and how an authorization server validates native-app redirect URIs — including why PKCE does not rescue a shared redirect proxy.

**Structure.**

| Path | Content |
|---|---|
| `src/spa_bff.py` | BFF (confidential client: code + PKCE + `iss` check via Lab 05's `ClientApp`; `__Host-` cookie from Lab 09; Origin and anti-CSRF checks; server-side refresh; logout revoking the refresh-token family); a token-in-browser SPA model and an injected-script model; RFC 8252 redirect URI checks; a deliberately vulnerable redirect proxy |
| `tests/test_spa_bff.py` | 13 tests (unittest) asserting reasons |

Reuses `labs/lab-05-oauth-code-pkce/src/oauth_lab.py` (authorization server, resource server, client) and `labs/lab-09-sessions-bff/src/bff.py` (`session_cookie`) by import — no copies.

**Commands.** `make test`; `make clean`. No external tools are needed.

**Security checks.**

| Check | Test |
|---|---|
| Session cookie `__Host-`, `Secure`, `HttpOnly`, `SameSite=Lax`, no `Domain` | `test_cookie_is_host_prefixed_httponly` |
| Tokens never visible to page script | `test_tokens_never_reach_javascript` |
| Token in localStorage is stolen by injected script and refreshed elsewhere | `test_xss_exfiltrates_refresh_token` |
| Cross-origin writes and missing anti-CSRF token refused | `test_cross_origin_write_refused` |
| Login CSRF (callback not started by this browser) refused | `test_login_csrf_refused` |
| Server-side refresh; logout revokes the grant | `test_refresh_happens_server_side`, `test_logout_revokes_the_grant` |
| Loopback any port; `localhost` refused; reverse-domain private-use schemes; claimed `https` needs app association | `NativeRedirectTests` |
| PKCE binds the code to the initiator, so an attacker-initiated flow through an open redirect proxy succeeds | `test_pkce_does_not_save_an_open_redirect_proxy` (deliberately vulnerable — laboratory use only) |

**Limits.** No HTTP server and no real browser: the browser and the injected script are models. The BFF stores sessions in memory. The anti-CSRF token is per session; a production BFF also checks `Sec-Fetch-Site`. App-association verification is a boolean input standing for a fetched `assetlinks.json` / `apple-app-site-association` file. Logout revokes by marking the refresh-token family revoked in Lab 05's AS (Lab 05 has no RFC 7009 endpoint).

**Deviation from the lab plan (recorded).** LAB_STRATEGY lists "BFF (Spring), SPA". The BFF is written in Python on top of Labs 05 and 09 so that the lab reuses the book's existing authorization server rather than adding a Spring stack that cannot run Keycloak here; the SPA is modelled, not built.
