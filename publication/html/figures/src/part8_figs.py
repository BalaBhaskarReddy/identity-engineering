"""Interactive figure data for Part VIII chapters 45-48. Run: python3 publication/html/figures/src/part8_figs.py [chNN ...]"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from figgen import cards, stepper  # noqa: E402

B, P, G = "bad", "part", "good"


def ch45():
    cols = [("app", "Mobile app", "client, DPoP key"), ("gw", "API gateway", "C-18, AZ-01"),
            ("svc", "Accounts service", "re-validates"), ("pdp", "Policy decision", "C-15, AZ-02"), ("log", "Decision log", "C-38")]
    permit = [
        dict(f="app", t="gw", l="GET /accounts/acc-1 + DPoP-bound token", k="1 Request",
             m="Authorization: DPoP eyJ...   (illustrative value - not a real credential)\nDPoP: eyJ...{htm: GET, htu: .../accounts/acc-1, ath}"),
        dict(f="gw", t="gw", l="typ, alg, sig, iss, aud, exp, cnf.jkt, scope", k="2 Admission",
             d="The gateway validates the token completely and checks the DPoP proof against cnf.jkt; scope accounts:read admits the route. It strips identity headers and forwards a transaction token."),
        dict(f="gw", t="svc", l="request + Txn-Token (sub, client, context)", k="3 Forward"),
        dict(f="svc", t="pdp", l="AuthZEN: cust-1 read account:acc-1 (owner cust-1)", k="4 Ask",
             d="Only the service has the object's owner and delegates. The gateway could not have made this decision."),
        dict(f="pdp", t="svc", l="permit (policy rev 41)", k="5 Decide"),
        dict(f="svc", t="app", l="200, filtered fields (no risk_score)", k="6 Respond",
             d="Response filtering is property-level authorization on the way out (API3)."),
        dict(f="svc", t="log", l="jti, sub, client, route, permit, rev 41", k="7 Record", d="The decision is logged; the token is not."),
    ]
    bola = [
        dict(f="app", t="gw", l="GET /accounts/acc-2 (same valid token)", k="1 Probe",
             d="A scraper with a stolen but valid token for cust-1 tries someone else's account."),
        dict(f="gw", t="svc", l="token valid, scope valid: admitted", k="2 Gateway passes", warn=True,
             d="Attack point: everything the gateway can check is in order. Scopes do not name objects."),
        dict(f="svc", t="pdp", l="cust-1 read account:acc-2 (owner cust-2)", k="3 Ask"),
        dict(f="pdp", t="svc", l="deny: not owner, not delegate (BOLA)", k="4 Deny"),
        dict(f="svc", t="app", l="404 (does not confirm acc-2 exists)", k="5 Respond"),
        dict(f="svc", t="log", l="deny + reason; 5 in a row -> 429; C-29 alert", k="6 Detect",
             d="Sequential denies from one jti are the BOLA-probe signature; the client-and-route limit slows the walk."),
    ]
    replay = [
        dict(f="app", t="gw", l="token minted for the statements API", k="1 Replay",
             d="A token stolen from another API, or issued for it, is presented to the accounts API."),
        dict(f="gw", t="gw", l="aud != https://api.../accounts", k="2 Audience check", warn=True,
             d="Attack point closed: audience is the API's name tag (RFC 8707). Without this check every API accepts every token."),
        dict(f="gw", t="app", l='401 invalid_token, resource_metadata="..."', k="3 Refuse",
             m='WWW-Authenticate: Bearer resource_metadata="https://api.enterprise-one.example/.well-known/oauth-protected-resource/accounts", error="invalid_token"'),
        dict(f="gw", t="log", l="401 invalid_token logged with client_id", k="4 Record"),
    ]
    stepper("ch45-request", "45.1", "An API request through gateway and service: permit, BOLA attempt and wrong-audience replay",
            "Five columns: mobile app, API gateway, accounts service, policy decision service and decision log. The first flow "
            "shows a permitted read: complete token validation at the gateway, a transaction token to the service, an object-level "
            "decision, a filtered response and a logged decision. The second shows a valid token used to probe another customer's "
            "account: the gateway admits it, the policy denies it as BOLA, the service answers 404 and the pattern is detected. The "
            "third shows a token for another API refused at the gateway for its audience.",
            cols, [("Permitted read", permit), ("BOLA attempt", bola), ("Wrong-audience replay", replay)], play_label="Play the request")

    rows = ["BOLA: valid token, someone else's account (API1)", "Token minted for another API (API2)",
            "Mass assignment: PATCH overdraft_limit (API3)", "Customer token calls an admin function (API5)",
            "Bot changes payees 200 times a day (API6)", "Forgotten endpoint on a dormant subdomain (API9)"]
    cards("ch45-owasp", "45.2", "Three API designs against six OWASP 2023 failures — choose a design",
          "Six API failures from the OWASP API Security Top 10 2023 evaluated for three designs: gateway-only authorization with "
          "scopes, gateway plus service-level decisions, and the full design with property allow-lists, separate admin audiences, "
          "business-flow limits and inventory reconciliation. Only the full design blocks all six.",
          rows, [
              ("Gateway only (scopes)", [
                  (B, "The gateway sees a valid token with accounts:read; it has no idea who owns acc-2."),
                  (G, "Audience check at the gateway refuses it."),
                  (B, "The gateway forwards the body; the service writes whatever it receives."),
                  (P, "Blocked only if admin routes need a scope customers never get; one misconfigured client and it is open."),
                  (B, "Each call is individually valid."),
                  (B, "Not behind the gateway at all.")]),
              ("+ service-level decision", [
                  (G, "The service asks C-15: not owner, not delegate. 404."),
                  (G, "Refused at the gateway; the service re-validates as well."),
                  (B, "The policy checks the object, not the fields being written."),
                  (G, "Operator role required by policy; separate admin audience."),
                  (P, "Per-request decisions permit each change; only per-client limits slow it."),
                  (B, "Still not behind the gateway; no decision is ever asked.")]),
              ("+ property rules, inventory, flow limits", [
                  (G, "Same object-level decision, logged with reason; probing detected."),
                  (G, "Refused; logged as invalid_token."),
                  (G, "overdraft_limit is not in the writable allow-list: refused, not ignored."),
                  (G, "Admin API has its own audience behind the workforce proxy; policy requires the role."),
                  (G, "Per-subject business-flow limit plus step-up on payee changes."),
                  (G, "Daily reconciliation finds routes not in the gateway; admission control refuses unregistered services.")])],
          group_label="API design", tags={"bad": "exposed", "part": "limited", "good": "blocked"},
          summary=["blocked", "limited", "exposed"])



def ch46():
    rows = ["Injected script in the page (XSS or compromised dependency)", "Infostealer copies browser or app storage",
            "Malicious app registers the same redirect", "Login page shown in an embedded web view",
            "Repackaged client calls the API with real tokens", "Device lost while signed in"]
    cards("ch46-clients", "46.2", "Three client designs against six client-side attacks — choose a design",
          "Six client-side attacks evaluated for three designs: a single-page application holding tokens in browser storage, "
          "the same application behind a Backend-for-Frontend, and Enterprise One's native app using the system browser, a "
          "hardware keystore, DPoP-bound tokens and app attestation. The token-holding SPA loses tokens to script and "
          "infostealers; the BFF confines script to hijacking while the page is open; the native design blocks or flags the rest.",
          rows, [
              ("SPA, tokens in browser", [
                  (B, "Script reads localStorage and sends the refresh token away; it is redeemed from the attacker's machine (Lab 48)."),
                  (B, "Tokens copied from the profile are replayed until they expire or rotate."),
                  (P, "Not applicable to a web origin; the redirect goes to the SPA's own https URL."),
                  (P, "Not applicable: the browser shows the IdP's real origin."),
                  (B, "Any script can call the API with a stolen token; nothing distinguishes it."),
                  (P, "Session lasts until token expiry unless the user revokes it from another device.")]),
              ("SPA + BFF", [
                  (P, "Nothing to steal: tokens stay server-side and the cookie is HttpOnly. Script can still drive the app while open (client hijacking); step-up stops large payments."),
                  (P, "The session cookie can be replayed until it expires; device-bound sessions (DBSC) narrow this."),
                  (P, "Not applicable: the BFF is a confidential web client."),
                  (P, "Not applicable."),
                  (G, "The BFF is the only OAuth client; there is no client token to repackage."),
                  (G, "Revoke the session from another device; the BFF revokes the refresh token.")]),
              ("Native app: system browser, keystore, DPoP, attestation", [
                  (G, "No page script holds tokens; login happens in the system browser."),
                  (G, "Tokens are bound to a non-exportable keystore key: copies are useless elsewhere."),
                  (G, "Verified App Links / Universal Links route the response only to the verified app."),
                  (G, "Refused by design: RFC 8252 forbids embedded user-agents for authorization."),
                  (G, "Attestation fails for the repackaged build; the risk engine demands step-up or refuses."),
                  (G, "Revoke the token family and deregister the DPoP key from the web.")])],
          group_label="Client design", tags={"bad": "attacker wins", "part": "limited", "good": "blocked"})


def ch47():
    cols = [("gw", "Gateway / caller", "C-18 or workload"), ("tts", "Token service", "C-17 or SPIRE"),
            ("svc", "Service A", "payments"), ("far", "Next hop", "ledger, partner AS, cloud STS"), ("api", "Target", "ledger, partner API, cloud API")]
    inside = [
        dict(f="gw", t="gw", l="validate customer access token (AZ-01)", k="1 Entry"),
        dict(f="gw", t="tts", l="mint Txn-Token: txn, sub, scope, rctx, tctx", k="2 Txn-Token",
             m='{"txn":"7f3c...","sub":"cust-1","scope":"payments:initiate","aud":"prod.enterprise-one.example",\n "tctx":{"amount":2000,"payee_hash":"..."}}  (illustrative)'),
        dict(f="gw", t="svc", l="mTLS (gateway SVID) + Txn-Token", k="3 First hop",
             d="Two identities: the peer (SVID over mTLS) and the request context (Txn-Token). The customer's access token stops here."),
        dict(f="svc", t="far", l="mTLS (payments SVID) + same Txn-Token, Region A -> B", k="4 Cross-Region hop",
             d="Same trust domain, nested SPIRE servers: the ledger in Region B validates with the shared bundle and cached keys, without calling Region A."),
        dict(f="far", t="far", l="mesh: peer may POST /entries; policy: entry = tctx", k="5 Decide",
             d="Peer check alone would make payments a confused deputy; context check alone would let any workload replay an observed Txn-Token."),
    ]
    partner = [
        dict(f="svc", t="tts", l="token exchange: subject = Txn context, audience = partner AS", k="1 Ask for a grant",
             d="C-17 checks that payments may chain to this partner, for this scope."),
        dict(f="tts", t="svc", l="JWT authorization grant (aud = FraudScore AS, one-time jti)", k="2 Grant"),
        dict(f="svc", t="far", l="RFC 7523 jwt-bearer grant + mTLS client auth", k="3 Present", warn=True,
             d="Attack point: a replayed or mis-addressed grant. The partner AS accepts it only if the issuer is trusted, the audience is exactly itself and the jti is unused."),
        dict(f="far", t="svc", l="partner access token, 5 min, bound to the client certificate", k="4 Partner token"),
        dict(f="svc", t="api", l="score request with partner token", k="5 Call",
             d="No Enterprise One access token or Txn-Token leaves the trust domain."),
    ]
    cloud = [
        dict(f="gw", t="tts", l="workload fetches JWT-SVID (aud = Entra token exchange)", k="1 Own identity",
             d="The regulatory-reporting workload on EKS holds no secret for the other cloud."),
        dict(f="gw", t="far", l="client_credentials with JWT-SVID as client assertion", k="2 Federate"),
        dict(f="far", t="far", l="federated credential: issuer, subject (SPIFFE ID), audience must match", k="3 Check", warn=True,
             d="Attack point: trusting a whole issuer. The credential pins one SPIFFE ID; any other workload from the same issuer is refused."),
        dict(f="far", t="gw", l="access token for the reporting API (short-lived)", k="4 Local token"),
        dict(f="gw", t="api", l="call the Microsoft-hosted reporting API", k="5 Call"),
    ]
    stepper("ch47-chain", "47.1", "Identity across hops: Txn-Tokens inside the trust domain, chaining to a partner, federation to another cloud",
            "Five columns: gateway or calling workload, token service, payments service, the next hop and the target. The first flow "
            "carries a transaction token with a service identity across services and Regions inside one trust domain. The second "
            "obtains a one-time JWT authorization grant from the token exchange service and redeems it at a partner's "
            "authorization server. The third federates a SPIFFE workload identity into another cloud with a pinned subject.",
            cols, [("Inside the trust domain", inside), ("To a partner", partner), ("To another cloud", cloud)], play_label="Play the hops")

    rows = ["A compromised internal service replays what it receives", "A downstream service must know the customer",
            "Confused deputy: service uses its own privilege for the caller", "A partner receives Enterprise One tokens",
            "Audit must join all hops of one payment", "Latency and AS dependency per hop"]
    cards("ch47-propagation", "47.2", "Four identity-propagation designs against six distributed failures — choose a design",
          "Six distributed identity concerns evaluated for four designs: forwarding the user's access token, service identity only, "
          "token exchange on every hop, and Enterprise One's design of transaction tokens with workload identities inside the trust "
          "domain and exchange only at the edges. Only the last handles all six.",
          rows, [
              ("Forward the user token", [
                  (B, "The same token works at every API that accepts its audience: replayable."),
                  (G, "The subject is there."),
                  (P, "The receiver knows the user, but nothing records which service acted."),
                  (B, "The partner holds a token that may work at Enterprise One's APIs."),
                  (P, "jti joins hops, but intermediate actors are invisible."),
                  (G, "No extra calls.")]),
              ("Service identity only", [
                  (P, "No user tokens to steal, but the service's own identity is powerful."),
                  (B, "Lost: the ledger cannot tell whose payment this is."),
                  (B, "Classic confused deputy: payments acts with its full privilege."),
                  (P, "Not applicable: partners see only service credentials."),
                  (B, "Logs show services, not customers."),
                  (G, "No extra calls.")]),
              ("Exchange on every hop", [
                  (P, "Each token is audience-bound to one hop; still a user token per hop."),
                  (G, "sub preserved; act records the chain."),
                  (G, "The AS narrows scope per hop."),
                  (G, "The partner gets its own token via chaining."),
                  (G, "act chain and jti join the hops."),
                  (B, "An AS round-trip on every hop: latency and an availability dependency.")]),
              ("Txn-Token + SVID, exchange at edges", [
                  (G, "Txn-Tokens are immutable, 60-second, single-request context; user tokens stop at the edge."),
                  (G, "sub and context in the Txn-Token."),
                  (G, "Peer check plus context check at every service."),
                  (G, "Identity chaining at the edge; nothing internal crosses."),
                  (G, "txn joins every hop; SPIFFE IDs identify each actor."),
                  (P, "One mint per request at the edge; exchanges only when leaving the domain.")])],
          group_label="Propagation design", tags={"bad": "exposed", "part": "limited", "good": "works"},
          summary=["works", "limited", "exposed"])


def ch48():
    cols = [("user", "User", "partner or attacker"), ("idp", "IdP", "partner's or a large IdP"), ("broker", "Broker", "C-06"),
            ("portal", "Partner portal", "tenant resolution"), ("fga", "OpenFGA", "C-16, AZ-10")]
    signin = [
        dict(f="user", t="portal", l="bo@acme.example", k="1 Home-realm discovery",
             d="The typed domain is only a hint: it routes the sign-in to the IdP of the tenant that verified acme.example."),
        dict(f="user", t="idp", l="authenticate at Acme's IdP (MFA)", k="2 Partner authenticates"),
        dict(f="idp", t="broker", l="assertion: iss = Acme IdP, sub, amr = [pwd, mfa]", k="3 Assertion"),
        dict(f="broker", t="portal", l="portal token (iss = Acme issuer, sub, amr)", k="4 Token"),
        dict(f="portal", t="portal", l="issuer -> tenant acme; verify with Acme's key; key (iss, sub)", k="5 Resolve tenant",
             d="The tenant comes from the verified issuer, configured at onboarding - not from the e-mail, URL or a request field."),
        dict(f="portal", t="fga", l="check bo can_view settlement_report:acme-2026-11", k="6 Authorize", m="allowed (member of tenant:acme)"),
        dict(f="portal", t="fga", l="check bo can_view settlement_report:globex-2026-11", k="7 Isolation", m="denied: no path through tenant:globex"),
    ]
    anytenant = [
        dict(f="user", t="idp", l="attacker signs in in their own free directory", k="1 Own directory",
             d="Large IdPs host millions of directories; anyone can create one."),
        dict(f="idp", t="portal", l="token for the portal audience, validly signed", k="2 Valid token", warn=True,
             d="Attack point: signature and audience are correct. An application that stops here accepts any tenant (the BingBang failure)."),
        dict(f="portal", t="portal", l="issuer / tenant not onboarded -> refuse", k="3 Registry check",
             d="Lab 51: test_unknown_issuer_refused. The deny is logged with the unknown issuer."),
    ]
    support = [
        dict(f="user", t="portal", l="Acme admin opens a 4-hour support window", k="1 Tenant grants",
             d="Enterprise One staff have no standing access to tenant data."),
        dict(f="portal", t="fga", l="write support tuple with within_window(opened, 4h)", k="2 Conditional tuple"),
        dict(f="user", t="portal", l="engineer opens Acme's report at 10:00", k="3 Use", m="can_view: allowed  can_download: denied"),
        dict(f="user", t="portal", l="engineer tries Globex's report", k="4 Other tenant", m="denied: the grant is on tenant:acme only"),
        dict(f="user", t="portal", l="14:00:01: window closed", k="5 Expiry", m="can_view: denied by condition"),
    ]
    stepper("ch48-tenant", "48.1", "Tenant resolution, token validation and tenant-scoped authorization",
            "Five columns: user, identity provider, federation broker, partner portal and OpenFGA. The first flow routes a partner "
            "user by verified domain to the partner's IdP, derives the tenant from the configured issuer and authorizes within "
            "that tenant only. The second shows a validly signed token from an unregistered directory being refused. The third "
            "shows a tenant administrator granting time-boxed, view-only support access to an Enterprise One engineer.",
            cols, [("Partner sign-in", signin), ("Any-tenant token", anytenant), ("Support access", support)], play_label="Play the sign-in")

if __name__ == "__main__":
    for name in sys.argv[1:] or [n for n in dir() if n.startswith("ch")]:
        globals()[name]()
