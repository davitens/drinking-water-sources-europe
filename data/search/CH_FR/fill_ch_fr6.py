#!/usr/bin/env python3
"""Sixth Fribourg pass: resolve the two `needs check` rows and type Fetigny (branch search/ch-fr6).

    python data/search/CH_FR/fill_ch_fr6.py

Only the rows in ROWS are touched; every other row is written back unchanged.
Pages were opened on 2026-12-11. Lully and Les Montets are resolved with the
commune's own population-per-sector figures; Fetigny is typed through the
commune of Payerne, which supplies it. Menieres keeps a named supplier (CREB)
but still has no water type, so it moves from `no source found` to `needs check`.
"""
import csv
from pathlib import Path

CSV = Path(__file__).resolve().parents[1] / "CH_FR.csv"

ROWS = {
    "CH2025": dict(  # Lully (FR)
        found_category="Groundwater", confidence="low",
        evidence=(
            "Commune de Lully, \u00ab Service des eaux \u00bb: \u00ab Pour le secteur de Lully, notre eau provient "
            "essentiellement du lac de Neuch\u00e2tel par le biais de notre fournisseur qui est le GRAC \u2026 Pour les "
            "secteurs de Seiry-Bollion, l'eau provient des sources de la r\u00e9gion. Le distributeur est l'ARRIBRU "
            "\u00bb; the commune's art. 5 report for 2024 repeats it village by village: \u00ab Pour le village de Lully, "
            "l'eau provient du GRAC. Pour les villages de Seiry et Bollion, l'eau provient l'ARRIBRU \u00bb. The commune's "
            "own village figures (Lully infos no 38, June 2026) give Lully 571 inhabitants, Seiry 403 and Bollion 241, "
            "so the two spring-fed villages hold 644 of 1,215 inhabitants (53%) against 571 (47%) on lake water."
        ),
        source_name="Commune de Lully \u2014 Service des eaux (+ Lully infos no 38, juin 2026)",
        source_url="https://www.lully-fr.ch/services/service-des-eaux",
        year="2026", status="found",
        notes="Resolves the earlier 'needs check': the commune names the two distributors and, with its own "
              "population-per-village figures, spring-fed Seiry-Bollion is a 53% majority over the lake-fed Lully "
              "village. The 2024 art. 5 report confirms the allocation ("
              "https://www.lully-fr.ch/fileadmin/user_upload/public/service_technique/service_des_eaux/documents/"
              "Eau-rapport_2024_Commune_de_Lully.pdf) and the village figures are in Lully infos no 38, p. 2 "
              "(https://www.lully-fr.ch/fileadmin/user_upload/public/PDF/infoLully_no38-Final.pdf: Lully 571, Seiry "
              "403, Bollion 241 of 1,215 inhabitants). Confidence low because the majority is narrow. The water page "
              "was read through the r.jina.ai text proxy because lully-fr.ch does not answer this machine. Coords not "
              "given.",
        water_body="", lat="", lon="",
    ),
    "CH2050": dict(  # Les Montets
        found_category="Groundwater", confidence="medium",
        evidence=(
            "Commune des Montets, \u00ab Qualit\u00e9 de l'eau potable en 2026 \u00bb (art. 5 OPBD): \u00ab Provenance de "
            "l'eau: Eau de source \u00bb for Aumont, the Granges-de-Vesin sector and Montet, and \u00ab Eau du lac de "
            "Neuch\u00e2tel \u00bb for the Frasses sector. The commune's own village pages give Aumont 536, Montet 587 "
            "and Granges-de-Vesin 274 inhabitants (September 2022) against Frasses 203, so spring water reaches 1,397 "
            "of 1,600 inhabitants (87%)."
        ),
        source_name="Commune des Montets \u2014 Qualit\u00e9 de l'eau potable 2026 (PDF)",
        source_url="https://les-montets.ch/fileadmin/user_upload/documents/administration/PDF/Qualite_de_l_eau_2026.pdf",
        year="2026", status="found",
        notes="Resolves the earlier 'needs check': the art. 5 PDF gives the water type of every sector but no "
              "population; the populations are the commune's own village pages "
              "(https://les-montets.ch/la-commune/historique/aumont, /montet, /granges-de-vesin, /frasses), "
              "'env.' figures of September 2022 read through r.jina.ai. Spring water is 87% of the 1,600 inhabitants, "
              "the Frasses lake sector 13%. Coords not given.",
        water_body="", lat="", lon="",
    ),
    "CH2016": dict(  # Fetigny
        found_category="Groundwater", confidence="low",
        evidence=(
            "Commune de F\u00e9tigny-M\u00e9ni\u00e8res, \u00ab Services communaux \u2014 Eau \u00bb: \u00ab L'eau consomm\u00e9e "
            "\u00e0 F\u00e9tigny est achet\u00e9e \u00e0 la commune de Payerne \u00bb. Payerne's own water information gives "
            "the supply as \u00ab Eau de source \u00bb 29% (diverse catchments) and \u00ab Eau de nappe \u00bb 71% "
            "(Corcelles, La Vernaz), i.e. 100% groundwater; Payerne's 2017 consumer information lists \u00ab 9'674 "
            "(Payerne) + 975 (F\u00e9tigny) \u00bb inhabitants supplied."
        ),
        source_name="Ville de Payerne \u2014 Information sur votre eau de consommation",
        source_url="https://www.payerne.ch/infrastructures/information-sur-votre-eau-de-consommation",
        year="2025", status="found",
        notes="utility-level: the commune of F\u00e9tigny states it buys its water from Payerne "
              "(https://fetigny-menieres.ch/administration-services/administration-services-services-communaux/), and "
              "Payerne's own art. 5 information gives 29% spring + 71% water-table water. Payerne's 2017 Trait d'Union "
              "(https://www.payerne.ch/wp-content/uploads/2020/08/trait-dunion-42-webedition.pdf) names F\u00e9tigny among "
              "the inhabitants it supplies. F\u00e9tigny merged into F\u00e9tigny-M\u00e9ni\u00e8res after the LAU 2021 "
              "snapshot. Coords not given.",
        water_body="", lat="", lon="",
    ),
    "CH2027": dict(  # Menieres
        found_category="", confidence="low",
        evidence=(
            "Commune de F\u00e9tigny-M\u00e9ni\u00e8res, \u00ab Services communaux \u2014 Eau \u00bb: \u00ab L'eau consomm\u00e9e "
            "\u00e0 M\u00e9ni\u00e8res est achet\u00e9e \u00e0 l'Association intercommunale des r\u00e9seaux d'eau de la rive "
            "droite de la Broye (CREB) \u00bb \u2014 a named supplier, but neither the commune nor the CREB states the "
            "water type or a share."
        ),
        source_name="Commune de F\u00e9tigny-M\u00e9ni\u00e8res \u2014 Services communaux (Eau)",
        source_url="https://fetigny-menieres.ch/administration-services/administration-services-services-communaux/",
        year="2026", status="needs check",
        notes="The commune now names its supplier (CREB), but no document gives the water type or a share: the CREB "
              "publishes only its member list through the Union des Communes Vaudoises "
              "(https://ucv.ch/annuaire/recherche-par-localite?tx_wngannuaire_commune%5BassociationIntercommunale%5D=215; "
              "Cerniaz, Granges-pr\u00e8s-Marnand, Henniez, Marnand, Rossens, S\u00e9deilles, Seigneux, Villars-Bramard, "
              "Villarzel) and Valbroye's page names the member villages without an origin. M\u00e9ni\u00e8res merged into "
              "F\u00e9tigny-M\u00e9ni\u00e8res after the LAU 2021 snapshot. Coords not given.",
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
