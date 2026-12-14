#!/usr/bin/env python3
"""Open a page and print its readable text (helper, nothing is committed from it).

Usage:
    python data/search/CH_AR/getpage.py <url> [<url> ...] [--main] [--proxy]

--main   keep only the <main>/<article> block, or the largest <div> block (many Swiss
         municipal sites bury the text under a huge navigation)
--proxy  fetch through the r.jina.ai text proxy (for hosts that do not answer this machine)

Pages are cached in /tmp/opencode/pages/<sha1>.txt so a second read is cheap.
"""
import hashlib
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

CACHE = Path("/tmp/opencode/pages")
CACHE.mkdir(parents=True, exist_ok=True)


def fetch(url, proxy=False):
    key = hashlib.sha1((("proxy:" if proxy else "") + url).encode()).hexdigest()
    path = CACHE / f"{key}.txt"
    if path.exists():
        return path.read_text()
    target = "https://r.jina.ai/" + url if proxy else url
    req = urllib.request.Request(target, headers={
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36",
        "Accept-Language": "de-CH,de;q=0.9,en;q=0.8",
    })
    try:
        body = urllib.request.urlopen(req, timeout=90).read()
    except Exception as exc:  # noqa: BLE001
        body = subprocess.run(["curl", "-sSL", "--max-time", "90", target],
                              capture_output=True).stdout
        if not body:
            raise SystemExit(f"FETCH FAILED {url}: {exc}")
    text = body.decode("utf-8", "replace")
    path.write_text(text)
    return text


def to_text(html, main_only=False):
    if "r.jina.ai" in html[:200] or html.lstrip().startswith(("Title:", "URL Source:")):
        return html                              # the proxy already returns markdown
    html = re.sub(r"(?is)<(script|style|noscript|svg)\b.*?</\1>", " ", html)
    if main_only:
        for tag in ("main", "article"):
            m = re.search(rf"(?is)<{tag}\b[^>]*>(.*?)</{tag}>", html)
            if m and len(re.sub(r"<[^>]+>", "", m.group(1))) > 500:
                html = m.group(1)
                break
    txt = re.sub(r"(?s)<[^>]+>", "\n", html)
    txt = (txt.replace("&nbsp;", " ").replace("&amp;", "&").replace("&quot;", '"')
              .replace("&#039;", "'").replace("&lt;", "<").replace("&gt;", ">")
              .replace("&auml;", "ä").replace("&ouml;", "ö").replace("&uuml;", "ü")
              .replace("&Auml;", "Ä").replace("&Ouml;", "Ö").replace("&Uuml;", "Ü")
              .replace("&eacute;", "é").replace("&egrave;", "è"))
    lines = [re.sub(r"\s+", " ", l).strip() for l in txt.split("\n")]
    out, prev = [], None
    for l in lines:
        if not l or l == prev:
            continue
        out.append(l)
        prev = l
    return "\n".join(out)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    main_only = "--main" in sys.argv
    proxy = "--proxy" in sys.argv
    for url in args:
        print(f"=== {url}")
        print(to_text(fetch(url, proxy=proxy), main_only=main_only)[:12000])
        print()


if __name__ == "__main__":
    main()
