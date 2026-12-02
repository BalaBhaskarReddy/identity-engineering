"""Generate the book's back matter, the detailed contents page and Appendix A from the project files (spec, Phase 6).

  python3 tools/book_matter.py      writes frontmatter/contents.md, backmatter/*.md, appendices/appa-enterprise-one.md

Sources: TABLE_OF_CONTENTS.md, GLOSSARY.md, ACRONYMS.md, STANDARDS_CATALOGUE.md, BIBLIOGRAPHY.md, labs/, the chapters,
the figure sources and reference-architecture/ENTERPRISE_ONE.md. The hand-written front matter (preface, how to use,
prerequisites, copyright) lives in frontmatter/ and is not touched. Every "Chapter N" / "Ch N" becomes a link.
Re-run after editing any source; then run the Mermaid pipeline (for Appendix A) and publication/html/build.py.
"""
import collections, re, pathlib

BOOK = pathlib.Path(__file__).resolve().parent.parent
NUM = r"\d{1,2}A?"
FRONT, BACK, APPX = BOOK / "frontmatter", BOOK / "backmatter", BOOK / "appendices"


def page_of(ch):
    m = re.match(r"(\d+)([A-Z]?)$", ch.upper())
    return f"ch{int(m.group(1)):02d}{m.group(2).lower()}.html"


def chapters():
    out = []
    for p in sorted((BOOK / "chapters").rglob("ch*.md")):
        if "review" in p.name: continue
        t = p.read_text(); fm = t.split("---", 2)[1]
        cid = re.search(r'^chapter:\s*"?([^"\n]+)"?', fm, re.M).group(1).upper()
        title = re.search(r'^title:\s*"?([^"\n]+)"?', fm, re.M).group(1)
        body = re.sub(r"```.*?```", "", t.split("---", 2)[2], flags=re.S)
        out.append({"id": cid, "title": title, "text": t, "body": body})
    return sorted(out, key=lambda c: (int(re.match(r"\d+", c["id"]).group()), c["id"]))


CHS = chapters()
IDS = {c["id"] for c in CHS}
ORDER = {c["id"]: i for i, c in enumerate(CHS)}


def link_chapters(text):
    """'Chapter 16', 'Chapters 13, 14 and 34', 'Ch 27', '*Owner:* 52' -> Markdown links to the chapter pages."""
    def one(n):
        return f"[{n}]({page_of(n)})" if n.upper() in IDS else n
    def lst(m):
        return m.group(1) + re.sub(NUM, lambda x: one(x.group(0)), m.group(2))
    text = re.sub(r"(\bChapters? |\bCh\.? |\*Owner:\* )((?:" + NUM + r")(?:\s*(?:–|-|,|and|or)\s*" + NUM + r")*)(?![\d.])", lst, text)
    return text


def link_ch_cells(cell):
    return re.sub(r"(?<![\w.\[])(\*\*)?(" + NUM + r")(\*\*)?(?![\w.\]])",
                  lambda m: (m.group(1) or "") + (f"[{m.group(2)}]({page_of(m.group(2))})" if m.group(2).upper() in IDS else m.group(2)) + (m.group(3) or ""), cell)


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True); path.write_text(text.rstrip() + "\n")


# ---------------------------------------------------------------- contents
def contents():
    toc = (BOOK / "TABLE_OF_CONTENTS.md").read_text()
    body = toc[toc.index("## Part I"):]
    body = body[:body.index("## Appendices")] if "## Appendices" in body else body
    body = re.sub(r"^### Chapter (" + NUM + r") — (.+)$", lambda m: f"### [Chapter {m.group(1)} — {m.group(2)}]({page_of(m.group(1))})", body, flags=re.M)
    write(FRONT / "contents.md", "# Detailed contents\n\nEvery chapter with its sections and subsections. "
          "The ten-part structure of each chapter is explained in [How to use this book](how-to-use.html).\n\n" + body +
          "\n## Back matter and appendices\n\n- [Glossary](glossary.html) · [Acronyms](acronyms.html) · "
          "[Standards index](standards.html) · [RFC index](rfc-index.html) · [Architecture diagram index](diagram-index.html) · "
          "[Laboratory index](lab-index.html) · [Bibliography](bibliography.html) · [Subject index](subject-index.html)\n"
          "- [Appendix A — Enterprise One reference architecture](appendix-a.html) · "
          "[Appendix B — Canonical diagrams](canonical.html) · [Appendix C — Architecture decision records](appendix-c.html)\n")


# ---------------------------------------------------------------- glossary
def glossary_entries():
    out = []
    for line in (BOOK / "GLOSSARY.md").read_text().splitlines():
        m = re.match(r"^\*\*(.+?)\*\*\s+—\s+(.*)$", line)
        if m: out.append((m.group(1), m.group(2)))
    return sorted(out, key=lambda e: e[0].lower())


def glossary():
    L = ["# Glossary", "", "Definitions as used in this book. *Owner* is the chapter that teaches the term in full; "
         "other chapters apply it and refer back. Acronyms are expanded in [Acronyms](acronyms.html); where each term is "
         "used is in the [Subject index](subject-index.html).", ""]
    letter = None
    for term, d in glossary_entries():
        first = term[0].upper() if term[0].isalpha() else "#"
        if first != letter: letter = first; L += [f"## {letter}", ""]
        L += [f"**{term}** — {link_chapters(d)}", ""]
    write(BACK / "glossary.md", "\n".join(L))


# ---------------------------------------------------------------- acronyms
def acronyms():
    rows = [l for l in (BOOK / "ACRONYMS.md").read_text().splitlines() if l.startswith("| ") and not l.startswith("| Acronym")
            and not re.match(r"^\|[\s:|-]+\|$", l)]
    L = ["# Acronyms", "", "Every acronym used in the book, with the chapters where it matters most (bold: the chapter that "
         "introduces it). Chapters also expand each acronym at first use.", "", "| Acronym | Expansion | Chapters |", "|---|---|---|"]
    for r in sorted(rows, key=lambda r: r.split("|")[1].strip().lower()):
        c = [x.strip() for x in r.strip().strip("|").split("|")]
        if len(c) >= 3: L.append(f"| {c[0]} | {c[1]} | {link_ch_cells(c[2])} |")
    write(BACK / "acronyms.md", "\n".join(L))


# ---------------------------------------------------------------- standards
def standards():
    s = (BOOK / "STANDARDS_CATALOGUE.md").read_text()
    cat = s[s.index("## 2. Catalogue"):]
    cut = [i for i in (cat.find("### 2.16"), cat.find("## 5.")) if i != -1]
    cat = cat[:min(cut)] if cut else cat
    dep = s[s.index("## 3. Standards dependencies"):] if "## 3. Standards dependencies" in s else ""
    dep = dep[:dep.find("## 5.")] if "## 5." in dep else dep
    if "## 3." in cat: cat = cat[:cat.index("## 3.")]
    def fix_tables(block):
        out = []
        for line in block.splitlines():
            if line.startswith("| ") and not re.match(r"^\|[\s:|-]+\|$", line):
                cells = line.strip().strip("|").split("|")
                if len(cells) >= 6 and not cells[0].strip() in ("ID",):
                    cells[5] = " " + link_ch_cells(cells[5].strip()) + " "
                line = "|" + "|".join(cells) + "|"
            out.append(line)
        return "\n".join(out)
    head = ("# Standards index\n\nEvery standard, specification and framework the book relies on, grouped by family, "
            "with status and publication date as checked during writing (status as of November 2026). *Ch*: chapters that "
            "use it (bold: the chapter that teaches it). *V*: ✔ verified against the primary source; ◐ from consistent "
            "secondary sources or not re-checked; ⚠ volatile — an Internet-Draft, a specification under active revision, or a "
            "status not confirmed from a primary source; re-check before relying on it "
            "(see [How to use this book](how-to-use.html#notation-and-conventions)). "
            "Status abbreviations: PS Proposed Standard, BCP Best Current Practice, Info Informational, I-D Internet-Draft.\n\n")
    body = re.sub(r"^## 2\. Catalogue\s*$", "", cat, flags=re.M)
    # register codes are project bookkeeping, not reader information (review B4)
    body = re.sub(r",? ?(?:register )?\b(?:C\d+A?-\d+|RV\d+-\d+|W\d+-\d+)\b", "", body)
    body = body.replace("(; ", "(").replace(" ()", "")
    write(BACK / "standards.md", head + fix_tables(body) + "\n\n" + re.sub(r"^## 3\. ", "## ", dep, flags=re.M))


# ---------------------------------------------------------------- RFC index
def rfc_index():
    titles = {}
    for line in (BOOK / "STANDARDS_CATALOGUE.md").read_text().splitlines():
        m = re.match(r"^\| RFC (\d{3,5})\s*\|\s*([^|]+)\|\s*([^|]*)\|\s*([^|]*)\|", line)
        if m: titles[m.group(1)] = (m.group(2).strip(), m.group(3).strip(), m.group(4).strip())
    for entry in (BOOK / "BIBLIOGRAPHY.md").read_text().split("\n["):           # fallback: bibliography entries
        e = re.sub(r"\s+", " ", entry)
        m = re.match(r'RFC(\d{3,5})\]\s+.*?"([^"]+)"\.?\s+RFC \d+((?:,[^,.]*)*)\.', e)
        if m and m.group(1) not in titles:
            parts = [x.strip() for x in m.group(3).split(",") if x.strip()]
            date = next((x for x in parts if re.fullmatch(r"[A-Z][a-z]{2} \d{4}", x)), "")
            status = next((x for x in parts if x not in (date, "IETF") and not x.startswith("Accessed")), "")
            titles[m.group(1)] = (m.group(2).strip(), status, date)
    where = collections.defaultdict(collections.Counter)
    for c in CHS:
        for n in re.findall(r"\bRFCs? ?(\d{3,5})\b", c["body"]): where[n][c["id"]] += 1
    L = ["# RFC index", "", f"{len(where)} RFCs cited in the chapters, with title, status and publication date where the "
         "[Standards index](standards.html) records them, and the chapters that cite each (number of citations).", "",
         "| RFC | Title | Status | Published | Cited in |", "|---|---|---|---|---|"]
    for n in sorted(where, key=int):
        t, st, pub = titles.get(n, ("", "", ""))
        cites = ", ".join(f"[{ch}]({page_of(ch)}) ({k})" for ch, k in sorted(where[n].items(), key=lambda kv: ORDER[kv[0]]))
        L.append(f"| [RFC {n}](https://www.rfc-editor.org/rfc/rfc{n}) | {t} | {st} | {pub} | {cites} |")
    write(BACK / "rfc-index.md", "\n".join(L))


# ---------------------------------------------------------------- diagram index
def diagram_index():
    where_caps = {}
    for src in (BOOK / "publication/html/figures/src").glob("*.py"):
        for m in re.finditer(r'where\(\s*"ch[\w]+-where",\s*"(' + NUM + r'\.0)",\s*"(CD-\d)",\s*\[.*?\],\s*([\'"])(.*?)(?<!\\)\3',
                             src.read_text(), re.S):
            where_caps[m.group(1).upper()] = (m.group(2), m.group(4))
    canon = (APPX / "canonical-diagrams.md").read_text()
    cds = re.findall(r"^##+ (CD-\d+)\s*[—:-]\s*(.+)$", canon, re.M)
    L = ["# Architecture diagram index", "", "The nine canonical diagrams that recur throughout the book, then every figure by "
         "chapter. Figure N.0 in each chapter is its *Where this sits* view of a canonical diagram. *Interactive* figures can "
         "be stepped through or explored in the HTML edition.", "", "## Canonical diagrams", ""]
    for cd, t in cds: L.append(f"- **{cd}** — [{t.strip()}](canonical.html)")
    L += ["", "## Figures by chapter", ""]
    total = 0
    for c in CHS:
        figs = {}
        if c["id"] + ".0" in where_caps:
            cd, cap = where_caps[c["id"] + ".0"]; figs[(0,)] = f"Where this sits ({cd}): {cap}"
        for m in re.finditer(r"^\*Figure (" + NUM + r")\.(\d+) — (.+?)\*\s*$", c["text"], re.M):
            if m.group(1).upper() == c["id"]: figs[(int(m.group(2)),)] = m.group(3)
        if not figs: continue
        L += [f"### [Chapter {c['id']} — {c['title']}]({page_of(c['id'])})", ""]
        for k in sorted(figs):
            L.append(f"- **Figure {c['id']}.{k[0]}** — {figs[k].rstrip('.')}."); total += 1
        L.append("")
    L.insert(4, f"{total} figures in {sum(1 for c in CHS)} chapters.")
    L.insert(5, "")
    write(BACK / "diagram-index.md", "\n".join(L))


# ---------------------------------------------------------------- laboratory index
def lab_index():
    L = ["# Laboratory index", "", "The book's 51 laboratories. Each runs locally with `make test`; real engines are used "
         "where they install (OPA, OpenFGA, Cedar, FreeRADIUS, swtpm, OpenLDAP, the official MCP SDK, pyca/cryptography's "
         "ML-KEM and ML-DSA), and a labelled teaching model elsewhere — each lab's README records its deviations from the "
         "lab plan. Setup and the full run are described in [How to use this book](how-to-use.html#running-the-labs).", "",
         "| Lab | Title | Chapters | Tests | Folder |", "|---|---|---|---|---|"]
    total = 0
    for d in sorted((BOOK / "labs").glob("lab-*")):
        readme = d / "README.md"
        if not readme.exists(): continue
        h1 = re.search(r"^# (.+)$", readme.read_text(), re.M).group(1)
        m = re.match(r"Lab (\d+[A-Za-z]?) — (.+?)(?: \((Chapters? [^)]+)\))?$", h1)
        num, title, chs = (m.group(1), m.group(2), m.group(3) or "") if m else (d.name.split("-")[1], h1, "")
        if not chs:
            cm = re.search(r"\*\*Chapters?:\*\*\s*([^·\n]+)", readme.read_text())
            chs = "Chapter " + cm.group(1).strip() if cm else ""
        tests = sum(len(re.findall(r"^\s+def test_", t.read_text(), re.M)) for t in (d / "tests").glob("test_*.py")) if (d / "tests").exists() else 0
        total += tests
        L.append(f"| {num} | {title} | {link_chapters(chs)} | {tests} | `labs/{d.name}` |")
    L[2] += (f" {total} test methods in total; all pass with `make -C labs test` (the Terraform checks need a terraform "
             "binary, and one Lab 21 check needs root: `make test-other-uid`).")
    write(BACK / "lab-index.md", "\n".join(L))


# ---------------------------------------------------------------- bibliography
def bibliography():
    s = (BOOK / "BIBLIOGRAPHY.md").read_text()
    s = s[s.index("### 2.1"):] if "### 2.1" in s else s
    out = ["# Bibliography", "", "Sources cited in the book, by publisher. Each entry gives the citation key used in the "
           "chapters (for example `[RFC6749]`), the publication data and the chapters that rely on it. Dates are publication "
           "dates; *Accessed* marks when an online source was last checked.", ""]
    in_text = False; cur = None
    def flush():
        nonlocal cur
        if cur: out.append("- " + link_chapters(re.sub(r"\s+", " ", cur).strip())); cur = None
    for line in s.splitlines():
        if line.startswith("```"):
            flush(); in_text = not in_text; out.append("") if not in_text else None; continue
        if in_text:
            m = re.match(r"^\[([^\]]+)\]\s+(.*)$", line)
            if m: flush(); cur = f"**[{m.group(1)}]** {m.group(2)}"
            elif cur is not None: cur += " " + line.strip()
            continue
        if line.startswith("### "):
            out += ["", "## " + re.sub(r"^### [\d.]+\s*", "", line)]
        elif line.startswith("## ") and re.search(r"verif|format|seed", line, re.I):
            break
        elif line.strip() and not line.startswith("## "):
            out.append(link_chapters(line))
    flush()
    write(BACK / "bibliography.md", "\n".join(out))


# ---------------------------------------------------------------- subject index
def subject_index():
    L = ["# Subject index", "", "The terms defined in the [Glossary](glossary.html), with every chapter that uses them. "
         "**Bold** marks the chapter that teaches the term in full.", ""]
    bodies = {c["id"]: re.sub(r"<!-- static-only -->.*?<!-- /static-only -->", "", c["body"], flags=re.S) for c in CHS}
    letter = None
    for term, d in glossary_entries():
        owners = {x.upper() for x in re.findall(NUM, (re.search(r"\*Owner:\*\s*([^.*]+)", d) or [None, ""])[1])}
        names = {re.sub(r"\s*\([^)]*\)", "", term).strip()}
        for par in re.findall(r"\(([^)]+)\)", term):
            if len(par) >= 2 and not re.search(r"\b(e\.g|Istio|IETF|W3C|NIST|RFC)\b", par): names.add(par.strip())
        names = {n for n in names if len(n) >= 3}
        hits = set()
        for cid, body in bodies.items():
            for n in names:
                pat = r"(?<![\w-])" + re.escape(n) + (r"s?" if n[-1].isalpha() else "") + r"(?![\w-])"
                flags = 0 if (n.isupper() or len(n) <= 4) else re.I
                if re.search(pat, body, flags): hits.add(cid); break
        hits |= {o for o in owners if o in IDS}
        if not hits: continue
        first = term[0].upper() if term[0].isalpha() else "#"
        if first != letter: letter = first; L += ["", f"## {letter}", ""]
        ordered = sorted(hits, key=lambda x: ORDER[x])
        refs = ", ".join((f"**[{x}]({page_of(x)})**" if x in owners else f"[{x}]({page_of(x)})") for x in ordered)
        L.append(f"- **{term}** — {refs}")
    write(BACK / "subject-index.md", "\n".join(L))


# ---------------------------------------------------------------- Appendix A
def appendix_a():
    s = (BOOK / "reference-architecture/ENTERPRISE_ONE.md").read_text()
    s = re.sub(r"^# .+$", "# Appendix A — Enterprise One reference architecture", s, count=1, flags=re.M)
    s = re.sub(r"^\*\*Status:\*\*.*$", "", s, count=1, flags=re.M)
    intro = ("The complete enterprise architecture used throughout the book: the organization, its principles, components, "
             "identity categories, trust boundaries, the authentication, authorization and lifecycle flow catalogues, "
             "deployment, risks and the record of how the architecture was refined chapter by chapter. Chapters refer to its "
             "identifiers (C-, AP-, AF-, AZ-, LF-, TB-, R-); the nine canonical views are in "
             "[Appendix B](canonical.html). Values such as counts, account numbers and names are illustrative.\n\n")
    s = s.replace("\n\n", "\n\n" + intro, 1)
    k = 0
    def directive(m):
        nonlocal k; k += 1
        if k == 1:   # the dense baseline: point to the legible canonical drawing first
            return ("For an overview, read canonical diagram [CD-1 in Appendix B](canonical.html#cd-1-enterprise-identity-ecosystem) first: it draws this "
                    "architecture in the book's figure style. Figure A.1 is the detailed baseline with every logical role; "
                    "hover over, tap or tab to a box to trace its connections.\n\n"
                    f"```mermaid\n{m.group(1)}```\n<!-- html-figure: appa-mmd-{k} -->")
        return f"```mermaid\n{m.group(1)}```\n<!-- html-figure: appa-mmd-{k} -->"
    s = re.sub(r"```mermaid\n(.*?)```(?:\s*\n<!-- html-figure: [\w-]+ -->)?", directive, s, flags=re.S)
    s = re.sub(r"\bFigures? E1\.", lambda m: m.group(0).replace("E1.", "A."), s)   # Appendix A numbering
    # The source is a project record; the reader sees the architecture, not its drafting history (review B3, B17).
    s = re.sub(r"^\*\*Deliverable C · Status:\*\*.*$\n?", "", s, count=1, flags=re.M)
    for old_text, new_text in [
            ("This document is the baseline; chapters refine it, and every refinement is recorded in §13. The final, complete "
             "architecture (the twelve artefacts listed in §7 of the authoring instruction) is produced in Chapter 64 and Appendix A.",
             "This appendix is the baseline; chapters refine it, and every refinement is recorded in §13. Chapter 64 assembles "
             "the complete architecture."),
            ("The conceptual diagram in the authoring instruction is the starting point.",
             "A conceptual diagram of the organisation is the starting point."),
            ("refines the conceptual diagram of the authoring instruction.", "refines that conceptual diagram."),
            ("### 1.1 Given (from the authoring instruction)", "### 1.1 Given"),
            ("### 1.2 Assumptions added in Phase 1 (for approval)", "### 1.2 Assumptions"),
            ("## 12. Open items for later chapters", "## 12. Design questions and where they were decided"),
            ("Version pins for laboratories are in `labs/LAB_STRATEGY.md` §2. Initial architecture decisions are recorded in "
             "`ARCHITECTURE_DECISIONS.md`.", "Version pins for laboratories are in the companion repository's `labs/requirements.txt`. "
             "Architecture decisions are recorded in Appendix C.")]:
        s = s.replace(old_text, new_text)
    s = re.sub(r"\(`adr/`; `ARCHITECTURE_DECISIONS\.md`[^)]*\)", "(Appendix C)", s)
    s = re.sub(r"`?ARCHITECTURE_DECISIONS(?:\.md)?`?", "Appendix C", s)
    s = re.sub(r"`adr/`", "Appendix C", s)
    write(APPX / "appa-enterprise-one.md", link_chapters(s))
    return k


# ---------------------------------------------------------------- Appendix C
def reader_refs(t):
    """Project-file references become the appendices a reader has (review B17)."""
    t = re.sub(r"`?ENTERPRISE_ONE(?:\.md)?`? ?§ ?(\d+(?:\.\d+)*)", r"Appendix A, §\1", t)
    t = re.sub(r"`?ENTERPRISE_ONE(?:\.md)?`?", "Appendix A", t)
    t = re.sub(r"`?ARCHITECTURE_DECISIONS(?:\.md)?`?", "Appendix C", t)
    t = re.sub(r"`adr/`|\badr/(?=[;\s|)])", "Appendix C", t)
    t = re.sub(r"(?<!Appendix A, )§12 item", "Appendix A, §12 item", t)
    return t


def appendix_c():
    idx = (BOOK / "ARCHITECTURE_DECISIONS.md").read_text()
    rows = [l for l in idx[idx.index("## 2. ADR index"):].splitlines() if l.startswith("| ADR-")]
    L = ["# Appendix C — Architecture decision records", "",
         "Every significant Enterprise One decision, as an architecture decision record (ADR). Each records a decision made "
         "in the chapter named in its *Decided in* field and cites the table or section where the chapter argues it; the "
         "register's state and governance are discussed in [Chapter 62](ch62.html) and summarised in [Chapter 64](ch64.html). "
         "Numbers are never reused; a superseded ADR keeps its number with its status updated.", "",
         "## Register", "", "| ADR | Title | Status | Decided in |", "|---|---|---|---|"]
    for r in rows:
        c = [x.strip() for x in r.strip().strip("|").split("|")]
        anchor = c[0].lower()
        L.append(f"| [{c[0]}](#{anchor}) | {c[1]} | {reader_refs(c[2])} | {link_ch_cells(c[3])} |")
    L.append("")
    for f in sorted((BOOK / "adr").glob("ADR-*.md")):
        t = f.read_text()
        t = re.sub(r"^# (ADR-\d+):\s*(.+)$", lambda m: f"## {m.group(1)} — {m.group(2)} {{#{m.group(1).lower()}}}", t, count=1, flags=re.M)
        t = re.sub(r"^## (?!ADR-)", "### ", t, flags=re.M)
        t = reader_refs(t)
        L += [link_chapters(t.strip()), ""]
    write(APPX / "appc-decisions.md", "\n".join(L))
    return len(rows)


if __name__ == "__main__":
    contents(); glossary(); acronyms(); standards(); rfc_index(); diagram_index(); lab_index(); bibliography(); subject_index()
    k = appendix_a()
    n_adr = appendix_c()
    print(f"Appendix C: {n_adr} ADRs in the register")
    for p in sorted(list(BACK.glob("*.md")) + [FRONT / "contents.md", APPX / "appa-enterprise-one.md", APPX / "appc-decisions.md"]):
        print(f"{p.relative_to(BOOK)}: {len(p.read_text().splitlines())} lines")
    print(f"Appendix A: {k} Mermaid diagrams marked for the HTML figure pipeline")
