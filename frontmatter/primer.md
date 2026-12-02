# Protocol primer: OAuth 2.0, OpenID Connect and JWTs in a few pages

Part II is about authentication: factors, passwords, passkeys, MFA, sessions. It cannot avoid the protocols that carry
the result of an authentication to the applications that rely on it, and those protocols are taught properly only in
Part III (Chapters 12A to 20). This primer gives you enough of them to read Chapters 5 to 11 without jumping ahead. Each
paragraph ends with the chapter that teaches the subject in full. Nothing here is needed again once you have read Part
III.

## The problem the protocols solve

A user signs in once, at one place, and then uses many applications and APIs. Those applications must not see the
user's password, must be able to tell who the user is and how strongly they authenticated, and must be able to call
APIs on the user's behalf with no more power than the task needs. **OAuth 2.0** (RFC 6749) solves the last problem:
*delegated access* to APIs. **OpenID Connect** (OpenID Connect Core 1.0) adds the first two on top of it: *who the user
is*, and *how and when they authenticated*. **JSON Web Tokens** (JWTs, RFC 7519) are the signed data structure both use
most often.

## OAuth 2.0 in one flow

OAuth names four roles. The **resource owner** is the user. The **client** is the application acting for the user — a
web application, a mobile app, a single-page application in a browser. The **authorization server** (AS) authenticates
the user and issues tokens. The **resource server** is the API that accepts them. In Enterprise One the customer
identity provider C-03 is both an OpenID Provider and an authorization server, and the payments and accounts APIs are
resource servers behind the API gateway C-18.

The flow almost every application now uses is the **authorization code flow with PKCE**:

1. The client sends the user's browser to the AS's *authorization endpoint* with its `client_id`, the `redirect_uri`
   to come back to, the `scope` it wants (for example `accounts:read`), a random `state` value, and a
   **PKCE** `code_challenge` — a hash of a secret `code_verifier` that only this client instance knows (RFC 7636).
2. The AS authenticates the user — this is where everything in Part II happens: passwords, passkeys, MFA, risk
   scoring — and asks for consent if needed.
3. The AS redirects the browser back to the `redirect_uri` with a short-lived, one-time **authorization code** and the
   same `state`, which the client checks to stop cross-site request forgery.
4. The client sends the code and the `code_verifier` to the AS's *token endpoint*, directly rather than through the
   browser. The AS checks that the verifier matches the challenge, so a stolen code is useless to anyone else.
5. The AS returns an **access token** for the API, usually a **refresh token** to obtain new access tokens later, and,
   with OpenID Connect, an **ID token**.

The client then calls the API with the access token. With a plain **bearer token** (RFC 6750) anyone who holds the
token can use it, which is why lifetimes are short — five minutes at Enterprise One — and why the hardening below
exists. Clients that can keep a secret on a server are *confidential* clients and also authenticate themselves at the
token endpoint; browsers and mobile apps are *public* clients and rely on PKCE and redirect URI checks instead.
*Chapter 13 teaches the architecture; Chapter 14 the security of each step.*

## Three tokens, three jobs

- An **access token** is for the API. Its audience is the resource server, and the client must treat it as opaque.
  It may be a JWT the API validates itself (RFC 9068 defines the profile, with header `typ` `at+jwt`), or an
  **opaque** reference the API checks with the AS by **introspection** (RFC 7662). The choice trades validation cost
  against how quickly a revocation takes effect. *Chapters 12A, 13 and 15.*
- A **refresh token** is for the AS only. It lets the client get new access tokens without sending the user back to
  sign in, so it is the most valuable thing a client holds. Current guidance is to **rotate** it — issue a new one on
  every use and invalidate the old — or to bind it to a key, so that a stolen copy is detected or useless (RFC 9700,
  the OAuth 2.0 security best current practice). *Chapters 10 and 14.*
- An **ID token** is for the client. It is a JWT that tells the client who signed in and how; it is never sent to an
  API. *Chapter 16.*

## OpenID Connect: the identity layer

A client asks for OpenID Connect by including the scope `openid`. The ID token it receives carries the issuer (`iss`),
a stable identifier for the user at that issuer (`sub`), the client it was issued to (`aud`), its issue and expiry times
(`iat`, `exp`), the `nonce` the client sent (to stop replay), the time of the authentication (`auth_time`) and two
claims that Part II uses constantly: **`acr`**, the *authentication context class* — the assurance level the
authentication met, such as an AAL2 profile — and **`amr`**, the *authentication methods* used, such as `hwk` (a
hardware key) or `pwd` (a password). A client can ask for a level with `acr_values` and for a recent authentication
with `max_age`. The identity provider publishes its endpoints and keys in a *discovery document* and a JSON Web Key Set
(JWKS), so clients can validate tokens without configuring keys by hand. *Chapter 16.*

## JWTs: what "signed" means

A JWT is three base64url-encoded parts separated by dots: a **header** (the algorithm, for example `ES256`, the key
identifier `kid`, and the token type `typ`), a **payload** of claims, and a **signature** over the first two parts,
made with the issuer's private key (JSON Web Signature, RFC 7515). Anyone can read the claims; only the issuer can
produce a valid signature. A JWT is trustworthy only after the recipient has checked, in this order: the algorithm is
one it expects for that issuer, the signature verifies with the issuer's published key, and the issuer, audience,
expiry and token type are the ones it requires. Most JWT vulnerabilities are a skipped step in that list. An
illustrative payload of an Enterprise One access token:

```json
{ "iss": "https://login.enterprise-one.example", "sub": "cust-4711", "aud": "https://api.enterprise-one.example/accounts",
  "client_id": "mobile-app", "scope": "accounts:read", "acr": "aal2", "iat": 1795400000, "exp": 1795400300 }
```

*Illustrative values — not a real token.* *Chapter 12A, with Lab 38.*

## The extensions Part II mentions

Part II's walkthroughs use several extensions before Part III explains them. In one line each:

| Name | What it does | Taught in |
|---|---|---|
| PAR — Pushed Authorization Requests (RFC 9126) | The client sends the authorization request to the AS directly and passes only a reference through the browser, so the request cannot be read or altered on the way | Chapter 14 |
| DPoP — Demonstrating Proof of Possession (RFC 9449) | The client proves, on every request, that it holds a private key the token is bound to, so a stolen access or refresh token cannot be replayed from elsewhere | Chapter 14 |
| mTLS-bound tokens (RFC 8705) | The same binding, to the client's TLS certificate | Chapters 14 and 34 |
| RAR — Rich Authorization Requests (RFC 9396) | A structured `authorization_details` object describes exactly what is approved — for example one payment of a stated amount to a stated payee — instead of a broad scope | Chapter 15 |
| Step-up (RFC 9470) | An API answers `401` with `error="insufficient_user_authentication"` and the `acr_values` or `max_age` it needs, and the client sends the user back to authenticate more strongly | Chapter 7 |
| CIBA — Client-Initiated Backchannel Authentication (OpenID) | The relying party asks the identity provider to authenticate the user on a separate device, such as a phone, without a browser redirect | Chapter 20 |
| BFF — Backend for Frontend (RFC 10017) | A browser application keeps tokens on its own server and gives the browser only a session cookie, so script injected into the page cannot steal them | Chapters 10 and 46 |
| Shared Signals and CAEP (OpenID) | Identity providers and applications exchange signed security events — a session revoked, a credential changed — so a revocation takes effect before tokens expire | Chapter 40A |

## Where Part II uses them

- **Chapter 5** shows a customer signing in with a passkey and later stepping up for a payment: the passkey sets
  `acr`, and the payments API demands a fresh AAL2 authentication with RFC 9470.
- **Chapter 7** builds adaptive authentication and step-up on the same `acr` and `max_age` mechanics.
- **Chapter 10** protects what happens after sign-in: cookies, BFF sessions, refresh-token rotation and DPoP binding,
  and revocation driven by CAEP events.

With these few pages you can read those walkthroughs as they are written, and Part III will fill in the details.
