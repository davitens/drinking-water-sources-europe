# Porto district (PT_D13): concelho-level redo

Search unit: the concelho (18 units). Results are in `PT_D13/units_result.csv`; `expand_units.py` copies each
concelho's row to its 243 freguesias. Earlier freguesia-level rows are replaced.

**Result (2026-12-11, new category rules): 14 concelhos found, all Surface water (12 AdDP low, utility-level; Valongo low;
Marco medium); 3 needs check (Santo Tirso, Trofa, Vila do Conde: Águas do Norte is bulk supplier, no intake named); 1 no
source found (Póvoa de Varzim: operator not identified). 196 of 243 parishes, 86% of the district's population.**

The earlier `Mixed` values are replaced: using both rivers and groundwater is not Mixed. AdDP's Relatório e Contas 2024
(https://www.addp.pt/content/uploads/2025/04/AdDP-RC-2024-1.pdf, pp. 51-52) gives the municipalities of each subsystem:
Lever (main source the Douro, about 85% of all water captured), Vale do Sousa (rivers only), Baixo Tâmega (Ovil river).
Marco: 24147 of 29337 people (82%) on the Torrão reservoir, from the operator's zone figures.

**Follow-up (2026-12-21): Vila do Conde and Póvoa de Varzim found, Surface water, low (`PT_D13/apply_ersar_2024.py`).
Now 16 found, 224 of 243 parishes, 94% of the population; 2 needs check (Santo Tirso, Trofa: one own well plus bought
water).** ERSAR's 2024 sheets (Ind. VConde, CM PVarzim) show no own intakes and Águas do Norte as the only supplier; a 1998
Águas do Cávado paper (https://www.aprh.pt/congressoagua98/files/com/119.pdf) lists both in the Areias de Vilar system,
whose intake is on the Cávado. Póvoa's operator is the municipality (ERSAR).

## Opened sources
- AdDP clients list, 2025 volumes: https://www.addp.pt/clientes/os-clientes/ . Lists 13 Porto-district concelhos as clients.
  Recheck of five entries (Gondomar, Paredes, Amarante, Penafiel, Matosinhos) passed.
- AdDP activity page: https://www.addp.pt/o-que-fazemos/atividade/ : "Captamos água em 6 rios (Douro, Paiva, Ferreira,
  Ferro, Vizela e Ovil) e numa origem subterrânea (Carregal – Ovar)". No split per concelho.
- AdDP Lever page: https://www.addp.pt/o-que-fazemos/infraestruturas/eta-de-lever/ : surface origin on the Douro and
  a sub-alluvial origin with 3 wells.
- Valongo PDM, Relatório de Caracterização, 7. Infraestruturas: Lever intakes on the Douro (surface).
- Companhia da Água Marco, qualidade da água: https://companhia-agua-marco.pt/qualidade-da-agua/ : "A captação é realizada
  na Albufeira do Torrão" (Tâmega); some zones groundwater; one zone bought from Águas do Norte. (aguasdomarco.pt redirects here.)
- INDAQUA Santo Tirso/Trofa, qualidade da água: https://www.indaquastirsotrofa.pt/qualidade-da-agua/ : three zones for
  Santo Tirso and Trofa; "Captada e tratada pela Entidade Gestora em Alta, Águas do Norte" (main zone). No intake named.
- INDAQUA Vila do Conde, qualidade da água: https://www.indaquavconde.pt/qualidade-da-agua/ : "A água fornecida é captada e
  tratada pela empresa Águas do Norte S.A." No intake named.
- Santo Tirso municipal page: https://www.cm-stirso.pt/servicos/areas-de-intervencao/ambiente-territorio-e-mobilidade/ambiente/agua
  : bulk "em alta" by Águas do Norte, S.A.
- Águas do Porto 2016 report, p. 13: bulk supply by AdDP.

## Caveats
- The 12 AdDP rows are utility-level. Part of the Lever water comes from sub-alluvial wells beside the Douro; the report
  counts them as Douro origin.

## Reuse terms
All 196 found rows rest on `not allowed` sources ("all rights reserved" or copying prohibited): AdDP, Companhia da Água
Marco, Câmara Municipal de Valongo. See `PT/reuse.csv`.
