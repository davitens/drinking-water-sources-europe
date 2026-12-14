"""Ninth Fribourg pass: the last open row, Prévondavaux.

The commune's own assembly minutes (21.04.2026 and 16.12.2025) describe the
drinking-water network it is building: pumping and treatment at La Moutonnerie,
a pipeline built in 2025, a 50 m3 reservoir, a capture of 11 l/min and the
protection zones of the commune's own "puits de la Lembaz".  Until that network
is commissioned the commune is supplied only by private springs (La Broye,
25.05.2023).  Springs and the well are both groundwater.

Replaces only the row named below; every other row is left untouched.
Run from the repository root:  python data/search/CH_FR/fill_ch_fr9.py
"""
import csv
from pathlib import Path

CSV = Path("data/search/CH_FR.csv")

UPDATES = {
    "CH2038": {  # Prévondavaux
        "found_category": "Groundwater",
        "confidence": "high",
        "evidence": (
            "Commune de Prévondavaux, procès-verbal de l'assemblée communale du 21 avril 2026, "
            "point « Eau potable »: « La mise à l'enquête des zones est terminée. La zone de "
            "protection sera accordée par le canton d'ici environ 2 mois. Le pompage sera effectué "
            "à la Moutonnerie. Le bâtiment se situe pour la moitié en zone 1. Le traitement de "
            "l'eau y sera fait. … La canalisation jusqu'en haut de la montagne a été effectuée en "
            "2025. … Échéance des travaux : début 2027. » The protection zone is the commune's own "
            "« Règlement des zones de protection des eaux souterraines du puits de la Lembaz, "
            "propriété de la commune de Prévondavaux » (2026), which protects the well for use as "
            "drinking water. Until the network is commissioned the commune is supplied « que via "
            "des sources privées » (La Broye, 25.05.2023) — springs, i.e. groundwater as well."
        ),
        "source_name": (
            "Commune de Prévondavaux — Procès-verbal de l'assemblée communale du 21 avril 2026"
        ),
        "source_url": "https://www.prevondavaux.ch/_files/ugd/552f4e_f7bc18e5dfe44cb5ab3593feb470c8ab.pdf",
        "year": "2026",
        "status": "found",
        "notes": (
            "The chain: the 21.04.2026 minutes describe the drinking-water network under "
            "construction (pumping and treatment at La Moutonnerie, the commune-owned building "
            "half in protection zone S1; pipeline built in 2025; works due early 2027); the "
            "16.12.2025 minutes give the intake (« un captage pour 11 litres par minute », STAP and "
            "STAT, 50 m3 reservoir in two tanks, works due end 2026; "
            "https://www.prevondavaux.ch/_files/ugd/552f4e_3bf581a02d864750a7390261d2a9f834.pdf, "
            "page scan read by OCR); and the 2026 regulation "
            "(https://oereblex.fr.ch/api/attachments/2346) names the « puits de la Lembaz » as "
            "commune property protected as groundwater for drinking water. The 2023 press says "
            "the commune had only private springs; the 2024 ABV connection study did not lead to a "
            "connection (the ABV member list, https://a-b-v.ch/informations/communes-membres, does "
            "not include Prévondavaux). Both the current springs and the new well are groundwater; "
            "no share is given. Coords not given."
        ),
        "water_body": "",
        "water_body_lat": "",
        "water_body_lon": "",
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
