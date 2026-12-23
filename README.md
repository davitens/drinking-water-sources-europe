# Drinking Water Sources of Europe

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25192249.svg)](https://doi.org/10.5281/zenodo.25192249)
[![Data: CC BY 4.0](https://img.shields.io/badge/data-CC%20BY%204.0-lightgrey.svg)](data/LICENSE)
[![Code: MIT](https://img.shields.io/badge/code-MIT-lightgrey.svg)](LICENSE)

A living, open map of where Europe's drinking water comes from (groundwater, bank filtration, surface water or
desalinated seawater) for every municipality or supply zone, with the official source behind every value.

<!-- area-done -->**Europe done: 89% of the surface** has a sourced value (95% of the population); the rest shows a labelled average or no data yet. Updated automatically after every merged region.<!-- /area-done -->

![Map](output/map_europe_lau.png)

## A living dataset

Water utilities, regulators and statistical offices publish where their water comes from, but in thousands of
reports, registers and web pages, in dozens of languages. This repository turns them into one map and keeps it
current. It is built so that new and updated values can flow in continuously:

1. **A shared search protocol.** [CONTRIBUTING.md](CONTRIBUTING.md) and [data/search/BRIEF.md](data/search/BRIEF.md) say
   exactly what counts as a source, how a category is decided and what each row must record. Anyone can follow it,
   by hand or with an AI agent that searches and reads the sources for them.
2. **A source on every row.** Each value names its source and links to the official page, file or table, so it
   can be checked by anyone; values from registers, statistics and averages also give the figures they rest on.
3. **Automatic checks.** Every pull request that adds data is validated automatically (columns, allowed values, a
   source and URL on every value).
4. **Automatic rebuild.** After each merge, the map, the coverage figures and the progress line above update
   themselves.
5. **Citable versions.** Releases are archived on Zenodo with a DOI, so a study can cite the exact version it used.

The categories, the rules and the precedence between sources are set by the authors and change only through reviewed
pull requests. To contribute, see the [prompt guide](#contribute-prompt-guide-for-your-agent) below,
[CONTRIBUTING.md](CONTRIBUTING.md) and [data/search/ASSIGNMENTS.md](data/search/ASSIGNMENTS.md).

## Categories

Each area gets one of five categories:

| Category | Meaning |
|---|---|
| Groundwater | Wells, boreholes and springs |
| Bank filtration | Wells next to a river or lake that draw river water through the bank (Ranney wells included) |
| Surface water | Rivers, lakes, reservoirs; river water infiltrated into an aquifer (artificial recharge) also counts here |
| Mixed | No single kind supplies more than 50% |
| Desalinated seawater | Seawater or brackish water through desalination plants |

Grey areas have no value yet. Paler shading marks an average, not a sourced value.

## Contribute: prompt guide for your agent

The quickest way to add a region is to let an AI agent do the searching under the protocol (Claude Code, or another
agent that can browse the web, run Python and use git). Copy this prompt into your agent and follow its pull
requests:

```text
You are contributing to the open dataset "Drinking Water Sources of Europe":
https://github.com/davitens/drinking-water-sources-europe

1. Clone the repository. If you cannot push branches to it, fork it and open your pull requests from the fork.
2. Read, in this order: CONTRIBUTING.md, data/search/ASSIGNMENTS.md, data/search/BRIEF.md and README.md.
   Follow them exactly; they override anything in this prompt.
3. Pick the country or region that adds the most population still without a sourced value (CONTRIBUTING.md,
   section 1) and claim it with a draft pull request before you search.
4. For every municipality, find the official source (supply register, utility, regulator, water plan) that states
   its main drinking-water source. Record the category, the evidence and the URL of the source.
   Never guess and never infer from location: a municipality without a source stays "no source found".
5. Check your file with `python data/search/validate_countries.py <STEM>`, mark the pull request ready and finish
   it as CONTRIBUTING.md says.
6. Remove your worktree, check for rule changes, and go on with the next region until none is left or I stop you.

After each pull request, tell me: the region, the number of municipalities per status and per category, and the
main sources you used.
```

To work on one place only, replace step 3 with, for example: `Work only on Portugal, region PT11 (Norte).`
Check first that nobody has an open pull request for it (titles start with `[PT]`).

## Rules

- **Every value has a source.** Each row names the source it rests on and the URL of the official page, file or table
  it was taken from; register, statistics and average rows also give the shares or intake counts. For values from a
  search or a utility's statement the released `evidence` is empty: the statement itself is in the working search
  tables under `data/search/`, which are not part of the released dataset (`data/LICENSE`).
- **Originals first, averages only where labelled.** Every row has a `value_type`: `original` when it is a measurement
  for the municipality or zone, or `average` when a national or regional figure is applied to it. Averages fill only the
  municipalities with no original value, and each average row says in its `averaging` column how it was made. Averages
  are never spread into a municipality that has its own value.
- **No buffers and no gap filling.** Nothing is interpolated, and no area is extended by distance. Where neither an
  original nor an average exists, the area stays grey.
- **Majority rule.** The kind above 50% of the supply wins; otherwise "Mixed". Where only intake counts are known (Spain),
  a network takes a kind only when all its intakes are of that kind.
- **Supply first.** A source that says which water reaches an area beats one that only says where water is abstracted.
  Order of precedence in `scripts/build_map.py`: supply registers, then city or utility statements, then abstraction statistics,
  then averages.

## Coverage

Counted on the GHS-POP 2020 1 km grid, in the dataset scope (EU27, United Kingdom, Switzerland, Norway, Iceland,
Liechtenstein, Western Balkans). The progress line at the top is rebuilt after every merge and is always current.

Per country, `data/coverage.csv` gives the municipalities and population (LAU 2021) with an original value and with an
average, and in the `grid_population*` columns the same on the GHS-POP 2020 1 km grid. The grid figures include
Iceland, the Azores, Madeira, the Canary Islands and the part of Cyprus east of 33° E, which lie outside the map extent.

## Sources of original values

| Country | Source | Unit | Kind of evidence | Areas typed |
|---|---|---|---|---|
| France | [SISE-Eaux, Ministère de la Santé](https://www.data.gouv.fr/datasets/5cf8d9ed8b4c4110294c841d) (Licence Ouverte 2.0) | Commune | Supply: nature of the water in each distribution unit (UDI), linked to communes | 34,818 communes |
| Spain | [SINAC, Ministerio de Sanidad](https://sinac.sanidad.gob.es/CiudadanoWeb/ciudadano) | Municipality | Supply: intakes of each distribution network (a network with several kinds only through its operator's published majority, or its published shares, which type it Mixed) | 6,369 municipalities |
| Germany | [Regionaldatenbank, table 32211-01-02-4](https://www.regionalstatistik.de/datenbank/online/table/32211-01-02-4) | District (Kreis) | Abstraction by kind of water in the district, 2022 (average-like, ranks below supply) | 373 districts (10,945 municipalities) |
| Germany, 80 large cities | Utility pages, via the [Wikipedia list of German cities' supply](https://de.wikipedia.org/w/index.php?title=Liste_der_Trinkwasserversorgung_deutscher_Gro%C3%9Fst%C3%A4dte&oldid=266819220) | Municipality | Supply: utility statement | 80 cities |
| Poland | [GUS Bank Danych Lokalnych, subject P3928](https://bdl.stat.gov.pl/bdl/dane/podgrup/temat/9/220/3928) | Gmina | Abstraction for the public network by intakes in the gmina, 2023 | 2,348 gminas |
| England and Wales | [Environment Agency water resource zones](https://ckan.publishing.service.gov.uk/dataset/water-resource-zones168) + each company's WRMP24 | Water resource zone | Supply: sources of the zone from the company's plan | 60 of 112 zones |
| Netherlands | [RIVM Drinkwaterbronnen 2026](https://data.rivm.nl/geo/alo/wfs) | Supply area | Supply: areas by kind of source | Whole country |
| Denmark | [Schullehner 2022 supply areas](https://doi.org/10.22008/FK2/I5R1SS) (CC BY 4.0) + GEUS Jupiter waterworks | Supply area | Supply: water type of the waterworks linked to each area | 1,978 areas |
| Norway | [SSB KOSTRA table 11786](https://www.ssb.no/statbank/table/11786/) | Municipality | Supply: residents by main source of their waterworks | 361 municipalities |
| Switzerland | [trinkwasser.ch (SVGW)](https://trinkwasser.ch/karte) | Municipality | Supply: shares of spring, ground and lake water published by each supplier | 514 municipalities |
| Other countries | City or utility statements, one by one (`scripts/build_cities.py`) | Municipality | Supply: utility statement | 64 cities in 20 countries |

Abstraction statistics (Germany, Poland) say where water is taken, not where it is delivered. A district that imports
its water (Stuttgart drinks Lake Constance water) is typed by its own intakes unless a city statement overrides it.

## Averages

Averages apply only where no original value exists. Each one is a published national or regional split applied to every
municipality in that scope. Italy is the only country averaged by region; the others are national figures, so they say
nothing about a single municipality.

| Scope | Category | Figure used | Source | Year |
|---|---|---|---|---|
| Italy, 20 regions (`scripts/build_it_average.py`) | Groundwater, Surface water, Desalinated seawater or Mixed, per region | Region's split of 2020 drinking-water abstraction by kind of source (majority rule) | [ISTAT Censimento acque 2020, table 3](https://www.istat.it/tavole-di-dati/censimento-delle-acque-per-uso-civile-anno-2020/) | 2020 |
| Flanders (Belgium) | Surface water | 52.6% surface, 47.4% groundwater | [Flemish Environment Agency, via Belga](https://www.belganewsagency.eu/drinking-water-consumption-in-flanders-reaches-20-year-low) | 2023 |
| Wallonia (Belgium) | Groundwater | About 75% of water taken and distributed is groundwater | [Walloon government portal](https://wallonie.be/fr/demarches/sinformer-sur-le-controle-des-eaux-potables) | undated |
| Austria | Groundwater | About 55% groundwater, 45% springs | [BMLUK](https://www.bmluk.gv.at/themen/wasser/wasser-oesterreich/zahlen/grundwasser.html) | undated |
| Hungary | Groundwater | About 95% (an OECD figure of 40% conflicts) | [European Commission](https://environment.ec.europa.eu/topics/water/water-wise-eu/hungary_en) | undated |
| Slovakia | Groundwater | 83% groundwater, 17% surface water | [SHMU indicator](https://enviroportal.sk/indicator/detail?id=5713) | 2022 |
| Slovenia | Groundwater | 97.6% of water pumped | [World Water Day 2022 publication](https://www.lendava.si/Files/TextContent/76/1647944408893_sl-svetovni-dan-voda-2022.pdf) | 2020 |
| Croatia | Groundwater | Over 90% of abstraction (a national consultation gives 78%) | [ICPDR](https://www.icpdr.org/main/danube-basin/croatia) | undated |
| Bulgaria | Surface water | 71% surface water | [Danubis, citing ICPDR](https://sos.danubis.org/eng/country-notes/bulgaria/) | 2014 |
| Romania | Surface water | About 62% surface water | [Danubis](https://sos.danubis.org/eng/country-notes/romania/) | 2012 |
| Portugal | Surface water | 69.4% surface water (secondary source) | [APA figure quoted by CGD](https://www.cgd.pt/Site/Saldo-Positivo/Sustentabilidade/Pages/qualidade-da-agua.aspx) | 2020 |
| Greece | Groundwater | Qualitative: "dominant" (no percentage) | [OECD fact sheet](https://t4.oecd.org/environment/resources/financing-water-supply-sanitation-and-flood-protection-country-fact-sheet-greece.pdf) | undated |
| Czechia | Surface water | 49% groundwater, 51% surface (borderline) | [CSO 2019, quoted in a Zenodo paper](https://zenodo.org/records/7315226/files/OE_article_82125.pdf) | 2019 |
| Sweden | Mixed | 50% surface, 30% groundwater, 20% artificially infiltrated | [Svenskt Vatten VASS 2022](https://svensktvatten.se/globalassets/dokument/organisation--styrning/va-statistik/resultatrapport-vass-vattenverk2022.pdf) | 2022 |
| Luxembourg | Mixed | About 50% lake, 50% groundwater | [National drinking-water report 2015](https://eau.gouvernement.lu/dam-assets/publications/rapport-sur-la-qualit%C3%A9-de-l%27eau-potable/DIV-FinalRappIntern2015-CKR-180223-0-1.pdf) | 2015 |
| Lithuania | Groundwater | Qualitative: relies on groundwater, about 13% from unapproved wells | [European Commission](https://environment.ec.europa.eu/topics/water/water-wise-eu/lithuania_en) | undated |
| Estonia | Groundwater | Qualitative: the main source | [Ministry of Climate](https://www.kliimaministeerium.ee/en/water-forest-resources/water) | undated |
| Iceland | Groundwater | About 96% | [Náttúrufræðistofnun Íslands](https://en.ni.is/jord/vatn) | undated |
| Serbia | Groundwater | 73% of raw water, 27% surface | [Danubis](https://sos.danubis.org/eng/country-notes/serbia/) | undated |
| Finland | Groundwater | About 65%, including artificial recharge | [Finnish Water Utilities Association](https://www.vesi.fi/en/water-topics/where-does-tap-water-come-from/) | 2019 |
| Spain (all municipalities without a SINAC value) | Surface water | National: 66.4% surface, 24.3% groundwater, 9.3% other; no regional split found | [INE, ESSA 2022](https://ine.es/dyngs/Prensa/ESSA2022.htm) | 2022 |
| Switzerland (all municipalities without a trinkwasser.ch value) | Groundwater | About 80% groundwater with springs, about 20% lake | [BAFU](https://www.bafu.admin.ch/de/fakten-zum-schutz-des-grund-und-trinkwassers) | undated |
| Cyprus | Desalinated seawater | About 80% desalinated | [Water Development Department, via CNA](https://www.cna.org.cy/en/article/9955602/desalinated-water-covers-approximately-80-of-cyprus-total-water-needs-wdd-tells-cna) | 2026 |
| Malta | Desalinated seawater | 70% reverse osmosis, 30% groundwater | [Water Services Corporation, via The Malta Independent](https://www.independent.com.mt/articles/2025-04-17/local-news/PV-panels-at-Cirkewwa-Pembroke-RO-plants-to-provide-power-for-415-households-6736269470) | 2025 |

Several figures come from search summaries, not from the full document, and some are secondary (quoted by a news page or
an academic paper). The year column is the year of the figure, where the source gives one.

### Where no open per-area source was found

| Country | What exists |
|---|---|
| Ireland | EPA SAFER drinking-water file lists the source of every public supply, but the download needs a CAPTCHA; Wikipedia's split is not used |
| Latvia | No national split found (a climatechangepost page gives about 55% groundwater, not an official source) |
| Albania, North Macedonia, Kosovo | No national split found |
| Scotland | Scottish Water says groundwater supplies most customers (qualitative, no share), not used |
| Northern Ireland | NI Water's split is 99.4% surface water (government strategy), not yet placed: its polygons are not in the GISCO layer |
| Finland (regional) | National average only |
| Bosnia and Herzegovina, Montenegro | Figures exist (BHAS 2024, Monstat 2023) but the countries have no municipality polygons in the GISCO LAU layer |
| Brussels | Not split by source |
| Sweden, Czechia | Municipality registers not public; national figures only |
| EU | EEA reporting of large supply zones under the Drinking Water Directive; the EEA data services were down when last tried |

## Data files

All tables use GISCO LAU 2021 municipality codes (`country` + `lau_id`, joined as `GISCO_ID`, with GR written EL).

| File | Contents |
|---|---|
| `data/places_*_communes.csv` | One row per municipality: `country, lau_id, name, category, evidence, year, basis, source_url, value_type, averaging` |
| `data/places_it_average_communes.csv` | Italy by region, `value_type = average` |
| `data/places_national_average_communes.csv` | National or regional averages for the countries in the table above, `value_type = average` |
| `data/places_communes.csv.gz` | The value the map uses for every typed LAU unit, keyed by `GISCO_ID`, after the order of precedence below: the same fields plus, where known, the water body (`water_body`, `intake`, `water_body_lat`, `water_body_lon`). No geometry (see [Boundaries](#boundaries)); rewritten by `scripts/build_map.py` |
| `data/places_*_zones.gpkg` | Supply-zone polygons (GB, DK, NL) with the same fields, and the source and licence of the polygons (`boundary_source`, `boundary_licence`) |
| `data/places_{ba,gb}_search_zones.gpkg`, `data/places_{me,xk}_search_zones.csv` | Municipalities of the searches in countries without LAU units (Bosnia and Herzegovina, Scotland and Northern Ireland, Montenegro, Kosovo); the Montenegrin and Kosovar ones without geometry, keyed by the geoBoundaries ID (`lau_id`) |
| `data/coverage.csv` | Municipalities and population with an original value, and with an average, per country |
| `data/water_bodies.csv` | For surface-water, bank-filtration and mixed values: the river, lake or reservoir (`water_body`) or intake place (`intake`) named in that value's own evidence, keyed by municipality and source table; applied only when the map uses that table's value. Search files can carry the same in their own `water_body` columns, which take precedence |
| `data/water_body_gaps.csv` | Surface-water, bank-filtration and mixed values with no water body named yet, largest population first (rewritten by `scripts/build_map.py`) |
| `data/sources_manifest.csv` | Every cited source document with its retrieval date, HTTP status, SHA-256 and Wayback snapshot (see [Archived source documents](#archived-source-documents)) |
| `output/map_europe_lau.png` | The map; averages are drawn in paler shades of their category colour |

### Boundaries

The dataset holds no municipal boundaries. The GISCO LAU 2021 polygons may be used for non-commercial purposes under
the GISCO terms but not passed on, and the geoBoundaries layers used for Montenegro (ODbL 1.0) and Kosovo
(CC BY-SA 2.0) are share-alike, so neither can be part of a CC BY 4.0 dataset. To get the municipalities as polygons,
run

```bash
python scripts/attach_boundaries.py
```

It downloads the boundaries from GISCO and geoBoundaries, prints their terms and attribution, and writes
`data/places_communes.gpkg` (layer `communes`, with GISCO's `LAU_NAME` and `POP_2021`) and
`data/places_{me,xk}_search_zones.gpkg`. These files are for your own use under the boundaries' terms and are not
covered by the dataset's licence. The polygons of the other zone layers come from openly licensed sources and are in
the repository; each layer names its source and licence.

## Reproducing

Python 3.10+ with `geopandas pandas numpy rasterio matplotlib requests openpyxl`.

Each country script reads its raw files from `data/raw/<country>_<source>/` and writes its table to `data/`. Most
scripts download their raw files when they are missing. The raw files are not in the repository; the docstring at the
top of each script says where they come from.

```bash
python scripts/build_fr.py
python scripts/build_es.py fetch 8 28      # province codes; slow, the SINAC pages are fetched one by one
python scripts/build_es.py parse
python scripts/build_de.py
python scripts/build_de_cities.py
python scripts/build_pl.py
python scripts/build_gb.py
python scripts/build_nl.py
python scripts/build_dk.py
python scripts/build_no.py
python scripts/build_ch.py
python scripts/build_cities.py
python scripts/build_it_average.py
python scripts/build_national_average.py
python scripts/build_map.py
python scripts/attach_boundaries.py          # optional: the tables joined to their boundaries, for local use
```

Shared inputs, also not in the repository:

| Path | Source |
|---|---|
| `data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp` (downloaded by `scripts/build_map.py` and `scripts/attach_boundaries.py` when missing, not redistributed) | [Eurostat GISCO, Local Administrative Units 2021](https://ec.europa.eu/eurostat/web/gisco/geodata/statistical-units/local-administrative-units) |
| `data/inputs/ne_admin1_europe.gpkg` (in the repository, European countries only) | [Natural Earth 1:10m admin 1](https://www.naturalearthdata.com/downloads/10m-cultural-vectors/10m-admin-1-states-provinces/), used for the land mask and borders |
| `data/inputs/ghs_pop_2020_europe.tif` (in the repository, cut to the map extent, float32) | [JRC GHS-POP R2023A, 2020, 30 arc-seconds](https://human-settlement.emergency.copernicus.eu/download.php?ds=pop) |
| `data/inputs/ghs_pop_2020_{iceland,azores,madeira,canaries,cyprus_east}.tif` (in the repository, float32 rounded to 0.1 person) | The same product, `GHS_POP_E2020_GLOBE_R2023A_4326_30ss_V1_0.tif`, read from the JRC's own copy on AWS Open Data (`s3://jrc-ghsl/ghs-pop/r2023a/4326/30asec/2020/`, [registry](https://registry.opendata.aws/ghs-pop/)) and cut to the extents in `OUTER_REGIONS` of `scripts/build_map.py`: the parts of the scope outside the map extent, counted in the statistics but not drawn |
| `data/external/points_dk_jupiter.parquet` | Active waterworks with GW/SW water type from the [GEUS Jupiter](https://www.geus.dk/produkter-ydelser-og-faciliteter/data-og-kort/national-boringsdatabase-jupiter) WFS |
| `data/raw/de_regionalstatistik/32211-01-02-4_2022.txt` | Transcribed from the Regionaldatenbank page above; the table download needs an account |
| `data/raw/it_istat/Istat_Tavole_Censimento_acque_2020-21122022.xlsx` | [ISTAT Censimento delle acque per uso civile 2020](https://www.istat.it/tavole-di-dati/censimento-delle-acque-per-uso-civile-anno-2020/) |

## Archived source documents

Every document cited in a `source_url` field is archived with its SHA-256 fingerprint by `scripts/archive_sources.py`:

```bash
python scripts/archive_sources.py                 # fetch what is not archived yet, request Wayback snapshots
python scripts/archive_sources.py --retry-failed  # try the failed URLs again
python scripts/archive_sources.py --pack          # zip data/sources_archive/ for the Zenodo deposit
```

The script reads the search tables (rows with status `found`) and the register, statistics and average tables, and
fetches each distinct URL once, one request at a time per host, at least two seconds apart, with a User-Agent that
names this repository and honouring robots.txt. The Spanish values cite SINAC's search form, which answers only POST
requests, so the pages behind them are taken from the cache of `scripts/build_es.py fetch`. For each URL the Wayback
Machine is asked for a snapshot (a capture from the last year, else Save Page Now). A host that stops answering
(some block an address after a few hundred requests) is left for the next run, and an interrupted run goes on where it
stopped. Anonymous Save Page Now takes about half a minute per page, so the snapshots take a day or more; keys in
`SPN_ACCESS_KEY` and `SPN_SECRET` allow more.

`data/sources_manifest.csv` (in the repository) has one row per URL, and per cached SINAC page:

| Column | Contents |
|---|---|
| `url` | The address as cited (for SINAC, with the municipality in brackets) |
| `method` | `GET`, or `POST (cache)` for the SINAC pages |
| `retrieved_utc` | Retrieval time, UTC (for cached pages, the time the page was saved) |
| `result` | `archived`, `http_error`, `network_error`, `robots_disallowed`, `too_large`, or `pending` (not tried yet) |
| `http_status`, `final_url`, `content_type`, `size_bytes` | Response status, address after redirects, media type, size of the body |
| `sha256`, `file` | Fingerprint of the body and its file in the archive, `files/<sha256><ext>` |
| `note` | Errors and remarks (e.g. a certificate that could not be verified) |
| `wayback_url`, `wayback_note` | Wayback Machine snapshot, or why there is none |
| `cited_in` | The data files that cite the URL |

URLs that could not be retrieved stay in the manifest with their status. The documents themselves (`data/sources_archive/`,
not in the repository: they are large and belong to their publishers) are published as a separate Zenodo deposit,
*Drinking Water Sources of Europe: archived source documents* (DOI added here once deposited), with the zip made by
`--pack`; check a file with `sha256sum`. They keep their publishers' terms; the dataset's CC BY 4.0 licence does not cover them.

## Adding a country, a city or an average

- A country table is a CSV `data/places_<cc>_communes.csv` with the columns above, or a zone GeoPackage
  `data/places_<cc>_zones.gpkg`. Name the file `..._withdrawal_communes.csv` if it gives abstraction by location rather
  than supply, so that supply sources win over it. Name it `..._average_communes.csv` and set `value_type` to `average`
  if it is an average.
- A single city goes in the list in `scripts/build_cities.py`: the LAU units it covers, the category, the wording it rests on
  and the URL.
- A national or regional average goes in the list in `scripts/build_national_average.py`, with its figure and URL.

## Licence and citation

The data (`data/`, `output/`) are licensed under [CC BY 4.0](data/LICENSE) and the code under the [MIT licence](LICENSE).
Cite the dataset as given in [CITATION.cff](CITATION.cff) (GitHub's "Cite this repository" button).

Each source keeps its own licence (Licence Ouverte 2.0 for France, CC BY 4.0 for the Danish supply areas, the
statistical offices' terms for Germany, Poland and Norway, and so on); the terms found for each source are in
`data/search/<CC>/reuse.csv`. Cite the original source given in `source_url` when you use a value. The municipal
boundaries (© EuroGeographics for the administrative boundaries) are not part of the dataset: the GISCO terms allow
non-commercial use only and no redistribution, so `scripts/attach_boundaries.py` joins them on your side (see
[Boundaries](#boundaries) and [data/LICENSE](data/LICENSE)).
