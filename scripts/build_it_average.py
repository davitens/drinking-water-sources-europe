"""Italy, comune by comune, as a REGIONAL AVERAGE: each comune takes its region's split of drinking-water abstraction.

    python scripts/build_it_average.py

Source: ISTAT, Censimento delle acque per uso civile 2020, table 3 "Prelievi di acqua per uso potabile per tipologia di
fonte e regione" (workbook Istat_Tavole_Censimento_acque_2020-21122022.xlsx, saved in data/raw/it_istat).

This is an average, not a measurement of the comune. Table 3 gives the 2020 volume abstracted for drinking water in each
region by kind of source. Springs and wells count as groundwater, rivers, natural lakes and reservoirs as surface water,
sea and brackish water as desalinated seawater. A region takes the kind above 50% of its abstraction, otherwise "Mixed".
Every comune of the region gets the region's value. Rows are marked value_type = "average" and say so in averaging.

The region of a comune is the region of its province: the first three digits of its LAU_ID are the ISTAT province code.

Output: data/places_it_average_communes.csv
"""
from pathlib import Path

import geopandas as gpd
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw" / "it_istat" / "Istat_Tavole_Censimento_acque_2020-21122022.xlsx"
LAU = ROOT / "data" / "raw" / "gisco_lau" / "LAU_RG_01M_2021_4326.shp"
URL = "https://www.istat.it/tavole-di-dati/censimento-delle-acque-per-uso-civile-anno-2020/"
SHEET = "Tav 3"

# ISTAT province codes (first three digits of the comune code) by region, as in Table 3 of the census
REGION_PROVINCES = {
    "Piemonte": "001 002 003 004 005 006 096 103",
    "Valle d'Aosta/Vallée d'Aoste": "007",
    "Liguria": "008 009 010 011",
    "Lombardia": "012 013 014 015 016 017 018 019 020 097 098 108",
    "Trentino-Alto Adige/Südtirol": "021 022",
    "Veneto": "023 024 025 026 027 028 029",
    "Friuli-Venezia Giulia": "030 031 032 093",
    "Emilia-Romagna": "033 034 035 036 037 038 039 040 099",
    "Toscana": "045 046 047 048 049 050 051 052 053 100",
    "Umbria": "054 055",
    "Marche": "041 042 043 044 109",
    "Lazio": "056 057 058 059 060",
    "Abruzzo": "066 067 068 069",
    "Molise": "070 094",
    "Campania": "061 062 063 064 065",
    "Puglia": "071 072 073 074 075 110",
    "Basilicata": "076 077",
    "Calabria": "078 079 080 101 102",
    "Sicilia": "081 082 083 084 085 086 087 088 089",
    "Sardegna": "090 091 092 095 111",
}
KIND = {"Sorgente": "G", "Pozzo": "G", "Corso d'acqua superficiale": "S", "Lago naturale": "S",
        "Bacino artificiale": "S", "Acque marine o salmastre": "D"}
NAME = {"G": "Groundwater", "S": "Surface water", "D": "Desalinated seawater"}


def num(v):
    return 0.0 if v in ("-", "..") or pd.isna(v) else float(v)


def regional_split():
    t = pd.read_excel(RAW, sheet_name=SHEET, header=None)
    head = t.iloc[2].tolist()
    rows = {}
    for _, r in t.iloc[3:].iterrows():
        name = str(r[0]).strip()
        if name not in REGION_PROVINCES:
            continue
        vol = {k: 0.0 for k in "GSD"}
        parts = {h: num(r[i]) for i, h in enumerate(head) if h in KIND}
        for h, v in parts.items():
            vol[KIND[h]] += v
        total = sum(vol.values())
        share = {k: 100 * v / total for k, v in vol.items()}
        kind = next((NAME[k] for k in "GSD" if share[k] > 50), "Mixed")
        rows[name] = {"category": kind, "total": total, "share": share, "sources": parts}
    return rows


def main():
    split = regional_split()
    prov = {code: reg for reg, codes in REGION_PROVINCES.items() for code in codes.split()}
    lau = gpd.read_file(LAU, where="CNTR_CODE='IT'", ignore_geometry=True)[["LAU_ID", "LAU_NAME"]]
    lau["region"] = lau["LAU_ID"].str[:3].map(prov)
    print("comuni without a region:", int(lau["region"].isna().sum()), "of", len(lau))
    lau = lau[lau["region"].notna()]
    rows = []
    for _, c in lau.iterrows():
        s = split[c["region"]]
        p = s["share"]
        rows.append({
            "country": "IT", "lau_id": c["LAU_ID"], "name": c["LAU_NAME"], "category": s["category"],
            "evidence": f"Regional average, {c['region']}: groundwater {p['G']:.0f}% (springs and wells), surface water "
                        f"{p['S']:.0f}%, sea {p['D']:.0f}% of 2020 abstraction for drinking water",
            "year": 2020,
            "basis": "ISTAT CensAcque2020 Tav. 3 region split; value applies to every comune of the region",
            "source_url": URL, "value_type": "average",
            "averaging": "Regional average: the region's source split (kind of source summed over all sources, "
                         "majority rule) is given to every comune of the region. Not measured for the comune.",
        })
    out = pd.DataFrame(rows)
    out.to_csv(ROOT / "data" / "places_it_average_communes.csv", index=False)
    print("comuni:", len(out))
    print(pd.Series({r: v["category"] for r, v in split.items()}).to_string())


if __name__ == "__main__":
    main()
