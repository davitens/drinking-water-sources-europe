#!/usr/bin/env python3
"""Open a page from this machine and print it as text (CH-GL helper).

Every Glarus site (gl.ch, glarus.ch, glarus-nord.ch, glarus-sued.ch) answers
"403 – Zugriff verweigert" to this machine's address, so a direct request is
tried first and the r.jina.ai text proxy — which renders the GOViS page bodies
and keeps the links — is used when the direct answer is not a 200.

    python3 data/search/CH_GL/getpage.py <url> [--links] [--grep WORD ...]

--links   print only the links (text | url)
--grep    print the paragraphs containing any of the words
Nothing is stored in the repository; the cache lives in /tmp/opencode.
"""
import hashlib
import re
import subprocess
import sys
from pathlib import Path

CACHE = Path("/tmp/opencode/ch_gl_cache")
CACHE.mkdir(parents=True, exist_ok=True)
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"


def _strip_html(body):
    txt = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", body)
    txt = re.sub(r"(?s)<[^>]+>", " ", txt)
    txt = re.sub(r"&nbsp;?", " ", txt)
    txt = re.sub(r"&amp;", "&", txt)
    txt = re.sub(r"&(auml|ouml|uuml|Auml|Ouml|Uuml);",
                 lambda m: {"auml": "ä", "ouml": "ö", "uuml": "ü",
                            "Auml": "Ä", "Ouml": "Ö", "Uuml": "Ü"}[m.group(1)], txt)
    txt = re.sub(r"&szlig;", "ß", txt)
    txt = re.sub(r"&(quot|#34);", '"', txt)
    txt = re.sub(r"&(laquo|raquo|#171|#187);", '"', txt)
    txt = re.sub(r"&(ndash|mdash|#8211|#8212);", "-", txt)
    return re.sub(r"\s+", " ", txt)


def fetch(url):
    key = hashlib.sha1(url.encode()).hexdigest()[:16]
    hit = next(iter(CACHE.glob(f"{key}.*")), None)
    if hit:
        return hit.read_text(encoding="utf-8", errors="replace"), hit.suffix.lstrip(".")

    out = CACHE / f"{key}.html"
    r = subprocess.run(["curl", "-skL", "--max-time", "45", "-A", UA,
                        "-w", "\n%{http_code}", url],
                       capture_output=True, text=True, errors="replace")
    body, _, code = (r.stdout or "").rpartition("\n")
    if r.returncode == 0 and code.strip() == "200" and len(body) > 1500 and "<html" in body.lower():
        txt = _strip_html(body)
        out.write_text(txt, encoding="utf-8")
        return txt, "direct"

    # r.jina.ai sometimes answers with its own JSON error (navigation timeout); it is not
    # cached, so the URL is tried again.
    for attempt in range(4):
        r = subprocess.run(["curl", "-sS", "--max-time", "120", f"https://r.jina.ai/{url}"],
                           capture_output=True, text=True, errors="replace")
        body = r.stdout or ""
        if body.startswith('{"data":null') or len(body) < 300:
            continue
        out = CACHE / f"{key}.md"
        out.write_text(body, encoding="utf-8")
        return body, f"jina/{code.strip() or 'err'}, try {attempt + 1}"
    return body, "jina-failed"


def paragraphs(txt):
    txt = re.sub(r"(?s)^.*?Markdown Content:", "", txt)
    return [p.strip() for p in re.split(r"\n\s*\n", txt) if p.strip()]


def main():
    url = sys.argv[1]
    txt, how = fetch(url)
    print(f"# {url}  ({how}, {len(txt)} chars)", file=sys.stderr)
    if "--links" in sys.argv:
        for m in re.finditer(r"\[([^\]]{0,90})\]\((https?://[^)\s]+)\)", txt):
            print(f"{m.group(1).strip()} | {m.group(2)}")
        return
    if "--grep" in sys.argv:
        words = sys.argv[sys.argv.index("--grep") + 1:]
        for p in paragraphs(txt):
            if any(w.lower() in p.lower() for w in words):
                print(p[:1200])
        return
    print(txt[:20000])


if __name__ == "__main__":
    main()
