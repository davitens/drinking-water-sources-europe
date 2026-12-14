"""Catalonia, municipality by municipality, as COMARCA AVERAGES from the ACA's 2014 inventory of municipal supply sources.

    python scripts/build_cat.py

Source: Agència Catalana de l'Aigua, press release of 10 July 2014 on its inventory of municipal drinking-water supply sources
(ab8275fd-c40d-4c58-bc94-c0f68ed11ec7.pdf, saved in data/raw/es_cat). Its table gives, for 27 comarques, the number of
groundwater and surface intakes. It names no municipality, so each municipality of a comarca takes the comarca's split.
Municipality list and comarca membership: Idescat correspondence table (data/raw/es_cat/idescat_municipis_comarques.csv).

The split is by number of intakes, not by volume or population. A kind above 50% of the intakes wins, otherwise Mixed.
Rows are marked value_type = "average" and say so in averaging. Originals always win (build_map.py ranks averages last).

Idescat's 6-digit municipality code is the 5-digit INE code (the GISCO LAU_ID) followed by a check digit.
Six municipalities carry a different name in the two sources (merged or renamed); they are paired by code.

Output: data/places_cat_average_communes.csv
"""
import re
import subprocess
import unicodedata
from pathlib import Path

import geopandas as gpd
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
PDF = ROOT / "data" / "raw" / "es_cat" / "ab8275fd-c40d-4c58-bc94-c0f68ed11ec7.pdf"
IDESCAT = ROOT / "data" / "raw" / "es_cat" / "idescat_municipis_comarques.csv"
LAU = ROOT / "data" / "raw" / "gisco_lau" / "LAU_RG_01M_2021_4326.shp"
URL = "https://govern.cat/govern/docs/2014/07/10/09/42/ab8275fd-c40d-4c58-bc94-c0f68ed11ec7.pdf"
YEAR = 2014


def key(text):
    text = unicodedata.normalize("NFKD", str(text)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z]", "", text)


def pdf_intakes():
    """Comarca -> (groundwater intakes, surface intakes), read from the table.

    A row lists its numbers in column order: groundwater, then surface. A row with one number has no surface intakes.
    """
    lines = subprocess.run(["pdftotext", "-layout", str(PDF), "-"], capture_output=True, text=True,
                           check=True).stdout.splitlines()
    head = next(l for l in lines if "Subterrània" in l and "Superficial" in l)
    out = {}
    for line in lines[lines.index(head) + 1:]:
        if line.strip().startswith("10 de juliol"):
            break
        m = re.match(r"^\s*([A-Za-zÀ-ÿ' ,\-]+?)\s{2,}", line)
        if not m or not re.search(r"[A-Za-zÀ-ÿ]", m.group(1)):
            continue
        numbers = [int(n) for n in re.findall(r"\d+", line[m.end():])]
        if not numbers:
            continue
        out[m.group(1).strip()] = (numbers[0], numbers[1] if len(numbers) > 1 else 0)
    return out


def category(sub, sur):
    if sub + sur == 0:
        return None
    if sub / (sub + sur) > 0.5:
        return "Groundwater"
    if sur / (sub + sur) > 0.5:
        return "Surface water"
    return "Mixed"


def main():
    counts = pdf_intakes()
    idescat = pd.read_csv(IDESCAT, dtype=str)
    idescat["lau_id"] = idescat["codi_municipi"].str[:5]
    lau = gpd.read_file(LAU, where="CNTR_CODE='ES'", ignore_geometry=True)[["LAU_ID", "LAU_NAME"]]
    lau = lau[lau["LAU_ID"].str[:2].isin(["08", "17", "25", "43"])]
    idescat = idescat.merge(lau, left_on="lau_id", right_on="LAU_ID", how="left")
    print("municipalities without a GISCO unit:", int(idescat["LAU_ID"].isna().sum()), "of", len(idescat))

    comarca_key = {key(name): name for name in counts}
    rows, unmatched = [], set()
    for _, m in idescat.iterrows():
        name = m["nom_comarca"]
        k = key(name.replace("Pallars Jussà", "Pallars Jussa"))
        found = next((c for c in counts if key(c.split(",")[0]) == k or key(c.split(",")[0]) == key(name)), None)
        if found is None:
            unmatched.add(name)
            continue
        sub, sur = counts[found]
        cat = category(sub, sur)
        if cat is None:
            continue
        rows.append({
            "country": "ES", "lau_id": m["lau_id"], "name": m["LAU_NAME"] if isinstance(m["LAU_NAME"], str) else m["nom_municipi"],
            "category": cat,
            "evidence": f"Comarca average, {name}: {sub} groundwater and {sur} surface intakes in the ACA 2014 inventory "
                        f"(by number of intakes)",
            "year": YEAR, "basis": "ACA 2014 inventory of municipal supply sources, intakes by comarca; "
                                   "Idescat code table for membership",
            "source_url": URL, "value_type": "average",
            "averaging": "Comarca average: the comarca's split of supply intakes (groundwater or surface, by number "
                         "of intakes, not volume) is given to every municipality of the comarca. Not measured for "
                         "the municipality.",
        })
    if unmatched:
        print("comarques without an ACA count:", sorted(unmatched))
    out = pd.DataFrame(rows)
    out.to_csv(ROOT / "data" / "places_cat_average_communes.csv", index=False)
    print("comarques read:", len(counts), "| municipalities with an average:", len(out))
    print(out["category"].value_counts().to_string())


if __name__ == "__main__":
    main()
