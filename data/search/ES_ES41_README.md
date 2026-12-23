# Castilla y León (ES_ES41) — drinking-water source search

## Scope

This file covers the 596 Castilla y León municipalities (364,006 people) that the SINAC pass left unresolved (`data/places_es_communes.csv`, no category). Their supply networks have intakes of several kinds and no shares. The SINAC values of the other 1,652 municipalities are unchanged. Built by `python data/search/ES_ES41/apply_sources.py`, which downloads its sources at run time.

## Result

| | Municipalities | People |
|---|---|---|
| `found` Surface water | 339 | 195,618 |
| `found` Groundwater | 135 | 75,845 |
| `needs check` | 122 | 92,543 |

- **Confidence:** `medium`. The notes start with `region-wide: CHD urban demand units (PHD 2022-2027)`.
- **Water bodies:** the water bodies named are the CHD water bodies of the main surface intake (e.g. `Río Águeda 3`). The 8 rows supplied by the Mancomunidad de Guijuelo (Tajo) have none, because that unit's intake lies in the Tajo basin and the CHD lists no intake for it.

## Method

The Confederación Hidrográfica del Duero (CHD) basin plan groups the basin's settlements into 235 urban demand units (UDU) that "comparten el mismo origen de suministro".

1. **Kind of each UDU:**
   - From the CHD open data "Demandas urbanas", the share of the unit's demand taken by each intake (`Reparto tomas/retornos [%]`): river, reservoir, canal or lake count as surface; groundwater bodies count as groundwater.
   - Where one kind has more than 50% of the intake shares, the unit takes that kind.
   - Otherwise the unit takes its own label (`Origen agua`: Superficial or Subterráneo), and `Mixto` stays unresolved.
2. **Kind of each municipality:**
   - The CHD map server (layers `Unidades_Elementales_Demanda_Urbana` and `Nucleos_Poblacion`) gives every settlement with its INE code, population and UDU.
   - A municipality takes a kind when settlements in units of that kind hold more than 50% of its population. The denominator is the larger of the LAU 2021 population and the CHD settlements' total.
   - This follows CONTRIBUTING, "Region-wide pass". As in the Guadiana PES case, the basin plan's origin overrides the SINAC intake counts.

The `evidence` column lists each municipality's units, with their intake share or label and the inhabitants in each.

**Recheck (2026-12-22):** six found rows were checked against fresh WFS queries filtered on their INE code and against the spreadsheet export of the dataset. Almenara de Tormes, Basardilla, El Mirón, Villanueva de San Mancio, Pastores and Navasfrías had the same units and origins.

## Still open (122 `needs check`)

- **120 municipalities outside the Duero basin** (north León and Burgos in the Ebro and Miño-Sil basins; south Ávila and Segovia in the Tajo basin). The next region-wide read would be the equivalent unit tables of those plans.
- **2 municipalities** where no kind has more than 50% of the population.
