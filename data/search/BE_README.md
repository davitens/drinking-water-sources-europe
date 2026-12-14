# Belgium (BE) — main drinking-water source per municipality

Output: `data/search/BE.csv` — 581 rows, one per GISCO LAU 2021 unit (`CNTR_CODE == 'BE'`), which is exactly the
Belgian municipality list (300 Flanders, 262 Wallonia, 19 Brussels). Every municipality appears once; nothing is blank.

Build: `python3 data/search/BE/build_be.py` (inputs are the CSV extracts in this folder, listed at the end).

## Result

| Status | Count |
|---|---|
| found | 581 |
| needs check | 0 |
| no source found | 0 |

| Category | Flanders | Wallonia | Brussels | Total |
|---|---|---|---|---|
| Groundwater | 152 | 190 | 19 | **361** |
| Surface water | 146 | 31 | 0 | **177** |
| Mixed | 2 | 41 | 0 | **43** |

| Confidence | Flanders | Wallonia | Brussels | Total |
|---|---|---|---|---|
| high | 0 | 194 | 0 | **194** |
| medium | 153 | 68 | 0 | **221** |
| low | 147 | 0 | 19 | **166** |

No municipality remains to be researched. What differs by region is the *strength* of the evidence:

- **Wallonia (high/medium)** — the SPW publishes a quality report for every distribution zone (ZDE) that states the
  origin of the water ("Eaux souterraines" / "Eau de surface") and the intake sites. The ZDE polygons were intersected
  with the communes, so each commune is classified by the zones that actually serve its population.
- **Flanders (medium/low)** — the commune → supply area (`leveringsgebied`) mapping is official and complete, but VMM
  publishes raw-water volumes only per supply area / company, not per commune. The category is therefore the source mix
  of the company or De Watergroep sub-area, not a commune measurement (see "Merge warnings").
- **Brussels (low)** — one operator (Vivaqua) supplies all 19 communes; the 80/20 groundwater–surface split is regional
  and the per-commune membership of the three distribution zones is not published as a table.

## Main datasets

| Region | Dataset | URL | Unit | What it gives |
|---|---|---|---|---|
| Wallonia | Zones de distribution en eau (ZDE) + quality report per zone, SPW ARNE / AQUAWAL | layer: https://geoportail.wallonie.be/catalogue/ee453149-a2d1-483c-814a-7ff73a7e4431.html · report: `https://cartodoc.wallonie.be/documents/Edition/ZDE/Fiche_ZDE/rapport_qualite_<ZONE>_2025.html` | distribution zone polygon (641) + one quality report per zone | **Supply**: "Origine de l'eau" (groundwater / surface) and the intake sites for each zone |
| Wallonia | Captages en Wallonie (SPW ARNE – DESO, BD Dix-sous) | https://geoportail.wallonie.be/catalogue/0f8ad59d-d3e5-4144-acd2-9153d0adce74.html | intake point | cross-check: active *public-supply* groundwater captures and the 7 surface-water intakes, with 2022 volumes for the surface ones |
| Wallonia | Production d'eau de distribution (État de l'environnement wallon) | https://etat.environnement.wallonie.be/contents/indicatorsheets/RESS%203.html | region | context: 77% of public-supply abstraction is groundwater (2020) |
| Flanders | VMM "Kwaliteit drinkwater per leveringsgebied" 2024, tab *Leveringsgebieden* | https://vmm.vlaanderen.be/feiten-cijfers/water/drinkwater/kwaliteit-drinkwater-per-leveringsgebied | commune → leveringsgebied → water company | **complete** commune → supply-area mapping (643 rows, 350 commune names) |
| Flanders | VMM Strategisch Plan Waterbevoorrading 2026-2032, tabel 1 (and Drinkwaterbalans 2024, tabel 3) | https://vmm.vlaanderen.be/publicaties/strategisch-plan-waterbevoorrading-openbare-drinkwatervoorziening-2026-2032 · https://vmm.vlaanderen.be/publicaties/drinkwaterbalans-voor-vlaanderen-2024 | bevoorradingsgebied (9) / company (6) | raw-water volume per supply area split groundwater / surface water, 2024 |
| Flanders | WFS "Vlaamse Leveringsgebieden Drinkwater" | https://geo.api.vlaanderen.be/DWD-WaterSupplyZones/wfs | polygon | zone geometries (attributes: name + company only, no source type) |
| Brussels | Vivaqua — Qualité de l'eau | https://www.vivaqua.be/fr/qualite-de-leau/ | region | 80% groundwater / 20% surface, 3 distribution zones with consumer numbers (1/1/2025) |
| Brussels | Bruxelles Environnement — Eau de distribution | https://environnement.brussels/citoyen/outils-et-donnees/etat-des-lieux-de-lenvironnement/eau-de-distribution-approvisionnement-et-consommation | region | 70% groundwater / 30% surface (2024); 97% of the water is abstracted in Wallonia |

Municipality-level statements were added where they exist and override the utility value: Kortrijk
(https://www.kortrijk.be/drinkwater — north surface water from De Gavers, south groundwater from Kooigem → Mixed) and
Ghent (https://stad.gent/.../241001_DO_Hemelwater-%20en%20droogteplan%20stad%20Gent_v5.pdf — 51% Water-link, 31% Vivaqua,
4% De Watergroep, 2% Evides, 12% own production, i.e. Meuse-basin surface water).

## Method (so the merge step can judge the rows)

**Wallonia.** For each of the 641 ZDE polygons (639 with a 2025 report; two zones created in 2026 have none yet) the 2025 quality report gives the origin per intake in the zone. A zone is
*Groundwater* if all its intakes are groundwater, *Surface water* if all are surface, *Mixed* if it lists both (the reports
give no volume per intake, so a two-source zone cannot be split). Each zone's reported population was distributed over
the communes by the share of the zone's area falling in each commune; each commune is then classified by the majority
(population-weighted) zone class: *Mixed* if mixed zones hold >50% of the population, otherwise the larger of groundwater
and surface. The share is written in `notes`, so a row with 54% is visibly weaker than one with 100%. Confidence is
`high` at ≥95% of the population, `medium` below. `evidence` quotes the zone's own origin lines; `source_url` is that
zone's report.

**Flanders.** The VMM leveringsgebieden table assigns every statistical sector (hence every commune) to a supply area.
Category = the raw-water mix of that supply area in 2024 (VMM Strategisch Plan tabel 1): Pidpa, De Watergroep Mid-Oost and
De Watergroep Oost are 100% groundwater; Water-link is 100% surface water; De Watergroep West is 71% surface and Mid-West
66% surface; Farys produces 84% surface water itself and buys 89% of what it delivers, 57.5% of it from Water-link. A
commune covered by more than one supply area takes the largest one and is flagged in `notes`.

**Brussels.** Vivaqua supplies all 19 communes. 1,550,091 of 1,950,496 consumers are on the groundwater zone, 392,196 on
the surface-water zone, 8,209 on the mixed zone (Vivaqua, 1/1/2025); Bruxelles Environnement reports 70/30 for 2024.
Groundwater therefore applies to the Region as a whole, but the zone of an individual commune is not published.

## Validation

Weighting the rows by `population` reproduces the official regional splits almost exactly, which is a useful check that
the per-commune assignment is not drifting:

| Region | Result (population-weighted) | Official figure |
|---|---|---|
| Flanders | 54.3% surface / 44.0% groundwater / 1.7% mixed | VMM 2024: 54.3% surface, 45.7% groundwater of raw water won |
| Wallonia | 76.4% groundwater / 12.0% surface / 11.5% mixed | SPW 2020: 77.0% groundwater of public-supply abstraction |
| Brussels | 100% groundwater | Vivaqua 2025: 80% groundwater / 20% surface |
| Belgium | 60.2% groundwater / 35.1% surface / 4.6% mixed | — |

## Merge warnings

1. **Utility-level rows (166 of 581, all `low`; a further 153 Flemish rows are sub-area averages at `medium`).**
   147 Flemish rows are the company/sub-area source mix applied to a commune, and 19 Brussels rows are the regional
   Vivaqua split. The remaining 153 Flemish `medium` rows are De Watergroep Mid-Oost/Oost communes, where the sub-area
   is 100% groundwater, or Pidpa/Water-link/Aquaduin communes, where the company uses one source type only. They are not commune measurements. If the map treats
   `low` confidence as too weak for an original value, these should fall back to the existing averages
   (`places_national_average_communes.csv`: Flanders = Surface water, Wallonia = Groundwater). The dataset's own
   `current_category`/`current_value_type` columns record those averages so the change is visible.
2. **Wallonia contradicts the existing Walloon average in 31 + 41 communes.** The current average is "Groundwater, ~75%".
   The zone data show 31 communes that are clearly surface-water fed (Verviers, Dison, Herve, Soumagne, Blegny, Neupré,
   Engis, Malmedy, Stavelot, Bastogne, Bertogne, Fauvillers, Sainte-Ode, Wellin, Rendeux, Marche-en-Famenne, Doische,
   Martelange, Waterloo, Braine-l'Alleud, …) and 41 that are genuinely mixed (Genappe, Chastre, Villers-la-Ville,
   Viroinval, Couvin, Eupen, Jalhay, Raeren, Spa, …). These come from the surface works at Eupen (Vesdre), Jalhay
   (Gileppe), Houffalize (Nisramont), Couvin (Ry de Rome), Waimes (Robertville) and from purchases of Meuse water
   (Vivaqua Lustin, Tailfer and Modave) in Walloon Brabant and the Verviers area.
3. **Flanders: 146 surface-water communes rest on a company or sub-area average.** De Watergroep West (71% surface) and Mid-West
   (66% surface) are internally heterogeneous — Kortrijk alone is surface in the north and groundwater in the south.
   Treat these rows as averages in substance even though they are marked `found`. `notes` says so on every row.
4. **No duplicate IDs, no missing population.** `lau_id` = GISCO `LAU_ID` (NIS code). All 581 rows carry `POP_2021` from
   the GISCO LAU 2021 file. Municipality names are the local-language names; the LAU layer gives the Dutch form for many
   Walloon communes (Luik, Bergen, Bastenaken) and those were replaced by the French names (Liège, Mons, Bastogne) —
   join on `lau_id`, never on the name.
5. **The January 2025 municipal mergers are not reflected** (Bilzen-Hoeselt, Tongeren-Borgloon, Pajottegem,
   Tessenderlo-Ham, Beveren-Kruibeke-Zwijndrecht, Hasselt, Lochristi, Lokeren, Tielt, Wingene, …). The VMM table is dated
   01/01/2024 and therefore matches the LAU 2021 list exactly; a later LAU year will need the successor communes mapped.
6. **Baarle-Hertog** is listed under Pidpa by VMM, while the Flemish regulator notes that the Dutch company Brabant Water
   also supplies part of the enclave. Both are groundwater-based, so the category is unaffected.
7. **Round-trip caveat on the Walloon population weighting.** A zone's population is spread over communes by area. For a
   commune where a dense small zone and a large rural zone coexist, the dense zone is not over-weighted; the `notes`
   share is the thing to check on individual rows.

## Files in this folder

| File | Contents |
|---|---|
| `municipalities.csv` | the 581 LAU units with region, province, population |
| `wall_names.csv` | French names for the Walloon communes (LAU uses the Dutch form) |
| `vmm_leveringsgebieden.csv` | VMM 2024 extract: commune → leveringsgebied → company → statistical sectors |
| `wall_zde.csv` | per commune: population-weighted shares of groundwater / surface / mixed zones and the resulting class |
| `wall_zde_dominant.csv` | the dominant ZDE per commune with its distributor, origin lines and report URL |
| `pub_gw.csv` | active public-supply groundwater captures per Walloon commune (SPW CAPTAGES, 2022) |
| `scripts/build_be.py` | builds `../BE.csv` from the above |
