"""Interactive figure data for Part III chapters 12A-20. Run: python3 publication/html/figures/src/part3_figs.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from figgen import cards, stepper  # noqa: E402

B, P, G = "bad", "part", "good"


def ch12a():
    rows = ["alg: none", "HS256 with the public key as secret", "kid path or SQL injection", "Embedded jwk or jku key",
            "ID token presented as access token", "Token for another API", "Expired or long-lived token", "ECDSA r = s = 0 signature"]
    cards("ch12a-attacks", "12A.3", "The JWT attack catalogue against three validators — choose a validator",
          "Eight JWT attacks and their outcome against a validator that trusts the header, one with only an algorithm allowlist, "
          "and the full validation algorithm. Only full validation blocks all eight.", rows, [
        ("Trusts the header", [
            (B, "The token says no signature is needed and the library agrees."),
            (B, "The library verifies an HMAC using the issuer's public key bytes, which the attacker also has."),
            (B, "kid=../../dev/null makes the key lookup return an empty secret; an injected query returns a chosen key."),
            (B, "The token carries the attacker's key, or points to the attacker's JWKS, and the library uses it."),
            (B, "Same issuer, same key, same audience: without typ checks the ID token passes as an API credential."),
            (B, "No audience check: a token minted for the cards API works at the payments API."),
            (B, "No time policy: a stolen token works for as long as the attacker likes."),
            (B, "On unpatched Java 15-18 the zero signature verifies for any payload.")]),
        ("Algorithm allowlist only", [
            (G, "none is not on the list."),
            (G, "HS256 is not on the list (if the list mixes HMAC and ES256, the attack returns)."),
            (P, "Outcome depends on how the key is looked up; an allowlist does not make kid safe."),
            (B, "The algorithm is allowed and the signature is valid — under the attacker's key."),
            (B, "Allowed algorithm, valid signature, wrong kind of token."),
            (B, "Allowed algorithm, valid signature, wrong audience."),
            (B, "Allowed algorithm, valid signature, no time policy."),
            (P, "Depends on the crypto library underneath; the allowlist does not help.")]),
        ("Full validation (12A.4.6)", [
            (G, "The header alg must equal the algorithm bound to the selected key."),
            (G, "The key k1 is bound to ES256; HS256 does not match."),
            (G, "kid only selects from an in-memory map; unknown kid is refused."),
            (G, "jku, x5u, jwk and x5c headers are refused; keys come from configuration."),
            (G, "typ must be at+jwt; ID tokens carry JWT or nothing."),
            (G, "aud must equal this API's identifier."),
            (G, "exp, nbf, iat with small leeway, and a maximum lifetime."),
            (G, "A patched library rejects out-of-range values; Lab 38 keeps the regression test.")])],
          group_label="Validator")


def ch13():
    cols = [("u", "Browser / user", "front channel"), ("c", "Client", "mobile app"), ("as", "Authorization server", "C-03"),
            ("rs", "Resource server", "C-18 + API")]
    code = [
        dict(f="c", t="c", l="state, code_verifier, challenge", k="1 Prepare",
             d="The client creates a random state and a random code verifier, and computes code_challenge = BASE64URL(SHA-256(verifier)). It keeps both for this transaction."),
        dict(f="c", t="u", l="302 to /authorize", k="2 Authorization request",
             d="The client sends the browser to the authorization endpoint with client_id, redirect_uri, scope, resource, state and the code challenge (S256). Everything here is visible to the browser.",
             m="GET /authorize?response_type=code&client_id=mobile-app&redirect_uri=https://app.enterprise-one.test/callback\n  &scope=accounts:read&state=Jb4X…&code_challenge=E9Mel…&code_challenge_method=S256"),
        dict(f="u", t="as", l="GET /authorize", k="3 Check request", warn=True,
             d="The AS must refuse an unknown client or a redirect_uri that is not an exact registered match — without redirecting. A loose match would let an attacker receive the code."),
        dict(f="as", t="as", l="authenticate, consent", k="4 Authenticate",
             d="The AS authenticates the user (passkey, Part II) and asks for consent if the client is not pre-approved. OAuth does not say how; that is the AS's business."),
        dict(f="as", t="u", l="302 redirect_uri?code&state&iss", k="5 Authorization response", warn=True,
             d="A single-use code valid for about a minute (illustrative), the state, and iss (RFC 9207). The code can leak through logs, Referer headers or a malicious app on the device; PKCE makes it useless without the verifier.",
             m="Location: https://app.enterprise-one.test/callback?code=SplxlO…&state=Jb4X…&iss=https://login.enterprise-one.test"),
        dict(f="u", t="c", l="callback", k="6 Client checks",
             d="The client checks that state matches the transaction it started (CSRF) and that iss is the AS it sent the user to (mix-up). Only then does it redeem the code."),
        dict(f="c", t="as", l="POST /token code + verifier", k="7 Token request",
             d="Back channel, direct TLS. grant_type=authorization_code, code, redirect_uri, code_verifier. A confidential client also authenticates (Chapter 14).",
             m="POST /token\ngrant_type=authorization_code&code=SplxlO…&redirect_uri=…&code_verifier=dBjftJeZ…"),
        dict(f="as", t="as", l="one-time, client, redirect, PKCE", k="8 Verify grant",
             d="Code exists, unexpired, unused (mark used first), issued to this client and redirect URI, SHA-256(verifier) equals the stored challenge. A replayed code revokes the tokens it produced."),
        dict(f="as", t="c", l="access + refresh token", k="9 Tokens",
             d="An access token (JWT, typ at+jwt, aud = the accounts API, five minutes) and a rotating refresh token for this client only.",
             m='{"access_token":"eyJ…","token_type":"Bearer","expires_in":300,"refresh_token":"8xLOx…","scope":"accounts:read"}'),
        dict(f="c", t="rs", l="GET /accounts Bearer …", k="10 Use",
             d="The resource server validates the token (Chapter 12A): signature, iss, aud, typ, exp, then scope. Bearer: whoever holds it can use it — Chapter 14 binds it to a key.")]
    device = [
        dict(f="c", t="as", l="POST /device_authorization", k="1 Start",
             d="An input-constrained device (TV, CLI) asks for a device code. No browser on this device.",
             m='{"device_code":"GmRhm…","user_code":"WDJB-MJHT","verification_uri":"https://login.enterprise-one.test/device","interval":5}'),
        dict(f="c", t="u", l="show user_code + URL", k="2 Display", warn=True,
             d="The device shows the short user code and the verification URL. Attack point: an attacker can start a flow and trick a victim into entering the attacker's code (device code phishing)."),
        dict(f="u", t="as", l="enter code, authenticate, approve", k="3 Second device",
             d="On a phone or laptop, the user signs in and approves. The verification page must show which client is asking."),
        dict(f="c", t="as", l="POST /token (device_code)", k="4 Poll",
             d="The device polls no faster than interval seconds. Too early: authorization_pending. Too fast: slow_down (add five seconds)."),
        dict(f="as", t="c", l="tokens", k="5 Tokens", d="After approval, the next poll returns tokens.")]
    cc = [
        dict(f="c", t="as", l="POST /token client_credentials", k="1 Authenticate",
             d="A confidential client authenticates (Private Key JWT or mTLS, Chapter 14) and asks for a token for itself. There is no user and no front channel."),
        dict(f="as", t="c", l="access token (sub = client)", k="2 Token", d="Scope limited to what the client is registered for; no refresh token is needed — the client simply asks again."),
        dict(f="c", t="rs", l="call API", k="3 Use", d="Machine-to-machine call (AF-13). Chapter 34 covers workload identity alternatives to static client keys.")]
    stepper("ch13-grants", "13.2", "OAuth grants step by step — choose a grant",
            "Four columns: browser, client, authorization server and resource server. The authorization code flow sends an authorization request through the browser, returns a single-use code to the registered redirect URI, and exchanges the code and PKCE verifier for tokens on a back channel. The device grant and client credentials grant are shown as alternatives.",
            cols, [("Authorization code + PKCE", code), ("Device grant", device), ("Client credentials", cc)], play_label="Play the grant")


def ch14():
    rows = ["Code interception on the device", "Redirect URI manipulation", "Login CSRF", "Mix-up between authorization servers",
            "Front-channel parameter tampering", "Stolen access token replayed", "Stolen refresh token", "Leaked client secret"]
    cards("ch14-profiles", "14.2", "OAuth attacks against three deployment profiles — choose a profile",
          "Eight OAuth attacks against the RFC 6749 baseline, a baseline with PKCE, exact redirect matching and state, and the modern "
          "profile with PAR, issuer identification, DPoP or mTLS and private_key_jwt. Only the modern profile blocks all eight.", rows, [
        ("RFC 6749 baseline (2012)", [
            (B, "A malicious app registered for the same custom scheme receives the code and redeems it."),
            (B, "Prefix or pattern matching lets the attacker choose a redirect under its control."),
            (B, "The attacker's own code is injected into the victim's browser; the victim works in the attacker's account."),
            (B, "A client using two authorization servers sends an honest AS's code to the attacker's AS."),
            (B, "Scope, redirect or resource parameters in the URL are altered before the AS sees them."),
            (B, "A bearer token copied from a log or a compromised integration works anywhere."),
            (B, "A long-lived refresh token works for the attacker until someone notices."),
            (B, "The client secret, copied from a repository or app binary, impersonates the client.")]),
        ("+ PKCE, exact redirect, state", [
            (G, "Without the code verifier the stolen code is useless."),
            (G, "Exact string matching: no redirect to unregistered URIs."),
            (G, "state ties the response to the browser session that started it."),
            (B, "Every check passes: state, PKCE and redirect are all correct — for the wrong AS."),
            (P, "PKCE limits the damage, but parameters remain visible and changeable in the browser."),
            (B, "Bearer tokens are still bearer tokens."),
            (P, "Rotation with reuse detection revokes the family when either party reuses a token — after the fact."),
            (B, "Shared secrets are still presented, and can still be replayed.")]),
        ("Modern profile (Ch. 14)", [
            (G, "PKCE, plus the code bound to the DPoP key (dpop_jkt)."),
            (G, "Exact matching; redirect registered and pushed via PAR."),
            (G, "state, and requests authenticated before the user sees them."),
            (G, "The client checks iss (RFC 9207) before redeeming any code."),
            (G, "PAR: the browser carries only client_id and a one-time request_uri."),
            (G, "cnf.jkt or cnf.x5t#S256: without the private key the token is refused."),
            (G, "Refresh tokens bound to the client's key (public) or to client authentication (confidential)."),
            (G, "private_key_jwt or mTLS: the AS stores only public keys; nothing to leak.")])],
          group_label="Deployment profile")


def ch15():
    cols = [("ag", "Agent", "C-35 assistant"), ("asa", "AS A", "C-17 exchange"), ("rs", "Payments API", "Enterprise One"),
            ("asb", "AS B", "partner bank"), ("rsb", "Partner API", "partner bank")]
    deleg = [
        dict(f="ag", t="ag", l="customer token + actor token", k="1 Inputs",
             d="The agent holds the customer's access token (aud = agent gateway, RAR for 120 EUR, may_act = this agent) and its own actor token derived from its SPIFFE identity."),
        dict(f="ag", t="asa", l="POST /token token-exchange", k="2 Exchange request",
             d="grant_type=urn:ietf:params:oauth:grant-type:token-exchange with subject_token, actor_token, audience = payments API, scope = payments:initiate.",
             m="grant_type=urn:ietf:params:oauth:grant-type:token-exchange\n&subject_token=eyJ…&subject_token_type=urn:ietf:params:oauth:token-type:access_token\n&actor_token=eyJ…&actor_token_type=urn:ietf:params:oauth:token-type:access_token\n&audience=https://api.enterprise-one.test/payments&scope=payments:initiate"),
        dict(f="asa", t="asa", l="audience, policy, may_act, scope", k="3 Policy", warn=True,
             d="Attack point: an exchange that accepts any token and issues any audience launders privilege. C-17 checks that the subject token was addressed to this client, that the target is allowed, that may_act names this actor, and intersects scopes."),
        dict(f="asa", t="ag", l="token: sub, act, aud, RAR", k="4 Delegated token",
             d="sub = customer, act = {sub: agent}, aud = payments API, authorization_details unchanged, five-minute lifetime.",
             m='{"sub":"cust-4711","act":{"sub":"spiffe://prod.enterprise-one.example/agent/assistant"},\n "aud":"https://api.enterprise-one.test/payments","scope":"payments:initiate","authorization_details":[…]}'),
        dict(f="ag", t="rs", l="POST /payments", k="5 Call",
             d="The payments API checks audience, sender-constraint, the actor against the agent registry, and that the payment equals the RAR object. Audit records name both customer and agent.")]
    chain = [
        dict(f="ag", t="asa", l="exchange: audience = AS B", k="1 Ask domain A",
             d="The agent needs the customer's account at a partner bank. It asks its own AS for a grant usable at the partner's AS."),
        dict(f="asa", t="ag", l="JWT grant (aud = AS B, 60 s)", k="2 Grant",
             d="AS A issues a short-lived JWT authorization grant: iss = AS A, sub = customer, aud = AS B only, narrowed scope."),
        dict(f="ag", t="asb", l="POST /token jwt-bearer", k="3 Present to domain B",
             d="grant_type=urn:ietf:params:oauth:grant-type:jwt-bearer&assertion=eyJ… (RFC 7523)."),
        dict(f="asb", t="asb", l="trust, sole aud, one-time, map", k="4 Domain B decides", warn=True,
             d="Attack point: a foreign grant is input, not authority. AS B checks that AS A is a trusted issuer, that it is the sole audience, that the grant is unexpired and unused, maps the foreign subject to a local account and caps scope by its own ceiling."),
        dict(f="asb", t="ag", l="domain-B access token", k="5 Local token", d="AS B issues its own access token for its API, with its own subject and scope."),
        dict(f="ag", t="rsb", l="GET /accounts", k="6 Call", d="The partner API sees only a token from its own AS.")]
    stepper("ch15-exchange", "15.2", "Delegation by token exchange and cross-domain identity chaining — choose a flow",
            "Five columns: the agent, Enterprise One's token exchange service, the payments API, the partner bank's authorization server and its API. In delegation, the agent exchanges the customer's token and its own actor token for a payments-API token that records the agent as actor. In chaining, the agent obtains a JWT grant for the partner's authorization server, which validates it and issues its own token.",
            cols, [("Delegation (act)", deleg), ("Cross-domain chaining", chain)], play_label="Play the flow")


def ch16():
    cols = [("u", "Browser", "user"), ("rp", "Relying party", "web banking BFF"), ("op", "OpenID Provider", "C-03")]
    code = [
        dict(f="rp", t="op", l="discovery + JWKS (cached)", k="1 Bootstrap",
             d="Once, not per login: the RP fetches /.well-known/openid-configuration, checks issuer equals the configured value exactly, and caches the JWKS."),
        dict(f="rp", t="u", l="302 /authorize scope=openid", k="2 Authentication request",
             d="scope=openid profile, nonce (per request), state, PKCE challenge, acr_values, optionally max_age. Pushed via PAR at Enterprise One.",
             m="GET /authorize?response_type=code&client_id=web-banking&scope=openid%20profile\n  &redirect_uri=…&state=af0i…&nonce=n-0S6…&code_challenge=…&code_challenge_method=S256&acr_values=aal2"),
        dict(f="u", t="op", l="authenticate (passkey)", k="3 Authenticate",
             d="The OP authenticates the user, records auth_time, acr and amr, and creates its own OP session (sid)."),
        dict(f="op", t="u", l="302 redirect_uri?code&state&iss", k="4 Code", d="Only a code returns through the browser."),
        dict(f="u", t="rp", l="callback", k="5 Response checks", d="state and iss checked before anything else (Chapter 14)."),
        dict(f="rp", t="op", l="POST /token code + verifier", k="6 Token request", d="Back channel; the BFF authenticates with private_key_jwt."),
        dict(f="op", t="rp", l="id_token + access_token", k="7 Tokens",
             d="The ID token is for the RP (aud = web-banking); the access token is for UserInfo and APIs.",
             m='{"iss":"https://login.enterprise-one.test","sub":"pw-8f3a…","aud":"web-banking","exp":…,"iat":…,\n "auth_time":…,"nonce":"n-0S6…","acr":"aal2","amr":["hwk","user"],"sid":"sid-1","at_hash":"77QmUP…"}'),
        dict(f="rp", t="rp", l="validate (Listing 16.1)", k="8 Validate", warn=True,
             d="Attack point: iss exact, aud contains client and azp if several, signature with cached key, exp and iat, nonce equals the request's, acr and auth_time meet policy, at_hash binds the access token. Skipping nonce or aud lets injected or foreign tokens in."),
        dict(f="rp", t="u", l="session cookie, account = (iss, sub)", k="9 Session",
             d="The RP creates its own session (Chapter 10), indexed by sid for back-channel logout. The account key is (iss, sub), never e-mail.")]
    implicit = [
        dict(f="rp", t="u", l="302 /authorize response_type=id_token token", k="1 Request", d="Historical: tokens requested directly from the authorization endpoint."),
        dict(f="u", t="op", l="authenticate", k="2 Authenticate", d="As before."),
        dict(f="op", t="u", l="302 …#id_token=…&access_token=…", k="3 Tokens in the fragment", warn=True,
             d="Attack point: tokens in the URL fragment reach browser history, scripts on the page and, through open redirects, attackers. No client authentication, no PKCE, no refresh tokens."),
        dict(f="u", t="u", l="JavaScript validates", k="4 Browser validates", d="The SPA validates the ID token itself. RFC 9700 discourages this flow; RFC 10017 recommends a BFF or code flow with PKCE instead.")]
    stepper("ch16-signin", "16.1", "OpenID Connect sign-in — choose a flow",
            "Three columns: browser, relying party and OpenID Provider. In the authorization code flow the RP sends an authentication request with nonce, receives a code through the browser, redeems it on the back channel for an ID token and access token, validates the ID token and creates a session keyed by issuer and subject. The historical implicit flow returned tokens in the URL fragment.",
            cols, [("Authorization code flow", code), ("Implicit flow (historical)", implicit)], play_label="Play the sign-in")


def ch17():
    rows = ["Onboarding a new partner", "Compromise of the central element", "Key rollover", "Ending one partner",
            "Per-partner policy", "Protocol translation"]
    T = {"good": "strength", "part": "trade-off", "bad": "weakness"}
    cards("ch17-topologies", "17.2", "Federation topologies compared — choose a topology",
          "Bilateral, broker (hub and spoke) and multilateral federation compared on six properties: onboarding, compromise of a "
          "central element, key rollover, ending one partner, per-partner policy and protocol translation.", rows, [
        ("Bilateral", [
            (B, "Every SP configures every IdP it accepts: n x m relationships to create, test and maintain."),
            (G, "No central element to compromise; a breach stays within one relationship."),
            (P, "Each relationship rolls keys separately; easy to miss one."),
            (B, "Removing a partner means finding and changing every SP that trusts it."),
            (P, "Policy lives in each SP; consistent only by discipline."),
            (B, "None: both sides must speak the same protocol.")]),
        ("Broker (hub and spoke)", [
            (G, "One relationship at the hub per partner; applications trust only the broker."),
            (B, "The broker's key or admin console is a master key to every downstream application: tier-0."),
            (P, "Per partner, but in one place with one set of tooling and alerts."),
            (G, "Disable at the hub; sessions and tokens can be ended centrally (Lab 08)."),
            (G, "Domains, attribute release, role allowlists and assurance caps enforced consistently."),
            (G, "SAML or OIDC upstream, OIDC downstream; legacy protocols contained at the edge.")]),
        ("Multilateral (aggregate)", [
            (G, "The federation operator vets and registers a member once for everyone."),
            (B, "A forged or compromised aggregate signature affects every member that consumes it."),
            (G, "Members publish new keys in their metadata; aggregates propagate them on refresh."),
            (P, "The operator removes the entity; each member is safe only after its next verified refresh."),
            (P, "Entity categories and attribute bundles; little room for bilateral exceptions."),
            (B, "None: members must support the federation's protocol profile.")])],
          group_label="Topology", tags=T, summary=["strengths", "trade-offs", "weaknesses"])


def ch18():
    cols = [("c", "Client", "workstation / user"), ("kdc", "KDC", "domain controller (AS + TGS)"), ("s", "Service", "HTTP/reports (svc account)")]
    normal = [
        dict(f="c", t="kdc", l="AS-REQ + pre-auth", k="1 AS-REQ",
             d="The client proves knowledge of the password: a timestamp sealed with the key derived from the user's password (pre-authentication)."),
        dict(f="kdc", t="c", l="AS-REP: TGT + session key", k="2 TGT",
             d="The TGT is sealed with the realm's krbtgt key, which only KDCs hold; the session key is sealed with the user's key."),
        dict(f="c", t="kdc", l="TGS-REQ: TGT + authenticator + SPN", k="3 TGS-REQ",
             d="To reach a service the client sends the TGT, a fresh authenticator sealed with the TGT session key, and the SPN."),
        dict(f="kdc", t="c", l="TGS-REP: service ticket", k="4 Service ticket",
             d="The service ticket is sealed with the service account's long-term key. The KDC does not check whether the user may use the service; the service decides."),
        dict(f="c", t="s", l="AP-REQ: ticket + authenticator", k="5 AP-REQ",
             d="The service opens the ticket with its own key (keytab), checks the authenticator time (skew limit) and its replay cache. It never contacts the KDC."),
        dict(f="s", t="c", l="AP-REP (mutual auth, optional)", k="6 Done", d="Optionally the service proves itself back. Single sign-on: no password was sent to the service.")]
    roast = [
        dict(f="c", t="kdc", l="log on as any user", k="1 Foothold", d="The attacker controls any domain account, for example through phishing."),
        dict(f="c", t="kdc", l="TGS-REQ for many SPNs", k="2 Ask for tickets", warn=True,
             d="Attack point: any authenticated user may request a ticket for any SPN. The attacker requests tickets for service accounts that have SPNs."),
        dict(f="kdc", t="c", l="tickets sealed with service keys", k="3 Receive", d="Each ticket is sealed with a key derived from the service account's password."),
        dict(f="c", t="c", l="offline password guessing", k="4 Crack offline", warn=True,
             d="Attack point: no further KDC traffic. A human-chosen password falls to a wordlist (Lab 49); a gMSA's long random key does not."),
        dict(f="c", t="s", l="use cracked service account", k="5 Use", d="Service accounts are often privileged. Defences: gMSA, AES only, monitoring of bulk ticket requests.")]
    golden = [
        dict(f="kdc", t="kdc", l="krbtgt key stolen from a DC", k="1 Tier-0 compromise", warn=True,
             d="Attack point: with domain-controller access (or replication rights) the attacker extracts the krbtgt key."),
        dict(f="c", t="c", l="forge TGT for any user", k="2 Forge", d="Offline, the attacker seals a TGT for Administrator (or anyone) with the stolen key."),
        dict(f="c", t="kdc", l="TGS-REQ with forged TGT", k="3 Present", d="The TGS opens it with the krbtgt key and cannot distinguish it from a real one."),
        dict(f="kdc", t="c", l="service tickets as that user", k="4 Tickets", d="The attacker receives tickets for any service as the impersonated user (Lab 49)."),
        dict(f="c", t="s", l="access anything", k="5 Recover", d="Recovery: rebuild trust in domain controllers and rotate krbtgt twice (waiting for replication and ticket lifetimes between rotations).")]
    stepper("ch18-kerberos", "18.2", "Kerberos exchanges and the attacks on them — choose a scenario",
            "Three columns: client, key distribution center and service. In a normal logon the client obtains a ticket-granting ticket sealed with the krbtgt key, then a service ticket sealed with the service account's key, and presents it to the service. Kerberoasting requests service tickets and guesses weak service passwords offline. A golden ticket is a TGT forged with a stolen krbtgt key.",
            cols, [("Normal logon", normal), ("Kerberoasting", roast), ("Golden ticket", golden)], play_label="Play the scenario")


def ch19():
    cols = [("hr", "HR system", "C-12 source"), ("iga", "IGA", "C-11 policy"), ("app", "Application", "SCIM service provider"),
            ("idp", "IdP / signals", "C-01, C-30")]
    joiner = [
        dict(f="hr", t="iga", l="new hire E100, start date", k="1 Hire", d="HR records the hire. HR is the authoritative source: no account exists without an HR (or contract) record."),
        dict(f="iga", t="iga", l="birthright access: dept-treasury-ops", k="2 Policy", d="IGA computes birthright access from department and role, and queues requests for anything else."),
        dict(f="iga", t="app", l="POST /Users (externalId E100)", k="3 Create",
             d="The SCIM client creates the user with externalId = employee number, enterprise attributes and active: true.",
             m='POST /Users\n{"schemas":["urn:ietf:params:scim:schemas:core:2.0:User","urn:…:enterprise:2.0:User"],\n "userName":"ada@enterprise-one.example","externalId":"E100","active":true,…}'),
        dict(f="app", t="iga", l="201 Created (id, meta.version)", k="4 Response", d="The service provider assigns id and returns meta with location and ETag. The client stores the id for later PATCH calls."),
        dict(f="iga", t="app", l="PATCH /Groups/{dept} add member", k="5 Groups", d="Membership in the department group grants birthright access in the application.")]
    mover = [
        dict(f="hr", t="iga", l="E100 moves treasury → risk", k="1 Change", d="A department change in HR."),
        dict(f="iga", t="app", l="PATCH /Users replace department", k="2 Update", d="Attributes follow the source; If-Match with the stored ETag avoids overwriting concurrent changes."),
        dict(f="iga", t="app", l="PATCH /Groups/{old} remove member", k="3 Remove old access", warn=True,
             d="Attack point (by omission): the step most often missed. Without it, movers accumulate access from every past role — privilege creep."),
        dict(f="iga", t="app", l="PATCH /Groups/{new} add member", k="4 Add new access", d="Birthright access for the new department."),
        dict(f="iga", t="iga", l="review non-birthright access", k="5 Review", d="Requested access from the old role goes to its owner for review (Chapter 42).")]
    leaver = [
        dict(f="hr", t="iga", l="E100 terminated", k="1 Termination", d="HR records the termination, ideally before the last day ends."),
        dict(f="iga", t="app", l="PATCH active: false", k="2 Deactivate", d="Deactivate in every application; deletion follows after the retention period."),
        dict(f="iga", t="idp", l="revoke sessions and refresh tokens", k="3 Revoke", warn=True,
             d="Attack point: a disabled account may still have live sessions, refresh tokens or personal access tokens. Revocation must happen in the same operation."),
        dict(f="idp", t="app", l="CAEP session-revoked event", k="4 Signal", d="Applications subscribed to Shared Signals end sessions immediately instead of at expiry (Chapter 40A)."),
        dict(f="app", t="iga", l="reconciliation: no orphan", k="5 Verify", d="Reconciliation reads confirm no active account remains without an HR record; the evidence is kept per leaver and application.")]
    stepper("ch19-jml", "19.2", "Joiner, mover and leaver as SCIM operations — choose an event",
            "Four columns: HR system, IGA, application and identity provider with shared signals. A joiner is created by SCIM POST and added to the department group. A mover has attributes replaced, the old group removed and the new group added. A leaver is deactivated, sessions and tokens are revoked and a CAEP event is sent.",
            cols, [("Joiner", joiner), ("Mover", mover), ("Leaver", leaver)], play_label="Play the event")


def ch20():
    cols = [("rp", "Resolver", "C-06 broker (RP)"), ("op", "Partner OP", "leaf"), ("int", "Intermediate", "banking association"),
            ("ta", "Trust anchor", "financial federation"), ("tmi", "Trust mark issuer", "certification body")]
    steps = [
        dict(f="rp", t="op", l="GET /.well-known/openid-federation", k="1 Leaf configuration",
             d="The resolver fetches the partner OP's Entity Configuration: self-signed, typ entity-statement+jwt, with metadata, jwks, authority_hints and trust_marks. Nothing in it is trusted yet.",
             m='{"iss":"https://op.partner-bank.example","sub":"https://op.partner-bank.example",\n "authority_hints":["https://int.banks.finance-federation.example"],"jwks":{…},"metadata":{"openid_provider":{…}}}'),
        dict(f="rp", t="int", l="configuration + fetch?sub=OP", k="2 Superior's statement",
             d="From the intermediate: its own configuration, and from its federation_fetch_endpoint a Subordinate Statement about the OP carrying the OP's keys as the intermediate knows them, plus metadata_policy."),
        dict(f="rp", t="ta", l="configuration + fetch?sub=intermediate", k="3 Anchor's statement",
             d="From the trust anchor: its configuration (with trust_mark_issuers) and its statement about the intermediate, with the intermediate's keys, policy and constraints such as max_path_length."),
        dict(f="rp", t="rp", l="verify top-down", k="4 Validate the chain", warn=True,
             d="Attack point: the anchor's configuration is verified with keys configured out of band; each statement with the keys its superior vouched for; finally the OP's own configuration with the key the intermediate vouched for. A hijacked OP web server cannot pass this step."),
        dict(f="rp", t="rp", l="merge policies, apply to OP metadata", k="5 Metadata policy",
             d="Anchor and intermediate policies merge (subset_of intersects; conflicting values invalidate the chain) and apply to the OP's metadata: implicit grant and client_secret_basic removed, PAR required."),
        dict(f="rp", t="tmi", l="trust mark: authorised issuer?", k="6 Trust marks",
             d="The OP's FAPI 2.0 conformance mark is accepted only because the anchor lists this issuer for that trust_mark_type, the mark names this OP, and it has not expired."),
        dict(f="rp", t="op", l="use resolved metadata", k="7 Use", d="The broker uses only the resolved metadata, caches the chain until its earliest exp, and re-resolves after that.")]
    stepper("ch20-trustchain", "20.1", "Resolving a trust chain in OpenID Federation",
            "Five columns: the resolver, the partner OP, an intermediate, the trust anchor and a trust mark issuer. The resolver fetches the OP's configuration, the intermediate's and anchor's subordinate statements, verifies them from the anchor down with vouched-for keys, applies merged metadata policy and checks trust marks against the anchor's authorised issuers.",
            cols, [("Trust chain resolution", steps)], play_label="Resolve the chain")


if __name__ == "__main__":
    for name in sys.argv[1:] or [n for n in dir() if n.startswith("ch")]:
        globals()[name]()
