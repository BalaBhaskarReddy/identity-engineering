"""Interactive figure data for Part V chapters 29-36. Run: python3 publication/html/figures/src/part5_figs.py [chNN ...]"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from figgen import cards, stepper  # noqa: E402

B, P, G = "bad", "part", "good"
NHI_TAGS = {"bad": "attacker wins", "part": "limited", "good": "contained"}
NHI_SUM = ["contained", "limited", "attacker wins"]


def ch29():
    rows = ["Credential committed to a repository", "Compromised build step reads the environment", "Owning team dissolved",
            "Third-party integration breached", "Human uses the NHI for convenience", "Same identity in nonprod and prod"]
    cards("ch29-credential-models", "29.2", "Credential designs for non-human identities against six incidents — choose a design",
          "Six NHI incidents evaluated for three credential designs: a static key in configuration, a secret fetched from a vault "
          "at run time, and an attested, short-lived, federated credential. The static key loses every scenario; the attested design "
          "contains most of them, and limits the build-step compromise to a short-lived, policy-scoped token.",
          rows, [
              ("Static key in config", [
                  (B, "Valid until someone notices; copies live on in forks, caches and backups."),
                  (B, "Every secret in the environment is exfiltrated and stays valid."),
                  (B, "Orphaned and still valid; nobody reviews or rotates it."),
                  (B, "The same key may be shared by several integrations; revoking it breaks all of them."),
                  (B, "Undetectable: the human and the machine present the same secret."),
                  (B, "A leak in non-production reaches production.")]),
              ("Vault-fetched secret", [
                  (P, "Not in the repository, but any copy fetched to disk or logs is valid until rotation."),
                  (B, "Secrets the job fetched are in the attacker's hands until rotated."),
                  (P, "Vault policies show the path still exists; rotation continues but nobody owns it."),
                  (P, "Rotation per consumer is possible if the vault knows the consumers."),
                  (P, "Detectable: the vault logs which identity fetched the secret, from where."),
                  (P, "Depends on vault path discipline; separate paths per environment work.")]),
              ("Attested, short-lived, federated", [
                  (G, "Nothing long-lived exists to commit."),
                  (P, "The attacker gets a token valid for minutes, only for the roles the trust policy allows for this repository and environment."),
                  (G, "The identity is created and deleted with the deployment record; retirement is automatic."),
                  (G, "Per-integration tokens with narrow scopes, revocable at the authorization server."),
                  (G, "Impossible without running as the workload on the attesting platform."),
                  (G, "Separate trust domains and AWS accounts; tokens for one are rejected by the other.")])],
          group_label="Credential design", tags=NHI_TAGS, summary=NHI_SUM)


def ch30():
    cols = [("gw", "Gateway", "edge workload"), ("tts", "TTS", "Txn-Token service"), ("pay", "payments-api", "SVID mTLS"),
            ("led", "ledger", "SVID mTLS"), ("att", "Other workload", "valid SVID")]
    normal = [
        dict(f="gw", t="gw", l="customer access token valid (AZ-01)", k="1 Edge admission",
             d="The gateway has validated the customer's access token: issuer, audience, scope payments:post. It does not forward this token inside the trust domain."),
        dict(f="gw", t="tts", l="token exchange: requested_token_type txn_token", k="2 Ask for a Txn-Token",
             d="RFC 8693 request with audience = prod.enterprise-one.example, scope payments:post, the customer token as subject_token and request_details amount 120.00, account a-200.",
             m="grant_type=urn:ietf:params:oauth:grant-type:token-exchange\nrequested_token_type=urn:ietf:params:oauth:token-type:txn_token\naudience=prod.enterprise-one.example&scope=payments:post"),
        dict(f="tts", t="tts", l="requester is edge? scope within subject token?", k="3 TTS policy", warn=True,
             d="Attack point: if any workload could ask, a compromised service could mint transactions. Only the gateway's SPIFFE ID may request; scope may only narrow."),
        dict(f="tts", t="gw", l="Txn-Token (typ txntoken+jwt, 60 s)", k="4 Issue",
             d="Claims iat, aud (trust domain), exp, txn, sub cust-4711, scope payments:post, req_wl gateway, tctx {amount, account}, rctx {client_ip}. Signed by the TTS key."),
        dict(f="gw", t="pay", l="mTLS (SVID gateway) + Txn-Token header", k="5 Hop 1",
             d="payments-api authenticates the peer's X.509-SVID against the trust bundle, extracts spiffe://.../edge/sa/gateway and checks it is allowed. Then it verifies the Txn-Token."),
        dict(f="pay", t="led", l="mTLS (SVID payments-api) + same Txn-Token", k="6 Hop 2",
             d="The client checks the server presents the ledger's SPIFFE ID before sending anything. The Txn-Token is passed on unchanged; the txn id stays the same."),
        dict(f="led", t="led", l="peer allowed; scope; tctx.amount <= limit", k="7 Two decisions",
             d="Workload authorization: only payments-api may call post-entry. Transaction authorization: scope payments:post and amount 120.00 within the ledger's own limit. Posted; audit records peer, sub and txn."),
    ]
    attacks = [
        dict(f="att", t="led", l="reporting (valid SVID) calls post-entry", k="A1 Valid peer, wrong peer", warn=True,
             d="TLS succeeds: the reporting service has a genuine SVID. The ledger's allowlist does not include it, so the request is denied before the Txn-Token is read."),
        dict(f="pay", t="led", l="forwards customer access token as Txn-Token", k="A2 Forwarded user token", warn=True,
             d="The header contains a JWT with typ at+jwt and the API audience. The ledger requires typ txntoken+jwt and aud = the trust domain: rejected."),
        dict(f="pay", t="led", l="tctx.amount changed to 9,000,000.00", k="A3 Tampered context", warn=True,
             d="The payload was edited in transit or by a compromised hop. The TTS signature no longer verifies: rejected."),
        dict(f="pay", t="led", l="authentic chain, amount 25,000.00", k="A4 Authentic but over limit",
             d="Everything is genuine, but the ledger applies its own limit to the immutable transaction context and denies. Inner services keep their own checks."),
        dict(f="led", t="led", l="each refusal logged with peer and reason", k="A5 Evidence",
             d="Refusals are security telemetry: peer SPIFFE ID, txn (if any), reason. New call-graph edges are alerted."),
    ]
    stepper("ch30-call-chain", "30.2", "A payment through three services with SVID mTLS and a Txn-Token — and four attacks",
            "Five columns: gateway, transaction token service, payments-api, ledger and another workload. In the normal flow the gateway "
            "exchanges the customer token for a Txn-Token, each hop authenticates the peer by SPIFFE ID and verifies the Txn-Token, and the "
            "ledger makes both a workload and a transaction decision. The attack flow shows a valid but unauthorized peer, a forwarded user "
            "token, a tampered context and an over-limit amount, each refused.",
            cols, [("Normal payment", normal), ("Attacks", attacks)], play_label="Play the chain")


VAL_TAGS = {"bad": "fails here", "part": "not reached", "good": "passes"}
VAL_SUM = ["passes", "not reached", "fails here"]


def ch31():
    rows = ["1 Build the chain to a trust anchor", "2 Signatures and validity periods", "3 Basic constraints and path length",
            "4 Name constraints", "5 Extended key usage for this purpose", "6 Name matches the peer", "7 Revocation (CRL or OCSP)"]

    def case(fail_at, why):
        out = []
        for i in range(len(rows)):
            if fail_at is None or i < fail_at:
                out.append((G, "Checked: no problem at this step."))
            elif i == fail_at:
                out.append((B, why))
            else:
                out.append((P, "Not evaluated: validation already failed."))
        return out
    cards("ch31-chain-validation", "31.2", "Where certificate validation fails — choose a test certificate from Lab 20",
          "Seven validation steps evaluated for eight Lab 20 certificates: a valid server certificate and seven faulty ones. Each "
          "faulty certificate fails at exactly one step — chain building, validity, basic constraints, name constraints, extended key "
          "usage, name match or revocation — and later steps are not reached.",
          rows, [
              ("Valid server certificate", case(None, "")),
              ("Intermediate not supplied", case(0, "No path to a trust anchor: the issuing CA certificate was not sent and is not in the store.")),
              ("Expired", case(1, "notAfter is in the past at validation time (openssl: certificate has expired).")),
              ("Sub-CA below pathLen 0", case(2, "The issuing CA has pathLenConstraint 0, so no CA may appear below it.")),
              ("Name outside constrained CA", case(3, "www.example.com is outside the CA's permitted subtree enterprise-one.test.")),
              ("Client certificate as server", case(4, "EKU is clientAuth only; a TLS server needs serverAuth (openssl: unsuitable certificate purpose).")),
              ("Wrong host name", case(5, "SAN api.enterprise-one.test does not match payments.enterprise-one.test (openssl: hostname mismatch).")),
              ("Revoked", case(6, "The serial number is on the issuing CA's current CRL (openssl: certificate revoked)."))],
          group_label="Test certificate", tags=VAL_TAGS, summary=VAL_SUM)


def ch31a():
    cols = [("uem", "UEM", "registration"), ("dev", "Device", "software TPM"), ("ver", "Verifier", "appraisal"),
            ("est", "EST + CA", "device issuing CA"), ("rad", "RADIUS", "EAP-TLS")]
    normal = [
        dict(f="uem", t="ver", l="register LAPTOP-0001 + EK public key", k="1 Registration",
             d="UEM records the device serial with its TPM endorsement key from procurement data. In production the EK certificate chain to the TPM manufacturer is validated first."),
        dict(f="dev", t="ver", l="challenge request: serial, AK public area", k="2 Present the AK",
             d="The verifier checks the AK's attributes (restricted, fixedTPM, sign) and computes its name from the public area rather than trusting a name sent by the device."),
        dict(f="ver", t="dev", l="credential blob (EK, AK name) + nonce", k="3 Challenge",
             d="tpm2_makecredential encrypts a secret to the registered EK, bound to the AK's name. Only the TPM holding that EK, with that AK, can recover it.", m="tpm2_makecredential -T none -u ek.pem -G ecc -s secret -n <AK name> -o cred"),
        dict(f="dev", t="ver", l="secret + quote(PCR 0,7, nonce) + certify(device key)", k="4 Evidence",
             d="The TPM activates the credential, signs a quote over PCRs and the nonce with the AK, and certifies the TPM-resident device key with the AK."),
        dict(f="ver", t="ver", l="appraise: secret, quote, PCR 7, certified name", k="5 Appraisal", warn=True,
             d="Attack point: every check closes a forgery. Secret proves AK-EK binding; checkquote proves freshness and signature; PCR 7 equals the Secure Boot reference value; the certified name equals the device key's name and its attributes forbid export."),
        dict(f="ver", t="dev", l="single-use enrollment code", k="6 Attestation result",
             d="The result is bound to the attested key and the serial. The device creates a CSR whose signature is made inside the TPM."),
        dict(f="dev", t="est", l="POST /.well-known/est/simpleenroll (Basic serial:code)", k="7 EST enrollment",
             d="The service verifies the CSR's proof of possession with OpenSSL, checks the CSR key equals the attested key, and issues with names from the registration.", m="Content-Type: application/pkcs10\n(base64 DER CSR)"),
        dict(f="est", t="dev", l="PKCS#7 certs-only: device certificate", k="8 Certificate",
             d="Subject serialNumber LAPTOP-0001, URI SAN urn:enterprise-one:device:LAPTOP-0001, EKU clientAuth, one year."),
        dict(f="dev", t="rad", l="EAP-TLS with the device certificate", k="9 Network admission",
             d="FreeRADIUS validates the chain to the device CA only, checks the CRL, and requires the EAP identity to equal the certificate CN. Access-Accept opens the port."),
    ]
    attacks = [
        dict(f="dev", t="ver", l="unregistered serial", k="A1 Unknown device", warn=True, d="Refused before any challenge: device is not registered."),
        dict(f="dev", t="ver", l="AK from a TPM the attacker controls", k="A2 Foreign AK", warn=True,
             d="The credential is bound to the registered EK; the attacker's TPM cannot activate it, so no secret can be returned."),
        dict(f="dev", t="ver", l="quote over an old nonce", k="A3 Replay", warn=True, d="tpm2_checkquote with the session's nonce fails: quote verification failed."),
        dict(f="dev", t="ver", l="Secure Boot disabled", k="A4 Wrong boot state", warn=True, d="PCR 7 differs from the reference value: PCR 7 does not match the approved Secure Boot state."),
        dict(f="dev", t="ver", l="certify one key, present another", k="A5 Key swap", warn=True, d="The certified name does not match the presented key's name: AK certified a different key."),
        dict(f="dev", t="est", l="CSR for a software key with a valid code", k="A6 Software key", warn=True, d="CSR key is not the attested TPM-resident key: 400, no certificate."),
        dict(f="dev", t="rad", l="revoked or foreign certificate", k="A7 Network refusal", warn=True, d="CRL check or unknown CA: Access-Reject. Identity not matching the certificate CN: Access-Reject."),
    ]
    stepper("ch31a-enrollment", "31A.2", "Attested enrollment of a TPM-backed device certificate, then EAP-TLS — and seven forgeries",
            "Five columns: UEM, the device with its TPM, the verifier, the EST service with the device CA, and the RADIUS server. "
            "The normal flow registers the EK, activates a credential for the AK, appraises a quote and a key certification, enrolls "
            "over EST with a single-use code and joins the network with EAP-TLS. The attack flow shows seven forgeries and where each is refused.",
            cols, [("Normal enrollment", normal), ("Forgeries", attacks)], play_label="Play the enrollment")


def ch32():
    cols = [("cat", "Catalogue", "registration"), ("srv", "SPIRE Server", "keys, entries"), ("agt", "SPIRE Agent", "node"),
            ("wl", "Workload", "ledger process"), ("fed", "Partner domain", "bundle endpoint")]
    normal = [
        dict(f="agt", t="srv", l="node attestation: join token + agent CSR", k="1 Node attestation",
             d="The server accepts a single-use join token (default TTL 600 s) and issues the agent SVID spiffe://prod.enterprise-one.example/spire/agent/join_token/<token>. On EKS the k8s_psat attestor plays this role."),
        dict(f="cat", t="srv", l="create entry: .../ns/payments/sa/ledger", k="2 Registration",
             d="The catalogue pipeline creates the entry: SPIFFE ID, parent = this agent, selectors (here unix:uid; on Kubernetes namespace, service account, image), TTLs, federates_with."),
        dict(f="srv", t="agt", l="authorized entries for this agent", k="3 Synchronisation",
             d="The agent receives only the entries whose parent it is. This set is the node's blast radius."),
        dict(f="wl", t="agt", l="FetchX509SVID on the Unix socket + workload.spiffe.io: true", k="4 Ask without a secret",
             d="The workload presents no credential. The mandatory header blocks requests that did not come from a SPIFFE client."),
        dict(f="agt", t="agt", l="SO_PEERCRED: pid, uid, gid; /proc/pid/exe", k="5 Workload attestation", warn=True,
             d="Attack point: the kernel, not the caller, says who is calling. Selectors are matched against the entries. A selector shared by many workloads would give all of them this identity."),
        dict(f="agt", t="srv", l="CSR for a new key; sign for entry", k="6 Issuance",
             d="The server checks the agent is the entry's parent (the check behind CVE-2021-27098) and signs with the entry's SPIFFE ID, ignoring names in the CSR."),
        dict(f="agt", t="wl", l="X.509-SVID + key + trust bundle", k="7 Delivery",
             d="One URI SAN, cA false, digitalSignature; default TTL one hour. py-spiffe validates it in Lab 21."),
        dict(f="agt", t="wl", l="rotation at half TTL, new key", k="8 Rotation",
             d="SPIRE's default rotates at half of the lifetime; the stream delivers the new SVID without a restart."),
        dict(f="fed", t="srv", l="bundle (https_spiffe), refresh hint", k="9 Federation",
             d="The partner bundle is stored under its own trust domain name and delivered only to entries that federate with it. Bundles are never merged."),
    ]
    attacks = [
        dict(f="agt", t="srv", l="reuse a join token", k="A1 Replayed bootstrap", warn=True, d="Join tokens are single use and expire: refused."),
        dict(f="wl", t="agt", l="process as uid 65534 asks", k="A2 Wrong workload", warn=True, d="The kernel reports a uid that matches no entry: PermissionDenied, no identity issued."),
        dict(f="wl", t="agt", l="request without the header (SSRF)", k="A3 Forged request", warn=True, d="InvalidArgument: requests without workload.spiffe.io: true are rejected and should not be retried."),
        dict(f="agt", t="srv", l="other agent asks for the ledger entry", k="A4 Cross-node issuance", warn=True, d="The server refuses: the agent is not the entry's parent. In SPIRE before the 2021 fixes, crafted legacy Node API requests could bypass this check."),
        dict(f="cat", t="srv", l="entry for spiffe://partner.example/...", k="A5 Foreign name", warn=True, d="A server may only issue identities in its own trust domain: refused."),
    ]
    stepper("ch32-spire-flow", "32.2", "From node attestation to a rotated SVID and a federated bundle — and five attacks",
            "Five columns: the service catalogue, the SPIRE server, the SPIRE agent, the workload and a partner trust domain. The normal "
            "flow shows node attestation, registration, workload attestation by kernel credentials, issuance, delivery, rotation and "
            "federation. The attack flow shows a reused join token, a process with the wrong uid, a request without the security header, "
            "a cross-node issuance attempt and a foreign-domain entry, each refused.",
            cols, [("Normal flow", normal), ("Attacks", attacks)], play_label="Play the flow")


TRUST_TAGS = {"bad": "role assumed by the wrong party", "part": "partly exposed", "good": "correct decision"}
TRUST_SUM = ["correct", "partly exposed", "wrong party"]


def ch33():
    rows = ["Intended workload (ledger SA / production environment)", "Other service account in the namespace",
            "Pull request from a fork of the repository", "Another repository in the organisation",
            "Intended sub, token minted for another audience", "Any token from the same issuer"]
    cards("ch33-trust-policies", "33.2", "Who can assume the role? Four trust-policy configurations — choose one",
          "Six requesters evaluated against four web-identity trust policies, as in Lab 22: exact sub and aud conditions, a wildcard "
          "sub, no aud condition, and no conditions. Only exact conditions admit the intended workload alone; a wildcard admits other "
          "service accounts and repositories, a missing aud admits tokens minted for other audiences, and no conditions admit every token.",
          rows, [
              ("Exact sub and aud (StringEquals)", [
                  (G, "Allowed: sub system:serviceaccount:payments:ledger or repo:enterprise-one/payments-infra:environment:production, aud sts.amazonaws.com."),
                  (G, "Denied: condition not satisfied on sub."),
                  (G, "Denied: sub is repo:...:pull_request, not the production environment."),
                  (G, "Denied: different repository in sub."),
                  (G, "Denied: condition not satisfied on aud."),
                  (G, "Denied: only one sub value is listed.")]),
              ("Wildcard sub (StringLike)", [
                  (G, "Allowed."),
                  (B, "Allowed: system:serviceaccount:*:* or a namespace wildcard matches every service account."),
                  (B, "Allowed: repo:enterprise-one/* matches the pull request's subject; untrusted code assumes the role."),
                  (B, "Allowed: any repository in the organisation matches."),
                  (G, "Denied: aud is still checked exactly."),
                  (P, "Many tokens match the wildcard; only those with the right aud get in.")]),
              ("No aud condition", [
                  (G, "Allowed."),
                  (G, "Denied: sub is exact."),
                  (G, "Denied: sub is exact."),
                  (G, "Denied: sub is exact."),
                  (B, "Allowed: a token the workload obtained for another service (another audience) is replayed to STS."),
                  (G, "Denied unless the sub matches.")]),
              ("No conditions", [
                  (G, "Allowed."),
                  (B, "Allowed."),
                  (B, "Allowed."),
                  (B, "Allowed."),
                  (B, "Allowed."),
                  (B, "Allowed: every token the issuer signs — every pod in the cluster, every job on the CI platform — assumes the role.")])],
          group_label="Trust-policy configuration", tags=TRUST_TAGS, summary=TRUST_SUM)


def ch34():
    rows = ["Credential committed to a repository", "Access token stolen from logs", "AS credential store breached",
            "Rotating the credential", "Replay of the authentication credential", "Third-party integration breached"]
    cards("ch34-client-auth", "34.2", "Client authentication for machine-to-machine OAuth — choose a method",
          "Six M2M threats evaluated for four client authentication designs: a client secret, Private Key JWT with bearer tokens, "
          "mutual TLS with certificate-bound tokens, and a platform workload assertion with bound tokens. Keys and binding close "
          "most threats; a breached integration can still mint tokens within its own scopes under every design, which is why scopes and audiences matter.",
          rows, [
              ("Client secret (bearer token)", [
                  (B, "Usable by anyone until rotated."),
                  (B, "Replayable for its whole lifetime, against every API that accepts its audience."),
                  (P, "Hashed verifiers exposed; weak secrets can be guessed offline."),
                  (P, "Needs two active versions and coordination with the client (Lab 17)."),
                  (B, "The secret itself is the credential and can be replayed indefinitely."),
                  (B, "The integration mints any token its scopes allow.")]),
              ("Private Key JWT (bearer token)", [
                  (P, "Only if the private key file itself is committed; the AS holds only public keys."),
                  (B, "Bearer token replayable for its lifetime."),
                  (G, "Only public keys are stored at the AS."),
                  (G, "Publish the new key in jwks_uri, switch, retire (Lab 18)."),
                  (G, "Assertions are single use (jti), audience-bound to the issuer, valid at most 5 minutes."),
                  (B, "The integration mints any token its scopes allow.")]),
              ("mTLS with certificate-bound token", [
                  (P, "Only if the private key file is committed; keys in an HSM or TPM cannot be."),
                  (G, "Useless without the client's private key: cnf x5t#S256 must match the presented certificate."),
                  (G, "Only expected names or certificates stored."),
                  (G, "Renew the certificate; tls_client_auth matches names, so no re-registration."),
                  (G, "Proof of possession inside every TLS handshake."),
                  (P, "Mints tokens within its scopes, but only from hosts holding its key.")]),
              ("Workload assertion + bound token", [
                  (G, "Nothing long-lived exists to commit."),
                  (G, "Useless without the workload's key."),
                  (G, "The AS stores only trust in the platform issuer."),
                  (G, "Automatic: SVIDs rotate hourly."),
                  (G, "Short-lived platform tokens, audience-bound."),
                  (P, "A compromised workload can mint tokens for its own registration only.")])],
          group_label="Client authentication method", tags=NHI_TAGS, summary=NHI_SUM)


def ch35():
    cols = [("fn", "Rotation function", "4 steps"), ("sm", "Secret store", "staging labels"), ("db", "Database", "users"),
            ("c1", "Consumer A", "cached app_a"), ("c2", "Consumer B", "new connection")]
    alternating = [
        dict(f="fn", t="sm", l="createSecret: new version for app_b -> AWSPENDING", k="1 Create",
             d="Idempotent: if the version for this rotation token exists, nothing changes. The other user of the pair is chosen, so the credential in use is not touched."),
        dict(f="fn", t="db", l="setSecret: confirm AWSCURRENT works, set app_b password", k="2 Set",
             d="First check the current credential is valid and points at the same resource; abandon otherwise. Then change app_b only. Consumers on app_a are unaffected."),
        dict(f="fn", t="db", l="testSecret: log in as app_b with AWSPENDING", k="3 Test", warn=True,
             d="Attack point and safety net: if the pending credential does not work, rotation stops here and AWSCURRENT is unchanged."),
        dict(f="fn", t="sm", l="finishSecret: AWSCURRENT -> app_b, AWSPREVIOUS -> app_a", k="4 Finish",
             d="The store labels the old version AWSPREVIOUS: the last known good credential, still valid at the database."),
        dict(f="c1", t="db", l="cached app_a still works", k="5 Overlap",
             d="Consumer A keeps its cached credential until its cache expires: no outage."),
        dict(f="c2", t="sm", l="reads AWSCURRENT (app_b)", k="6 New readers",
             d="New connections pick up app_b immediately."),
        dict(f="fn", t="db", l="next rotation changes app_a", k="7 Next cycle",
             d="Consumer A's next login fails once; it re-reads AWSCURRENT and succeeds. One retry, no outage."),
    ]
    single = [
        dict(f="fn", t="sm", l="createSecret: new password for app -> AWSPENDING", k="1 Create", d="Same first step."),
        dict(f="fn", t="db", l="setSecret: change app's password", k="2 Set", warn=True,
             d="The credential every consumer is using changes now. From this moment cached copies are invalid."),
        dict(f="c1", t="db", l="cached old password fails", k="3 Outage window", warn=True,
             d="Consumer A fails until its cache expires — unless it re-reads on failure. The outage equals the cache TTL for consumers without retry."),
        dict(f="fn", t="db", l="testSecret, finishSecret", k="4 Promote", d="The new version becomes AWSCURRENT."),
        dict(f="c2", t="sm", l="reads AWSCURRENT (new password)", k="5 Recovery", d="Consumers that re-read recover. Teams that suffer outages here tend to disable rotation: design the overlap instead."),
    ]
    stepper("ch35-rotation", "35.2", "Rotating a database credential: alternating users versus a single user",
            "Five columns: the rotation function, the secret store with staging labels, the database, a consumer with a cached "
            "credential and a new consumer. Alternating-user rotation changes only the idle user, tests it, promotes it, and keeps the "
            "cached consumer working; single-user rotation invalidates every cached copy at the set step, causing an outage for "
            "consumers that do not re-read.", cols, [("Alternating users", alternating), ("Single user", single)], play_label="Play the rotation")


def ch36():
    cols = [("app", "payments-api", "application"), ("sc1", "Sidecar", "payments-api Envoy"), ("sc2", "Sidecar", "ledger Envoy"),
            ("led", "ledger", "application"), ("cp", "istiod + SPIRE", "config and SVIDs")]
    normal = [
        dict(f="cp", t="sc1", l="SDS: X.509-SVID .../sa/payments-api", k="0 Identity",
             d="The SPIRE agent attests the Envoy process and delivers the SVID and trust bundle over SDS; istiod pushes listeners and RBAC filters generated from the policy repository."),
        dict(f="app", t="sc1", l="POST /entries (plaintext to localhost)", k="1 Intercept",
             d="The application speaks plain HTTP to its own sidecar; the sidecar originates mTLS."),
        dict(f="sc1", t="sc2", l="mTLS: presents payments-api SVID", k="2 Mutual TLS",
             d="The ledger sidecar validates the chain against the bundle; source.principal = prod.enterprise-one.example/ns/payments/sa/payments-api."),
        dict(f="sc2", t="sc2", l="PeerAuthentication: STRICT (mesh-wide)", k="3 Peer authentication",
             d="The narrowest policy applies: port, workload, namespace, mesh. Here the mesh-wide default is STRICT, so plaintext would have been refused at connection time."),
        dict(f="sc2", t="sc2", l="DENY: analytics namespace? no", k="4 DENY first",
             d="CUSTOM, then DENY, then ALLOW. Deny by identity, not by path."),
        dict(f="sc2", t="sc2", l="ALLOW: ledger-post-entries matches", k="5 ALLOW",
             d="allow-nothing plus a narrow ALLOW: principal payments-api, method POST, path /entries. Anything else matches no ALLOW policy and is denied."),
        dict(f="sc2", t="led", l="request forwarded", k="6 Inner check",
             d="The ledger still verifies the Txn-Token and its own limits (Chapter 30): the mesh decided which workload may call, not which transaction may run."),
    ]
    bad = [
        dict(f="app", t="sc2", l="pod without sidecar sends plaintext", k="M1 Outside the mesh", warn=True,
             d="Under STRICT the connection is rejected. Under PERMISSIVE it is accepted with no principal."),
        dict(f="sc2", t="sc2", l="namespace left PERMISSIVE", k="M2 Side door", warn=True,
             d="Plaintext accepted; principal-based ALLOW rules deny it, but any policy that does not mention principals — or no policy — lets it through."),
        dict(f="sc2", t="sc2", l="ALLOW with notPrincipals", k="M3 Allow by exclusion", warn=True,
             d="Every identity not listed is allowed, including services deployed next month. Lab 24's checker flags it."),
        dict(f="sc2", t="sc2", l="rule with misspelt field 'method'", k="M4 Silent mismatch", warn=True,
             d="Unknown fields are a validation failure in the checker; a rule that means something other than intended is worse than none."),
        dict(f="sc1", t="sc2", l="port-level STRICT on a PERMISSIVE workload skipped", k="M5 Bulletin 2026-009", warn=True,
             d="In ambient mode in Istio 1.30.0–1.30.7 and 1.31.0–1.31.3 an operator-precedence error skipped port-level STRICT, letting plaintext reach the port. Lab 24 tests that the port-level setting wins."),
    ]
    stepper("ch36-mesh-path", "36.2", "A request through sidecars with STRICT mTLS and authorization — and five misconfigurations",
            "Five columns: the calling application, its sidecar, the receiving sidecar, the ledger application and the control plane "
            "with SPIRE. The normal flow shows identity delivery over SDS, mutual TLS, peer authentication, DENY then ALLOW evaluation "
            "and the inner application check. The second flow shows a pod outside the mesh, a PERMISSIVE namespace, allow by exclusion, "
            "a misspelt field and the port-level precedence bug of ISTIO-SECURITY-2026-009.",
            cols, [("Normal request", normal), ("Misconfigurations", bad)], play_label="Play the request")


if __name__ == "__main__":
    for name in sys.argv[1:] or [n for n in dir() if n.startswith("ch")]:
        globals()[name]()
