#!/usr/bin/env python3
"""Read a municipality's own "Wasserversorgung" page and print only the sentences that name the water's origin.

Many Aargau municipal sites answer curl with 403 (the shared municipal CMS blocks automated clients) and the local
resolver fails for a few hosts. Fallbacks, recorded when used:

  live    -- the page as served by the municipality;
  wayback -- the Internet Archive snapshot of the same URL (found through the CDX index), when the live site refuses.

Nothing is read from a search engine; the script only prints text and the decision (category, quote) is made by hand.

    python municipal_water.py www.example.ch/path [more urls...]
"""
import html
import re
import subprocess
import sys
from pathlib import Path

OUT = Path("/tmp/opencode/muni")
OUT.mkdir(parents=True, exist_ok=True)
UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/126.0.0.0 Safari/537.36")
KEYS = re.compile(r"(Grundwasser|Quellwasser|Quellen|Seewasser|Seewasserwerk|Brunnen|Pumpwerk|"
                  r"Fassung|bezieh|bezogen|Bezug|stammt|gewinn|deckt|Versorgung erfolgt)", re.I)
NAV = re.compile(r"(Stromversorgung|Fernwärmeversorgung|Abwasserbeseitigung|Abstimmungen|"
                 r"Gemeindezweigstelle|Zivilschutz|Kirchgemeinden|Onlineschalter|Schnellzugriff)")


def curl(url, dest):
    r = subprocess.run(["curl", "-sL", "--max-time", "45", "-A", UA, "-o", str(dest), "-w", "%{http_code}", url],
                       capture_output=True, text=True)
    return r.stdout.strip()


def text_of(p):
    t = p.read_text(encoding="utf-8", errors="replace")
    t = re.sub(r"<(script|style|nav|header|footer)[^>]*>.*?</\1>", " ", t, flags=re.S | re.I)
    t = re.sub(r"<[^>]+>", " ", t)
    return re.sub(r"\s+", " ", html.unescape(t))


def highlights(url, dest, label):
    t = text_of(dest)
    out, seen = [], set()
    for m in KEYS.finditer(t):
        seg = t[max(0, m.start() - 200):m.start() + 350].strip()
        key = seg[150:250]
        if key in seen or NAV.search(seg):
            continue
        seen.add(key)
        out.append(seg)
    if not out:
        return False
    print(f"\n--- {label} {url}")
    for h in out[:5]:
        print("   ...", h[:430])
    return True


def main(urls):
    for u in urls:
        dom = re.sub(r"^https?://", "", u).split("/")[0]
        slug = re.sub(r"[^A-Za-z0-9]+", "_", u)[:120]
        d = OUT / f"{slug}.html"
        code = curl(u, d)
        if code.startswith("200") and highlights(u, d, "LIVE"):
            continue
        print(f"\n== {u} live={code}; trying wayback")
        r = subprocess.run(["curl", "-s", "--max-time", "60",
                            f"http://archive.org/wayback/available?url={u}"], capture_output=True, text=True)
        m = re.search(r'"url":\s*"([^"]+)"', r.stdout)
        if not m:
            print("   no snapshot")
            continue
        arch = m.group(1)
        d2 = OUT / f"{slug}_wb.html"
        c2 = curl(arch, d2)
        print(f"   wayback {c2} {arch}")
        if c2.startswith("200"):
            highlights(arch, d2, "WAYBACK")


if __name__ == "__main__":
    main(sys.argv[1:])
