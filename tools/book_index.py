"""Regenerate TABLE_OF_CONTENTS.md and the generated sections of CROSS_REFERENCES.md from the finished chapters.

  python3 tools/book_index.py           write both files
  python3 tools/book_index.py --check   only verify references (exit 1 on a broken one)

TABLE_OF_CONTENTS.md is fully generated. CROSS_REFERENCES.md keeps its curated sections (part graph, critical chains,
topic ownership) between the markers below and has its measured sections regenerated:
  <!-- generated:prerequisites --> ... <!-- /generated:prerequisites -->
  <!-- generated:references -->    ... <!-- /generated:references -->
"""
import ast, collections, datetime, re, sys, pathlib

BOOK = pathlib.Path(__file__).resolve().parent.parent
NUM = r"\d{1,2}A?"
TODAY = datetime.date.today().isoformat()


def parts():
    src = (BOOK / "publication/html/build.py").read_text()
    m = re.search(r"^PARTS = (\{.*?\})\n", src, re.S | re.M)
    return ast.literal_eval(m.group(1))


def chapters():
    out = []
    for p in sorted((BOOK / "chapters").rglob("ch*.md")):
        if "review" in p.name:
            continue
        t = p.read_text()
        fm = t.split("---", 2)[1]
        g = lambda k: (re.search(rf'^{k}:\s*"?([^"\n]*)"?\s*$', fm, re.M) or [None, ""])[1]
        labs = re.search(r"^labs:\s*\[(.*?)\]", fm, re.M)
        out.append({"id": g("chapter").upper(), "title": g("title"), "part": g("part"), "status": g("status"),
                    "version": g("version"), "labs": [x.strip(' "') for x in labs.group(1).split(",") if x.strip(' "')] if labs else [],
                    "path": p, "text": t, "body": t.split("---", 2)[2]})
    key = lambda c: (int(re.match(r"\d+", c["id"]).group()), c["id"])
    return sorted(out, key=key)


def strip_code(t):
    return re.sub(r"```.*?```", "", t, flags=re.S)


def captions(body, kind):
    return {c.upper() for c in re.findall(r"^\*" + kind + r" (" + NUM + r"\.\d+)\s+—", body, re.M)}


def figure_numbers(c):
    """Figure numbers: Markdown captions plus the generated figures (Figure N.0 'Where this sits' and figure sources)."""
    nums = {x.upper() for x in re.findall(r"^\*Figure (" + NUM + r"\.\d+)\s+—", c["body"], re.M)}
    nums.add(f"{c['id']}.0")
    for src in (BOOK / "publication/html/figures/src").glob("*.py"):
        for m in re.finditer(r'"(' + NUM + r'\.\d+)"', src.read_text()):
            if m.group(1).split(".")[0].upper() == c["id"]:
                nums.add(m.group(1).upper())
    return nums


def headings(c):
    return [(len(h), n, t.strip()) for h, n, t in re.findall(r"^(#{2,3}) (" + NUM + r"(?:\.\d+)+)\s+(.*)$", c["body"], re.M)]


def verify(chs):
    ids = {c["id"] for c in chs}
    heads = {c["id"]: {n.upper() for _, n, _ in headings(c)} | {n.upper() for n in re.findall(r"^#{4} (" + NUM + r"(?:\.\d+)+)", c["body"], re.M)} for c in chs}
    caps = {c["id"]: {"Table": captions(c["body"], "Table"), "Listing": captions(c["body"], "Listing"), "Figure": figure_numbers(c)} for c in chs}
    counts = collections.Counter(); broken = []
    graph = {c["id"]: collections.Counter() for c in chs}
    for c in chs:
        body = "\n".join(l for l in strip_code(c["body"]).split("\n") if not re.match(r"^\*(Table|Figure|Listing) ", l))
        for m in re.finditer(r"\bChapters? ((?:" + NUM + r")(?:\s*(?:–|-|,|and|or)\s*" + NUM + r")*)", body):
            for tok in re.findall(NUM, m.group(1)):
                tok = tok.upper(); counts["chapter"] += 1
                if tok not in ids: broken.append((c["id"], f"Chapter {tok}"))
                elif tok != c["id"]: graph[c["id"]][tok] += 1
        for m in re.finditer(r"\b(?<!SP 800-207, )Sections? (" + NUM + r"(?:\.\d+)+)", body):
            pre = body[max(0, m.start() - 40): m.start()]
            if re.search(r"(SP|RFC|ISO|NIST|Art\.?|§)\s*[\w.-]*,?\s*$", pre): continue   # an external document's section
            ref = m.group(1).upper(); ch = ref.split(".")[0]; counts["section"] += 1
            if ch in heads and ref not in heads[ch]: broken.append((c["id"], f"Section {ref}"))
            if ch in ids and ch != c["id"]: graph[c["id"]][ch] += 1
        for kind in ("Table", "Figure", "Listing"):
            for m in re.finditer(r"\b" + kind + r"s? (" + NUM + r"\.\d+(?:\s*(?:–|-|,|and|or)\s*" + NUM + r"\.\d+)*)", body):
                for tok in re.findall(NUM + r"\.\d+", m.group(1)):
                    ref = tok.upper(); ch = ref.split(".")[0]
                    if ch not in ids: continue
                    counts[kind.lower()] += 1
                    if ref not in caps[ch][kind]: broken.append((c["id"], f"{kind} {ref}"))
                    if ch != c["id"]: graph[c["id"]][ch] += 1
    return counts, broken, graph


def write_toc(chs):
    P = parts(); by_part = collections.defaultdict(list)
    for c in chs: by_part[c["part"]].append(c)
    n_tab = sum(len(captions(c["body"], "Table")) for c in chs)
    n_lst = sum(len(captions(c["body"], "Listing")) for c in chs)
    L = ["# TABLE OF CONTENTS — Identity Engineering", "",
         f"**Status:** GENERATED from the chapters by `tools/book_index.py` · **Date:** {TODAY} · "
         f"{len(chs)} chapters in {len(by_part)} parts · {n_tab} numbered tables · {n_lst} listings", "",
         "Conventions:", "",
         "- **Chapter numbers are final.** The published (HTML) edition keeps the authoring numbers, including the inserted "
         "chapters 4A, 12A, 31A, 40A, 52A and 60A; the Phase 1 plan to renumber for print was dropped (decision 2026-11-24: "
         "stable page URLs, and every cross-reference in the text already uses these numbers).",
         "- Every chapter follows the ten-part structure (Why · Foundations · Mental models · Mechanics · End-to-end flows · "
         "Failure modes · Trade-offs · Production reality · Security · Practice; `EDITORIAL_GUIDELINES.md` §3). Sections and "
         "their subsections are listed; page = file in the HTML edition.",
         "- Regenerate after any heading change: `python3 tools/book_index.py`.", "", "---", "",
         "## Front matter", "",
         "- Title page and chapter list — `index.html`",
         "- Preface — `frontmatter/preface.md` (`preface.html`)",
         "- How to use this book, with reading paths and notation and conventions — `frontmatter/how-to-use.md` (`how-to-use.html`)",
         "- Prerequisites — `frontmatter/prerequisites.md` (`prerequisites.html`)",
         "- Protocol primer: OAuth 2.0, OpenID Connect and JWTs — `frontmatter/primer.md` (`primer.html`)",
         "- Detailed contents (generated from this file) — `contents.html`",
         "- Copyright and publication information — `frontmatter/copyright.md` (`copyright.html`)", "", "---", ""]
    for pid, pname in P.items():
        if pid not in by_part: continue
        L += [f"## Part {pid} — {pname}", ""]
        for c in by_part[pid]:
            page = f"ch{c['id'].lower().zfill(2) if c['id'][-1].isdigit() else c['id'][:-1].zfill(2) + 'a'}.html"
            labs = ", ".join(f"Lab {x}" for x in c["labs"]) or "exercises"
            L += [f"### Chapter {c['id']} — {c['title']}", "",
                  f"*{c['status']} v{c['version']} · {labs} · page `{page}`*", ""]
            for lvl, n, t in headings(c):
                L.append(("- " if lvl == 2 else "  - ") + f"{n} {t}")
            L.append("")
    L += ["---", "", "## Back matter", "",
          "Generated by `tools/book_matter.py` from the project files: Glossary (`glossary.html`) · Acronyms (`acronyms.html`) · "
          "Standards index (`standards.html`) · RFC index (`rfc-index.html`) · Architecture diagram index (`diagram-index.html`) · "
          "Laboratory index (`lab-index.html`) · Bibliography (`bibliography.html`) · Subject index (`subject-index.html`).", "",
          "## Appendices", "",
          "- Appendix A — Enterprise One reference architecture (generated from `reference-architecture/ENTERPRISE_ONE.md`; `appendix-a.html`).",
          "- Appendix B — Canonical diagrams CD-1 to CD-9 (`appendices/canonical-diagrams.md`; `canonical.html`).",
          "- Appendix C — Architecture decision records ADR-001 to ADR-022 (generated from `ARCHITECTURE_DECISIONS.md` and `adr/`; `appendix-c.html`).", ""]
    (BOOK / "TABLE_OF_CONTENTS.md").write_text("\n".join(L))


def befores(c):
    m = re.search(r"^### " + NUM + r"\.\d+\.\d+ Before you read\s*$(.*?)(?=^#{2,3} )", c["body"], re.M | re.S)
    if not m: return []
    return sorted({x.upper() for x in re.findall(r"\bChapters? (" + NUM + r")", m.group(1))} - {c["id"]},
                  key=lambda x: (int(re.match(r"\d+", x).group()), x))


def write_xref(chs, counts, broken, graph):
    path = BOOK / "CROSS_REFERENCES.md"; text = path.read_text()
    ids = {c["id"] for c in chs}
    inbound = collections.Counter(); [inbound.update({k: 1 for k in g}) for g in graph.values()]
    pre = ["<!-- generated:prerequisites -->", "",
           "Generated from each chapter's *Before you read* section (`tools/book_index.py`). It replaces the Phase 1 table.", "",
           "| Ch | Title | Read first (from *Before you read*) |", "|---|---|---|"]
    for c in chs:
        pre.append(f"| {c['id']} | {c['title']} | {', '.join(befores(c)) or '—'} |")
    pre += ["", "<!-- /generated:prerequisites -->"]
    ref = ["<!-- generated:references -->", "",
           f"Generated {TODAY} from the chapter text (code blocks excluded; external documents' section numbers ignored). "
           "It replaces the Phase 1 hand-kept log, whose rows were all 'pending'.", "",
           "**Verification.** " + ", ".join(f"{v} {k} references" for k, v in sorted(counts.items())) +
           f" — **{len(broken)} unresolved**" + (":" if broken else "."), ""]
    for b in broken: ref.append(f"- Chapter {b[0]}: {b[1]}")
    ref += ["", "**Reference graph.** Chapters each chapter refers to (number of references), and how many chapters refer to it.", "",
            "| Ch | Refers to | Referred to by (chapters) |", "|---|---|---|"]
    for c in chs:
        out = ", ".join(f"{k} ({v})" for k, v in sorted(graph[c["id"]].items(), key=lambda kv: (-kv[1], kv[0]))[:12])
        more = len(graph[c["id"]]) - 12
        ref.append(f"| {c['id']} | {out}{f' … +{more}' if more > 0 else ''} | {inbound[c['id']]} |")
    ref += ["", "<!-- /generated:references -->"]
    def put(text, tag, block, anchor_heading):
        if f"<!-- generated:{tag} -->" in text:
            return re.sub(rf"<!-- generated:{tag} -->.*?<!-- /generated:{tag} -->", "\n".join(block), text, flags=re.S)
        a = text.index(anchor_heading); b = text.find("\n## ", a + 5); b = b if b != -1 else len(text)
        nxt = text.find("\n### ", a + 5)
        end = nxt if anchor_heading.startswith("### ") and nxt != -1 and nxt < b else b
        return text[:a] + anchor_heading + "\n\n" + "\n".join(block) + "\n" + text[end:]
    text = put(text, "prerequisites", pre, "### 1.3 Chapter prerequisite table")
    text = put(text, "references", ref, "## 3. Cross-reference log")
    text = re.sub(r"^\*\*Status:\*\*.*$", f"**Status:** CURRENT · **Version:** 1.0.0 · **Date:** {TODAY} · sections 1.3 and 3 "
                  "generated by `tools/book_index.py`; sections 1.1, 1.2 and 2 curated (chapter numbers verified)", text, count=1, flags=re.M)
    path.write_text(text)
    # curated sections: every chapter number they name must exist
    curated = text.split("<!-- generated:prerequisites -->")[0] + text.split("<!-- /generated:prerequisites -->")[1].split("<!-- generated:references -->")[0]
    named = {x.upper() for x in re.findall(r"(?<![\w.])(\d{1,2}A?)(?![\d.])", " ".join(re.findall(r"^\|.*\|$", curated, re.M)))}
    missing = sorted(x for x in named if x not in ids and 1 <= int(re.match(r"\d+", x).group()) <= 64)
    return missing


if __name__ == "__main__":
    chs = chapters()
    counts, broken, graph = verify(chs)
    print(f"{len(chs)} chapters; references: {dict(counts)}; unresolved: {len(broken)}")
    for b in broken: print("  unresolved:", b)
    if "--check" in sys.argv:
        sys.exit(1 if broken else 0)
    write_toc(chs)
    missing = write_xref(chs, counts, broken, graph)
    print("wrote TABLE_OF_CONTENTS.md and CROSS_REFERENCES.md; curated tables name unknown chapters:", missing or "none")
