# Portugal, Leiria district (LAU_ID prefix 10): main drinking-water source per freguesia

Search unit: the concelho (16 units). Results are in `PT_D10/units_result.csv`, written by `PT_D10/apply_sources.py`;
`python data/search/expand_units.py PT_D10` copies each concelho's row to its freguesias (`PT_D10.csv`, 110 rows).

**Result (2026-12-21): 8 concelhos found, all Groundwater; 76 of 110 freguesias, 82% of the district's population.**

| Concelhos | Category | Confidence | Basis |
|---|---|---|---|
| Marinha Grande, Pombal | Groundwater | medium | 100% own wells (ERSAR 2023 volumes) |
| Batalha (78% own), Porto de Mós (66%), Caldas da Rainha (60%), Nazaré (60%) | Groundwater | medium | own abstraction is most of the water and every own intake is a well |
| Alcobaça (59% own) | Groundwater | low | 12 wells and 1 surface intake, volumes per intake not given |
| Leiria | Groundwater | low | 30% own wells; 70% bought from Águas do Centro Litoral ("exclusivamente, captada em furos subterrâneos", AdCL, 2026) and EPAL (share not given) |
| Bombarral, Óbidos, Peniche | needs check | | mostly Águas do Vale do Tejo water; AdVT's source for the Oeste not found |
| Alvaiázere, Ansião, Castanheira de Pera, Figueiró dos Vinhos, Pedrógão Grande | needs check | | APIN concelhos; APIN buys 87% from AdVT and AdCL, no source per concelho |

## Method
- ERSAR 2024 sheet per retail utility (bulk supplier, own intakes by kind) and ERSAR's 2023 base data per utility
  (water entering the system, bought in, own abstraction), as for Aveiro (D01).
- Rule: Groundwater when the utility's own abstraction is more than half of its water and all its own intakes are
  wells (medium); low when one own intake is surface water or the bought-in share's source is unknown.
- Every quote was checked against the ERSAR sheet text and the RTP/Lusa article.

## Reuse terms
See `PT/reuse.csv`: ERSAR sources and the RTP article `not checked`.
