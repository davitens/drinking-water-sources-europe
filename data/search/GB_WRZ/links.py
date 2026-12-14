#!/usr/bin/env python3
"""List the links on a page whose href contains a keyword (case-insensitive).

    python data/search/GB_WRZ/links.py <url> [keyword]

Used to find the WRMP24 document pages of each water company without a web search.
"""
import re
import sys
from html import unescape
from urllib.parse import urljoin

from curl_cffi import requests


def main():
    url = sys.argv[1]
    kw = (sys.argv[2] if len(sys.argv) > 2 else "").lower()
    r = requests.get(url, impersonate="chrome", timeout=90)
    print("status", r.status_code, "len", len(r.content), r.headers.get("content-type"), r.url)
    if r.status_code != 200 or b"%PDF" == r.content[:4]:
        return
    html = r.text
    seen = []
    for m in re.finditer(r'<a[^>]+href=["\']([^"\']+)["\'](?:[^>]*)>(.*?)</a>', html, flags=re.S | re.I):
        href = unescape(m.group(1))
        text = re.sub(r"<[^>]+>", " ", m.group(2))
        text = re.sub(r"\s+", " ", unescape(text)).strip()[:110]
        full = urljoin(r.url, href)
        if kw and kw not in (href + " " + text).lower():
            continue
        if (full, text) in seen:
            continue
        seen.append((full, text))
    for full, text in seen:
        print(f"{text}  ->  {full}")


if __name__ == "__main__":
    main()
