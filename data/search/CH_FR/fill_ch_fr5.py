#!/usr/bin/env python3
"""Fifth Fribourg pass: fill the communes searched on 2026-12-10 (branch search/ch-fr5).

    python data/search/CH_FR/fill_ch_fr5.py

Only the rows listed in ROWS are touched; every other row is written back unchanged.
Sources were opened on 2026-12-10; pages of communes that block non-Swiss addresses
were read through r.jina.ai or an Internet Archive snapshot, and the notes say so.
"""
import csv
from pathlib import Path

CSV = Path(__file__).resolve().parents[1] / "CH_FR.csv"

ROWS = {
    "CH2117": dict(  # Villaz
        found_category="Groundwater", confidence="high",
        evidence=(
            "Commune de Villaz, \u00ab GAGN \u2014 Information sur la qualit\u00e9 de l'eau potable 2025 \u00bb: "
            "\u00ab L'approvisionnement en eau se fait par plusieurs captages : La C\u00f4te \u00e0 Lussy, Rialet et "
            "Les Noutes \u00e0 Middes et La Praly \u00e0 Grandsivaz/Corserey, ainsi que par les puits : Au Bois et En "
            "Cudr\u00e9 \u00e0 Villaz-St-Pierre et le puits du Grand-Marais \u00e0 Torny-le-Grand (uniquement pour la "
            "d\u00e9fense incendie) \u00bb \u2014 the network is fed by four spring catchments and two wells (the Torny "
            "well is fire-defence only), plus connections to the Romont and Montagny networks."
        ),
        source_name="Commune de Villaz \u2014 Eau (GAGN information 2025, PDF)",
        source_url="https://www.communevillaz.ch/_doc/6894553",
        year="2025", status="found",
        notes="Own consumer information (art. 5 TBDV) of the GAGN, the association that took over the whole communal "
              "networks of Villaz, Torny and Ch\u00e2tonnaye (statutes 2021). Springs and wells only; the Romont and "
              "Montagny water it also receives is spring/groundwater too. The page https://www.communevillaz.ch/eau "
              "links the PDF. Read through r.jina.ai because the site does not answer this machine. Coords not given.",
        water_body="", lat="", lon="",
    ),
    "CH2250": dict(  # Courgevaux
        found_category="Groundwater", confidence="high",
        evidence=(
            "Commune de Courgevaux, \u00ab Eau potable \u00bb (sample 25-FR-32331, 10.09.2025): \u00ab Provenance de "
            "l'eau : Eau de source \u00bb, traitement UV \u2014 the distribution network's water is spring water."
        ),
        source_name="Commune de Courgevaux \u2014 Eau potable (information TBDV 2025)",
        source_url="https://courgevaux.ch/index.php/fr/les-themes/eau-potable-eau-usee/eau-potable",
        year="2025", status="found",
        notes="The commune's own art. 5 information. The site answers 403 'Votre emplacement (US) a \u00e9t\u00e9 mis en "
              "liste noire' to non-Swiss addresses, so the page was read from the Wayback Machine snapshot of "
              "9 Nov 2025 (https://web.archive.org/web/20251109114219/https://courgevaux.ch/index.php/fr/les-themes/"
              "eau-potable-eau-usee/eau-potable). IB-Murten's 2025 sheet gives Clavaleyres, fed 100% from Courgevaux, "
              "60% groundwater + 40% spring water \u2014 both groundwater kinds. Coords not given.",
        water_body="", lat="", lon="",
    ),
    "CH2055": dict(  # Cheyres-Ch\u00e2bles
        found_category="Groundwater", confidence="medium",
        evidence=(
            "Commune de Cheyres-Ch\u00e2bles, \u00ab Eau potable \u00bb: for Cheyres \u00ab une partie de l'eau potable "
            "provient de nos diverses sources et est compens\u00e9e par l'ARRIBRU \u2026 en fonction des besoins "
            "\u00bb, the springs Vaularbel and du Chalet still in service; for Ch\u00e2bles \u00ab L'eau potable provient "
            "directement des installations (conduites) de l'ARRIBRU \u00bb, its own source des Vaux being sold to the "
            "ARRIBRU. The ARRIBRU water is spring water: Nuvilly's page says \u00ab de l'Arribru (eau de source) \u00bb "
            "and Estavayer's 2024 table classes \u00ab R\u00e9seau de l'Arribru \u2014 Eau de source \u00bb."
        ),
        source_name="Commune de Cheyres-Ch\u00e2bles \u2014 Eau potable",
        source_url="https://www.cheyres-chables.ch/eau-potable",
        year="undated", status="found",
        notes="Resolves the earlier 'needs check': every source the commune names is a spring \u2014 its own Vaularbel, "
              "du Chalet and des Vaux springs, and the ARRIBRU, whose water is classed 'Eau de source' by two other "
              "member communes' documents. Confidence medium because the ARRIBRU type comes from Nuvilly's page and "
              "Estavayer's 2024 table, not from the ARRIBRU itself (it publishes no origin); no volume per source. "
              "Coords not given.",
        water_body="", lat="", lon="",
    ),
    "CH2113": dict(  # Vuisternens-devant-Romont
        found_category="Groundwater", confidence="high",
        evidence=(
            "Commune de Vuisternens-devant-Romont, Bulletin d'informations mai 2024, \u00ab Qualit\u00e9 de l'eau "
            "potable \u00bb: the commune's own network is \u00ab Eau de source provenant du captage de La Berleire "
            "(Vuisternens, Villariaz) \u00bb; the AVGG (La Joux, La Magne, Les Ecasseys, Lieffrens, Sommentier, "
            "Vuisternens) delivers \u00ab EauSud (Charmey, Grandvillard) 100 % \u00bb, a water table; the GAGEC section "
            "(Est\u00e9venens, La Neirigue) says \u00ab L'eau de notre r\u00e9seau provient de la source du Mausson, sise "
            "sur la commune de Grangettes \u00bb."
        ),
        source_name="Commune de Vuisternens-devant-Romont \u2014 Bulletin d'informations mai 2024 (PDF)",
        source_url="https://vuisternens.ch/fileadmin/user_upload/public/Administration__autorites_et_informatique/Assemblees_communales/Bulletins_communaux/Vuisternens_Bulletin_Mai_2024_.pdf",
        year="2024", status="found",
        notes="Resolves the earlier 'needs check': the commune's own network (Vuisternens, Villariaz) runs on the La "
              "Berleire spring, the AVGG villages on EauSud groundwater, and the GAGEC villages on the Mausson spring. "
              "All springs and water tables. Read through r.jina.ai because the site does not answer this machine. "
              "Coords not given.",
        water_body="", lat="", lon="",
    ),
    "CH2087": dict(  # M\u00e9zi\u00e8res (FR)
        found_category="Groundwater", confidence="low",
        evidence=(
            "SAAV report 26-FR-11429 (sample of 12.03.2026) for the commune: \u00ab Secteur : 002 - r\u00e9seau de "
            "distribution M\u00e9zi\u00e8res FR avec Eau de Romont \u00bb \u2014 the distribution network carries Romont "
            "water, and Romont's 2025 reading is 28% Gibloux springs + 72% EauSud groundwater. The GAGEC section of "
            "Vuisternens' May 2024 bulletin, which lists \u00ab M\u00e9zi\u00e8res, secteur de Berlens \u00bb, says "
            "\u00ab L'eau de notre r\u00e9seau provient de la source du Mausson \u00bb."
        ),
        source_name="Commune de M\u00e9zi\u00e8res \u2014 Rapport d'analyse SAAV 2026 (PDF)",
        source_url="https://www.mezieres-fr.ch/assets/idm_medias/ca3dea68a5e8f1adb251ff9757a15891.pdf",
        year="2026", status="found",
        notes="Two-document chain, utility-level: the village sector is named as carrying Romont water (Romont = "
              "springs + EauSud groundwater) and the Berlens sector is on the GAGEC network (Mausson spring). No "
              "surface-water source is named. Coords not given.",
        water_body="", lat="", lon="",
    ),
    "CH2115": dict(  # Torny
        found_category="Groundwater", confidence="medium",
        evidence=(
            "GAGN statutes (2021): \u00ab Les Communes de Chatonnaye, Torny et Villaz forment une Association de "
            "communes \u00bb and since 2021 the association has taken over \u00ab la totalit\u00e9 des r\u00e9seaux "
            "communaux \u00bb; the GAGN's 2025 consumer information lists its supply as four spring catchments (La "
            "C\u00f4te, Rialet, Les Noutes, La Praly) and two wells (Au Bois, En Cudr\u00e9), with a third well at "
            "Torny-le-Grand used only for fire defence, plus connections to the Romont and Montagny networks."
        ),
        source_name="GAGN \u2014 Statuts 2021 (PDF)",
        source_url="https://www.chatonnaye.ch/_iserv/dlfiles/dl.php?ddl=gagn-statuts-signes-202107011.pdf",
        year="2021", status="found",
        notes="utility-level: the statutes name Torny as a member and state that the association took over all the "
              "communal networks; the group's 2025 consumer information (https://www.communevillaz.ch/_doc/6894553) "
              "gives only springs and wells. The statutes PDF is a scan; read by OCR. Coords not given.",
        water_body="", lat="", lon="",
    ),
    "CH2303": dict(  # St. Silvester
        found_category="Groundwater", confidence="high",
        evidence=(
            "Gemeinde St. Silvester, \u00ab Wasserversorgung \u00bb: \u00ab Beim Trinkwasser unserer Gemeinde handelt "
            "es sich um Grundwasser. \u00bb (our commune's drinking water is groundwater), with the analysis report of "
            "26 March 2019 on the same page."
        ),
        source_name="Gemeinde St. Silvester \u2014 Wasserversorgung",
        source_url="http://www.stsilvester.ch/wasserversorgung.html",
        year="2019", status="found",
        notes="Own statement of the commune; the page carries the 2019 analysis. Groundwater only. Coords not given.",
        water_body="", lat="", lon="",
    ),
    "CH2068": dict(  # Ch\u00e2tonnaye
        found_category="Groundwater", confidence="medium",
        evidence=(
            "GAGN statutes (2021): \u00ab Les Communes de Chatonnaye, Torny et Villaz forment une Association de "
            "communes \u00bb and since 2021 the association has taken over \u00ab la totalit\u00e9 des r\u00e9seaux "
            "communaux \u00bb; the GAGN's 2025 consumer information lists four spring catchments (La C\u00f4te, Rialet, "
            "Les Noutes, La Praly) and two wells (Au Bois, En Cudr\u00e9), plus connections to the Romont and Montagny "
            "networks."
        ),
        source_name="GAGN \u2014 Statuts 2021 (PDF)",
        source_url="https://www.chatonnaye.ch/_iserv/dlfiles/dl.php?ddl=gagn-statuts-signes-202107011.pdf",
        year="2021", status="found",
        notes="utility-level: the statutes name Ch\u00e2tonnaye as a member and state that the association took over "
              "all the communal networks; the group's 2025 consumer information "
              "(https://www.communevillaz.ch/_doc/6894553) gives only springs and wells. The statutes PDF is a scan; "
              "read by OCR. Coords not given.",
        water_body="", lat="", lon="",
    ),
    "CH2292": dict(  # Br\u00fcnisried
        found_category="Groundwater", confidence="high",
        evidence=(
            "Gemeinde Br\u00fcnisried, \u00ab Trinkwasser \u00bb: for the lower zone \u00ab Die Wasserversorgung "
            "bezieht das Trinkwasser aus zwei Quellen bei der Hohlmatt und einer Quelle im Tromoos \u00bb (two "
            "Hohlmatt springs and one Tromoos spring); for the upper zone \u00ab Das Trinkwasser wird durch "
            "Einspeisung der Gemeinde Plaffeien bezogen \u00bb (bought from Plaffeien, whose supply is springs and "
            "groundwater)."
        ),
        source_name="Gemeinde Br\u00fcnisried \u2014 Trinkwasser",
        source_url="https://www.bruenisried.ch/trinkwasser.php",
        year="undated", status="found",
        notes="Own consumer information (art. 5 TBDV) for both pressure zones. The site does not answer this machine; "
              "read from the Wayback Machine snapshot of 21 Oct 2024 "
              "(https://web.archive.org/web/20241021093354/https://www.bruenisried.ch/trinkwasser.php). Coords not "
              "given.",
        water_body="", lat="", lon="",
    ),
    "CH2123": dict(  # Botterens
        found_category="Groundwater", confidence="high",
        evidence=(
            "Commune de Botterens, \u00ab Eau potable \u00bb: \u00ab L'eau potable distribu\u00e9e dans la commune "
            "provient de la source des Baumes \u00e0 Villarbeney et des captages d'EauSud du Pont de Roc et de "
            "Grandvillard. \u00bb \u2014 a spring and two EauSud water-table catchments."
        ),
        source_name="Commune de Botterens \u2014 Eau potable",
        source_url="https://www.botterens.ch/vivre/eau-potable/",
        year="undated", status="found",
        notes="Own art. 5 consumer information naming every intake; springs and water table only. Coords not given.",
        water_body="", lat="", lon="",
    ),
    "CH2147": dict(  # Pont-la-Ville
        found_category="Groundwater", confidence="high",
        evidence=(
            "Commune de Pont-la-Ville, \u00ab Information sur l'eau potable 2026 \u00bb: \u00ab La commune de "
            "Pont-la-Ville ne dispose pas de sources propres \u00e0 elle-m\u00eame. La commune est principalement "
            "aliment\u00e9e par la commune de La Roche, qui dispose de plusieurs sources \u2026 \u00bb \u2014 "
            "\u00ab Environ 62% par la commune de La Roche : Eau de source \u2022 Environ 38 % par l'ACAPE : Eau de "
            "nappe \u00bb."
        ),
        source_name="Commune de Pont-la-Ville \u2014 Information sur l'eau potable 2026 (PDF)",
        source_url="https://www.pont-la-ville.ch/v2/index.php/download_file/force/868e260c-4331-4d8c-a06f-15f79451f628/310",
        year="2026", status="found",
        notes="Own art. 5 consumer information with explicit shares; springs and water table only. The 2025 sheet "
              "gives 86% La Roche / 14% ACAPE. Linked from "
              "https://www.pont-la-ville.ch/v2/index.php/service-technique/gestion-de-leau. Coords not given.",
        water_body="", lat="", lon="",
    ),
    "CH2086": dict(  # Massonnens
        found_category="Groundwater", confidence="low",
        evidence=(
            "GAGEC consumer information in the Commune de Vuisternens-devant-Romont's Bulletin d'informations mai "
            "2024: \u00ab GAGEC (Grangettes, Le Ch\u00e2telard, Massonnens, M\u00e9zi\u00e8res, secteur de Berlens, "
            "Vuisternens-devant-Romont, secteurs de Est\u00e9venens et La Neirigue) \u2026 L'eau de notre r\u00e9seau "
            "provient de la source du Mausson, sise sur la commune de Grangettes. \u00bb"
        ),
        source_name="GAGEC \u2014 information qualit\u00e9 de l'eau (Bulletin de Vuisternens-devant-Romont, mai 2024)",
        source_url="https://vuisternens.ch/fileadmin/user_upload/public/Administration__autorites_et_informatique/Assemblees_communales/Bulletins_communaux/Vuisternens_Bulletin_Mai_2024_.pdf",
        year="2024", status="found",
        notes="utility-level: the GAGEC's consumer information, published in the bulletin of one of its member "
              "communes, names Massonnens as a member and states that the network runs on the Mausson spring. "
              "Coords not given.",
        water_body="", lat="", lon="",
    ),
    "CH2035": dict(  # Nuvilly
        found_category="Groundwater", confidence="high",
        evidence=(
            "Commune de Nuvilly, \u00ab Eau \u00bb: \u00ab L'eau de Nuvilly provient essentiellement du captage de "
            "Nuvilly (eau de source), du captage des Montets (eau de source) et de l'Arribru (eau de source). \u00bb"
        ),
        source_name="Commune de Nuvilly \u2014 Eau",
        source_url="https://nuvilly.ch/construction-environnement/eau",
        year="undated", status="found",
        notes="Own statement with 'essentiellement' (mainly); all three sources are springs. Coords not given.",
        water_body="", lat="", lon="",
    ),
    "CH2067": dict(  # Le Ch\u00e2telard
        found_category="Groundwater", confidence="low",
        evidence=(
            "GAGEC consumer information in the Commune de Vuisternens-devant-Romont's Bulletin d'informations mai "
            "2024: \u00ab GAGEC (Grangettes, Le Ch\u00e2telard, Massonnens, M\u00e9zi\u00e8res, secteur de Berlens, "
            "Vuisternens-devant-Romont, secteurs de Est\u00e9venens et La Neirigue) \u2026 L'eau de notre r\u00e9seau "
            "provient de la source du Mausson, sise sur la commune de Grangettes. \u00bb"
        ),
        source_name="GAGEC \u2014 information qualit\u00e9 de l'eau (Bulletin de Vuisternens-devant-Romont, mai 2024)",
        source_url="https://vuisternens.ch/fileadmin/user_upload/public/Administration__autorites_et_informatique/Assemblees_communales/Bulletins_communaux/Vuisternens_Bulletin_Mai_2024_.pdf",
        year="2024", status="found",
        notes="utility-level: the GAGEC's consumer information names Le Ch\u00e2telard as a member and states that the "
              "network runs on the Mausson spring. Coords not given.",
        water_body="", lat="", lon="",
    ),
    "CH2043": dict(  # S\u00e9vaz
        found_category="Surface water", confidence="low",
        evidence=(
            "Commune de S\u00e9vaz, \u00ab Eau potable \u00bb: \u00ab La distribution d'eau, par le biais de la station "
            "de pompage et de traitement, est assur\u00e9e dans les m\u00e9nages et industries de S\u00e9vaz via le "
            "r\u00e9seau du GRAC \u00bb \u2014 the whole commune is supplied through the GRAC network. The GRAC's water "
            "is lake water: Estavayer's 2024 table classes \u00ab R\u00e9seau du GRAC \u00bb as \u00ab Eau de lac \u00bb "
            "and Lully's page says its GRAC water \u00ab provient essentiellement du lac de Neuch\u00e2tel \u00bb."
        ),
        source_name="Commune de S\u00e9vaz \u2014 Eau potable",
        source_url="https://sevaz.ch/contact/eau-potable",
        year="undated", status="found",
        notes="utility-level: the commune names the GRAC as its distributor; the GRAC publishes no readable origin "
              "document, so the water type comes from two member communes' documents (Estavayer 2024 table, Lully "
              "service des eaux). water_body left blank because no source names the lake for S\u00e9vaz. Coords not "
              "given.",
        water_body="", lat="", lon="",
    ),
    "CH2079": dict(  # Grangettes
        found_category="Groundwater", confidence="low",
        evidence=(
            "GAGEC consumer information in the Commune de Vuisternens-devant-Romont's Bulletin d'informations mai "
            "2024: \u00ab GAGEC (Grangettes, Le Ch\u00e2telard, Massonnens, M\u00e9zi\u00e8res, secteur de Berlens, "
            "Vuisternens-devant-Romont, secteurs de Est\u00e9venens et La Neirigue) \u2026 L'eau de notre r\u00e9seau "
            "provient de la source du Mausson, sise sur la commune de Grangettes. \u00bb"
        ),
        source_name="GAGEC \u2014 information qualit\u00e9 de l'eau (Bulletin de Vuisternens-devant-Romont, mai 2024)",
        source_url="https://vuisternens.ch/fileadmin/user_upload/public/Administration__autorites_et_informatique/Assemblees_communales/Bulletins_communaux/Vuisternens_Bulletin_Mai_2024_.pdf",
        year="2024", status="found",
        notes="utility-level: the GAGEC's consumer information names Grangettes as a member and states that the "
              "network runs on the Mausson spring, which rises in this commune. Coords not given.",
        water_body="", lat="", lon="",
    ),
    "CH2149": dict(  # La Roche
        found_category="Groundwater", confidence="low",
        evidence=(
            "Commune de Pont-la-Ville, \u00ab Information sur l'eau potable 2026 \u00bb: \u00ab La commune est "
            "principalement aliment\u00e9e par la commune de La Roche, qui dispose de plusieurs sources qui alimentent "
            "le r\u00e9seau de mani\u00e8re gravitaire \u00bb \u2014 \u00ab Environ 62% par la commune de La Roche : Eau "
            "de source \u00bb (86% in the 2025 sheet)."
        ),
        source_name="Commune de Pont-la-Ville \u2014 Information sur l'eau potable 2026 (PDF)",
        source_url="https://www.pont-la-ville.ch/v2/index.php/download_file/force/868e260c-4331-4d8c-a06f-15f79451f628/310",
        year="2026", status="found",
        notes="utility-level: La Roche's own consumer information was not found (its 'Service des eaux' page gives "
              "contacts only); the type comes from the neighbouring commune's art. 5 sheet, which states that the "
              "water supplied from La Roche's network is spring water. The percentages quoted are Pont-la-Ville's "
              "mix, not La Roche's. Coords not given.",
        water_body="", lat="", lon="",
    ),
    "CH2301": dict(  # Rechthalten
        found_category="", confidence="",
        evidence="", source_name="", source_url="", year="", status="no source found",
        notes="Searched 2026-12-10: rechthalten.ch has no water page in its sitemap; its water is operated "
              "jointly with St. Ursen (\u00ab Trinkwasserversorgung Rechthalten - St. Ursen \u00bb, notice of "
              "6 March 2026), and neither commune publishes an origin. No source found.",
        water_body="", lat="", lon="",
    ),
    "CH2300": dict(  # Plasselb
        found_category="", confidence="",
        evidence="", source_name="", source_url="", year="", status="no source found",
        notes="Searched 2026-12-10: plasselb.ch \u00ab Wasserversorgung \u00bb gives the waterwart, contacts and a "
              "hardness range (approx. 19-22 \u00b0fH) only; no origin. Its intakes are in PSIEau (abstraction, "
              "not supply). No source found.",
        water_body="", lat="", lon="",
    ),
    "CH2177": dict(  # Ch\u00e9nens
        found_category="", confidence="",
        evidence="", source_name="", source_url="", year="", status="no source found",
        notes="Searched 2026-12-10: chenens.ch has a \u00ab Services techniques > Eau \u00bb page with SAAV "
              "analysis reports only (chemistry, no provenance line); the AESO's 2025 report gives Ch\u00e9nens "
              "only an \u00ab approvisionnement exceptionnel d'un secours \u00bb of about 13,000 m3. No origin "
              "statement found.",
        water_body="", lat="", lon="",
    ),
    "CH2044": dict(  # Surpierre
        found_category="", confidence="",
        evidence="", source_name="", source_url="", year="", status="no source found",
        notes="Searched 2026-12-10: surpierre-fr.ch \u00ab Eau & \u00e9puration \u00bb lists the water-protection "
              "zones, plans and regulations only; no origin statement.",
        water_body="", lat="", lon="",
    ),
    "CH2050": dict(  # Les Montets
        found_category="", confidence="low",
        evidence=(
            "Commune des Montets, \u00ab Eau potable \u00bb: \u00ab Provenance de l'eau : eau de source pour les "
            "secteurs Aumont, Granges-de-Vesin et Montet et eau du lac de Neuch\u00e2tel pour le secteur Frasses. "
            "\u00bb"
        ),
        source_name="Commune des Montets \u2014 Eau potable",
        source_url="https://les-montets.ch/constructions-environnement/eau-potable",
        year="2026", status="needs check",
        notes="A source is named but no share: three sectors drink spring water and the Frasses sector drinks Lake "
              "Neuch\u00e2tel water; the commune publishes no population or volume per sector, so no kind can be shown "
              "above 50%. The same statement is in the 2026 PDF https://les-montets.ch/fileadmin/user_upload/"
              "documents/administration/PDF/Qualite_de_l_eau_2026.pdf. Coords not given.",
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
