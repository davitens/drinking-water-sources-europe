# Potential data sources — municipalities and regions

Compiled 2026-12-10. This is a research list only: **nothing here has been added to the dataset** and no build script reads it. The
point is to collect large, mostly official datasets that could replace a national average with a per-municipality, per-utility
or per-region value.

Read the tier before spending time on a source:

| Tier | What it gives | Could become |
|---|---|---|
| **A** | The source of the water supplied to a municipality / utility / supply area | `value_type = original` (like SISE-Eaux, SINAC, KOSTRA) |
| **B** | Water **abstracted** per municipality / intake / water body, by ground or surface | a `..._withdrawal_...` table (ranks below supply, like Germany and Poland) |
| **C** | A published split for a region (RBD, county, NUTS, Land) | a labelled `value_type = average` |
| **D** | Spatial or linking layer (supply zones, protected areas, waterworks) | a proxy or a join key, not a value on its own |

Two rules from the README still apply to every candidate: abstraction is not supply (Tier B/C ranks below Tier A), and an area
without a value stays grey rather than being filled by distance.

---

## 1. EU-wide / multi-country

| ★ | Tier | Dataset | URL | Unit | What is in it | Notes |
|---|---|---|---|---|---|---|
| ★★★ | C | Eurostat — Water abstraction by river basin district (`env_watabs_rb`) | https://ec.europa.eu/eurostat/databrowser/view/env_watabs_rb | River basin district (313 RBDs) | Abstraction by source (fresh surface, fresh ground, desalinated, reused) and by process, including **public water supply**; annual, current to 2024 (API checked 2026-12-10) | Best ready-made regional split for every country. Could replace national averages with an RBD average and label it as such. Much better coverage than the discontinued NUTS-2 tables. |
| ★★★ | B/C | EEA WISE SoE — Water Quantity (Waterbase) | http://dd.eionet.europa.eu/datasets/latest/WISE-SoE_WaterQuantity | Spatial unit (SU), RBD or country | `WaterAbstraction` table: volume abstracted from freshwater per spatial unit, by source and use | Countries are asked to report at the highest resolution they have (SU preferred). Where an SU is reported, this is close to a per-area withdrawal value. EIONET was returning 503 on 2026-12-10; the dataset is alive. |
| ★★ | D | EEA WISE WFD Protected Areas | https://www.eea.europa.eu/data-and-maps/data/wise-wfd-protected-areas-2 | Polygon | Drinking-water protected areas, with `zoneType` / `specialisedZoneType`; other protected-area types too | A spatial proxy: municipalities overlapping a groundwater vs surface drinking-water protected area. It says where water is protected/abstracted, not what is delivered, so it would need to be a labelled proxy (Tier B logic), not an original. Latest public version 2026.08. |
| ★★ | D | EEA WISE — Drinking Water Directive supply zones (`WISE_DWD`) | http://dd.eionet.europa.eu/datasets/latest/WISE_DWD | Water supply zone | Every large supply zone (>1000 m³/day or >5000 people): zone id, name, coordinates, residents, volume, year | No source-type field in `DWD_WSZ` (checked), so it cannot type a zone directly. Very useful as a **linking layer**: zone name/coordinates/residents can be matched to utilities, WRMP zones or municipalities. |
| ★ | D | EEA WISE WFD Database | https://www.eea.europa.eu/data-and-maps/data/wise-wfd-4 | Water body | Surface/groundwater bodies, status, pressures | No supply information. Useful to intersect with protected areas or abstractions. |
| ★ | B/C | Eurostat — national abstraction by source and sector (`env_wat_abs`) | https://ec.europa.eu/eurostat/databrowser/view/env_wat_abs | Country | Ground/surface abstraction for public supply, by sector | Already the kind of figure behind the national averages; listed only because it is the API-stable fallback when a regional table is missing. |
| ★ | D | OpenStreetMap — water works, water towers, intakes, wells | https://wiki.openstreetmap.org/wiki/Tag:man_made%3Dwater_works | Point | Utility sites and sometimes the source (`water_works`, `well`, `water_tower`) | Huge and free, but community-mapped: good for finding/linking a utility, not for evidence of source shares. |

---

## 2. National registers — strong candidates (Tier A/B)

These are the ones most likely to turn a national average into a per-municipality or per-utility value.

| ★ | Tier | Country | Dataset | URL | Unit | What it gives |
|---|---|---|---|---|---|---|
| ★★★ | A | Finland | SYKE / VEETI — open interface and utility key figures | https://vesi.fi/aineistopankki/vesihuollon-tietojarjestelma-veeti-ohjeita-tiedontuottajille | Water utility / supply area | Each intake has a water type (ground, surface, artificial ground, rock ground); annual volumes per utility and supply area. Open API for the non-restricted part. This is the Finnish equivalent of trinkwasser.ch. |
| ★★★ | A | Norway | Mattilsynet "Vannverk" datasets (data.norge.no) | https://data.norge.no/nb/datasets/c566c856-431a-3ba4-a983-53d59102b959 | Waterworks / intake point | Intake point, source analyses, supply system, treatment plant, water delivered to others. Open CSV, weekly extracts. Could replace the municipal KOSTRA "main source" with a waterworks-level source. |
| ★★★ | B | France | BNPE — Banque nationale des prélèvements en eau | https://bnpe.eaufrance.fr | Commune / intake | Annual volumes by commune, usage (including drinking water) and source (ground, surface, coastal), from 2008. Also via the Hub'Eau API: https://hubeau.eaufrance.fr/page/api-prelevements-eau | A French withdrawal layer under SISE-Eaux. Would fill the 42 communes SISE leaves empty and add a second, independent evidence type. |
| ★★★ | B | Czechia | HEIS VÚV — groundwater and surface-water abstraction | https://heis.vuv.cz/data/spusteni/pgstart.asp?pg=HTML_HEIS%24OdberyPZV%24stazeni | Intake / water body / municipality | Registered abstractions above the reporting threshold: subject, location, water body, volume, purpose. Surface-water counterpart: https://heis.vuv.cz/data/spusteni/pgstart.asp?pg=HTML_HEIS%24OdberyPOV%24stazeni | Same logic as Germany/Poland: a Czech municipality/water-body layer by abstraction. A supply-purpose filter may make some of it Tier A. The regional alternative already being added in `build_regional_average.py` is ČSÚ ZPR11 (drinking water produced by kraj, 2025): https://data.csu.gov.cz/opendata/sady/ZPR11/distribuce/csv |
| ★★★ | B | Sweden | SCB — municipal water abstraction by type of water, by region | https://www.scb.se/hitta-statistik/statistik-efter-amne/miljo/vattenanvandning/vattenuttag-och-vattenanvandning-i-sverige | Municipality (kommun) / county | "Kommunala vattenuttag per typ av vatten, efter region": ground, surface, artificial recharge, every five years 1965–2020. Table `VattenUttagKom`: https://www.statistikdatabasen.scb.se/goto/en/ssd/VattenUttagKom. Also population by region and source of water (2000–2024). | Already being added at county level in `build_regional_average.py` (2020 wave). The municipal table is the finer option if the county split turns out too coarse. |
| ★★★ | B | Estonia | Keskkonnaportaal — water use open data | https://keskkonnaportaal.ee/et/avaandmed/veekasutuse-andmestik | Permit / intake / settlement | Separate JSON files for surface-water abstraction and groundwater abstraction, plus water use and treatment plants; CC-BY 4.0 | Small country, but a complete, machine-readable abstraction register. The page itself flags restricted access for some content, so filter to the CC-BY distributions. |
| ★★ | A/B | Belgium (Flanders) | VMM — Drinkwaterbalans | https://vmm.vlaanderen.be/feiten-cijfers/water/drinkwater/indicator-drinkwaterproductie | Water company | Raw water won per company, split ground/surface, plus production and imports; annual report and tables | Six Flemish companies. Not per municipality, but a company footprint can be mapped to communes; better evidence than the current Flanders average. |
| ★★ | A/B | Belgium (Wallonia) | Aquawal — statistics of drinking water | https://www.aquawal.be/ | Water operator | Yearly volumes and source split per Walloon operator; PDF reports | Same idea as VMM. 95% of the sector. |
| ★★ | B | Bulgaria | National Statistical Institute — water abstraction by statistical region and RBD | https://www.nsi.bg/en/statistical-data/65/253 | Statistical region / RBD | Abstraction by source (surface/ground) for the country, regions and river basins | Current and official. Bulgaria is a national "surface water" average today; this would make it regional. |
| ★★ | B | Portugal | SNIRH / APA — water resources information system; ERSAR; dados.gov.pt | https://snirh.apambiente.pt/ , https://www.ersar.pt/ , https://dados.gov.pt/pt/datasets?tag=agua | Station / municipality / operator | SNIRH: abstraction and water-body data. ERSAR: operator indicators per municipality. dados.gov.pt: municipal well/intake layers (e.g. Açores, Águeda). | Fragmented, but the municipality-level well layers and the ERSAR operator data could replace the 69% surface national average for at least the larger systems. |
| ★★ | B | Hungary | OVF — municipal water data reporting; KSH territorial data | https://www.ovf.hu/ , https://www.ksh.hu/teruleti-adatok | Municipality / county | OVF "Település soros adatszolgáltatás" and well cadastre; KSH water supply tables by settlement | Hungary is currently a qualitative national groundwater average; a municipal reporting layer would be a large upgrade. Hungarian-only interfaces. |
| ★★ | B | Slovakia | VÚVH — water management balance | https://www.vuvh.sk/ | Water body / district | Abstraction and water balance by source and area; SHMU publishes the national indicator already used | Could turn the 83% national figure into a district/water-body split. |
| ★★ | B | Poland | PGW Wody Polskie — water permits and abstraction | https://www.wody.gov.pl/ | Water body / gmina | Permit and abstraction data behind the GUS BDL table already used | Mostly a cross-check for GUS; useful where GUS has 0 drawn. |
| ★★ | A/B | Romania | Apele Române / INSSE | https://rowater.ro/ , http://www.insse.ro/ | County / water body | Water management cadastre and abstraction; INSSE water statistics by county | Romania is a 62% surface national average. Note: Apele Române suffered a ransomware attack in December; GIS/DB services were being restored, so availability may be poor. |
| ★★ | B | Croatia | Hrvatske vode — Geoportal | https://preglednik.voda.hr | Polygon / water body | Protected areas, water services, agglomerations, water bodies | The national HZJZ figure (82% of zones) is already used. The geoportal could provide per-zone or per-water-body detail; check if water-supply source layers are public. |
| ★★ | B | Austria | WISA — Wasserinformationssystem Austria; eHYD | https://wisa.at/ , https://ehyd.gv.at | Water body / municipality | Water bodies, protection zones, monitoring; eHYD is hydrographic monitoring | Austria is a 55/45 ground/spring national average. WISA may expose the local supply areas and protection zones; verify how much is open. |
| ★★ | B | Greece | EYDAP / EYATH and the Ministry | https://www.eydap.gr/TheCompany/Water , https://www.eyath.gr/ | Utility | Athens and Thessaloniki source systems (reservoirs, wells, desalination) | Only the two big utilities are documented; the rest of the country is a qualitative groundwater national average. Low chance of a national register. |
| ★★ | D | Ireland | data.gov.ie — WFD Register of Protected Areas (surface and groundwater for drinking water) | https://data.gov.ie/dataset/wfd-register-of-protected-areas-surface-water-bodies-for-drinking-water-wfd-rbmp-cycle-3 | Water body polygon | Drinking-water protected surface-water and groundwater bodies, with abstraction point codes | Complements the EPA SAFER scheme register already used; could type electoral areas that have no named scheme. |
| ★★ | D | United Kingdom | Stream — water data portal; Ofwat PR24 RES1 | https://www.streamwaterdata.co.uk/ , https://www.ofwat.gov.uk/wp-content/uploads/2023/08/PR24-BP-table-guidance-part-5-Water-resourcesV5.pdf | Company / source | Stream: company-published water data. Ofwat RES1: number of sources by type (impounding reservoir, river, groundwater, MAR, desalination) per company | The England gap is zone-level: Affinity Water and South East Water have no typed zones at all. WRMP24 zone tables plus RES1 are the way to fill them. |
| ★★ | B | Denmark | Danmarks Miljøportal / GEUS Jupiter | https://miljoeportal.dk/ , https://www.geus.dk/produkter-ydelser-og-faciliteter/data-og-kort/national-boringsdatabase-jupiter | Waterworks / supply area | Waterworks, abstraction, water type; Jupiter is already used | 624 of 2,602 supply areas are untyped; the Miljøportal may hold the missing plant links. |
| ★ | B | Germany (states) | ELWAS-WEB NRW; Open.NRW; LUBW / LfU portals | http://www.flussgebiete.nrw.de/elwas-web-detaillierte-wasser-infos-fuer-alle , https://open.nrw/ | Water body / municipality | Abstraction and drinking-water layers per Land; NRW has ELWAS and open geodata | Germany is already covered by the Regionaldatenbank at district level. State registers are the way to fill the 26 remaining municipalities and to get below district level. |
| ★ | B | Italy | ISPRA — Annuario dei dati ambientali; ARERA | https://annuario.isprambiente.it/ , https://www.arera.it/ | Region / water body / operator | ISPRA: abstraction and water bodies by region. ARERA: operator performance, not source | Italy already has a regional ISTAT average. ARERA has no source type; ISPRA is a cross-check for the regional splits. |
| ★ | B | Spain (regions) | MITECO open data and Observatorio GOTA; regional water agencies | https://catalogo.datosabiertos.miteco.gob.es/catalogo/es/dataset?tags=agua , https://observatorioagua.miteco.es | Water body / municipality | Water bodies, monitoring, dam/abstraction data; GOTA is the new one-stop water portal | SINAC is already used; the remaining 131 municipalities (Sevilla, Jerez, Santander) have no intake types in SINAC. Regional operator pages (ACA, URA, Confederaciones) are the realistic fix. |
| ★ | B | Finland/Sweden/Norway (cross-check) | National statistical offices | https://www.scb.se/ , https://www.ssb.no/ , https://stat.fi/ | Region | Abstraction and connection statistics | Useful as denominators, not as source evidence. |

---

## 3. National registers — weaker or to investigate

These are plausible but not confirmed to be open, per-unit, or source-specific. Kept here so the search is not repeated.

| Country | Candidate | URL | Why it is weak |
|---|---|---|---|
| Luxembourg | Administration de la gestion de l'eau | https://eau.gouvernement.lu/ | National reports, not per-commune. Luxembourg is already a 50/50 Mixed average. |
| Iceland | Veitur / Orkuveita Reykjavíkur; Umhverfisstofnun | https://www.veitur.is/ , https://www.ust.is/ | Utility and environment agency; no obvious national source register. Iceland is 96% groundwater. |
| Malta | Water Services Corporation | https://www.wsc.com.mt/ | Operator-level; the 70/30 RO split is already used nationally. |
| Cyprus | Water Development Department | http://www.moa.gov.cy/moa/wdd/ | The 80% desalination figure is already used; no per-municipality register found. |
| Latvia | LEGMC; Veselības inspekcija | https://www.meteo.lv/ , https://www.vi.gov.lv/ | The 2020 national split is already used; no municipal register found. |
| Lithuania | Environmental Protection Agency; Geological Survey | https://aaa.lrv.lt/ , https://www.lgt.lt/ | Water bodies and groundwater; no supply register found. |
| Slovenia | ARSO — vode | https://www.arso.gov.si/vode/ | Water bodies and monitoring; the 97.6% national figure is already used. |
| Albania | INSTAT | https://www.instat.gov.al/ | Water statistics, not source. |
| Kosovo | Kosovo Agency of Statistics | https://ask.rks-gov.net/ | Water statistics, not source. |
| North Macedonia | State Statistical Office | https://www.stat.gov.mk/ | Water statistics, not source. |
| Bosnia and Herzegovina | BHAS / entity statistics | https://bhas.gov.ba/ | Figures exist but no LAU polygons in GISCO. |
| Montenegro | Monstat | https://www.monstat.org/ | Figures exist but no LAU polygons in GISCO. |

---

## 4. What each gap needs most

| Current gap | Best next candidate | Why |
|---|---|---|
| England: Affinity Water, South East Water, Dwr Cymru (6/7), Anglian (19/27) untyped zones | Company WRMP24 zone tables + Ofwat RES1 + Stream | The zones already exist; only the company evidence is missing. |
| Spain: 131 municipalities with no SINAC intake (Sevilla, Jerez, Santander) | Regional operator/agency pages + MITECO GOTA | These are large systems with published operator information; SINAC simply has no intake row. |
| Germany: 26 municipalities untyped | State registers (ELWAS NRW, LUBW, LfU Bayern, HLNUG) | District data already exists; the gap is local. |
| Denmark: 624 of 2,602 supply areas untyped | Danmarks Miljøportal / Jupiter plant links | The missing link is WSA → active plant. |
| Sweden, Finland, Norway | VEETI (FI), Mattilsynet Vannverk (NO), SCB municipal abstraction (SE) | All three have per-utility or per-municipality registers that are better than the current national averages. |
| Czechia, Slovakia, Hungary, Bulgaria, Romania, Portugal, Croatia, Austria | HEIS VÚV (CZ), VÚVH (SK), OVF/KSH (HU), NSI (BG), Apele Române/INSSE (RO), SNIRH/ERSAR (PT), Hrvatske vode (HR), WISA (AT) | Each can replace a national average with a regional or per-unit value. |
| France: 42 communes without a value | BNPE (withdrawal) + operator pages | BNPE can type them by abstraction; SISE has no UDI type for them. |
| Every country still on a national average | Eurostat `env_watabs_rb` + WISE SoE Water Quantity | A ready regional split (RBD/SU) for all countries, already harmonised. |

---

## 5. How to test a candidate before adding it

1. **Is it supply or abstraction?** If it is abstraction (BNPE, HEIS, SCB, WISE SoE), it goes to a `..._withdrawal_...` table and never
   overrides a supply register.
2. **Is it per area or per utility?** A utility footprint is not a municipality. If the utility serves only part of a municipality,
   either map it to the area it serves or keep it as a labelled average, as `build_ch.py` and `build_ie.py` do.
3. **Does it say ground vs surface, or only "water"?** A register with only volumes and no source type cannot type anything.
4. **Licence and stability.** Prefer CC-BY / Licence Ouverte / official statistics terms. Note the version or year of the extract.
5. **Join key.** Check the code system (LAU/NUTS/commune/water body) before writing a parser; most of these use their own ids.

## 6. Already in use (do not re-research)

SISE-Eaux (FR), SINAC (ES), Regionaldatenbank 32211-01-02-4 (DE), GUS BDL P3928 (PL), EA water resource zones + WRMP24 (GB),
RIVM Drinkwaterbronnen (NL), Schullehner 2022 + GEUS Jupiter (DK), SSB KOSTRA 11786 (NO), trinkwasser.ch (CH), EPA SAFER (IE),
ISTAT Censimento acque 2020 (IT), ACA 2014 + Idescat (ES-Catalonia), national averages in `build_national_average.py`.

Also now in use via `build_regional_average.py`: SCB `VattenUttagKom` 2020 (Sweden, county) and ČSÚ ZPR11 2025 (Czechia, kraj).
Those two rows are kept above only as documentation of the finer alternatives (municipal SCB table, HEIS abstraction).
Note: `VattenUttagKom` turned out to be by county only (the "Kom" is kommunal supply, not kommun).

Added 2026-12-10: Finland SYKE VEETI open OData API (`build_fi.py`, per kunta, 2024; no key needed, CC BY 4.0) and
Bulgaria NSI 9.1.2 public-supply abstraction by statistical region, 2024 (`build_regional_average.py`).
Checked and not usable now: Mattilsynet `inntakspunkt.csv` (404 on 2026-12-10); Eurostat tables (not used by choice).

### Eastern Europe pass (2026-12-10)
- Used: Serbia RZS table 25010101 (drinking water abstracted for public supply by NUTS-2 region, 2025) → regional average; North Macedonia MakStat table 630 (public water supply by water source, 2025) → national average; Romania INS TEMPO TGD0611 (water abstracted for the population, surface vs groundwater, 2025) → replaces the Danubis national figure.
- Dead ends: CZ HEIS VÚV "Odběry povrchových/podzemních vod" (not downloadable, staff only on request); RO TEMPO GOS10x tables (no source split), Ministry of Health rural reports 2024/2025 (no source type); AL ERRU performance report (pumping vs gravity only), INSTAT PxWeb (no source split), Danubis note (no split); MK IPH report and MOEPP indicators (404).
- Still to try: HU (county water-quality reports of the kormányhivatalok, NNGYK), SK (SHMÚ vodohospodárska bilancia), RO ANAR basin reports, BA/ME/XK need a boundary layer (no LAU).

### Portugal leads for the search agents (2026-12-10, UNVERIFIED: open and check each before citing)

Search per concelho (`data/search/units/PT.csv`, 308 units). Bulk ("alta") suppliers of the Águas de Portugal group
publish the municipalities they serve ("municípios utilizadores") and their intakes ("captações"); one page can cover
10–35 concelhos (use `confidence=low`, "utility-level" in notes, unless the page names the concelho's own source).

- EPAL (Lisboa; bulk supplier to the Lisbon region): Castelo do Bode reservoir and the Tejo at Valada (surface), plus
  groundwater wells. https://www.epal.pt/
- Águas do Douro e Paiva (Porto and surroundings): Douro intake at Crestuma-Lever and the Paiva (surface).
  https://www.addp.pt/
- Águas do Algarve: Odeleite-Beliche, Odelouca, Funcho/Arade reservoirs (surface) and some groundwater.
  https://www.aguasdoalgarve.pt/
- Águas do Norte, Águas do Centro Litoral, Águas do Vale do Tejo, Águas Públicas do Alentejo (bulk suppliers), and the
  municipal services (SMAS, "Serviços Municipalizados") of each concelho, whose pages often name wells or reservoirs.
- ERSAR (regulator): annual RASARP report, volume 1, is over 10 MB; look for per-entity pages or smaller extracts on
  https://www.ersar.pt/ . Each concelho's annual drinking-water quality notice (edital, "zonas de abastecimento")
  sometimes states the water origin.
- Açores and Madeira: mostly springs and wells; check the regional water companies and municipal services.
