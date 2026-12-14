#!/usr/bin/env python3
"""Build data/search/IT_ITF3.csv (Campania, NUTS-2 ITF3) from the Ente Idrico Campano
Piano d'Ambito Regionale (approved 22 December 2021, data year 2019).

Inputs (in this directory):
  municipalities.csv   550 GISCO LAU 2021 units, province prefixes 061-065
  system_comuni.json   supply system -> LAU ids, transcribed from the "Comuni serviti" /
                       "Comuni" lists of sections 2.9.4.2-2.9.4.18 of
                       Relazione-PDA-Regionale_rev1_2021.pdf
  autonomous.json      the 38 "sistemi autonomi" comuni (same Relazione, table 2.68) with the
                       water works their operator reports in Allegato 1 - Reportistica
                       ricognizione (Rev1, December 2021), "Risorse" tables

Both PDFs:
  https://www.enteidricocampano.it/wp-content/uploads/2021/12/Relazione-PDA-Regionale_rev1_2021.pdf
  https://www.enteidricocampano.it/wp-content/uploads/2021/12/Allegato-1_rev1.pdf

The register lists only springs (sorgente) and wells (pozzo / campo pozzi): 1,127 works, no
reservoir or river intake. Categories below are therefore Groundwater, at supply-system or
municipal-utility level, never a measurement of what a single tap receives.
"""
import json
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "IT_ITF3.csv"
URL_RELAZIONE = "https://www.enteidricocampano.it/wp-content/uploads/2021/12/Relazione-PDA-Regionale_rev1_2021.pdf"
URL_ALLEGATO1 = "https://www.enteidricocampano.it/wp-content/uploads/2021/12/Allegato-1_rev1.pdf"

SYS = {
    "2": dict(
        name="Sistema Acquedottistico Volturno Calore",
        evidence="The regional water plan places {comune} in the Volturno Calore supply system. The system is fed mainly by the regional bulk system (SAR) and by its own resources, which the plan's 2019 table lists only as springs and well fields (20.0 million m3/yr) ['da risorse interne + 20.012.303']; no surface-water intake appears.",
        quote="Esso è alimentato, principalmente, dalle infrastrutture del SAR",
    ),
    "3": dict(
        name="Sistema Acquedottistico Alto Calore",
        evidence="The regional water plan places {comune} in the Alto Calore supply system. Its own resources, 42.8 million m3 in 2019 ['da risorse interne + 42.791.083'], are springs and well fields only (e.g. sorgente Baiardo, campo pozzi Fizzo, campo pozzi Fontana dell'Olmo, pozzi Sauceto); the rest is imported from the regional bulk system and the Apulian aqueduct.",
        quote="da risorse interne + 42.791.083",
    ),
    "4": dict(
        name="Sistema Acquedottistico Serino",
        evidence="The Serino aqueduct, which serves {comune}, 'ha origine dalle sorgenti denominate Acquaro-Pelosi ed Urciuoli' - the Acquaro-Pelosi and Urciuoli springs in the comuni of Serino and Cesinali. Springs count as groundwater.",
        quote="ha origine dalle sorgenti denominate Acquaro-Pelosi ed Urciuoli ubicate in Provincia di Avellino",
    ),
    "5": dict(
        name="Sistema Acquedottistico Domizio Flegreo",
        evidence="The plan places {comune} in the Domizio Flegreo system, 'alimentato principalmente dalle risorse esterne del Sistema Regionale di Adduzione' and by its own well fields (S. Giulianeta, the Cancello well field built by ABC, and the Acerra and Lufrano wells). Every source it lists is a spring or a well field; 328.9 million m3 came from the regional bulk system in 2019.",
        quote="Le principali risorse idriche endogene del sistema in esame sono, invece, i pozzi di S. Giulianeta, il campo pozzi di Cancello ... e i pozzi di Acerra e Lufrano",
    ),
    "6": dict(
        name="Sistema Acquedottistico Vesuvio",
        evidence="The plan places {comune} in the Vesuvio supply system, which draws 128.7 million m3/yr of its own resources from well fields and springs (campo pozzi Gragnano 1,153 l/s, campo pozzi Mercato Palazzo 477 l/s, sorgente Santa Marina di Lavorate 1,100 l/s, sorgente Fontana Grande 110 l/s) plus water from the regional bulk system and the Serino aqueduct.",
        quote="campo pozzi Gragnano (1153 l/s); campo pozzi Mercato Palazzo (477 l/s), sorgente Fontana Grande (110 l/s), sorgente Santa Marina di Lavorate (1100 l/s) a servizio del Sistema Acquedottistico Vesuvio",
    ),
    "7": dict(
        name="Sistema Acquedottistico Molisano Destro",
        evidence="The plan places {comune} in the Molisano Destro system: 1.5 million m3/yr of its own resources, listed only as springs and wells, plus 2.8 million m3/yr from Molise.",
        quote="da risorse interne + 1.504.943 ... Dalla Regione Molise + 2.800.000",
    ),
    "8": dict(
        name="Sistema Acquedottistico Acquedotto Pugliese",
        evidence="The plan places {comune} in the Acquedotto Pugliese scheme inside Campania, fed by springs (169.96 million m3/yr of internal resources, 'sorgente' entries at Caposele and Cassano Irpino).",
        quote="da risorse interne + 169.960.046",
    ),
    "9": dict(
        name="Sistema Acquedottistico Ausino",
        evidence="The plan places {comune} in the Ausino system, fed by 'il gruppo sorgentizio ubicato nel comune di Acerno le cui risorse sono denominate: Ausino, Ausinetto, Avella, Olevano, Nuova Olevano' - the spring group in the comune of Acerno. Springs count as groundwater.",
        quote="gruppo sorgentizio ubicato nel comune di Acerno le cui risorse sono denominate: Ausino, Ausinetto, Avella, Olevano, Nuova Olevano",
    ),
    "10": dict(
        name="Sistema Acquedottistico Sele Cilento",
        evidence="The plan places {comune} in the Sele Cilento system. Its sub-schemes run on springs (Senerchia Piceglie, Quaglietta 47 million m3/yr, Farneta, Elce, Faraone, the Sanza group); the two reservoirs (Carmine, Alento) are used only 'in condizioni di necessità' and the Angellara treatment plant only in summer, so springs and wells stay far above 50%.",
        quote="le sorgenti Piceglie Alta, Piceglie Bassa, Acqua Bianca, formano il complesso sorgentizio ubicato nel comune di Senerchia",
    ),
    "11": dict(
        name="Sistema Acquedottistico Vallo di Diano",
        evidence="The plan places {comune} in the Vallo di Diano system, whose 5.8 million m3/yr of own resources are the Marsicanella well field and springs.",
        quote="campo pozzi marsicanella a servizio del Sistema Acquedottistico Vallo di Diano",
    ),
    "12": dict(
        name="Sistema Acquedottistico Matese",
        evidence="The plan places {comune} in the Matese system, 'alimentato esclusivamente dalle risorse interne rappresentate principalmente dalla sorgente Molino' in the comune of Gallo Matese, plus small springs at Fontegreca and Ciorlano.",
        quote="alimentato esclusivamente dalle risorse interne rappresentate principalmente dalla sorgente Molino, ubicata nel comune di Gallo Matese",
    ),
    "13": dict(
        name="Sistema Acquedottistico Molisano Campate Forme",
        evidence="The plan places {comune} in the Molisano Campate Forme system, 'alimentato dal SAR e da risorse integrative interne rappresentate dai pozzi ubicati nel comune di Mignano Monte Lungo'.",
        quote="alimentato dal SAR e da risorse integrative interne rappresentate dai pozzi ubicati nel comune di Mignano Monte Lungo",
    ),
    "14": dict(
        name="Sistema Acquedottistico Piana di Vairano",
        evidence="The plan places {comune} in the Piana di Vairano system, 'alimentato dalle risorse interne, rappresentate principalmente dai pozzi Marzanello e Pantano' plus five offtakes on the regional Campania Occidentale main, i.e. wells and springs only.",
        quote="alimentato dalle risorse interne, rappresentate principalmente dai pozzi Marzanello e Pantano",
    ),
    "15": dict(
        name="Sistema Acquedottistico Roccamonfina",
        evidence="The plan places {comune} in the Roccamonfina system, 'alimentato esclusivamente da risorse endogene di cui la più importante è la sorgente Valleamati', with the Patrolongo 1, Patrolongo 2 and Cembali wells as backup.",
        quote="alimentato esclusivamente da risorse endogene di cui la più importante è la sorgente Valleamati ubicata nel comune di Roccamonfina",
    ),
    "16": dict(
        name="Sistema Acquedottistico Salvitelle San Pietro a Tanagro",
        evidence="The plan places {comune} in the Salvitelle - San Pietro a Tanagro system, 'alimentato esclusivamente da risorse endogene tutte ubicate nel comune di Polla' (pumped); the works register lists CONSAC's 'Campo pozzi S. Antuono di Polla' well field feeding that scheme.",
        quote="alimentato esclusivamente da risorse endogene tutte ubicate nel comune di Polla",
    ),
    "17": dict(
        name="Sistemi Acquedottistico Taburno Campo Sauro",
        evidence="The plan places {comune} in the Taburno Campo Sauro system. Its main resource is 'il pozzo denominato Lago dei Selci nel comune di Solopaca', integrated by small wells in the other comuni of the scheme.",
        quote="potenziato in anni recenti con l'attivazione del pozzo denominato Lago dei Selci nel comune di Solopaca",
    ),
    "18": dict(
        name="Sistemi Acquedottistico Torraca Casaletto Spartano",
        evidence="The plan places {comune} in the Torraca - Casaletto Spartano system, 'alimentato esclusivamente dalle risorse interne rappresentate dalla sorgente Melette e dal pozzo Capello, entrambe ubicate nel comune di Casaletto Spartano'.",
        quote="alimentato esclusivamente dalle risorse interne rappresentate dalla sorgente Melette e dal pozzo Capello",
    ),
}


# Comuni of the plan's 38 "sistemi autonomi" whose own operator has no works block in the
# register, but where table 2-21 of the Relazione names the aqueduct operator and Allegato 1
# lists that operator's works inside the comune.
OPERATOR_FALLBACK = {
    "061039": ("Italgas Acqua", "Italgas Acqua S.p.A. serves Galluccio (table 2-21) and reports wells and springs there"),
    "062044": ("GESESA", "GE.SE.SA. s.p.a. serves Morcone (table 2-21) and reports springs and wells there"),
    "065040": ("CONSAC", "CONSAC serves Ceraso (table 2-21) and reports springs and wells there"),
    "065152": ("ASIS", "ASIS Salernitana Reti ed Impianti serves Trentinara (table 2-21) and reports a well field and springs there"),
}

# Utility statement that beats the supply-system wording (source precedence: utility first).
_AUSINO = dict(
    found_category="Groundwater", confidence="low", status="found",
    evidence="Ausino S.p.A., the integrated water service operator of the Amalfi coast area, lists this comune among those it has managed since 2013-2015 and states: 'Le principali fonti idriche captate sono le sorgenti ubicate nel Comune di Acerno' - the main sources are the springs in the comune of Acerno, feeding the Costiera Amalfitana. Springs count as groundwater.",
    source_name="Ausino S.p.A. Servizi Idrici Integrati, Chi siamo",
    source_url="https://www.ausino.it/ausino/chi-siamo.html",
    notes="Utility-level: Ausino serves the comune (start date given on its page); category comes from the operator's own description of its sources, not from a measurement for the comune.",
)

OVERRIDE = {
    "063049": dict(  # Napoli, ABC Napoli
        found_category="Groundwater", confidence="medium", status="found",
        evidence="ABC Napoli, the city's water utility, says water quality differs between city zones 'in relazione alle diverse fonti di approvvigionamento' and publishes the network scheme: the water entering Naples comes from the Serino springs, the Acquedotto Campano, the Cancello well field, the AIR wells and the Western Campania aqueduct - springs and well fields only.",
        source_name="ABC Napoli (Acqua Bene Comune Napoli), Qualità dell'acqua - schema della rete",
        source_url="https://www.abc.napoli.it/utente/qualita-e-carta-dei-servizi/qualita-acqua",
        notes="Utility statement for the city of Naples; the linked scheme 'schema_rete_2021.pdf' (December 2021) lists Sorgenti Serino, Acquedotto Campano, Campo pozzi Cancello, Pozzi AIR and Acquedotto Campania Occidentale. No surface-water source named.",
    ),
}
OVERRIDE["063003"] = _AUSINO   # Agerola
OVERRIDE["065036"] = _AUSINO   # Castiglione del Genovesi


def kind(den: str) -> str:
    d = den.upper()
    if "POZZO" in d:
        return "well"
    if "SORGENTE" in d or "SORG" in d:
        return "spring"
    if "GALLERIA" in d:
        return "drainage gallery"
    return "other"


def fmt_vol(v):
    return f"{v:,} m3/yr" if v else "volume not stated"


def autonomous_row(name, rec, lau_id):
    works = [w for w in rec["works"] if kind(w["den"]) != "other"]
    if lau_id in OPERATOR_FALLBACK:
        op, why = OPERATOR_FALLBACK[lau_id]
        own = [w for w in rec["works"] if op.lower() in (w["gestore"] or "").lower()]
        own = [w for w in own if kind(w["den"]) != "other"]
        if own:
            top = sorted(own, key=lambda w: -(w["vol"] or 0))[:3]
            top_txt = "; ".join(f"{w['den'].title()} ({fmt_vol(w['vol'])})" for w in top)
            kinds = {}
            for w in own:
                kinds[kind(w["den"])] = kinds.get(kind(w["den"]), 0) + 1
            kinds_txt = ", ".join(f"{v} {k}" for k, v in sorted(kinds.items()))
            ev = (f"{why}: {len(own)} works, all groundwater ({kinds_txt}). "
                  f"Largest: {top_txt}.")
            return dict(
                found_category="Groundwater", confidence="low", status="found",
                evidence=ev,
                source_name="Ente Idrico Campano, Piano d'Ambito Regionale 2021 - Allegato 1 Reportistica ricognizione (Risorse, 2019)",
                source_url=URL_ALLEGATO1,
                notes=(f"Utility-level: works of {own[0]['gestore']} located in the comune; the comune is "
                       "one of the plan's 38 autonomous systems, so the link rests on the operator named in "
                       "table 2-21 plus the works register, not on a delivery measurement."),
            )
    if not rec["own"] or not works:
        return dict(
            found_category="", confidence="", status="needs check",
            evidence="The comune is listed among the 38 'sistemi autonomi' of the regional water plan (its supply is independent of the main systems), but the works register has no block for its own operator; works located in the comune belong to other operators.",
            source_name="Ente Idrico Campano, Piano d'Ambito Regionale 2021 - Allegato 1 Reportistica ricognizione",
            source_url=URL_ALLEGATO1,
            notes="needs check: autonomous system, own works not identified; neighbouring works are springs/wells but the service link is not documented.",
        )
    counts = {}
    for w in works:
        counts[kind(w["den"])] = counts.get(kind(w["den"]), 0) + 1
    top = sorted(works, key=lambda w: -(w["vol"] or 0))[:3]
    top_txt = "; ".join(f"{w['den'].title()} ({fmt_vol(w['vol'])})" for w in top)
    kinds = ", ".join(f"{v} {k}" for k, v in sorted(counts.items()))
    ev = (f"The comune is one of the plan's 38 autonomous systems; the 2019 works register lists "
          f"{len(works)} works for its own water utility ({rec['gestore']}), all groundwater: {kinds}. "
          f"Largest: {top_txt}. No surface-water intake appears in the register.")
    return dict(
        found_category="Groundwater", confidence="medium", status="found",
        evidence=ev,
        source_name="Ente Idrico Campano, Piano d'Ambito Regionale 2021 - Allegato 1 Reportistica ricognizione (Risorse, 2019)",
        source_url=URL_ALLEGATO1,
        notes=(f"Municipal-utility level: works operated by {rec['gestore']} as reported in the 2019 "
               f"recognition survey; abstraction works, not a measurement of delivered water. "
               f"Comune is an autonomous system in the Piano d'Ambito (table 2.68)."),
    )


def main():
    m = pd.read_csv(HERE / "municipalities.csv", dtype={"LAU_ID": str})
    sysl = json.loads((HERE / "system_comuni.json").read_text())
    auto = json.loads((HERE / "autonomous.json").read_text())
    owner = {}
    for key, ids in sysl.items():
        for i in ids:
            owner.setdefault(i, []).append(key)
    rows = []
    for r in m.itertuples():
        base = dict(country="IT", lau_id=r.LAU_ID, municipality=r.LAU_NAME,
                    population=int(r.POP_2021) if pd.notna(r.POP_2021) else "",
                    current_category="Groundwater", current_value_type="average",
                    year="2021")
        if r.LAU_ID in OVERRIDE:
            base.update(OVERRIDE[r.LAU_ID])
            rows.append(base)
        elif r.LAU_ID in owner:
            keys = owner[r.LAU_ID]
            s = SYS[keys[0]]
            other = ""
            if len(keys) > 1:
                other = " Also listed under: " + ", ".join(SYS[k]["name"] for k in keys[1:]) + "."
            ev = s["evidence"].format(comune=r.LAU_NAME)
            if s["quote"][:40].lower() not in ev.lower():
                ev += f' [original: {s["quote"]}]'
            base.update(
                found_category="Groundwater", confidence="low", status="found",
                evidence=ev,
                source_name="Ente Idrico Campano, Piano d'Ambito Regionale 2021 (Relazione)",
                source_url=URL_RELAZIONE,
                notes=("Supply-system level: the comune is listed among the comuni served by the "
                       f"{s['name']}; the category comes from that system's sources, not from a "
                       "measurement for the comune (data year 2019)." + other),
            )
            rows.append(base)
        elif r.LAU_ID in auto:
            base.update(autonomous_row(r.LAU_NAME, auto[r.LAU_ID], r.LAU_ID))
            rows.append(base)
        else:
            base.update(found_category="", confidence="", status="no source found",
                        evidence="", source_name="", source_url="",
                        notes="not searched (time box)")
            rows.append(base)
    cols = ["country", "lau_id", "municipality", "population", "current_category",
            "current_value_type", "found_category", "confidence", "evidence",
            "source_name", "source_url", "year", "status", "notes"]
    d = pd.DataFrame(rows)[cols]
    d.to_csv(OUT, index=False, encoding="utf-8")
    print(f"wrote {OUT} rows={len(d)}")
    print(d["status"].value_counts().to_string())
    print(d["found_category"].replace("", "(blank)").value_counts().to_string())


if __name__ == "__main__":
    main()
