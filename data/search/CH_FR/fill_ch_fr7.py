#!/usr/bin/env python3
"""Seventh Fribourg pass: type the largest communes still open (branch search/ch-fr7).

    python data/search/CH_FR/fill_ch_fr7.py

Only the rows in ROWS are touched; every other row is written back unchanged.
Pages were opened on 2026-12-11. The route that worked this pass was the communes'
own annual consumer information (art. 5 TBDV), which several of them print in a
communal journal / bulletin / annual report rather than on a web page:
Gruyeres and Vaulruz in their journal, Chenens and Autigny in their bulletin,
Surpierre in its rapport de gestion (with the 2025 water balance per catchment)
and Montet (Glane) in the Ursy Info of the merged commune. Chatillon (FR) comes
from the GRAC supply zone published on eaupotable.ch, whose postal-code list
contains 1473 (Chatillon).
"""
import csv
from pathlib import Path

CSV = Path(__file__).resolve().parents[1] / "CH_FR.csv"

ROWS = {
    "CH2135": dict(  # Gruyeres
        found_category="Groundwater", confidence="high",
        evidence=(
            "Commune de Gruy\u00e8res, \u00ab Journal Intche No \u00bb N\u00b0 8 of 14.08.2026, "
            "\u00ab L'eau dans notre commune \u00bb (art. 5 TBDV notice): \u00ab L'eau potable distribu\u00e9e dans la "
            "commune de Gruy\u00e8res provient des r\u00e9servoirs du \u00ab Rio de l'Enfer \u00bb et du \u00ab "
            "Cr\u00eat-de-la-Ville \u00bb (eau de source) ainsi que de la STAP du Pont \u00e0 Epagny (eau de nappe) "
            "\u00bb; the notice's own table classes Rio de l'Enfer \u2013 Mol\u00e9son and Cr\u00eat-de-la-Ville as "
            "\u00ab Eau de source \u00bb and Le Pont \u2013 Epagny as \u00ab Eau de nappe \u00bb."
        ),
        source_name="Commune de Gruy\u00e8res \u2014 Journal Intche No N\u00b0 8 (14.08.2026), information sur la "
                    "qualit\u00e9 de l'eau",
        source_url="https://gruyeres.ch/journalintcheno/633262",
        year="2026", status="found",
        notes="Own consumer information (art. 5 TBDV), printed in the communal journal: two spring catchments "
              "(Rio de l'Enfer, Cr\u00eat-de-la-Ville) and one water-table pumping station (STAP du Pont at Epagny), "
              "i.e. groundwater only; no surface-water intake is named. The same notice appears in the 2023 issue "
              "(https://gruyeres.ch/journalintcheno/426016: \u00ab 2 captages : Rio de l'Enfer et Cr\u00eat-de-la-Ville "
              "\u2022 1 nappe phr\u00e9atique : STAP du Pont \u00bb, with the EauSud network as emergency supply). "
              "Coords not given.",
        water_body="", lat="", lon="",
    ),
    "CH2155": dict(  # Vaulruz
        found_category="Groundwater", confidence="medium",
        evidence=(
            "Commune de Vaulruz, \u00ab Journal d'information \u00bb no 39 (avril 2014), page \u00ab R\u00e9seau d'eau "
            "potable \u2014 Information sur la qualit\u00e9 de l'eau du r\u00e9seau communal \u00bb: \u00ab Provenance de "
            "l'eau: 100 % eau de source. \u00bb and \u00ab Traitement: l'eau subit un traitement UV \u00bb."
        ),
        source_name="Commune de Vaulruz \u2014 Journal d'information no 39 (avril 2014)",
        source_url="https://www.vaulruz.ch/wp-content/uploads/2017/09/Journal-dinformation-no-39-avril-2014.pdf",
        year="2014", status="found",
        notes="Own art. 5 notice: the whole communal network was 100% spring water in 2014. The commune then built "
              "the \u00ab puits du Diron \u00bb (Journal d'information no 41, d\u00e9cembre 2014: budget line "
              "\u00ab Construction puits le Diron \u00bb, and the 2015 works report), a well, so the water remains "
              "spring and groundwater only. Confidence medium because the stated notice is from 2014 and no newer "
              "provenance line was published; the category cannot change, since both intakes are groundwater and no "
              "surface-water intake is named anywhere. Coords not given.",
        water_body="", lat="", lon="",
    ),
    "CH2177": dict(  # Chenens
        found_category="Groundwater", confidence="high",
        evidence=(
            "Commune de Ch\u00e9nens, \u00ab Bulletin d'informations communales n\u00b0 61 \u00bb (mai 2024), "
            "\u00ab Information sur la qualit\u00e9 de l'eau potable pour 2023 \u00bb: \u00ab Provenance de l'eau: "
            "1) Eau de la source Les Pr\u00e9s, route d'Autigny, trait\u00e9e par une installation UV. 2) Eau du puits "
            "Le Moulin, route d'Estavayer-le-Gibloux, trait\u00e9e par une installation UV. \u00bb"
        ),
        source_name="Commune de Ch\u00e9nens \u2014 Bulletin d'informations communales n\u00b0 61 (mai 2024)",
        source_url="https://chenens.ch/fileadmin/user_upload/public/Administration_Autorites/Assemblees_communales/"
                   "Bulletin_d_information_no_61_mai_2024_definitif.pdf",
        year="2024", status="found",
        notes="Own art. 5 notice in the communal bulletin, with the sampling points: the Les Pr\u00e9s spring in "
              "Ch\u00e9nens and the Le Moulin well in Autigny. Groundwater only; the same bulletin carries the new "
              "AESO convention for an emergency supply. Coords not given.",
        water_body="", lat="", lon="",
    ),
    "CH2173": dict(  # Autigny
        found_category="Groundwater", confidence="high",
        evidence=(
            "Commune d'Autigny, \u00ab Bulletin d'information \u00bb no 158 (avril\u2013d\u00e9cembre 2017), "
            "\u00ab Information sur la qualit\u00e9 de l'eau potable 2017 \u00bb (art. 5): \u00ab Provenance: L'eau "
            "provient d'une nappe, situ\u00e9 \u00e0 Autigny, avec un puits de captage, dit Puits du Moulin. Le "
            "distributeur est la Commune de Ch\u00e9nens. \u00bb"
        ),
        source_name="Commune d'Autigny \u2014 Bulletin d'information no 158 (avril\u2013d\u00e9cembre 2017)",
        source_url="https://www.autigny.ch/wp-content/uploads/2024/01/Bulletin_communal_158.pdf",
        year="2017", status="found",
        notes="Own art. 5 notice: the village drinks water pumped from the Moulin well in the Autigny water table, "
              "distributed by the commune of Ch\u00e9nens, whose own 2024 notice names the same well. The 2026 SAAV "
              "report and the AESO convention add a second, emergency supply (AESO, La Brillaz), itself spring and "
              "groundwater. Confidence high for the category; the provenance line itself dates from 2017. Coords not "
              "given.",
        water_body="", lat="", lon="",
    ),
    "CH2044": dict(  # Surpierre
        found_category="Groundwater", confidence="high",
        evidence=(
            "Commune de Surpierre, \u00ab Rapport de gestion \u00bb for the assembl\u00e9e of 21.04.2026, chapter "
            "\u00ab Eau potable \u00bb: the commune's three production sites are the Basset well, the Gros Marais well "
            "and the Ouches catchment, and their 2025 volumes match the commune's consumption \u2014 \u00ab "
            "Consommation en m3 / Apport en m3: Cheiry 29'772 \u2014 Basset 28'017; Surpierre 28'510 \u2014 Gros "
            "Marais 22'820; Villeneuve 21'660 \u2014 Ouches 27'594 \u00bb. The same chapter reports the new Gros "
            "Marais supply \u00ab mise en service en juin 2025 \u00bb and the \u00ab Mise hors service des "
            "installations Puits et source du Basset 100C, 101C, 102 C \u00bb."
        ),
        source_name="Commune de Surpierre \u2014 Rapport de gestion 2025 (assembl\u00e9e du 21.04.2026)",
        source_url="https://surpierre-fr.ch/wp-content/uploads/2026/01/ass-21.4-rapport-de-gestion.pdf",
        year="2026", status="found",
        notes="The commune's own annual report balances the whole commune's consumption against three groundwater "
              "catchments: two wells (Basset, Gros Marais) and the Ouches catchment, for which the commune publishes "
              "\u00ab zones de protection des eaux souterraines \u00bb. No surface-water intake is named. Coords not "
              "given.",
        water_body="", lat="", lon="",
    ),
    "CH2009": dict(  # Cheiry (merged into Surpierre)
        found_category="Groundwater", confidence="medium",
        evidence=(
            "Commune de Surpierre, \u00ab Rapport de gestion \u00bb for the assembl\u00e9e of 21.04.2026, chapter "
            "\u00ab Eau potable \u00bb: Cheiry is one of the three consumption sectors of the commune \u2014 \u00ab "
            "Consommation en m3 \u2026 Cheiry 29'772 \u00bb \u2014 and its water comes from the commune's three "
            "groundwater catchments, the Basset and Gros Marais wells and the Ouches catchment (\u00ab Apport en m3 "
            ": Basset 28'017, Gros Marais 22'820, Ouches 27'594 \u00bb), the only production sites the report names."
        ),
        source_name="Commune de Surpierre \u2014 Rapport de gestion 2025 (assembl\u00e9e du 21.04.2026)",
        source_url="https://surpierre-fr.ch/wp-content/uploads/2026/01/ass-21.4-rapport-de-gestion.pdf",
        year="2026", status="found",
        notes="utility-level: Cheiry merged into Surpierre in 2021 and appears in the commune's 2025 water balance as "
              "a consumption sector (29'772 m\u00b3) supplied from the commune's three groundwater catchments; the "
              "report publishes no source per sector. Coords not given.",
        water_body="", lat="", lon="",
    ),
    "CH2089": dict(  # Montet (Glane), merged into Ursy
        found_category="Groundwater", confidence="high",
        evidence=(
            "Commune d'Ursy, \u00ab Ursy Info \u00bb n\u00b0 32 (avril 2026), \u00ab R\u00e9seau communal d'eau "
            "potable \u2014 R\u00e9sultats des analyses 2025 \u00bb (art. 5 notice): the village table covers "
            "\u00ab Montet (Gl\u00e2ne) \u00bb and the notice's provenance reads \u00ab Provenance de l'eau: \u2022 Eau "
            "de source et de puits \u2022 Eau de l'AGSO (AVGG \u2013 Siviriez) \u2022 Pour les villages de Vauderens, "
            "Vuarmarens et Ursy, l'eau des sources est m\u00e9lang\u00e9e avec l'eau provenant de l'AGSO \u00bb."
        ),
        source_name="Commune d'Ursy \u2014 Ursy Info n\u00b0 32 (avril 2026)",
        source_url="https://www.ursy.ch/fileadmin/user_upload/Autorites_et_administration/Infos_Ursy/2026/"
                   "2026_Ursy_Info_N__32_Site_internet.pdf",
        year="2026", status="found",
        notes="Own consumer information of the merged commune (Montet (Gl\u00e2ne) merged into Ursy in 2025): Montet "
              "is one of the network's sectors and is not in the list of villages whose spring water is mixed with "
              "the AGSO water, so it receives the commune's spring and well water. Groundwater only. Read through the "
              "r.jina.ai text proxy because ursy.ch does not answer this machine. Coords not given.",
        water_body="", lat="", lon="",
    ),
    "CH2008": dict(  # Chatillon (FR)
        found_category="Surface water", confidence="medium",
        evidence=(
            "Zone de couverture \u00ab Ville d'Estavayer-le-Lac et villages raccord\u00e9s au GRAC \u00bb of the "
            "supplier Commune d'Estavayer (eaupotable.ch, values 2025): \u00ab Zone NPA: 1470, 1473, 1475, 1541, "
            "1542 \u00bb and \u00ab Origine et traitement de l'eau: Eau de lac (100%) \u00bb; postcode 1473 is the "
            "commune of Ch\u00e2tillon (FR) in the canton's Annuaire des communes."
        ),
        source_name="Commune d'Estavayer \u2014 zone de couverture GRAC (eaupotable.ch / trinkwasser.ch)",
        source_url="https://www.eaupotable.ch/fr/distributeur/981/commune-destavayer/2982/default",
        year="2025", status="found",
        notes="utility-level: the zone is published by the supplier (Estavayer) for the GRAC network, whose seat is "
              "at Ch\u00e2tillon (FR) \u2014 the canton's association list (A7110) gives Route de Ch\u00e2tillon 53, "
              "the commune's own address. The attribution is by postal code (1473 = Ch\u00e2tillon FR), not by a "
              "commune list, hence medium confidence. The zone names no water body (\u00ab Eau de lac \u00bb only), so "
              "water_body is left blank rather than guessed.",
        water_body="", lat="", lon="",
    ),
}


def main() -> None:
    with CSV.open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        fieldnames = reader.fieldnames
        rows = list(reader)

    seen = set()
    for row in rows:
        update = ROWS.get(row["lau_id"])
        if not update:
            continue
        assert row["status"] in {"no source found", "needs check"}, row["lau_id"]
        seen.add(row["lau_id"])
        row.update(
            found_category=update["found_category"],
            confidence=update["confidence"],
            evidence=update["evidence"],
            source_name=update["source_name"],
            source_url=update["source_url"],
            year=update["year"],
            status=update["status"],
            notes=update["notes"],
            water_body=update["water_body"],
            water_body_lat=update["lat"],
            water_body_lon=update["lon"],
        )

    missing = set(ROWS) - seen
    if missing:
        raise SystemExit(f"LAU ids not found in CH_FR.csv: {sorted(missing)}")

    with CSV.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames, quoting=csv.QUOTE_ALL)
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
