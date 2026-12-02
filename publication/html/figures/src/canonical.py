"""Canonical identity diagrams of Identity Engineering (editorial Rule 3, EDITORIAL_GUIDELINES.md §3A.3).

Nine diagrams, defined once here with stable identifiers (Enterprise One component IDs C-xx, trust boundaries TB-x,
principals P-xxx, lifecycle steps LS-xx, attack entry points AT-xx). Chapters never redraw them: they show a
highlight variant ("Where this sits", Figure NN.0) by adding ONE line to CHAPTER_FIGURES at the bottom of this file:

    where("ch08-where", "8.0", "CD-3", ["P-EMP", "AUTHN", "C-08", "C-01", "C-03"],
          "Where FIDO2 and passkeys sit in the authentication architecture",
          notes={"C-08": "This chapter: WebAuthn registration and authentication ceremonies."})

then running   python3 publication/html/figures/src/canonical.py      (writes figures/canon-cdN.html, every
chapter variant figures/chNN-where.html, and print SVGs diagrams/canonical/CD-N.svg), and placing
<!-- html-figure: ch08-where --> plus the caption line "*Figure 8.0 — ... (CD-3).*" in section NN.2.1.

    python3 canonical.py --list CD-3       lists the node and edge IDs of a diagram (to choose a highlight set)
    python3 canonical.py --check           validates every chapter variant against the diagram IDs

Highlighted edges: every edge whose two ends are highlighted is highlighted automatically; pass edges=[...] for
others ("C-01>C-08" style IDs, as listed by --list). Notes are appended to a highlighted node's description.
"""
import copy
import html
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from diagram import auto_route, port, render_graph, text_width, wrap  # noqa: E402

SRC = Path(__file__).resolve().parent
FIGS = SRC.parent
ROOT = SRC.parents[3]
SVG_OUT = ROOT / "diagrams" / "canonical"

LAYERS = {
    "principal": "Principals", "idp": "Identity providers and token services", "authz": "Authorization",
    "enforce": "Enforcement and applications", "machine": "Workload and device identity", "custody": "Keys, PKI and secrets",
    "gov": "Lifecycle and governance", "secops": "Detection, audit and signals", "attack": "Attack entry points",
}


class Diagram:
    def __init__(self, did, title, aria, intro, w=900, h=560):
        self.id, self.title, self.aria, self.intro, self.w, self.h = did, title, aria, intro, w, h
        self.nodes, self.groups, self.edges = [], [], []

    def n(self, nid, x, y, title, layer, desc, sub=None, w=128, h=None, cls=None, shape="rect"):
        lines = wrap(title, w - 18, 12.5)
        sub = nid if sub is None and re.match(r"C-\d\d$", nid) else sub
        h = h or (len(lines) * 15.5 + (13 if sub else 0) + 14)
        self.nodes.append(dict(id=nid, x=x, y=y, w=w, h=h, lines=lines, sub=sub, layer=layer, desc=desc, cls=cls or [],
                               title=title, shape=shape, aria=f"{title}{' (' + sub + ')' if sub else ''}: {desc}"))
        return self

    def g(self, gid, title, members, pad=12, top=26, box=None):
        self.groups.append(dict(id=gid, title=title, members=members, pad=pad, top=top, box=box))
        return self

    def e(self, a, b, label="", style="solid", via=None, sides=None, at=None, arrow="end", cls=None, ww=120):
        self.edges.append(dict(a=a, b=b, label=label, style=style, via=via, sides=sides, at=at, arrow=arrow, cls=cls or [], ww=ww))
        return self

    # ------------------------------------------------------------------ geometry
    def model(self):
        by = {n["id"]: n for n in self.nodes}
        groups = []
        for g in self.groups:
            if g["box"]:
                x, y, w, h = g["box"]
            else:
                ms = [by[m] for m in g["members"]]
                x = min(n["x"] - n["w"] / 2 for n in ms) - g["pad"]
                y = min(n["y"] - n["h"] / 2 for n in ms) - g["top"]
                w = max(n["x"] + n["w"] / 2 for n in ms) + g["pad"] - x
                h = max(n["y"] + n["h"] / 2 for n in ms) + g["pad"] - y
            groups.append(dict(id=g["id"], title=g["title"], x=x, y=y, w=w, h=h))
            for m in g["members"]:
                by[m].setdefault("groups", []).append(g["id"])
        edges, seen = [], {}
        for e in self.edges:
            a, b = by[e["a"]], by[e["b"]]
            eid = f"{e['a']}>{e['b']}"
            seen[eid] = seen.get(eid, 0) + 1
            if seen[eid] > 1:
                eid += f"#{seen[eid]}"
            if e["via"]:
                pts = [list(p) for p in e["via"]]
            elif e["sides"]:
                s = e["sides"]
                m = re.match(r"([lrtb])([0-9.]*)([lrtb])([0-9.]*)$", s)
                p1, p2 = port(a, m.group(1), float(m.group(2) or .5)), port(b, m.group(3), float(m.group(4) or .5))
                if m.group(1) in "lr" and m.group(3) in "tb":
                    pts = [p1, [p2[0], p1[1]], p2]
                elif m.group(1) in "tb" and m.group(3) in "lr":
                    pts = [p1, [p1[0], p2[1]], p2]
                elif m.group(1) in "lr":
                    mx = (p1[0] + p2[0]) / 2
                    pts = [p1, [mx, p1[1]], [mx, p2[1]], p2]
                else:
                    my = (p1[1] + p2[1]) / 2
                    pts = [p1, [p1[0], my], [p2[0], my], p2]
            else:
                pts = auto_route(a, b)
            lines = wrap(e["label"], e["ww"], 11) if e["label"] else []
            edges.append(dict(id=eid, **{"from": e["a"], "to": e["b"]}, points=pts, lines=lines, label=e["at"],
                              style=e["style"], arrow=e["arrow"], cls=e["cls"]))
        order = sorted(self.nodes, key=lambda n: (n["y"] // 60, n["x"]))
        for i, n in enumerate(order):
            n["delay"] = min(i * 35, 1200)
        for e in edges:
            e["delay"] = max(by[e["from"]]["delay"], by[e["to"]]["delay"])
        return dict(w=self.w, h=self.h, nodes=self.nodes, groups=groups, edges=edges)

    def edge_ids(self):
        return [e["id"] for e in self.model()["edges"]]

    def print_rows(self, m):
        conn = {}
        for e in m["edges"]:
            lab = " ".join(e["lines"])
            conn.setdefault(e["from"], []).append("→ " + e["to"] + (f" ({lab})" if lab else ""))
            conn.setdefault(e["to"], []).append("← " + e["from"])
        return [(n["title"], n["id"], n["desc"], "; ".join(conn.get(n["id"], []))) for n in m["nodes"]]


D = {}


def diagram(did, title, aria, intro, w=900, h=560):
    d = Diagram(did, title, aria, intro, w, h)
    D[did] = d
    return d


# =====================================================================================================================
# CD-1 Enterprise identity ecosystem
# =====================================================================================================================
A, B1, B2, C1, C2, DD = 80, 252, 400, 566, 714, 878
R = [94 + 56 * i for i in range(10)]          # row centres
d = diagram("CD-1", "Enterprise identity ecosystem",
            "Enterprise One's identity ecosystem: principal populations on the left; the workforce, customer and partner identity "
            "planes; the edge, authorization platform and runtime trust domain; AWS accounts, on-premises systems and privileged "
            "administration on the right; key custody and security operations along the bottom. Each box is an Enterprise One "
            "component; dashed boxes are trust boundaries.",
            "Every component of Enterprise One that issues, verifies, decides, enforces, holds keys for or watches an identity. "
            "Hover over, tap or tab to a component to see its role and connections; the layer buttons highlight one layer.", w=962, h=610)
W1, W2 = 124, 132
d.n("P-EMP", A, R[0], "Employees", "principal", "10,000 employees and contractors; workforce identities governed from the HR record.", sub="P-EMP", w=W1)
d.n("P-CUST", A, R[1], "Customers", "principal", "Two million retail payment and lending customers; customer identities live in the CIAM plane.", sub="P-CUST", w=W1)
d.n("P-PART", A, R[2], "Partners", "principal", "500 partner organizations: partner users federate through the broker (C-06), partner systems use M2M OAuth (C-07).", sub="P-PART", w=W1)
d.n("P-AGT", A, R[3], "AI agents", "principal", "Enterprise, customer-facing and partner-operated agents: principals with their own identity plus a bounded delegation (AF-15, AF-16).", sub="P-AGT", w=W1)
d.n("P-WL", A, R[4], "Workloads", "principal", "About 200 microservices (some 2,000 production pods), CI/CD pipelines and on-premises workloads.", sub="P-WL", w=W1)
d.n("P-DEV", A, R[5], "Devices", "principal", "About 17,000 managed laptops and mobile devices with TPM- or platform-backed device identities (C-31).", sub="P-DEV", w=W1)
d.g("PRIN", "Principals", ["P-EMP", "P-CUST", "P-PART", "P-AGT", "P-WL", "P-DEV"])
d.n("C-01", B1, R[0], "Workforce IdP", "idp", "Workforce identity provider and OpenID Provider (Microsoft Entra ID); SAML IdP for older SaaS.", w=W2)
d.n("C-11", B2, R[0], "IGA / CIEM", "gov", "Identity governance: joiner-mover-leaver from HR (C-12), access requests, certification, entitlement analytics; provisions C-01, C-02 and SCIM.", w=W2)
d.n("C-08", B1, R[1], "MFA and passkeys", "idp", "Authenticator verification: device-bound passkeys for the workforce, synced passkeys and OTP fallback for customers.", w=W2)
d.n("C-37", B2, R[1], "SCIM services", "gov", "SCIM 2.0 provisioning that pushes accounts and groups to applications and SaaS.", w=W2)
d.g("TB-2W", "TB-2W Workforce", ["C-01", "C-11", "C-08", "C-37"])
y2c = R[1] + 104
d.n("C-03", B1, y2c, "Customer IdP / AS", "idp", "Customer identity provider, OpenID Provider and authorization server (Keycloak on EKS).", w=W2)
d.n("C-05", B2, y2c, "Risk engine", "idp", "Authentication risk signals for adaptive authentication and step-up.", w=W2)
d.g("TB-2C", "TB-2C Customer plane", ["C-03", "C-05"])
y7 = y2c + 98
d.n("C-06", B1, y7, "Federation broker", "idp", "Relying party to 500 partner IdPs and identity provider to internal applications in both planes; translates protocols and maps claims.", w=W2)
d.n("C-07", B2, y7, "M2M auth server", "idp", "Authorization server for partner systems and partner agents: client credentials with Private Key JWT or mTLS client authentication.", w=W2)
d.g("TB-7", "TB-7 Partner federation", ["C-06", "C-07"])
d.n("C-19", C1, R[0], "Access proxy", "enforce", "Identity-aware proxy: the workforce PEP for internal and legacy web applications (no VPN trust); also an SSH/TCP gateway from managed devices to unprivileged accounts (privileged sessions go through PAM, C-13).", w=W2)
d.n("C-18", C2, R[0], "API gateway", "enforce", "Coarse PEP at the edge: validates tokens (issuer, audience, scope, client) before a request enters (AZ-01).", w=W2)
d.g("TB-0", "TB-0 Edge", ["C-19", "C-18"])
ya = R[0] + 98
d.n("C-14", C1, ya, "Policy admin", "authz", "Policy administration point: policy repository and CI pipeline that tests and signs policy bundles.", w=W2)
d.n("C-15", C2, ya, "Policy decision", "authz", "Policy decision service (OPA and Cedar) behind an AuthZEN interface; uses C-16 for relationships.", w=W2)
d.n("C-16", C1, ya + 56, "ReBAC store", "authz", "Relationship store (OpenFGA) for sharing and delegation relationships.", w=W2)
d.n("C-17", C2, ya + 56, "Token exchange", "authz", "RFC 8693 token exchange and the transaction-token service for call chains and agents.", w=W2)
d.g("AUTHZ", "Authorization platform", ["C-14", "C-15", "C-16", "C-17"])
yr = ya + 56 + 98
d.n("C-21", C1, yr, "Service mesh", "enforce", "Fine-grained PEP and mutual TLS between services (Istio).", w=W2)
d.n("SVC", C2, yr, "Microservices", "enforce", "Resource servers and business services: the final, object-level enforcement point.", sub="APIs", w=W2)
d.n("C-22", C1, yr + 56, "SPIRE", "machine", "Workload identity issuer: attests nodes and workloads and issues X.509- and JWT-SVIDs.", w=W2)
d.n("C-23", C2, yr + 56, "EKS Pod Identity", "machine", "EKS Pod Identity (and IRSA where required): federates pods into AWS IAM roles without stored keys.", w=W2)
d.n("C-34", C1, yr + 112, "MCP gateway", "enforce", "PEP for agent tool calls and resource server for MCP.", w=W2)
d.n("C-35", C2, yr + 112, "Agent runtime", "machine", "Where enterprise agents run, each with its own workload identity.", w=W2)
d.g("TB-4", "TB-4 Runtime trust domain", ["C-21", "SVC", "C-22", "C-23", "C-34", "C-35"])
W3 = 128
d.n("C-09", DD, R[0], "Identity Center", "idp", "AWS IAM Identity Center: workforce federation from C-01 into AWS accounts.", w=W3)
d.n("C-10", DD, R[1], "AWS IAM / STS", "authz", "Issues temporary AWS credentials and evaluates IAM policies for every AWS API call.", w=W3)
d.g("TB-5", "TB-5 AWS accounts", ["C-09", "C-10"])
d.n("C-02", DD, y2c, "Directory (AD)", "idp", "On-premises Active Directory forest: directory and Kerberos KDC.", w=W3)
d.n("LEG", DD, y2c + 56, "Legacy apps", "enforce", "Kerberos, LDAP and SAML applications in the data centres, reached through C-19.", sub="on-prem", w=W3)
d.g("TB-6", "TB-6 On-premises", ["C-02", "LEG"])
d.n("C-13", DD, y2c + 56 + 98, "PAM", "gov", "Privileged access: vault, just-in-time elevation and session recording for about 300 administrators.", w=W3)
d.g("TB-8", "TB-8 Privileged admin", ["C-13"])
yb = yr + 112 + 106
d.n("C-27", A, yb, "Secrets mgmt", "custody", "AWS Secrets Manager and a vault: secret storage and dynamic secrets.", w=W1)
d.n("C-25", B1, yb, "Private PKI", "custody", "Offline root CA and issuing CAs; upstream authority for SPIRE.", w=W2)
d.n("C-26", B2, yb, "HSM / KMS", "custody", "Key custody: HSM pair on premises and AWS KMS; dual control for root keys.", w=W2)
d.g("TB-9", "TB-9 Key custody", ["C-27", "C-25", "C-26"])
d.n("C-38", C1, yb, "Logging pipeline", "secops", "OpenTelemetry Collector and CloudTrail: identity telemetry in a common schema.", w=W2)
d.n("C-29", C2, yb, "SIEM / ITDR", "secops", "Detection and correlation of identity threats.", w=W2)
d.n("C-30", DD, yb, "Shared Signals", "secops", "SSF transmitter and receiver: CAEP and RISC events between IdPs, SaaS and ITDR; revokes sessions in C-01 and C-03.", w=W3)
d.g("SECOPS", "Security operations", ["C-38", "C-29", "C-30"])
d.e("P-EMP", "C-01", "")
d.e("P-CUST", "C-03", "", via=[[142, R[1]], [170, R[1]], [170, y2c], [186, y2c]])
d.e("P-PART", "C-06", "", via=[[142, R[2]], [158, R[2]], [158, y7], [186, y7]])
d.e("P-WL", "C-22", "attest", via=[[142, R[4]], [148, R[4]], [148, yb - 78], [474, yb - 78], [474, yr + 50], [500, yr + 50]], at=[310, yb - 78])
d.e("C-11", "C-01", "")
d.e("C-01", "C-08", "")
d.e("C-11", "C-37", "")
d.e("C-06", "C-03", "")
d.e("C-03", "C-05", "")
d.e("C-01", "C-19", "tokens", via=[[314, R[0] - 21], [314, 30], [600, 30], [600, R[0] - 21]], at=[460, 30])
d.e("C-03", "C-18", "tokens", via=[[318, y2c + 8], [326, y2c + 8], [326, y2c + 36], [483, y2c + 36], [483, R[0] + 41], [698, R[0] + 41], [698, R[0] + 21]], at=[405, y2c + 36])
d.e("C-18", "C-15", "decision", sides="b.7t.7", at=[760, R[0] + 52])
d.e("C-14", "C-15", "")
d.e("C-21", "SVC", "")
d.e("C-22", "C-21", "SVIDs", at=[566, yr + 28])
d.e("C-35", "C-34", "")
d.e("C-34", "SVC", "", via=[[632, yr + 106], [640, yr + 106], [640, yr + 6], [648, yr + 6]])
d.e("C-23", "C-10", "", via=[[780, yr + 56], [797, yr + 56], [797, R[1] + 8], [814, R[1] + 8]])
d.e("C-01", "C-09", "federation into AWS", via=[[304, R[0] - 21], [304, 14], [936, 14], [936, R[0] - 21]], at=[720, 14])
d.e("C-09", "C-10", "")
d.e("C-13", "C-02", "", via=[[942, y2c + 154], [951, y2c + 154], [951, y2c], [942, y2c]], style="dotted")
d.e("C-25", "C-22", "upstream CA", via=[[252, yb - 21], [252, yb - 62], [484, yb - 62], [484, yr + 64], [500, yr + 64]], at=[368, yb - 62])
d.e("C-26", "C-25", "")
d.e("C-38", "C-29", "")
d.e("C-29", "C-30", "")

# =====================================================================================================================
# CD-2 Human identity lifecycle
# =====================================================================================================================
d = diagram("CD-2", "Human identity lifecycle",
            "The fourteen lifecycle steps of a workforce identity in two rows, and below them the Enterprise One systems that "
            "perform them: HR system, IGA, workforce IdP, MFA and passkey services, SCIM provisioning, directory, applications and "
            "SaaS, policy decision, logging, SIEM and shared signals. Joiner, mover and leaver changes flow from HR through IGA to "
            "every account; revocation reaches applications through shared signals.",
            "The fourteen lifecycle steps (Section 1.3.5.3) and the systems that perform them for an employee. Hover over a step to "
            "see which system performs it; hover over a system to trace its connections.", h=500)
steps = ["Creation", "Proofing", "Enrollment", "Credential issuance", "Authentication", "Authorization", "Delegation",
         "Access evaluation", "Monitoring", "Rotation", "Revocation", "Suspension", "Termination", "Audit"]
who = ["HR creates the worker record (C-12); IGA creates the identity (C-11).",
       "Identity is verified at hiring, outside the IdP; evidence is recorded by HR and IGA (Chapter 11).",
       "The employee enrols a device-bound passkey through a one-time bootstrap code (C-08, C-01).",
       "Passkeys, certificates and device credentials are issued and bound to the identity (C-08, C-31).",
       "The workforce IdP verifies a phishing-resistant authenticator (C-01, C-08).",
       "Entitlements come from IGA-governed roles and from policy (C-11, C-15).",
       "Approvals and agents act with bounded, recorded delegation (C-17).",
       "Every request is evaluated at a PEP against current policy and attributes (C-15, C-18, C-19).",
       "Sign-ins, token issuance and decisions are logged and analysed (C-38, C-29).",
       "Credentials and keys are rotated on schedule and after incidents (C-08, C-26).",
       "Sessions, tokens and grants are revoked, and the events reach relying parties (C-30, C-01).",
       "Access is suspended during leave or an investigation (C-11, C-01).",
       "Accounts are disabled and deprovisioned everywhere (C-11, C-37, C-02).",
       "Evidence of who had which access, and who used it, is retained (C-29, C-11)."]
xs = [72 + 126 * i for i in range(7)]
for i in range(7):
    d.n(f"LS-{i + 1:02d}", xs[i], 64, f"{i + 1} {steps[i]}", "gov", who[i], sub=f"step {i + 1}", w=116)
for i in range(7, 14):
    d.n(f"LS-{i + 1:02d}", xs[13 - i], 148, f"{i + 1} {steps[i]}", "gov", who[i], sub=f"step {i + 1}", w=116)
d.g("STEPS", "The fourteen lifecycle steps", [f"LS-{i:02d}" for i in range(1, 15)])
for i in range(1, 14):
    d.e(f"LS-{i:02d}", f"LS-{i + 1:02d}", "")
S1, S2, S3 = 278, 368, 458
X5 = [80, 265, 455, 645, 830]
WS = 120
d.n("C-12", X5[0], S1, "HR system", "gov", "Authoritative source for workers: hire, change and termination events (joiner, mover, leaver).", w=WS)
d.n("C-11", X5[1], S1, "IGA", "gov", "Turns HR events into identities, roles and entitlements; provisions C-01, C-02 and SCIM; runs requests and certifications.", w=WS)
d.n("C-01", X5[2], S1, "Workforce IdP", "idp", "Holds the account and its authenticators; issues sessions and tokens; blocks sign-in for leavers.", w=WS)
d.n("C-08", X5[3], S1, "MFA, passkeys", "idp", "Enrolment and verification of device-bound passkeys and other authenticators.", w=WS)
d.n("P-EMP", X5[4], S1, "Employee", "principal", "The person whose identity this is.", sub="P-EMP", w=WS, cls=["actor"])
d.n("C-38", X5[0], S2, "Logging", "secops", "Logging pipeline: collects events from the IdP, applications and PDP in a common schema.", w=WS)
d.n("C-37", X5[1], S2, "SCIM services", "gov", "Pushes create, update and deactivate operations to applications and SaaS.", w=WS)
d.n("APPS", X5[2], S2, "Apps and SaaS", "enforce", "Relying parties and SCIM service providers holding local accounts and sessions.", sub="300 apps", w=WS)
d.n("C-02", X5[3], S2, "Directory (AD)", "idp", "On-premises accounts and groups for Kerberos and LDAP applications; synchronized with C-01.", w=WS)
d.n("C-15", X5[4], S2, "Policy decision", "authz", "Evaluates entitlements and attributes at access time.", w=WS)
d.n("C-29", X5[0], S3, "SIEM / ITDR", "secops", "Monitors use of the identity; detects anomalies and stale access.", w=WS)
d.n("C-30", X5[1], S3, "Shared Signals", "secops", "Sends CAEP session-revoked and credential-change events to relying parties.", w=WS)
d.g("SYS", "Systems that perform the steps at Enterprise One", ["C-12", "C-11", "C-01", "C-08", "P-EMP", "C-38", "C-37", "APPS", "C-02",
                                                                 "C-15", "C-29", "C-30"], top=46)
d.e("C-12", "C-11", "joiner, mover, leaver", at=[172, S1 - 30])
d.e("C-11", "C-01", "accounts, groups", at=[360, S1 - 30])
d.e("C-11", "C-37", "")
d.e("C-37", "APPS", "SCIM", at=[360, S2 - 8])
d.e("C-01", "APPS", "SSO")
d.e("P-EMP", "C-08", "enrol, verify", at=[738, S1 - 30])
d.e("C-08", "C-01", "")
d.e("C-02", "C-01", "sync", via=[[645, S2 - 21], [645, S1 + 44], [490, S1 + 44], [490, S1 + 21]], at=[567, S1 + 44])
d.e("APPS", "C-15", "access evaluation", via=[[515, S2 + 8], [540, S2 + 8], [540, S2 + 44], [830, S2 + 44], [830, S2 + 21]], style="dotted", at=[700, S2 + 44])
d.e("C-38", "C-29", "")
d.e("C-29", "C-30", "", via=[[140, S3 + 6], [205, S3 + 6]])
d.e("C-11", "C-30", "leaver", via=[[205, S1 + 12], [172, S1 + 12], [172, S3 - 8], [205, S3 - 8]], style="dotted", at=[172, S2 + 40])
d.e("C-30", "APPS", "session revoked", at=[400, S3 - 8])
d.e("APPS", "C-38", "events", via=[[405, S2 + 21], [405, S2 + 34], [150, S2 + 34], [150, S2], [140, S2]], style="dotted", at=[300, S2 + 34])

# =====================================================================================================================
# CD-3 Authentication architecture
# =====================================================================================================================
d = diagram("CD-3", "Authentication architecture",
            "Authentication at Enterprise One: a person uses an authenticator held on a device platform through a browser or app; "
            "the client sends an authentication request across TB-1 to the workforce or customer identity provider, which verifies "
            "the authenticator with the MFA and passkey service, consults the risk engine and credential store, creates a session "
            "and issues an ID token or assertion to relying parties and an access token for APIs. Proofing and recovery re-bind "
            "credentials; shared signals revoke sessions; events go to the SIEM.",
            "From a person and an authenticator to a session and tokens. Hover over, tap or tab to a component to see its role and "
            "connections.", h=520)
d.n("P-USER", 85, 100, "Person", "principal", "An employee (P-EMP) or a customer (P-CUST) proving control of an authenticator.", sub="P-EMP · P-CUST", w=130)
d.n("AUTHN", 85, 220, "Authenticator", "principal", "Passkey (device-bound or synced), security key, OTP app or password: what the person holds or knows.", sub="FIDO2 · OTP", w=130)
d.n("PLAT", 85, 340, "Device platform", "machine", "TPM, secure enclave or platform authenticator that holds keys and performs user verification.", sub="TPM · enclave", w=130)
d.g("HOLDER", "Person and authenticator", ["P-USER", "AUTHN", "PLAT"])
d.n("CLIENT", 280, 220, "Browser or app", "enforce", "The user agent: runs the WebAuthn ceremony, carries redirects and holds the session cookie or tokens.", sub="client", w=130)
d.n("C-01", 450, 110, "Workforce IdP", "idp", "Verifier and OpenID Provider for employees (AF-01, AF-02).")
d.n("C-03", 450, 230, "Customer IdP", "idp", "Verifier, OpenID Provider and authorization server for customers (AF-04, AF-05).")
d.n("C-04", 450, 350, "Credential store", "idp", "Stores public keys, password hashes and authenticator metadata; never secrets in clear.")
d.n("C-08", 630, 70, "MFA, passkeys", "idp", "Verifies WebAuthn assertions, OTPs and push approvals; enforces user verification and phishing resistance.")
d.n("C-05", 630, 190, "Risk engine", "idp", "Scores device, network, behaviour and breached-credential signals for adaptive authentication and step-up.")
d.n("SESS", 630, 290, "Session service", "idp", "Creates and tracks the IdP session; ends it on logout, revocation or risk.", sub="sessions")
d.n("REC", 630, 400, "Proofing, recovery", "gov", "Identity proofing at enrolment and account recovery: the path that re-binds credentials (Chapter 11).", sub="IAL")
d.g("IDP", "Identity planes TB-2W / TB-2C behind TB-1", ["C-01", "C-03", "C-04", "C-08", "C-05", "SESS", "REC"])
d.n("RP", 815, 110, "Relying parties", "enforce", "Applications and SaaS that accept the ID token or SAML assertion and create their own session.", sub="apps · SaaS", w=128)
d.n("API", 815, 230, "APIs", "enforce", "Resource servers that accept access tokens (C-18 gateway first).", sub="resource servers", w=128)
d.n("C-30", 815, 350, "Shared Signals", "secops", "Receives and sends CAEP session-revoked and credential-change events.", w=128)
d.n("C-29", 815, 455, "SIEM / ITDR", "secops", "Detects anomalous sign-ins, token replay and recovery abuse.", w=128)
d.e("P-USER", "AUTHN", "gesture, PIN, biometric", at=[85, 160])
d.e("AUTHN", "PLAT", "keys held in", style="dotted", arrow="none", at=[85, 280])
d.e("AUTHN", "CLIENT", "CTAP, platform API", at=[182, 196], ww=62)
d.e("CLIENT", "C-01", "", via=[[345, 208], [362, 208], [362, 110], [386, 110]])
d.e("CLIENT", "C-03", "authentication request", via=[[345, 230], [386, 230]], at=[336, 262])
d.e("C-01", "C-08", "verify", via=[[480, 89], [480, 70], [566, 70]], at=[530, 62])
d.e("C-03", "C-08", "", via=[[514, 222], [540, 222], [540, 78], [566, 78]])
d.e("C-03", "C-05", "risk", via=[[514, 200], [566, 200]], at=[540, 190])
d.e("C-03", "C-04", "")
d.e("C-03", "SESS", "", via=[[514, 244], [530, 244], [530, 290], [566, 290]])
d.e("C-01", "RP", "ID token, SAML assertion", via=[[514, 120], [751, 120]], at=[660, 110])
d.e("C-03", "API", "access token (via client)", via=[[514, 236], [751, 236]], at=[655, 226])
d.e("C-30", "SESS", "revoke", via=[[751, 345], [740, 345], [740, 284], [694, 284]], at=[740, 318])
d.e("SESS", "C-29", "events", via=[[660, 311], [660, 330], [722, 330], [722, 455], [751, 455]], style="dotted", at=[722, 420])

# =====================================================================================================================
# CD-4 Federation trust architecture
# =====================================================================================================================
d = diagram("CD-4", "Federation trust architecture",
            "Federation at Enterprise One: employees sign in at the workforce IdP, which federates to SaaS, internal applications "
            "and AWS IAM Identity Center; partner users authenticate at their own IdPs, whose assertions the federation broker "
            "accepts and translates for partner portals and both identity planes; customers sign in at the customer IdP. Trust "
            "rests on signing keys (vendor-held for the workforce IdP, HSM-held for the customer IdP) and on metadata, optionally "
            "from an OpenID Federation trust anchor. Customers may also present wallet credentials from external issuers to Enterprise One's "
             "verifier, which trusts issuer keys through trust lists.",
            "Who trusts whose assertions, and on what keys that trust rests. Hover over, tap or tab to a component to see its role "
            "and connections.", h=650)
d.n("P-EMP", 85, 110, "Employee", "principal", "Signs in once at the workforce IdP (AF-01, AF-02).", sub="P-EMP", w=120)
d.n("P-PU", 85, 260, "Partner user", "principal", "An employee of one of 500 partners; authenticates at the partner's own IdP (AF-06).", sub="P-PART", w=120)
d.n("P-CUST", 85, 425, "Customer", "principal", "Signs in at the customer IdP (AF-04).", sub="P-CUST", w=120)
d.n("PIDP", 255, 260, "Partner IdP", "idp", "The partner's identity provider (SAML or OIDC); Enterprise One trusts its signing keys through metadata.", sub="external", w=128, cls=["ext"])
d.g("PORG", "Partner organization", ["P-PU", "PIDP"])
d.n("FEDTA", 255, 352, "Federation trust anchor", "custody", "OpenID Federation trust anchor (optional for scaled partner trust): vouches for partner entity keys and metadata.", sub="OpenID Federation", w=128)
d.n("VKEY", 450, 26, "Vendor key custody", "custody", "The workforce IdP's token-signing keys are held by the vendor (Microsoft Entra ID); Enterprise One trusts, not holds, them.", sub="IdP vendor", w=150, cls=["ext"])
d.n("C-01", 450, 110, "Workforce IdP", "idp", "Identity provider for employees; SAML IdP and OpenID Provider to SaaS, internal apps and AWS.", w=136)
d.g("TB-2W", "TB-2W", ["C-01"])
d.n("C-06", 450, 260, "Federation broker", "idp", "Relying party to partner IdPs and identity provider to portals and both planes: home-realm discovery, protocol translation, claim mapping, assurance caps.", w=136)
d.g("TB-7", "TB-7", ["C-06"])
d.n("C-03", 450, 425, "Customer IdP / OP", "idp", "OpenID Provider for customers; its signing keys stay in its Keycloak key provider, the recorded exception to custody in C-26 (Table 4A.6).", w=136)
d.g("TB-2C", "TB-2C", ["C-03"])
d.n("C-26", 450, 515, "HSM / KMS", "custody", "Holds the customer IdP's signing keys (TB-9).", w=136)
d.n("SAAS", 640, 80, "SaaS applications", "enforce", "SAML service providers and OIDC relying parties outside Enterprise One.", sub="SP · RP", w=136)
d.n("APPS", 640, 150, "Internal apps", "enforce", "Workforce applications behind the access proxy.", sub="RP", w=136)
d.n("PORTAL", 640, 260, "Partner portals", "enforce", "B2B portals that accept the broker's OIDC tokens.", sub="RP", w=136)
d.n("CAPPS", 640, 425, "Customer apps", "enforce", "Customer-facing clients and their APIs.", sub="RP · client", w=136)
d.g("RPS", "Relying parties", ["SAAS", "APPS", "PORTAL", "CAPPS"])
d.n("C-09", 825, 150, "Identity Center", "idp", "AWS IAM Identity Center: a SAML service provider to C-01 that maps groups to AWS permission sets.", w=124)
d.n("C-10", 825, 260, "AWS IAM / STS", "authz", "Issues role sessions in each AWS account.", w=124)
d.g("TB-5", "TB-5 AWS accounts", ["C-09", "C-10"])
d.e("P-EMP", "C-01", "sign in", at=[300, 100])
d.e("P-PU", "PIDP", "")
d.e("PIDP", "C-06", "assertion", at=[350, 250])
d.e("P-CUST", "C-03", "sign in", at=[320, 415])
d.e("C-06", "C-01", "brokered sign-in", at=[450, 185])
d.e("C-06", "PORTAL", "OIDC", at=[545, 250])
d.e("C-06", "C-03", "", sides="b.7t.7")
d.e("C-01", "SAAS", "", via=[[518, 98], [540, 98], [540, 80], [572, 80]])
d.e("C-01", "APPS", "", via=[[518, 122], [540, 122], [540, 150], [572, 150]])
d.e("C-01", "C-09", "SAML", via=[[518, 112], [556, 112], [556, 115], [730, 115], [730, 150], [763, 150]], at=[730, 104])
d.e("C-09", "C-10", "role session", at=[825, 205])
d.e("C-03", "CAPPS", "tokens", at=[545, 415])
d.e("VKEY", "C-01", "signing keys", style="dotted", at=[490, 66])
d.e("FEDTA", "PIDP", "trust chain", style="dotted", at=[300, 302])
d.e("FEDTA", "C-06", "", style="dotted", via=[[319, 352], [400, 352], [400, 281]])
d.e("C-26", "C-03", "database encryption keys", style="dotted", at=[492, 472])
# Refinement 2026-11-23 (Part IX): wallet-based credentials (AF-18, C-36; ENTERPRISE_ONE §13)
d.n("EXTISS", 85, 600, "External issuers", "idp", "Credential issuers outside Enterprise One — governments (PID, mDL) and banks — whose keys a verifier trusts through trust lists.", sub="PID · mDL", w=128, cls=["ext"])
d.n("WALLET", 255, 600, "Customer wallet", "principal", "The customer's digital identity wallet: holds credentials and the holder key; presents selected claims (OpenID4VP).", sub="holder", w=128, cls=["ext"])
d.n("C-36", 640, 600, "VC issuer / verifier", "enforce", "Enterprise One's credential verifier for wallet onboarding (AF-18) and issuer of its own account credentials (OpenID4VCI).", sub="C-36", w=136)
d.n("TLIST", 825, 600, "Trust lists", "custody", "Lists of trusted issuers and their keys (for example EU trusted lists, IACA certificates for mDL); the governance that decentralized identity still needs.", sub="governance", w=136, cls=["ext"])
d.e("EXTISS", "WALLET", "issue", at=[170, 590])
d.e("WALLET", "C-36", "present (OpenID4VP)", at=[450, 590])
d.e("TLIST", "C-36", "issuer keys", style="dotted", at=[735, 578])
d.e("C-36", "C-03", "verified claims", via=[[600, 582], [600, 470], [500, 470], [500, 443]], at=[650, 525])

# =====================================================================================================================
# CD-5 Authorization decision and enforcement
# =====================================================================================================================
d = diagram("CD-5", "Authorization decision and enforcement architecture",
            "Authorization at Enterprise One: authorization servers and the token-exchange service issue tokens to callers; requests "
            "reach policy enforcement points at the access proxy, API gateway, service mesh, services and MCP gateway; each PEP asks "
            "the policy decision service over AuthZEN; the PDP evaluates signed policy bundles from policy administration with "
            "attributes from IGA, the relationship store, the risk engine and systems of record; every decision is logged with "
            "its policy version to the logging pipeline and SIEM.",
            "Central policy, distributed enforcement (AP-06). Hover over, tap or tab to a component to see its role and connections.", h=520)
d.n("C-03", 90, 90, "Authorization server", "idp", "Issues access tokens with audience and scopes (customer AS C-03; M2M AS C-07 for partners).", sub="C-03 · C-07", w=130)
d.n("P-CALLER", 90, 240, "Caller", "principal", "A user's client, a workload or an agent presenting a token.", sub="principal", w=130)
d.n("C-17", 90, 390, "Token exchange / TTS", "idp", "Exchanges and narrows tokens for downstream calls; issues transaction tokens (Ch 15, 30).", w=130)
d.n("C-19", 285, 90, "Access proxy", "enforce", "Workforce PEP for web applications (AZ-04, AZ-13).", w=130)
d.n("C-18", 285, 165, "API gateway", "enforce", "Coarse admission: token, audience, scope, client (AZ-01). Fails closed.", w=130)
d.n("C-21", 285, 240, "Service mesh", "enforce", "Service-to-service policy on SPIFFE IDs (AZ-06).", w=130)
d.n("SVC", 285, 315, "Service", "enforce", "Object-level business authorization (AZ-02) and data filtering.", sub="resource server", w=130)
d.n("C-34", 285, 390, "MCP gateway", "enforce", "Agent tool invocation (AZ-09); human approval for high-risk actions.", w=130)
d.g("PEPS", "Policy enforcement points", ["C-19", "C-18", "C-21", "SVC", "C-34"])
d.n("C-14", 490, 90, "Policy administration", "authz", "PAP: policy repository, review, tests and signed bundles (Ch 25).", w=136)
d.n("C-15", 490, 240, "Policy decision", "authz", "PDP replicas evaluating Rego and Cedar policies behind the AuthZEN API; permit, deny, obligations.", w=136)
d.g("AUTHZ", "Authorization platform", ["C-14", "C-15"])
d.n("C-11", 700, 110, "IGA", "gov", "Roles, groups and entitlements (PIP).", w=128)
d.n("C-16", 700, 190, "ReBAC store", "authz", "Relationship tuples: ownership, sharing, delegation (PIP and PDP, AZ-03).", w=128)
d.n("C-05", 700, 270, "Risk engine", "idp", "Session and transaction risk (PIP).", w=128)
d.n("SOR", 700, 350, "Systems of record", "enforce", "Account ownership, classification, amounts (PIP).", sub="PIP", w=128)
d.g("PIPS", "Policy information points", ["C-11", "C-16", "C-05", "SOR"])
d.n("C-38", 490, 400, "Decision log", "secops", "Logging pipeline: every decision with inputs and policy version.", w=136)
d.n("C-29", 490, 480, "SIEM / ITDR", "secops", "Detects denial spikes, unusual permits and policy drift.", w=136)
d.e("C-03", "P-CALLER", "access token", at=[90, 165])
d.e("P-CALLER", "C-18", "request + token", via=[[155, 232], [185, 232], [185, 165], [220, 165]], at=[185, 200])
d.e("C-17", "P-CALLER", "narrowed token", at=[90, 315])
for pep, y in (("C-19", 90), ("C-18", 165), ("C-21", 240), ("SVC", 315), ("C-34", 390)):
    d.e(pep, "C-15", "AuthZEN" if pep == "C-21" else "", via=[[350, y], [384, y], [384, 240], [422, 240]], at=[402, 230])
d.e("C-14", "C-15", "signed bundles", at=[490, 165])
for pip, y in (("C-11", 110), ("C-16", 190), ("C-05", 270), ("SOR", 350)):
    d.e(pip, "C-15", "attributes" if pip == "C-05" else "", via=[[636, y], [600, y], [600, 248], [558, 248]], at=[600, 300])
d.e("C-15", "C-38", "decisions", at=[490, 330])
d.e("C-38", "C-29", "")

# =====================================================================================================================
# CD-6 Machine identity architecture
# =====================================================================================================================
d = diagram("CD-6", "Machine identity architecture",
            "Machine identity at Enterprise One: managed devices get TPM-backed certificates from device management and use them for "
            "802.1X; in the runtime trust domain SPIRE agents attest workloads and deliver SVIDs, workloads call each other over "
            "mutual TLS, and EKS Pod Identity federates pods into AWS IAM and, through workload identity federation, into other clouds; CI/CD pipelines and on-premises workloads federate into "
            "AWS without stored keys; partner systems use the M2M authorization server; the private PKI, HSM/KMS and secrets "
            "management sit in key custody.",
            "How devices, workloads, pipelines and partner systems get credentials without long-lived secrets (AP-04). Hover over, "
            "tap or tab to a component to see its role and connections.", h=490)
d.n("P-DEV", 90, 90, "Managed device", "principal", "Laptop or phone with a TPM- or enclave-backed key (AF-08).", sub="P-DEV", w=128)
d.n("C-31", 90, 190, "Device management", "machine", "UEM: enrols devices, requests TPM-attested device certificates, reports posture.", w=128)
d.n("C-32", 90, 290, "Network access", "enforce", "802.1X authenticator and RADIUS: EAP-TLS with the device certificate.", w=128)
d.g("DEVS", "Devices", ["P-DEV", "C-31", "C-32"])
d.n("WLA", 265, 90, "payments-api", "machine", "A workload: obtains its X.509-SVID from the local SPIRE agent; no stored secret.", sub="workload", w=130)
d.n("WLB", 450, 90, "ledger", "machine", "A workload that also calls AWS APIs with Pod Identity credentials.", sub="workload", w=130)
d.n("AGENT", 265, 190, "SPIRE agent", "machine", "Per-node agent: attests workloads (Kubernetes, Unix selectors) and serves the Workload API.", sub="per node", w=130)
d.n("C-23", 450, 190, "EKS Pod Identity", "machine", "Vouches for the pod and returns temporary AWS credentials for its role (AF-10).", w=130)
d.n("C-22", 265, 290, "SPIRE server", "machine", "Attests nodes, holds registration entries and signs SVIDs under the trust domain (AF-09).", w=130)
d.n("C-28", 450, 290, "cert-manager", "machine", "Certificates for ingress and non-SPIFFE workloads from the issuing CA.", w=130)
d.g("TB-4", "TB-4 Runtime trust domain", ["WLA", "WLB", "AGENT", "C-23", "C-22", "C-28"])
d.n("C-26", 90, 450, "HSM / KMS", "custody", "Root and signing keys; dual control.", w=128)
d.n("C-25", 265, 450, "Private PKI", "custody", "Offline root and constrained issuing CAs; upstream authority for SPIRE.", w=130)
d.n("C-27", 450, 450, "Secrets management", "custody", "For the secrets that cannot yet be eliminated: rotated, leased, audited.", w=130)
d.g("TB-9", "TB-9 Key custody", ["C-26", "C-25", "C-27"])
d.n("AWS", 820, 90, "AWS APIs", "enforce", "S3, KMS, DynamoDB and other services; every call evaluated by IAM (AZ-07).", sub="AWS", w=124)
d.n("C-10", 820, 190, "AWS IAM / STS", "authz", "Exchanges federated tokens and certificates for temporary role credentials.", w=124)
d.n("C-24", 820, 330, "IAM Roles Anywhere", "machine", "X.509 from the private CA in exchange for temporary credentials (AF-11).", w=124)
d.g("TB-5", "TB-5 AWS accounts", ["AWS", "C-10", "C-24"])
d.n("OCLOUD", 640, 160, "Other clouds", "enforce", "Microsoft Azure and Google Cloud: Entra federated identity credentials and Google Workload Identity Federation exchange the workload's Kubernetes or AWS identity for short-lived credentials; no stored keys (Chapter 58).", sub="Azure, Google Cloud", w=150, cls=["ext"])
d.n("C-33", 640, 240, "CI/CD pipeline", "machine", "Issues OIDC tokens per job; federated to AWS by trust policy (AF-14).", w=124)
d.n("ONPREM", 640, 330, "On-prem workload", "machine", "Server in the data centre with a private-PKI certificate.", sub="TB-6", w=124)
d.n("PART", 640, 450, "Partner system", "machine", "A partner's backend calling Enterprise One APIs (AF-13).", sub="TB-7", w=124, cls=["ext"])
d.n("C-07", 820, 450, "M2M auth server", "idp", "Client credentials with Private Key JWT or mTLS; sender-constrained tokens.", w=124)
d.e("C-31", "P-DEV", "device certificate", at=[90, 140])
d.e("P-DEV", "C-32", "", via=[[26, 90], [16, 90], [16, 290], [26, 290]])
d.e("AGENT", "WLA", "SVID", at=[265, 140])
d.e("C-22", "AGENT", "node attestation", at=[265, 240])
d.e("WLA", "WLB", "mTLS", at=[358, 82])
d.e("C-23", "WLB", "credentials", at=[450, 140])
d.e("C-23", "C-10", "", sides="r.4l.6")
d.e("WLB", "AWS", "signed API calls", at=[640, 82])
d.e("WLB", "OCLOUD", "federated token", at=[515, 128])
d.e("C-25", "C-22", "upstream CA", at=[265, 370])
d.e("C-26", "C-25", "")
d.e("C-25", "C-28", "", via=[[330, 440], [360, 440], [360, 330], [450, 330], [450, 311]])
d.e("C-25", "C-31", "device CA", via=[[200, 450], [180, 450], [180, 200], [154, 200]], at=[180, 370])
d.e("C-33", "C-10", "OIDC token", via=[[702, 240], [790, 240], [790, 211]], at=[740, 252])
d.e("ONPREM", "C-24", "certificate")
d.e("C-24", "C-10", "", sides="t.7b.7")
d.e("PART", "C-07", "client credentials", at=[730, 438], ww=50)
d.e("C-27", "WLB", "", style="dotted", via=[[515, 444], [540, 444], [540, 98], [515, 98]])

# =====================================================================================================================
# CD-7 Zero Trust reference architecture
# =====================================================================================================================
d = diagram("CD-7", "Zero Trust reference architecture",
            "NIST SP 800-207 logical components mapped to Enterprise One: the policy engine (the policy decision service) and the "
            "policy administrator form the control plane and take inputs from identity management, device posture, PKI, data access "
            "policy, activity logs, threat intelligence and shared signals; in the data plane a subject on a device reaches the "
            "resource only through a policy enforcement point. The perimeter controls at the edge remain.",
            "Zero Trust moves the decision to every request; it does not remove the perimeter. Hover over, tap or tab to a component "
            "to see its role and connections.", h=470)
d.n("C-01", 100, 80, "Identity management", "idp", "Workforce and customer IdPs and IGA (C-01, C-03, C-11): who the subject is and what it is entitled to.", sub="C-01 · C-03 · C-11", w=140)
d.n("C-31", 100, 165, "Device posture", "machine", "Continuous diagnostics and mitigation: UEM compliance and attestation (C-31).", w=140)
d.n("C-25", 100, 250, "PKI", "custody", "Certificates for devices, workloads and TLS (C-25).", w=140)
d.g("IN1", "Inputs: identity, device, PKI", ["C-01", "C-31", "C-25"])
d.n("C-15", 450, 110, "Policy engine", "authz", "Decides grant, deny or revoke per request from policy and inputs (policy decision service, C-15).", sub="C-15 (PE)", w=150)
d.n("ZT-PA", 450, 210, "Policy administrator", "idp", "Establishes or tears down the session for the PEP: IdP session and token issuance, mesh control plane, proxy session.", sub="C-01 · C-03 · istiod", w=150)
d.g("CP", "Control plane", ["C-15", "ZT-PA"])
d.n("C-14", 800, 80, "Data access policy", "authz", "Policies authored and governed centrally (C-14).", w=140)
d.n("C-38", 800, 165, "Activity logs", "secops", "Access and decision logs (C-38).", w=140)
d.n("C-29", 800, 250, "Threat intelligence / SIEM", "secops", "Detections and threat context (C-29) and shared signals (C-30).", sub="C-29 · C-30", w=140)
d.g("IN2", "Inputs: policy, logs, threats", ["C-14", "C-38", "C-29"])
d.n("P-SUBJ", 100, 420, "Subject on device", "principal", "An employee on a managed device, a customer, a workload or an agent.", sub="P-EMP · P-DEV", w=140)
d.n("EDGE", 280, 420, "Edge filtering", "enforce", "CDN, WAF, DDoS protection and rate limiting at TB-0: perimeter controls that Zero Trust keeps.", sub="TB-0 perimeter", w=130)
d.n("C-19", 450, 420, "Policy enforcement", "enforce", "PEP: access proxy (C-19), API gateway (C-18) or mesh sidecar (C-21); enforces the session the PA set up.", sub="C-19 · C-18 · C-21", w=150)
d.n("RES", 800, 420, "Enterprise resource", "enforce", "Applications, APIs and data, reachable only through a PEP.", sub="apps · APIs · data", w=140)
d.g("DP", "Data plane", ["P-SUBJ", "EDGE", "C-19", "RES"])
for n_, y in (("C-01", 80), ("C-31", 165), ("C-25", 250)):
    d.e(n_, "C-15", "inputs" if n_ == "C-31" else "", via=[[170, y], [300, y], [300, 110], [375, 110]], at=[300, 175])
for n_, y in (("C-14", 80), ("C-38", 165), ("C-29", 250)):
    d.e(n_, "C-15", "inputs" if n_ == "C-38" else "", via=[[730, y], [600, y], [600, 110], [525, 110]], at=[600, 175])
d.e("C-15", "ZT-PA", "decision", at=[450, 160])
d.e("ZT-PA", "C-19", "allow, revoke session", style="dotted", at=[450, 330])
d.e("P-SUBJ", "EDGE", "")
d.e("EDGE", "C-19", "")
d.e("C-19", "RES", "only path to the resource", at=[650, 410])
d.e("C-19", "C-38", "logs", style="dotted", via=[[525, 430], [700, 430], [700, 172], [730, 172]], at=[700, 300])

# =====================================================================================================================
# CD-8 Enterprise identity platform
# =====================================================================================================================
d = diagram("CD-8", "Enterprise identity platform",
            "Enterprise One's identity platform as layered capabilities serving workforce, customers, partners, workloads and "
            "agents: enforcement; access management and token services; authorization; lifecycle, governance and privilege; "
            "workload and device identity; keys, PKI and secrets; detection, audit and signals.",
            "The platform as capabilities, each owned and operated as a product. Hover over, tap or tab to a component to see its "
            "role; the layer buttons highlight one capability layer.", h=640)
LX = [95, 270, 445, 620, 795]
rows = [
    ("CONS", "Consumers", "principal", [("P-EMP", "Workforce", "10,000 employees and contractors."), ("P-CUST", "Customers", "Two million customers."),
                                        ("P-PART", "Partners", "500 partner organizations."), ("P-WL", "Workloads", "200 microservices, pipelines."),
                                        ("P-AGT", "Agents", "Enterprise, customer-facing and partner agents.")]),
    ("L-ENF", "Enforcement", "enforce", [("C-18", "API gateway", "Coarse PEP for APIs."), ("C-19", "Access proxy", "PEP for workforce web access."),
                                         ("C-21", "Service mesh", "PEP and mTLS between services."), ("C-34", "MCP gateway", "PEP for agent tool calls."),
                                         ("SVC", "Applications", "Final, object-level enforcement.")]),
    ("L-ACC", "Access management and token services", "idp", [("C-01", "Workforce IdP", "Workforce sign-in and SSO."), ("C-03", "Customer IdP / AS", "Customer sign-in, tokens."),
                                                             ("C-06", "Federation broker", "Partner federation."), ("C-07", "M2M auth server", "Client credentials."),
                                                             ("C-17", "Token exchange", "Delegation and transaction tokens.")]),
    ("L-AZ", "Authorization", "authz", [("C-14", "Policy admin", "Policy as code, signed bundles."), ("C-15", "Policy decision", "PDP replicas, AuthZEN."),
                                        ("C-16", "ReBAC store", "Relationships."), ("C-10", "AWS IAM", "Cloud authorization."),
                                        ("C-05", "Risk engine", "Risk as an input.")]),
    ("L-GOV", "Lifecycle, governance and privilege", "gov", [("C-12", "HR system", "Source of truth for workers."), ("C-11", "IGA / CIEM", "Joiner-mover-leaver, certification."),
                                                             ("C-37", "SCIM services", "Provisioning."), ("C-13", "PAM", "Privileged elevation."),
                                                             ("C-02", "Directory (AD)", "On-premises directory and KDC.")]),
    ("L-WL", "Workload and device identity", "machine", [("C-22", "SPIRE", "Workload SVIDs."), ("C-23", "EKS Pod Identity", "Pods to AWS."),
                                                         ("C-24", "Roles Anywhere", "On-premises to AWS."), ("C-33", "CI/CD OIDC", "Pipelines to AWS."),
                                                         ("C-31", "Device management", "Device certificates, posture.")]),
    ("L-CUS", "Keys, PKI and secrets", "custody", [("C-26", "HSM / KMS", "Key custody."), ("C-25", "Private PKI", "Root and issuing CAs."),
                                                   ("C-28", "cert-manager", "Certificate automation."), ("C-27", "Secrets mgmt", "Secrets and dynamic credentials."),
                                                   ("C-09", "Identity Center", "Federation into AWS accounts.")]),
    ("L-DET", "Detection, audit and signals", "secops", [("C-38", "Logging pipeline", "Identity telemetry."), ("C-29", "SIEM / ITDR", "Detection and response."),
                                                         ("C-30", "Shared Signals", "CAEP and RISC events."), ("C-35", "Agent runtime", "Agent principals and their telemetry."),
                                                         ("C-36", "VC issuer / verifier", "Verifiable credentials (Part IX).")]),
]
for i, (gid, gtitle, layer, items) in enumerate(rows):
    y = 52 + 76 * i
    ids = []
    for j, (nid, title, desc) in enumerate(items):
        lay = layer
        if nid in ("C-09",):
            lay = "idp"
        if nid in ("C-35",):
            lay = "machine"
        if nid in ("C-36",):
            lay = "idp"
        d.n(nid, LX[j], y, title, lay, desc, sub=None if nid.startswith("C-") else nid, w=150)
        ids.append(nid)
    d.g(gid, gtitle, ids, top=24, pad=10)
d.e("C-12", "C-11", "")
d.e("C-11", "C-37", "")
d.e("C-26", "C-25", "")
d.e("C-38", "C-29", "")
d.e("C-29", "C-30", "")
d.e("C-14", "C-15", "")

# =====================================================================================================================
# CD-9 Identity attack surface
# =====================================================================================================================
d = diagram("CD-9", "Identity attack surface",
            "Fourteen identity attack entry points around Enterprise One's components: on the left, attacks on people and the "
            "identity planes — phishing and adversary-in-the-middle, MFA fatigue, help-desk social engineering, credential "
            "stuffing, Kerberoasting and golden tickets, administrator takeover and signing-key theft; on the right, attacks on "
            "sessions, integrations, machines, policy and agents — session and token theft, consent phishing, a rogue partner "
            "IdP, leaked non-human secrets, workload impersonation, policy tampering and prompt injection.",
            "Where identity attacks enter. Each amber box is an attack; the arrow shows what it targets. Hover over, tap or tab to "
            "either to read the attack, the chapter that defends against it, or the component.", h=560)
RY = [84 + 68 * i for i in range(7)]
left = [("AT-01", "Phishing and AiTM", "Real-time phishing proxies relay credentials and MFA and steal the session (Ch 7, 8, 10).", "C-01"),
        ("AT-02", "MFA fatigue", "Repeated push prompts until the user approves; mitigated by number matching and phishing-resistant MFA (Ch 7).", "C-08"),
        ("AT-03", "Help-desk social engineering", "Attackers impersonate employees to reset MFA or passwords (Scattered Spider; Ch 11).", "REC"),
        ("AT-04", "Credential stuffing", "Breached passwords replayed against customer sign-in (Ch 6).", "C-03"),
        ("AT-05", "Kerberoasting, golden ticket", "Offline cracking of service tickets; forged TGTs with the KRBTGT key (Ch 18).", "C-02"),
        ("AT-06", "Administrator takeover", "Compromise of a privileged account or its workstation (Ch 43).", "C-13"),
        ("AT-07", "Signing-key theft", "A stolen token-signing key lets the attacker mint any identity (Golden SAML, Storm-0558; Ch 12, 35).", "C-26")]
right = [("AT-08", "Session and token theft", "Infostealers and AiTM steal cookies and refresh tokens and replay them (Ch 10, 13, 14).", "SESS"),
         ("AT-09", "Consent phishing", "A malicious OAuth app obtains delegated access through user consent (Ch 15, 28).", "OAUTH"),
         ("AT-10", "Rogue partner IdP", "A compromised or malicious federated IdP asserts identities it does not own (Ch 17).", "C-06"),
         ("AT-11", "Leaked NHI secret", "Keys in repositories, images, logs or CI variables (Ch 29, 35).", "C-27"),
         ("AT-12", "Workload impersonation", "Abuse of registration entries or node attestation to obtain another workload's SVID (Ch 32).", "C-22"),
         ("AT-13", "Policy tampering", "An unreviewed or unsigned policy change widens access (Ch 25, 26).", "C-14"),
         ("AT-14", "Prompt injection", "Injected instructions make an agent misuse its delegated tools (Ch 52, 52A).", "C-34")]
targets_l = [("C-01", "Workforce IdP", "idp", "Workforce sign-in and token issuance."), ("C-08", "MFA and passkeys", "idp", "Authenticator verification."),
             ("REC", "Help desk, recovery", "gov", "Account recovery and authenticator reset."), ("C-03", "Customer IdP", "idp", "Customer sign-in."),
             ("C-02", "Directory and KDC", "idp", "Active Directory and Kerberos (C-02)."), ("C-13", "PAM", "gov", "Privileged elevation."),
             ("C-26", "HSM / KMS", "custody", "Signing keys and CA keys.")]
targets_r = [("SESS", "Sessions and tokens", "idp", "Cookies, access and refresh tokens held by browsers and apps."), ("OAUTH", "OAuth apps and SaaS", "enforce", "Third-party integrations holding delegated grants."),
             ("C-06", "Federation broker", "idp", "Accepts partner assertions."), ("C-27", "Secrets and NHI keys", "custody", "Non-human credentials."),
             ("C-22", "SPIRE", "machine", "Workload identity issuance."), ("C-14", "Policy pipeline", "authz", "Policy administration and bundles."),
             ("C-34", "MCP gateway", "enforce", "Agent tool calls.")]
for (aid, at_, desc, tgt), y in zip(left, RY):
    d.n(aid, 105, y, at_, "attack", desc, sub=aid, w=170)
for (nid, title, lay, desc), y in zip(targets_l, RY):
    d.n(nid, 345, y, title, lay, desc, sub=nid if nid.startswith("C-") else {"REC": "Ch 11"}.get(nid), w=150)
for (nid, title, lay, desc), y in zip(targets_r, RY):
    d.n(nid, 555, y, title, lay, desc, sub=nid if nid.startswith("C-") else {"SESS": "Ch 10", "OAUTH": "Ch 15"}.get(nid), w=150)
for (aid, at_, desc, tgt), y in zip(right, RY):
    d.n(aid, 795, y, at_, "attack", desc, sub=aid, w=170)
d.g("HUM", "People, identity planes", [t[0] for t in targets_l])
d.g("MACH", "Sessions, machines, agents", [t[0] for t in targets_r])
for aid, _, _, tgt in left + right:
    d.e(aid, tgt, "", cls=["warn"])

# =====================================================================================================================
# Rendering
# =====================================================================================================================
LIGHT = {"--paper": "#f5f6f8", "--surface": "#ffffff", "--ink": "#151922", "--muted": "#586174", "--rule": "#d8dce4",
         "--accent": "#2b55c9", "--accent-soft": "#e2e9fb", "--warn": "#b9480c", "--warn-soft": "#fbe9dd", "--ok": "#187a3e",
         "--ok-soft": "#dff3e6", "--code-bg": "#eceff4"}


def _legend(d):
    present = []
    for n in d.nodes:
        if n["layer"] not in present:
            present.append(n["layer"])
    return [(k, LAYERS[k]) for k in LAYERS if k in present]


def canon_figure(did):
    d = D[did]
    m = d.model()
    num = did.split("-")[1]
    return render_graph(f"canon-cd{num}", f"Canonical diagram {did}", d.title, d.aria, m, intro=d.intro, legend=_legend(d),
                        print_rows=d.print_rows(m))


def where_figure(spec):
    d = D[spec["diagram"]]
    # Deep copy: model() may return shared node dicts, and the per-chapter note
    # below must not leak into later chapters' figures (review B1).
    m = copy.deepcopy(d.model())
    ids = {n["id"] for n in m["nodes"]}
    bad = [x for x in spec["nodes"] if x not in ids] + [x for x in spec.get("edges", []) if x not in {e["id"] for e in m["edges"]}]
    if bad:
        raise SystemExit(f"{spec['name']}: unknown IDs in {spec['diagram']}: {bad}")
    for n in m["nodes"]:
        if n["id"] in spec.get("notes", {}):
            n["desc"] = n["desc"] + " In this chapter: " + spec["notes"][n["id"]]
    intro = (f"<strong>{html.escape(spec['diagram'])} · {html.escape(d.title)}.</strong> The highlighted components are the subject of this "
             "chapter; the rest of the canonical diagram is dimmed for context. Hover over, tap or tab to any component to see its "
             "role and connections, or show the whole diagram.")
    hl = {"nodes": spec["nodes"], "edges": spec.get("edges", [])}
    aria = (f"{spec['title']}. Canonical diagram {spec['diagram']} ({d.title}) with these components highlighted: "
            + "; ".join(n["title"] + (f" ({n['sub']})" if n.get("sub") else "") for n in m["nodes"] if n["id"] in spec["nodes"]) + ".")
    rows = [r for r in d.print_rows(m) if r[1] in spec["nodes"]]
    return render_graph(spec["name"], f"Interactive figure {spec['num']}", spec["title"], aria, m, highlight=hl, intro=intro,
                        print_rows=rows)


def svg_static(did):
    """Standalone SVG with the light palette substituted, for the print edition (diagrams/canonical/)."""
    doc = canon_figure(did)
    svg = re.search(r"<svg.*?</svg>", doc, re.S).group(0)
    css = (FIGS.parent / "assets" / "book.css").read_text()
    rules = "\n".join(r for r in re.findall(r"^\.(?:gf|L-)[^\n]*\}$", css, re.M) if "has-hl" not in r and "tracing" not in r
                      and "gf-pre" not in r and "gf-anim" not in r)
    for k, v in LIGHT.items():
        rules = rules.replace(f"var({k})", v)
    rules = rules.replace("var(--font-body)", "'IBM Plex Sans', 'Segoe UI', system-ui, sans-serif").replace(
        "var(--font-mono)", "'IBM Plex Mono', ui-monospace, monospace")
    svg = svg.replace('<svg class="gf-svg"', '<svg xmlns="http://www.w3.org/2000/svg" class="gf-svg"', 1)
    svg = re.sub(r' style="max-width:[^"]*"', "", svg, count=1)
    svg = svg.replace("<defs>", f"<style>svg{{font-family:'IBM Plex Sans','Segoe UI',system-ui,sans-serif;background:#fff}}\n{rules}</style><defs>", 1)
    svg = re.sub(r' style="--d:\d+ms"', "", svg)
    return svg


CHAPTER_FIGURES = []


def where(name, num, diagram_id, nodes, title, notes=None, edges=None):
    """Register a chapter's "Where this sits" highlight variant (Figure NN.0). One line per chapter."""
    CHAPTER_FIGURES.append(dict(name=name, num=num, diagram=diagram_id, nodes=list(nodes), title=title, notes=notes or {},
                                edges=list(edges or [])))


# ---------------------------------------------------------------------------------------------------------------------
# Chapter "Where this sits" figures (Figure NN.0) — phase 2 adds one line per chapter here.
# Registered variants are generated on every run; place each with <!-- html-figure: NAME --> in section NN.2.1.
# ---------------------------------------------------------------------------------------------------------------------
where("ch08-where", "8.0", "CD-3", ["P-USER", "AUTHN", "PLAT", "CLIENT", "C-08", "C-01", "C-03", "C-04"],
      "Where FIDO2, WebAuthn and passkeys sit in the authentication architecture",
      notes={"C-08": "WebAuthn registration and authentication ceremonies (Sections 8.4 and 8.5).",
             "AUTHN": "Device-bound and synced passkeys and security keys.",
             "CLIENT": "The browser checks the RP ID against the page origin."})

where("ch01-where", "1.0", "CD-1", ['P-EMP', 'P-CUST', 'P-PART', 'P-AGT', 'P-WL', 'C-01', 'C-03', 'C-06', 'C-15', 'C-18', 'C-19', 'C-22', 'C-26', 'C-38', 'C-29'],
      'Where the subject of this book sits: the Enterprise One identity ecosystem',
      notes={'C-19': 'The treasury approval of Section 1.5.1 enters here.', 'C-15': 'Decides the AZ-13 payment approval in Section 1.5.1.'})

where("ch02-where", "2.0", "CD-2", ['LS-01', 'LS-02', 'LS-03', 'LS-04', 'LS-05', 'LS-06', 'LS-07', 'LS-08', 'LS-09', 'LS-10', 'LS-11', 'LS-12', 'LS-13', 'LS-14', 'P-EMP', 'C-01', 'C-15', 'APPS', 'C-38'],
      'Where the access chain and the identity lifecycle sit in the human identity lifecycle',
      notes={'LS-05': 'Authentication (Section 2.4.3).', 'LS-06': 'Authorization (Section 2.4.5).', 'LS-08': 'Access evaluation and enforcement: the reference monitor (Section 2.4.6).', 'LS-14': 'Accountability: the audit record of Section 2.4.8.'})

where("ch03-where", "3.0", "CD-1", ['P-EMP', 'P-CUST', 'P-PART', 'P-AGT', 'P-WL', 'P-DEV', 'C-01', 'C-03', 'C-06', 'C-07', 'C-13', 'C-22', 'C-23', 'C-35', 'C-11'],
      'Where the twelve identity types sit: populations and the planes that issue their identities',
      notes={'P-WL': 'Workload, application, service-account and API identities (Section 3.4).', 'P-AGT': 'AI agent identities: own identity plus delegation (Section 3.4).', 'C-13': 'Privileged identities are separate accounts governed through PAM (Chapter 43).'})

where("ch04-where", "4.0", "CD-1", ['C-01', 'C-02', 'C-03', 'C-05', 'C-06', 'C-07', 'C-08', 'C-11', 'C-14', 'C-15', 'C-16', 'C-17', 'C-18', 'C-19', 'C-22', 'C-25', 'C-26', 'C-30'],
      'Where the logical roles of identity architecture sit in the Enterprise One ecosystem',
      notes={'C-01': 'Verifier, IdP, OpenID Provider and authorization server in one product (Section 4.4.8).', 'C-15': 'The PDP of Figure 4.3.', 'C-26': 'Key custody: the trust authority behind every signing key (Section 4.4.6).'})

where("ch04a-where", "4A.0", "CD-1", ['C-26', 'C-25', 'C-22', 'C-01', 'C-03', 'C-08', 'C-27', 'C-18', 'C-21'],
      'Where cryptographic keys and trust anchors sit in the Enterprise One ecosystem',
      notes={'C-26': 'Key custody (TB-9): HSM pair on premises, AWS KMS; generates and holds signing keys where products allow (AP-09).', 'C-25': 'Offline root and issuing CAs; the trust anchors for SVIDs and device certificates (Section 4A.5.1).', 'C-03': 'Self-operated token-signing keys (Keycloak key provider: recorded custody exception, Section 4A.8.1).', 'C-01': 'Vendor-held signing keys (Entra ID).', 'C-18': "Verifies token signatures against the issuers' JWKS (Figure 4A.2)."})

where("ch05-where", "5.0", "CD-3", ['P-USER', 'AUTHN', 'PLAT', 'CLIENT', 'C-01', 'C-03', 'C-04', 'C-08', 'C-05', 'SESS', 'REC', 'RP'],
      'Where authentication sits in the authentication architecture',
      notes={'C-03': 'Verifier and IdP for customers: offers the strongest enrolled authenticator first (Section 5.5.2).', 'C-04': 'Credential store: password hashes, passkey public keys, OTP seeds.', 'REC': 'Recovery: the weakest stage in most systems (Section 5.5.1; Chapter 11).', 'SESS': "The assertion's acr/amr become the session's assurance (Chapter 10)."})

where("ch06-where", "6.0", "CD-3", ['P-USER', 'AUTHN', 'CLIENT', 'C-01', 'C-03', 'C-04', 'C-08', 'REC'],
      'Where passwords and passwordless methods sit in the authentication architecture',
      notes={'C-04': 'Argon2id password records with a pepper key in C-26 (Section 6.4.1).', 'C-03': 'Throttling, breach screening and uniform failures (Figure 6.1).', 'REC': 'Where passwordless rollouts succeed or fail (Section 6.5.2).'})

where("ch07-where", "7.0", "CD-3", ['P-USER', 'AUTHN', 'PLAT', 'CLIENT', 'C-01', 'C-03', 'C-08', 'C-05', 'SESS', 'API'],
      'Where multi-factor and adaptive authentication sit in the authentication architecture',
      notes={'C-05': 'PIP for authentication: raises requirements from device, network, behaviour and transaction signals (Section 7.4.4).', 'C-08': 'OTP, push with number matching, passkeys.', 'API': 'Resource servers demand step-up with RFC 9470 challenges (Section 7.5.1).'})

where("ch09-where", "9.0", "CD-3", ['P-USER', 'AUTHN', 'PLAT', 'CLIENT', 'C-01', 'C-03', 'C-08', 'API'],
      'Where biometrics and hardware-backed keys sit in the authentication architecture',
      notes={'PLAT': 'Secure Enclave, StrongBox/TEE, TPM: keys created inside, non-exportable; biometric matching on the device (Section 9.4.2).', 'AUTHN': 'The biometric is a local gate that unlocks a hardware key, never a secret sent to a server.', 'API': 'The payments API verifies app-key signatures over payee and amount (Section 9.5.2).'})

where("ch10-where", "10.0", "CD-3", ['CLIENT', 'C-01', 'C-03', 'SESS', 'RP', 'API', 'C-30', 'C-29', 'C-05'],
      'Where sessions, cookies and authentication state sit in the authentication architecture',
      notes={'SESS': 'IdP sessions, BFF sessions, refresh-token families; idle and absolute limits (Section 10.4.4).', 'C-30': 'Transmits CAEP session-revoked and credential-change events to BFFs and the API gateway (Section 10.8.1).', 'CLIENT': 'Holds only a __Host- cookie (BFF) or a DPoP-bound refresh token in the keystore (mobile).'})

where("ch11-where", "11.0", "CD-3", ['P-USER', 'AUTHN', 'CLIENT', 'REC', 'C-01', 'C-03', 'C-04', 'C-08', 'C-05', 'C-29'],
      'Where identity proofing, enrollment and recovery sit in the authentication architecture',
      notes={'REC': 'Proofing at onboarding (IAL), enrollment of the first authenticators, recovery and repeated proofing (Sections 11.4, 11.5).', 'C-08': 'Binds new passkeys after enrollment or recovery; every binding triggers a notification.', 'C-29': 'Detects registrations immediately after recovery and help-desk reset spikes.'})

where("ch12-where", "12.0", "CD-4", ['P-EMP', 'C-01', 'VKEY', 'SAAS', 'APPS', 'P-PU', 'PIDP', 'C-06', 'PORTAL'],
      'Where SAML 2.0 sits in the federation trust architecture',
      notes={'C-01': 'SAML IdP (Entra ID) for SaaS and internal SPs without OIDC (AF-02).', 'C-06': 'SAML SP towards partner IdPs that only speak SAML; re-issues OIDC internally (AF-06).', 'VKEY': "Entra ID's SAML signing keys are vendor-held (Section 12.8.1)."})

where("ch12a-where", "12A.0", "CD-3", ['CLIENT', 'C-01', 'C-03', 'RP', 'API', 'SESS'],
      'Where JWTs and the JOSE family sit in the authentication architecture',
      notes={'C-03': 'Issues RFC 9068 access tokens (typ at+jwt, ES256, kid) and ID tokens (Section 12A.8.1).', 'API': 'The API gateway C-18 and services validate in the order of Figure 12A.1.', 'RP': 'Relying parties validate ID tokens (Chapter 16).'})

where("ch13-where", "13.0", "CD-5", ['C-03', 'P-CALLER', 'C-17', 'C-18', 'SVC', 'C-15'],
      'Where OAuth 2.0 sits in the authorization decision and enforcement architecture',
      notes={'C-03': 'Authorization server: authorization and token endpoints, refresh-token families (Section 13.5.2).', 'P-CALLER': 'The OAuth client: mobile app (public), web BFF (confidential), partner system (C-07, AF-13).', 'C-18': 'Resource-server front door: validates tokens and enforces coarse scope and audience (AZ-01).', 'C-17': 'Token exchange for agents and service chains (Chapter 15).'})

where("ch14-where", "14.0", "CD-3", ['P-USER', 'PLAT', 'CLIENT', 'C-03', 'C-08', 'SESS', 'API', 'C-05'],
      'Where modern OAuth security sits in the authentication architecture',
      notes={'CLIENT': 'The mobile app (public client): PAR, PKCE, iss check, DPoP key in the platform keystore (Section 14.8.1).', 'C-03': 'Authorization server policy: exact redirects, PKCE enforced, PAR required, iss in responses, DPoP-bound tokens.', 'API': 'The API gateway C-18 enforces sender-constraining for every token with cnf; payments APIs refuse unbound tokens.'})

where("ch15-where", "15.0", "CD-5", ['C-03', 'P-CALLER', 'C-17', 'C-18', 'SVC', 'C-34', 'C-15'],
      'Where token exchange, RAR, introspection and identity chaining sit in the authorization architecture',
      notes={'C-17': 'The only place where tokens change audience: RFC 8693 delegation, JWT grants for identity chaining (Section 15.8.1).', 'C-03': 'Issues RAR-bearing tokens; introspection and revocation endpoints (RFC 7662, RFC 7009).', 'C-34': 'MCP servers exposed to external agents accept client ID metadata documents only from allowlisted domains (Chapter 52A).'})

where("ch16-where", "16.0", "CD-4", ['P-EMP', 'P-CUST', 'C-01', 'C-03', 'C-06', 'APPS', 'CAPPS', 'SAAS', 'VKEY', 'C-26'],
      'Where OpenID Connect sits in the federation trust architecture',
      notes={'C-01': 'OpenID Provider for the workforce (Entra ID; AF-01); single-tenant registrations, users keyed by (iss, oid).', 'C-03': 'OpenID Provider for customers (Keycloak; AF-04); pairwise subjects for third-party RPs.', 'C-06': 'RP to partner OPs and OP to internal apps (Chapter 17).'})

where("ch17-where", "17.0", "CD-4", ['P-EMP', 'P-PU', 'PIDP', 'FEDTA', 'VKEY', 'C-01', 'C-06', 'C-03', 'SAAS', 'APPS', 'PORTAL', 'C-09', 'C-10'],
      'Where enterprise federation and single sign-on sit in the federation trust architecture',
      notes={'C-06': 'The only entry point for partner identities: HRD, domain authority, (IdP, subject) linking, attribute allowlists, acr caps (Section 17.8.1).', 'C-01': 'Federation hub for SaaS and AWS (bilateral; SAML or OIDC).', 'SAAS': 'FS-03 walkthrough, Section 17.5.3.'})

where("ch18-where", "18.0", "CD-1", ['P-EMP', 'P-DEV', 'C-01', 'C-02', 'LEG', 'C-19', 'C-13'],
      'Where Kerberos, NTLM, LDAP and RADIUS sit in the Enterprise One ecosystem',
      notes={'C-02': 'Active Directory: directory, KDC, LDAP; tier 0 (Section 18.8.1).', 'LEG': 'Kerberos-, NTLM- and LDAP-integrated applications (AF-03).', 'C-19': 'OIDC in front, Kerberos constrained delegation behind (Section 18.5.3).'})

where("ch19-where", "19.0", "CD-2", ['LS-01', 'LS-03', 'LS-04', 'LS-06', 'LS-11', 'LS-12', 'LS-13', 'C-12', 'C-11', 'C-01', 'C-37', 'APPS', 'C-30', 'C-02', 'C-08', 'P-EMP'],
      'Where SCIM and provisioning sit in the human identity lifecycle',
      notes={'C-12': 'Authoritative source: hire, change and termination events (Section 19.8.1).', 'C-11': 'Computes birthright and requested access, provisions internal applications through C-37.', 'C-01': 'Provisions SCIM-capable SaaS and IAM Identity Center (IdP push).', 'C-30': 'Leaver: CAEP session-revoked events alongside SCIM deactivation.'})

where("ch20-where", "20.0", "CD-4", ['FEDTA', 'PIDP', 'P-PU', 'C-06', 'C-03', 'C-26', 'PORTAL', 'P-CUST', 'CAPPS'],
      'Where OpenID Federation, FAPI 2.0 and CIBA sit in the federation trust architecture',
      notes={'FEDTA': 'National financial federation: trust anchor and banking-association intermediate (Section 20.8.1).', 'C-06': 'Resolves partner OPs and RPs through trust chains, cached until expiry.', 'C-26': 'Federation entity keys, distinct from token-signing keys, held in HSM custody.', 'C-03': 'FAPI 2.0 Security Profile for confidential open-finance clients; CIBA OP for call-centre payments.'})

where("ch21-where", "21.0", "CD-5", ['P-CALLER', 'C-19', 'C-18', 'C-21', 'SVC', 'C-34', 'C-14', 'C-15', 'C-11', 'C-16', 'C-05', 'SOR', 'C-38'],
      'Where authorization sits: the decision and enforcement architecture',
      notes={'C-15': 'PDP (OPA and Cedar, AuthZEN interface) combining roles, attributes and relationships (Section 21.8.1).', 'C-14': 'PAP: policy in Git with CI tests and review; signed bundles (Chapter 25).', 'SOR': 'Resource attributes — owner, initiator, amount — come from systems of record, never from the request.'})

where("ch22-where", "22.0", "CD-2", ['LS-06', 'LS-12', 'LS-13', 'P-EMP', 'C-12', 'C-11', 'C-01', 'C-37', 'APPS', 'C-15'],
      'Where role-based access control sits in the human identity lifecycle',
      notes={'C-11': 'Business roles, SSD rules and approvals; sourced from HR (AZ-04).', 'C-01': 'Application roles as governed groups; group identifiers in tokens.', 'C-15': 'Object-level separation of duties and AAL for AZ-13.'})

where("ch23-where", "23.0", "CD-5", ['SVC', 'C-19', 'C-15', 'C-14', 'C-11', 'C-05', 'SOR', 'C-38'],
      'Where attribute-based access control sits in the authorization architecture',
      notes={'C-15': 'Evaluates ABAC policy (OPA/Rego in Lab 11) over subject, resource, action and environment attributes.', 'SOR': 'Resource attributes (classification, amount, initiator) from the data catalogue and systems of record.', 'C-14': 'Attribute catalogue enforced by a CI check: policies may reference only catalogued attributes.'})

where("ch24-where", "24.0", "CD-5", ['C-16', 'C-15', 'SVC', 'C-03', 'P-CALLER', 'C-18', 'C-38'],
      'Where relationship-based access control sits in the authorization architecture',
      notes={'C-16': 'OpenFGA relationship store: owner, household, delegate, blocked; AZ-03 and AZ-10 (Section 24.8.1).', 'C-15': 'Attribute rules (AAL, risk, amount) next to relationships; may call C-16 as a PIP.', 'SVC': 'Writers (accounts, sharing, fraud, documents) and checkers (statements, documents).'})

where("ch25-where", "25.0", "CD-5", ['C-14', 'C-15', 'C-11', 'C-16', 'SOR', 'C-38', 'C-29'],
      'Where policy-based authorization sits in the authorization architecture',
      notes={'C-14': 'Policy administration: Git, CI (tests, schema validation, decision diffs), signed bundles, immutable bundle server (Section 25.8.1).', 'C-15': 'OPA and Cedar replicas verify bundle signatures and report bundle revision; fail closed on payment paths without a valid bundle.', 'C-38': 'Decision logs carry bundle revision and policy identifiers (AP-08).'})

where("ch26-where", "26.0", "CD-5", ['C-15', 'C-16', 'C-14', 'C-18', 'C-21', 'SVC', 'C-38'],
      'Where authorization engines sit in the decision and enforcement architecture',
      notes={'C-15': 'OPA sidecars and gateway/mesh ext_authz; Cedar in-process for new services; one AuthZEN-shaped API (Section 26.8.1).', 'C-16': 'OpenFGA: the relationship engine for AZ-03 and AZ-10.', 'C-14': 'Signed bundles with pinned verification keys; shared decision tables run through both engines in CI.'})

where("ch27-where", "27.0", "CD-5", ['C-03', 'P-CALLER', 'C-18', 'C-19', 'C-21', 'SVC', 'C-34', 'C-14', 'C-15', 'C-16', 'C-05', 'SOR', 'C-38', 'C-29'],
      'Where authorization architecture and enforcement sit: the full decision and enforcement architecture',
      notes={'SVC': 'In-service PEPs with a shared AuthZEN client library, per-route fail modes and read-only decision caches (Section 27.8.1).', 'C-15': 'Replicas as sidecars or node-local daemons; Cedar primary, OPA shadow; local fallback with last good bundle.', 'C-38': 'Decision records from every PEP and PDP; fail-open and fail-closed events are security events.'})

where("ch28-where", "28.0", "CD-5", ['C-03', 'C-17', 'P-CALLER', 'C-18', 'C-34', 'SVC', 'C-15', 'C-16', 'C-11', 'C-38', 'C-29'],
      'Where advanced authorization and delegation sit in the authorization architecture',
      notes={'C-17': 'Token exchange: subject = person, actor = agent or service, audience-bound, RAR preserved (AF-15, AF-16).', 'C-34': 'PEP for agent tool calls (AZ-09): agent identity, delegated subject, tool, parameters, risk; human approval for high-risk tools.', 'C-16': 'Consented sharing as tuples with expiry linked to consent records (AZ-03).'})

where("ch29-where", "29.0", "CD-6", ['P-DEV', 'C-31', 'WLA', 'WLB', 'C-22', 'C-23', 'C-27', 'C-10', 'C-24', 'C-33', 'ONPREM', 'PART', 'C-07'],
      'Where non-human identity governance sits: every issuer and holder of machine credentials',
      notes={'C-33': 'One NHI per pipeline and environment; trust-policy conditions on the CI token are the authorization decision (AF-14, Section 29.5.3).', 'C-27': 'Holds only the secrets that cannot yet be eliminated, each a recorded exception with expiry and owner.', 'PART': 'Third-party NHIs: one OAuth client per vendor, inventoried with the contract (LF-08).', 'C-22': 'Registration entries are created and deleted from the service catalogue record (LF-06).'})

where("ch30-where", "30.0", "CD-6", ['WLA', 'WLB', 'AGENT', 'C-22', 'C-25', 'C-26'],
      'Where service-to-service authentication sits in the machine identity architecture',
      notes={'WLA': 'Calls ledger over mTLS with its X.509-SVID and forwards the Txn-Token from the edge (AF-12, Section 30.5.3).', 'WLB': 'Authorizes the peer SPIFFE ID (AZ-06) and, separately, the transaction in the Txn-Token (AZ-02).', 'AGENT': 'Attests each workload and delivers SVIDs and the trust bundle; the key never leaves the node (AF-09).'})

where("ch31-where", "31.0", "CD-6", ['C-26', 'C-25', 'C-22', 'C-28', 'C-31', 'C-24', 'ONPREM', 'WLA', 'WLB'],
      'Where PKI, X.509 and mutual TLS sit in the machine identity architecture',
      notes={'C-25': 'Offline root and issuing CAs per purpose: services (pathLen 2, SPIRE below), devices and the Roles Anywhere trust anchor (Figure 31.1).', 'C-26': 'Root key in the on-premises HSM pair; ceremonies with two custodians (AP-09).', 'WLA': 'Presents its X.509-SVID chain in the TLS 1.3 handshake; ledger validates the path, then the SPIFFE ID, then authorizes (Section 31.5.3).'})

where("ch31a-where", "31A.0", "CD-6", ['P-DEV', 'C-31', 'C-32', 'C-25', 'C-26'],
      'Where device identity, attestation and network access sit in the machine identity architecture',
      notes={'P-DEV': 'TPM-resident, non-exportable device key; evidence by credential activation, quote and certify (Section 31A.4.2).', 'C-31': 'Registers EKs against serials and enrols certificates over EST after appraisal (LF-11).', 'C-32': 'EAP-TLS: chain to the device CA only, CRL hard-fail into a remediation VLAN (AF-08).'})

where("ch32-where", "32.0", "CD-6", ['AGENT', 'C-22', 'WLA', 'WLB', 'C-25', 'C-26', 'ONPREM'],
      'Where SPIFFE and SPIRE sit in the machine identity architecture',
      notes={'C-22': 'Root server pair in the platform cluster and nested servers per production cluster; entries only from the catalogue pipeline (ADR-003).', 'AGENT': 'k8s_psat node attestation; k8s and unix workload attestation; Workload API and SDS on a socket delivered by the SPIFFE CSI driver.', 'ONPREM': 'On-premises hosts run SPIRE agents with tpm_devid node attestation (Chapter 31A).'})

where("ch33-where", "33.0", "CD-6", ['WLB', 'C-23', 'C-10', 'AWS', 'C-33', 'C-24', 'ONPREM', 'C-27'],
      'Where cloud workload identity sits in the machine identity architecture',
      notes={'C-23': 'Pod Identity agent and EKS Auth: AssumeRoleForPodIdentity, six transitive session tags (AF-10, Section 33.5.3).', 'C-10': 'Trust policies are the authorization decision on federated tokens; permission policies, boundaries and SCPs decide each call (AZ-07).', 'C-33': 'GitHub Actions-style OIDC tokens; production roles require the environment form of sub (AF-14).', 'C-24': 'Trust anchor = the dedicated Roles Anywhere issuing CA, not the services CA (AF-11).'})

where("ch34-where", "34.0", "CD-6", ['PART', 'C-07', 'C-26', 'C-25', 'C-22', 'WLA'],
      'Where machine-to-machine OAuth sits in the machine identity architecture',
      notes={'C-07': 'Dedicated M2M realm: client credentials with tls_client_auth, private_key_jwt or workload assertions; resource allowlists; 5-minute bound tokens (AF-13).', 'PART': 'A partner settlement system: one OAuth client per partner and contract, inventoried as an NHI (LF-08, Section 34.5.3).', 'WLA': 'Internal workloads calling APIs in another domain authenticate to C-07 with their SVIDs; inside the trust domain they need no OAuth at all.'})

where("ch35-where", "35.0", "CD-6", ['C-27', 'C-26', 'C-25', 'C-28', 'WLB', 'C-23', 'C-33'],
      'Where secrets and credential lifecycle management sit in the machine identity architecture',
      notes={'C-27': 'Secrets Manager with rotation functions; OpenBao for dynamic credentials; read only with workload identity (Section 35.5.3).', 'C-26': 'Offline root in the HSM pair; issuing CA, token-signing and envelope keys in KMS; every use logged.', 'WLB': 'Reads its database credential directly with its Pod Identity session, caches it and re-reads once on an authentication failure.'})

where("ch36-where", "36.0", "CD-5", ['C-21', 'SVC', 'C-15', 'C-14', 'C-18', 'C-38', 'C-29'],
      'Where service mesh identity and security sit in the authorization architecture',
      notes={'C-21': 'Istio: STRICT mTLS with SPIRE-issued SVIDs over SDS; AuthorizationPolicies by SPIFFE ID at the receiving proxy (AZ-06); sidecars for payments, ambient elsewhere.', 'C-14': 'Policy repository generated from the service catalogue; Lab 24-style checks in CI before istiod pushes configuration.', 'SVC': 'Still authorizes the transaction from the Txn-Token: the mesh decides who may call, not what the caller may do.'})

where("ch37-where", "37.0", "CD-7", ['P-SUBJ', 'EDGE', 'C-19', 'RES', 'C-15', 'ZT-PA', 'C-01', 'C-31', 'C-25', 'C-14', 'C-38', 'C-29'],
      'Where Zero Trust principles sit: the whole Zero Trust reference architecture',
      notes={'EDGE': 'Kept: DDoS protection, WAF, TLS termination and rate limits filter traffic before any identity decision (Section 37.7.3).', 'C-19': 'Every request is evaluated, per session, wherever the subject is: no network is trusted by location.', 'C-15': 'Decides with identity, device and context — explicit trust replaces implicit trust.'})

where("ch38-where", "38.0", "CD-7", ['C-15', 'ZT-PA', 'C-19', 'C-01', 'C-31', 'C-25', 'C-14', 'C-38', 'C-29', 'RES'],
      'Where the NIST SP 800-207 logical components sit in the Zero Trust reference architecture',
      notes={'C-15': 'Policy engine: the trust algorithm over identity, device, threat and activity inputs (Lab 27).', 'ZT-PA': 'Policy administrator: turns a decision into a per-session credential and configures or tears down the PEP.', 'C-19': 'Policy enforcement point for workforce web access; the mesh (C-21) and gateway (C-18) are the PEPs for services and APIs.'})

where("ch39-where", "39.0", "CD-7", ['P-SUBJ', 'EDGE', 'C-19', 'RES', 'ZT-PA', 'C-31'],
      'Where Zero Trust networking and microsegmentation sit in the Zero Trust reference architecture',
      notes={'EDGE': 'North-south filtering remains: DDoS protection, WAF, and the only published entry points.', 'C-19': 'Identity-aware proxy (ZTNA): the application is reachable only through it, never by network address (Lab 26).', 'RES': 'Inside, east-west traffic is segmented twice: network policy narrows reachability, mesh identity policy decides (Lab 30).'})

where("ch40-where", "40.0", "CD-7", ['C-15', 'ZT-PA', 'C-19', 'C-31', 'C-29', 'C-38', 'C-01', 'P-SUBJ'],
      'Where continuous authentication and authorization sit in the Zero Trust reference architecture',
      notes={'C-31': 'Device posture changes (compliance, EDR health, patch age) become new inputs mid-session (Lab 28).', 'C-29': 'Risk and threat signals re-open decisions that were already made.', 'ZT-PA': 'Re-evaluates live sessions on a signal and tears down, limits or challenges them (Lab 29).'})

where("ch40a-where", "40A.0", "CD-2", ['C-30', 'C-29', 'C-11', 'C-01', 'APPS', 'C-38', 'LS-08', 'LS-11'],
      'Where the Shared Signals Framework sits in the human identity lifecycle',
      notes={'C-30': 'Shared Signals hub: receives SETs from IdPs, IGA and SIEM, and transmits them to subscribed receivers over SSF streams (Lab 39).', 'C-11': 'The leaver workflow triggers session revocation for the subject (FS-08).', 'APPS': 'Receivers: the access proxy, the API gateway, BFFs and SaaS tenants that end sessions on CAEP events.'})

where("ch41-where", "41.0", "CD-2", ['LS-01', 'LS-03', 'LS-06', 'LS-11', 'LS-12', 'LS-13', 'LS-14', 'C-12', 'C-11', 'C-01', 'C-02', 'C-37', 'APPS', 'C-30'],
      'Where identity lifecycle management sits in the human identity lifecycle',
      notes={'C-12': 'Authoritative for whether a person should exist, when they start, where they work and when they leave.', 'C-11': 'Turns HR events into identity states, birthright access, mover deltas, leaver removal and purge (Lab 46).', 'C-37': 'Pushes accounts and memberships to applications; reconciliation finds orphans and drift.'})

where("ch42-where", "42.0", "CD-2", ['C-11', 'C-12', 'LS-06', 'LS-07', 'LS-14', 'APPS', 'C-15', 'C-38', 'C-29'],
      'Where identity governance and administration sits in the human identity lifecycle',
      notes={'C-11': 'IGA: access requests and approvals, separation-of-duty rules, certification campaigns, role models and audit evidence.', 'C-15': 'Enforces at run time what governance granted; governance decides who should hold a role, the PDP decides each request.', 'LS-14': 'Evidence: who had what, why, who approved, who reviewed — for auditors and for incident response.'})

where("ch43-where", "43.0", "CD-8", ['C-13', 'C-01', 'C-02', 'C-09', 'C-10', 'C-26', 'C-27', 'C-29', 'C-38', 'P-EMP'],
      'Where privileged access management sits in the enterprise identity platform',
      notes={'C-13': 'PAM: eligible roles, just-in-time activation with approval, vaulted credentials rotated on check-in, recorded sessions (Lab 47).', 'C-09': 'AWS administration only through permission sets activated just in time; no standing administrator roles.', 'C-29': 'Alerts on break-glass use, elevation outside change windows and privileged actions without a session record.'})

where("ch44-where", "44.0", "CD-8", ['C-02', 'C-01', 'C-09', 'C-37', 'C-11', 'C-12', 'C-13', 'P-EMP', 'SVC'],
      'Where directory services sit in the enterprise identity platform',
      notes={'C-02': 'Active Directory: Kerberos and LDAP for legacy applications and Windows devices; a tier-0 system (Section 44.4.8).', 'C-01': 'Microsoft Entra ID: the workforce IdP; users synchronised from AD with password hash synchronisation; cloud-only administrators.', 'C-11': 'IGA is the source for joins and groups; the directories are targets, not the source of truth.'})


where("ch45-where", "45.0", "CD-5", ['C-03', 'P-CALLER', 'C-17', 'C-18', 'C-21', 'SVC', 'C-15', 'C-16', 'SOR', 'C-38', 'C-29'],
      'Where API authentication and authorization sit in the authorization architecture',
      notes={'C-18': 'Coarse admission (AZ-01): token type, algorithm, signature, issuer, audience, expiry, binding, scope, rate limits; RFC 9728 metadata and challenges (Lab 16).', 'SVC': 'Fine-grained decision (AZ-02): object, function and property level, with its own data; re-validates the token or Txn-Token.', 'C-15': 'Evaluates the API policy (OPA in Lab 16); denies are logged with reasons and policy revision.'})

where("ch46-where", "46.0", "CD-3", ['P-USER', 'AUTHN', 'PLAT', 'CLIENT', 'C-03', 'C-05', 'C-08', 'SESS', 'API', 'C-30'],
      'Where browser, mobile, SPA and BFF security sit in the authentication architecture',
      notes={'CLIENT': 'Web banking: SPA + BFF (the BFF is the confidential OAuth client; the browser holds a __Host- cookie). Mobile: system browser, verified app links, DPoP key in the keystore (Lab 48).', 'PLAT': 'Hardware keystores and app attestation (App Attest, Play Integrity): a risk signal and a key-registration gate, not user authentication.', 'SESS': 'Logout destroys the BFF session and revokes the refresh token at C-03.'})

where("ch47-where", "47.0", "CD-1", ['P-PART', 'P-WL', 'C-03', 'C-07', 'C-18', 'C-15', 'C-17', 'C-21', 'SVC', 'C-22', 'C-23', 'C-10', 'C-38', 'C-29', 'C-30'],
      'Where distributed and multi-cloud identity sits in the enterprise identity ecosystem',
      notes={'C-17': 'Mints Txn-Tokens at the edge of the trust domain and issues JWT authorization grants for identity chaining to partners.', 'C-22': 'One trust domain across Regions (nested servers); JWT-SVIDs federate into other clouds with pinned subjects.', 'C-30': 'Push revocation (CAEP) to session holders; short lifetimes bound everything else (Table 47.3).'})

where("ch48-where", "48.0", "CD-4", ['P-PU', 'PIDP', 'FEDTA', 'C-01', 'C-06', 'C-03', 'SAAS', 'PORTAL'],
      'Where multi-tenant identity and B2B security sit in the federation trust architecture',
      notes={'C-06': 'One IdP configuration per partner tenant; pinned issuer, required MFA assertion, capped assurance (Chapter 17).', 'PORTAL': 'Resolves the tenant from the verified issuer, keys accounts on (iss, sub), authorizes through the tenant in OpenFGA (Lab 51).', 'SAAS': 'Enterprise One is one tenant among many: SSO-only, SCIM, admin consent, vendor tenancy review.'})

where("ch49-where", "49.0", "CD-4", ['P-CUST', 'EXTISS', 'WALLET', 'C-36', 'TLIST', 'C-03', 'C-26'],
      'Where decentralized identifiers sit in the federation trust architecture',
      notes={'EXTISS': 'Issuers may identify themselves with DIDs (did:web for organisations); resolution yields keys, not identity.', 'TLIST': 'Governance: which issuers are accepted for which credential type, with pinned keys. Decentralized identity does not remove this.', 'C-36': 'Resolves allowed DID methods locally (Lab 32 part A), checks id and assertionMethod, then the trust list and pin.'})

where("ch50-where", "50.0", "CD-4", ['P-CUST', 'EXTISS', 'WALLET', 'C-36', 'TLIST', 'C-03', 'C-26', 'CAPPS'],
      'Where verifiable credentials and wallets sit in the federation trust architecture',
      notes={'C-36': 'Verifier (OpenID4VP per HAIP: DCQL, signed requests, key binding, status) and issuer (OpenID4VCI, batch SD-JWT VCs signed with KMS keys) - Lab 32.', 'WALLET': 'Holds credentials and the hardware-bound holder key; shows the verifier and requested claims; presents only what is asked.', 'TLIST': 'EU trusted lists for PID providers, IACA lists for mDLs, Enterprise One lists for other issuers.'})

where("ch51-where", "51.0", "CD-3", ['P-USER', 'C-03', 'C-04', 'C-05', 'REC', 'RP', 'C-29'],
      'Where privacy-preserving identity sits in the authentication architecture',
      notes={'C-03': 'Decides what each relying party learns: pairwise sub for third parties, claim sets per purpose, predicates (age_over_18).', 'REC': 'Collects the most sensitive evidence; wallet presentations replace stored images; retention with crypto-shredding.', 'C-05': 'Fraud signals are personal data too: purpose-bound, short-lived raw signals, longer-lived derived features.'})

where("ch52-where", "52.0", "CD-1", ['P-EMP', 'P-CUST', 'P-AGT', 'C-01', 'C-03', 'C-11', 'C-15', 'C-17', 'C-22', 'C-34', 'C-35', 'C-38', 'C-29'],
      'Where AI agent identity sits in the enterprise identity ecosystem',
      notes={'C-35': 'Agent registry and runtime: owner, purpose, capability ceiling, pinned image, lifecycle; suspended when the owner leaves (Lab 33).', 'C-17': 'Exchanges the human token for sub = human, act = agent; checks consent and may_act on every exchange (Lab 34).', 'C-34': 'Decides each tool call (AZ-09): human subject, active actors, capability, parameters = RAR, fresh approval.'})

where("ch52a-where", "52A.0", "CD-5", ['C-03', 'P-CALLER', 'C-17', 'C-18', 'SVC', 'C-34', 'C-15', 'C-38', 'C-29'],
      'Where MCP and agent protocol security sit in the authorization architecture',
      notes={'C-34': 'MCP gateway: OAuth resource server (RFC 9728, audience, scope), tool review and pinning, AZ-09 decisions, token exchange instead of passthrough (Lab 40).', 'P-CALLER': 'MCP client in an agent host: CIMD or pre-registered client_id, PKCE, resource indicator, issuer validation; ID-JAG for enterprise-managed access.', 'C-17': 'Exchanges the client token for each downstream audience with act = agent.'})

where("ch53-where", "53.0", "CD-8", ['C-01', 'C-03', 'C-06', 'C-02', 'C-13', 'C-05', 'C-34', 'C-38', 'C-29', 'C-30'],
      'Where identity threat detection and response sits in the enterprise identity platform',
      notes={'C-29': 'ITDR: identity-aware rules (spray by target, MFA fatigue, Kerberoasting, assertion without issuance, token replay, agent denials) and cross-source correlation into cases (Lab 35).', 'C-38': 'Normalises IdP, directory, broker, gateway and cloud logs to one schema before detection (Lab 44).', 'C-30': 'Turns a case into CAEP session-revoked and RISC credential-change-required events for every receiver.', 'C-06': 'Partner sign-ins: the only place a forged partner assertion is visible, and only by comparison with the partner IdP.'})

where("ch54-where", "54.0", "CD-9", ['AT-01', 'AT-02', 'AT-03', 'AT-04', 'AT-05', 'AT-06', 'AT-07', 'AT-08', 'AT-09', 'AT-10', 'AT-11', 'AT-12', 'AT-14', 'C-01', 'C-08', 'REC', 'C-03', 'C-02', 'C-13', 'C-26', 'SESS', 'OAUTH', 'C-06', 'C-27', 'C-22', 'C-34'],
      'Where identity attacks enter Enterprise One',
      notes={'AT-07': 'Signing-key theft: a stolen issuer key forges tokens or assertions that pass every relying-party check (Golden SAML-style; Lab 43).', 'AT-10': 'In the Halyard case the rogue issuer is a real partner IdP whose key was stolen, not a fake one.', 'AT-05': 'Kerberoasting turns any domain account into an offline attack on service-account passwords.', 'SESS': 'Session and token theft bypasses authentication strength: the attacker never authenticates.'})

where("ch55-where", "55.0", "CD-8", ['C-01', 'C-03', 'C-06', 'C-02', 'C-13', 'C-11', 'C-37', 'C-26', 'C-10', 'C-34', 'C-38', 'C-29', 'C-30'],
      'Where identity monitoring and audit evidence sit in the enterprise identity platform',
      notes={'C-38': 'Collects authentication, authorization, federation, token, certificate, privileged and lifecycle events; normalises; seals with a hash chain (Lab 44).', 'C-29': 'Detection and correlation on the same records the auditor sees.', 'C-11': 'Lifecycle and certification evidence (SOC 2 CC6.2/CC6.3, DORA RTS access reviews).', 'C-13': 'Privileged session records and approvals (PCI DSS 10.2.1.2).', 'C-26': 'Key usage logs: who signed what with which key.'})

where("ch56-where", "56.0", "CD-9", ['AT-05', 'AT-07', 'AT-08', 'AT-10', 'AT-14', 'C-02', 'C-26', 'SESS', 'C-06', 'C-01', 'C-03', 'C-34'],
      'Where identity incident response acts on the attack surface',
      notes={'C-06': 'First containment lever: disable the partner trust; restored last, after the issuer key is rotated twice and re-pinned.', 'SESS': 'Token invalidation: revoke refresh families, emit CAEP session-revoked; access tokens age out or are refused by introspecting APIs.', 'C-26': 'New issuer keys are generated non-exportable in the HSM; old keys destroyed after the window.', 'C-02': 'Directory eviction: service-account resets, krbtgt reset twice with replication between.'})

where("ch57-where", "57.0", "CD-8", ['P-EMP', 'P-CUST', 'P-PART', 'P-WL', 'P-AGT', 'C-18', 'C-19', 'C-21', 'C-34', 'C-01', 'C-03', 'C-06', 'C-07', 'C-17', 'C-14', 'C-15', 'C-16', 'C-05', 'C-12', 'C-11', 'C-37', 'C-13', 'C-02', 'C-22', 'C-23', 'C-26', 'C-25', 'C-27', 'C-38', 'C-29', 'C-30'],
      'The enterprise identity platform assembled: every capability layer of Enterprise One',
      notes={'C-01': 'Bought (Entra ID): workforce OP for 10,000 staff; single OP; the broker serves partners only (Section 57.7).', 'C-03': 'Built on Keycloak: customer AS/OP, separate plane (AP-02).', 'C-15': 'Built on OPA/Cedar behind AuthZEN; one decision API for every PEP.', 'C-11': 'Bought (product-neutral criteria): HR-driven lifecycle, certification, CIEM.', 'C-29': 'Bought SIEM plus detections as code (Chapter 53).'})

where("ch58-where", "58.0", "CD-6", ['WLA', 'WLB', 'C-23', 'C-10', 'AWS', 'C-24', 'C-33', 'ONPREM', 'OCLOUD', 'C-22', 'C-26', 'C-27'],
      'Where cloud identity sits in the machine identity architecture',
      notes={'OCLOUD': 'Azure and Google Cloud: federated identity credentials and Workload Identity Federation accept the workload\'s Kubernetes or AWS identity; no keys (Lab 42).', 'C-10': 'AWS IAM/STS: Pod Identity, web identity, Roles Anywhere; SCPs and RCPs bound every account (TB-5).', 'C-33': 'CI federation to every cloud with exact subject conditions.'})

where("ch59-where", "59.0", "CD-6", ['WLA', 'WLB', 'AGENT', 'C-22', 'C-23', 'C-28', 'C-10', 'AWS', 'OCLOUD', 'C-25', 'C-26', 'C-27', 'C-33'],
      'Where the Kubernetes identity reference architecture sits in the machine identity architecture',
      notes={'C-22': 'SPIRE with ClusterSPIFFEID: one SPIFFE ID per service account in prod namespaces.', 'C-23': 'EKS Pod Identity association per service account; session tags narrow the trust.', 'C-28': 'cert-manager for ingress certificates; key rotated on every renewal.', 'C-33': 'CI authenticates to kube-apiserver through structured authentication with one environment admitted.'})

where("ch60-where", "60.0", "CD-8", ['C-01', 'C-03', 'C-06', 'C-07', 'C-02', 'C-26', 'C-25', 'C-28', 'C-27', 'C-38', 'C-29', 'C-18', 'C-09', 'C-13'],
      'Where identity platform operations, migration and resilience act on the enterprise identity platform',
      notes={'C-03': 'Active-active in two Regions with a published signing key per Region and replicated sessions (Section 60.7).', 'C-01': 'Migration target for Halden users (AD FS to C-01 in waves) and SaaS IdP with backup authentication.', 'C-26': 'Multi-Region key material where the design needs it; scheduled rotation publishes before signing.', 'C-13': 'Break-glass accounts outside the IdPs they recover.'})

where("ch60a-where", "60A.0", "CD-8", ['C-18', 'C-19', 'C-21', 'C-01', 'C-03', 'C-06', 'C-07', 'C-22', 'C-26', 'C-25', 'C-28', 'C-27', 'C-10'],
      'Where post-quantum migration touches the enterprise identity platform',
      notes={'C-18': 'Wave 1: hybrid X25519MLKEM768 at the edge (harvest-now-decrypt-later).', 'C-25': 'Wave 2: ML-DSA (or composite) hierarchy for long-lived anchors; HSM firmware is the blocker.', 'C-03': 'Wave 3: token signing with ML-DSA (RFC 9964) once relying-party libraries accept it; tokens grow from hundreds of bytes to kilobytes.', 'C-26': 'Inventory and custody: KMS ML-DSA keys exist (AWS KMS, 2025); on-prem HSM support to confirm.'})

where("ch61-where", "61.0", "CD-1", ['P-EMP', 'P-CUST', 'P-PART', 'C-01', 'C-08', 'C-03', 'C-06', 'C-07', 'C-11', 'C-37', 'C-13', 'C-15', 'C-18', 'C-22', 'C-26', 'C-34', 'C-38', 'C-29', 'C-30'],
      'Where standards and regulation bind the enterprise identity ecosystem',
      notes={'C-03': 'PSD2 SCA today and the PSR when it applies (AF-05); FAPI 2.0 for open-finance APIs; eIDAS 2.0 wallet acceptance by December 2027.', 'C-01': 'SP 800-63B-4 AAL targets; PCI DSS v4.0.1 Requirement 8 for CDE administrators; NIS2 Article 21(2)(j).', 'C-11': 'Access reviews: PCI DSS 7.2.4, DORA RTS Art 21, SOC 2 CC6.2/6.3, SOX Section 404 (Chapter 42).', 'C-38': 'Evidence for every framework comes from one pipeline (Chapter 55, Table 55.3).', 'C-26': 'Key custody and the post-quantum deadlines of NIST IR 8547 and EO 14412 (Chapter 60A).'})

where("ch62-where", "62.0", "CD-8", ['C-12', 'C-11', 'C-37', 'C-13', 'C-14', 'C-15', 'C-01', 'C-03', 'C-06', 'C-07', 'C-22', 'C-26', 'C-35', 'C-34', 'C-38', 'C-29', 'C-30'],
      'Where identity governance, ownership and maturity measurement act on the enterprise identity platform',
      notes={'C-11': 'Owner of human and non-human entitlement governance; source of most KPIs on certification and orphan accounts.', 'C-14': 'Policy administration: the ADR and review trail for authorization changes lives beside the policy repository.', 'C-35': 'Agents need owners, sponsors and retirement dates like any other identity (AP-11).', 'C-38': 'KPIs are queries over the same telemetry used for evidence (Chapter 55).'})

where("ch63-where", "63.0", "CD-1", ['P-CUST', 'P-AGT', 'P-WL', 'C-08', 'C-03', 'C-05', 'C-15', 'C-17', 'C-22', 'C-30', 'C-34', 'C-35', 'C-25', 'C-26'],
      'Where the emerging standards and threats of the next five years touch the enterprise identity ecosystem',
      notes={'C-08': 'Passkeys: synced-credential custody and portability (CXF/CXP) decide recovery risk.', 'C-34': 'Agentic authorization: MCP, ID-JAG and agent-to-agent protocols are drafts or young specifications.', 'C-26': 'Post-quantum migration: deadlines are set; HSM and relying-party support are the constraint.', 'C-05': 'Deepfake and injection attacks move risk into proofing and recovery.'})

where("ch64-where", "64.0", "CD-8", ['P-EMP', 'P-CUST', 'P-PART', 'P-WL', 'P-AGT', 'C-18', 'C-19', 'C-21', 'C-34', 'SVC', 'C-01', 'C-03', 'C-06', 'C-07', 'C-17', 'C-14', 'C-15', 'C-16', 'C-10', 'C-05', 'C-12', 'C-11', 'C-37', 'C-13', 'C-02', 'C-22', 'C-23', 'C-24', 'C-33', 'C-31', 'C-26', 'C-25', 'C-28', 'C-27', 'C-09', 'C-38', 'C-29', 'C-30', 'C-35', 'C-36'],
      'The complete Enterprise One identity blueprint on the platform view: every capability highlighted',
      notes={'C-01': 'Workforce OP (ADR-004); FS-01, FS-02 (workforce variant), FS-03, FS-08.', 'C-03': 'Customer AS/OP, active-active (ADR-019); FS-02, FS-04, FS-09.', 'C-15': 'One decision API (AuthZEN) for every PEP; FS-07.', 'C-22': 'One production trust domain, nested servers (ADR-003); FS-05.', 'C-23': 'Pod Identity by default (ADR-003, ADR-010); FS-06.', 'C-34': 'Agent tool PEP; FS-10.', 'C-26': 'Custody and post-quantum sequencing (ADR-020).'})


def main(argv):
    if "--list" in argv:
        did = argv[argv.index("--list") + 1]
        m = D[did].model()
        print(f"{did} {D[did].title}: {len(m['nodes'])} nodes, {len(m['edges'])} edges, {len(m['groups'])} groups")
        for n in m["nodes"]:
            print(f"  node  {n['id']:8} {n['title']}")
        for e in m["edges"]:
            print(f"  edge  {e['id']}")
        return 0
    if "--check" in argv:
        for s in CHAPTER_FIGURES:
            where_figure(s)
        print(f"{len(CHAPTER_FIGURES)} chapter variants valid")
        return 0
    SVG_OUT.mkdir(parents=True, exist_ok=True)
    only = [a for a in argv if not a.startswith("-")]
    for did in D:
        if only and did not in only:
            continue
        (FIGS / f"canon-cd{did.split('-')[1]}.html").write_text(canon_figure(did))
        (SVG_OUT / f"{did}.svg").write_text(svg_static(did))
    for s in CHAPTER_FIGURES:
        if not only or s["name"] in only or s["diagram"] in only:
            (FIGS / f"{s['name']}.html").write_text(where_figure(s))
    print(f"canonical diagrams: {len(D)}; chapter variants: {len(CHAPTER_FIGURES)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

