#!/usr/bin/env python3
"""Discovery helper for CH-LU: fetch a municipality site, list water links, fetch the
most promising pages and print the sentences that name a water source.

Usage: python3 crawl.py <domain> [<domain> ...]
Bloqued hosts (i-web.ch etc.) are read through the r.jina.ai text proxy; the page
itself is the source, the proxy only transports it.
"""
import re
import sys
import time
from pathlib import Path

import requests

OUT = Path("/tmp/opencode/lu/pages")
OUT.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"}
KEYS = ("wasser", "trinkwasser", "versorgung", "quelle", "grundwasser", "brunnen", "seewasser")
HITS = ("grundwasser", "quell", "seewasser", "seewasser", "see ", "prozent", " %", "herkunft", "fassung",
        "brunnen", "versorgungsgebiet", "bezug", "wasserbezug", "seewasseranteil", "trinkwasser")


def fetch(url, force_proxy=False):
    if not force_proxy:
        try:
            r = requests.get(url, headers=UA, timeout=12, allow_redirects=True)
            if r.status_code == 200 and len(r.content) > 500:
                return r.text, r.url, "direct"
        except Exception:
            pass
    try:
        r = requests.get("https://r.jina.ai/" + url, headers={"User-Agent": "curl/8"}, timeout=45)
        if r.status_code == 200:
            return r.text, url, "jina"
    except Exception:
        pass
    return None, url, "fail"


def to_text(html_or_md):
    if "Markdown Content:" in html_or_md:
        return html_or_md
    t = re.sub(r"<script.*?</script>", " ", html_or_md, flags=re.S)
    t = re.sub(r"<style.*?</style>", " ", t, flags=re.S)
    t = re.sub(r"<br\s*/?>", "\n", t)
    t = re.sub(r"</(p|div|li|h\d|tr|td)>", "\n", t)
    t = re.sub(r"<[^>]+>", " ", t)
    t = (t.replace("&nbsp;", " ").replace("&amp;", "&").replace("&auml;", "ä").replace("&ouml;", "ö")
         .replace("&uuml;", "ü").replace("&Auml;", "Ä").replace("&Ouml;", "Ö").replace("&Uuml;", "Ü")
         .replace("&szlig;", "ss").replace("&eacute;", "é").replace("&agrave;", "à"))
    t = re.sub(r"[ \t]+", " ", t)
    t = re.sub(r"\n\s*\n+", "\n", t)
    return t


def links(html_or_md, base):
    if "Markdown Content:" in html_or_md:
        raw = re.findall(r"\]\((https?://[^)\s]+)\)", html_or_md)
        return [u for u in dict.fromkeys(raw)]
    raw = re.findall(r'href="([^"#]+)"', html_or_md)
    out = []
    for u in dict.fromkeys(raw):
        if u.startswith("//"):
            u = "https:" + u
        elif u.startswith("/"):
            m = re.match(r"(https?://[^/]+)", base)
            u = m.group(1) + u if m else u
        if u.startswith("http"):
            out.append(u)
    return out


def sentences(text, width=260):
    text = re.sub(r"\s+", " ", text)
    parts = re.split(r"(?<=[.!?])\s+", text)
    return [p.strip()[:width] for p in parts
            if any(k in p.lower() for k in HITS) and len(p.strip()) > 40]


def run(domain):
    start = domain if domain.startswith("http") else "https://" + domain
    html, url, how = fetch(start)
    if not html:
        print(f"### {domain}: FAILED")
        return
    txt = to_text(html)
    name = re.sub(r"\W+", "_", domain)[:40]
    (OUT / f"{name}_home.txt").write_text(txt[:200000], encoding="utf-8")
    cands = [u for u in links(html, url) if any(k in u.lower() for k in KEYS)
             and not any(x in u.lower() for x in (".jpg", ".png", ".pdf.png", "mailto", "javascript"))]
    print(f"### {domain} [{how}] {url} | {len(txt)} chars | {len(cands)} water links")
    for u in cands[:12]:
        print("   link:", u[:160])
    for i, u in enumerate(cands[:4]):
        h2, u2, how2 = fetch(u)
        if not h2:
            continue
        t2 = to_text(h2)
        (OUT / f"{name}_{i}.txt").write_text(t2[:200000], encoding="utf-8")
        print(f"--- {u2} [{how2}] {len(t2)} chars")
        for s in sentences(t2)[:12]:
            print("   *", s)
        time.sleep(0.5)


if __name__ == "__main__":
    for d in sys.argv[1:]:
        run(d)
