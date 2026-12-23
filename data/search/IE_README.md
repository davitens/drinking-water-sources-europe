# Ireland (IE): main drinking-water source per local electoral area

Output: `data/search/IE.csv`, 166 local electoral areas (GISCO LAU 2021), written by `IE/make_csv.py` (the row
statements are in the script; `IE/municipalities.csv` is the search list).

## Result (2026-12-21)

| Status | Electoral areas |
|---|---|
| found, cities (#39) | 45: Dublin's four councils (31, River Liffey, low); Cork City (5, River Lee, low); Galway, Limerick and Waterford cities (9, medium) |
| found, Surface water, town supplies | 44 (17 medium, 27 low), e.g. Tuam (Lough Corrib), Mullingar (Lough Owel), Dundalk South (River Fane), Navan (Rivers Blackwater and Boyne), Kilkenny (River Nore), Tralee and Killarney (Lough Guitane) |
| found, Groundwater, town supplies | 19 (4 medium, 15 low), e.g. Ennis (Drumcliff spring), Portlaoise (nine boreholes), Arklow (Woodenbridge wellfield), Dungarvan (four boreholes) |
| found, Mixed / Bank filtration | 3 low: Enniscorthy (River Slaney and boreholes), Ardee (River Dee and a borehole), Fermoy (infiltration gallery on the Blackwater) |
| no source found | 55: `not searched (time box)` |

111 of 166 areas found, 3.44 million of 4.76 million people (72%). The other 55 keep the county averages of
`scripts/build_ie.py` on the map.

## How it was set
- Cities: supply statements of Uisce Éireann, the city councils and the EPA (notes `region-wide: city supply
  statements`), see #39.
- Town supplies (notes `region-wide: EPA audit reports`), largest areas first:
  - Inputs: the EPA audit reports (1,150 site-visit reports listed on epa.ie by council; the first three pages of each
    PDF were read) and the EPA register of public schemes for 2024 (SAFER, downloaded by a person in a browser; not
    committed). `IE/match_schemes.py` lists, per area, the public schemes of its council named after a place in the
    area's name or named in an audit introduction that names the area's town, with the audits' source sentences.
  - Each candidate was then read and chosen by hand: the area gets the category of the supply of its main town when the
    audit states that supply's sources. A river or lake is Surface water, boreholes or springs Groundwater, both with
    no share given Mixed (a river with a 10% borehole stays Surface water).
  - Confidence: medium when the cited supplies serve at least half of the area's 2021 population, otherwise low; low
    as well for Tralee, Killarney and Castleisland (one supply shared by the three) and the two Sligo areas (the audit
    does not name the towns served). The notes give the people served and the area's population.
  - Utility-level: an area also has villages on other public supplies, group water schemes or private wells.
- Every quote (72) was checked against the text of its audit PDF.

## Not covered (55 areas)
- No candidate supply, or no audit stating its source: e.g. Naas, Newbridge, Maynooth, Celbridge, Leixlip, Clane,
  Kildare, Athy (Kildare; Poulaphouca, Leixlip and Barrow regional supplies, "Mixture" in the register, no audit text
  naming their sources was found in the first pages), Bray (Wicklow), Drogheda, Letterkenny, Castlebar.
- Candidates of both kinds with no share (e.g. Carlow: River Burren and Oak Park boreholes; Mallow: River Clyda and Box
  Cross boreholes; Gorey; Gort-Kinvara; Cappamore-Kilmallock), or a supply only partly described (Laytown-Bettystown:
  half from Kiltrough boreholes, half from Staleen WTP; Ashbourne/Ratoath: Rath WTP supplies "in part").
- Cork harbour towns (Carrigaline, Cobh) are probably on the Cork Harbour and City supply, but no page opened names
  them.

## Reuse terms
All sources `not checked` (`IE/reuse.csv`).

## Follow-up pass (2026-12-22)

10 more areas, all Surface water: Letterkenny (medium); Drogheda Urban, Drogheda Rural, Castlebar, Claremorris, Bray
East, Bray West, Greystones and Naas (low); Clonmel (medium). Result: 121 of 166 found. The `AREAS` entries can now
cite non-EPA pages by full URL. The new pages are: RTÉ on the 2016 Lough Mask boil-water notice, which names the
towns on the supply; Uisce Éireann's Vartry FAQ; the Naas outage notice for the Ballymore Eustace trunk main; and the
Water Supply Project page.

Every quote (20) was checked by script against the downloaded audits and the live pages.

Still open:
- Kildare outside Naas. The Leixlip audits say only "Kildare supply lines", and Srowland (River Barrow) supplies parts
  of Naas.
- Cork harbour (Carrigaline, Cobh). The Cork Harbour and City audits name no towns.
- Carlow, Mallow and Gorey: mixed candidates with no shares.
- The rest of the areas with no audit candidate.
