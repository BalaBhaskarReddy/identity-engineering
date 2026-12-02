"""Number and caption every table in the chapters (QUALITY_CHECKLIST: "Figures, tables and listings are numbered and
captioned"), in reading order per chapter, and rewrite every "Table N.M" reference to match.

  python3 tools/number_tables.py --dry-run    show the plan (renumberings and generated captions)
  python3 tools/number_tables.py --apply      write the changes

Uncaptioned tables inside <!-- static-only --> blocks are print fallbacks of figures and are not numbered;
captioned ones there are numbered tables and keep their place. Code fences are skipped
when finding tables but are included when rewriting references (listings quote lab sources, which are rewritten too).
Not rewritten: archive/, *review*.md, PROGRESS.md and RESUME_NOTES.md (historical records).
"""
import re, sys, pathlib, collections
BOOK = pathlib.Path(__file__).resolve().parent.parent
NUM = r"\d{1,2}A?"
SEP = re.compile(r"^\|[\s:|-]+\|$")
CAP = re.compile(r"^\*Table (" + NUM + r")\.(\d+)\s+—\s+(.*)\*\s*$")

def chapter_files():
    for p in sorted((BOOK / "chapters").rglob("ch*.md")):
        if "review" not in p.name: yield p

def chap_id(text):
    m = re.search(r'^chapter:\s*"?(' + NUM + r')"?', text, re.M); return m.group(1).upper()

def heading_title(h):
    return re.sub(r"^#+\s+(" + NUM + r"(?:\.\d+)*)?\s*", "", h).strip().rstrip(".")

def plan(path):
    text = path.read_text(); cid = chap_id(text); lines = text.split("\n")
    in_code = in_static = False; fm_end = None; heading = ""; tables = []; i = 0
    if lines[0] == "---":
        fm_end = lines.index("---", 1)
    i = (fm_end or -1) + 1
    while i < len(lines):
        l = lines[i]
        if l.startswith("```"): in_code = not in_code; i += 1; continue
        if "<!-- static-only -->" in l: in_static = True
        if "<!-- /static-only -->" in l: in_static = False
        if in_code: i += 1; continue
        if re.match(r"^#{2,4} ", l): heading = l
        if l.startswith("|") and i + 1 < len(lines) and SEP.match(lines[i + 1]):
            j = i
            while j < len(lines) and lines[j].startswith("|"): j += 1
            cap_idx = None
            for k in range(j, min(j + 3, len(lines))):
                if lines[k].strip():
                    if CAP.match(lines[k]): cap_idx = k
                    break
            if cap_idx is None:
                for k in range(i - 1, max(i - 4, -1), -1):
                    if lines[k].strip():
                        if CAP.match(lines[k]): cap_idx = k
                        break
            header = [c.strip() for c in l.strip().strip("|").split("|")]
            # Inside a print-only block an uncaptioned table is a figure's fallback (not numbered); a captioned one is a
            # numbered table (e.g. Table 61.5, the static form of Figure 61.2) and keeps its place in the sequence.
            if not (in_static and cap_idx is None):
                tables.append({"start": i, "end": j, "cap": cap_idx, "heading": heading, "header": header})
            i = j; continue
        i += 1
    return cid, lines, tables

GENERIC = {
    "security": "Security considerations", "decisions": "Design decisions", "official references": "Official references",
    "key terms": "Key terms", "core terminology": "Core terminology", "operational failure modes": "Operational failure modes",
    "common mistakes": "Common mistakes", "failure modes": "Failure modes", "trade-offs": "Trade-offs",
    "summary": "Summary", "mechanics": "Mechanics", "foundations": "Foundations", "production reality": "Production reality",
    "when not to use it": "When not to use it", "comparison": "Comparison", "end-to-end flows": "End-to-end flows",
}
def caption_for(t, same_heading_count, chapter_title):
    head = heading_title(t["heading"]) or "Summary"
    key = head.lower()
    if t["header"] and t["header"][0].lower().startswith("threat"): base = f"Threats and controls — {chapter_title}"
    elif key in GENERIC: base = f"{GENERIC[key]} — {chapter_title}"
    else: base = head
    if same_heading_count > 1:
        cols = [c for c in t["header"] if c][:3]
        base += " (" + ", ".join(c[0].lower() + c[1:] if c[:1].isupper() and not c[1:2].isupper() else c for c in cols) + ")"
    return base[0].upper() + base[1:]

def build():
    """Pass 1: number every table and collect old->new for existing captions. Pass 2 (compose) needs the full map."""
    renum = {}; plans = {}
    for p in chapter_files():
        cid, lines, tables = plan(p)
        title = re.search(r'^title:\s*"?([^"\n]+)"?', "\n".join(lines[:15]), re.M).group(1)
        for n, t in enumerate(tables, 1):
            t["n"] = f"{cid}.{n}"
            if t["cap"] is not None:
                m = CAP.match(lines[t["cap"]]); renum[f"{m.group(1).upper()}.{m.group(2)}"] = t["n"]
        plans[p] = (cid, lines, tables, title)
    return renum, plans

def compose(lines, tables, title, changed):
    """References rewritten on the original text (caption lines excluded), then captions set, then new ones inserted."""
    new = [l if CAP.match(l) else rewrite_refs(l, changed) for l in lines]
    per_heading = collections.Counter(t["heading"] for t in tables if t["cap"] is None)
    inserts = []
    for t in tables:
        if t["cap"] is not None:
            m = CAP.match(lines[t["cap"]]); new[t["cap"]] = f"*Table {t['n']} — {m.group(3)}*"
        else:
            inserts.append((t["end"], f"*Table {t['n']} — {caption_for(t, per_heading[t['heading']], title)}.*", t))
    for pos, cap, _ in sorted(inserts, key=lambda x: -x[0]):
        new[pos:pos] = ["", cap]
    return new, inserts

REF = re.compile(r"\b(Tables?)(\s+)(" + NUM + r"\.\d+(?:\s*(?:–|-|,|and|or|&)\s*" + NUM + r"\.\d+)*)")
def rewrite_refs(text, renum):
    def tok(m): return renum.get(m.group(0).upper(), m.group(0))
    def span(m): return m.group(1) + m.group(2) + re.sub(NUM + r"\.\d+", tok, m.group(3))
    return REF.sub(span, text)

def ref_targets():
    skip_names = {"PROGRESS.md", "RESUME_NOTES.md"}
    for p in BOOK.rglob("*"):
        if not p.is_file() or "archive" in p.parts or ".generated" in p.parts or "site" in p.parts: continue
        if p.suffix not in {".md", ".py", ".rego", ".yaml", ".yml", ".tf", ".json", ".txt"}: continue
        if "review" in p.name or p.name in skip_names or "__pycache__" in p.parts: continue
        yield p

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "--dry-run"
    renum, plans = build()
    changed = {k: v for k, v in renum.items() if k != v}
    composed = {p: compose(lines, tables, title, changed) for p, (cid, lines, tables, title) in plans.items()}
    added = sum(len(c[1]) for c in composed.values())
    print(f"existing captions: {len(renum)} ({len(changed)} renumbered); captions to add: {added}")
    if mode == "--dry-run":
        for k, v in sorted(changed.items(), key=lambda x: (x[0].split('.')[0], int(x[0].split('.')[1]))): print(f"  renumber Table {k} -> {v}")
        for p, (_, ins) in composed.items():
            for _, cap, t in ins: print(f"  add  {cap}   [header: {' | '.join(t['header'][:3])}]")
        sys.exit(0)
    for p, (new, _) in composed.items():
        p.write_text("\n".join(new))
    chapter_set = set(plans)
    n_files = 0
    for p in ref_targets():
        if p in chapter_set: continue
        t = p.read_text(errors="ignore"); t2 = rewrite_refs(t, changed)
        if t2 != t: p.write_text(t2); n_files += 1
    print(f"chapters written: {len(composed)}; references rewritten in {n_files} other files")
