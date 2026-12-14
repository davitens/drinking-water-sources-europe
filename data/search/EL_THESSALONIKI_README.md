# Thessaloniki regional unit (EL_THESSALONIKI): main drinking-water source per municipality

Output: `data/search/EL_THESSALONIKI.csv`, 127 LAU units (prefix 07). Searched per municipality (14 dimoi,
`EL_THESSALONIKI/units_result.csv`, written by `EL_THESSALONIKI/apply_sources.py`) and expanded with
`expand_units.py EL_THESSALONIKI`.

## Result (2026-12-11)

| Status | Municipalities |
|---|---|
| found, Surface water (low, utility-level, EYATH) | 6: Thessaloniki, Kordelio-Evosmos, Pavlos Melas, Kalamaria, Neapoli-Sykies, Ampelokipoi-Menemeni |
| found, Groundwater (medium) | 1: Thermi |
| needs check | 3: Delta, Pylaia-Chortiatis, Oraiokastro |
| no source found | 4: Volvi, Thermaikos, Lagadas, Chalkidona |

28 of 127 LAU units, 73% of the region's population. All 14 municipalities were searched.

## How it was set
- EYATH annual report 2025: the Aliakmonas river is the main source (p.76; its treatment plant delivered 48.3 million
  m3 from the river in 2025, p.11). Water-supply area by law (Law 2937/2001, art. 26) on p.20.
- Applied only to the municipalities in that list for which the report does not say that connection is still pending.
- Thermi: the municipal utility says residents are supplied from boreholes.

## Caveats
- p.20 gives the area in which EYATH *may* supply; it is not a list of connections.
- The Thermi page is undated.
- A news advertorial (September 2026) gives 60-65% Aliakmonas, 30% Aravissos springs, 5-10% plain boreholes. Not used,
  but consistent.
- www.eyath.gr answered HTTP 429 (retry after an hour) on its source pages; the report was read instead.

## Reuse terms
All found rows: `not checked` (`GR/reuse.csv`).
