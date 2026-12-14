# Canton du Valais / Kanton Wallis (CH-VS): drinking-water source search

Valais has no cantonal register of supply zones with their intakes, and no distributor list like Vaud's. This file is
built from three layers: [trinkwasser.ch](https://trinkwasser.ch/karte), where the participating suppliers publish the
origin of their water; the canton's own **register of public drinking-water catchments**, which lists per commune the
springs and wells that are tapped for drinking water (abstraction, not a supply mix); and the communes' and utilities'
own pages for the places where they state the origin in words.

`data/search/CH_VS.csv` has one row per Valais commune: **126 rows** (GISCO LAU 2021, built by spatial join, see
`CH_VS/municipalities.csv`).

## Counts

| Status | Rows | Population |
|---|---|---|
| `found` | 105 | 301,836 (87% of 345,525) |
| `needs check` | 1 | 16,842 (5%) |
| `no source found` | 20 | 26,847 (8%) |
| **total** | **126** | **345,525** |

| Category (`found` rows) | Rows |
|---|---|
| Groundwater | 105 |
| Surface water | 0 |
| Mixed | 0 |

| Confidence (`found` rows) | Rows |
|---|---|
| high | 19 |
| medium | 86 |
| low | 0 |

No Valais commune in this file is typed `Surface water`: every statement found (supplier splits, commune pages, the
cantonal catchment register) describes springs, wells or the Rhône aquifer. That is consistent with the canton's own
figure: "Elles assurent en Valais près de 90% de l'approvisionnement en eau potable" (groundwater covers nearly 90% of
the drinking-water supply), with "pas loin de trois mille sources d'intérêt public … directement captées" and "une
quarantaine de puits d'eau potable exploitant les eaux de la nappe phréatique du Rhône" — a cantonal figure for this
README, never a row. The lake-shore communes (Port-Valais, Vouvry, Saint-Gingolph, Villeneuve-side places) are the ones
where a surface-water intake would be plausible; none of them published one, and Vouvry and Saint-Gingolph are recorded
as `no source found` rather than guessed.

## Datasets used

| Dataset | URL | What it gave | Rows |
|---|---|---|---|
| trinkwasser.ch map and supplier pages (SVGW) | https://trinkwasser.ch/karte | Per supply area: spring / ground / lake / bought-in percentages published by the supplier. 83 areas with a complete reading fall in 22 of the 126 communes. | 17 `found`, 1 `needs check` |
| Canton du Valais — Résurgences, captages et installations d'alimentation artificielle, layer `Sources_Public` (SEN; opendata.swiss, metadata record `13c8d6a0-0e83-4971-a976-4be0865d873c`) | https://www.geocat.ch/geonetwork/srv/api/records/13c8d6a0-0e83-4971-a976-4be0865d873c/formatters/vs_full_fr?language=fre | 3,324 points; filtered to `USAGE_FR = "Alimentation en eau potable"` and `tapped = Y` (2,659) this lists, per `COMMUNE_NOM`, the commune's tapped springs (`TYPE_FR = Source`) and pumping wells (`Puits`). 105 of the 126 communes have at least one. | 82 `found` |
| Ville de Sion — Eau de Sion (OIKEN), Origine | https://www.eaudesion.ch/origine | "sources de montagne 80%", "nappe phréatique plaine du Rhône 20%" | Sion |
| Ville de Martigny — Eau | https://www.martigny.ch/fr/votre-quotidien/eau-energie-environnement/eau-134/ | "L'eau de Martigny provient de sources de haute qualité" | Martigny |
| Ville de Monthey — Informations sur l'eau potable | https://www.monthey.ch/N1578/informations-sur-l-eau-potable.html | "En moyenne annuelle, la part provenant des sources est de 50% et la part provenant du mélange puits/Bex est de 50%" | Monthey |
| Commune de Conthey — Eau potable | https://www.conthey.ch/fr/administration/services-techniques/infrastructures-et-equipements/eau-potable-8215/ | "notre réseau dépendait d'une seule source principale … source de Glarey … source de Motelon" | Conthey |
| Gemeinde Visp — Wasserversorgung | https://www.visp.ch/de/leben-wohnen/energie-wasserversorung/wasserversogung | "Quellfassungen im Baltschiedertal und den Grundwasserbrunnen im Chatzuhüs-Hoobrunnu" | Visp |
| Commune de Saxon — Information sur la qualité de l'eau potable (situation au 15 septembre 2026) | https://www.saxon.ch/information-sur-la-qualite-de-leau-potable/ | "70% de l'eau potable provient des sources de montagne, 15 % provient de la station de pompage du Vacco et 15 % provient de l'interconnexion avec le réseau de Riddes" | Saxon |

### Why 82 rows rest on an abstraction register

The canton's `Sources_Public` layer is the only open per-commune source in Valais, but it is an **abstraction**
register: it says which springs and wells in a commune are tapped for drinking water, not how much of the commune's
supply each one delivers, and it does not list surface-water intakes at all. Those rows therefore:

- carry `confidence=medium` and start `notes` with `region-wide: canton Valais catchment register`, so the map hatches
  them and they can be told apart from supply statements;
- quote the register's own count for the commune and state that it is the commune's own catchments;
- say in `notes` that the register "does not say how much of the commune's supply comes from each catchment or whether
  part is bought from a neighbour".

Every catchment in the layer is a spring or a well, i.e. Groundwater, and the canton states that groundwater covers
nearly 90% of Valais drinking water, so `Groundwater` is the reading the register supports. **If the maintainer prefers
supply-only evidence, these 82 rows can be dropped** and the communes fall back to the national average — nothing else
in the file depends on them.

## How the file was built

1. **Municipality list** (`CH_VS/build_municipalities.py`): the cantonal polygon of Valais from the official swisstopo
   layer `ch.swisstopo.swissboundaries3d-kanton-flaeche.fill` (geo.admin.ch MapServer, EPSG:4326, searchField `ak`,
   searchText `VS`), joined to the GISCO LAU 2021 CH polygons by **area overlap above 50 %** in EPSG:2056. A
   representative-point test was not used: the LAU polygons are generalised to 1:1M. 126 units came out, population
   345,525 (LAU 2021 has 126 Valais communes; today there are about 122 after mergers). The lake unit
   `CH9759 Lac Léman (VS)` (population 0) was dropped.
2. **Region-wide pass** (`CH_VS/build_csv.py`): every trinkwasser.ch supply area inside a Valais commune, with the latest
   reading whose four shares sum to at least 90 (a few suppliers publish a stray reading); a kind above 50 % wins,
   spring and ground water count as Groundwater, lake water as Surface water, 50 % or more bought in leaves the row
   `needs check`. Then the canton's catchment register for the communes still empty.
3. **Commune and utility statements** for Sion, Martigny, Monthey, Conthey, Visp and Saxon (table above).
4. **Gap pass**: the largest communes' own sites were opened (see below).

## What was not found, and why

- **`needs check` (1 row, 16,842).** **Sierre**: the 2024 trinkwasser.ch reading of OIKEN's "Commune de Sierre" area is
  ground 30 %, bought in 70 %, so nine tenths of the volume is bought in from a supplier whose water is not described.
  Neither the commune's site (a JavaScript app whose pages could not be read from this machine) nor OIKEN's public site
  states the origin.
- **`no source found` (20 rows, 26,847).** One is a documented negative: **Saint-Maurice** (4,556), whose website (home
  page and sitemap) has no drinking-water page, which has no tapped drinking-water catchment in the canton's register
  and no trinkwasser.ch area. The other 19 are `not searched (time box)`, 22,291 people: Grimisuat (3,509),
  Saint-Léonard (2,428), Val-d'Illiez (2,025), Vernayaz (1,874), Chippis (1,588), Saas-Fee (1,544), Goms (1,184),
  Mont-Noble (1,110), Turtmann-Unterems (1,100), Stalden (VS) (1,062), Saas-Grund (986), Saint-Gingolph (967),
  Saint-Martin (VS) (838), Veysonnaz (590), Wiler (Lötschen) (555), Saas-Almagell (363), Saas-Balen (335),
  Bourg-Saint-Pierre (200), Bister (33). Several of them have springs in the cantonal register under a name that does
  not match their LAU name (`Goms` appears as Biel, Ritzingen, Selkingen… there; `Stalden (VS)` and `Saint-Martin (VS)`
  only differ by the canton suffix), so a name-matching table would fill a few of them.
- **The 80 % target was reached (87 % of the population)**, but most of it through the abstraction register rather than
  through supply statements: supply-level evidence exists for 24 communes only (17 trinkwasser.ch suppliers plus Sierre,
  which is `needs check`, plus the six commune/utility statements).
- **What was tried for the largest communes** (Sion, Martigny, Monthey, Sierre, Brig-Glis, Crans-Montana, Naters,
  Collombey-Muraz, Conthey, Fully, Bagnes, Visp, Savièse, Nendaz, Vétroz, Saxon, Zermatt, Troistorrents, Saint-Maurice,
  Vouvry): the commune site (home page, sitemap, `/eau`, `/wasser`, `eau potable`, `Wasserversorgung`), the utility site
  (OIKEN, Monthey), trinkwasser.ch and the cantonal register. `nendaz.ch` and `valdebagnes.ch` timed out repeatedly from
  this machine; `sierre.ch` and `sion.ch` are JavaScript applications (Sion's water content is on `eaudesion.ch`, read
  through a text reader). **Vouvry, Savièse, Collombey-Muraz, Zermatt and Troistorrents** also had no drinking-water page
  on their sites; they are typed from the canton's catchment register, not from a supply statement.
- **No Valais "atlas de l'approvisionnement en eau" is public.** The catchment metadata mentions it as the map the data
  serve, but a CKAN search of opendata.swiss for `Wasserversorgungsatlas` / `atlas approvisionnement eau` returns only
  the catchment layer and the withdrawal inventory.

## Reuse terms

Recorded in `data/search/CH/reuse.csv`:

| `reuse` | `found` rows |
|---|---|
| `allowed` (opendata.swiss open use, attribution recommended) | 82 — the canton's catchment register |
| `not allowed` | 19 — trinkwasser.ch (17 rows, SVGW "all further rights reserved"), Martigny (1), Conthey (1) |
| `not stated` | 4 — Ville de Sion / Eau de Sion (1), Monthey (1), Visp (1), Saxon (1) |

`not allowed` sources: **trinkwasser.ch (SVGW)** — Impressum: "Urheberrechte … Alle weiteren Rechte bleiben
vorbehalten" (all further rights reserved); **Ville de Martigny** and **Commune de Conthey** — mentions légales reserve
the copyright and require written permission for reproduction or any public or commercial use. Nothing was dropped
because of its terms.

## Warnings for the merge

1. **82 `found` rows are abstraction-based** (`region-wide: canton Valais catchment register`). They say which springs
   and wells a commune taps for drinking water, not the mix of its supply. They are `confidence=medium` and can be
   dropped as a block if the maintainer wants supply-only values (see above).
2. **Two trinkwasser.ch areas have a wrong point and are excluded.** `Wasserversorgung Altdorf` (Altdorf UR) placed its
   point inside **Obergoms**, and `EW Rothrist AG` placed "Vordemwald (Quelle)" (Aargau) inside **Visperterminen**.
   `scripts/build_ch.py` has no such filter, so `data/places_ch_communes.csv` may type a Valais commune from a misplaced point;
   Obergoms and Visperterminen are typed here from their own register entries and trinkwasser.ch areas.
3. **`current_category`/`current_value_type`** are copied from `data/places_ch_communes.csv` where a Valais commune is
   already there (18 trinkwasser.ch communes). Those values are not re-researched; the `found_category` here can differ
   only through the reading rule (see next point).
4. **Reading rule vs `scripts/build_ch.py`:** `scripts/build_ch.py` takes the newest reading whatever its total; this file takes the
   newest reading whose shares sum to at least 90, because a few suppliers publish a stray single percentage. Where the
   two differ, `current_category` keeps the old value and `found_category` shows the new one.
5. **LAU 2021 is not today's commune list.** 126 units in LAU 2021, about 122 communes today (Bagnes → Val de Bagnes in
   2021, several mergers since). Rows keep the LAU 2021 code, which is what the map joins on.
6. **`population`** is GISCO LAU 2021 `POP_2021`, not a current figure.
7. **No water body column is filled**: there is no `Surface water`, `Bank filtration` or `Mixed` row in this file, so
   `water_body`, `water_body_lat` and `water_body_lon` are empty everywhere.
8. **Register commune names are the canton's, not the LAU names.** The join is on the exact `COMMUNE_NOM` string; the
   six communes that differ (e.g. `Stalden (VS)`, `Saint-Martin (VS)`) end up with no register row rather than a wrong
   one. A name-matching table would fill a few more rows.

## Reproducing

```bash
python data/search/CH_VS/build_municipalities.py   # needs the LAU 2021 shapefile in the main checkout
python data/search/CH_VS/fetch_register.py         # canton catchment register -> /tmp/opencode
python data/search/CH_VS/build_csv.py              # needs data/raw/ch_trinkwasser/karte.html (build_ch.py's download)
python data/search/validate_countries.py --require-leads CH_VS
```

`CH_VS/probe.py` prints the sentences about the origin of the water from a page or PDF, and `CH_VS/scan_sites.py` lists
the water pages of a commune site; both are read-only helpers. No downloaded page, PDF or spreadsheet is committed.
