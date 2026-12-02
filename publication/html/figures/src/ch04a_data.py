"""Single source for Chapter 4A's interactive figures and their static fallback tables.

  Interactive Figure 4A.1  ch04a-goals.html      security goals and the primitives that provide them
  Interactive Figure 4A.3  ch04a-lifecycle.html  key states for an IdP signing key (SP 800-57 Part 1 state names)
  Interactive Figure 4A.5  ch04a-sizes.html      measured key, signature and ciphertext sizes (from Lab 37)

Figure 4A.5 reads labs/lab-37-crypto-workbench/expected/sizes.json, written by `make sizes` in Lab 37,
so the figure shows what the library actually produced.
Run: python3 publication/html/figures/src/ch04a_data.py > /tmp/ch04a_static.md
"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))

GOALS = [
    ("conf", "Confidentiality", "Only intended parties can read the data"),
    ("integ", "Integrity", "Any change to the data is detected"),
    ("auth-sym", "Authenticity between parties sharing a key", "The data came from a holder of the shared key"),
    ("auth-pub", "Authenticity verifiable by anyone", "The data was signed by the holder of a private key; third parties can check"),
    ("keyest", "Key establishment", "Two parties obtain a shared secret over a public channel"),
    ("unpred", "Unpredictability", "Values an attacker cannot guess: keys, nonces, tokens"),
]

# id, name, examples, provides (goal ids), does-not, identity uses at Enterprise One,
# Lab 37 experiments ("failure" = demonstrates a misuse failing; "practice" = shows correct use only), chapters,
# qualifier shown with "Provides" (empty if none)
PRIMS = [
    ("rbg", "Random bit generator", "OS cryptographically secure generator (CSPRNG); SP 800-90A/B/C constructions", ["unpred"],
     "Gives no protection by itself; a predictable generator undermines every key, nonce and token derived from it",
     "Session identifiers, authorization codes, PKCE verifiers, reset tokens, nonces, key generation", "E04 (failure)", "6, 10, 13", ""),
    ("hash", "Hash function", "SHA-256, SHA-384, SHA3-256", ["integ"],
     "No key, so no authenticity: anyone who changes the data can recompute the digest. H(secret ‖ message) is not a MAC (SHA-256 and SHA-512 allow length extension; use HMAC or KMAC regardless)",
     "PKCE S256 challenge, certificate and JWK thumbprints, `at_hash` inside a signed ID token, audit-log chaining",
     "E02 (failure); E01 (practice)", "12A, 13, 55",
     "only when the digest itself is protected — signed, MACed or obtained over an authenticated channel"),
    ("mac", "Message authentication code", "HMAC-SHA-256, KMAC (SHA-3-based)", ["integ", "auth-sym"],
     "Cannot convince a third party: every key holder could have produced the tag. No confidentiality",
     "Signed session cookies, HS256 tokens inside one service, webhook signatures, TOTP (HMAC-based)",
     "E02 (HMAC resists the extension); E03, J06 (practice: constant-time API, timing not measured)", "7, 10, 12A", ""),
    ("aead", "Authenticated encryption (AEAD)", "AES-GCM, ChaCha20-Poly1305", ["conf", "integ", "auth-sym"],
     "Fails badly if a nonce repeats under one key; does not hide message length; key holders can forge",
     "Encrypted cookies and refresh tokens, JWE content encryption, TLS record protection, secrets at rest",
     "E06, E14 (failure); E05, J05 (practice)", "10, 12A, 35", ""),
    ("kdf", "Key derivation function", "HKDF; password-based: Argon2id, PBKDF2", ["unpred"],
     "Cannot add entropy: a weak input stays weak (password KDFs only slow guessing down)",
     "Per-purpose keys from one secret, TLS key schedule, password storage (Chapter 6)", "E07 (practice)", "6, 31",
     "derived keys are as unpredictable as the input secret"),
    ("sig", "Digital signature", "ECDSA, EdDSA, RSA-PSS, ML-DSA", ["integ", "auth-pub"],
     "Does not prove freshness, audience, intent or who presents the signed data; no confidentiality",
     "ID tokens and JWT access tokens, SAML assertions, WebAuthn assertions, certificates, code and policy-bundle signing",
     "E08, E09, E10, E13, J04 (failure); E12, J01–J03 (practice)", "8, 12, 12A, 31", ""),
    ("ka", "Key agreement and key encapsulation", "ECDH, X25519, ML-KEM, DHKEM", ["keyest"],
     "Does not authenticate the peer by itself: combine with signatures or certificates, or a man in the middle agrees keys with both sides",
     "TLS 1.3 handshakes (hybrid X25519MLKEM768 in RFC 10024), JWE key agreement, hybrid public-key encryption (HPKE)",
     "E15 (failure); E11, J07, J08 (practice)", "31, 60A", ""),
]

# Key states named as in NIST SP 800-57 Part 1; actions are Enterprise One's practice for the signing key of a
# self-operated issuer such as the customer IdP (C-03). Vendor-operated issuers (C-01) rotate their own keys.
STATES = [
    ("Pre-activation", "Generated (by the issuer's key provider, or inside C-26 where the product supports external custody); not yet used to sign.",
     "Publish the public key in the JWKS before first use, so relying parties' caches already hold it. Keep one such standby key published at all times.", "pre"),
    ("Active", "Signs new ID tokens and access tokens; its kid appears in token headers.",
     "One active signing key per algorithm per issuer; rotate on a schedule, not only after incidents.", "act"),
    ("Deactivated", "No longer signs. Its public key stays in the JWKS so tokens it signed still verify.",
     "Where the product supports it, destroy the private key now — verification needs only the public key (Keycloak keeps a passive key pair until the key is deleted, so for C-03 deletion follows promptly after the last token expires). Keep publishing the public key for the longest token lifetime plus the relying parties' JWKS cache time.", "deact"),
    ("Destroyed", "The private key has ceased to exist; once the last token it signed has expired, the public key leaves the JWKS.",
     "Record destruction in the key inventory; key-use logs are kept for audit.", "dest"),
    ("Suspended", "Temporarily not used (for example during an investigation) and may be reactivated.",
     "Rare for signing keys; usually treated as compromised instead if misuse is suspected.", "susp"),
    ("Compromised", "The private key may be known to an attacker. Every token it signed — and any it is still used to forge — is suspect.",
     "Remove from the JWKS and metadata at once; activate the pre-published standby key; flush caches of Enterprise One-operated relying parties; notify external relying parties out of band (SAML service providers need manual certificate replacement); revoke sessions and refresh tokens. The exposure window is the slowest external cache (Chapter 56).", "comp"),
]


def load_sizes():
    with open(os.path.join(ROOT, "labs", "lab-37-crypto-workbench", "expected", "sizes.json")) as f:
        return json.load(f)


def goals_html():
    data = json.dumps({"goals": GOALS, "prims": PRIMS}, ensure_ascii=False)
    return """<figure class="ifig" id="fig-ch04a-goals" aria-labelledby="fig-ch04a-goals-t">
  <div class="ifig-head">
    <div><div class="ifig-badge">Interactive figure 4A.1</div><div class="ifig-title" id="fig-ch04a-goals-t">Security goals and the primitives that provide them — select a goal or a primitive</div></div>
  </div>
  <div class="ifig-body">
    <div class="cols"><div><h5>Security goals</h5><div class="list goal"></div></div><div><h5>Primitives</h5><div class="list prim"></div></div></div>
    <div class="panel" aria-live="polite"></div>
  </div>
  <style>
    #fig-ch04a-goals .cols { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
    #fig-ch04a-goals h5 { margin: 0 0 6px; font-size: 11px; letter-spacing: 0.08em; text-transform: uppercase; color: var(--muted); }
    #fig-ch04a-goals .list { display: flex; flex-direction: column; gap: 6px; }
    #fig-ch04a-goals .list button { font: inherit; font-size: 13px; text-align: left; border: 1px solid var(--rule); background: var(--paper); color: inherit;
      border-radius: 8px; padding: 6px 10px; cursor: pointer; transition: background 0.3s, border-color 0.3s, opacity 0.3s; }
    #fig-ch04a-goals .list button small { display: block; color: var(--muted); font-size: 11.5px; }
    #fig-ch04a-goals .list button.on { background: var(--accent-soft); border-color: var(--accent); }
    #fig-ch04a-goals .list button.sel { background: var(--accent); color: #fff; border-color: var(--accent); }
    #fig-ch04a-goals .list button.sel small { color: #fff; }
    #fig-ch04a-goals .list button.dim { opacity: 0.45; }
    #fig-ch04a-goals dl { display: grid; grid-template-columns: 9.5em 1fr; gap: 4px 12px; margin: 6px 0 0; font-size: 13.5px; }
    #fig-ch04a-goals dt { color: var(--muted); } #fig-ch04a-goals dd { margin: 0; }
    @media (max-width: 720px) { #fig-ch04a-goals .cols, #fig-ch04a-goals dl { grid-template-columns: 1fr; } }
  </style>
  <script>
  (function () {
    var root = document.getElementById("fig-ch04a-goals"), D = %DATA%;
    var gBox = root.querySelector(".goal"), pBox = root.querySelector(".prim"), panel = root.querySelector(".panel");
    var gName = {}; D.goals.forEach(function (g) { gName[g[0]] = g[1]; });
    var gb = D.goals.map(function (g) { var b = document.createElement("button"); b.type = "button";
      b.innerHTML = g[1] + "<small>" + g[2] + "</small>"; b.onclick = function () { pickG(g); }; gBox.appendChild(b); return [g, b]; });
    var pb = D.prims.map(function (p) { var b = document.createElement("button"); b.type = "button";
      b.innerHTML = p[1] + "<small>" + p[2] + "</small>"; b.onclick = function () { pickP(p); }; pBox.appendChild(b); return [p, b]; });
    function pickG(g) {
      var who = D.prims.filter(function (p) { return p[3].indexOf(g[0]) >= 0; });
      gb.forEach(function (x) { x[1].className = x[0] === g ? "sel" : "dim"; x[1].setAttribute("aria-pressed", x[0] === g ? "true" : "false"); });
      pb.forEach(function (x) { x[1].className = who.indexOf(x[0]) >= 0 ? "on" : "dim"; x[1].setAttribute("aria-pressed", "false"); });
      panel.innerHTML = "<span class='k'>Security goal</span><strong>" + g[1] + "</strong> — " + g[2] + ". Provided by: " +
        who.map(function (p) { return p[1] + (p[8] ? " (" + p[8] + ")" : ""); }).join("; ") + ". Select a primitive for what it does not provide.";
    }
    function pickP(p) {
      pb.forEach(function (x) { x[1].className = x[0] === p ? "sel" : "dim"; x[1].setAttribute("aria-pressed", x[0] === p ? "true" : "false"); });
      gb.forEach(function (x) { x[1].className = p[3].indexOf(x[0][0]) >= 0 ? "on" : "dim"; x[1].setAttribute("aria-pressed", "false"); });
      panel.innerHTML = "<span class='k'>Primitive</span><strong>" + p[1] + "</strong><dl><dt>Provides</dt><dd>" +
        p[3].map(function (k) { return gName[k]; }).join("; ") + (p[8] ? " — " + p[8] : "") + "</dd><dt>Does not provide</dt><dd>" + p[4] + "</dd><dt>Identity uses</dt><dd>" + p[5] +
        "</dd><dt>Lab 37</dt><dd>" + p[6] + "</dd><dt>Chapters</dt><dd>" + p[7] + "</dd></dl>";
    }
    pickP(D.prims[5]);
  })();
  </script>
</figure>
""".replace("%DATA%", data)


def lifecycle_html():
    data = json.dumps(STATES, ensure_ascii=False)
    return """<figure class="ifig" id="fig-ch04a-life" aria-labelledby="fig-ch04a-life-t">
  <div class="ifig-head">
    <div><div class="ifig-badge">Interactive figure 4A.3</div><div class="ifig-title" id="fig-ch04a-life-t">States of a self-operated issuer's signing key — play the normal rotation, or select a state</div></div>
    <div class="controls"><button class="btn play" type="button">Play rotation</button></div>
  </div>
  <div class="ifig-body">
    <div class="track"></div>
    <div class="side"></div>
    <div class="panel" aria-live="polite"></div>
  </div>
  <style>
    #fig-ch04a-life .track { display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; position: relative; }
    #fig-ch04a-life .side { display: grid; grid-template-columns: repeat(2, 1fr); gap: 8px; margin-top: 8px; }
    #fig-ch04a-life .st { border: 1px solid var(--rule); border-radius: 9px; padding: 8px 10px; background: var(--paper); cursor: pointer; font: inherit; text-align: left; color: inherit;
      transition: background 0.35s ease, border-color 0.35s ease, transform 0.35s ease; }
    #fig-ch04a-life .st b { display: block; font-size: 13.5px; }
    #fig-ch04a-life .st span { font-size: 11.5px; color: var(--muted); }
    #fig-ch04a-life .track .st::after { content: "→"; position: absolute; margin-left: 6px; color: var(--muted); }
    #fig-ch04a-life .track .st:last-child::after { content: ""; }
    #fig-ch04a-life .st.on { background: var(--accent-soft); border-color: var(--accent); transform: translateY(-2px); }
    #fig-ch04a-life .st.warn { background: var(--warn-soft); border-color: var(--warn); }
    #fig-ch04a-life .panel { margin-top: 12px; }
    @media (max-width: 640px) { #fig-ch04a-life .track { grid-template-columns: 1fr 1fr; } #fig-ch04a-life .track .st::after { content: ""; } }
  </style>
  <script>
  (function () {
    var root = document.getElementById("fig-ch04a-life"), B = window.Book, S = %DATA%;
    var track = root.querySelector(".track"), side = root.querySelector(".side"), panel = root.querySelector(".panel");
    var hints = { pre: "normal path", act: "normal path", deact: "normal path", dest: "normal path", susp: "from Active", comp: "from pre-activation, active, suspended or deactivated" };
    var els = S.map(function (s, i) {
      var b = document.createElement("button"); b.type = "button"; b.className = "st";
      b.innerHTML = "<b>" + s[0] + "</b><span>" + hints[s[3]] + "</span>";
      b.onclick = function () { stop(); show(i); };
      (i < 4 ? track : side).appendChild(b); return b;
    });
    function show(i) {
      els.forEach(function (e, j) { e.className = "st" + (j === i ? (S[i][3] === "comp" ? " warn" : " on") : ""); e.setAttribute("aria-pressed", j === i ? "true" : "false"); });
      panel.innerHTML = "<span class='k'>" + (i + 1 <= 4 ? "Step " + (i + 1) + " of 4" : "Exception state") + "</span><strong>" + S[i][0] + "</strong> — " + S[i][1] +
        "<br><em>Enterprise One practice:</em> " + S[i][2];
    }
    var timer = null;
    function stop() { if (timer) { clearInterval(timer); timer = null; } }
    root.querySelector(".play").onclick = function () {
      stop(); var i = 0; show(0);
      timer = setInterval(function () { i += 1; if (i > 3) { stop(); return; } show(i); }, B.reducedMotion() ? 2600 : 1500);
    };
    show(1);
  })();
  </script>
</figure>
""".replace("%DATA%", data)


def b64len(n):
    return math.ceil(n * 4 / 3)


def sizes_html():
    sz = load_sizes()
    data = json.dumps(sz, ensure_ascii=False)
    return """<figure class="ifig" id="fig-ch04a-sizes" aria-labelledby="fig-ch04a-sizes-t">
  <div class="ifig-head">
    <div><div class="ifig-badge">Interactive figure 4A.5</div><div class="ifig-title" id="fig-ch04a-sizes-t">Measured sizes in bytes — classical and post-quantum algorithms (Lab 37, cryptography %VER%)</div></div>
    <div class="controls" role="group" aria-label="Choose a view"><button class="btn" type="button" data-k="signature">Signatures</button><button class="btn" type="button" data-k="key establishment">Key establishment</button></div>
  </div>
  <div class="ifig-body">
    <div class="bars"></div>
    <div class="legend"><span><i class="a"></i> public key</span><span><i class="b"></i> <span class="lb">signature</span></span></div>
    <div class="panel" aria-live="polite"></div>
  </div>
  <style>
    #fig-ch04a-sizes .bars { display: grid; gap: 10px; }
    #fig-ch04a-sizes .row { display: grid; grid-template-columns: 9.5em 1fr; gap: 10px; align-items: center; cursor: pointer; }
    #fig-ch04a-sizes .row .nm { font-size: 13px; font-weight: 600; }
    #fig-ch04a-sizes .bar { height: 12px; border-radius: 3px; width: 0; transition: width 0.6s ease; margin: 2px 0; }
    #fig-ch04a-sizes .bar.a { background: var(--accent); } #fig-ch04a-sizes .bar.b { background: var(--warn); }
    #fig-ch04a-sizes .num { font-size: 11.5px; color: var(--muted); font-variant-numeric: tabular-nums; }
    #fig-ch04a-sizes .row.sel .nm { color: var(--accent); }
    #fig-ch04a-sizes .legend { display: flex; gap: 16px; font-size: 12px; color: var(--muted); margin-top: 10px; }
    #fig-ch04a-sizes .legend i { display: inline-block; width: 12px; height: 12px; border-radius: 3px; vertical-align: -2px; margin-right: 4px; }
    #fig-ch04a-sizes .legend i.a { background: var(--accent); } #fig-ch04a-sizes .legend i.b { background: var(--warn); }
    #fig-ch04a-sizes .panel { margin-top: 12px; }
  </style>
  <script>
  (function () {
    var root = document.getElementById("fig-ch04a-sizes"), B = window.Book, D = %DATA%;
    var bars = root.querySelector(".bars"), panel = root.querySelector(".panel"), lb = root.querySelector(".lb");
    var btns = [].slice.call(root.querySelectorAll(".controls .btn"));
    function b64(n) { return Math.ceil(n * 4 / 3); }
    function detail(s) {
      if (s.kind === "signature") {
        return "<strong>" + s.alg + "</strong>: public key " + s.public_key + " bytes, signature " + s.output + " bytes. In a JWS compact token the signature alone adds " +
          b64(s.output) + " base64url characters" + (s.alg.indexOf("ML-DSA") === 0 ? " — several times a typical classical token's total size, which matters for cookies, headers and URLs." : ".") +
          " <span class='k'>" + s.source + "</span>";
      }
      return "<strong>" + s.alg + "</strong>: public (encapsulation) key " + s.public_key + " bytes; " + (s.alg === "X25519" ? "the peer sends its own " : "the encapsulator returns a ciphertext of ") +
        s.output + " bytes. Hybrid TLS groups such as X25519MLKEM768 carry both. <span class='k'>" + s.source + "</span>";
    }
    function show(kind) {
      btns.forEach(function (b) { b.setAttribute("aria-pressed", b.getAttribute("data-k") === kind ? "true" : "false"); });
      lb.textContent = kind === "signature" ? "signature" : "ciphertext or peer public value";
      var rows = D.sizes.filter(function (s) { return s.kind === kind; });
      var max = Math.max.apply(null, rows.map(function (s) { return Math.max(s.public_key, s.output); }));
      bars.innerHTML = "";
      rows.forEach(function (s, i) {
        var r = document.createElement("div"); r.className = "row"; r.tabIndex = 0; r.setAttribute("role", "button");
        r.innerHTML = "<div class='nm'>" + s.alg + "</div><div><div class='bar a'></div><div class='num'>" + s.public_key + "</div><div class='bar b'></div><div class='num'>" + s.output + "</div></div>";
        var pick = function () { [].forEach.call(bars.children, function (c) { c.classList.remove("sel"); c.setAttribute("aria-pressed", "false"); }); r.classList.add("sel"); r.setAttribute("aria-pressed", "true"); panel.innerHTML = detail(s); };
        r.onclick = pick; r.onkeydown = function (e) { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); pick(); } };
        bars.appendChild(r);
        var a = r.querySelector(".bar.a"), b = r.querySelector(".bar.b");
        var set = function () { a.style.width = Math.max(0.6, 100 * s.public_key / max) + "%"; b.style.width = Math.max(0.6, 100 * s.output / max) + "%"; };
        if (B.reducedMotion()) { a.style.transition = b.style.transition = "none"; set(); } else setTimeout(set, 40 + i * 60);
      });
      panel.innerHTML = detail(rows[rows.length - 1]); bars.lastChild.classList.add("sel"); bars.lastChild.setAttribute("aria-pressed", "true");
    }
    btns.forEach(function (b) { b.onclick = function () { show(b.getAttribute("data-k")); }; });
    show("signature");
  })();
  </script>
</figure>
""".replace("%DATA%", data).replace("%VER%", sz["cryptography"])


def static():
    gn = {g[0]: g[1] for g in GOALS}
    t1 = ["| Primitive | Examples | Provides | Does not provide | Identity uses | Lab 37 (failure demonstrated / practice shown) |", "|---|---|---|---|---|---|"] + \
         [f"| {p[1]} | {p[2]} | {'; '.join(gn[k] for k in p[3])}{(' — ' + p[8]) if p[8] else ''} | {p[4]} | {p[5]} | {p[6]} |" for p in PRIMS]
    t2 = ["| State (SP 800-57 Part 1) | Meaning for a self-operated issuer's signing key | Enterprise One practice |", "|---|---|---|"] + \
         [f"| {s[0]} | {s[1]} | {s[2]} |" for s in STATES]
    sz = load_sizes()
    t3 = ["| Algorithm | Use | Public key | Signature, ciphertext or peer value | Base64url characters for a JWS signature | Source |", "|---|---|---:|---:|---:|---|"] + \
         [f"| {s['alg']} | {s['kind']} | {s['public_key']} | {s['output']} | {b64len(s['output']) if s['kind'] == 'signature' else '—'} | {s['source']} |" for s in sz["sizes"]]
    return "\n".join(t1) + "\n=====LIFE=====\n" + "\n".join(t2) + "\n=====SIZES=====\n" + "\n".join(t3)


if __name__ == "__main__":
    out = os.path.join(HERE, "..")
    open(os.path.join(out, "ch04a-goals.html"), "w").write(goals_html())
    open(os.path.join(out, "ch04a-lifecycle.html"), "w").write(lifecycle_html())
    open(os.path.join(out, "ch04a-sizes.html"), "w").write(sizes_html())
    print(static())
