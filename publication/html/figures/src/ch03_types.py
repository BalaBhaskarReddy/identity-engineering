"""Single source for Chapter 3's identity-type data.

Generates (1) publication/html/figures/ch03-taxonomy.html (Interactive Figure 3.1) and
(2) the static fallback table printed to stdout for the manuscript, so that the figure and
the text always make the same claims (EDITORIAL_GUIDELINES §8.1).
Run: python3 publication/html/figures/src/ch03_types.py > /tmp/ch03_static.md
"""
import json, os

GROUPS = ["Human", "Non-human: registrations and accounts", "Non-human: running software and hardware", "Hybrid: agents and holder-held credentials"]

T = [
 dict(k="workforce", n="Workforce", g=0,
      what="Employees and contractors working for Enterprise One.",
      e1="10,000 people, including about 1,500 contractors",
      src="HR system (C-12); vendor management and a sponsor for contractors",
      cred="Device-bound passkeys on managed devices",
      asr="Identity proofing at hiring to identity assurance level 2 (IAL2); authentication assurance level 2 (AAL2) at sign-in",
      life="HR joiner, mover and leaver events (LF-01 to LF-03)",
      risk="Phishing, push fatigue and help-desk recovery abuse; leavers left active",
      ch="5, 8, 41, 44"),
 dict(k="consumer", n="Consumer", g=0,
      what="Retail customers using web and mobile channels.",
      e1="2,000,000 customers",
      src="Self-registration, with identity proofing for regulated products",
      cred="Synced passkeys; password plus one-time code as fallback",
      asr="IAL per product; AAL1 for browsing, AAL2 for payments and profile changes",
      life="Customer-driven registration, recovery and closure (LF-04, LF-05)",
      risk="Account takeover, credential stuffing, fraud at registration and recovery",
      ch="6–8, 11, 20, 51"),
 dict(k="partner", n="Partner", g=0,
      what="Staff of business partners using Enterprise One portals.",
      e1="Users of 500 partner organizations",
      src="The partner's own identity provider, under contract",
      cred="The partner's credentials, federated through the broker (C-06)",
      asr="Contractual minimums; authentication context carried in the assertion; federation assurance level 2 (FAL2) target",
      life="Partner's processes plus partner onboarding and offboarding (LF-08)",
      risk="Partner leavers who can still sign in; over-broad trust; local fallback accounts",
      ch="17, 48"),
 dict(k="privileged", n="Privileged", g=0,
      what="Dedicated administrative accounts of workforce people, separate from their everyday accounts.",
      e1="About 300 administrators",
      src="HR plus role assignment in identity governance (C-11)",
      cred="Hardware security keys; just-in-time elevation through privileged access management (PAM, C-13)",
      asr="AAL3",
      life="Role assignment, time-bound elevation and periodic certification",
      risk="Standing privilege; privilege on everyday accounts; hijacked admin sessions",
      ch="43"),
 dict(k="application", n="Application", g=1,
      what="Registrations of software with an identity provider or authorization server: OAuth clients and SAML service providers.",
      e1="300 internal applications plus external clients",
      src="Application registry with an accountable owner",
      cred="Private-key JSON Web Token (JWT) or mutual Transport Layer Security (TLS) client authentication; SAML metadata signing keys",
      asr="Registration review; strength of client authentication",
      life="Application onboarding and decommissioning (LF-07)",
      risk="Leaked client secrets; over-scoped consent; abandoned registrations",
      ch="13, 14, 29"),
 dict(k="service", n="Service account", g=1,
      what="Account records created for software in an identity store: a directory, database, software-as-a-service (SaaS) tenant or cluster.",
      e1="Legacy directory, database and SaaS service accounts",
      src="The requesting team, recorded with an owner in identity governance",
      cred="Administered passwords or keytabs; passwords managed by the directory (group Managed Service Accounts) where supported",
      asr="Owner attestation and periodic review",
      life="Request, periodic review and retirement",
      risk="Never-expiring passwords; shared or human use; orphaned accounts",
      ch="18, 29, 35, 44"),
 dict(k="machine", n="Machine (host)", g=2,
      what="Hosts: servers and operating-system instances, physical or virtual, with their computer accounts and host certificates.",
      e1="About 2,000 on-premises servers",
      src="Configuration management database (CMDB)",
      cred="Machine certificates from the private public key infrastructure (PKI, C-25); Kerberos computer accounts (C-02)",
      asr="Enrollment during provisioning; hardware key protection where available",
      life="Provisioning, certificate renewal and decommissioning",
      risk="Expired certificates causing outages; certificates of retired hosts left valid",
      ch="18, 31"),
 dict(k="device", n="Device", g=2,
      what="Physical endpoints: laptops, phones, appliances and Internet of Things (IoT) devices.",
      e1="About 17,000 managed devices",
      src="Unified endpoint management (UEM, C-31)",
      cred="Device certificates with keys in a Trusted Platform Module (TPM) or secure enclave; IEEE 802.1AR identifiers where supported",
      asr="Hardware attestation and device posture",
      life="Device enrollment and retirement (LF-11)",
      risk="Keys extracted from unprotected devices; lost devices; posture drift",
      ch="31A"),
 dict(k="workload", n="Workload", g=2,
      what="Identifiers for running software, issued by a workload identity platform after it verifies the workload.",
      e1="200 microservices, plus cloud workloads and continuous integration and delivery (CI/CD) pipelines",
      src="Service catalogue, deployment manifests and infrastructure as code",
      cred="SPIFFE Verifiable Identity Documents (SVIDs) from the SPIFFE Runtime Environment (SPIRE, C-22); AWS Security Token Service (STS) sessions via Amazon Elastic Kubernetes Service (EKS) Pod Identity or IAM Roles for Service Accounts (IRSA, C-23); OpenID Connect tokens from the CI platform (C-33)",
      asr="Platform attestation",
      life="Deployment (LF-06); short-lived credentials renewed automatically (actual acceptance periods are platform-dependent)",
      risk="Theft and replay of platform-issued tokens; stored secrets instead of attestation; one identity shared by many workloads",
      ch="29–33, 36"),
 dict(k="api", n="API (resource)", g=1,
      what="A protected resource, identified so that tokens can be issued for it and checked by it.",
      e1="100 externally exposed APIs",
      src="API catalogue",
      cred="None presented to callers as a principal; a resource identifier used as token audience, plus a TLS server certificate",
      asr="Audience restriction; integrity of its metadata",
      life="API publication and retirement",
      risk="Tokens accepted for the wrong audience; undocumented (shadow) APIs",
      ch="21, 45"),
 dict(k="agent", n="AI agent", g=3,
      what="Software that decides which actions to take, acting for a person or organization.",
      e1="Tens of internal agent types, a customer-facing agent, partner-operated agents",
      src="Agent registry for Enterprise One's agents (run on C-35); partner onboarding for partner-operated agents",
      cred="Enterprise One agents: own workload identity plus delegated tokens from token exchange (C-17); partner agents: the partner's OAuth client credentials from the machine-to-machine (M2M) authorization server (C-07) with agent-identifier claims",
      asr="Workload attestation plus delegation policy; for partner agents, client authentication plus contract",
      life="Agent registration and retirement (LF-10) or partner offboarding (LF-08); a delegation per task",
      risk="Over-broad delegation; injected instructions turning it into a confused deputy; holding user credentials",
      ch="52, 52A"),
 dict(k="decentralized", n="Decentralized", g=3,
      what="A trust model rather than a population: identifiers and credentials held and presented by their subject.",
      e1="Optional customer onboarding with wallet credentials",
      src="Credential issuers (for example governments and banks); the holder controls the wallet",
      cred="Wallet-held verifiable credentials (SD-JWT-based credentials, ISO mobile documents); decentralized identifiers (DIDs)",
      asr="Trust in the issuer plus proof that the presenter is the holder",
      life="Issuance and status by the issuer; presentation by the holder",
      risk="Issuer trust management; revocation and status checking; correlation across verifiers",
      ch="49–51"),
]

DIMS = [("src", "Authoritative source"), ("cred", "Credential"), ("asr", "Assurance"), ("life", "Lifecycle trigger"), ("risk", "Characteristic risk")]

def html():
    data = json.dumps({"groups": GROUPS, "types": T, "dims": DIMS}, ensure_ascii=False)
    return """<figure class="ifig" id="fig-ch03-tax" aria-labelledby="fig-ch03-tax-t">
  <div class="ifig-head">
    <div><div class="ifig-badge">Interactive figure 3.1</div><div class="ifig-title" id="fig-ch03-tax-t">Twelve identity types at Enterprise One — compare them along one dimension, or open one</div></div>
    <div class="controls" role="group" aria-label="Choose a dimension"></div>
  </div>
  <div class="ifig-body">
    <div class="groups"></div>
    <div class="panel" aria-live="polite"></div>
    <div class="note">Population figures are Enterprise One planning assumptions (reference architecture, §1 and §5). Each type is specified in the chapters shown.</div>
  </div>
  <style>
    #fig-ch03-tax .groups { display: grid; gap: 10px; }
    #fig-ch03-tax .grp h5 { margin: 0 0 6px; font-size: 11px; letter-spacing: 0.08em; text-transform: uppercase; color: var(--muted); }
    #fig-ch03-tax .cards { display: grid; grid-template-columns: repeat(auto-fill, minmax(190px, 1fr)); gap: 8px; }
    #fig-ch03-tax .card { text-align: left; font: inherit; color: inherit; border: 1px solid var(--rule); border-radius: 9px; padding: 8px 10px; background: var(--paper);
      cursor: pointer; font-size: 13px; line-height: 1.38; transition: background 0.35s ease, border-color 0.35s ease; }
    #fig-ch03-tax .card b { display: block; font-size: 13.5px; margin-bottom: 3px; }
    #fig-ch03-tax .card .v { color: var(--ink); }
    #fig-ch03-tax .card[aria-pressed="true"] { border-color: var(--accent); background: var(--accent-soft); }
    #fig-ch03-tax .card.flash { background: var(--accent-soft); }
    #fig-ch03-tax .panel { margin-top: 12px; }
    #fig-ch03-tax dl { display: grid; grid-template-columns: 11em 1fr; gap: 4px 12px; margin: 6px 0 0; font-size: 13.5px; }
    #fig-ch03-tax dt { color: var(--muted); }
    #fig-ch03-tax dd { margin: 0; }
    @media (max-width: 640px) { #fig-ch03-tax dl { grid-template-columns: 1fr; } }
  </style>
  <script>
  (function () {
    var root = document.getElementById("fig-ch03-tax"), B = window.Book, D = %DATA%;
    var head = root.querySelector(".controls"), wrap = root.querySelector(".groups"), panel = root.querySelector(".panel");
    var dim = "src", sel = null, cards = {};
    D.groups.forEach(function (g, gi) {
      var sec = document.createElement("div"); sec.className = "grp";
      sec.innerHTML = "<h5>" + g + "</h5><div class='cards'></div>";
      var box = sec.querySelector(".cards");
      D.types.filter(function (t) { return t.g === gi; }).forEach(function (t) {
        var b = document.createElement("button"); b.type = "button"; b.className = "card"; b.setAttribute("aria-pressed", "false");
        b.innerHTML = "<b>" + t.n + "</b><span class='v'></span>";
        b.onclick = function () { open(t.k); };
        box.appendChild(b); cards[t.k] = b;
      });
      wrap.appendChild(sec);
    });
    var dbtns = D.dims.map(function (d) {
      var b = document.createElement("button"); b.className = "btn"; b.type = "button"; b.textContent = d[1];
      b.onclick = function () { setDim(d[0]); }; head.appendChild(b); return [d[0], b];
    });
    function setDim(k) {
      dim = k;
      dbtns.forEach(function (p) { p[1].setAttribute("aria-pressed", p[0] === k ? "true" : "false"); });
      D.types.forEach(function (t, i) {
        var c = cards[t.k], set = function () { c.querySelector(".v").textContent = t[k]; c.classList.add("flash"); setTimeout(function () { c.classList.remove("flash"); }, 400); };
        if (B.reducedMotion()) set(); else setTimeout(set, i * 35);
      });
    }
    function open(k) {
      sel = k;
      var t = D.types.filter(function (x) { return x.k === k; })[0];
      Object.keys(cards).forEach(function (x) { cards[x].setAttribute("aria-pressed", x === k ? "true" : "false"); });
      var rows = [["What it is", t.what], ["At Enterprise One", t.e1]].concat(D.dims.map(function (d) { return [d[1], t[d[0]]]; })).concat([["Chapters", t.ch]]);
      panel.innerHTML = "<span class='k'>" + D.groups[t.g] + "</span><strong>" + t.n + "</strong><dl>" +
        rows.map(function (r) { return "<dt>" + r[0] + "</dt><dd>" + r[1] + "</dd>"; }).join("") + "</dl>";
    }
    setDim("src"); open("workload");
  })();
  </script>
</figure>
""".replace("%DATA%", data)


Q = {
 "q1": ("Is the identity you are classifying used by a person, signing in for themselves?", [("Yes", "q2"), ("No, it is used by software or hardware", "q4")]),
 "q2": ("Who established the identity?", [("Enterprise One, because the person works for it", "q3"),
        ("Enterprise One, because the person is a customer", "=consumer"), ("The person's own employer, a partner organization", "=partner"),
        ("An issuer the person chose; they present it from their own wallet", "=decentralized")]),
 "q3": ("Is this the account the person uses for administrative tasks?", [("Yes", "=privileged"), ("No, their everyday account", "=workforce")]),
 "q4": ("Does it decide which actions to take, on behalf of a person or organization (for example, an agent built on a language model)?", [("Yes", "=agent"), ("No", "q5")]),
 "q5": ("Is this identity the host's own identity, such as the computer account or host certificate of a server or operating-system instance, rather than a session issued to software running on it?", [("Yes", "=machine"), ("No", "q6")]),
 "q6": ("Is this identity the device's own identity, such as the certificate of a laptop, phone, appliance or sensor?", [("Yes", "=device"), ("No", "q7")]),
 "q7": ("Is this identity a registration with an identity provider or authorization server (an OAuth client or SAML service provider)?", [("Yes", "=application"), ("No", "q8")]),
 "q8": ("Is this identity a resource identifier that tokens are issued for (an audience), rather than something that calls?", [("Yes", "=api"), ("No", "q9")]),
 "q9": ("Is it an identifier for running software issued by a workload identity platform after verifying the workload?", [("Yes", "=workload"), ("No, it is an account record created for software in a directory, database, SaaS tenant or cluster", "=service")]),
}
NOTES = {
 "consumer": "If the customer presents wallet credentials, the decentralized trust model also applies.",
 "workforce": "If several people sign in with this account, it is a shared account: Enterprise One allows these only as controlled break-glass accounts (Chapter 43).",
 "privileged": "The same person also has an everyday workforce account; the two are kept separate. A privileged account shared by several people loses individual accountability (Chapter 43).",
 "service": "Record its credential maturity: an administered secret, a directory-managed password (for example a group Managed Service Account), or platform-issued credentials. Enterprise One policy (AP-04) is to move to workload identity wherever the platform allows.",
 "application": "The same software usually also has a workload identity when it runs, and its API has an API identity; classify each identity separately.",
 "workload": "If the workload is also an OAuth client, it has an application identity as well. Platform-issued tokens are nominally short-lived, but platforms may accept them for much longer, and they can be stolen and replayed while accepted.",
 "machine": "A host keeps its machine type even when its key is protected by a TPM; hardware protection is part of the credential's maturity, not a different type. Sessions issued to software on the host, such as instance-role or IAM Roles Anywhere sessions, are workload identities.",
 "agent": "Enterprise One's agents present their own workload identity plus a delegated token (AP-11). Partner-operated agents reach Enterprise One as the partner's OAuth client, carrying agent-identifier claims that the partner asserts; per-agent accountability for them is contractual.",
 "decentralized": "The person is still a customer, partner or employee; what changes is who issues and holds the credential.",
}

def classify_html():
    tmap = {t["k"]: {"n": t["n"], "what": t["what"], "cred": t["cred"], "ch": t["ch"], "note": NOTES.get(t["k"], "")} for t in T}
    data = json.dumps({"q": Q, "t": tmap}, ensure_ascii=False)
    return """<figure class="ifig" id="fig-ch03-cls" aria-labelledby="fig-ch03-cls-t">
  <div class="ifig-head">
    <div><div class="ifig-badge">Interactive figure 3.3</div><div class="ifig-title" id="fig-ch03-cls-t">Classify an identity — answer up to seven questions</div></div>
    <div class="controls"><button class="btn" type="button" data-act="back">Back</button><button class="btn" type="button" data-act="reset">Start again</button></div>
  </div>
  <div class="ifig-body">
    <ol class="trail" aria-label="Answers so far"></ol>
    <div class="ask" aria-live="polite"></div>
    <div class="note">The questions follow the decision tree in Section 3.5.2. One entity can hold several identities, so classify each identity separately.</div>
  </div>
  <style>
    #fig-ch03-cls .trail { margin: 0 0 10px; padding-left: 1.2em; font-size: 13px; color: var(--muted); }
    #fig-ch03-cls .trail li { margin: 2px 0; }
    #fig-ch03-cls .ask .q { font-weight: 600; font-size: 15px; margin-bottom: 10px; }
    #fig-ch03-cls .ask .opts { display: grid; gap: 6px; max-width: 640px; }
    #fig-ch03-cls .ask .opts .btn { text-align: left; justify-content: flex-start; }
    #fig-ch03-cls .res { border: 1px solid var(--accent); background: var(--accent-soft); border-radius: 10px; padding: 12px 14px; }
    #fig-ch03-cls .res b { font-size: 16px; }
    #fig-ch03-cls .res p { margin: 6px 0 0; font-size: 13.5px; }
  </style>
  <script>
  (function () {
    var root = document.getElementById("fig-ch03-cls"), D = %DATA%;
    var trail = root.querySelector(".trail"), ask = root.querySelector(".ask"), path = [];
    function render() {
      trail.innerHTML = path.map(function (p) { return "<li>" + D.q[p[0]][0] + " <strong>" + p[1] + "</strong></li>"; }).join("");
      var cur = path.length ? path[path.length - 1][2] : "q1";
      if (cur.charAt(0) === "=") {
        var t = D.t[cur.slice(1)];
        ask.innerHTML = "<div class='res'><span class='k'>Identity type</span><br><b>" + t.n + "</b><p>" + t.what + "</p><p><strong>Typical credential:</strong> " + t.cred +
          "</p>" + (t.note ? "<p>" + t.note + "</p>" : "") + "<p><strong>Chapters:</strong> " + t.ch + "</p></div>";
        return;
      }
      var q = D.q[cur];
      ask.innerHTML = "<div class='q'>" + q[0] + "</div><div class='opts'></div>";
      var opts = ask.querySelector(".opts");
      q[1].forEach(function (o) {
        var b = document.createElement("button"); b.className = "btn"; b.type = "button"; b.textContent = o[0];
        b.onclick = function () { path.push([cur, o[0], o[1]]); render(); };
        opts.appendChild(b);
      });
    }
    root.querySelector("[data-act=back]").onclick = function () { path.pop(); render(); };
    root.querySelector("[data-act=reset]").onclick = function () { path = []; render(); };
    render();
  })();
  </script>
</figure>
""".replace("%DATA%", data)

def mermaid_tree():
    names = {t["k"]: t["n"] for t in T}
    out = ["flowchart TD"]
    for qk, (txt, opts) in Q.items():
        short = txt.replace('"', "'")
        out.append(f'    {qk}{{"{short}"}}')
    for qk, (txt, opts) in Q.items():
        for label, dest in opts:
            if dest.startswith("="):
                node = "r_" + dest[1:]
                out.append(f'    {qk} -- "{label}" --> {node}["{names[dest[1:]]}"]')
            else:
                out.append(f'    {qk} -- "{label}" --> {dest}')
    return "\n".join(out).replace(";", ",")

def static():
    lines = ["| Type | Group | At Enterprise One | Authoritative source | Credential | Assurance | Lifecycle trigger | Characteristic risk | Chapters |",
             "|---|---|---|---|---|---|---|---|---|"]
    for t in T:
        lines.append("| " + " | ".join([t["n"], GROUPS[t["g"]], t["e1"], t["src"], t["cred"], t["asr"], t["life"], t["risk"], t["ch"]]) + " |")
    return "\n".join(lines)

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    open(os.path.join(here, "..", "ch03-taxonomy.html"), "w").write(html())
    open(os.path.join(here, "..", "ch03-classify.html"), "w").write(classify_html())
    print(static())
    print("\n=====MERMAID=====\n" + mermaid_tree())
