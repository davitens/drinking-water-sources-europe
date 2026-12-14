#!/usr/bin/env python3
"""Sweep CH-LU municipality sites: for each domain, fetch the home page, follow links
whose URL *or anchor text* mentions water, and write a compact report (links +
sentences that name a source) to /tmp/opencode/lu/sweep_<tag>.log.
Pages are cached in /tmp/opencode/lu/pages. PDFs are converted with pdftotext when
available.

Usage: python3 sweep.py <tag> <domain> [<domain> ...]
"""
import re
import subprocess
import sys
import time
from pathlib import Path

import requests

OUT = Path("/tmp/opencode/lu")
PAGES = OUT / "pages"
PAGES.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"}
WKEYS = ("wasser", "trinkwasser", "versorgung", "quelle", "grundwasser", "brunnen", "seewasser", "herkunft",
         "wasserherkunft", "qualitaet", "qualität")
HITS = ("grundwasser", "quell", "seewasser", "seen", "see ", "prozent", "%", "herkunft", "fassung", "brunnen",
        "versorgungsgebiet", "bezug", "trinkwasser", "pumpwerk", "wasserfassung", "wasserverhältnis")
SKIP = (".jpg", ".jpeg", ".png", ".gif", ".svg", ".webp", ".mp4", "mailto", "javascript", "tel:", ".zip", ".docx",
        "facebook", "instagram", "linkedin", "youtube", "twitter", "xing", "vimeo", "sharer", "share")
RATE = 2.5


def fetch(url, force_proxy=False):
    if not force_proxy:
        try:
            r = requests.get(url, headers=UA, timeout=12, allow_redirects=True)
            if r.status_code == 200 and len(r.content) > 500:
                ct = r.headers.get("content-type", "")
                if "pdf" in ct or url.lower().endswith(".pdf"):
                    return ("PDF", r.content), r.url, "direct"
                return r.text, r.url, "direct"
        except Exception:
            pass
    for attempt in range(3):
        try:
            r = requests.get("https://r.jina.ai/" + url, headers={"User-Agent": "curl/8"}, timeout=60)
            if r.status_code == 200:
                time.sleep(RATE)
                return r.text, url, "jina"
            time.sleep(8 * (attempt + 1))
        except Exception:
            time.sleep(4)
    return None, url, "fail"


def to_text(x):
    if isinstance(x, tuple) and x[0] == "PDF":
        try:
            p = subprocess.run(["pdftotext", "-layout", "-", "-"], input=x[1], capture_output=True, timeout=60)
            return p.stdout.decode("utf-8", "replace")
        except Exception:
            return ""
    if "Markdown Content:" in x:
        return x
    t = re.sub(r"<script.*?</script>", " ", x, flags=re.S)
    t = re.sub(r"<style.*?</style>", " ", t, flags=re.S)
    t = re.sub(r"<br\s*/?>", "\n", t)
    t = re.sub(r"</(p|div|li|h\d|tr|td)>", "\n", t)
    t = re.sub(r"<[^>]+>", " ", t)
    t = (t.replace("&nbsp;", " ").replace("&amp;", "&").replace("&auml;", "ä").replace("&ouml;", "ö")
         .replace("&uuml;", "ü").replace("&Auml;", "Ä").replace("&Ouml;", "Ö").replace("&Uuml;", "Ü")
         .replace("&szlig;", "ss").replace("&eacute;", "é").replace("&agrave;", "à").replace("&egrave;", "è")
         .replace("&#39;", "'").replace("&quot;", '"').replace("&ndash;", "–"))
    t = re.sub(r"[ \t]+", " ", t)
    t = re.sub(r"\n\s*\n+", "\n", t)
    return t


def links(x, base):
    """[(url, anchor_text)] from HTML, or URLs from jina markdown."""
    if isinstance(x, tuple) or "Markdown Content:" in x:
        md = x if isinstance(x, str) else ""
        return [(u, "") for u in dict.fromkeys(re.findall(r"\]\((https?://[^)\s]+)\)", md))]
    raw = re.findall(r'<a\s[^>]*href="([^"#]+)"[^>]*>(.*?)</a>', x, flags=re.S | re.I)
    root = re.match(r"(https?://[^/]+)", base)
    out, seen = [], set()
    for u, txt in raw:
        txt = re.sub(r"<[^>]+>", " ", txt)
        txt = re.sub(r"\s+", " ", txt).strip()
        if u.startswith("//"):
            u = "https:" + u
        elif u.startswith("/") and root:
            u = root.group(1) + u
        if not u.startswith("http") or u in seen:
            continue
        seen.add(u)
        out.append((u, txt))
    return out


def sentences(text, width=300):
    text = re.sub(r"\s+", " ", text)
    parts = re.split(r"(?<=[.!?])\s+", text)
    out = []
    for p in parts:
        pl = p.lower()
        if len(p.strip()) > 35 and any(k in pl for k in HITS):
            out.append(p.strip()[:width])
    return out


def run(domain, fh):
    start = domain if domain.startswith("http") else "https://" + domain
    html, url, how = fetch(start)
    name = re.sub(r"\W+", "_", domain)[:40]
    if not html:
        print(f"### {domain}: FAILED", file=fh, flush=True)
        return
    txt = to_text(html)
    (PAGES / f"{name}_home.txt").write_text(txt[:300000], encoding="utf-8")
    pairs = links(html, url)
    cands = [(u, t) for u, t in pairs
             if not any(s in u.lower() for s in SKIP)
             and (any(k in u.lower() for k in WKEYS) or any(k in t.lower() for k in WKEYS))]
    cands.sort(key=lambda p: (0 if "wasser" in p[0].lower() else 1, 0 if "trinkwasser" in p[0].lower() else 1,
                              len(p[0])))
    print(f"### {domain} [{how}] {url} | {len(txt)} chars | {len(cands)} candidates", file=fh, flush=True)
    for u, t in cands[:10]:
        fh.write(f"   link: {u[:165]}  [{t[:60]}]\n"); fh.flush()
    seen, n = set(), 0
    for i, (u, t) in enumerate(cands):
        key = re.sub(r"^https?://(www\.)?", "", u).rstrip("/")
        if key in seen:
            continue
        seen.add(key)
        h2, u2, how2 = fetch(u)
        if not h2:
            continue
        t2 = to_text(h2)
        (PAGES / f"{name}_{i}.txt").write_text(t2[:300000], encoding="utf-8")
        print(f"--- {u2} [{how2}] {len(t2)} chars", file=fh, flush=True)
        for s in sentences(t2)[:14]:
            fh.write("   * " + s + "\n"); fh.flush()
        n += 1
        if n >= 5:
            break


if __name__ == "__main__":
    tag = sys.argv[1]
    with open(OUT / f"sweep_{tag}.log", "w", encoding="utf-8") as fh:
        for d in sys.argv[2:]:
            run(d, fh)
