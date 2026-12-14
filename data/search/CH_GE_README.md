# Canton de Genève (CH-GE) — main drinking-water source per municipality

Output: `data/search/CH_GE.csv` — **46 rows**: all 45 political communes of the canton plus the one lake
LAU area (`CH9760 Lac Léman (GE)`). Built by `CH_GE/build_ch_ge.py`; the municipality list is
`CH_GE/municipalities.csv` (spatial join, see below), the zone shares come from `CH_GE/zone_shares.py`.

## Result in one line

**45 of 45 communes are sourced** (all 504,128 inhabitants, 100 % of the file's population): 27 Surface
water, 13 Mixed, 5 Groundwater. Nothing is left `needs check`, and the 46th row is the lake LAU area.

| status | rows |
|---|---|
| found | 45 |
| needs check | 0 |
| no source found | 1 (lake area only) |

| found_category | rows |
|---|---|
| Surface water | 27 |
| Mixed | 13 |
| Groundwater | 5 |

| confidence | rows |
|---|---|
| medium | 40 |
| low | 5 |

**Important:** unlike every other Swiss canton searched so far, **no Geneva commune had a
trinkwasser.ch value**. `data/places_ch_communes.csv` holds 514 trinkwasser.ch rows and **none of them
is in Geneva** (checked both by LAU ID and by the raw map data: none of the 1,153 published supply areas
falls inside the canton's bounding box). So all 45 communes were searched from zero and there is **no
overlap and no duplicate** with the existing file.

## Municipality list

Swiss LAU IDs do not encode the canton, so the list is a spatial join (`CH_GE/build_municipalities.py`):
the representative point of every Swiss LAU 2021 polygon (`data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp`,
`CNTR_CODE == 'CH'`) is tested against the Genève polygon of the 26-canton GeoJSON
`https://raw.githubusercontent.com/codeforgermany/click_that_hood/main/public/data/switzerland.geojson`;
a second test (more than 50 % of the LAU area inside the canton) returns the same 46 units. Geneva's LAU
IDs happen to be a contiguous block (`CH6601`–`CH6645`), which the join confirms.

`CH9760 Lac Léman (GE)` has no population and no supply of its own; it is kept so the file covers the LAU
list exactly (the same convention as `CH_ZH`).

## Method: one region-wide pass on the SIG distribution zones

Geneva is the easiest Swiss canton for this dataset, because **one operator supplies it**:

> «La distribution publique de l'eau potable sur le territoire genevois est entièrement assurée par SIG.
> Excepté la commune de Céligny…» — ge.ch, *Réseau public de distribution*

SIG splits the canton into **four distribution zones defined by the origin of the water**, published both
on SIG's own page and as an **open vector layer** on the cantonal geoportal (SITG):

| Zone | Wording in the SITG layer (`DURETE`) | Origin | Rows | Category |
|---|---|---|---|---|
| 1 | `13.1° à 13.9°f (Eau du lac)` | Lake Léman only | 27 | Surface water |
| 2 | `13.1° à 24.8°f (Eau du lac et nappe de l'Allondon)` | lake + Allondon water table | 4 | Mixed |
| 3 | `18.7° à 20.4°f (Eau du lac et nappe du Genevois)` | lake + Genevois water table | 9 | Mixed |
| 4 | `18.9° à 22.1°f (Nappe du Genevois)` | Genevois water table only | 4 (+1 below) | Groundwater |

1. The four polygons were read from the SITG ArcGIS REST service and intersected with the LAU 2021
   polygons (`CH_GE/zone_shares.py`).
2. Each commune's **GHS-POP 2020 population** inside each zone gives the share (the area share was
   computed as a cross-check; the two weightings give the same category everywhere except the three
   borderline communes named in merge warning 3 — Cartigny, Confignon and Thônex — where the difference
   falls in fields, forest or the Rhône plain).
3. A kind above 50 % of that population wins; otherwise `Mixed`. Confidence `medium` when the winning
   zone holds ≥ 75 % of the commune's population, `low` below that.
4. Every row is marked `region-wide:` in `notes`, as `CONTRIBUTING.md` asks, and says `Utility-level:
   SIG is the only public drinking-water distributor in the canton.`

**Céligny** is the exception: ge.ch states «cette commune est rattachée aux services industriels de Nyon».
SI Nyon names Céligny among the communes its network covers and gives the 2025 split — sources 56 %, SAPAN
(filtered lake water) 28 %, water tables 16 % — so springs plus water tables are **72 % groundwater**
(`confidence=low`, `utility-level`).

## Datasets and leads (see also `data/search/CH/leads.md`)

| Source | URL | What it gave |
|---|---|---|
| SITG — Dureté du réseau d'eau potable SIG (`SIG_EAU_POTABLE_DURETE`), access level **A – Accès libre**, revised 2026-12-07 | https://sitg.ge.ch/donnees/sig-eau-potable-durete · REST: https://vector.sitg.ge.ch/arcgis/rest/services/SIG_EAU_POTABLE_DURETE/MapServer/0 | The four zone polygons and, in the `DURETE` attribute, each zone's origin. `source_url` of the 44 SIG rows. |
| SIG — L'Eau de Genève | https://ww2.sig-ge.ch/particuliers/offres/eau/offre-eau-de-geneve | Same four zones in words («Zone 1 : Eau du lac» … «Zone 4 : Nappe du Genevois»), the cantonal 90 % lake / 10 % groundwater figure and the 2025 composition per zone. Named in every SIG row's `notes`. |
| ge.ch — Réseau public de distribution | https://www.ge.ch/dossier/eau-potable-geneve/production-distribution-eau-potable/reseau-public-distribution | SIG is the only public distributor, except Céligny; zones 3 and 4 were historically fed by the Genevois table. |
| ge.ch — Qualité de l'eau potable | https://www.ge.ch/qualite-eau-potable/informer-qualite-votre-eau-potable | Céligny is attached to SI Nyon (the only per-commune attribution in the canton). |
| OCEau — storymap *Fiche 10* | https://app2.ge.ch/tergeoportal/apps/storymaps/stories/0a01f73bed884c2ca97a8eee0d068286 | Zones 1 and 4 supplied «exclusivement» by lake / Genevois table, zones 2 and 3 by «un mélange»; 11 pumping wells. |
| ge.ch — Les eaux souterraines | https://www.ge.ch/dossier/eau-potable-geneve/ressources-naturelles-notre-canton/eaux-souterraines | Canton-level 10–20 % groundwater; Vessy artificial recharge (Arve) ~9 Mm³/yr. |
| SIG — Bilan annuel de l'eau potable 2025 | https://media.sig-ge.ch/documents/particuliers/nos_offres/eau/bilan_eau_potable.pdf | Per-zone 2025 composition; confirms the zone names. |
| SI Nyon — L'essentiel sur l'eau | https://www.sinyon.ch/nos-energies/eau/l-essentiel-sur-l-eau/ | Céligny: member commune, 2025 shares 56 / 28 / 16. |

## What was not found / not searched

- **No per-commune origin statement exists.** SIG publishes by zone, not by commune, and the canton says
  so explicitly: the results are given per distribution zone. Four commune websites were opened
  (`geneve.ch`, `vernier.ch`, `meyrin.ch`, `carouge.ch`): they discuss consumption, rainwater and
  greening, name SIG as the supplier, and never state the origin. The commune-by-commune pass therefore
  adds nothing in Geneva; the zone layer replaces it.
- **The network cadastre is closed.** `CAD_SS_EAU_POTABLE_INSTALL/_NOEUD/_CONDUITE` (pipes, nodes,
  installations) are level **B – Accès restreint**: authorisation needed. They would not give an origin
  either.
- **`needs check`: 0 rows.** No municipality was abandoned.

## Merge warnings

1. **The category is a zone, not a measurement.** Each row says which of SIG's four zones the commune's
   population sits in; the colour therefore comes from the operator's own zone map, not from a per-commune
   analysis. `medium` rows lie ≥ 75 % inside one zone; `low` rows straddle two.
2. **The 13 `Mixed` rows are the honest weak spot.** Zones 2 and 3 are *defined* as a blend of lake water
   and a water table and **SIG publishes no share for them**, so the majority kind is unknown. They are
   typed `Mixed` because that is what the source describes; a maintainer who prefers the stricter reading
   ("neither kind is shown to be above 50 %, so no category") can turn these 13 into `needs check` by
   editing the `found_category` — the list is: Aire-la-Ville, Avully, Avusy, Bardonnex, Chancy,
   Confignon, Dardagny, Laconnex, Perly-Certoux, Plan-les-Ouates, Russin, Soral, Troinex.
3. **Razor-thin majorities** (kept, `low`): Thônex 50.8 % zone 4 vs 49.2 % zone 1 → Groundwater;
   Cartigny 50.1 % zone 1 vs 49.9 % zone 2 → Surface water; Confignon 51.3 % zone 3 vs 48.7 % zone 1 →
   Mixed. A 1 km population grid cannot settle these, and weighting **by area instead of population flips
   all three** (Cartigny → Mixed, Confignon → Surface water, Thônex → Surface water). Treat them as
   borderline; the data are in `CH_GE/zone_shares.csv` (both shares).
4. **Céligny crosses the canton border**: it belongs to Geneva but is supplied by the Vaud utility SI Nyon.
   The row rests on SI Nyon's *system-wide* 2025 split (72 % groundwater), `low`, `utility-level`.
5. **Perchlorates.** ge.ch says that because of perchlorate in parts of the Genevois table «la majorité des
   réseaux genevois est alimentée par l'eau du lac». If zones 3 and 4 have since been re-fed with lake
   water, the 4 Groundwater rows (Chêne-Bougeries, Chêne-Bourg, Thônex, Veyrier) would be too strong. The
   2025 SIG composition still labels zone 4 «Nappe du Genevois» and its hardness (19.3–21.2 °f, against
   12.8–13.9 for lake water) is unchanged, which is why the label was kept.
6. **Artificial recharge.** The Genevois table is partly fed by the Vessy plant, which infiltrates Arve
   water (~9 Mm³/yr). Under the project rule "river water infiltrated into an aquifer counts as surface
   water", a reviewer might argue for `Surface water` on those rows; not applied, because the source calls
   it a groundwater table and the recharge is a minority contribution.
7. **Layer staleness.** The `DURETE` values in the SITG layer match the 2024 bilan; the 2025 bilan gives
   slightly different ranges (zone 3 19.5–20.0 instead of 18.7–20.4). The **origin labels are unchanged**,
   which is all the rows use. The layer is refreshed monthly.
8. **No duplicate LAU IDs** with `data/places_ch_communes.csv` (zero Geneva rows there). `CH9760` is a
   lake area with population 0.
9. Municipality names follow LAU 2021 (`Carouge (GE)`, `Corsier (GE)`).

## Reuse terms

| reuse | found rows |
|---|---|
| allowed with conditions | 44 (SITG open data, level A: attribution "Données SITG" + extraction date required) |
| not allowed | 1 (SI Nyon, for Céligny: reproduction and reuse forbidden without written consent) |
| not stated | 0 |

Sources behind `found` rows that are **not allowed**: **Services industriels de Nyon** (`sinyon.ch`
legal notice). Note that the four zone names are also read from the SIG page, whose legal notice forbids
reproduction and incorporation into another publication; every row's `source_url` is therefore the SITG
layer (level A open data), which carries the same origin labels, so the values can be republished with
attribution even though the SIG prose cannot.

## Five rechecked `found` rows (2026-12-10)

Each was re-opened against the live SITG query (`.../SIG_EAU_POTABLE_DURETE/MapServer/0/query`) and the
quote in `evidence` compared with the `DURETE` attribute of the polygon.

| lau_id | municipality | category | Quote checked against the layer | Share |
|---|---|---|---|---|
| CH6602 | Anières | Surface water | `13.1° à 13.9°f (Eau du lac)` ✔ | 100 % zone 1 |
| CH6604 | Avusy | Mixed | `18.7° à 20.4°f (Eau du lac et nappe du Genevois)` ✔ | 100 % zone 3 |
| CH6613 | Chêne-Bourg | Groundwater | `18.9° à 22.1°f (Nappe du Genevois)` ✔ | 100 % zone 4 |
| CH6637 | Russin | Mixed | `13.1° à 24.8°f (Eau du lac et nappe de l'Allondon)` ✔ | 99.7 % zone 2 |
| CH6638 | Satigny | Surface water | `13.1° à 13.9°f (Eau du lac)` ✔ | 87.3 % zone 1 |

`source_url` for all five is https://sitg.ge.ch/donnees/sig-eau-potable-durete (the layer's catalogue
page, opened), and the `notes` of each name SIG's page where the same zone is written out in words.

## Figures for the README only (not in the CSV)

- Canton of Geneva, SIG: «L'Eau de Genève provient à 90% du Lac Léman et à 10% des nappes phréatiques du
  canton.» The 2024 financial report says 85 % lake. The canton's dossier says «Le lac Léman … fournit 80
  à 90% de l'eau potable consommée dans le canton» and «10 à 20% de notre eau potable provient des nappes
  souterraines».
- 57 million m³ distributed in 2025; 4,701 samples, 95,032 analyses, 0.9 % non-compliant samples.
- SIG drills the lake at 40 m depth at two points; the Genevois table is exploited by 10 wells in the
  canton, the Allondon table by the single Russin well.

## Files

| File | Contents |
|---|---|
| `data/search/CH_GE.csv` | the search table (46 rows) |
| `data/search/CH_GE/municipalities.csv` | LAU list from the spatial join |
| `data/search/CH_GE/build_municipalities.py` | builds the municipality list |
| `data/search/CH_GE/zone_shares.py` | downloads the four zone polygons, intersects them with the communes, population-weights the shares → `zone_shares.csv` |
| `data/search/CH_GE/build_ch_ge.py` | applies the reading rules and writes `CH_GE.csv` |
| `data/search/CH/leads.md` | 32 checked Swiss leads, 11 of them added for Geneva |
| `data/search/CH/reuse.csv` | reuse terms: 3 rows added (SITG layer, SIG, canton) and the existing SI Nyon row filled in |
