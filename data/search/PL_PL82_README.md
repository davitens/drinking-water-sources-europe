# Podkarpackie (PL82): gminy without a value

`PL_PL82.csv` covers only Podkarpackie gminy that the map leaves blank: they have no public-supply intake of their own,
so GUS BDL P3928 shows 0 for them. 15 such gminy, about 181,000 people. Method as in `PL_PL22_README.md`; built by
`PL_PL82/build_pl82.py`, which asserts every quote; leads in `PL/leads.md`.

- 7 gminy found (about 102,000 people):
  - Krosno (high), Jedlicze, Miejsce Piastowe, Krościenko Wyżne (medium): PSSE Krosno 2025 lists them among the gminy
    on the Krosno network (ZUW Sieniawa and Iskrzynia on the Wisłok, ZUW Szczepańcowa on the Jasiołka). The kind of
    water comes from a 2010 paper on the Krosno network ("three surface water intakes").
  - Besko: 3,200 of about 4,500 people on surface water from the Krosno system (PSSE Sanok 2023), medium.
  - Cmolas, Dzikowiec: groundwater; all six waterworks of Kolbuszowa county use groundwater intakes (PSSE Kolbuszowa
    2025).
- Not typed yet: Łańcut (report not readable), Radomyśl Wielki, Przemyśl (rural gmina), Niebylec, Zarszyn (only
  about 2,900 of 9,200 people on the Krosno network), Cieszanów, Brzyska, Jodłowa.
