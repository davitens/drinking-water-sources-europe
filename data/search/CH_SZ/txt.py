#!/usr/bin/env python3
"""Strip a saved page to plain text and print the lines around the given keywords.

    python txt.py /tmp/opencode/pages/<file>.html [keyword ...]

Without keywords the whole (whitespace-collapsed) text is printed. Downloaded pages are never committed.
"""
import html
import re
import sys
from pathlib import Path


def text(path):
    t = Path(path).read_text(encoding="utf-8", errors="replace")
    if path.endswith(".pdf"):
        import subprocess
        t = subprocess.run(["pdftotext", "-layout", path, "-"], capture_output=True, text=True).stdout
    else:
        t = re.sub(r"(?is)<(script|style|noscript)[^>]*>.*?</\1>", " ", t)
        t = re.sub(r"(?s)<!--.*?-->", " ", t)
        t = re.sub(r"(?i)<br\s*/?>|</p>|</div>|</li>|</h[1-6]>", "\n", t)
        t = re.sub(r"<[^>]+>", " ", t)
        t = html.unescape(t)
    t = re.sub(r"[ \t\r\f\v]+", " ", t)
    t = re.sub(r"\n\s*\n+", "\n", t)
    return t


if __name__ == "__main__":
    t = text(sys.argv[1])
    if len(sys.argv) == 2:
        print(t)
    else:
        keep = sys.argv[2:]
        for line in t.splitlines():
            low = line.lower()
            if any(k.lower() in low for k in keep):
                print(line.strip()[:600])
