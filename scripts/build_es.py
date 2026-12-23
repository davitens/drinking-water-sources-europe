"""Spain, municipality by municipality, from SINAC (Sistema de Información Nacional de Aguas de Consumo, Ministerio
de Sanidad), public citizen pages.

    python scripts/build_es.py fetch [province ...]   # download pages to data/raw/es_sinac/cache
    python scripts/build_es.py parse                  # write data/places_es_communes.csv

For each municipality SINAC lists its distribution networks. Each network page gives the population of the
municipality it serves and its intakes by type with a count, e.g. "Río/Embalse/Canal (1)", "Pozo Entubado (29)".
Counts are intakes, not volumes, so they are not used as weights: a network takes one category when all its intakes
are of that kind. A network with intakes of several kinds (or of an unknown kind) is not "Mixed": having both kinds
says nothing about which is above 50% (CONTRIBUTING.md, "How to read the source's words"). Such a network is resolved
only by its operator's own published statement (OPERATOR_MAJORITY) — a majority of one kind, or that the two kinds are
about equal, which types the network "Mixed" — and only when the network has an intake of that kind (OPERATOR_MEMBERS when
SINAC does not name the operator: by its published member list); otherwise it stays unresolved. A municipality takes the
category that serves more than half of its
supplied population (unresolved networks count in the total), and no value otherwise.
A few municipalities have no network at all in SINAC (Sevilla, Jerez de la Frontera); for those the operator's own
statement of where its water comes from is used (NO_SINAC_NETWORK), as it is for the networks with several kinds.
"""
import re
import sys
import time
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "raw" / "es_sinac" / "cache"
BASE = "https://sinac.sanidad.gob.es/CiudadanoWeb/ciudadano"
DELAY = 0.4                        # seconds between requests
CCAA = range(1, 20)
GROUND = ("pozo", "sondeo", "manantial", "galer", "subterr", "fuente", "mina")
SURFACE = ("río", "rio", "embalse", "canal", "lago", "superfic", "arroyo", "acequia", "presa", "azud")
SEA = ("mar", "desal")


# Operator statements for networks with several kinds of intake (bulk-supplier rule, CONTRIBUTING.md). Key: text in the
# SINAC "Gestor" field. Each entry was read on the cited page; utility-level, so low confidence.
OPERATOR_MAJORITY = {
    "CANAL DE ISABEL II": (
        "Surface water", 2021,
        "Canal de Isabel II: the 13 reservoirs on the Lozoya, Jarama-Sorbe, Guadalix, Manzanares, Guadarrama-Aulencia "
        "and Alberche, 'de donde procede más del 90 % del agua suministrada a la red'; groundwater is support in droughts",
        "https://gestiona3.madrid.org/bvirtual/BVCM050506.pdf"),
    "AIGÜES DE BARCELONA": (
        "Surface water", 2023,
        "Aigües de Barcelona: 'en un año normal, el 95% del consumo de agua suministrada en Barcelona y su área "
        "metropolitana está vinculado a los recursos convencionales (un 74% agua superficial y un 21% agua "
        "subterránea) y solo un 5% al agua desalinizada'; in the 2023 drought 19% surface, 23% groundwater, 33% "
        "desalinated, 25% regenerated",
        "https://www.aiguesdebarcelona.cat/documents/42802/481302/Memoria-Explotacion-AB-2023.pdf"),
    "EMASESA": (
        "Surface water", 2025,
        "EMASESA: 'Recogemos el agua de lluvia en los más de 2.280 km² de superficie de las cuencas receptoras "
        "repartidas entre los 6 embalses de los que disponemos' (101.05 hm³ captured in 2025); it supplies Sevilla "
        "and the 11 municipalities listed at https://www.emasesa.com/conocenos/sobre-emasesa/poblaciones-abastecidas/",
        "https://www.emasesa.com/gestion-del-agua/ciclo-integral-del-agua/captacion/"),
    "EMASAGRA": (
        "Surface water", 2026,
        "Emasagra (Granada): 'Los embalses de Canales y Quéntar constituyen las principales fuentes de captación de "
        "agua para la ciudad de Granada y su área metropolitana', while 'el acuífero de la Vega de Granada "
        "constituye el reservorio de emergencia para casos de sequía' — an emergency reserve, so not counted; the "
        "page adds that this guarantees supply 'a toda el área servida por Emasagra' (read 2026-12-10)",
        "https://www.emasagra.es/captacion"),
    "AQUAVALL": (
        "Surface water", 2026,
        "Aquavall (Valladolid): 'En la ciudad de Valladolid la captación de agua se obtiene del canal de Castilla y "
        "del canal del Duero ambas por gravedad. Con tomas alternativas en el rio Pisuerga y en el rio Duero'; the "
        "Canal de Castilla plant 'produce el 70% del agua que se consume en Valladolid' and the San Isidro plant on "
        "the Canal del Duero 'produce el 30% restante' (read 2026-12-10)",
        "https://aquavall.es/captacion/"),
    "SERVICIOS DE LA COMARCA DE PAMPLONA": (
        "Surface water", 2024,
        "Servicios de la Comarca de Pamplona (SCPSA, the Mancomunidad's operator): 'La procedencia del agua en el año "
        "2024 fue un 40,4% desde la Estación de Tratamiento de Agua Potable (ETAP) de Urtasun (11.702.599 m3), un "
        "28,8% desde la ETAP Egillor (8.315.530 m3) y 30,8% desde la ETAP Tiebas (8.858.624 m3)' — Urtasun treats the "
        "Eugi reservoir (río Arga) and Tiebas the Itoiz reservoir/Canal de Navarra, so 71,2% surface; Egillor treats "
        "the Arteta spring, a groundwater source. The Mancomunidad's 'De dónde viene el agua' page names the same "
        "three sources (https://www.mcp.es/agua/ciclo-integral/de-donde-viene-el-agua)",
        "https://www.mcp.es/agua/noticias/en-2024-se-produjeron-28876753-m3-agua-la-cantidad-mas-baja-del-siglo"),
    "EMASA": (
        "Surface water", 2023,
        "EMASA (Málaga): 'un 84,20% [del caudal utilizado en 2023] GUADALHORCE', 'CASASOLA 4,65%', 'LIMONERO "
        "1,34%', 'RECURSOS PROPIOS (POZOS Y RÍOS) 9,71%' — the Guadalhorce reservoirs (Guadalteba, Casasola, "
        "Guadalhorce, Conde de Guadalhorce) are surface water, so ~90% of the water EMASA puts into its network is "
        "surface (Estado de Información No Financiera 2023, pp. 29-31)",
        "https://www.emasa.es/wp-content/uploads/2024/06/Estado-de-Informacion-No-Financiera-2023-EMASA.pdf"),
    "EMUASA": (
        "Surface water", 2024,
        "EMUASA (Aguas de Murcia): 'La Mancomunidad de Canales del Taibilla suministra anualmente un 75% de la "
        "producción total' (dosier 'Captación y producción de agua', also on https://www.emuasa.es/captacion) and "
        "'El abastecimiento de agua potable a la población corresponde en un 25 % al agua del Trasvase Tajo-Segura, "
        "captada … y tratada a través de la ETAP La Contraparada'; the MCT's own 2024 report splits its water as "
        "'El 45,2% procedente de la desalación de agua del mar, el 34,6% del Trasvase Tajo-Segura y el 20,2% del río "
        "Taibilla', so 75% × 54,8% + 25% ≈ 66% comes from rivers and transfers (surface water)",
        "https://www.emuasa.es/documents/771023/771946/6+CAPTACI%C3%93N+Y+PRODUCCI%C3%93N+DE+AGUA.pdf/5a026cec-1fe1-1887-9698-7032a1babeeb"),
    "EMALSA": (
        "Desalinated seawater", 2024,
        "EMALSA (Las Palmas de Gran Canaria): 'Más del 85% del agua que se consume en la ciudad procede de este "
        "sistema' [la desalación], and, on its other page, 'Más del 85% del agua que se consume en Las Palmas de Gran "
        "Canaria procede del mar. En algunas zonas, ese porcentaje alcanza el 100%' "
        "(https://emalsa.es/emalsa-permite-abastecer-a-mas-de-400-000-personas-con-unos-27-000-millones-de-litros-al-ano/); "
        "the remaining 15% is groundwater",
        "https://emalsa.es/la-desalacion-la-fabrica-de-agua-que-sostiene-a-las-palmas-de-gran-canaria/"),
    "ALJARAFESA": (
        "Surface water", 2023,
        "Aljarafesa (Empresa Mancomunada del Aljarafe, the 31 municipalities of the Aljarafe): its drought plan states that "
        "the supply system lies in the UTE 0201 Rivera de Huelva and that 'El origen del recurso procede de los embalses de "
        "Aracena, Zufre, La Minilla, El Gergal, Cala y Los Melonares'; the alternative resources are the Huesna and El "
        "Pintado reservoirs, the Guadalquivir and 'masas de aguas subterráneas' only in drought, and 'Actualmente "
        "ALJARAFESA no tiene en explotación recursos subterráneos. Las poblaciones que se han ido incorporando al sistema de "
        "abastecimiento han abandonado estas fuentes' (the groundwater still exploited in urban areas goes to 'riegos y "
        "baldeo'), so the 'Pozo Entubado' intakes SINAC lists are former municipal sources, not supply",
        "https://www.aljarafesa.es/wp-content/uploads/2023/12/Plan_Emergencia_Sequia_ALJARAFESA_rev_def.pdf"),
    "EMPRESA PROVINCIAL DE AGUAS DE CÓRDOBA": (
        "Surface water", 2026,
        "Aguas de Córdoba (Emproacsa): 'El agua llega a los municipios de la provincia a través de tres sistemas de "
        "abastecimiento y distribución: Norte (embalses de Sierra Boyera, Puente Nuevo y La Colada), Oriental "
        "(embalse de Martín Gonzalo) y Sur (embalse de Iznájar y manantiales de La Hoz y Fuente Alhama)' and 'El agua "
        "es captada de cuatro embalses y dos manantiales'; its four plants treat reservoir water for 72.364, 5.846, "
        "42.500 and 251.700 inhabitants, the springs being a complement of the Iznájar system",
        "https://aguasdecordoba.es/la-empresa/servicios/abastecimiento-en-alta/"),
}

# Operators whose SINAC "Gestor" text does not name them (Bizkaia networks show "EKUIS…"): applied by the municipalities
# the operator lists as its members. Key -> (INE codes, rule as in OPERATOR_MAJORITY).
OPERATOR_MEMBERS = {
    "ENS D'ABASTAMENT D'AIGUA TER-LLOBREGAT": (
        set("""08001 08003 08005 08009 08013 08019 08023 08025 08029 08030 08031 08032 08033 08041 08042 08043 08046
        08051 08054 08063 08066 08068 08069 08072 08074 08075 08076 08086 08088 08091 08094 08096 08102 08105 08106
        08107 08108 08114 08115 08118 08119 08121 08123 08124 08125 08126 08135 08136 08145 08148 08153 08155 08156
        08157 08158 08159 08161 08162 08164 08165 08167 08169 08172 08174 08180 08181 08184 08187 08196 08197 08198
        08205 08206 08208 08209 08214 08219 08222 08227 08230 08231 08234 08238 08240 08245 08248 08249 08252 08256
        08260 08263 08264 08267 08270 08273 08279 08281 08282 08288 08292 08296 08304 08305 08307 08902 08904 08905
        17023 25167""".split()),
        ("Surface water", 2023,
         "ATL (Ens d'Abastament d'Aigua Ter-Llobregat): its 2023 environmental declaration accounts for the water it "
         "captures as 'Riu Ter 95,40 hm3 … 42,89%', 'Riu Llobregat 46,34 hm3 … 20,83%', 'Mar Mediterrani 75,42 hm3 "
         "… 33,91%' and 'Altres 5,26 hm3 … 2,36%' — 63,72% from the Ter and Llobregat rivers, so surface water is the "
         "majority even in a drought year with the desalination plants at full output (share: "
         "https://www.atl.cat/declaracio-ambiental-2023_48880.pdf); applied to the municipalities "
         "the Sindicatura de Comptes lists as receiving ATL water in 2022 (annex 6.3, 'Cabals distribuïts per "
         "municipi': 110 municipalities, of which 109 are listed here — Barcelona, Montcada i Reixac, Montgat and "
         "Santa Coloma de Gramenet come under 'AMB Àmbit Agbar'; the joint 'Lloret-Tossa' supply point and the "
         "industrial 'Martorelles-Cobega' point are left out)",
         "https://www.sindicatura.cat/documents/36414/85841/2025_12_ca.pdf")),
    "CONSORCIO DE AGUAS BILBAO BIZKAIA": (
        set("""48001 48002 48004 48006 48007 48011 48012 48013 48014 48015 48016 48017 48018 48020 48021 48023 48024
        48025 48026 48027 48028 48029 48030 48031 48032 48033 48035 48036 48037 48038 48040 48041 48042 48043 48044 48045
        48046 48047 48048 48049 48050 48052 48053 48054 48055 48056 48057 48059 48060 48061 48062 48063 48065 48066 48067
        48068 48069 48070 48071 48073 48074 48076 48077 48078 48080 48081 48082 48083 48084 48085 48086 48087 48088 48089
        48090 48091 48092 48093 48094 48095 48096 48097 48901 48902 48903 48904 48905 48906 48907 48908 48909 48910 48911
        48912 48913 48914 48915""".split()),
        ("Surface water", 2022,
         "Consorcio de Aguas Bilbao Bizkaia: the Ullibarri-Gamboa and Santa Engracia reservoirs (Zadorra system) "
         "'almacenan el 90% del agua que el Consorcio de Aguas distribuye' (101.99 hm³ captured in 2022); applied to the "
         "97 member municipalities listed under 'Los siguientes municipios forman parte del CABB' at "
         "https://www.consorciodeaguas.eus/quienes-somos/el-consorcio/ (Usansolo, created in 2022, is not a LAU 2021 unit)",
         "https://www.consorciodeaguas.eus/gestion-del-agua/embalses/")),
    # Sixth pass (2026-12-11). The Consorcio de Aguas de la Zona Gaditana sells treated water in bulk to 20 municipalities,
    # which distribute it; its own page states the origin of everything it delivers and the 2025 volumes name each buyer.
    "CONSORCIO DE AGUAS DE LA ZONA GADITANA": (
        set("""11003 11012 11014 11020 11023 11027 11028 11031 11037 11039""".split()),
        ("Surface water", 2025,
         "Consorcio de Aguas de la Zona Gaditana: 'El agua que distribuimos a la población … tiene su origen en dos "
         "embalses, Los Hurones y Guadalcacín … En casos excepcionales, como la sequía de 1995, se emplean además recursos "
         "subterráneos a través de diversos pozos' (https://www.cazg.es/captacion). It is the bulk supplier of the 20 "
         "municipalities listed at https://www.cazg.es/entidades-que-lo-integran/ and publishes the volume it bills each "
         "of them every month ('Volúmenes de agua (m3) suministrados a los municipios … año 2025', "
         "https://www.cazg.es/wp-content/uploads/2026/06/Suministros-ano-2025.pdf: Cádiz 8.045.767 m³, El Puerto de "
         "Santa María 10.555.739, San Fernando 5.463.027, Puerto Real 3.685.990, Conil 6.376.197, Jerez 14.473.289, "
         "Medina Sidonia 1.220.032, Trebujena 737.397, Vejer 849.740, Algar 213.882 — between 58 and 275 m³ per "
         "inhabitant per year, i.e. the whole urban supply). The 'Río/Embalse/Canal' intakes SINAC lists for them are "
         "these deliveries; the pozos and manantiales in the same zones are not quantified by any source, so this is a "
         "utility-level attribution (confidence low). Chiclana (3.0 hm³, 35 m³/inhab) and Tarifa (0.3 hm³, 18 m³/inhab) "
         "buy only part of their water and stay unresolved, and Barbate and Benalup-Casas Viejas were left out in the "
         "fifth pass for their own operative wells",
         "https://www.cazg.es/captacion")),
}

# Operators that run several supply systems with different origins, one gestor text for all of them: the statement only
# holds for the municipalities of the system it describes. Key -> list of (INE codes of that system, rule).
GIAHSA_PEM = ("https://www.giahsa.com/documents/d/giahsa/plan-emergencia-sequia")
GIAHSA_FICHAS = ("https://www.giahsa.com/web/giahsa/giahsa/agua/informaci%C3%B3n-al-ciudadano-sobre-sistemas-de-"
                 "abastecimiento-por-municipio")
HIDRALIA_IDS = "https://www.hidralia-sa.es/documents/d/hidralia/ids_hidralia_2025_v2_mc"
PALENCIA_PGOU = ("https://www.aytopalencia.es/sites/default/files/Urbanismo/PGOU-AVANCE%20-REVISION-2026/"
                 "Documento%20inicial%20estrategico_memoria_signed.diligenciado.pdf")
CHD_PES_PALENCIA = "https://www.chduero.es/documents/20126/2812815/PES2024_Anexo_6_v00.pdf/bf8a3889-19a0-b077-514f-f50a1e22c5ba"
CIUDAD_REAL_AQUONA = "https://www.ciudadreal.es/documentos/agua/AQUONA%20_%20CICLO.pdf"
OPERATOR_SYSTEMS = {
    "AQUONA": [
        (set(["34120"]),
         ("Surface water", 2026,
          "Palencia's PGOU (Ayuntamiento de Palencia, 2026): 'El sistema de abastecimiento de agua potable de Palencia se "
          "basa principalmente en la captación de aguas superficiales del río Carrión … La captación de agua se realiza en "
          "tres puntos … el Ramal de Campos del Canal de Castilla, la Acequia de Palencia y el Ramal Sur del Canal de "
          "Castilla' (78,412 inhabitants; concession 14,193,621 m³/yr); the CHD's drought plan for the same system adds "
          "'Dispone, por último, de manantiales, aunque éstos no suponen un volumen significativo de agua' "
          "(" + CHD_PES_PALENCIA + ")",
          PALENCIA_PGOU)),
        (set(["13034"]),
         ("Surface water", 2026,
          "The municipality's own 'Conoce el ciclo urbano del agua en Ciudad Real' (Aqualia/Aquona): 'Desde el año 1924 "
          "Ciudad Real se abastece del Embalse de Gasset, única fuente de agua utilizada, salvo en periodos de sequía, en "
          "los que se han utilizado … dos sondeos … denominados \"Pozos de Daimiel\"', with the Torre de Abraham reservoir "
          "connected to Gasset only 'en caso de necesidad de transvase'. The Mancomunidad de Servicios Gasset gives the "
          "same origin: 'La captación principal de agua bruta para abastecimiento a los municipios de la Mancomunidad se "
          "encuentra en el Embalse de Gasset' (https://mancomunidadgasset.com/)",
          CIUDAD_REAL_AQUONA)),
    ],
    "HIDRALIA": [
        (set(["04079"]),
         ("Desalinated seawater", 2025,
          "Hidralia, Informe de Desarrollo Sostenible 2025: 'Desde 2016 se suministra agua de origen marino a Roquetas de "
          "Mar. Actualmente son más de 9,46 Hm3 de agua desalada los que se están introduciendo en la red de agua "
          "potable, lo que representa un altísimo porcentaje del agua suministrada a la población, reduciéndose así, "
          "además, el impacto sobre el acuífero del Poniente Almeriense'. The seawater intake is the "
          "'Costera/Mar/Puerto' one in SINAC and the 11 pozos are the aquifer that water replaced (the same figure "
          "appears in the 2024 report for the whole Hidralia area, all of it delivered to Roquetas)",
          HIDRALIA_IDS)),
    ],
    "GLOBAL OMNIUM": [
        (set("""46005 46007 46009 46014 46021 46022 46025 46032 46054 46065 46070 46074 46078 46094 46102 46110
        46117 46126 46135 46152 46159 46163 46164 46165 46166 46169 46171 46172 46177 46186 46190 46193 46194 46199
        46204 46205 46207 46212 46216 46223 46230 46237 46244 46250 46260 46903""".split()),
         ("Surface water", 2025,
          "EMSHI (Entidad Metropolitana de Servicios Hidráulicos), the bulk supplier of València's metropolitan area: "
          "'La EMSHI, en virtud de las concesiones otorgadas por la Confederación Hidrográfica del Júcar, capta el agua "
          "del río Turia y del Canal Júcar-Turia. Todos los recursos hídricos captados por la EMSHI proceden de aguas "
          "superficiales, preservando con ello los acuíferos', treated at the La Presa (Turia/Júcar-Turia) and El Realón "
          "(Júcar-Turia) plants and delivered to 'los puntos de entrega municipales de las localidades que forman parte "
          "del área metropolitana' (45-51 municipalities, 1.6-1.7 M people). The municipalities listed here are the "
          "members in EMSHI's own 'Listado de municipios' (https://www.emshi.gob.es/quienes-somos/listado-municipios) "
          "and in the Registro de Entidades Locales entry 07460030 where Global Omnium (EMIMET/Emivasa) runs the "
          "distribution, so the networked water is the metropolitan surface supply; the wells SINAC also lists for them "
          "are not quantified by any source, so this is a utility-level attribution (confidence low)",
          "https://www.emshi.gob.es/que-hacemos/competencias")),
    ],
    "GIAHSA": [
        (set("21002 21011 21035 21060 21063 21070".split()),
         ("Surface water", 2024,
          "GIAHSA (Huelva): its drought emergency plan gives the origin per management unit; for the Costa unit, "
          "'El agua para el abastecimiento a la zona costera procede del sistema de explotación Andévalo-Chanza-Piedras', "
          "with the capture table 'ETAP Aljaraque – Canal del Piedras', 'ETAP Tinto-Campiña – Anillo Hídrico' (all canals "
          "from the Chanza, Andévalo and Piedras reservoirs), and the reservoirs hold 'prácticamente el total (99,4%) de "
          "las demandas localizadas en esta unidad con recurso de origen superficial'. Each municipality's 2025 'ficha de "
          "abastecimiento' names its zone: 'ETAP DE ALJARAQUE' (Aljaraque, Gibraleón, Punta Umbría, San Bartolomé de la "
          "Torre) or 'ETAP TINTO - CAMPIÑA' (Beas, Trigueros). The pozos the fichas also tick are the alternative supply "
          "the plan describes for the summer peak, not the base resource (fichas: " + GIAHSA_FICHAS + ")",
          GIAHSA_PEM)),
        (set("21014 21030 21032 21046 21047 21053 21056 21061 21074 21077".split()),
         ("Surface water", 2024,
          "GIAHSA (Huelva): 'Esta zona [UGS 3 Condado] … da servicio a 78.695 habitantes, todos abastecidos desde la ETAP "
          "del Condado. El origen del recurso es principalmente superficial con captación en el embalse del Corumbel Bajo "
          "y con apoyo de la explotación de recursos subterráneos' and 'Los núcleos de la Zona de Abastecimiento ETAP "
          "Condado se abastecen principalmente desde la ETAP del Condado con agua bruta del embalse del Corumbel (19Hm3)'. "
          "The municipal fichas of Bonares, Chucena, Escacena del Campo, Lucena del Puerto, Manzanilla, Niebla, Paterna "
          "del Campo, Rociana del Condado, Villalba del Alcor and Villarrasa all name the zone 'ETAP CONDADO' (fichas: "
          + GIAHSA_FICHAS + ")",
          GIAHSA_PEM)),
        (set(["21005"]),
         ("Groundwater", 2024,
          "GIAHSA (Huelva), Almonte: although the Condado unit as a whole is mainly surface, the plan states that for this "
          "municipality 'El abastecimiento de Almonte se lleva a cabo desde los pozos de Matalagrana, especialmente "
          "Matalagrana II de 35lt/sg … y Matalagrana I de 15lt/sg … Almonte también puede abastecerse desde la ETAP como "
          "aporte complementario y alternativo en periodos de mayor consumo' — the wells are the base resource and the "
          "reservoir plant the complement (ficha: " + GIAHSA_FICHAS + ")",
          GIAHSA_PEM)),
        (set(["21008"]),
         ("Groundwater", 2024,
          "GIAHSA (Huelva), Sierra unit: 'Las demandas en esta unidad son atendidas con aguas de origen subterráneo "
          "procedentes de la masa de agua de Aracena … y Aroche – Jabugo …', with three surface exceptions. Aroche is "
          "listed under 'Subsistemas abastecidos desde captaciones subterráneas' (manantial El Rocho, pozos Belleza, "
          "pozos de las aldeas), and the Valdesotella reservoir that SINAC also counts appears only in the emergency "
          "infrastructure table ('Aroche – Pantano Valdesotella (ETAP Aroche) – Disponible: NO'), so it is a standby "
          "source, not the base resource (ficha: " + GIAHSA_FICHAS + ")",
          GIAHSA_PEM)),
        (set(["21031"]),
         ("Surface water", 2024,
          "GIAHSA (Huelva): Encinasola is one of the 'tres subsistemas cuyo abastecimiento es principalmente de origen "
          "superficial, denominados Encinasola, Cumbres de San Bartolomé y Cueva de la Mora' within the mainly "
          "groundwater Sierra unit; it is listed in 'Núcleos incluidos en la UGS 5. Sierra. Captaciones de origen "
          "superficial' with the emergency table naming 'Encinasola – Captación Múrtigas' (ficha: " + GIAHSA_FICHAS + ")",
          GIAHSA_PEM)),
    ],
}

# Aqualia runs a citizen-information page per municipality with the intakes of that supply zone and, where it has them, the
# origin in its own words. Grouped by the system the page describes; each entry lists only the municipalities whose page
# states that origin. NOTE: the pages are the operator's own description of the zone it manages, so utility-level.
AQUALIA_PAGE = "https://www.aqualia.com/informacion-al-ciudadano/ciclo-integral/"
_AQ = "Aqualia, 'Ciclo integral' page for the municipality (" + AQUALIA_PAGE + "<municipio>): "
MARA = "https://www.algodor.org/quienes-somos"
MARA_BOE = "https://www.boe.es/diario_boe/txt.php?id=BOE-B-2024-24620"
GIRASOL_BOE = "https://www.boe.es/diario_boe/txt.php?id=BOE-B-2025-44014"
OPERATOR_SYSTEMS["FCC AQUALIA"] = [
    (set("""16032 16086 16167 16212 16279 45014 45025 45047 45064 45081 45088 45102 45122 45128 45135 45136
        45185 45188 45203""".split()),
     ("Surface water", 2026,
      _AQ + "the IACLM Picadas-Almoguera system supplies it: 'Las captaciones que utiliza IACLM para suministrar son las "
      "correspondientes al Embalse de Picadas (Madrid) y el Embalse de Almoguera (Guadalajara), y son gestionadas "
      "directamente por este organismo' / 'La captación está en el embalse de Almoguera (Guadalajara)' / 'No existen "
      "captaciones propias en el municipio toda el agua que se suministra procede de la captación del embalse de "
      "Almoguera' / Illescas: 'el agua en alta del sistema de Picadas'. Reservoir water for these Tajo-basin "
      "municipalities of Toledo, Cuenca and Guadalajara",
      AQUALIA_PAGE + "illescas")),
    (set("25007 25120 25189 25220 25254".split()),
     ("Surface water", 2026,
      _AQ + "'Este municipio recibe el agua en alta de la Mancomunidad de Pinyana. El punto de captación de la "
      "Mancomunidad de Pinyana se sitúa a pie de presa del embalse de Santa Ana' (río Noguera Ribagorzana, 250 hm3); "
      "Lleida's page: 'La obra de toma se encuentra a los pies del Embalse de Santa Ana … La captación se produce "
      "directamente en superficie'",
      AQUALIA_PAGE + "lleida")),
    (set("06005 06010".split()),
     ("Surface water", 2026,
      _AQ + "'El origen del agua distribuida al municipio es el embalse de Nogales' (Mancomunidad de Nogales, captación "
      "'AQC-Presa de Nogales', SINAC 1891)",
      AQUALIA_PAGE + "la-albuera")),
    (set(["06014"]),
     ("Surface water", 2026,
      _AQ + "'El agua distribuida en Azuaga procede de dos posibles orígenes. La captación principal es el embalse de "
      "Llerena, además se dispone de una captación alternativa en caso de necesidad por sequía, la captación de "
      "emergencia en el embalse de Los Molinos' — an emergency alternative, so not counted",
      AQUALIA_PAGE + "azuaga")),
    (set(["06018"]),
     ("Surface water", 2026,
      _AQ + "'El origen del agua distribuida al municipio de Benquerencia de la Serena es el embalse del Zújar' "
      "(Mancomunidad de la Serena, captación SINAC 1760)",
      AQUALIA_PAGE + "benquerencia-de-la-serena")),
    (set("47011 47085 47104".split()),
     ("Surface water", 2026,
      _AQ + "'La captación principal del río Adaja (CAP-Río Adaja-Olmedo, Cod. 1087), cuenta con una caseta y un pozo de "
      "bombeo … situado junto al margen izquierdo del río Adaja, a una distancia de 800 m del azud … hasta llegar al pozo "
      "de bombeo' — the Mancomunidad Tierras del Adaja takes river water at an azud and the 'pozo' is the bank pumping "
      "chamber",
      AQUALIA_PAGE + "medina-del-campo")),
    (set(["47075"]),
     ("Surface water", 2026,
      _AQ + "'El sistema de abastecimiento de la Mancomunidad de Municipios Río Eresma tiene una única toma en el río "
      "Eresma (CAP-MANCOMUNIDAD RIO ERESMA-VILLEGUILLO, Cod. 2202), en un azud … La captación se realiza a través de un "
      "pozo Ranney'",
      AQUALIA_PAGE + "iscar")),
    (set(["37046"]),
     ("Surface water", 2026,
      _AQ + "the Mancomunidad Embalse de Béjar lists two intakes: 'Captación Río Cuerpo de Hombre' and 'Captación Embalse "
      "de Navamuño', both surface",
      AQUALIA_PAGE + "bejar")),
    (set(["37156"]),
     ("Surface water", 2026,
      _AQ + "the Mancomunidad de Guijuelo lists its intakes: '549 CAP-Embalse Santa Teresa-Guijuelo' and '24108 CAP-Pie "
      "de Presa-Guijuelo', both at the Santa Teresa reservoir on the Tormes",
      AQUALIA_PAGE + "guijuelo")),
    (set(["46007"]),
     ("Surface water", 2026,
      _AQ + "'El Sistema de Abastecimiento de Albal no dispone de captaciones propias. La procedencia del agua de consumo "
      "humano es la ETAP de Picassent (Cod 99)' — the metropolitan plant on the Júcar-Turia canal (EMSHI system)",
      AQUALIA_PAGE + "albal")),
    (set(["10121"]),
     ("Surface water", 2026,
      _AQ + "the municipality's two intakes, 'Charcas Miajadas' (SINAC 2509) and 'Canal Zújar-Miajadas' (SINAC 1518), are "
      "both typed 'Río / Embalse / Canal' and are 'utilizadas alternativamente a lo largo del año'",
      AQUALIA_PAGE + "miajadas")),
    (set(["28131"]),
     ("Surface water", 2026,
      _AQ + "the intakes are 'Presa del Tobar … Embalse de los arroyos Pico de Abantos y San Juan (cuenca del Tajo)' and "
      "the Canal de Isabel II deliveries, both surface",
      AQUALIA_PAGE + "san-lorenzo-de-el-escorial")),
    (set(["04013"]),
     ("Desalinated seawater", 2026,
      _AQ + "'La fuente de abastecimiento [procede] de la desaladora de agua de mar (IDAM) ubicada en la ciudad de Almería "
      "y otra pequeña parte proviene de agua subterránea, siendo estos los dos orígenes de agua' (IDAM de Almería, UTE "
      "ACCIONA Agua-Abengoa), with the Pozos Bernal (8 wells in El Ejido) as the smaller part; the page adds that the "
      "share changes from network to network",
      AQUALIA_PAGE + "almeria")),
    (set(["11902"]),
     ("Groundwater", 2026,
      _AQ + "'El agua suministrada a la población procede del manantial de Tempul, AJEMSA-Manantial de Tempul … Desde "
      "mediados del 2023, provisionalmente el agua procede de pozo, al dejar de aflorar el manantial. El pozo toma del "
      "mismo acuífero'",
      AQUALIA_PAGE + "san-jose-del-valle")),
    (set(["13023"]),
     ("Groundwater", 2026,
      _AQ + "'El municipio de Bolaños se abastece principalmente de dos sondeos: Sondeo Cantosal 1 … y Sondeo Cantosal 2 … "
      "Se trata de dos pozos entubados'",
      AQUALIA_PAGE + "bolanos-de-calatrava")),
    (set(["13066"]),
     ("Groundwater", 2026,
      _AQ + "'El municipio de Pozuelo de Calatrava se abastece principalmente de dos sondeos: Sondeo Virgen de los Santos "
      "1 … y Sondeo Virgen de los Santos 2 … dos pozos entubados'",
      AQUALIA_PAGE + "pozuelo-de-calatrava")),
    (set(["13098"]),
     ("Groundwater", 2026,
      _AQ + "'Captación manantial Los Chorros' with 'Tipo de captación: Manantial'",
      AQUALIA_PAGE + "viso-del-marques")),
    (set(["02048"]),
     ("Groundwater", 2026,
      _AQ + "'El sistema cuenta dos captaciones: Pozo Minaya … sobre el acuífero número 23 … totalmente entubado' and a "
      "second well",
      AQUALIA_PAGE + "minaya")),
    (set(["24224"]),
     ("Groundwater", 2026,
      _AQ + "'La zona de abastecimiento se compone de 3 captaciones: la captación de Villares de Órbigo … un pozo con "
      "bombas de extracción … la captación manantial de Vi[llares] de Órbigo'",
      AQUALIA_PAGE + "villares-de-orbigo")),
    (set(["37135"]),
     ("Groundwater", 2026,
      _AQ + "'Existe una captación principal … Por su parte, cada una de las 3 pedanías … disponen a su vez de una "
      "captación independiente consistente también en un pozo o sondeo'",
      AQUALIA_PAGE + "la-fuente-de-san-esteban")),
    (set(["33076"]),
     ("Groundwater", 2026,
      _AQ + "'En el servicio de Villaviciosa actualmente están en uso las siguientes captaciones: Manantiales de El "
      "Carril … el agua es conducida … hasta el depósito' — springs",
      AQUALIA_PAGE + "villaviciosa")),
    (set(["36029"]),
     ("Groundwater", 2026,
      _AQ + "'Existen dos captaciones … Son captaciones tipo manantial: Manantial de Broullón … Consiste en 8 cámaras "
      "subterráneas'",
      AQUALIA_PAGE + "moana")),
    (set(["43137"]),
     ("Groundwater", 2026,
      _AQ + "'El municipio dispone de tres captaciones subterráneas en las que el agua es captada mediante bomba de "
      "extracción y conducida por una tubería cerrada'",
      AQUALIA_PAGE + "sant-jaume-dels-domenys")),
    (set(["45022"]),
     ("Groundwater", 2026,
      _AQ + "'El agua proviene de sondeos. Entubado. Situado en el municipio de Buenaventura'",
      AQUALIA_PAGE + "buenaventura")),
    (set(["17008"]),
     ("Groundwater", 2026,
      _AQ + "'El municipio de Anglès se abastece a través de dos captaciones subterráneas: Pozo 3 Amèlia … Pozo 4 Can "
      "Pitu … dentro de la masa de agua subterránea Montseny-Guilleries'",
      AQUALIA_PAGE + "angles")),
    (set(["17044"]),
     ("Groundwater", 2026,
      _AQ + "'El municipio se abastece de 6 captaciones' — 'Pozo 6 (Pineda Fosca), Pozo 14, Pozo 16, Pozo 17, Pozos La "
      "Verneda', all wells",
      AQUALIA_PAGE + "cassa-de-la-selva")),
    (set(["17089"]),
     ("Groundwater", 2026,
      _AQ + "the capture table lists only wells: 'Pozo Urbanización Mont Rei', 'Pozo Ayuntamiento', 'Pozo 13', 'Pozo 11'",
      AQUALIA_PAGE + "llagostera")),
    (set(["26117"]),
     ("Groundwater", 2026,
      _AQ + "'El sistema de abastecimiento dispone de dos captaciones subterráneas: Cantarroyuela y Rioja Baja'",
      AQUALIA_PAGE + "pradejon")),
    (set(["37087"]),
     ("Groundwater", 2026,
      _AQ + "'La captación de agua bruta se realiza a través de varios sondeos con bombas de extracción'",
      AQUALIA_PAGE + "carrascal-de-barregas")),
    (set(["04101"]),
     ("Groundwater", 2026,
      _AQ + "the zone's only intake is 'AQS-Santa Fe de Mondújar-Pozo Calderona' (SINAC 15538), a well field",
      AQUALIA_PAGE + "viator")),
    (set("11016 11025 11030 11032".split()),
     ("Surface water", 2026,
      _AQ + "'No se dispone de captaciones gestionadas por Aqualia … El agua es suministrada en alta por el Consorcio de "
      "Aguas de la Zona Gaditana (CAZG)' (Chipiona, Rota, Sanlúcar de Barrameda); 'El agua en Paterna de Rivera viene "
      "tratada directamente del Consorcio de Aguas Zona Gaditana, en la localidad no existen captaciones'. The CAZG's own "
      "page: 'El agua que distribuimos a la población … tiene su origen en dos embalses, Los Hurones y Guadalcacín … En "
      "casos excepcionales, como la sequía de 1995, se emplean además recursos subterráneos a través de diversos pozos' "
      "(https://www.cazg.es/captacion) — reservoirs, with wells only in exceptional droughts",
      AQUALIA_PAGE + "sanlucar-de-barrameda")),
    (set(["37274"]),
     ("Surface water", 2026,
      _AQ + "'La obra de toma se encuentra situada junto al estribo izquierdo del Azud de Villagonzalo (Cod 1188). Capta "
      "directamente en el embalse … Dispone además de una toma superficial alternativa … Existe igualmente una Captación "
      "en el rio Tormes (Cod 8940)' and the water is treated at the ETAP de la Aldehuela; the six wells SINAC also "
      "lists belong to the other municipalities of supply zone 17296, not to the city's supply",
      AQUALIA_PAGE + "salamanca")),
    (set(["05019"]),
     ("Surface water", 2026,
      _AQ + "of the 5 intakes of the zone, 'Habitualmente, se usan las captaciones de Rio Mayor (9 meses al año), embalse "
      "de Becerril y embalse de Voltoya', while 'Las captaciones de los sondeos del Soto y el embalse de Fuentes Claras, "
      "son captaciones de emergencia, que no se usan de forma habitual, solamente en periodos excepcionales de sequía "
      "severa' — the habitual supply is river and reservoir water, the well only an emergency source",
      AQUALIA_PAGE + "avila")),
    # Municipalities where Aqualia runs the local service but the water is GIAHSA's (the SINAC gestor is Aqualia, so the
    # GIAHSA entry above does not reach them): their own page says so, and the GIAHSA plan gives the origin of that zone.
    (set("21013 21054 21064".split()),
     ("Surface water", 2026,
      _AQ + "Aqualia does not manage intakes here: 'Aqualia no gestiona captaciones en esta zona de abastecimiento' "
      "(Bollullos Par del Condado); 'En el municipio de La Palma del Condado no se gestionan captaciones, el agua la "
      "suministra GIAHSA tratada y clorada hasta la red de distribución'; 'En el municipio de San Juan del Puerto no "
      "existen captaciones. El agua la suministra GIAHSA tratada y clorada hasta el depósito de regulación'. GIAHSA's "
      "drought plan places Bollullos Par del Condado and La Palma del Condado in the Condado unit ('todos abastecidos "
      "desde la ETAP del Condado. El origen del recurso es principalmente superficial con captación en el embalse del "
      "Corumbel Bajo') and San Juan del Puerto in the Costa unit ('El agua para el abastecimiento a la zona costera "
      "procede del sistema de explotación Andévalo-Chanza-Piedras') (plan: " + GIAHSA_PEM + ")",
      AQUALIA_PAGE + "bollullos-par-del-condado")),
    # Municipalities whose own page names the source of the zone and leaves the other intake(s) out of use or for
    # emergencies only (fourth pass, 2026-12-11). Each page was opened through r.jina.ai (the site answers a JS challenge).
    (set(["02037"]),
     ("Surface water", 2026,
      _AQ + "the only ordinary intake is 'Río Mundo. Captación directa del Río Mundo … a través de un canal de 30 km de "
      "longitud', which feeds the ETAP de La Losilla, where 'Todo el agua suministrada es tratada'; the second intake, "
      "'Pozo del Boquerón', is of 'Uso extraordinario de la captación, ante situaciones de limpieza o mantenimiento del "
      "canal de regadío'",
      AQUALIA_PAGE + "hellin")),
    (set(["21050"]),
     ("Surface water", 2026,
      _AQ + "the municipality lies in the 'Zona de Abastecimiento de ETAP Tinto Campiña' and 'El agua procede de la ETAP "
      "Tinto Campiña, gestionada por otra entidad'; of the four wells of Mazagón 'Este pozo está fuera de uso' (three) and "
      "the fourth 'podría usarse para casos de emergencia'",
      AQUALIA_PAGE + "moguer")),
    (set(["17181"]),
     ("Surface water", 2026,
      _AQ + "'La zona se suministra básicamente con agua en alta. Esta proviene de los embalses del río Ter, procedente del "
      "Pasteral, tratada en la ETAP de Montfullà y suministrada a través del Consorcio de la Costa Brava'; of the local "
      "wells only 'existe la posibilidad de utilizar el agua de los pozos'",
      AQUALIA_PAGE + "santa-cristina-de-aro")),
    (set(["13063"]),
     ("Surface water", 2026,
      _AQ + "'El principal consumo de agua de Piedrabuena proviene del embalse de la Torre de Abraham, dónde se capta y se "
      "suministra hasta los depósitos de Piedrabuena'; the two wells of the town 'se utilizan para captar agua en casos de "
      "emergencia' (the El Alcornocal spring serves that pedanía, not the main supply)",
      AQUALIA_PAGE + "piedrabuena")),
    (set(["45201"]),
     ("Surface water", 2026,
      _AQ + "the municipality is in the 'zona de abastecimiento denominada Embalse Picadas' and 'Se trata de captaciones "
      "superficiales de los embalses de Picadas y Almogueras'",
      AQUALIA_PAGE + "yeles")),
    (set(["45071"]),
     ("Surface water", 2026,
      _AQ + "'No existen captaciones propias en el municipio toda el agua suministrada procede de la captación del embalse "
      "de Almoguera' (Mancomunidad del Río Algodor)",
      AQUALIA_PAGE + "la-guardia")),
    (set(["13061"]),
     ("Surface water", 2026,
      _AQ + "'Recientemente se ha puesto en funcionamiento el abastecimiento desde la tubería de la Llanura Manchega'; the "
      "municipal wells 'se encuentran parados actualmente y solo se ponen en marcha unas horas al mes para labores de "
      "mantenimiento … han quedado como pozos de emergencia frente a un eventual desabastecimiento desde la tubería a la "
      "Llanura Manchega (actual captación)'",
      AQUALIA_PAGE + "pedro-munoz")),
    (set(["29027"]),
     ("Groundwater", 2026,
      _AQ + "'AQS-Benamocarra-Sondeos Paraje Pedro Gómez … Fuente principal del suministro', while the 'Punto de Entrega "
      "ETAP Trapiche' is a 'Fuente de abastecimiento de emergencia … En caso de necesidad por falta de agua en el sondeo "
      "… se compra agua a dicho gestor' (Axaragua), which is mixed in",
      AQUALIA_PAGE + "benamocarra")),
    (set(["06016"]),
     ("Surface water", 2026,
      _AQ + "'En Barcarrota no existen captaciones propias, viniendo el agua tratada de a mancomunidad del Alcarreche' (ZA "
      "Mancomunidad de Alcarrache, SINAC 736). The system is the Aguijón dam on the río Alcarrache: the CHG's register of "
      "protected water bodies lists '6016000100 BARCARROTA P. DEL AGUIJON RIO ALCARRACHE' among the surface drinking-water "
      "abstractions (https://www.chguadiana.es/sites/default/files/2019-10/cap5.pdf), and Promedio, which has run the "
      "system since 2010, describes the service as 'el nuevo servicio de gestión de agua en alta para el conjunto de "
      "municipios que se abastecen del Río Alcarrache, que mejorará el suministro desde el pantano del Aguijón hasta los "
      "depósitos locales', with its ETAP beside the dam "
      "(https://www.iagua.es/2010/09/promedio-mejora-el-abastecimiento-de-agua-en-ocho-municipios-de-la-zona-del-rio-alcarrache)",
      AQUALIA_PAGE + "barcarrota")),
    # Fifth pass (2026-12-11): two groups that the Mancomunidad's own pages settle — the municipalities of the Mancomunidad
    # del Río Algodor that Aqualia says have no intake of their own, and the ones whose own page names the intake that serves
    # them together with the operator that runs it.
    (set("45123 45163 45190 45191 45193 45195 45197".split()),
     ("Surface water", 2026,
      _AQ + "'No existen captaciones, el agua llega al depósito directamente de las conducciones de Mancomunidad de Aguas "
      "del Rio Algodor (M.A.R.A.)' (Ontígola, Villarrubia de Santiago, Villasequilla; Villaminaya and Villamuelas: "
      "'Conducción desde la ETAP de Noblejas'; Villanueva de Bogas: same, 'Propietario: Mancomunidad del río Algodor'; "
      "Sonseca: 'Actualmente no hay captaciones en el Municipio', its ZA being 'la de Mancomunidad del Rio Algodor'). "
      "The Mancomunidad's own page: 'El agua que suministramos proviene del embalse de Almoguera, en Guadalajara. Desde "
      "allí, llega a la planta potabilizadora de Noblejas, llegando hasta el depósito de Ocaña, que distribuye, en Alta, "
      "a los 40 municipios que se benefician de este servicio mancomunado' (" + MARA + "); the CHT concession for that "
      "system is 'concesión de aguas superficiales del río Tajo con destino a uso abastecimiento de 45 municipios de la "
      "provincia de Toledo (Sistema Algodor), a detraer del embalse de Almoguera', and lists these municipalities among "
      "the terms to be supplied (" + MARA_BOE + "). So the whole supply of these villages is reservoir water; the pozos "
      "SINAC counts are the other members' intakes, in the Mancomunidad's shared ZA 1811",
      MARA)),
    (set(["45202"]),
     ("Surface water", 2026,
      _AQ + "'El municipio de yepes consta de tres captaciones propias: Pozo campo de tiro, pozo cabañas y manantiales, "
      "entre todos suministran 500 m3 dia. A esto hay que unirle el agua procedente de la mancomunidad de aguas del rio "
      "algodor (MARA), que suministra el resto demanda (600m3) hasta cubrirla' — 600 of the 1,100 m³/day are the "
      "Mancomunidad's Tajo/Almoguera reservoir water (MARA page: " + MARA + "), so surface water is 55% of the supply",
      AQUALIA_PAGE + "yepes")),
    (set(["29094"]),
     ("Surface water", 2026,
      _AQ + "'ETAP Trapiche: Fuente de abastecimiento principal para Vélez-Málaga … Desde este punto se suministra un "
      "volumen aproximado anual de 4.600.000 m3', while the municipality's own 'Pozos Molino de las Monjas … aporta "
      "3.300.000 m3 anuales. Actualmente por sequia esta fuera de servicio'. Axaragua, the plant's operator, states what "
      "it treats: 'Axaragua tiene encomendada la misión de tratar el agua procedente del embalse de la Viñuela para "
      "hacerla apta para el consumo humano. Este tratamiento se realiza en la Estación Decantadora y en la Estación de "
      "Filtros, ambas situadas en el Trapiche, en el Término municipal de Vélez Málaga' — the Viñuela reservoir on the "
      "río Guaro, so the main source is surface water and the well field is out of service",
      AQUALIA_PAGE + "velez-malaga")),
    (set(["16203"]),
     ("Surface water", 2026,
      _AQ + "'El agua que se recibe en alta desde la tubería de abastecimiento del sistema en \"Alta Girasol\" viene "
      "tratada desde la ETAP Girasol, propiedad de IACLM'; the second intake 'suministra sólo a la zona industrial de "
      "Tarancón denominada \"Tarancón Industrial\"' (Sondeo Rozalén). The CHT concession for the Mancomunidad El Girasol "
      "gives the origin of that water as 'Superficial, Embalse de Almoguera (Río Tajo)' and lists Tarancón among the "
      "poblaciones it supplies (" + GIRASOL_BOE + ")",
      AQUALIA_PAGE + "tarancon")),
    (set(["16249"]),
     ("Surface water", 2026,
      _AQ + "'Recientemente se ha puesto en funcionamiento el abastecimiento al municipio desde la tubería de la Llanura "
      "Manchega cuyo titular es IACLM … El Sondeo Cervaleras sigue siendo de titularidad municipal y ha quedado como "
      "pozos de emergencia frente a un eventual desabastecimiento desde la tubería a la Llanura Manchega (actual "
      "captación principal)'. The same pipeline is the surface source already applied to Pedro Muñoz (13061)",
      AQUALIA_PAGE + "villamayor-de-santiago")),
    (set(["36004"]),
     ("Surface water", 2026,
      _AQ + "the municipality's capture volumes are 'Captación de Hermelo 210.000 m3/año', 'Captación de Cela 115.000 "
      "m3/año', 'Captación de Río Frade (Río Bispo) 190.000 m3/año' and 'Agua de Pontevedra 285.000 m3/año', the last one "
      "bought 'desde el Ayuntamiento de Pontevedra … captada a través de la EBAP Norte' (río Lérez). Río Frade plus the "
      "Pontevedra delivery alone are 475.000 of 800.000 m³ a year (59%), so surface water is the majority even if the "
      "Hermelo and Cela intakes were springs",
      AQUALIA_PAGE + "bueu")),
    (set(["40112"]),
     ("Surface water", 2026,
      _AQ + "'La zona de abastecimiento comprende 2 captaciones: CAP-Pontón Alto-Manc. La Atalaya-Palazuelos de Eresma "
      "(Cód. 1217), CAP-Río Cambrones-Manc. La Atalaya-Palazuelos de Eresma (Cód. 1218)' — the Pontón Alto dam on the "
      "Eresma and the río Cambrones, both surface — and 'El agua suministrada es tratada en la Estación de Tratamiento de "
      "Agua Potable de la Mancomunidad de La Atalaya', which delivers to the municipality's deposit at La Lastrilla",
      AQUALIA_PAGE + "la-lastrilla")),
    (set(["17032"]),
     ("Surface water", 2026,
      _AQ + "'El municipio de Cadaqués se suministra básicamente de agua en alta procedente de la planta potabilizadora de "
      "Empuriabrava … gestionada por el Consorci d'Aigües Costa Brava Girona', the local wells being only an option "
      "'durante el período estival … existe la posibilidad de utilizar el agua del pozo municipal'. The Consorci states "
      "what the Empuriabrava plant treats: 'S'hi tracten les aigües derivades de l'embassament de Darnius-Boadella' and "
      "that it 'subministra aigua en alta a … Roses, Cadaqués, Llançà' "
      "(https://www.cacbgi.cat/abastament; the Darnius-Boadella reservoir is on the río Muga)",
      AQUALIA_PAGE + "cadaques")),
    (set(["05186"]),
     ("Surface water", 2026,
      _AQ + "'Tiene cuatro captaciones. Las dos primeras se trata de captaciones de Arroyo, denominándose Captación de la "
      "Sierra y Captación de Toriles … Como complemento tiene el Sondeo de Malpartida … La última es la captación de la "
      "Almohalla, que abastece a esta pedanía … se trata de un sondeo', and 'El agua captada es conducida hasta la ETAP de "
      "la Piedrahíta' — the two stream intakes are the base resource and the well the complement",
      AQUALIA_PAGE + "piedrahita")),
]

# Sixth pass (2026-12-11): the operator's own statement of where the water of the system it runs comes from, read on the
# cited page this pass. All of these are utility-level (confidence low) where the municipality also has local intakes.
EMAYA_CAPTACION = "https://www.emaya.es/ciclo-agua/ciclo-integral-del-agua/captacion/"
EMATSA_CAPTACIO = "https://www.ematsa.cat/la-teva-aigua/nostre-paper-cicle-aigua/captacio/"
MAIRAGA_CICLO = "https://mairaga.es/ciclo-integral-del-agua-uraren-ziklo-osoa-integrala/"
MAIRAGA_SERIE = "https://mairaga.es/category/agua/instalaciones-de-captacion-hartze-instalazioak/"
OPERATOR_SYSTEMS["EMAYA"] = [
    (set(["07040"]),
     ("Groundwater", 2022,
      "EMAYA (Palma), 'Captación': 'Procedencia media de las captaciones de Palma (2009-2022)' — the Gorg Blau and Cúber "
      "reservoirs 'La aportación media es de un 22,53 % del total de las captaciones (2009-2022)', the three natural "
      "springs (Font de la Vila, Mestre Pere, den Baster) 'Aportan un 17 % del total de las captaciones', and water bought "
      "from ABAQUA 'procedente mayoritariamente de la planta desaladora … La media de los últimos diez años es del 6,6 %'; "
      "the remainder (≈53,9 %) is the wells it runs (Borneta, Alaró, Estremera, Pont d'Inca, Na Burguesa). Springs count as "
      "groundwater, so ≈70,9 % of the captured water is groundwater. Palma's SINAC networks carry Galería, Pozo Entubado "
      "and Manantial intakes, so the rule applies to them (the fifth pass left it unapplied because the SINAC page had no "
      "intake rows; it has them now)",
      EMAYA_CAPTACION)),
]
OPERATOR_SYSTEMS["EMATSA"] = [
    (set("43148 43043 43100 43907".split()),
     ("Surface water", 2026,
      "EMATSA (Empresa Municipal Mixta d'Aigües de Tarragona), 'Captació': 'A EMATSA rebem, principalment, l'aigua tractada "
      "del Consorci d'Aigües de Tarragona, procedent del riu Ebre. També comptem amb una sèrie de recursos alternatius i "
      "estratègics -pous, mines, etc.- que complementen l'abastament d'aigua potable a Tarragona, la Canonja, els "
      "Pallaresos i el Catllar' — the Ebro is the main source ('principalment') and the wells and mines of its own list are "
      "complements; the page separates them explicitly ('Captacions utilitzades en situacions d'emergència': Pou Miró II, "
      "Pou Ferran, Pou Franquès, Mina P-II). Applied to the four municipalities the operator names, utility-level",
      EMATSA_CAPTACIO)),
]
OPERATOR_SYSTEMS["MANCOMUNIDAD DE MAIRAGA"] = [
    (set("31051 31191 31202 31205 31227".split()),
     ("Surface water", 2026,
      "Mancomunidad de Mairaga (Zona Media de Navarra), 'Ciclo Integral del Agua': 'Captaciones: Embalse de Mairaga, Canal "
      "de Las Bardenas, Canal de Navarra' — a reservoir on the regata Mairaga ('Con este embalse se abastecen las "
      "poblaciones situadas al norte de Tafalla') and two irrigation canals fed by the Yesa reservoir on the río Aragón and "
      "by the Canal de Navarra ('la ETAP de Larrate se abastece de la Acequia de Navarra a través del sistema Bardenas y "
      "alternativamente del río Aragón … Abastece a las poblaciones del Valle del Bajo Aragón'); its own list of capture "
      "installations holds no well or spring, so every capture the Mancomunidad runs is surface water. Applied to its "
      "member municipalities whose SINAC gestor is the Mancomunidad (Beire, Olite, Peralta, Pitillas, Tafalla); the pozos "
      "and manantiales SINAC also lists for them are not among those installations and no source quantifies them, so "
      "utility-level, confidence low",
      MAIRAGA_CICLO + " (installations: " + MAIRAGA_SERIE + ")")),
]
OPERATOR_SYSTEMS["AGUAS DE BURGOS"] = [
    (set(["09059"]),
     ("Surface water", 2026,
      "Aguas de Burgos, 'Ciclo integral del agua', phase 1 (captación): 'El agua procede principalmente del embalse de "
      "Úzquiza. Allí empieza su viaje hacia Burgos' — 'Embalse de Úzquiza — fuente principal de captación, ubicado en el "
      "entorno natural protegido del río Úzquiza, afluente del Arlanzón', 75 hm³ of capacity and 156.500 m³ processed a day "
      "at the ETAP; the 'Pozos subterráneos' of the same menu are the complement. 'Principalmente' is a majority, and the "
      "city's SINAC networks carry a 'Río/Embalse/Canal' intake, so surface water applies (utility-level for the rural "
      "networks, which the same page shows drawing on springs)",
      "https://www.aguasdeburgos.com/ciclo-del-agua/")),
]

OPERATOR_MEMBERS["MANCOMUNIDAD DE SERVICIOS GASSET"] = (
    set(["13056", "13031", "13064", "13083", "13007", "13062"]),
    ("Surface water", 2026,
     "Mancomunidad de Servicios Gasset, 'Abastecimiento de agua en alta': 'La captación principal de agua bruta para "
     "abastecimiento a los municipios de la Mancomunidad se encuentra en el Embalse de Gasset'; the Torre de Abraham "
     "reservoir is used only 'en caso de necesidad' and the Mancomunidad's whole consumption is 'unos 8hm3/año'. Its "
     "'Ayuntamientos mancomunados' list (https://mancomunidadgasset.com/) names Ciudad Real, Miguelturra, Carrión de "
     "Calatrava, Poblete, Picón, Alcolea de Calatrava and Torralba de Calatrava, so the water supplied in bulk to these "
     "six is the Gasset reservoir (utility-level; the pozos in their SINAC networks are municipal resources that no "
     "source quantifies)",
     "https://mancomunidadgasset.com/index.php/servicios/abastecimiento-de-agua-en-alta"))

# Ceuta (seventh pass): the basin authority's own description of the city's supply gives the share. The page is the CHG's
# 'La gestión del agua en Ceuta' (last updated December 2010); the desalination plant has been enlarged since, so the share
# is a floor. Ceuta's SINAC networks carry a 'Costera/Mar/Puerto' intake, so the statement attaches to them.
OPERATOR_SYSTEMS["AGUAS DE CEUTA"] = [
    (set(["51001"]),
     ("Desalinated seawater", 2010,
      "Confederación Hidrográfica del Guadalquivir, 'La gestión del agua en Ceuta': 'Actualmente, el consumo a la población "
      "de la Ciudad Autónoma de Ceuta, asciende a 10.767 hm3/anuales, unos 29.500 m3/día, de los cuales el 75 % es "
      "suministrado por la Instalación Desalinizadora de agua de mar y un 25 % es suministrado por los embalses del "
      "Renegado e Infierno a través de la Estación de Tratamiento de Agua Potable' (page last updated December 2010; the "
      "plant has been enlarged since, so 75% is a floor)",
      "https://www.chguadalquivir.es/la-gestion-del-agua-en-ceuta")),
]

# Seventh pass (2026-12-11): the Confederación Hidrográfica del Duero's drought plan (PES 2024, anexo 6) has one ficha per
# supply system: the water resources it uses (with their kind) and the 'Municipio / Núcleos atendidos' it reaches. A ficha
# whose only ordinary intakes are rivers, canals or reservoirs types every municipality it names, because the water that
# reaches them is that system's; the wells or springs the ficha calls emergency or private municipal resources do not count
# (CONTRIBUTING.md, "Standby or emergency sources do not count"). Where a mancomunidad's members keep their own sources the
# ficha says so, and those rows are utility-level (confidence low). Applied last, after the operators' own statements.
CHD_PES = "https://www.chduero.es/documents/20126/2812815/PES2024_Anexo_6_v00.pdf/bf8a3889-19a0-b077-514f-f50a1e22c5ba"


def _chd(system, names, text):
    return (set(names.split()),
            ("Surface water", 2024,
             "CHD (Confederación Hidrográfica del Duero), Plan Especial de Sequía 2024, anexo 6 'Fichas de los sistemas de "
             "abastecimiento', ficha '" + system + "': " + text + " The same ficha lists this municipality under "
             "'Municipio / Núcleos atendidos', so the water that reaches it is the system's. Utility-level: the SINAC "
             "networks of the municipality also carry wells or springs, which the ficha describes as emergency or private "
             "municipal resources and does not count as supply",
             CHD_PES))


OPERATOR_MEMBERS["CHD PES 2024 - sistema Valladolid"] = _chd(
    "Valladolid", "47010 47052 47217 47231",
    "'Los recursos para el abastecimiento de este sistema proceden de dos tomas principalmente: … el Ramal Sur del Canal de "
    "Castilla … el Canal del Duero', with two emergency intakes on the Pisuerga and the Duero and 'otros recursos menores de "
    "tipo ocasional o de emergencia' (groundwater of Los Arenales, regenerated water, historic springs).")
OPERATOR_MEMBERS["CHD PES 2024 - sistema Burgos"] = _chd(
    "Burgos", """09009 09026 09029 09041 09044 09047 09058 09072 09073 09074 09075 09086 09063 09093 09095 09101 09125 09128
        09133 09167 09177 09180 09181 09198 09206 09236 09241 09249 34121 09250 09262 09275 34141 09287 09288 09301
        09304 09316 09326 09335 09338 09350 09372 09375 09377 09417 09418 09434 09437 09439 09441 09446 09449 09456
        09463 09467 09471 09472 34242""",
    "'Única toma en el Embalse de Úzquiza, en Villasur de Herreros … En situaciones de emergencia cuenta con cuatro sondeos' "
    "at Villaverde de Peñahorada.")
OPERATOR_MEMBERS["CHD PES 2024 - sistema Salamanca"] = _chd(
    "Salamanca", "37023 37032 37085 37117 37192 37354 37362",
    "'La toma principal se localiza en el río Tormes … a través del azud de Villagonzalo de Tormes … Como emergencia disponen "
    "de una toma auxiliar en el río Tormes'.")
OPERATOR_MEMBERS["CHD PES 2024 - sistema Leon"] = _chd(
    "León", "24089",
    "'Hay 2 tomas ordinarias … el sistema Órbigo (río Luna con origen recursos en Selga de Ordás) y … el sistema Esla (río "
    "Porma con regulación del embalse de Porma)', 'tomas superficiales alternativas entre sí'.")
OPERATOR_MEMBERS["CHD PES 2024 - sistema Palencia"] = _chd(
    "Palencia", "34077 34217",
    "'Toma del Canal de Castilla en su ramal Sur … Dispone, por último, de manantiales, aunque éstos no suponen un volumen "
    "significativo de agua'.")
OPERATOR_MEMBERS["CHD PES 2024 - sistema Segovia"] = _chd(
    "Segovia", "40194",
    "'El sistema de abastecimiento Segovia tiene 2 tomas principales en el embalse de Pontón Alto (río Eresma) y el embalse "
    "de Puente Alta o Revenga (río Frío) … en situaciones de emergencia, con una serie de sondeos que captan el agua del "
    "acuífero de Madrona'.")
OPERATOR_MEMBERS["CHD PES 2024 - ETAP Benavente y Los Valles"] = _chd(
    "ETAP Benavente y Los Valles",
    """49021 49019 49025 49026 49028 49033 49041 49052 49075 49082 49109 49116 49117 49118 49128 49159 49170 49171
        49187 49199 49200 49201 49203 49204 49205 49207 49238 49256 49257 49259 49271""",
    "'Inicialmente el único recurso de la Mancomunidad de Benavente y los Valles procede del río Tera, de la toma ubicada en "
    "la localidad de Sitrama de Tera' (concession 'para 45 poblaciones de 29 términos municipales'); 'Las otras captaciones "
    "que disponen los municipios y núcleos que forman parte de sus sistemas propios de abastecimiento … son privativas de "
    "dichos municipios'.")
OPERATOR_MEMBERS["CHD PES 2024 - Mancomunidad Tierras del Adaja"] = _chd(
    "Mancomunidad Tierras del Adaja", "47005 47074 47082 47095 47123 47132",
    "'El sistema de abastecimiento de la Mancomunidad Tierras del Adaja toma en el cauce del río Adaja … Cada municipio "
    "mancomunado conserva sondeos para emergencias … pero son privativos de esas localidades y no de la Mancomunidad'.")
OPERATOR_MEMBERS["CHD PES 2024 - Mancomunidad de Municipios Rio Eresma"] = _chd(
    "Mancomunidad de Municipios Río Eresma",
    """47006 47008 47021 40065 40057 47053 40069 40078 40082 40084 47068 47079 40120 40124 47087 47090 40129 40138
        47112 47122 47126 40164 40166 40176 40189 40219 40228 40230""",
    "'El sistema de abastecimiento de la Mancomunidad de Municipios Río Eresma tiene una única toma en el río Eresma, en un "
    "azud construido ad hoc en las proximidades de Coca'.")
OPERATOR_MEMBERS["CHD PES 2024 - Mancomunidad Vega de Duero"] = _chd(
    "Mancomunidad Vega de Duero",
    """47017 47018 47083 47101 47135 47139 47146 47159 47165 47182 47190 47191 47192 47193 47216 47218""",
    "'La única infraestructura de captación de la Mancomunidad Vega de Duero se encuentra situada en el río Duero … Existen "
    "otras captaciones que disponen los municipios y núcleos mancomunados … que son privativas de dichos municipios'.")

# Seventh pass (2026-12-11): the Confederación Hidrográfica del Tajo's drought plan (PES 2026, anexo III) has the same kind
# of ficha per supply system: the resources it uses and the municipalities it supplies. Applied on the same reading as the
# CHD fichas above: the ficha's main resource decides, and the wells or springs it calls 'recursos alternativos ...
# puntualmente' do not count. Where a ficha says the municipalities divide their supply with their own sources in varying
# proportions (Béjar) or that not all of them use the reservoir ordinarily (Santa Lucía), no rule is added.
CHT_PES = "https://www.chtajo.es/documents/d/guest/anexos_pes_tajo_v6-0_cna-pdf"


def _cht(system, names, text):
    return (set(names.split()),
            ("Surface water", 2026,
             "CHT (Confederación Hidrográfica del Tajo), Plan Especial de Sequía 2026, anexo III 'Fichas de los sistemas de "
             "abastecimiento', ficha '" + system + "': " + text + " The ficha's 'Municipios' list names this municipality, "
             "so the water that reaches it is the system's. Utility-level: the SINAC networks of the municipality also "
             "carry wells or springs, which the ficha describes as occasional or alternative resources, not as the base "
             "supply",
             CHT_PES))


OPERATOR_MEMBERS["CHT PES 2026 - Mancomunidad del Girasol"] = _cht(
    "Mancomunidad del Girasol", "16002 16016 16027 16119 16217 16270",
    "'Los recursos proceden, fundamentalmente, del río Tajo, regulados en los embalses de Entrepeñas y Buendía, con toma en "
    "el embalse de Almoguera … Como alternativa de recursos, la mancomunidad cuenta con una red de pozos con los que poder "
    "abastecer a las diferentes poblaciones puntualmente'.")
OPERATOR_MEMBERS["CHT PES 2026 - Mancomunidad de Aguas del Rio Algodor"] = _cht(
    "Mancomunidad de Aguas del Río Algodor",
    """45001 45012 45026 45027 45034 45057 45050 45054 45059 45078 45084 45087 45090 45094 45096 45101 45106 45115
        45121 45124 45141 45149 45167 45175 45186 45187 45192 45198 45200""",
    "'Esta mancomunidad abastece a 42 municipios toledanos desde una captación en el embalse de Almoguera en el río Tajo … "
    "Varios ayuntamientos cuentan con pozos que permiten satisfacer los consumos de manera puntual'.")
OPERATOR_MEMBERS["CHT PES 2026 - Mancomunidad rio Tajuna"] = _cht(
    "Mancomunidad río Tajuña", "19142 19150 19194 19212 19225 19266 19297 19299",
    "'El sistema en alta no dispone de otro recurso que no sea el captado en el río Tajuña a la altura de la ETAP de "
    "Valfermoso de Tajuña. El único embalse del sistema es el de La Tajera … Diversos municipios disponen de recursos "
    "alternativos, ya sean tomas en río, manantiales o pozos'.")
OPERATOR_MEMBERS["CHT PES 2026 - Mancomunidad de Aguas del Sorbe"] = _cht(
    "Mancomunidad de Aguas del Sorbe",
    "19024 19046 19058 19117 19130 19151 19171 19189 19230 19286 19319 19331",
    "'Los recursos proceden del río Sorbe, regulados en el embalse de Beleña, y una toma de refuerzo en el embalse de "
    "Alcorlo. Diversos municipios disponen de recursos alternativos, fundamentalmente pozos'.")
OPERATOR_MEMBERS["CHT PES 2026 - Mancomunidad Campina Baja"] = _cht(
    "Mancomunidad Campiña Baja", "19071 19126 19280 19304",
    "'Este sistema está conectado directamente a la ETAP de Mohernando, por lo tanto comparte las tomas de Beleña y Alcorlo "
    "con la Mancomunidad de Aguas del Sorbe. Diversos municipios y urbanizaciones disponen de recursos alternativos, "
    "fundamentalmente pozos'.")
OPERATOR_MEMBERS["CHT PES 2026 - Sistema Picadas"] = _cht(
    "Sistema Picadas",
    """45002 45004 45008 45013 45015 45018 45019 45021 45031 45032 45035 45036 45037 45038 45039 45040 45041 45046
        45048 45056 45051 45058 45060 45062 45068 45069 45085 45086 45091 45095 45100 45104 45117 45118 45119 45120
        45126 45127 45129 45131 45145 45147 45158 45901 45161 45173 45176 45180 45183 45196 45199 45204 45205""",
    "'El abastecimiento se realiza desde dos fuentes de suministro, por un lado, el Embalse de Picadas, en la provincia de "
    "Madrid, que recoge las aguas del río Alberche, y por otro, el Embalse de Almoguera, en la provincia de Guadalajara, que "
    "capta las aguas del río Tajo. Muchos municipios cuentan con pozos para satisfacer el consumo puntualmente'.")
OPERATOR_MEMBERS["CHT PES 2026 - Mancomunidad Campo Aranuelo"] = _cht(
    "Mancomunidad Campo Arañuelo", "10019 10026 10058 10122 10131 10140 10905 10173 10904 10199",
    "'Las tomas principales están en el río Tiétar, aguas abajo del embalse de Rosarito … los pueblos que constituyen la UDU "
    "“Campo Arañuelo Navalmoral” se abastecen ordinariamente desde el embalse de Navalmoral de la Mata, si bien tienen una "
    "toma extraordinaria en el río Tiétar'.")
OPERATOR_MEMBERS["CHT PES 2026 - Mancomunidad de Aguas Rivera de Gata"] = _cht(
    "Mancomunidad de Aguas Rivera de Gata", "10053 10084 10101 10902",
    "'Esta Mancomunidad abastece a siete municipios de la provincia de Cáceres desde el embalse de Rivera de Gata'.")
OPERATOR_MEMBERS["CHT PES 2026 - sistema Caceres"] = _cht(
    "Cáceres", "10115",
    "'La fuente de abastecimiento principal es el embalse de Guadiloba … se construyera un bombeo desde el embalse de "
    "Alcántara hasta la presa de Guadiloba'.")

# The same fichas for the municipalities whose SINAC networks carry no intake row at all (the mancomunidad supplies them in
# bulk, so the network page has nothing to attach the statement to): the supply system's ficha is then the evidence.
SYSTEM_NO_INTAKES = {}


def _cht_no_intakes(system, names, text):
    for ine in names.split():
        SYSTEM_NO_INTAKES[ine] = (
            "Surface water", 2026,
            "CHT (Confederación Hidrográfica del Tajo), Plan Especial de Sequía 2026, anexo III, ficha '" + system + "': " +
            text + " The ficha's 'Municipios' list names this municipality, and its SINAC networks carry no intake row, so "
            "the system's own statement of origin is the evidence (utility-level)",
            CHT_PES)


_cht_no_intakes("Mancomunidad Campo Arañuelo", "10019 10058 10122 10173 10904 10905",
                "'Las tomas principales están en el río Tiétar, aguas abajo del embalse de Rosarito … se abastecen "
                "ordinariamente desde el embalse de Navalmoral de la Mata'.")
_cht_no_intakes("Mancomunidad de Aguas Rivera de Gata", "10053 10084 10101 10902",
                "'Esta Mancomunidad abastece a siete municipios de la provincia de Cáceres desde el embalse de Rivera de "
                "Gata'.")
_cht_no_intakes("Mancomunidad río Tajuña", "19150 19194 19212 19225 19297 19299",
                "'El sistema en alta no dispone de otro recurso que no sea el captado en el río Tajuña … El único embalse "
                "del sistema es el de La Tajera'.")
_cht_no_intakes("Mancomunidad de Aguas del Sorbe", "19151 19230",
                "'Los recursos proceden del río Sorbe, regulados en el embalse de Beleña, y una toma de refuerzo en el "
                "embalse de Alcorlo'.")
_cht_no_intakes("Sistema Picadas", "45068 45085 45086 45120 45126 45131 45147 45204",
                "'El abastecimiento se realiza desde dos fuentes de suministro … el Embalse de Picadas … y … el Embalse de "
                "Almoguera'.")

# Eighth pass (2026-12-11): the Confederación Hidrográfica del Cantábrico's drought plan (PES 2026, anexo IV) has the same
# kind of ficha per supply system: the resources with their kind (the document calls springs 'Superficial' in its own
# classification, so only the named river, reservoir, canal or azud intakes are read as surface, as CONTRIBUTING.md
# requires) and the 'Municipio / Núcleos atendidos' list. Applied on the CHD/CHT reading: the system's ordinary resources
# decide and the wells the ficha calls 'de emergencia' do not count.
CHC_ORIENTAL = "https://www.chcantabrico.es/documents/d/guest/anexo-4-fichas-de-los-sistemas-de-abastecimiento-1"


def _chc(system, names, text):
    return (set(names.split()),
            ("Surface water", 2026,
             "CH Cantábrico, Plan Especial de Sequía 2026, anexo IV 'Fichas de los sistemas de abastecimiento', ficha '" +
             system + "': " + text + " The ficha's 'Municipio / Núcleos atendidos' list names this municipality, so the "
             "water that reaches it is the system's. Utility-level: the SINAC networks of the municipality also carry "
             "springs or wells, which the ficha does not list as the system's resources",
             CHC_ORIENTAL))


OPERATOR_MEMBERS["CH Cantábrico PES 2026 - Mancomunidad de Aguas del Añarbe"] = _chc(
    "Mancomunidad de Aguas del Añarbe",
    """20903 20069 20067 20040 20902 20053 20063 20064 20072 20073""",
    "'La Mancomunidad de Aguas del Añarbe está formada por los Ayuntamientos de Donostia-San Sebastián, Errenteria, "
    "Hernani, Pasaia, Lezo, Oiartzun, Urnieta y Usurbil, incorporándose … los de Lasarte Oria y Astigarraga. Su finalidad es "
    "el aprovechamiento de las aguas del embalse del río Añarbe', and its resource table holds a single intake, 'Río Añarbe', "
    "type 'Superficial' (30,26 hm³ for 318.646 inhabitants). Donostia's own ficha adds that the municipality 'tiene cedidas "
    "al consorcio todas las captaciones'.")
OPERATOR_MEMBERS["CH Cantábrico PES 2026 - Consorcio de aguas de Gipuzkoa, sistema Arriarán"] = _chc(
    "Consorcio de aguas de Gipuzkoa Sistema Arriarán",
    """20001 20906 20012 20904 20019 20038 20037 20043 20047 20049 20052 20057 20058 20905 20076 20062 20070 20025 20026""",
    "'El Sistema Arriaran es el sistema supramunicipal de abastecimiento de la Comarca de Goierri abasteciendo así a "
    "entidades de población de 19 municipios … formado por el embalse y por los trasvases realizados mediante captación "
    "superficial', and the ficha sums it up: 'es abastecido en condiciones de normalidad desde 5 tomas superficiales "
    "(Arriaran, Maleza, Muru, Mariaras y Zabalondo). En caso de emergencia, se puede hacer uso de los pozos de Makinetxe' — "
    "the wells are emergency only.")
OPERATOR_MEMBERS["CH Cantábrico PES 2026 - Consorcio de aguas de Gipuzkoa, sistema Ibiur"] = _chc(
    "Consorcio de aguas de Gipuzkoa Sistema Ibiur",
    """20002 20005 20007 20009 20010 20014 20021 20042 20044 20046 20050 20071 20075 20028""",
    "'El Sistema Ibiur es el sistema supramunicipal de abastecimiento de la Comarca de Tolosaldea abasteciendo así a "
    "entidades de población de 14 municipios … formado por el embalse y por unos trasvases en la zona de Ikaztegieta, margen "
    "izquierda del río Oria', and 'cuenta con 6 tomas superficiales situadas sobre los azudes de toma de los trasvases de "
    "ibiur' (58.523 inhabitants).")
OPERATOR_MEMBERS["CH Cantábrico PES 2026 - Servicios de Txingudi"] = _chc(
    "Servicios de Txingudi, S.A.", "20036 20045",
    "'Los Municipios de Irun y Hondarribia, acuerdan constituirse en Mancomunidad voluntaria … para la organización y "
    "prestación en forma asociada de los servicios'; 'El sistema de abastecimiento de Servicios del Txingudi cuenta con una "
    "captación en el embalse de Endara para atender su demanda. En situaciones excepcionales de sequía es posible activar "
    "las tomas del monte Jaizkibel … Estas tomas no permiten la plena satisfacción de la demanda'. Irun's ficha: 'solo cuenta "
    "principalmente con captaciones en los embalses de Domiko y Endara'.")
OPERATOR_MEMBERS["CH Cantábrico PES 2026 - Urbide"] = _chc(
    "Urbide", "01002 01004 01010 01036",
    "URBIDE, the Álava provincial consortium, 'gestiona en alta el abastecimiento a los municipios de Amurrio, Artziniega, "
    "Ayala/Aiara y Laudio/Llodio', and 'cuenta con 2 captaciones superficiales (Embalse de Maroño y Río San Miguel - Erbi) "
    "para atender su demanda. No existe una alternativa razonable a estas tomas' (33.626 inhabitants).")

# The same Añarbe ficha for the member municipalities whose SINAC page carries no intake row at all (the Mancomunidad
# supplies them in bulk, so there is nothing to attach the statement to): the ficha is then the evidence. Hernani and
# Oiartzun are left out because SINAC does type their networks (Hernani's own springs), and a typed category is not changed.
for _ine in "20903 20069 20067 20902 20053 20064 20072 20073".split():
    SYSTEM_NO_INTAKES[_ine] = (
        "Surface water", 2026,
        "CH Cantábrico, Plan Especial de Sequía 2026, anexo IV, ficha 'Mancomunidad de Aguas del Añarbe': 'La Mancomunidad "
        "de Aguas del Añarbe está formada por los Ayuntamientos de Donostia-San Sebastián, Errenteria, Hernani, Pasaia, Lezo, "
        "Oiartzun, Urnieta y Usurbil, incorporándose … los de Lasarte Oria y Astigarraga. Su finalidad es el aprovechamiento "
        "de las aguas del embalse del río Añarbe', and its resource table holds a single intake, 'Río Añarbe', type "
        "'Superficial'. The municipality's SINAC page carries no intake row, so the system's own statement is the evidence "
        "(utility-level)",
        CHC_ORIENTAL)

# Cantábrico Occidental (Asturias, Cantabria), same anexo IV. Asturias: CADASA's central system, whose ficha names the
# municipalities it reaches; the ones that have their own ficha in the same annex (Gijón, Oviedo, Avilés, Langreo, Mieres,
# Siero, Castrillón) are left out because that ficha describes their own mix. Cantabria: the regional 'planes hidráulicos'
# and the Torrelavega system, each with its single river intake and the municipalities it supplies.
CHC_OCCIDENTAL = "https://www.chcantabrico.es/documents/d/guest/anexo-4-fichas-de-los-sistemas-de-abastecimiento"
OPERATOR_MEMBERS["CH Cantábrico PES 2026 - CADASA Zona Central de Asturias"] = (
    set("""33020 33042 33035 33025 33014 33006 33032 33060 33030 33039 33040 33069 33076 33067 33015""".split()),
    ("Surface water", 2026,
     "CH Cantábrico, Plan Especial de Sequía 2026, anexo IV, ficha 'CADASA Zona Central de Asturias': 'El agua es almacenada "
     "en los embalses de Tanes y Rioseco … En la margen derecha del río Nalón … se ubica la estación de tratamiento de agua "
     "potable (ETAP) de Rioseco', with the río Narcea (Canal del Narcea, ETAP de Ablaneda) as support 'en situaciones "
     "excepcionales'; its resource table assigns 99,97 hm³ to 'Embalse de Tanes/Rioseco' and 82,43 hm³ of demand, with no "
     "groundwater source. The 'Municipio / Núcleos atendidos' list names this municipality, so the water that reaches it is "
     "the consortium's. Utility-level: the SINAC networks also carry springs and wells, which the ficha does not list as "
     "resources of the system",
     CHC_OCCIDENTAL))

# Municipalities of the same CADASA system whose SINAC page carries no intake row at all.
for _ine in "33042 33006 33032 33060 33069 33067 33015".split():
    SYSTEM_NO_INTAKES[_ine] = (
        "Surface water", 2026,
        "CH Cantábrico, Plan Especial de Sequía 2026, anexo IV, ficha 'CADASA Zona Central de Asturias': 'El agua es "
        "almacenada en los embalses de Tanes y Rioseco … se ubica la estación de tratamiento de agua potable (ETAP) de "
        "Rioseco', with no groundwater source in its resource table, and its 'Municipio / Núcleos atendidos' list names this "
        "municipality. The municipality's SINAC page carries no intake row, so the system's own statement is the evidence "
        "(utility-level)",
        CHC_OCCIDENTAL)

OPERATOR_MEMBERS["CH Cantábrico PES 2026 - Plan Hidráulico Asón"] = (
    set("39079 39002".split()),
    ("Surface water", 2026,
     "CH Cantábrico, Plan Especial de Sequía 2026, anexo IV, ficha 'Plan Asón': 'El Plan Hidráulico Asón constituye la "
     "principal fuente de abastecimiento de la zona costera oriental de Cantabria … Se capta el agua del río Asón en la "
     "captación situada junto al Barrio Tabernilla (Ampuero)' — 'un único origen de recursos … Por lo que no existe una "
     "alternativa razonable a esta toma'. Its 'Municipio / Núcleos atendidos' list names this municipality (the rest of the "
     "list is already typed from SINAC's own single-kind networks). Utility-level: the SINAC networks also carry springs",
     CHC_OCCIDENTAL))
OPERATOR_MEMBERS["CH Cantábrico PES 2026 - Plan Castro-Urdiales"] = (
    set(["39020"]),
    ("Surface water", 2026,
     "CH Cantábrico, Plan Especial de Sequía 2026, anexo IV, ficha 'Plan Castro-Urdiales': 'sirve de principal sistema de "
     "suministro de agua para el abastecimiento del municipio de Castro Urdiales, suponiendo hasta el 76 % del agua consumida "
     "en el municipio y abasteciendo a más del 83 % de la población. El Plan Castro aprovecha dos captaciones sobre los ríos "
     "Mioño y Sámano, así como dos sondeos, Castaños y Portugal', and the wells 'solo se ponen en funcionamiento cuando "
     "existe escasez tanto en Mioño como en Sámano'",
     CHC_OCCIDENTAL))
OPERATOR_MEMBERS["CH Cantábrico PES 2026 - Plan Pas"] = (
    set("39052 39044".split()),
    ("Surface water", 2026,
     "CH Cantábrico, Plan Especial de Sequía 2026, anexo IV, ficha 'Plan Pas': 'abastece parcialmente a los municipios de "
     "Polanco, Puente Viesgo y Castañeda, y totalmente a los de Piélagos y Miengo' ('excepto en verano, en que Miengo pone en "
     "marcha una captación municipal'); 'El agua se deriva del río Pas … El Plan Pas dispone de un único origen de recursos "
     "para atender su demanda … Adicionalmente, en situaciones de alta demanda, cuenta con un sondeo (Mortera)' — the well is "
     "only for the peak. Polanco, Puente Viesgo and Castañeda are left out as partial",
     CHC_OCCIDENTAL))
OPERATOR_MEMBERS["CH Cantábrico PES 2026 - Plan Santillana"] = (
    set("39085 39076".split()),
    ("Surface water", 2026,
     "CH Cantábrico, Plan Especial de Sequía 2026, anexo IV, ficha 'Plan Santillana': 'abastece en alta a los municipios de "
     "Suances, Santillana del Mar y las localidades de Puente San Miguel, Villapresente y Helgueras en el municipio de "
     "Reocín. El agua se capta del río Saja en Villapresente', and 'dispone de un único origen de recursos para atender su "
     "demanda'. Reocín is left out because the plan serves only three of its localities",
     CHC_OCCIDENTAL))
OPERATOR_MEMBERS["CH Cantábrico PES 2026 - sistema Torrelavega"] = (
    set("39087 39018 39054".split()),
    ("Surface water", 2026,
     "CH Cantábrico, Plan Especial de Sequía 2026, anexo IV, ficha 'Torrelavega': 'suministra agua a éste municipio y además "
     "en alta a los de Los Corrales de Buelna, Cartes y Polanco. La captación del agua se realiza fundamentalmente en el azud "
     "de Corrales de Buelna, ubicado sobre el río Besaya', with the Somahoz and río Cieza intakes on the same river and the "
     "Autovía del Agua only as an exceptional complement — all surface",
     CHC_OCCIDENTAL))


# Eighth pass (2026-12-11): the Ebro basin's drought plan (PES 2026, anexo VI) has a ficha per supply system over 20,000
# inhabitants: the intakes with their kind ('Superficial fluyente', 'Superficial regulado', 'Subterránea') and the
# 'Municipio / Núcleos atendidos' list. Applied on the CHD/CHT reading: the system's ordinary resources decide, and a
# municipality whose own ficha gives a different mix (Tortosa, Miranda de Ebro) is left out.
CHE_PES = ("https://chebro.es/documents/20121/2141528/Anexo6_Fichas_Abast_20000_v09.pdf/"
           "536485f2-f0b9-efdf-6a1b-3f8b153abb71")
OPERATOR_MEMBERS["CHE PES 2026 - Consorcio de Aguas de Tarragona"] = (
    set("""43003 43004 43005 43009 43010 43011 43012 43013 43014 43016 43020 43024 43029 43031 43037 43903 43038
        43042 43043 43047 43050 43051 43901 43054 43066 43074 43081 43086 43088 43092 43095 43100 43103 43104 43108
        43109 43111 43119 43123 43129 43131 43134 43144 43905 43136 43902 43137 43140 43142 43145 43147 43153 43160
        43161 43162 43166 43171 43178 43904 43906""".split()),
    ("Surface water", 2024,
     "CH Ebro, Plan Especial de Sequía, anexo VI, ficha 'Consorcio de Aguas de Tarragona / Campo de Tarragona (incluye "
     "Amposta)': 'El CAT dispone actualmente de 58 municipios y 28 grandes industrias consorciadas que son abastecidas de este "
     "sistema, abasteciendo una totalidad de 800.000 personas … A través del CAT se gestiona y administra la concesión del "
     "llamado \"mini-trasvase\" del Ebro hacia los municipios e industrias de la provincia de Tarragona', and its resource "
     "table has only two intakes, 'Canal derecho del Bajo Ebro' and 'Canal izquierdo del Bajo Ebro', 72,1 hm³, "
     "'Superficial fluyente'. Its 'Municipio / Núcleos atendidos' list names this municipality. Utility-level: the wells "
     "SINAC also lists for it are its own municipal resources, which no source quantifies; Tortosa is left out because its "
     "own ficha in the same annex describes a groundwater system and SINAC already types it",
     CHE_PES))
OPERATOR_MEMBERS["CHE PES 2026 - Ayuntamiento de Huesca"] = (
    set("22125 22156".split()),
    ("Surface water", 2024,
     "CH Ebro, Plan Especial de Sequía, anexo VI, ficha 'Ayuntamiento de Huesca': 'El abastecimiento de Huesca tiene su toma "
     "principal en el embalse de Vadiello en el río Guatizalema. Tiene otras tomas alternativas o complementarias de varios "
     "manantiales, en particular para las pedanías … Por otro lado tiene una toma alternativa en el embalse de Valdabra-Cana "
     "del Cinca'; its resource table is all 'Superficial fluyente'. Applied to Huesca and Monflorite-Lascasas, the two "
     "municipalities of its list that SINAC leaves unresolved (Loporzano, Quicena and Tierz are already typed Surface water)",
     CHE_PES))
OPERATOR_MEMBERS["CHE PES 2026 - Sistema supramunicipal del bajo Iregua"] = (
    set("26099 26105 26124 26168".split()),
    ("Surface water", 2024,
     "CH Ebro, Plan Especial de Sequía, anexo VI, ficha 'Sistema supramunicipal del bajo Iregua': 'Murillo de Río Leza, "
     "Navarrete, Ribafrecha, Villamediana de Iregua', with a single 'Superficial fluyente' intake (4,1 hm³ for 32.659 "
     "inhabitants) — the río Iregua, whose system the ficha describes. Utility-level",
     CHE_PES))
OPERATOR_MEMBERS["CHE PES 2026 - Junta Municipal de Aguas de Tudela"] = (
    set("31062 31070 31106 31108 31232".split()),
    ("Surface water", 2024,
     "CH Ebro, Plan Especial de Sequía, anexo VI, ficha 'Junta Municipal de Aguas de Tudela': 'Cabanillas; Castejón; "
     "Fontellas; Fustiñana; Tudela', supplied from a single 'Superficial fluyente' intake (5 hm³ for 44.531 inhabitants). "
     "Utility-level",
     CHE_PES))
OPERATOR_MEMBERS["CHE PES 2026 - Mancomunidad del Guadalope-Mezquín"] = (
    set(["44038"]),
    ("Surface water", 2024,
     "CH Ebro, Plan Especial de Sequía, anexo VI, ficha 'Mancomunidad del Guadalope-Mezquín / Alcañiz y entorno': 'se "
     "suministra desde el embalse de Calanda, agua potable de calidad a los municipios de la Comarca del Bajo Aragón', with a "
     "single intake, 'Embalse de Calanda', 2,8 hm³, 'Superficial regulado'. Belmonte de San José is the only municipality of "
     "its list that SINAC leaves unresolved",
     CHE_PES))


# Eighth pass (2026-12-11): Acosol, the Mancomunidad de Municipios de la Costa del Sol Occidental's public bulk supplier.
# The Junta de Andalucía's own note on the costa's supply says where the water comes from, and Acosol's own figures for the
# last hydrological years put the reservoir above half of the water it delivers (the desalination plant and the Fuengirola
# and Guadalmansa wells cover the rest).
ACOSOL = "https://www.juntadeandalucia.es/organismos/consejo/sesion/detalle/248178.html"
OPERATOR_MEMBERS["ACOSOL"] = (
    set("29023 29025 29041 29051 29054 29068 29069 29070 29901".split()),
    ("Surface water", 2024,
     "Acosol (Mancomunidad de Municipios de la Costa del Sol Occidental), the bulk supplier of these municipalities: the "
     "Junta de Andalucía's note on its supply states that 'El abastecimiento de agua para consumo doméstico de la Mancomunidad "
     "de Municipios de la Costa del Sol Occidental se realiza, fundamentalmente, desde el Embalse de la Concepción' "
     "(" + ACOSOL + "), and Acosol's ETAP 'abastece con agua procedente del embalse de La Concepción a los municipios de la "
     "Costa del Sol Occidental' (https://www.acosol.es/servicio/servicio-abastecimiento-alta/). Its published shares for the "
     "last hydrological years put the reservoir at 37,4 hm³ of the water delivered (desalination 20,26%, Fuengirola wells "
     "9,38%, Guadalmansa wells 1,63%), i.e. about two thirds surface even in a drought year, and the Costa del Sol's own "
     "balance gives 'around 60% … from La Concepción reservoir' "
     "(https://www.surinenglish.com/malaga/reclaimed-water-not-only-for-golf-courses-20250807072412-nt.html). Utility-level: "
     "Istán and Ojén are already typed from their own springs, and the municipal wells SINAC lists for the others are not "
     "quantified",
     ACOSOL))

# Eighth pass (2026-12-11): EMMASA, Santa Cruz de Tenerife's mixed company, states the share of the desalination plant in
# the water it puts into the city's network.
OPERATOR_MEMBERS["EMMASA"] = (
    set(["38038"]),
    ("Desalinated seawater", 2026,
     "EMMASA (Empresa Mixta de Aguas de Santa Cruz de Tenerife), 'Ciclo integral del agua': 'EMMASA se abastece de recursos "
     "propios (desaladora, galerías y pozos), y de suministradores privados … 30% por adquisición a suministradores privados "
     "de agua (pozos y galerías …). 70% procede de recursos propios … De manera más concreta, aproximadamente el 62% proviene "
     "de la Estación Desaladora de Agua de Mar (EDAM)'. The city's own note repeats it: 'la planta produce aproximadamente el "
     "62% del agua que consume la ciudad, generando cerca de 33.000 metros cúbicos diarios. El resto procede tanto de pozos y "
     "galerías propias como privadas de la isla' "
     "(https://www.santacruzdetenerife.es/web/noticias-y-agenda/noticias/detalle-noticia/una-red-de-38-depositos-en-santa-"
     "cruz-almacena-mas-de-200000-m3-de-agua-potable). The 'Costera/Mar/Puerto' intakes SINAC lists are that plant",
     "https://emmasa.es/sobre-nosotros/que-hacemos/ciclo-integral-del-agua"))

# Girona: CATSA, the municipal company of Girona, Salt and Sarrià de Ter, takes its water from the Ter at Pasteral II; the
# Sitjar wells are the emergency supply drilled for droughts.
OPERATOR_MAJORITY["AIGUA DEL TER"] = (
    "Surface water", 2026,
    "CATSA (Cicle de l'Aigua del Ter, SA), 'Descripció General' of its treatment plant: 'L'ETAP rep l'aigua a tractar a "
    "través de dues canonades … que provenen de la captació del Pasteral II', and 'L'ETAP subministra aigua potable a les "
    "xarxes de les ciutats de Girona, Salt i Sarrià de Ter'. Its drought page describes the only other intake as an emergency "
    "supply: three wells at Vallvera-Sitjar 'com a mesura de proveïment alternatiu d'emergència … en cas que les condicions "
    "perllongades de sequera no permetin fer-ho en part o totalment a partir de l'aigua del Sistema Sau-Susqueda-Pasteral I i "
    "Pasteral II' (https://www.catsa.cat/cat/gestio-sequera.html)",
    "https://www.catsa.cat/cat/etap-descripcio.html")

# Santiago de Compostela: Viaqua runs the Tambre plant, which the concello and the Xunta call the city's main source.
OPERATOR_MEMBERS["VIAQUA - Santiago de Compostela"] = (    set(["15078"]),
    ("Surface water", 2026,
     "Santiago de Compostela's supply comes from the río Tambre: the concello's own notice on the river's level speaks of "
     "'el nivel del río Tambre en la cuenca de la ETAP en Santiago, principal fuente de abastecimiento de la ciudad' "
     "(https://www.ondacero.es/emisoras/galicia/santiago/concello-santiago-anima-ciudadanos-consumir-agua-forma-"
     "responsable_20250808689613298180495aa513eb5c.html), and the Xunta refers to 'la estación de tratamiento de agua "
     "potable (ETAP) que da servicio a Santiago de Compostela', fed from the Tambre at the point where a spill once forced "
     "the supply to be cut (https://www.xunta.gal/es/notas-de-prensa/-/nova/028479/xunta-traslada-los-ayuntamientos-oroso-"
     "tordoia-trazo-santiago-los-buenos-datos). Viaqua (Veolia) runs the plant. The springs and wells SINAC also lists are "
     "the rural networks; utility-level",
     "https://www.viaqua.gal/-/restricciones-de-consumo-por-vertido-en-captacion-de-agua-del-rio-tambre"))

# Albacete: the city's whole supply is the Júcar water carried by the Tajo-Segura transfer to the Los Llanos plant, the
# wells being the alternative for droughts; the MITECO water-use report gives the volumes of the same unit.
OPERATOR_MAJORITY["AGUAS DE ALBACETE"] = (
    "Surface water", 2026,
    "Aguas de Albacete (the city's mixed company), 'Datos significativos': 'El agua suministrada a la ciudad de Albacete, a "
    "las pedanías de Santa Ana, Los Angujes, El Salobral, Tinajeros y Argamasón proviene del río Júcar a través del trasvase "
    "Tajo-Segura, pasando por la Estación de Tratamiento de Agua Potable (ETAP) de los Llanos. En cada una de las pedanías "
    "abastecidas desde la ETAP, existen sondeos como segunda fuente de suministro alternativa' "
    "(https://www.aguasdealbacete.com/datos-significativos). MITECO's 'Usos del agua en España 2022/23' gives the same split "
    "for the unit U5090 'Abastecimientos de Albacete y Chinchilla': 13,57 hm³ superficial (regulado) and 0,55 hm³ "
    "subterráneo (https://libreria.miteco.gob.es/media/miteco/files/book-attachment-312.pdf, anejo IX CH Júcar)",
    "https://www.aguasdealbacete.com/datos-significativos")


# Tenth pass (2026-12-11): operators that take (almost) all their water from the Mancomunidad de los Canales del
# Taibilla. The MCT's 2024 report splits its water as 'El 45,2% procedente de la desalación de agua del mar, el 34,6% del
# Trasvase Tajo-Segura y el 20,2% del río Taibilla' (54,8% rivers and transfers: surface water), as in the EMUASA rule.
MCT_2024 = "https://libreria.miteco.gob.es/media/miteco/files/book-attachment-347.pdf"
MCT_SPLIT = ("the MCT's 2024 report: 'El 45,2% procedente de la desalación de agua del mar, el 34,6% del Trasvase "
             "Tajo-Segura y el 20,2% del río Taibilla' (" + MCT_2024 + ")")
OPERATOR_MAJORITY["AGUAS DEL ARCO MEDITERRANEO"] = (
    "Surface water", 2024,
    "AGAMED (Torrevieja), Captación: 'El Término Municipal de Torrevieja no dispone de recursos hídricos propios' and 'En "
    "la actualidad, la Mancomunidad de los Canales del Taibilla suministra el 100% del agua aportada al abastecimiento'; "
    + MCT_SPLIT + ", so about 55% is river and transfer water (surface). Utility-level",
    "https://www.agamed.es/captacion")
OPERATOR_MAJORITY["AGUAS DE LORCA"] = (
    "Surface water", 2024,
    "Aguas de Lorca, Captación: 'Mancomunidad de los Canales del Taibilla (MCT): el 99% del abastecimiento proviene de las "
    "diferentes tomas de la MCT', the rest springs and boreholes in outlying pedanías; " + MCT_SPLIT + ", so 99% × 54,8% "
    "≈ 54% is river and transfer water (surface). Utility-level",
    "https://www.aguasdelorca.com/captacion")
OPERATOR_MAJORITY["HIDROGEA"] = (
    "Surface water", 2024,
    "Hidrogea (Veolia, Región de Murcia), Captación: 'el 95% del abastecimiento proviene de las diferentes tomas de la MCT "
    "como proveedor en alta' (Trasvase Tajo-Segura, Canales del Taibilla y Desaladoras); " + MCT_SPLIT + ", so at least "
    "95% × 54,8% ≈ 52% is river and transfer water (surface). Utility-level: the share is the company's, not each "
    "municipality's",
    "https://hidrogea.veolia.es/es/captacion")

# Gijón has its own ficha in the CH Cantábrico annex: its own springs and boreholes are allotted 14,62 hm³ in all
# (springs 10,22, boreholes 4,40) against a demand of 31,79 hm³, and the city 'necesita en todo momento la aportación de
# CADASA', whose water is from the Tanes and Rioseco reservoirs. So at least 54% of what Gijón distributes is CADASA's.
OPERATOR_MEMBERS["CH Cantábrico PES 2026 - Gijón"] = (
    set(["33024"]),
    ("Surface water", 2026,
     "CH Cantábrico, Plan Especial de Sequía 2026, anexo IV, ficha 'Gijón' (p. 12): 'La captación de agua al concejo de "
     "Gijón se efectúa desde varios sondeos sobre el acuífero Somió – Deva – Cabueñes, desde el manantial de Llantones, el "
     "manantial de Los Arrudos, el manantial Perancho y a través del Sistema de CADASA'; its resource table allots the "
     "springs 3,15 + 6,31 + 0,76 hm³ and the four boreholes 1,57 + 0,94 + 1,10 + 0,79 hm³ (14,62 hm³) against a demand "
     "('Demanda bruta') of 31,79 hm³, and 'con sus recursos propios, el municipio de Gijón no podría atender su demanda, "
     "por lo que necesita en todo momento la aportación de CADASA'. CADASA's own ficha: 'El agua es almacenada en los "
     "embalses de Tanes y Rioseco'. So at least 54% is reservoir water (surface). Utility-level, from allotted volumes",
     CHC_OCCIDENTAL))

# Eleventh pass (2026-12-11): the Deba valley in Gipuzkoa. Its two Consorcio de Aguas de Gipuzkoa systems have no ficha in
# the CH Cantábrico annex, but the Basque Water Agency's demand studies (URA, March 2004) state, per municipality and
# population entity, which system supplies it. Urkulu is a reservoir (surface water); Kilimon is springs and wells
# (groundwater); Eibar and Ermua take the Aixola reservoir's water and streams (surface). Bergara (Urkulu plus the Pol-Pol
# spring, no share), Mallabia and Leintz-Gatzaga (own intakes) are left out. Old (2004), so low confidence.
URA_URKULU = ("https://www.uragentzia.euskadi.eus/contenidos/documentacion/demandas_agua/es_demandas/adjuntos/"
              "ESTUDIO%20DE%20LA%20DEMANDA%20DE%20ABASTECIMIENTO_URKULU.pdf")
URA_AIXOLA = ("https://www.uragentzia.euskadi.eus/contenidos/documentacion/demandas_agua/es_demandas/adjuntos/"
              "ESTUDIO%20DE%20LA%20DEMANDA%20AIXOLA-KILIMON.pdf")
OPERATOR_MEMBERS["URA 2004 - sistema Urkulu"] = (
    set("20055 20013 20011 20033 20065 20034 20059".split()),
    ("Surface water", 2004,
     "URA (Agencia Vasca del Agua), Estudio de la demanda de abastecimiento del sistema de Urkulu (Alto Deba), marzo 2004: "
     "'En los municipios como son Antzuola, Aretxabaleta, Arrasate, Elgeta y Soraluze se abastecen en su totalidad del "
     "embalse de Urkulu' and 'en los municipios de Oñati y Eskoriatza, la entidad principal es abastecida desde el Sistema "
     "de Urkulu y sus entidades autónomas se suministran de sus correspondientes tomas' (its table puts Oñati's 9.067 and "
     "Eskoriatza's 3.490 inhabitants on 'Sistema Urkulu'). 'El sistema se compone por el embalse de Urkulu y la Estación de "
     "Tratamiento'. Utility-level and dated: the springs or wells SINAC also lists are the small autonomous entities' "
     "intakes or occasional ones",
     URA_URKULU))
OPERATOR_MEMBERS["URA 2004 - Eibar (Aixola)"] = (
    set(["20030"]),
    ("Surface water", 2004,
     "URA (Agencia Vasca del Agua), Estudio de la demanda de abastecimiento del sistema de Aixola-Kilimon (Bajo Deba), "
     "marzo 2004: 'el núcleo de Eibar además de abastecerse desde el embalse de Aixola también se suministran de sus "
     "correspondientes fuentes de abastecimiento (Regata Sagar-Erreka de Soraluce)'; both are surface water. The rest of "
     "Eibar's small entities have their own intakes. Utility-level and dated",
     URA_AIXOLA))
SYSTEM_NO_INTAKES["48034"] = (
    "Surface water", 2004,
    "URA (Agencia Vasca del Agua), Estudio de la demanda de abastecimiento del sistema de Aixola-Kilimon, marzo 2004: 'Ermua "
    "utiliza sus propias fuentes de agua, siendo su principal punto de suministro la toma de la regata Aixola situada aguas "
    "abajo del embalse de Aixola, en donde capta principalmente el caudal que libera el embalse hacia el río. En los momentos "
    "de fuerte estiaje se puede abastecer de la red del Duranguesado'. The municipality's SINAC page carries no intake row, "
    "so the study is the evidence (dated)",
    URA_AIXOLA)
for _ine in "20029 20901 20056 20032".split():
    SYSTEM_NO_INTAKES[_ine] = (
        "Groundwater", 2004,
        "URA (Agencia Vasca del Agua), Estudio de la demanda de abastecimiento del sistema de Aixola-Kilimon, marzo 2004: "
        "'Deba, Mendaro y Mutriku se abastecen en su totalidad de los manantiales y pozos subterráneos de Kilimon' and 'En "
        "el municipio de Elgoibar, la entidad principal se abastece del Sistema Kilimón, aunque algunas zonas se abastece de "
        "tomas autónomas' (Kilimon alone: 21.445 inhabitants, Kilimon with own intakes: 10.520, Elgoibar). The "
        "municipality's SINAC page carries no intake row, so the study is the evidence (dated)",
        URA_AIXOLA)

# Eleventh pass (2026-12-11): Catalonia's internal basins. The ACA drought plan (PES, consolidated April 2024) assigns every
# municipality to one of 18 operating units, and "cada usuari queda adscrit a aquella unitat d'explotació de la que
# procedeixen principalment els seus recursos hídrics" (§3.3; the municipality list is Annex 1). Six units are regulated by
# reservoirs: their supplies "depenen, primordialment, de les reserves embassades" (surface water); four are aquifer
# units whose supplies "depenen principalment d'aigües subterrànies provinents d'aqüífers importants" (groundwater). The
# rainfall-index units (minor aquifers or unregulated river intakes, no kind stated) and the Estany de Banyoles unit are
# not used. Like every member rule, it only settles a network whose intakes include that kind.
ACA_PES = ("https://aca.gencat.cat/web/.content/30_Plans_i_programes/30_Pla_sequera/documents-PES/"
           "PES-consolidat-abril-2024.pdf")
ACA_UNITS = {
    "Embassament de Darnius-Boadella": """17005 17030 17032 17047 17066 17074 17093 17151 17152 17182 17226 17230""",
    "Embassaments Ter-Llobregat": """08001 08003 08005 08006 08007 08009 08013 08015 08019 08020 08023 08025 08027 08029 08030 08032 08033 08035
08040 08041 08042 08043 08046 08051 08054 08056 08058 08065 08066 08068 08069 08072 08073 08074 08075 08076
08077 08086 08088 08089 08091 08094 08096 08101 08105 08106 08107 08108 08110 08114 08115 08118 08119 08120
08121 08123 08124 08125 08126 08135 08136 08145 08148 08153 08154 08155 08156 08157 08158 08159 08161 08162
08163 08164 08167 08169 08172 08174 08180 08181 08184 08187 08193 08194 08196 08197 08198 08200 08202 08203
08204 08205 08206 08208 08209 08211 08214 08217 08219 08221 08222 08227 08230 08231 08234 08235 08238 08240
08244 08245 08248 08249 08251 08252 08256 08259 08260 08261 08263 08264 08266 08267 08270 08273 08279 08281
08282 08284 08288 08289 08290 08294 08296 08300 08301 08304 08305 08306 08307 08902 08904 08905 17023 17027
17083 17095 17202""",
    "Embassaments del Llobregat": """08018 08038 08047 08053 08059 08061 08062 08078 08084 08098 08113 08130 08132 08140 08141 08147 08175 08178
08182 08192 08213 08218 08229 08262 08274 08308 25075 25146 25151 25167 25186 25207""",
    "Embassaments del Ter": """17013 17020 17033 17034 17044 17048 17079 17089 17090 17110 17117 17118 17124 17142 17144 17150 17155 17160
17169 17181 17186 17197 17215""",
    "Embassaments de Siurana": """43053 43127""",
    "Consorci d'Aigües de Tarragona": """43002 43003 43004 43005 43011 43012 43013 43016 43020 43024 43029 43037 43038 43042 43043 43047 43050 43051
43066 43074 43081 43086 43088 43092 43095 43100 43103 43104 43108 43109 43119 43123 43129 43131 43134 43137
43140 43142 43145 43147 43148 43153 43160 43161 43162 43163 43166 43171 43178 43905 43906 43907""",
    "Aqüífer Fluvià - Muga": """17001 17011 17042 17064 17077 17086 17100 17106 17120 17128 17129 17132 17158 17175 17176 17178 17198 17210
17214 17217 17223 17225""",
    "Aqüífer Carme Capellades": """08028 08044 08048 08102 08103 08104 08122 08143 08152 08165 08250 08257 08286 08292 08302""",
    "Aqüífer del Baix Ter": """17004 17018 17022 17025 17049 17050 17055 17057 17062 17067 17068 17070 17076 17081 17085 17097 17121 17126
17153 17166 17191 17195 17199 17203 17204 17205 17209 17211 17901 17902""",
    "Aqüífer Plioquaternari de Tarragona": """43010 43034 43080 43083 43089 43122 43144 43170""",
}
for _unit, _ids in ACA_UNITS.items():
    _surface = not _unit.startswith("Aqüífer")
    OPERATOR_MEMBERS["ACA PES 2024 - " + _unit] = (
        set(_ids.split()),
        ("Surface water" if _surface else "Groundwater", 2024,
         "ACA (Agència Catalana de l'Aigua), Pla especial d'actuació en situació d'alerta i eventual sequera (consolidated "
         "April 2024), Annex 1 assigns this municipality to the unit '" + _unit + "', and §3.3 states that 'cada usuari queda "
         "adscrit a aquella unitat d'explotació de la que procedeixen principalment els seus recursos hídrics'; " +
         ("the reservoir-regulated units are those 'on els abastaments depenen, primordialment, de les reserves "
          "embassades, sigui mitjançant una connexió directa o mitjançant la captació en un riu, aigües avall de la presa'"
          if _surface else
          "the aquifer units are those 'on els abastaments depenen principalment d'aigües subterrànies provinents "
          "d'aqüífers importants'") +
         ". Utility-level: a unit-wide statement, not a measurement for the municipality",
         ACA_PES))

# Ninth pass (2026-12-11): Badajoz, the province whose SINAC pages were missing from the cache (147 municipalities absent
# from places_es_communes.csv). The networks are typed from their intake rows as everywhere else; these are the systems
# whose own documents state the origin of the water they deliver to the municipality.
#
# Mancomunidad de Los Molinos / Consorcio Promedio: the CHG's public information notice for the Los Molinos scheme names
# the intake (presa de Los Molinos) and the municipalities it supplies, and the 2018 agreement with PROMEDIO states the
# current service: the Los Molinos reservoir supplies nine of them and the La Albuera del Castellar reservoir (in Zafra)
# supplies three more. Both are reservoirs (surface water); the municipal wells SINAC also lists are not quantified by any
# source, so this is a bulk supplier's statement (utility-level, low confidence).
LOS_MOLINOS = "https://www.boe.es/diario_boe/txt.php?id=BOE-B-2007-42050"
LOS_MOLINOS_2018 = ("https://www.retema.es/actualidad/promedio-gestionara-servicio-abastecimiento-alta-desde-embalses-"
                    "molinos-zafra")
OPERATOR_MEMBERS["MANCOMUNIDAD DE LOS MOLINOS (PROMEDIO)"] = (
    set("06054 06068 06069 06098 06104 06106 06108 06113 06122 06149 06081 06158".split()),
    ("Surface water", 2018,
     "Mancomunidad de Los Molinos / Consorcio Promedio: the CHG's notice for the scheme states that 'El abastecimiento a la "
     "nueva ETAP prevista, desde la presa de Los Molinos, se realizará ampliando la toma existente', and distributes the "
     "treated water to 'Hornachos, Hinojosa del Valle, Palomas, Puebla del Prior y Puebla de la Reina', 'Ribera del Fresno, "
     "Villafranca de Los barros', 'Los Santos de Maimona' and 'Zafra … Medina de las Torres, Puebla de Sancho Pérez', all "
     "from the Los Molinos reservoir (" + LOS_MOLINOS + "). The 2018 agreement with the Diputación de Badajoz's PROMEDIO "
     "confirms the service: 'el que gestiona el agua desde el embalse de Los Molinos … del cual se abastecen diariamente "
     "nueve municipios' (Fuente del Maestre, Hinojosa del Valle, Hornachos, Palomas, Puebla del Prior, Puebla de la Reina, "
     "Ribera del Fresno, Los Santos de Maimona, Villafranca de los Barros) and 'el agua del pantano de La Albuera del "
     "Castellar … aporta el suministro de agua a … Zafra, Puebla de Sancho Pérez y Medina de las Torres' (" +
     LOS_MOLINOS_2018 + "). Utility-level: the wells the SINAC networks also carry are municipal resources no source "
     "quantifies",
     LOS_MOLINOS_2018))

# Mancomunidad de Tentudía: the CHG's 2024 agreement states that the ETAP at the Tentudía dam is the main source and the
# municipal wells only a complement, and names the nine member municipalities plus Calzadilla de los Barros.
TENTUDIA = "https://www.boe.es/diario_boe/txt.php?id=BOE-A-2024-7789"
TENTUDIA_RULE = (
    "Surface water", 2024,
    "CHG, convenio with the Mancomunidad de Tentudía (BOE-A-2024-7789): 'La fuente principal de suministro de agua potable "
    "de esta población es la ETAP existente al pie de la presa de Tentudía, que recibe el agua del embalse creado por dicha "
    "presa … A dicha fuente de suministro se une, en algunas poblaciones, diversas captaciones subterráneas que suponen un "
    "complemento al agua distribuida de la ETAP'. The Mancomunidad 'engloba … Bienvenida, Bodonal de la Sierra, Cabeza la "
    "Vaca, Calera de León, Fuente de Cantos, Fuentes de León, Monesterio, Montemolín y Segura de León' and 'la población de "
    "Calzadilla de los Barros también se encuentra conectada a la red de la Mancomunidad, y se abastece desde la misma'. "
    "Utility-level: the wells SINAC lists for them are the complement the agreement describes",
    TENTUDIA)
OPERATOR_MEMBERS["MANCOMUNIDAD DE TENTUDÍA"] = (
    set("06020 06021 06024 06026 06027 06052 06055 06085 06086 06124".split()), TENTUDIA_RULE)
# Montemolín's SINAC page carries no intake row at all (the Mancomunidad delivers in bulk), so the statement is the evidence.
SYSTEM_NO_INTAKES["06086"] = (
    "Surface water", 2024,
    "CHG, convenio with the Mancomunidad de Tentudía (BOE-A-2024-7789): 'La fuente principal de suministro de agua potable "
    "de esta población es la ETAP existente al pie de la presa de Tentudía, que recibe el agua del embalse creado por dicha "
    "presa … diversas captaciones subterráneas … suponen un complemento', and its list of members names Montemolín. The "
    "municipality's SINAC page carries no intake row, so the system's own statement is the evidence (utility-level)",
    TENTUDIA)

# Consorcio de Vegas Altas y la Serena: the CHG's 2022 concession derives 'aguas superficiales' from the Zújar reservoir
# ('PROCEDENCIA DE LAS AGUAS: Superficiales Embalse de Zújar') for the urban supply of 60 municipalities, and lists the
# Badajoz ones. Villanueva de la Serena's own PGOM adds that its water 'proviene en su totalidad del Embalse del Zújar'.
ZUJAR = "https://www.boe.es/diario_boe/txt.php?id=BOE-B-2022-18447"
VILLANUEVA_PGOM = ("https://villanuevadelaserena.es/wp-content/uploads/2015/06/00-TOMO-01-INFORME-SOSTENIBILIDAD-"
                   "AMBIENTAL.pdf")
OPERATOR_MEMBERS["CONSORCIO DE VEGAS ALTAS Y LA SERENA"] = (
    set("06001 06061 06075 06079 06080 06091 06111 06120 06156".split()),
    ("Surface water", 2022,
     "Consorcio de Vegas Altas y la Serena: the CHG's concession (BOE-B-2022-18447) is for 'aguas superficiales a derivar del "
     "río Zújar, con destino a abastecimiento de núcleos urbanos … en distintos municipios de Badajoz y Cáceres', with "
     "'PROCEDENCIA DE LAS AGUAS: Superficiales Embalse de Zújar' and, among the municipalities it supplies, Acedera, "
     "Medellín, Navalvillar de Pela, Rena, Santa Amalia, Villar de Rena, Manchita and 'Mancomunidad de La Coronada: La Haba "
     "y Magacela'. Utility-level: the wells the SINAC networks also carry are municipal resources no source quantifies",
     ZUJAR))
OPERATOR_MEMBERS["CONSORCIO DE VEGAS ALTAS Y LA SERENA - Villanueva de la Serena"] = (
    set(["06153"]),
    ("Surface water", 2015,
     "Villanueva de la Serena's PGOM (Informe de Sostenibilidad Ambiental): 'el agua que abastece a la población de "
     "Villanueva de la Serena y Entidades Locales Menores, proviene en su totalidad del Embalse del Zújar, a través de una "
     "conducción de 1.200 mm … hasta la ETAP de Villanueva de la Serena'; the CHG's concession for the Consorcio de Vegas "
     "Altas y la Serena gives the same origin ('Superficiales Embalse de Zújar', " + ZUJAR + ")",
     VILLANUEVA_PGOM))

# Aqualia's per-municipality "Ciclo integral" pages (ninth pass): each page names the supply zone and its captures and, for
# these, states the origin in the operator's own words. The Mancomunidad de la Serena pages say the municipality's water
# comes from the Zújar reservoir; the Mancomunidad de Nogales pages say the Nogales reservoir. Utility-level.
_AQ9 = "Aqualia, 'Ciclo integral' page for the municipality (" + AQUALIA_PAGE
OPERATOR_SYSTEMS["FCC AQUALIA"] += [
    (set("06023 06029 06036 06047 06064 06078 06087 06109 06112 06146".split()),
     ("Surface water", 2026,
      _AQ9 + "castuera): 'El municipio de Castuera pertenece a la zona de abastecimiento de agua de la Mancomunidad de la "
      "Serena … El origen del agua distribuida al municipio de Castuera es el embalse del Zújar', with a single capture, "
      "'Captación embalse del Zújar' (SINAC 1760), owned by the Mancomunidad. Each of the other municipalities listed here "
      "has the same sentence with its own name on its own page (campillo-de-llerena, cabeza-del-buey, "
      "esparragosa-de-la-serena, higuera-de-la-serena, malpartida-de-la-serena, monterrubio-de-la-serena, "
      "quintana-de-la-serena, retamal-de-llerena, valle-de-la-serena)",
      AQUALIA_PAGE + "castuera")),
    (set(["06160"]),
     ("Surface water", 2026,
      _AQ9 + "zalamea-de-la-serena): 'El municipio de Zalamea de la Serena tiene una zona de abastecimiento propia, si bien la "
      "mayor parte del agua procede de la Mancomunidad de la Serena', which takes it from the Zújar reservoir; of the two "
      "captures, 'Captación Embalse del Zujar' (SINAC 1760) and a spring ('AQC-Sondeo Sierra Lora', SINAC 4619), the first is "
      "the Mancomunidad's, and 'la mayor parte' is a majority",
      AQUALIA_PAGE + "zalamea-de-la-serena")),
    (set(["06028"]),
     ("Surface water", 2026,
      _AQ9 + "campanario): 'El municipio de Campanario cuenta con dos zonas de abastecimiento: Mancomunidad de la Serena: "
      "Abastece, entre otros municipios, a Campanario. La Guarda: Abastece a la localidad de La Guarda … El origen del agua "
      "distribuida al municipio de Campanario es el embalse del Zújar'; the La Guarda zone's spring and well (SINAC 18059, "
      "18058) serve that pedanía, not the main town",
      AQUALIA_PAGE + "campanario")),
    (set("06040 06116 06126".split()),
     ("Surface water", 2026,
      _AQ9 + "corte-de-peleas): 'El municipio de Corte de Peleas pertenece a la zona de abastecimiento de la Mancomunidad de "
      "Nogales … El origen del agua distribuida al municipio de Corte de Peleas es el embalse de Nogales', with 'AQC-Presa de "
      "Nogales' (SINAC 1891) as its capture. The same sentence appears for Salvaleón (salvaleon) and Solana de los Barros "
      "(solana-de-los-barros)",
      AQUALIA_PAGE + "corte-de-peleas")),
    (set(["06131"]),
     ("Surface water", 2026,
      _AQ9 + "torre-de-miguel-sesmero): 'El municipio de Torre de Miguel Sesmero tiene una zona de abastecimiento propia, si "
      "bien la mayor parte del agua procede de la Mancomunidad de Nogales', whose capture is 'AQC-Presa de Nogales' (SINAC "
      "1891); the municipality's own 'AQC-Sondeo (del Potril)' is the smaller part, and 'la mayor parte' is a majority",
      AQUALIA_PAGE + "torre-de-miguel-sesmero")),
    (set(["06141"]),
     ("Surface water", 2026,
      _AQ9 + "valencia-del-ventoso): 'Actualmente, el abastecimiento principal de la población procede del embalse de la Presa "
      "Culebrera, desde el cual el agua es enviada a la Estación de Tratamiento de Agua Potable (ETAP) de Valencia del "
      "Ventoso'; the 'Sondeos Pensionistas y Bodega' are 'puestos en marcha durante la crisis por sequía vivida a finales del "
      "año 2019 … Están considerados de emergencia'",
      AQUALIA_PAGE + "valencia-del-ventoso")),
]

# Mancomunidad de Aguas y Servicios de la Comarca de Llerena: its own service page states that it manages the capture and
# delivery to the municipal deposits of water from the Presa de Arroyo Conejo, and its "Composición" page lists the 21 member
# municipalities. Surface water; the wells SINAC also lists are municipal resources no source quantifies (utility-level).
LLERENA = ("https://manllerena.com/servicios/servicio-de-captacion-tratamiento-y-suministro-de-agua-potable-en-alta-para-"
           "las-entidades-locales-mancomunadas")
OPERATOR_MEMBERS["MANCOMUNIDAD DE AGUAS Y SERVICIOS DE LLERENA"] = (
    set("""06003 06019 06034 06053 06059 06065 06073 06074 06076 06077 06105 06110 06134 06136 06139 06144
        06150""".split()),
    ("Surface water", 2022,
     "Mancomunidad de Aguas y Servicios de la Comarca de Llerena, 'Tratamiento y suministro de agua': 'Gestionamos la "
     "captación, conducción, impulsión, tratamiento y distribución de agua en alta … llevar a los depósitos municipales agua "
     "procedente de la Presa de Arroyo Conejo, que previamente se trata en la Estación de Tratamiento de Agua Potable situada "
     "en las inmediaciones de dicha Presa'; its 'Composición' page lists the 21 member municipalities it serves, including "
     "these. Llerena's own PGM repeats it: 'Actualmente el municipio de Llerena se abastece del embalse de Arroyo Conejo' "
     "(https://llerena.org/wp-content/uploads/2022/11/3.-MEMORIA-AMBIENTAL.pdf). Utility-level: the wells SINAC also lists "
     "are municipal resources, and the CHG's drought reports describe groundwater only as emergency supply "
     "(https://www.miteco.gob.es/content/dam/miteco/es/agua/temas/observatorio-nacional-de-la-sequia/2409-Anexo%204-"
     "Impactos.pdf)",
     LLERENA))

# Embalse de Valuengo (río Ardila): the municipality's own site states that the reservoir supplies drinking water to Jerez de
# los Caballeros, Fregenal de la Sierra and Higuera la Real, and its 2026 news confirms the ETAP and the capture in the dam.
VALUENGO = "https://jerezcaballeros.es/hidrografia"
OPERATOR_MEMBERS["EMBALSE DE VALUENGO"] = (
    set("06050 06067 06070".split()),
    ("Surface water", 2026,
     "Ayuntamiento de Jerez de los Caballeros, 'Hidrografía': 'el pantano de Valuengo … abastece de agua potable las "
     "poblaciones de Fregenal de la Sierra, Higuera la Real, Jerez de los Caballeros y sus poblados', on the río Ardila; the "
     "same council's 2026 news describes 'la planta potabilizadora ETAP, ubicada en Valuengo … la mejora de la captación de "
     "agua en el embalse de Valuengo mediante la realización de una nueva toma flotante' "
     "(https://jerezcaballeros.es/noticias/comienzan-las-obras-para-mejora-del-abastecimiento-del-agua-a-jerez-y-sus-"
     "pedanias). Utility-level: the wells SINAC also lists for them are not quantified",
     VALUENGO))

# Mancomunidad Integral de Servicios de Vegas Bajas (Lácara Sur): the CHG's 2025 public information notice for its surface
# water concession states that 100% of the supply of these six municipalities comes from the Canchales reservoir on the río
# Guadiana. Surface water, utility-level.
VEGAS_BAJAS = "https://www.boe.es/diario_boe/txt.php?id=BOE-B-2025-1717"
OPERATOR_MEMBERS["MANCOMUNIDAD INTEGRAL DE SERVICIOS DE VEGAS BAJAS"] = (
    set("06046 06058 06088 06103 06132 06901".split()),
    ("Surface water", 2025,
     "CHG, información pública de la concesión de aguas superficiales de la Mancomunidad Integral de Servicios de Vegas Bajas "
     "(BOE-B-2025-1717): 'La finalidad del aprovechamiento es el abastecimiento de las poblaciones que forman la Mancomunidad', "
     "with 'Unidad de demanda … Primer origen y utilización' giving 'E. Canchales 100' for Esparragalejo, La Garrovilla, "
     "Montijo, Puebla de la Calzada, Torremayor and Valdelacalzada, and 'Las aguas serán captadas del río Guadiana por el "
     "embalse de Canchales'. Utility-level: the wells SINAC also lists are municipal resources no source quantifies; ACUAES "
     "describes the same Mancomunidad (Lácara Sur) and its connection to the Villar del Rey system as an alternative "
     "(https://www.acuaes.com/actuacion/conexion-lacara-sur-mancomunidad-de-montijo-y-otras-conexiones-al-anillo-exterior)",
     VEGAS_BAJAS))

# CH Guadiana, Plan Especial de Sequía 2026, anexo IV "Relación de demandas de agua de la demarcación": one row per
# municipality with the origin of its whole urban demand and the volume of that demand. The origin names a reservoir
# ("E. …"), a river, a canal or the Tajo-Segura transfer ("ATS") for surface water, or a groundwater body or a "Sondeo
# (fuera de masa)" for groundwater. A row that mixes the two kinds, or a name that is neither (a town the plan reaches from
# a unit whose resource it does not name), is not used. The rows were read from the table; the SINAC intake counts of these
# municipalities mix a reservoir with the villages' own wells and cannot decide, and the plan's demand table is the
# per-municipality statement of origin.
GDN_PES = "https://www.chguadiana.es/sites/default/files/2026-06/PES_2026_MemoriayAnexos.pdf"
GDN_GROUND = {"Aluvial del Jabalón", "Aroche - Jabugo", "Bullaque", "Campo de Calatrava", "Campo de Montiel",
              "La Obispalía", "Los Pedroches", "Mancha Occidental I", "Mancha Occidental II", "Rus-Valdelobos",
              "Sierra de Altomira", "Vegas Altas", "Vegas Bajas", "Zafra - Olivenza",
              "Sondeo (Fuera de masa)", "Sondeo (fuera de masa)"}
# Key -> (hm³/yr of urban demand, demand unit as printed, municipality as printed, origin as printed).
GDN_ANEXO4 = {
    "02019": (0.304, "El Bonillo y municipios de su entorno", "Bonillo (El)", "Campo de Montiel"),
    "02081": (2.758, "Agrupación de Villarrobledo y Minaya", "Villarrobledo", "ATS"),
    "06002": (0.597, "Mancomunidad de Aguas Embalse de Jaime Ozores y Feria", "Aceuchal", "E. Jaime Ozores/E. Nogales"),
    "06030": (0.020, "Mancomunidad de Servicios Siberia I", "Capilla", "E. La Serena"),
    "06031": (0.059, "Mancomunidad del Lácara Norte", "Carmonita", "E. Horno Tejero"),
    "06033": (0.158, "Casas de Don Pedro", "Casas de Don Pedro", "E. Gargáligas"),
    "06038": (0.100, "Mancomunidad del Lácara Norte", "Cordobilla de Lácara", "E. Horno Tejero"),
    "06039": (0.237, "Conducción de Abastecimiento de Margen Izquierda (CAMI)", "Coronada (La)", "E. Zújar"),
    "06045": (0.060, "Mancomunidad de Nogales", "Entrín Bajo", "E. Nogales"),
    "06048": (0.101, "Mancomunidad de Servicios Siberia I", "Esparragosa de Lares", "E. La Serena"),
    "06049": (0.125, "Mancomunidad de Aguas Embalse de Jaime Ozores y Feria", "Feria", "E. Jaime Ozores"),
    "06066": (0.214, "Mancomunidad de Aguas del Alcarrache", "Higuera de Vargas", "E. El Aguijón"),
    "06089": (0.078, "Mancomunidad de Nogales", "Morera (La)", "E. Nogales"),
    "06090": (0.102, "Mancomunidad del Lácara Norte", "Nava de Santiago (La)", "E. Horno Tejero"),
    "06092": (0.071, "Mancomunidad de Nogales", "Nogales", "E. Nogales"),
    "06093": (0.563, "Mancomunidad de Aguas del Alcarrache", "Oliva de la Frontera", "E. El Aguijón"),
    "06096": (0.025, "Orellana de La Sierra", "Orellana de la Sierra", "Vegas Altas"),
    "06099": (0.147, "Mancomunidad de Nogales", "Parra (La)", "E. Nogales"),
    "06107": (0.201, "Mancomunidad del Lácara Norte", "Puebla de Obando", "E. Horno Tejero"),
    "06114": (0.015, "Mancomunidad de Servicios Siberia I", "Risco", "E. La Serena"),
    "06115": (0.160, "Mancomunidad del Lácara Norte", "Roca de la Sierra (La)", "E. Horno Tejero"),
    "06117": (0.180, "Mancomunidad de Nogales", "Salvatierra de los Barros", "E. Nogales"),
    "06118": (0.018, "Mancomunidad de Servicios Siberia I", "Sancti-Spíritus", "E. La Serena"),
    "06121": (0.451, "Mancomunidad de Nogales", "Santa Marta", "E. Nogales"),
    "06125": (0.208, "Mancomunidad de Servicios Siberia I", "Siruela", "E. La Serena"),
    "06127": (0.374, "Mancomunidad de Servicios Siberia I", "Talarrubias", "E. La Serena"),
    "06129": (0.073, "Mancomunidad de Aguas del Alcarrache", "Táliga", "E. El Aguijón"),
    "06133": (0.246, "Mancomunidad de aguas del pantano de Alange", "Torremejía", "E. Alange"),
    "06140": (0.081, "Mancomunidad de Aguas del Alcarrache", "Valencia del Mombuey", "E. El Aguijón"),
    "06154": (0.372, "Mancomunidad de Aguas del Alcarrache", "Villanueva del Fresno", "E. El Aguijón"),
    "06159": (0.307, "Mancomunidad de Aguas del Alcarrache", "Zahínos", "E. El Aguijón"),
    "06161": (0.034, "Mancomunidad de Servicios Siberia I", "Zarza-Capilla", "E. La Serena"),
    "10002": (0.045, "Conducción de Abastecimiento de Margen Izquierda (CAMI)", "Abertura", "E. Zújar"),
    "10009": (0.032, "Conducción de Abastecimiento de Margen Izquierda (CAMI)", "Alcollarín", "E. Zújar"),
    "10017": (0.091, "Alía", "Alía", "E. Alía/E. Cijara/Río Guadarranque"),
    "10020": (0.198, "Conducción de Abastecimiento de Margen Izquierda (CAMI)", "Almoharín", "E. Zújar"),
    "10043": (0.091, "Conducción de Abastecimiento de Margen Izquierda (CAMI)", "Campo Lugar", "E. Zújar"),
    "10073": (0.096, "Conducción de Abastecimiento de Margen Izquierda (CAMI)", "Escurial", "E. Zújar"),
    "10087": (0.204, "Guadalupe", "Guadalupe", "Río Guadalupejo/E. Guadalupe"),
    "10109": (0.218, "Cañamero, Logrosán y Zorita", "Logrosán", "E. Cancho del Fresno"),
    "10112": (0.192, "Conducción de Abastecimiento de Margen Izquierda (CAMI)", "Madrigalejo", "E. Zújar"),
    "10153": (0.035, "Conducción de Abastecimiento de Margen Izquierda (CAMI)", "Puerto de Santa Cruz", "E. Zújar"),
    "10158": (0.040, "Mancomunidad de aguas del Tamuja + Valdemorales", "Robledillo de Trujillo", "E. Orellana (canal)"),
    "10201": (0.022, "Mancomunidad de aguas del Tamuja + Valdemorales", "Valdemorales", "E. Orellana (canal)"),
    "10209": (0.029, "Conducción de Abastecimiento de Margen Izquierda (CAMI)", "Villamesías", "E. Zújar"),
    "10219": (0.150, "Cañamero, Logrosán y Zorita", "Zorita", "E. Cancho del Fresno"),
    "13003": (0.053, "Alamillo", "Alamillo", "Río Alcudia"),
    "13013": (0.974, "Consorcio Campo de Calatrava", "Almagro", "E. Vega del Jabalón"),
    "13014": (0.066, "Sistema de abastecimiento de La Cabezuela", "Almedina", "E. La Cabezuela"),
    "13021": (0.049, "Mancomunidad de Valdehornos", "Arroba de los Montes", "E. Torre de Abrahám"),
    "13025": (0.035, "Cabezarados", "Cabezarados", "Campo de Calatrava"),
    "13030": (0.015, "Consorcio Campo de Calatrava", "Caracuel de Calatrava", "E. Vega del Jabalón"),
    "13033": (0.208, "Sistema de abastecimiento de La Cabezuela", "Castellar de Santiago", "E. La Cabezuela"),
    "13035": (0.123, "Consorcio Campo de Calatrava", "Corral de Calatrava", "E. Vega del Jabalón"),
    "13038": (0.199, "Almadén y Comarca", "Chillón", "Sondeo (fuera de masa)"),
    "13040": (0.110, "Malagón y municipios de su entorno", "Fernán Caballero", "E. Gasset/E. Torre de Abrahám"),
    "13041": (0.030, "Mancomunidad de Valdehornos", "Fontanarejo", "Río Valdehornos/E. Torre de Abraham"),
    "13046": (0.079, "Guadalmez", "Guadalmez", "Río Guadalmez"),
    "13058": (0.577, "Consorcio Campo de Calatrava", "Moral de Calatrava", "E. Vega del Jabalón"),
    "13059": (0.025, "Mancomunidad de Valdehornos", "Navalpino", "E. Torre de Abrahám/Río Valdehornos"),
    "13065": (0.387, "Piedrabuena y municipios de su entorno", "Porzuna", "E. Torre de Abrahám"),
    "13069": (0.089, "Sistema de abastecimiento de La Cabezuela", "Puebla del Príncipe", "E. La Cabezuela"),
    "13076": (0.067, "Sistema de abastecimiento de La Cabezuela", "Santa Cruz de los Cáñamos", "E. La Cabezuela"),
    "13078": (1.329, "Socuellamos y El Provencio", "Socuéllamos", "ATS"),
    "13085": (0.296, "Sistema de abastecimiento de La Cabezuela", "Torrenueva", "E. La Cabezuela"),
    "14011": (0.072, "Blázquez (Los)", "Blázquez (Los)", "Los Pedroches"),
    "14054": (1.884, "Cordoba Norte", "Pozoblanco", "E. La Colada/E. Sierra Boyera"),
    "16026": (0.012, "San Clemente y municipios de su entorno", "Atalaya del Cañavate", "ATS"),
    "16033": (0.208, "Las Pedroñeras y municipios de su entorno", "Belmonte", "ATS"),
    "16047": (0.026, "San Clemente y municipios de su entorno", "Cañada Juncosa", "ATS"),
    "16049": (0.016, "San Clemente y municipios de su entorno", "Cañavate (El)", "ATS"),
    "16072": (0.015, "San Clemente y municipios de su entorno", "Castillo de Garcimuñoz", "ATS"),
    "16100": (0.084, "Las Pedroñeras y municipios de su entorno", "Hinojosos (Los)", "ATS"),
    "16101": (0.015, "Las Pedroñeras y municipios de su entorno", "Hito (El)", "ATS"),
    "16124": (0.256, "Las Pedroñeras y municipios de su entorno", "Mesas (Las)", "ATS"),
    "16130": (0.070, "Montalbo y Palomares del Campo", "Montalbo", "ATS"),
    "16133": (0.656, "Pedro Muñoz y municipios de su entorno", "Mota del Cuervo", "ATS"),
    "16148": (0.066, "Montalbo y Palomares del Campo", "Palomares del Campo", "ATS"),
    "16153": (0.123, "Las Pedroñeras y municipios de su entorno", "Pedernoso (El)", "ATS"),
    "16154": (0.727, "Las Pedroñeras y municipios de su entorno", "Pedroñeras (Las)", "ATS"),
    "16171": (0.267, "Socuellamos y El Provencio", "Provencio (El)", "ATS"),
    "16190": (0.765, "San Clemente y municipios de su entorno", "San Clemente", "ATS"),
    "16211": (0.037, "Campos de Paraíso y municipios de su entorno", "Torrejoncillo del Rey", "ATS"),
    "16213": (0.004, "San Clemente y municipios de su entorno", "Torrubia del Castillo", "ATS"),
    "16269": (0.049, "Las Pedroñeras y municipios de su entorno", "Villares del Saz", "ATS"),
    "16277": (0.013, "Las Pedroñeras y municipios de su entorno", "Zafra de Záncara", "ATS"),
    "21902": (0.139, "Mancomunidad de Aguas Costa de Huelva - ETAP Andévalo", "Zarza-Perrunal, La", "E. Andévalo"),
    "45075": (0.015, "Hontanar", "Hontanar", "Sondeo (Fuera de masa)"),
    # Twenty-second pass: three rows of the same table whose origin names one kind only and whose municipality was still
    # blank (they had been left out with the mixed rows of their systems in the twenty-first pass).
    "06051": (0.202, "Fuenlabrada de los Montes y Garbayuela", "Fuenlabrada de los Montes",
              "Río Guadalemar (E. Fuenlabrada de los Montes)"),
    "13016": (0.085, "Almuradiel", "Almuradiel", "E. Santa María (CHGuadalquivir)/E. Fresneda (CHGuadalquivir)"),
    "10048": (0.010, "Mancomunidad de Cornalbo", "Carrascalejo (El)", "E. Alange"),
}


def gdn_kind(origin):
    """Kind of the resource an anexo IV row names, or None when the row mixes both kinds or names neither."""
    wells = "sondeo" in origin.lower() or "pozo" in origin.lower() or origin in GDN_GROUND
    surface = (origin.startswith("E.") or origin.startswith("Río ") or origin == "ATS"
               or "canal" in origin.lower())
    if wells and surface:
        return None
    return "Groundwater" if wells else "Surface water" if surface else None


# Municipalities where the supply system's own ficha gives the share of the resources by volume (Miño-Sil PES 2026,
# anexo VIII), which is stronger than the SINAC intake counts: the ficha's volumes decide even where most SINAC networks list
# only springs (the rural networks), because the statement is for the system that supplies the municipality.
MIS = "https://www.chminosil.es/sites/default/files/images/planificacion/rpes/08_ANEXO_08.pdf"
MUNICIPAL_STATEMENT = {
    "36042": ("Surface water", 2026,
              "CH Miño-Sil, Plan Especial de Sequía 2026, anexo VIII, ficha 'Ponteareas': 'La mayor parte de los recursos "
              "son de origen superficial. La red cuenta con dos captaciones en el río Tea cuyas aguas son tratadas en la "
              "ETAP de Ponteareas'; its resource table assigns 3,848 hm³ to 'Superficiales fluyentes' and 0,745 hm³ to "
              "'Subterráneos' of a total of 4,593 hm³, i.e. 83,8% surface",
              MIS),
    "36039": ("Surface water", 2026,
              "CH Miño-Sil, Plan Especial de Sequía 2026, anexo VIII, ficha 'Consorcio de Louro': 'Se abastece en su mayor "
              "parte desde el embalse de Eiras', from which 'se abastecen Mos (en parte), O Porriño y … Salceda de Caselas'; "
              "the resource table assigns 0,7 hm³ to 'Superficiales fluyentes' plus 3,314 hm³ of transfer from the Eiras "
              "reservoir and 0,69 hm³ to 'Subterráneos' of a total of 4,704 hm³, i.e. 85,3% surface",
              MIS),
    "36055": ("Surface water", 2026,
              "CH Miño-Sil, Plan Especial de Sequía 2026, anexo VIII, ficha 'Consorcio de Louro': 'El ayuntamiento de Tui se "
              "abastece captando agua del Río Miño, a través de una estación de bombeo'; the consorcio's resources are "
              "85,3% surface (see the ficha)",
              MIS),
    "36033": ("Surface water", 2026,
              "CH Miño-Sil, Plan Especial de Sequía 2026, anexo VIII, ficha 'Consorcio de Louro': 'Se abastece en su mayor "
              "parte desde el embalse de Eiras … a la ETAP de Os Valos (Mos), desde la que se abastecen Mos (en parte), O "
              "Porriño y … Salceda de Caselas'; the consorcio's resources are 85,3% surface (see the ficha)",
              MIS),
    "36049": ("Surface water", 2026,
              "CH Miño-Sil, Plan Especial de Sequía 2026, anexo VIII, ficha 'Consorcio de Louro': the Eiras reservoir water "
              "reaches 'Salceda de Caselas' through the ETAP de Os Valos; the consorcio's resources are 85,3% surface "
              "(0,7 hm³ superficial + 3,314 hm³ transfer from the Eiras reservoir against 0,69 hm³ groundwater)",
              MIS),
}

# Municipalities for which SINAC has no distribution network at all (no intake row to attach a statement to): the operator
# of the municipal service states the origin of the water it supplies. Key -> (INE code, rule).
NO_SINAC_NETWORK = {
    "41091": ("Surface water", 2025,
              "Sevilla: SINAC lists no distribution network or intake for the municipality, so the operator's own statement "
              "is the only evidence. EMASESA (Empresa Metropolitana de Abastecimiento y Saneamiento de Aguas de Sevilla), "
              "'¿Cómo recogemos el agua?': 'Recogemos el agua de lluvia en los más de 2.280 km² de superficie de las cuencas "
              "receptoras repartidas entre los 6 embalses de los que disponemos' (Aracena, Zufre, La Minilla, El Gergal, "
              "Cala, Los Melonares; 101,05 hm³ captured in 2025). Sevilla is the first of the 12 municipalities its "
              "'Poblaciones abastecidas' page lists",
              "https://www.emasesa.com/gestion-del-agua/ciclo-integral-del-agua/captacion/"),
    "11020": ("Surface water", 2025,
              "Jerez de la Frontera: SINAC lists no distribution network or intake for the municipality. The Consorcio de "
              "Aguas de la Zona Gaditana, its bulk supplier ('El agua que distribuimos a la población … tiene su origen en "
              "dos embalses, Los Hurones y Guadalcacín', https://www.cazg.es/captacion), delivered 14.473.289 m³ to Jerez in "
              "2025 — 68 m³ per inhabitant per year, the whole urban supply — and lists it among its members "
              "(https://www.cazg.es/entidades-que-lo-integran/); volume: "
              "https://www.cazg.es/wp-content/uploads/2026/06/Suministros-ano-2025.pdf",
              "https://www.cazg.es/captacion"),
}

# Twelfth pass (2026-12-14): the Consorcio de Aguas y Residuos de La Rioja (CARR), which runs the region's supramunicipal
# systems. Each of its pages lists the "Municipios integrados" and the "Cabecera del sistema" (the intake the treated water
# comes from). Four systems take their water from one reservoir, pond or river intake and have no other source in their
# header, so they are Surface water for every member municipality.
CARR = "https://www.larioja.org/consorcio-aguas/es/abastecimientos-supramunicipales"
OPERATOR_MEMBERS["CARR - Mancomunitat del Yalde"] = (
    set("""26009 26010 26015 26016 26022 26030 26046 26075 26076 26079 26092 26096 26129 26145 26152 26154 26157
        26160 26163""".split()),
    ("Surface water", 2026,
     "Consorcio de Aguas y Residuos de La Rioja, Subsistema Yalde (" + CARR + "/yalde): 'Municipios integrados: Alesanco, "
     "Alesón, Arenzana de Abajo, Arenzana de Arriba, Azofra, Bezares, Cenicero, Hormilla, Hormilleja, Huércanos, Manjarrés, "
     "Medrano, San Asensio, Sotés, Torrecilla sobre Alesanco, Torremontalbo, Tricio, Uruñuela y Ventosa', and 'Cabecera del "
     "sistema: Embalse de Castroviejo. Capacidad de 3,62 Hm3', treated at the ETAP Río Yalde. A single reservoir is the "
     "system's only header; the dug wells SINAC also lists are the villages' old municipal sources. Utility-level",
     CARR + "/yalde"))
OPERATOR_MEMBERS["CARR - Subsistema Bajo Iregua"] = (
    set("26002 26006 26019 26051 26059 26064 26084 26099 26105 26124 26168".split()),
    ("Surface water", 2026,
     "Consorcio de Aguas y Residuos de La Rioja, Subsistema Bajo Iregua (" + CARR + "/bajo-iregua): 'Municipios integrados: "
     "Agoncillo, Alberite, Arrúbal, Clavijo, Entrena, Fuenmayor, Lardero, Murillo, Navarrete, Ribafrecha, Villamediana', and "
     "'Cabecera del sistema: El agua se capta en el margen izquierdo del río Iregua a la altura de Castañares de las "
     "Cuevas', treated at the ETAP Bajo Iregua. Utility-level: the springs and wells SINAC also lists are the villages' "
     "municipal sources",
     CARR + "/bajo-iregua"))
OPERATOR_MEMBERS["CARR - Subsistema Alto Leza"] = (
    set("26082 26035".split()),
    ("Surface water", 2026,
     "Consorcio de Aguas y Residuos de La Rioja, Subsistema Alto Leza (" + CARR + "/alto-leza): 'Municipios integrados: "
     "Laguna y Cabezón de Cameros', and 'Cabecera del sistema: Balsa de abastecimiento de Laguna de Cameros y captaciones "
     "de La Venta y El Santo', the latter on the arroyo del Santo; surface water stored in the pond and diverted from the "
     "streams. Neither municipality has an intake row in SINAC. Utility-level",
     CARR + "/alto-leza"))
OPERATOR_MEMBERS["CARR - Subsistema Valle de Ocón"] = (
    set("26108 26123 26066 26053".split()),
    ("Surface water", 2026,
     "Consorcio de Aguas y Residuos de La Rioja, Subsistema Valle de Ocón (" + CARR + "/valle-ocon): 'Municipios integrados: "
     "Aldealobos, Pipaona, Los Molinos de Ocón, El Redal, Galilea y Corera' — the first three are villages of the "
     "municipality of Ocón — and 'Cabecera del sistema: Balsa de abastecimiento de San Julián y captaciones de San Andrés'. "
     "Utility-level",
     CARR + "/valle-ocon"))

# The Ebro drought plan's ficha for the Mancomunidad Intermunicipal de Pinyana (Lleida and its surroundings): a single
# intake, the Santa Ana reservoir, for Lleida and 17 villages. Only five of them were already typed from SINAC.
OPERATOR_MEMBERS["CHE PES 2026 - Mancomunidad de Pinyana"] = (
    set("""25008 25012 25013 25015 25016 25021 25023 25053 25078 25112 25120 25174 25189 25233 25228 25231 25254
        25251""".split()),
    ("Surface water", 2024,
     "CH Ebro, Plan Especial de Sequía, anexo VI, ficha 'Mancomunidad Intermunicipal de Pinyana / Lleida y entorno': 'La "
     "Mancomunidad Intermunicipal de Pinyana integra a Lleida y a varios municipios del entorno. Toma del embalse de Santa "
     "Ana hasta la ETAP de les Basses'; its 'Municipio / Núcleos atendidos' list names these municipalities and its only "
     "resource is 'Embalse de Santa Ana', 18,3 hm³, 'Superficial regulado'. Utility-level: the local wells SINAC also lists "
     "are the municipalities' own sources, which no source quantifies",
     CHE_PES))

# The same annex's ficha for the Mancomunidad de la Comarca de Pamplona names its 43 municipalities (48 LAU units). Its
# three sources are the Arteta spring and the Eugui and Itoiz reservoirs, and the operator's own 2024 volumes put the two
# reservoirs at 71,2% of the water produced (the statement already used by OPERATOR_MAJORITY for the networks whose gestor
# SINAC names as the Mancomunidad's company).
OPERATOR_MEMBERS["CHE PES 2026 - Mancomunidad de la Comarca de Pamplona"] = (
    set("""31007 31018 31016 31017 31023 31905 31901 31049 31052 31902 31903 31056 31060 31075 31083 31085 31089
        31098 31101 31109 31118 31121 31122 31124 31126 31131 31136 31140 31147 31172 31180 31186 31188 31906
        31228 31229 31234 31236 31246 31040 31076 31086 31088 31194 31201 31258 31262 31907 31253""".split()),
    ("Surface water", 2024,
     "CH Ebro, Plan Especial de Sequía, anexo VI, ficha 'Mancomunidad de la Comarca de Pamplona': 'El sistema de "
     "abastecimiento de la Comarca de Pamplona comprende 43 municipios y 178 localidades … se emplean tres fuentes de "
     "suministro: manantial de Eguíllor, embalse de Eugui sobre el río Arga, el embalse de Itóiz, sobre el río Irati a través "
     "del canal de Navarra', and its 'Municipio / Núcleos atendidos' list names these; the operator's own 2024 figures "
     "(Servicios de la Comarca de Pamplona) put 40,4% of the water on the Urtasun plant and 30,8% on Tiebas (both "
     "reservoirs) against 28,8% on the Egillor spring, i.e. 71,2% surface. Utility-level",
     CHE_PES))

# The Mancomunidad de Aguas del Sorbe (MAS) supplies 44 municipalities of the Corredor del Henares (43 in Guadalajara plus
# Alcalá de Henares) with water "procedente sobre todo del río Sorbe", stored in the Beleña reservoir and treated at its
# Mohernando plant; the Alcorlo reservoir and the Maluque pumping are the drought alternatives. "Sobre todo" is the
# majority wording of the reading rules, so the 20 municipalities it leaves unresolved are typed Surface water.
SORBE = "http://aguasdelsorbe.es/web/text.php?id_button=11&id_section=2"
OPERATOR_MEMBERS["MAS - Mancomunidad de Aguas del Sorbe"] = (
    set("""19005 19015 19024 19046 19058 19066 19070 19071 19088 19098 19102 19113 19117 19120 19126 19130 19133
        19138 19151 19167 19171 19173 19189 19193 19196 19228 19229 19230 19239 19263 19274 19279 19280 19286
        19290 19298 19304 19319 19323 19325 19331 28005""".split()),  # Valdeaveruelo (19300) left out: its own wells dominate
    ("Surface water", 2026,
     "Mancomunidad de Aguas del Sorbe (MAS), 'Qué es la MAS': 'La Mancomunidad de Aguas del Sorbe nació en 1970 para "
     "gestionar el abastecimiento de agua, procedente sobre todo del río Sorbe, a las poblaciones mancomunadas … "
     "Actualmente, la MAS suministra agua potable a un total de 44 municipios: 43 en la provincia de Guadalajara y uno, "
     "Alcalá de Henares, de la Comunidad de Madrid', and it lists the members of the Mancomunidad Campiña Baja and "
     "Mancomunidad La Muela that it also serves. Its water is stored in the Beleña reservoir on the Sorbe and treated at "
     "the Mohernando plant, with the Alcorlo reservoir and the Maluque pumping on the Henares canal only for droughts. "
     "Utility-level: the local wells SINAC lists are the villages' own sources, which no source quantifies",
     SORBE))

# The Mancomunidad Cabeza de Horno (north-west Salamanca, comarca de Vitigudino): its ETAP takes the water from the Almendra
# reservoir on the Tormes and distributes it to the mancomunidad's localities. The Diputación's 2026 note states the capture
# and the service; the Junta's 2014 note lists the localities it supplies. The many wells and springs SINAC repeats for the
# whole zone are the villages' own sources, which no source quantifies.
CABEZA_HORNO = ("http://www.lasalina.es/lasalina/presidencia/comunicacion/notasdeprensa/"
                "filtro_mancomunidad_cabeza_de_horno")
CABEZA_HORNO_2014 = ("https://comunicacion.jcyl.es/web/jcyl/Comunicacion/es/Plantilla100Detalle/1284877984309/"
                     "ConsejoGobierno/1284336760333/Comunicacion")
OPERATOR_MEMBERS["MANCOMUNIDAD CABEZA DE HORNO"] = (
    set("""37003 37004 37039 37049 37055 37058 37101 37116 37120 37123 37126 37132 37137 37150 37154 37160 37165
        37173 37180 37198 37208 37223 37248 37249 37257 37262 37266 37283 37285 37293 37311 37329 37360 37363
        37366 37368 37369 37370 37376 37377""".split()),
    ("Surface water", 2026,
     "Diputación de Salamanca, note on the Mancomunidad Cabeza de Horno: 'La Mancomunidad Cabeza de Horno, que abastece a más "
     "de un centenar de localidades del noroeste de la provincia … El sistema de abastecimiento capta el agua en el embalse de "
     "Almendra y la impulsa hasta la estación de tratamiento, donde se somete a diferentes procesos de floculación, "
     "desinfección y filtración' (" + CABEZA_HORNO + "). The Junta de Castilla y León's 2014 note on the same system names "
     "the localities it supplies — 'suministra agua de calidad a las localidades de Ahigal de Villarino, Brincones … "
     "Villaseco de los reyes, Vitigudino … Encina de San Silvestre, Doñinos de Ledesma, Peralejos de Abajo, Peralejos de "
     "Arriba, Sando, Santa María de Sando, Villasdardo, Villaseco de los Gamitos' (" + CABEZA_HORNO_2014 + "), and the "
     "2026 note lists Vitigudino, Ahigal de los Aceiteros, Bañobárez, Bermellar, Bogajo, Cerralbo, Encinasola, "
     "Escuernavacas, Fuenteliante, Gema, Guadramiro, Hinojosa del Duero, La Fregeneda, La Redonda, Lumbrales, Moronta, "
     "Olmedo de Camaces, Pedro Álvaro, Picones, Pozo de Hinojo, San Felices de los Gallegos, Sobradillo, Traguntía, "
     "Villares de Yeltes, Villavieja de Yeltes and Yecla de Yeltes. Utility-level: the wells and springs SINAC repeats for "
     "the zone are the villages' own sources, not quantified",
     CABEZA_HORNO))

# The no-intake path: municipalities whose SINAC networks carry no intake row at all, supplied by a system whose own page
# states the source. Same evidence as the member rules above.
for _lid in "26010 26016 26030 26152".split():
    SYSTEM_NO_INTAKES[_lid] = (
        "Surface water", 2026,
        "Mancomunitat del Yalde (Consorcio de Aguas y Residuos de La Rioja): 'Cabecera del sistema: Embalse de Castroviejo' "
        "and the municipality is one of its 'Municipios integrados'; the municipality's SINAC networks carry no intake row, "
        "so the system's page is the evidence (" + CARR + "/yalde)",
        CARR + "/yalde")
for _lid in "26082 26035".split():
    SYSTEM_NO_INTAKES[_lid] = (
        "Surface water", 2026,
        "Subsistema Alto Leza (Consorcio de Aguas y Residuos de La Rioja): 'Balsa de abastecimiento de Laguna de Cameros y "
        "captaciones de La Venta y El Santo', and the municipality is one of its 'Municipios integrados'; its SINAC "
        "networks carry no intake row (" + CARR + "/alto-leza)",
        CARR + "/alto-leza")
for _lid in "26108 26123 26066 26053".split():
    SYSTEM_NO_INTAKES[_lid] = (
        "Surface water", 2026,
        "Subsistema Valle de Ocón (Consorcio de Aguas y Residuos de La Rioja): 'Balsa de abastecimiento de San Julián y "
        "captaciones de San Andrés', serving Ocón (Aldealobos, Pipaona, Los Molinos de Ocón), El Redal, Galilea and Corera; "
        "the municipality's SINAC network carries no intake row (" + CARR + "/valle-ocon)",
        CARR + "/valle-ocon")
# Galilea and Corera: their only SINAC intake row is the label '- Desconocido -', so the CARR statement above is the
# evidence instead (there is no kind in SINAC to weigh against it).
for _lid in "26066 26053".split():
    MUNICIPAL_STATEMENT[_lid] = (
        "Surface water", 2026,
        "Subsistema Valle de Ocón (Consorcio de Aguas y Residuos de La Rioja): 'Municipios integrados: Aldealobos, Pipaona, "
        "Los Molinos de Ocón, El Redal, Galilea y Corera', and 'Cabecera del sistema: Balsa de abastecimiento de San Julián y "
        "captaciones de San Andrés'. The SINAC network's only intake label is '- Desconocido -', so the system's own page is "
        "the evidence. Utility-level",
        CARR + "/valle-ocon")

# Miranda de Ebro: its own ficha in the Ebro drought plan names the main intake (Valverde, a groundwater capture in the
# Pancorbo-Conchas de Haro aquifer) among the Oroncillo river and Zadorra resources. No share, but the source calls Valverde
# the main one, which is the majority wording of the reading rules.
MUNICIPAL_STATEMENT["09219"] = (
    "Groundwater", 2024,
    "CH Ebro, Plan Especial de Sequía, anexo VI, ficha 'Ayuntamiento de Miranda de Ebro / Miranda de Ebro': 'El "
    "abastecimiento de Miranda tiene su toma principal en la captación de Valverde, que capta agua potable en origen "
    "mediante un tratamiento mínimo de cloración', regulated by its own 1.000 m³ deposit; the resource table types Valverde "
    "and La Laguna as 'Subterraneo' (masa Pancorbo-Conchas de Haro, ES091MSBT006) beside the Oroncillo river and the "
    "Zadorra. 'Toma principal' is a majority wording. Utility-level",
    CHE_PES)

for _lid in "31049 31126 31194 31040 31140".split():
    SYSTEM_NO_INTAKES[_lid] = (
        "Surface water", 2024,
        "Mancomunidad de la Comarca de Pamplona, on the CH Ebro drought plan's list of its 43 municipalities; its sources "
        "are the Arteta spring and the Eugui and Itoiz reservoirs, and the operator's 2024 volumes put 71,2% on the two "
        "reservoirs. The municipality's SINAC network carries no intake row; the system's own statement is the evidence "
        "(" + CHE_PES + ")",
        CHE_PES)


# Thirteenth pass (2026-12-14): mancomunidades whose own documents state the source of the water they deliver, for
# municipalities SINAC leaves with networks of several kinds.
#
# Mancomunidad de Valdizarbe (Navarra): the mancomunidad and its operating company Servicios Arga Valdizarbe supply 12
# municipalities from the Riezu spring (the nacedero of the Ubagua on the Urbasa-Andía aquifer), treated at the Cirauqui
# plant. The Navarra water plan puts the spring at 93% of the zone's resources. Groundwater; utility-level.
VALDIZARBE = "https://www.mancomunidadvaldizarbe.com/aguas/"
VALDIZARBE_MEMBERS = ("https://www.mancomunidadvaldizarbe.com/mancomunidad/")
PLAN_NAVARRA = ("https://www.nilsa.com/fls/dwn/01_08052019_PLAN-DIRECT-CICLO-URB-AGUA-NAVARRA-MEMORIA.pdf")
OPERATOR_MEMBERS["Mancomunidad de Valdizarbe"] = (
    set("""31038 31039 31053 31074 31142 31161 31167 31171 31183 31206 31214 31121""".split()),
    ("Groundwater", 2022,
     "Mancomunidad de Valdizarbe / Izarbeibarko Mankomunitatea: 'Para proporcionar el volumen de agua necesario, se cuenta "
     "con el denominado \"Manantial de Riezu\" Este acuífero pertenece a la Unidad Hidrogeológica de las sierras de Urbasa "
     "y Andía y constituye nuestra principal fuente de suministro' (" + VALDIZARBE + "), and the 13 localities it supplies "
     "are 'Salinas de Oro, Cirauqui, Mañeru, Puente la Reina, Obanos, Artazu, Mendigorría, Larraga, Berbinzana, Miranda de "
     "Arga y Artajona' plus the Guesálaz villages and Guirguillano (" + VALDIZARBE_MEMBERS + "; the same list in its "
     "Memoria 2022). The Navarra water plan quantifies it: '1,3 hm3/año procederán del manantial de Riezu y constituirían "
     "el 93 % de los recursos' of the Valdizarbe comarca (" + PLAN_NAVARRA + "). 'Principal fuente de suministro' is a "
     "majority wording. Utility-level: the municipalities' own SINAC networks also list a 'Lago - Laguna' intake, which "
     "the mancomunidad does not describe as a supply source separate from the spring",
     VALDIZARBE))
# Cáseda is not in the Mancomunidad de Sangüesa but taps the same Yesa-Bardenas infrastructure on its own; its SINAC
# networks carry no intake row, so the plan's statement is the evidence.
SYSTEM_NO_INTAKES["31069"] = (
    "Surface water", 2019,
    "Plan Director del Ciclo Integral del Agua de Uso Urbano de Navarra 2019-2030, diagnóstico (zona 11, Alto Aragón): "
    "'La Mancomunidad de Sangüesa abastece a 11 municipios con una solución conjunta desde el embalse de Yesa a través de la "
    "acequia de Bardenas. Cáseda no se encuentra integrada en esta mancomunidad y capta de esta misma infraestructura pero "
    "en un punto independiente' (" + PLAN_NAVARRA + "). The municipality's SINAC networks carry no intake row, so the "
    "regional plan is the evidence. Utility-level",
    PLAN_NAVARRA)

# Mancomunidades of the province of Cáceres whose registry entry states the source they distribute. The registry is the
# Secretaría de Estado de Administraciones Públicas' 'Mancomunidades' list for Cáceres (updated 14/11/2018), published
# by the Diputación de Cáceres.
MANCOMUNIDADES_CACERES = ("https://www.riveradefresnedosa.es/documents/2132405/2132435/Mancomunidades+de+la+Provincia+"
                          "de+C%C3%A1ceres.pdf/d7d6cc32-a6a4-45bc-e591-510219ddf4b1?t=1593504575807")
OPERATOR_MEMBERS["Mancomunidad de Aguas del Río Tamuja"] = (
    set("10027 10031 10149 10161 10163 10165 10188 10217".split()),
    ("Surface water", 2018,
     "Registro de mancomunidades de la provincia de Cáceres, entry 05100080 'Mancomunidad de Aguas del Río Tamuja': "
     "'Establecimiento, financiación, mejora, conservación y, en su caso, explotación del servicio de abastecimiento de "
     "agua potable a los municipios con caudales procedentes del río Tamuja o de otras fuentes', with the associated "
     "municipalities 'Benquerencia, Botija, Plasenzuela, Ruanes, Salvatierra de Santiago, Santa Ana, Torre de Santa María, "
     "Zarza de Montánchez' (" + MANCOMUNIDADES_CACERES + "). The system's plant is fed from the Tamuja and from the Canal "
     "de Orellana, both surface (MITECO, 'Abastecimiento a las Mancomunidades del río Ayuela y Las Tres Torres', "
     "'4.372 m de longitud hasta la E.T.A.P. de la Mancomunidad de Tamuja'). Utility-level: the wells and springs SINAC "
     "also lists for them are the villages' own sources, which no source quantifies",
     MANCOMUNIDADES_CACERES))
OPERATOR_MEMBERS["Mancomunidad Depuradora de Baños"] = (
    set("10001 10015 10024 10086 10216".split()),
    ("Surface water", 2018,
     "Registro de mancomunidades de la provincia de Cáceres, entry 05100340 'Mancomunidad de Municipios \"Depuradora de "
     "Baños\"': 'Establecimiento, financiación, mejora, conservación y explotación del servicio de abastecimiento de agua "
     "potable, procedente de la depuradora de la presa de Baños de Montemayor, a las poblaciones de los municipios "
     "mancomunados', associated municipalities 'Abadía, Aldeanueva del Camino, Baños de Montemayor, Cerro, El, Granja, La, "
     "Zarza de Granadilla' (" + MANCOMUNIDADES_CACERES + "). The intake is the reservoir on the río Baños, i.e. surface "
     "water. Utility-level; El Cerro is not a LAU 2021 unit of the province and is not in the file",
     MANCOMUNIDADES_CACERES))
# Its five municipalities have no intake row at all in SINAC (the mancomunidad delivers in bulk), so the registry entry
# above is attached through the no-intake path.
for _lid in "10001 10015 10024 10086 10216".split():
    SYSTEM_NO_INTAKES[_lid] = OPERATOR_MEMBERS["Mancomunidad Depuradora de Baños"][1]


# Thirteenth pass (2026-12-14): Canary Island operators that state the share of desalinated seawater in the water they put
# into the municipal network. Both are volume statements by the operator itself, so they override the SINAC intake counts.
OPERATOR_MEMBERS["Aguas de Telde"] = (
    set(["35026"]),
    ("Desalinated seawater", 2024,
     "Aguas de Telde (the municipality's mixed company): 'En Aguas de Telde la captación de agua puede proceder de "
     "diferentes fuentes de suministro, aunque actualmente el 80% del agua suministrada en el municipio de Telde procede de "
     "la desalación de agua de mar' (https://www.aguasdetelde.com/captacion), repeated on its corporate page: 'El 80% del "
     "agua suministrada en el municipio de Telde procede de la desalación de agua de mar. La Desaladora Telde 2 cuenta con "
     "una capacidad de 17.000 m3/día' (https://www.aguasdetelde.com/informacion-corporativa); the rest is 'galerías y pozos' "
     "of the medianías. The 'Costera/Mar/Puerto' intakes SINAC lists are that plant",
     "https://www.aguasdetelde.com/captacion"))
OPERATOR_MEMBERS["Entemanser (Adeje)"] = (
    set(["38001"]),
    ("Desalinated seawater", 2026,
     "Entemanser (Aqualia, the municipality's operator), 'Ciclo integral - Adeje', lists the catchment works of the supply "
     "with their annual yield: 'ENT/Adeje/Captación EDAM/La Caleta 9,85 Hm3/año', 'Captación Presa Vallito 1,2752', "
     "'Captación Presa Agrícola 2,6507', 'Captación Presa Tijoco 1,298' and 'Captación Presa Los Pepes 0,43' — 9,85 of "
     "15,50 hm³ a year from the La Caleta desalination plant, i.e. 64% desalinated seawater against the four small "
     "reservoirs (https://www.entemanser.es/informacion-al-ciudadano/ciclo-integral/adeje). The Ayuntamiento's own note "
     "gives 'El 83% del agua suministrada a Adeje proviene de la desalación' "
     "(https://www.juancenteno.es/noticia/2019-11-08/-de-donde-procede-el-agua-que-llega-a-mi-casa). The 'Costera/Mar/Puerto' "
     "intakes of SINAC are that plant",
     "https://www.entemanser.es/informacion-al-ciudadano/ciclo-integral/adeje"))
# San Bartolomé de Tirajana: the coastal tourist zone (where most of the demand is) is supplied from the Maspalomas
# desalination plants; the highlands keep their wells and springs. The operator's manager puts the desalinated share at
# 85-90% of the drinking water supplied, and the island's water plan describes the same split.
PHGC = ("https://www.aguasgrancanaria.com/pdfs/Inundaciones/01-ES120_PH_PPP-Memoria.pdf")
ELMASA_TIRAJANA = ("https://www.laprovincia.es/gran-canaria/2021/03/01/jaime-planells-hoteles-cerrados-consumo-"
                    "36392105.html")

OPERATOR_MEMBERS["ELMASA (San Bartolomé de Tirajana)"] = (
    set(["35019"]),
    ("Desalinated seawater", 2024,
     "Plan Hidrológico de Gran Canaria 2021-2027, UDU 7 'San Bartolomé de Tirajana': 'la parte elevada (medianías y parte "
     "alta) del municipio es abastecida por recursos naturales … mientras que en la zona costera el suministro de agua "
     "imperante proviene del agua de mar desalada, principalmente de la de las EDAM Maspalomas I (Morro Besudo) y EDAM "
     "Maspalomas II (Las Burras)' (" + PHGC + "). The operator's manager gives the share: 'El 85% del agua que se suministra "
     "a los hoteles de San Bartolomé viene de las dos desaladoras del Maspalomas. Hay un poco de agua de pozos, pero es muy "
     "poca' and 'En el caso de San Bartolomé y de Santa Lucía, se abastecen con agua desalada en un 85%' "
     "(" + ELMASA_TIRAJANA + "). The wells and springs the SINAC networks also list are the medianías' own sources. Utility-level: the share is "
     "the operator's, not a measurement per network",
     PHGC))


# Fourteenth pass (2026-12-14): high-population block. A municipal drought/emergency plan and a municipal water note that
# give the share of each origin by volume, and the bulk supplier of the Campiña sevillana.
#
# El Masnou: the Pla d'emergència en situació de sequera states that the treated water bought from ATL, whose Cardedeu plant
# takes the river Ter, is about 99% of the supply and that the town's own Pou Meià is the rest. The two SINAC networks of
# the municipality carry the same population (12,364 each), so the intake counts alone leave it at an exact 50% tie.
MUNICIPAL_STATEMENT["08118"] = (
    "Surface water", 2023,
    "Pla d'emergència en situació de sequera del municipi del Masnou: 'L'abastament d'aigua potable del municipi del Masnou "
    "actualment, disposa d'una font de subministrament d'aigua, el Pou Meia (captació pròpia d'aigua) i la compra d'aigua en "
    "alta d'Aigües Ter-Llobregat (ATL), la qual representa la majoria'; 'El subministrament d'aigua al municipi del Masnou "
    "provinent de la compra en alta d'ATL, des de la planta de Cardedeu és aproximadament del 99%'; and 'L'origen del cabal "
    "de compra és la planta de tractament que ATL té localitzada en el terme municipal de Cardedeu i que capta l'aigua del "
    "riu Ter'. The plan's own zone figures are 64% ATL-only and 36% ATL+own well in 2022, so the well is a minor share of "
    "the volume even in the zone it serves",
    "http://elmasnou.cat/media/repository/mediambient/sequera/Pla_sequera_El_Masnou_2.pdf")

# Caldes de Montbui: SINAC has the municipality but its network list is 'Sin notificar' (no intake row at all). The town's
# own note gives the volume share: 90% ATL (the Ter/Llobregat system) and 10% the Pedrera reservoir on the Riera de Caldes.
MUNICIPAL_STATEMENT["08033"] = (
    "Surface water", 2025,
    "Ajuntament de Caldes de Montbui, note of 21 March 2025: 'L'abastiment d'aigua de Caldes de Montbui es fa en un 90% de "
    "la xarxa d'Aigües Ter Llobregat (ATLL) i el 10% restant de l'embassament de la Pedrera' and 'Segons les dades del "
    "darrer any, el consum anual de Caldes de Montbui és de 1.277.770 m3, dels quals el 90% ha estat aportada per Aigües "
    "Ter Llobregat i el 10% restant per l'embassament de la Pedrera'. Both are surface resources: ATL's Ter and Llobregat "
    "rivers and reservoirs, and the Pedrera reservoir. SINAC lists no distribution network for the municipality ('Sin "
    "notificar'), so the note is the only evidence",
    "https://www.caldesdemontbui.cat/actualitat/noticies/tot-i-que-les-reserves-daigua-a-caldes-estan-garantides-cal-"
    "evitar-el-malbaratament-i-millorar-ne-leficiencia-de-lus-.html")

# Consorcio de Abastecimiento y Saneamiento de Aguas 'Plan Écija' (Sevilla): the consortium's own site states that the raw
# water is transported from the derivation dam of the river Retortillo, treated at the Écija plant and delivered in bulk to
# the 16 member municipalities. Its members page lists them; the reservoirs make it surface water. The site was reachable
# on 2026-12-14 (the eleventh pass recorded no domain for it at all).
ECIJA = "http://consoraguasecija.es/?%26Aacute%3BMBITO"
ECIJA_ORIGIN = "http://consoraguasecija.es/?%26Aacute%3BMBITO:6._OTROS%26nbsp%3B:TRATAMIENTO_DEL_AGUA"
OPERATOR_MEMBERS["CONSORCIO PLAN ÉCIJA"] = (
    set("""41039 41065 41011 41060 41068 41077 41042 41071 41050 41022 41052 41084 41901 41061 41056""".split()),
    ("Surface water", 2026,
     "Consorcio de Abastecimiento y Saneamiento de Aguas 'Plan Écija': 'El agua transportada desde la Presa de Derivación del "
     "río Retortillo, situada a unos 36 kms. de Écija, es tratada previamente con permanganato potásico, en la Estación "
     "Elevadora Écija-1' (" + ECIJA_ORIGIN + "); its history page: 'Las obras incluían la conducción desde la presa de "
     "derivación del Río Retortillo, la construcción de la adecuada planta potabilizadora y la distribución domiciliaria' "
     "(http://consoraguasecija.es/?HISTORIA), and the 'Plano embalses' page carries the Bembézar and Retortillo reservoirs. "
     "The members page lists the municipalities it supplies: 'Los Ayuntamientos miembros actualmente son: Écija, La "
     "Luisiana, Cañada Rosal, Fuentes de Andalucía, La Campana, Marchena, Paradas, Arahal, Morón de la Frontera, "
     "Lantejuela, Osuna, La Puebla de Cazalla, El Rubio, Marinaleda, Herrera y la E.L.A. Isla Redonda-La Aceñuela' "
     "(" + ECIJA + "); 125,000 inhabitants served in alta (Acuaes). Utility-level: the consortium does not publish its share "
     "of each municipality's supply, and the municipal wells SINAC lists are the towns' own sources",
     ECIJA_ORIGIN))


# Fifteenth pass (2026-12-14): the Mancomunidad de los Canales del Taibilla (MCT), the public bulk supplier of 80
# municipalities in Murcia, Alicante and Albacete, and the basin authority's map of its urban demand units. The MCT's
# Memoria de Gestión del Servicio 2025 gives the origin of the 229,461,021 m3 it mobilised in 2025: 62,5% continental
# (río Taibilla 41,84 hm3 = 18,2%, Trasvase Tajo-Segura 101,49 hm3 = 44,2%) and 37,5% desalinated seawater (86,13 hm3).
# Continental water (river, reservoir, transfer canal) is surface water, so the system's water is 62,5% surface: a clear
# majority for the towns whose supply is the MCT's. The hydrological year 2024/2025 gives the same majority (18,4% + 40,3%
# continental against 41,3% desalinated, 58,7% surface). The CH Segura's Plan Hidrológico 2022-2027 (anejo 3, "Usos y
# demandas") assigns each municipality to one of the MCT's demand units by the origin of its resources (Tabla 62) and
# publishes the non-MCT water rights per unit (Tabla 75): UDU 1 is supplied "exclusivamente" from the río Taibilla, UDU 2
# from the Taibilla or the Tajo-Segura transfer at the Sierra de la Espada plant — both surface — and in UDU 3 the non-MCT
# rights are 9,743,785 m3/year against a demand of 137,082,094 m3 (7,1%), so at least 93% of the water is the MCT's
# (0,93 × 62,5% = 58% surface). Municipalities whose own sources the plan names (Caravaca de la Cruz and Moratalla in UDU 1)
# and those the MCT lists as supplied only "parcialmente" (Aspe, Hondón de las Nieves, and the Mar Menor towns shared with
# the Valdelentisco plant) are left out, as is Callosa de Segura, whose operator lists its own Sondeo Callosa as a habitual
# intake. Utility-level rules, so low confidence.
MCT_2025 = ("https://www.mct.es/documents/74411/0/Memoria+de+Gesti%C3%B3n+del+Servicio+de+la+MCT+2025/"
            "62d54914-36d5-45b6-8b66-25ad9d30a8bb")
MCT_2025_SPLIT = ("the MCT's Memoria de Gestión del Servicio 2025: 'Durante 2025 la MCT ha movilizado un volumen total de "
                  "229.461.021,00 m3 … mediante una combinación equilibrada de recursos continentales (62,5%) y agua "
                  "desalada (37,5%)', i.e. río Taibilla 41,84 hm3 (18,2%) + Trasvase Tajo-Segura 101,49 hm3 (44,2%) "
                  "against 86,13 hm3 desalinated (37,5%); the hydrological year 2024/2025 keeps the majority (18,4% + "
                  "40,3% continental, 41,3% desalinated), and a reservoir, river or transfer canal is surface water "
                  "(" + MCT_2025 + ")")
CHS_A03 = ("https://www.chsegura.es/export/sites/chs/descargas/planificacionydma/planificacion21-27/docsdescarga/"
           "docplan2227BOE/A03_usos_y_demandas/ANEJO_03_Usos_demandas.pdf")
OPERATOR_MEMBERS["CHS PHDS UDU 1 MCT-Taibilla"] = (
    set("""30004 30012 30013 30014 30029 30032 02072""".split()),
    ("Surface water", 2026,
     "CH Segura, Plan Hidrológico 2022-2027, anejo 3 'Usos y demandas', UDU 1 'MCT-Taibilla': 'Esta unidad de demanda "
     "urbana está formada por aquellos municipios que se abastecen exclusivamente de recursos del río Taibilla. Los "
     "municipios que forman parte de esta UDU son los siguientes: Albudeite, Bullas, Calasparra, Campos del Río, Caravaca "
     "de la Cruz, Cehegín, Moratalla, Mula, Pliego y las Pedanías Altas de Lorca, situados todos en la provincia de Murcia, "
     "y el municipio de Socovos, en la provincia de Albacete' (Tabla 62). The río Taibilla is a surface source. Caravaca de "
     "la Cruz and Moratalla are left out because the same text adds that they 'disponen, además, de recursos propios no "
     "gestionados por la MCT'. Utility-level",
     CHS_A03))
OPERATOR_MEMBERS["CHS PHDS UDU 2 MCT-Sierra de la Espada"] = (
    set("""30002 30009 30011 30018 30019 30031 30034 30040 30042""".split()),
    ("Surface water", 2026,
     "CH Segura, Plan Hidrológico 2022-2027, anejo 3, UDU 2 'MCT-Sierra de la Espada': 'Esta unidad de demanda urbana "
     "agrupa aquellos municipios que pueden abastecerse tanto de recursos procedentes del trasvase Tajo-Segura tratados en "
     "la ETAP de Sierra de la Espada, como de los recursos del río Taibilla. Los municipios que forman parte de esta UDU "
     "son los siguientes: Abarán, Archena, Blanca, Ceutí, Cieza, Ojós, Ricote, Ulea y Villanueva del Río Segura' (Tabla 62). "
     "Both resources are surface water, and Abarán's own supply is also surface: 'El municipio de Abarán cuenta con una toma "
     "superficial desde el río Segura'. Utility-level",
     CHS_A03))
OPERATOR_MEMBERS["CHS PHDS UDU 3 MCT-Central + MCT 2025 mix"] = (
    set("""30007 30010 30020 30025 30027 30901
           03005 03012 03015 03024 03025 03034 03044 03055 03058 03059 03061 03062 03064 03070 03074 03076
           03080 03099 03109 03111 03113 03118 03120 03902 03903 03904""".split()),
    ("Surface water", 2025,
     "CH Segura, Plan Hidrológico 2022-2027, anejo 3, UDU 3 'MCT-Central': these municipalities 'pueden ser abastecidos de "
     "forma conjunta por las desalinizadoras de Torrevieja y San Pedro I y II … Además de estos recursos de "
     "desalinizadoras, los municipios de esta UDU pueden recibir recursos del río Taibilla y del trasvase Tajo-Segura desde "
     "distintas ETAPs' (Tabla 62 lists the Alicante ones: Albatera, Algorfa, Almoradí, Benejúzar, Benferri, Benijófar, "
     "Bigastro, Callosa de Segura, Catral, Crevillente, Cox, Daya Nueva, Daya Vieja, Dolores, Formentera del Segura, Granja "
     "de Rocamora, Guardamar del Segura, Jacarilla, Los Montesinos, Orihuela, Pilar de la Horadada, Rafal, Redován, Rojales, "
     "San Fulgencio, San Isidro, San Miguel de Salinas, Torrevieja; the Murcia ones include Alguazas, Beniel, Fortuna, "
     "Lorquí, Molina de Segura and Santomera). The plan's water rights held by anyone other than the MCT in this unit are "
     "9.743.785 m3/year against a demand of 137.082.094 m3 in 2021 (Tablas 74 and 75), so at least 93% of the water is the "
     "MCT's; " + MCT_2025_SPLIT + ", so about 58% of the water reaching these municipalities is surface. Callosa de "
     "Segura, Aspe, Hondón de las Nieves and the Mar Menor municipalities shared with the Valdelentisco plant are left out "
     "of the set (own or other sources). Utility-level: no per-municipality share is published, so low confidence",
     CHS_A03))

# Elche (UDU 4): its operator states that the municipality has no water resources of its own and that the MCT supplies
# almost all the water, the Villena aquifer wells (5-10%) being out of service and AMAEM's aporte under 1%. The MCT mix
# above then gives the kind.
OPERATOR_MEMBERS["Aigües d'Elx - MCT 2025 mix"] = (
    set(["03065"]),
    ("Surface water", 2025,
     "Aigües d'Elx, 'Captació' ('L'origen de l'aigua potable a Elx'): 'El terme municipal d'Elx no disposa de recursos "
     "hídrics propis per a atendre les necessitats dels habitants del municipi, per la qual cosa tota l'aigua aportada al "
     "proveïment és de procedència externa'; of the MCT, 'Suministra anualmente casi el 100% del total de agua aportada al "
     "abastecimiento, a través de 13 tomas directas o a través de depósitos de la propia MCT'. Its other sources are the "
     "Villena aquifer wells ('entre el 5% y el 10% del agua aportada … pero este suministro se encuentra sin servicio "
     "actualmente') and an AMAEM aporte that 'no llega al 1%'; " + MCT_2025_SPLIT + ", so almost all of Elche's water is "
     "surface. Utility-level",
     "https://www.aigueselx.com/captacion"))

# Hondón de los Frailes (UDU 4): its operator describes the supply zone's habitual intakes as the MCT's Torrealta plant
# (Tajo-Segura canal) and the Alicante I and II desalination plants, all managed in alta by the bulk supplier, so the same
# MCT mix applies.
OPERATOR_MEMBERS["Aqualia - MCT 2025 mix (Hondón de los Frailes)"] = (
    set(["03078"]),
    ("Surface water", 2025,
     "Aqualia, 'Ciclo integral' page for Hondón de los Frailes: 'Las captaciones de uso habitual de esta zona de "
     "abastecimiento son: Canal Transvase – Torrealta. Orihuela; Captaciones marinas y pozos de las desaladoras Alicante 1 y "
     "2. Todas gestionadas y con propiedad de gestor en alta' and 'Toda el agua suministrada es tratada en estaciones de "
     "tratamiento de agua potable (ETAP) en alta: ETAP Torrealta en Orihuela (Cód. 1914); Desaladoras marinas de Alicante 1 "
     "y 2'. " + MCT_2025_SPLIT + "; utility-level (read through r.jina.ai: the site answers plain requests with an Incapsula "
     "JavaScript challenge)",
     AQUALIA_PAGE + "hondon-de-los-frailes"))


# Asturias, same anexo IV (fifteenth pass): the fichas of the two municipalities that have their own system and were left
# blank. Oviedo's ficha assigns 16,14 hm³ of spring water (the Aramo canal springs) and 0,06 hm³ of galerías and wells
# against a demand of 23,01 hm³, the reservoir of Los Alfilorios and CADASA's water covering the rest (70% groundwater).
# Castrillón's assigns 2,15 hm³ of springs plus the Sondeo Ferrota's 0,47 hm³ against a demand of 2,37 hm³, and states that
# "estas captaciones garantizan su suministro", with CADASA, Avilés and Corvera as additional unquantified sources. Both
# fichas label springs "Superficial" in their own "Origen" column, but springs count as groundwater (CONTRIBUTING.md).
OPERATOR_MEMBERS["CH Cantábrico PES 2026 - Oviedo"] = (
    set(["33044"]),
    ("Groundwater", 2026,
     "CH Cantábrico, Plan Especial de Sequía 2026, anexo IV, ficha 'Oviedo': 'La captación de agua para el abastecimiento "
     "de agua se realiza en varios puntos: Manantiales del canal del Aramo (Manantial Cortes, Fuentes Calientes, río Lindes, "
     "manantial Llamo, Code y Arrojinas), Embalse de Los Alfilorios (Arroyos Barreda y Mortera), Bombeos de Palomar, "
     "complementados con recursos de la red del sistema de CADASA, así como diferentes manantiales que abastecen una gran "
     "parte de los depósitos de la zona rural'. Its 'Origen y tipo de recursos asignados' table gives the springs 9,46 + "
     "3,15 + 1,58 + 1,58 + 0,03 + 0,01 + 0,08 + 0,02 + 0,02 + 0,08 + 0,07 + 0,06 = 16,14 hm³ and the galerías and wells "
     "0,01 + 0,02 + 0,03 hm³ (the Palomar wells carry no volume) against a 'Demanda bruta' of 23,01 hm³, so ~70% of the "
     "water is spring water and the Los Alfilorios reservoir and the CADASA supply cover the rest. The ficha's 'Origen' "
     "column calls springs 'Superficial', but springs count as groundwater. Utility-level, from allotted volumes",
     CHC_OCCIDENTAL))
OPERATOR_MEMBERS["CH Cantábrico PES 2026 - Castrillón"] = (
    set(["33016"]),
    ("Groundwater", 2026,
     "CH Cantábrico, Plan Especial de Sequía 2026, anexo IV, ficha 'Castrillón': 'La red de abastecimiento de agua al "
     "concejo de Castrillon dispone de cuatro orígenes para su suministro, como son los recursos propios (unas 16 "
     "captaciones propias de agua entre manantiales y sondeos), los volúmenes suministrados desde la red de CADASA, el "
     "suministro a algunos núcleos desde la red de Aguas de Aviles y a otros desde la red del Ayuntamiento de Corvera' and "
     "'De acuerdo a su PEM estas captaciones garantizan su suministro'. Its resource table gives the springs Manantial "
     "Fuente-bendita 0,65 + Manantial Foxaco 0,63 + Pulide/Llantero/Las Xanas 0,02 + Manantial Fervencia 0,85 = 2,15 hm³ "
     "plus the Sondeo Ferrota 0,47 hm³, 2,62 hm³ in all against a demand of 2,37 hm³, so its own underground sources cover "
     "the whole demand and the CADASA, Avilés and Corvera supplies are additional, unquantified volumes. The ficha labels "
     "springs 'Superficial', but springs count as groundwater. Utility-level, from allotted volumes",
     CHC_OCCIDENTAL))


# Sixteenth pass (2026-12-14): the Júcar and Segura basins' drought plans now publish, like the Duero, Tajo, Cantábrico and
# Ebro ones, one ficha per supply system: the municipalities it serves and the kind of each of its ordinary intakes. The
# Júcar plan's anejo 11 is the document the twelfth pass could not read (it had judged the anejos PDF "wrong level"): its
# fichas name the system's municipalities and state in the description which resource is the base one.
CHJ_PES = ("https://www.chj.es/es-es/medioambiente/gestionsequia/Documents/Plan%20Especial%20Sequias%202026/"
           "PES_2026_DHJ_Anejos.pdf")
CHS_PES = ("https://chsegura.es/export/sites/chs/descargas/cuenca/sequias/revision2023/docsdescarga/"
           "documentos_definitivos/PES/Anexo-V.-Planes-emergencia-abastecimiento_Modif_v4.pdf")

# Consorcio de Aguas Camp de Morvedre: the ficha says the consortium's demand is met from the Júcar system through the
# Júcar-Turia canal since 2000, and the plan's own demand table gives the volume split of its urban demand unit (U3015):
# 8,41 hm³ surface against 1,60 hm³ groundwater of 10,02 hm³. Two sources that agree, so the 16 municipalities are surface.
OPERATOR_MEMBERS["CH Júcar PES 2026 - Consorcio de Aguas Camp de Morvedre"] = (
    set("""12011 46010 46024 46028 46030 46052 46058 46082 46101 46103 46120 46122 46134 46192 46220 46245""".split()),
    ("Surface water", 2026,
     "CH Júcar, Plan Especial de Sequía 2026, anejo 11, ficha 'Consorcio de Aguas Camp de Morvedre': 'El municipio de "
     "Sagunto representa aproximadamente el 80% de la demanda del consorcio, que desde el año 2000 se ve satisfecha a partir "
     "de recursos superficiales del sistema Júcar a través del Canal Júcar-Turia. El sistema dispone de la ETAP de Sagunto, "
     "que abastece de agua potable a los núcleos de Sagunto Ciudad, Puerto de Sagunto y otros municipios del Camp de "
     "Morvedre. Además dispone de captaciones de pozos …'; the plan's own table 'Demanda urbana por UDU y por origen' (Tabla "
     "2, from the PH 2023) gives its urban demand unit U3015 'Abastecimientos del Consorcio de Aguas de Camp de Morvedre' "
     "8,41 hm³ of surface water against 1,60 hm³ of groundwater of a total of 10,02 hm³, i.e. 84% surface. Its 'Municipio / "
     "Núcleos atendidos' list names the 16 municipalities. Utility-level: no per-municipality share is published, so low "
     "confidence",
     CHJ_PES))

# Mancomunitat de la Ribera Alta (Alberic, l'Alcúdia, Benimuslem, Guadassuar, Massalavés): "exclusivamente" groundwater.
OPERATOR_MEMBERS["CH Júcar PES 2026 - Mancomunitat de la Ribera Alta"] = (
    set("46011 46019 46064 46139 46162".split()),
    ("Groundwater", 2026,
     "CH Júcar, Plan Especial de Sequía 2026, anejo 11, ficha 'Mancomunitat de la Ribera Alta': 'El sistema se abastece "
     "exclusivamente de aguas subterráneas provenientes, mayoritariamente, de la masa de agua subterránea Las Pedrizas y, "
     "en mucha menor medida, de la masa de agua Plana de Valencia Sur', for 'cinco municipios de esta comarca (Alberic, "
     "l'Acudia, Benimuslem, Guadassuar y Massalavés)'. Utility-level: the intake table holds only wells and sondeos",
     CHJ_PES))

# Comunidad de Usuarios de Agua Potable AL-MA'AN (Alginet, Almussafes, Benifaió, Sollana): groundwater of La Contienda.
OPERATOR_MEMBERS["CH Júcar PES 2026 - AL-MA'AN"] = (
    set("46031 46035 46060 46233".split()),
    ("Groundwater", 2026,
     "CH Júcar, Plan Especial de Sequía 2026, anejo 11, ficha \"Comunidad de Usuarios de Agua Potable AL-MA'AN\": 'El "
     "sistema se abastece de recursos subterráneos de la masa de agua La Contienda de Picassent provenientes de varias "
     "tomas', for the four municipalities 'Alginet, Almussafes, Benifaió y Sollana'. Its intake table holds only wells "
     "(BARRANCO HONDO 1 y 2, EL PORTELL). Utility-level",
     CHJ_PES))

# EMSHI: the plan's own member list (51 municipalities, "el servicio en alta"). The system's two plants treat Turia and
# Júcar water and EMSHI states that all the resources it captures are surface; the wells its ficha also inventories (the
# Turia subálveos and the member municipalities' own wells) are not quantified by any source. The 32 members whose SINAC
# gestor is Global Omnium already take this rule through OPERATOR_SYSTEMS; this entry reaches the other 19.
OPERATOR_MEMBERS["CH Júcar PES 2026 - EMSHI"] = (
    set("""46005 46007 46009 46013 46014 46015 46021 46022 46025 46026 46032 46054 46065 46074 46078 46093 46094 46102
        46110 46117 46126 46135 46152 46156 46159 46163 46164 46165 46166 46169 46171 46172 46176 46177 46186 46190
        46193 46194 46199 46204 46205 46207 46212 46216 46223 46230 46237 46244 46250 46260 46903""".split()),
    ("Surface water", 2026,
     "CH Júcar, Plan Especial de Sequía 2026, anejo 11, ficha 'Entidad Metropolitana de Servicios Hidráulicos (EMSHI)': "
     "'La entidad proporciona el servicio en alta a una población de cerca de 1.620.000 habitantes equivalentes, repartida "
     "en 51 municipios a lo largo de 840 km². Dispone de dos plantas potabilizadoras, la ETAP de La Presa y la ETAP de El "
     "Realón. La ETAP de La Presa toma recursos del río Turia y el canal Júcar - Turia … Por su parte, la ETAP de El "
     "Realón, toma recursos del río Júcar', and 'varios de los municipios abastecidos por la entidad cuentan con acceso a "
     "aguas subterráneas de las masas de agua Plana de València Norte, Terciarios de Chiva-Montserrat, Llíria - Casinos, "
     "Plana de València Sur, Alfaris-La Escala y Las Pedrizas'. EMSHI's own page: 'Todos los recursos hídricos captados por "
     "la EMSHI proceden de aguas superficiales, preservando con ello los acuíferos' "
     "(https://www.emshi.gob.es/que-hacemos/competencias). The 'Municipio / Núcleos atendidos' list is the 51 members, and "
     "the plan's own table 'Demanda urbana por UDU y por origen' (Tabla 2, from the PH 2023) gives its urban demand unit "
     "U4070 'Abastecimientos de la EMSHI' 114,31 hm³ of surface water against 22,52 hm³ of groundwater of a total of 136,83 "
     "hm³, i.e. 83,5% surface, so the municipal wells SINAC also lists for the members are a minor, unquantified share. "
     "Utility-level (confidence low)",
     CHJ_PES))

# Dénia: "en su mayor parte" groundwater of Ondara-Dénia, the rest a direct intake on the río Molinell.
OPERATOR_MEMBERS["CH Júcar PES 2026 - Dénia"] = (
    set(["03063"]),
    ("Groundwater", 2026,
     "CH Júcar, Plan Especial de Sequía 2026, anejo 11, ficha 'Dénia': 'La demanda tiene una fuerte componente estacional y "
     "se abastece en su mayor parte de recursos subterráneos de la masa de agua subterránea Ondara-Denia. El resto proviene "
     "de una toma de agua directa sobre el río Molinell'. 'En su mayor parte' is the majority wording of the reading rules; "
     "the ficha's intake table holds nine wells and the single river intake. Utility-level",
     CHJ_PES))

# Mancomunidad de Calpe, Murla y Vall de Laguart - Pozo Lucifer: "casi exclusivamente" groundwater.
OPERATOR_MEMBERS["CH Júcar PES 2026 - Pozo Lucifer"] = (
    set("03047 03091 03137".split()),
    ("Groundwater", 2026,
     "CH Júcar, Plan Especial de Sequía 2026, anejo 11, ficha 'Mancomunidad de Calpe, Murla y Vall de Laguart - Pozo "
     "Lucifer': 'El sistema se abastece casi exclusivamente de aguas subterráneas provenientes, en su mayor parte, de la "
     "masa de agua Mediodía, y, en menor medida, de las masas de agua Gorgos y Depresión de Benissa. El volumen restante de "
     "su suministro, casi residual, proviene de manantiales' — and springs count as groundwater. Its intake table is the "
     "Lucifer well field plus two small springs. Utility-level",
     CHJ_PES))

# Mutxamel: the ficha states the supply is groundwater; desalination is only "la posibilidad de acceder".
OPERATOR_MEMBERS["CH Júcar PES 2026 - Mutxamel"] = (
    set(["03090"]),
    ("Groundwater", 2026,
     "CH Júcar, Plan Especial de Sequía 2026, anejo 11, ficha 'Mutxamel': 'El municipio de Mutxamel … se abastece de "
     "recursos subterráneos procedentes de las masas de agua Villena-Beneixama, Sierra Lácera, Sierra del Cid, Peñarrubia, "
     "Jumilla-Villena, Argüeña - Maigmó y Bajo Vinalopó. Dispone también de la posibilidad de acceder a recursos de "
     "desalinización provenientes de la IDAM de Mutxamel' — a possibility, not the base resource. Utility-level",
     CHJ_PES))

# Murcia (CH Segura): the basin plan's Tabla 62 assigns each municipality to an MCT demand unit and Tabla 75 gives the
# water rights held by anyone other than the MCT in that unit: UDU 5 'MCT-Lorca-Águilas' has 584 m³/year against a demand
# of 20,88 hm³ (Tabla 74), i.e. the unit's water is the MCT's. The MCT's 2025 mix then gives the kind.
OPERATOR_MEMBERS["CHS PHDS UDU 5 MCT-Lorca-Águilas + MCT 2025 mix"] = (
    set("30001 30006 30008 30023 30030 30033 30039".split()),
    ("Surface water", 2025,
     "CH Segura, Plan Hidrológico 2022-2027, anejo 3 'Usos y demandas', Tabla 62: UDU 5 'MCT-Lorca-Águilas' is 'Águilas, "
     "Aledo, Alhama de Murcia, Librilla, Lorca, Puerto Lumbreras y Totana'; the plan's Tabla 75 gives the water rights held "
     "by anyone other than the MCT in that unit as 584 m³/year against a demand of 20,88 hm³ (Tabla 74), so the unit's "
     "water is the MCT's. The MCT's own Plan Especial de Sequía 2026, anexo V, fichas 'Alhama de Murcia' and 'Totana' state "
     "'Abastecido por la Mancomunidad Canales del Taibilla, MCT' and list only the MCT's resources (" + CHS_PES + "); " +
     MCT_2025_SPLIT +
     ", so about 62,5% of the water reaching these municipalities is surface. Utility-level: no per-municipality share is "
     "published, so low confidence",
     CHS_A03))

# The same fichas for the two members whose SINAC page carries no intake row at all: the system's own ficha is then the
# evidence.
SYSTEM_NO_INTAKES["46152"] = (
    "Surface water", 2026,
    "CH Júcar, Plan Especial de Sequía 2026, anejo 11, ficha 'Entidad Metropolitana de Servicios Hidráulicos (EMSHI)': 'La "
    "ETAP de La Presa toma recursos del río Turia y el canal Júcar - Turia … la ETAP de El Realón, toma recursos del río "
    "Júcar', and its 'Municipio / Núcleos atendidos' list names Llocnou de la Corona; EMSHI states that 'Todos los recursos "
    "hídricos captados por la EMSHI proceden de aguas superficiales' "
    "(https://www.emshi.gob.es/que-hacemos/competencias). The municipality's SINAC page carries no intake row, so the "
    "system's own statement is the evidence (utility-level)",
    CHJ_PES)
SYSTEM_NO_INTAKES["03091"] = (
    "Groundwater", 2026,
    "CH Júcar, Plan Especial de Sequía 2026, anejo 11, ficha 'Mancomunidad de Calpe, Murla y Vall de Laguart - Pozo "
    "Lucifer': 'El sistema se abastece casi exclusivamente de aguas subterráneas provenientes, en su mayor parte, de la "
    "masa de agua Mediodía … El volumen restante de su suministro, casi residual, proviene de manantiales', and its "
    "'Municipio / Núcleos atendidos' list names Murla. The municipality's SINAC page carries no intake row, so the system's "
    "own ficha is the evidence (utility-level)",
    CHJ_PES)


# Sixteenth pass (2026-12-14): Asturias. The Principado's Plan Director de Abastecimiento 2020-2030 (November 2021) lists
# the 81 main municipal supply systems, one per concejo (four for Siero), with the "Naturaleza recurso" of each: "Manantial",
# "Superficial", "Mixta", or the same plus "-CADASA" where the council also takes the consortium's water. Springs count as
# groundwater (CONTRIBUTING.md), so "Manantial" is Groundwater and "Superficial" (and "Superficial-CADASA", surface in both
# parts) is Surface water; "Mixta" and "Manantial-CADASA" have no majority and are not used. Regional plan, so utility-level
# and low confidence.
PLAN_ASTURIAS = ("https://medioambiente.asturias.es/documents/646140/0/Versi%C3%B3n+Final+Plan+Director+Abastecimiento."
                 "pdf/60a1d7e5-5c54-99af-5c00-16e64bcd9fa6")
_AST = ("Principado de Asturias, Plan Director de Abastecimiento 2020-2030 (noviembre 2021), tabla de los 81 sistemas "
        "principales de abastecimiento municipales ('12.5.4', columna 'Naturaleza recurso'): ")
AST_MANANTIAL = (
    "Groundwater", 2021,
    _AST + "the main supply system of this concejo is typed 'Manantial', i.e. spring water, which counts as groundwater "
    "(CONTRIBUTING.md). Utility-level: the SINAC networks of the concejo also list small wells or river intakes, which the "
    "plan does not count as the system's resource",
    PLAN_ASTURIAS)
AST_SUPERFICIAL = (
    "Surface water", 2021,
    _AST + "the main supply system of this concejo is typed 'Superficial' (or 'Superficial-CADASA', whose two parts — the "
    "council's surface intake and the CADASA reservoirs of Tanes and Rioseco — are both surface water), so the water it "
    "distributes is river or reservoir water. Utility-level: the springs and wells the SINAC networks also list are the "
    "small rural supplies, which the plan does not count as the system's resource",
    PLAN_ASTURIAS)
OPERATOR_MEMBERS["Plan Director de Abastecimiento de Asturias - Manantial"] = (
    set("33001 33010 33036 33038 33055 33058 33072 33029 33050 33064 33048 33078".split()), AST_MANANTIAL)
OPERATOR_MEMBERS["Plan Director de Abastecimiento de Asturias - Superficial"] = (
    set("33011 33026 33041 33070 33017 33027".split()), AST_SUPERFICIAL)
# The same plan for the concejos whose SINAC page carries no intake row at all.
for _ine in "33001 33010 33038 33058 33072 33029 33050 33064 33048 33078".split():
    SYSTEM_NO_INTAKES[_ine] = AST_MANANTIAL
SYSTEM_NO_INTAKES["33027"] = AST_SUPERFICIAL
# Ribera de Arriba: the plan types its system's resource as 'Suministro Oviedo', and Oviedo's own ficha in the CH
# Cantábrico annex gives 16,14 hm³ of spring water of a 23,01 hm³ demand (see the Oviedo rule above).
SYSTEM_NO_INTAKES["33057"] = (
    "Groundwater", 2021,
    _AST + "the main supply system of this concejo is 'Soto de Ribera', whose 'Naturaleza recurso' is 'Suministro Oviedo', "
    "i.e. it is supplied from Oviedo's system; that system's own ficha in the CH Cantábrico drought plan gives the Aramo "
    "canal springs 16,14 hm³ against a demand of 23,01 hm³, about 70% groundwater (" + CHC_OCCIDENTAL + "). The "
    "municipality's SINAC page carries no intake row, so the plan is the evidence (utility-level)",
    PLAN_ASTURIAS)


# Seventeenth pass (2026-12-14): the two MCT towns whose CH Júcar ficha the sixteenth pass had not read, and the three
# systems whose own ficha says that surface and groundwater are about equal. CONTRIBUTING.md: "Use Mixed only when the
# source gives shares with no kind above 50%, or says both are about equal", so a 53-56% edge in the plan's volume table
# against a ficha that describes the same split as "similar" is not a clear majority.
OPERATOR_MEMBERS["CH Júcar PES 2026 - Aspe y Santa Pola (MCT)"] = (
    set("03019 03121".split()),
    ("Surface water", 2025,
     "CH Júcar, Plan Especial de Sequía 2026, anejo 11, fichas 'Aspe' and 'Santa Pola' (the same sentence with each "
     "municipality as the subject): 'El municipio se abastece exclusivamente de recursos procedentes de la Mancomunidad de "
     "Canales del Taibilla', and neither ficha's intake table holds a source of the municipality's own; " + MCT_2025_SPLIT +
     ", so about 62,5% of the water that reaches them is continental surface water. Aspe had been left out of the fifteenth "
     "pass because the MCT's own 'Zona Geográfica' page describes its incorporation as 'parcialmente'; the basin plan's "
     "ficha reads the whole municipality and says it is exclusive. Utility-level: no per-municipality share is published, "
     "so low confidence",
     CHJ_PES))
OPERATOR_MEMBERS["CH Júcar PES 2026 - Consorcio de Aguas de la Marina Baja"] = (
    set("03018 03094 03139".split()),
    ("Mixed", 2026,
     "CH Júcar, Plan Especial de Sequía 2026, anejo 11, ficha 'Consorcio de Aguas de la Marina Baja': 'Se trata de un "
     "sistema complejo que presenta una alta integración de recursos de variado origen, superficial y subterráneo … En "
     "periodo de normalidad se estima que su demanda se satisface de forma similar entre recursos de aguas superficiales y "
     "recursos subterráneos', and 'un complejo sistema donde interrelacionan los recursos superficiales y los recursos "
     "subterráneos en proporciones casi similares'. The plan's own table 'Demanda urbana por UDU y por origen' (Tabla 2) "
     "gives its urban demand unit U8010 'Abastecimientos del Consorcio de Aguas de la Marina Baja' 10,56 hm³ of surface "
     "water against 9,38 hm³ of groundwater, 53% / 47% of 19,94 hm³: the two kinds are about equal and neither is clearly "
     "above half. Its 'Municipio / Núcleos atendidos' list names Altea, la Nucia and Villajoyosa among the eight members. "
     "Utility-level: the towns' own wells and springs are not quantified, so low confidence",
     CHJ_PES))
OPERATOR_MEMBERS["CH Júcar PES 2026 - Teruel"] = (
    set(["44216"]),
    ("Mixed", 2026,
     "CH Júcar, Plan Especial de Sequía 2026, anejo 11, ficha 'Teruel': 'El sistema se abastece en proporciones similares a "
     "partir de recursos superficiales procedentes del embalse del Arquillo de San Blas y de recursos subterráneos de las "
     "masas de agua Hoya de Alfambra, Arquillo y Hoya de Teruel'; the plan's table 'Demanda urbana por UDU y por origen' "
     "(Tabla 2) gives its urban demand unit U4015 'Abastecimiento de Teruel' 2,18 hm³ of surface water against 1,72 hm³ of "
     "groundwater of 3,90 hm³ (56% / 44%), so no kind is clearly above half. Utility-level: the SINAC networks carry one "
     "river intake and seven boreholes, which the ficha does not quantify separately",
     CHJ_PES))


# The Ribera del Júcar system: its ficha states the system is supplied "principalmente" from the Júcar system and "en menor
# medida" from three aquifers, and points out which members have wells of their own — "Además, los municipios de Algemesí,
# Alzira y Carcaixent disponen de pozos propios". Those three are left out (that is what pulls the plan's own table U5080 to
# 10,09 hm³ of groundwater against 6,51 hm³ of surface water); for the rest, the system's water is the majority surface
# water, and one member (Polinyà de Xúquer) has no SINAC intake row, so the ficha is its evidence.
RIBERA_JUCA = (
    "CH Júcar, Plan Especial de Sequía 2026, anejo 11, ficha 'Comunidad de Usuarios de la Ribera del Júcar': 'El sistema se "
    "abastece, principalmente, de aguas superficiales provenientes del sistema Júcar y, en menor medida, de las masas de "
    "agua subterránea de Plana de Valencia Sur y Sierra de las Agujas. A través del Canal Júcar-Turia se suministra a la "
    "planta potabilizadora de la ETAP de la Ribera. Además, los municipios de Algemesí, Alzira y Carcaixent disponen de "
    "pozos propios.' 'Principalmente' is a majority (CONTRIBUTING.md, 'How to read the source's words'). Algemesí, Alzira "
    "and Carcaixent are left out because the ficha gives them wells of their own, which is also why the plan's table "
    "U5080 'Abastecimientos de la Comunidad de Usuarios de la Ribera del Júcar' shows 6,51 hm³ of surface water against "
    "10,09 hm³ of groundwater. Its 'Municipio / Núcleos atendidos' list names this municipality. Utility-level: the "
    "system's minor groundwater is not quantified, so low confidence")
OPERATOR_MEMBERS["CH Júcar PES 2026 - Comunidad de Usuarios de la Ribera del Júcar"] = (
    set("46008 46098 46105 46123 46125 46155 46215 46235 46197".split()),
    ("Surface water", 2026, RIBERA_JUCA, CHJ_PES))
SYSTEM_NO_INTAKES["46197"] = ("Surface water", 2026, RIBERA_JUCA, CHJ_PES)


# Eighteenth pass (2026-12-14). Two municipalities whose SINAC networks carry several kinds and no operator statement.
#
# Siero: the previous pass left it blank because three weightings disagreed. The municipality's own supply master plan
# (Estudio técnico de diagnóstico y necesidades de inversión de los sistemas de abastecimiento, February 2024) resolves the
# weighting: nine tenths of the municipality's water is bought from CADASA, whose Zona Central is fed "por dos orígenes de
# recursos superficiales (embalses de Tanes y Rioseco)" (CH Cantábrico PES 2026). It also reproduces the Principality's
# balance: 5,59 hm³ of a 5,95 hm³ demand from the central system and 0,36 hm³ of the municipality's own resources.
SIERO_PLAN = ("https://www.ayto-siero.es/descarga/546/planes-de-obra-publica/20277/"
              "41118i0k5-plan-director-de-abastecimiento-del-ayuntamiento-de-siero.pdf")
MUNICIPAL_STATEMENT["33066"] = (
    "Surface water", 2024,
    "Estudio técnico de diagnóstico y necesidades de inversión de los Sistemas de Abastecimiento de Agua y Saneamiento del "
    "Ayuntamiento de Siero, §11 'Balance hídrico en el municipio de Siero': 'El suministro desde la red de CADASA abastece "
    "aproximadamente a un 90% del Municipio de Siero, siendo el 10% restante el debido a las Cooperativas existentes y "
    "Zonas de Abastecimiento de menor entidad'; and, quoting the Principado's Plan Director de Abastecimiento 2020-2030, "
    "'una demanda total de 5,95 Hm3/año cubierta por 0,36 Hm3 de recursos propios y 5,59 Hm3 procedentes del sistema "
    "central'. CADASA's Zona Central is fed 'por dos orígenes de recursos superficiales (embalses de Tanes y Rioseco)' and "
    "the río Narcea only in emergencies (" + CHC_OCCIDENTAL + "). The plan's own text warns that the exact share of the "
    "remaining tenth is unknown ('se desconoce el porcentaje exacto debido a la falta de contadores'), which is why the "
    "statement overrides the SINAC intake counts, where the small village networks with springs and the Bergueres borehole "
    "weigh more than they do in the volumes. The municipality's plan, so not utility-level",
    SIERO_PLAN)

# Santander: the CH Cantábrico ficha names the three zones (San Martín de Toranzo-La Molina, río Pas, río Pisueña) but its
# volume column is not additive, so no share can be computed from it. The Ayuntamiento's own emergency plan (PEMUSAN,
# November 2024) describes the service's origin directly, and the ficha types every ordinary intake of the system as
# "Superficial" (the four La Molina springs included; the only "Subterránea" intakes are the seven PP wells, which IGME
# records as not pumped since November 2006).
# Melilla: the Guadiana/Guadalquivir basin plan for its single-municipality demarcation states that desalinated water has
# become the main source of the urban supply. Every previous pass left it blank because the MITECO follow-up report gives
# 49% desalinated in 2021 and 53% in 2018; the plan approved for 2022-2027 reads the current situation, not that year.
# Chiclana de la Frontera: the town's own drought-risk plan (Chiclana Natural, the municipal water company) says where the
# water comes from and puts the four municipal wells on emergency duty only — the pass that typed the other CAZG towns had
# read the CAZG's own pages, which do not settle Chiclana because it buys only part of its water (35 m3/inhab/yr).
CHICLANA_NATURAL = ("https://chiclananatural.com/wp-content/uploads/Transparencia/Plan_de_Gestion_de_Riesgo_por_Sequia.pdf")
MUNICIPAL_STATEMENT["11015"] = (
    "Surface water", 2024,
    "Chiclana Natural (empresa pública municipal), Plan de Gestión del Riesgo por Sequía, §10 'El sistema de abastecimiento "
    "de Chiclana': 'Chiclana de la Frontera se encuentra dentro del área de abastecimiento del CAZG, constituido por 16 "
    "municipios que se abastecen de los embalses de Guadalcacín y Hurones'; the town's four wells 'son de interés para su "
    "posible uso de forma excepcional en caso de emergencia' and 'la explotación de éstos solo tendrá lugar en situaciones "
    "puntuales y en caso de escenarios de sequía severos' (the plan's table of volumes shows 7,5 hm³ bought from the CAZG "
    "against zero extracted from the wells in 2001 and 2002). Emergency sources do not count (CONTRIBUTING.md), so the "
    "whole ordinary supply is the consortium's reservoir water: Chiclana Natural bought 7.080.550 m³ from the CAZG in "
    "2019 (https://www.chiclana.es/noticias/detalle-noticia/chiclana-natural-reduce-las-perdidas-de-agua-por-averias-"
    "fugas-y-fraude-un-238). The municipality's own plan, so not utility-level",
    CHICLANA_NATURAL)
MELILLA_PH = ("https://www.miteco.gob.es/content/dam/miteco/es/agua/temas/planificacion-hidrologica/"
              "PH%20Melilla-%20Digital.pdf")
MUNICIPAL_STATEMENT["52001"] = (
    "Desalinated seawater", 2023,
    "Confederación Hidrográfica del Guadalquivir / MITECO, Plan Hidrológico de la Demarcación Hidrográfica de Melilla "
    "2022-2027, resumen divulgativo (2023): 'La planta desaladora de ósmosis inversa, que se encuentra en funcionamiento "
    "desde el 2007, aporta 7 hm³/año de agua desalada a los depósitos de distribución urbana. Los recursos desalados han "
    "pasado a ser la principal fuente de suministro para el consumo urbano, sustituyendo a las aguas subterráneas que, no "
    "obstante, mantienen su carácter estratégico como reserva para asegurar la garantía de suministro en circunstancias "
    "desfavorables'. 'The main source' is a majority (CONTRIBUTING.md, 'How to read the source's words'), and the "
    "groundwater is described as a reserve. The demarcation has a single municipality, so the statement is the "
    "municipality's own. The SINAC networks' twelve boreholes are the reserve the plan mentions",
    MELILLA_PH)
SANTANDER_PEM = "https://www.santander.es/sites/default/files/cuerpo_pemusan_vigente_noviembre_2024.pdf"
IGME_PAS = "http://info.igme.es/SidPDF/164000/879/164879_0000001.pdf"
SYSTEM_NO_INTAKES["39075"] = (
    "Surface water", 2024,
    "Ayuntamiento de Santander, Plan de Emergencias Municipal (PEMUSAN), November 2024, 'Riesgo por anomalías en "
    "suministro de servicios básicos': 'Suministro de agua. Realizado por la compañía de titularidad municipal AQUALIA "
    "(Privatizada). Procede de los ríos Pas y Pisueña. La capacidad total de captación es de 1.968 l/s'; of that capacity "
    "the ficha of the CH Cantábrico drought plan assigns 650 l/s to the río Pas at El Soto and 760 l/s to the río Pisueña "
    "at La Penilla, and it types every ordinary intake of the system as 'Superficial' — the four manantiales de La Molina "
    "included, captured as they are by azudes on the rivers they form; the only intakes it types 'Subterránea' are the "
    "seven sondeos PP, and IGME's 'Investigación hidrogeológica en el valle del Pas' (2012) records that 'no se extrae agua "
    "desde noviembre de 2006'. Emergency sources do not count (CONTRIBUTING.md). SINAC carries no intake row for Santander, "
    "so the municipality's own plan is the evidence",
    SANTANDER_PEM)


# Nineteenth pass (2026-12-14). Alicante: Aguas Municipalizadas de Alicante E.M. (AMAEM) publishes, on its open-data portal,
# the volumes it receives each month by origin — "Agua suministrada origen MCT" (the Taibilla bulk supplier), "Agua
# suministrada origen subterráneo" (its Villena and Vinalopó wells) and "Agua desalinizadora origen IDAM Mutxamel". 2024:
# 25.164.423 + 9.072.397 + 7.434.860 m³ = 41.671.680 m³, i.e. 60,4% MCT, 21,8% groundwater and 17,8% desalinated; 2025
# (January–October): 22.318.122 + 8.222.271 + 5.080.650 m³ = 35.621.043 m³, i.e. 62,7% / 23,1% / 14,3%. The MCT's own 2025
# mix is 62,5% continental surface water and 37,5% desalinated (MCT_2025), so AMAEM's supply is about 39% surface, 38%
# desalinated and 23% groundwater — no kind above half, which CONTRIBUTING.md types "Mixed" ("the source gives shares with
# no kind above 50%"). The four towns keep the same SINAC intake set (6 río/embalse/canal, 1 lago, 5–6 costera/mar/puerto,
# 18 pozos entubados, 1 manantial), so they draw on the one system the series describe. Petrer and Monforte del Cid, the
# other two towns AMAEM runs, are wholly groundwater (their networks carry only Pozos Entubados) and stay Groundwater.
AMAEM_OPEN_DATA = "https://datosabiertos.aguasdealicante.es/dataset/agua-suministrada-origen-mct"
OPERATOR_MEMBERS["AMAEM (Aguas de Alicante) - volumes by origin 2024/2025"] = (
    set("03014 03050 03119 03122".split()),
    ("Mixed", 2025,
     "Aguas Municipalizadas de Alicante E.M. (AMAEM), open-data portal, the monthly series of the water it receives by "
     "origin — 'Agua suministrada origen MCT' (m³), 'Agua suministrada origen subterráneo' (m³, 'Agua producida origen "
     "subterráneo por la empresa') and 'Agua desalinizadora origen IDAM Mutxamel' (m³): 2024 adds up to 25.164.423 m³ from "
     "the MCT, 9.072.397 m³ of groundwater and 7.434.860 m³ from the Mutxamel plant, 60,4% / 21,8% / 17,8% of 41.671.680 "
     "m³; 2025 (January–October) to 22.318.122 / 8.222.271 / 5.080.650 m³, 62,7% / 23,1% / 14,3% of 35.621.043 m³. "
     + MCT_2025_SPLIT.replace("the MCT's Memoria de Gestión del Servicio 2025", "The MCT's Memoria de Gestión del Servicio 2025")
     + ". With that mix AMAEM's supply is about 39% surface water, 38% desalinated seawater and 23% groundwater: no kind "
     "is above half, so the municipality is Mixed, not Groundwater (its 18 boreholes) nor Surface water (the MCT). Its "
     "SINAC networks carry the same intake set in all four towns (6 Río/Embalse/Canal, 1 Lago, 5–6 Costera/Mar/Puerto, 18 "
     "Pozo Entubado, 1 Manantial), so they draw on the one system the series describe. Utility-level, low confidence: the "
     "series are company-wide (the portal's spatial coverage is 'Alacant/Alicante') and no per-municipality volume is "
     "published; the aggregate also carries the wholly-groundwater systems of Petrer and Monforte del Cid, and re-basing "
     "for those two leaves about 42% surface, 40% desalinated and 18% groundwater — still no majority",
     AMAEM_OPEN_DATA))

# El Ejido: the 2012 PGOU balance ("esta demanda se ve satisfecha en un 100% por recursos procedentes del Acuífero Inferior
# del Campo de Dalías") is superseded — the Campo de Dalías desalination plant now feeds the town through the Balerma and
# San Rafael intakes — but the town's own Plan de Emergencia por Sequía (March 2024, approved by the plenary in October 2024)
# quantifies both sources as they stand: desalinated water is capped at "2,2-2.4 Hm3 año" by the existing connections (85 l/s at the Balerma and San
# Rafael intakes, against the 7,5 hm³/year assigned to the municipality) while the western lower aquifer wells deliver
# "unos 6 Hm3 al año (190 l/s)", i.e. about 71% groundwater. The Junta de Andalucía's "Garantía de Abastecimiento en Alta
# de Agua Desalada" works (12 núcleos, 85% executed in September 2026, completion in the first quarter of 2027) will move
# that balance; the plan is the latest statement of the current one.
EJIDO_PEM = ("https://transparencia.elejido.es/wp-content/uploads/files/TablonEdictos/opublicas/"
             "Anexo_1%20_idanuncio_4257.pdf")
MUNICIPAL_STATEMENT["04902"] = (
    "Groundwater", 2024,
    "Ayuntamiento de El Ejido, Plan de Emergencia por Sequía (exp. 2576_2022, March 2024, approved by the plenary in "
    "October 2024), §4 'Captaciones': the municipality has 'captaciones de agua para abastecimiento urbano de dos orígenes "
    "diferentes; aguas subterráneas y aguas desaladas'; §6 'Análisis de los recursos disponibles': of the desalinated water, "
    "'el ayuntamiento de El Ejido está tramitando una concesión de 7,5 Hm3 de agua desalada … aunque con las "
    "infraestructuras disponibles no se pueden aducir más de 2,2-2.4 Hm3 año, con un caudal máximo en continuo de 85 "
    "litros/segundo (50 Toma de Balerma y 35 Toma de San Rafael)', while the municipal wells of the acuífero inferior "
    "occidental 'representan en la actualidad … unos 6 Hm3 al año (190 l/s)'. Six of 8,2–8,4 hm³ is 71–73% groundwater, a "
    "clear majority, and the plan adds that the nuclei supplied exclusively with groundwater are 'El Ejido, Santa María "
    "del Águila, Las Norias, San Agustín y San Silvestre … y en menor medida la zona oriental del Almerimar' (only Balerma, "
    "Guardias Viejas and Matagorda are '100% desalada'). The 2012 PGOU's '100% acuífero' balance is superseded and the "
    "desalination works of 2026 are not finished, so this is the current split. The municipality's own plan, so not "
    "utility-level; medium confidence because it reads capacities rather than metered abstraction",
    EJIDO_PEM)


# Twenty-first pass (2026-12-14). The basin plans' remaining fichas were read (CHT anexo III, CHD PES 2024 anexo VI and
# the CHE anexo VI): every system of the Tajo, Duero and Ebro plans that names a municipality still blank had already been
# applied, except the Béjar ficha, which says that only Béjar and Fuentes de Béjar take the Navamuño reservoir as their
# only source. The other rows below come from municipal pages read one by one.
ARUCAS = ("https://www.arucas.org/modules.php?mod=portal&file=ver_gen&id=T1RVME1BPT0=")
MUNICIPAL_STATEMENT["35006"] = (
    "Desalinated seawater", 2025,
    "Ayuntamiento de Arucas, 'Arucas recupera más de 73 millones de litros de agua en 2025': 'El origen de este recurso es "
    "mixto, por un lado, la principal fuente de suministro es la desaladora de Punta Camello, que abastece el 85 por ciento "
    "de agua que se consume en el municipio; y el 15 por ciento restante se distribuye hacia las zonas altas y de "
    "medianías, procedente de pozos y galerías de terceros'. A stated 85% share, and the SINAC networks carry the "
    "'Costera/Mar/Puerto' intakes of the plant. The municipality's own page, so not utility-level",
    ARUCAS)
AMES = ("https://www.concellodeames.gal/es/avisos/o-vertido-no-rio-sar-non-afecta-captacion-de-auga-potable-para-"
        "consumo-domestico")
MUNICIPAL_STATEMENT["15002"] = (
    "Surface water", 2025,
    "Concello de Ames, notice of 17 October 2025 on the Sar spill: 'O Concello de Ames informa de que o vertido no río Sar "
    "non afecta á auga de consumo doméstico, xa que a captación de auga faise no río Tambre' — the municipality's drinking-"
    "water capture is on the Tambre, not on the Sar. The municipality's own notice, so not utility-level; the two springs "
    "of its SINAC pages (Manantial) are village sources the notice does not quantify, so the confidence is medium",
    AMES)
VILAGARCIA = ("https://diariodearousa.elidealgallego.com/vilagarcia/2026-10-15/el-embalse-de-castroagudin-se-encuentra-"
              "solo-al-6-de-su-ocupacion-885134.html")
MUNICIPAL_STATEMENT["36060"] = (
    "Surface water", 2026,
    "Diario de Arousa, 15 October 2026, on the Umia system: 'Cabe recordar que Vilagarcía capta la mayor parte de su agua "
    "del Umia desde la tubería de Baión, mientras que el resto de la comarca de O Salnés lo hace desde la de Pontearnelas'. "
    "'La mayor parte' is a majority (CONTRIBUTING.md, 'How to read the source's words'); the town's own capture concession "
    "on the río Umia at Baión is the one it asked Augas de Galicia to renew in June 2026 "
    "(https://www.farodevigo.es/arousa/2026/06/19/vilagarcia-solicita-augas-galicia-renovacion-131608885.html). Medium "
    "confidence: the local paper, not the operator",
    VILAGARCIA)
LEREZ = ("https://www.diariodepontevedra.es/pontevedra/cuanta-agua-consumen-concellos-que-beben-rio-lerez/"
         "202607101002331458331.html")
MUNICIPAL_STATEMENT["36026"] = (
    "Surface water", 2026,
    "Diario de Pontevedra, 10 July 2026, on the supply system Veolia runs for Pontevedra and the ría: 'el sistema que "
    "abastece a Pontevedra y a los concellos de la ría tiene dos fuentes: el embalse de O Pontillón do Castro, que se nutre "
    "del río Rons y al que solo se recurrirá si hay peligro de desabastecimiento, y el río Lérez'; of the 9,1 hm³ it "
    "supplied in 2025, 'Le siguieron Marín (1.935.304 metros cúbicos)' after Pontevedra. The system names Marín as served "
    "(utility-level, low confidence); its two SINAC springs are village sources the article does not quantify",
    LEREZ)
MUNICIPAL_STATEMENT["37139"] = (
    "Surface water", 2024,
    "CHT (Confederación Hidrográfica del Tajo), Plan Especial de Sequía 2026, anexo III, ficha 'Mancomunidad del embalse de "
    "Béjar': 'La situación de los 23 municipios salmantinos integrados es dispar: sólo dos municipios tienen al embalse de "
    "Navamuño como única fuente de suministro (Béjar y Fuentes de Béjar), el resto de municipios dividen el suministro "
    "ordinario de su demanda entre el embalse de Navamuño y sus fuentes propias, en proporciones variadas'. A source that "
    "says the reservoir is the municipality's only supply overrides the wells and springs its SINAC pages list",
    CHT_PES)

# Twenty-second pass (2026-12-14). The CHG's PES 2026 also publishes, in anexo IX, one ficha per supply system over 20,000
# inhabitants with the volume assigned to each source; for systems whose water is (almost) all one kind and whose
# municipalities the ficha names, that is the per-municipality split the anexo IV table does not give. And the
# Comunidad de Usuarios del Embalse de Montoro (Ciudad Real) states the origin of the five municipalities it supplies.
OPERATOR_MEMBERS["CH Guadiana PES 2026 - Campo de Montiel"] = (
    set("13008 13090 13093".split()),
    ("Surface water", 2026,
     "CH Guadiana, Plan Especial de Sequía 2026, anexo IX 'Fichas de sistemas de abastecimiento de más de 20.000 "
     "habitantes', ficha 'Sistema de abastecimiento de Campo de Montiel': '1. Embalse de La Cabezuela en el río Jabalón, con "
     "volumen de 1,08 hm3/año. 2. Sondeos fuera de masa en la UTE 4, con volumen de 0,07 hm3/año' — 93,9% of the water "
     "allocated to the system is the reservoir, and its 'Municipio / Núcleos atendidos' list names Albadalejo, Alcubillas, "
     "Almedina, Cózar, Pozo de la Serna, Puebla del Príncipe, Santa Cruz de los Cañamos, Villamanrique and Villanueva de los "
     "Infantes. The anexo IV row of each of these three municipalities mixes the reservoir with 'Sondeo (fuera de masa)', so "
     "the ficha's volume split is what decides. Utility-level (confidence low): the pozos SINAC also lists for them are not "
     "quantified by any source. Cózar is left out because its own anexo IV row gives it a sondeo as its only origin",
     GDN_PES))

PUERTOLLANO_IDS = ("https://www.aguasdepuertollano.com/documents/1831964/1833368/AGUAS_PUERTOLLANO_IDS+2021_DIGITAL.pdf/"
                   "a5c30448-a328-5d39-0c06-5e4a450a79f1")
PUERTOLLANO_POUM = "https://www.puertollano.es/wp-content/uploads/2017/07/02_anexo_i_memoria_de_infraestructuras.pdf"
OPERATOR_MEMBERS["AGUAS DE PUERTOLLANO"] = (
    set("13015 13026 13048 13055 13071".split()),
    ("Surface water", 2021,
     "Aguas de Puertollano (Sociedad Mixta Aguas de Puertollano, Aquona), Informe de Desarrollo Sostenible 2021: 'Los "
     "recursos hídricos disponibles en el municipio de Puertollano para el abastecimiento de agua potable tienen un único "
     "origen, el Embalse de Montoro, que mediante dos estaciones de bombeo capta el agua desde distintos niveles de "
     "profundidad'. The Ayuntamiento de Puertollano's PGOU (anexo I, memoria de infraestructuras, 2017) adds that the supply "
     "is managed jointly with Almodóvar del Campo, Mestanza, Hinojosas de Calatrava and Cabezarrubias del Puerto, and that "
     "the CHG's concession for the 'Comunidad de Usuarios Abastecimiento del Embalse de Montoro (integrada por los "
     "municipios de Puertollano, Almodóvar del Campo, Mestanza, Hinojosas de Calatrava y Cazarrubias del Puerto)' is 7,70 "
     "hm3/yr of surface water from that reservoir, distributed as Puertollano 83,00%, Almodóvar del Campo 7,60%, Mestanza "
     "3,97%, Cabezarrubias del Puerto 2,78% and Hinojosas de Calatrava 2,65% — the whole estimated demand of each member. "
     "Municipal operator for Puertollano; for the other four it is utility-level (confidence low), since the pozos SINAC "
     "also lists are not part of the concession and no source quantifies them",
     PUERTOLLANO_IDS))

# Balearic Islands (twenty-second pass): the Direcció General de Recursos Hídrics publishes, per municipality and year, the
# volume supplied from each origin in hm3 (Subterránea, Desalinizada, Superficial, Potabilizada, Indiferenciada). 2024 gives
# the split for all 67 municipalities of the islands, so it is a region-wide register: a kind above half of the volume
# supplied is the municipality's category (Potabilizada and Indiferenciada count in the denominator as unresolved, like the
# unresolved networks of SINAC). It agrees with the categories already on the map for almost every municipality and with the
# Observatori de l'Aigua's 2024 report on four of the five Eivissa municipalities; the five that it leaves blank (the three
# Mallorcan ones and the two big Eivissa ones) are the rows below.
BALEARIC = "https://www.caib.es/sites/aigua/es/abastecimiento_distribucian_potabilizacian/"
BALEARIC_SUPPLY = {
    # Mallorca
    "07005": ("Desalinated seawater", "subterránea 0,507 hm³, desalinizada 1,704 hm³ (77,1%), superficial 0 (Andratx)"),
    "07008": ("Surface water", "subterránea 0,206 hm³, superficial 0,232 hm³ (53,0%), desalinizada 0 (Binissalem)"),
    "07011": ("Desalinated seawater", "subterránea 5,208 hm³, desalinizada 7,408 hm³ (58,7%), superficial 0 (Calvià)"),
    # Eivissa
    "07026": ("Desalinated seawater", "subterránea 0,201 hm³, desalinizada 4,923 hm³ (96,1%), superficial 0 (Eivissa)"),
    "07046": ("Desalinated seawater",
              "subterránea 1,342 hm³, desalinizada 1,744 hm³ (56,5%), superficial 0 (Sant Antoni de Portmany)"),
    "07048": ("Desalinated seawater", "subterránea 0,961 hm³, desalinizada 4,313 hm³ (81,8%), superficial 0 (Sant Josep)"),
    "07050": ("Groundwater", "subterránea 0,379 hm³ (63,9%), desalinizada 0,214 hm³, superficial 0 (Sant Joan de Labritja)"),
    "07054": ("Groundwater", "subterránea 4,236 hm³ (74,5%), desalinizada 1,450 hm³, superficial 0 (Santa Eulària des Riu)"),
}

# CH Guadalquivir, Plan Especial de Sequía 2025 (October 2025), anexo 1 "Sistemas de Abastecimiento de más de 20.000
# habitantes": one ficha per supply system with the "Municipio / Núcleos atendidos", the population attended and an
# "Origen y tipo de recursos (hm3)" table that gives the volume assigned to each kind of resource. Where the table (or the
# ficha's own description) leaves one kind only, the system's water is of that kind, and it is the water of every
# municipality the ficha lists: the volume per inhabitant (80-91 m3/yr in all the systems used here) is the whole urban
# demand of the population attended, so the springs, wells and river intakes SINAC also lists for those municipalities are
# the villages' old sources. Applied only where the SINAC networks left the municipality unresolved and carry an intake of
# that kind; the 2025 plan reads like the CH Guadiana's anexo IV, so the note starts with "region-wide".
CHG_PES = "https://www.chguadalquivir.es/documents/10182/1623748/PES_Guadalquivir_Apendice1.pdf"
CHG_SYSTEMS = {
    "La Loma": (
        """23057 23048 23020 23085 23080 23046 23014 23074 23075 23088 23097 23095 23009 23092""".split(),
        ("Surface water", 2025,
         "'El origen del recurso es el embalse de Aguascebas y el bombeo desde el río Guadalquivir'; its origin table gives "
         "'Superficiales regulados 10 hm³' (Ordinario, Embalse) and no other kind (the two sondeos in the tail of the "
         "reservoir are emergency intakes), for a 'Población atendida' of 115.697 — the 15 municipalities it lists, Úbeda "
         "and Baeza among them",
         CHG_PES)),
    "Dañador": (
        """23029 23084 23062 23008 23025 23079 23063""".split(),
        ("Surface water", 2025,
         "'El origen del recurso es el embalse del Dañador y los bombeos desde el embalse de Guadalmena en situación de "
         "escasez'; its origin table gives 'Superficiales regulados 1,67 hm³' from that reservoir and no other kind, for a "
         "'Población atendida' of 20.984",
         CHG_PES)),
    "La Carolina-Vilches": (
        """23094 23024""".split(),
        ("Surface water", 2025,
         "'El origen del recurso procede de los embalses de La Fernandina, Guadalén y Giribaile'; its origin table gives "
         "'Superficiales regulados 1,92 hm³' from those reservoirs and no other kind, for a 'Población atendida' of 21.037",
         CHG_PES)),
    "Consorcio del Rumblar": (
        """23032 23021 23027 23049 23011 23039 23096 23903 23059 23061 23010 23005""".split(),
        ("Surface water", 2025,
         "'El origen del recurso es el embalse de Rumblar' and 'Todas las tomas del sistema dependen del mismo embalse "
         "principal, el de Rumblar' (the intakes at the Zocuenca azud and the dam feed the ETAP de Rumblar); its origin "
         "table gives 'Superficiales regulados 8,44 hm³' and no other kind, for a 'Población atendida' of 94.737 — "
         "Andújar and Bailén among the 12 municipalities",
         CHG_PES)),
    "Córdoba Sur": (
        """14038 14042 14040 14053 14057 14027 14017 14007 14019""".split(),
        ("Surface water", 2025,
         "the system's 'Subsistema Iznajar: un total de tres tomas del embalse de Iznajar … Es el principal y atiende al "
         "resto de la población del sistema', and its origin table gives 'Superficiales regulados 26,18 hm³' (procedencia "
         "'Embalse y manantiales') and no other kind, for a 'Población atendida' of 290.477. Baena and Castro del Río are "
         "in the Fuente Alhama subsystem — the plan's own table counts that water as superficial regulada too, and the "
         "operator (Emproacsa) calls the Sur system's water surface water, the reading that already types the other "
         "Fuente Alhama members",
         CHG_PES)),
    "Consorcio Huesna": (
        """41073""".split(),
        ("Surface water", 2025,
         "'El origen del recurso es el embalse del Huesna … El embalse es de uso exclusivo para abastecimiento humano'; its "
         "origin table gives 'Superficiales regulados 21,86 hm³' from that reservoir and no other kind, for a 'Población "
         "atendida' of 253.683",
         CHG_PES)),
    "Plan Écija": (
        """41078 41074""".split(),
        ("Surface water", 2025,
         "'El origen de los recursos procede de los embalses de Bembézar y Retortillo … En circunstancias normales la "
         "explotación recae sobre Bembezar durante la campaña de riego y de Retortillo el resto del año'; its origin table "
         "has a single row, 'Superficiales regulados … Embalses' (the volume cell is not filled), for a 'Población "
         "atendida' of 222.064. The only other intake is 'una toma de emergencia en el río Genil … que no forma parte de "
         "la alternativa razonable'",
         CHG_PES)),
    "Área Metropolitana Granada. Diefontes (Consorcio de la Vega)": (
        """18048 18115 18111 18079 18059 18158 18911 18153 18175 18022 18003 18127""".split(),
        ("Groundwater", 2025,
         "'La fuente principal de suministro para esta UDU es el Manantial de Deifontes (aprox. el 80%), junto con los RRPP "
         "de los que disponen algunos municipios para abastecer a aquellos núcleos de población que no están conectados al "
         "Sistema General'; the complementary sources are also groundwater ('Como fuente complementaria se usan los pozos "
         "de la Ronda Sur de Granada'), and the embalse de Colomera only 'puede recibir agua'. 'Población atendida' 129.611, "
         "the twelve municipalities it lists",
         CHG_PES)),
}
CHG_SYSTEM_MEMBERS = {lau: (name, rule) for name, (members, rule) in CHG_SYSTEMS.items() for lau in members}





class Fetcher:
    def __init__(self):
        self.s = requests.Session()
        self.s.headers["User-Agent"] = "research data collection (drinking-water sources by municipality)"
        self.s.get(f"{BASE}/informacionAbastecimientoActionEntrada.do", timeout=60)

    def post(self, path, data, cache):
        if cache.exists():
            return cache.read_text(encoding="utf-8")
        for attempt in range(4):
            try:
                time.sleep(DELAY)
                r = self.s.post(f"{BASE}/{path}", data=data, timeout=90)
                r.raise_for_status()
                r.encoding = r.encoding or "utf-8"
                cache.write_text(r.text, encoding="utf-8")
                return r.text
            except requests.RequestException as e:
                print("retry", path, data, e, flush=True)
                time.sleep(10 * (attempt + 1))
        return ""


def options(html):
    return [(v, re.sub(r"\s+", " ", t).strip()) for v, t in re.findall(r"<option value='(\d+)'>([^<]*)</option>", html)]


def fetch(only_provinces):
    CACHE.mkdir(parents=True, exist_ok=True)
    f = Fetcher()
    for ca in CCAA:
        for prov, _ in options(f.post("cargarComboProvinciasAction.do", {"id": ca}, CACHE / f"prov_{ca}.html")):
            if only_provinces and prov not in only_provinces:
                continue
            munis = options(f.post("cargarComboMunicipiosAction.do", {"id": prov}, CACHE / f"munis_{prov}.html"))
            print(f"province {prov}: {len(munis)} municipalities", flush=True)
            for muni, name in munis:
                html = f.post("informacionRedes.do", {"codComunidad": ca, "codProvincia": prov, "codMunicipio": muni,
                                                      "method": "Buscar", "provinciaMapa": ""},
                              CACHE / f"redes_{muni}.html")
                for red in sorted(set(re.findall(r"eleccionRedDistribucion\((\d+)\)", html))):
                    f.post("informacionAbastecimientoActionDetalleRed.do",
                           {"codMunicipio": muni, "codProvincia": prov, "idRed": red, "denMunicipio": name},
                           CACHE / f"red_{muni}_{red}.html")


def kind(label):
    s = label.lower()
    if any(k in s for k in SEA):
        return "Desalinated seawater"
    if any(k in s for k in GROUND):
        return "Groundwater"
    if any(k in s for k in SURFACE):
        return "Surface water"
    return None


def parse_red(html):
    block = html.split("Origen del Agua", 1)[1].split("</fieldset>", 1)[0] if "Origen del Agua" in html else ""
    intakes = [(lab.strip(), int(n)) for lab, n in re.findall(r'literalMsg">([^<]+?)\s*\((\d+)\)</label>', block)]
    sup = html.split("Suministro", 1)[1].split("</table>", 1)[0] if "Suministro" in html else ""
    pop = 0
    for row in re.findall(r"<tr[^>]*>(.*?)</tr>", sup, flags=re.S):
        cells = [re.sub(r"<[^>]+>|\s+", " ", c).strip() for c in re.findall(r"<td[^>]*>(.*?)</td>", row, flags=re.S)]
        if len(cells) >= 2 and re.fullmatch(r"[\d.]+", cells[1]):
            pop += int(cells[1].replace(".", ""))
    gestor = re.search(r"Gestor</td>\s*<td>(.*?)</td>", html, flags=re.S)
    return intakes, pop, re.sub(r"\s+", " ", gestor.group(1)).strip() if gestor else ""


def operator_rule(gestor, kinds, lau_id):
    """A statement applies only to a network that carries an intake of the kind it names (CONTRIBUTING.md); a statement
    that both kinds are about equal ("Mixed") applies to a network that carries both, since that is what it describes."""
    def fits(rule):
        return rule[0] in kinds or (rule[0] == "Mixed" and len(kinds - {None}) >= 2)
    for key, systems in OPERATOR_SYSTEMS.items():
        if key in gestor.upper():
            for members, rule in systems:
                if lau_id in members and fits(rule):
                    return key, rule
    for key, rule in OPERATOR_MAJORITY.items():
        if key in gestor.upper() and fits(rule):
            return key, rule
    for key, (members, rule) in OPERATOR_MEMBERS.items():
        if lau_id in members and fits(rule):
            return key, rule
    return None, None


def parse():
    rows, unknown = [], set()
    files = {}
    for red_file in CACHE.glob("red_*.html"):
        files.setdefault(red_file.stem.split("_")[1], []).append(red_file)
    for redes in sorted(CACHE.glob("redes_*.html")):
        muni = redes.stem.split("_")[1]
        weights, labels, gestores, rules, total = {}, [], set(), {}, 0
        supplied_kinds = set()
        for red_file in sorted(files.get(muni, [])):
            intakes, pop, gestor = parse_red(red_file.read_text(encoding="utf-8"))
            if not intakes:
                continue
            kinds = {kind(lab) for lab, _ in intakes}
            supplied_kinds |= kinds
            unknown |= {lab for lab, _ in intakes if kind(lab) is None}
            total += max(pop, 1)
            labels += [f"{lab} ({n})" for lab, n in intakes]
            gestores.add(gestor)
            if len(kinds) == 1 and None not in kinds:
                cat = kinds.pop()
            else:
                key, rule = operator_rule(gestor, kinds, f"{int(muni):05d}")
                if not rule:
                    weights["unresolved"] = weights.get("unresolved", 0) + max(pop, 1)
                    continue
                cat, rules[key] = rule[0], rule
            weights[cat] = weights.get(cat, 0) + max(pop, 1)
        typed = {k: v for k, v in weights.items() if k != "unresolved"}
        cat = None
        if typed:
            top, w = max(typed.items(), key=lambda kv: kv[1])
            cat = top if w > 0.5 * total else None
        basis = "SINAC networks: intake types, weighted by population served"
        if f"{int(muni):05d}" in MUNICIPAL_STATEMENT:
            rule = MUNICIPAL_STATEMENT[f"{int(muni):05d}"]
            key = ("CH Miño-Sil PES 2026" if "chminosil" in rule[3] else
                   "CHE PES 2026" if "chebro" in rule[3] else
                   "CARR 2026" if "larioja" in rule[3] else "municipal statement")
            cat, rules[key] = rule[0], rule
            basis = ("the supply system's own statement of origin (volumes), which overrides the SINAC intake counts"
                     if "chminosil" in rule[3] else
                     "the supply system's own statement of origin, which overrides the SINAC intake counts")
        elif f"{int(muni):05d}" in BALEARIC_SUPPLY:
            cat, detail = BALEARIC_SUPPLY[f"{int(muni):05d}"]
            rules = {"Govern de les Illes Balears - abastecimiento urbano 2024": (cat, 2024, "", BALEARIC)}
            basis = ("region-wide: Direcció General de Recursos Hídrics (Govern de les Illes Balears), 'Datos de suministro "
                     "urbano, consumos y pérdidas de agua por municipios' 2024 — the volume supplied from each origin is "
                     + detail + ", so " + cat.lower() + " is above half of the water supplied; the SINAC networks of the "
                     "municipality carry intakes of that kind (" + BALEARIC + ", 2024)")
        elif f"{int(muni):05d}" in GDN_ANEXO4 and gdn_kind(GDN_ANEXO4[f"{int(muni):05d}"][3]):
            vol, udu, name, origin = GDN_ANEXO4[f"{int(muni):05d}"]
            cat = gdn_kind(origin)
            rules = {"CH Guadiana PES 2026 - anexo IV": (cat, 2026, "", GDN_PES)}
            note = " (the Acueducto Tajo-Segura, i.e. surface water transferred from the Tajo)" if origin == "ATS" else ""
            basis = ("region-wide: CH Guadiana PES 2026, anexo IV 'Relación de demandas de agua de la demarcación' — the "
                     f"plan gives this municipality's whole urban demand ({vol} hm³/yr, demand unit '{udu}') the origin "
                     f"'{origin}'{note}, which overrides the SINAC intake counts (which mix the reservoir with the "
                     f"villages' own wells) ({GDN_PES}, 2026)")
        elif total == 0 and f"{int(muni):05d}" in SYSTEM_NO_INTAKES:
            rule = SYSTEM_NO_INTAKES[f"{int(muni):05d}"]
            source = ("CH Cantábrico PES 2026" if "chcantabrico" in rule[3] else
                      "CHT PES 2026" if "chtajo" in rule[3] else
                      "CHE PES 2026" if "chebro" in rule[3] else
                      "CH Júcar 2026" if "chj.es" in rule[3] else
                      "CH Segura 2026" if "chsegura" in rule[3] else
                      "Plan Director de Abastecimiento de Asturias" if "asturias.es" in rule[3] else
                      "Ayuntamiento de Santander" if "santander.es" in rule[3] else
                      "CARR 2026" if "larioja" in rule[3] else "supply system ficha")
            cat, rules[source] = rule[0], rule
            basis = "no SINAC intake rows for the municipality: the supply system's own ficha states the origin"
        elif total == 0 and f"{int(muni):05d}" in NO_SINAC_NETWORK:
            rule = NO_SINAC_NETWORK[f"{int(muni):05d}"]
            cat, rules["operator"] = rule[0], rule
            basis = "no SINAC network for the municipality: the operator's own statement of origin"
        elif cat is None and f"{int(muni):05d}" in CHG_SYSTEM_MEMBERS and \
                CHG_SYSTEM_MEMBERS[f"{int(muni):05d}"][1][0] in supplied_kinds:
            system, rule = CHG_SYSTEM_MEMBERS[f"{int(muni):05d}"]
            cat, rules["CH Guadalquivir PES 2025 - anexo 1"] = rule[0], rule
            # the statement's wording (rule[2]) stays in this script: the released basis names the source only
            basis = ("region-wide: CH Guadalquivir, Plan Especial de Sequía 2025, anexo 1 — the ficha of the supply system '"
                     + system + "' lists this municipality among the places it serves and gives the system's origin "
                     "by volume (" + CHG_PES + ", 2025)")
        elif rules:
            basis += "; networks with several kinds resolved by the operator's statement: " + " | ".join(
                f"{k} ({r[3]}, {r[1]})" for k, r in rules.items())   # names only: r[2] may quote the statement
        rows.append({"country": "ES", "lau_id": f"{int(muni):05d}", "category": cat,
                     "population_by_category": "; ".join(f"{k}: {v}" for k, v in sorted(weights.items())),
                     "intakes": "; ".join(labels[:30]), "operator": "; ".join(sorted(g for g in gestores if g))[:300],
                     "year": 2026, "basis": basis,
                     "source_url": f"{BASE}/informacionAbastecimientoActionEntrada.do (municipality {muni})",
                     "operator_rule": "; ".join(rules)})
    out = pd.DataFrame(rows)
    out.to_csv(ROOT / "data" / "places_es_communes.csv", index=False)
    print("municipalities:", len(out), "| typed:", out["category"].notna().sum(),
          "| typed through an operator statement:", (out["operator_rule"] != "").sum())
    print(out["category"].value_counts(dropna=False).to_string())
    if unknown:
        print("intake labels not classified:", sorted(unknown))


if __name__ == "__main__":
    if sys.argv[1] == "fetch":
        fetch(set(sys.argv[2:]))
    else:
        parse()
