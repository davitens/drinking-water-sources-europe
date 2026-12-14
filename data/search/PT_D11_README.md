# Portugal, Lisboa district (LAU_ID prefix 11): main drinking-water source per freguesia

Output: `data/search/PT_D11.csv`, 134 rows, one per GISCO LAU 2021 unit with `LAU_ID` starting `11`.
Search was done per concelho (`PT_D11/units_result.csv`) and expanded with `expand_units.py PT_D11`.

## Result (2026-12-11)

8 concelhos found, all `Surface water`, low confidence, utility-level: Lisboa, Sintra, Cascais, Loures, Amadora, Oeiras,
Odivelas, Vila Franca de Xira. 70 of 134 freguesias, 87% of the district's population. The other 8 concelhos
(Alenquer, Arruda dos Vinhos, Azambuja, Cadaval, Lourinhã, Mafra, Sobral de Monte Agraço, Torres Vedras): no source found.

## How the category was set

All eight buy mainly from EPAL (or are served by it directly). EPAL's own presentation gives the Castelo do Bode
reservoir as 86.5% of the water it captures: https://www.aprh.pt/images/stories/pdf/181018_Benoliel.pdf (p.4).

| Concelho | Evidence that EPAL supplies it |
|---|---|
| Lisboa | Same EPAL presentation: direct customers in Lisbon |
| Sintra | University thesis (2023): 99% bought from EPAL (2021 accounts) |
| Cascais | Águas de Cascais: about 90.6% from EPAL (2017) |
| Oeiras, Amadora | Oeiras council minutes, April 2025: EPAL supplies 99% |
| Vila Franca de Xira | SMAS: all water from EPAL |
| Loures, Odivelas | SIMAR quality reports name EPAL as bulk supplier of both zones (no share stated) |

## Caveats
- All rows are utility-level. The 86.5% is a share of EPAL's whole system, not measured per concelho.
- The Sintra source is a thesis; the Oeiras/Amadora one is a statement recorded in council minutes.
- epal.pt and smas-sintra.pt did not answer.

## Reuse terms
Found freguesias: 44 `not stated`, 22 `not checked`, 4 `not allowed` (Águas de Cascais, "all rights reserved").
See `PT/reuse.csv`.
