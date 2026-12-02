"""Single source for Chapter 4's role map (Interactive Figure 4.1) and failure-propagation
explorer (Interactive Figure 4.4). Also prints the static fallback tables for the manuscript.
Run: python3 publication/html/figures/src/ch04_data.py > /tmp/ch04_static.md
"""
import json, os

ROLES = [
 ("auth-src", "Authoritative source", "Says which identities should exist and with what attributes"),
 ("directory", "Directory", "Stores identities and attributes and answers lookups"),
 ("cred-store", "Credential store", "Holds authenticator records: password hashes, passkey public keys, secrets"),
 ("verifier", "Verifier (authenticator)", "Checks authenticators presented by a claimant (NIST SP 800-63B sense)"),
 ("idp", "Identity provider / OpenID Provider", "Issues assertions, ID tokens or tickets about authenticated subjects"),
 ("rp", "Relying party / service provider", "Accepts assertions, ID tokens or credentials from an issuer it trusts"),
 ("as", "Authorization server / token service", "Issues access tokens, tickets or temporary credentials; exchanges tokens"),
 ("rs", "Resource server", "Accepts access tokens and serves protected resources"),
 ("broker", "Federation broker", "Is an RP to upstream IdPs and an IdP to downstream RPs"),
 ("pep", "Policy enforcement point (PEP)", "Applies decisions in the request path"),
 ("pdp", "Policy decision point (PDP)", "Evaluates policy and returns decisions"),
 ("pip", "Policy information point (PIP)", "Supplies attributes to decisions"),
 ("pap", "Policy administration point (PAP)", "Authors, reviews and publishes policy"),
 ("trust", "Trust authority", "Issues the certificates, keys or statements others anchor trust on"),
 ("keys", "Key custody", "Protects and uses private keys on behalf of other components"),
 ("vc", "Credential issuer / presentation verifier", "Issues verifiable credentials, or verifies credentials a holder presents (OpenID4VCI, OpenID4VP)"),
 ("signals", "Signal transmitter / receiver", "Sends or receives security events about sessions and accounts"),
]

# Identity-plane components (selection). Omitted: runtime and tooling components without an identity
# role of their own (C-20 EKS, C-27 secrets, C-28 cert-manager, C-29 SIEM, C-31 UEM, C-32 NAC, C-35 agents, C-38 logging).
COMP = [
 ("C-12", "HR system", ["auth-src"]),
 ("C-11", "Identity governance (IGA)", ["auth-src", "pip", "pap"]),
 ("C-37", "SCIM services", ["directory"]),
 ("C-02", "Active Directory", ["directory", "cred-store", "verifier", "idp", "as", "pip"]),
 ("C-01", "Workforce IdP (Entra ID)", ["directory", "verifier", "idp", "as", "pdp", "signals"]),
 ("C-08", "MFA and passkey services", ["verifier"]),
 ("C-03", "Customer IdP (Keycloak)", ["verifier", "idp", "as", "signals"]),
 ("C-04", "Customer identity store", ["directory", "cred-store"]),
 ("C-05", "Risk engine", ["pip", "signals"]),
 ("C-06", "Partner federation broker", ["broker", "rp", "idp"]),
 ("C-09", "AWS IAM Identity Center", ["broker", "rp", "idp"]),
 ("C-10", "AWS IAM / STS", ["as", "pdp"]),
 ("C-07", "M2M authorization server", ["as", "verifier"]),
 ("C-17", "Token exchange service", ["as"]),
 ("C-33", "CI/CD platform (pipeline OIDC tokens)", ["idp"]),
 ("C-23", "EKS Pod Identity / IRSA", ["rp"]),
 ("C-24", "IAM Roles Anywhere", ["rp"]),
 ("C-13", "PAM platform", ["cred-store", "pep", "pdp"]),
 ("C-14", "Policy administration", ["pap"]),
 ("C-15", "Policy decision service", ["pdp"]),
 ("C-16", "Relationship store", ["pdp", "pip"]),
 ("C-18", "API gateway", ["pep", "rs"]),
 ("C-19", "Identity-aware proxy", ["pep", "rp"]),
 ("C-21", "Service mesh", ["pep"]),
 ("C-34", "MCP gateway", ["pep", "rs"]),
 ("C-22", "SPIRE", ["verifier", "trust"]),
 ("C-25", "Private PKI", ["trust"]),
 ("C-26", "HSM / KMS", ["keys"]),
 ("C-30", "Shared Signals hub", ["signals"]),
 ("C-36", "Verifiable credential issuer / verifier", ["vc"]),
]
# C-02: the Kerberos KDC is both the authenticating party and a ticket-granting token service; its tickets
# are not OAuth access tokens. AD also supplies group attributes to decisions (PIP).

# Failure-propagation scenarios: origin component, mode, affected component IDs (or external labels).
NODES = [  # id, label, layer
 ("C-26", "HSM / KMS", 0), ("C-25", "Private PKI", 0), ("C-01", "Workforce IdP (Entra ID)", 0), ("C-03", "Customer IdP", 0),
 ("C-06", "Partner broker", 0), ("C-09", "AWS IAM Identity Center", 0), ("C-13", "PAM", 0),
 ("C-14", "Policy administration", 0), ("C-15", "PDP", 0), ("C-22", "SPIRE", 0),
 ("C-19", "Identity-aware proxy", 1), ("WAPP", "Workforce apps and SaaS", 1), ("AWSACC", "AWS accounts", 1),
 ("C-18", "API gateway", 1), ("CAPI", "Customer APIs", 1), ("PPORT", "Partner portals", 1),
 ("C-21", "Service mesh", 1), ("SVC", "Microservices", 1), ("C-24", "IAM Roles Anywhere", 1),
 ("PIDP", "A partner's IdP", 2), ("MSFT", "IdP vendor (Microsoft)", 2),
]
KINDS = ("Key trust", "Configuration trust", "Transitive trust", "Runtime dependency")
SCEN = [
 dict(k="wf-key", n="Workforce IdP signing key stolen", mode="Compromise", origin="C-01",
      hit=["C-19", "WAPP", "C-09", "AWSACC", "C-13", "C-18"],
      via="Key trust: every relying party accepts any token signed with the key, whoever signed it — including the federation into AWS (C-09) and privileged elevation (C-13).",
      bound="Not bounded by token lifetime: the attacker mints new tokens. The key is held by the IdP vendor, so the bound is the vendor's detection and key roll plus how fast relying parties drop the old key from their caches.",
      fix="Vendor custody is a trust decision: rely on the vendor's assurance and incident commitments. On Enterprise One's side: accept only keys currently published in the issuer's metadata and flush key caches on demand; tenant- and audience-restricted validation; detect tokens with no matching sign-in event; rehearsed distrust runbook.",
      ch="4A, 12A, 56"),
 dict(k="wf-down", n="Workforce IdP unavailable", mode="Outage", origin="C-01",
      hit=["C-19", "WAPP", "C-09", "AWSACC", "C-13"],
      via="Runtime dependency: new sign-ins, token refreshes, AWS console federation and privileged elevation need the IdP.",
      bound="Existing sessions and unexpired tokens keep working while relying parties validate locally with cached keys — until those caches expire and a refetch also fails; impact grows as sessions expire.",
      fix="The vendor's availability commitments; session and token lifetimes chosen with outage tolerance in mind; tested break-glass access for AWS and PAM (Chapter 43).",
      ch="43, 60"),
 dict(k="broker", n="Partner broker compromised", mode="Compromise", origin="C-06",
      hit=["PPORT", "C-01", "C-03", "WAPP", "CAPI", "C-18"],
      via="Transitive trust: the partner portals and both identity planes accept what the broker asserts about partner users, and pass it on to their own relying parties.",
      bound="Bounded to the brokered accounts and the access granted to them in each plane — provided each plane binds the broker's issuer to partner-only identities and roles. Without that binding, the broker can assert any user.",
      fix="The broker's own signing keys (self-hosted Keycloak; a recorded custody exception, Chapter 4A) under administrative separation and signing-log reconciliation; each plane maps brokered users to partner-only identities and roles; per-partner policies; monitoring of broker administration; broker kill switch.",
      ch="17, 48"),
 dict(k="partner-idp", n="One partner's IdP compromised", mode="Compromise", origin="PIDP",
      hit=["C-06", "PPORT"],
      via="Key trust: the broker accepts assertions signed with that partner's key, as configured in federation metadata.",
      bound="Bounded to that partner's tenant only if the broker binds each partner issuer to its own tenant and attribute namespace; otherwise the partner can assert users of other partners.",
      fix="Issuer-to-tenant binding at the broker; reject assertions about subjects outside the partner's namespace; downstream assertions carry the original partner issuer; partner-level kill switch.",
      ch="17, 48"),
 dict(k="pdp-dist", n="Policy bundle distribution unavailable", mode="Outage", origin="C-14",
      hit=["C-15", "C-18", "C-21"],
      via="Runtime dependency: PDP replicas near each enforcement point (AP-06) depend on the bundle service for new policy, and act on stale policy without it.",
      bound="Decisions continue on the last bundle; staleness grows until distribution recovers, and urgent policy changes (such as a revoked entitlement) do not take effect.",
      fix="Bundle age monitoring with a maximum staleness per path; emergency deny lists that can be pushed by another route; redundant distribution.",
      ch="27, 60"),
 dict(k="pdp-local", n="Local PDP replica unavailable (payments)", mode="Outage", origin="C-15",
      hit=["C-18", "CAPI"],
      via="Runtime dependency: the payment API's enforcement point needs a decision for each request from its local replica.",
      bound="Bounded to the paths that replica serves: payment and privileged paths fail closed (AP-07) and stop; other paths behave according to their declared fail mode.",
      fix="More than one replica per enforcement point; explicit fail modes per path; capacity and latency budgets.",
      ch="27, 60"),
 dict(k="pap-tamper", n="Policy store tampered with", mode="Compromise", origin="C-14",
      hit=["C-15", "C-18", "C-21", "CAPI", "SVC"],
      via="Configuration trust: every decision point loads the policy bundle it is given.",
      bound="Not bounded by enforcement: the enforcement points faithfully apply the wrong policy.",
      fix="Policy as code with review; signed policy bundles verified by the PDP; alerts on policy changes outside the pipeline.",
      ch="25, 27"),
 dict(k="ca-key", n="Issuing CA key compromised", mode="Compromise", origin="C-25",
      hit=["C-22", "C-21", "SVC", "C-24", "C-18"],
      via="Key trust (certificates): anything whose trust anchor is the compromised CA or its root accepts certificates the attacker issues.",
      bound="Every relying party anchored on the compromised CA or its root, until the CA is removed from trust bundles or revoked and relying parties check revocation (many mesh and workload validators do not). Short certificate lifetimes limit how long issued certificates live, not how long the attacker can issue.",
      fix="Issuing CA keys in HSM; name constraints on issuing CAs; anchor on the issuing CA rather than the root where the platform allows; revocation checking where feasible; rehearsed trust-bundle replacement; the offline root allows a replacement CA (recovery).",
      ch="31, 56"),
 dict(k="spire-down", n="SPIRE server unavailable", mode="Outage", origin="C-22",
      hit=["C-21", "SVC"],
      via="Runtime dependency: agents need new SVIDs as old ones near expiry; new nodes and new registration entries need the server.",
      bound="Running workloads keep valid SVIDs up to the SVID lifetime (SPIRE defaults: 1 hour for X.509-SVIDs, 5 minutes for JWT-SVIDs; Enterprise One's values are set in Chapter 32). New nodes and new registration entries fail first; new pods on existing nodes may still be served from the agent's cache.",
      fix="Highly available SPIRE servers; SVID lifetimes longer than the target recovery time; alerts on issuance failures.",
      ch="32, 60"),
 dict(k="hsm-key", n="Key custody misused (signing on demand)", mode="Compromise", origin="C-26",
      hit=["C-25", "C-22", "C-21", "SVC", "C-24", "C-15", "C-18"],
      via="Key trust: everything that trusts a key the custody service holds — CA certificates and signed policy bundles. (The workforce IdP's keys are vendor-held, and the Keycloak issuers' keys sit in their own key providers; Chapter 4A, Table 4A.6.)",
      bound="Key extraction is prevented by hardware, but a principal allowed to request signatures can still sign; bounded by key-usage permissions and logging.",
      fix="Separate key administrators from key users (AP-09); per-key usage policies; signing logs reconciled with issuance logs; dual control for roots.",
      ch="4A, 31, 35"),
]
for _s in SCEN:
    assert _s["via"].split(":")[0].split(" (")[0] in KINDS, _s["k"]


def roles_html():
    data = json.dumps({"roles": ROLES, "comp": COMP}, ensure_ascii=False)
    return """<figure class="ifig" id="fig-ch04-roles" aria-labelledby="fig-ch04-roles-t">
  <div class="ifig-head">
    <div><div class="ifig-badge">Interactive figure 4.1</div><div class="ifig-title" id="fig-ch04-roles-t">Logical roles and the Enterprise One identity-plane components that play them — select a component or a role</div></div>
  </div>
  <div class="ifig-body">
    <div class="cols"><div><h5>Components</h5><div class="list comp"></div></div><div><h5>Logical roles</h5><div class="list role"></div></div></div>
    <div class="panel" aria-live="polite"></div>
  </div>
  <style>
    #fig-ch04-roles .cols { display: grid; grid-template-columns: 1fr 1.2fr; gap: 16px; }
    #fig-ch04-roles h5 { margin: 0 0 6px; font-size: 11px; letter-spacing: 0.08em; text-transform: uppercase; color: var(--muted); }
    #fig-ch04-roles .list { display: flex; flex-wrap: wrap; gap: 6px; }
    #fig-ch04-roles .list button { font: inherit; font-size: 12.5px; text-align: left; border: 1px solid var(--rule); background: var(--paper); color: inherit;
      border-radius: 8px; padding: 5px 9px; cursor: pointer; transition: background 0.3s, border-color 0.3s, opacity 0.3s; }
    #fig-ch04-roles .list button.on { background: var(--accent-soft); border-color: var(--accent); }
    #fig-ch04-roles .list button.sel { background: var(--accent); color: #fff; border-color: var(--accent); }
    #fig-ch04-roles .list button.dim { opacity: 0.45; }
    #fig-ch04-roles .list button b { font-variant-numeric: tabular-nums; margin-right: 4px; }
    @media (max-width: 720px) { #fig-ch04-roles .cols { grid-template-columns: 1fr; } }
  </style>
  <script>
  (function () {
    var root = document.getElementById("fig-ch04-roles"), D = %DATA%;
    var cBox = root.querySelector(".comp"), rBox = root.querySelector(".role"), panel = root.querySelector(".panel");
    var rName = {}; D.roles.forEach(function (r) { rName[r[0]] = r; });
    var cb = D.comp.map(function (c) { var b = document.createElement("button"); b.type = "button"; b.innerHTML = "<b>" + c[0] + "</b>" + c[1];
      b.onclick = function () { pickC(c); }; cBox.appendChild(b); return [c, b]; });
    var rb = D.roles.map(function (r) { var b = document.createElement("button"); b.type = "button"; b.textContent = r[1];
      b.onclick = function () { pickR(r); }; rBox.appendChild(b); return [r, b]; });
    function reset() { cb.concat(rb).forEach(function (p) { p[1].className = ""; p[1].setAttribute("aria-pressed", "false"); }); }
    function pickC(c) {
      reset();
      cb.forEach(function (p) { p[1].className = p[0] === c ? "sel" : "dim"; if (p[0] === c) p[1].setAttribute("aria-pressed", "true"); });
      rb.forEach(function (p) { p[1].className = c[2].indexOf(p[0][0]) >= 0 ? "on" : "dim"; });
      panel.innerHTML = "<span class='k'>" + c[0] + "</span><strong>" + c[1] + "</strong> plays " + c[2].length + " logical role" + (c[2].length > 1 ? "s" : "") + ": " +
        c[2].map(function (k) { return rName[k][1]; }).join("; ") + "." + (c[2].length > 2 ? " Each role is a separate trust decision even though one product implements them." : "");
    }
    function pickR(r) {
      reset();
      var who = D.comp.filter(function (c) { return c[2].indexOf(r[0]) >= 0; });
      rb.forEach(function (p) { p[1].className = p[0] === r ? "sel" : "dim"; if (p[0] === r) p[1].setAttribute("aria-pressed", "true"); });
      cb.forEach(function (p) { p[1].className = who.indexOf(p[0]) >= 0 ? "on" : "dim"; });
      panel.innerHTML = "<span class='k'>Logical role</span><strong>" + r[1] + "</strong> — " + r[2] + ". At Enterprise One: " +
        who.map(function (c) { return c[0] + " " + c[1]; }).join("; ") + ".";
    }
    pickC(D.comp[4]);
  })();
  </script>
</figure>
""".replace("%DATA%", data)

def blast_html():
    data = json.dumps({"nodes": NODES, "scen": SCEN}, ensure_ascii=False)
    return """<figure class="ifig" id="fig-ch04-blast" aria-labelledby="fig-ch04-blast-t">
  <div class="ifig-head">
    <div><div class="ifig-badge">Interactive figure 4.4</div><div class="ifig-title" id="fig-ch04-blast-t">How a failure propagates through trust — choose a failure</div></div>
  </div>
  <div class="ifig-body">
    <div class="scen" role="group" aria-label="Failure scenarios"></div>
    <div class="layers"></div>
    <div class="panel" aria-live="polite"></div>
    <div class="legend"><span><i class="o"></i> origin</span><span><i class="h"></i> affected</span></div>
  </div>
  <style>
    #fig-ch04-blast .scen { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 12px; }
    #fig-ch04-blast .layers { display: grid; gap: 8px; }
    #fig-ch04-blast .layer h5 { margin: 0 0 4px; font-size: 11px; letter-spacing: 0.08em; text-transform: uppercase; color: var(--muted); }
    #fig-ch04-blast .row { display: flex; flex-wrap: wrap; gap: 6px; }
    #fig-ch04-blast .node { border: 1px solid var(--rule); background: var(--paper); border-radius: 8px; padding: 6px 9px; font-size: 12.5px;
      transition: background 0.35s ease, border-color 0.35s ease, transform 0.35s ease; }
    #fig-ch04-blast .node b { font-variant-numeric: tabular-nums; margin-right: 4px; color: var(--muted); }
    #fig-ch04-blast .node.o { background: var(--accent); border-color: var(--accent); color: #fff; }
    #fig-ch04-blast .node.o b { color: #fff; }
    #fig-ch04-blast .node.h { background: var(--warn-soft); border-color: var(--warn); transform: translateY(-2px); }
    #fig-ch04-blast .panel { margin-top: 12px; }
    #fig-ch04-blast dl { display: grid; grid-template-columns: 9em 1fr; gap: 4px 12px; margin: 6px 0 0; font-size: 13.5px; }
    #fig-ch04-blast dt { color: var(--muted); } #fig-ch04-blast dd { margin: 0; }
    #fig-ch04-blast .vh { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; }
    #fig-ch04-blast .legend { display: flex; gap: 16px; font-size: 12px; color: var(--muted); margin-top: 8px; }
    #fig-ch04-blast .legend i { display: inline-block; width: 12px; height: 12px; border-radius: 3px; vertical-align: -2px; margin-right: 4px; }
    #fig-ch04-blast .legend i.o { background: var(--accent); } #fig-ch04-blast .legend i.h { background: var(--warn-soft); border: 1px solid var(--warn); }
    @media (max-width: 640px) { #fig-ch04-blast dl { grid-template-columns: 1fr; } }
  </style>
  <script>
  (function () {
    var root = document.getElementById("fig-ch04-blast"), B = window.Book, D = %DATA%;
    var names = ["Identity control plane", "Data plane", "Outside Enterprise One"], els = {}, label = {};
    D.nodes.forEach(function (n) { label[n[0]] = (n[0].indexOf("C-") === 0 ? n[0] + " " : "") + n[1]; });
    var wrap = root.querySelector(".layers");
    names.forEach(function (nm, li) {
      var sec = document.createElement("div"); sec.className = "layer"; sec.innerHTML = "<h5>" + nm + "</h5><div class='row'></div>";
      D.nodes.filter(function (n) { return n[2] === li; }).forEach(function (n) {
        var d = document.createElement("div"); d.className = "node"; d.innerHTML = (n[0].indexOf("C-") === 0 ? "<b>" + n[0] + "</b>" : "") + n[1] + "<span class='vh'></span>";
        sec.querySelector(".row").appendChild(d); els[n[0]] = d; });
      wrap.appendChild(sec);
    });
    var panel = root.querySelector(".panel"), box = root.querySelector(".scen");
    var btns = D.scen.map(function (s) { var b = document.createElement("button"); b.className = "btn"; b.type = "button"; b.textContent = s.n;
      b.onclick = function () { show(s); }; box.appendChild(b); return [s, b]; });
    function show(s) {
      btns.forEach(function (p) { p[1].setAttribute("aria-pressed", p[0] === s ? "true" : "false"); });
      Object.keys(els).forEach(function (k) { els[k].className = "node"; els[k].querySelector(".vh").textContent = ""; });
      els[s.origin].className = "node o"; els[s.origin].querySelector(".vh").textContent = " (origin)";
      s.hit.forEach(function (k, i) { var f = function () { els[k].className = "node h"; els[k].querySelector(".vh").textContent = " (affected)"; }; if (B.reducedMotion()) f(); else setTimeout(f, 120 + i * 110); });
      panel.innerHTML = "<span class='k'>" + s.mode + "</span><strong>" + s.n + "</strong><dl><dt>Origin</dt><dd>" + label[s.origin] +
        "</dd><dt>Affected</dt><dd>" + s.hit.map(function (k) { return label[k]; }).join("; ") + "</dd><dt>Propagates via</dt><dd>" + s.via +
        "</dd><dt>Bounded by</dt><dd>" + s.bound + "</dd><dt>Mitigations</dt><dd>" + s.fix + "</dd><dt>Chapters</dt><dd>" + s.ch + "</dd></dl>";
    }
    show(D.scen[0]);
  })();
  </script>
</figure>
""".replace("%DATA%", data)

def static():
    nm = {n[0]: n[1] for n in NODES}
    rn = {r[0]: r[1] for r in ROLES}
    t1 = ["| Component | Logical roles |", "|---|---|"] + [f"| {c[0]} {c[1]} | {'; '.join(rn[k] for k in c[2])} |" for c in COMP]
    t2 = ["| Failure | Mode | Origin | Affected | Propagates via | Bounded by | Mitigations | Chapters |", "|---|---|---|---|---|---|---|---|"] + \
         [f"| {s['n']} | {s['mode']} | {(s['origin'] + ' ' + nm[s['origin']]) if s['origin'].startswith('C-') else nm[s['origin']]} | {', '.join((k + ' ' + nm[k]) if k.startswith('C-') else nm[k] for k in s['hit'])} | {s['via']} | {s['bound']} | {s['fix']} | {s['ch']} |" for s in SCEN]
    return "\n".join(t1) + "\n=====BLAST=====\n" + "\n".join(t2)

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    open(os.path.join(here, "..", "ch04-roles.html"), "w").write(roles_html())
    open(os.path.join(here, "..", "ch04-blast.html"), "w").write(blast_html())
    print(static())
