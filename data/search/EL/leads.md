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
| River Basin Management Plans (2nd revision), economic analysis (deliverable P4.8) | https://wfdver.ypeka.gr/wp-content/uploads/2023/10/EL02_2REV_P4.8_Oikonomiki-Analisi.pdf (EL02; other districts: same path with EL01…EL14; EL01, EL03 found there, EL06 Attica not: HTTP 404 on 2026-12-21) | 2026-12-21 | usable | Table 4-4 "Απολήψεις ανά πάροχο και χρήση, 2020" gives each water provider (DEYA or municipality) its drinking-water abstractions split into surface (ΕΠΙΦΑΝΕΙΑΚΑ ΥΣ) and groundwater (ΥΠΟΓΕΙΑ ΥΣ), with water-body codes. That is a share per municipality, so >50% sets the category. Used for Achaea (EL02, pdf p.43-46). EL01 (Western Peloponnese) has the same table (pdf p.39-43). Next: run it for every district; check that each provider is the municipality's utility (some districts list only part of their providers). Year 2020: check for later changes (e.g. new dams). The groundwater-classification deliverable P4.3 is over 10 MB. |
| OpenHi.net | https://openhi.net/en/ | 2026-12-10 | no source type | Hydrometric and water-quality stations on rivers and lakes. Nothing about drinking-water supply. |
| EDEYA website | https://www.edeya.gr/ | 2026-12-10 | no source type | Union of the municipal utilities: news and a link to YDOR. Use its member list to find each DEYA's own site. |
| EEA / WISE / EIONET | https://water.europa.eu/ | earlier | wrong level | EU-wide portals; no per-municipality source for Greece (see potential_sources.md, section 1). |
| EYATH annual report 2025 | https://investors.eyath.gr/wp-content/uploads/2026/09/CP269626CH-EYATH-ESG-Annual-Report_2025_GR_Sep2026.pdf | 2026-12-11 | usable | Thessaloniki (EYATH): Aliakmonas surface water is the main source (p.76); municipalities in its water-supply area (p.20). www.eyath.gr rate-limits automated fetches. |
| National register of water-abstraction points (ΕΜΣΥ), public ArcGIS service | http://lmt.ypeka.gr/public_view.html (layer `http://lmt.ypeka.gr/arcgis/rest/services/EMSIes/Idrolipsies_for_map_symbol_Service/FeatureServer/0`) | 2026-12-21 | partial | 159,749 points with kind (Γεώτρηση, Πηγάδι, Πηγή, Ποτάμι, Λίμνη…), ownership (Ιδιωτικό/Δημοτικό/Δημόσιο), active status and dimos; no use field (drinking vs irrigation), 87% `Pending`, annual volume mostly empty. Tested 2026-12-21 on known cases: municipal/public points are almost all boreholes even where the main source is surface (Athens: no EYDAP reservoir; Heraklion: no Aposelemis dam; Patras: 130 boreholes, 1 river intake; Thessaloniki: none). A list of small intakes, not shares: do not set a category from it alone. Greek text in `where` fails; use `groupByFieldsForStatistics` with `where=1=1` (all 4,301 groups come in one response). |

## What this means for the search

- No open national table gives the source per municipality. Search per municipality (`units/EL.csv`, 333 dimoi),
  largest first, starting with the DEYA's own site ("Ύδρευση", "πηγές υδροδότησης", "γεωτρήσεις", "πηγές").
- Attica: EYDAP's statement plus its served areas (above).
- Thessaloniki: EYATH (https://www.eyath.gr/), Aliakmonas river and boreholes; check its own shares.
- Check the River Basin Management Plans first if you have time left: they could cover the whole country at once.
