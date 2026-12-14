"""Eurostat national figure per country, the last fallback of the map: used only where nothing else is known.

    python scripts/build_eurostat_average.py

Source: Eurostat env_wat_abs (Annual freshwater abstraction by source and sector), water process ABS_PWS (abstraction
for public water supply), unit MIO_M3, fresh groundwater (FGW) and fresh surface water (FSW); for each country the
latest year with both. The file data/raw/eurostat/env_wat_abs.tsv is the bulk download of 2026-11-02 (copied from the
PFAS project, local_holds/PFAS/data/Eurostat_water/).

Groundwater share = FGW / (FGW + FSW). Category: a kind above 50% wins, otherwise Mixed. Kosovo reports only surface
water (no FGW), so it gets no share; Liechtenstein reports nothing.

build_map.py paints these only on land that has no other value (no table row, no zone): LAU units of countries
without zone layers, and the Natural Earth country outline for countries without LAU units (GB, BA, ME) or with zone
layers (DK, NL). Drawn paler, like the other averages, and named in the footnote.

Output: data/eurostat_national_average.csv (one row per country; value_type average)
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw" / "eurostat" / "env_wat_abs.tsv"
URL = "https://ec.europa.eu/eurostat/databrowser/view/env_wat_abs/default/table"
GEO = {"EL": "GR", "UK": "GB"}          # Eurostat codes -> the ISO codes used in the tables and Natural Earth


def main():
    d = pd.read_csv(RAW, sep="\t", dtype=str)
    d[["freq", "proc", "src", "unit", "geo"]] = d[d.columns[0]].str.split(",", expand=True)
    d = d[(d["proc"] == "ABS_PWS") & (d["unit"] == "MIO_M3") & d["src"].isin(["FGW", "FSW"])
          & (d["geo"].str.len() == 2)]
    years = [c for c in d.columns if c.strip().isdigit()]
    v = d.melt(id_vars=["src", "geo"], value_vars=years, var_name="year", value_name="v")
    v["year"] = v["year"].str.strip().astype(int)
    v["v"] = pd.to_numeric(v["v"].str.extract(r"([0-9.]+)")[0], errors="coerce")
    p = (v.dropna(subset=["v"]).pivot_table(index=["geo", "year"], columns="src", values="v").dropna()
         .reset_index().sort_values("year").groupby("geo").tail(1))
    p["g"] = 100 * p["FGW"] / (p["FGW"] + p["FSW"])
    rows = []
    for _, r in p.sort_values("geo").iterrows():
        cat = "Groundwater" if r["g"] > 50 else "Surface water" if r["g"] < 50 else "Mixed"
        rows.append({
            "country": GEO.get(r["geo"], r["geo"]), "category": cat,
            "evidence": f"Eurostat national figure, {r['year']}: of water abstracted for public water supply, "
                        f"{r['FGW']:.1f} million m³ fresh groundwater ({r['g']:.0f}%) and {r['FSW']:.1f} million m³ "
                        f"fresh surface water ({100 - r['g']:.0f}%); fallback where no other source is known",
            "year": int(r["year"]), "basis": "Eurostat env_wat_abs, ABS_PWS, FGW and FSW (million m³)",
            "source_url": URL, "value_type": "average",
            "averaging": "national (Eurostat), last fallback where nothing else is known",
        })
    out = pd.DataFrame(rows)
    out.to_csv(ROOT / "data" / "eurostat_national_average.csv", index=False)
    print(out[["country", "category", "year"]].to_string(index=False))


if __name__ == "__main__":
    main()
