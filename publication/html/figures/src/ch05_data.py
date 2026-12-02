"""Single source for Chapter 5's Interactive Figure 5.1 (authenticator combinations -> AAL and
phishing resistance) and its static table.
Run: python3 publication/html/figures/src/ch05_data.py > /tmp/ch05_static.md
Rules follow NIST SP 800-63B-4 as summarized in Chapter 5, Section 5.4; the AAL shown is the
highest the combination can reach when every other requirement of that level is also met.
"""
import json
import os

# id, combination, factors, NIST authenticator types, max AAL, phishing-resistant, note
COMBOS = [
    ("pw", "Password only", "Know", "Password", "AAL1", False,
     "Single factor. NIST requires at least 15 characters when a password is the only factor, screening against a blocklist and no composition rules."),
    ("pw-sms", "Password + SMS code", "Know + have", "Password; out-of-band device (PSTN)", "AAL2", False,
     "Two factors, but the code can be phished in real time and SIM swap or number porting can redirect it. NIST treats the telephone network as a weaker out-of-band channel."),
    ("pw-totp", "Password + authenticator-app code", "Know + have", "Password; single-factor OTP", "AAL2", False,
     "Two factors. A real-time phishing proxy can relay the code."),
    ("pw-push", "Password + push approval with number matching", "Know + have", "Password; out-of-band device", "AAL2", False,
     "Number matching defeats blind push-fatigue approval, but a phishing proxy can still relay the number."),
    ("synced", "Synced passkey with user verification", "Have + know or are", "Multi-factor cryptographic (syncable)", "AAL2", True,
     "Phishing-resistant through origin binding. Syncable authenticators are limited to AAL2, and the sync service must meet NIST's requirements."),
    ("bound", "Device-bound passkey on a platform authenticator with user verification", "Have + know or are", "Multi-factor cryptographic (non-exportable key)", "AAL3", True,
     "Phishing-resistant; the private key cannot leave the device's secure hardware. Reaches AAL3 when the hardware and verifier meet the AAL3 requirements."),
    ("key-pin", "Hardware security key with PIN (FIDO2)", "Have + know", "Multi-factor cryptographic (non-exportable key)", "AAL3", True,
     "The reference AAL3 authenticator in Enterprise One for privileged access and high-value approvals (Chapter 2, AZ-13)."),
    ("pw-key", "Password + hardware security key without PIN", "Know + have", "Password; single-factor cryptographic (non-exportable key)", "AAL3", True,
     "The phishing resistance comes from the key; the password supplies the second factor."),
    ("piv", "Smart card with PIN, authenticating by mutual TLS", "Have + know", "Multi-factor cryptographic (non-exportable key)", "AAL3", True,
     "Phishing-resistant by channel binding: the client certificate authenticates the TLS connection to the genuine server."),
    ("codes", "Recovery code (look-up secret)", "Have (a printed or stored list)", "Look-up secret", "AAL1", False,
     "A single factor intended for recovery, not everyday sign-in (Chapter 11)."),
]


def html():
    data = json.dumps(COMBOS, ensure_ascii=False)
    return """<figure class="ifig" id="fig-ch05-aal" aria-labelledby="fig-ch05-aal-t">
  <div class="ifig-head">
    <div><div class="ifig-badge">Interactive figure 5.1</div><div class="ifig-title" id="fig-ch05-aal-t">What an authenticator combination can reach — select a combination</div></div>
  </div>
  <div class="ifig-body">
    <div class="combos" role="group" aria-label="Authenticator combinations"></div>
    <div class="meter" aria-hidden="true"><span>AAL1</span><span>AAL2</span><span>AAL3</span></div>
    <div class="panel" aria-live="polite"></div>
  </div>
  <style>
    #fig-ch05-aal .combos { display: flex; flex-wrap: wrap; gap: 6px; }
    #fig-ch05-aal .meter { display: grid; grid-template-columns: repeat(3, 1fr); gap: 6px; margin: 14px 0 6px; }
    #fig-ch05-aal .meter span { text-align: center; padding: 8px 0; border-radius: 8px; border: 1px solid var(--rule); background: var(--paper);
      font-weight: 600; font-size: 13px; transition: background 0.35s ease, color 0.35s ease, border-color 0.35s ease; }
    #fig-ch05-aal .meter span.on { background: var(--accent); color: #fff; border-color: var(--accent); }
    #fig-ch05-aal .pr { display: inline-block; margin-left: 8px; padding: 1px 8px; border-radius: 10px; font-size: 12px; border: 1px solid var(--rule); }
    #fig-ch05-aal .pr.yes { background: var(--accent-soft); border-color: var(--accent); }
    #fig-ch05-aal .pr.no { background: var(--warn-soft); border-color: var(--warn); }
    #fig-ch05-aal dl { display: grid; grid-template-columns: 10em 1fr; gap: 4px 12px; margin: 6px 0 0; font-size: 13.5px; }
    #fig-ch05-aal dt { color: var(--muted); } #fig-ch05-aal dd { margin: 0; }
    @media (max-width: 640px) { #fig-ch05-aal dl { grid-template-columns: 1fr; } }
  </style>
  <script>
  (function () {
    var root = document.getElementById("fig-ch05-aal"), B = window.Book, D = %DATA%;
    var box = root.querySelector(".combos"), panel = root.querySelector(".panel"), cells = root.querySelectorAll(".meter span");
    var btns = D.map(function (c) { var b = document.createElement("button"); b.className = "btn"; b.type = "button"; b.textContent = c[1];
      b.onclick = function () { show(c); }; box.appendChild(b); return [c, b]; });
    function show(c) {
      btns.forEach(function (p) { p[1].setAttribute("aria-pressed", p[0] === c ? "true" : "false"); });
      var lvl = parseInt(c[4].slice(3), 10);
      [].forEach.call(cells, function (s, i) { var f = function () { s.className = i < lvl ? "on" : ""; };
        if (B.reducedMotion()) f(); else setTimeout(f, i * 120); });
      panel.innerHTML = "<span class='k'>Highest level</span><strong>" + c[4] + "</strong>" +
        "<span class='pr " + (c[5] ? "yes" : "no") + "'>" + (c[5] ? "phishing-resistant" : "not phishing-resistant") + "</span>" +
        "<dl><dt>Combination</dt><dd>" + c[1] + "</dd><dt>Factors</dt><dd>" + c[2] + "</dd><dt>NIST authenticator types</dt><dd>" + c[3] +
        "</dd><dt>Why</dt><dd>" + c[6] + "</dd></dl>";
    }
    show(D[4]);
  })();
  </script>
</figure>
""".replace("%DATA%", data)


def static():
    rows = ["| Combination | Factors | NIST authenticator types | Highest AAL | Phishing-resistant | Why |", "|---|---|---|---|---|---|"]
    rows += [f"| {c[1]} | {c[2]} | {c[3]} | {c[4]} | {'Yes' if c[5] else 'No'} | {c[6]} |" for c in COMBOS]
    return "\n".join(rows)


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    open(os.path.join(here, "..", "ch05-aal.html"), "w").write(html())
    print(static())
