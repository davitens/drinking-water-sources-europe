#!/usr/bin/env python3
"""Fetch one page or PDF for the GB water-resource-zone pass and print (or search) its text.

    python data/search/GB_WRZ/fetch.py <url> [search-term]

Some water-company sites answer 403 to a bare curl (Cloudflare / AWS WAF), so the request is made
with curl_cffi impersonating Chrome. PDFs are converted with pdftotext. Nothing is written into the
repository: downloads are cached under /tmp/opencode/gb_wrz_cache so a second look costs nothing.
"""
import hashlib
import re
import subprocess
import sys
from pathlib import Path

from curl_cffi import requests

CACHE = Path("/tmp/opencode/gb_wrz_cache")


def fetch(url):
    CACHE.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha1(url.encode()).hexdigest()[:16]
    meta = CACHE / (key + ".url")
    if meta.exists() and meta.read_text().strip() == url:
        body_file = CACHE / (key + ".bin")
        if body_file.exists():
            return body_file.read_bytes(), (CACHE / (key + ".ct")).read_text().strip()
    r = requests.get(url, impersonate="chrome", timeout=120)
    r.raise_for_status()
    (CACHE / (key + ".url")).write_text(url)
    (CACHE / (key + ".bin")).write_bytes(r.content)
    (CACHE / (key + ".ct")).write_text(r.headers.get("content-type", ""))
    return r.content, r.headers.get("content-type", "")


def to_text(body, ctype):
    if body[:4] == b"%PDF" or "pdf" in ctype:
        p = CACHE / "t.pdf"
        p.write_bytes(body)
        return subprocess.run(["pdftotext", "-layout", str(p), "-"], capture_output=True,
                              text=True).stdout
    s = body.decode("utf-8", "replace")
    s = re.sub(r"<(script|style).*?</\1>", " ", s, flags=re.S | re.I)
    s = re.sub(r"<br\s*/?>|</p>|</div>|</h[1-6]>|</li>|</tr>", "\n", s, flags=re.I)
    s = re.sub(r"<[^>]+>", " ", s)
    from html import unescape
    s = unescape(s)
    s = re.sub(r"[ \t\xa0]+", " ", s)
    return re.sub(r"\n\s*\n+", "\n", s)


def main():
    url = sys.argv[1]
    term = sys.argv[2] if len(sys.argv) > 2 else None
    body, ctype = fetch(url)
    text = to_text(body, ctype)
    if not term:
        print(text[:12000])
        return
    hits = [m.start() for m in re.finditer(re.escape(term), text, flags=re.I)]
    if not hits:
        print(f"(no occurrence of {term!r}; first 2500 characters)\n")
        print(text[:2500])
        return
    print(f"{len(hits)} hits for {term!r}")
    for h in hits[:8]:
        print("...", re.sub(r"\s+", " ", text[max(0, h - 500):h + 700]), "...\n")


if __name__ == "__main__":
    main()
