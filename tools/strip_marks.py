"""Remove research-register codes and verification marks from reader text (review B4, B18).

The register (RESEARCH_REGISTER.md) keeps every code and status; the book cites sources with bibliography keys.
Only parenthesised groups that contain a mark (✔ ◐ ⚠) or a register code are rewritten: marks, codes,
"verified <date>", "register …" and bare verification sources are dropped, everything else in the group is kept.
Front matter (YAML) is left alone. Run with --dry-run to print every change first.
"""
import glob
import re
import sys

MARK = "✔◐⚠"
CODE = r"(?:C\d+A?-\d+|RV\d+-\d+|RV-LV\d+-\d+|W\d+-\d+|E\d+-\d+)"
DROP = re.compile(r"^(?:|verified|primary(?: text| source)?|catalogue(?: for .*)?|register|known history|entries|month|"
                  r"details|product feature|verbatim requirements|exact days computed|RFC Editor|"
                  r"[a-z0-9.-]+\.(?:org|io|com|gov|int|eu)|\d{4}-\d{2}-\d{2}|and|see|cf\.|"
                  r".*re-checked.*|.*verified.*|register row \d+|R\d+-\d+|for .*(?:list|status|details)|secondary|vendor|"
                  r"wording|exact .*wording|macOS version|product capability|platform detail|scope|Final status|list|"
                  r"WIMSE statuses|Streamable HTTP transport|secondary.*|row \d+|#\d+|Phase \d+ #\d+|structure|Keystore methods|"
                  r".*checked.*|pages\.nist\.gov.*|[a-z0-9.-]+\.net)$", re.I)


def clean_part(part: str) -> str:
    p = re.sub(f"[{MARK}]", "", part)
    p = re.sub(r"\bverified(?: \d{4}-\d{2}-\d{2})?(?:,)?", "", p)
    p = re.sub(r"\bregister\b", "", p)
    p = re.sub(CODE, "", p)
    p = re.sub(r"\s+", " ", p).strip(" ,:")
    return "" if DROP.match(p) else p


def rewrite_group(inner: str) -> str:
    kept = []
    for seg in inner.split(";"):
        parts = [clean_part(x) for x in seg.split(",")] if re.search(f"[{MARK}]|{CODE}", seg) else [seg.strip()]
        parts = [x for x in parts if x]
        if parts:
            kept.append(", ".join(parts))
    return "; ".join(kept)


GROUP = re.compile(r"\s?\(([^()\n]*?(?:[" + MARK + r"]|\b" + CODE + r"\b)[^()\n]*)\)")


def process(text: str) -> str:
    def repl(m):
        new = rewrite_group(m.group(1))
        lead = m.group(0)[0] if m.group(0)[0].isspace() else ""
        return f"{lead}({new})" if new else ""
    head = re.match(r"^---\n.*?\n---\n", text, re.S)
    body_start = head.end() if head else 0
    body = GROUP.sub(repl, text[body_start:])
    body = re.sub(r"(?m)(\|\s*)[✔◐]:\s+", r"\1", body)          # "✔: `SignInLogs`" in table cells
    return text[:body_start] + body


def main(dry):
    files = [f for f in glob.glob("chapters/*/ch*.md") if "review" not in f] + glob.glob("frontmatter/*.md") + \
            glob.glob("appendices/*.md")
    total = 0
    for f in sorted(files):
        old = open(f).read()
        new = process(old)
        if new != old:
            total += 1
            if dry:
                for a, b in zip(old.splitlines(), new.splitlines()):
                    if a != b:
                        for m in GROUP.finditer(a):
                            print(f"{f.split('/')[-1][:8]}: {m.group(0).strip()!r} -> {rewrite_group(m.group(1))!r}")
            else:
                open(f, "w").write(new)
    print(f"{total} files {'would change' if dry else 'changed'}")


if __name__ == "__main__":
    main("--dry-run" in sys.argv)
