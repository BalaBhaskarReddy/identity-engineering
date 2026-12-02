"""Restructure a chapter into the ten-part philosophy (EDITORIAL_GUIDELINES §3).

Usage: python3 tools/restructure.py plans/chNN.py      (plan module defines PLAN)
       python3 tools/restructure.py --rewrite-refs       (apply the saved global map to other files)

PLAN = {
  "file": "chapters/.../chNN-....md",
  "ch": "8",                      # chapter prefix used in section numbers
  "version": "0.2.0", "status": "TECHNICAL REVIEW",
  "front": ["8.1", "8.2"],       # become unnumbered "Chapter overview", "Learning objectives"
  "back":  ["8.13", "8.14"],     # become unnumbered back matter
  "parts": [ [source, ...] x 10 ] # sources per part, in order (Why .. Practice)
  "new": {"key": "markdown"},    # new blocks; '### Title' headings inside are numbered; text before them is intro
}
Sources: "8.3" (section with its children, demoted one level), "8.5=" (section body becomes the part intro,
children become the part's subsections), "8.5:intro" (only the body before the first child), "NEW:key".
References inside NEW blocks are written as {{8.4.2}} (new numbers) and resolved last.
"""
from __future__ import annotations

import importlib.util
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAPFILE = ROOT / "tools" / "section-map.json"
PARTS = ["Why", "Foundations", "Mental models", "Mechanics", "End-to-end flows", "Failure modes",
         "Trade-offs", "Production reality", "Security", "Practice"]
HEAD = re.compile(r"^(#{2,4}) (\d+A?(?:\.\d+)+)\.?\s+(.*)$")
NUM = r"\d+A?\.\d+(?:\.\d+)*"
REF = re.compile(rf"((?:Sections?|§§?)\s*)({NUM}(?:\s*(?:,|and|or|to|–|-)\s*{NUM})*)")


def parse(text: str):
    lines = text.split("\n")
    pre, blocks, order, cur = [], {}, [], None
    for ln in lines:
        m = HEAD.match(ln)
        if m:
            cur = m.group(2)
            blocks[cur] = {"level": len(m.group(1)), "title": m.group(3), "body": [], "children": []}
            order.append(cur)
            parent = cur.rsplit(".", 1)[0]
            if parent in blocks and blocks[parent]["level"] < blocks[cur]["level"]:
                blocks[parent]["children"].append(cur)
        elif cur is None:
            pre.append(ln)
        else:
            blocks[cur]["body"].append(ln)
    return pre, blocks, order


def descendants(blocks, bid):
    out = []
    for c in blocks[bid]["children"]:
        out.append(c)
        out.extend(descendants(blocks, c))
    return out


def rewrite_refs(text: str, mapping: dict) -> str:
    def one(m):
        nums = re.sub(NUM, lambda n: mapping.get(n.group(0), n.group(0)), m.group(2))
        return m.group(1) + nums
    return REF.sub(one, text)


def run(plan_path: str):
    spec = importlib.util.spec_from_file_location("plan", plan_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    P = mod.PLAN
    path = ROOT / P["file"]
    pre, blocks, order = parse(path.read_text())
    ch, out, mapping, used = P["ch"], [], {}, set()

    def emit_block(bid, new_num, level):
        b = blocks[bid]
        mapping[bid] = new_num
        used.add(bid)
        out.append(f"{'#' * level} {new_num} {b['title']}")
        out.extend(b["body"])
        for k, c in enumerate(b["children"], 1):
            emit_block(c, f"{new_num}.{k}", level + 1)

    def emit_new(key, part_num, counter):
        text = P["new"][key].strip("\n")
        for ln in text.split("\n"):
            m = re.match(r"^### (?!\d)(.*)$", ln)
            if m:
                counter[0] += 1
                out.append(f"### {part_num}.{counter[0]} {m.group(1)}")
            else:
                out.append(ln)
        out.append("")

    # front matter and title
    fm = "\n".join(pre)
    fm = re.sub(r"(?m)^version: .*$", f"version: {P['version']}", fm, count=1)
    fm = re.sub(r"(?m)^status: .*$", f"status: {P['status']}", fm, count=1)
    if "structure:" not in fm:
        fm = fm.replace("\n---\n", "\nstructure: ten-part\n---\n", 1) if fm.count("---") >= 2 else fm
    out.append(fm.rstrip("\n"))
    out.append("")
    for bid in P["front"]:
        b = blocks[bid]; used.add(bid); mapping[bid] = "front"
        out.append(f"## {b['title']}")
        out.extend(b["body"])
    for i, sources in enumerate(P["parts"], 1):
        part_num = f"{ch}.{i}"
        out.append(f"## {part_num} {PARTS[i - 1]}")
        out.append("")
        counter = [0]
        for src in sources:
            if src.startswith("NEW:"):
                emit_new(src[4:], part_num, counter)
            elif src.endswith("="):
                bid = src[:-1]; b = blocks[bid]; used.add(bid); mapping[bid] = part_num
                out.extend(b["body"])
                for c in b["children"]:
                    counter[0] += 1
                    emit_block(c, f"{part_num}.{counter[0]}", 3)
            elif src.endswith(":intro"):
                bid = src[:-6]; used.add(bid); mapping.setdefault(bid, part_num)
                out.extend(blocks[bid]["body"])
            else:
                counter[0] += 1
                emit_block(src, f"{part_num}.{counter[0]}", 3)
    for bid in P["back"]:
        b = blocks[bid]; used.add(bid); mapping[bid] = "back"
        out.append(f"## {b['title']}")
        out.extend(b["body"])
    missing = [b for b in order if b not in used and not any(b in descendants(blocks, u) for u in used)]
    if missing:
        sys.exit(f"unplaced sections: {missing}")
    text = "\n".join(out)
    text = re.sub(r"\n{3,}", "\n\n", text)
    clean = {k: v for k, v in mapping.items() if v not in ("front", "back")}
    text = rewrite_refs(text, clean)
    text = re.sub(r"\{\{(" + NUM + r")\}\}", r"\1", text)
    path.write_text(text.rstrip("\n") + "\n")
    gm = json.loads(MAPFILE.read_text()) if MAPFILE.exists() else {}
    gm.update(clean)
    MAPFILE.write_text(json.dumps(gm, indent=1, sort_keys=True))
    print(f"{path.name}: {len(clean)} sections renumbered")


def rewrite_others():
    mapping = json.loads(MAPFILE.read_text())
    targets = [p for p in ROOT.glob("chapters/**/*.md") if not re.search(r"review", p.name)]
    targets += list(ROOT.glob("labs/**/README.md")) + list(ROOT.glob("labs/**/*.py"))
    targets += [ROOT / "RESEARCH_REGISTER.md", ROOT / "CROSS_REFERENCES.md"]
    for p in targets:
        if not p.exists():
            continue
        t = p.read_text()
        m = re.search(r'(?m)^chapter: "?([0-9A]+)"?', t) if p.suffix == ".md" and "chapters" in p.parts else None
        own = m.group(1) + "." if m else None        # a restructured chapter's own numbers are already new
        mp = {k: v for k, v in mapping.items() if not (own and k.startswith(own))}
        n = rewrite_refs(t, mp)
        if n != t:
            p.write_text(n)
            print("refs updated:", p.relative_to(ROOT))


if __name__ == "__main__":
    if sys.argv[1] == "--rewrite-refs":
        rewrite_others()
    else:
        run(sys.argv[1])
