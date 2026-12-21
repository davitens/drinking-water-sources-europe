"""Build data/search/LT.csv for all 60 Lithuanian municipalities.

Combines:
1. AIVIKS annual water use accounting reports (data.gov.lt dataset 1783, CC BY 4.0), year 2023 (latest complete year),
   using `patiekta_gyventojams` (volume delivered to households, thousand m3) by `vandens_rusis`.
2. Direct utility overrides where AIVIKS reports wells as `požeminis gėlas vanduo` but the utility itself documents
   bank filtration or artificial recharge of surface water:
   - Kauno miesto savivaldybė (19): Bank filtration (Neris; Nemunas) — UAB "Kauno vandenys"
   - Klaipėdos miesto savivaldybė (21): Surface water (Karaliaus Vilhelmo kanalas) — AB "Klaipėdos vanduo" (65% III
     vandenvietė surface-water infiltration / 35% I vandenvietė deep groundwater in 2023)

Downloaded CSV is cached in /tmp/lt_1783.csv and not committed to the repository.
"""
from pathlib import Path
import urllib.request

import pandas as pd

ROOT = Path(__file__).resolve().parent
CSV_URL = "https://get.data.gov.lt/datasets/gov/aaa/vandens_naudojimas/VandensNaudojimas/:format/csv"
CACHE = Path("/tmp/lt_1783.csv")
AIVIKS_SOURCE_NAME = "Aplinkos apsaugos agentūra (AIVIKS, data.gov.lt dataset 1783)"
AIVIKS_PAGE_URL = "https://data.gov.lt/datasets/1783/"

OUT_COLS = [
    "country", "lau_id", "municipality", "population", "current_category", "current_value_type",
    "found_category", "confidence", "evidence", "source_name", "source_url", "year", "status",
    "notes", "water_body", "water_body_lat", "water_body_lon",
]


def norm_name(s: str) -> str:
    return (
        s.replace(" miesto savivaldybė", " m. sav.")
         .replace(" rajono savivaldybė", " r. sav.")
         .replace(" savivaldybė", " sav.")
    )


def ensure_cache() -> None:
    if not CACHE.exists():
        print(f"Downloading {CSV_URL} -> {CACHE} ...")
        urllib.request.urlretrieve(CSV_URL, CACHE)


def main() -> None:
    ensure_cache()
    lau = pd.read_csv(ROOT / "municipalities.csv", dtype={"LAU_ID": str})
    df = pd.read_csv(CACHE, dtype=str)
    df["pg"] = pd.to_numeric(df["patiekta_gyventojams"], errors="coerce").fillna(0.0)
    y23 = df[(df["atsisk_data_nuo"] == "2023") & (df["pg"] > 0)].copy()

    # Aggregate delivered-to-household volume by municipality and water type
    by_mun = {}
    for sav, grp in y23.groupby("savivaldybe"):
        gw = grp.loc[grp["vandens_rusis"].str.contains("požeminis", case=False, na=False), "pg"].sum()
        sw = grp.loc[grp["vandens_rusis"].str.contains("paviršinis", case=False, na=False), "pg"].sum()
        other = grp["pg"].sum() - gw - sw
        total = grp["pg"].sum()
        # Top object(s) supplying households
        top_obj = grp.sort_values("pg", ascending=False).iloc[0]["objektas"]
        n_rows = len(grp)
        sw_note = ""
        if sw > 0:
            sw_rows = grp[grp["vandens_rusis"].str.contains("paviršinis", case=False, na=False)]
            tels = "; ".join(sorted(sw_rows["telkinys"].dropna().unique()))
            sw_note = f"; surface water: {sw:.1f} thousand m3 ({sw / total * 100:.1f}%) from {tels}"
        by_mun[sav] = dict(gw=gw, sw=sw, other=other, total=total, top_obj=top_obj, n_rows=n_rows, sw_note=sw_note)

    rows = []
    for _, r in lau.iterrows():
        lau_id = r["LAU_ID"]
        name = r["LAU_NAME"]
        pop = "" if pd.isna(r["POP_2021"]) else str(int(round(r["POP_2021"])))
        key = norm_name(name)
        if key not in by_mun:
            raise ValueError(f"Municipality not found in AIVIKS 2023: {name} -> {key}")
        s = by_mun[key]

        if lau_id == "19":
            # Kaunas city: textbook bank filtration from Neris & Nemunas
            rows.append({
                "country": "LT",
                "lau_id": lau_id,
                "municipality": name,
                "population": pop,
                "current_category": "",
                "current_value_type": "",
                "found_category": "Bank filtration",
                "confidence": "high",
                "evidence": (
                    "Utility states all four Kaunas wellfields (Eiguliai, Kleboniškis on the Neris; "
                    "Vičiūnai, Petrašiūnai on the Nemunas) are fed by river water filtering naturally "
                    "through sand-gravel deposits for 3–12 months before entering well filters "
                    "('Šių vandenviečių požeminius vandenis maitina Neries ir Nemuno upių vanduo, kuris "
                    "filtruodamasis smėlio- žvyro nuogulomis per 3-12 mėnesių apsivalo... ir tik tuomet "
                    "patenka į gręžinių filtrus'). AIVIKS 2023 reports 13,004.5 thousand m3 delivered to "
                    "households from Kauno m. water supply system."
                ),
                "source_name": 'UAB "Kauno vandenys"',
                "source_url": "https://www.kaunovandenys.lt/vandens-gavyba/",
                "year": "undated",
                "status": "found",
                "notes": (
                    "Overrides AIVIKS generic 'požeminis gėlas vanduo' label because Kauno vandenys "
                    "documents river bank filtration at all four municipal wellfields."
                ),
                "water_body": "Neris; Nemunas",
                "water_body_lat": "",
                "water_body_lon": "",
            })
        elif lau_id == "21":
            # Klaipėda city: 65% artificial infiltration from Karaliaus Vilhelmo kanalas (Surface water)
            rows.append({
                "country": "LT",
                "lau_id": lau_id,
                "municipality": name,
                "population": pop,
                "current_category": "",
                "current_value_type": "",
                "found_category": "Surface water",
                "confidence": "high",
                "evidence": (
                    "AB 'Klaipėdos vanduo' 2025–2029 business plan (p. 3) states that in 2023 Klaipėda "
                    "city supply was 65% from III vandenvietė (artificial infiltration of surface water "
                    "from Karaliaus Vilhelmo kanalas) and 35% from I vandenvietė (deep groundwater "
                    "boreholes): 'vandens tiekimo pasiskirstymas iš Klaipėdos miesto vandenviečių 2023 m. "
                    "buvo 65%/35% (atitinkamai iš III-ios vandenvietės/ I-os vandenvietės)'."
                ),
                "source_name": 'AB "Klaipėdos vanduo"',
                "source_url": (
                    "https://www.vanduo.lt/uploads/Veiklos%20planai/"
                    "AB%20Klaip%C4%97dos%20vanduo%202025-2029%20m.%20veiklos%20planas.pdf"
                ),
                "year": "2023",
                "status": "found",
                "notes": (
                    "Overrides AIVIKS generic 'požeminis gėlas vanduo' label; artificial recharge from "
                    "surface water counts as Surface water under project rules. 65% > 50% majority. "
                    "Note: Vilhelmo kanalas is fed from the Minija river."
                ),
                "water_body": "Karaliaus Vilhelmo kanalas",
                "water_body_lat": "",
                "water_body_lon": "",
            })
        else:
            gw_pct = s["gw"] / s["total"] * 100.0
            cat = "Groundwater" if gw_pct > 50 else ("Surface water" if s["sw"] / s["total"] > 0.5 else "Mixed")
            ev = (
                f"AIVIKS 2023 reports {s['gw']:.1f} of {s['total']:.1f} thousand m3 ({gw_pct:.1f}%) "
                f"delivered to households (patiekta_gyventojams) as fresh groundwater "
                f"('požeminis gėlas vanduo') across {s['n_rows']} reporting entries "
                f"(largest: {s['top_obj']}){s['sw_note']}."
            )
            notes = f"region-wide: AIVIKS dataset 1783 (2023); {gw_pct:.1f}% fresh groundwater"
            if lau_id == "55":
                notes += (
                    "; note Klaipėdos vanduo 2025–2029 plan states 57% of combined Klaipėda city+district "
                    "demand comes from city III vandenvietė (4,107k of 7,169k m3 matches city share alone; "
                    "district operates 41 local groundwater wellfields)"
                )
            elif lau_id == "42":
                notes += "; minor surface water share (3.2%) from AB Ignitis gamyba Elektrėnų kompleksas"
            rows.append({
                "country": "LT",
                "lau_id": lau_id,
                "municipality": name,
                "population": pop,
                "current_category": "",
                "current_value_type": "",
                "found_category": cat,
                "confidence": "high",
                "evidence": ev,
                "source_name": AIVIKS_SOURCE_NAME,
                "source_url": AIVIKS_PAGE_URL,
                "year": "2023",
                "status": "found",
                "notes": notes,
                "water_body": "",
                "water_body_lat": "",
                "water_body_lon": "",
            })

    out = pd.DataFrame(rows, columns=OUT_COLS)
    out_path = ROOT.parent / "LT.csv"
    out.to_csv(out_path, index=False)
    print(f"Wrote {out_path}: {len(out)} rows")
    print(out["found_category"].value_counts().to_string())


if __name__ == "__main__":
    main()
