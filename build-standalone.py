#!/usr/bin/env python3
"""Generate the standalone, single-file portfolio from index.html.

index.html is the source of truth. It links the resume as a sibling file,
which breaks the moment the page is emailed or shared on its own. This
script inlines the PDF as a data: URI so the result is one self-contained
file with a working download.

Usage: python3 build-standalone.py
"""

import base64
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent
SOURCE = ROOT / "index.html"
RESUME = ROOT / "Vishal-Singh-D365-CE-Resume.pdf"
TARGET = ROOT / "vishal-singh-portfolio.html"

# The one anchor whose href gets swapped for an inlined copy of the PDF.
LINK_RE = re.compile(
    r'(<a\b[^>]*\bid="resumeDownload"[^>]*\bhref=")([^"]*)(")'
)


def main() -> int:
    for path in (SOURCE, RESUME):
        if not path.exists():
            print(f"error: {path.name} not found", file=sys.stderr)
            return 1

    html = SOURCE.read_text(encoding="utf-8")
    data_uri = "data:application/pdf;base64," + base64.b64encode(
        RESUME.read_bytes()
    ).decode("ascii")

    html, count = LINK_RE.subn(lambda m: m.group(1) + data_uri + m.group(3), html)
    if count != 1:
        print(
            f"error: expected exactly one #resumeDownload href, found {count}",
            file=sys.stderr,
        )
        return 1

    TARGET.write_text(html, encoding="utf-8")
    print(
        f"wrote {TARGET.name} "
        f"({TARGET.stat().st_size / 1024:.0f} KB, resume inlined from {RESUME.name})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
