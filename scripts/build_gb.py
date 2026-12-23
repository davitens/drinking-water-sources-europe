"""England (and the English-side Welsh zones), water resource zone by zone.

    python scripts/build_gb.py

Zones: Environment Agency Water Resource Zones (data.gov.uk, polygons supplied by the water companies). The zone is
the area within which all resources can be shared, so a zone's sources supply the whole zone. The zone's category
comes from its company's Water Resources Management Plan 2024 (WRMP24) or related company documents, recorded in
ZONES with the evidence and URL. Zones with no evidence yet stay blank (grey on the map).

Output: data/places_gb_zones.gpkg (zone polygons with category and URL; the statement wording is not released).
"""
from pathlib import Path

import geopandas as gpd
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
WRZ = ROOT / "data" / "raw" / "gb_wrz" / "Water_Resource_Zones.gpkg"
WRZ_URL = "https://ckan.publishing.service.gov.uk/dataset/water-resource-zones168"

TW = "https://www.thameswater.co.uk/media-library/piapsyzm/overview.pdf"
UU = ("https://corporate.unitedutilities.com/globalassets/z_corporate-site/about-us-pdfs/wrmp24-final/"
      "final-wrmp-2025-customer-summary.pdf")
YW = "https://www.yorkshirewater.com/media/d4hlq32q/yorkshire-water-final-wrmp24-non-technical-summary-public.pdf"
AW_FND = ("https://anglianwater.co.uk/siteassets/household/corporate/wrmp24/wrmp24--wrz-reports/"
          "wrmp24-wrz-summary-area-3-fenland-supporting-document.pdf")
AW_RTS = ("https://www.anglianwater.co.uk/siteassets/household/about-us/wrmp/march-2024-update/"
          "v2rdwrmp-wrz-summary-rts-supporting-document.pdf")
AW_EXS = ("https://prod-swd.anglianwater.co.uk/siteassets/household/about-us/wrmp/march-2024-update/"
          "v2rdwrmp-wrz-summary-exs-supporting-document.pdf")
AW_NOR = ("https://anglianwater.co.uk/siteassets/household/corporate/wrmp24/wrmp24--wrz-reports/"
          "wrmp24-wrz-summary-area-4-norfolk-supporting-document.pdf")

SVT = ("https://www.severntrent.com/content/dam/wrmp24-documents-and-data-tables-st/"
       "final-WRMP24-Appendix-A-Water-Need.pdf")
SWS = "https://www.southernwater.co.uk/media/yqdpzbtm/annex-08_supply_forecast.pdf"
NW = "https://www.nwg.co.uk/globalassets/corporate/reports/nw-final-wrmp19.pdf"
ESW = "https://www.nwg.co.uk/globalassets/wrmp/nwg/october-24/esw/wrmp_customer_summary_esw_final_v3.pdf"
SSW = "https://www.south-staffs-water.co.uk/environment/managing-water-resources/where-our-water-comes-from"
WXW = "https://cms.corporate.wessexwater.co.uk/media/l4tnvky3/wrmp24-non-technical-summary.pdf"
BRW = "https://www.bristolwater.co.uk/where-your-water-comes-from"
SWW_DR = ("https://southwestwater.co.uk/siteassets/documents/about-us/wrmp/revised-wrmp/"
          "sww-dwrmp24-appendix-9-lessons-from-2022-drought.pdf")
SWW_SF = ("https://www.southwestwater.co.uk/siteassets/documents/about-us/wrmp/revised-wrmp/"
          "sww-dwrmp24-appendix-1-supply-forecast.pdf")
SES = "https://www.dwi.gov.uk/ses-water"
PRT = "https://www.portsmouthwater.co.uk/?p=15934"
BGS = "https://www.bgs.ac.uk/groundwater/water-resources/groundwater-resources-in-the-uk/"
DCW = "https://www.dwrcymru.com/en/our-services/water/water-resources/draft-water-resources-management-plan-2024"
HDD = "https://www.hdcymru.co.uk/content/dam/dwrmp-hd/HDdWRMP24-Appendix-A-Supply-How-Much-Water-We-Have.pdf"
AW_DP = ("https://prod-swd.anglianwater.co.uk/siteassets/household/corporate/drought-plan/"
         "aws-draft-drought-plan-2027--appendix-1-wrzs.pdf")
AW_WRZ = ("https://www.anglianwater.co.uk/siteassets/household/corporate/wrmp24/wrmp24--wrz-reports/"
          "wrmp24-wrz-summary-%s-supporting-document.pdf")
AFW24 = "https://affinitywater.uk.engagementhq.com/4398/widgets/107738/documents/71001"
AFW_APP8 = "https://affinitywater.uk.engagementhq.com/4398/widgets/107738/documents/70989"
AFW_TABLES = "https://affinitywater.uk.engagementhq.com/4398/widgets/107738/documents/104533"
AW_TABLES = ("https://www.anglianwater.co.uk/siteassets/household/corporate/wrmp24/"
             "wrmp24-data-tables.xlsx")
AW_SF = ("https://www.anglianwater.co.uk/siteassets/household/corporate/wrmp24/"
         "wrmp24-supply-forecast.pdf")
SWW_APP1 = ("https://www.southwestwater.co.uk/siteassets/documents/about-us/wrmp/revised-wrmp/"
            "sww-dwrmp24-appendix-1-supply-forecast.pdf")
VWPL24 = ("https://countryuk.sitefactory.veolia.com/sites/g/files/dvc1681/files/document/2026/10/"
          "VWPL%20WRMP24%20Main%20Report%20%281%29.pdf")
AFW19 = ("https://www.affinitywater.co.uk/docs/water_resources/archives/"
         "affinity-water-resources-management-plan-2019.pdf")
SEW24 = ("https://cdn.southeastwater.co.uk/SewHousehold/Documents/WRMP2023/Final/"
         "2B_Water_Resource_Zone_integrity_assessment.pdf")
DCW24 = ("https://www.dwrcymru.com/-/media/project/files/page-documents/corporate/environment/"
         "water-resources/water-resources-management-plan-2024/"
         "final-water-resources-management-plan-2024/main-report/fwrmp24-full-document-v30.ashx")
DCW_DP25 = ("https://www.dwrcymru.com/-/media/project/files/page-documents/corporate/environment/"
            "water-resources/final-drought-plan-2025/"
            "01-final-drought-plan-2025-main-technical-report.ashx")
HDD_A = ("https://www.hdcymru.co.uk/content/dam/dwrmp-hd/"
         "HDdWRMP24-Appendix-A-Supply-How-Much-Water-We-Have.pdf")

# RZCode: (category, evidence, URL). Severn Trent and Southern Water rows were read from the PDF text
# (data/raw/gb_wrmp); the others come from search results and are not yet checked against the page text.
ZONES = {
    "TWSLND": ("Surface water", "Mainly River Thames and River Lee, stored in reservoirs; groundwater about a fifth",
               TW),
    "TWSHNY": ("Groundwater", "All water comes from groundwater", TW),
    "TWSSWA": ("Groundwater", "Slough, Wycombe and Aylesbury: all groundwater", TW),
    "TWSGLF": ("Mixed", "Some water drawn directly from the River Wey, other supplies from groundwater", TW),
    "UUXSTG": ("Surface water", "Large system of river sources and reservoirs linked by aqueducts", UU),
    "UUXCRL": ("Surface water", "Supply from river sources and one reservoir", UU),
    "UUXNED": ("Groundwater", "Mainly from groundwater sources, small import from Northumbrian Water", UU),
    "YWSGRD": ("Surface water", "Reservoirs, rivers (about 30%) and groundwater (about 25%)", YW),
    "YWSEST": ("Surface water", "River source supported by springs", YW),
    "AWSFND": ("Mixed", "Norfolk Chalk groundwater and a surface abstraction from the River Nar", AW_FND),
    "AWSRTS": ("Surface water", "Mainly surface water from the Great Ouse, small groundwater contribution", AW_RTS),
    "AWSEXS": ("Mixed", "Essex Chalk groundwater with Ardleigh Reservoir", AW_EXS),
    "AWSNAY": ("Groundwater", "Supplied from Norfolk Chalk groundwater alone", AW_NOR),
    # Severn Trent WRMP24 Appendix A, Table A2.1 (zone type). Conjunctive zones have both kinds; no share given.
    **{k: ("Groundwater", "Table A2.1: Groundwater Only", SVT) for k in
       ("SVTSTF", "SVTBCS", "SVTMDY", "SVTKSL", "SVTWAW", "SVTRYN")},
    "SVTSGD": ("Mixed", "Table A2.1: Conjunctive Use, both groundwater and surface water supplies", SVT),
    "SVTNTT": ("Mixed", "Table A2.1: groundwater with surface water imports from Strategic Grid", SVT),
    "SVTSHN": ("Mixed", "Table A2.1: both groundwater and surface water supplies", SVT),
    "SVTWVH": ("Mixed", "Table A2.1: both groundwater and surface water supplies", SVT),
    "SVTFAS": ("Mixed", "Table A2.1: both groundwater and surface water supplies", SVT),
    "SVTNST": ("Mixed", "Table A2.1: both groundwater and surface water supplies", SVT),
    "SVTNWK": ("Mixed", "Table A2.1: groundwater with imports from the Nottinghamshire zone", SVT),
    "SVTCHS": ("Mixed", "Table A2.1: surface water and groundwater supplies", SVT),
    # Southern Water WRMP24 Annex 8: Tables 2.2-2.4 (sources per zone) and 2.6 (surface-water models per zone)
    **{k: ("Groundwater", "Tables 2.2-2.3 list only borehole sources; no surface-water model in Table 2.6", SWS)
       for k in ("SWSHKC", "SWSHAD", "SWSHRU", "SWSHWN", "SWSSBR", "SWSSWR")},
    "SWSHSW": ("Surface water", "Table 2.2: HSW source River Test", SWS),
    "SWSHSE": ("Mixed", "Table 2.2: conjunctive DO for Itchen surface water, groundwater and Twyford", SWS),
    "SWSSNT": ("Mixed", "Table 2.3: Arun and Pulborough groundwater, Pulborough surface water, Weir Wood", SWS),
    "SWSKMW": ("Mixed", "Table 2.4: Chalk boreholes and the River Medway Scheme", SWS),
    "SWSSHT": ("Mixed", "Table 2.4: Darwell and Powdermill reservoirs and groundwater", SWS),
    "SWSIOW": ("Mixed", "Table 2.6: Medina and Eastern Yar flow series; groundwater sources", SWS),
    # Round 2: company statements found by web search (wording from the search result, not yet checked on the page)
    "NWLKLD": ("Surface water", "Kielder zone predominantly served by surface water sources", NW),
    "NWLBWF": ("Groundwater", "Berwick: all of the supplies come from underground water sources", NW),
    "ESWESX": ("Surface water", "Local rivers (Chelmer, Blackwater, Stour, Roman River) supporting winter storage reservoirs",
               ESW),
    "SSWSSW": ("Surface water", "About 60% from Blithfield Reservoir and the River Severn, 40% from groundwater", SSW),
    "WXWWSX": ("Mixed", "Mixture of groundwater from aquifers and surface water reservoirs; no split given", WXW),
    "BWXBRS": ("Surface water", "About 10% from groundwater; River Severn and Mendip reservoirs supply the rest", BRW),
    "TWSSWX": ("Groundwater", "Mainly groundwater (60%) from the upper Kennet Valley and the Cotswolds; Farmoor reservoir",
               TW),
    "TWSKNV": ("Mixed", "Some water pumped directly from the River Kennet, other supplies from groundwater", TW),
    "SWWBNM": ("Surface water", "No strategic reservoir; most abstraction from the Hampshire Stour and Avon rivers", SWW_DR),
    "SWWCLF": ("Surface water", "Supplies limited by reservoir storage (Colliford reservoir and others)", SWW_SF),
    "SWWRDF": ("Surface water", "Supplies limited by reservoir storage (Roadford reservoir)", SWW_SF),
    "SWWWMB": ("Mixed", "Wimbleball reservoir operated conjunctively with groundwater sources", SWW_SF),
    "SESSES": ("Groundwater", "84% groundwater (chalk and greensand); River Eden into Bough Beech reservoir", SES),
    "PWSPRT": ("Groundwater", "60% boreholes and wells, 30% groundwater springs, 10% River Itchen", PRT),
    "CAMCAM": ("Groundwater", "Groundwater share of public supply 100% (Cambridge Water)", BGS),
    "DCWSEW": ("Surface water", "Most water from impounding reservoirs, significant volumes from the River Wye in SE Wales",
               DCW),
    "HDDWRX": ("Surface water", "River abstraction and raw-water reservoirs with a small groundwater source", HDD),
    "AWSLNB": ("Groundwater", "Supplied entirely from the confined Lincolnshire Limestone aquifer", AW_DP),
    "AWSLNE": ("Groundwater", "Lincs Chalk groundwater, about 75% groundwater and 25% surface water", AW_DP),
    "AWSLNN": ("Groundwater", "Supplied from the Sherwood Sandstone aquifer, 100% groundwater", AW_DP),
    "AWSSUE": ("Mixed", "Suffolk and Essex Chalk groundwater with River Gipping water pumped into Alton Water", AW_DP),
    # Round 3 (GB-WRZ2): Anglian Water WRMP24 per-zone "WRZ summary" reports, section 3.1 "Resource Zone geography".
    # Text read from the Internet Archive capture of each company PDF (the live host answers 403 to this client).
    "AWSNBR": ("Groundwater", "Water is supplied from groundwater abstractions from the Norfolk Chalk aquifer", AW_WRZ % "nbr"),
    "AWSNED": ("Groundwater", "Water is supplied from groundwater abstractions from the Norfolk Chalk aquifer", AW_WRZ % "ned"),
    "AWSNEH": ("Groundwater", "The zone is supplied by groundwater abstractions from the Suffolk Chalk aquifer", AW_WRZ % "neh"),
    "AWSNHL": ("Groundwater", "The zone is supplied by groundwater abstractions from the Suffolk Chalk aquifer", AW_WRZ % "nhl"),
    "AWSNNC": ("Groundwater", "It is supplied from groundwater abstractions in the Norfolk Chalk aquifer", AW_WRZ % "nnc"),
    "AWSNWY": ("Groundwater", "Water is supplied from groundwater abstractions from the Norfolk Chalk aquifer", AW_WRZ % "nwy"),
    "AWSSUI": ("Groundwater", "Supplied by a single source works which abstracts from Suffolk chalk aquifer", AW_WRZ % "sui"),
    "AWSSUS": ("Groundwater", "This zone is supplied by abstractions from the Essex Chalk aquifer", AW_WRZ % "sus"),
    "AWSSUT": ("Groundwater", "Water is primarily supplied from abstractions in the Suffolk Chalk aquifer", AW_WRZ % "sut"),
    "AWSSWC": ("Groundwater", "The zone abstracts from the Suffolk and Essex Chalk aquifers", AW_WRZ % "swc"),
    "AWSEXC": ("Groundwater", "The water resource for this WRZ is entirely dependent on abstraction from the Suffolk Chalk aquifer", AW_WRZ % "exc"),
    "AWSRTN": ("Surface water", "This zone is supplied solely from surface water, with abstractions from the River Nene filling Pitsford and Rutland Water", AW_WRZ % "rtn"),
    "AWSRTC": ("Surface water", "No supply sources of its own: supplied by transfers from Ruthamford North and Ruthamford South WRZs", AW_WRZ % "rtc"),
    "AWSRTW": ("Surface water", "No sources of its own: supplied by transfers from Ruthamford North WRZ", AW_WRZ % "rtw"),
    # Round 3 (GB-WRZ2): South East Water WRMP24 Water Resource Zone integrity assessment, section 2 (one section per WRZ).
    "SEWTW1": ("Groundwater", "The zone consists entirely of groundwater sources", SEW24),
    "SEWFN5": ("Groundwater", "The zone consists entirely of groundwater sources", SEW24),
    "SEWAF8": ("Groundwater", "The zone consists entirely of groundwater sources", SEW24),
    "SEWHH2": ("Mixed", "A mixture of surface water sources, groundwater sources and bulk transfers: River Ouse into Ardingly reservoir, and Southern Water bulk supplies", SEW24),
    "SEWEB3": ("Mixed", "A mixture of surface water sources, groundwater sources and bulk transfers: River Cuckmere into Arlington reservoir and Southern Water bulk supplies", SEW24),
    "SEWBK4": ("Mixed", "A mixture of surface water, groundwater sources and bulk transfers: River Thames at Bray plus Affinity Water bulk supply", SEW24),
    "SEWMT6": ("Mixed", "A mixture of surface water sources, groundwater sources and bulk transfers: only groundwater works in the zone, plus Southern Water's River Medway surface supply", SEW24),
    "SEWCB7": ("Mixed", "A mixture of surface water, groundwater sources and bulk transfers: solely groundwater abstractions in the zone, plus Southern Water's River Medway water stored in Bewl Reservoir", SEW24),
    # Round 3 (GB-WRZ2): Southern Water WRMP24 Annex 8, Tables 2.1/2.4/2.6 (Eastern area).
    "SWSKTH": ("Groundwater", "Table 2.1: DO for KTZ driven by the East Kent groundwater model; no surface-water model for KTZ in Table 2.6", SWS),
    "SWSKME": ("Mixed", "Table 2.4 lists only borehole sources for KME; Table 2.6 links KME to the River Medway surface-water model", SWS),
    # Round 3 (GB-WRZ2): Affinity Water WRMP24 (Appendix 8.1 problem characterisation; WRMP19 section 3.2 for the zone split).
    "AFWBR8": ("Groundwater", "80% of the East Region's supply comes from groundwater resources", AFW_APP8),
    "AFWDR7": ("Groundwater", "'The assessments use a simple sum of groundwater capability for the Dour'; the Dour is 'entirely licence constrained'", AFW24),
    # Round 3 (GB-WRZ2): Essex and Suffolk Water WRMP24 customer summary, "Where your water comes from".
    "ESWBLY": ("Groundwater", "The water supplied here is sourced from underground water-bearing rock known as the Chalk and Crag aquifers", ESW),
    "ESWHRT": ("Groundwater", "As in Blyth, all the water supplied here is sourced from the Chalk and Crag aquifers", ESW),
    "ESWNCT": ("Surface water", "The majority of the water supplied here comes from the River Waveney, the River Bure and groundwater-fed lakes; the rest from the Chalk aquifer", ESW),
    # Round 3 (GB-WRZ2): Hafren Dyfrdwy WRMP24 Appendix A (Table A2.1 zone types; bulk imports from Severn Trent).
    "HDDLAL": ("Groundwater", "Table A2.1: Groundwater Only; the deployable output of the operational groundwater sources in Llandinam and Llanwrin WRZ", HDD_A),
    "HDDLLF": ("Mixed", "Supplied solely via bulk supply transfers from Severn Trent, whose Shelton zone is 'Conjunctive Use ... both groundwater and surface water supplies' (ST WRMP24 Table A2.1)", HDD_A),
    "HDDSAL": ("Mixed", "Supplied solely via bulk supply transfers from Severn Trent, whose Chester zone is 'Surface water and groundwater supplies' (ST WRMP24 Table A2.1)", HDD_A),
    # Round 3 (GB-WRZ2): Dwr Cymru Welsh Water WRMP24 and final drought plan 2025.
    "DCWHRF": ("Surface water", "Hereford has 'a much more resilient source of water from the River Wye'; its only groundwater is 'our small (c1 Ml/d) groundwater source at Leintwardine'", DCW24),
    "DCWALW": ("Surface water", "Table 8: drought actions for Alwen Dee are based on Alwen reservoir; also a river abstraction at Poulton on the Gelyn", DCW_DP25),
    "DCWVWH": ("Groundwater", "The aquifer which supports our groundwater source at Vowchurch; customers accustomed to 'harder' water supplies from groundwater", DCW24),
    "DCWPLH": ("Groundwater", "Table 7: Pilleth - 'Borehole yield not restricted as hydraulically connected to the river'", DCW_DP25),
    # Round 4 (GB-WRZ3): the last 16 blanks. Affinity's six Central zones come from the company's own
    # WRMP24 planning tables, "1. Base Year Licences": Table 1a/1b give each licence's "Source type"
    # (GW / SW:river / SW:reservoir) and its DYAA deployable output. Group rows are skipped (their child
    # rows carry the real source type). See data/search/GB_WRZ/wrz3_sources.py.
    "AFWMS1": ("Groundwater", "Planning tables, '1. Base Year Licences': every own-source row is 'Source type' 'GW' (BATC, SPRI, NORM, MILL ...), DYAA deployable output 104.3 Ml/d, all groundwater", AFW_TABLES),
    "AFWCN2": ("Groundwater", "Planning tables, '1. Base Year Licences': every own-source row is 'Source type' 'GW' (NETH, GROV, EAST, HOLY ...), DYAA deployable output 122.1 Ml/d; its water balance records zero raw and potable imports", AFW_TABLES),
    "AFWLE3": ("Groundwater", "Planning tables, '1. Base Year Licences': every own-source row is 'Source type' 'GW' (DYAA deployable output 150.6 Ml/d); the zone also imports 77.4 Ml/d of raw water, but groundwater would still be 66% if the whole import were surface water", AFW_TABLES),
    "AFWPN4": ("Surface water", "Planning tables, '1. Base Year Licences': 'Source type' 'SW' for the Iver river source (DYAA deployable output 225.0 Ml/d) against 33.0 Ml/d from groundwater sources; surface water 87%", AFW_TABLES),
    "AFWST5": ("Groundwater", "Planning tables, '1. Base Year Licences': every own-source row is 'Source type' 'GW' (DYAA deployable output 53.5 Ml/d); the water balance's only potable import is 0.3 Ml/d, from Cambridge", AFW_TABLES),
    "AFWWY6": ("Surface water", "Planning tables, '1. Base Year Licences': 'Source type' 'SW' for the Chertsey, Egham and Walton river sources (EGH S 115.29, WAL S 33.27, CHE S 29.0 Ml/d) against 27.4 Ml/d groundwater; surface water 87%", AFW_TABLES),
    # Round 4 (GB-WRZ3): Anglian Water WRMP24 per-zone summaries and the WRMP24 data tables/supply forecast.
    "AWSLNC": ("Mixed", "The zone 'includes groundwater abstraction from the Lincolnshire Limestone and a surface water abstraction from the River Trent'; the report gives no share", AW_WRZ % "lnc"),
    "AWSNTB": ("Mixed", "Water is supplied from groundwater abstractions in the Norfolk Chalk aquifer and surface water abstraction from the River Wensum; the report gives no share", AW_WRZ % "ntb"),
    "AWSHPL": ("Groundwater", "The WRZ summary names no source, but the WRMP24 data tables, '1. Base Year Licences', list 11 sources, all 'Source type' 'GW' (Dalton Piercy, Amerston Hall, Waterloo, Hartlepool 1-4 ...), DYAA deployable output 38.34 Ml/d", AW_TABLES),
    "AWSNHA": ("Mixed", "The zone 'has no actual supply sources of its own'; Supply Forecast Table 14 lists the 'Norwich and the Broads WRZ to Happisburgh Transfer (East Ruston/Witton)' among the WRMP19 supply-side investments carried into the WRMP24 balance, so it takes Norwich & the Broads water, which is groundwater and River Wensum surface water", AW_SF),
    # Round 4 (GB-WRZ3): Severn Trent's Rutland bulk import, traced through Anglian's donor zone.
    "SVTRTL": ("Surface water", "Rutland is 'Entirely supplied by bulk import' (ST WRMP24 Appendix A); the import is Anglian Water's 'Ruthamford North (Rutland – Wing)' export (18 Ml/d), and Anglian's Ruthamford North zone 'is supplied solely from surface water, with abstractions from the River Nene filling Pitsford and from Rivers Nene and Welland filling Rutland Water reservoirs respectively'", SVT),
    # Round 4 (GB-WRZ3): Dwr Cymru Ross-on-Wye, traced to Severn Trent's donor zone.
    "DCWROW": ("Mixed", "Ross-on-Wye: 'The Ross on Wye import from Severn Trent provides the whole of the supply for that WRZ'; Severn Trent's export comes 'From our Forest and Stroud WRZ', a 'Conjunctive Use' zone with 'Both groundwater and surface water supplies'", DCW24),
    # Round 4 (GB-WRZ3): South West Water dWRMP24 Appendix 1 (Isles of Scilly WRZ).
    "SWWIOS": ("Mixed", "'In the Isles of Scilly WRZ a mix of groundwater and desalination is used to supply our customers'; Table 6 gives 1.18 of 1.60 Ml/d DYAA without groundwater (74% desalination, 26% groundwater). Desalination has no category of its own in this layer", SWW_APP1),
    # Round 4 (GB-WRZ3): Veolia Water Projects' Tidworth inset WRMP24 main report.
    "VWPTDW": ("Groundwater", "'In Tidworth, water is abstracted from three (3) groundwater abstraction boreholes, known as Borehole 2 (BH2), Borehole 3 (BH3) and Chalkpit (CKP)'; the Tidworth inset 'represents a single WRZ' and all its customers receive this water", VWPL24),
}
# South Humber Bank is Anglian's Elsham non-potable bulk export, split out as a WRZ of its own:
# WRMP24 planning tables show 60.8 Ml/d of non-potable supply and zero population or potable demand
# in AWSSHB ("The Elsham non-potable bulk export has been extracted from Central Lincs and made into a
# standalone WRZ, South Humber Bank", Supply Forecast section 9). Like Barepot, it supplies industry,
# not drinking water, so it is left out of the layer.
NON_POTABLE = {"UUXBAR", "AWSSHB"}   # Barepot, South Humber Bank: water for industry, not drinking water


def main():
    g = gpd.read_file(WRZ)
    g["RZCode"] = g["RZCode"].str.strip()
    g = g[~g["RZCode"].isin(NON_POTABLE)].to_crs(4326)
    # the zone statements may follow the companies' wording, which stays under their terms: not released
    z = pd.DataFrame([{"RZCode": k, "category": v[0], "evidence": "", "source_url": v[2]}
                      for k, v in ZONES.items()])
    out = g[["RZCode", "COMPANY", "WRZ_NAME", "geometry"]].merge(z, on="RZCode", how="left")
    out["country"] = "GB"
    out["basis"] = "WRMP24 / company documents, qualitative or share; not yet verified against page text"
    out["zones_url"] = WRZ_URL
    # the polygons themselves: passed on under the Open Government Licence, which asks for this statement
    out["boundary_source"] = ("Environment Agency, Water Resource Zones. Contains Environment Agency information "
                              "© Environment Agency and/or database rights. Some information used in this dataset is "
                              "© water companies")
    out["boundary_licence"] = "Open Government Licence v3.0"
    out.to_file(ROOT / "data" / "places_gb_zones.gpkg", layer="zones", driver="GPKG")
    print("zones:", len(out), "| with category:", out["category"].notna().sum())
    missing = set(ZONES) - set(g["RZCode"])
    if missing:
        print("codes not in the zone file:", sorted(missing))


if __name__ == "__main__":
    main()
