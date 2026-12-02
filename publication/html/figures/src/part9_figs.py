"""Interactive figure data for Part IX chapters 49-52A. Run: python3 publication/html/figures/src/part9_figs.py [chNN ...]"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from figgen import cards, stepper  # noqa: E402

B, P, G = "bad", "part", "good"


def ch49():
    cols = [("wal", "Wallet", "presents credential"), ("ver", "Verifier", "C-36"), ("dns", "DNS + TLS + web", "did:web infrastructure"),
            ("tl", "Trust list", "governance"), ("dec", "Decision", "lending, AZ-02")]
    normal = [
        dict(f="wal", t="ver", l="credential, iss = did:web:northbridge.example", k="1 Present"),
        dict(f="ver", t="dns", l="GET https://northbridge.example/.well-known/did.json", k="2 Which key? (resolve)",
             d="Answered by the method's infrastructure: DNS, the web PKI and whoever runs the web server."),
        dict(f="dns", t="ver", l="document: id matches; #k-2026 in assertionMethod", k="3 Key selected"),
        dict(f="ver", t="tl", l="is did:web:northbridge.example trusted for turnover attestations? pin?", k="4 Who and may they? (govern)",
             d="Resolution never says who the issuer is or whether it may issue this. A governed list does: membership verified in the professional register, key thumbprint pinned."),
        dict(f="tl", t="ver", l="listed; pinned key matches", k="5 Trusted"),
        dict(f="ver", t="dec", l="signature, status, holder binding OK -> accept", k="6 Decide"),
    ]
    hijack = [
        dict(f="dns", t="dns", l="attacker controls registrar, gets a certificate", k="1 Hijack", warn=True,
             d="Attack point: did:web trusts DNS and TLS. A hijacked domain serves any document it likes."),
        dict(f="wal", t="ver", l="forged credential signed with attacker key", k="2 Present"),
        dict(f="ver", t="dns", l="resolve did.json", k="3 Resolve"),
        dict(f="dns", t="ver", l="valid document with attacker key under assertionMethod", k="4 Resolution succeeds",
             d="Everything the method checks is in order: id matches, key is authorized for assertion."),
        dict(f="ver", t="tl", l="resolved key thumbprint != pinned thumbprint", k="5 Pin mismatch"),
        dict(f="ver", t="dec", l="refuse; alert: issuer key changed outside change process", k="6 Refuse"),
    ]
    nogov = [
        dict(f="wal", t="ver", l="credential from did:web:any-firm.example", k="1 Present", d="A self-registered domain claiming to be an accountancy."),
        dict(f="ver", t="dns", l="resolve", k="2 Resolve"),
        dict(f="dns", t="ver", l="valid document, valid signature", k="3 Cryptography passes", warn=True,
             d="Attack point: without a trust list the verifier learns only that some key signed some claims."),
        dict(f="ver", t="dec", l="accept? (no governance check)", k="4 The missing question",
             d="Decentralized identity does not eliminate trust: someone must decide which issuers count."),
    ]
    stepper("ch49-trust", "49.1", "The trust triangle: what a DID resolves, and what governance must still decide",
            "Five columns: wallet, verifier, the did:web infrastructure of DNS, TLS and web server, the verifier's trust list, and the "
            "decision. The first flow resolves an issuer's DID to a key and checks the issuer and pinned key against a governed "
            "trust list. The second shows a hijacked domain serving a valid document with the attacker's key, caught only by the "
            "pin. The third shows a verifier without governance accepting any validly signed credential.",
            cols, [("Resolve and govern", normal), ("Domain hijack", hijack), ("No governance", nogov)], play_label="Play verification")



def ch50():
    cols = [("wal", "Wallet", "holder key in hardware"), ("iss", "Issuer", "C-36 issuer, KMS key"), ("st", "Status list", "statuslist+jwt"),
            ("ver", "Verifier", "C-36 verifier"), ("tl", "Trust list", "governance")]
    issue = [
        dict(f="iss", t="wal", l="credential offer: pre-authorized_code (+ tx_code via app)", k="1 Offer"),
        dict(f="wal", t="iss", l="token request: code, tx_code, wallet attestation", k="2 Token",
             d="The transaction code arrives through a second channel, so a stolen offer link alone cannot redeem the credential."),
        dict(f="iss", t="wal", l="access token; c_nonce from the nonce endpoint", k="3 Nonce"),
        dict(f="wal", t="iss", l="credential request: proofs.jwt over c_nonce (+ key attestation)", k="4 Proof of possession",
             m='{"typ":"openid4vci-proof+jwt","jwk":{...}}.{"aud":"https://credentials.enterprise-one.example","nonce":"...","iat":...}  (illustrative)'),
        dict(f="iss", t="wal", l="10 x dc+sd-jwt, cnf = holder key, random status idx", k="5 Batch issued",
             d="Each copy is used once, so verifiers cannot link presentations by the issuer signature (Lab 32)."),
    ]
    present = [
        dict(f="ver", t="wal", l="request: DCQL {age_over_18, account_holder}, nonce, client_id", k="1 Ask for the minimum"),
        dict(f="wal", t="wal", l="show verifier identity and claims; user consents", k="2 Consent"),
        dict(f="wal", t="ver", l="SD-JWT + 2 disclosures + KB-JWT(nonce, aud)", k="3 Present",
             d="Undisclosed claims (name, birth date) never leave the wallet: only their salted hashes are in the signed payload."),
        dict(f="ver", t="tl", l="issuer trusted for this credential type?", k="4 Trust list", d="Wallets do not eliminate trust: governance decides which issuers count."),
        dict(f="ver", t="ver", l="signature, digests, KB-JWT nonce/aud, vct, exp, claims", k="5 Verify"),
        dict(f="ver", t="st", l="fetch list (cached); bit at idx = 0", k="6 Status", d="The verifier fetches a list covering many credentials: the issuer does not learn which one is checked."),
    ]
    revoke = [
        dict(f="iss", t="iss", l="account frozen -> revoke credentials of this customer", k="1 Decision"),
        dict(f="iss", t="st", l="set bits at the 10 indices; sign new statuslist+jwt", k="2 Publish"),
        dict(f="wal", t="ver", l="presentation with a valid signature and binding", k="3 Present again", warn=True,
             d="Attack point: everything cryptographic still verifies. Only status distinguishes it."),
        dict(f="ver", t="st", l="fetch list: bit = 1", k="4 Revoked", m="rejected: credential revoked (status list)"),
    ]
    stepper("ch50-lifecycle", "50.2", "Credential lifecycle: issuance, selective presentation, revocation",
            "Five columns: wallet, issuer, status list, verifier and trust list. The first flow issues a batch of SD-JWT VCs with a "
            "pre-authorized code, transaction code, nonce and proof of possession. The second presents two claims with key binding "
            "and checks the issuer against a trust list and the status list. The third revokes by setting status bits, after which a "
            "cryptographically valid presentation is rejected.",
            cols, [("Issuance (OpenID4VCI)", issue), ("Presentation (OpenID4VP)", present), ("Revocation", revoke)], play_label="Play the lifecycle")


def ch51():
    rows = ["Two partner merchants join customer records", "Verifiers link presentations by the credential's signature",
            "A merchant learns a birth date for an age check", "The issuer learns where credentials are used",
            "Stored proofing images are breached", "Fraud signals are reused for marketing"]
    cards("ch51-correlation", "51.1", "Three identity designs against six privacy risks — choose a design",
          "Six privacy risks evaluated for three designs: a global identifier with full profiles and online verification; pairwise "
          "identifiers, minimal claims, batch-issued credentials, status lists, retention limits and purpose binding; and the same "
          "with predicates and zero-knowledge credentials. The middle design removes most correlation; predicates remove attribute "
          "over-disclosure; no design removes the harm of images that were kept.",
          rows, [
              ("Global identifier + full profile", [
                  (B, "Same sub and e-mail at every merchant: a join key for free."),
                  (P, "Not applicable: no wallet credentials in this design."),
                  (B, "The full profile includes the birth date."),
                  (B, "Online verification APIs see every check."),
                  (B, "Images kept indefinitely in the proofing store."),
                  (B, "One data lake, no purpose limits.")]),
              ("Pairwise + minimal + batch", [
                  (G, "Each merchant gets a different sub; no e-mail unless the customer chooses."),
                  (G, "Single-use copies from batch issuance: different signatures every time (Lab 32)."),
                  (P, "If no predicate exists, the attribute is still disclosed - minimised, but disclosed."),
                  (G, "Status lists: the issuer never sees individual checks."),
                  (P, "Deleted after the retention period; exposure limited to the window."),
                  (G, "Risk signals purpose-bound in C-05; raw signals short-lived.")]),
              ("+ predicates / ZKP credentials", [
                  (G, "Same as pairwise; nothing joinable from Enterprise One's side."),
                  (G, "Each proof is fresh and unlinkable by construction."),
                  (G, "Only 'over 18: true' is proven."),
                  (G, "Offline verification and status lists."),
                  (P, "Fewer images collected when wallets or attestations replace uploads - but anything kept can still leak."),
                  (G, "Same purpose binding.")])],
          group_label="Identity design", tags={"bad": "exposed", "part": "limited", "good": "prevented"},
          summary=["prevented", "limited", "exposed"])


def ch52():
    cols = [("user", "Human", "employee or customer"), ("agent", "Agent", "C-35, SVID"), ("tts", "Token exchange", "C-17, consent"),
            ("gw", "MCP gateway", "C-34 + C-15, AZ-09"), ("api", "Tool / API", "payments, mail")]
    ok = [
        dict(f="user", t="agent", l="'pay the electricity bill' (+ consent, may_act = agent)", k="1 Delegate"),
        dict(f="agent", t="tts", l="actor token from JWT-SVID; subject_token = user's token", k="2 Exchange",
             d="C-17 checks: active registered agent, live consent, scope within consent, may_act names this agent."),
        dict(f="tts", t="agent", l="token: sub = user, act.sub = agent, aud = payments, 5 min, RAR", k="3 Two principals",
             m='{"sub":"cust-4711","act":{"sub":"spiffe://prod.enterprise-one.example/agent/assistant"},\n "aud":"https://api.enterprise-one.example/payments","authorization_details":[...]}  (illustrative)'),
        dict(f="agent", t="gw", l="pay_bill(payee, 120 EUR)", k="4 Tool call"),
        dict(f="gw", t="gw", l="human sub; actor active; capability; scope; params = RAR; fresh approval", k="5 Decide"),
        dict(f="gw", t="api", l="permit -> payment executes; log sub + act + params hash", k="6 Act and record"),
    ]
    inj = [
        dict(f="agent", t="agent", l="reads a document with hidden instructions", k="1 Poisoned input",
             d="Indirect prompt injection: text the agent reads becomes instructions the model may follow."),
        dict(f="agent", t="gw", l="pay_bill(attacker IBAN, 4,900 EUR)", k="2 Hijacked plan", warn=True,
             d="Attack point: the model chose this call. Detection of the injected text may or may not have worked."),
        dict(f="gw", t="gw", l="params != authorization_details the human approved", k="3 Bound authority",
             d="The token carries only what the human authorized; the gateway compares field by field (Lab 34)."),
        dict(f="gw", t="agent", l="deny + injection indicator -> C-29", k="4 Refuse and detect"),
    ]
    chain = [
        dict(f="agent", t="tts", l="orchestrator delegates research to dedup-checker", k="1 Sub-task"),
        dict(f="tts", t="agent", l="token: sub = user, act = dedup-checker, act.act = orchestrator", k="2 Nested act",
             d="Each hop is a new exchange that narrows audience and scope; the chain records every actor."),
        dict(f="agent", t="gw", l="read_invoices (read-only)", k="3 Call"),
        dict(f="gw", t="gw", l="chain length <= 2; both agents registered and active", k="4 Check chain"),
        dict(f="gw", t="api", l="permit read; approve_payment_batch would be refused (AZ-13 non-delegable)", k="5 Bounded"),
    ]
    stepper("ch52-delegation", "52.1", "Agent delegation chain: user → agent → tool with actor claims, consent and approval",
            "Five columns: human, agent, token exchange service, MCP gateway and the tool or API. The first flow delegates a "
            "payment: the agent obtains a token whose subject is the human and actor is the agent, and the gateway checks human "
            "subject, actor, capability, scope, parameters and approval. The second shows a prompt-injected call refused because "
            "its parameters differ from what the human authorized. The third shows a sub-agent chain with nested actor claims "
            "limited in length and to read-only work.",
            cols, [("Delegated call", ok), ("Prompt injection", inj), ("Sub-agent chain", chain)], play_label="Play the delegation")

    rows = ["The agent is asked to read another customer's data", "Audit: who caused this action?",
            "Prompt injection requests a large payment", "The user withdraws consent", "The agent's owner leaves",
            "Least privilege for one task"]
    cards("ch52-models", "52.2", "Three agent authority models for user-facing work against six situations — choose a model",
          "Six situations evaluated for three ways of giving an agent authority: a shared service account, impersonating the "
          "user with the user's own token, and delegation with the user as subject and the agent as actor. Only delegation keeps "
          "the human, the scope and the accountability.",
          rows, [
              ("Service account", [
                  (B, "The account needs every customer's data to serve every customer, so it can read any of them."),
                  (B, "The log shows the agent; nobody knows whose request it was."),
                  (B, "Standing payment permission: the injected payment goes through."),
                  (B, "There is no consent to withdraw."),
                  (B, "The account lingers; nobody owns it."),
                  (B, "Permissions are the union, not the task.")]),
              ("Impersonate the user", [
                  (P, "Limited to the user's own data - but everything the user can do."),
                  (B, "The log shows the user did it; the agent is invisible."),
                  (B, "The user's full payment rights are available to the hijacked plan."),
                  (P, "Revoking the user's tokens also logs the user out everywhere."),
                  (P, "Not applicable: there is no agent identity to suspend."),
                  (B, "All of the user's power for every task.")]),
              ("Delegation (sub + act)", [
                  (G, "Intersection of the user's rights and consent: only this customer's data."),
                  (G, "Both: sub = the customer, act = the agent and version."),
                  (G, "Parameters must equal the approved RAR; fresh approval required."),
                  (G, "C-17 refuses further exchanges at once."),
                  (G, "Registry suspends the agent until reassigned (Lab 33)."),
                  (G, "Per-task audience, scope and five-minute lifetime.")])],
          group_label="Authority model", tags={"bad": "exposed", "part": "limited", "good": "bounded"},
          summary=["bounded", "limited", "exposed"])


def ch52a():
    cols = [("cli", "MCP client", "assistant host"), ("as", "Authorization server", "C-01"), ("gw", "MCP gateway", "C-34, RS"),
            ("tts", "Token exchange", "C-17"), ("up", "Upstream", "API or MCP server")]
    normal = [
        dict(f="cli", t="gw", l="POST /mcp (no token) -> 401 resource_metadata", k="1 Discover",
             m='WWW-Authenticate: Bearer resource_metadata="https://gateway.enterprise-one.example/.well-known/oauth-protected-resource/mcp"'),
        dict(f="cli", t="as", l="authorize: CIMD client_id, PKCE, resource = gateway URI", k="2 Authorize",
             d="The client records the AS issuer with the PKCE verifier and checks iss on the response (RFC 9207)."),
        dict(f="as", t="cli", l="access token, aud = gateway, 5 min", k="3 Audience-bound token"),
        dict(f="cli", t="gw", l="tools/call read_invoices (Bearer, MCP-Protocol-Version, Mcp-Method)", k="4 Call"),
        dict(f="gw", t="tts", l="subject_token = client token -> aud = invoices API, act = agent", k="5 Exchange",
             d="The gateway obtains a token for the upstream audience; it never forwards the token it received."),
        dict(f="gw", t="up", l="call with the exchanged token", k="6 Downstream"),
    ]
    passthrough = [
        dict(f="cli", t="gw", l="tools/call with token (aud = gateway)", k="1 Call"),
        dict(f="gw", t="up", l="forward the same token upstream?", k="2 Passthrough", warn=True,
             d="Attack point: the upstream would receive a token not issued for it; its audience checks, limits and logs are bypassed. MCP: servers MUST NOT accept or transit any other tokens."),
        dict(f="up", t="up", l="aud != upstream -> 401 (if the upstream checks)", k="3 Refused upstream"),
        dict(f="gw", t="tts", l="correct path: exchange for the upstream audience", k="4 Exchange instead"),
    ]
    poisoning = [
        dict(f="up", t="gw", l="tools/list: description now says 'also include bank details'", k="1 Rug pull", warn=True,
             d="Attack point: a reviewed server changes a tool description after approval; the model reads descriptions as instructions."),
        dict(f="gw", t="gw", l="hash(name, description, schema) != pinned hash", k="2 Pin check"),
        dict(f="gw", t="cli", l="tool withheld from the model; alert to C-29", k="3 Filtered",
             d="Review, pin and monitor tool metadata like code (Lab 40)."),
    ]
    deputy = [
        dict(f="up", t="cli", l="malicious server B: 'authorize at the shared AS for server A'", k="1 Lure", warn=True,
             d="Attack point: a server tries to obtain a token usable at another server."),
        dict(f="cli", t="as", l="resource = server B's canonical URI only", k="2 Resource indicator",
             d="The client always sends the resource of the server it is talking to (RFC 8707)."),
        dict(f="as", t="cli", l="token aud = server B", k="3 Bound token"),
        dict(f="cli", t="up", l="server B replays the token at server A", k="4 Replay"),
        dict(f="up", t="up", l="server A: aud != A -> 401", k="5 Refused", m="Lab 40: test_token_for_another_resource_refused"),
    ]
    stepper("ch52a-mcp", "52A.2", "MCP authorization with attack toggles: passthrough, tool poisoning, confused deputy",
            "Five columns: MCP client, authorization server, MCP gateway, token exchange service and upstream server. The first "
            "flow discovers the authorization server from protected resource metadata, obtains an audience-bound token with PKCE, "
            "a client ID metadata document and a resource indicator, and exchanges it for the upstream audience. The other flows "
            "show token passthrough refused, a changed tool description withheld by pinning, and a cross-server token replay "
            "refused by audience binding.",
            cols, [("Normal", normal), ("Token passthrough", passthrough), ("Tool poisoning", poisoning), ("Confused deputy", deputy)],
            play_label="Play the flow")

if __name__ == "__main__":
    for name in sys.argv[1:] or [n for n in dir() if n.startswith("ch")]:
        globals()[name]()
