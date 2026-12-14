#!/usr/bin/env python3
"""Assemble data/search/CH_VD.csv from the rows researched for the Canton de Vaud.

    python data/search/CH_VD/build_csv.py

Inputs
- `data/search/CH_VD/municipalities.csv`  the 316 LAU 2021 units inside the canton (build_municipalities.py)
- `data/places_ch_communes.csv`            the existing trinkwasser.ch originals (read-only)

Every row below was read on the live page named in `source_url` (see CH_VD/README for the checks). Rows that are not
in the table are written as `no source found` / `not searched (time box)`.
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
OUT = ROOT / "data" / "search" / "CH_VD.csv"
COLS = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type", "found_category",
        "confidence", "evidence", "source_name", "source_url", "year", "status", "notes"]

# ---------------------------------------------------------------------------------------------------------------
# Utility / commune statements
# ---------------------------------------------------------------------------------------------------------------
LAUSANNE = "https://www.lausanne.ch/vie-pratique/energies-et-eau/eau/qualite/reservoir-recherche.html"
SIGE_PDF = ("https://vevey.ch/sites/default/files/2026-05/23.03.2026_SIGE%C2%A0-%20Information%20qualit%C3%A9"
            "%20de%20l%27eau%20_0.pdf")
SIDERE = "https://sidere.ch/le-sidere"
SINYON = "https://www.sinyon.ch/nos-energies/eau/l-essentiel-sur-l-eau"

GROUPS = [
    dict(
        communes=["Lausanne", "Boussens", "Bussigny", "Chavannes-près-Renens", "Cheseaux-sur-Lausanne", "Crissier",
                  "Cugy (VD)", "Denges", "Echandens", "Ecublens (VD)", "Epalinges", "Etagnières", "Jouxtens-Mézery",
                  "Le Mont-sur-Lausanne", "Lonay", "Préverenges", "Prilly", "Renens (VD)", "Romanel-sur-Lausanne",
                  "Romanel-sur-Morges", "Saint-Sulpice (VD)"],
        category="Surface water", confidence="low",
        evidence=("The city's own list of the communes it supplies, and on the same page: \"La production d'eau provient "
                  "majoritairement du lac Léman ainsi que du lac de Bret et des sources\" (the water production comes "
                  "mainly from Lake Léman, plus Lac de Bret and springs). Lake Léman is a surface water body, so the "
                  "majority kind is surface water."),
        source_name="Ville de Lausanne / Services industriels (SiL, eauservice) — Qualité de l'eau chez vous",
        url=LAUSANNE, year="undated",
        notes="utility-level: Service de l'eau de Lausanne (SiL, marketed as eauservice) serves these communes; it "
              "also states that Bussigny, Boussens, Cheseaux-sur-Lausanne and Etagnières have been supplied "
              "exclusively with Lake Léman water since 12 March 2020. Lac de Bret and the ~120 spring catchments are "
              "the minority share; no percentage given for the group."),
    dict(
        communes=["Chardonne", "Corseaux", "Corsier-sur-Vevey", "Jongny", "La Tour-de-Peilz", "Montreux", "Vevey",
                  "Veytaux"],
        category="Groundwater", confidence="low",
        evidence=("\"L'eau alimentant le réseau principal de distribution provient de sources de montagne et du lac "
                  "Léman ... En moyenne sur les dix dernières années 82 % de l'eau injectée dans le réseau provient des "
                  "sources et 18 % du Lac Léman\" (82% of the water put into the network over the last ten years comes "
                  "from the springs, 18% from Lake Léman). Springs count as groundwater."),
        source_name="SIGE — Service intercommunal de gestion, Vevey: Information sur la qualité de l'eau distribuée en 2025",
        url=SIGE_PDF, year=2025,
        notes="utility-level: the SIGE supplies Chardonne, Corseaux, Corsier-sur-Vevey, Jongny, La Tour-de-Peilz, "
              "Montreux, Vevey and Veytaux (plus Port-Valais in Valais), as its member communes' own documents state. "
              "Montreux's Plan climat gives the same 82% springs / 18% lake for the commune."),
    dict(
        communes=["Allaman", "Bougy-Villars", "Bursinel", "Bursins", "Dully", "Féchy", "Gilly", "Luins",
                  "Mont-sur-Rolle", "Perroy", "Rolle", "Vinzel"],
        category="Surface water", confidence="low",
        evidence=("\"22 sources qui fournissent environ 45% de l'approvisionnement ... 1 station de filtration de l'eau "
                  "du lac Léman assurant 55 % de l'approvisionnement\" — 45% of the supply from 22 springs, 55% from "
                  "the Lake Léman filtration plant; lake water is therefore above 50%."),
        source_name="SIDERE — Service intercommunal de distribution d'eau potable de Rolle et environs",
        url=SIDERE, year="undated",
        notes="utility-level: the 12 member communes are named on the same page. Spring share (45%) is groundwater, "
              "lake share (55%) is surface water."),
    dict(
        communes=["Valeyres-sous-Montagny", "Montagny-près-Yverdon", "Treycovagnes", "Chamblon", "Ependes (VD)",
                  "Suscévaz", "Mathod", "Pomy", "Cuarny", "Villars-Epeney"],
        category="Groundwater", confidence="low",
        evidence=("\"58.3 % ACRG, eau de nappe phréatique des puits d'Onnens; 29.4 % SAGENORD, eau des sources du "
                  "Cossaux; 6% SEY, eau du lac de Neuchâtel; 5.9 % AIVB, eau de sources; 0.4% ARRIBRU, eau de sources\" "
                  "— about 94% groundwater (well field and springs), 6% lake."),
        source_name="Commune d'Ependes — Information qualité de l'eau 2025 (SAGENORD network)",
        url="https://ependesvd.ch/wp-content/uploads/2026/02/Information-qualite-eau-2025.pdf", year=2025,
        notes="utility-level: the notice says it is valid for the SAGENORD delivery points of these communes and for "
              "the AIAE la Menthue, ARRIBRU and ACRG networks. Only the SAGENORD communes are typed here; the "
              "associations' own communes are not, because their share differs."),
    dict(
        communes=["Arnex-sur-Nyon", "Borex", "Crans-près-Céligny", "Nyon", "Prangins", "Signy-Avenex"],
        category="Groundwater", confidence="low",
        evidence=("\"En 2025, les sources ont participé à hauteur de 56% de la consommation. Les apports de la SAPAN "
                  "ont représenté 28%, le solde provenant des nappes phréatiques\" — 56% springs + 16% water table "
                  "(groundwater) against 28% lake water (SAPAN)."),
        source_name="Services industriels de Nyon (SI Nyon) / SAPAN",
        url=SINYON, year=2025,
        notes="utility-level: the page names these communes as served by the SI Nyon network (parts of Duillier and "
              "Gingins are also supplied, but only some houses, so they are left out)."),
]

ROWS = [
    dict(commune="Yverdon-les-Bains", category="Groundwater", confidence="medium",
         evidence=("\"L'eau distribuée à Yverdon-les-Bains est captée par Yverdon Énergies et Sagenord aux 2 principaux "
                   "points ... Puits d'Onnens et Sources du Cossaux\" — the two main intake points are a well field in "
                   "the water table and springs, both groundwater."),
         source_name="Yverdon Énergies (Services industriels de la Ville d'Yverdon-les-Bains) — Eau",
         url="https://www.yverdon-energies.ch/eau/", year="undated",
         notes="The same page gives the treatment of each of the two points. Lake Neuchâtel water from the Bellerive "
               "station is a small complement (6% of the SAGENORD mix in the member communes' 2025 notices)."),
    dict(commune="Pully", category="Surface water", confidence="high",
         evidence=("\"provenance: ... eau achetée à la Ville de Lausanne: 91.16% ... sources du réseau de l'AIEJ: "
                   "7.36% ... eau achetée à la commune de Savigny: 1.48%\" — and the Lausanne water is \"eau provenant "
                   "principalement du lac Léman\" (mainly lake water)."),
         source_name="Ville de Pully — Circulaire qualité de l'eau de boisson 2025",
         url="https://www.pully.ch/media/b4cnwr2q/circulaire-qualit%C3%A9-eau-2025-et-relev%C3%A9s-compteurs-2026.pdf",
         year=2025, notes="Own shares for 2025; 1,535,121 m3 introduced into the network."),
    dict(commune="Morges", category="Groundwater", confidence="high",
         evidence=("\"L'eau potable de Morges parcourt plus de 14 km depuis sa source naturelle jusqu'à votre domicile, "
                   "sans traitement chimique ... La source se trouve dans la nappe phréatique du Morand, à Montricher\" "
                   "— the water comes from a well catchment in the Morand water table."),
         source_name="Ville de Morges — L'eau potable de Morges: une eau naturellement pure",
         url="https://www.morges.ch/vivre-a-morges/leau-potable-de-morges-une-eau-naturellement-pure-212936",
         year="undated",
         notes="The page describes a single resource (source du Morand in the water table at Montricher) for the town."),
    dict(commune="Lutry", category="Surface water", confidence="high",
         evidence=("\"Eau achetée à la ville de Lausanne : 100 %\" and the Lausanne water is \"essentiellement eau du "
                   "lac\" (essentially lake water), the town's water coming from Lake Léman, Lac de Bret and the "
                   "springs, \"principalement du lac Léman\"."),
         source_name="Services industriels de Lutry — Eau potable",
         url="https://www.lutry.ch/vivre-a-lutry/environnement-eau-et-energie/eau/eau-potable", year=2025,
         notes="100% bought from Lausanne (1,001,729 m3 in 2025)."),
    dict(commune="Aigle", category="Groundwater", confidence="high",
         evidence=("\"L'eau alimentant le réseau communal provient de Fontanney-Fontaines Claires ... La station de "
                   "pompage du Puits de la Melée ne nécessite aucune désinfection. La source de Fontanney ... la source "
                   "de Fontaines Claires\" — two springs and a well, all groundwater."),
         source_name="Commune d'Aigle — Qualité de l'eau potable du réseau communal", 
         url="https://www.aigle.ch/N411/qualite-de-l-eau-potable.html", year=2026,
         notes="The Melée network is the emergency back-up (\"En cas d'interruption ou besoin\")."),
    dict(commune="Bex", category="Groundwater", confidence="high",
         evidence=("\"L'eau potable fournie à la collectivité bellerine provient essentiellement de trois bassins "
                   "distincts\" fed by the spring catchments of la Joux Ronde, des Monts and de Lué Mou / la Benjamine; "
                   "\"L'eau est naturelle et ne nécessite aucun traitement\"."),
         source_name="Commune de Bex — Distribution de l'eau / Analyse de l'eau",
         url="http://www.bex.ch/N7578/distribution-de-l-eau.html", year=2026,
         notes="All three networks are gravity-fed spring catchments; no surface-water intake is named."),
    dict(commune="Aubonne", category="Groundwater", confidence="high",
         evidence=("\"La totalité de l'eau potable consommée provient des différentes sources captées sur les hauts de "
                   "la commune et sur le territoire communal de Montherod: Puits de la Reculannaz (3.7 %), Sources de "
                   "Plan (16.2 %), Sources de la Reculannaz (80.1 %)\"."),
         source_name="Commune d'Aubonne — Information sur la qualité de l'eau distribuée en 2025",
         url="https://www.aubonne.ch/fileadmin/documents/aubonne.ch/pdf/Services_industriels/2025_Qualit%C3%A9_de_l_eau.pdf",
         year=2025, notes="Own shares for 2025; the Aubonne network also supplies Montherod? No — Montherod has its own notice."),
    dict(commune="Montherod", category="Groundwater", confidence="high",
         evidence=("\"La totalité de l'eau potable consommée provient des différentes sources captées sur les hauts de "
                   "la commune et sur le territoire communal d'Aubonne: Sources de Montherod (61.6%), Sources de la "
                   "Reculannaz (38.4 %)\" — all springs, \"Aucune désinfection n'est nécessaire\"."),
         source_name="Commune d'Aubonne (services industriels) — Information sur la qualité de l'eau, réseau de Montherod 2025",
         url="https://www.aubonne.ch/fileadmin/documents/aubonne.ch/pdf/Services_industriels/2025_Qualit%C3%A9_de_l_eau_Montherod.pdf",
         year=2025, notes="Montherod buys its water from the Aubonne services industriels; the notice is issued for the "
                          "Montherod network."),
    dict(commune="Cheseaux-Noréaz", category="Groundwater", confidence="high",
         evidence=("\"Provenance: 58.3% ACRG, eau de nappe phréatique des puits d'Onnens; 29.4% SAGENORD, eau des sources "
                   "du Cossaux; 6% SEY, eau du lac de Neuchâtel; 5.9% AIVB, eau de sources; 0.4% ARRIBRU, eau de "
                   "sources\" — about 94% groundwater, 6% lake."),
         source_name="Commune de Cheseaux-Noréaz — Information qualité de l'eau potable 2025",
         url="https://cheseaux-noreaz.ch/fileadmin/user_upload/Images/Qualite_EauPotable_2025.pdf", year=2025,
         notes="Own shares for 2025; the same notice is valid for the delivery points of the AIAE la Menthue, ARRIBRU "
               "and ACRG networks."),
    dict(commune="Gland", category="Groundwater", confidence="high",
         evidence=("\"L'eau distribuée vient à 90 % de trois sources communales et d'un trop-plein de réservoir venant "
                   "d'un échange avec la commune de Begnins. Le 10% restant provient du lac (SAPAN).\""),
         source_name="Ville de Gland — Eau potable; fiche qualité de l'eau 2025",
         url="https://www.gland.ch/vivre-a-gland/vie-pratique/eau/eau-potable", year=2025,
         notes="The 2025 fiche gives the same split by volume: 96% springs (301,511 m3) and 4% lake (48,484 m3)."),
    dict(commune="Payerne", category="Groundwater", confidence="high",
         evidence=("\"Provenance: Eau de source => écoulement gravitaire, captages divers, 29%; Eau de nappe => "
                   "pompage, Corcelles (La Vernaz), 71%\" — springs and a pumped well field, i.e. groundwater only."),
         source_name="Ville de Payerne — Information sur votre eau de consommation",
         url="https://www.payerne.ch/infrastructures/information-sur-votre-eau-de-consommation", year=2025,
         notes="Own table for 2025; the Payerne network also supplies Fétigny (FR). payerne.ch did not answer direct "
               "requests from the search machine (connection timeout) but the page was read, table included."),
    dict(commune="Orbe", category="Groundwater", confidence="high",
         evidence=("\"L'eau potable alimentant le réseau communal provient de plusieurs sources : celle de la Tufière, "
                   "des EauxVives, de Montcherand et de Boven. Le puits de Saint-Germain et la station de pompage du "
                   "RIPO alimentent la partie basse de la ville\" — springs plus a well, all groundwater."),
         source_name="Ville d'Orbe — Bulletin d'information sur la qualité de l'eau 2024",
         url="https://orbe.ch/images/BULL_Infeau_2024.pdf", year=2024,
         notes="The bulletin also gives the share of each resource (0/24/49...% table)."),
    dict(commune="Ollon", category="Groundwater", confidence="medium",
         evidence=("\"La source du Poutet, située sur le versant ormonan du Chamossaire, constitue la principale "
                   "ressource en eau potable de la Commune\" — a spring, described as the commune's main resource; "
                   "the commune works with two springs."),
         source_name="Commune d'Ollon — Préavis municipal 2026/10, nouvelle désinfection de l'eau potable",
         url="https://www.ollon.ch/conseilcommunal/download.asp?d=692", year=2026,
         notes="'Main resource' wording, no percentage: the spring is groundwater. The second spring is not named "
               "in the préavis."),
]


def main():
    m = pd.read_csv(HERE / "municipalities.csv", dtype={"lau_id": str})
    cur = pd.read_csv(ROOT / "data" / "places_ch_communes.csv", dtype={"lau_id": str}).set_index("lau_id")
    found = {}

    def put(name, row):
        hit = m[m["lau_name"] == name]
        if len(hit) != 1:
            raise SystemExit(f"commune {name!r} matched {len(hit)} rows in municipalities.csv")
        lau = hit["lau_id"].iloc[0]
        if lau in found:
            raise SystemExit(f"{name} typed twice")
        r = dict(row)
        r["commune"] = name
        found[lau] = r

    for g in GROUPS:
        for c in g["communes"]:
            put(c, {k: v for k, v in g.items() if k != "communes"})
    for r in ROWS:
        put(r.pop("commune"), r)

    out = []
    for _, row in m.iterrows():
        lau = row["lau_id"]
        rec = {"country": "CH", "lau_id": lau, "municipality": row["lau_name"],
               "population": int(row["population"]) if pd.notna(row["population"]) else ""}
        if lau in cur.index:
            rec["current_category"] = cur.loc[lau, "category"]
            rec["current_value_type"] = cur.loc[lau, "value_type"]
        else:
            rec["current_category"] = rec["current_value_type"] = ""
        if lau in found:
            f = found[lau]
            rec.update(found_category=f["category"], confidence=f["confidence"], evidence=f["evidence"],
                       source_name=f["source_name"], source_url=f["url"], year=f["year"], status="found",
                       notes=f["notes"])
        elif lau in cur.index:
            rec.update(found_category="", confidence="",
                       evidence="", source_name="trinkwasser.ch (SVGW)",
                       source_url="https://www.trinkwasser.ch/karte",
                       year=cur.loc[lau, "year"], status="no source found",
                       notes="already has a trinkwasser.ch original in data/places_ch_communes.csv "
                             "(recorded in current_category/current_value_type); not re-researched here. The deep "
                             "supplier link stored there returned HTTP 404 when re-checked on 2026-12-10, so the "
                             "working map page is given instead of that link.")
        elif str(row["lau_name"]).startswith(("Lac ", "Murtensee")):
            rec.update(found_category="", confidence="", evidence="", source_name="", source_url="", year="",
                       status="no source found",
                       notes="lake area: a GISCO LAU unit (lake surface) without inhabitants and without a water "
                             "supply of its own; not a commune, nothing to search")
        else:
            rec.update(found_category="", confidence="", evidence="", source_name="", source_url="", year="",
                       status="no source found", notes="not searched (time box)")
        out.append(rec)

    d = pd.DataFrame(out)[COLS]
    d.to_csv(OUT, index=False)
    print(f"wrote {OUT.relative_to(ROOT)}: {len(d)} rows")
    print(d["status"].value_counts().to_string())
    print(d[d.status == "found"]["found_category"].value_counts().to_string())
    pop = pd.to_numeric(d["population"], errors="coerce")
    print(f"population sourced: {pop[d.status == 'found'].sum():,.0f} of {pop.sum():,.0f} "
          f"({pop[d.status == 'found'].sum() / pop.sum():.1%})")


if __name__ == "__main__":
    main()
