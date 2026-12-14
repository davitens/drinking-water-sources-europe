#!/usr/bin/env python3
"""Open a page from this machine and print it as text.

Swiss municipal sites frequently sit behind hosts that do not answer this machine (195.65.10.x and
friends). This helper tries a direct request first and falls back to the r.jina.ai text proxy, which
also returns the page's links in Markdown. Nothing is stored in the repository.

    python data/search/CH_SH/getpage.py <url> [--links] [--grep WORD ...]

--links   print only the links (text | url)
--grep    print the lines (with one line of context) containing any of the words
"""
import hashlib
import re
import subprocess
import sys
from pathlib import Path

CACHE = Path("/tmp/opencode/ch_sh_cache")
CACHE.mkdir(parents=True, exist_ok=True)
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"


def fetch(url):
    key = hashlib.sha1(url.encode()).hexdigest()[:16]
    hit = next(iter(CACHE.glob(f"{key}.*")), None)
    if hit:
        return hit.read_text(encoding="utf-8", errors="replace"), hit.suffix.lstrip(".")

    out = CACHE / f"{key}.html"
    r = subprocess.run(["curl", "-skL", "--max-time", "45", "-A", UA, url],
                       capture_output=True, text=True, errors="replace")
    body = r.stdout or ""
    kind = "html"
    ok = r.returncode == 0 and len(body) > 1500 and "<html" in body.lower()
    if ok:
        txt = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", body)
        txt = re.sub(r"(?s)<[^>]+>", " ", txt)
        txt = re.sub(r"&nbsp;?", " ", txt)
        txt = re.sub(r"&amp;", "&", txt)
        txt = re.sub(r"&(auml|ouml|uuml|Auml|Ouml|Uuml);",
                     lambda m: {"auml": "ä", "ouml": "ö", "uuml": "ü",
                                "Auml": "Ä", "Ouml": "Ö", "Uuml": "Ü"}[m.group(1)], txt)
        txt = re.sub(r"&(szlig);", "ß", txt)
        txt = re.sub(r"&(quot|#34);", '"', txt)
        txt = re.sub(r"&(laquo|raquo|#171|#187);", '"', txt)
        txt = re.sub(r"&(ndash|mdash|#8211|#8212);", "-", txt)
        txt = re.sub(r"\s+", " ", txt)
        Path(str(out)).write_text(txt, encoding="utf-8")
        return txt, "direct"
    r = subprocess.run(["curl", "-sS", "--max-time", "90", f"https://r.jina.ai/{url}"],
                       capture_output=True, text=True, errors="replace")
    body = r.stdout or ""
    out = CACHE / f"{key}.md"
    out.write_text(body, encoding="utf-8")
    return body, "jina"


def main():
    url = sys.argv[1]
    txt, how = fetch(url)
    print(f"# {url}  ({how}, {len(txt)} chars)", file=sys.stderr)
    if "--links" in sys.argv:
        for m in re.finditer(r"\[([^\]]{0,80})\]\((https?://[^)\s]+)\)", txt):
            print(f"{m.group(1).strip()} | {m.group(2)}")
        return
    if "--grep" in sys.argv:
        words = sys.argv[sys.argv.index("--grep") + 1:]
        lines = [l.strip() for l in re.split(r"(?<=[.!?])\s+|\n", txt) if l.strip()]
        for i, l in enumerate(lines):
            if any(w.lower() in l.lower() for w in words):
                print(l[:600])
        return
    print(txt[:20000])


if __name__ == "__main__":
    main()
