# Greece (EL): dataset leads

Discovery question used: "Which datasets or registers identify the drinking-water source (groundwater, river, which
river) per municipality, utility or supply zone, covering the whole country?" Candidates from an independent chat
answer (2026-12-10) plus the maintainer's earlier notes; each opened and checked by the maintainer on 2026-12-10.

| Lead | URL | Checked | Verdict | What it gives |
|---|---|---|---|---|
| EDEYA YDOR dashboard | https://ydor.edeya.gr/dashboard | 2026-12-10 | login | Redirects to a sign-in page. The full system (supply zones, sources) needs an account: ask EDEYA (see "Needs a human" in ASSIGNMENTS.md). |
| EDEYA YDOR public water-quality view | https://ydor.edeya.gr/labcheck/view | 2026-12-10 | partial | No login. JSON behind it: `https://ydor.edeya.gr/edeyaapi/api/orgs/allWithSamplingPlaces` (91 utilities, mostly DEYAs) and `https://ydor.edeya.gr/edeyaapi/api/samplingPlace/getByOrgId?orgId=<id>` (about 10,300 sampling points with area = settlement and point name). No source-type field and no supply zones (`waterZone` is empty). Useful as each DEYA's list of served settlements; a few point names name the intake ("Γεώτρηση F21", "Πηγή …"), which is a list of intakes, not a majority. |
| EYDAP open data hub | https://opendata.eydap.gr/new_connections.php?lang=EN | 2026-12-11 | usable | Athens (EYDAP) only, CC BY 4.0. No source type, but the connections search (needs a browser: date form) lists every area served, by name and postcode. Used with the EYDAP "mainly surface water" statement. |
| EYDAP water supply system | https://www.eydap.gr/TheCompany/Water | earlier | usable | EYDAP's description of its sources (Mornos, Evinos, Yliki, Marathonas reservoirs), "mainly" surface water. Apply to the areas EYDAP serves (bulk-supplier rule in CONTRIBUTING.md). |
| Ministry water geoportal (WFD) | https://wfdver.ypeka.gr/en/geoportal-en/ | 2026-12-10 | wrong level | River basins, water bodies and drinking-water protected areas (WFD Article 7) as WMS/WFS. Does not say which municipality a water body supplies; matching by location would be a buffer. |
| River Basin Management Plans (2nd revision), economic analysis | https://wfdver.ypeka.gr/wp-content/uploads/2023/10/EL02_2REV_P4.8_Oikonomiki-Analisi.pdf (EL02; all 14 district PDFs are listed in `EL/rbmp_extract.py`, file names differ: P4.8, P6.8, P6_8, Economic_Analysis) | 2026-12-21 | usable | Each plan's table of drinking-water abstractions per provider (DEYA or municipality), 2020 (EL06, EL07, EL10: 2021), split into surface (ΕΠΙΦΑΝΕΙΑΚΑ ΥΣ), groundwater (ΥΠΟΓΕΙΑ ΥΣ) and, in EL14 (Aegean islands), desalination and shipped-in water. EL06/EL07 Table 4.3-3 also gives each provider's purchases from EYDAP. `EL/rbmp_extract.py` reads all 14 tables into `EL/rbmp_units.csv` (one row per municipality and provider, with quotes); `EL/rbmp_region.py` writes a region's search file from it. Not in the tables: Komotini, Didymoteicho, Rigas Feraios, Platanias, West Lesvos, Paxoi, Mount Athos; Kefalonia's and Corfu's DEYAs are listed by island, not by municipality. Coastal water bodies (codes with C) are not said to be desalination. |
| OpenHi.net | https://openhi.net/en/ | 2026-12-10 | no source type | Hydrometric and water-quality stations on rivers and lakes. Nothing about drinking-water supply. |
| EDEYA website | https://www.edeya.gr/ | 2026-12-10 | no source type | Union of the municipal utilities: news and a link to YDOR. Use its member list to find each DEYA's own site. |
| EEA / WISE / EIONET | https://water.europa.eu/ | earlier | wrong level | EU-wide portals; no per-municipality source for Greece (see potential_sources.md, section 1). |
| EYATH annual report 2025 | https://investors.eyath.gr/wp-content/uploads/2026/09/CP269626CH-EYATH-ESG-Annual-Report_2025_GR_Sep2026.pdf | 2026-12-11 | usable | Thessaloniki (EYATH): Aliakmonas surface water is the main source (p.76); municipalities in its water-supply area (p.20). www.eyath.gr rate-limits automated fetches. |
| National register of water-abstraction points (ΕΜΣΥ), public ArcGIS service | http://lmt.ypeka.gr/public_view.html (layer `http://lmt.ypeka.gr/arcgis/rest/services/EMSIes/Idrolipsies_for_map_symbol_Service/FeatureServer/0`) | 2026-12-21 | partial | 159,749 points with kind (Γεώτρηση, Πηγάδι, Πηγή, Ποτάμι, Λίμνη…), ownership (Ιδιωτικό/Δημοτικό/Δημόσιο), active status and dimos; no use field (drinking vs irrigation), 87% `Pending`, annual volume mostly empty. Tested 2026-12-21 on known cases: municipal/public points are almost all boreholes even where the main source is surface (Athens: no EYDAP reservoir; Heraklion: no Aposelemis dam; Patras: 130 boreholes, 1 river intake; Thessaloniki: none). A list of small intakes, not shares: do not set a category from it alone. Greek text in `where` fails; use `groupByFieldsForStatistics` with `where=1=1` (all 4,301 groups come in one response). |

## What this means for the search

- Done (2026-12-21): every region has a search file. The river basin plans (`EL/rbmp_extract.py`,
  `EL/rbmp_region.py`) set 308 of 333 municipalities, 94% of the population. Attica and Thessaloniki also used the
  EYDAP and EYATH statements.
- **Further refinement: search the 25 municipalities that are left one by one**, largest first, starting with the
  DEYA's or the municipality's own site ("Ύδρευση", "πηγές υδροδότησης", "γεωτρήσεις", "αφαλάτωση"). The region-wide
  sources have nothing more to give for them. Each region's README gives the reason for each one.
  - needs check, shares unknown: Kifisia (EL-4605), Pylaia-Chortiatis (EL-0712), Delta (EL-0704),
    Oraiokastro (EL-0714), Alexandreia (EL-0802, plan figures do not add up), Metsovo (EL-1807).
  - needs check, coastal water body as main source (the plan does not say it is desalinated; check for desalination
    plants): Argostoli (EL-3501), Lixouri (EL-3502), Sami (EL-3503), Ithaca (EL-3401), Skyros (EL-2908),
    Alonnisos (EL-2502), Hydra (EL-5202).
  - no source found (provider not in any plan, or nothing stated): Komotini (EL-0101), Thermaikos (EL-0705),
    Lagkadas (EL-0709), Chalkidona (EL-0713), West Lesvos (EL-5302), Agia Varvara (EL-4702), Volvi (EL-0703),
    Didymoteicho (EL-0302), Platanias (EL-7406), Rigas Feraios (EL-2405), Paxoi (EL-3202), Mount Athos (EL-9901).
- Rows set from the plans (notes start `region-wide: RBMP`) can also be checked one by one later: the figures are
  for 2020/2021 abstractions, and water bought from another provider is only in the plans for EL07 (EYDAP).
