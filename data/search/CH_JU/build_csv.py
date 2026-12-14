#!/usr/bin/env python3
"""Build data/search/CH_JU.csv (Canton du Jura, 54 LAU 2021 units).

Every row is written here with its evidence; the script only joins the population from
municipalities.csv and checks that all 54 units are covered. Run:

    python data/search/CH_JU/build_csv.py
"""
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "CH_JU.csv"
COLS = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type",
        "found_category", "confidence", "evidence", "source_name", "source_url", "year", "status",
        "notes", "water_body", "water_body_lat", "water_body_lon"]

SEF = "Syndicat pour l'alimentation des Franches-Montagnes en eau potable (SEF)"
SEF_URL = "https://eau-sef.ch/presentation/"
SEHA = "Syndicat pour l'alimentation en eau des communes de la Haute-Ajoie (SEHA)"
SEHA_URL = "https://eau-seha.ch/"
SIPD = "Syndicat intercommunal du district de Porrentruy (SidP) — Rapport 2024 qualité de l'eau"
SIPD_URL = "https://sidp.ch/wp-content/uploads/2025/02/2024_Rapport-qualit%C3%A9-de-leau_info_consommateurs.pdf"
CANTON = "Canton du Jura — Office de l'environnement, Eau potable"
CANTON_URL = "https://www.jura.ch/fr/Autorites/Administration/DEC/ENV/Eaux/Eau-potable/Eau-potable.html"
SEV = "Syndicat des Eaux de la Vendline (SEV) — Règlement d'organisation et d'administration"
SEV_URL = "http://www.vendlincourt.ch/wp-content/uploads/2025/10/SEV-R%C3%A8glement.pdf"
SEVT = "Commune de Val Terbi — Procès-verbal du Conseil général du 12.09.2023"
SEVT_URL = "https://www.val-terbi.ch/Htdocs/Files/v/10124.pdf/20230912_PV_CG.pdf"

# SEF: which of the syndicate's three productions feeds the commune, as the SEF page groups them.
SEF_PLANTS = {
    "CH6757": ("Saignelégier", "SEF II", "source de Cormoret", True),
    "CH6754": ("Le Noirmont", "SEF III", "puits des Sauges", True),
    "CH6743": ("Les Breuleux", "SEF II", "source de Cormoret", False),
    "CH6742": ("Les Bois", "SEF III", "puits des Sauges", False),
    "CH6750": ("Lajoux", "SEF I", "source de Cortébert", False),
    "CH6748": ("Les Genevez", "SEF I", "source de Cortébert", False),
    "CH6753": ("Muriaux", "SEF II", "source de Cormoret", False),
    "CH6751": ("Montfaucon", "SEF II", "source de Cormoret", False),
    "CH6741": ("Le Bémont", "SEF II", "source de Cormoret", False),
    "CH6758": ("Saint-Brais", "SEF II", "source de Cormoret", False),
    "CH6722": ("Saulcy", "SEF I", "source de Cortébert", False),
    "CH6745": ("Les Enfers", "SEF II", "source de Cormoret", False),
    "CH6744": ("La Chaux-des-Breuleux", None, None, False),
}
SEF_EV = {
    None: "The syndicate states that since 1936 it has been \"responsable de la livraison de l'eau depuis les "
          "différentes ressources jusqu'aux réservoirs des communes\" (responsible for delivering the water from its "
          "resources to the communes' reservoirs) and lists La Chaux-des-Breuleux among the \"Communes et syndicats "
          "alimentés par le SEF\"; its three productions are two spring catchments at Cortébert and Cormoret and the "
          "Sauges well, i.e. groundwater only.",
    "SEF I": "The SEF lists the communes it feeds from each production; Le Bémont's group is \"Principalement depuis "
             "la source de Cortébert (SEF I)\" (mainly from the Cortébert spring), a spring catchment.",
}
SEF_EV_PLANT = ("The SEF lists the communes it feeds from each production; this commune is in the group "
                "\"Principalement depuis la {plant} ({roman})\" (mainly from the {what}). All three SEF "
                "productions are springs or a well, i.e. groundwater.")

# SEHA: seven member communes, filter wells and one spring.
SEHA_MEMBERS = {"CH6807": "Basse-Allaine", "CH6778": "Bure", "CH6783": "Courchavon", "CH6785": "Courtedoux",
                "CH6789": "Fahy", "CH6792": "Grandfontaine", "CH6809": "Haute-Ajoie"}
SEHA_EV = ("The syndicate's page: \"Créé en 1943, le Syndicat pour l'alimentation en eau des communes de la "
           "Haute-Ajoie compte à ce jour 7 communes membres … Basse-Allaine, Bure, Courchavon-Mormont, Courtedoux, "
           "Fahy, Grandfontaine et Haute-Ajoie\", and \"les puits filtrants de Courtemaîche, Buix ainsi que la source "
           "de la « Fontaine » produisent annuellement plus 700'000 m3 d'eau\": filter wells and one spring, "
           "i.e. groundwater for the whole syndicate.")

SEV_MEMBERS = {"CH6781": "Coeuve", "CH6806": "Vendlincourt", "CH6787": "Damphreux", "CH6793": "Lugnez",
               "CH6775": "Bonfol", "CH6773": "Beurnevésin"}
SEV_EV = ("The syndicate's statutes: \"Sous la désignation de « Syndicat des Eaux de la Vendline» (ci-après SEV), "
          "s'unissent les communes de Basse-Vendline, Coeuve, Damphreux-Lugnez et Vendlincourt\", with the purpose "
          "\"l'alimentation en eau potable des communes membres\". They name the supplier but not its intakes.")

SEVT_EV = ("The minutes of the Val Terbi general council: the Syndicat des eaux du Val Terbi (SEVT) \"a été créée en "
           "2011 … pour les localités de Corban, Courchapoix, Mervelier, Montsevelier et Vicques\" and manages their "
           "public drinking-water networks. It names the supplier but not its intakes.")

NOT_SEARCHED = "not searched (time box)"

ROWS = [
    # ---------------- direct statements ----------------
    dict(lau_id="CH6711", status="found", cat="Groundwater", conf="high", year="2025",
         evidence="The town's own supply page gives the 2025 mix by intake: \"Source de la Doux\" 24%, \"Sources de "
                  "Develier (Develier et la Tuf)\" 46%, \"Nappe phréatique des Rondez (2 puits env. 15 m de "
                  "profondeur)\" 22%, \"3 puits à la Communance (environ 400 m de profondeur)\" 7% and \"Interconnexion "
                  "avec Moutier (via A16)\" 1%. Every intake is a spring or a well, so about 99% of the water is "
                  "groundwater.",
         name="Services industriels de Delémont (SID) — L'eau potable de Delémont",
         url="https://sid.delemont.ch/sid/Particuliers/Eau/L-eau-potable-de-Delemont.html",
         notes="Shares as published for 2025 (the page also prints 2024: 23/46/25/5/1). The Moutier link is the "
               "reserve interconnection."),
    dict(lau_id="CH0700", status="found", cat="Groundwater", conf="high", year="undated",
         evidence="The utility's \"Provenance et traitement\" table lists \"Source de la Foule\" 15'000 l/min, "
                  "\"Source du Tunnel\" 1'800 l/min, \"Puits profond\" 3'000 l/min and the reserve \"Eau de secours via "
                  "Tunnel de Graitery\" 2'000 l/min: springs and a deep well, i.e. groundwater for the whole supply.",
         name="Services industriels de Moutier (SIM) — L'eau potable de Moutier",
         url="https://sim.moutier.ch/sim/Particuliers/Eau/L-eau-potable-de-Moutier.html",
         notes="Moutier moved from Bern to the canton of Jura on 1 January 2026; the LAU 2021 unit still carries the "
               "Bernese id CH0700. The same page says Moutier supplies Belprahon and Rebeuvelier (BE) and gives "
               "emergency water to Choindez, Roches, Perrefitte, Eschert and Delémont."),
    dict(lau_id="CH6729", status="found", cat="Groundwater", conf="high", year="2026",
         cur=("Groundwater", "original"),
         evidence="The commune's 2026 consumer sheet gives the origin per village: Bassecourt and Courfaivre \"Puits "
                  "des Grands Champs et source des Corbets à Undervelier\"; Glovelier \"En moyenne environ 15% depuis le "
                  "réseau SIDP, 5% des Grands Champs et Corbets et 80% des captages des Tuilières à Glovelier\"; Sceut "
                  "\"SEF via St-Brais source du Cormoret\"; Soulce \"Captage de Basolaine\"; Undervelier \"Sources de la "
                  "Metteneux et des Corbets\". Every intake is a well or a spring.",
         name="Commune de Haute-Sorne — Propriétés de l'eau de consommation 2026",
         url="https://www.haute-sorne.ch/Htdocs/Files/v/15070.pdf/Proprietes_eau_consommation_2026_HS.pdf",
         notes="current_category/current_value_type repeat the existing data/places_ch_communes.csv row, which "
               "credits the Solothurn supplier \"Zweckverband Wasserversorgung Untergäu\" — a placement error (that "
               "supply area's point falls inside the Jura polygon). This row rests on the commune's own sheet."),
    dict(lau_id="CH6800", status="found", cat="Groundwater", conf="medium", year="2009",
         evidence="The cantonal protection-zone regulation for the town's intakes is issued for the \"captages "
                  "communaux de Porrentruy (source du Betteraz et puits du Pont d'Able)\": a karst spring and a well "
                  "field. The engineer's project sheet for the town's treatment plant describes it as treating \"l'eau "
                  "de la source karstique du Betteraz et des puits du Pont d'Able\" for 7,000 inhabitants.",
         name="Canton du Jura / Office de l'environnement — Zones de protection Betteraz et puits du Pont d'Able "
              "(Porrentruy)",
         url="https://geo.jura.ch/doc/ENV/Protection_eaux/Betteraz_et_puits_du_Pont_d_Able-Porrentruy.pdf",
         notes="The regulation dates from 2009: it proves the intakes (spring + wells, both groundwater), not today's "
               "shares. A second spring, l'Ante, also feeds the town (RFJ, 17.11.2015: 50% of the supply in 2014, 11% "
               "in 2015). The SidP's Champs-Fallats well also feeds the district network."),
    dict(lau_id="CH6708", status="needs check", year="undated",
         evidence="The cantonal water page states \"De la même manière, la commune de Courrendlin est reliée au réseau "
                  "d'eau de Moutier\" (the commune is connected to Moutier's network). Courrendlin's own water page "
                  "publishes only laboratory reports, with no intake and no share.",
         name=CANTON, url=CANTON_URL,
         notes="A connection is not a majority supply: the share Moutier delivers is not published, so the category "
               "cannot be set. Moutier's own page lists the communes it supplies and Courrendlin is not among them."),
    dict(lau_id="CH6709", status="found", cat="Groundwater", conf="high", year="undated",
         evidence="The commune's water page: \"Zones de source : Bambois / Solvat / Dos-les-Fosses (puits de "
                  "pompage)\" — two spring zones and a pumping well, i.e. groundwater.",
         name="Commune de Courroux — Eaux",
         url="https://courroux.ch/fr/Administration/Services-Techniques/Eaux/Eaux.html",
         notes="The same page gives the network hardness as 27-31 °fH."),
    dict(lau_id="CH6730", status="found", cat="Groundwater", conf="medium", year="2023",
         cur=("Groundwater", "original"),
         evidence="The communal newsletter: \"Dans notre Commune, l'alimentation en eau potable est assurée par le "
                  "réseau du Syndicat des eaux du Val Terbi (pour Vicques, Corban et Montsevelier) et par le réseau de "
                  "Vermes. Notre eau provient essentiellement du captage de sources\" (the water comes essentially from "
                  "spring catchments) — a majority statement for springs.",
         name="Commune de Val Terbi — Val Terbi Info, juillet 2023",
         url="https://www.val-terbi.ch/Htdocs/Files/v/10075.pdf/Val-Terbi-info-juillet-2023.pdf?download=1",
         notes="current_category/current_value_type repeat the existing places_ch_communes.csv row, which credits "
               "\"Commune de Crans-Montana\" (VS) — a placement error. \"Essentiellement\" = mainly (majority). Vermes "
               "still runs its own network."),
    dict(lau_id="CH6710", status="found", cat="Groundwater", conf="high", year="undated",
         evidence="The commune's water page: \"Les sources sont les suivantes : Puits des Petites Aingles. Sources de "
                  "Noire Fontaines, Sous le Chenal, Bambois et Chaufour\", and \"En complément, nous sommes "
                  "approvisionnés par l'eau de Courfaivre\" (Haute-Sorne, also wells and springs).",
         name="Commune de Courtételle — Service des eaux",
         url="https://www.courtetelle.ch/fr/Administration/Eau/Service-des-eaux.html",
         notes="The Petites Aingles well is used as little as possible because of a perchloroethene trace "
               "(Haute-Sorne/Courtételle message 156, 2020); the other intakes are springs."),
    dict(lau_id="CH6784", status="found", cat="Groundwater", conf="high", year="undated",
         evidence="The commune's water page: \"L'eau potable provient des sources du Mennelet, des nappes de "
                  "Champs-Fallat livrée par le réseau A16 et des sources du Betteraz et de l'Ante livrée par la commune "
                  "de Porrentruy\" — two spring groups plus a water table, all groundwater.",
         name="Commune de Courgenay — Eaux",
         url="https://www.courgenay.ch/eaux",
         notes="courgenay.ch does not answer this machine; the page was read through the r.jina.ai text proxy on "
               "2026-12-10 and quotes the commune's own wording."),
    dict(lau_id="CH6790", status="found", cat="Groundwater", conf="low", year="2024",
         evidence="The syndicate has no works other than the well: \"L'approvisionnement du réseau en eau potable se "
                  "fait par le puits de Champs-Fallats situé à Saint-Ursanne\", acting \"en qualité de distributeur "
                  "d'eau aux communes\"; among its monthly sampling points is the \"Fontenais : chambre de livraison\", "
                  "the chamber where it hands water to the commune.",
         name=SIPD, url=SIPD_URL,
         notes="utility-level: the SidP's only production is the Champs-Fallats well (groundwater). The commune's own "
               "intakes and the share it buys are not published."),
    dict(lau_id="CH6712", status="found", cat="Groundwater", conf="high", year="undated",
         evidence="The commune's utility page, \"Provenance et traitement\": \"Source de la Tuf\" and \"Source de la "
                  "Combatte\", and \"L'eau de Develier provient des sources de La Combatte et de La Tuf. Elles sont "
                  "captées et arrivent à la station de partage et de pompage à Develier-Dessus.\"",
         name="Commune de Develier — Services industriels (SED), L'eau potable de Develier",
         url="https://sed.develier.ch/sed/Professionnels/Eau/L-eau-potable-de-Develier.html",
         notes="The same two springs also supply Delémont (46% of its water); Develier's Sommet and Claude-Chappuis "
               "sector is fed by Bourrignon's network."),
    # ---------------- SEHA (7) ----------------
    *[dict(lau_id=k, status="found", cat="Groundwater", conf="low", year="undated", evidence=SEHA_EV,
           name=SEHA, url=SEHA_URL,
           notes="utility-level: the syndicate produces the water and the member commune distributes it. The "
                 + ("syndicate calls the commune \"Courchavon-Mormont\"." if k == "CH6783"
                    else "commune's own intakes and the share it buys are not published."))
      for k in SEHA_MEMBERS],
    # ---------------- SEF (13) ----------------
    *[dict(lau_id=k, status="found", cat="Groundwater", conf="low", year="undated",
           evidence=(SEF_EV[None] if plant is None else SEF_EV_PLANT.format(plant=plant, roman=roman, what=what)),
           name=SEF, url=SEF_URL,
           notes="utility-level: the SEF delivers to the commune's reservoir"
                 + (", which also has its own resource (marked * on the SEF page)." if star
                    else "; the commune's own intakes and the share it buys are not published."))
      for k, (nm, roman, what, star) in SEF_PLANTS.items()
      for plant in [roman]],
    # ---------------- SEV (6) ----------------
    *[dict(lau_id=k, status="needs check", year="2025", evidence=SEV_EV, name=SEV, url=SEV_URL,
           notes=("The LAU 2021 unit was merged into the commune of "
                  + ("Basse-Vendline (Beurnevésin + Bonfol, 2024)" if k in ("CH6775", "CH6773")
                     else "Damphreux-Lugnez (2023)") +
                  " which is a SEV member; the syndicate's intakes are not published on the pages opened here.")
           if k in ("CH6775", "CH6773", "CH6787", "CH6793") else
           "The syndicate is named as supplier but not its intakes, so the category cannot be set.")
      for k in SEV_MEMBERS],
    # ---------------- SEVT (2) ----------------
    *[dict(lau_id=k, status="needs check", year="2023", evidence=SEVT_EV, name=SEVT, url=SEVT_URL,
           notes="Member of the SEVT, whose intakes are not published on the pages opened here.")
      for k in ("CH6706", "CH6715")],
]

NO_SOURCE = {
    "CH6771": "The commune's water page (alle.ch) renders its content client-side and showed no origin text when "
              "opened; not searched further (time box).",
    "CH6808": "closdudoubs.ch returned no page to this machine on 2026-12-10; " + NOT_SEARCHED + ".",
    "CH6774": "Boncourt's \"qualité de l'eau\" page opened but is client-rendered and showed no origin text; "
              + NOT_SEARCHED + ".",
    "CH6810": "The commune's water page only lists an analysis sheet \"Source des Nods\" (12.10.2022), a scanned PDF "
              "with no share; " + NOT_SEARCHED + ".",
    "CH6782": "cornol.ch offered no water page to this machine; " + NOT_SEARCHED + ".",
    "CH6702": "Boécourt publishes \"Fiche info qualité de l'eau potable en 2024\", but the PDF is an image without a "
              "text layer and could not be read here; " + NOT_SEARCHED + ".",
    "CH6721": "rossemaison.ch has no water page; " + NOT_SEARCHED + ".",
    "CH6759": "Soubey is not a SEF member (the syndicate's list does not include it); " + NOT_SEARCHED + ".",
    "CH6713": NOT_SEARCHED + ".",
    "CH6716": NOT_SEARCHED + ".",
    "CH6704": NOT_SEARCHED + ".",
    "CH6718": NOT_SEARCHED + ".",
    "CH6724": NOT_SEARCHED + ".",
    "CH6719": NOT_SEARCHED + ".",
    "CH6703": "Existing data/places_ch_communes.csv value (Groundwater, 2025) comes from the supplier page of "
              "Wasserversorgung Liesberg (BL), whose supply-area point falls inside the Jura polygon: a placement "
              "error, not re-used. " + NOT_SEARCHED + ".",
}


def main():
    m = pd.read_csv(HERE / "municipalities.csv", dtype={"LAU_ID": str})
    rows = []
    for r in ROWS:
        rows.append(r)
    got = {r["lau_id"] for r in rows} | set(NO_SOURCE)
    missing = set(m["LAU_ID"]) - got
    extra = got - set(m["LAU_ID"])
    assert not missing, f"no row for {sorted(missing)}"
    assert not extra, f"row for unknown unit {sorted(extra)}"

    by_id = {r["lau_id"]: r for r in rows}
    out = []
    for _, u in m.iterrows():
        r = by_id.get(u["LAU_ID"], {})
        cur = r.get("cur", ("", ""))
        out.append({
            "country": "CH", "lau_id": u["LAU_ID"], "municipality": u["LAU_NAME"],
            "population": int(u["POP_2021"]),
            "current_category": cur[0], "current_value_type": cur[1],
            "found_category": r.get("cat", ""), "confidence": r.get("conf", ""),
            "evidence": r.get("evidence", ""), "source_name": r.get("name", ""),
            "source_url": r.get("url", ""), "year": r.get("year", ""),
            "status": r.get("status", "no source found"),
            "notes": r.get("notes", NO_SOURCE.get(u["LAU_ID"], "")),
            "water_body": "", "water_body_lat": "", "water_body_lon": "",
        })
    d = pd.DataFrame(out, columns=COLS).sort_values(["status", "population"], ascending=[True, False])
    d.to_csv(OUT, index=False)
    print(f"wrote {OUT} ({len(d)} rows)")
    print(d["status"].value_counts().to_string())
    found = d[d["status"] == "found"]
    print(f"found population: {found['population'].sum():,} of {d['population'].sum():,} "
          f"({100 * found['population'].sum() / d['population'].sum():.1f}%)")
    print(found["found_category"].value_counts().to_string())
    print(found["confidence"].value_counts().to_string())


if __name__ == "__main__":
    main()
