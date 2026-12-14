#!/usr/bin/env python3
"""Find the drinking-water page of every Ticino comune and dump its text.

    python data/search/CH_TI/crawl_municipal_sites.py

Ticino has no cantonal register of drinking-water origins (see CH_TI_README.md): each comune, or the
intercommunal utility that serves it, publishes its own "etichettatura dell'acqua potabile" with a
"Provenienza dell'acqua" line. This script speeds up the hunt for that page:

1. build a candidate site for every comune of `CH_TI/municipalities.csv` from its name
   (`https://www.<slug>.ch`, `https://www.<slug>.ti.ch`, `https://<slug>.ch`);
2. keep the domains that answer, fetch the homepage, one navigation level (`servizi`, `amministrazione`,
   `ambiente`, `ufficio tecnico` …) and the sitemap, and keep every link that looks like water
   (`acqu`, `potabil`, `approvvig`, `etichett`, `sorgent`, `idric`);
3. fetch up to 10 of those pages per comune and write their text to `/tmp/opencode/ti/crawl.json`.

Nothing is written inside the repository: the pages are crawled pages and must not be committed
(CONTRIBUTING.md). Read the JSON, then quote the origin line in `build_ch_ti.py`.
"""
import concurrent.futures as cf
import html
import json
import re
import subprocess
import unicodedata
from pathlib import Path
from urllib.parse import urljoin

import pandas as pd

BASE = Path(__file__).resolve().parent
OUT = Path("/tmp/opencode/ti/crawl.json")
UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/120 Safari/537.36")
KW = re.compile(r"acqu|potabil|approvvig|etichett|sorgent|erogaz|idric", re.I)


def get(url, timeout=20):
    r = subprocess.run(["curl", "-sL", "--max-time", str(timeout), "-A", UA, url],
                       capture_output=True, text=True, errors="replace")
    return r.stdout


def text(h):
    h = re.sub(r"<script.*?</script>", " ", h, flags=re.S | re.I)
    h = re.sub(r"<style.*?</style>", " ", h, flags=re.S | re.I)
    return re.sub(r"\n\s*\n+", "\n", html.unescape(re.sub(r"<[^>]+>", "\n", h)))


def links(h, base):
    out = []
    for m in re.finditer(r'<a[^>]+href="([^"]*)"[^>]*>(.*?)</a>', h, re.S | re.I):
        u = m.group(1).strip()
        if not u or u.startswith(("#", "javascript:", "mailto:", "tel:")):
            continue
        out.append((urljoin(base, u), " ".join(re.sub(r"<[^>]+>", "", m.group(2)).split())))
    return out


def slug(name):
    n = unicodedata.normalize("NFKD", name.lower().replace("'", "").replace("’", ""))
    return re.sub(r"[^a-z0-9]+", "", n)


def candidate_sites(name):
    s = slug(name)
    out = [f"https://www.{s}.ch", f"https://www.{s}.ti.ch", f"https://{s}.ch"]
    if "-" in name.lower():
        first = slug(name.split("-")[0])
        out += [f"https://www.{first}.ch", f"https://{first}.ch"]
    return out


def resolves(url):
    r = subprocess.run(["curl", "-sIL", "--max-time", "12", "-A", UA, url],
                       capture_output=True, text=True)
    return bool(re.search(r"\s(200|301|302|303|307|308)\b", r.stdout.split("\n")[0] if r.stdout else ""))


def one(rec):
    lid, name = rec
    site = next((u for u in candidate_sites(name) if resolves(u)), None)
    out = {"lau_id": lid, "name": name, "site": site, "pages": {}}
    if not site:
        return out
    h = get(site)
    if not h:
        return out
    cands = [u for u, t in links(h, site) if KW.search(u) or KW.search(t)]
    for u, t in links(h, site):
        if re.search(r"serviz|amministr|ambiente|ufficio|territorio|vivere|comune|aziend", u + t, re.I):
            cands += [x for x, y in links(get(u, 12), u) if KW.search(x) or KW.search(y)]
    for u in dict.fromkeys(cands):
        if len(out["pages"]) >= 10:
            break
        ph = get(u)
        if len(ph) > 500:
            out["pages"][u] = text(ph)[:25000]
    return out


def main():
    m = pd.read_csv(BASE / "municipalities.csv", dtype={"lau_id": str})
    m = m[~m.lau_name.str.contains("Lago|Comunanza")]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with cf.ThreadPoolExecutor(8) as ex:
        res = list(ex.map(one, zip(m.lau_id, m.lau_name)))
    OUT.write_text(json.dumps(res, ensure_ascii=False))
    with_site = sum(1 for r in res if r["site"])
    with_pages = sum(1 for r in res if r["pages"])
    print(f"{len(res)} comuni: {with_site} sites found, {with_pages} with water pages; wrote {OUT}")


if __name__ == "__main__":
    main()
