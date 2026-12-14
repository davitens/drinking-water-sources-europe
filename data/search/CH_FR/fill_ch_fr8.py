"""Eighth Fribourg pass: the nine rows left open after the seventh pass.

Replaces only the rows named below; every other row is left untouched.
Run from the repository root:  python data/search/CH_FR/fill_ch_fr8.py
"""
import csv
from pathlib import Path

CSV = Path("data/search/CH_FR.csv")

UPDATES = {
    "CH2336": {  # Semsales
        "found_category": "Groundwater",
        "confidence": "high",
        "evidence": (
            "Commune de Semsales, « Trainamanchou » no 72 (décembre 2025), "
            "« Qualité de l'eau potable à Semsales » (art. 5 TBDV): « Provenance de l'eau : "
            "Source la Châtelaine 37 % env. / Puits des Narcisses 60 % env. / AVGG 3 % env. » "
            "— 97% from the commune's own spring and well, the remaining 3% from the AVGG "
            "(EauSud groundwater)."
        ),
        "source_name": "Commune de Semsales — Trainamanchou no 72 (décembre 2025)",
        "source_url": "https://www.semsales.ch/wp-content/uploads/2025/12/TM-N%C2%B072-decembre-2025.pdf",
        "year": "2025",
        "status": "found",
        "notes": (
            "Own art. 5 consumer information in the communal journal. Both main intakes are "
            "groundwater (La Châtelaine spring, Les Narcisses well); the 3% AVGG share is EauSud "
            "water from the Charmey/Grandvillard water tables. Coords not given."
        ),
    },
    "CH2304": {  # St. Ursen
        "found_category": "Groundwater",
        "confidence": "high",
        "evidence": (
            "Commune de Rechthalten, « Mitteilungsblatt » 2025-3, art. 5 TBDV notice: "
            "« Rechthalten bezieht das Trinkwasser (Quellwasser) aus Plasselb, Giffers und "
            "Brünisried und versorgt damit die Bevölkerung von Rechthalten und St. Ursen. » "
            "— the joint utility supplies St. Ursen with spring water from Plasselb (Käserli, "
            "about 105,000 m³/yr), Giffers (Flüelismatta, about 67,000 m³/yr) and Brünisried "
            "(10,000 m³/yr)."
        ),
        "source_name": "Gemeinde Rechthalten — Mitteilungsblatt 2025-3 (art. 5 TBDV)",
        "source_url": "https://www.rechthalten.ch/_docn/6125875/Mitteilungsblatt_2025-3_DEF.pdf",
        "year": "2025",
        "status": "found",
        "notes": (
            "The joint Trinkwasserversorgung Rechthalten–St. Ursen publishes one art. 5 notice "
            "for both communes; it names St. Ursen explicitly. Every intake is a spring "
            "(Quellwasser). Coords not given."
        ),
    },
    "CH2301": {  # Rechthalten
        "found_category": "Groundwater",
        "confidence": "high",
        "evidence": (
            "Commune de Rechthalten, « Mitteilungsblatt » 2025-3, art. 5 TBDV notice: "
            "« Rechthalten bezieht das Trinkwasser (Quellwasser) aus Plasselb, Giffers und "
            "Brünisried und versorgt damit die Bevölkerung von Rechthalten und St. Ursen. » "
            "— Plasselb Käserli about 105,000 m³/yr, Giffers Flüelismatta about 67,000 m³/yr, "
            "Brünisried 10,000 m³/yr."
        ),
        "source_name": "Gemeinde Rechthalten — Mitteilungsblatt 2025-3 (art. 5 TBDV)",
        "source_url": "https://www.rechthalten.ch/_docn/6125875/Mitteilungsblatt_2025-3_DEF.pdf",
        "year": "2025",
        "status": "found",
        "notes": (
            "Own art. 5 notice of the joint Trinkwasserversorgung Rechthalten–St. Ursen; all "
            "three intakes are springs (Quellwasser). The WVGT Wasserbericht 2026 adds that the "
            "joint utility holds a 25% share of the Spitz spring area "
            "(https://www.tentlingen.ch/uploads/Wasserbericht%202026.pdf). Coords not given."
        ),
    },
    "CH2300": {  # Plasselb
        "found_category": "Groundwater",
        "confidence": "medium",
        "evidence": (
            "Membratec SA, project page « Plasselb (2015) »: « Der Bedarf an Trinkwasser der "
            "Gemeinde Plasselb wird grösstenteils durch das Wasser der Quellen Laupersbärgli "
            "und Görtseggli gedeckt. » — most of the commune's drinking water comes from these "
            "two springs; the new ultrafiltration plant treats their water."
        ),
        "source_name": "Membratec SA — project page « Plasselb (2015) »",
        "source_url": "https://www.membratec.ch/de/projekte/plasselb-2015-215",
        "year": "2015",
        "status": "found",
        "notes": (
            "Engineering firm's project description for the commune's new treatment plant; "
            "« grösstenteils » (mostly) counts as a majority, so springs = groundwater. "
            "Corroborated by the Freiburger Nachrichten of 22.07.2026 "
            "(https://freiburger-nachrichten.ch/story/278092/wie-sich-gemeinden-untereinander-mit-wasser-aushelfen): "
            "the Plasselb water manager names the Käserli spring (860 m³/day) and the commune's "
            "springs on the Schwyberg; Plasselb bought 60 m³/day from Plaffeien during the 2026 "
            "drought as emergency water. Coords not given."
        ),
    },
    "CH2129": {  # Corbières
        "found_category": "Groundwater",
        "confidence": "high",
        "evidence": (
            "Commune de Corbières, « Le Corbeau et Le Renard » printemps 2023, « Informations "
            "sur la qualité de l'eau » (art. 5): « Provenance — Corbières : Achat à la Société "
            "EauSud et aux communes d'Hauteville, Botterens / EauSud : Eau de nappes / "
            "Hauteville : Eau de source et de nappes / Botterens : Eau de source / Corbières : "
            "Eau de source. » — every supplier and the commune's own Crau-Bourret catchment is "
            "groundwater."
        ),
        "source_name": "Commune de Corbières — Journal communal « Le Corbeau et Le Renard », printemps 2023",
        "source_url": "https://corbieres.ch/wp-content/uploads/23_Journal-communal-printemps-2023-DEFINITIF.pdf",
        "year": "2023",
        "status": "found",
        "notes": (
            "Own art. 5 notice in the communal journal, with the provenance of each supplier. "
            "The 2026 protection-zone regulation of the commune's « Crau à Bourret » catchment "
            "(https://oereblex.fr.ch/api/attachments/2128) confirms that the commune owns a "
            "groundwater capture. Coords not given."
        ),
    },
    "CH2027": {  # Ménières (was needs check)
        "found_category": "Groundwater",
        "confidence": "low",
        "evidence": (
            "Commune de Fétigny-Ménières, « Services communaux — Eau »: « L'eau consommée à "
            "Ménières est achetée à l'Association intercommunale des réseaux d'eau de la rive "
            "droite de la Broye (CREB) ». The CREB network is fed from Romont: Ville de Romont, "
            "« Rapport de gestion 2020 », « Le réservoir des Rochettes … a pour fonction "
            "principale d'alimenter directement le réseau du CREB », and « La Commune de Romont "
            "est alimentée par les sources du Gibloux ainsi que par un raccordement sur les "
            "captages d'EauSud, de Pont du Roc à Charmey et de Fin de la Porta à Grandvillard » "
            "— springs and water tables only."
        ),
        "source_name": "Ville de Romont — Rapport de gestion 2020 (with the Fétigny-Ménières water page)",
        "source_url": "https://www.romont.ch/_docn/3083225/Rapport_de_gestion_2020.pdf",
        "year": "2020",
        "status": "found",
        "notes": (
            "utility-level: Ménières buys its water from the CREB "
            "(https://fetigny-menieres.ch/administration-services/administration-services-services-communaux/); "
            "Romont's 2020 report states that the Rochettes reservoir's main function is to "
            "supply the CREB network, and that Romont itself runs on the Gibloux springs and "
            "the EauSud Pont du Roc / Fin de la Porta water tables. A Vaud cantonal laboratory "
            "report of 2006 also says the CREB's water « provient du réservoir de la commune de "
            "Romont (FR) » "
            "(https://www.vd.ch/fileadmin/user_upload/organisation/dse/scav/fichiers_pdf/rapport_annuel_2006.pdf). "
            "No surface-water intake is named. Coords not given."
        ),
    },
    "CH2128": {  # Châtel-sur-Montsalvens
        "found_category": "Groundwater",
        "confidence": "low",
        "evidence": (
            "EauSud SA, « Rapport de gestion 2025 », « Aire de desserte »: « 9. "
            "Châtel-sur-Montsalvens » — the supplier's list of the communes it supplies, wholly "
            "or partly; EauSud's water comes from its Charmey (Pont du Roc) and Grandvillard "
            "(Fin de la Porta) well fields. The commune is also in the « Entente intercommunale "
            "… regroupant les communes Val-de-Charmey, Châtel-sur-Montsalvens et Crésuz », whose "
            "Crésuz network is fed 80% by the Boverasse spring and 20% by the Pont du Roc water "
            "table."
        ),
        "source_name": "EauSud SA — Rapport de gestion 2025",
        "source_url": "https://www.eausud.ch/media/document/0/rapportgestion-eausud-2025.pdf?e3b4d98ed6a823659444e3b70f32102c",
        "year": "2025",
        "status": "found",
        "notes": (
            "utility-level: EauSud lists Châtel-sur-Montsalvens in its aire de desserte (the "
            "report distinguishes regular supply, supply via wholesalers and emergency supply; "
            "whichever applies, all named producers are groundwater: EauSud's Pont du Roc and "
            "Fin de la Porta well fields, and Crésuz's Boverasse spring + Pont du Roc water "
            "table, https://www.cresuz.ch/techniques/service-des-eaux). The canton's PSIEau "
            "lists Pont du Roc and Fin de la Porta as « puits ». No surface-water intake is "
            "named. Coords not given."
        ),
    },
    "CH2261": {  # Greng
        "found_category": "Groundwater",
        "confidence": "medium",
        "evidence": (
            "Gemeinde Greng, « Info-Bulletin » Nr. 78 (Dezember 2023), « Trinkwasserqualität »: "
            "« Die Gemeinde bezieht das Trinkwasser aus dem Verteilernetz der Gemeinde "
            "Courgevaux. » Courgevaux's own art. 5 notice gives « Provenance de l'eau : Eau de "
            "source » (spring water). The later IB-Murten link is described in the commune's "
            "2024 accounts as a « Notwasserleitung » (emergency water line), not the regular "
            "supply."
        ),
        "source_name": "Gemeinde Greng — Info-Bulletin Nr. 78 (Dezember 2023)",
        "source_url": "https://www.greng.ch/inhalte/Informationen/Gemeindeversammlung/Info-Bulletin/Info-Bulletin_Nr._78.pdf",
        "year": "2023",
        "status": "found",
        "notes": (
            "Own consumer information. The December 2024 and December 2025 bulletins name both "
            "Courgevaux and IB-Murten; the May 2025 bulletin (Info-Bulletin Nr. 81, "
            "https://www.greng.ch/inhalte/Informationen/Gemeindeversammlung/Info-Bulletin/Infobulletin_Nr._81.pdf) "
            "explains that the IB-Murten connection is a « Notwasserleitung » built after the "
            "2024 water-supply negotiations, so it is an emergency source and does not count. "
            "Courgevaux's water is spring water "
            "(https://courgevaux.ch/index.php/fr/les-themes/eau-potable-eau-usee/eau-potable, "
            "read from the Wayback snapshot). Coords not given."
        ),
    },
    "CH2038": {  # Prévondavaux — remains a documented negative
        "found_category": "",
        "confidence": "",
        "evidence": "",
        "source_name": "",
        "source_url": "",
        "year": "",
        "status": "no source found",
        "notes": (
            "Searched 2026-12-11: the commune's Wix site has no water page. La Broye "
            "(25.05.2023) reported that until then Prévondavaux was supplied only by private "
            "springs, and in 2024 the commune voted a study credit for a connection to the ABV "
            "network. The canton's OEREBlex holds the commune's 2026 protection-zone regulation "
            "for the « puits de la Lembaz » (https://oereblex.fr.ch/api/attachments/2346) and "
            "the 1997 zones of the « source du Bois des Charbonnis » (owned by Cremin VD, "
            "https://oereblex.fr.ch/api/attachments/289), but neither states that these "
            "catchments supply the communal network, and no art. 5 notice or supply share was "
            "found. No origin statement found."
        ),
    },
}


def main() -> None:
    with CSV.open(newline="", encoding="utf-8") as fh:
        rows = list(csv.reader(fh))
    header, data = rows[0], rows[1:]
    renamed = 0
    for row in data:
        lau = row[1]
        if lau in UPDATES:
            for key, value in UPDATES[lau].items():
                row[header.index(key)] = value
            renamed += 1
    missing = set(UPDATES) - {row[1] for row in data}
    if missing:
        raise SystemExit(f"LAU ids not found: {sorted(missing)}")
    with CSV.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh, quoting=csv.QUOTE_ALL, lineterminator="\r\n")
        writer.writerow(header)
        writer.writerows(data)
    print(f"updated {renamed} rows")


if __name__ == "__main__":
    main()
