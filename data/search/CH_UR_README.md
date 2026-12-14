# Kanton Uri (CH-UR): drinking-water source search

Uri has **20 municipalities** (not 19 as the claim note expected; GISCO LAU 2021 gives CH1201–CH1220, total
population 36,703). `data/search/CH_UR.csv` has one row per municipality, built by spatial join in
`CH_UR/build_municipalities.py` (cantonal boundary from swisstopo `swissboundaries3d-kanton-flaeche.fill`, LAU 2021
polygons from the GISCO shapefile, a LAU unit counted as Uri when more than half of its area overlaps the canton;
no unit fell near the cut).

**The canton has no public register of supply zones with their intakes.** Its water-supply atlas
(*Wasserversorgungsatlas*, GEO.UR layer `umwelt_sec:afu_wasserversorgungsatlas`) exists but is `secured` — the
public WFS returns only the API welcome page — and the canton's own topic page says the basis of the supply is
"die Inventare über Wasserversorgungsanlagen, Grundwasservorkommen und Quellen (Geodaten)", i.e. that atlas. So the
values come from each municipality's or utility's own statement, which Uri publishes well: seven municipalities
have a trinkwasser.ch supplier page, and most of the others publish a yearly consumer information or a water page.

Uri is a **spring canton**: of the 19 typed municipalities **every one is Groundwater** (springs, plus mountain
groundwater from the valley gravel where a pumping works exists). No municipality names a lake or river intake —
not even the four on the Urnersee (Flüelen, Sisikon, Seelisberg, Bauen). For context only (not used in rows): the
canton's magazine *image* 32 (2020) puts it as "In Uri werden rund 1800 Quellen für unterschiedliche Nutzungen
gefasst. Die bedeutenden Urner Trinkwasserquellen wie auch die sechs grossen Grundwasserpumpwerke gehören meist den
Wasserversorgungen der Gemeinden", and the inspectorate counts "rund 570 Wasserversorgungen" in the four Urkantone
(UR, SZ, OW, NW).

## Counts

| Status | Rows | Population |
|---|---|---|
| `found` | 19 | 36,229 (98.7% of 36,703) |
| `needs check` | 0 | 0 |
| `no source found` | 1 | 474 (Isenthal, not searched beyond the obvious pages) |
| **total** | **20** | **36,703** |

| Category (`found` rows) | Rows |
|---|---|
| Groundwater | 19 |
| Surface water | 0 |
| Mixed | 0 |

| Confidence (`found` rows) | Rows | Why |
|---|---|---|
| `high` | 11 | the source gives a share, or names every intake and all of them are springs/wells |
| `medium` | 8 | five rows because the source lists the intakes without shares or uses majority wording ("hauptsächlich", "grössten Teil", "mehrere Quellfassungen") — Altdorf, Schattdorf, Bürglen, Erstfeld, Unterschächen; three because the statement is a 2017–2020 project report or news item rather than this year's consumer information — Silenen, Gurtnellen, Wassen |

**Six of the 20 rows were already in `data/places_ch_communes.csv`** (trinkwasser.ch originals: Bauen, Erstfeld,
Flüelen, Göschenen, Schattdorf, Seedorf (UR)). They are recorded, not re-researched: `current_category` and
`current_value_type` are copied and their `notes` start with `region-wide:`. The other 14 were searched one by one.

## Main sources (all opened 2026-12-10)

| Source | URL | Rows |
|---|---|---|
| trinkwasser.ch (SVGW) — Uri supplier pages | https://trinkwasser.ch/de/versorger/1017/wasserversorgung-altdorf and the other six supplier accounts | 8 (Altdorf, Schattdorf, Erstfeld, Flüelen, Seedorf, Attinghausen, Göschenen, Bauen) |
| Gemeinde Andermatt — Trinkwasserqualität 2025 | https://www.gemeinde-andermatt.ch/verwaltung/trinkwasserversorgung/trinkwasserqualitaet.html/75 | 1 |
| Einwohnergemeinde Hospental — Trinkwasserqualität 2025 (PDF) | https://www.hospental.ch/public/upload/assets/510/Trinkwasserqualit%C3%A4t%202025.pdf?fp=1 | 1 |
| Wasserversorgung Seelisberg — Information zur Trinkwasserqualität 2025 (PDF) | https://www.seelisberg.ch/files/pdf/Trinkwasserqualit%C3%A4t-2025.pdf | 1 |
| Gemeinde Spiringen — Wasserversorgung Spiringen | https://spiringen.ch/infrastruktur/wasser/wasserversorgung-spiringen | 1 |
| Gemeinde Unterschächen — Botschaft zur Gemeindeversammlung 5.11.2026 (GWP, PDF) | https://www.unterschaechen.ch/files/bilder/Botschaftsbrosch%C3%BCre-Gemeindeversammlung-5.-November-2026.pdf | 1 |
| Gemeinde Sisikon — Wasser und Abwasser | https://www.sisikon.ch/dienstleistungendf/115312 | 1 |
| Gemeinde Realp — Wasser | https://realp.ch/infrastruktur/wasser | 1 |
| Kanton Uri — Medienmitteilung Hochwasserschutz Bürglen (PDF/news) | https://www.ur.ch/newsarchiv/105796 | 1 |
| gp-bauing.ch — Gurtnellen reservoirs / Silenen replacement supply | https://gp-bauing.ch/referenzen-detailseite/64-wasserversorgung-gurtnellen-neubau-reservoir-nadelhus · …/82-ersatzwasserbeschaffung-silenerboden-massnahmen-chatzensternen | 2 |
| bote.ch — Wassen water supply, 22.06.2020 | https://www.bote.ch/nachrichten/zentralschweiz/wassner-wasserversorgung-soll-fuer-ueber-900000-franken-verbessert-werden-art-1248147 | 1 |

Leads checked before the municipality pass (7, with verdicts) are in `data/search/CH/leads.md`, section `[CH-UR]`.

## What was not searched

- **Isenthal (474 inh.)** — `no source found`, `notes` = the pages tried. The municipality's site lists seven water
  cooperatives and their contacts and nothing about origin; trinkwasser.ch has no supply area; the cantonal pages
  give no per-municipality value. The canal of the village supply is probably spring water like everywhere else in
  the canton, but no source says so, so it stays empty rather than guessed.
- Utility-level detail below the municipality was not pursued: Uri's supply is run by ~20 village corporations and
  cooperatives (Silenen alone still has about 15 independent ones). Only where a municipality-wide utility exists
  (Altdorf, Schattdorf, Erstfeld, Flüelen, Seedorf incl. Bauen, Attighausen, Göschenen, Andermatt, Hospental,
  Seelisberg, Spiringen, Sisikon, Realp, Unterschächen, Wassen) does one statement cover the whole LAU unit.

## Merge warnings

1. **A trinkwasser.ch point is in the wrong place, and `places_ch_communes.csv` carries the consequence.** The
   platform's area "Gemeinde Altdorf" (Wasserversorgung Altdorf, spring 92% / ground 8% / bought in 8%) has its point
   at **46.525 / 8.384**, in the Valais, so `scripts/build_ch.py` placed it inside **Obergoms (CH6076, VS)** — that row's
   evidence starts with "Gemeinde Altdorf (Wasserversorgung Altdorf, 2025)" for a Valais municipality. Altdorf (UR)
   itself has no value in that file. The CH_UR row for Altdorf rests on the supplier page, not on the misplaced
   point; the Obergoms row should be re-derived (or the platform's coordinates reported to SVGW).
2. **The per-reading trinkwasser.ch URLs stored in `places_ch_communes.csv` now answer 404**
   (`…/versorger/798/wasserversorgung-seedorf/3493` etc., checked for all six Uri rows). The supplier page
   `…/versorger/798/wasserversorgung-seedorf` works and carries the same wording; the CH_UR rows cite that.
3. **All 19 values are Groundwater.** That is what the sources say, not a fallback: every intake named in Uri is a
   spring catchment or a groundwater pumping works. If a later pass finds a lake or river intake, this file should be
   corrected per municipality, not smoothed.
4. **Eight rows are `medium`:** five because the source lists the intakes without a share or uses majority wording
   ("hauptsächlich", "grössten Teil", "mehrere Quellfassungen") — Altdorf, Schattdorf, Bürglen, Erstfeld,
   Unterschächen; three because the statement is an engineering report or a news item of 2017–2020 rather than this
   year's consumer information — Silenen 2017, Gurtnellen 2019, Wassen 2020. None of them gives a share, so no share
   was written.
5. **Municipality names carry the canton** where GISCO does ("Altdorf (UR)", "Bürglen (UR)", "Seedorf (UR)"), as in
   the LAU list; the other 17 are plain.
6. Populations are GISCO `POP_2021`; the sources quote their own served-inhabitant figures (Altdorf 10,567;
   Erstfeld 4,044; Schattdorf 5,450; Seedorf 2,070; Attinghausen 1,786; Flüelen 2,000; Göschenen 500; Andermatt
   1,595; Seelisberg ~600; Hospental ~200). They are not mixed into the `population` column.
7. `CH_UR/municipalities.csv` is the list the validator checks against; it was produced by
   `CH_UR/build_municipalities.py`, which downloads the cantonal polygon to `/tmp/opencode` (nothing downloaded is
   committed).

## Reuse terms

`data/search/CH/reuse.csv` (rows added for this canton, `checked` 2026-12-10):

| `reuse` | `found` rows resting on it |
|---|---|
| `allowed with conditions` | 8 (trinkwasser.ch — attribution, all rights otherwise reserved) |
| `not allowed` | 4 (Spiringen, Realp, and the two gp-bauing.ch references: written consent required) |
| `not stated` | 5 (Andermatt, Seelisberg, Sisikon, Hospental, bote.ch — Impressum looked at, no licence or reuse statement) |
| `not checked` | 2 (Kanton Uri: `www.ur.ch/impressum` returned an empty page and the site stopped answering direct requests; Unterschächen: no Impressum located, the PDF carries none) |

**The four `not allowed` sources are**: Gemeinde Spiringen (water page), Gemeinde Realp (water page), and the two
gp-bauing.ch project pages (Gurtnellen, Silenen). The facts taken from them are single sentences of fact (which
intake feeds which reservoir); the wording is quoted in the pull request rather than reproduced at length.
