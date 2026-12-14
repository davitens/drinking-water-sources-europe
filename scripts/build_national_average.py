"""Countries and regions with no per-municipality source: a NATIONAL or REGIONAL AVERAGE from the published source split.

    python scripts/build_national_average.py

Each entry is one published figure for the whole country (or for Flanders or Wallonia). Every municipality of that scope
takes the entry's category. Rows are marked value_type = "average" and say so in averaging, so that the map and the
coverage table can show them apart from original values. Originals always win (build_map.py ranks average tables last).

Springs and wells count as groundwater, infiltrated river water as surface water, desalinated seawater as desalinated
seawater. A figure that gives no percentage (a qualitative statement) is marked as such in its averaging text.

Output: data/places_national_average_communes.csv
"""
from pathlib import Path

import geopandas as gpd
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
LAU = ROOT / "data" / "raw" / "gisco_lau" / "LAU_RG_01M_2021_4326.shp"

# NIS municipality codes (Belgium) by region: first two digits, or first digit for the Walloon provinces
FLANDERS = {"11", "12", "13", "23", "24", "31", "32", "33", "34", "35", "36", "37", "38", "41", "42", "43", "44", "45",
            "46", "47", "71", "72", "73"}

# country, scope (None = whole country, or "Flanders", "Wallonia"), category, evidence, year, basis, source_url, what
ENTRIES = [
    ("AT", None, "Groundwater",
     "National average: groundwater about 55%, springs about 45% (springs count as groundwater), surface water under 1%",
     None, "BMLUK Wasser in Österreich, Zahlen: Grundwasser", "https://www.bmluk.gv.at/themen/wasser/wasser-oesterreich/zahlen/grundwasser.html",
     "public drinking-water supply"),
    ("HU", None, "Groundwater",
     "National average: about 95% of public drinking water from groundwater (European Commission); an OECD report citing "
     "OVF 2022 gives about 40% for public supply, so the figure is uncertain",
     None, "European Commission Water Wise EU, Hungary", "https://environment.ec.europa.eu/topics/water/water-wise-eu/hungary_en",
     "public drinking-water supply"),
    ("SK", None, "Groundwater",
     "National average, 2022: 83% of drinking-water abstraction from groundwater, 17% from surface water (SHMU)",
     2022, "SHMU indicator, drinking water abstraction by source", "https://enviroportal.sk/indicator/detail?id=5713",
     "drinking-water abstraction"),
    ("SI", None, "Groundwater",
     "National average, 2020: 97.6% of water pumped for public supply from groundwater (World Water Day 2022 publication); "
     "NIJZ 2024: 63% of the population on groundwater without surface influence",
     2020, "World Water Day 2022 publication, Slovenia (copy on lendava.si)",
     "https://www.lendava.si/Files/TextContent/76/1647944408893_sl-svetovni-dan-voda-2022.pdf", "public water supply"),
    ("HR", None, "Groundwater",
     "National average, 2025: groundwater is used in 82% of the 265 public supply zones, surface water in 13%, surface and "
     "groundwater mixed in 3%, brackish water in 2% (HZJZ, by number of zones, not population; Figure 2); per-county or "
     "per-zone source types are not given",
     2025, "HZJZ (Croatian Institute of Public Health), report on water for human consumption in Croatia for 2025 (copy on zzjzlsz.hr)",
     "https://zzjzlsz.hr/wp-content/uploads/2026/08/IZVJESTAJ_Voda-za-ljudsku-potrosnju_2025-web-2.pdf", "public supply zones"),
    ("BG", None, "Groundwater",
     "National average, 2024: of fresh water abstracted for public water supply, 447.2 million m³ groundwater (54%) and "
     "386.1 million m³ surface water (46%) (NSI table 9.1.1); the older ICPDR 2014 figure of 71% surface water is replaced",
     2024, "NSI, water abstraction time series 9.1.1, public water supply",
     "https://www.nsi.bg/sites/default/files/files/data/timeseries/Ecology_9.1_en.xlsx", "fresh water abstracted for public supply"),
    ("RO", None, "Surface water",
     "National average, 2025: of water abstracted for the population, 681 million m³ from surface sources (53%) and "
     "616 million m³ from groundwater (47%) (INS TEMPO table TGD0611, data from ANAR); replaces the older Danube Water "
     "Programme figure of 62% surface water (ANAR 2012)",
     2025, "INS TEMPO Online, TGD0611: water abstracted by economic activity and source (sector Populatie)",
     "http://statistici.insse.ro:8077/tempo-online/#/pages/tables/insse-table?matCode=TGD0611", "water abstracted for the population"),
    ("PT", None, "Surface water",
     "National average, 2020: 69.4% of water abstracted from surface water, 30.6% from groundwater (APA, as quoted by "
     "Caixa Geral de Depósitos; secondary source)",
     2020, "APA 2020 figure, quoted on the CGD sustainability page",
     "https://www.cgd.pt/Site/Saldo-Positivo/Sustentabilidade/Pages/qualidade-da-agua.aspx", "water abstracted"),
    ("GR", None, "Groundwater",
     "National statement, qualitative: groundwater is the dominant source of drinking water; no percentage given; "
     "desalination about 2%",
     None, "OECD financing water supply country fact sheet, Greece",
     "https://t4.oecd.org/environment/resources/financing-water-supply-sanitation-and-flood-protection-country-fact-sheet-greece.pdf",
     "drinking-water supply"),
    ("BE", "Flanders", "Surface water",
     "Flanders average, 2023: 52.6% of drinking water from surface water, 47.4% from groundwater (Flemish Environment "
     "Agency, as reported by Belga)",
     2023, "Flemish Environment Agency 2023, reported by Belga", "https://www.belganewsagency.eu/drinking-water-consumption-in-flanders-reaches-20-year-low",
     "drinking-water production in Flanders"),
    ("BE", "Wallonia", "Groundwater",
     "Wallonia average: about 75% of the water taken and distributed in Wallonia is groundwater (Walloon government "
     "portal, undated)",
     None, "Walloon government portal, drinking water control",
     "https://wallonie.be/fr/demarches/sinformer-sur-le-controle-des-eaux-potables", "water taken and distributed in Wallonia"),
    ("CZ", None, "Surface water",
     "National average, 2019: 49% groundwater; about 5% managed infiltration of surface water (counted as surface water); "
     "the rest direct surface water, so 51% surface water (borderline)",
     2019, "Czech Statistical Office 2019, quoted in a Zenodo paper", "https://zenodo.org/records/7315226/files/OE_article_82125.pdf",
     "drinking-water production"),
    ("SE", None, "Mixed",
     "National average, 2022 by connected population: 50% surface water, 30% groundwater, 20% artificially infiltrated water "
     "(its origin is not stated, so no kind is above 50%)",
     2022, "Svenskt Vatten VASS waterworks report 2022", "https://svensktvatten.se/globalassets/dokument/organisation--styrning/va-statistik/resultatrapport-vass-vattenverk2022.pdf",
     "connected population"),
    ("LU", None, "Mixed",
     "National average: about 50% from the Haute-Sûre lake (surface water), about 50% from groundwater (2015 national water "
     "quality report)",
     2015, "Luxembourg national drinking-water quality report 2015",
     "https://eau.gouvernement.lu/dam-assets/publications/rapport-sur-la-qualit%C3%A9-de-l%27eau-potable/DIV-FinalRappIntern2015-CKR-180223-0-1.pdf",
     "drinking-water supply"),
    ("LT", None, "Groundwater",
     "National statement, qualitative: drinking water relies on groundwater; about 13% comes from unapproved wells (European "
     "Commission); no percentage for public supply",
     None, "European Commission Water Wise EU, Lithuania", "https://environment.ec.europa.eu/topics/water/water-wise-eu/lithuania_en",
     "drinking-water supply"),
    ("LV", None, "Groundwater",
     "National average, 2020, by volume: 60% of drinking water from groundwater, 19% from surface water (the Rīga HPP "
     "reservoir on the Daugava), 21% artificially recharged groundwater (Baltezers-Zaķumuiža, recharged from Mazais "
     "Baltezers, counted as surface water); both non-groundwater sources serve Riga",
     2020, "Veselības inspekcija (Health Inspectorate), report on drinking-water quality and supervision in 2020, section 1",
     "https://vi.gov.lv/lv/media/5262/download", "drinking water supplied, by volume"),
    ("EE", None, "Groundwater",
     "National statement, qualitative: groundwater is the main source of drinking water (Ministry of Climate); no percentage "
     "given",
     None, "Ministry of Climate, Estonia, water", "https://www.kliimaministeerium.ee/en/water-forest-resources/water",
     "drinking-water supply"),
    ("IS", None, "Groundwater",
     "National average: about 96% of drinking water from groundwater (Iceland, government and Náttúrufræðistofnun sources)",
     None, "Náttúrufræðistofnun Íslands, water", "https://en.ni.is/jord/vatn", "drinking-water supply"),
    ("RS", None, "Groundwater",
     "National average: groundwater 73% and surface water 27% of raw water for drinking-water supply (Danubis country note); "
     "ICPDR 2020: about 70% of the population on groundwater",
     None, "Danubis country note, Serbia, and ICPDR fact sheet 2020", "https://sos.danubis.org/eng/country-notes/serbia/",
     "raw water for drinking-water supply"),
    ("MK", None, "Groundwater",
     "National average, 2025: of water abstracted by public water-supply systems (296.1 million m³), springs 174.0 and "
     "groundwater 64.5 million m³ (81%), reservoirs 34.1, watercourses 20.2 and lakes 3.2 million m³ (19%) (State "
     "Statistical Office, MakStat table 630)",
     2025, "State Statistical Office of North Macedonia, MakStat: Public water supply system by water sources",
     "https://makstat.stat.gov.mk/PXWeb/pxweb/en/MakStat/MakStat__ZivotnaSredina__Voda/630_ZivSred_Mk_JavVod_ml.px/",
     "water abstracted by public water-supply systems"),
    ("FI", None, "Groundwater",
     "National average: about 65% of water supplied by utilities from groundwater, including artificially recharged groundwater "
     "(Finnish Water Utilities Association)",
     2019, "Finnish Water Utilities Association, where tap water comes from", "https://www.vesi.fi/en/water-topics/where-does-tap-water-come-from/",
     "water supplied by utilities"),
    ("CY", None, "Desalinated seawater",
     "National average, 2026: desalination covers about 80% of drinking-water needs (70% in 2024 and 2025)",
     2026, "Water Development Department, as reported by CNA", "https://www.cna.org.cy/en/article/9955602/desalinated-water-covers-approximately-80-of-cyprus-total-water-needs-wdd-tells-cna",
     "drinking-water needs"),
    ("ES", None, "Surface water",
     "National average, 2022: 66.4% of water taken by public suppliers from surface water, 24.3% from groundwater, 9.3% "
     "other (desalinated or brackish); regional split not found, so one national figure for all municipalities",
     2022, "INE, Encuesta sobre el Suministro y Saneamiento del Agua 2022", "https://ine.es/dyngs/Prensa/ESSA2022.htm",
     "water taken by public suppliers"),
    ("CH", None, "Groundwater",
     "National average: about 80% of drinking-water need from groundwater including spring water, about 20% from lake water "
     "(BAFU; split 40% spring, 42% groundwater, 18% lake per Beobachter)",
     None, "BAFU (Federal Office for the Environment), drinking water", "https://www.bafu.admin.ch/de/fakten-zum-schutz-des-grund-und-trinkwassers",
     "drinking-water need"),
    ("MT", None, "Desalinated seawater",
     "National average, 2025: 70% of drinking-water production from reverse osmosis, 30% from groundwater (Water Services "
     "Corporation)",
     2025, "Water Services Corporation figures, reported by The Malta Independent",
     "https://www.independent.com.mt/articles/2025-04-17/local-news/PV-panels-at-Cirkewwa-Pembroke-RO-plants-to-provide-power-for-415-households-6736269470",
     "drinking-water production"),
]


def scope_of(cc, lau_id, scope):
    if scope is None:
        return True
    if cc != "BE":
        return False
    if scope == "Flanders":
        return lau_id[:2] in FLANDERS
    return lau_id[:2] == "25" or lau_id[0] in "5689"  # Walloon Brabant, Hainaut, Liège, Luxembourg, Namur


def main():
    lau = gpd.read_file(LAU, ignore_geometry=True)[["CNTR_CODE", "LAU_ID", "LAU_NAME"]]
    rows = []
    for cc, scope, cat, ev, year, basis, url, what in ENTRIES:
        code = "EL" if cc == "GR" else cc
        units = lau[lau["CNTR_CODE"] == code]
        units = units[[scope_of(cc, i, scope) for i in units["LAU_ID"]]]
        where = scope or "whole country"
        for _, c in units.iterrows():
            rows.append({
                "country": cc, "lau_id": c["LAU_ID"], "name": c["LAU_NAME"], "category": cat, "evidence": ev,
                "year": year, "basis": basis, "source_url": url, "value_type": "average",
                "averaging": (f"{'Regional' if scope else 'National'} average ({where}): the published split of {what} is "
                              f"given to every municipality of the {where}. Not measured for the municipality."),
            })
        print(f"{cc} {where}: {len(units)} municipalities -> {cat}")
    out = pd.DataFrame(rows)
    out.to_csv(ROOT / "data" / "places_national_average_communes.csv", index=False)
    print("rows:", len(out))


if __name__ == "__main__":
    main()
