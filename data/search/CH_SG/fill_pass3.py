#!/usr/bin/env python3
"""CH_SG, third patch (2026-12-14): the five municipalities whose register areas are named after hamlets or after
the RWT Regionalwerk Toggenburg — Wartau, Vilters-Wangs, Bütschwil-Ganterschwil, Untereggen, Hemberg.

Every URL was opened in this session; the shares and reading years are the ones on the page (see verify_found.py).
Run after fill_pass2.py; rows that are already `found` are skipped.
"""
import pandas as pd

CSV = "data/search/CH_SG.csv"
SN = "trinkwasser.ch (SVGW) — St. Gallen supply-area pages"
PLATFORM = ("own supplier entry for the municipal supply area on trinkwasser.ch (SVGW), not a utility-level "
            "attribution: the entry is keyed to the municipality and its PLZ area and entered by that "
            "municipality's own utility. The platform warns that the readings are entered by the supplier and not "
            "verified (\"Die aufgeführten Daten wurden vom Wasserversorger eingepflegt und nicht überprüft\").")
CONSIST = " Consistent with the trinkwasser.ch original already stored in data/places_ch_communes.csv (current_category)."

ROWS = {
    "CH3276": dict(found_category="Groundwater", confidence="high", year="2025",
                   evidence=('The ten supply areas of the Elektro- und Wasserkorporation Wartau (Dorfzone Azmoos, '
                             'Trübbach, Weite, Oberschan, Fontnas, Gretschins, Malans and Bergzone Alvier, '
                             'Cantescha, Oberhütten) each declare "Quellwasser (100%)" in the 2025 reading — the '
                             'whole municipality, every hamlet and every alpine zone, is supplied from springs.'),
                   source_url="https://trinkwasser.ch/de/versorger/1387/elektro-und-wasserkorporation-wartau/3172/dorfzone-azmoos",
                   notes=PLATFORM + " All ten area pages were opened; the row cites the first, the others are …/3173, "
                         "…/3181, …/3175, …/3176, …/3177, …/3178, …/3179, …/3180 and …/3182. The register carried no "
                         "area whose name matches \"Wartau\", which is why the first pass missed the commune." + CONSIST),
    "CH3297": dict(found_category="Groundwater", confidence="high", year="2026",
                   evidence=('The eight supply areas of the Wasserversorgung Vilters-Wangs (Wangs Hangzone 1–3 and '
                             'Talzone 4, Vilters Talzone 5, Hangzone 6 and Talzone 7–8) declare "Quellwasser (100%)" '
                             'in the 2026 reading, two of them with a "Grundwasser (100%)" line beside it — springs '
                             'and wells only, no surface water.'),
                   source_url="https://trinkwasser.ch/de/versorger/1263/wasserversorgung-vilters-wangs/3929/wangs-hangzone-1",
                   notes=PLATFORM + " All eight area pages were opened (…/3930, …/3936, …/3937, …/3938, …/3948, "
                         "…/3949, …/3950). The register carried no area named after the commune, which is why the "
                         "first pass missed it." + CONSIST),
    "CH3395": dict(found_category="Groundwater", confidence="high", year="2025",
                   evidence=('The RWT Regionalwerk Toggenburg, which supplies the municipality, has three areas: '
                             '"Bütschwil und Dietfurt" declares "Quellwasser (59%)" and "Grundwasser (41%)", '
                             '"Ganterschwil" declares "Quellwasser (37%)" and "Grundwasser (63%)", and "Kengelbach" '
                             'declares "Quellwasser (100%)" (with a "Zugekauft (100%)" line). Every area is spring '
                             'and well water only.'),
                   source_url="https://trinkwasser.ch/de/versorger/838/rwt-regionalwerk-toggenburg-ag/3209/butschwil-und-dietfurt",
                   notes=PLATFORM + " The three areas are …/3209, …/3208 and …/3207; none is named after the "
                         "municipality, which is why the first pass missed it. The shares per area differ (59/41 and "
                         "37/63), but both kinds are groundwater, so the category holds for every zone." + CONSIST),
    "CH3219": dict(found_category="Groundwater", confidence="high", year="2025",
                   evidence=('The entry of the Gemeinde Untereggen for "Das ganze Versorgungsnetz" (the whole '
                             'network) declares "Quellwasser (90%)" and "Seewasser (10%)", so the commune is a '
                             'groundwater one with a tenth lake water.'),
                   source_url="https://trinkwasser.ch/de/versorger/1436/gemeinde-untereggen/3386/das-ganze-versorgungsnetz",
                   notes=PLATFORM + " One area for the whole network." + CONSIST),
    "CH3372": dict(found_category="Groundwater", confidence="high", year="2025",
                   evidence=('Both areas of the Wasserkorporation Hemberg ("Hemberg Dorf" and "Bächli") declare '
                             '"Quellwasser (94%)" and "Zugekauft (6%)" in the 2025 reading — spring water and a '
                             'small bought share, no well, lake or river intake.'),
                   source_url="https://trinkwasser.ch/de/versorger/1205/wasserkorporation-hemberg/3273/hemberg-dorf",
                   notes=PLATFORM + " The second area is …/3274. The bought 6% is not declared; the entry names no "
                         "other kind." + CONSIST),
}

d = pd.read_csv(CSV, dtype=str).fillna("")
for lau, p in ROWS.items():
    idx = d.index[d.lau_id == lau]
    assert len(idx) == 1, lau
    i = idx[0]
    if d.at[i, "status"] == "found":
        print(f"{lau} already found, skipped")
        continue
    for k in ("found_category", "confidence", "year", "evidence", "source_url", "notes"):
        d.at[i, k] = p[k]
    d.at[i, "source_name"] = SN
    d.at[i, "status"] = "found"
d.to_csv(CSV, index=False)
f = d[d.status == "found"]
print(f"found {len(f)} rows, {int(pd.to_numeric(f.population).sum()):,} inhabitants")
