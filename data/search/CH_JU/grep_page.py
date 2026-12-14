#!/usr/bin/env python3
"""Fetch a page/PDF and print the paragraphs that mention water-origin keywords.

Used to read commune and utility pages without keeping the crawled pages (they are
git-ignored; only the URL goes into the README).

    python data/search/CH_JU/grep_page.py <url> [<url> ...]
"""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

KEY = re.compile(
    r"(provenance|origine|sources?\b|nappe|puits|forage|captage|eau potable|trinkwasser|"
    r"grundwasser|quelle|brunnen|lac\b|rivi[eè]re|doubs|allaine|sorne|"
    r"approvisionnement|distribution|r[eé]seau)",
    re.I,
)


def text_of(url: str) -> str:
    with tempfile.TemporaryDirectory() as d:
        out = Path(d) / "p"
        r = subprocess.run(["curl", "-sSL", "--max-time", "60", "-A",
                            "Mozilla/5.0 (X11; Linux x86_64)", url, "-o", str(out)],
                           capture_output=True, text=True)
        if r.returncode != 0 or not out.exists():
            return f"!! fetch failed: {r.stderr.strip()}"
        head = out.read_bytes()[:1024]
        if head.startswith(b"%PDF"):
            r = subprocess.run(["pdftotext", "-layout", str(out), "-"],
                               capture_output=True, text=True)
            return r.stdout
        r = subprocess.run(["python3", "-c", """
import sys,re,html
raw=open(sys.argv[1],'rb').read().decode('utf-8','replace')
raw=re.sub(r'(?is)<(script|style|nav|footer|header)[^>]*>.*?</\\\\1>',' ',raw)
raw=re.sub(r'(?s)<[^>]+>','\\n',raw)
raw=html.unescape(raw)
print(raw)
""", str(out)], capture_output=True, text=True)
        return r.stdout


def links_of(url: str) -> list[str]:
    with tempfile.TemporaryDirectory() as d:
        out = Path(d) / "p"
        subprocess.run(["curl", "-sSL", "--max-time", "60", "-A",
                        "Mozilla/5.0 (X11; Linux x86_64)", url, "-o", str(out)],
                       capture_output=True, text=True)
        if not out.exists():
            return []
        raw = out.read_bytes().decode("utf-8", "replace")
    hrefs = re.findall(r'href="([^"]+)"', raw, re.I)
    keep = [h for h in hrefs if re.search(r"(eau|wasser|water|qualit|trink)", h, re.I)]
    return list(dict.fromkeys(keep))


def main():
    if sys.argv[1:2] == ["--links"]:
        for url in sys.argv[2:]:
            print(f"\n===== {url}")
            for h in links_of(url)[:40]:
                print(" ", h)
        return
    for url in sys.argv[1:]:
        print(f"\n===== {url}")
        t = text_of(url)
        if t.startswith("!!"):
            print(t)
            continue
        blocks = [re.sub(r"[ \t]+", " ", b).strip() for b in re.split(r"\n\s*\n|\n(?=\s*$)", t)]
        seen = set()
        for b in blocks:
            b = " ".join(b.split())
            if len(b) < 40 or b in seen or not KEY.search(b):
                continue
            seen.add(b)
            print("-", b[:1200])


if __name__ == "__main__":
    main()
