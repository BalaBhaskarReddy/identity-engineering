"""Generators for the two recurring interactive-figure patterns (Part III onwards).

stepper(): a protocol sequence over columns, one step at a time, with optional alternative modes
           (same conventions as ch12-sso.html: Book.Stepper, Book.travel, aria-live panel).
cards():   choose an option; a grid of cards shows the outcome per scenario (ch10-attacks.html pattern).
Each call writes publication/html/figures/<name>.html. Data lives in the chapter's own *_figs.py file.
"""
import html
import json
from pathlib import Path

OUT = Path(__file__).resolve().parents[1]


def _head(name, num, title, controls):
    return f"""<figure class="ifig" id="fig-{name}" aria-labelledby="fig-{name}-t">
  <div class="ifig-head">
    <div><div class="ifig-badge">Interactive figure {num}</div><div class="ifig-title" id="fig-{name}-t">{html.escape(title)}</div></div>
    <div class="controls">{controls}</div>
  </div>
"""


def stepper(name, num, title, aria, cols, modes, play_label="Play the flow"):
    """cols: [(key, name, subtitle)]; modes: [(button label, [step dicts f,t,l,k,d,m?])]."""
    n = max(len(s) for _, s in modes)
    h = 70 + 26 * n + 20
    mode_btns = "".join(
        f'<button class="btn" type="button" data-mode="{i}" aria-pressed="{"true" if i == 0 else "false"}">{html.escape(lbl)}</button>'
        for i, (lbl, _) in enumerate(modes)) if len(modes) > 1 else ""
    controls = ('<button class="btn" type="button" data-act="prev" aria-label="Previous step">◀</button>'
                f'<button class="btn primary" type="button" data-act="play">{html.escape(play_label)}</button>'
                '<button class="btn" type="button" data-act="next" aria-label="Next step">▶</button>' + mode_btns)
    data = json.dumps({"cols": cols, "modes": [s for _, s in modes], "play": play_label}, ensure_ascii=False)
    doc = _head(name, num, title, controls) + f"""  <div class="ifig-body">
    <svg viewBox="0 0 900 {h}" role="img" aria-label="{html.escape(aria)}"></svg>
    <pre class="msg" aria-live="polite"></pre>
    <div class="panel" aria-live="polite"></div>
  </div>
  <style>
    #fig-{name} .controls {{ display: flex; flex-wrap: wrap; gap: 6px; }}
    #fig-{name} .msg {{ font-family: var(--font-mono); font-size: 12px; background: var(--code-bg); border-radius: 8px; padding: 8px 10px; margin: 8px 0; white-space: pre-wrap; min-height: 3.6em; }}
    #fig-{name} .panel {{ font-size: 14px; min-height: 2.6em; }}
    #fig-{name} .panel .k {{ font-weight: 600; margin-right: 6px; color: var(--accent); }}
    #fig-{name} .panel .warn {{ color: var(--warn); font-weight: 600; }}
  </style>
  <script>
  (function () {{
    var D = {data};
    var root = document.getElementById("fig-{name}"), B = window.Book, svg = root.querySelector("svg"), panel = root.querySelector(".panel"), msg = root.querySelector(".msg");
    var X = {{}}, w = 820 / D.cols.length, bw = Math.min(190, w - 14);
    D.cols.forEach(function (c, i) {{
      var x = 40 + w * i + w / 2; X[c[0]] = x;
      svg.appendChild(B.svg("rect", {{ x: x - bw / 2, y: 10, width: bw, height: 46, rx: 9, fill: "var(--surface)", stroke: "var(--rule)", "stroke-width": 1.5 }}));
      svg.appendChild(B.svg("text", {{ x: x, y: 30, "text-anchor": "middle", "font-size": 13, "font-weight": 600, fill: "var(--ink)" }}, c[1]));
      svg.appendChild(B.svg("text", {{ x: x, y: 47, "text-anchor": "middle", "font-size": 11, fill: "var(--muted)" }}, c[2]));
      svg.appendChild(B.svg("line", {{ x1: x, y1: 56, x2: x, y2: {h - 8}, stroke: "var(--rule)", "stroke-dasharray": "4 4" }}));
    }});
    var layer = B.svg("g", {{}}); svg.appendChild(layer);
    var dot = B.svg("circle", {{ r: 7, fill: "var(--accent)", visibility: "hidden" }}); svg.appendChild(dot);
    var S = D.modes[0];
    function y(j) {{ return 80 + 26 * j; }}
    function draw(i) {{
      while (layer.firstChild) layer.removeChild(layer.firstChild);
      S.forEach(function (s, j) {{
        var on = j === i, done = j < i, x1 = X[s.f], x2 = X[s.t], bad = s.warn, col = on ? (bad ? "var(--warn)" : "var(--accent)") : done ? "var(--muted)" : "var(--rule)";
        if (x1 === x2) layer.appendChild(B.svg("rect", {{ x: x1 - 85, y: y(j) - 9, width: 170, height: 18, rx: 6, fill: on ? (bad ? "var(--warn-soft)" : "var(--accent-soft)") : "none", stroke: col }}));
        else layer.appendChild(B.svg("line", {{ x1: x1, y1: y(j), x2: x2 + (x2 > x1 ? -6 : 6), y2: y(j), stroke: col, "stroke-width": on ? 2.4 : 1.4 }}));
        layer.appendChild(B.svg("text", {{ x: (x1 + x2) / 2, y: y(j) - 4 - (x1 === x2 ? -8 : 0), "text-anchor": "middle", "font-size": 11, fill: on ? "var(--ink)" : "var(--muted)" }}, s.l));
      }});
      var s = S[i];
      panel.innerHTML = "<span class='k'>" + s.k + "</span>" + (s.warn ? "<span class='warn'>Attack point. </span>" : "") + s.d;
      msg.textContent = s.m || "";
      if (X[s.f] !== X[s.t]) B.travel(dot, [[X[s.f], y(i)], [X[s.t], y(i)]], 900); else dot.setAttribute("visibility", "hidden");
    }}
    var stepper, playBtn = root.querySelector("[data-act=play]");
    function mk() {{ stepper = new B.Stepper(S.length, draw, 3600); }}
    mk();
    function stopUi() {{ stepper.stop(); playBtn.textContent = D.play; }}
    root.querySelector("[data-act=next]").onclick = function () {{ stopUi(); stepper.next(); }};
    root.querySelector("[data-act=prev]").onclick = function () {{ stopUi(); stepper.prev(); }};
    playBtn.onclick = function () {{
      if (stepper.playing()) {{ stopUi(); return; }}
      stepper.go(0); playBtn.textContent = "Pause";
      stepper.play(function () {{ playBtn.textContent = "Play again"; }});
    }};
    Array.prototype.forEach.call(root.querySelectorAll("[data-mode]"), function (b) {{
      b.onclick = function () {{
        stopUi(); S = D.modes[+b.getAttribute("data-mode")];
        Array.prototype.forEach.call(root.querySelectorAll("[data-mode]"), function (o) {{ o.setAttribute("aria-pressed", o === b ? "true" : "false"); }});
        mk(); stepper.go(0);
      }};
    }});
    draw(0);
  }})();
  </script>
</figure>
"""
    (OUT / f"{name}.html").write_text(doc)


def cards(name, num, title, aria, rows, options, group_label="Choose an option", tags=None, summary=None):
    """rows: scenario titles; options: [(label, [(cls in bad|part|good, text) per row])]."""
    tags = tags or {"bad": "attacker wins", "part": "limited", "good": "blocked"}
    summary = summary or ["blocked", "limited", "attacker wins"]
    data = json.dumps({"rows": rows, "opts": options, "tags": tags, "sum": summary}, ensure_ascii=False)
    controls = f'<span role="group" aria-label="{html.escape(group_label)}" class="opts"></span>'
    doc = _head(name, num, title, controls) + f"""  <div class="ifig-body">
    <svg viewBox="0 0 900 70" role="img" aria-label="{html.escape(aria)}"></svg>
    <div class="cards" aria-live="polite"></div>
  </div>
  <style>
    #fig-{name} .controls, #fig-{name} .opts {{ display: flex; flex-wrap: wrap; gap: 6px; }}
    #fig-{name} .cards {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px; margin-top: 10px; }}
    #fig-{name} .card {{ border: 1px solid var(--rule); border-radius: 10px; padding: 10px 12px; background: var(--paper); font-size: 13.5px; transition: background 0.35s ease, border-color 0.35s ease; }}
    #fig-{name} .card h4 {{ margin: 0 0 4px; font-size: 14px; display: flex; justify-content: space-between; gap: 8px; }}
    #fig-{name} .tag {{ font-size: 11.5px; padding: 1px 8px; border-radius: 10px; border: 1px solid var(--rule); white-space: nowrap; }}
    #fig-{name} .bad {{ border-color: var(--warn); background: var(--warn-soft); }}
    #fig-{name} .part {{ border-color: var(--accent); background: var(--accent-soft); }}
    #fig-{name} .good {{ border-color: var(--ok); background: var(--ok-soft); }}
    @media (max-width: 640px) {{ #fig-{name} .cards {{ grid-template-columns: 1fr; }} }}
  </style>
  <script>
  (function () {{
    var D = {data};
    var root = document.getElementById("fig-{name}"), B = window.Book, svg = root.querySelector("svg"), cards = root.querySelector(".cards"), bar = root.querySelector(".opts"), btns = [];
    var tagText = D.tags, fill = {{ bad: "var(--warn)", part: "var(--accent)", good: "var(--ok)" }};
    var seg = B.svg("g", {{}}); svg.appendChild(seg);
    var cap = B.svg("text", {{ x: 450, y: 62, "text-anchor": "middle", "font-size": 12, fill: "var(--muted)" }}, ""); svg.appendChild(cap);
    D.opts.forEach(function (o, i) {{
      var b = document.createElement("button"); b.type = "button"; b.className = "btn"; b.textContent = o[0];
      b.onclick = function () {{ show(i); }}; bar.appendChild(b); btns.push(b);
    }});
    function show(i) {{
      var o = D.opts[i], n = D.rows.length, w = 860 / n;
      btns.forEach(function (b, j) {{ b.setAttribute("aria-pressed", i === j ? "true" : "false"); }});
      while (seg.firstChild) seg.removeChild(seg.firstChild);
      var c = {{ bad: 0, part: 0, good: 0 }};
      o[1].forEach(function (r, j) {{
        c[r[0]]++;
        var rect = B.svg("rect", {{ x: 20 + w * j + 2, y: 14, width: 0, height: 30, rx: 6, fill: fill[r[0]], opacity: 0.85 }});
        seg.appendChild(rect);
        if (B.reducedMotion()) rect.setAttribute("width", w - 4);
        else setTimeout(function () {{ rect.setAttribute("width", w - 4); }}, 60 * j);
      }});
      cap.textContent = c.good + " " + D.sum[0] + " · " + c.part + " " + D.sum[1] + " · " + c.bad + " " + D.sum[2];
      cards.innerHTML = D.rows.map(function (t, j) {{
        var r = o[1][j]; return "<div class='card " + r[0] + "'><h4><span>" + t + "</span><span class='tag'>" + tagText[r[0]] + "</span></h4>" + r[1] + "</div>";
      }}).join("");
    }}
    show(0);
  }})();
  </script>
</figure>
"""
    (OUT / f"{name}.html").write_text(doc)
