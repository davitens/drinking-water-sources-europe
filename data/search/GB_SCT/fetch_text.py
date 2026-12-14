#!/usr/bin/env python3
"""Fetch one page or PDF and print its text, for checking a source quoted in GB_SCT.csv.

    python data/search/GB_SCT/fetch_text.py <url> [search-term]

HTML is stripped of tags and scripts; PDFs are converted with pdftotext. Some sites (e.g.
scottishwater.co.uk) answer 403 to a bare curl, so browser-like headers are sent. Only the text is
printed: nothing is saved to the repository (downloaded files are git-ignored / temporary).
"""
import re
import subprocess
import sys
import tempfile
import urllib.request
from html import unescape
from pathlib import Path

HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,application/pdf,*/*;q=0.8",
    "Accept-Language": "en-GB,en;q=0.9",
}


def get(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=90) as r:
        return r.read(), r.headers.get_content_type()


def to_text(body, ctype):
    if body[:4] == b"%PDF" or "pdf" in ctype:
        with tempfile.NamedTemporaryFile(suffix=".pdf") as f:
            f.write(body)
            f.flush()
            return subprocess.run(["pdftotext", "-layout", f.name, "-"], capture_output=True,
                                  text=True).stdout
    s = body.decode("utf-8", "replace")
    s = re.sub(r"<(script|style).*?</\1>", " ", s, flags=re.S | re.I)
    s = re.sub(r"<br\s*/?>|</p>|</div>|</h[1-6]>|</li>|</tr>", "\n", s, flags=re.I)
    s = re.sub(r"<[^>]+>", " ", s)
    s = unescape(s)
    s = re.sub(r"[ \t\xa0]+", " ", s)
    return re.sub(r"\n\s*\n+", "\n", s)


def main():
    url = sys.argv[1]
    term = sys.argv[2] if len(sys.argv) > 2 else None
    body, ctype = get(url)
    text = to_text(body, ctype)
    if not term:
        print(text[:8000])
        return
    hits = [m.start() for m in re.finditer(re.escape(term), text, flags=re.I)]
    if not hits:
        print(f"(no occurrence of {term!r}; first 2000 characters)\n")
        print(text[:2000])
        return
    for h in hits[:6]:
        print("...", re.sub(r"\s+", " ", text[max(0, h - 400):h + 600]), "...\n")


if __name__ == "__main__":
    main()
