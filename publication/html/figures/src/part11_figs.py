"""Interactive figure data for Part XI chapters 57-60A. Run: python3 publication/html/figures/src/part11_figs.py [chNN ...]"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from figgen import cards, stepper  # noqa: E402

B, P, G = "bad", "part", "good"


def ch57():
    rows = ["Workforce SSO and MFA (C-01, C-08)", "Customer identity (C-03)", "Federation broker (C-06)", "Policy decision (C-15, C-16)",
            "Workload identity (C-22, C-23)", "Privileged access (C-13)", "Governance (C-11)", "Detection (C-29)", "Key custody (C-26)",
            "Agent gateway (C-34)"]
    cards("ch57-buildbuy", "57.1", "Build, buy or adopt cloud-native: Enterprise One's capability decisions",
          "Ten platform capabilities against three sourcing options: buy a product, build on open source, or adopt the cloud "
          "provider's native service. Each card states whether the option fits Enterprise One and why; the chosen option for each "
          "capability is the one marked as fitting in Table 57.3.",
          rows, [
              ("Buy a product", [(G, "Chosen: Entra ID"), (P, "Possible; lock-in on customer data"), (P, "Possible"), (P, "Few mature products"),
                                 (B, "No product spans SPIFFE + clouds"), (G, "Chosen: commercial PAM"), (G, "Chosen: commercial IGA"),
                                 (G, "Chosen: SIEM"), (G, "Chosen: HSMs"), (B, "Immature market")]),
              ("Build on open source", [(B, "Unjustified for 10,000 staff"), (G, "Chosen: Keycloak on EKS"), (G, "Chosen: Keycloak realm"),
                                        (G, "Chosen: OPA/Cedar, OpenFGA"), (G, "Chosen: SPIRE"), (B, "Session recording is hard"),
                                        (B, "Workflow and certification UI"), (P, "Detections as code on top"), (B, "Never build custody"),
                                        (G, "Chosen: in-house gateway")]),
              ("Adopt cloud-native", [(P, "Identity Center for AWS only"), (P, "Region-locked CIAM"), (B, "Not for 500 partners"),
                                      (P, "AWS Verified Permissions possible"), (G, "Chosen with SPIRE: Pod Identity"), (P, "Cloud-only"),
                                      (B, "No HR-driven lifecycle"), (P, "Cloud logs only"), (G, "Chosen: AWS KMS"), (P, "Vendor agent gateways emerging")]),
          ], group_label="Sourcing option", tags={"bad": "poor fit", "part": "conditional", "good": "fits"},
          summary=["fits", "conditional", "poor fit"])

    cols = [("team", "App team", "new partner API"), ("cat", "Catalogue", "LF-06/LF-07"), ("idp", "C-03 / C-07", "clients, audiences"),
            ("pol", "C-14 / C-15", "policy"), ("gw", "C-18 gateway", "AZ-01"), ("obs", "C-38 / C-29", "telemetry")]
    paved = [
        dict(f="team", t="cat", l="register settlement-api: owner, data class, partners", k="1 Register"),
        dict(f="cat", t="idp", l="resource indicator, scopes, M2M clients for partners (mTLS-bound)", k="2 Identity", d="Created by pipeline from the catalogue entry; nobody clicks in an admin console."),
        dict(f="cat", t="pol", l="policy package from template; tests in CI", k="3 Policy"),
        dict(f="cat", t="gw", l="route with audience, scope, rate limit, fail closed", k="4 Enforcement"),
        dict(f="cat", t="obs", l="log stream, decision logs, detections enabled", k="5 Telemetry"),
        dict(f="team", t="gw", l="first call in staging: 401 -> token -> 200", k="6 Ready", d="Platform as product: the paved road is faster than the side road."),
    ]
    shadow = [
        dict(f="team", t="team", l="API key in config", k="1 Side road", warn=True,
             d="Attack point: an API outside the platform has no audience, no policy, no logs and no owner in the catalogue."),
        dict(f="team", t="gw", l="exposed through a cloud load balancer, not C-18", k="2 Bypass"),
        dict(f="obs", t="obs", l="external attack-surface scan finds an unknown host", k="3 Found late"),
        dict(f="cat", t="team", l="onboard or shut down within 30 days", k="4 Remediate"),
    ]
    stepper("ch57-onboarding", "57.2", "Onboarding an API onto the identity platform: the paved road and the side road",
            "Six columns: application team, service catalogue, authorization servers, policy administration and decision, API "
            "gateway, telemetry. The first flow registers an API and receives identity, policy, enforcement and telemetry from the "
            "platform. The second shows an API shipped outside the platform and found later.",
            cols, [("Paved road", paved), ("Side road", shadow)], play_label="Play onboarding")


def ch58():
    cols = [("pod", "reporting-export pod", "EKS prod-a"), ("eks", "EKS", "SA token issuer"), ("aws", "AWS STS", "C-10"),
            ("gcp", "Google STS", "WIF pool aws-prod"), ("az", "Microsoft Entra", "FIC on managed identity"), ("svc", "Targets", "S3, BigQuery, Blob")]
    normal = [
        dict(f="pod", t="aws", l="EKS Pod Identity: role prod-reporting-export (session tags ns, sa)", k="1 AWS credentials", d="AF-10; no secret in the pod."),
        dict(f="pod", t="gcp", l="signed GetCallerIdentity request (AWS SigV4) as subject token", k="2 To Google",
             d="The AWS provider of the pool checks the account; attribute_condition admits only this role."),
        dict(f="gcp", t="pod", l="federated token -> service account impersonation", k="3 Google token"),
        dict(f="pod", t="eks", l="projected token, aud api://AzureADTokenExchange", k="4 Kubernetes token"),
        dict(f="pod", t="az", l="client assertion = SA token; FIC issuer, subject, audience match exactly", k="5 To Entra"),
        dict(f="az", t="pod", l="Entra access token for the managed identity", k="6 Azure token"),
        dict(f="pod", t="svc", l="three short-lived credentials, no stored secret", k="7 Call targets"),
    ]
    wildcard = [
        dict(f="pod", t="gcp", l="any role in account 111111111111 presents GetCallerIdentity", k="1 Broad trust", warn=True,
             d="Attack point: a provider without attribute_condition admits every principal in the AWS account (Lab 42 RA-20)."),
        dict(f="gcp", t="svc", l="compromised CI role reads analytics data", k="2 Lateral move across clouds"),
        dict(f="gcp", t="gcp", l="fix: attribute_condition on the exact role ARN", k="3 Narrow"),
    ]
    static = [
        dict(f="pod", t="pod", l="SA key in a Secret", k="1 Static key", warn=True,
             d="Attack point: a long-lived key copied anywhere works anywhere (AP-04 violated); Snowflake-style credential reuse."),
        dict(f="pod", t="svc", l="key used from outside the cluster", k="2 Replay"),
        dict(f="gcp", t="gcp", l="org policy: disable key creation; migrate to federation", k="3 Remove"),
    ]
    stepper("ch58-crosscloud", "58.1", "One workload, three clouds: federation instead of secrets, with two failure modes",
            "Six columns: a reporting pod on EKS, the cluster's token issuer, AWS STS, Google Cloud's security token service, "
            "Microsoft Entra ID and the target services. The first flow obtains AWS credentials through EKS Pod Identity, Google "
            "credentials by presenting a signed GetCallerIdentity request to Workload Identity Federation, and Azure credentials by "
            "presenting the projected service account token to a federated identity credential. The second shows a provider without "
            "an attribute condition; the third a static key.",
            cols, [("Federated", normal), ("No attribute condition", wildcard), ("Static key", static)], play_label="Play federation")


def ch59():
    cols = [("dev", "Engineer / CI", "kubectl, deploy"), ("api", "kube-apiserver", "authn + admission"), ("spire", "SPIRE", "C-22"),
            ("pod", "payments-api pod", "SA payments-api"), ("mesh", "Istio", "C-21"), ("aws", "AWS", "Pod Identity")]
    normal = [
        dict(f="dev", t="api", l="CI OIDC token, aud kubernetes-prod-deploy", k="1 Authenticate",
             d="AuthenticationConfiguration: issuer, audience, CEL claim rule, mapping to ci:..., user rule (Lab 42)."),
        dict(f="api", t="api", l="RBAC: ci:deployers may create Deployments in payments", k="2 Authorize"),
        dict(f="api", t="api", l="VAP: named SA, no automount, digest-pinned image -> admit", k="3 Admission"),
        dict(f="spire", t="pod", l="attest node + workload; SVID spiffe://prod.../ns/payments/sa/payments-api", k="4 Workload identity"),
        dict(f="pod", t="mesh", l="mTLS with SVID to ledger; AuthorizationPolicy allows POST /v1/postings", k="5 Service call", d="AZ-06; FS-06 extended."),
        dict(f="pod", t="aws", l="Pod Identity credentials for role prod-payments-api", k="6 Cloud call", d="AF-10; session tags ns and sa."),
    ]
    reject = [
        dict(f="dev", t="api", l="deploy pod with default SA and :latest image", k="1 Request"),
        dict(f="api", t="dev", l="denied: named SA required; image not pinned by digest", k="2 Admission refuses", warn=True,
             d="Without the policy the pod would get a SPIFFE ID and IAM role meant for nobody in particular."),
    ]
    inject = [
        dict(f="dev", t="api", l="token with group system:masters", k="1 Group injection", warn=True,
             d="Attack point: an IdP group named like a Kubernetes system group."),
        dict(f="api", t="api", l="mapped to oidc:system:masters (prefix) -> no privilege", k="2 Neutralised"),
        dict(f="api", t="api", l="without prefix: userValidationRules refuse system: groups", k="3 Backstop"),
    ]
    stepper("ch59-pod", "59.1", "A deployment and a request through the Kubernetes identity reference architecture",
            "Six columns: an engineer or CI pipeline, the Kubernetes API server, SPIRE, the payments-api pod, the Istio mesh and AWS. "
            "The first flow authenticates a CI deployment with structured authentication, authorizes it, admits the pod, issues its "
            "SPIFFE ID, makes an mTLS call and an AWS call. The second shows admission refusing a pod with the default service "
            "account; the third a group-injection attempt neutralised by prefixed mapping.",
            cols, [("Normal", normal), ("Admission refuses", reject), ("Group injection", inject)], play_label="Play the deployment")


def ch60():
    cols = [("hr", "Halden users", "400, illustrative"), ("adfs", "Halden AD FS", "old IdP"), ("c01", "C-01", "new IdP"),
            ("brk", "C-06 / apps", "relying parties"), ("ops", "Migration team", "gates")]
    normal = [
        dict(f="ops", t="brk", l="inventory: 23 apps trust AD FS; parity test per app", k="1 Inventory",
             d="Lab 45 parity(): every claim difference is an authorization change at cutover."),
        dict(f="ops", t="c01", l="sync identities; configure apps on C-01; passkeys enrolled", k="2 Prepare"),
        dict(f="hr", t="c01", l="pilot 50 users via staged rollout group", k="3 Pilot", d="Microsoft's staged rollout moves selected users to cloud authentication before the domain is defederated."),
        dict(f="ops", t="ops", l="0.4% errors -> proceed", k="4 Gate"),
        dict(f="hr", t="c01", l="early 10% -> general -> privileged last", k="5 Waves"),
        dict(f="ops", t="adfs", l="defederate; AD FS read-only 30 days; decommission", k="6 Retire", d="The retired farm's keys are destroyed, not archived."),
    ]
    rollback = [
        dict(f="hr", t="c01", l="early wave: finance users lose Finance-Admins group", k="1 Parity miss", warn=True,
             d="Attack point (on availability and least privilege): a claim rule missed in migration silently removes or grants access."),
        dict(f="ops", t="ops", l="3% > 1% gate", k="2 Gate trips"),
        dict(f="ops", t="hr", l="remove wave from staged rollout group -> back on AD FS", k="3 Roll back"),
        dict(f="ops", t="c01", l="fix group claim; rerun parity; resume", k="4 Fix forward"),
    ]
    stepper("ch60-migration", "60.1", "Migrating Halden from AD FS to C-01: waves with gates, and a rollback",
            "Five columns: Halden users, the old AD FS, the new workforce IdP C-01, relying parties, and the migration team. The "
            "first flow inventories, tests claim parity, pilots with a staged-rollout group, gates on error rate, migrates in waves "
            "with privileged users last, and retires AD FS. The second shows a parity miss tripping the gate and a rollback.",
            cols, [("Waves", normal), ("Rollback", rollback)], play_label="Play the migration")

    rows = ["Region A lost", "Signing key unavailable in B", "Session store not replicated", "Mass re-authentication storm",
            "Both Regions lost (provider-wide)"]
    cards("ch60-dr", "60.2", "Customer IdP (C-03) designs against five failures (Lab 45)",
          "Five failure scenarios against three designs for the customer identity provider: active-passive with keys only in "
          "Region A, active-passive with a published key in each Region and asynchronous session replication, and active-active "
          "with replicated sessions and capacity for a storm. Outcomes follow Lab 45's failover and capacity tests.",
          rows, [
              ("Active-passive, keys in A", [(B, "B cannot sign tokens"), (B, "Outage"), (B, "All users re-authenticate"), (B, "Undersized B"), (B, "Outage")]),
              ("Active-passive, key per Region", [(P, "Minutes to fail over; in-flight sessions lost"), (G, "B signs with b-key"), (P, "RPO > 0"),
                                                  (P, "Sized for normal peak"), (B, "Outage; break-glass only")]),
              ("Active-active, replicated", [(G, "Traffic shifts"), (G, "Each Region signs"), (G, "Sessions continue"), (G, "Headroom for storm"),
                                             (P, "Degraded: cached sessions only")]),
          ], group_label="Design", tags={"bad": "outage", "part": "degraded", "good": "continues"}, summary=["continues", "degraded", "outage"])


def ch60a():
    cols = [("cli", "Client", "browser / app / service"), ("mid", "Network path", "middlebox, recorder"), ("srv", "C-18 edge", "TLS 1.3"),
            ("ks", "Key schedule", "HKDF")]
    hybrid = [
        dict(f="cli", t="srv", l="ClientHello key_share X25519MLKEM768: ek(1184) || x25519(32)", k="1 Offer",
             m="NamedGroup 0x11EC (4588), RFC 10024"),
        dict(f="srv", t="cli", l="ServerHello key_share: ct(1088) || x25519(32)", k="2 Respond"),
        dict(f="cli", t="ks", l="shared secret = ML-KEM ss(32) || X25519 ss(32)", k="3 Combine",
             d="Secure if either component holds: the classical part against today's attacks, ML-KEM against a future quantum computer."),
        dict(f="mid", t="mid", l="records the handshake and traffic", k="4 Harvest", d="Recorded traffic stays confidential: the ML-KEM part cannot be undone later."),
    ]
    downgrade = [
        dict(f="cli", t="mid", l="offers X25519MLKEM768, X25519", k="1 Offer"),
        dict(f="mid", t="srv", l="old middlebox drops the large ClientHello / strips the group", k="2 Interference", warn=True,
             d="Attack point (or simple breakage): the 1.2 kB key share does not fit old assumptions; fallback to classical."),
        dict(f="srv", t="cli", l="X25519 only", k="3 Classical"),
        dict(f="cli", t="cli", l="policy decides", k="4 Policy", d="Lab 41 negotiate(): internal paths are hybrid-required."),
    ]
    hndl = [
        dict(f="cli", t="srv", l="classical handshake (today)", k="1 2026"),
        dict(f="mid", t="mid", l="adversary stores ciphertext", k="2 Harvest", warn=True),
        dict(f="mid", t="mid", l="cryptographically relevant quantum computer (hypothetical, date unknown)", k="3 Later"),
        dict(f="mid", t="mid", l="recover X25519 secret -> decrypt stored sessions incl. tokens in them", k="4 Decrypt",
             d="Tokens inside are long expired; long-lived data (customer records, refresh tokens with long lifetimes) is not."),
    ]
    stepper("ch60a-hybrid", "60A.1", "Hybrid key agreement in TLS 1.3: the handshake, a downgrade, and harvest-now-decrypt-later",
            "Four columns: client, network path, the Enterprise One edge and the TLS key schedule. The first flow shows the "
            "X25519MLKEM768 key shares and the concatenated shared secret. The second shows a middlebox forcing classical key "
            "agreement and the client's policy deciding. The third shows why recorded classical sessions are at risk later.",
            cols, [("Hybrid", hybrid), ("Downgrade", downgrade), ("Harvest now, decrypt later", hndl)], play_label="Play the handshake")

    rows = ["Edge TLS (C-18)", "Mesh mTLS (C-21)", "Partner API mTLS (AF-13)", "Offline root CA (C-25)", "SPIRE CA (C-22)",
            "Workforce IdP signing (C-01)", "Customer AS signing (C-03)", "SAML to SaaS (AF-02)", "Customer passkeys (C-08)", "Agent code signing"]
    cards("ch60a-waves", "60A.2", "Enterprise One's cryptographic inventory, classified and placed in waves (Lab 41)",
          "Ten inventory items with their quantum risk and migration wave from Lab 41's plan: key exchange with long-lived secrecy "
          "first, long-lived trust anchors second, short-lived signatures last, with blockers named.",
          rows, [("Risk and wave", [(B, "HNDL: wave 1"), (B, "HNDL: wave 1"), (B, "HNDL: wave 1, blocked by partner stacks"),
                                    (P, "Trust anchor: wave 2, blocked by HSM firmware"), (G, "Short-lived: wave 3"), (G, "Wave 3, vendor-dependent"),
                                    (G, "Wave 3, RP libraries"), (G, "Wave 3, SaaS-dependent"), (G, "Wave 3, authenticator-dependent"),
                                    (P, "Trust anchor: wave 2 (AWS KMS ML-DSA)")])],
          group_label="Plan", tags={"bad": "urgent", "part": "plan now", "good": "later"}, summary=["later", "plan now", "urgent"])


if __name__ == "__main__":
    for name in sys.argv[1:] or [n for n in dir() if n.startswith("ch")]:
        globals()[name]()
