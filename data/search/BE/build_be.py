"""Build data/search/BE.csv — main drinking-water source per Belgian municipality (LAU 2021).

Inputs (in this folder):
  municipalities.csv         LAU 2021 list (GISCO) with region/province
  vmm_leveringsgebieden.csv  VMM "Kwaliteit drinkwater per leveringsgebied" 2024 - tab 'Leveringsgebieden'
                             (Gemeente -> Leveringsgebied -> Drinkwaterbedrijf -> statistical sectors)
                             https://vmm.vlaanderen.be/feiten-cijfers/water/drinkwater/kwaliteit-drinkwater-per-leveringsgebied
  wall_zde.csv               per-commune population-weighted class of the Walloon distribution zones (ZDE)
  wall_zde_dominant.csv      dominant ZDE per commune (name, distributor, sources, report URL)
  pub_gw.csv                 active public-supply groundwater captures per Walloon commune (SPW CAPTAGES)
Raw-water volumes per bevoorradingsgebied are transcribed in SUPPLY below (VMM Strategisch Plan 2026-2032, tabel 1).

Output: data/search/BE.csv (581 rows).
"""
from pathlib import Path

import re

import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SEARCH = HERE.parent

STRAT = "https://vmm.vlaanderen.be/publicaties/strategisch-plan-waterbevoorrading-openbare-drinkwatervoorziening-2026-2032"
BALANS = "https://vmm.vlaanderen.be/publicaties/drinkwaterbalans-voor-vlaanderen-2024"

# VMM Strategisch Plan Waterbevoorrading 2026-2032, tabel 1: WPC volume 2024 per bevoorradingsgebied and source
SUPPLY = {
    "AGSO Knokke-Heist": dict(gw=559162, sw=0, text="AGSO Knokke-Heist won 559,162 m3 in 2024, all from groundwater (1 water production centre), but the company states that it 'slechts 27% van haar geleverd drinkwater zelf produceert en de rest van Farys aankoopt'"),
    "Aquaduin": dict(gw=3904532, sw=0, text="Aquaduin produced 3.9 million m3 in 2024 from 'Grondwater; Indirect hergebruik' (2 water production centres in the coastal dunes, the reused water being infiltrated at Torreele)"),
    "De Watergroep West": dict(gw=10283192, sw=25359256, text="De Watergroep West (bevoorradingsgebied) produced 35.6 million m3 in 2024: 25.4 million m3 surface water (71%) and 10.3 million m3 groundwater (29%)"),
    "De Watergroep Mid-West": dict(gw=5253225, sw=10185176, text="De Watergroep Mid-West produced 15.4 million m3 in 2024: 10.2 million m3 surface water (66%) and 5.3 million m3 groundwater (34%)"),
    "De Watergroep Mid-Oost": dict(gw=25543258, sw=0, text="De Watergroep Mid-Oost produced 25.5 million m3 in 2024, all from groundwater (23 water production centres)"),
    "De Watergroep Oost": dict(gw=47278155, sw=0, text="De Watergroep Oost produced 47.3 million m3 in 2024, all from groundwater (21 water production centres)"),
    "Farys": dict(gw=813160, sw=4243376, text="Farys produced 5.1 million m3 itself in 2024 (84% surface water, from the Ostend canal plant, and 16% groundwater); the VMM writes that 'Farys koopt het merendeel (89%) van hun geleverd drinkwater aan van andere drinkwaterbedrijven', of which 57.5% from Water-link (surface water only), 28.0% from Vivaqua and 5.2% from De Watergroep"),
    "Pidpa": dict(gw=58287126, sw=0, text="Pidpa won 58.3 million m3 in 2024, all from groundwater, and the VMM notes 'Pidpa gebruikt uitsluitend grondwater voor de productie van drinkwater' (23 wellfields, about 250 wells)"),
    "Water-link": dict(gw=0, sw=148301707, text="Water-link won 148.3 million m3 in 2024, all from surface water ('Oppervlaktewater', Albert canal and Nete canal, fed by the Meuse)"),
}
CAT = {"AGSO Knokke-Heist": "Mixed", "Aquaduin": "Groundwater", "De Watergroep West": "Surface water",
       "De Watergroep Mid-West": "Surface water", "De Watergroep Mid-Oost": "Groundwater",
       "De Watergroep Oost": "Groundwater", "Farys": "Surface water", "Pidpa": "Groundwater",
       "Water-link": "Surface water"}
CONF = {"AGSO Knokke-Heist": "low", "Aquaduin": "medium", "De Watergroep West": "low",
        "De Watergroep Mid-West": "low", "De Watergroep Mid-Oost": "medium",
        "De Watergroep Oost": "medium", "Farys": "low", "Pidpa": "medium", "Water-link": "medium"}
NOTE = {
    "AGSO Knokke-Heist": "Own production is groundwater but only 27% of the water delivered is own production; the rest is bought from Farys",
    "Aquaduin": "Company-level; the Torreele plant infiltrates treated waste water into the dunes (artificial recharge, a small share counted as surface water under the project rules)",
    "De Watergroep West": "Sub-area-level (West Flanders): 71% surface at sub-area level, but individual communes differ (e.g. Kortrijk south is groundwater from Kooigem)",
    "De Watergroep Mid-West": "Sub-area-level (Meetjesland, Waasland, Denderstreek-Pajottenland): 66% surface at sub-area level; individual communes can differ",
    "De Watergroep Mid-Oost": "Sub-area-level (Flemish Brabant); the sub-area is fed only by groundwater",
    "De Watergroep Oost": "Sub-area-level (Limburg); the sub-area is fed only by groundwater",
    "Farys": "Utility-level: Farys is mainly a distributor that buys 89% of its water; its own production is surface-water based and most purchases come from Water-link (surface)",
    "Pidpa": "Utility-level: Pidpa states it uses groundwater only (23 wellfields, ~250 wells)",
    "Water-link": "Utility-level: surface water from the Albert/Netekanaal; the company operates no groundwater production",
}


def flanders(mun, lg):
    """lg: list of (Drinkwaterbedrijf, Leveringsgebied) for this commune."""
    from collections import Counter
    key = Counter()
    for comp, area in lg:
        if comp == "De Watergroep":
            mpref = re.match(r"LG24_([A-Z]+)", str(area))
            pref = mpref.group(1) if mpref else ""
            key[{"MO": "De Watergroep Mid-Oost", "MW": "De Watergroep Mid-West",
                 "W": "De Watergroep West", "O": "De Watergroep Oost"}.get(pref, "De Watergroep West")] += 1
        else:
            key[comp] += 1
    area = key.most_common(1)[0][0]
    conf = CONF[area]
    if len(key) > 1:
        conf = "low"
    evidence = (f"VMM supply areas: {mun} is supplied through the {area} area. " + SUPPLY[area]["text"] + ".")
    notes = ("Utility/sub-area-level evidence, not a commune measurement. " + NOTE[area] + ". "
             "Commune-to-supply-area mapping: VMM 'Kwaliteit drinkwater per leveringsgebied' 2024, tab Leveringsgebieden "
             "(https://vmm.vlaanderen.be/feiten-cijfers/water/drinkwater/kwaliteit-drinkwater-per-leveringsgebied).")
    if len(key) > 1:
        notes += " The commune spans more than one supply area: " + ", ".join(f"{k} ({v} sectors)" for k, v in key.most_common()) + "."
    return CAT[area], conf, evidence, notes, STRAT, "2024"


# communes with a direct municipal/company statement that overrides the utility-level value
OVERRIDE = {
    "44021": dict(cat="Surface water", conf="medium", year="2024",
                  url="https://stad.gent/sites/default/files/media/documents/241001_DO_Hemelwater-%20en%20droogteplan%20stad%20Gent_v5.pdf",
                  ev=("City of Ghent water plan (2024), quoting Farys: of the water distributed in Ghent about 51% comes from Water-link, 31% from Vivaqua, "
                      "4% from De Watergroep, 2% from Evides and 12% from Farys's own production, so 'het Gentse drinkwater is dus voor het grootste deel "
                      "afkomstig uit het Maasbekken' (Meuse basin surface water)."),
                  note="Municipal statement: no single company dominates, but the sources are overwhelmingly surface water (Albert canal/Meuse, Vivaqua Meuse water)."),
    "34022": dict(cat="Mixed", conf="medium", url="https://www.kortrijk.be/drinkwater", year="undated",
                  ev=("City of Kortrijk: 'In het centrum en het noorden van de stad is dit voornamelijk het waterproductiecentrum De Gavers', "
                      "fed with surface water from the Scheldt and the Bossuit-Kortrijk canal; 'In het zuiden van de stad is dit voornamelijk het "
                      "waterproductiecentrum Kooigem', fed from deep groundwater at Spiere-Helkijn; in some zones both are mixed."),
                  note="Municipal statement: no single source type reaches 50% of the city; the north is surface water, the south groundwater."),
}


def norm(s):
    return re.sub(r"\s*\(.*\)$", "", str(s)).strip().lower()


def main():
    m = pd.read_csv(HERE / "municipalities.csv", dtype={"lau_id": str})
    # local (French) names for the Walloon communes; LAU 2021 gives the Dutch form for many of them
    fr = pd.read_csv(HERE / "wall_names.csv", dtype={"lau_id": str}).set_index("lau_id")["name"]
    m["municipality"] = [fr.get(i, n) for i, n in zip(m.lau_id, m.name_clean)]
    lgx = pd.read_csv(HERE / "vmm_leveringsgebieden.csv")
    lgmap = {}
    for r in lgx.itertuples(index=False):
        if pd.isna(r[0]):
            continue
        lgmap.setdefault(norm(r[0]), []).append((r[2], r[1]))

    wall = pd.read_csv(HERE / "wall_zde.csv", dtype={"LAU_ID": str}).set_index("LAU_ID")
    dom = pd.read_csv(HERE / "wall_zde_dominant.csv", dtype={"LAU_ID": str}).set_index("LAU_ID")
    gw = pd.read_csv(HERE / "pub_gw.csv", dtype={"LAU_ID": str}).groupby("LAU_ID").size()

    rows = []
    for r in m.itertuples(index=False):
        name = r.municipality
        cur_cat, cur_type = "", ""
        if r.region == "Flanders":
            cur_cat, cur_type = "Surface water", "average"
            cat, conf, ev, notes, url, year = flanders(name, lgmap[norm(name)])
            if r.lau_id in OVERRIDE:
                o = OVERRIDE[r.lau_id]
                cat, conf, ev, notes, url, year = o["cat"], o["conf"], o["ev"], o["note"], o["url"], o["year"]
        elif r.region == "Wallonia":
            cur_cat, cur_type = "Groundwater", "average"
            t = wall.loc[r.lau_id]
            d = dom.loc[r.lau_id]
            gsh, ssh, msh = t["Groundwater_sh"], t["Surface water_sh"], t["Mixed_sh"]
            cat = t["cat"]
            conf = "high" if max(gsh, ssh, msh) >= 0.95 else "medium"
            share = {"Groundwater": gsh, "Surface water": ssh, "Mixed": msh}[cat]
            srcs = d["sources"].split("; ") if isinstance(d["sources"], str) else []
            srcs = "; ".join(srcs[:3]) + (" ..." if len(srcs) > 3 else "")
            ev = (f"Walloon distribution zone {d['NOM_ZDE']} ({d['DISTRIBUTEUR']}) covers the largest share of {name}'s population "
                  f"and is fed by: {srcs}. {share*100:.0f}% of the commune's population is in zones of type '{cat.lower()}'.")
            notes = (f"Zone-level evidence (SPW/AQUAWAL zones de distribution, 2025 quality reports; layer "
                     f"https://geoportail.wallonie.be/catalogue/ee453149-a2d1-483c-814a-7ff73a7e4431.html). "
                     f"Shares: groundwater {gsh*100:.0f}%, surface water {ssh*100:.0f}%, mixed zones {msh*100:.0f}% of the commune's population. "
                     f"Distributor: {d['DISTRIBUTEUR']}.")
            n = int(gw.get(r.lau_id, 0))
            if n:
                notes += f" Cross-check: {n} active public-supply groundwater capture(s) in the commune (SPW CAPTAGES)."
                if cat == "Surface water":
                    notes += " The surface-water classification rests on the distribution-zone data (imported surface water), not on the local wells."
            else:
                notes += (" Cross-check: no active public-supply groundwater capture inside the commune (SPW CAPTAGES), "
                          "so the commune is supplied from production sites elsewhere.")
            url, year = d["url"], "2025"
        else:
            cat, conf = "Groundwater", "low"
            ev = ("Bruxelles Environnement / Vivaqua: the water distributed in the Brussels Region is about 80% groundwater and 20% surface water "
                  "(Vivaqua, 2025: 1,550,091 of 1,950,496 consumers on the groundwater zone, 392,196 on the surface-water zone, 8,209 mixed); "
                  "Bruxelles Environnement gives 70% groundwater / 30% surface for 2024. All 19 communes are supplied by Vivaqua.")
            notes = ("Utility-level (one operator for the whole Region); the per-commune membership of the three distribution zones is not published "
                     "as a table, so the regional 80/20 split is applied to all 19 communes.")
            url, year = "https://www.vivaqua.be/fr/qualite-de-leau/", "2025"
        rows.append(dict(country="BE", lau_id=r.lau_id, municipality=name, population=int(r.population),
                         current_category=cur_cat, current_value_type=cur_type, found_category=cat,
                         confidence=conf, evidence=ev, source_name=("Vlaamse Milieumaatschappij (VMM)" if r.region == "Flanders"
                                                                     else "SPW ARNE / AQUAWAL – zones de distribution (ZDE)" if r.region == "Wallonia"
                                                                     else "Vivaqua; Bruxelles Environnement"),
                         source_url=url, year=year, status="found", notes=notes))
    out = pd.DataFrame(rows)
    out.to_csv(SEARCH / "BE.csv", index=False, encoding="utf-8")
    print(len(out), out.status.value_counts().to_dict(), out.found_category.value_counts().to_dict(),
          out.confidence.value_counts().to_dict())


if __name__ == "__main__":
    main()
