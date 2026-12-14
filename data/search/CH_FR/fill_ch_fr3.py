#!/usr/bin/env python3
"""Third Fribourg pass: fill the communes searched on 2026-12-10 (branch search/ch-fr3).

    python data/search/CH_FR/fill_ch_fr3.py

Only the rows listed in ROWS are touched; every other row is written back unchanged.
"""
import csv
from pathlib import Path

CSV = Path(__file__).resolve().parents[1] / "CH_FR.csv"

AVGG_URL = "https://avgg.ch/wp-content/uploads/bsk-pdf-manager/2026/03/infoqualite-eau_2025.pdf"
AVGG_NAME = "AVGG — Association régionale Veveyse-Glâne-Gruyère, information qualité de l'eau 2025"
AVGG_SECTOR_1 = (
    "AVGG consumer information 2025, sector Chapelle / La Verrerie / Le Flon / Rue (Gillarens, Promasens) / "
    "Saint-Martin / S\u00e2les / Vuisternens-dt-Romont: EauSud (Charmey, Grandvillard) 100% — \u00ab Secteur : "
    "Chapelle, La Verrerie, Le Flon, Rue (Gillarens, Promasens), Saint-Martin, S\u00e2les, Vuisternens-Dt-Romont "
    "(Ecaseys, La Joux, La Magne, Lieffrens, Sommentier) — EauSud (Charmey, Grandvillard) 100 % \u00bb. The letter's "
    "legend classes EauSud as water-table water [\u00ab Eau de nappe \u00bb], so the sector is groundwater."
)
AVGG_SECTOR_1_NOTES = (
    "AVGG (Association r\u00e9gionale Veveyse-Gl\u00e2ne-Gruy\u00e8re) supplies the commune; its 2025 consumer "
    "information groups the commune in the sector fed 100% from the EauSud water table at Charmey/Grandvillard. "
    "Coords not given."
)
AVGG_SECTOR_2 = (
    "AVGG consumer information 2025, sector Attalens / Bossonnens / Granges: EauSud (Charmey, Grandvillard water "
    "table) 15.93%, Ch\u00e2tel-St-Denis (spring) 32.26%, Chardonne-Barussels (spring) 34.75%, Remaufens (spring) "
    "17.05% — \u00ab Secteur : Attalens, Bossonnens, Granges — EauSud (Charmey, Grandvillard) 15.93 % / "
    "Ch\u00e2tel-St-Denis 32.26 % / Chardonne (Barussels) 34.75 % / Remaufens 17.05 % \u00bb. The letter's legend "
    "classes EauSud as water-table water and Ch\u00e2tel-St-Denis, Remaufens and Barussels as spring water "
    "[\u00ab Eau de nappe \u00bb / \u00ab Eau de source \u00bb], so all four producers are groundwater."
)
AVGG_SECTOR_2_NOTES = (
    "AVGG (Association r\u00e9gionale Veveyse-Gl\u00e2ne-Gruy\u00e8re) supplies the commune; its 2025 consumer "
    "information gives the four producers of the Attalens/Bossonnens/Granges sector, every one of them a water "
    "table or a spring. Shares are producer shares, not a measured groundwater percentage. Coords not given."
)

ROWS = {
    "CH2321": dict(  # Attalens
        found_category="Groundwater", confidence="medium", evidence=AVGG_SECTOR_2,
        source_name=AVGG_NAME, source_url=AVGG_URL, year="2025", status="found",
        notes=AVGG_SECTOR_2_NOTES, water_body="", lat="", lon="",
    ),
    "CH2323": dict(  # Bossonnens
        found_category="Groundwater", confidence="high",
        evidence=(
            "Commune de Bossonnens, Gestion des eaux: \u00ab Avant d'\u00eatre capt\u00e9e dans le puits au lieu-dit "
            "le Pont-du-Roc \u00e0 Charmey (altitude 880 m), votre eau s'\u00e9coule \u00e0 travers de la roche pour "
            "atteindre la nappe phr\u00e9atique. Elle est ensuite achemin\u00e9e au r\u00e9servoir du Dally \u00e0 "
            "Vuadens \u00bb — the village's water is pumped from the Pont du Roc well in the Charmey water table and "
            "carried to the Dally reservoir."
        ),
        source_name="Commune de Bossonnens — Gestion des eaux",
        source_url="https://www.bossonnens.ch/gestion-des-eaux/",
        year="undated", status="found",
        notes="Own statement of the commune that runs the network; the same page links the AVGG 2025 consumer "
              "information. Water body not applicable (well). Coords not given.",
        water_body="", lat="", lon="",
    ),
    "CH2328": dict(  # Granges (Veveyse)
        found_category="Groundwater", confidence="medium", evidence=AVGG_SECTOR_2,
        source_name=AVGG_NAME, source_url=AVGG_URL, year="2025", status="found",
        notes=AVGG_SECTOR_2_NOTES, water_body="", lat="", lon="",
    ),
    "CH2338": dict(  # La Verrerie
        found_category="Groundwater", confidence="high", evidence=AVGG_SECTOR_1,
        source_name=AVGG_NAME, source_url=AVGG_URL, year="2025", status="found",
        notes=AVGG_SECTOR_1_NOTES, water_body="", lat="", lon="",
    ),
    "CH2337": dict(  # Le Flon
        found_category="Groundwater", confidence="high", evidence=AVGG_SECTOR_1,
        source_name=AVGG_NAME, source_url=AVGG_URL, year="2025", status="found",
        notes=AVGG_SECTOR_1_NOTES, water_body="", lat="", lon="",
    ),
    "CH2335": dict(  # Saint-Martin (FR)
        found_category="Groundwater", confidence="high", evidence=AVGG_SECTOR_1,
        source_name=AVGG_NAME, source_url=AVGG_URL, year="2025", status="found",
        notes=AVGG_SECTOR_1_NOTES, water_body="", lat="", lon="",
    ),
    "CH2152": dict(  # Sâles
        found_category="Groundwater", confidence="high", evidence=AVGG_SECTOR_1,
        source_name=AVGG_NAME, source_url=AVGG_URL, year="2025", status="found",
        notes=AVGG_SECTOR_1_NOTES + " The commune's own page adds that the AVGG \u00ab assure "
              "l'approvisionnement depuis la source jusqu'\u00e0 l'introduction dans les foyers \u00bb and mentions "
              "\u00ab le potentiel des nappes \u00bb (https://commune-sales.ch/territoire-amenagement-et-"
              "constructions/eau-et-epuration/).",
        water_body="", lat="", lon="",
    ),
    "CH2162": dict(  # Bas-Intyamon
        found_category="Groundwater", confidence="high",
        evidence=(
            "Commune de Bas-Intyamon, Service des eaux, information 2025: \u00ab La commune de Bas-Intyamon alimente "
            "avec sa source les villages d'Enney et d'Estavannens. Le village de Villars-sous-Mont est aliment\u00e9 "
            "par la source de la commune de Grandvillard \u00bb and \u00ab Provenance de l'eau : R\u00e9servoir des "
            "Frassettes, eau de source via 2 captages \u00bb — all three villages drink spring water."
        ),
        source_name="Commune de Bas-Intyamon — Service des eaux",
        source_url="https://bas-intyamon.ch/services-communaux/service-des-eaux",
        year="2025", status="found",
        notes="Own consumer information (art. 5 TBDV) on the commune's site. One village (Villars-sous-Mont) is fed "
              "by the neighbouring commune of Grandvillard, also from a spring. Coords not given.",
        water_body="", lat="", lon="",
    ),
    "CH2121": dict(  # Haut-Intyamon
        found_category="Groundwater", confidence="high",
        evidence=(
            "Commune de Haut-Intyamon, \u00ab Informations sur la distribution d'eau potable \u00bb, 02.02.2026: "
            "\u00ab Son approvisionnement est garanti en tout temps : en priorit\u00e9 par la source de Tsuatsaux, et "
            "en cas de besoin, par le puits de l'\u00cele. Ces deux ressources permettent soit l'une soit l'autre "
            "d'alimenter le r\u00e9seau principal \u00e0 100% \u00bb — the main network (Neirivue, Albeuve, Les "
            "Sciernes, Lys, Lessoc, le Buth, Montbovon) runs on a spring and a well."
        ),
        source_name="Commune de Haut-Intyamon — Information 2025 (PDF)",
        source_url="https://haut-intyamon.ch/wp-content/uploads/bsk-pdf-manager/2026/03/Information_2025.pdf",
        year="2026", status="found",
        notes="Own consumer information. The hamlet of Les Alli\u00e8res has a separate network fed by the "
              "\u00ab eau de Lausanne \u00bb pipe (Lake L\u00e9man water) and is a small minority of the commune; the "
              "main network is spring + well. Coords not given.",
        water_body="", lat="", lon="",
    ),
    "CH2226": dict(  # Treyvaux
        found_category="Groundwater", confidence="high",
        evidence=(
            "Commune de Treyvaux, page \u00ab Eau potable, eaux claires et eaux us\u00e9es \u00bb (July 2026): "
            "\u00ab Provenance : Captages communaux: env. 70 % sources du Burgerwald / La Joux — Nappe phr\u00e9atique: "
            "env. 30 % apport compl\u00e9mentaire du GAME (Groupement d'adduction d'eau Le Mouret et environs) \u00bb — "
            "70% own springs plus 30% groundwater from the GAME group."
        ),
        source_name="Commune de Treyvaux — Eau potable, eaux claires et eaux usées",
        source_url="https://www.treyvaux.ch/Commune/Eau-potable-eaux-claires-et-eaux-usees",
        year="2026", status="found",
        notes="Own consumer information with explicit shares; both kinds are groundwater (springs and the GAME "
              "water table). Coords not given.",
        water_body="", lat="", lon="",
    ),
    "CH2333": dict(  # Remaufens
        found_category="Groundwater", confidence="high",
        evidence=(
            "Commune de Remaufens, Service des eaux: \u00ab Le r\u00e9seau se compose de 4 captages d'une production "
            "annuelle d'environ 455'000 m3. Le puits de pompage ne sert qu'en cas de secours. […] L'eau de ces "
            "captages, situ\u00e9s au lieu dit \u00ab Petit Mology \u00bb \u00bb — the commune runs on four "
            "catchments at Petit Mology, the pumping well being emergency only."
        ),
        source_name="Commune de Remaufens — Service des eaux",
        source_url="https://remaufens.ch/service-des-eaux/",
        year="undated", status="found",
        notes="Own statement of the commune that runs the network (4 captages + an emergency well, i.e. springs and "
              "groundwater). The AVGG 2025 letter gives Remaufens as a spring-water producer (17.05% of the "
              "Attalens/Bossonnens/Granges sector). Coords not given.",
        water_body="", lat="", lon="",
    ),
    "CH2113": dict(  # Vuisternens-devant-Romont
        found_category="", confidence="low",
        evidence=(
            "Commune de Vuisternens-devant-Romont, Service des eaux: \u00ab Le r\u00e9seau d'eau communal alimente "
            "les foyers de Vuisternens-devant-Romont, Villariaz, La Neirigue ainsi qu'Est\u00e9venens en eau "
            "potable. Pour les villages de La Joux, Les Ecasseys Sommentier, Lieffrens et La Magne c'est l'A.V.G.G. "
            "\u00abVeveyse-Gl\u00e2ne-Gruy\u00e8re\u00bb […] qui se charge de distribuer de l'eau potable \u00bb; the "
            "AVGG 2025 letter gives those five villages 100% EauSud (Charmey/Grandvillard) water-table water. The "
            "origin of the commune's own network (4 villages) is not published."
        ),
        source_name="Commune de Vuisternens-devant-Romont — Service des eaux",
        source_url="https://vuisternens.ch/technique-securite/eaux-step",
        year="2026", status="needs check",
        notes="Two distributors, no volume per part: the commune's own network for Vuisternens, Villariaz, La "
              "Neirigue and Est\u00e9venens (origin not published) and the AVGG for La Joux, Les Ecasseys, "
              "Sommentier, Lieffrens and La Magne (AVGG 2025 letter: EauSud water table 100%, "
              f"{AVGG_URL}). Population per part not given, so no kind reaches 50% of the commune.",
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
