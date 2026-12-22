#!/usr/bin/env python3
"""Overlay FBiH rows on data/search/BA.csv from the WATSAN FBiH project's municipality profiles
(https://www.watsanfbih.org/opcine.php, section "Tehnički podaci – Vodoopskrba").

    python data/search/BA/apply_watsan.py [path/to/opcine.html]

With the saved page given, every quote is checked against its text before writing.
"""
import csv
import html
import re
import sys
from pathlib import Path

CSV = Path(__file__).resolve().parents[1] / "BA.csv"
URL = "https://www.watsanfbih.org/opcine.php"
SRC = "WATSAN FBiH (Federalno ministarstvo poljoprivrede, vodoprivrede i šumarstva), Općine – Tehnički podaci, Vodoopskrba"
G = "Groundwater"
ROWS = {
    "BA-FBIH-SIROKI-BRIJEG": (G, "medium", ["Vodozahvat se nalazi na vrelu rijeke Lištice"],
                              "Karst spring of the Lištica (Lištica vrelo); covers most of the town and some suburbs."),
    "BA-FBIH-BOSANSKO-GRAHOVO": (G, "medium", ["Izvorište za glavni gradski vodovod na kojem se kaptira voda je 10 km udaljeno selo Peći."],
                                 "Captured spring at Peći, plus the Studeno vrelo and Grmuša vrelo springs."),
    "BA-FBIH-GLAMOC": (G, "medium", ["Sistem Goništa kao najveći sistem snabdijeva se iz 2 bušena bunara (Vrba i Suvalj)"],
                       "Boreholes Vrba and Suvalj in the Glamoč polje (30 l/s), plus the Dumaca and Ajazma springs."),
    "BA-FBIH-KUPRES-FBIH": (G, "medium", ["Voda se sa četiri postojeća izvorišta (Hajdarevac, Šadinac, Točak i Bašinac) korisnicima distribuira"],
                            "Four springs."),
    "BA-FBIH-PROZOR-RAMA": (G, "medium", ["Transport vode u sustavu obavlja se sa vrela Krupić"],
                            "Krupić spring supplies the town of Prozor and sixteen settlements around Rama lake."),
    "BA-FBIH-DOBOJ-JUG": ("Bank filtration", "low", ["Općina Doboj Jug vodom se opskrbljuje putem vode iz rijeke Bosne.",
                                                     "Sustav opskrbe sastoji se od 3 bunara sa ukupnim kapacitetom od 30 l/s"],
                          "Three wells (30 l/s) taking Bosna river water: read as bank filtration, hence low. 96% of people connected."),
}


def norm(s):
    return " ".join(s.split())


def page_text(path):
    t = open(path, encoding="utf-8", errors="ignore").read()
    t = re.sub(r"<script.*?</script>|<style.*?</style>", "", t, flags=re.S)
    return norm(html.unescape(re.sub(r"<[^>]+>", " ", t)))


if len(sys.argv) > 1:
    text = page_text(sys.argv[1])
    bad = [q for v in ROWS.values() for q in v[2] if norm(q) not in text]
    assert not bad, f"quotes not found: {bad}"
    print("all quotes found in", sys.argv[1])

with open(CSV, encoding="utf-8", newline="") as f:
    rows = list(csv.reader(f))
h = {c: i for i, c in enumerate(rows[0])}
seen = set()
for r in rows[1:]:
    if r[h["lau_id"]] in ROWS:
        cat, conf, quotes, note = ROWS[r[h["lau_id"]]]
        r[h["found_category"]], r[h["confidence"]] = cat, conf
        r[h["evidence"]] = "WATSAN FBiH profile: " + " … ".join(f'"{q}"' for q in quotes)
        r[h["source_name"]], r[h["source_url"]], r[h["year"]], r[h["status"]] = SRC, URL, "undated", "found"
        old = re.search(r"List source:.*? canton\.", r[h["notes"]])  # keep the list source, drop the earlier search note
        r[h["notes"]] = note + (" " + old.group(0) if old else "")
        seen.add(r[h["lau_id"]])
assert seen == set(ROWS), set(ROWS) - seen
with open(CSV, "w", encoding="utf-8", newline="") as f:
    csv.writer(f, lineterminator="\r\n").writerows(rows)
print(f"updated {len(seen)} rows")
