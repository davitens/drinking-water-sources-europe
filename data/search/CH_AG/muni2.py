#!/usr/bin/env python3
"""Find and read a municipality's water page (live, else the newest Internet Archive snapshot).

    python muni2.py domain [domain ...]

For each domain: try https://<domain>/wasserversorgung/ and the two or three water-looking URLs the live home page
links to; if the home page is blocked, take the newest archived water-looking URLs from the Internet Archive CDX index.
Only sentences about the origin of the water are printed (Grundwasser, Quellen, Seewasser, Pumpwerk, Fassung, Bezug,
"stammt", "versorgt").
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
GOOD = re.compile(r"(Grundwasser|Quellwasser|Quellen|Quellfassung|Seewasser|Seewasserwerk|Pumpwerk|Fassung|"
                  r"bezieh|bezogen|Bezug|stammt|gewinn|deckt|versorgt|Wasserverbund|angereichert|Versickerung)", re.I)
NAV = re.compile(r"(Stromversorgung|Fernwärmeversorgung|Abwasserbeseitigung|Abstimmungen|Gemeindezweigstelle|"
                 r"Mitteilungsblatt|Onlineschalter|Schnellzugriff|Zivilschutz|Sozialdienst)")


def curl(url, dest):
    r = subprocess.run(["curl", "-sL", "--max-time", "45", "-A", UA, "-o", str(dest), "-w", "%{http_code}", url],
                       capture_output=True, text=True)
    return r.stdout.strip()


def text_of(p):
    t = p.read_text(encoding="utf-8", errors="replace")
    t = re.sub(r"<(script|style|nav|header|footer|form)[^>]*>.*?</\1>", " ", t, flags=re.S | re.I)
    t = re.sub(r"<[^>]+>", " ", t)
    return re.sub(r"\s+", " ", html.unescape(t))


def show(url, dest, label):
    t = text_of(dest)
    segs, seen = [], set()
    for m in GOOD.finditer(t):
        seg = t[max(0, m.start() - 260):m.start() + 380].strip()
        key = seg[200:300]
        if key in seen or NAV.search(seg):
            continue
        seen.add(key)
        segs.append(seg)
    if segs:
        print(f"\n--- {label} {url}")
        for s in segs[:4]:
            print("   ...", s[:440])
        return True
    return False


def cdx(domain):
    url = (f"http://web.archive.org/cdx/search/cdx?url={domain}&matchType=domain&output=text"
           f"&fl=original,timestamp&collapse=urlkey&limit=6000")
    r = subprocess.run(["curl", "-s", "--max-time", "90", url], capture_output=True, text=True)
    return [tuple(l.split()) for l in r.stdout.splitlines() if len(l.split()) == 2]


def main(domains):
    for dom in domains:
        print(f"\n================ {dom}")
        got = False
        for path in ["/wasserversorgung/", "/verwaltung/werke/wasserversorgung/", "/werke/wasserversorgung/"]:
            u = f"https://{dom}{path}"
            d = OUT / (re.sub(r"[^A-Za-z0-9]+", "_", u)[:120] + ".html")
            if curl(u, d).startswith("200") and show(u, d, "LIVE"):
                got = True
                break
        if got:
            continue
        rows = cdx(dom)
        cand = [(u, ts) for u, ts in rows if re.search(r"wasser", u, re.I) and not re.search(r"\.(jpg|png|pdf)$", u, re.I)]
        seen = set()
        for u, ts in sorted(cand, key=lambda x: x[1], reverse=True):
            k = re.sub(r"\d+", "", u)[:90]
            if k in seen:
                continue
            seen.add(k)
            arch = f"http://web.archive.org/web/{ts}/{u}"
            d = OUT / (re.sub(r"[^A-Za-z0-9]+", "_", u)[:110] + f"_{ts}.html")
            c = curl(arch, d)
            if c.startswith("200") and show(arch, d, "WAYBACK"):
                print(f"   [cdx rows {len(rows)}]")
                break
        else:
            print("   nothing found (live blocked, no archived water page)")


if __name__ == "__main__":
    main(sys.argv[1:])
