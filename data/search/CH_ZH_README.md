# Kanton Zürich (CH-ZH) — main drinking-water source per municipality

Output: `data/search/CH_ZH.csv` — 164 rows (all 164 GISCO LAU 2021 units in the canton: 162 political
municipalities and 2 lake areas). Built by `CH_ZH/build_ch_zh.py`; the municipality list is
`CH_ZH/municipalities.csv`, produced by `CH_ZH/build_municipalities.py` (spatial join, see below).

## Result in one line

**132 of 164 units are sourced (1,434,444 of 1,539,275 people = 93.2 %)**; 6 municipalities are
`needs check` and 24 municipalities plus the 2 lake areas have no value.

| status | rows |
|---|---|
| found | 132 |
| needs check | 6 |
| no source found | 26 |

| found_category | rows |
|---|---|
| Groundwater | 100 |
| Surface water | 24 |
| Mixed | 8 |

| confidence | rows |
|---|---|
| high | 92 |
| medium | 29 |
| low | 11 |

Of the 132 `found` rows, 81 also carry the value the older trinkwasser.ch pipeline had recorded
(`current_category`/`current_value_type`); that value is kept and agrees with the recomputed one for 76
of them. The five differences are explained in `notes`: Meilen and Uetikon am See follow the operator's
own majority statement (“vorwiegend aus dem Zürichsee”), Pfäffikon its “etwa 80 % … eigene Quellen und
Grundwasser”, while Birmensdorf and Mönchaltorf become `Mixed` because zones that buy 100 % of their water
now publish the origin of that water. Mettmenstetten, the 82nd recorded value, is now `needs check`.

**97 of the 132 rows are region-wide trinkwasser.ch readings** and their notes start with
`region-wide: trinkwasser.ch (SVGW) supplier readings.` The map hatches them
(`CONTRIBUTING.md`, "Region-wide pass"). 29 rows are utility-level (a group utility's or a joint
network's statement, `confidence=low` or `medium`, "utility-level" in `notes`).

## Municipality list

Swiss LAU IDs do not encode the canton, so the list was built by a spatial join (`CH_ZH/build_municipalities.py`):
the representative point of every Swiss LAU 2021 polygon in
`data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp` (`CNTR_CODE == 'CH'`) was tested against the Zürich canton
polygon from the 26-canton GeoJSON
`https://raw.githubusercontent.com/codeforgermany/click_that_hood/main/public/data/switzerland.geojson`.
A second test (more than 50 % of the LAU area inside the canton) returns the same 164 units. The two lake
LAU units `CH9040 Greifensee` and `CH9051 Zürichsee (ZH)` have no population and no supply of their own;
they are kept as rows so the file covers the LAU list exactly.

## Datasets, leads and method (see also `data/search/CH/leads.md`)

| Source | URL | What it gave |
|---|---|---|
| trinkwasser.ch (SVGW) — supplier pages, new URL scheme | https://trinkwasser.ch/karte ; e.g. https://trinkwasser.ch/de/versorger/834/stadt-zurich-wasserversorgung/268/stadt-zurich | **The main source.** Each area page states “Herkunft und Aufbereitung des Wassers: Quellwasser (x%), Grundwasser (y%), Seewasser (z%), Zugekauft (w%)”, each supplier an Info page with its own description and the population it serves. 97 rows. The URLs recorded by the older pipeline (`/de/versorger/<id>/<slug>/<area>`) return 404, which is why the first pass had left the 82 recorded values as `no source found`. |
| trinkwasser.ch map data (`var regions = [...]`) | https://trinkwasser.ch/karte | Every area with coordinates, supplier, all yearly readings and the supplier's own description. Parsed for the whole canton, joined to the LAU polygons, and written to `CH_ZH/trinkwasser_zh.csv` (one row per municipality, with the quote and URL). The raw page (5.7 MB) is not committed: `curl -sL https://trinkwasser.ch/karte -o data/raw/ch_trinkwasser/karte.html`. |
| AWEL — Wasserversorgung | https://www.zh.ch/de/umwelt-tiere/wasser-gewaesser/wasserversorgung.html | Confirms 245 utilities and the GWP supervision; no source kind/share per municipality. |
| Züri Trinkwasser Map / KLZH quality OGD | https://www.zh.ch/de/gesundheit/lebensmittel-gebrauchsgegenstaende/lebensmittel/trinkwasser.html ; CSV `https://daten.statistik.zh.ch/ogd/daten/ressourcen/KTZH_00001362_00006004.csv` | Quality per Verteilzone; no origin. The page gives the cantonal aggregate “60 Prozent des Trinkwassers” from underground water (README only, not a row). |
| Wasserversorgung Zürich (WVZ) | https://www.stadt-zuerich.ch/de/umwelt-und-energie/wasser/trinkwasser.html | City of Zürich: 70 % lake, 15 % ground, 15 % spring — the same split the trinkwasser.ch reading gives. WVZ supplies 67 other municipalities with *part* of their demand, so its mix was not applied to them. |
| Gruppenwasserversorgung Lattenbuck (GWL) | https://www.lattenbuck.ch/wasserqualitaet/trinkwasser-der-gwl.html ; members https://www.lattenbuck.ch/ueber-uns.html | Groundwater for Bassersdorf, Wangen-Brüttisellen, Dietlikon, Lindau, Nürensdorf (and Illnau-Effretikon, which has its own explicit shares). |
| Gruppenwasserversorgung Furttal (GWF) | https://gwf-wasser.ch/wasser/ | Two zones: Zone Chrästel (groundwater) and Zone Ibig (mostly Lake Zürich water), with the member municipalities named. |
| Wasserversorgung HTRK | https://www.htrk.ch/ | Spring water from the Bibertal for the contract municipalities Horgen, Thalwil, Rüschlikon, Kilchberg. |
| GWK Gruppenwasserversorgung Kohlfirst | https://trinkwasser.ch/de/versorger/1601/gwk-gruppenwasserversorgung-kohlfirst | Zweckverband of Benken, Dachsen, Kleinandelfingen, Laufen-Uhwiesen, Marthalen, Trüllikon; two shared areas with shares. Gave Dachsen, Marthalen, Trüllikon (utility-level). |
| Werke am Zürichsee AG (Küsnacht, Zollikon, Erlenbach) | https://trinkwasser.ch/de/versorger/848/werke-am-zurichsee-ag | “Quellwasser 11 % – Grundwasser 1 % – Seewasser 88 %” for the joint supply area; gave Zollikon and Erlenbach, utility-level. |
| Stadtwerke Wetzikon — Geschäftsbericht 2023 | https://www.wetzikon.ch/stadtwerke/ueber-uns/werte/Geschaeftbericht/Geschaeftsbericht_2023_Stadtwerke_Wetzikon.pdf | “Wassermix gesamt: Seewasser 35,4 % / Quellwasser 33,7 % / Grundwasser 29,0 % / Bezug Grüt/Uster 1,9 %”. Gave Wetzikon and Seegräben. |
| Industrielle Betriebe Kloten (ibk) | https://ibkloten.ch/private/wasser ; Kurzbericht 2024/25 PDF | “35 % eigenes Grundwasser, 65 % von der GVG”; measured mix 61.57 % Zürichseewasser / 38.43 % Klotener Grundwasser. Gave Kloten. |
| Municipal utilities (own pages) | see `source_url` in the CSV | Dübendorf, Volketswil, Illnau-Effretikon, Schwerzenbach, Opfikon, Wiesendangen, Urdorf, Richterswil, Langnau am Albis, Freienstein-Teufen: explicit shares or a majority statement. |

### How the trinkwasser.ch readings were read

`CH_ZH/trinkwasser_zh.csv` records, per municipality, the dominant supplier (most published areas, then
newest year, then a name match), the areas' quotes and their shares, and the derived category:

- `spring + ground + lake` are the shares of the origin the supplier states; `bought` is the share of the
  volume bought from another utility. Spring **and** ground water count as Groundwater, lake water as
  Surface water (`BRIEF.md`).
- A zone whose stated origin covers less than half of its volume (typically "Zugekauft 100 %"), or whose
  shares add up to far more than 100 % (Richterswil: 80 + 97 + 86), is not counted. Richterswil is
  therefore typed from the commune's own page instead.
- A kind above 50 % wins; a municipality whose zones disagree is `Mixed`. The supplier's own majority
  statement wins over zone arithmetic where it exists (Winterthur “hauptsächlich … Töss”,
  Pfäffikon “etwa 80 % … eigene Quellen und Grundwasser”, Meilen/Uetikon “vorwiegend aus dem Zürichsee”,
  Wädenswil 55.45 % from the two lake works, Regensdorf, Embrach, Elsau, Dietikon, Eglisau, Flaach,
  Ottenbach, Zell, Glattfelden, Schlatt, Oberrieden, Zumikon, Dürnten, Hombrechtikon, Rheinau, Bachs).
- Where a neighbouring municipality's network point falls inside the polygon (Freienstein-Teufen →
  Rorbas), the area is dropped; Freienstein-Teufen is filled from its own supplier page.
- A group utility's reading is applied only to the municipalities its own page names, with
  “utility-level” in `notes` and `confidence=low` (GW Amt → Affoltern am Albis; GWK → Dachsen, Marthalen,
  Trüllikon; Werke am Zürichsee → Zollikon, Erlenbach; GWVZO wholesale network → Stäfa's `Mixed`).

## What is not sourced

`needs check` (6): Thalwil (upper zone mostly spring, lower zone mostly lake, no municipality-wide share —
the trinkwasser.ch page says spring 59 % for both zones and contradicts the commune's own description),
Männedorf (four zones with no published reading; the Seewasserwerk and the Goldinger springs both exist),
Wald (ZH) (GWVZO shareholder with a lake-water option; its own site timed out), Fällanden (finds its water
“aus dem Zürichsee” and “aus eigenem Quellwasser” with no share), Dielsdorf (25/25/50 with 75 % bought),
Mettmenstetten (springs + own groundwater + GW Amt + a lake-water share since 2020, no percentages).

`no source found` (24 municipalities, 45,382 people): Aeugst am Albis, Bachenbülach, Berg am Irchel,
Bäretswil, Dägerlen, Dättlikon, Ellikon an der Thur, Fischenthal, Flurlingen, Greifensee, Hagenbuch,
Hochfelden, Höri, Hüntwangen, Lufingen, Neftenbach, Ossingen, Regensberg, Rifferswil, Schleinikon,
Thalheim an der Thur, Truttikon, Volken, Wasterkingen. Höri's neighbour page (Niederglatt) says its water
comes from the groundwater works Sali in Höri, but Höri publishes no water page of its own; the others
either publish nothing (search.ch finds no water page) or their site timed out (Wald). Plus the two lake
LAU areas.

## Merge warnings

1. **81 duplicate LAU IDs** with `data/places_ch_communes.csv`: now intentional and both values mostly agree
   (76 of 81), so `scripts/build_map.py` keeps one of them; the search row carries the live URL the old table lacks.
2. **2 lake LAU units** (`CH9040`, `CH9051`): population 0, not municipalities; kept for LAU completeness.
3. **29 utility-level rows:** GWF 12, GWL 5, trinkwasser.ch readings of group utilities and joint networks
   9 (GWK 5 — Benken, Dachsen, Laufen-Uhwiesen, Marthalen, Trüllikon; GW Amt 1 — Affoltern am Albis;
   Werke am Zürichsee 2 — Zollikon, Erlenbach; Pfäffikon works 1 — Russikon), Stadtwerke Wetzikon 1
   (Seegräben), Energie Opfikon 1, HTRK 1. They are `low`/`medium` with “utility-level” in `notes`.
4. **Old data:** Opfikon's brochure is dated 2009 (data 31.12.2008); its 55/45 mix is still the operator's
   own statement but predates recent changes. Its trinkwasser.ch reading (2025) gives spring 32 % /
   bought 68 %.
5. **Dead source URLs in the existing dataset:** all trinkwasser.ch `/de/versorger/<id>/<slug>/<area>` URLs
   in `data/places_ch_communes.csv` return 404 after the site redesign. The values are still in the dataset;
   this file now has the working URL for 81 of those 82 municipalities, so a later pass can refresh the
   older table from it.
6. Municipality names follow LAU 2021 (`Wald (ZH)`, `Buchs (ZH)`, `Erlenbach (ZH)`); the sources use the
   short names.
7. `water_body` is filled only where the quoted source names the lake (5 rows: Zürichsee for Meilen,
   Uetikon am See, Hombrechtikon, Oberrieden and Zumikon); the trinkwasser.ch pages say only “Seewasser”, so
   no water body and no coordinates are guessed. A water-body pass can add them.

## Reuse terms

`data/search/CH/reuse.csv`. Of the 132 `found` rows:

| reuse | rows | sources |
|---|---|---|
| not allowed | 102 | trinkwasser.ch (SVGW) — its Impressum reserves all rights; the shares are quoted as facts |
| not checked | 27 | the 24 earlier utility statements (GWL, GWF, HTRK, Energie Opfikon, …) |
| not stated | 3 | Stadtwerke Wetzikon, ibk Kloten, Gemeinde Urdorf |

Also `not allowed`: Wasserversorgungs-Genossenschaft Mettmenstetten (1 needs-check row). `not stated`:
Gemeinde Richterswil, Gemeinde Langnau am Albis. The reuse of the map page's embedded data follows the
platform's Impressum; only percentages and short quotes are stored, never the prose.

## Five rechecked `found` rows (2026-12-14)

| lau_id | municipality | category | URL checked | Quote checked |
|---|---|---|---|---|
| CH0261 | Zürich | Surface water | https://trinkwasser.ch/de/versorger/834/stadt-zurich-wasserversorgung/268/stadt-zurich | “Quellwasser (15%), Grundwasser (15%), Seewasser (70%)” — on the page |
| CH0230 | Winterthur | Groundwater | https://trinkwasser.ch/de/versorger/792/stadtwerk-winterthur | “Das Wasser entnehmen wir hauptsächlich dem Grundwasserstrom der Töss.” — on the page |
| CH0053 | Bülach | Groundwater | https://trinkwasser.ch/de/versorger/712/wasserversorgung-stadt-bulach/2998/stadt-bulach | “Grundwasser (100%)” — on the page |
| CH0243 | Dietikon | Groundwater | https://trinkwasser.ch/de/versorger/1062/dietikon/1836/stadt-dietikon | “Quellwasser (5%), Grundwasser (95%)” — on the page |
| CH0198 | Uster | Groundwater | https://trinkwasser.ch/de/versorger/756/energie-uster-ag/3358/stadt-und-region-uster | “Grundwasser (100%)” — on the page |

Earlier recheck (2026-12-10): Dietlikon (GWL), Niederglatt (GWF), Dübendorf (wvd.ch), Steinmaur (GWF),
Buchs (ZH) (GWF) — those rows are unchanged.

## Files

| File | Contents |
|---|---|
| `data/search/CH_ZH.csv` | the search table (164 rows) |
| `data/search/CH_ZH/trinkwasser_zh.csv` | 106 municipalities typed from the trinkwasser.ch supplier readings, with the quote and URL of every area |
| `data/search/CH_ZH/municipalities.csv` | LAU list from the spatial join |
| `data/search/CH_ZH/build_municipalities.py` | builds the list |
| `data/search/CH_ZH/build_ch_zh.py` | curated findings + the trinkwasser.ch table + the CSV builder |
| `data/search/CH_ZH/dig.py` | discovery helper (search.ch + page fetch); not needed to reproduce the CSV |
| `data/search/CH/leads.md` | Swiss leads, including the nine checked in this pass |
