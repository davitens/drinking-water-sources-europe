#!/usr/bin/env python3
"""Read the drinking-water pages of Graubünden commune websites in parallel and print the origin sentences.

    python data/search/CH_GR/scan_gr.py --limit 30            # largest communes first
    python data/search/CH_GR/scan_gr.py --only Scuol Poschiavo

Direct HTTP first; if the host refuses this machine (many Bündner commune sites do), the page is read through the
text reader https://r.jina.ai/ and the CSV notes say so. Discovery only: sentences printed here are re-opened on the
live page before they are quoted in CH_GR.csv. Nothing is written to disk.
"""
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urljoin

import pandas as pd
import requests

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/131.0.0.0 Safari/537.36")
SITES = Path("/tmp/opencode/ch_gr_sites.csv")
MUNI = Path(__file__).resolve().parent / "municipalities.csv"
LINK = re.compile(r"(wasser|aqua|acqua|aua|quell|brunnen|trink|sorgent|poz|fontan|versorgung|"
                  r"approvvigionamento|betrieb|werke|azienda|servizi)", re.I)
SKIP = re.compile(r"(abwasser|afwasser|afla|acque-reflue|cloaca|kanal|entsorgung|hallenbad|schwimmbad|"
                  r"wasserschaden|hochwasser|wasserkraft|trinkwasserpreis|wasserhärte|badi|wasserlinie|"
                  r"hochwasserschutz)", re.I)
KEYS = ("Grundwasser", "Quell", "Seewasser", "Trinkwasser", "Wasserfassung", "Brunnen", "Pumpwerk", "Fassung",
        "Bergquellen", "Herkunft", "stammt", "gewinnt", "gewonnen", "bezieht", "beziehen", "Flusswasser",
        "aufbereitet", "Quellwasser", "sorgente", "falda", "acqua potabile", "lago", "pozzo", "Prozent",
        "Anteil", "%")


def clean(html):
    html = re.sub(r"<script.*?</script>", " ", html, flags=re.S | re.I)
    html = re.sub(r"<style.*?</style>", " ", html, flags=re.S | re.I)
    t = re.sub(r"<[^>]+>", " ", html)
    for a, b in (("&nbsp;", " "), ("&amp;", "&"), ("&quot;", '"'), ("&#039;", "'"), ("&auml;", "ä"),
                 ("&ouml;", "ö"), ("&uuml;", "ü"), ("&szlig;", "ss"), ("&eacute;", "é"),
                 ("&agrave;", "à"), ("&egrave;", "è"), ("&ndash;", "-"), ("&rsquo;", "'")):
        t = t.replace(a, b)
    return re.sub(r"\s+", " ", t)


def fetch(url, timeout=12):
    """(status, text, final_url, via) — via='jina' when the text reader was used."""
    try:
        r = requests.get(url, timeout=timeout, headers={"User-Agent": UA,
                                                      "Accept-Language": "de-CH,de;q=0.9,en;q=0.6"})
        if r.status_code < 400 and len(r.text) > 500:
            return r.status_code, clean(r.text), r.url, "direct"
    except Exception:  # noqa: BLE001
        pass
    try:
        j = "https://r.jina.ai/" + url
        r = requests.get(j, timeout=60, headers={"User-Agent": UA})
        if r.status_code < 400:
            t = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", r.text)
            t = re.sub(r"\]\([^)]*\)", "]", t)
            return r.status_code, clean(t), url, "jina"
    except Exception:  # noqa: BLE001
        pass
    return 0, "", url, "fail"


def sentences(t, n=10):
    out = []
    for m in re.finditer(r"[^.\n]{0,300}(?:%s)[^.\n]{0,300}\." % "|".join(re.escape(k) for k in KEYS), t):
        s = m.group(0).strip()
        if len(s) < 45 or s in out:
            continue
        out.append(s[:520])
        if len(out) >= n:
            break
    return out


def links(t, base):
    out = []
    for href in re.findall(r"\((https?://[^)\s]+)\)|(?:href=\")([^\"#]+)", t):
        u = href[0] or href[1]
        if not u:
            continue
        u = urljoin(base, u)
        if LINK.search(u) and not SKIP.search(u):
            out.append(u.split("#")[0])
    for sm in ("sitemap.xml", "sitemap_index.xml", "wp-sitemap.xml"):
        try:
            s = requests.get(base.rstrip("/") + "/" + sm, timeout=12, headers={"User-Agent": UA})
            if s.status_code == 200 and "<" in s.text:
                locs = re.findall(r"<loc>(.*?)</loc>", s.text) or re.findall(r"https?://[^<\s]+", s.text)
                out += [u for u in locs if LINK.search(u) and not SKIP.search(u)]
        except Exception:  # noqa: BLE001
            pass
    return list(dict.fromkeys(out))[:9]


def one(row):
    name, pop, site = row
    if not isinstance(site, str) or not site:
        return f"\n### {name} ({pop:.0f}) — no site in the official list"
    base = "https://" + site
    out = [f"\n### {name} ({pop:.0f}) {base}"]
    st, t, final, via = fetch(base + "/")
    if st == 0:
        out.append("  FAIL home")
        return "\n".join(out)
    out.append(f"  home [{st}/{via}] {len(t)}b")
    pages = [base + "/"] + links(t, base)
    for p in pages:
        s2, t2, f2, via2 = fetch(p)
        if s2 == 0:
            continue
        ss = sentences(t2)
        if ss:
            out.append(f"  --- {f2} [{via2}]")
            out.extend("    * " + s for s in ss)
    return "\n".join(out)


def main():
    args = sys.argv[1:]
    limit = int(args[args.index("--limit") + 1]) if "--limit" in args else 999
    only = args[args.index("--only") + 1:] if "--only" in args else []
    m = pd.read_csv(MUNI, dtype=str)
    m["bfs"] = m["LAU_ID"].str[2:]
    m["pop"] = m["POP_2021"].astype(float)
    s = pd.read_csv(SITES, dtype=str)
    d = m.merge(s, on="bfs", how="left").sort_values("pop", ascending=False)
    if only:
        d = d[d["LAU_NAME"].isin(only) | d["name"].isin(only)]
    d = d.head(limit)
    rows = [(r.LAU_NAME, r.pop, r.site if isinstance(r.site, str) else "") for r in d.itertuples()]
    with ThreadPoolExecutor(max_workers=6) as ex:
        for txt in ex.map(one, rows):
            print(txt, flush=True)


if __name__ == "__main__":
    main()
