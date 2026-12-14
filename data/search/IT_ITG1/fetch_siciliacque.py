#!/usr/bin/env python3
"""Extract the per-comune ZFI / source table from the Siciliacque quality map.

The page https://www.siciliacque.it/chi-siamo/qualita-dell-acqua/ embeds the whole
map dataset in the JavaScript variable `window.poiData`.  For every comune it lists
the "Zone di Fornitura Idro-potabile" (ZFI) that serve it, and every ZFI carries the
`title` which is the "Fonte di approvvigionamento della ZFI" (the intake or the
treatment plant the water comes from).

Usage:  python3 fetch_siciliacque.py           -> writes siciliacque_zfi.csv
The HTML itself is NOT committed (see CONTRIBUTING.md).
"""
import csv
import json
import re
import sys
import urllib.request

URL = "https://www.siciliacque.it/chi-siamo/qualita-dell-acqua/"


def main() -> int:
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0 (research; drinking-water dataset)"})
    html = urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "replace")
    i = html.find("window.poiData = [")
    if i < 0:
        print("window.poiData not found on the page", file=sys.stderr)
        return 1
    data, _ = json.JSONDecoder().raw_decode(html[i + len("window.poiData = "):])

    # comune -> ordered list of (zfi id, fonte)
    per_comune: dict[str, dict[int, str]] = {}
    zfi_comuni: dict[int, set[str]] = {}
    zfi_title: dict[int, str] = {}
    zfi_url: dict[int, str] = {}
    for poi in data:
        name = poi["name"]
        per_comune.setdefault(name, {})
        for z in poi.get("zao", []):
            zid = z["id"]
            zfi_title[zid] = re.sub(r"\s+", " ", z["title"]).strip()
            zfi_url[zid] = z["url"]
            per_comune[name][zid] = zfi_title[zid]
            zfi_comuni.setdefault(zid, set()).add(name)

    with open("siciliacque_zfi.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["comune_siciliacque", "zfi_ids", "fonti", "n_zfi", "zfi_urls"])
        for name in sorted(per_comune):
            zs = per_comune[name]
            w.writerow([
                name,
                " ".join(str(k) for k in zs),
                " | ".join(zs[k] for k in zs),
                len(zs),
                " ".join(zfi_url[k] for k in zs),
            ])

    with open("siciliacque_zfi_zones.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["zfi_id", "fonte", "n_comuni", "comuni", "url"])
        for zid in sorted(zfi_title, key=lambda k: zfi_title[k]):
            w.writerow([zid, zfi_title[zid], len(zfi_comuni.get(zid, ())),
                        "; ".join(sorted(zfi_comuni.get(zid, ()))), zfi_url[zid]])

    print(f"comuni: {len(per_comune)} | ZFI: {len(zfi_title)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
