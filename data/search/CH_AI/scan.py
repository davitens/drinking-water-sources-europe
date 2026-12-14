#!/usr/bin/env python3
"""Scan a municipal website for its water page (helper; nothing is committed).

Usage:
    python data/search/CH_AR/scan.py <base-url> [<base-url> ...]

Fetches the home page (direct, then through the r.jina.ai text proxy if the host does not
answer this machine), lists the links whose text or address mentions water, and prints the
readable text of the pages it finds.
"""
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

CACHE = Path("/tmp/opencode/pages")
CACHE.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"}
KW = re.compile(r"(?i)wasser|trinkwasser|versorg|quelle|brunnen|werk|infrastruktur")


def fetch(url, proxy=False):
    name = re.sub(r"[^a-zA-Z0-9]+", "_", url)[-120:] + ("_proxy" if proxy else "") + ".html"
    path = CACHE / name
    if path.exists() and path.stat().st_size > 500:
        return path.read_text()
    target = "https://r.jina.ai/" + url if proxy else url
    try:
        body = urllib.request.urlopen(urllib.request.Request(target, headers=UA), timeout=15).read()
        if len(body) < 500:
            raise ValueError("too small")
    except Exception:  # noqa: BLE001
        if proxy:
            print(f"  (proxy failed for {url})")
            return ""
        return fetch(url, proxy=True)
    text = body.decode("utf-8", "replace")
    path.write_text(text)
    return text


def links(html, base):
    out = []
    for m in re.finditer(r"\[([^\]]{1,90})\]\((https?://[^)]+)\)", html):
        text, url = m.group(1), m.group(2)
        if KW.search(text) or KW.search(url):
            out.append((text.strip(), url))
    for m in re.finditer(r'href="([^"]+)"[^>]*>([^<]{0,80})<', html):
        url, text = m.group(1), m.group(2)
        if not url.startswith("http"):
            continue
        if KW.search(text) or KW.search(url):
            out.append((text.strip(), url))
    seen, uniq = set(), []
    for t, u in out:
        if u not in seen:
            seen.add(u)
            uniq.append((t, u))
    return uniq


def main():
    for base in sys.argv[1:]:
        print(f"\n############ {base}")
        html = fetch(base)
        if not html:
            print("  UNREACHABLE (direct and proxy)")
            continue
        for t, u in links(html, base)[:40]:
            print(f"  {t[:70]:<70} {u}")


if __name__ == "__main__":
    main()
