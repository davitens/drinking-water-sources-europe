#!/usr/bin/env python3
"""Read the county environment agencies' (DJM/ANMAP) media libraries, commune by commune.

Each county agency publishes, per commune, the **environmental permit of the commune's
water service** („autorizația de mediu”, activity CAEN 3600 „captarea, tratarea și
distribuția apei”) and the memorii de prezentare of the communes' projects. The permit
carries a „Activitatea autorizată → Dotări → Surse / Instalații de captare” block that
names the intake and its kind, which is the evidence used for the seventh pass of
`RO_RO21.csv`.

The site is a WordPress instance, so the media library is listable without scraping:

    https://djm<county>.anmap.gov.ro/wp-json/wp/v2/media?per_page=100&page=N

County → host: Suceava djmsv (site 59), Vaslui djmvs (63), Neamț djmnt (67),
Iași djmis (42), Bacău djmbc (14). The number in the upload path is the WordPress
site id, not a county code.

Usage:
    python data/search/RO_RO21/djm_index.py            # index the five counties
    python data/search/RO_RO21/djm_index.py --match    # match the file's empty rows

Writes the index to /tmp/djm_media.jsonl (not committed; the documents themselves
must not be committed either). Then fetch the documents that name a commune and grep
them for „sursa de apă”; the scanned permits need OCR (Tesseract, `-l ron`).
"""
import json
import re
import sys
import unicodedata
import urllib.request

HOSTS = {"Neamt": "djmnt", "Suceava": "djmsv", "Iasi": "djmis", "Vaslui": "djmvs", "Bacau": "djmbc"}
OUT = "/tmp/djm_media.jsonl"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (research; water-source survey)"})
    with urllib.request.urlopen(req, timeout=90) as r:
        return r.read(), dict(r.headers)


def fold(s):
    s = unicodedata.normalize("NFD", str(s))
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return s.translate(str.maketrans({"ş": "s", "ţ": "t", "ă": "a", "â": "a", "î": "i"})).lower()


def index():
    out = open(OUT, "w")
    for county, host in HOSTS.items():
        page, pages, n = 1, None, 0
        while True:
            url = (f"https://{host}.anmap.gov.ro/wp-json/wp/v2/media?per_page=100&page={page}"
                   "&_fields=id,date,source_url,title,mime_type")
            body, hdrs = get(url)
            items = json.loads(body)
            pages = pages or int(hdrs.get("X-WP-TotalPages") or 1)
            for it in items:
                out.write(json.dumps({"county": county, "host": host, "id": it["id"],
                                      "date": it["date"][:10], "url": it["source_url"],
                                      "title": it.get("title", {}).get("rendered", ""),
                                      "mime": it.get("mime_type", "")}) + "\n")
                n += 1
            if page >= pages or not items:
                break
            page += 1
        print(county, host, n, "items")
    out.close()


def match():
    """List, per empty commune of RO_RO21.csv, the library files whose name mentions it."""
    import pandas as pd
    base = __file__.rsplit("/RO_RO21/", 1)[0]
    d = pd.read_csv(f"{base}/RO_RO21.csv", dtype={"lau_id": str})
    m = pd.read_csv(f"{base}/RO_RO21/municipalities.csv", dtype={"LAU_ID": str})
    x = d.merge(m.rename(columns={"LAU_ID": "lau_id", "LAU_NAME": "mn"})[["lau_id", "mn", "county"]],
                on="lau_id", how="left")
    media = [json.loads(l) for l in open(OUT)]
    by = {}
    for it in media:
        by.setdefault(fold(it["county"]), []).append(it)
    for _, r in x[x.status.isin(["no source found", "needs check"])].iterrows():
        name = r.mn.replace("Municipiul ", "").replace("Oraş ", "").replace("Oraș ", "").strip()
        f = fold(name)
        hits = []
        for it in by.get(fold(r.county), []):
            fn = it["url"].split("/")[-1]
            if re.search(r"(?<![a-z])" + re.escape(f) + r"(?![a-z])", fold(it["title"]) + " " + fold(fn)):
                hits.append((it["date"], fn))
        print(f"\n### {r.county} / {r.mn} [{r.status}] {len(hits)} files")
        for dt, fn in sorted(hits, reverse=True)[:8]:
            print("   ", dt, fn[:110])


if __name__ == "__main__":
    match() if "--match" in sys.argv else index()
