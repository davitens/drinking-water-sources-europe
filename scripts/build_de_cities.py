"""Germany: the 80 large cities (Großstädte), from the Wikipedia list of their drinking-water supply.

    python scripts/build_de_cities.py

Source: "Liste der Trinkwasserversorgung deutscher Großstädte", oldid 266819220 (5 May 2026). Each row cites the city
utility's own page (kept in source_url, the list in basis). Category from the row's wording: with shares, the kind
above 50%; one kind only, that kind; several kinds without shares, "Mixed". Uferfiltrat = Bank filtration;
Talsperre/Ruhr/Bodensee/river intake = Surface water. Groundwater "angereichert" with Ruhr water counts as Mixed.
The whole municipality (Gemeinde) of the city is painted.
Output: data/places_de_communes.csv.
"""
import re
import unicodedata
from pathlib import Path

import geopandas as gpd
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
LAU = ROOT / "data" / "raw" / "gisco_lau" / "LAU_RG_01M_2021_4326.shp"
WIKI = ("https://de.wikipedia.org/w/index.php?title=Liste_der_Trinkwasserversorgung_deutscher_Gro%C3%9Fst%C3%A4dte"
        "&oldid=266819220")
G, S, B, M = "Groundwater", "Surface water", "Bank filtration", "Mixed"

# city: (category, wording in short, utility page cited by the list)
CITIES = {
    "Aachen": (S, "Oberflächenwasser 80 % (Talsperren), Grundwasser 20 %", "https://www.stawag.de/produkte/wasser/"),
    "Augsburg": (G, "Grundwasser", "https://www.sw-augsburg.de/wasser/swa-trinkwasser/#c1144"),
    "Bergisch Gladbach": (G, "Grundwasser (Wasserwerk Refrath)", "https://www.belkaw.de/trinkwasser-fuer-zuhause"),
    "Berlin": (G, "Grundwasser, teilweise angereichert", "https://www.bwb.de/de/berliner-wasser.php"),
    "Bielefeld": (G, "Grundwasser, vorrangig aus der Senne",
                  "https://bestellung.stadtwerke-bielefeld.de/privatkunden/energie-wasser/trinkwasser"),
    "Bochum": (M, "Grundwasser, mit Ruhrwasser angereichert", "https://www.stadtwerke-bochum.de/privatkunden/produkte/wasser"),
    "Bonn": (M, "Oberflächenwasser Wahnbachtalsperre; Grundwasser", "https://www.stadtwerke-bonn.de/fuer-zuhause/produkte/wasser/"),
    "Bottrop": (M, "Oberflächenwasser Ruhr; Grundwasser Dorsten-Holsterhausen", "https://www.rww.de/trinkwasser"),
    "Braunschweig": (S, "Oberflächenwasser Ecker- und Granetalsperre 97 %", "https://www.bs-energy.de/privatkunden/produkte/wasser"),
    "Bremen": (G, "Grundwasser", "https://www.swb.de/wasser"),
    "Bremerhaven": (G, "Grundwasser", "https://www.swb.de/wasser"),
    "Chemnitz": (S, "Oberflächenwasser aus Talsperren", "https://www.eins.de/privatkunden/wasser/"),
    "Darmstadt": (G, "Grundwasser aus dem Hessischen Ried",
                  "https://www.entega.ag/geschaeftsfelder/oeffentl-rechtl-betriebsfuehrung/trinkwasserversorgung/#c944"),
    "Dortmund": (B, "Uferfiltrat aus der Ruhr", "https://www.dew21.de/privatkunden/wasser/"),
    "Dresden": (M, "Oberflächenwasser Talsperren; Grundwasser + Uferfiltrat der Elbe",
                "https://www.drewag.de/wps/portal/drewag/cms/menu_main/privatkunden/produkte/wasser"),
    "Duisburg": (G, "Grundwasser (Wasserwerk Wittlaer)", "https://www.stadtwerke-duisburg.de/privatkunden/wasser/"),
    "Düsseldorf": (B, "Grundwasser 20 %, Uferfiltrat aus dem Rhein 80 %", "https://www.swd-ag.de/pk/strom-gas-wasser/wasser/"),
    "Erfurt": (M, "Mischwasser aus Grundwasser und Oberflächenwasser (Ohra-Talsperre)",
               "https://www.stadtwerke-erfurt.de/produktwelt/home/themenwelt/wasser"),
    "Erlangen": (G, "Grundwasser", "https://www.estw.de/de/Energie-Wasser/Wasser/"),
    "Essen": (B, "Uferfiltrat aus der Ruhr", "https://www.stadtwerke-essen.de/produkte/wasser"),
    "Frankfurt am Main": (G, "Grundwasser (Hessenwasser)", "https://www.mainova.de/de/tarife/mainova-aqua-classic"),
    "Freiburg im Breisgau": (G, "Grund- und Quellwasser",
                             "https://wasser.bnnetze.de/wasserversorgung-in/eigenversorgung/freiburg/"),
    "Fürth": (G, "Grundwasser", "https://www.infra-fuerth.de/privatkunden/produkte/trinkwasser"),
    "Gelsenkirchen": (G, "Grundwasser (Essen-Horst, Haltern)", "https://www.gelsenwasser.de/wasser/trinkwasserqualitaet/"),
    "Göttingen": (S, "Oberflächenwasser Sösetalsperre 80 %, Grundwasser 20 %",
                  "https://www.stadtwerke-goettingen.de/produkte/trinkwasser/"),
    "Gütersloh": (G, "Grundwasser", "https://www.stadtwerke-gt.de/privatkunden/mehr/weitere-produkte/trinkwasser/"),
    "Hagen": (M, "Uferfiltrat aus der Ruhr; Oberflächenwasser Hasper Talsperre",
              "https://www.mark-e.de/privatkunden/produkte/wasser/"),
    "Halle (Saale)": (S, "Oberflächenwasser aus der Rappbodetalsperre", "https://hws-halle.de/privatkunden/wasser/trinkwasser"),
    "Hamburg": (G, "Grundwasser, 16 Wasserwerke", "https://www.hamburgwasser.de/privatkunden/unser-wasser"),
    "Hamm": (B, "Uferfiltrat aus der Ruhr", "https://www.stadtwerke-hamm.de/privatkunden/energie/trinkwasser"),
    "Hannover": (M, "Grundwasser; Uferfiltrat aus der Leine",
                 "https://www.enercity.de/firmenkunden/key-accounts/produkte/wasser/index.html"),
    "Heidelberg": (G, "Quellwasser 5 %, Grundwasser", "https://www.swhd.de/wasser"),
    "Heilbronn": (S, "Oberflächenwasser Bodensee-Wasserversorgung 85 %, Grundwasser 15 %",
                  "https://www.stadtwerke-heilbronn.de/swh/wasserversorgung/"),
    "Herne": (M, "Grundwasser (Haltern); Witten, mit Uferfiltrat aus der Ruhr",
              "https://www.stadtwerke-herne.de/privatkunden/produkte/wasser/allgemeiner-tarif"),
    "Hildesheim": (S, "Oberflächenwasser Söse- und Granetalsperre", "https://www.evi-hildesheim.de/evi/Produkte-Angebote/Wasser/"),
    "Ingolstadt": (G, "Grundwasser", "https://www.in-kb.de/Wasser/Trinkwasser/"),
    "Jena": (M, "Grundwasser; Oberflächenwasser Ohratalsperre", "https://www.jenawasser.de/startseite/trinkwasser"),
    "Karlsruhe": (G, "Grundwasser", "https://www.stadtwerke-karlsruhe.de/de/pk/trinkwasser.php?navid=324079324079"),
    "Kassel": (G, "Grundwasser und Quellwasser", "https://www.kasselwasser.de/trinkwasser/unser-wasser"),
    "Kiel": (G, "Grundwasser", "https://www.stadtwerke-kiel.de/privatkunden/angebote-tarife/wasser"),
    "Koblenz": (G, "Grundwasser", "https://www.evm.de/privatkunden/loesungen-fuer-zu-hause/wasser/"),
    "Köln": (G, "Grundwasser aus der Kölner Bucht",
             "https://www.rheinenergie.com/de/privatkunden/waerme___wasser/trinkwasser/trinkwasser.html"),
    "Krefeld": (G, "Grundwasser", "https://www.swk.de/de-de/privatkunden/dienstleistungen/wasser"),
    "Leipzig": (M, "Grundwasser; Uferfiltrat aus der Elbe (Torgau Ost)", "https://www.l.de/wasserwerke"),
    "Leverkusen": (S, "Grundwasser 30 %; Oberflächenwasser Große Dhünntalsperre", "https://www.evl-gmbh.de/trinkwasser.aspx"),
    "Lübeck": (G, "Grundwasser", "https://www.swhl.de/trinkwasser-2-2-2/"),
    "Ludwigshafen am Rhein": (G, "Grundwasser", "https://www.twl.de/privatkunden/meine-energie/wasser/trinkwasser"),
    "Magdeburg": (G, "Grundwasser (Wasserwerk Colbitz)", "https://www.sw-magdeburg.de/wasser/trinkwasser"),
    "Mainz": (M, "Grundwasser und Uferfiltrat aus dem Rhein", "https://www.mainzer-netze.de/trinkwasser"),
    "Mannheim": (G, "Grundwasser", "https://www.mvv.de/de/energie/wasser"),
    "Moers": (G, "Grundwasser", "https://www.enni.de/energie-und-wasser/wasser/trinkwasser/"),
    "Mönchengladbach": (G, "Grundwasser", "https://www.new.de/wasser/trinkwasserversorgung"),
    "Mülheim an der Ruhr": (S, "Oberflächenwasser aus der Ruhr (Mülheimer Verfahren)", "https://www.rww.de/trinkwasser"),
    "München": (G, "Grundwasser (Mangfalltal 75 %, Loisachtal 20 %)", "https://www.swm.de/wasser/trinkwassergewinnung"),
    "Münster": (G, "Grundwasser", "https://www.stadtwerke-muenster.de/privatkunden/trinkwasser.html"),
    "Neuss": (G, "Grundwasser", "https://www.stadtwerke-neuss.de/energie-wasser/wasser"),
    "Nürnberg": (G, "Grundwasser, 30 % Fremdbezug WfW", "https://www.n-ergie.de/n-ergie/unternehmen/trinkwasser/"),
    "Oberhausen": (M, "Grundwasser; Oberflächenwasser aus der Ruhr", "https://www.rww.de/trinkwasser"),
    "Offenbach am Main": (G, "Grundwasser", "https://www.zwo-wasser.de/index.php"),
    "Oldenburg (Oldenburg)": (G,  # the list writes "Oldenburg (Oldb)"
                               "Grundwasser", "https://www.ewe-netz.de/privatkunden/trinkwasser/oldenburg"),
    "Osnabrück": (G, "Grundwasser", "https://www.stadtwerke-osnabrueck.de/trinkwasser/wasserqualitaet"),
    "Paderborn": (M, "Grundwasser; Oberflächenwasser aus dem Aabachsee", "https://stadtwerke-pb.de/produkte/trinkwasser/"),
    "Pforzheim": (M, "Grundwasser; Oberflächenwasser Bodensee-Wasserversorgung",
                  "https://www.stadtwerke-pforzheim.de/privatkunden/produkte/trinkwasser/"),
    "Potsdam": (G, "Grundwasser", "https://www.swp-potsdam.de/de/wasser/trinkwasserqualit%C3%A4t/"),
    "Recklinghausen": (G, "Grundwasser (Wasserwerk Haltern)", "https://www.gelsenwasser.de/wasser/unser-wasser/"),
    "Regensburg": (G, "Grundwasser", "https://www.rewag.de/produkte-dienstleistungen/wasser/herkunft-qualitaet"),
    "Remscheid": (S, "Oberflächenwasser Große Dhünntalsperre", "https://www.ewr-remscheid.de/wasser/trinkwasser/"),
    "Reutlingen": (S, "Oberflächenwasser Bodensee-Wasserversorgung 66 %, Rest Grundwasser",
                   "https://www.fairenergie.de/inhalt/privatkunden/trinkwasser.html"),
    "Rostock": (S, "Oberflächenwasser aus der Warnow", "https://www.nordwasser.de/trinkwasser/versorgung/wasserwerk-rostock"),
    "Saarbrücken": (G, "Grundwasser", "https://www.saarbruecker-stadtwerke.de/wasser/"),
    "Salzgitter": (S, "Oberflächenwasser Granetalsperre", "https://www.wevg.com/produkte/wasser/"),
    "Siegen": (S, "Oberflächenwasser Obernautalsperre", "https://www.svb-siegen.de/trinkwasser"),
    "Solingen": (M, "Oberflächenwasser Talsperren; Grundwasser Baumberg",
                 "https://www.stadtwerke-solingen.de/privat-gewerbekunden/wasser/"),
    "Stuttgart": (M, "Oberflächenwasser Bodensee-Wasserversorgung; Grundwasser Donauried",
                  "https://www.netze-bw.de/unsernetz/trinkwasserstuttgart"),
    "Trier": (M, "Oberflächenwasser Riveristalsperre; Grundwasser Kylltal", "https://www.swt.de/trinkwasser"),
    "Ulm": (G, "Grundwasser", "https://www.swu.de/privatkunden/produkte-leistungen/trinkwasser/"),
    "Wiesbaden": (G, "Grundwasser", "https://www.wlw-wiesbaden.de/home"),
    "Wolfsburg": (G, "Grundwasser", "https://www.lsw-netz.de/wasser/"),
    "Wuppertal": (M, "Oberflächenwasser Talsperren; Uferfiltrat aus dem Rhein",
                  "https://www.wuppertal.de/microsite/wasserversorgung/wasserversorgung/index.php"),
    "Würzburg": (G, "Grundwasser", "https://www.wvv.de/trinkwasser/wuerzburg.html"),
}


def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z]", "", s)


def main():
    lau = gpd.read_file(LAU, ignore_geometry=True)
    de = lau[lau["CNTR_CODE"] == "DE"].copy()
    de["key"] = de["LAU_NAME"].str.split(",").str[0].map(norm)
    rows, missing = [], []
    for city, (cat, words, url) in CITIES.items():
        hit = de[de["key"] == norm(city)]
        if hit.empty:
            hit = de[de["key"] == norm(city.split(" (")[0])]
        if hit.empty:
            missing.append(city)
            continue
        h = hit.sort_values("POP_2021", ascending=False).iloc[0]
        # `words` follow the Wikipedia list's wording, which stays under its terms: not released
        rows.append({"country": "DE", "lau_id": h["LAU_ID"], "name": h["LAU_NAME"], "category": cat,
                     "evidence": "", "year": 2026, "basis": f"Wikipedia list of German Großstädte' supply ({WIKI})",
                     "source_url": url, "value_type": "original", "averaging": ""})
    out = pd.DataFrame(rows)
    out.to_csv(ROOT / "data" / "places_de_communes.csv", index=False)
    print("cities:", len(CITIES), "| matched:", len(out), "| missing:", missing)
    print(out["category"].value_counts().to_string())


if __name__ == "__main__":
    main()
