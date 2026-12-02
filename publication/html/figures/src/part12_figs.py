"""Interactive figure data for Part XII chapters 61-64. Run: python3 publication/html/figures/src/part12_figs.py [chNN ...]

Adds two generators used only in Part XII: board() (a filterable status board: columns by class, items tagged by facet)
and radar() (a maturity radar comparing series). stepper() and cards() come from figgen.py.
"""
import html
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from figgen import OUT, _head, cards, stepper  # noqa: E402

B, P, G = "bad", "part", "good"


def board(name, num, title, aria, cols, items, facets, facet_label="Filter", noun="entries"):
    """cols: [(key, title, subtitle)]; items: [dict(c=col, f=[facets], t=title, s=status, n=note)]; facets: [names]."""
    data = json.dumps({"cols": cols, "items": items, "facets": facets, "noun": noun}, ensure_ascii=False)
    controls = f'<span role="group" aria-label="{html.escape(facet_label)}" class="opts"></span>'
    doc = _head(name, num, title, controls) + f"""  <div class="ifig-body">
    <svg viewBox="0 0 900 64" role="img" aria-label="{html.escape(aria)}"></svg>
    <div class="panel" aria-live="polite"></div>
    <div class="board"></div>
  </div>
  <style>
    #fig-{name} .controls, #fig-{name} .opts {{ display: flex; flex-wrap: wrap; gap: 6px; }}
    #fig-{name} .panel {{ font-size: 14px; margin: 6px 0 8px; }}
    #fig-{name} .board {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 10px; }}
    #fig-{name} .col {{ border: 1px solid var(--rule); border-radius: 10px; background: var(--paper); padding: 8px; min-width: 0; }}
    #fig-{name} .col h4 {{ margin: 0 0 2px; font-size: 14px; }}
    #fig-{name} .col .sub {{ font-size: 12px; color: var(--muted); margin-bottom: 6px; }}
    #fig-{name} ul {{ list-style: none; margin: 0; padding: 0; display: grid; gap: 6px; }}
    #fig-{name} li {{ border: 1px solid var(--rule); border-radius: 8px; background: var(--surface); padding: 6px 8px; font-size: 13px; overflow-wrap: anywhere; }}
    #fig-{name} li b {{ display: block; font-weight: 600; }}
    #fig-{name} li .st {{ display: block; color: var(--accent); font-size: 12px; }}
    #fig-{name} li .nt {{ display: block; color: var(--muted); font-size: 12px; }}
    #fig-{name} li .tg {{ display: inline-block; font-size: 11px; border: 1px solid var(--rule); border-radius: 9px; padding: 0 6px; margin-top: 3px; color: var(--muted); }}
    #fig-{name} li[hidden] {{ display: none; }}
  </style>
  <script>
  (function () {{
    var D = {data};
    var root = document.getElementById("fig-{name}"), B = window.Book, svg = root.querySelector("svg"), bar = root.querySelector(".opts"),
        panel = root.querySelector(".panel"), board = root.querySelector(".board"), btns = [], lis = [], heads = {{}};
    D.cols.forEach(function (c) {{
      var col = document.createElement("div"); col.className = "col";
      var h = document.createElement("h4"); h.textContent = c[1]; col.appendChild(h); heads[c[0]] = h;
      var s = document.createElement("div"); s.className = "sub"; s.textContent = c[2]; col.appendChild(s);
      var ul = document.createElement("ul"); col.appendChild(ul); board.appendChild(col);
      D.items.forEach(function (it) {{
        if (it.c !== c[0]) return;
        var li = document.createElement("li");
        li.innerHTML = "<b></b><span class='st'></span><span class='nt'></span>";
        li.querySelector("b").textContent = it.t; li.querySelector(".st").textContent = it.s || ""; li.querySelector(".nt").textContent = it.n || "";
        it.f.forEach(function (f) {{ var t = document.createElement("span"); t.className = "tg"; t.textContent = f; li.appendChild(t); li.appendChild(document.createTextNode(" ")); }});
        li._f = it.f; li._c = it.c; ul.appendChild(li); lis.push(li);
      }});
    }});
    var g = B.svg("g", {{}}); svg.appendChild(g);
    function draw(counts, total) {{
      while (g.firstChild) g.removeChild(g.firstChild);
      var w = 860 / D.cols.length;
      D.cols.forEach(function (c, i) {{
        var n = counts[c[0]] || 0, bw = total ? Math.max(2, (w - 16) * n / total) : 2;
        g.appendChild(B.svg("rect", {{ x: 20 + w * i, y: 10, width: w - 16, height: 22, rx: 6, fill: "var(--paper)", stroke: "var(--rule)" }}));
        var r = B.svg("rect", {{ x: 20 + w * i, y: 10, width: bw, height: 22, rx: 6, fill: "var(--accent)", opacity: 0.8 }}); g.appendChild(r);
        g.appendChild(B.svg("text", {{ x: 20 + w * i + (w - 16) / 2, y: 50, "text-anchor": "middle", "font-size": 12, fill: "var(--muted)" }}, c[1] + ": " + n));
      }});
    }}
    function show(f) {{
      btns.forEach(function (b) {{ b.setAttribute("aria-pressed", b._f === f ? "true" : "false"); }});
      var counts = {{}}, shown = 0;
      lis.forEach(function (li) {{
        var on = f === null || li._f.indexOf(f) >= 0; li.hidden = !on;
        if (on) {{ shown++; counts[li._c] = (counts[li._c] || 0) + 1; }}
      }});
      D.cols.forEach(function (c) {{ heads[c[0]].textContent = c[1] + " (" + (counts[c[0]] || 0) + ")"; }});
      draw(counts, shown);
      panel.textContent = "Showing " + shown + " of " + lis.length + " " + D.noun + (f === null ? " (all)." : " for " + f + ".");
    }}
    [null].concat(D.facets).forEach(function (f) {{
      var b = document.createElement("button"); b.type = "button"; b.className = "btn"; b.textContent = f === null ? "All" : f; b._f = f;
      b.onclick = function () {{ show(f); }}; bar.appendChild(b); btns.push(b);
    }});
    show(null);
  }})();
  </script>
</figure>
"""
    (OUT / f"{name}.html").write_text(doc)


def radar(name, num, title, aria, dims, series, levels):
    """dims: [short labels]; series: [(label, [values 1..5], css colour var)]; levels: [names for 1..5]."""
    data = json.dumps({"dims": dims, "series": series, "levels": levels}, ensure_ascii=False)
    controls = '<span role="group" aria-label="Series" class="opts"></span>'
    doc = _head(name, num, title, controls) + f"""  <div class="ifig-body">
    <svg viewBox="0 0 900 470" role="img" aria-label="{html.escape(aria)}"></svg>
    <div class="panel" aria-live="polite"></div>
  </div>
  <style>
    #fig-{name} .controls, #fig-{name} .opts {{ display: flex; flex-wrap: wrap; gap: 6px; }}
    #fig-{name} .panel {{ font-size: 13.5px; }}
    #fig-{name} .panel table {{ border-collapse: collapse; width: 100%; margin-top: 6px; }}
    #fig-{name} .panel td, #fig-{name} .panel th {{ border-bottom: 1px solid var(--rule); padding: 3px 6px; text-align: left; }}
    #fig-{name} polygon {{ transition: opacity 0.3s ease; }}
  </style>
  <script>
  (function () {{
    var D = {data};
    var root = document.getElementById("fig-{name}"), B = window.Book, svg = root.querySelector("svg"), bar = root.querySelector(".opts"),
        panel = root.querySelector(".panel"), btns = [], polys = [];
    var cx = 330, cy = 235, R = 185, n = D.dims.length;
    function pt(i, v) {{ var a = -Math.PI / 2 + 2 * Math.PI * i / n, r = R * v / 5; return [cx + r * Math.cos(a), cy + r * Math.sin(a)]; }}
    for (var l = 1; l <= 5; l++) {{
      var ring = []; for (var i = 0; i < n; i++) ring.push(pt(i, l).join(","));
      svg.appendChild(B.svg("polygon", {{ points: ring.join(" "), fill: "none", stroke: "var(--rule)" }}));
      svg.appendChild(B.svg("text", {{ x: cx + 4, y: cy - R * l / 5 + 12, "font-size": 10, fill: "var(--muted)" }}, String(l)));
    }}
    D.dims.forEach(function (d, i) {{
      var e = pt(i, 5), t = pt(i, 5.75);
      svg.appendChild(B.svg("line", {{ x1: cx, y1: cy, x2: e[0], y2: e[1], stroke: "var(--rule)" }}));
      svg.appendChild(B.svg("text", {{ x: t[0], y: t[1] + 4, "text-anchor": t[0] < cx - 5 ? "end" : (t[0] > cx + 5 ? "start" : "middle"), "font-size": 12, fill: "var(--ink)" }}, d));
    }});
    D.series.forEach(function (s, k) {{
      var p = s[1].map(function (v, i) {{ return pt(i, v).join(","); }}).join(" ");
      var poly = B.svg("polygon", {{ points: p, fill: s[2], "fill-opacity": 0.18, stroke: s[2], "stroke-width": 2.2 }});
      svg.appendChild(poly); polys.push(poly);
      svg.appendChild(B.svg("rect", {{ x: 690, y: 60 + 26 * k, width: 16, height: 16, rx: 3, fill: s[2], opacity: 0.8 }}));
      svg.appendChild(B.svg("text", {{ x: 714, y: 73 + 26 * k, "font-size": 13, fill: "var(--ink)" }}, s[0]));
    }});
    svg.appendChild(B.svg("text", {{ x: 690, y: 40, "font-size": 12, fill: "var(--muted)" }}, "Levels: 1 " + D.levels[0] + " … 5 " + D.levels[4]));
    function show(k) {{
      btns.forEach(function (b, j) {{ b.setAttribute("aria-pressed", j === k ? "true" : "false"); }});
      polys.forEach(function (p, j) {{ p.style.opacity = (k === D.series.length || j === k) ? 1 : 0.08; }});
      var cols = k === D.series.length ? D.series : [D.series[k]];
      var h = "<table><tr><th>Dimension</th>" + cols.map(function (s) {{ return "<th>" + s[0] + "</th>"; }}).join("") + "</tr>";
      D.dims.forEach(function (d, i) {{
        h += "<tr><td>" + d + "</td>" + cols.map(function (s) {{ return "<td>" + s[1][i] + " " + D.levels[s[1][i] - 1] + "</td>"; }}).join("") + "</tr>";
      }});
      panel.innerHTML = h + "</table>";
    }}
    D.series.concat([["Compare"]]).forEach(function (s, k) {{
      var b = document.createElement("button"); b.type = "button"; b.className = "btn"; b.textContent = s[0];
      b.onclick = function () {{ show(k); }}; bar.appendChild(b); btns.push(b);
    }});
    show(D.series.length);
  }})();
  </script>
</figure>
"""
    (OUT / f"{name}.html").write_text(doc)


def ch61():
    cols = [("fin", "Final or published", "standards bodies' final labels"), ("drf", "Draft or in progress", "work in progress; dated revision"),
            ("law", "Law or rule in force", "binding on Enterprise One"), ("pend", "Pending", "agreed text or adopted, not yet applying")]
    I = lambda c, f, t, s, n="": dict(c=c, f=[f], t=t, s=s, n=n)  # noqa: E731
    items = [
        I("fin", "IETF", "OAuth 2.0 (RFC 6749); Security BCP (RFC 9700)", "Proposed Standard; BCP 240 (Jan 2025)", "Ch 13, 14"),
        I("fin", "IETF", "Browser-based apps (RFC 10017)", "BCP 212 (Aug 2026)", "Ch 46"),
        I("fin", "IETF", "RFC 10070 JWT client authentication updates", "Proposed Standard (Nov 2026)", "Ch 14, 34"),
        I("fin", "IETF", "SD-JWT (RFC 9901)", "Proposed Standard (Nov 2025)", "Ch 50"),
        I("fin", "IETF", "SCIM 2.0 (RFC 7643/7644); RFC 9865, 9944, 9967", "Proposed Standards (2015-2026)", "Ch 19"),
        I("fin", "IETF", "SET (RFC 8417), push/poll (8935/8936), subject IDs (9493)", "Proposed Standards", "Ch 40A"),
        I("fin", "IETF", "RFC 10024 hybrid ML-KEM; RFC 9964; RFC 10073", "Proposed Standards (2026)", "Ch 60A"),
        I("drf", "IETF", "OAuth 2.1", "WG draft -17 (31 Oct 2026)", "Ch 13"),
        I("drf", "IETF", "SD-JWT VC", "WG draft -27 (16 Nov 2026), IESG evaluation", "Ch 50"),
        I("drf", "IETF", "Token Status List; Identity Chaining", "In RFC Editor queue, no number", "Ch 15, 50"),
        I("drf", "IETF", "Transaction Tokens", "WG draft -11 (Jul 2026)", "Ch 30"),
        I("drf", "IETF", "ID-JAG", "WG draft -06 (31 Oct 2026)", "Ch 52A"),
        I("drf", "IETF", "SPICE: SD-CWT, OIDC-CWT, GLUE, VDC architecture", "WG drafts; sd-cwt in AD evaluation", "Ch 61, 63"),
        I("drf", "IETF", "WIMSE architecture and credentials", "WG drafts; architecture -09 (16 Nov 2026)", "Ch 29, 32"),
        I("fin", "OpenID", "OpenID Connect Core 1.0", "OpenID Final (errata set 2)", "Ch 16"),
        I("fin", "OpenID", "FAPI 2.0 Security Profile, Attacker Model; Message Signing", "OpenID Final (Feb 2025; Sep 2025)", "Ch 20"),
        I("fin", "OpenID", "OpenID Federation 1.1", "OpenID Final (2026)", "Ch 20"),
        I("fin", "OpenID", "OpenID4VCI, OpenID4VP, HAIP 1.0", "OpenID Final (2025)", "Ch 50"),
        I("fin", "OpenID", "SSF, CAEP, RISC 1.0", "OpenID Final (Aug 2025)", "Ch 40A"),
        I("fin", "OpenID", "AuthZEN Authorization API 1.0", "OpenID Final (Jan 2026)", "Ch 26, 27"),
        I("drf", "OpenID", "IPSIE", "WG draft only; no Implementer's Draft", "Ch 4, 57"),
        I("fin", "W3C", "WebAuthn Level 3", "Recommendation (25 Aug 2026)", "Ch 8"),
        I("fin", "W3C", "VC Data Model 2.0; Bitstring Status List", "Recommendation (15 May 2025)", "Ch 50"),
        I("drf", "W3C", "WebAuthn Level 4", "Chartered; no First Public Working Draft", "Ch 8, 63"),
        I("drf", "W3C", "DID 1.1; DID Resolution", "CR Snapshot (Mar 2026); CR Draft (20 Nov 2026)", "Ch 49"),
        I("drf", "W3C", "Digital Credentials API", "Working Draft", "Ch 50"),
        I("fin", "FIDO", "CTAP 2.2; CTAP 2.3", "Proposed Standard (Jul 2025; Feb 2026)", "Ch 8"),
        I("fin", "FIDO", "Credential Exchange Format 1.0", "Proposed Standard (doc. 9 Mar 2026)", "Ch 8"),
        I("drf", "FIDO", "Credential Exchange Protocol", "Working Draft (Oct 2024)", "Ch 8, 63"),
        I("fin", "OASIS", "SAML 2.0; XACML 3.0", "OASIS Standard (2005; 2013)", "Ch 12, 26"),
        I("fin", "NIST", "SP 800-63-4 (base, A, B, C)", "NIST Final (31 Jul 2025)", "Ch 5, 11, 17"),
        I("fin", "NIST", "SP 800-207; SP 800-207A", "NIST Final (2020; 2023)", "Ch 38"),
        I("fin", "NIST", "Cybersecurity Framework 2.0", "NIST Final (26 Feb 2024)", "Ch 61, 62"),
        I("fin", "NIST", "SP 800-53 Rev. 5", "Release 5.2.0 (27 Aug 2025)", "Ch 61"),
        I("fin", "NIST", "FIPS 203, 204, 205; IR 8547", "NIST Final (2024; 27 Oct 2026)", "Ch 60A"),
        I("drf", "NIST", "FIPS 206 (FN-DSA)", "No initial public draft found (24 Nov 2026)", "Ch 60A"),
        I("fin", "ISO/IEC", "ISO/IEC 27001:2022; 27002:2022", "Published", "Ch 61"),
        I("fin", "ISO/IEC", "ISO/IEC 24760-1 edition 3", "Published (Sep 2025)", "Ch 2"),
        I("drf", "ISO/IEC", "ISO/IEC 29115 revision", "DIS registered (5 Nov 2026); 2013 edition current", "Ch 5, 61"),
        I("fin", "Kantara, CNCF, OWASP", "Kantara SAC for 63A-4, 63B-4, base", "Published (Mar, Jul 2026); 63C-4 in development", "Ch 61"),
        I("fin", "Kantara, CNCF, OWASP", "SPIFFE/SPIRE; OPA", "CNCF Graduated", "Ch 26, 32"),
        I("fin", "Kantara, CNCF, OWASP", "OWASP ASVS 5.0.0; API Top 10 2023; NHI Top 10 2025", "Project releases", "all"),
        I("law", "EU law", "DORA with RTS 2024/1774 and 2025/301", "Applies from 17 Jan 2025", "Ch 55, 60"),
        I("law", "EU law", "NIS2 (Directive 2022/2555)", "National measures from 18 Oct 2024", "Ch 55"),
        I("law", "EU law", "PSD2 SCA (Delegated Regulation 2018/389)", "In force", "Ch 7, 20"),
        I("law", "EU law", "eIDAS 2.0 (Regulation 2024/1183)", "In force; wallets end 2026; acceptance Dec 2027", "Ch 11, 50"),
        I("law", "EU law", "GDPR (Regulation 2016/679)", "Applies since 2018", "Ch 51"),
        I("pend", "EU law", "PSD3 and PSR", "Agreed text 23 Apr 2026; Council first-reading position 29 Oct 2026; Parliament second reading and OJ publication pending", "Ch 61"),
        I("pend", "EU law", "AMLR (Regulation 2024/1624)", "Applies from 10 Jul 2027", "Ch 11"),
        I("law", "Card and audit", "PCI DSS v4.0.1", "Current (11 Jun 2024); next iteration in development", "Ch 41-43, 55"),
        I("law", "Card and audit", "SOC 2 (AICPA TSC)", "Attestation framework", "Ch 42, 55"),
        I("law", "Card and audit", "Sarbanes-Oxley Section 404", "US law", "Ch 42"),
        I("law", "India and US", "RBI digital payment authentication directions 2025", "Compliance from 1 Apr 2026", "Ch 61"),
        I("pend", "India and US", "DPDP Act 2023 with DPDP Rules 2025", "Substantive obligations from 13 May 2027", "Ch 61"),
        I("law", "India and US", "US CIP (31 CFR 1020.220); RBI KYC Directions 2025", "In force (KYC Directions issued 28 Nov 2025)", "Ch 11"),
    ]
    facets = ["IETF", "OpenID", "W3C", "FIDO", "OASIS", "NIST", "ISO/IEC", "Kantara, CNCF, OWASP", "EU law", "Card and audit", "India and US"]
    board("ch61-standards", "61.1", "The identity standards map: status as of 24 November 2026",
          "A status board of the identity standards and regulations Enterprise One depends on, in four columns: final or published "
          "standards, drafts in progress, law in force, and law pending. Each entry gives the issuing body's status label and date. "
          "Filter by body.", cols, items, facets, facet_label="Filter by body", noun="entries")

    rows = ["Strong workforce and admin authentication (AP-03, AF-01, AF-07)", "Customer SCA and transaction binding (AF-05, AZ-11)",
            "Joiner, mover, leaver, timely revocation (LF-01..03, AZ-12)", "Least privilege and access reviews (AZ-04, C-11)",
            "Privileged access (AF-07, AZ-08, C-13)", "Machine and application accounts (AP-04)", "Logging and monitoring (AP-08, C-38, C-29)",
            "Incident reporting and recovery (C-29, Ch 56)", "Personal data in identity systems", "Wallet-based identification (AF-18, C-36)"]
    N = (B, "not mapped")
    opts = [
        ("PCI DSS v4.0.1", [(G, "8.4.1, 8.4.2"), N, (G, "8.2.4, 8.2.5, 8.2.6"), (G, "7.2.2, 7.2.4"), (G, "8.4.1; 10.2.1.2"), (G, "8.6.1-8.6.3; 7.2.5.1"),
                            (G, "Requirement 10"), (P, "10.7.2"), N, N]),
        ("DORA + RTS", [(G, "Art 9(4)(d); RTS Art 21"), N, (G, "RTS Art 21"), (G, "RTS Art 21"), (G, "RTS Art 21"), (P, "RTS Art 21: no unjustified generic accounts"),
                        (G, "Art 10(1)"), (G, "Art 19; RTS 2025/301"), N, N]),
        ("NIS2", [(G, "Art 21(2)(j)"), N, (P, "Art 21(2)(i)"), (P, "Art 21(2)(i)"), (P, "Art 21(2)(i)"), (P, "Art 21(2)(i)"), (P, "Art 21 measures"),
                  (G, "Art 23(4)"), N, N]),
        ("PSD2 / PSR", [N, (G, "RTS 2018/389; PSR when it applies"), N, N, N, N, N, N, N, N]),
        ("eIDAS 2.0", [N, N, N, N, N, N, N, N, N, (G, "Accept wallets by Dec 2027")]),
        ("GDPR", [N, N, N, N, N, N, (P, "Logs are personal data"), (P, "Breach notification"), (G, "Art 5(1)(c); Art 9(1)"), (P, "Art 5(1)(c)")]),
        ("SOC 2", [(P, "CC6.1"), N, (G, "CC6.2"), (G, "CC6.3"), (P, "CC6.3"), (P, "CC6.1"), (G, "CC7.2"), (P, "CC7.3"), N, N]),
        ("SOX 404", [N, N, (P, "ICFR access evidence"), (P, "ICFR access evidence"), (P, "ICFR access evidence"), N, (P, "Change and access records"), N, N, N]),
    ]
    cards("ch61-mapping", "61.2", "Requirement themes mapped onto Enterprise One's controls, by framework",
          "Ten requirement themes, each pointing at one Enterprise One control, against eight frameworks. Each card names the clause "
          "where the framework states the requirement, marks it as a direct requirement or a supporting one, or says that the framework "
          "is not mapped to that theme here.", rows, opts, group_label="Framework",
          tags={"good": "direct requirement", "part": "supporting", "bad": "not mapped"}, summary=["direct", "supporting", "not mapped"])
    f = OUT / "ch61-mapping.html"
    t = f.read_text()
    t = t.replace("#fig-ch61-mapping .bad { border-color: var(--warn); background: var(--warn-soft); }",
                  "#fig-ch61-mapping .bad { border-color: var(--rule); background: var(--paper); color: var(--muted); }")
    t = t.replace('bad: "var(--warn)"', 'bad: "var(--rule)"')
    f.write_text(t)


def ch62():
    dims = ["D1 Authentication", "D2 Federation", "D3 Authorization", "D4 Lifecycle", "D5 Privileged", "D6 Machine",
            "D7 Agents", "D8 Detection", "D9 Operations", "D10 Governance"]
    radar("ch62-radar", "62.1", "Enterprise One against the book's identity architecture maturity model: November 2026 and target end-2028",
          "A radar chart of ten maturity dimensions from the book's own model, levels 1 to 5. Enterprise One's November 2026 "
          "self-assessment is level 3 in eight dimensions and level 2 in agent identity and architecture governance; the end-2028 "
          "target is level 4 in nine dimensions and level 3 for agent identity.",
          dims, [("November 2026", [3, 3, 3, 3, 3, 3, 2, 3, 3, 2], "var(--warn)"),
                 ("Target end-2028", [4, 4, 4, 4, 4, 4, 3, 4, 4, 4], "var(--accent)")],
          ["Ad hoc", "Managed", "Defined", "Measured", "Optimising"])


def ch63():
    cols = [("std", "Standardised", "final standard, stable release or law in force"), ("drf", "Drafted", "drafts, pending law, chartered work"),
            ("spec", "Speculative", "forecast: the author's opinion")]
    I = lambda c, f, t, s="", n="": dict(c=c, f=[f], t=t, s=s, n=n)  # noqa: E731
    items = [
        I("std", "Passkeys", "WebAuthn Level 3", "W3C Recommendation, 25 Aug 2026"),
        I("std", "Passkeys", "CTAP 2.2, 2.3; CXF 1.0", "FIDO Proposed Standards"),
        I("std", "Passkeys", "SP 800-63B-4: syncable at AAL2, not AAL3", "NIST Final"),
        I("drf", "Passkeys", "Credential Exchange Protocol", "FIDO Working Draft"),
        I("drf", "Passkeys", "WebAuthn Level 4", "Chartered; no FPWD"),
        I("spec", "Passkeys", "Default first sign-in at most large consumer services by 2030", "", "Changes if: platforms drop password fallback by default"),
        I("std", "Recovery", "SP 800-63B-4 recovery rules; FIDO recovery guidance", "NIST Final; FIDO white paper, Sep 2025"),
        I("spec", "Recovery", "Most takeovers via recovery and help desk", "", "Changes if: session theft overtakes recovery abuse"),
        I("std", "Proofing", "CEN/TS 18099; ETSI TS 119 461; SP 800-63A-4", "Published"),
        I("drf", "Proofing", "FIDO biometric requirements v5.0", "Review draft, Sep 2026"),
        I("spec", "Proofing", "Image-only proofing insufficient for high value", "", "Changes if: independent tests show detectors keep pace"),
        I("std", "Wallets", "VCDM 2.0; SD-JWT (RFC 9901); OpenID4VCI/VP; HAIP", "W3C Rec; RFC; OpenID Final"),
        I("std", "Wallets", "eIDAS 2.0 deadlines", "Wallets end 2026; acceptance Dec 2027"),
        I("drf", "Wallets", "SD-JWT VC; Token Status List; DC API; DID 1.1; SPICE", "IESG eval.; RFC Editor queue; WD; CR; WG drafts"),
        I("spec", "Wallets", "EU acceptance near-universal by 2028; usage lags", "", "Changes if: majority usage in year one"),
        I("std", "Agents", "RFC 8693; RFC 9728", "Proposed Standards"),
        I("std", "Agents", "MCP 2026-07-28; A2A 1.0", "Stable project releases, not standards-body specifications"),
        I("drf", "Agents", "ID-JAG -06; Transaction Tokens -11", "IETF WG drafts"),
        I("drf", "Agents", "NCCoE agent identity concept paper; SCIM agent drafts", "Concept paper; individual drafts"),
        I("spec", "Agents", "Convergence on exchange + gateway; intent binding is the gap", "", "Changes if: ID-JAG RFC and intent binding adopted"),
        I("std", "Workloads", "SPIFFE; Kubernetes pod certificates", "CNCF Graduated project; Kubernetes feature, GA in 1.37"),
        I("drf", "Workloads", "WIMSE architecture -09 and credential drafts; WIT-SVID", "WG drafts; incubating"),
        I("spec", "Workloads", "WIMSE for cross-boundary use; SVIDs stay in-cluster", "", "Changes if: WIMSE RFC with two meshes"),
        I("std", "Continuous authorization", "SSF, CAEP, RISC; RFC 9967", "OpenID Final; Proposed Standard"),
        I("drf", "Continuous authorization", "IPSIE", "WG drafts only"),
        I("spec", "Continuous authorization", "Contract-driven SaaS adoption", "", "Changes if: IPSIE Implementer's Draft with certification"),
        I("std", "Externalised authorization", "AuthZEN Authorization API 1.0", "OpenID Final, Jan 2026"),
        I("spec", "Externalised authorization", "AuthZEN as default PEP-PDP interface", "", "Changes if: gateways ship it by default (or fragment)"),
        I("std", "Post-quantum", "FIPS 203-205; IR 8547; RFC 10024, 9964, 10073; EO 14412 dates", "Final"),
        I("drf", "Post-quantum", "ML-DSA in TLS; FIPS 206", "WG draft; no draft found"),
        I("spec", "Post-quantum", "Hybrid KEM default before 2030; token signatures lag", "", "Changes if: cryptanalytic progress or ML-DSA weakness"),
        I("std", "Federation", "OpenID Federation 1.1; FAPI 2.0; RFC 9700, 10017", "Final"),
        I("drf", "Federation", "OAuth 2.1 -17; Identity Chaining", "WG draft; RFC Editor queue"),
        I("spec", "Federation", "Trust frameworks where a central authority exists", "", "Changes if: a payment scheme adopts OpenID Federation"),
        I("std", "Privacy", "SD-JWT; mdoc; pairwise identifiers", "Final"),
        I("drf", "Privacy", "BBS signatures (draft-irtf-cfrg-bbs-signatures-12)", "IRTF CFRG research-group draft, Sep 2026"),
        I("spec", "Privacy", "Unlinkability driven by regulation and wallets", "", "Changes if: unlinkable credentials in a major wallet's defaults"),
    ]
    facets = ["Passkeys", "Recovery", "Proofing", "Wallets", "Agents", "Workloads", "Continuous authorization", "Externalised authorization",
              "Post-quantum", "Federation", "Privacy"]
    board("ch63-horizon", "63.1", "The horizon board: what is standardised, drafted or speculative, by topic (November 2026)",
          "A board in three columns — standardised, drafted, speculative — for eleven identity topics. Standardised and drafted entries "
          "give a dated status; speculative entries are the author's forecasts, each with the evidence that would change it. Filter by topic.",
          cols, items, facets, facet_label="Filter by topic", noun="entries")

    cols2 = [("att", "Attacker", "stolen phone"), ("c03", "C-03", "customer IdP"), ("c05", "C-05", "risk engine"),
             ("prf", "Proofing, C-36", "wallet, document"), ("det", "C-38, C-29, C-30", "records, signals"), ("ana", "Ana", "customer")]
    detected = [
        dict(f="att", t="c03", l="recovery request: device lost", k="1 Trigger", d="High-value account; C-03 starts LF-05 and asks C-05 for risk."),
        dict(f="c03", t="c05", l="risk: new device, new network, breach notice", k="2 Risk", d="High risk: only re-proofing routes are offered."),
        dict(f="att", t="prf", l="wallet route: no holder key, abandoned", k="3 Wallet", m="OpenID4VP request (AF-18) needs the holder's device-bound key"),
        dict(f="att", t="prf", l="forged document + injected synthetic video", k="4 Inject", warn=True,
             d="Attack point: a virtual camera injects synthetic media into the capture pipeline."),
        dict(f="prf", t="c03", l="injection flagged; no chip; template fails", k="5 Detect", d="Detection tested to CEN/TS 18099; recovery denied."),
        dict(f="c03", t="det", l="records, case, RISC recovery-activated", k="6 Signal"),
        dict(f="c03", t="ana", l="notification: recovery attempted and refused", k="7 Notify"),
        dict(f="ana", t="prf", l="re-proofs with wallet; two new passkeys", k="8 Final", d="The attacker gained nothing; every step is on record."),
    ]
    missed = [
        dict(f="att", t="c03", l="recovery request: device lost", k="1 Trigger"),
        dict(f="att", t="prf", l="injected video passes an untested detector", k="2 Miss", warn=True,
             d="Attack point: detector ageing (Chapter 11). Recovery succeeds and the attacker enrols a passkey."),
        dict(f="c03", t="c03", l="cooling-off: no new payees", k="3 Cooling-off"),
        dict(f="att", t="c03", l="first payment: step-up (AF-05) + recovery-aware risk", k="4 Step-up"),
        dict(f="det", t="det", l="C-29 correlates recovery + new payee attempt", k="5 Correlate"),
        dict(f="c03", t="ana", l="notifications on every channel", k="6 Notify"),
        dict(f="ana", t="c03", l="Ana calls; recovery reversed; sessions and passkey revoked (AZ-12)", k="7 Reverse",
             d="Post-incident: the tool joins the detector test set; the fallback route's risk threshold is lowered."),
    ]
    for st in detected + missed:
        st.setdefault("d", ""); st.setdefault("m", "")
    stepper("ch63-recovery", "63.2", "A deepfake-assisted recovery attempt: injection detected, and detector missed",
            "Six columns: attacker, customer IdP C-03, risk engine C-05, proofing and the wallet verifier C-36, telemetry and signals, "
            "and the customer. The first flow shows the wallet route failing and injected media being detected. The second shows a "
            "detector that misses, and the controls after recovery that limit the loss.",
            cols2, [("Injection detected", detected), ("Detector misses", missed)], play_label="Play the attempt")


def ch64():
    cols = [("pop", "Principal", "user, app, agent"), ("acc", "Access", "IdPs, AS, exchange"), ("enf", "Enforcement", "PEPs and RPs"),
            ("az", "Authorization", "C-14 C-15 C-16"), ("wl", "Workloads", "SPIRE, AWS, KMS"), ("gov", "Governance", "IGA, SIEM, SSF")]
    S = lambda f, t, l, k, d="", m="", w=False: dict(f=f, t=t, l=l, k=k, d=d, m=m, warn=w)  # noqa: E731
    fs = [
        ("FS-01", [S("gov", "gov", "C-12 hire; C-11 birthright", "1 Hire", "Owner walkthrough: Section 19.5.3 (extended in 41.5.1).", "HR event to IGA"),
                   S("gov", "acc", "C-11 creates C-01 account, sign-in blocked", "2 Account"),
                   S("acc", "gov", "C-01: SCIM POST /Users to SaaS (C-37 for internal apps)", "3 Provision", m="SCIM POST /Users"),
                   S("pop", "acc", "IAL2 proofing on site; passkey at C-08", "4 Enrol"),
                   S("pop", "enf", "first sign-in through C-19 via C-01", "5 Sign-in"),
                   S("enf", "gov", "records to C-38 and C-29", "6 Records"),
                   S("pop", "pop", "day-one workaround", "Failure", "Failure branch walked in Section 19.5.3: a shared credential to start work.", w=True)]),
        ("FS-02", [S("pop", "acc", "site redirects to C-03", "1 Start", "Owner walkthrough: Section 8.5.3 (extended in 16.5.3).", "OIDC authorization request"),
                   S("acc", "pop", "WebAuthn options with challenge", "2 Options"),
                   S("pop", "pop", "browser enforces RP ID; UV and signature", "3 Ceremony"),
                   S("pop", "acc", "assertion to C-08: signature, counter, flags", "4 Verify", m="credential ID, clientDataJSON, authenticatorData, signature"),
                   S("acc", "acc", "C-05 scores; AAL2 session", "5 Assurance"),
                   S("acc", "enf", "code, then tokens to the site", "6 Tokens"),
                   S("acc", "gov", "authentication event to C-38", "7 Records"),
                   S("pop", "pop", "phishing page: origin mismatch", "Failure", "Failure branches in Section 8.5.3: phishing page; platform-account takeover.", w=True)]),
        ("FS-03", [S("gov", "acc", "C-11 grants entitlement; C-01 SCIM to SaaS", "1 Provision", "Owner walkthrough: Section 17.5.3 (extended in 48.5.3)."),
                   S("pop", "acc", "SaaS home-realm discovery to C-01", "2 Discover"),
                   S("acc", "acc", "registration, conditional access, passkey", "3 Authenticate"),
                   S("acc", "enf", "signed SAML assertion to the SaaS", "4 Assert", m="audience = SaaS entity ID; recipient = ACS URL"),
                   S("enf", "gov", "SaaS audit log to C-38", "5 Records"),
                   S("gov", "acc", "leaver: entitlement removed", "6 Leave"),
                   S("pop", "enf", "side door: local password at the SaaS", "Failure", "Failure branch in Section 17.5.3: side doors federation does not close.", w=True)]),
        ("FS-04", [S("pop", "pop", "app key generated in the keystore", "1 Key", "Owner walkthrough: Section 14.5.3 (extended in 45 and 46.5.4)."),
                   S("pop", "acc", "PAR to C-03; system browser", "2 PAR"),
                   S("acc", "pop", "code to the claimed HTTPS link", "3 Code"),
                   S("pop", "acc", "token request with DPoP proof", "4 Token", m="DPoP-bound access token"),
                   S("pop", "enf", "POST /payments with proof to C-18 (AZ-01)", "5 Call"),
                   S("enf", "az", "service introspects; asks C-15 (AZ-02)", "6 Decide"),
                   S("az", "gov", "records to C-38", "7 Records"),
                   S("pop", "enf", "stolen token without the key", "Failure", "Failure branches in Section 14.5.3: stolen token (proof fails); on-device malware.", w=True)]),
        ("FS-05", [S("wl", "wl", "node and workload attestation; SVID", "1 Identity", "Owner walkthrough: Section 30.5.3 (extended in 31, 32, 36).", "X.509-SVID (AF-09)"),
                   S("pop", "enf", "user call admitted at C-18 (AZ-01)", "2 Admit"),
                   S("enf", "acc", "C-18 to C-17: Txn-Token request", "3 Txn-Token", m="RFC 8693 exchange; Txn-Token"),
                   S("enf", "enf", "mTLS hop with SVIDs; mesh policy (AZ-06)", "4 Hop 1"),
                   S("enf", "az", "service verifies Txn-Token; asks C-15", "5 Decide"),
                   S("enf", "enf", "second hop to ledger, same Txn-Token", "6 Hop 2"),
                   S("enf", "gov", "peer SPIFFE IDs and txn to C-38", "7 Records"),
                   S("enf", "enf", "compromised service, valid identity", "Failure", "Failure branch walked in Section 30.5.3.", w=True)]),
        ("FS-06", [S("gov", "wl", "catalogue to IaC: role and association", "1 Provision", "Owner walkthrough: Section 33.5.3 (extended in 58.5.2, 59.5.2)."),
                   S("wl", "wl", "pod starts with a projected token", "2 Pod"),
                   S("wl", "wl", "AssumeRoleForPodIdentity: STS session", "3 Exchange", m="session tags attached"),
                   S("wl", "wl", "signed S3 call; IAM and KMS (AZ-07)", "4 Call"),
                   S("wl", "gov", "CloudTrail to C-38 and C-29", "5 Records"),
                   S("wl", "wl", "session expires; refreshed", "6 Expiry"),
                   S("wl", "wl", "another workload on the same node", "Failure", "Failure branch walked in Section 33.5.3.", w=True)]),
        ("FS-07", [S("pop", "enf", "bound token; C-18 coarse admission", "1 Admit", "Owner walkthrough: Section 27.5.3 (extended in 26.5.3, 45)."),
                   S("enf", "az", "AuthZEN request to C-15", "2 Ask", m="subject, action, resource, context"),
                   S("az", "az", "PEP authenticated; request validated", "3 Check"),
                   S("az", "az", "enrichment from systems of record", "4 Enrich"),
                   S("az", "az", "Cedar evaluates; OPA shadow", "5 Evaluate"),
                   S("az", "gov", "decision record to C-38", "6 Record"),
                   S("az", "enf", "decision; the PEP enforces", "7 Enforce"),
                   S("enf", "az", "PDP unreachable", "Failure", "Failure branches in Section 27.5.3: PDP unreachable (fail closed for writes); a non-decision.", w=True)]),
        ("FS-08", [S("gov", "gov", "C-12 termination; C-11 leaver workflow", "1 Trigger", "Owner walkthrough: Section 19.5.4 (extended in 41.5.1, 40A.5.3)."),
                   S("gov", "acc", "C-11 disables C-01 and C-02", "2 Disable"),
                   S("acc", "gov", "sessions revoked; CAEP and RISC via C-30", "3 Revoke", m="CAEP session-revoked; RISC account-disabled"),
                   S("gov", "enf", "receivers end sessions", "4 Receivers"),
                   S("acc", "gov", "SCIM active: false everywhere", "5 Deprovision"),
                   S("gov", "wl", "device certificate revoked; grants revoked", "6 Credentials"),
                   S("gov", "gov", "reconciliation and evidence", "7 Reconcile"),
                   S("gov", "enf", "the application nobody connected", "Failure", "Failure branch walked in Section 19.5.4.", w=True)]),
        ("FS-09", [S("pop", "acc", "passkey sign-in; DPoP-bound token family", "1 Issue", "Owner walkthrough: Section 10.5.3 (extended in 53, 56)."),
                   S("pop", "acc", "normal rotation with proof", "2 Rotate"),
                   S("pop", "acc", "malware sends RT off-device: refused", "3 Theft", w=True),
                   S("pop", "enf", "malware uses the key on the device", "4 On-device", w=True),
                   S("pop", "acc", "legitimate app presents the used RT", "5 Reuse", "Reuse detected: the whole family is revoked."),
                   S("acc", "gov", "family revoked; CAEP via C-30", "6 Propagate"),
                   S("gov", "gov", "C-29 correlates and responds", "7 Respond"),
                   S("pop", "pop", "dormant victim", "Failure", "Failure branch walked in Section 10.5.3.", w=True)]),
        ("FS-10", [S("wl", "pop", "agent SVID from C-22", "1 Agent ID", "Owner walkthrough: Section 28.5.3 (extended in 52.5.3, 52A.5.3)."),
                   S("pop", "acc", "user approves RAR details with step-up", "2 Approve"),
                   S("pop", "acc", "exchange at C-17: sub user, act agent", "3 Exchange", m="sub = user; act.sub = agent; minutes"),
                   S("pop", "enf", "tool call through C-34 (AZ-09)", "4 Tool"),
                   S("enf", "az", "C-15 decides; payments AZ-11 at C-18", "5 Decide"),
                   S("enf", "gov", "records to C-38", "6 Records"),
                   S("pop", "enf", "prompt injection", "Failure", "Failure branches in Section 28.5.3: prompt injection (refused); withdrawing the delegation.", w=True)]),
    ]
    stepper("ch64-explorer", "64.1", "The blueprint explorer: the ten flagship scenarios traced across the final architecture",
            "Six capability layers of the final architecture: principals, access, enforcement, authorization, workload identity and "
            "custody, governance and detection. Choose one of the ten flagship scenarios to trace it hop by hop, with the artefact that "
            "crosses at each step and the failure branch walked in its owner chapter.",
            cols, fs, play_label="Trace the scenario")

    cols2 = [("p0", "Phase 0", "Q1 2027: record and govern"), ("p1", "Phase 1", "2027: workforce closure"), ("p2", "Phase 2", "2027: customers, regulation"),
             ("p3", "Phase 3", "2027-28: machines, authorization"), ("p4", "Phase 4", "2028: agents at scale"), ("p5", "Phase 5", "2028-35: cryptographic transition")]
    I = lambda c, f, t, n="": dict(c=c, f=f, t=t, s="", n=n)  # noqa: E731
    items = [
        I("p0", ["D10 Governance"], "Write the 15 Planned ADRs", "Exit: decision debt 0"),
        I("p0", ["D10 Governance", "D4 Lifecycle"], "Debt register; ownership rules; KPI baselines", "Exit: every KPI owned, with counter-metric"),
        I("p1", ["D1 Authentication", "D2 Federation"], "Halden migration to C-01 and defederation", "Exit: phishing-resistant workforce sign-ins at least 99%"),
        I("p1", ["D2 Federation"], "Kerberos-only apps retired; SAML-to-OIDC waves", "R-05"),
        I("p1", ["D5 Privileged"], "Standing privilege to zero except break-glass", "Exit: standing privileged accounts 0"),
        I("p2", ["D1 Authentication", "D2 Federation"], "EUDI wallet verifier in production by Dec 2027", "R-02"),
        I("p2", ["D1 Authentication"], "Recovery hardening; injection-tested proofing", "Exit: recovery fraud within target"),
        I("p2", ["D3 Authorization"], "PSR readiness behind configuration", "Activate on the application date"),
        I("p2", ["D6 Machine"], "Hybrid key agreement at the edge (ADR-020 wave 1)", "R-03"),
        I("p3", ["D6 Machine"], "Replace remaining static workload secrets", "Exit: long-lived workload secrets 0 where an alternative exists"),
        I("p3", ["D3 Authorization"], "PDP coverage for internal applications", "R-09"),
        I("p3", ["D8 Detection"], "Detections for all 14 CD-9 entry points", "Exit: 14 of 14"),
        I("p3", ["D6 Machine"], "Mesh and internal mTLS hybrid-required (completing wave 1)", "ADR-020"),
        I("p4", ["D7 Agents"], "Agent gateway for every internal tool", "R-10"),
        I("p4", ["D7 Agents", "D4 Lifecycle"], "Agent governance to level 3; ID-JAG per indicators", "Exit: all delegations bounded; D7 level 3"),
        I("p4", ["D8 Detection"], "SSF receivers required of agent-facing vendors", "Section 64.5.2"),
        I("p5", ["D6 Machine", "D9 Operations"], "Parallel post-quantum trust anchors (ADR-020 wave 2)", "R-04"),
        I("p5", ["D2 Federation", "D9 Operations"], "Token signing migration as relying parties allow (wave 3)", "Exit: no quantum-vulnerable trust anchor after 2035"),
    ]
    facets = ["D1 Authentication", "D2 Federation", "D3 Authorization", "D4 Lifecycle", "D5 Privileged", "D6 Machine", "D7 Agents",
              "D8 Detection", "D9 Operations", "D10 Governance"]
    board("ch64-roadmap", "64.2", "The implementation roadmap by phase and maturity dimension",
          "A board with six roadmap phases from Q1 2027 to 2035. Each entry is a work item with its exit criterion or the risk it "
          "reduces, tagged with the maturity dimensions of Table 62.4 it moves. Filter by dimension.",
          cols2, items, facets, facet_label="Filter by dimension", noun="work items")


if __name__ == "__main__":
    for name in sys.argv[1:] or [n for n in dir() if n.startswith("ch")]:
        globals()[name]()
