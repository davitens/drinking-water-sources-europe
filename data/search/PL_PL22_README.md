# Śląskie (PL22): gminy without a value

`PL_PL22.csv` covers only the Śląskie gminy that the map leaves blank. Poland is otherwise typed from GUS BDL P3928
(water drawn by public-supply intakes located in the gmina, `data/places_pl_withdrawal_communes.csv`). A gmina with no
intake of its own shows 0 there and gets no value; in Śląskie that is 32 gminy (about 396,000 people), most of them
customers of the regional wholesaler GPW Katowice.

Built by `PL_PL22/build_pl22.py` from the county sanitary-state reports of the PSSE (sources and quotes in the script;
leads in `PL/leads.md`). Each row quotes the report's sentence on the kind of water the gmina's company buys or draws.

- 10 gminy found (about 110,000 people): Łaziska Górne, Wyry, Orzesze (Mikołów county), Miedźna, Kobiór, Suszec
  (Pszczyna county), Jejkowice, Świerklany (Rybnik county): surface water from GPW; Koszarawa and Ujsoły (Żywiec
  county): no public supply at all, counted as groundwater (household wells and springs, as in `CZ_README.md`).
- Orzesze is medium: its village Rybówka is on groundwater from the Bełk intake.
- Not typed yet: Bieruń, Lędziny, Bojszowy (RPWiK Tychy; the 2023-2025 reports name the company, not the kind);
  Cieszyn county (Cieszyn, Strumień, Chybie, Dębowiec: Pogórze groundwater and Czech surface water, no shares);
  Czechowice-Dziedzice and Jaworze (Aqua S.A., station named, kind not stated); Gierałtowice ("zakup" only);
  Wodzisław county (Rydułtowy, Pszów, Godów, Lubomia, Mszana, Marklowice) and Kornowac, Poczesna, Wojkowice, Boronów,
  Ornontowice: reports not found or not typed.
