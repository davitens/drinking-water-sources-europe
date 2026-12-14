"""France, commune by commune, from SISE-Eaux (Ministère de la Santé, Licence Ouverte 2.0).

    python scripts/build_fr.py

1. Tap-water control 2025 (eaurob-2025.zip, file UDI_PLV): every distribution unit (UDI) carries the nature of its
   water, `inae`: ESO groundwater, ESU surface water, EMI mixed, MER seawater. A unit takes its most frequent value
   over the year's samples.
2. Commune-by-commune control 2025 (dis-2025.zip, file DIS_COM_UDI): which units serve which commune.
3. A commune takes its units' category when they all agree, and "Mixed" when they differ.

Output: data/places_fr_communes.csv (one row per commune, INSEE code = LAU_ID in GISCO LAU 2021).
"""
import io
import zipfile
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw" / "fr_sise"
SOURCE_UDI = ("https://static.data.gouv.fr/resources/resultats-du-controle-sanitaire-de-leau-du-robinet/"
              "20260422-104612/eaurob-2025.zip")
SOURCE_COM = ("https://static.data.gouv.fr/resources/resultats-du-controle-sanitaire-de-leau-distribuee-commune-"
              "par-commune/20260710-073229/dis-2025.zip")
CATEGORY = {"ESO": "Groundwater", "ESU": "Surface water", "EMI": "Mixed", "MER": "Desalinated seawater"}
# Paris, Lyon and Marseille are one LAU but several INSEE arrondissement codes in SISE-Eaux
ARRONDISSEMENT = {**{f"751{i:02d}": "75056" for i in range(1, 21)},
                  **{f"6938{i}": "69123" for i in range(1, 10)},
                  **{f"132{i:02d}": "13055" for i in range(1, 17)}}


def read_member(zpath, startswith, usecols):
    with zipfile.ZipFile(zpath) as z:
        name = next(n for n in z.namelist() if Path(n).name.upper().startswith(startswith))
        with z.open(name) as f:
            return pd.read_csv(io.TextIOWrapper(f, encoding="latin-1"), dtype=str, usecols=usecols), name


def main():
    plv, plv_name = read_member(RAW / "eaurob-2025.zip", "UDI_PLV", ["cdreseau", "nomreseau", "distrlib", "inae"])
    plv = plv.dropna(subset=["inae"])
    udi = (plv.groupby("cdreseau")
           .agg(inae=("inae", lambda s: s.value_counts().index[0]), nomreseau=("nomreseau", "first"),
                operator=("distrlib", "first"), n_samples=("inae", "size"))
           .reset_index())

    com, com_name = read_member(RAW / "dis-2025.zip", "DIS_COM_UDI", None)
    com.columns = [c.lower() for c in com.columns]
    com = com[["inseecommune", "nomcommune", "cdreseau"]].drop_duplicates()
    com["lau_id"] = com["inseecommune"].map(ARRONDISSEMENT).fillna(com["inseecommune"])

    m = com.merge(udi, on="cdreseau", how="left")
    rows = []
    for lau, g in m.groupby("lau_id"):
        types = g["inae"].dropna().unique()
        if len(types) == 0:
            cat = None
        elif len(types) == 1:
            cat = CATEGORY[types[0]]
        else:
            cat = "Mixed"
        rows.append({"country": "FR", "lau_id": lau, "name": g["nomcommune"].iloc[0], "category": cat,
                     "udi_types": ";".join(sorted(types)), "n_udi": g["cdreseau"].nunique(),
                     "n_udi_typed": g.loc[g["inae"].notna(), "cdreseau"].nunique(),
                     "udi_codes": ";".join(sorted(g["cdreseau"].unique())[:20]),
                     "operator": "; ".join(sorted(g["operator"].dropna().unique())[:5]),
                     "year": 2025, "basis": "SISE-Eaux nature de l'eau per distribution unit",
                     "source_url": f"{SOURCE_UDI} ({plv_name}); {SOURCE_COM} ({com_name})"})
    out = pd.DataFrame(rows)
    out.to_csv(ROOT / "data" / "places_fr_communes.csv", index=False)
    print("units with a type:", len(udi), "| communes:", len(out), "| typed:", out["category"].notna().sum())
    print(out["category"].value_counts(dropna=False).to_string())


if __name__ == "__main__":
    main()
