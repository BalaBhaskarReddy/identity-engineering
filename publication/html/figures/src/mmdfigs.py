"""Mermaid blocks -> interactive HTML figures in the book's style (HTML edition only; Mermaid stays the print source).

Pipeline:
  1. node publication/html/figures/src/mmd_extract.mjs     (parses with Mermaid, lays out flowcharts with dagre)
       -> figures/src/mermaid_figs.json                       (committed; re-run only after a Mermaid block changes)
  2. python3 publication/html/figures/src/mmdfigs.py         (renders figures/chNN-mmd-K.html and inserts
       <!-- html-figure: chNN-mmd-K --> directly after each Mermaid block that has no figure yet)
     python3 .../mmdfigs.py --check                           (fails if a block changed since extraction, or a
                                                               figure or directive is missing)
     python3 .../mmdfigs.py ch14-mmd-1 ...                    (render selected figures only)
Per-figure layout options live in figures/src/mmd_layout.json (dagre options for step 1; "place" for hand-placed
node centres and "routes" for explicit edge routes, applied in step 2). The state diagram of Chapter 13 is drawn
from hand-authored data below (STATE_FIGS).
"""
import hashlib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from diagram import auto_route, clip_diamond, clip_rect, render_graph, render_seq, wrap, text_width  # noqa: E402

SRC = Path(__file__).resolve().parent
FIGS = SRC.parent
ROOT = SRC.parents[3]
DATA = SRC / "mermaid_figs.json"
LAYOUT = SRC / "mmd_layout.json"


def first_sentence(cap):
    cap = cap or ""
    depth, s = 0, cap
    for i, c in enumerate(cap):
        depth += (c == "(") - (c == ")")
        if depth == 0 and c in ".;" and (i + 1 == len(cap) or cap[i + 1] == " ") and not re.search(r"\b(e\.g|i\.e|vs|cf)$", cap[:i]):
            s = cap[:i]
            break
    s = s.rstrip(".;")
    if len(s) > 110:  # keep the figure head short; the full caption follows the figure
        for sep in (": ", " — ", " ("):
            depth = 0
            for i in range(len(s)):
                depth += (s[i] == "(") - (s[i] == ")")
                if depth == 0 and s.startswith(sep, i) and i > 15:
                    return s[:i].replace("*", "")
            

    s = re.sub(r"`([^`]*)`", r"\1", s)
    return s.replace("*", "")


def badge(rec):
    return "Interactive figure " + rec["figure"].split(" ", 1)[1] if rec.get("figure") else "Interactive figure"


def _orth(a, b, sides):
    """Orthogonal route leaving box a by side sides[0] and entering box b by side sides[1] (l, r, t, b)."""
    from diagram import port
    m = re.match(r"([lrtb])([0-9.]*)([lrtb])([0-9.]*)$", sides)
    s1, f1, s2, f2 = m.group(1), float(m.group(2) or 0.5), m.group(3), float(m.group(4) or 0.5)
    p1, p2 = port(a, s1, f1), port(b, s2, f2)
    if s1 in "lr" and s2 in "tb":
        return [p1, [p2[0], p1[1]], p2]
    if s1 in "tb" and s2 in "lr":
        return [p1, [p1[0], p2[1]], p2]
    if s1 in "lr":
        mx = (p1[0] + p2[0]) / 2
        return [p1, [mx, p1[1]], [mx, p2[1]], p2]
    my = (p1[1] + p2[1]) / 2
    return [p1, [p1[0], my], [p2[0], my], p2]


def _gtitle_extra(g):
    from diagram import group_title_lines
    return len(group_title_lines(g["title"], g["w"])) - 1


def flow_model(rec, ovr):
    f = rec["flow"]
    nodes, edges, groups = [], [], []
    place, size = ovr.get("place", {}), ovr.get("size", {})
    routes, sides, labels, texts = ovr.get("routes", {}), ovr.get("sides", {}), ovr.get("labels", {}), ovr.get("text", {})
    horiz = f["dir"] in ("LR", "RL")
    for n in f["nodes"]:
        cls = []
        shape = {"square": "rect", "round": "rect", "diamond": "diamond", "lean_right": "lean_right", "lean_left": "lean_left",
                 "stadium": "stadium", "circle": "circle"}.get(n["shape"], "rect")
        if shape in ("lean_right", "lean_left") or "attack" in n["classes"]:
            cls.append("warn")
        if shape == "diamond":
            cls.append("decision")
        x, y = place.get(n["id"], [n["x"], n["y"]])
        w, h = size.get(n["id"], [n["w"], n["h"]])
        nodes.append(dict(id=n["id"], x=x, y=y, w=w, h=h, lines=n["lines"], shape=shape, cls=cls, title=" ".join(n["lines"]),
                          parent=n.get("parent")))
    by = {n["id"]: n for n in nodes}
    for g in f["groups"]:
        pad = 0 if place else 10  # dagre leaves little room for the boundary title
        groups.append(dict(id=g["id"], title=g["title"], x=g["x"], y=g["y"] - pad, w=g["w"], h=g["h"] + pad, parent=g.get("parent")))
    if place:  # recompute trust-boundary boxes around their (moved) members, innermost first
        gb = {g["id"]: g for g in groups}

        def members(gid):
            out = [n for n in nodes if n["parent"] == gid]
            for g in groups:
                if g.get("parent") == gid:
                    out += members(g["id"])
            return out
        for g in groups:
            ms = members(g["id"])
            if ms and g["id"] not in ovr.get("groups", {}):
                x0 = min(n["x"] - n["w"] / 2 for n in ms) - 14
                x1 = max(n["x"] + n["w"] / 2 for n in ms) + 14
                y0 = min(n["y"] - n["h"] / 2 for n in ms) - 28
                y1 = max(n["y"] + n["h"] / 2 for n in ms) + 12
                g.update(x=x0, y=y0, w=x1 - x0, h=y1 - y0)
        for gid, box in ovr.get("groups", {}).items():
            gb[gid].update(dict(zip(("x", "y", "w", "h"), box)))
    gbox = {g["id"]: dict(id=g["id"], x=g["x"] + g["w"] / 2, y=g["y"] + g["h"] / 2, w=g["w"], h=g["h"], shape="rect", cls=[]) for g in groups}
    order = sorted(nodes, key=lambda n: (n["x"] if horiz else n["y"]))
    ranks = sorted(set(round((n["x"] if horiz else n["y"]) / 20) for n in nodes))
    for n in order:
        n["delay"] = min(ranks.index(round((n["x"] if horiz else n["y"]) / 20)) * 110, 1400)
    seen = {}
    for e in f["edges"]:
        key = f"{e['from']}>{e['to']}"
        seen[key] = seen.get(key, 0) + 1
        if seen[key] > 1:
            key += f"#{seen[key]}"
        a = by.get(e["from"]) or gbox.get(e["from"])
        b = by.get(e["to"]) or gbox.get(e["to"])
        pts = [list(p) for p in e["points"]]
        smooth = not place
        if key in routes:
            pts = routes[key]
            smooth = False
        elif key in sides:
            pts = _orth(a, b, sides[key])
            smooth = False
        elif place and ovr.get("curves") and abs(a["x"] - b["x"]) > (a["w"] + b["w"]) / 2:
            s = 1 if b["x"] > a["x"] else -1
            p1, p2 = [a["x"] + s * a["w"] / 2, a["y"]], [b["x"] - s * b["w"] / 2, b["y"]]
            mx = (p1[0] + p2[0]) / 2
            pts = [p1, [mx, p1[1]], [mx, p2[1]], p2]
            smooth = True
        elif place:
            pts = auto_route(a, b)
        if smooth and len(pts) >= 2:
            for end, node, nxt in ((0, a, 1), (-1, b, -2)):
                if node["shape"] == "diamond":
                    pts[end] = list(clip_diamond(node["x"], node["y"], node["w"], node["h"], pts[nxt][0], pts[nxt][1]))
        cls = ["warn"] if "warn" in a["cls"] else []
        style = {"dotted": "dotted", "thick": "thick"}.get(e["stroke"], "solid")
        arrow = {"arrow_open": "none", "double_arrow_point": "both"}.get(e["type"], "end")
        lines = texts.get(key, e["lines"])
        lab = labels.get(key, e.get("label") if (smooth and not place) else None)
        d = max(by[x]["delay"] if x in by else 0 for x in (e["from"], e["to"]))
        edges.append(dict(id=e["id"], **{"from": e["from"], "to": e["to"]}, points=pts, smooth=smooth, lines=lines, label=lab,
                          style=style, arrow=arrow, cls=cls, delay=d))
    from diagram import label_point
    lab_boxes = []
    for e in edges:
        if e["lines"]:
            if not e["label"]:
                e["label"] = label_point(e["points"])
            lw = max(text_width(s, 11) for s in e["lines"]) / 2 + 4
            lab_boxes.append((e["label"][0] - lw, e["label"][0] + lw))
    if True:
        xs = [n["x"] - n["w"] / 2 for n in nodes] + [g["x"] for g in groups] + [p[0] for e in edges for p in e["points"]] + [a for a, b in lab_boxes]
        ys = [n["y"] - n["h"] / 2 for n in nodes] + [g["y"] - 13 * _gtitle_extra(g) for g in groups] + [p[1] for e in edges for p in e["points"]]
        dx, dy = 12 - min(xs), 12 - min(ys)
        for n in nodes:
            n["x"] += dx
            n["y"] += dy
        for g in groups:
            g["x"] += dx
            g["y"] += dy
        for e in edges:
            e["points"] = [[p[0] + dx, p[1] + dy] for p in e["points"]]
            if e["label"]:
                e["label"] = [e["label"][0] + dx, e["label"][1] + dy]
        W = max([n["x"] + n["w"] / 2 for n in nodes] + [g["x"] + g["w"] for g in groups] + [p[0] for e in edges for p in e["points"]]
                + [max(text_width(s, 11) for s in e["lines"]) / 2 + 4 + e["label"][0] for e in edges if e["lines"]]) + 12
        H = max([n["y"] + n["h"] / 2 for n in nodes] + [g["y"] + g["h"] for g in groups] + [p[1] for e in edges for p in e["points"]]) + 12
    return dict(w=ovr.get("w", W), h=ovr.get("h", H), nodes=nodes, edges=edges, groups=groups)


def flow_fig(rec, ovr):
    m = flow_model(rec, ovr)
    title = first_sentence(rec["caption"])
    aria = (f"Diagram: {title}. Elements: " + "; ".join(n["title"] for n in m["nodes"]))[:900]
    intro = ("Hover over, tap or tab to any box to trace what it connects to; the connections are listed here. "
             + ("Amber boxes are attack points. " if any("warn" in n["cls"] for n in m["nodes"]) else ""))
    return render_graph(rec["name"], badge(rec), title, aria, m, intro=intro)


def seq_fig(rec):
    title = first_sentence(rec["caption"])
    names = ", ".join(a["label"] for a in rec["seq"]["actors"])
    aria = f"Sequence diagram: {title}. Participants: {names}."
    return render_seq(rec["name"], badge(rec), title, aria, rec["seq"])


# ---------------------------------------------------------------- hand-authored state diagram (Figure 13.3)

def ch13_state(rec):
    def st(i, x, y, label, w=128, h=44, shape="stadium", cls=None):
        return dict(id=i, x=x, y=y, w=w, h=h, lines=wrap(label, w - 16), shape=shape, cls=cls or [], title=label)
    nodes = [st("start", 40, 150, "start", 20, 20, "start"),
             st("Active", 230, 150, "Active", 150, 46),
             st("Rotated", 560, 60, "Rotated", 150, 46),
             st("Revoked", 560, 250, "Revoked", 150, 46, cls=["warn"]),
             st("Expired", 230, 330, "Expired", 150, 46),
             st("end1", 820, 250, "end", 24, 24, "end"),
             st("end2", 560, 400, "end", 24, 24, "end")]
    for n in nodes:
        if n["shape"] in ("start", "end"):
            n["lines"] = []
    nodes[0]["title"] = "Start"
    nodes[5]["title"] = nodes[6]["title"] = "End"
    by = {n["id"]: n for n in nodes}

    def ed(i, a, b, label, pts, lab=None, cls=None, ww=170):
        return dict(id=i, **{"from": a, "to": b}, points=pts, lines=wrap(label, ww, 11) if label else [], label=lab, cls=cls or [])
    A, R, V, X = by["Active"], by["Rotated"], by["Revoked"], by["Expired"]
    edges = [
        ed("e0", "start", "Active", "code redeemed (family created)", [[50, 150], [155, 150]], [98, 120], ww=90),
        ed("e1", "Active", "Rotated", "refresh used, new token issued", [[190, 127], [190, 50], [485, 50]], [340, 38]),
        ed("e2", "Rotated", "Active", "new token in family is current", [[485, 72], [270, 72], [270, 127]], [385, 90]),
        ed("e3", "Rotated", "Revoked", "old token presented again (reuse)", [[560, 83], [560, 227]], [640, 150], cls=["warn"]),
        ed("e4", "Active", "Revoked", "logout, user disabled, consent withdrawn, RFC 7009 revocation", [[260, 173], [260, 250], [485, 250]], [380, 222]),
        ed("e5", "Active", "Expired", "absolute lifetime reached", [[200, 173], [200, 307]], [128, 240]),
        ed("e6", "Revoked", "end1", "", [[635, 250], [808, 250]]),
        ed("e7", "Expired", "end2", "", [[305, 330], [380, 330], [380, 400], [548, 400]]),
        ed("e8", "Revoked", "end2", "", [[560, 273], [560, 388]]),
    ]
    descs = {"Active": "The family's current refresh token can be used once.", "Rotated": "The presented token was exchanged; a new token in the same family is issued and becomes current.",
             "Revoked": "The whole family is invalid: every token in it, including the newest, is refused.", "Expired": "The family's absolute lifetime has passed; the user must authenticate again."}
    for n in nodes:
        n["desc"] = descs.get(n["id"], "")
        n["delay"] = int(n["x"] / 900 * 900)
    for e in edges:
        e["delay"] = max(by[e["from"]]["delay"], by[e["to"]]["delay"])
    m = dict(w=880, h=430, nodes=nodes, edges=edges, groups=[])
    title = first_sentence(rec["caption"])
    aria = ("State diagram of a refresh-token family: created Active when the code is redeemed; Active to Rotated when a refresh "
            "is used; Rotated back to Active when the new token is current; Rotated to Revoked when an old token is presented again; "
            "Active to Revoked on logout, user disablement, consent withdrawal or RFC 7009 revocation; Active to Expired at the "
            "absolute lifetime. Revoked and Expired are final.")
    return render_graph(rec["name"], badge(rec), title, aria, m,
                        intro="Hover over or tap a state to see its meaning and transitions. Reuse of an old token (amber) revokes the whole family.")


STATE_FIGS = {"ch13-mmd-2": ch13_state}


# ---------------------------------------------------------------- driver

def blocks_in(path):
    txt = path.read_text()
    return txt, list(re.finditer(r"```mermaid\n(.*?)```(\s*\n<!-- html-figure: ([\w-]+) -->)?", txt, re.S))


def insert_directives(recs):
    changed = 0
    for file in sorted({r["file"] for r in recs if not r.get("existing")}):
        p = ROOT / file
        txt, ms = blocks_in(p)
        ch = p.name.split("-")[0]
        for k, m in reversed(list(enumerate(ms, 1))):
            name = f"{ch}-mmd-{k}"
            if m.group(3):
                continue
            pos = m.end(0)
            txt = txt[:pos] + f"\n<!-- html-figure: {name} -->" + txt[pos:]
            changed += 1
        p.write_text(txt)
    return changed


def check(recs):
    bad = []
    byname = {r["name"]: r for r in recs}
    for p in sorted(list((ROOT / "chapters").rglob("ch*.md")) + list((ROOT / "appendices").glob("app?-*.md"))):
        if p.name.endswith("-review.md"):
            continue
        ch = p.name.split("-")[0]
        _, ms = blocks_in(p)
        for k, m in enumerate(ms, 1):
            name = f"{ch}-mmd-{k}"
            h = hashlib.sha1(m.group(1).encode()).hexdigest()[:12]
            r = byname.get(name)
            if not r:
                bad.append(f"{name}: not extracted (run mmd_extract.mjs)")
                continue
            if r["hash"] != h:
                bad.append(f"{name}: Mermaid source changed since extraction (run mmd_extract.mjs, then mmdfigs.py)")
            fig = m.group(3)
            if not fig:
                bad.append(f"{name}: no html-figure directive")
            elif not (FIGS / f"{fig}.html").exists():
                bad.append(f"{name}: figure {fig}.html missing")
    return bad


def main(argv):
    recs = json.loads(DATA.read_text())
    if "--check" in argv:
        bad = check(recs)
        print("\n".join(bad) if bad else f"mermaid figures up to date ({len(recs)} blocks)")
        return 1 if bad else 0
    ovr = json.loads(LAYOUT.read_text()) if LAYOUT.exists() else {}
    only = [a for a in argv if not a.startswith("-")]
    counts = {}
    for r in recs:
        if r.get("existing") or (only and r["name"] not in only):
            continue
        o = ovr.get(r["name"], {})
        if r["name"] in STATE_FIGS:
            doc = STATE_FIGS[r["name"]](r)
        elif "flow" in r:
            doc = flow_fig(r, o)
        elif "seq" in r:
            doc = seq_fig(r)
        else:
            print("skipped (no renderer):", r["name"], r.get("type"))
            continue
        (FIGS / f"{r['name']}.html").write_text(doc)
        counts[r.get("type")] = counts.get(r.get("type"), 0) + 1
    n = insert_directives(recs) if not only else 0
    print("rendered", counts, "directives inserted:", n)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
