#!/usr/bin/env python3
"""Build data/search/IT_ITC3.csv (Liguria, NUTS 2 ITC3).

Inputs
- ../lau_2021_list.csv                         (GISCO LAU 2021, CNTR_CODE == 'IT', provinces 008-011)
- IT_ITC3/savona_ato_splits.csv                (per-comune source split extracted from the two ATO
                                                Savona Piani d'Ambito, see savona_ato_splits.csv)
- the structured tables below, transcribed by hand from the pages named in SRC.

Nothing downloaded is committed; the PDFs are fetched by fetch_sources.sh into /tmp/opencode/itc3.
"""
import csv
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parents[1]          # data/search
HERE = Path(__file__).resolve().parent
OUT = BASE / "IT_ITC3.csv"

COLS = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type",
        "found_category", "confidence", "evidence", "source_name", "source_url", "year", "status", "notes"]

SRC = {
    "co1": ("ATO Centro Ovest 1 — Piano d'Ambito, Volume 2 (Provincia di Savona)",
            "https://ato.provincia.savona.it/sites/default/files/allegati/pagina/VOLUME%202%20PDA%20ATO%20CO%201.pdf",
            "2018"),
    "co2": ("ATO Centro Ovest 2 — Piano d'Ambito, Volume 2 (Provincia di Savona)",
            "https://ato.provincia.savona.it/sites/default/files/allegati/pagina/pa-ato2-vol2.pdf",
            "2015"),
    "sv2003": ("ATO Savonese — Piano d'Ambito Provinciale, Capitolo 2 (Provincia di Savona)",
               "https://ato.provincia.savona.it/sites/default/files/allegati/pagina/Cap2.pdf",
               "2003"),
    "riv": ("Rivieracqua S.p.A. — Infrastrutture acquedotto",
            "https://rivieracqua.it/infrastrutture_h2o/", "undated"),
    "imp_pda": ("ATO Ovest Imperiese — Piano d'Ambito 2024, Elaborati Cap. 5 (sorgenti, pozzi, concessioni)",
                "https://www.provincia.imperia.it/sites/default/files/allegati/allegato/Elaborati%20allegati%20Capitolo%205.pdf",
                "2024"),
    "acam": ("ACAM Acque S.p.A. — Carta del Servizio Idrico Integrato (ATO Est Provincia della Spezia)",
             "https://www.provincia.sp.it/flex/cm/pages/ServeAttachment.php/L/IT/D/e%252F7%252F0%252FD.4e9148956eaa00b1fb0a/P/BLOB%3AID%3D4002/E/pdf?mode=download",
             "2016"),
    "fornola": ("ACAM Acque / Regione Liguria — VIA postuma Acquedotto Fornola, Quadro Programmatico",
                "https://docvia.regione.liguria.it/paur/U479/2%20-%20DOCUMENTAZIONE%20PROGETTUALE/2_Documenti_tecnici/Studio%20Impatto%20Ambientale/SIA_AMB.02_Quadro%20Programmatico_Fornola-signed.pdf",
                "2024"),
    "gen_pda": ("ATO Genovese — Piano d'Ambito 2009-2032 (Città Metropolitana di Genova)",
                "https://dati.cittametropolitana.genova.it/sites/default/files/PianificazioneTerritorio/PianoAmbito-2009-2032.pdf",
                "2009"),
    "iat": ("Iren Acqua Tigullio S.p.A. — I nostri servizi (acqua potabile)",
            "https://www.irenacquatigullio.it/it/i-nostri-servizi.html", "2026"),
}


def row(lau, name, pop, cat, conf, ev, src, status="found", notes=""):
    return {"country": "IT", "lau_id": lau, "municipality": name, "population": pop,
            "current_category": "", "current_value_type": "", "found_category": cat,
            "confidence": conf, "evidence": ev, "source_name": SRC[src][0],
            "source_url": SRC[src][1], "year": SRC[src][2], "status": status, "notes": notes}


# ---------------------------------------------------------------- Savona (009)
sv = pd.read_csv(HERE / "savona_ato_splits.csv", dtype={"code": str})
sv_split = {r["code"]: r for _, r in sv.iterrows()}

rows = {}

# ATO Savona per-comune split: springs and wells are both Groundwater.
for code, r in sv_split.items():
    if r["springs"] == "" or pd.isna(r["springs"]):
        continue
    s, w, g = float(r["springs"]), float(r["surface"]), float(r["ground"])
    ground = s + g
    if w > 50:
        cat = "Surface water"
    elif ground > 50:
        cat = "Groundwater"
    else:
        cat = "Mixed"
    ev = (f"The ATO's sheet for this comune gives the supply mix as {s:.0f}% springs, {w:.0f}% surface water and "
          f"{g:.0f}% wells/underground water [% sorgenti {s:.0f}% / % acque sup. {w:.0f}% / % acque sotterranee {g:.0f}%]; "
          f"springs and wells together are {ground:.0f}% groundwater.")
    src = "co1" if r["ato"].endswith("1") else "co2"
    rows[code] = row(code, None, None, cat, "high", ev, src,
                     notes="per-comune split of the supply sources in the ATO Piano d'Ambito; springs and wells both count as Groundwater.")

# Comuni whose sheet carries no percentages (served by the consortium acqueduct).
ground_utility = ("Acquedotto di Savona S.p.A. is listed with 79 springs (2,202,533 m3/yr) and 49 wells "
                  "(16,184,600 m3/yr) plus one river derivation, so wells supply about 88% of the volume; "
                  "the same plan lists this comune among the 13 served by that acqueduct.")
for code in ["009003", "009010"]:   # Albissola Marina, Bergeggi
    rows[code] = row(code, None, None, "Groundwater", "low", ground_utility, "sv2003",
                     notes="utility-level: the ATO Savona plan gives the source mix only for the whole Acquedotto di Savona network; applied here because the plan lists this comune as served by it.")

# Pietra Ligure: the ATO Savona table marks both springs and wells, no percentages.
rows["009049"] = row("009049", None, None, "Groundwater", "medium",
                     "The ATO Savona table of supply sources marks this comune with both 'sorgenti' and 'pozzi' and no surface intake, so all of its water is groundwater.",
                     "co1",
                     notes="the comune sheet in the same plan has no percentage split; the category rests on the source-type table (springs + wells only).")

# Savona-province comuni supplied through the Imperia ATO (Val Merula / Roja).
rows["009006"] = row("009006", None, None, "Mixed", "medium",
                     "Rivieracqua: the Roja main 'capta acqua dall'omonimo fiume' and 'rifornisce i Comuni di: Imperia, Andora, ...', "
                     "while the Imperia ATO inventory also lists wells and springs in Andora ('COMUNE ANDORA Sorgente località Garassini', "
                     "'Sorgente Beulle', and 19 wells).",
                     "riv", notes="surface water from the Roja river plus local wells and springs; no per-comune share published.")
rows["009059"] = row("009059", None, None, "Groundwater", "medium",
                     "Imperia ATO springs inventory, Val Merula: 'COMUNE STELLANELLO sorgenti Castello Sotto Strada ... Sorgente Villarelli ... Borgosozzo ... Costapiana ... Duranti ... Castello' (seven springs, no well or river intake listed).",
                     "imp_pda", notes="springs only; the comune belongs to the Savona province but is supplied within the Imperia ATO.")
rows["009060"] = row("009060", None, None, "Groundwater", "medium",
                     "Imperia ATO springs inventory, Val Merula: 'COMUNE TESTICO Sorgenti \"Aeraine\" e \"Vallette\"' (springs only, no well or river intake listed).",
                     "imp_pda", notes="springs only; the comune belongs to the Savona province but is supplied within the Imperia ATO.")

# ---------------------------------------------------------------- Imperia (008)
ROJA_RIV = ("Rivieracqua: 'La condotta di adduzione idrica \"Roja\" capta acqua dall'omonimo fiume presso Ventimiglia ... "
            "rifornisce i Comuni di: Imperia, Andora, Cervo, Cipressa, Costarainera, Diano Arentino, Diano Castello, "
            "Diano Marina, Diano San Pietro, San Bartolomeo al Mare, San Lorenzo al Mare.'")
ROJA_PDA = ("Imperia ATO 2024: 'Concessione derivazione acqua a uso potabile dal bacino del F. Roja in Comune di "
            "Ventimiglia' (Cipressa, Costarainera) and 'Concessione a derivare ... di acqua da pozzi nel bacino Roja' "
            "for Imperia, Diano Marina, Cervo and San Bartolomeo al Mare.")

# comune -> (category, confidence, evidence, source key, notes)
IMP = {
    "Badalucco": ("Groundwater", "medium",
                  "Imperia ATO springs inventory: 'Sorgente FOI in loc. Zerni del Comune di Badalucco' and the Badalucco system, which serves Badalucco and its hamlets; springs only.",
                  "imp_pda", "springs only."),
    "Bajardo": ("Groundwater", "medium",
                "Imperia ATO springs inventory: 'Sorgenti d'acqua a uso pot. ... dal bacino del T. Argentina nei Comuni di Bajardo e Badalucco' and 'Sorgente Beo in Fraz. Vignai' (springs); a 2024 concession on the Tenarda dam is shared with Pigna.",
                "imp_pda", "all the intakes listed in the comune are springs."),
    "Bordighera": ("Groundwater", "medium",
                   "Imperia ATO concessions: a spring in the T. Borghetto basin at Perinaldo plus 'n.5 pozzi dai subalvei dei torrenti Nervia e Sasso'; all intakes are groundwater.",
                   "imp_pda", "springs and wells only, no river or lake intake."),
    "Borghetto d'Arroscia": ("Groundwater", "medium",
                             "Imperia ATO springs inventory: 'Sorgente a uso potabile Crosa', 'sorgente Pedemonte', 'n. 8 sorgenti' and 'sorgente Ruggiu' in the comune, plus a well at Ubaghetta; groundwater only.",
                             "imp_pda", "springs and one well."),
    "Borgomaro": ("Groundwater", "medium",
                  "Rivieracqua: 'L'Acquedotto di Rezzo serve i Comuni di: Borgomaro, Lucinasco, Chiusavecchia, Chiusanico, Pontedassio, Imperia' and 'capta l'acqua dalle omonime sorgenti' (springs).",
                  "riv", "springs of the Giara di Rezzo."),
    "Castellaro": ("Groundwater", "medium",
                   "Imperia ATO concessions: 'Derivazione acqua a uso potabile da campo pozzi nel bacino del T. Argentina in Comune di Taggia (loc. Licheo)' serving Castellaro; wells only.",
                   "imp_pda", "well field in the Argentina valley."),
    "Ceriana": ("Groundwater", "medium",
                "Imperia ATO springs inventory: 'n°4 sorgenti in Torr. Oxentina loc. Vignai', 'Sorgente S. Ampelio e Santa Caterina nel bacino del T. Armea'; springs only.",
                "imp_pda", "springs only."),
    "Chiusanico": ("Groundwater", "medium",
                   "Rivieracqua: the Rezzo and Lucinasco acqueducts, both fed by springs ('capta l'acqua dalle omonime sorgenti'), 'servono i Comuni di: Chiusavecchia, Chiusanico, Pontedassio, Imperia'.",
                   "riv", "springs of Rezzo and Lucinasco."),
    "Chiusavecchia": ("Groundwater", "medium",
                      "Imperia ATO system list: the Rezzo system serves 'Fraz. Sarola (Chiusavecchia), Chiusavecchia(Monte) ... Pontedassio'; the springs inventory adds 'Sorgente dal bacino del T. Impero in Comune di Chiusavecchia' (13 springs). Groundwater only.",
                      "imp_pda", "springs plus wells of the T. Impero; all groundwater."),
    "Civezza": ("Groundwater", "medium",
                "Imperia ATO: 'Sorgenti in Comune di Dolcedo e pozzi in Comune di Civezza (bacino del T. San Lorenzo)' serving the Civezza system; groundwater only.",
                "imp_pda", "springs and wells."),
    "Cosio d'Arroscia": ("Groundwater", "medium",
                         "Imperia ATO springs inventory: 'Sorgente nel bacino del F. Tanaro in Comune di Cosio d'Arroscia' (1 spring).",
                         "imp_pda", "springs only."),
    "Dolcedo": ("Groundwater", "medium",
                "Imperia ATO springs inventory: 'Sorgenti Borletto e Pascae', 'Sorgente Tobia', 'Sorgente Ciappa' in Dolcedo, plus 'Concessione ... dal bacino del T. Prino (pozzo Trincheri)'; groundwater only.",
                "imp_pda", "springs and wells of the Prino."),
    "Lucinasco": ("Groundwater", "medium",
                  "Rivieracqua: 'L'Acquedotto di Lucinasco capta l'acqua dalle omonime sorgenti (4)' and serves Lucinasco among others.",
                  "riv", "springs of Lucinasco."),
    "Pieve di Teco": ("Groundwater", "medium",
                      "Imperia ATO springs inventory: 'Sorgenti nel Comune di Pieve di Teco nel bacino del T. Arroscia' (12 springs) and one more spring in the same basin.",
                      "imp_pda", "springs only."),
    "Pigna": ("Surface water", "low",
              "Imperia ATO concessions: the only intake documented for Pigna is 'Concessione mod. 0,95 diga di Tenarda' for the comuni of Pigna and Bajardo; the Tenarda dam is the reservoir on the torrente Incisa.",
              "imp_pda", "the only documented intake is the Tenarda reservoir concession; local springs may also be used and no per-comune share is published."),
    "Vessalico": ("Groundwater", "medium",
                  "Imperia ATO concessions: 'Pozzo sito in località Corte del Comune di Vessalico' (a well) plus a spring derivation shared with Pieve di Teco ('Derivazione acqua a uso potabile in Comune di Pieve di Teco - Vessalico'); groundwater only.",
                  "imp_pda", "one well and spring water; no surface intake."),
    "Pontedassio": ("Groundwater", "medium",
                    "Imperia ATO: 'Sorgente Agazza in Comune di Pontedassio' plus the Rezzo/Lucinasco spring acqueducts and the Impero well field, which all serve Pontedassio; groundwater only.",
                    "imp_pda", "springs and wells."),
    "Pornassio": ("Groundwater", "medium",
                  "Imperia ATO springs inventory: 'Sorgenti Giulii, Pesarini, Volpaira, San Bernardo e Ronco Vecchio nel bacino del Torrente Arroscia' (5) and 'Sorgenti nel bacino del T. Tanaro' (4).",
                  "imp_pda", "springs only."),
    "Rezzo": ("Groundwater", "medium",
              "Rivieracqua: 'L'Acquedotto Giara di Rezzo ... capta l'acqua dalle omonime sorgenti (5)'; Rezzo is the spring source of that acqueduct.",
              "riv", "springs only."),
    "Riva Ligure": ("Groundwater", "medium",
                    "Imperia ATO concessions: 'Riva Ligure ... dal T.Argentina (Sostituzione pozzi inquinati)' — the Riva Ligure system is fed by wells in the Argentina valley and also serves Santo Stefano al Mare.",
                    "imp_pda", "wells only."),
    "Taggia": ("Groundwater", "medium",
               "Imperia ATO: 'Sorgenti nel Rio Messeu Luisa (T. Argentina) in Comune di Taggia' (9 springs) and wells at Levà ('2 pozzi Cieli', 'pozzo Santagostino'); groundwater only.",
               "imp_pda", "springs and wells."),
    "Terzorio": ("Groundwater", "medium",
                 "Imperia ATO concessions: water for Terzorio is derived from the T. Santa Caterina in the comune (two concessions); groundwater only.",
                 "imp_pda", "spring/stream intake in the Santa Caterina valley; no river main."),
    "Villa Faraldi": ("Groundwater", "medium",
                      "Imperia ATO springs inventory: 'Sorgenti Orto Superiore e orto Inferiore nel bacino T.Cervo in Comune di Villa Faraldi'.",
                      "imp_pda", "springs only."),
    "Montalto Carpasio": ("Groundwater", "medium",
                          "Imperia ATO springs inventory: 'Sorgenti Tomena e del Tordo', 'Sorgente Villa', 'Sorgente Craiga' in Carpasio and Montalto Ligure (springs).",
                          "imp_pda", "springs only."),
    "Ospedaletti": ("Surface water", "medium",
                    "Imperia ATO system list: the Roja system's supply areas are 'Ventimiglia, Ospedaletti, Sanremo, San Lorenzo, Marina di Porto Maurizio (Imperia), Diano Marina, Diano San Pietro, Diano Castello, San Bartolomeo al Mare, Cervo ...'; the only other intake recorded for the comune is a small local concession ('Concessione mod. 0,005').",
                    "imp_pda", "the town is on the Roja main; no well field or spring of its own is listed."),
    "Santo Stefano al Mare": ("Groundwater", "low",
                              "Imperia ATO system list: 'RIVIERACQUA Riva Ligure — Riva Ligure, Santo Stefano al Mare'; the Riva Ligure system is fed by wells in the T. Argentina.",
                              "imp_pda", "utility-level: the two comuni share one system fed by wells."),
}

IMP_MIXED = {
    "Imperia": "Imperia: Roja river water plus the Rezzo and Lucinasco springs and the Impero and Prino well fields; 'La rete è alimentata dagli acquedotti di Rezzo, Lucinasco e del Roja oltrechè dall'acqua captata dai pozzi sul torrente Impero e sul Torrente Prino.'",
    "Sanremo": "Sanremo: Roja river water plus the Marsaglia springs at Argallo and Vignai, whose history the operator recounts on the same page ('le prime sorgenti di Argallo', 'La Città di Sanremo prendeva 1000 m.c. giornalieri').",
    "Ventimiglia": "Ventimiglia: the ATO lists a 'Ventimiglia' system 'ad eccezione delle zone rifornite esclusivamente da Porra' next to the 'Porra Italia' and 'Porra Francia' systems, so the town is fed both by the Roja main and by the Porra springs (two 200 l/s concessions at Loc. Porra).",
    "Cervo": "Cervo: Roja river water plus wells in the Roja basin ('Concessione a derivare mod. 0,5 Cervo di acqua da pozzi nel bacino Roja').",
    "Cipressa": "Cipressa: Roja river water plus a local spring concession ('Concessione derivazione acqua a uso potabile in Comune di Cipressa') and wells at San Lorenzo al Mare.",
    "Costarainera": "Costarainera: Roja river water plus a well in the comune ('Concessione derivazione acqua da pozzo a uso potabile in Comune di Costarainera').",
    "Diano Arentino": "Diano Arentino: Roja river water plus the Impero well field and local springs ('Sorgente potabile in Comune di Diano Arentino', 4 springs).",
    "Diano Castello": "Diano Castello: Roja river water plus local springs ('Sorgente Gallo', 'Sorgente del T. Varcavello', 4 springs).",
    "Diano Marina": "Diano Marina: Roja river water plus the Impero well field, which 'alimenta anche le reti dei Comuni di Diano Arentino, Diano Marina ...'.",
    "Diano San Pietro": "Diano San Pietro: Roja river water plus four local springs (Frassino, Besta, Isola, Rian).",
    "San Bartolomeo al Mare": "San Bartolomeo al Mare: Roja river water plus local wells ('Concessione derivazione ... in Comune di San Bartolomeo al Mare').",
    "San Lorenzo al Mare": "San Lorenzo al Mare: Roja river water plus wells in the T. San Lorenzo ('n. 3 pozzi in Comune di S. Lorenzo al Mare').",
}
for name, detail in IMP_MIXED.items():
    IMP[name] = ("Mixed", "medium",
                 (ROJA_RIV if name in ("Imperia", "Sanremo") else ROJA_PDA) + " " + detail +
                 " No per-comune share of river water against groundwater is published.",
                 "imp_pda" if name not in ("Imperia", "Sanremo") else "riv",
                 "surface water (Roja) and groundwater (springs/wells) are both documented; no kind is shown above 50% for the comune. The Roja is abstracted through radial wells in the riverbed but the operator describes it as river water.")

# ---------------------------------------------------------------- La Spezia (011)
ACAM = ["Ameglia", "Arcola", "Beverino", "Bolano", "Bonassola", "Borghetto di Vara", "Brugnato",
        "Calice al Cornoviglio", "Carro", "Carrodano", "Castelnuovo Magra", "Deiva Marina", "Follo",
        "Framura", "La Spezia", "Lerici", "Levanto", "Luni", "Monterosso al Mare", "Pignone",
        "Porto Venere", "Riccò del Golfo di Spezia", "Riomaggiore", "Rocchetta di Vara",
        "Santo Stefano di Magra", "Sarzana", "Sesta Godano", "Varese Ligure", "Vernazza",
        "Vezzano Ligure", "Zignago"]
FORNOLA = {"La Spezia", "Lerici", "Porto Venere", "Portovenere", "Vezzano Ligure"}

ACAM_EV = ("ACAM Acque's Carta del Servizio lists '358 opere di presa (da fonti sotterranee e superficiali), di cui: "
           "106 pozzi da 36 aree di emungimento; 242 sorgenti; 10 perforazioni' for the 31 comuni it manages in the "
           "province of La Spezia; the itemised list accounts for all 358 intakes as wells, springs and boreholes, "
           "so the supply is groundwater.")
FORNOLA_EV = ("The VIA postuma for the Fornola well field describes the 'Acquedotto Fornola', 'localizzato in Comune di "
              "Vezzano Ligure e a servizio dei comuni La Spezia, Lerici, Porto Venere e Vezzano Ligure', made of "
              "'n. 43 pozzi in totale' in the flood plain of the Magra ('Campo Pozzi Fornola in destra idrografica del "
              "fiume Magra (n. 37 pozzi) e ... in sinistra idrografica (n. 6 pozzi)').")

# ---------------------------------------------------------------- Genova (010)
GENOVA_EV = ("ATO Genovese Piano d'Ambito on the Genovese water system: 'Il sistema idrico Genovese ... garantisce "
             "l'approvvigionamento idrico del Comune di Genova e dei comuni limitrofi ad esso interconnessi. Utilizza "
             "principalmente il sistema degli invasi artificiali del Brugneto, Noci, Gorzente e Busalletta e le prese dei "
             "torrenti Scrivia, Bisagno, Leiro-Cerusa. Localmente l'approvvigionamento viene integrato attraverso l'utilizzo "
             "di acque di falda (Pozzi Voltri, Polcevera, Trebisonda e Giusti).'")
TIGULLIO = {"Santa Margherita Ligure", "Rapallo", "Chiavari", "Lavagna"}
TIG_EV = ("ATO Genovese Piano d'Ambito: 'Il sistema idrico del Tigullio ... garantisce l'alimentazione dei principali "
          "comuni del Tigullio (S.Margherita L., Rapallo, Chiavari e Lavagna) attraverso una serie di pozzi ubicati "
          "all'interno del bacino del fiume Entella.'")
IAT = {"Castiglione Chiavarese", "Cicagna", "Favale di Malvaro", "Leivi", "Lorsica", "Orero", "Portofino",
       "San Colombano Certenoli"}
IAT_EV = ("Iren Acqua Tigullio, the operator of the Levante of the Genova ATO, states: 'Le fonti di approvvigionamento "
          "sono costituite da 83 sorgenti e 9 campi pozzi.' The comune is in the list of comuni it manages.")
IAT_PARTIAL = {"Casarza Ligure", "Cogorno", "Coreglia Ligure", "Moneglia", "Sestri Levante", "Zoagli"}


def main():
    m = pd.read_csv(BASE / "lau_2021_list.csv", dtype={"LAU_ID": str})
    m = m[(m["CNTR_CODE"] == "IT") & (m["LAU_ID"].str[:3].isin(["008", "009", "010", "011"]))]
    m = m.sort_values("LAU_ID")
    out = []
    for _, r in m.iterrows():
        lau, name, pop = r["LAU_ID"], r["LAU_NAME"], int(r["POP_2021"])
        if lau in rows:
            x = rows[lau]
            x["municipality"], x["population"] = name, pop
            out.append(x); continue
        if lau.startswith("008") and name in IMP:
            cat, conf, ev, src, notes = IMP[name]
            out.append(row(lau, name, pop, cat, conf, ev, src, notes=notes)); continue
        if lau.startswith("011") and (name in ACAM or name == "Portovenere"):
            if name in FORNOLA or name == "Portovenere":
                out.append(row(lau, name, pop, "Groundwater", "medium", FORNOLA_EV, "fornola",
                               notes="wells in the Magra flood plain; one of four comuni served by the Fornola well field."))
            else:
                out.append(row(lau, name, pop, "Groundwater", "low", ACAM_EV, "acam",
                               notes="utility-level: ACAM Acque publishes the intake mix only for the whole 31-comune area; applied here because it manages the water service of this comune."))
            continue
        if lau.startswith("010"):
            if name == "Genova":
                out.append(row(lau, name, pop, "Surface water", "medium", GENOVA_EV, "gen_pda",
                               notes="system-level: the Genovese system is fed mainly by four reservoirs and three river intakes; groundwater wells are a local integration, no share published."))
                continue
            if name in TIGULLIO:
                out.append(row(lau, name, pop, "Groundwater", "medium", TIG_EV, "gen_pda",
                               notes="system-level: the Tigullio system is fed by wells in the Entella basin.")); continue
            if name in IAT:
                out.append(row(lau, name, pop, "Groundwater", "low", IAT_EV, "iat",
                               notes="utility-level: the operator publishes only the company-wide intake count (83 springs, 9 well fields); the comune is in its list of managed comuni.")); continue
            if name in IAT_PARTIAL:
                out.append(row(lau, name, pop, "", "", 
                               "Iren Acqua Tigullio lists this comune among those it manages, but marks it '(fognatura e depurazione)', so it is not clear whether the operator also runs the acquedotto; no other statement found.",
                               "iat", status="needs check",
                               notes="needs check: the utility list marks only sewerage and depuration for this comune; the drinking-water operator (and source) is not established.")); continue
        out.append(row(lau, name, pop, "", "", "", "gen_pda", status="no source found",
                       notes="not searched (time box)"))
    # fix source fields of the empty rows
    for x in out:
        if x["status"] == "no source found":
            x["source_name"] = ""; x["source_url"] = ""; x["year"] = ""; x["evidence"] = ""
        if x["status"] == "needs check":
            pass
    with open(OUT, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        w.writerows(out)
    print("rows", len(out))


if __name__ == "__main__":
    main()
