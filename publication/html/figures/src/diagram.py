"""Shared diagram renderers for the HTML edition (2026-11-23).

render_graph(): boxes, groups (trust boundaries) and labelled edges as static SVG, made interactive by
                Book.graphFig (book.js): hover or focus a node to trace its connections, optional highlight
                set (chapter region) dimming the rest, light animation on load, optional print table.
                Used by canonical.py (hand-placed canonical diagrams and their chapter highlight variants)
                and by mmdfigs.py (Mermaid flowcharts laid out with dagre, and the state diagram).
render_seq():   sequence diagrams: participants as header cards, lifelines, wrapped labels, self-actions,
                notes, alt/opt frames, autonumber; Book.seqFig adds step-through with Book.Stepper.

All colours come from the book's CSS variables (book.css, .gf-* and .sq-* rules), so figures follow the
light and dark themes. The SVG is emitted as markup, so every figure is complete without JavaScript.
"""
import html
import json
import math

# ---------------------------------------------------------------- text measurement
# Conservative estimate for IBM Plex Sans (and the Inter / system-ui fallback); kept in step with mmd_extract.mjs.


def _cw(c):
    if c in " ilj.,:;'|!()[]":
        return 0.3
    if c in "frt-/":
        return 0.38
    if c in "mwMW":
        return 0.86
    if c.isupper():
        return 0.66
    if c.isdigit():
        return 0.58
    return 0.55


def text_width(s, size=12.5, bold=False):
    return sum(_cw(c) for c in s) * size * (1.06 if bold else 1)


def wrap(s, max_w, size=12.5, bold=False):
    out = []
    for para in str(s).split("\n"):
        line = ""
        for word in para.split():
            t = (line + " " + word) if line else word
            if line and text_width(t, size, bold) > max_w:
                out.append(line)
                line = word
            else:
                line = t
        out.append(line)
    return out


def esc(s):
    return html.escape(str(s), quote=True)


def _f(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


# ---------------------------------------------------------------- geometry helpers

def rounded_path(pts, r=8):
    """Polyline with rounded corners (orthogonal routes) as an SVG path."""
    if len(pts) < 2:
        return ""
    d = [f"M{_f(pts[0][0])},{_f(pts[0][1])}"]
    for i in range(1, len(pts) - 1):
        (x0, y0), (x1, y1), (x2, y2) = pts[i - 1], pts[i], pts[i + 1]
        l1, l2 = math.hypot(x1 - x0, y1 - y0), math.hypot(x2 - x1, y2 - y1)
        rr = min(r, l1 / 2, l2 / 2)
        if rr < 1:
            d.append(f"L{_f(x1)},{_f(y1)}")
            continue
        ax, ay = x1 - (x1 - x0) / l1 * rr, y1 - (y1 - y0) / l1 * rr
        bx, by = x1 + (x2 - x1) / l2 * rr, y1 + (y2 - y1) / l2 * rr
        d.append(f"L{_f(ax)},{_f(ay)} Q{_f(x1)},{_f(y1)} {_f(bx)},{_f(by)}")
    d.append(f"L{_f(pts[-1][0])},{_f(pts[-1][1])}")
    return " ".join(d)


def smooth_path(pts):
    """Smooth curve through dagre's control points (B-spline, like Mermaid's curveBasis)."""
    if len(pts) <= 2:
        return rounded_path(pts)
    d = [f"M{_f(pts[0][0])},{_f(pts[0][1])}"]
    p = pts
    d.append(f"L{_f((5 * p[0][0] + p[1][0]) / 6)},{_f((5 * p[0][1] + p[1][1]) / 6)}")
    for i in range(1, len(p) - 1):
        x0, y0 = p[i - 1]
        x1, y1 = p[i]
        x2, y2 = p[i + 1]
        d.append(f"C{_f((2 * x0 + x1) / 3)},{_f((2 * y0 + y1) / 3)} {_f((x0 + 2 * x1) / 3)},{_f((y0 + 2 * y1) / 3)} "
                 f"{_f((x0 + 4 * x1 + x2) / 6)},{_f((y0 + 4 * y1 + y2) / 6)}")
    x0, y0 = p[-2]
    x1, y1 = p[-1]
    d.append(f"C{_f((2 * x0 + x1) / 3)},{_f((2 * y0 + y1) / 3)} {_f((x0 + 2 * x1) / 3)},{_f((y0 + 2 * y1) / 3)} {_f(x1)},{_f(y1)}")
    return " ".join(d)


def clip_rect(cx, cy, w, h, tx, ty, pad=0):
    """Point where the segment from the centre of a box towards (tx, ty) leaves the box."""
    dx, dy = tx - cx, ty - cy
    if dx == 0 and dy == 0:
        return cx, cy
    hw, hh = w / 2 + pad, h / 2 + pad
    s = min(hw / abs(dx) if dx else 1e9, hh / abs(dy) if dy else 1e9)
    return cx + dx * s, cy + dy * s


def clip_diamond(cx, cy, w, h, tx, ty):
    dx, dy = tx - cx, ty - cy
    if dx == 0 and dy == 0:
        return cx, cy
    s = 1 / (abs(dx) / (w / 2) + abs(dy) / (h / 2))
    return cx + dx * s, cy + dy * s


def auto_route(a, b):
    """Orthogonal route between two boxes (dicts with x, y centre, w, h)."""
    ax0, ax1, ay0, ay1 = a["x"] - a["w"] / 2, a["x"] + a["w"] / 2, a["y"] - a["h"] / 2, a["y"] + a["h"] / 2
    bx0, bx1, by0, by1 = b["x"] - b["w"] / 2, b["x"] + b["w"] / 2, b["y"] - b["h"] / 2, b["y"] + b["h"] / 2
    ox = min(ax1, bx1) - max(ax0, bx0)
    oy = min(ay1, by1) - max(ay0, by0)
    if ox > 16:
        x = (max(ax0, bx0) + min(ax1, bx1)) / 2
        return [[x, ay1], [x, by0]] if b["y"] > a["y"] else [[x, ay0], [x, by1]]
    if oy > 12:
        y = (max(ay0, by0) + min(ay1, by1)) / 2
        return [[ax1, y], [bx0, y]] if b["x"] > a["x"] else [[ax0, y], [bx1, y]]
    dx, dy = b["x"] - a["x"], b["y"] - a["y"]
    if abs(dx) >= abs(dy):  # leave sideways, enter from top or bottom
        sx = ax1 if dx > 0 else ax0
        ey = by0 if dy > 0 else by1
        return [[sx, a["y"]], [b["x"], a["y"]], [b["x"], ey]]
    sy = ay1 if dy > 0 else ay0
    ex = bx0 if dx > 0 else bx1
    return [[a["x"], sy], [a["x"], b["y"]], [ex, b["y"]]]


def port(n, side, t=0.5):
    """Point on a box side: side in l, r, t, b; t is the fraction along that side."""
    x0, y0 = n["x"] - n["w"] / 2, n["y"] - n["h"] / 2
    return {"l": [x0, y0 + n["h"] * t], "r": [x0 + n["w"], y0 + n["h"] * t],
            "t": [x0 + n["w"] * t, y0], "b": [x0 + n["w"] * t, y0 + n["h"]]}[side]


def label_point(pts):
    """Midpoint of the longest segment of a route."""
    best, bp = -1, pts[0]
    for i in range(1, len(pts)):
        L = math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1])
        if L > best:
            best, bp = L, [(pts[i][0] + pts[i - 1][0]) / 2, (pts[i][1] + pts[i - 1][1]) / 2]
    return bp


# ---------------------------------------------------------------- figure frame

def group_title_lines(title, w):
    """Trust-boundary titles are set in small capitals; wrap them when wider than their box."""
    def tw(s):
        return text_width(s.upper(), 10.5, True) + 0.75 * len(s)
    words, lines, line = title.split(), [], ""
    for wd in words:
        t = (line + " " + wd) if line else wd
        if line and tw(t) > w - 22:
            lines.append(line)
            line = wd
        else:
            line = t
    lines.append(line)
    return lines


def frame(name, badge, title, controls, body, script, extra_style=""):
    return f"""<figure class="ifig gf-fig" id="fig-{name}" aria-labelledby="fig-{name}-t">
  <div class="ifig-head">
    <div><div class="ifig-badge">{esc(badge)}</div><div class="ifig-title" id="fig-{name}-t">{esc(title)}</div></div>
    <div class="controls">{controls}</div>
  </div>
  <div class="ifig-body">
{body}
  </div>{extra_style}
  <script>{script}</script>
</figure>
"""


# ---------------------------------------------------------------- graph figures

def _node_svg(n, hl):
    cls = ["gf-n"] + ([f"L-{n['layer']}"] if n.get("layer") else []) + n.get("cls", []) + (["hl"] if hl else [])
    x0, y0, w, h = n["x"] - n["w"] / 2, n["y"] - n["h"] / 2, n["w"], n["h"]
    shape = n.get("shape", "rect")
    out = [f'<g class="{" ".join(cls)}" data-id="{esc(n["id"])}" tabindex="0" role="button" aria-label="{esc(n.get("aria") or " ".join(n["lines"]))}"'
           f' style="--d:{n.get("delay", 0)}ms">']
    if shape == "diamond":
        out.append(f'<polygon class="gf-box" points="{_f(n["x"])},{_f(y0)} {_f(x0 + w)},{_f(n["y"])} {_f(n["x"])},{_f(y0 + h)} {_f(x0)},{_f(n["y"])}"/>')
    elif shape in ("lean_right", "lean_left"):
        k = 10
        pts = [(x0 + k, y0), (x0 + w, y0), (x0 + w - k, y0 + h), (x0, y0 + h)] if shape == "lean_right" else \
              [(x0, y0), (x0 + w - k, y0), (x0 + w, y0 + h), (x0 + k, y0 + h)]
        out.append(f'<polygon class="gf-box" points="{" ".join(f"{_f(a)},{_f(b)}" for a, b in pts)}"/>')
    elif shape == "circle":
        out.append(f'<circle class="gf-box" cx="{_f(n["x"])}" cy="{_f(n["y"])}" r="{_f(w / 2)}"/>')
    elif shape == "start":
        out.append(f'<circle class="gf-dot" cx="{_f(n["x"])}" cy="{_f(n["y"])}" r="{_f(w / 2)}"/>')
    elif shape == "end":
        out.append(f'<circle class="gf-box" cx="{_f(n["x"])}" cy="{_f(n["y"])}" r="{_f(w / 2)}"/>'
                   f'<circle class="gf-dot" cx="{_f(n["x"])}" cy="{_f(n["y"])}" r="{_f(w / 2 - 4)}"/>')
    else:
        rx = h / 2 if shape in ("stadium", "pill") else 8
        out.append(f'<rect class="gf-box" x="{_f(x0)}" y="{_f(y0)}" width="{_f(w)}" height="{_f(h)}" rx="{_f(rx)}"/>')
        if n.get("layer"):
            out.append(f'<rect class="gf-bar" x="{_f(x0 + 1)}" y="{_f(y0 + 1)}" width="4" height="{_f(h - 2)}" rx="2"/>')
    lines, sub = n.get("lines", []), n.get("sub")
    lh = 15.5
    total = len(lines) * lh + (13 if sub else 0)
    ty = n["y"] - total / 2 + 11.5
    for i, line in enumerate(lines):
        out.append(f'<text class="gf-t{" gf-b" if n.get("bold") else ""}" x="{_f(n["x"])}" y="{_f(ty + i * lh)}" text-anchor="middle">{esc(line)}</text>')
    if sub:
        out.append(f'<text class="gf-id" x="{_f(n["x"])}" y="{_f(ty + len(lines) * lh + 0.5)}" text-anchor="middle">{esc(sub)}</text>')
    out.append("</g>")
    return "".join(out)


def _edge_svg(e, name, hl):
    cls = ["gf-e", e.get("style", "solid")] + e.get("cls", []) + (["hl"] if hl else [])
    pts = e["points"]
    d = smooth_path(pts) if e.get("smooth") else rounded_path(pts)
    arrow = e.get("arrow", "end")
    mk = ""
    if arrow in ("end", "both"):
        mk += f' marker-end="url(#{name}-a)"'
    if arrow in ("start", "both"):
        mk += f' marker-start="url(#{name}-a)"'
    out = [f'<g class="{" ".join(cls)}" data-id="{esc(e["id"])}" data-from="{esc(e["from"])}" data-to="{esc(e["to"])}" style="--d:{e.get("delay", 0)}ms">'
           f'<path d="{d}"{mk}/>']
    lines = e.get("lines") or []
    if lines:
        lx, ly = e.get("label") or label_point(pts)
        y0 = ly - (len(lines) - 1) * 13 / 2 + 4
        for i, line in enumerate(lines):
            out.append(f'<text x="{_f(lx)}" y="{_f(y0 + i * 13)}" text-anchor="middle">{esc(line)}</text>')
    out.append("</g>")
    return "".join(out)


def render_graph(name, badge, title, aria, model, *, highlight=None, intro="", legend=None, print_rows=None,
                 caption_note=None, toggle=True):
    """model: dict(w, h, nodes=[...], groups=[...], edges=[...]); node and group coordinates: node x, y = centre."""
    W, H = model["w"], model["h"]
    hl_nodes = set((highlight or {}).get("nodes", []))
    hl_edges = set((highlight or {}).get("edges", []))
    for e in model["edges"]:
        if e["from"] in hl_nodes and e["to"] in hl_nodes and (highlight or {}).get("auto_edges", True):
            hl_edges.add(e["id"])
    has_hl = bool(hl_nodes)
    parts = [f'<svg class="gf-svg{" has-hl" if has_hl else ""}" viewBox="0 0 {_f(W)} {_f(H)}" style="max-width:{_f(W * 1.04)}px;margin:0 auto" role="img" aria-label="{esc(aria)}">',
             f'<defs><marker id="{name}-a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
             f'<path class="gf-ah" d="M0,0 L10,5 L0,10 z"/></marker>'
             f'<marker id="{name}-h" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
             f'<path class="gf-ah hl" d="M0,0 L10,5 L0,10 z"/></marker></defs>']
    for g in model.get("groups", []):
        ghl = has_hl and any(n["id"] in hl_nodes for n in model["nodes"] if n.get("group") == g["id"] or g["id"] in n.get("groups", []))
        gcls = ["gf-g"] + ([f"G-{g['kind']}"] if g.get("kind") else []) + (["hl"] if ghl else [])
        tl = group_title_lines(g["title"], g["w"])
        gy, gh = g["y"] - 13 * (len(tl) - 1), g["h"] + 13 * (len(tl) - 1)
        tt = "".join(f'<tspan x="{_f(g["x"] + 12)}" dy="{0 if i == 0 else 13}">{esc(s)}</tspan>' for i, s in enumerate(tl))
        parts.append(f'<g class="{" ".join(gcls)}" data-id="{esc(g["id"])}"><rect x="{_f(g["x"])}" y="{_f(gy)}" width="{_f(g["w"])}" '
                     f'height="{_f(gh)}" rx="12"/><text x="{_f(g["x"] + 12)}" y="{_f(gy + 17)}">{tt}</text></g>')
    for e in model["edges"]:
        parts.append(_edge_svg(e, name, e["id"] in hl_edges))
    for n in model["nodes"]:
        parts.append(_node_svg(n, n["id"] in hl_nodes))
    parts.append(f'<circle class="gf-pulse" r="6" visibility="hidden"/></svg>')
    svg = "".join(parts)

    data = {"nodes": {n["id"]: {"t": n.get("title") or " ".join(n.get("lines", [])), "s": n.get("sub", ""), "d": n.get("desc", "")}
                      for n in model["nodes"]},
            "edges": [[e["id"], e["from"], e["to"], " ".join(e.get("lines") or [])] for e in model["edges"]],
            "intro": intro, "hl": has_hl, "marker": f"{name}-a", "markerHl": f"{name}-h"}
    controls = ""
    if has_hl and toggle:
        controls = '<button class="btn" type="button" data-act="whole" aria-pressed="false">Show whole diagram</button>'
    leg = ""
    if legend:
        leg = '<div class="legend gf-legend">' + "".join(
            f'<button type="button" class="gf-lg L-{esc(k)}" data-layer="{esc(k)}" aria-pressed="false"><i></i>{esc(v)}</button>' for k, v in legend) + "</div>"
    tbl = ""
    if print_rows:
        tbl = ('<table class="gf-print"><thead><tr><th>Element</th><th>ID</th><th>Role</th><th>Connections</th></tr></thead><tbody>' +
               "".join(f"<tr><td>{esc(a)}</td><td>{esc(b)}</td><td>{esc(c)}</td><td>{esc(d)}</td></tr>" for a, b, c, d in print_rows) +
               "</tbody></table>")
    note = f'<p class="note">{caption_note}</p>' if caption_note else ""
    body = (f'    <div class="gf-scroll">{svg}</div>\n    {leg}\n    <div class="panel" aria-live="polite"></div>{note}\n    {tbl}')
    script = f'\n  Book.graphFig("fig-{name}", {json.dumps(data, ensure_ascii=False)});\n  '
    return frame(name, badge, title, controls, body, script)


# ---------------------------------------------------------------- sequence figures

SQ_W = 900


def _split_actor(label):
    """'Workforce IdP C-01 (verifier, IdP)' -> ('Workforce IdP C-01', 'verifier, IdP')."""
    if " (" in label and label.endswith(")"):
        i = label.index(" (")
        return label[:i], label[i + 2:-1]
    return label, ""


def render_seq(name, badge, title, aria, seq, intro=None, warn_re=None):
    import re
    actors = seq["actors"]
    n = len(actors)
    margin = 16
    col = min(230.0, (SQ_W - 2 * margin) / n)
    left = (SQ_W - col * n) / 2
    X = {a["id"]: left + col * (i + 0.5) for i, a in enumerate(actors)}
    card_w = min(col - 12, 200)
    heads = []
    max_h = 0
    for a in actors:
        main, sub = _split_actor(a["label"])
        ml = wrap(main, card_w - 14, 12.5, True)
        sl = wrap(sub, card_w - 14, 11) if sub else []
        h = 14 + len(ml) * 15.5 + len(sl) * 13.5 + 4
        max_h = max(max_h, h)
        heads.append((a, ml, sl))
    top = 10
    y = top + max_h + 22
    items = seq["items"]
    elems, frames, stack, steps = [], [], [], []
    warn_re = re.compile(warn_re or r"\b(4\d\d|invalid_[a-z_]+|attack(er)?|relay(s|ed)?|replay(ed)?|forged|reuse|error path|access-reject|rejects?|rejected)\b", re.I)
    num = 0
    names = {a["id"]: _split_actor(a["label"])[0] for a in actors}

    def clampx(cx, w):
        return max(margin + w / 2, min(SQ_W - margin - w / 2, cx))

    for it in items:
        k = it["kind"]
        if k == "start":
            stack.append({"y": y, "kind": it["block"], "text": it["text"], "elses": [], "xs": []})
            y += 30
            continue
        if k == "else":
            stack[-1]["elses"].append((y + 2, it["text"]))
            y += 28
            continue
        if k == "end":
            f = stack.pop()
            f["y2"] = y + 2
            frames.append(f)
            y += 14
            continue
        if k in ("activate", "deactivate"):
            continue
        idx = len(steps)
        if k == "msg" and it["from"] != it["to"]:
            num += 1
            x1, x2 = X[it["from"]], X[it["to"]]
            span = abs(x2 - x1)
            maxw = max(span - 24, 190)
            lines = wrap(it["text"], maxw, 11.5)
            tw = max(text_width(line, 11.5) for line in lines)
            cx = clampx((x1 + x2) / 2, tw + 8)
            bad = it["arrow"].endswith("-x") or bool(warn_re.search(it["text"]))
            ly = y + 4
            ay = ly + len(lines) * 13.5 + 6
            dotted = it["arrow"].startswith("dotted") or it["arrow"] == "bidir-dotted"
            dirn = 1 if x2 > x1 else -1
            g = [f'<g class="sq-i sq-m{" warn" if bad else ""}{" dotted" if dotted else ""}" data-step="{idx}" data-x1="{_f(x1)}" data-x2="{_f(x2)}" data-y="{_f(ay)}">']
            for i, line in enumerate(lines):
                g.append(f'<text class="sq-l" x="{_f(cx)}" y="{_f(ly + 10 + i * 13.5)}" text-anchor="middle">{esc(line)}</text>')
            end_x = x2 - dirn * 1.5
            mk = f' marker-end="url(#{name}-x)"' if it["arrow"].endswith("-x") else f' marker-end="url(#{name}-a)"'
            if it["arrow"].startswith("bidir"):
                mk += f' marker-start="url(#{name}-a)"'
            g.append(f'<line x1="{_f(x1 + dirn * (10 if seq.get("autonumber") else 0))}" y1="{_f(ay)}" x2="{_f(end_x)}" y2="{_f(ay)}"{mk}/>')
            if seq.get("autonumber"):
                g.append(f'<circle class="sq-num" cx="{_f(x1)}" cy="{_f(ay)}" r="9"/><text class="sq-nt" x="{_f(x1)}" y="{_f(ay + 3.6)}" text-anchor="middle">{num}</text>')
            g.append("</g>")
            elems.append("".join(g))
            desc = f"{names[it['from']]} → {names[it['to']]}: {it['text']}"
            steps.append({"k": f"Step {num}" if seq.get("autonumber") else f"Message {idx + 1}", "d": desc, "w": bad})
            for s in stack:
                s["xs"] += [x1, x2]
            y = ay + 14
        elif k == "msg":  # self-action
            num += 1
            x = X[it["from"]]
            lines = wrap(it["text"], min(250, max(col * 1.6, 180)), 11.5)
            tw = max(text_width(line, 11.5) for line in lines)
            pad = 14 if seq.get("autonumber") else 0
            w = tw + 24 + pad
            cx = clampx(x, w)
            h = len(lines) * 13.5 + 12
            bad = bool(warn_re.search(it["text"]))
            g = [f'<g class="sq-i sq-s{" warn" if bad else ""}" data-step="{idx}" data-x1="{_f(x)}" data-x2="{_f(x)}" data-y="{_f(y + h / 2 + 2)}">',
                 f'<rect x="{_f(cx - w / 2)}" y="{_f(y + 2)}" width="{_f(w)}" height="{_f(h)}" rx="7"/>']
            for i, line in enumerate(lines):
                g.append(f'<text class="sq-l" x="{_f(cx + pad / 2)}" y="{_f(y + 2 + 15.5 + i * 13.5)}" text-anchor="middle">{esc(line)}</text>')
            if seq.get("autonumber"):
                bx = cx - w / 2
                g.append(f'<circle class="sq-num" cx="{_f(bx)}" cy="{_f(y + 2 + h / 2)}" r="9"/><text class="sq-nt" x="{_f(bx)}" y="{_f(y + 2 + h / 2 + 3.6)}" text-anchor="middle">{num}</text>')
            g.append("</g>")
            elems.append("".join(g))
            steps.append({"k": f"Step {num}" if seq.get("autonumber") else f"Action {idx + 1}", "d": f"{names[it['from']]}: {it['text']}", "w": bad})
            for s in stack:
                s["xs"] += [cx - w / 2, cx + w / 2]
            y += h + 14
        elif k == "note":
            xa, xb = X[it["from"]], X[it["to"]]
            lo, hi = min(xa, xb), max(xa, xb)
            if it["placement"] == "over":
                if lo == hi:
                    w0 = min(max(col * 1.5, 200), 300)
                    nx0, nx1 = lo - w0 / 2, lo + w0 / 2
                else:
                    nx0, nx1 = lo - min(col / 2 - 8, 70), hi + min(col / 2 - 8, 70)
            elif it["placement"] == "right":
                nx0, nx1 = lo + 12, lo + 12 + min(240, col * 1.4)
            else:
                nx0, nx1 = lo - 12 - min(240, col * 1.4), lo - 12
            nx0, nx1 = max(margin, nx0), min(SQ_W - margin, nx1)
            lines = wrap(it["text"], nx1 - nx0 - 18, 11.5)
            h = len(lines) * 13.5 + 12
            bad = bool(warn_re.search(it["text"]))
            g = [f'<g class="sq-i sq-n{" warn" if bad else ""}" data-step="{idx}" data-y="{_f(y + h / 2)}">',
                 f'<rect x="{_f(nx0)}" y="{_f(y + 2)}" width="{_f(nx1 - nx0)}" height="{_f(h)}" rx="6"/>']
            for i, line in enumerate(lines):
                g.append(f'<text class="sq-l" x="{_f((nx0 + nx1) / 2)}" y="{_f(y + 2 + 15.5 + i * 13.5)}" text-anchor="middle">{esc(line)}</text>')
            g.append("</g>")
            elems.append("".join(g))
            who = names[it["from"]] + ("" if it["from"] == it["to"] else " and " + names[it["to"]])
            steps.append({"k": "Note", "d": f"Over {who}: {it['text']}", "w": bad})
            for s in stack:
                s["xs"] += [nx0, nx1]
            y += h + 14
    H = y + 14
    out = [f'<svg class="sq-svg" viewBox="0 0 {SQ_W} {_f(H)}" role="img" aria-label="{esc(aria)}">',
           f'<defs><marker id="{name}-a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7.5" markerHeight="7.5" orient="auto-start-reverse">'
           f'<path class="sq-ah" d="M0,0 L10,5 L0,10 z"/></marker>'
           f'<marker id="{name}-x" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="9" markerHeight="9" orient="auto">'
           f'<path class="sq-ax" d="M1,1 L9,9 M9,1 L1,9"/></marker></defs>']
    for a, ml, sl in heads:
        x = X[a["id"]]
        out.append(f'<line class="sq-life" x1="{_f(x)}" y1="{_f(top + max_h)}" x2="{_f(x)}" y2="{_f(H - 6)}"/>')
    for f in frames:
        xs = f["xs"] or [left, SQ_W - left]
        fx0, fx1 = max(margin - 6, min(xs) - 22), min(SQ_W - margin + 6, max(xs) + 22)
        out.append(f'<g class="sq-frame"><rect x="{_f(fx0)}" y="{_f(f["y"])}" width="{_f(fx1 - fx0)}" height="{_f(f["y2"] - f["y"])}" rx="6"/>')
        tag = f["kind"]
        tw = text_width(tag, 11, True) + 14
        out.append(f'<path class="sq-tab" d="M{_f(fx0)},{_f(f["y"] + 6)} q0,-6 6,-6 h{_f(tw - 6)} v14 l-6,6 h{_f(-tw)} z"/>'
                   f'<text class="sq-ft" x="{_f(fx0 + 7)}" y="{_f(f["y"] + 14)}">{esc(tag)}</text>')
        if f["text"]:
            out.append(f'<text class="sq-fc" x="{_f(fx0 + tw + 8)}" y="{_f(f["y"] + 14)}">[{esc(f["text"])}]</text>')
        for ey, et in f["elses"]:
            out.append(f'<line class="sq-else" x1="{_f(fx0)}" y1="{_f(ey)}" x2="{_f(fx1)}" y2="{_f(ey)}"/>')
            out.append(f'<text class="sq-fc" x="{_f(fx0 + 8)}" y="{_f(ey + 16)}">[{esc(et or "else")}]</text>')
        out.append("</g>")
    for a, ml, sl in heads:
        x = X[a["id"]]
        h = max_h
        out.append(f'<g class="sq-head"><rect x="{_f(x - card_w / 2)}" y="{top}" width="{_f(card_w)}" height="{_f(h)}" rx="9"/>')
        block = len(ml) * 15.5 + len(sl) * 13.5
        ty = top + (h - block) / 2 + 11.5
        for i, line in enumerate(ml):
            out.append(f'<text class="sq-hn" x="{_f(x)}" y="{_f(ty + i * 15.5)}" text-anchor="middle">{esc(line)}</text>')
        for i, line in enumerate(sl):
            out.append(f'<text class="sq-hs" x="{_f(x)}" y="{_f(ty + len(ml) * 15.5 + i * 13.5)}" text-anchor="middle">{esc(line)}</text>')
        out.append("</g>")
    out.extend(elems)
    out.append('<circle class="sq-dot" r="6" visibility="hidden"/></svg>')
    nmsg = sum(1 for s in steps if s["k"] != "Note")
    intro = intro or (f"{nmsg} {'steps' if nmsg != 1 else 'step'} between {n} participants"
                      f"{', with ' + str(len(steps) - nmsg) + (' note' if len(steps) - nmsg == 1 else ' notes') if len(steps) > nmsg else ''}. "
                      "Press <strong>Step through</strong> to follow the exchange one message at a time; "
                      "highlighted steps in amber are error or attack paths.")
    if not any(s["w"] for s in steps):
        intro = intro.replace("; highlighted steps in amber are error or attack paths.", ".")
    controls = ('<button class="btn" type="button" data-act="prev" aria-label="Previous step">◀</button>'
                '<button class="btn primary" type="button" data-act="play">Step through</button>'
                '<button class="btn" type="button" data-act="next" aria-label="Next step">▶</button>'
                '<button class="btn" type="button" data-act="all">Show all</button>')
    body = f'    <div class="gf-scroll">{"".join(out)}</div>\n    <div class="panel" aria-live="polite"></div>'
    script = f'\n  Book.seqFig("fig-{name}", {json.dumps({"steps": steps, "intro": intro}, ensure_ascii=False)});\n  '
    return frame(name, badge, title, controls, body, script)
