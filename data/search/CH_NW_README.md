# Nidwalden (CH-NW) — main drinking-water source per municipality

Search file for the 11 communes of the canton of Nidwalden, plus the one GISCO lake unit that the canton polygon
contains (`CH9184 Vierwaldstättersee (NW)`, 0 inhabitants). 12 rows, one per LAU 2021 unit.

- **Rows:** 12 — `found` 9, `no source found` 3 (one of them the lake unit).
- **Sourced population:** 87% of the file's population (GISCO LAU 2021: 43,087 for the 11 communes).
- **Category:** Groundwater 9. No surface-water intake is used anywhere in the canton in any source read.
- **Confidence:** high 8, medium 1 (Stansstad, utility-level), blank 3.
- **Water bodies:** none (no surface-water value), so the three water-body columns are empty.

`data/places_ch_communes.csv` already had five Nidwalden originals from trinkwasser.ch (Beckenried, Dallenwil,
Ennetbürgen, Oberdorf, Stans). They keep `current_category`/`current_value_type`; four of them also gained an
independent commune statement in this file (see the notes column), Beckenried did not.

## Municipality list

Swiss LAU IDs (`CH0001`…) do not encode the canton, so the list was built with a spatial join
(`data/search/CH_NW/build_municipalities.py`):

- canton polygon: swisstopo "Kantonsgrenzen", layer `ch.swisstopo.swissboundaries3d-kanton-flaeche.fill`,
  `name = Nidwalden`, via `https://api3.geo.admin.ch/rest/services/api/MapServer/find`;
- communes: GISCO LAU 2021 (`data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp`, `CNTR_CODE='CH'`), representative point
  inside the canton polygon.

Result: `data/search/CH_NW/municipalities.csv` — the 11 communes and the lake unit, 43,087 inhabitants (2021).
`population` in the CSV is `POP_2021` from that list.

## Main sources (all opened on 2026-12-10)

| Source | URL | What it gives |
|---|---|---|
| trinkwasser.ch (SVGW) supply-area pages | https://trinkwasser.ch/de/versorger/941/wasserversorgung-hergiswil/1054/gemeinde-hergiswil-am-see and https://trinkwasser.ch/de/versorger/1193/wasserversorgung-ennetmoos/688/ennetmoos | Origin and shares per supply area — **and the two communes `scripts/build_ch.py` missed** (see merge warnings) |
| Gemeinde Buochs — Wasserversorgung, Wasserqualität 2025 | https://www.buochs.ch/dienstleistungen/20159 | "Herkunft des Wassers: 100 % Grundwasser", Schürmatt pumping station |
| Gemeinde Stans — Wasserversorgung | https://www.stans.ch/wasserversorgung | "aus Quellen: 95 %, aus Grundwasser: 5 %", 11,147 supplied |
| Gemeinde Stansstad — Botschaft Frühjahrsgemeindeversammlung 2024 | https://www.stansstad.ch/public/upload/assets/991/Botschaft%20Fr%C3%BChjahrsgemeindeversammlung%202024.pdf?fp=1 | The whole commune buys its water from Stans |
| Gemeinde Emmetten — Information zur Trinkwasserqualität 2025 | https://www.emmetten.ch/_doc/7123318 | "85 % Quellen Neublätz und Geissboden, Kohltal, 15 % Quelle Schyn" |
| Gemeinde Ennetbürgen — Wasserversorgung | https://www.ennetbuergen.ch/dienstleistungen/14514 | Groundwater from the Riedmatt filter well |
| Gemeinde Oberdorf — Wasserversorgung | https://www.oberdorf-nw.ch/wasserversorgung | Oberdorf/Büren from Stans, Niederrickenbach own spring water |
| Gemeinde Dallenwil — Wasserversorgung Dallenwil/Wiesenberg | https://www.dallenwil.ch/dienstleistungen/13135 | Springs Dürrenboden and Wolfenschiessen + Oberau groundwater plant |

The canton's own site (`nw.ch`, Amt für Umwelt und Energie) and the commune sites on the i-web hosts
(195.65.10.x) do not answer this machine; the commune pages above were read through the `r.jina.ai` text reader.
`nw.ch` stayed unreachable through the reader as well. The canton publishes no per-commune origin table on
opendata.swiss: the catalogue has no Nidwalden organisation at all.

## What was not searched / not found

- **Wolfenschiessen** (`CH1511`, 2,087): the commune is not on trinkwasser.ch and has no water page; the municipal
  magazine *Frequenz* prints only the yearly quality values (UV-treated water; sample points Dorfbrunnen,
  Neufallenbach, Talstation Niederrickenbach). No origin statement found.
- **Beckenried** (`CH1501`, 3,697): already had a trinkwasser.ch original (Groundwater, 2025), so it was not
  re-researched; the commune's water-quality online service carries no origin line.
- The cantonal register (Amt für Umwelt und Energie) could not be opened; if it holds a
  *Wasserversorgungsplanung* with per-commune intakes, it would be the way to type Wolfenschiessen. **Needs a
  human** (remo.kuster@nw.ch, Amt für Umwelt und Energie, Stans).

## Merge warnings

1. **`scripts/build_ch.py` misses Hergiswil (NW) and Ennetmoos** (and probably other communes in other cantons).
   It takes `max(readings, key=year)`, and the newest trinkwasser.ch entry of these two suppliers has no shares:
   Hergiswil 2024 and 2026 are empty while 2022 gives spring 98% / bought in 2%; Ennetmoos 2024 is empty while 2022
   gives groundwater 100%. Both are therefore absent from `data/places_ch_communes.csv` although the platform holds
   a valid reading. Using the newest reading **that has shares** would add them as Groundwater. This file types
   both (confidence high) with the 2022 reading and the URL of that reading.
2. **Stansstad is utility-level.** The commune has no works of its own: the 2024 municipal message says the whole
   commune is supplied by the Stans utility, and Stans reports 95% springs / 5% groundwater. Category `Groundwater`,
   confidence `medium`; if the merge prefers commune-level evidence only, drop this row rather than re-type it.
3. **Oberdorf** keeps its existing trinkwasser.ch original (`CH1508`, the "Stans: Hochzone Büren" area); the new row
   is the commune's own attribution (Oberdorf/Büren from Stans, Niederrickenbach own spring). Same category.
4. No duplicate `lau_id`; all 12 IDs exist in `lau_2021_list.csv` (including the lake unit `CH9184`). No surface-water
   row, so no `water_body` is named — the 0 inhabitants lake unit is `no source found`, as in the other Swiss files.
5. Population is GISCO LAU 2021 throughout; it differs from the figures the utilities publish for today (e.g. Stans
   11,147 supplied, Buochs 5,611 supplied in 2025).

## Reuse terms

See `data/search/CH/reuse.csv` (rows added for this canton). Of the 9 `found` rows:

| `reuse` | found rows | sources |
|---|---|---|
| `allowed with conditions` | 2 | trinkwasser.ch (SVGW): citing and linking allowed with correct source attribution; no redistribution granted |
| `not allowed` | 4 | Gemeinde Stansstad, Gemeinde Ennetbürgen, Gemeinde Oberdorf, Gemeinde Dallenwil — "written consent required for any reproduction" |
| `not stated` | 3 | Gemeinde Stans, Gemeinde Buochs, Gemeinde Emmetten — Impressum with no licence or reuse clause |

The `not allowed` sources are the four commune websites (Stansstad, Ennetbürgen, Oberdorf, Dallenwil); the values
derived from them are facts, but the wording quoted in `evidence` is theirs.

## Leads

Seven Nidwalden-specific leads were appended to `data/search/CH/leads.md` (`unreachable`, `no source type`, `usable`,
`partial`); the shared Swiss leads above them still apply.
