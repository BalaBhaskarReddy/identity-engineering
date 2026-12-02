"""Renumber Figures, Tables and Listings of each chapter into reading order after restructuring.
Updates the chapter, references from other chapters, and the badges of interactive figure files."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
chapters = [p for p in ROOT.glob("chapters/**/ch*.md") if "review" not in p.name]
global_maps = {}
for p in chapters:
    t = p.read_text()
    m = re.search(r'(?m)^chapter: "?([0-9A]+)"?', t)
    if not m:
        continue
    ch = re.escape(m.group(1))
    for kind in ("Figure", "Table", "Listing"):
        caps = re.findall(rf"(?m)^\*{kind} ({ch}\.\d+) —", t)
        seen = []
        for c in caps:
            if c not in seen:
                seen.append(c)
        mapping = {old: f"{m.group(1)}.{i}" for i, old in enumerate(seen, 1) if old != f"{m.group(1)}.{i}"}
        if not mapping:
            continue
        print(p.name, kind, mapping)
        t = re.sub(rf"\b{kind} ({ch}\.\d+)\b", lambda x: f"{kind} {mapping.get(x.group(1), x.group(1))}", t)
        global_maps[(kind, m.group(1))] = mapping
        if kind == "Figure":
            for fig in re.findall(r"<!-- html-figure: ([\w-]+) -->", t):
                fp = ROOT / "publication/html/figures" / f"{fig}.html"
                ft = fp.read_text()
                ft2 = re.sub(rf"Interactive figure ({ch}\.\d+)", lambda x: f"Interactive figure {mapping.get(x.group(1), x.group(1))}", ft)
                if ft2 != ft:
                    fp.write_text(ft2)
    p.write_text(t)
# references from other chapters ("Chapter 2, Figure 2.3")
for p in chapters:
    t = p.read_text()
    own = re.search(r'(?m)^chapter: "?([0-9A]+)"?', t)
    n = t
    for (kind, ch), mapping in global_maps.items():
        if own and own.group(1) == ch:
            continue
        n = re.sub(rf"\b{kind} ({re.escape(ch)}\.\d+)\b", lambda x: f"{kind} {mapping.get(x.group(1), x.group(1))}", n)
    if n != t:
        p.write_text(n)
        print("cross-refs updated:", p.name)
