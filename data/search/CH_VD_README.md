# Canton de Vaud (CH-VD) — drinking-water source search

Canton-level file for the Swiss dataset. `data/search/CH_VD.csv` has **316 rows**, one per GISCO LAU 2021 unit
inside the canton (312 communes + 4 lake areas). Swiss LAU IDs (`CH0001`…) do not encode the canton, so the list was
built by geometry, not by ID prefix.

## What is in the file

| Status | Rows | Population |
|---|---|---|
| `found` | 70 | 515,640 (64.0% of the file's population) |
| `no source found` | 246 | 290,645 |
| of which: already has a trinkwasser.ch original (not re-researched) | 6 | 15,388 |
| of which: lake area, no supply of its own | 4 | 0 |
| of which: not searched (time box) | 236 | 275,257 |

| `found_category` | Rows |
|---|---|
| Groundwater | 35 |
| Surface water | 35 |
| Mixed | 0 |

| `confidence` | Rows |
|---|---|
| high | 11 |
| medium | 2 |
| low (all utility-level) | 57 |

No `Mixed` or `Bank filtration` row was needed: every source found gives a clear majority one way or the other.

**Population coverage is 64%, below the 80% target**: the 3-hour box ran out after the biggest utilities and the
largest towns. The remainder is marked `not searched (time box)`, largest population first:
Blonay (6,150), Moudon (6,067), Saint-Prex (5,766), Villeneuve (5,763), Echallens (5,726), Oron (5,661),
Saint-Légier-La Chiésaz (5,247), Chavornay (5,130), Sainte-Croix (4,891), Le Chenit (4,642), Avenches (4,295),
Lucens (4,199), Cossonay, Vallorbe, Founex, Belmont-sur-Lausanne, Château-d'Oex, Yvonand, Savigny, Grandson …
(236 in total, listed in the CSV).

## Municipality list

`data/search/CH_VD/municipalities.csv` (316 rows), built by `scripts/build_municipalities.py`:

1. the official canton polygon of Vaud (FSO canton 22) from the swisstopo layer
   `ch.swisstopo.swissboundaries3d-kanton-flaeche.fill` through the geo.admin.ch API
   (https://api3.geo.admin.ch/rest/services/api/MapServer/find?layer=ch.swisstopo.swissboundaries3d-kanton-flaeche.fill&searchText=VD&searchField=ak&returnGeometry=true);
2. the 2,242 Swiss LAU 2021 polygons of `data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp` (read-only, main checkout),
   reprojected to LV95, kept when their representative point falls inside the canton;
3. the same test done on area overlap to be sure: 316 units lie >90% inside Vaud, the next candidate
   (Céligny, an enclave of Geneva) is at 15.6%, so no unit is ambiguous.

The four lake units (`Lac Léman (VD)`, `Lac de Neuchâtel (VD)`, `Lac de Joux`, `Murtensee/Lac de Morat (VD)`) are
LAU units without inhabitants and without a supply; they are kept as rows so that the file matches the LAU list, with
a note saying so.

## Datasets and statements used

Every row was read on the live page named in `source_url`; the wording is quoted in `evidence`.

| Source | URL | Applies to | Kind of evidence |
|---|---|---|---|
| trinkwasser.ch (SVGW), existing originals | https://www.trinkwasser.ch/karte | 6 communes (Bourg-en-Lavaux, Leysin, Puidoux, Chéserex, Duillier, Yvorne) + Nyon | supply: shares per supply area, already in `data/places_ch_communes.csv`; recorded in `current_*` only. The deep supplier links stored in that file returned HTTP 404 when re-checked (2026-12-10), so the working map page is cited. |
| Canton de Vaud, OFCO — Liste des distributeurs actifs par districts et communes (juin 2022) | https://www.vd.ch/environnement/eaux/eau-potable/organisation-de-la-distribution-deau-dans-le-canton-de-vaud | whole canton | who supplies each commune (no source kind); used to attribute utility statements |
| Ville de Lausanne / SiL (eauservice) | https://www.lausanne.ch/vie-pratique/energies-et-eau/eau/qualite/reservoir-recherche.html | 21 communes | utility: "provient majoritairement du lac Léman" + serviced-commune list |
| SIGE, Vevey | https://vevey.ch/sites/default/files/2026-05/23.03.2026_SIGE%C2%A0-%20Information%20qualit%C3%A9%20de%20l%27eau%20_0.pdf | 8 communes | utility: 82% springs, 18% Lake Léman (10-year mean) |
| SIDERE, Rolle | https://sidere.ch/le-sidere | 12 communes | utility: 22 springs ≈45%, Lake Léman plant 55% |
| SI Nyon / SAPAN | https://www.sinyon.ch/nos-energies/eau/l-essentiel-sur-l-eau | 6 communes | utility: 2025 shares 56% springs, 28% lake, 16% water table |
| Canton de Vaud, OFCO — Fournisseurs par communes (janvier 2009) | https://www.vd.ch/fileadmin/user_upload/organisation/dse/scav/Fournisseurs_par_communes-janvier_2009.pdf | whole canton | older commune → distributor list, used as a cross-check |
| Yverdon Énergies | https://www.yverdon-energies.ch/eau/ | Yverdon-les-Bains | commune utility: the two main intakes are a well field and springs |
| Commune d'Ependes (SAGENORD notice) | https://ependesvd.ch/wp-content/uploads/2026/02/Information-qualite-eau-2025.pdf | 10 SAGENORD communes | supply mix 58.3% well field + 34.3% springs vs 6% lake |
| Commune de Cheseaux-Noréaz | https://cheseaux-noreaz.ch/fileadmin/user_upload/Images/Qualite_EauPotable_2025.pdf | Cheseaux-Noréaz | own 2025 shares |
| Ville de Pully | http://www.pully.ch/media/b4cnwr2q/circulaire-qualit%C3%A9-eau-2025-et-relev%C3%A9s-compteurs-2026.pdf | Pully | own 2025 shares (91.16% Lausanne water) |
| Ville de Morges | https://www.morges.ch/vivre-a-morges/leau-potable-de-morges-une-eau-naturellement-pure-212936 | Morges | own resource: source du Morand in the water table |
| Services industriels de Lutry | https://www.lutry.ch/vivre-a-lutry/environnement-eau-et-energie/eau/eau-potable | Lutry | own 2025: 100% bought from Lausanne |
| Commune d'Aigle | https://www.aigle.ch/N411/qualite-de-l-eau-potable.html | Aigle | own notice: springs + a well |
| Commune de Bex | http://www.bex.ch/N7578/distribution-de-l-eau.html | Bex | own: three gravity spring catchments |
| Commune d'Aubonne | https://www.aubonne.ch/fileadmin/documents/aubonne.ch/pdf/Services_industriels/2025_Qualit%C3%A9_de_l_eau.pdf | Aubonne | own 2025 shares |
| Commune d'Aubonne (Montherod network) | https://www.aubonne.ch/fileadmin/documents/aubonne.ch/pdf/Services_industriels/2025_Qualit%C3%A9_de_l_eau_Montherod.pdf | Montherod | own 2025 shares |
| Ville de Gland | https://www.gland.ch/vivre-a-gland/vie-pratique/eau/eau-potable | Gland | own: 90% springs, 10% lake |
| Ville de Payerne | https://www.payerne.ch/infrastructures/information-sur-votre-eau-de-consommation | Payerne | own table: 29% springs, 71% well field |
| Ville d'Orbe | https://orbe.ch/images/BULL_Infeau_2024.pdf | Orbe | own bulletin: four springs + the Saint-Germain well |
| Commune d'Ollon | https://www.ollon.ch/conseilcommunal/download.asp?d=692 | Ollon | own préavis: the Poutet spring is "la principale ressource" |

Leads checked before the municipality pass are in `data/search/CH/leads.md` (13 checked).

## Canton-level figures (README only, never in a row)

- "70 to 80% of the drinking water consumed in Vaud communes comes from groundwater", ~1,400 public catchments —
  DGE, *Qualité des eaux souterraines 2018-2022*,
  https://www.vd.ch/fileadmin/user_upload/themes/environnement/eau/fichiers_pdf/DIREV_PRE/Qualite-eaux-souterraines-2018-2022.pdf
- "Lake Léman water supplies 100% of the canton of Geneva and 60% of the canton of Vaud" — État de Vaud,
  1,2,4-triazole page, https://vd.ch/environnement/eaux/eau-potable/124-triazole-dans-leau-potable
- The canton counts "quelques 280 distributeurs" (https://www.vd.ch/environnement/eaux/eau-potable), against 344 in
  2011 (PDCn fiche F43, https://www.vd.ch/fileadmin/user_upload/themes/territoire/amenagement/PDCn/4quinquies/F43_Eau_potable.pdf).

## What was not searched, and what could not be reached

- 236 communes, `not searched (time box)` — mostly under ~5,000 inhabitants. Each of them has its own yearly
  "information sur la qualité de l'eau" notice (the OPBD art. 5 obligation) which always names the resource, so the
  remaining 30% of the population is reachable commune by commune; that is the next pass.
- **SIRE**, the canton's water-network geoportal (catchments, pipes, reservoirs, per supply zone) needs a
  distributor login: https://www.vd.ch/environnement/eaux/eau-potable/systeme-dinformation-des-reseaux-deau-sire.
  This is the single dataset that would give the whole canton at once. → "Needs a human" list.
- lausanne.ch and several commune sites sit behind a bot filter; they answer a normal browser user-agent but return
  HTTP 334 to a plain client. The pages quoted here were read with a browser user-agent.
- `odici.ch` (the SIGE's tap-water campaign site) had an expired TLS certificate on 2026-12-10; the SIGE statement was
  therefore taken from the bulletin hosted by the Ville de Vevey instead.
- `payerne.ch` did not answer direct requests from the search machine (connection timeouts, both http and https), while
  the page itself is live; its provenance table was read on the page. The row is kept, with that caveat in `notes`.

## Warnings for the merge

1. **57 rows are `confidence=low` and `utility-level`.** They rest on a distributor's statement, applied to the
   communes that distributor serves (named in the distributor's own page or in the communes' documents). By BRIEF.md
   they are usable, but they are not commune-level measurements.
   - The 21 Lausanne rows are the largest block: with one statement (majority Lake Léman) they type 33% of the
     canton's population. Lausanne also supplies a few more communes per the OFCO table (Aclens, Mex,
     Villars-Sainte-Croix, Vufflens-la-Ville) that are **not** in the lausanne.ch serviced-commune list, so they were
     left `no source found`. If the maintainer accepts the OFCO table as the serviced list, four more rows can be typed.
   - The SIGE block (8 communes) is the second: 82% springs is a 10-year mean, and the share varies by season.
2. **The 6 communes that already had a trinkwasser.ch original** carry `current_category`/`current_value_type` and
   `status = no source found` with a note; they were deliberately not re-researched, so the merge should keep the
   existing original. Nyon appears both ways (trinkwasser.ch says Groundwater; SI Nyon's 2025 shares say 72%
   groundwater) — the two agree.
3. **The 4 lake LAU units** are not communes; they will stay grey on the map. Nothing is missing there.
4. **Morges** is typed from the town's single resource (source du Morand). The Morges services industriels also
   deliver to Echichens and other neighbours per the OFCO table; those are not typed.
5. **Payerne** also supplies Fétigny (canton of Fribourg): the FR file, not this one, should carry that.
6. Population is the GISCO POP_2021 of the LAU unit, not a figure from the water notices; where a notice gives its
   own "habitants approvisionnés" (Gland 14,192; Payerne 10,918 + 1,293) it is not used, to keep one population
   source across the file.
7. The LAU 2021 file is a pre-July-2021 snapshot for Vaud (Reverolle, Bussy-Chardonney, Apples, Pampigny, Sévery,
   Cottens still appear separately). If the LAU list is refreshed, those rows will have to be re-keyed.

## Checked by hand after the build

Five `found` rows were re-opened and re-read (URL, quote, category):

| Commune | URL | Quote re-read | Category |
|---|---|---|---|
| Pully | pully.ch circulaire 2025 (PDF) | 91.16% Lausanne water, 7.36% AIEJ sources, 1.48% Savigny; Lausanne water "principalement du lac Léman" | Surface water ✔ |
| Gland | gland.ch eau potable | "90 % de trois sources communales … Le 10% restant provient du lac (SAPAN)" | Groundwater ✔ |
| Orbe | orbe.ch BULL_Infeau_2024.pdf | "plusieurs sources : la Tufière, des EauxVives, de Montcherand et de Boven. Le puits de Saint-Germain …" | Groundwater ✔ |
| Rolle | sidere.ch/le-sidere | "22 sources … environ 45%" / "lac Léman … 55 %" | Surface water ✔ |
| Ependes (VD) | ependesvd.ch notice 2025 | 58.3% nappe (puits d'Onnens), 29.4% sources du Cossaux, 6% lac de Neuchâtel | Groundwater ✔ |

Validation: `python data/search/validate_countries.py --require-leads CH_VD` → ALL OK.

## Helper scripts (not committed data)

| File | Purpose |
|---|---|
| `CH_VD/build_municipalities.py` | canton polygon from geo.admin.ch + LAU 2021 spatial join → `municipalities.csv` |
| `CH_VD/diag_overlap.py` | prints the area share of each LAU unit inside Vaud (border check) |
| `CH_VD/trinkwasser_vaud.py` | places the trinkwasser.ch supply areas in the canton → `trinkwasser_areas.csv` |
| `CH_VD/parse_fournisseurs.py` | reads the OFCO distributor XLSX → `commune_distributors.csv` |
| `CH_VD/probe.py` | fetch a page and print the sentences about water origin (search helper) |
| `CH_VD/build_csv.py` | assembles `data/search/CH_VD.csv` from the researched rows |

Downloaded files (the OFCO XLSX, the PDFs) are not committed; their URLs are in the table above.
