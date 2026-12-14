#!/usr/bin/env python3
"""Assemble data/search/CH_SZ.csv from the researched rows.

    python data/search/CH_SZ/build_csv.py

Every row cites a page that was opened and read on 2026-12-10. The source strings, quotes and notes live here so the
file can be rebuilt; the helpers that produced the municipality list are build_municipalities.py. Downloaded PDFs and
pages stay in /tmp and are never committed.
"""
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
MUNI = Path(__file__).resolve().parent / "municipalities.csv"
OUT = ROOT / "data" / "search" / "CH_SZ.csv"

RWVP_INNER = ("https://www.sz.ch/public/upload/assets/75179/Regionale_Wasserversorgungsplanung_RWVP_fuer_die_Gemeinden_"
              "Arth_Ingenbohl_Kuessnacht_Lauerz_Rothenthurm_Sattel_Schwyz_Steinen_Steinerberg.pdf?fp=3")
RWVP_MARCH = ("https://www.sz.ch/public/upload/assets/75180/Regionale_Wasserversorgungsplanung_Bezirke_March_und_Hoefe_"
              "Technischer_Bericht.pdf?fp=3")
RWVP_YBRIG = ("https://www.sz.ch/public/upload/assets/75178/Regionale_Wasserversorgungsplanung_Einsiedeln_Ybrig_Alpthal_"
              "Biberbrugg_Technischer_Bericht.pdf?fp=4")
RWVP_MUOT = ("https://www.sz.ch/public/upload/assets/75181/Regionale_Wasserversorgungsplanung_RWVP_fuer_die_Gemeinden_"
             "Muotathal_Morschach_Illgau.pdf?fp=4")
TW_MAP = "https://www.trinkwasser.ch/karte"
TW_UNTERIBERG = "https://trinkwasser.ch/de/versorger/1379/wv-unteriberg/2044/unteriberg"
TW_WOLLERAU = ("https://trinkwasser.ch/de/versorger/698/korporation-wollerau/3623/gemeinden-feusisberg-wollerau-und-"
               "die-ortsteile-wilen-sowie-bach-der-gemeinde-freienbach")
GERSau = "https://www.gersau.ch/topics/verwaltung/infrastruktur/versorgung-entsorgung/wasser-abwasser"

S_INNER = "Kanton Schwyz, Amt für Umweltschutz — Regionale Wasserversorgungsplanung Arth/Ingenbohl/Küssnacht/Lauerz/Rothenthurm/Sattel/Schwyz/Steinen/Steinerberg, Technischer Bericht"
S_MARCH = "Kanton Schwyz, Amt für Umweltschutz — Regionale Wasserversorgungsplanung Bezirke March und Höfe, Technischer Bericht"
S_YBRIG = "Kanton Schwyz, Amt für Umweltschutz — Regionale Wasserversorgungsplanung Einsiedeln-Ybrig-Alpthal-Biberbrugg, Technischer Bericht"
S_MUOT = "Kanton Schwyz, Amt für Umweltschutz — Regionale Wasserversorgungsplanung Muotathal, Morschach, Illgau, Technischer Bericht"
S_TW_UNTERIBERG = "trinkwasser.ch (SVGW) — WV Unteriberg, supply area Unteriberg"
S_TW_WOLLERAU = "trinkwasser.ch (SVGW) — Korporation Wollerau, supply area Feusisberg/Wollerau/Wilen/Bäch"
S_GERSAU = "Bezirk Gersau — Wasser/Abwasser (Wasserversorgung)"

# lau_id -> researched row. Municipalities absent here but present in places_ch_communes.csv are filled with their
# existing trinkwasser.ch original and are NOT re-researched (see NOT_RE_RESEARCHED below).
ROWS = {
    "CH1364": dict(status="found", found_category="Groundwater", confidence="high",
                   evidence="The canton's regional water-supply plan prints, per supply, the share of spring, ground and "
                            "lake water in normal operation; Tabelle 1 gives «Ingenbohl (QWV Brunnen)» spring 80%, "
                            "groundwater 20%, lake 0%. The text adds that only Arth, Ingenbohl, Rothenthurm and Schwyz "
                            "also have groundwater catchments, and that Küssnacht is the only commune of the group with a "
                            "lake water works.",
                   source_name=S_INNER, source_url=RWVP_INNER, year=2017,
                   notes="cantonal planning report (28.09.2017), shares «Anteile ca. [%] im Normalbetrieb»; spring and "
                         "groundwater both count as groundwater"),
    "CH1373": dict(status="found", found_category="Groundwater", confidence="high",
                   evidence="Tabelle 1 of the canton's plan gives «Steinen» spring 100%, groundwater 0%, lake 0%; the "
                            "text states that the drinking water of all nine communes of the group is won from spring "
                            "catchments, with groundwater catchments added only in Arth, Ingenbohl, Rothenthurm and Schwyz.",
                   source_name=S_INNER, source_url=RWVP_INNER, year=2017,
                   notes="cantonal planning report, shares «Anteile ca. [%] im Normalbetrieb»"),
    "CH1374": dict(status="found", found_category="Groundwater", confidence="high",
                   evidence="Tabelle 1 of the canton's plan gives «Steinerberg» spring 100%, groundwater 0%, lake 0%; the "
                            "report describes the supply (about 260 m3/day) as one of the small spring-fed works of the "
                            "inner canton, with a delivery option to Steinen.",
                   source_name=S_INNER, source_url=RWVP_INNER, year=2017,
                   notes="cantonal planning report, shares «Anteile ca. [%] im Normalbetrieb»"),
    "CH1365": dict(status="found", found_category="Groundwater", confidence="high",
                   evidence="Tabelle 1 of the canton's plan gives «Lauerz» spring 100%, groundwater 0%, lake 0% (about "
                            "360 m3/day).",
                   source_name=S_INNER, source_url=RWVP_INNER, year=2017,
                   notes="cantonal planning report, shares «Anteile ca. [%] im Normalbetrieb»"),
    "CH1367": dict(status="found", found_category="Groundwater", confidence="high",
                   evidence="«Die Trinkwassergewinnung umfasst bei allen Gemeinden ausschliesslich Quellwasserfassungen "
                            "(Q)» — the drinking water of all three communes comes only from spring catchments; Tabelle 1 "
                            "gives Muotathal 100% Quellwasser (spring water), 0% ground and 0% lake.",
                   source_name=S_MUOT, source_url=RWVP_MUOT, year=2018,
                   notes="cantonal planning report (26.11.2018); commune page muotathal.ch/wassergenossenschaft lists the "
                         "same springs (Brahn, Goldplangg, Grindsblacken, Schwarzenbach)"),
    "CH1366": dict(status="found", found_category="Groundwater", confidence="high",
                   evidence="Tabelle 1 of the canton's plan gives «Morschach (Dorf) [WV Axenstein, WV Schwyzerhöhe]» and "
                            "«Morschach (Stoos)» 100% Quellwasser (spring water) each, the Stoos lake serving «nur "
                            "Spitzenabdeckung» (peak coverage only); the text says all three communes' drinking water "
                            "comes exclusively from spring catchments.",
                   source_name=S_MUOT, source_url=RWVP_MUOT, year=2018,
                   notes="cantonal planning report; the Stoos reservoir is a spring-fed storage lake used only for peaks"),
    "CH1363": dict(status="found", found_category="Groundwater", confidence="high",
                   evidence="Tabelle 1 of the canton's plan gives «Illgau» 100% Quellwasser (spring water); the text adds "
                            "that Illgau holds a contract to use the Eseltritt spring in the commune of Schwyz, and that "
                            "this spring is used only by the Illgau supply.",
                   source_name=S_MUOT, source_url=RWVP_MUOT, year=2018,
                   notes="cantonal planning report; the Eseltritt spring lies in Schwyz but is used only by Illgau"),
    "CH1375": dict(status="found", found_category="Groundwater", confidence="high",
                   evidence="The supply area «Unteriberg» on trinkwasser.ch states «Herkunft und Aufbereitung des Wassers: "
                            "Quellwasser (90%) / Grundwasser (10%)» for 2024; the operator's text names the springs "
                            "Chaltbrunnen, Schrot, Schräwald and Buechegg and the groundwater pumping works Boden.",
                   source_name=S_TW_UNTERIBERG, source_url=TW_UNTERIBERG, year=2024,
                   notes="the supplier's own reading, published for the supply area named Unteriberg; this area is "
                         "missing from data/places_ch_communes.csv (it was not in the cached map page used by build_ch.py)"),
    "CH1311": dict(status="found", found_category="Groundwater", confidence="medium",
                   evidence="The district's water page states «Das Wasser stammt hauptsächlich aus dem Grundwasserbrunnen "
                            "Matt und Quellen oberhalb des Dorfes, Rämsy, Roteggi und Tschuoplis» — the water comes mainly "
                            "from the Matt groundwater well and from springs above the village. The page adds that about "
                            "130,000 m3 a year are sold.",
                   source_name=S_GERSAU, source_url=GERSau, year="undated",
                   notes="«hauptsächlich» (mainly) counts as a majority; the district operates the supply for the built-up "
                         "area of Gersau only"),
    "CH1321": dict(status="found", found_category="Groundwater", confidence="low",
                   evidence="The Korporation Wollerau states that its network «bedient etwa 15'000 Einwohner in den "
                            "Gemeinden Feusisberg, Wollerau und den Ortsteilen Wilen und Bäch der Gemeinde Freienbach», and "
                            "publishes 2025 readings of «Quellwasser (30%)» and «Grundwasser (70%)»; its text says «Die "
                            "Produktion besteht aus Quell- und Grundwasser (1/3 zu 2/3) … Die Wasserversorgung Wollerau "
                            "bereitet kein Seewasser auf».",
                   source_name=S_TW_WOLLERAU, source_url=TW_WOLLERAU, year=2025,
                   notes="utility-level: one distributor's network with 0% lake water; Feusisberg is one of the communes "
                         "it says it serves in full"),
    "CH1346": dict(status="found", found_category="Groundwater", confidence="medium",
                   evidence="The canton's March/Höfe plan names the Schübelbach supply's works as groundwater well fields — "
                            "«Hydrogeologischer Bericht der Grundwasserfassungen Schübelbach (Breitfeld, Haslen und "
                            "Niederwies)», «GWPW Haslen (WV Schübelbach)» and «GWPW Niederwies oder Breitfeld» — and names "
                            "no spring, lake or river intake for the commune.",
                   source_name=S_MARCH, source_url=RWVP_MARCH, year=2015,
                   notes="cantonal planning report; it names the well fields but gives no share. The commune's own site "
                         "(schuebelbach.ch) blocks this machine's IP range"),
    "CH1345": dict(status="found", found_category="Groundwater", confidence="medium",
                   evidence="The canton's March/Höfe plan lists as the basis of the Reichenburg supply «Technische Daten zu "
                            "Quellfassungen Reichenburg» and records its delivery to Benken («Abgabe von Reichenburg nach "
                            "Benken»); no well field, lake or river intake is named.",
                   source_name=S_MARCH, source_url=RWVP_MARCH, year=2015,
                   notes="cantonal planning report; a list of spring catchments only, no share. The commune's site has no "
                         "water-supply page"),
    "CH1347": dict(status="found", found_category="Groundwater", confidence="medium",
                   evidence="The canton's March/Höfe plan names a groundwater well for Tuggen («Hydrogeologischer Bericht "
                            "der Grundwasserfassung Gugeli, Tuggen») and its other supply is bought groundwater from "
                            "Schübelbach («Abgabe von Schübelbach nach Tuggen»; option «direkte Förderung aus der geplanten "
                            "GWF Haslen»); no spring, lake or river intake is named.",
                   source_name=S_MARCH, source_url=RWVP_MARCH, year=2015,
                   notes="cantonal planning report; kind from the named intakes, no share"),
    "CH1322": dict(status="found", found_category="Surface water", confidence="medium",
                   evidence="For the Pfäffikon supply, which serves the commune of Freienbach, the canton's March/Höfe plan "
                            "requires an alternative source «neben dem Bezug ab dem SWW Appertweidli» because the "
                            "concessions of its wells Seefeld and Hurden end, and it classes «GWPW Hurden (WV Pfäffikon)» "
                            "among the works the utilities treat as emergency plant («Not-Anlage»). Its normal water is "
                            "the lake water of the Seewasserwerk Appertweidli.",
                   source_name=S_MARCH, source_url=RWVP_MARCH, year=2015,
                   notes="cantonal planning report; the commune's own site (freienbach.ch) does not answer this machine "
                         "(IP-range block) and no archived water page was found, so this rests on the report alone. No "
                         "share given; the source does not name the lake, so water_body is left blank."),
    "CH1342": dict(status="needs check", found_category="", confidence="",
                   evidence="The commune's water page says only that the Gemeindewerke Galgenen are responsible for "
                            "«Wassergewinnung aus natürlichen Ressourcen und allfällig naturnaher Aufbereitung» (water "
                            "won from natural resources, with near-natural treatment where needed) and names no intake; the "
                            "cantonal March/Höfe plan mentions Galgenen only as a seller to Lachen, without its own source.",
                   source_name="Gemeinde Galgenen — Gemeindewerke, Wasser", source_url="https://www.galgenen.ch/wasser",
                   year="undated",
                   notes="read on the Wayback copy of 2026-10-17 because the live host (195.65.10.24) does not answer this "
                         "machine; the water-quality report 2019 it links could not be opened"),
    "CH1368": dict(status="needs check", found_category="", confidence="",
                   evidence="The canton's Einsiedeln-Ybrig plan lists the supplies serving Oberiberg — WV Buoffen and WV "
                            "Moos — and the Buoffen deliveries to Unteriberg and to Moos, but states neither the kind nor "
                            "a share for either works.",
                   source_name=S_YBRIG, source_url=RWVP_YBRIG, year=2016,
                   notes="oberiberg.ch has no water-supply page and trinkwasser.ch has no Oberiberg area; the report only "
                         "names the works"),
    "CH1361": dict(status="needs check", found_category="", confidence="",
                   evidence="The canton's Einsiedeln-Ybrig plan describes Alpthal's supply only through measures: the "
                            "spring Gspaa-Boden is to be developed for the Brunni area and a connection to Einsiedeln "
                            "built, with «überschüssiges Quellwasser» passed on; no current source or share is given.",
                   source_name=S_YBRIG, source_url=RWVP_YBRIG, year=2016,
                   notes="alpthal.ch/wasserversorgung names only the Brunnenmeister and the supply points Allmigstrasse "
                         "and Bärgli, not where the water comes from"),
    "CH1349": dict(status="needs check", found_category="", confidence="",
                   evidence="The canton's March/Höfe plan names no source for the Wangen supply: the commune appears only "
                            "as buyer of a «Störfallverbindung von Schübelbach nach Wangen» and as the site of the still "
                            "unused «GWF Aastuden (Wangen)», which the canton wants to protect as a long-term reserve for "
                            "the district.",
                   source_name=S_MARCH, source_url=RWVP_MARCH, year=2015,
                   notes="the Aastuden well field is a future regional reserve, not the commune's current source; "
                         "wangen-sz.ch does not answer this machine (000); no trinkwasser.ch area"),
    }

# trinkwasser.ch originals already in data/places_ch_communes.csv: recorded, not re-researched
NOT_RE_RESEARCHED = {
    "CH1323", "CH1331", "CH1341", "CH1343", "CH1344", "CH1348", "CH1362", "CH1370", "CH1371", "CH1372",
}

LAKE_UNITS = {"CH9177", "CH9052", "CH9216", "CH9182"}


def main():
    muni = pd.read_csv(MUNI, dtype={"lau_id": str})
    existing = pd.read_csv(ROOT / "data" / "places_ch_communes.csv", dtype=str)
    existing = existing.drop_duplicates("lau_id").set_index("lau_id")

    out = []
    for row in muni.to_dict("records"):
        lau = row["lau_id"]
        name = row["lau_name"]
        rec = dict(country="CH", lau_id=lau, municipality=name,
                   population=int(row["population"]) if pd.notna(row["population"]) else "",
                   current_category="", current_value_type="", found_category="", confidence="",
                   evidence="", source_name="", source_url="", year="", status="", notes="",
                   water_body="", water_body_lat="", water_body_lon="")
        if lau in ROWS and ROWS[lau]:
            r = ROWS[lau]
            rec.update(found_category=r["found_category"], confidence=r["confidence"], evidence=r["evidence"],
                       source_name=r["source_name"], source_url=r["source_url"], year=r["year"],
                       status=r["status"], notes=r["notes"])
            if lau in existing.index:
                rec["current_category"] = existing.at[lau, "category"]
                rec["current_value_type"] = existing.at[lau, "value_type"]
        elif lau in existing.index:
            e = existing.loc[lau]
            rec["current_category"] = e["category"]
            rec["current_value_type"] = e["value_type"]
            rec["status"] = "no source found"
            rec["found_category"] = ""
            rec["source_name"] = "trinkwasser.ch (SVGW)"
            rec["source_url"] = TW_MAP
            rec["year"] = int(e["year"]) if str(e["year"]).isdigit() else ""
            rec["notes"] = ("already has a trinkwasser.ch original in data/places_ch_communes.csv (recorded in "
                            "current_category/current_value_type, reading %s); not re-researched here. The deep supplier "
                            "link stored there is given in that file; this row cites the working map page." % e["year"])
        elif lau in LAKE_UNITS:
            rec["status"] = "no source found"
            rec["notes"] = "GISCO lake unit with 0 inhabitants; no water supply of its own."
        else:
            rec["status"] = "no source found"
            rec["notes"] = ""  # filled from the "unfilled" notes below
        out.append(rec)

    # the rows that are neither found nor an existing original and were not reached in the time box
    unfilled = {
        "CH1301": "searched: einsiedeln.ch answers 503 «Website momentan ausgelastet» from this machine on 2026-12-10 "
                  "(https and http, several user agents), no water page is archived (Wayback CDX), there is no "
                  "trinkwasser.ch supply area and no cantonal per-commune table; not typed.",
        "CH1369": "riemenstalden.ch does not answer this machine (connection timeout) and no archived copy of a water "
                  "page was found; not searched (time box).",
    }
    for rec in out:
        if rec["lau_id"] in unfilled:
            rec["status"] = "no source found"
            rec["notes"] = unfilled[rec["lau_id"]]
        elif not rec["notes"] and rec["status"] != "found" and rec["status"] != "needs check":
            raise SystemExit(f"unhandled municipality {rec['lau_id']} {rec['municipality']}")

    df = pd.DataFrame(out)
    df = df.sort_values("population", ascending=False, kind="stable")
    df.to_csv(OUT, index=False)
    print(f"wrote {OUT.relative_to(ROOT)}: {len(df)} rows, population {df['population'].sum():,.0f}")
    print(df["status"].value_counts().to_string())
    print(df.groupby("found_category")["population"].agg(["count", "sum"]).to_string())
    print("found+existing population:",
          f"{df.loc[df['found_category'].notna() | df['current_category'].notna(), 'population'].sum():,.0f}")


if __name__ == "__main__":
    main()
