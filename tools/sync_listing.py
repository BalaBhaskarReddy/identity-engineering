"""Refresh one listing in a chapter from its source file, after the source was fixed.

Usage: python3 tools/sync_listing.py <chapter.md> <listing number> [first line of the block]
The fence after the "*Listing N —" caption is replaced by the block in the source file that starts with the
fence's first line (or the given line), using the same block rule as tools/listing.py (a def or class body).
For Rego and YAML listings the block ends at the next blank line followed by a line at column 0.
"""
import re
import sys
import textwrap
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from listing import ROOT, extract, resolve  # noqa: E402


def extract_plain(path, first):
    lines = (ROOT / path).read_text().splitlines()
    start = next(i for i, l in enumerate(lines) if l.strip() == first.strip())
    end = start + 1
    while end < len(lines) and not (not lines[end].strip() and end + 1 < len(lines) and lines[end + 1][:1] not in ("", " ", "\t", "}")):
        end += 1
    return textwrap.dedent("\n".join(lines[start:end]).rstrip())


def main(chapter, num, first=None):
    p = Path(chapter)
    text = p.read_text()
    m = re.search(r"(\*Listing " + re.escape(num) + r" — [^*]*?`([^`]+)`[^*]*\*\n\n```(\w+)\n)(.*?)(\n```)", text, re.S)
    if not m:
        raise SystemExit(f"Listing {num} not found in {chapter}")
    src, lang, body = m.group(2), m.group(3), m.group(4)
    first = first or body.splitlines()[0]
    rel = resolve(src).relative_to(ROOT)
    new = extract(str(rel), first) if lang == "python" else extract_plain(str(rel), first)
    text = text[:m.start(4)] + new + text[m.end(4):]
    p.write_text(text)
    print(f"Listing {num}: {len(body.splitlines())} -> {len(new.splitlines())} lines from {rel}")


if __name__ == "__main__":
    main(*sys.argv[1:])
