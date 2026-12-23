# Faro district (PT_D08, Algarve)

Search unit: the concelho (16 units). Results are in `PT_D08/units_result.csv`, written by `PT_D08/apply_sources.py`;
`expand_units.py` copies each concelho's row to its freguesias.

**Result (2026-12-22, second pass): 14 concelhos found, all Surface water, low, utility-level. 60 of 67 parishes,
97% of the district's population. 2 needs check (Monchique, Vila do Bispo).**

(First pass, 2026-12-21: 5 concelhos found: Faro, Olhão, Silves, Lagos and Vila Real de Santo António.)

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

## Second pass (2026-12-22): import shares
ERSAR's base data for 2023 (<https://ersarwebsitedocsstorage.blob.core.windows.net/documents/docs/dados_indicadores/Relatorio_Indicadores_Dados_2023.xlsx>,
sheet `Dados_2023`) gives, for each retail utility, the water entering the system (`dAA048b`) and the treated water
imported (`dAA049b`). The import share times AdA's lowest surface share in 2020-2024 (83%) is a floor for the surface
share. Where that floor is above 50%, the concelho is typed Surface water (low).

| Concelho | Utility | Imported 2023 | Surface floor |
|---|---|---|---|
| Albufeira | CM de Albufeira | 99.8% | 83% |
| Alcoutim | CM de Alcoutim | 86.8% | 72% |
| Aljezur | CM de Aljezur | 100% | 83% |
| Castro Marim | CM de Castro Marim | 99.7% | 83% |
| Lagoa | CM de Lagoa | 96.3% | 80% |
| Loulé | CM de Loulé | 90.1% | 75% |
| Portimão | EMAR de Portimão | 100% | 83% |
| São Brás de Alportel | CM de São Brás de Alportel | 99.5% | 83% |
| Tavira | Taviraverde | 99.2% | 82% |

Not typed:
- **Vila do Bispo:** 61% imported, which gives a floor of 51%. That is too close to the line, given the year mismatch.
- **Monchique:** own abstraction not reported (NR).

The figures for five utilities were rechecked against a fresh download of the workbook. The AdA quote was rechecked
against the downloaded Relatório e Contas 2024. Loulé's three private concessions (Inframoura, Infralobo, Infraquinta)
have no own intakes.
