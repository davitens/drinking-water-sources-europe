#!/usr/bin/env python3
"""Fourth Fribourg pass, part 2: documented negatives and two 'needs check' communes.

    python data/search/CH_FR/notes_ch_fr4.py

Only the rows listed here are touched (status/evidence/notes), never a found row.
"""
import csv
from pathlib import Path

CSV = Path(__file__).resolve().parents[1] / "CH_FR.csv"

NEEDS = {
    "CH2025": dict(  # Lully (FR)
        confidence="low",
        evidence=(
            "Commune de Lully, \u00ab Service des eaux \u00bb: \u00ab Pour le secteur de Lully, notre eau provient "
            "essentiellement du lac de Neuch\u00e2tel par le biais de notre fournisseur qui est le GRAC \u2026 Pour "
            "les secteurs de Seiry-Bollion, l'eau provient des sources de la r\u00e9gion. Le distributeur est "
            "l'ARRIBRU \u00bb \u2014 lake water for the Lully sector, spring water for Seiry and Bollion."
        ),
        source_name="Commune de Lully \u2014 Service des eaux",
        source_url="https://www.lully-fr.ch/services/service-des-eaux",
        year="undated",
        notes="Two distributors and two kinds with no volume or population per sector: the Lully sector drinks "
              "Lake Neuch\u00e2tel water through the GRAC ('essentiellement du lac'), the Seiry-Bollion sectors "
              "spring water through the ARRIBRU. No kind can be shown above 50% of the commune's volume. The page "
              "was read through the r.jina.ai text proxy because lully-fr.ch does not answer this machine. "
              "Coords not given.",
    ),
    "CH2055": dict(  # Cheyres-Châbles
        confidence="low",
        evidence=(
            "Commune de Cheyres-Ch\u00e2bles, \u00ab Eau potable \u00bb: for Cheyres \u00ab une partie de l'eau "
            "potable provient de nos diverses sources et est compens\u00e9e par l'ARRIBRU \u2026 en fonction des "
            "besoins \u00bb, with two springs still in service (\u00ab Vaularbel \u00bb and \u00ab du Chalet \u00bb); "
            "for Ch\u00e2bles \u00ab L'eau potable provient directement des installations (conduites) de l'ARRIBRU "
            "\u00bb, its own spring \u00ab des Vaux \u00bb being sold to the ARRIBRU."
        ),
        source_name="Commune de Cheyres-Ch\u00e2bles \u2014 Eau potable",
        source_url="https://www.cheyres-chables.ch/eau-potable",
        year="undated",
        notes="The commune names its own springs (Vaularbel, du Chalet, des Vaux) and the ARRIBRU for both "
              "villages, but publishes no volume or share per source and the ARRIBRU publishes no origin (its "
              "site does not resolve), so no kind reaches 50% of the commune. Estavayer's 2024 consumer report "
              "classes the ARRIBRU water it receives as 'Eau de source' "
              "(https://www.estavayer.ch/fileadmin/user_upload/Nouvelle_arborescence/04_Services_techniques_"
              "Infrastructures/04_Eau_potable/Qualite_eau_potable_2024.pdf), but the split is still unknown.",
    ),
}

NOTES = {
    "CH2135": "Searched 2026-12-10: the commune's 94-URL sitemap and its publications page hold only a 2015 "
              "hardness sheet ('La dureté de l'eau de la Commune de Gruyères se situe entre 15-24° fH', "
              "https://www.gruyeres.ch/publikationen/79508); they give no origin. The cantonal PSIEau lists the "
              "commune's intakes (Le Pont well, Rio de l'Enfer and Crêt de la Ville springs) but abstraction is not "
              "supply. No origin statement found.",
    "CH2117": "Searched 2026-12-10: villaz.ch is the Evolène (Valais) tourism site; villaz-fr.ch, commune-villaz.ch "
              "and cugy-style variants do not resolve, and no commune site for Villaz (FR) was found in the "
              "Fribourg directory. The cantonal PSIEau lists two wells for the commune (En Cudré, La Forêt) but "
              "abstraction is not supply. No commune page to read.",
    "CH2336": "Searched 2026-12-10: semsales.ch has a 'Service des eaux' page with only the fontainier and the "
              "connection form, and the site's other pages do not mention the origin. No TBDV sheet found.",
    "CH2155": "Searched 2026-12-10: vaulruz.ch lists only a water-restriction news item and no water-service or "
              "quality page; no origin statement found.",
    "CH2129": "Searched 2026-12-10: corbieres.ch has an 'Evacuation des eaux' page only; no drinking-water origin "
              "page found.",
    "CH2068": "Searched 2026-12-10: chatonnaye.ch has 'Environnement' and 'Services' pages but no drinking-water "
              "origin; the canton's GAGEC/GAGN membership is not stated on the site.",
    "CH2016": "Searched 2026-12-10: fetigny.ch redirects to fetigny-menieres.ch, whose menu has no water page (only "
              "administrative services, schools, associations); no origin statement found.",
    "CH2250": "Searched 2026-12-10: courgevaux.ch answers 403 'Votre emplacement (US) a été mis en liste noire' to "
              "this machine and to the r.jina.ai proxy, and the Wayback Machine has no snapshot. Unreachable.",
    "CH2173": "Searched 2026-12-10: the commune's 2026 SAAV analysis report "
              "(https://www.autigny.ch/wp-content/uploads/2026/04/260420_SAAV_Rapport-N%C2%B026-FR-15553-du-Service-"
              "de-la-securite-alimentaire-et-des-affaires-veterinaires-SAAV.pdf) gives chemistry only, no origin or "
              "provenance line.",
    "CH2304": "Searched 2026-12-10: stursen.ch 'Wasser' page gives fees and the water regulation only, and says the "
              "analyses can be obtained from the administration; no origin statement found.",
    "CH2261": "Searched 2026-12-10: greng.ch 'Trinkwasser' page says 'Die Gemeinde bezieht das Trinkwasser von der "
              "Gemeinde Courgevaux und IB-Murten' — two suppliers, neither type nor share given, and the "
              "Courgevaux site is blocked. No usable statement.",
}


def main():
    with CSV.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    fields = list(rows[0].keys())
    touched = set()
    for r in rows:
        if r["lau_id"] in NEEDS:
            new = NEEDS[r["lau_id"]]
            if r["status"] == "found":
                raise SystemExit(f"refusing to downgrade found row {r['lau_id']}")
            r["status"] = "needs check"
            r["confidence"] = new["confidence"]
            r["evidence"] = new["evidence"]
            r["source_name"] = new["source_name"]
            r["source_url"] = new["source_url"]
            r["year"] = new["year"]
            r["notes"] = new["notes"]
            touched.add(r["lau_id"])
            print(f"{r['municipality']:32s} -> needs check")
        elif r["lau_id"] in NOTES:
            if r["status"] == "found":
                raise SystemExit(f"refusing to overwrite found row {r['lau_id']}")
            r["notes"] = NOTES[r["lau_id"]]
            touched.add(r["lau_id"])
            print(f"{r['municipality']:32s} notes updated")
    missing = (set(NEEDS) | set(NOTES)) - touched
    if missing:
        raise SystemExit(f"not in CH_FR.csv: {missing}")
    with CSV.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {len(rows)} rows")


if __name__ == "__main__":
    main()
