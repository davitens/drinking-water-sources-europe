# Braga district (PT_D03)

Search unit: the concelho (14 units). Results are in `PT_D03/units_result.csv`, written by `PT_D03/apply_sources.py`;
`expand_units.py` copies each concelho's row to its freguesias.

**Result (2026-12-21): 5 concelhos found (Braga, Vila Nova de Famalicão, Barcelos, Esposende: Surface water;
Cabeceiras de Basto: Groundwater). 153 of 347 parishes, 57% of the district's population. 9 needs check.**

## Method
All 14 concelhos were searched one by one: operator and municipal sites, then the regulator. Most operators do not say
where their water comes from. The main source is ERSAR's 2024 service-quality sheet per utility ("ficha da entidade
gestora", https://www.ersar.pt/pt_consumidor_qualidade-dos-servicos_pesquisa-por-entidade.html). Each sheet gives the
utility's bulk supplier ("Utilizador do(s) sistema(s) em alta"), the utilities it imports water from, and its number of
groundwater and surface intakes. A utility with only one kind of intake and no bulk supplier or imports is set to that
kind (medium). Utilities with both kinds, or with bought water whose origin is not given, are `needs check`: the sheets
give counts, not volumes.

## Rows
- Braga (AGERE): 1 surface intake, no wells, no bought water. River from a 2019 AGERE/Braga presentation, p.5
  ("Captação Cávado").
- Barcelos: operator says almost all water ("quase totalidade") comes from Águas do Norte's Areias de Vilar plant;
  Esposende Ambiente says that plant takes water from the Cávado.
- Esposende: operator page (Cávado, Areias de Vilar); ERSAR: no own intakes.
- Cabeceiras de Basto: 94 groundwater intakes, none surface, no bought water.
- Vila Nova de Famalicão: low, utility-level. No own intakes; buys from Águas do Norte (current user per Águas do
  Norte Relatório e Contas 2025, p.20) and some from Indaqua Santo Tirso/Trofa. A 1998 Águas do Cávado paper lists
  Famalicão in the Areias de Vilar system, whose intake is on the Cávado.
- Needs check: Guimarães and Vizela (Vimágua: 2 surface, 32 groundwater intakes), Vila Verde, Amares, Terras de Bouro
  (both kinds), Fafe (all from Águas do Norte, plant not named), Póvoa de Lanhoso, Vieira do Minho, Celorico de Basto
  (own wells plus bulk water).

## Opened sources
- ERSAR sheets, 2024: `.../pequisa-por-entidade/<entity>2024AAb.pdf` (URLs in the rows).
- Águas de Barcelos: https://aguasdebarcelos.pt/atividade/
- Esposende Ambiente: https://esposendeambiente.pt/informacao/rede-de-abastecimento-de-agua/
- Vimágua: https://www.vimagua.pt/s/113 (2 surface and 5 groundwater intakes in the main system; no shares).
- Águas do Norte, Relatório e Contas 2025: https://aw.adnorte.pt/uploads/2026/03/26/AdNorte-R-and-C-2025-69c545d447a13.pdf
  (municipalities served; no plant per municipality).
- Águas do Cávado (1998), APRH: https://www.aprh.pt/congressoagua98/files/com/119.pdf
- Braga presentation: https://ambiente.cascais.pt/sites/default/files/anexos/7_painel_2_boaspraticasnac_braga_ruimorais.pdf
- No origin found on: agere.pt, aguasdefafe.pt, famalicao.pt (água pages), amares.pt, cabeceirasdebasto.pt,
  cm-terrasdebouro.pt, povoadelanhoso.pt, cm-vilaverde.pt (ETA news). Unreachable: mun-celoricodebasto.pt (503),
  cm-vieiradominho.pt (DNS).

## Caveats
- ERSAR intake counts include intakes not used that year; with only one kind present the conclusion holds.
- Famalicão's subsystem membership comes from 1998; current bulk supply by Águas do Norte is from 2025.

## Reuse terms
ERSAR material may be copied with a reference to www.ersar.pt and "© ERSAR <year>. Todos os direitos Reservados"
(allowed with conditions). Operator pages: all rights reserved. See `PT/reuse.csv`.
