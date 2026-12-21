# Luxembourg (LU) — drinking-water source search

## Summary

- **Communes (GISCO LAU 2021):** 102 (`data/search/LU/municipalities.csv`), 634,730 people.
- **Status:** 11 `found` (26% of population), 91 `needs check`.
- **Found:** all `Groundwater`, confidence `medium`.
  - **Luxembourg City (`0304`):** its 2024 service report gives "70% des sources captées appartenant à la Ville et à 30% du SEBES", and the chart "Fourniture des sources en 2024" gives SEBES 30.3%.
  - **10 autonomous communes:** Ettelbruck, Diekirch, Echternach, Redange-sur-Attert, Bettendorf, Beckerich, Weiler-la-Tour, Waldbillig, Heffingen and Reisdorf. The AGE dataset marks each as "non affiliée à un syndicat d'eau" with own resources and no outside supply. Infocrise defines such communes as supplied "exclusively from their own springs and wells".
- Built by `python data/search/LU/apply_sources.py`.

## Source

The AGE dataset "Syndicats d'eau potable" (data.public.lu, CC0, layer `Trinkwassersyndikate`) gives, for each commune:
- the syndicate (`SYNDICAT`);
- whether the commune has its own resources (`SOUR_PROP`);
- whether it receives water from outside (`APPROV_EXT`).

Each 2021 LAU polygon was matched to a dataset polygon by a representative point. Wahl and Waldbredimus, merged since 2021, take their successor's group. Every row was rechecked against a fresh download on 2026-12-21: 102 of 102 match.

## Still open (91 `needs check`)

These communes buy all or part of their water from a syndicate. Each syndicate mixes its own groundwater with SEBES water from the Lac de la Haute-Sûre (surface). Nationally, about two thirds of the supply is groundwater and one third is surface water. No published table gives the share per commune.

| Syndicate | Communes | Note |
|---|---|---|
| SES | 23 | Large south: Esch-sur-Alzette, Differdange, Dudelange, Pétange, Sanem. About half of SES water comes from SEBES (2016 report volumes). |
| SEBES / SEC | 12 | Centre: Hesperange, Strassen, Mersch, Walferdange. |
| DEA | 29 | North (Ardennes). |
| SIDERE and SESE | 18 | East and south-east. |
| No syndicate, own resources plus outside supply | 9 | |

Settling them needs one of these:
- the delivery table of each syndicate per commune (SEBES committee minutes, syndicate annual reports);
- the commune reports that state "x% SEBES".

A commune whose report states a SEBES share above 50% would be `Surface water`.

## Gain

The map's `LU` row currently has no original value (coverage gain_pct 0.133). With this file, 11 communes and about 162k people get a sourced value, and the other 91 keep the average.
