# Who searches which country

Contributors (each with their own agent) fill `data/search/` until every municipality has an original value. To avoid
doing the same work twice:

1. **One open lane.** Since 2026-12-11 every country below is open to every contributor; pick by the ranking in
   `CONTRIBUTING.md` (section 1), not by this file's order.
2. **Claim before you start.** Open a draft pull request for the country (or region) *before*
   searching, so the other side can see it (steps in `CONTRIBUTING.md`).
3. **Done means merged.** A country is done when `data/search/<CC>.csv` (or all its region files) is on `main`.
4. **Taken?** A country or region is taken only while it has an open pull request. Branches of merged or closed pull
   requests do not block it.

Only the maintainer (Polvi8, since 2026-12-11) edits this file. Change it in its own small pull request, never inside a
country one. davitens started the project and has left it; nothing is reserved for them any more.

## Done or in progress (do not touch)

| Country | State |
|---|---|
| AL | Done (master search file) |
| BE, BG, ME, MK, BA, SI, HR | Done (country files) |
| AT | Partly done; the rest is open. Unfinished Tirol work on branch `wip/at-rest14` |
| ES | Unfinished ninth pass (Badajoz, EIEL) on branch `wip/es9`. SINAC read for all 52 provinces on 2026-12-10 (region-wide pass, hatched on the map): 4,921 municipalities typed; 3,064 left with networks of several kinds or no intake rows |
| RS | Partly done; the rest is open |
| FR, DE, PL, NO, NL, DK, FI | Official per-municipality or per-zone datasets already in the map; no search needed |

## To fix first, with the category rules of 2026-12-10

Do these before any new region, one pull request each, in this order. Since 2026-12-10 every pull request needs the
country's `leads.md` (CONTRIBUTING.md, "Leads first"): Greece has one (`EL/leads.md`); write `PT/leads.md` in the
Porto pull request, starting from the Portugal section of `docs/potential_sources.md`.

1. **Porto (PT_D13), merged.** 192 rows are `Mixed` only because Águas do Douro e Paiva uses rivers and one groundwater
   origin; under the new rules that is not Mixed. Find AdDP's own statement of its main source or volumes by origin
   (annual report / "relatório e contas", the Lever treatment-plant page) and set the category from it; if none is
   found, change those rows to `needs check`. Edit `PT_D13/units_result.csv`, run `expand_units.py PT_D13`.
2. **Lisboa (PT_D11).** Continue on `search/pt-d11-redo`. EPAL's own statement that its system is mainly surface water
   (Castelo do Bode, Tejo) counts as a majority now; apply it to the concelhos EPAL is shown to supply.
3. **Attica (EL_ATTICA).** EYDAP: "κυρίως από επιφανειακούς υδατικούς πόρους" is a majority statement (Surface
   water). Redo per municipality with `data/search/units/EL.csv` (333 municipalities; Attica = codes 45–52) and apply
   EYDAP to the municipalities it is shown to supply.
4. **Close** the other zero-found drafts (Central Macedonia, Western Greece, Crete) and delete their branches; Greece
   is now searched per municipality (`units/EL.csv`), one region at a time.

## Needs a human (closed sources worth asking for)

Leads with the verdict `login` that could cover a whole country. An agent cannot get these; a person can write and ask.
Agents: list new ones in your pull request text; the maintainer adds them here.

| Country | Source | Why | Who asks | State |
|---|---|---|---|---|
| EL | EDEYA YDOR (https://ydor.edeya.gr/dashboard) | Supply zones and sources of about 90 municipal utilities, behind a sign-in | anyone | not asked yet |

## Water bodies (CONTRIBUTING.md, "7. Water-body pull requests")

Naming the river, lake or reservoir behind surface-water values already on the map. The queue is
`data/water_body_gaps.csv`. After each merged search pull request, if a country below still has rows in
the queue, take one water-body claim before the next search claim. Counts as of 2026-12-10.

| Country | Owner | Rows in the queue | Where the values come from |
|---|---|---|---|
| ES | open | 1,032 (6.7 M people) | SINAC networks; look for the operators' statements (Aqualia, Aquara, Viaqua, Aquona, Gestagua, Logroño…) |
| CH | open | 82 (1.3 M) | trinkwasser.ch ("lake" without a name) and the cantonal searches |
| IT | open | 62 (0.8 M) | regional searches and city statements |
| RO | open | 65 (0.7 M) | regional searches (e.g. Aquaserv Mureș) |
| RS | open | 7 | search file |
| DE | open | 3 | city statements ("Talsperren" without names) |
| NO | open | 244 (4.8 M) | SSB KOSTRA (type only): the municipality's or IKS's "vannverk" page, Mattilsynet |
| BE | open | 144 (2.9 M) | Flemish supply areas (De Watergroep, Farys): production centres per area |
| FI | open | 47 (2.7 M) | VEETI (shares only): the utility's "raakavesi" page |
| IE | open | 13 | EPA schemes named after an area |
| BG | open | 7 | search file |
| PL | open | 6 | city statements |
| MK, AL | open | 7 | search files |

Not to claim: FR (not open data) and the German and Polish district abstraction statistics.

## Lanes

Ordered by priority (people still on an average or on the Eurostat fallback). Work top to bottom.

| Country | Owner | Why it matters |
|---|---|---|
| PT | open | 3,092 units (freguesias), 92% of people on a national average |
| EL | open | 6,137 units, 91% on an average |
| CZ | open | 6,258 units; 72% of people found (PRVK); rest in `CZ_README.md` |
| SK | open | 2,927 units; 81% of people found (PRVV); rest in `SK_README.md` |
| SE | open | 290 municipalities, 81% on an average |
| IE | open | 166 units, 62% on an average (EPA SAFER lists every supply but is behind a CAPTCHA) |
| LT | open | 60 municipalities |
| LV | open | 119 municipalities |
| EE | open | 79 municipalities |
| LU | open | 102 communes |
| CY | open | 615 units |
| MT | open | 68 localities |
| IS | open | 69 municipalities |
| LI | open | 11 municipalities, no value at all yet |
| IT | open | 7,903 comuni, 85% on a regional average |
| RO | open | 3,181 units, 86% on an average |
| HU | open | 3,155 units, 80% on an average |
| ES (rest) | open | 3,210 municipalities still on the average; see `ES/leads.md` (EIEL, operator statements) |
| AT (rest) | open | 1,913 Gemeinden still on the national average |
| CH (rest) | open | 1,725 municipalities without a trinkwasser.ch value |
| XK | open | No LAU units and no Eurostat share; still grey |
| GB (Scotland, Northern Ireland, missing English and Welsh zones) | open | Zone layer, not LAU units |
