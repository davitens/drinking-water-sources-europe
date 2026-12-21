# Portugal, Beja district (LAU_ID prefix 02): main drinking-water source per freguesia

Search unit: the concelho (14 units). Results are in `PT_D02/units_result.csv`, written by `PT_D02/apply_sources.py`;
`python data/search/expand_units.py PT_D02` copies each concelho's row to its freguesias (`PT_D02.csv`, 75 rows).

**Result (2026-12-21): 5 concelhos found; 34 of 75 freguesias, 53% of the district's population.**

| Concelho | Category | Confidence | Basis |
|---|---|---|---|
| Beja | Surface water | low | EMAS buys almost all its water from AgdA's Magra/Roxo system; the Roxo dam supplies Beja and Aljustrel and was refilled from Alqueva (Observador/Lusa 2022) |
| Aljustrel | Surface water | medium | buys all from AgdA, whose only intake for Aljustrel is surface (AgdA R&C 2025 p.52); Roxo dam |
| Barrancos | Surface water | medium | no own intakes; AgdA's only intake for Barrancos is surface |
| Odemira | Surface water | low | buys 98% from AgdA's Santa Clara system; 7 of its 10 intakes in Odemira are surface |
| Ferreira do Alentejo | Groundwater | medium | only its own 19 wells; buys no water (ERSAR 2023) |
| Almodôvar, Castro Verde, Ourique (Monte da Rocha system); Alvito, Cuba, Vidigueira (Alvito system); Moura, Serpa, Mértola (Guadiana Sul) | needs check | | AgdA systems mixing wells and a surface intake; shares not given |

## Method
As for Évora (D07): ERSAR 2024 sheet per retail utility, ERSAR's 2023 base-data volumes and AgdA's intake table per
concelho (R&C 2025, p.52). Every quote of every found row was checked against freshly fetched documents.

## Reuse terms
See `PT/reuse.csv`: `not checked`.
