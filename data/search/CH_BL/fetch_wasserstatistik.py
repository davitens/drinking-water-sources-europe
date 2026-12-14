#!/usr/bin/env python3
"""Read the Kanton Basel-Landschaft water statistic (statistik.bl.ch) for every BL municipality.

Source: Bau- und Umweltschutzdirektion BL, Amt für Daten und Statistik / Amt für Umweltschutz und Energie,
"Wasserstatistik" — https://statistik.bl.ch/web_portal/2_3_2 (Raum und Umwelt > Wasser > Wasserversorgung).

Three tables are read per municipality, for the last year with data (2024):
  2_3_2_1?sheet=3  "Wassergewinnung - in m3/Jahr - <Gemeinde>": the Gemeinde summary —
                   Quellwasser, Grundwasser, Wasserbezüge von Dritten, Wasserabgabe an Dritte,
                   Total Wassergewinnung, private Grundwasserförderung
  2_3_2_3          "Wassergewinnungsanlagen": the municipality's own works, "Total Quellen" or
                   "Total Grundwasser", monthly
  2_3_2_4?sheet=3  "Wasserbezug/-abgabe Dritte": the counterparties of the purchases and sales

The pages are ISO-8859-1, HTML entities, thin-space thousands separators.

Output: ch_bl_wasserstatistik.csv (working file, not part of the map).
Usage: python data/search/CH_BL/fetch_wasserstatistik.py [year]
"""
import html
import re
import sys
import time
from pathlib import Path

import pandas as pd
import requests
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

HERE = Path(__file__).resolve().parent
YEAR = int(sys.argv[1]) if len(sys.argv) > 1 else 2024
BASE = "https://statistik.bl.ch/web_portal/"
S = requests.Session()
S.headers.update({"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) drinking-water-source research"})
# statistik.bl.ch serves an incomplete certificate chain (browsers complete it, curl and python do not):
# the connection is still encrypted, only the chain cannot be verified.
S.verify = False


def get(url, tries=3):
    for i in range(tries):
        r = S.get(url, timeout=60)
        if r.status_code == 200:
            for enc in ("utf-8", "latin-1"):
                try:
                    return r.content.decode(enc)
                except UnicodeDecodeError:
                    continue
            return r.content.decode("latin-1", "replace")
        time.sleep(1 + i)
    raise RuntimeError(f"{url}: HTTP {r.status_code}")


def num(s):
    s = s.replace("\xa0", " ").replace("\u2019", "").replace("'", "").replace(" ", "").strip()
    if s in ("-", "", "\u2013"):
        return None
    try:
        return float(s)
    except ValueError:
        return None


def rows(page):
    out = []
    for r in re.findall(r"<tr[^>]*>(.*?)</tr>", page, re.S):
        c = [html.unescape(re.sub(r"<[^>]+>", "", x)).replace("\xa0", " ").strip()
             for x in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", r, re.S)]
        out.append([re.sub(r"\s+", " ", x) for x in c])
    return out


def title(page):
    m = re.search(r"<h3[^>]*>(.*?)</h3>", page, re.S)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", m.group(1)))).strip() if m else ""


def municipality_ids():
    page = get(BASE + "2_3_2_1?Jahre=19&sheet=3")
    return [(v, html.unescape(n).strip())
            for v, n in re.findall(r"<option[^>]*value='(\d+)'[^>]*>([^<]*)</option>", page)]


def counterparty_ids():
    """2_3_2_4 has its own id list (83 entries, gaps): map the municipality name to that id."""
    page = get(BASE + "2_3_2_4?Jahre=19&sheet=3")
    return {html.unescape(n).strip(): v
            for v, n in re.findall(r"<option[^>]*value='(\d+)'[^>]*>([^<]*)</option>", page)}


def summary(uid):
    """2_3_2_1 sheet=3: the year rows for one municipality."""
    page = get(f"{BASE}2_3_2_1?Gemeinde={uid}&Jahre=19&sheet=3")
    best = {}
    for r in rows(page):
        if r and r[0].isdigit() and len(r) >= 7 and int(r[0]) <= YEAR:
            best[int(r[0])] = r
    if not best:
        return {}, ""
    y = max(best)
    r = best[y]
    return {"year": y, "spring": num(r[1]), "ground": num(r[2]), "bought": num(r[3]),
            "sold": num(r[4]), "total": num(r[5])}, title(page)


def own_works(uid):
    """2_3_2_3: which kind of own works the municipality reports."""
    page = get(f"{BASE}2_3_2_3?Gemeinde={uid}&Jahre=19")
    t = title(page)
    kind = "spring" if t.endswith("Total Quellen in m3") else \
           "ground" if t.endswith("Total Grundwasser in m3") else ""
    total = None
    for r in rows(page):
        if r and r[0].isdigit() and len(r) > 13:
            total = num(r[13])
    return kind, total, t


def counterparties(uid):
    """2_3_2_4 sheet=3: water bought from and sold to named utilities."""
    page = get(f"{BASE}2_3_2_4?Gemeinde={uid}&Jahre=19&sheet=3")
    buy, sell, in_buy, in_sell = {}, {}, False, False
    for r in rows(page):
        if len(r) < 2:
            continue
        label, val = r[0], r[1]
        if label == "Wasserbezug von Dritten":
            in_buy, in_sell = True, False
            continue
        if label == "Wasserabgabe an Dritte":
            in_buy, in_sell = False, True
            continue
        if label.startswith("Jahr") or label == "Wasserbezug/-abgabe Dritte":
            continue
        n = num(val) or 0.0
        if in_buy and label:
            buy[label] = n
        elif in_sell and label:
            sell[label] = n
    return buy, sell


def main():
    ids = municipality_ids()
    cids = counterparty_ids()
    print(f"{len(ids)} municipalities in the statistic's dropdown")
    out = []
    for i, (uid, name) in enumerate(ids, 1):
        s, t1 = summary(uid)
        kind, own_total, t3 = own_works(uid)
        buy, sell = {}, {}
        if name in cids:
            buy, sell = counterparties(cids[name])
        else:
            print(f"   (no 2_3_2_4 entry for {name}: no counterparty detail)")
        out.append({
            "gem_id": uid, "municipality": name,
            "year": s.get("year", ""),
            "spring_m3": s.get("spring"), "ground_m3": s.get("ground"),
            "bought_m3": s.get("bought"), "sold_m3": s.get("sold"), "total_m3": s.get("total"),
            "own_works": kind, "own_works_m3": own_total,
            "bought_from": "; ".join(f"{k}={v:.0f}" for k, v in buy.items() if v),
            "sold_to": "; ".join(f"{k}={v:.0f}" for k, v in sell.items() if v),
        })
        print(f"{i:2d} {name:22s} {s.get('year')} spring {s.get('spring') or 0:>9.0f} "
              f"ground {s.get('ground') or 0:>10.0f} bought {s.get('bought') or 0:>10.0f} "
              f"sold {s.get('sold') or 0:>9.0f}")
        time.sleep(0.15)
    df = pd.DataFrame(out)
    df.to_csv(HERE / "ch_bl_wasserstatistik.csv", index=False)
    print(f"\nwrote {HERE / 'ch_bl_wasserstatistik.csv'} ({len(df)} rows)")


if __name__ == "__main__":
    main()
