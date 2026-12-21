"""Type unsearched Romanian LAU rows from ANAR's drinking-water protection zones.

Usage: python data/search/RO/apply_anar_intakes.py RO_RO12 [path/to/LAU_RG_01M_2021_4326.shp]

Source: ANAR, "Zone protejate - Captari de apă destinate potabilizării" (data.gov.ro, CC BY 4.0),
https://data.gov.ro/dataset/b661ed9b-8b38-4fe4-becb-c0f7a3c351df: 3,577 sanitary protection zones of
drinking-water intakes (HG 930/2005). Each zone's EU protected-area code carries the kind of water body
abstracted: "ROAB09GW0215" (GW = groundwater), "...RW..." (river), "...LW..." (lake).

Rule, only for rows still `no source found` with notes exactly "not searched (time box)":
a LAU takes a kind when every protection zone whose representative point lies inside it AND whose name
contains the LAU's name (whole words, accents and "Oraş"/"Municipiul" dropped) is of that one kind.
Intakes named as farms, factories, hospitals, hotels, army units or private SRLs that are not water utilities
are dropped first. Checked against the Romanian rows already typed from other sources: see the region README. The misses are suburban communes with their own wells that also take water from a city's
surface network, hence confidence `low`.
"""
import io
import re
import sys
import tempfile
import unicodedata
import urllib.request
import zipfile
from pathlib import Path

import geopandas as gpd
import pandas as pd

SEARCH = Path(__file__).resolve().parent.parent
STEM = sys.argv[1]
LAU = sys.argv[2] if len(sys.argv) > 2 else "data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp"
PAGE = "https://data.gov.ro/dataset/b661ed9b-8b38-4fe4-becb-c0f7a3c351df"
ZIP = PAGE + "/resource/894d0009-19cc-44c1-b590-015dade0fa54/download/captari.zip"
NAME = "ANAR, Zone protejate: Captari de apă destinate potabilizării (data.gov.ro)"
KIND = {"GW": "Groundwater", "RW": "Surface water", "LW": "Surface water"}
# Private, industrial and institutional intakes are not the public supply; a company intake counts only for a
# water or communal-services utility; a named reservoir ("Acumulare …") usually feeds a city, not the commune;
# intakes "in executie" (being built), "in conservare" (mothballed) or "rezerva" (backup) are not the current supply
NOT_PUBLIC = (r"dezafect|hotel|pensiun|\bferm[aei]?\b|fabric|\bind\b|industr|spital|manast|cabana|motel|camping|tabara|"
              r"scoala|\bum\s?\d|militar|abator|\blact|\blapte\b|\bcarne\b|\bbere\b|mobila|ciment|\bmina\b|cariera|"
              r"plasament|agro|avicol|\bpui\b|vinalcool|peco|benzinar|\bsca\b|imbuteliere|^acumulare|^lac\b|brutar|"
              r"vama|frontier|sanatate|cooperativ|sucuri|platforma|transare|\bf\b|in executie|in conservare|rezerva|"
              r"agrement|\bcentrul? de\b|medicin|universit|miniera|petroleum|club|cartier rezidential|sportiv")
UTILITY = (r"compania de apa|apa canal|apa tarnavei|apa prod|apa serv|aquaserv|apaserv|aqua calimani|aquatim|"
           r"servicii|gospod|comunal|utilit|harviz|\bgo\b|nova apa|vital|aquabis|secom|edilaqua")


def norm(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower().replace("-", " ")
    return re.sub(r"^(oras|municipiul)\s+", "", s).strip()


tmp = Path(tempfile.mkdtemp())
zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(ZIP, timeout=300).read())).extractall(tmp)
zones = gpd.read_file(next(tmp.rglob("*.shp")))
zones = zones[zones.localid.str[6:8].isin(KIND)].copy()
zones["geometry"] = zones.geometry.representative_point()
lau = gpd.read_file(LAU)
lau = lau[lau.CNTR_CODE == "RO"].to_crs(zones.crs)[["LAU_ID", "LAU_NAME", "geometry"]]
j = gpd.sjoin(zones, lau, predicate="within")
j["nm"] = j.nametext.map(norm)
j = j[[re.search(rf"\b{re.escape(norm(l))}\b", n) is not None for l, n in zip(j.LAU_NAME, j.nm)]]
j = j[~j.nm.str.contains(NOT_PUBLIC) & ~(j.nm.str.contains(r"\bs ?c\b|\bsrl\b|\bsa\b") & ~j.nm.str.contains(UTILITY))]

# Self-check: agreement with Romanian rows already typed from other sources (not from this rule)
pred = j.groupby("LAU_ID").localid.agg(lambda s: set(s.str[6:8].map(KIND)))
pred = pred[pred.map(len) == 1].map(lambda s: next(iter(s)))
known = pd.concat(pd.read_csv(f, dtype=str) for f in SEARCH.glob("RO_RO*.csv"))
known = known[(known.status == "found") & ~known.source_name.fillna("").str.startswith("ANAR")]
m = known.merge(pred.rename("pred"), left_on="lau_id", right_index=True)
print(f"check: {len(m)} known rows, {(m.pred == m.found_category).mean():.1%} agree")

path = SEARCH / f"{STEM}.csv"
df = pd.read_csv(path, dtype=str, keep_default_na=False)
todo = (df.status == "no source found") & (df.notes == "not searched (time box)")
n = 0
for i in df.index[todo]:
    z = j[j.LAU_ID == df.at[i, "lau_id"]]
    kinds = set(z.localid.str[6:8].map(KIND))
    if len(kinds) != 1:
        continue
    kind = kinds.pop()
    quotes = "; ".join(f'"{a.strip()}" ({b})' for a, b in zip(z.nametext, z.localid))
    df.loc[i, ["found_category", "confidence", "source_name", "source_url", "year", "status"]] = [
        kind, "low", NAME, PAGE, "2022", "found"]
    df.at[i, "evidence"] = (f"Drinking-water protection zone(s) inside this LAU and named after it: {quotes}. "
                            "In the EU protected-area code GW = groundwater body, RW = river, LW = lake.")
    df.at[i, "notes"] = (f"region-wide: ANAR drinking-water protection zones; all {len(z)} zone(s) named after "
                         "the LAU are of one kind. A neighbouring town's network may also supply it.")
    n += 1
df.to_csv(path, index=False)
f = df[todo & (df.status == "found")]
print(STEM, "typed", n, "of", int(todo.sum()), "unsearched rows;", f.population.astype(int).sum(), "people;",
      f.found_category.value_counts().to_dict())
