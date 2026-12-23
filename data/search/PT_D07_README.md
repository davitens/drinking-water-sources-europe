# Évora district (PT_D07)

Search unit: the concelho (14 units). Results are in `PT_D07/units_result.csv`, written by `PT_D07/apply_sources.py`;
`expand_units.py` copies each concelho's row to its freguesias.

**Result (2026-12-21): 5 concelhos found. Évora: Surface water (Monte Novo reservoir). Mora, Vila Viçosa, Vendas Novas,
Montemor-o-Novo: Groundwater. 9 needs check. (Viana do Alentejo was found in #7 and moved back to needs check:
its AgdA system, Alvito, also has a surface intake.)**

## Method
- ERSAR 2024 sheet per municipal utility (bulk supplier, imports, own intakes by kind), as for Braga and Faro.
- Águas Públicas do Alentejo (AgdA) Relatório e Contas 2025, p.52: AgdA's intakes per member municipality, surface
  and groundwater. Vendas Novas (0 surface / 12 groundwater) and Montemor-o-Novo (0/30) are in the Bica Fria / Minutos
  system, which has no surface intake at all; with municipal utilities that have no surface intake and buy only from AgdA, every intake serving them is groundwater.
- Évora: the city's urbanisation plan (Relatório 7 Infraestruturas, p.4) says the city is supplied from one source, the
  Monte Novo reservoir and its treatment plant. The city's parishes hold about 80% of the concelho; rural areas use
  wells (p.11), so the rural parishes may in fact be groundwater (the row is concelho-level).
- Mora and Vila Viçosa: ERSAR shows only groundwater intakes and no bought water.

## Needs check
Borba, Mourão, Portel and Redondo buy all their water from Águas do Vale do Tejo, which does not say which plant
(Monte Novo, Vigia, Alqueva links) supplies each; Alandroal and Reguengos de Monsaraz add own wells; Arraiolos has one
own surface intake plus wells and AgdA water; Estremoz's ERSAR sheet reports no intake data.

## Reuse
ERSAR: allowed with conditions. AgdA: all rights reserved. Câmara Municipal de Évora: not checked.
