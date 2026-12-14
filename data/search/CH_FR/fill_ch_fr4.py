#!/usr/bin/env python3
"""Fourth Fribourg pass: fill the communes searched on 2026-12-10 (branch search/ch-fr4).

    python data/search/CH_FR/fill_ch_fr4.py

Only the rows listed in ROWS are touched; every other row is written back unchanged.
"""
import csv
from pathlib import Path

CSV = Path(__file__).resolve().parents[1] / "CH_FR.csv"

ROWS = {
    "CH2163": dict(  # Val-de-Charmey
        found_category="Groundwater", confidence="high",
        evidence=(
            "Commune Val-de-Charmey, \u00ab Information eau potable 2026 \u00bb: \u00ab Les provenances de l'eau "
            "potable pour Val-de-Charmey sont : la source de la Breillena (Gros-Mont) qui alimente une grande "
            "partie du village de Charmey \u2026 la source des Reposoirs alimente Cerniat et Charmey-Nord \u00bb, "
            "and since 2002 \u00ab la totalit\u00e9 de l'eau potable pour Val-de-Charmey passe par les stations de "
            "traitement ultraviolet (UV) \u00bb \u2014 the whole commune is fed by two springs (Breillena and "
            "Reposoirs; the Devin spring at Cerniat has been abandoned)."
        ),
        source_name="Commune Val-de-Charmey \u2014 Information eau potable 2026",
        source_url="https://val-de-charmey.ch/2026/03/11/information-eau-potable-2026/",
        year="2026", status="found",
        notes="Own consumer information (art. 5 TBDV) naming every intake; no surface-water source is named. "
              "The page lists the streets each spring supplies. Coords not given.",
        water_body="", lat="", lon="",
    ),
    "CH2160": dict(  # Vuadens
        found_category="Groundwater", confidence="high",
        evidence=(
            "Commune de Vuadens, \u00ab Qualit\u00e9 de l'eau \u00bb (art. 5 TBDV): \u00ab Eau de source et eau de "
            "nappe phr\u00e9atique \u00bb; the samples of 9 September 2021 were taken \u00ab \u00e0 la chambre la "
            "Benda (avant et apr\u00e8s UV), \u00e0 la station de pompage de La Moille \u00bb \u2014 spring water "
            "and water-table water from the La Benda spring and the La Moille well."
        ),
        source_name="Commune de Vuadens \u2014 Qualit\u00e9 de l'eau",
        source_url="https://www.vuadens.ch/generalites/eau/",
        year="2021", status="found",
        notes="Own consumer information; the page states the two origins in words ('eau de source et eau de nappe "
              "phr\u00e9atique') and the 2025 analysis sheet on the same site samples the La Benda spring and the La "
              "Moille well. Coords not given.",
        water_body="", lat="", lon="",
    ),
    "CH2054": dict(  # Estavayer
        found_category="Surface water", confidence="high",
        evidence=(
            "Commune d'Estavayer, \u00ab Qualit\u00e9 de l'eau potable 2024 \u00bb, per-village table: "
            "Estavayer-le-Lac 6'504 inhabitants on \u00ab Eau de lac / Usine de filtration \u00bb, and Autavaux (317), "
            "Bussy (519), Font (441), Montbrelloz (493), Morens (215) and Rueyres-les-Pr\u00e9s (600) on "
            "\u00ab R\u00e9seau du GRAC (98% eau d'Estavayer-le-Lac) / Eau de lac \u00bb; Murist (529) and Franex (80) "
            "on the Franex spring, Montborget (71) and La Vounaise (124) on the ARRIBRU network, Vuissens (263) on "
            "the Menthue spring \u2014 about 86% of the 10'573 supplied inhabitants drink lake water."
        ),
        source_name="Commune d'Estavayer \u2014 Qualit\u00e9 de l'eau potable 2024 (PDF)",
        source_url="https://www.estavayer.ch/fileadmin/user_upload/Nouvelle_arborescence/04_Services_techniques_Infrastructures/04_Eau_potable/Qualite_eau_potable_2024.pdf",
        year="2024", status="found",
        notes="Replaces the earlier 'needs check': the commune's own table gives the inhabitants and the water type "
              "of every village, so the lake share (8'645 of the village figures plus the GRAC part, \u224886% of "
              "10'573) is above 50%. The PDF gives 'eau de lac' without naming the lake, so water_body is left "
              "blank rather than guessed.",
        water_body="", lat="", lon="",
    ),
    "CH2137": dict(  # Hauteville
        found_category="Groundwater", confidence="high",
        evidence=(
            "Commune d'Hauteville, \u00ab Eau potable et eaux us\u00e9es \u00bb: \u00ab Le r\u00e9seau d'eau communale "
            "est aliment\u00e9 par deux sources appartenant \u00e0 la commune, soit : Nappe phr\u00e9atique du Tavalet "
            "(676 m) \u2026 Source de la Tsabier (1155 m) \u00bb \u2014 a water-table well at Tavalet and the Tsabier "
            "spring, both UV-treated."
        ),
        source_name="Commune d'Hauteville \u2014 Eau potable et eaux us\u00e9es",
        source_url="https://www.hauteville.ch/administration/services-communaux/eau-potable-et-eaux-usees",
        year="undated", status="found",
        notes="Own statement of the commune that runs the network; both intakes are groundwater (water table and "
              "spring). Coords not given.",
        water_body="", lat="", lon="",
    ),
    "CH2130": dict(  # Crésuz
        found_category="Groundwater", confidence="high",
        evidence=(
            "Commune de Cr\u00e9suz, \u00ab Service des eaux \u00bb: \u00ab Provenance de l'eau : La source communale "
            "de la Boverasse pour environ 80%. La nappe phr\u00e9atique du Pont du Roc (EauSud) pour le solde \u00bb "
            "\u2014 about 80% from the communal Boverasse spring and the rest from the Pont du Roc water table."
        ),
        source_name="Commune de Cr\u00e9suz \u2014 Service des eaux",
        source_url="https://www.cresuz.ch/techniques/service-des-eaux",
        year="undated", status="found",
        notes="Own consumer information with an explicit share; both parts are groundwater (spring and water table). "
              "The page was read through the r.jina.ai text proxy because cresuz.ch does not answer this machine.",
        water_body="", lat="", lon="",
    ),
    "CH2307": dict(  # Tentlingen
        found_category="Groundwater", confidence="high",
        evidence=(
            "Wasserversorgung Giffers-Tentlingen (WVGT), \u00ab Wasserbericht 2026 \u00bb: the supply area is "
            "\u00ab Gemeinden Giffers, Tentlingen, Pierrafortscha und Marly \u00bb and its hydrological basis is "
            "\u00ab Karstquellen \u00bb; the spring areas are Plasselb (M\u00fcllera, Seewera, K\u00e4serli, "
            "Schmutzena, Schwyberg), Oberschrot (Wald und Neuhaus) and \u00ab Giffers, Tentlingen: Masshart, Spitz, "
            "B\u00e4chler, Matte und Mattenweiher \u00bb."
        ),
        source_name="Wasserversorgung Giffers-Tentlingen (WVGT) \u2014 Wasserbericht 2026",
        source_url="https://www.tentlingen.ch/uploads/Wasserbericht%202026.pdf",
        year="2026", status="found",
        notes="Own report of the utility that serves the commune; every intake it names is a karst spring. "
              "Coords not given.",
        water_body="", lat="", lon="",
    ),
    "CH2216": dict(  # Pierrafortscha
        found_category="Groundwater", confidence="low",
        evidence=(
            "Wasserversorgung Giffers-Tentlingen (WVGT), \u00ab Wasserbericht 2026 \u00bb: the supply area is "
            "\u00ab Gemeinden Giffers, Tentlingen, Pierrafortscha und Marly \u00bb and its hydrological basis is "
            "\u00ab Karstquellen \u00bb (karst springs), with the spring areas Plasselb, Oberschrot and Giffers/"
            "Tentlingen listed."
        ),
        source_name="Wasserversorgung Giffers-Tentlingen (WVGT) \u2014 Wasserbericht 2026",
        source_url="https://www.tentlingen.ch/uploads/Wasserbericht%202026.pdf",
        year="2026", status="found",
        notes="utility-level: the WVGT names Pierrafortscha as one of the four communes of its supply area; every "
              "intake it lists is a spring. No commune page of its own was found. Coords not given.",
        water_body="", lat="", lon="",
    ),
    "CH2296": dict(  # Heitenried
        found_category="Groundwater", confidence="high",
        evidence=(
            "Wasserversorgung Heitenried, \u00ab Info Trinkwasserqualit\u00e4t \u00bb (15.11.2025): \u00ab Das "
            "Trinkwasser im Verteilnetz der Wasserversorgung Heitenried wurde aus folgenden Quellen bezogen: "
            "Quellfassung Hangb\u00fcel ca. 78.1% \u2026 Quellfassung Sodbach ca. 21.9% \u00bb \u2014 100% spring "
            "water from the Hangb\u00fcel and Sodbach catchments."
        ),
        source_name="Wasserversorgung Heitenried \u2014 Info Trinkwasserqualit\u00e4t 2025 (PDF)",
        source_url="https://www.heitenried.ch/_doc/6391682",
        year="2025", status="found",
        notes="Own consumer information (art. 5 TBDV) with the share of each catchment; springs only. Coords not "
              "given.",
        water_body="", lat="", lon="",
    ),
    "CH2257": dict(  # Cressier (FR)
        found_category="Groundwater", confidence="high",
        evidence=(
            "Commune de Cressier, \u00ab Infos annuelles 2025 \u00bb: \u00ab Provenance de l'eau : L'eau provient "
            "\u00e0 99% du puit de Groetschlemy. Le 1% restant provient de Morat/Courgevaux dans le cadre des "
            "transferts d'eau \u00bb \u2014 99% from the Groetschlemy well."
        ),
        source_name="Commune de Cressier \u2014 Infos annuelles 2025 (PDF)",
        source_url="https://www.cressier.ch/fileadmin/user_upload/Commune/Administration/2025_-_infos_annuelles.pdf",
        year="2025", status="found",
        notes="Own consumer information with an explicit share; a well, i.e. groundwater. The page was read through "
              "the r.jina.ai text proxy because cressier.ch does not answer this machine. Coords not given.",
        water_body="", lat="", lon="",
    ),
    "CH2011": dict(  # Cugy (FR)
        found_category="Surface water", confidence="low",
        evidence=(
            "Commune de Cugy, analyses d'eau potable 2026 (sectors Cugy and Vesin): \u00ab Provenance de l'eau : "
            "R\u00e9seau du GRAC \u00bb; the commune's water page adds \u00ab L'eau potable de Cugy est fournie par le "
            "GRAC \u00bb. The GRAC network is lake water: Estavayer's 2024 consumer report classes its GRAC zone as "
            "\u00ab Eau de lac / Usine de filtration \u00bb and Lully's page says its water \u00ab provient "
            "essentiellement du lac de Neuch\u00e2tel par le biais de notre fournisseur qui est le GRAC \u00bb."
        ),
        source_name="Commune de Cugy \u2014 Analyses eau potable 2026 (PDF)",
        source_url="https://cugy-fr.ch/fileadmin/user_upload/Cugy/Environnement_construction_mobilite/Eau_potable/Eau_potable_analyse_-_2026.pdf",
        year="2026", status="found",
        notes="utility-level: the commune names the GRAC as its supplier; the water type comes from the GRAC zone "
              "descriptions of two other member communes (Estavayer 2024 report, Lully service des eaux). No GRAC "
              "document with a share was readable (its PDF on cugy-fr.ch is image-only). The commune's water page is "
              "https://cugy-fr.ch/environnement-construction-mobilite/eau-epuration. Coords not given.",
        water_body="", lat="", lon="",
    ),
    "CH2143": dict(  # Morlon
        found_category="Groundwater", confidence="low",
        evidence=(
            "EauSud SA supply zone \u00ab Morlon \u00bb on eaupotable.ch (valeurs 2025): \u00ab Zone de couverture : "
            "concerne tout le r\u00e9seau d'eau communal de Morlon \u00bb and \u00ab Origine et traitement de l'eau : "
            "Achat (100%) \u00bb \u2014 the whole network buys EauSud water, whose own page says it comes \u00ab de ses "
            "captages de Pont du Roc \u00e0 Charmey et de la Fin de la Porta \u00e0 Grandvillard \u00bb, both water "
            "tables."
        ),
        source_name="EauSud SA \u2014 zone \u00ab Morlon \u00bb (eaupotable.ch / trinkwasser.ch)",
        source_url="https://www.eaupotable.ch/fr/distributeur/869/eausud-sa/3048/morlon",
        year="2025", status="found",
        notes="utility-level: the zone covers the whole communal network and is 100% bought from EauSud; the water "
              "type comes from EauSud's description of its two catchments (https://www.eausud.ch/fourniture-d-eau/"
              "qualite-de-leau/), not from a share measured in Morlon. Coords not given.",
        water_body="", lat="", lon="",
    ),
    "CH2258": dict(  # Fräschels
        found_category="Groundwater", confidence="low",
        evidence=(
            "Gemeinde Fr\u00e4schels, \u00ab Trinkwasser \u00bb: \u00ab Seit 01.01.2024 ist die Wasserversorgung "
            "H\u00e4nisried in den Wasserversorgung Grosses Moos (WAGROM) integriert \u00bb; WAGROM's own description "
            "says \u00ab Das Trinkwasser kommt aus verschiedenen Quellen in den Gebieten Schaltenrain und Jolimont, "
            "sowie aus den drei Grundwasserfassungen bei Aarberg, Wileroltigen und der Rewagau bei M\u00fchleberg "
            "\u00bb \u2014 springs and wells only, no surface water."
        ),
        source_name="Gemeinde Fr\u00e4schels \u2014 Trinkwasser / WAGROM Wasserverbund Grosses Moos",
        source_url="https://www.fraeschels.ch/gemeinde/wasser/trinkwasser",
        year="2024", status="found",
        notes="utility-level: the commune states it joined the WAGROM network in 2024; the WAGROM supplier page "
              "(https://www.eaupotable.ch/fr/distributeur/844/wagrom-wasserverbund-grosses-moos) lists only springs "
              "and groundwater well fields, so no kind other than groundwater is involved. Coords not given.",
        water_body="", lat="", lon="",
    ),
}


def main():
    with CSV.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    fields = list(rows[0].keys())
    seen = set()
    for r in rows:
        if r["lau_id"] not in ROWS:
            continue
        seen.add(r["lau_id"])
        new = ROWS[r["lau_id"]]
        old_status = r["status"]
        r["found_category"] = new["found_category"]
        r["confidence"] = new["confidence"]
        r["evidence"] = new["evidence"]
        r["source_name"] = new["source_name"]
        r["source_url"] = new["source_url"]
        r["year"] = new["year"]
        r["status"] = new["status"]
        r["notes"] = new["notes"]
        r["water_body"] = new["water_body"]
        r["water_body_lat"] = new["lat"]
        r["water_body_lon"] = new["lon"]
        print(f"{r['municipality']:32s} {old_status:16s} -> {new['status']}")
    missing = set(ROWS) - seen
    if missing:
        raise SystemExit(f"lau_id not in CH_FR.csv: {missing}")
    with CSV.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {len(rows)} rows")


if __name__ == "__main__":
    main()
