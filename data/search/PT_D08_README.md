# Faro district (PT_D08, Algarve)

Search unit: the concelho (16 units). Results are in `PT_D08/units_result.csv`, written by `PT_D08/apply_sources.py`;
`expand_units.py` copies each concelho's row to its freguesias.

**Result (2026-12-21): 5 concelhos found, all Surface water, low, utility-level (Faro, Olhão, Silves, Lagos,
Vila Real de Santo António). 21 of 67 parishes, 44% of the district's population. 11 needs check.**

## Method
Every concelho's retail utility buys bulk water from Águas do Algarve (AdA). ERSAR's 2024 sheet per utility
(https://www.ersar.pt/pt_consumidor_qualidade-dos-servicos_pesquisa-por-entidade.html) gives each utility's bulk
supplier, imports and number of own intakes. AdA's Relatório e Contas 2024 (p.47-48) gives the bulk system's intake by
origin: 59.5 hm3 surface (Odelouca, Odeleite-Beliche, Funcho, Bravura) and 10.3 hm3 groundwater, i.e. 85% surface
(83-95% in 2020-2024, a drought period).

- **Found (low, utility-level):** utilities with no own intakes that buy only from AdA (Lagos, Olhão, Vila Real de
  Santo António) or from AdA plus a neighbour that is itself an AdA user (Faro imports from Loulé, Silves from
  Albufeira; shares not given). AdA does not say which reservoir supplies which concelho, so `water_body` is blank.
- **Needs check:** the other 11 concelhos have their own groundwater intakes (1 to 39) besides AdA water, and no
  shares are given. Loulé has four utilities (CM de Loulé with 34 wells; Inframoura, Infralobo, Infraquinta with none).

## Leads not used
- AdA's page "Disponibilidades hídricas" gives reservoir levels only. AdA's 2024 billing shares per utility (R&C p.52)
  do not give the utilities' own well volumes, so they do not settle the mixed concelhos.

## Reuse
ERSAR: allowed with conditions (reference to www.ersar.pt). AdA: all rights reserved; cited in evidence only.
