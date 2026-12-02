#!/usr/bin/env python3
"""Build the interactive HTML edition of Identity Engineering.

Source of truth: chapters/**/*.md (Markdown, also used for PDF/EPUB).
Interactive figures: publication/html/figures/<name>.html, inserted where a chapter contains
    <!-- html-figure: <name> -->
If that directive directly follows a ```mermaid block, the Mermaid block is replaced by the
interactive figure in the HTML edition (the Mermaid remains the static figure for print).
Content between <!-- static-only --> and <!-- /static-only --> is the print form of the figure before it: kept as a
collapsed "Text version" when that figure has no fallback of its own, otherwise omitted from the HTML edition.

Usage: python3 publication/html/build.py   ->  publication/html/site/
"""
import html
import pathlib
import re
import shutil

import markdown
import yaml

ROOT = pathlib.Path(__file__).resolve().parents[2]
HERE = ROOT / "publication" / "html"
OUT = HERE / "site"
MERMAID = "https://cdn.jsdelivr.net/npm/mermaid@11.4.1/dist/mermaid.min.js"
FONTS = ("https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&"
         "family=IBM+Plex+Sans:ital,wght@0,400;0,600;1,400&family=Source+Serif+4:opsz,wght@8..60,500;8..60,600&display=swap")
PARTS = {
    "I": "Foundations of Digital Identity", "II": "Modern Authentication Engineering",
    "III": "Federation and Authentication Protocols", "IV": "Authorization Engineering",
    "V": "Machine and Workload Identity", "VI": "Zero Trust Architecture",
    "VII": "Enterprise Identity Management", "VIII": "Application, API and Distributed Identity",
    "IX": "Decentralized and Emerging Identity", "X": "Identity Threat Modelling and Security Operations",
    "XI": "Enterprise Implementation and Reference Architectures", "XII": "Standards, Governance and the Future",
}


def slug_for(ch: str) -> str:
    m = re.match(r"(\d+)([A-Z]?)$", ch)
    return f"ch{int(m.group(1)):02d}{m.group(2).lower()}.html"


def read_toc():
    """Chapter list (part, number, title, status) from PROGRESS.md."""
    rows = []
    for line in (ROOT / "PROGRESS.md").read_text().splitlines():
        m = re.match(r"\| (I|II|III|IV|V|VI|VII|VIII|IX|X|XI|XII) \| (\d+A?) \| (.+?) \| ([A-Z ]+) \|", line)
        if m:
            rows.append(dict(part=m.group(1), ch=m.group(2), title=m.group(3), status=m.group(4).strip()))
    return rows


def mermaid_fence(source, language, class_name, options, md, **kwargs):
    return f'<div class="mermaid-wrap"><pre class="mermaid">{html.escape(source)}</pre></div>'


def has_own_fallback(name):
    """Graph figures (Figure N.0, canonical and component diagrams) print their own element table (.gf-print)."""
    f = HERE / "figures" / f"{name}.html"
    return f.exists() and 'class="gf-print"' in f.read_text()


def static_forms(md_text):
    """Static-only blocks are the print form of an interactive figure (review B5, B8).

    When the block follows a figure that has no fallback of its own, keep it in the HTML edition as a collapsed
    "Text version" (opened for printing by book.js) so its caption, steps and tables exist without script.
    Any other static-only block is omitted from the HTML edition, as before."""
    def repl(m):
        fig, body = m.group(1), m.group(2)
        if fig and not has_own_fallback(fig):
            return (f"<!-- html-figure: {fig} -->\n\n<details class=\"static-form\" markdown=\"1\">\n"
                    f"<summary>Text version of this figure</summary>\n\n{body.strip()}\n\n</details>\n")
        return f"<!-- html-figure: {fig} -->\n" if fig else ""
    return re.sub(r"(?:<!-- html-figure: ([\w-]+) -->\s*)?<!-- static-only -->(.*?)<!-- /static-only -->", repl, md_text,
                  flags=re.S)


def convert(md_text: str):
    meta = {}
    fm = re.match(r"^---\n(.*?)\n---\n", md_text, re.S)
    if fm:
        meta = yaml.safe_load(fm.group(1)) or {}
        md_text = md_text[fm.end():]
    md_text = static_forms(md_text)
    md_text = re.sub(r"```mermaid\n(?:(?!```).)*?```\s*\n<!-- html-figure: ([\w-]+) -->", r"\n@@FIG:\1@@\n", md_text, flags=re.S)
    md_text = re.sub(r"<!-- html-figure: ([\w-]+) -->", r"\n@@FIG:\1@@\n", md_text)
    title_m = re.search(r"^# (.+)$", md_text, re.M)
    title = title_m.group(1).strip() if title_m else meta.get("title", "")
    if title_m:
        md_text = md_text[:title_m.start()] + md_text[title_m.end():]
    conv = markdown.Markdown(extensions=["tables", "toc", "attr_list", "md_in_html", "pymdownx.superfences"],
                             extension_configs={
                                 "toc": {"permalink": False},
                                 "pymdownx.superfences": {"custom_fences": [
                                     {"name": "mermaid", "class": "mermaid", "format": mermaid_fence}]},
                             })
    body = conv.convert(md_text)

    def fig(m):
        f = HERE / "figures" / f"{m.group(1)}.html"
        if not f.exists():
            raise SystemExit(f"missing interactive figure: {f}")
        return f.read_text()

    # Wrap Markdown tables before inserting figures: figures carry their own (classed) print tables, and a blanket
    # "</table>" replacement added a stray </div> after each of them, which closed <article> early in browsers.
    body = re.sub(r"<table>(.*?)</table>", r'<div class="table-wrap"><table>\1</table></div>', body, flags=re.S)
    body = re.sub(r"<p>@@FIG:([\w-]+)@@</p>", fig, body)
    body = re.sub(r"<p><em>((?:Figure|Table) [\dA-Z.]+ —)", r'<p class="caption"><em>\1', body)
    sections = [(t["id"], t["name"]) for t in conv.toc_tokens[0]["children"]] if conv.toc_tokens and conv.toc_tokens[0].get("children") \
        else [(t["id"], t["name"]) for t in conv.toc_tokens]
    return meta, title, body, sections


def booknav(toc, built, current=None):
    out, part = [matter_nav("Front matter", current)], None
    for r in toc:
        if r["part"] != part:
            if part is not None:
                out.append("</ol>")
            part = r["part"]
            out.append(f"<h4>Part {part}</h4><ol>")
        label = f'<span class="num">{r["ch"]}</span>{html.escape(r["title"])}'
        if r["ch"] in built:
            cur = ' aria-current="page"' if r["ch"] == current else ""
            out.append(f'<li><a href="{slug_for(r["ch"])}"{cur}>{label}</a></li>')
        else:
            out.append(f'<li><span title="Not yet written">{label}</span></li>')
    out.append("</ol>")
    out.append(matter_nav("Back matter", current))
    out.append(matter_nav("Appendices", current))
    return ('<nav class="booknav" id="booknav" aria-label="Book contents"><a class="brand" href="index.html"><strong>Identity Engineering</strong>'
            '<span>Interactive edition</span></a>' + "".join(out) + "</nav>")


def page(title, nav, main, aside="", mermaid=False):
    mer = f'<script src="{MERMAID}"></script>' if mermaid else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="{FONTS}">
<link rel="stylesheet" href="assets/book.css">
<script src="assets/book.js"></script>
{mer}
</head>
<body>
<button class="btn menu-toggle" type="button" aria-expanded="false" aria-controls="booknav" title="Show or hide the book contents (press \\)"><span aria-hidden="true">☰</span> Contents</button>
<div class="shell">
{nav}
<main>{main}</main>
{aside}
</div>
</body>
</html>
"""


# Front matter, back matter and appendices (spec, Phase 6). (group, page, source, short label for the navigation)
EXTRA = [
    ("Front matter", "preface.html", "frontmatter/preface.md", "Preface"),
    ("Front matter", "how-to-use.html", "frontmatter/how-to-use.md", "How to use this book"),
    ("Front matter", "prerequisites.html", "frontmatter/prerequisites.md", "Prerequisites"),
    ("Front matter", "primer.html", "frontmatter/primer.md", "Protocol primer"),
    ("Front matter", "contents.html", "frontmatter/contents.md", "Detailed contents"),
    ("Front matter", "copyright.html", "frontmatter/copyright.md", "Copyright and publication"),
    ("Back matter", "glossary.html", "backmatter/glossary.md", "Glossary"),
    ("Back matter", "acronyms.html", "backmatter/acronyms.md", "Acronyms"),
    ("Back matter", "standards.html", "backmatter/standards.md", "Standards index"),
    ("Back matter", "rfc-index.html", "backmatter/rfc-index.md", "RFC index"),
    ("Back matter", "diagram-index.html", "backmatter/diagram-index.md", "Architecture diagram index"),
    ("Back matter", "lab-index.html", "backmatter/lab-index.md", "Laboratory index"),
    ("Back matter", "bibliography.html", "backmatter/bibliography.md", "Bibliography"),
    ("Back matter", "subject-index.html", "backmatter/subject-index.md", "Subject index"),
    ("Appendices", "appendix-a.html", "appendices/appa-enterprise-one.md", "Enterprise One architecture"),
    ("Appendices", "canonical.html", "appendices/canonical-diagrams.md", "Canonical diagrams"),
    ("Appendices", "appendix-c.html", "appendices/appc-decisions.md", "Architecture decisions"),
]


def matter_nav(group, current):
    items = [e for e in EXTRA if e[0] == group and (ROOT / e[2]).exists()]
    if not items:
        return ""
    marks = {"Front matter": ["i", "ii", "iii", "iv", "v", "vi", "vii"], "Appendices": ["A", "B", "C", "D"]}.get(group)
    lis = "".join(f'<li><a href="{pg}"{" aria-current=\"page\"" if pg == current else ""}>'
                  f'<span class="num">{marks[k] if marks else "·"}</span>{html.escape(label)}</a></li>'
                  for k, (_, pg, _, label) in enumerate(items))
    return f'<h4>{html.escape(group)}</h4><ol class="matter">{lis}</ol>'


STATUS_CHIP = {"COMPLETE": "complete", "TECHNICAL REVIEW": "review", "REVISION REQUIRED": "review"}


def build():
    toc = read_toc()
    status = {r["ch"]: r["status"] for r in toc}
    files = {}
    for p in sorted((ROOT / "chapters").rglob("ch*.md")):
        if p.name.endswith("-review.md"):
            continue
        m = re.match(r"^---\n.*?chapter:\s*\"?(\w+)\"?", p.read_text(), re.S)
        if m:
            files[m.group(1).upper()] = p
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "assets").mkdir(parents=True)
    for a in (HERE / "assets").iterdir():
        shutil.copy(a, OUT / "assets" / a.name)

    order = [r["ch"] for r in toc]
    built = [c for c in order if c in files]
    for ch in built:
        meta, title, body, sections = convert(files[ch].read_text())
        st = meta.get("status", status.get(ch, ""))
        chip = STATUS_CHIP.get(st, "")
        idx = built.index(ch)
        prev_a = f'<a href="{slug_for(built[idx-1])}">← Chapter {built[idx-1]}</a>' if idx > 0 else '<a href="index.html">← Contents</a>'
        next_a = f'<a href="{slug_for(built[idx+1])}">Chapter {built[idx+1]} →</a>' if idx < len(built) - 1 else '<a href="glossary.html">Glossary →</a>'
        part = meta.get("part", "")
        head = (f'<header class="chapter-head"><div class="eyebrow">Part {part} · {html.escape(PARTS.get(part, ""))}</div>'
                f"<h1>{html.escape(title)}</h1><div class=\"meta\">"
                # Authoring status, version and depth stay in the front matter for the project records (review B12);
                # readers see only when the chapter's standards statements were last checked.
                f'<span class="chip">Standards checked {html.escape(str(meta.get("standards_checked", "")))}</span>'
                '</div></header>')
        main = f'<article class="chapter">{head}{body}<nav class="chapnav" aria-label="Chapter navigation">{prev_a}{next_a}</nav></article>'
        aside = '<aside class="onpage" aria-label="On this page"><h4>On this page</h4>' + "".join(
            f'<a href="#{i}">{html.escape(n)}</a>' for i, n in sections) + "</aside>"
        (OUT / slug_for(ch)).write_text(page(f"{title} — Identity Engineering", booknav(toc, built, ch), main, aside,
                                             mermaid="pre class=\"mermaid\"" in body))

    parts_html = []
    for pid, pname in PARTS.items():
        items = []
        for r in [r for r in toc if r["part"] == pid]:
            label = html.escape(r["title"])
            items.append(f'<li><span class="dim">{r["ch"]}</span>' + (f'<a href="{slug_for(r["ch"])}">{label}</a>' if r["ch"] in built
                                                                     else f'<span class="dim">{label}</span>') + "</li>")
        parts_html.append(f'<section class="part"><h3>Part {pid} — {html.escape(pname)}</h3><ol>{"".join(items)}</ol></section>')
    first = f'<a class="btn primary" href="{slug_for(built[0])}">Start reading: Chapter {built[0]}</a>' if built else ""
    cover = f"""<div class="cover">
<div class="eyebrow">Interactive edition</div>
<h1>Identity Engineering</h1>
<p class="subtitle">The Complete Guide to Modern Authentication, Authorization, Digital Identity, Federation and Zero Trust</p>
<p class="ai-notice" role="note"><strong>This book is AI generated. Use with caution.</strong> It was produced with an AI model under human
direction and review and can contain errors: check anything you rely on against the primary sources it cites. See
<a href="copyright.html">Copyright and publication</a>.</p>
<p style="max-width:68ch">A technical reference for identity architects and engineers, built around one continuous case study:
Enterprise One, a regulated payments and lending organization with a workforce, two million customers, five hundred partners,
two hundred microservices on Kubernetes and its first AI agents. Figures marked <em>Interactive</em> can be played, stepped through
and explored; every one has a resting state that shows its full content without interaction.</p>
<p>{first} <a class="btn" href="preface.html">Preface</a> <a class="btn" href="how-to-use.html">How to use this book</a></p>
<p class="note">{len(built)} chapters in twelve parts, 51 runnable laboratories, a glossary and indexes, and the complete
<a href="appendix-a.html">Enterprise One reference architecture</a>. The nine <a href="canonical.html">canonical diagrams</a>
that recur throughout the book are collected in Appendix B. Standards status is as checked in November 2026.</p>
<div class="parts">{"".join(parts_html)}</div>
</div>"""
    (OUT / "index.html").write_text(page("Identity Engineering", booknav(toc, built), cover))
    # Front matter, back matter and appendices: one template; previous/next follow the EXTRA order.
    present = [e for e in EXTRA if (ROOT / e[2]).exists()]
    for i, (group, pg, src, label) in enumerate(present):
        meta, title, body, sections = convert((ROOT / src).read_text())
        prev_a = f'<a href="{present[i-1][1]}">← {html.escape(present[i-1][3])}</a>' if i > 0 else '<a href="index.html">← Cover</a>'
        if group == "Front matter" and (i + 1 == len(present) or present[i + 1][0] != "Front matter") and built:
            next_a = f'<a href="{slug_for(built[0])}">Chapter {built[0]} →</a>'
        else:
            next_a = f'<a href="{present[i+1][1]}">{html.escape(present[i+1][3])} →</a>' if i + 1 < len(present) else "<span></span>"
        head = f'<header class="chapter-head"><div class="eyebrow">{html.escape(group)}</div><h1>{html.escape(title)}</h1></header>'
        main = f'<article class="chapter matter">{head}{body}<nav class="chapnav" aria-label="Page navigation">{prev_a}{next_a}</nav></article>'
        aside = ('<aside class="onpage" aria-label="On this page"><h4>On this page</h4>' + "".join(
            f'<a href="#{i_}">{html.escape(n)}</a>' for i_, n in sections[:40]) + "</aside>") if sections else ""
        (OUT / pg).write_text(page(f"{title} — Identity Engineering", booknav(toc, built, pg), main, aside))
    print(f"built {len(built)} chapter(s) -> {OUT}")


if __name__ == "__main__":
    build()
