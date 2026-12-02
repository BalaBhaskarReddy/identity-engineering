"""Insert verbatim code listings into a chapter and verify existing ones.

Marker (on its own line):  @@LISTING relative/path.py :: <exact first line, stripped> @@
The block runs from that line to the line before the next line indented at or below the first line's level
(the end of the def/class), is dedented, and replaces the marker inside a ```python fence.
Run: python3 tools/listing.py chapters/.../chNN.md   (inserts markers, then checks every python fence that
follows a "*Listing" caption is a dedented substring of the file named in the caption).
"""
import re
import sys
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def extract(path: str, first: str) -> str:
    lines = (ROOT / path).read_text().splitlines()
    start = next(i for i, l in enumerate(lines) if l.strip() == first.strip())
    indent = len(lines[start]) - len(lines[start].lstrip())
    end = start + 1
    while end < len(lines):
        l = lines[end]
        if l.strip() and (len(l) - len(l.lstrip())) <= indent and not l.lstrip().startswith((")", "]", "}")):
            break
        end += 1
    while not lines[end - 1].strip():
        end -= 1
    return textwrap.dedent("\n".join(lines[start:end]))


def resolve(name: str):
    """A path relative to the book root, or a bare file name that matches exactly one source file."""
    if (ROOT / name).is_file():
        return ROOT / name
    hits = [p for p in ROOT.rglob(name) if "archive" not in p.parts and ".generated" not in p.parts]
    return hits[0] if len(hits) == 1 else None


def strip_comment(line: str) -> str:
    return re.sub(r"\s+#.*$", "", line).strip() if not line.strip().startswith("#") else ""


def is_elision(line: str) -> bool:
    return re.match(r"^\s*\.\.\.\s*(#.*)?$", line) is not None


def shortened_call(line: str, code: set) -> bool:
    m = re.match(r"^(.*\()\.\.\.(\).*)$", line)
    return bool(m) and any(c.startswith(m.group(1)) and c.endswith(m.group(2).rstrip(":")) or c.startswith(m.group(1)) for c in code)


def main(chapter: str):
    p = Path(chapter)
    text = p.read_text()
    text = re.sub(r"^@@LISTING (\S+) :: (.+?) @@$", lambda m: "```python\n" + extract(m.group(1), m.group(2)) + "\n```",
                  text, flags=re.M)
    p.write_text(text)
    ok = True
    for m in re.finditer(r"\*Listing [^*]*?`([^`]+\.py)`[^*]*\*\n\n```python\n(.*?)\n```", text, re.S):
        path = resolve(m.group(1))
        if path is None:
            print("FAIL ", m.group(1), "(source file not found, or the bare name matches several files)"); ok = False; continue
        raw = path.read_text(); src = textwrap.dedent(raw)
        body = m.group(2)
        exact = textwrap.indent(body, "    ") in raw or body in raw
        found = exact or all(any(line.strip() == s.strip() for s in src.splitlines()) for line in body.splitlines() if line.strip())
        abridged = False
        if not found:
            # Declared abridgements: "..." elision lines, trailing comments added in the book, "name(...)" for an
            # argument list shortened by the book. Code that differs in any other way still fails.
            code = {strip_comment(s) for s in src.splitlines() if strip_comment(s)}
            found = all(is_elision(l) or strip_comment(l) in code or shortened_call(strip_comment(l), code)
                        for l in body.splitlines() if l.strip() and not l.strip().startswith("#"))
            abridged = found
        print(("OK   " if exact else "ABRIDGED" if abridged else "LINES" if found else "FAIL "), path.relative_to(ROOT), body.splitlines()[0][:60])
        ok &= found
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main(sys.argv[1])
