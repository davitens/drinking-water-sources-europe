# Canton de Neuchâtel (CH-NE): drinking-water source search

Neuchâtel is a **karst-and-spring canton**. Its water comes from the spring catchments in the **Gorges de l'Areuse**
(the city of Neuchâtel's 1887 aqueduct, which also feeds Boudry, Milvignes, Rochefort, Les Ponts-de-Martel and
La Chaux-de-Fonds), from hundreds of communal springs and wells in the Jura and the Vallée de la Brévine, and — for
28 % of the city of Neuchâtel's water and as a reserve for the whole canton — from **Lake Neuchâtel**, pumped at
Champ-Bougin and distributed through the SIVAMO (Val-de-Ruz / Montagnes) and CEN (eastern littoral) syndicates.

`data/search/CH_NE.csv` has one row per Neuchâtel LAU 2021 unit: **31 rows**. Swiss LAU ids do not encode the canton,
so the list was built with a spatial join of the GISCO LAU 2021 polygons with the swisstopo cantonal boundary
(`CH_NE/build_municipalities.py`); the nearest unit at the cut is the lake unit `Bielersee (NE)` at 84 % overlap, which
is dropped (no population), so the cut is not sensitive. Total population 176,496 (`POP_2021`).

## Counts

| Status | Rows | Population |
|---|---|---|
| `found` | 28 | 174,603 (98.9 % of 176,496) |
| `needs check` | 2 | 1,681 (La Sagne, Les Verrières) |
| `no source found` | 1 | 212 (Les Planchettes) |
| **total** | **31** | **176,496** |

| Category (`found` rows) | Rows |
|---|---|
| Groundwater | 28 |
| Surface water | 0 |
| Mixed | 0 |

| Confidence (`found` rows) | Rows |
|---|---|
| high | 22 |
| medium | 4 (Les Brenets, La Brévine, Saint-Blaise, Le Landeron) |
| low | 2 (La Chaux-du-Milieu, Le Cerneux-Péquignot: SEVAB utility-level) |

Population is GISCO `POP_2021`, as `data/search/lau_2021_list.csv` gives it. No row is Surface water or Mixed, so all
three `water_body` columns are blank — including the city of Neuchâtel, whose 28 % lake share does not change its
groundwater majority (the rules ask for a water body only on Surface-water, Bank-filtration and Mixed rows).

## Datasets used

| Dataset | URL | What it gave | Rows |
|---|---|---|---|
| **Viteos SA — "Qualité de votre eau potable", fiche info 2025** (one PDF per network) | https://www.viteos.ch/qualite-eau/ | **The region-wide source.** Viteos runs the water of Neuchâtel, La Chaux-de-Fonds, Le Locle, Val-de-Ruz, the Vallée de la Brévine (SEVAB) and the two reserve networks SIVAMO and CEN — about 70 % of the canton's population. Each PDF carries a "Provenance" line with the shares, e.g. Neuchâtel "Eau des captages dans les Gorges de l'Areuse (72% en moyenne annuelle) et du lac (28%)", Val-de-Ruz "Captages propres (75% de l'approvisionnement en 2025), Neuchâtel (13%) et SIVAMO (en moyenne 12%)". | 16 |
| **Eli10 SA — "Qualité de votre eau potable", fiche info 2025** | https://eli10.ch/eau/ (fiches at `https://eli10.ch/wp-content/uploads/2026/02/MS_Fiche_eau_2025_eli10.pdf` etc.) | The communal network operator of Boudry, Cressier, Le Landeron, Milvignes and Saint-Blaise: per-commune "Provenance" paragraph. Its own page adds the system statement "Eli10 n'utilise pas l'eau du lac, ni des cours d'eau, mais exploite des sources gravitaires et des nappes phréatiques/puits de captages". | 4 |
| **Commune de La Grande Béroche — fiches "Qualité de l'eau" 2025** (Bevaix, Fresens, Gorgier, Montalchez, Saint-Aubin-Sauges, Vaumarcus-Vernéaz) | https://www.lagrandeberoche.ch/vie-quotidienne/services-industriels/eau | One sheet per village with "Provenance de l'eau": Treytel and Pontet wells, the Onnens well and the Ste-Croix springs. | 1 |
| **Commune de Rochefort — Réseau d'eau potable, résumé des analyses 2025** | https://www.rochefort.ch/vie-quotidienne/services-industriels/eau | "Provenance de l'eau et système de traitement" village by village (Brayons, Balizet, Areuse aqueduct). | 1 |
| **Commune de Cortaillod — Rapport du Conseil général du 22.06.2023** | https://www.cortaillod.ch/fileadmin/SICO/Cortaillod/Documents/Politique/Conseil_general/Seances_du_Conseil_general/2023/22.06.2023/2.Rapp_Credit-RenovationSourcesAugesChevaliere_20230620_jmp.pdf | "L'alimentation en eau de la Commune est assurée d'une part par le captage de la Tertillière et d'autre part par des sources situées dans la forêt de la Montagne de Boudry" (the well feeds 80 % of the population). | 1 |
| **Commune des Ponts-de-Martel — Eau** | https://www.lesponts-de-martel.ch/vie-quotidienne/services-industriels/eau | Sources des Combes-Dernier + La Chaux-de-Fonds (Moyats) as make-up. | 1 |
| **Commune de Brot-Plamboz — Fiche info qualité de l'eau potable 2025** | https://www.brot-plamboz.ch/fileadmin/SICO/Brot-Plamboz/user_upload/BP_Fiche_eau_2025.pdf | "Provenance: Réseau de la ville de La Chaux-de-Fonds." | 1 |
| **Commune de La Côte-aux-Fées — Devoir d'information réseau d'eau potable 2023** | https://www.lacote-aux-fees.ch/fileadmin/SICO/LaCote-aux-Fees/Service_des_eaux/DI_Cote_aux_Fees_2023.pdf | "l'eau délivrée dans le réseau de La Côte-aux-Fées provenait en intégralité des sources de l'Areuse via le SEMVER". | 2 |
| **Commune de Val-de-Travers — Plan général d'approvisionnement en eau (PGA)** | https://www.val-de-travers.ch/page/plan-general-dapprovisionnement-en-eau-pga | "Onze ressources, composées de quatre groupes de puits et de cinq groupes de sources". | 1 |
| **Ville de Neuchâtel — Rapport 23-015 au Conseil général (28.06.2023)** | https://www.neuchatelville.ch/fileadmin/sites/ne_ville/fichiers/votre_commune/CG_NEO/CG_NEO_rapports_objets/23-015_Rapport_concernant_les_demandes_de_credit_d_investissement_pour_divers_projets_dans_le_domaine_de_l_eau_et_l_harmonisation_des_reglementations_sur_l_eau_et_l_assainissement.pdf | Per-sector split of the city's water and Valangin's ("puits du Sorgereux : environ 80% - sources des Huitains-du-Haut : environ 20%"), plus the list of communes the aqueduct supplies. | 1 |
| **Commune de Milvignes — PGA, rapport technique 27.05.2020** | https://www.milvignes.ch/fileadmin/Milvignes/Documents/Recueil_systematique/7_Environnement__amenagement/2020.06.11_-_Plan_general_approvisionnement_en_eau_potable_PGA.pdf | The commune's whole supply described locality by locality; quoted in the Milvignes notes (the row's value comes from the Eli10 fiche). | (context) |

### How a row was read

1. A source that gives a share above 50 % wins. Neuchâtel 72 % Areuse springs / 28 % lake → Groundwater.
2. Spring water and wells/boreholes are both groundwater. The Areuse-gorge "captages" are spring catchments (the
   Moyats plant "centralise les eaux des captages situés sur la rive gauche de l'Areuse"; trinkwasser.ch reads
   Neuchâtel's Areuse water as spring water), so they count as groundwater.
3. The **SIVAMO** and **CEN** networks are reserve supplies, not base supply. Both were created for that purpose
   ("afin de fournir de l'eau d'appoint et de secours"), and the suppliers' own sheets give them as a percentage of a
   commune's water (12 % at La Chaux-de-Fonds, 12 % at Val-de-Ruz, 7 % at Le Locle, 30 % at Les Brenets, 19 % of the
   SEVAB network). Their lake share is counted where the source gives a percentage, which is why the four `medium`
   rows stay groundwater: lake shares of 8 %, 11 %, 20 % and an unquantified CEN part.
4. Where a supplier's sheet covers several communes without a per-village sentence (the SEVAB network for
   La Chaux-du-Milieu and Le Cerneux-Péquignot), the row is `low` and the notes say "utility-level".

## What was not searched, and open ends

- **Not searched at all:** nothing was skipped for the time box. All 31 units were looked at. Three remain without a
  value:
  - **Les Planchettes** (`no source found`): the village has no mains water network at all — its council president told
    RTN in July 2026 that "le village n'est pas relié à un réseau d'eau courante"; households and farms live on private
    springs and cisterns. There is no municipal supply to type.
  - **La Sagne** (`needs check`): the commune owns its network and buys La Chaux-de-Fonds water when short, but names
    no resource of its own; its two annual quality sheets are image-only PDFs with no readable text.
  - **Les Verrières** (`needs check`): the hamlet of Mont-des-Verrières is on the SEMVER network (Areuse springs,
    documented), but the village's own communal network is described nowhere found — neither the commune's website
    (no water page), nor the canton, nor the press beyond the September 2025 bacteriological alert.
- **No PGA published** for 27 of the 31 communes: the canton lists validated PGA only for Milvignes, Val-de-Travers,
  Val-de-Ruz and Le Locle.
- **No cantonal register of supply zones** exists in the public part of the SITN geoportal (its water theme carries
  only watercourses, water bodies, ecomorphology and protection zones).
- **trinkwasser.ch** carries only seven supply areas for the canton and only one Neuchâtel LAU unit in
  `data/places_ch_communes.csv`. The suppliers' own 2025 sheets are newer and more explicit and were used instead.

## Merge warnings

- **No duplicate `lau_id`**, every listed unit has exactly one row.
- **One row contradicts an existing value.** `data/places_ch_communes.csv` holds Neuchâtel (CH6458) as **Mixed**
  (trinkwasser.ch 2024: spring 81 % / lake 19 %). This file records that value in `current_category` /
  `current_value_type` and, from the supplier's 2025 sheet, reads the city as **Groundwater** (72 % Areuse springs /
  28 % lake). `scripts/build_map.py` sorts `places_ch_communes.csv` before `places_search_communes.csv`, so the map keeps the
  trinkwasser.ch value and nothing changes colour; if the maintainer prefers the 2025 reading, the trinkwasser.ch row
  for Neuchâtel has to be revised, not this file.
- **14 LAU units no longer exist as communes.** Peseux, Corcelles-Cormondrèche and Valangin merged into Neuchâtel in
  2021; Les Brenets into Le Locle; La Tène, Saint-Blaise, Hauterive and Enges became Laténa in 2025 (and Chambrelien,
  Montezillon etc. are villages inside Rochefort). The GISCO LAU 2021 list still has them separately and the canton's
  own 2025 water sheets already speak of the merged communes, so each row quotes the village-level sentence of the
  sheet where there is one.
- **2 `low` rows are utility-level** (La Chaux-du-Milieu, Le Cerneux-Péquignot): the kind comes from the SEVAB
  syndicate's network, not from a statement about the village alone.
- **No `population` problem**: all 31 rows take `POP_2021`; the population figures printed on the suppliers' sheets
  (45,455 for the Neuchâtel network, 37,844 for La Chaux-de-Fonds, 11,743 for Laténa, 1,421 for SEVAB) are those of a
  network, not of a municipality, and are quoted only in the notes.
- **No `water_body` values** to merge: no row is Surface water, Bank filtration or Mixed.

## Reuse terms

| `reuse` | `found` rows |
|---|---|
| `not allowed` | 23 (Viteos 16, Ville de Neuchâtel 1, Cortaillod 1, Rochefort 1, Les Ponts-de-Martel 1, Brot-Plamboz 1, La Côte-aux-Fées 2 for its two rows) |
| `not stated` | 5 (Eli10 4, Val-de-Travers 1) |

The `not allowed` sources are the cantonal-copyright phrase of the Neuchâtel communal websites
("Toute reproduction est subordonnée à l'autorisation écrite préalable du détenteur des droits", identical
`/conditions` page on every commune site built by the cantonal IT service), the Ville de Neuchâtel's legal notice, and
the Viteos copyright ("© 2026 Viteos — Tous droits réservés"). The Eli10 sheets carry no licence or legal notice at
all (`not stated`), and the Val-de-Travers Impressum lists only design and technical credits.

All 11 source names are in `data/search/CH/reuse.csv`; no row was dropped for its terms.

## Files

| File | Contents |
|---|---|
| `data/search/CH_NE.csv` | The search table, 31 rows |
| `data/search/CH_NE/municipalities.csv` | The 31 LAU units (`LAU_ID`, `LAU_NAME`, `POP_2021`) |
| `data/search/CH_NE/build_municipalities.py` | Spatial join of the LAU 2021 polygons with the swisstopo NE boundary |
| `data/search/CH_NE/build_csv.py` | Applies the reading rules to the rows and writes `CH_NE.csv` |
| `data/search/CH_NE/getpage.py` | Helper: readable text of a page or PDF (standard library, `pdftotext` for PDFs) |
| `data/search/CH/leads.md` | Eight Neuchâtel leads appended (Viteos, SENE, SCAV, SITN, the PGA, trinkwasser.ch) |
| `data/search/CH/reuse.csv` | Eleven reuse rows appended |

Downloaded PDFs are not committed.
