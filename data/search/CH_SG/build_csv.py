#!/usr/bin/env python3
"""Assemble data/search/CH_SG.csv from the researched rows.

    python data/search/CH_SG/build_csv.py

The rows below were read on the live page named in `source_url` on 2026-12-10 (the wording is quoted and translated in
`evidence`). Municipalities that already carry a trinkwasser.ch original in `data/places_ch_communes.csv` keep it in
`current_category`/`current_value_type` and are not re-researched.
"""
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "CH_SG.csv"
PLACES = HERE.parents[2] / "data" / "places_ch_communes.csv"
COLS = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type",
        "found_category", "confidence", "evidence", "source_name", "source_url", "year", "status", "notes",
        "water_body", "water_body_lat", "water_body_lon"]

TW = "trinkwasser.ch (SVGW)"
TW_KARTE = "https://www.trinkwasser.ch/karte"

# --- researched rows -------------------------------------------------------------------------------------------
ROWS = {
    "CH3238": dict(  # Widnau
        cat="Groundwater", conf="medium",
        ev=('The supplier writes in its "Einzugsgebiet" box: "Das Wasser stammt zu 100 % aus Grundwasser aus dem '
            'Rheinvorland Widnau und Au" (the water comes 100% from groundwater in the Rhine foreland at Widnau and '
            'Au), and the origin chart shows "Grundwasser (100%)".'),
        name="trinkwasser.ch — Gemeindeverwaltung Widnau, Wasserversorgung",
        url="https://trinkwasser.ch/de/versorger/1612/gemeindeverwaltung-widnau-wasserversorgung/3660/widnau",
        year="2025",
        notes=("own supplier entry on trinkwasser.ch (not a utility-level attribution). The page also enters "
               "'Zugekauft (100%)', i.e. water bought from the Wasserwerk Mittelrheintal, whose wells also sit in "
               "the Rhine foreland (groundwater), so both parts are groundwater. build_ch.py leaves an area out when its "
               "bought-in share is 50% or more, which is the case in this entry (100%).")),
    "CH3204": dict(  # Wittenbach
        cat="Surface water", conf="high",
        ev=('The Wasserkorporation answers its own FAQ: "Das durch die Wasserkorporation Wittenbach aufbereitete '
            'Wasser setzt sich durchschnittlich zu 55 % aus Seewasser und 45 % aus Quellwasser zusammen" (the water '
            'treated by the corporation is on average 55% lake water and 45% spring water).'),
        name="Wasserkorporation Wittenbach — Wasser",
        url="https://wasser-wittenbach.ch/",
        year="undated",
        notes=("own utility, whole commune. The same page names the Gruppenwasserversorgung BHW (Berg, "
               "Häggenschwil, Roggwil, Waldkirch, Wittenbach) as its umbrella organisation.")),
    "CH3426": dict(  # Zuzwil
        cat="Groundwater", conf="high",
        ev=('The supplier\'s origin chart for the Zuzwil SG area reads "Grundwasser (100%)" — the whole supply is '
            'groundwater; no spring, lake or bought water is declared.'),
        name="trinkwasser.ch — Wasserkorporation Zuzwil",
        url="https://trinkwasser.ch/de/versorger/702/wasserkorporation-zuzwil/677/zuzwil-sg",
        year="2021",
        notes=("own supplier entry on trinkwasser.ch (latest reading 2021). build_ch.py writes no row for Zuzwil: "
               "the extract it reads (data/places_ch_communes.csv) carries no reading for this supply area.")),
    "CH3255": dict(  # Rebstein
        cat="Groundwater", conf="low",
        ev=('The supplier declares "Quellwasser (40%)" and "Zugekauft (60%)"; the water it buys comes from the '
            'Wasserwerk Mittelrheintal, which states "Die Förderung des Wassers erfolgt aus Grundwasserpumpbrunnen '
            'im Rheinvorland in den Gemeinden Au und Widnau" (the water is abstracted from groundwater wells in the '
            'Rhine foreland). Springs and wells are both groundwater, so the whole supply is groundwater.'),
        name="trinkwasser.ch — Wasserversorgung Rebstein",
        url="https://trinkwasser.ch/de/versorger/1571/wasserversorgung-rebstein/3634/rebstein",
        year="2025",
        notes=("utility-level for the bought 60%: the Wasserwerk Mittelrheintal names Rebstein among its five member "
               "communes (Au-Balgach-Berneck-Rebstein-Widnau) on its home page, https://wasserwerk-mittelrheintal.ch/. "
               "Own springs 40%, bought water 60% (trinkwasser.ch, 2025).")),
    "CH3441": dict(  # Andwil
        cat="Groundwater", conf="medium",
        ev=('The supplier declares "Quellwasser (34%)", "Grundwasser (40%)" and "Zugekauft (17%)", the bought part '
            'being lake water from the Regionale Wasserversorgung St. Gallen (RWSG); springs and wells make 74% of '
            'the supply and both count as groundwater.'),
        name="trinkwasser.ch — Wasserversorgung Andwil-Arnegg",
        url="https://trinkwasser.ch/de/versorger/1522/wasserversorgung-andwil-arnegg/3231/wasserversorgung-andwil-arnegg",
        year="2025",
        notes=("own supplier entry; the declared shares add to 91%, not 100% (the supplier's own entry). The bought "
               "17% is RWSG lake water per the entry's remark on bought water.")),
    "CH3234": dict(  # Diepoldsau
        cat="Groundwater", conf="high",
        ev=('The communal works write: "Die Wasserversorgung Diepoldsau versorgt Diepoldsau mit frischem Trinkwasser '
            'aus eigenen Grundwasserfassungen" (supplies Diepoldsau with drinking water from its own groundwater '
            'catchments) and the water declaration reads "100 Prozent Grundwasser" (100% groundwater).'),
        name="Werke Diepoldsau — Wasserversorgung",
        url="https://www.werke-diepoldsau.ch/technische-betriebe/wasserversorgung.html/94",
        year="undated",
        notes="own communal utility, whole commune; the same page says the groundwater needs no treatment."),
    "CH3298": dict(  # Walenstadt
        cat="Groundwater", conf="high",
        ev=('The Wasser- und Elektrizitätswerk Walenstadt states "Das vom WEW verteilte Wasser stammt ausschliesslich '
            'aus eigenen Quellen" (the water it distributes comes exclusively from its own springs) and lists '
            '"Anzahl gefasste Quellen 24" (24 captured springs) with no well or lake intake.'),
        name="Wasser- und Elektrizitätswerk Walenstadt (WEW) — Wasser",
        url="https://www.ew-walenstadt.ch/fakten-und-zahlen.html",
        year="undated",
        notes=("own communal utility, whole commune; the \"Wasser\" page adds that the water is collected from 16 "
               "springs into 7 reservoirs, https://www.ew-walenstadt.ch/wasser.html.")),
    "CH3273": dict(  # Grabs
        cat="Groundwater", conf="high",
        ev=('Under "Herkunft des Wassers" the Technische Betriebe Grabs give "Quellen Hugobühl: 36 %, Quelle '
            'Albrechtsbrunnen: 32 %, Quelle In den Bächen: 23 %, Quellen Rieseli: 8 %, Grundwasserpumpwerk '
            'Studnerbach: 1 %" — 99% springs and 1% groundwater, no surface water.'),
        name="Technische Betriebe Grabs — Wasserqualität",
        url="https://www.tbgrabs.ch/wasser/wasserqualitaet",
        year="undated",
        notes="own communal utility, whole commune; springs count as groundwater."),
    "CH3232": dict(  # Balgach
        cat="Groundwater", conf="low",
        ev=('The Wasserwerk Mittelrheintal, which runs the supply for Au-Balgach-Berneck-Rebstein-Widnau, states '
            '"Die Förderung des Wassers erfolgt aus Grundwasserpumpbrunnen im Rheinvorland in den Gemeinden Au und '
            'Widnau" (the water is abstracted from groundwater wells in the Rhine foreland).'),
        name="Wasserwerk Mittelrheintal (WMR)",
        url="https://wasserwerk-mittelrheintal.ch/",
        year="undated",
        notes=("utility-level: the WMR home page names its five member communes (Au-Balgach-Berneck-Rebstein-Widnau) "
               "and its groundwater page adds that all its wells lie in the Rhine foreland "
               "(https://wasserwerk-mittelrheintal.ch/trinkwasser/grundwasser). Balgach keeps its own springs as well "
               "(the canton's Leitbild 2014 integrates them), so this is the group's source, not a commune "
               "measurement.")),
    "CH3233": dict(  # Berneck
        cat="Groundwater", conf="low",
        ev=('The Wasserwerk Mittelrheintal, which supplies Au-Balgach-Berneck-Rebstein-Widnau, states "Die Förderung '
            'des Wassers erfolgt aus Grundwasserpumpbrunnen im Rheinvorland in den Gemeinden Au und Widnau" (the '
            'water is abstracted from groundwater wells in the Rhine foreland).'),
        name="Wasserwerk Mittelrheintal (WMR)",
        url="https://wasserwerk-mittelrheintal.ch/",
        year="undated",
        notes=("utility-level: Berneck is one of the five member communes named on the WMR home page; the canton's "
               "Leitbild 2014 lists Berneck as joining the WMR only from 2025. Own springs may still contribute.")),
    "CH3296": dict(  # Sargans
        cat="Groundwater", conf="medium",
        ev=('The commune\'s water-supply page describes the yearly analyses "im Leitungsnetz, bei den Quellen und im '
            'Grundwasserpumpwerk Baschär" (in the network, at the springs and in the Baschär groundwater pumping '
            'works) — the supply comes from springs and one groundwater works, no surface intake.'),
        name="Gemeinde Sargans — Wasserversorgung",
        url="https://www.sargans.ch/dienstleistungen/119245",
        year="undated",
        notes=("own communal utility. The page gives no shares: the category rests on the intakes it names, all of "
               "which are groundwater (springs count as groundwater). Read through a text reader because "
               "www.sargans.ch does not answer this machine (host 195.65.10.26).")),
    "CH3427": dict(  # Wil
        cat="", conf="",
        ev=('The Technischen Betriebe Wil write that "Die Quellen Cholberg, Boxloo und Uerental sowie der grosse '
            'Grundwassersee in der Thurau" (the Cholberg, Boxloo and Uerental springs and the large groundwater body '
            'in the Thurau) supply the region with drinking water, and the Versorgungssicherheit page adds water from '
            'the regional RVM-Süd network, but no page states a share.'),
        name="Technische Betriebe Wil (TBW) — Wasser",
        url="https://www.tb-wil.ch/wasser/",
        year="undated",
        notes=("needs check: the utility names springs, a groundwater body and bought RVM-Süd water without a share; "
               "the canton's Leitbild 2014 says the Regio Wil is supplied 'zum überwiegenden Teil' from 24 "
               "groundwater catchments, a regional and not a municipal statement. tb-wil.ch blocks non-Swiss IPs "
               "(IP2Location country blocker); the wording was read on the Wayback snapshot "
               "http://web.archive.org/web/20260216182441/https://www.tb-wil.ch/wasser/ and the Wasserqualität page "
               "(same host).")),
    "CH3253": dict(  # Marbach
        cat="", conf="",
        ev=('The supplier declares "Grundwasser (38%)" and "Zugekauft (62%)"; it does not say where the bought '
            '62% comes from.'),
        name="trinkwasser.ch — Wasserversorgung Marbach SG",
        url="https://trinkwasser.ch/de/versorger/1572/wasserversorgung-marbach-sg/3635/marbach",
        year="2025",
        notes=("needs check: 62% is bought water of undeclared origin, so no kind reaches 50%. The commune is a "
               "member of the Wasserverbund Oberes Rheintal (Altstätten, Eichberg, Marbach, Oberriet, Rüthi) per the "
               "canton's Leitbild 2014, and the canton says that region's water is predominantly groundwater, but "
               "neither statement is municipal.")),
    "CH3252": dict(  # Eichberg
        cat="", conf="",
        ev=("The supplier declares \"Quellwasser (36%)\" and \"Zugekauft (64%)\"; the entry's remark on bought water "
            "is \"Keine Bemerkung\" (no remark), so its origin is not stated."),
        name="trinkwasser.ch — Eichberg",
        url="https://trinkwasser.ch/de/versorger/814/eichberg/2810/eichberg",
        year="2025",
        notes=("needs check: 64% is bought water of undeclared origin. Eichberg is a member of the Wasserverbund "
               "Oberes Rheintal (canton's Leitbild 2014); that region's water is predominantly groundwater, but the "
               "statement is regional.")),
    "CH3444": dict(  # Waldkirch
        cat="", conf="",
        ev=('The origin chart declares "Quellwasser (25%)", "Grundwasser (25%)", "Seewasser (50%)" and "Zugekauft '
            '(50%)"; the bought water comes from the "Seewasserwerk Arbon" (a lake-water plant) per the entry\'s '
            'remark, but the four figures add to 150%, so the entry does not say what share of the delivered water '
            'is lake water.'),
        name="trinkwasser.ch — Wasserkorporation Waldkirch",
        url="https://trinkwasser.ch/de/versorger/863/wasserkorporation-waldkirch/3315/wasserkorporation-waldkirch",
        year="2025",
        notes=("needs check: the supplier's own four shares add to 150% (own 25 spring + 25 ground + 50 lake, plus "
               "50% bought from the Seewasserwerk Arbon), so neither groundwater nor surface water is shown above "
               "50% of the delivered water. Waldkirch is also a member of the Gruppenwasserversorgung BHW.")),
    "CH3214": dict(  # Mörschwil
        cat="", conf="",
        ev=('The RWSG annual report 2025 lists the lake water delivered to its partners, among them "Mörschwil '
            '248\'824 m³", and states "Wir versorgen unsere Partner und Kunden mit frischem Trinkwasser aus dem '
            'Bodensee" (we supply our partners with drinking water from Lake Constance), but it gives no share of '
            'Mörschwil\'s total supply.'),
        name="RWSG — Regionale Wasserversorgung St. Gallen AG, Geschäftsbericht 2025",
        url="https://rwsg.ch/storage/rwsg_gb2025_web.pdf",
        year="2025",
        notes=("needs check: Mörschwil is an RWSG partner receiving lake water; whether that is more than half of the "
               "commune's supply is not stated. 248,824 m³ for ~3,660 inhabitants is consistent with most of the "
               "supply, but that is arithmetic, not a statement.")),
    "CH3378": dict(  # Neckertal
        cat="", conf="",
        ev=('The commune writes "Die Wasserversorgung in der Gemeinde Neckertal ist auf verschiedene '
            'Wasserkorporationen aufgeteilt und nicht einheitlich" (the supply is split over several water '
            'corporations and is not uniform) and lists ten of them, none with its source.'),
        name="Gemeinde Neckertal — Wasserversorgung",
        url="https://www.neckertal.ch/de/Gemeindeorganisation/Gemeindeverwaltung-und-Werkhof/Infrastruktur/Wasserversorgung",
        year="undated",
        notes=("needs check: the commune names its ten water corporations (Bächli, Brunnadern, Dicken, Ebersol, "
               "Hemberg, Hofstetten, Mogelsberg, Nassen, Necker, Oberhelfenschwil, Wald) but publishes no origin. "
               "The canton's Leitbild 2014 says the Toggenburg region covers about 75% of its demand with spring "
               "water, a regional statement.")),
    "CH3217": dict(  # Steinach
        cat="", conf="", status="no source found",
        ev=('The commune page describes the Wasserversorgungsgenossenschaft Steinach (WVST) as the operator "seit '
            'über 110 Jahren" (for over 110 years) and lists its board, but says nothing about where the water comes '
            'from.'),
        name="Gemeinde Steinach — Wasserversorgung",
        url="https://steinach.ch/mobilitaet-umwelt-sicherheit/wasserversorgung/",
        year="undated",
        notes=("no source found: the commune and the WVST page name the utility only. A yearly quality notice with "
               "the origin is likely downloadable from the same page but was not found in the time box.")),
    "CH3236": dict(  # St. Margrethen
        cat="", conf="", status="no source found",
        ev=('The commune website has no water page; its navigation lists no Wasserversorgung, and the only "Labels '
            'für die Umwelt" page says nothing about the origin.'),
        name="Gemeinde St. Margrethen — website",
        url="https://www.stmargrethen.ch/",
        year="undated",
        notes=("no source found: no water page on the commune site. The canton's Leitbild 2014 names the "
               "Gemeinschaftswasserversorgung St.Margrethen-Rheineck and the region's groundwater, but that is not a "
               "municipal statement.")),
}

def main():
    m = pd.read_csv(HERE / "municipalities.csv", dtype={"lau_id": str})
    places = pd.read_csv(PLACES, dtype={"lau_id": str, "year": str})
    cur = places.set_index("lau_id")
    rows = []
    for _, r in m.iterrows():
        lid, name, pop = r["lau_id"], r["lau_name"], r["population"]
        row = dict(country="CH", lau_id=lid, municipality=name,
                   population="" if pd.isna(pop) else int(pop),
                   current_category="", current_value_type="", found_category="", confidence="",
                   evidence="", source_name="", source_url="", year="", status="no source found", notes="",
                   water_body="", water_body_lat="", water_body_lon="")
        if pop == 0:
            row["notes"] = ("lake area: a GISCO LAU unit (lake surface) without inhabitants and without a water "
                            "supply of its own; not a commune, nothing to search")
            rows.append(row)
            continue
        if lid in cur.index and isinstance(cur.loc[lid, "category"], str) and cur.loc[lid, "category"]:
            c = cur.loc[lid]
            row["current_category"] = c["category"]
            row["current_value_type"] = c["value_type"]
            row["source_name"] = TW
            row["source_url"] = TW_KARTE
            row["year"] = str(c["year"]) if isinstance(c["year"], str) and c["year"] else ""
            row["notes"] = ("already has a trinkwasser.ch original in data/places_ch_communes.csv (recorded in "
                            f"current_category/current_value_type, reading {c['year']}); not re-researched here. The "
                            "deep supplier link stored there is given in that file; this row cites the working map "
                            "page.")
            rows.append(row)
            continue
        if lid in ROWS:
            R = ROWS[lid]
            row.update(found_category=R["cat"], confidence=R["conf"], evidence=R["ev"], source_name=R["name"],
                       source_url=R["url"], year=R["year"],
                       status=R.get("status") or ("found" if R["cat"] else "needs check"), notes=R["notes"])
            rows.append(row)
            continue
        row["notes"] = "not searched (time box)"
        rows.append(row)
    out = pd.DataFrame(rows, columns=COLS)
    out.to_csv(OUT, index=False)
    print(f"wrote {OUT}: {len(out)} rows")
    print(out["status"].value_counts().to_string())
    print(out["found_category"].replace("", "(blank)").value_counts().to_string())
    pop = out["population"]
    print(f"found population: {pop[out['status'].eq('found')].sum():,} of {pop.sum():,} "
          f"({pop[out['status'].eq('found')].sum() / pop.sum():.0%})")
    cur_pop = pop[out["current_value_type"].ne("")]
    print(f"+ existing trinkwasser.ch originals: {cur_pop.sum():,} -> "
          f"{(cur_pop.sum() + pop[out['status'].eq('found')].sum()) / pop.sum():.0%} of the canton")


if __name__ == "__main__":
    main()
