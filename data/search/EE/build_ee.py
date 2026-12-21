"""Build data/search/EE.csv for all 79 Estonian municipalities (GISCO LAU 2021).

Uses:
1. Keskkonnaportaal / Keskkonnaagentuur Veekasutus open data (CC-BY 4.0):
   https://keskkonnaandmed.envir.ee/t_awtabel004_curr?aruandeaasta=eq.2024&olme=gt.0&limit=5000
   Year 2024 is the latest year matching all 79 GISCO LAU 2021 municipalities 1-to-1 (Toila vald merged into
   Jõhvi vald in 2025). Uses `olme` (domestic/household water use, m3) by `veeliik`.
2. Direct utility statements for Tallinn (AS Tallinna Vesi: ~90% Lake Ülemiste) and Narva (AS Narva Vesi:
   Narva River, confirming the water body for Narva's 99.2% surface-water share in Veekasutus 2024).

Cached JSON is stored in /tmp/ee_veekasutus_2024.json and not committed.
"""
import json
from pathlib import Path
import urllib.request

import pandas as pd

ROOT = Path(__file__).resolve().parent
API_URL = "https://keskkonnaandmed.envir.ee/t_awtabel004_curr?aruandeaasta=eq.2024&olme=gt.0&limit=5000"
CACHE = Path("/tmp/ee_veekasutus_2024.json")
KP_SOURCE = "Keskkonnaagentuur (Keskkonnaportaal, Veekasutus API)"
KP_URL = "https://keskkonnaportaal.ee/et/avaandmed/veekasutuse-andmestik"

OUT_COLS = [
    "country", "lau_id", "municipality", "population", "current_category", "current_value_type",
    "found_category", "confidence", "evidence", "source_name", "source_url", "year", "status",
    "notes", "water_body", "water_body_lat", "water_body_lon",
]


def ensure_cache() -> None:
    if not CACHE.exists():
        print(f"Downloading {API_URL} -> {CACHE} ...")
        urllib.request.urlretrieve(API_URL, CACHE)


def main() -> None:
    ensure_cache()
    lau = pd.read_csv(ROOT / "municipalities.csv", dtype={"LAU_ID": str})
    names = set(lau["LAU_NAME"])
    data = json.loads(CACHE.read_text(encoding="utf-8"))
    df = pd.DataFrame(data)

    def match_mun(kp):
        if not isinstance(kp, str):
            return None
        parts = [p.strip() for p in kp.split(",")]
        for p in parts:
            if p in names:
                return p
        for p in parts:
            if p + " linn" in names:
                return p + " linn"
        return None

    def kind(v):
        v = str(v)
        if "Pinnavesi" in v:
            return "SW"
        if "segu" in v:
            return "MIX"
        return "GW"

    df["mun"] = df["kasutuspiirkond"].map(match_mun)
    if df["mun"].isna().any():
        raise ValueError(f"Unmatched rows: {df[df['mun'].isna()]['kasutuspiirkond'].unique()[:5]}")
    df["kind"] = df["veeliik"].map(kind)
    agg = df.groupby(["mun", "kind"])["olme"].sum().unstack(fill_value=0.0)
    for c in ("GW", "SW", "MIX"):
        if c not in agg.columns:
            agg[c] = 0.0
    counts = df.groupby("mun").size().to_dict()

    rows = []
    for _, r in lau.iterrows():
        lau_id = r["LAU_ID"]
        name = r["LAU_NAME"]
        pop = "" if pd.isna(r["POP_2021"]) else str(int(round(r["POP_2021"])))
        if name not in agg.index:
            raise ValueError(f"Municipality missing from 2024 Veekasutus: {name}")
        gw = float(agg.loc[name, "GW"])
        sw = float(agg.loc[name, "SW"])
        mix = float(agg.loc[name, "MIX"])
        total = gw + sw + mix
        gw_pct = gw / total * 100.0
        sw_pct = sw / total * 100.0
        mix_pct = mix / total * 100.0
        n_rows = counts[name]

        if lau_id == "0784":  # Tallinn
            rows.append({
                "country": "EE",
                "lau_id": lau_id,
                "municipality": name,
                "population": pop,
                "current_category": "",
                "current_value_type": "",
                "found_category": "Surface water",
                "confidence": "high",
                "evidence": (
                    "AS Tallinna Vesi states: 'Today, about 90% of consumers in our service area get "
                    "their drinking water directly from the surface water, Lake Ülemiste. The remaining "
                    "10% drink regional groundwater.' (Veekasutus 2024 logs 15.61M m3 as mixed "
                    "piped water and 0.57M m3 groundwater.)"
                ),
                "source_name": "AS Tallinna Vesi",
                "source_url": "https://www.tallinnavesi.ee/en/water-consumer/drinking-water",
                "year": "2026",
                "status": "found",
                "notes": "90% surface water from Lake Ülemiste (majority > 50%).",
                "water_body": "Ülemiste järv",
                "water_body_lat": "",
                "water_body_lon": "",
            })
        elif lau_id == "0511":  # Narva linn
            rows.append({
                "country": "EE",
                "lau_id": lau_id,
                "municipality": name,
                "population": pop,
                "current_category": "",
                "current_value_type": "",
                "found_category": "Surface water",
                "confidence": "high",
                "evidence": (
                    f"AS Narva Vesi states Narva's drinking-water source is the upper reaches of the "
                    f"Narva River ('Narva linna joogiveeallikaks on Narva jõgi selle ülemjooksul, "
                    f"26 km kaugusel Narva linnast'). Veekasutus 2024 reports {sw:,.0f} of "
                    f"{total:,.0f} m3 ({sw_pct:.1f}%) domestic use (olme) as surface water."
                ),
                "source_name": "AS Narva Vesi",
                "source_url": "https://www.narvavesi.ee/",
                "year": "2024",
                "status": "found",
                "notes": f"Confirmed by Veekasutus 2024 ({sw_pct:.1f}% surface water, {gw_pct:.1f}% groundwater).",
                "water_body": "Narva jõgi",
                "water_body_lat": "",
                "water_body_lon": "",
            })
        else:
            if sw_pct > 50.0:
                cat = "Surface water"
                main_note = f"{sw_pct:.1f}% surface water"
            elif gw_pct > 50.0:
                cat = "Groundwater"
                main_note = f"{gw_pct:.1f}% groundwater"
            else:
                cat = "Mixed"
                main_note = f"{gw_pct:.1f}% groundwater, {sw_pct:.1f}% surface water, {mix_pct:.1f}% mixed"
            parts = []
            if gw > 0:
                parts.append(f"{gw:,.0f} m3 ({gw_pct:.1f}%) groundwater ('Põhjavesi')")
            if sw > 0:
                parts.append(f"{sw:,.0f} m3 ({sw_pct:.1f}%) surface water ('Pinnavesi (jõed, järved)')")
            if mix > 0:
                parts.append(f"{mix:,.0f} m3 ({mix_pct:.1f}%) mixed piped water ('Veevärgivesi')")
            ev = (
                f"Keskkonnaportaal Veekasutus 2024 reports {total:,.0f} m3 domestic water use "
                f"(olme) across {n_rows} entries: " + "; ".join(parts) + "."
            )
            rows.append({
                "country": "EE",
                "lau_id": lau_id,
                "municipality": name,
                "population": pop,
                "current_category": "",
                "current_value_type": "",
                "found_category": cat,
                "confidence": "high",
                "evidence": ev,
                "source_name": KP_SOURCE,
                "source_url": KP_URL,
                "year": "2024",
                "status": "found",
                "notes": f"region-wide: Keskkonnaportaal Veekasutus 2024 (t_awtabel004_curr); {main_note}",
                "water_body": "",
                "water_body_lat": "",
                "water_body_lon": "",
            })

    out = pd.DataFrame(rows, columns=OUT_COLS)
    out_path = ROOT.parent / "EE.csv"
    out.to_csv(out_path, index=False)
    print(f"Wrote {out_path}: {len(out)} rows")
    print(out["found_category"].value_counts().to_string())


if __name__ == "__main__":
    main()
