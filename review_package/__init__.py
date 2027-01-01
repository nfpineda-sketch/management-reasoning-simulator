"""P13-RP · El PAQUETE ÚNICO de revisión clínica humana: qué grupos esperan revisión, en qué orden desbloquean y qué se decide.

QUÉ RESUELVE. El apartado 13 del mandato nocturno del 2026-12-30 pide **un solo paquete** con las trayectorias que esperan
revisión humana, priorizadas por cuánta integración desbloquean, y con ocho piezas por trayectoria: contexto, arribo,
intervenciones, cronología, respuesta, fundamento fisiológico, incertidumbre y decisión concreta. Lo que faltaba no eran
trayectorias ni una ruta de pantalla —`trajectory_package` ya construyó la ruta (P10-TP)—: faltaba **un texto que se lea de
corrido y permita decidir sin abrir diez expedientes**.

QUÉ NO ES. No corre fisiología, no genera ni regenera ninguna trayectoria, no recalcula ningún digesto histórico, no toca
``clinical_core``, el lector, las concesiones ni las instantáneas, no concede ninguna autoridad y **no registra ninguna
revisión humana**: ninguna ha ocurrido. Empaquetar no es certificar y certificar no es validar clínicamente.

CÓMO SE MIDE Y QUÉ SE DECLARA. Todo lo que se puede medir se mide sobre los registros **sellados** de ``docs/revision/``
(``trajectory_package.census`` y ``trajectory_package.groups.features_of``, reutilizados sin tocarlos). Lo único que esta capa
aporta de juicio es el **puente** —qué rasgo medible pide cada decisión pendiente— y va declarado, nombrado y con su estado
dicho en voz alta: ``PROPOSED_NOT_DECIDED`` mientras ninguna persona docente lo confirme.

EL ORDEN NO ES UN PUNTAJE. El mandato pide priorizar por desbloqueo. El orden sale de una regla **lexicográfica declarada**
sobre cantidades **medidas y mostradas una por una**, de modo que cualquiera puede rehacerlo. No es un puntaje, no es un
ranking de calidad clínica y no juzga ninguna trayectoria: ordena el trabajo, no el mérito.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Mapping, Sequence

VERSION = "P13-RP"
ROOT = Path(__file__).resolve().parent.parent
REVISION = ROOT / "docs" / "revision"
DOCUMENTO = ROOT / "docs" / "PAQUETE_REVISION_CLINICA_HUMANA.md"
RECORD_PATH = REVISION / "PHASE13_HUMAN_REVIEW_PACKAGE_V5.json"
PACKAGE_ID = "HUMAN_REVIEW_PACKAGE_V5"

#: El registro ANTECESOR, que no se reescribe. Un registro generado es inmutable y una representación nueva es un
#: **sucesor** que nombra al anterior (FD-RECORD-01 a FD-RECORD-04); la V1, la V2 y la V3 siguen donde están, byte por
#: byte.
#:
#: *[2027-01-01, integración]* **Quinta** representación, y por la MISMA causa que abrió la tercera y la cuarta: van
#: tres. Lo que regeneró el documento esta vez fue la INTEGRACIÓN de las cuatro líneas de la jornada: la de las deudas
#: abrió deudas nuevas y el documento las refleja. El cambio es de **conteo**, no de contenido clínico: comparando la
#: V4 con la V5 campo por campo, ninguna trayectoria, ninguna limitación, ningún grupo y ningún orden se mueven. Que
#: esto haya pasado tres veces es el argumento de `TD-2555`, no una excepción: unir el escritor del documento y el del
#: registro en un solo acto sigue siendo una decisión de arquitectura pendiente.
#:
#: *[2027-01-01, `TD-2555`]* **Cuarta** representación, y por la MISMA causa que abrió la tercera (`TD-2406`): el
#: documento se regeneró sin volver a sellar el registro, así que el `document_sha256` de la V3 describe un texto que ya
#: no existe. Lo que lo regeneró esta vez fue la certificación técnica de la octava enmienda (apartado 4 del mandato),
#: y el cambio **no es cosmético**: una clase entera de limitación desaparece del paquete que una persona docente
#: leería. La V4 vuelve a fijar el documento de hoy y las cifras de hoy; el ORDEN de desbloqueo no cambia y ninguna
#: cifra se escribe a mano.
ANTECESOR = "PHASE13_HUMAN_REVIEW_PACKAGE_V4.json"
ANTECESOR_ID = "HUMAN_REVIEW_PACKAGE_V4"
ANTECESOR_SHA256 = "77f7563bca3e1566ee65dd1b0d09ba50142e1502f1d24886718bf30b3885490c"
ANTECESOR_WHY = ("la V4 fija el documento por su digesto, y el documento se regeneró después sin volver a sellar el "
                 "registro: el `document_sha256` de la V4 describe un texto que ya no existe. Es la MISMA causa que "
                 "abrió la tercera (`TD-2406`) y la cuarta (`TD-2555`), y van tres. Lo que lo movió esta vez fue la "
                 "INTEGRACIÓN de las cuatro líneas de la jornada del 2027-01-01 en `phase-13-integration`: la línea "
                 "de las deudas abrió deudas nuevas, y el documento del paquete las refleja. El cambio es de CONTEO, "
                 "no de contenido clínico: ninguna trayectoria, ninguna limitación, ningún grupo y ningún orden de "
                 "desbloqueo se mueven, y puede comprobarse comparando la V4 con ésta campo por campo. La V5 vuelve "
                 "a fijar el documento de hoy; ninguna cifra se escribe a mano y ninguna persona docente ha revisado "
                 "nada.")
GENERATED_ON = "2027-01-01"

#: Lo que este paquete afirma de sí mismo, y que ninguna de sus partes puede contradecir.
STATEMENT = (
    "Paquete único de revisión clínica humana. Ninguna persona docente ha revisado ninguna de estas trayectorias: este "
    "documento las deja preparadas, no las valida. Nada de lo que contiene está validado clínicamente."
)

# ---------------------------------------------------------------------------------------------------------------------
# Los rasgos que esta capa añade a los ocho de ``trajectory_package.groups.FEATURES``.
# Un rasgo NO es una virtud: es si la trayectoria contiene aquello sobre lo que una decisión pregunta.
# ---------------------------------------------------------------------------------------------------------------------
FEATURES_EXTRA = {
    "HAEMOGLOBIN_MOVES": "la hemoglobina toma más de un valor a lo largo de la trayectoria",
    "A_TRANSFUSION_IS_CARRIED_OUT": "un paso ejecutado del plan transfunde glóbulos rojos",
    "A_VASOPRESSOR_ORDER_IS_CARRIED_OUT": "un paso ejecutado del plan ordena norepinefrina",
    "TWO_ENGINE_READINGS_OF_CAPILLARY_REFILL_THAT_DIFFER": "en al menos un minuto el relleno capilar del núcleo y el de la sala no coinciden",
    "LACTATE_MOVES": "el lactato toma más de un valor a lo largo de la trayectoria",
    "A_RESPIRATORY_RATE_THAT_DOES_NOT_RESPOND": "la trayectoria trae frecuencia respiratoria y ésta mantiene un solo valor de principio a fin",
}

#: Por qué el control definitivo de la fuente se vuelve a medir aquí en vez de reutilizarse.
#: El rasgo ``DEFINITIVE_SOURCE_CONTROL`` de ``trajectory_package.groups`` se mide buscando «definitive control» en el texto
#: del propósito, el título y la frontera. En el conjunto del opioide eso acierta. En las veinte trayectorias de la etapa 3B
#: **falla al revés**: la frontera dice «definitive control of the bleeding source is outside this development model», que
#: contiene la frase y no contiene «no definitive control», de modo que el rasgo sale PRESENTE en las veinte cuando la propia
#: trayectoria declara, en ``baseline_facts``, que «No definitive control of the bleeding occurs in any of these
#: trajectories». Esta capa no propaga ese falso positivo: exige un signo ESTRUCTURAL (un paso ejecutado que nombre la
#: hemostasia) y lee además la negación en todo el texto declarado del ítem. El defecto queda declarado en `TD-860` y el
#: módulo ajeno NO se toca.
SOURCE_CONTROL_DENIALS = ("no definitive control", "has not been controlled", "outside this development model",
                          "definitive control of the bleeding source is outside")
SOURCE_CONTROL_ACTIONS = ("endoscop", "hemostasis", "haemostasis", "band ligation", "sclerother", "clip",
                          "embolis", "emboliz", "laparotom", "surgery", "surgical")

# ---------------------------------------------------------------------------------------------------------------------
# El puente que esta capa añade a ``trajectory_package.groups.BRIDGE``: decisiones del registro único que una revisión de
# ESTAS trayectorias informaría, y qué rasgo medible pide cada una. ``quoted`` es lo que la fila dice, copiado.
# ---------------------------------------------------------------------------------------------------------------------
BRIDGE_EXTRA: dict = {
    "GI-D1": {"asks_for": ("HAEMOGLOBIN_MOVES", "A_TRANSFUSION_IS_CARRIED_OUT"), "link": "PROPOSED_NOT_DECIDED",
              "quoted": "la caída de la hemoglobina en dos horas exige un ancla clínica de g/dL por hora de hemorragia no controlada, **que el repositorio no tiene**",
              "what_a_review_decides": "si la caída de hemoglobina de estas dos horas es la que una hemorragia digestiva no controlada produce, leída sobre un paciente y no sobre una constante."},
    "GI-D2": {"asks_for": ("HAEMOGLOBIN_MOVES", "A_TRANSFUSION_IS_CARRIED_OUT"), "link": "PROPOSED_NOT_DECIDED",
              "quoted": "la ganancia por unidad de glóbulos la fija el mismo ancla: una decisión sobre una fija la otra",
              "what_a_review_decides": "cuánto sube la hemoglobina por unidad transfundida, sabiendo que decidirlo fija también GI-D1."},
    "GI-D4": {"asks_for": ("LACTATE_MOVES",), "link": "PROPOSED_NOT_DECIDED",
              "quoted": "si el lactato del núcleo es demasiado lento o el de la sala demasiado rápido exige un ancla de mmol/L por hora de hipoperfusión, que el repositorio tampoco tiene",
              "what_a_review_decides": "cuál de los dos lactatos describe a este paciente, cuando el del núcleo y el de la sala no coinciden."},
    "M-3": {"asks_for": ("TWO_ENGINE_READINGS_OF_CAPILLARY_REFILL_THAT_DIFFER", "A_TRANSFUSION_IS_CARRIED_OUT"),
            "link": "PROPOSED_NOT_DECIDED",
            "quoted": "qué motor acierta en el relleno bajo transfusión es juicio clínico",
            "what_a_review_decides": "qué motor acierta en el relleno capilar bajo transfusión, que es la única divergencia medida entre los dos."},
    "GI-D3": {"asks_for": ("A_RESPIRATORY_RATE_THAT_DOES_NOT_RESPOND",), "link": "PROPOSED_NOT_DECIDED",
              "quoted": "desarrollar la respiración desde la fisiología ácido-base y ventilatoria",
              "what_a_review_decides": "si una hemorragia digestiva produce ácido por el MISMO acoplamiento déficit→ácido que un infarto o una crisis asmática; medido esta jornada, elegir la magnitud ya no es parte de la pregunta.",
              "superseded_premise": ("El residuo de su fila dice que «declarar las ganancias sigue siendo declarar magnitudes: exige la posición "
                                     "dentro de la región candidata». Medido el 2026-12-30 sobre los 15 casos con adaptador registrado, esa región "
                                     "no existe: las tres ganancias que el núcleo exige juntas valen lo mismo en las 13 familias que las declaran "
                                     "(`deficit_to_acid_gain` 0,16166666666666665, `acid_clearance_tau_min` 120,0, `acid_to_drive_gain` 2,0) y "
                                     "coinciden dígito a dígito con el candidato que el núcleo validó por su cuenta. La hemorragia digestiva es la "
                                     "única excepción, de modo que lo que queda es clínico y no una magnitud.")},
    "C-L1": {"asks_for": ("A_VASOPRESSOR_ORDER_IS_CARRIED_OUT",), "link": "PROPOSED_NOT_DECIDED",
             "quoted": "las tres limitaciones siguen declaradas y ninguna autoridad depende de ellas. `CONSCIOUSNESS_UNDER_TONE_UNRESOLVED` sigue **abierta**",
             "what_a_review_decides": "si las tres limitaciones declaradas de la vía común de tono son aceptables, empezando por la consciencia bajo soporte vasoconstrictor, que sigue abierta."},
}

#: El ALCANCE declarado de una decisión que su propia fila ata a una familia. Sin esto, una decisión cuyo puente no pide
#: ningún rasgo —porque la fila nombra ella misma las trayectorias— se atribuiría a todos los grupos, que es falso. Las dos
#: que lo necesitan lo dicen en su texto: `M-4` nombra «las 18 trayectorias del opioide» y `M-5` «el minuto 20 del opioide».
#: Los demás puentes no necesitan alcance porque sus rasgos ya los restringen: sólo la hemorragia digestiva transfunde,
#: mueve hemoglobina y ordena norepinefrina en este material, y eso está medido, no declarado.
BRIDGE_SCOPE = {
    "M-4": {"files": ("PHASE4_OPIOID_REVIEW_SET.json",),
            "why": "la fila del registro único nombra ella misma «las 18 trayectorias del opioide»: su alcance no se deduce de un rasgo"},
    "M-5": {"files": ("PHASE4_OPIOID_REVIEW_SET.json",),
            "why": "la fila habla del «control más allá del minuto 20 del opioide», que es un límite medido de esa familia y de ninguna otra"},
}

#: El orden en que el paquete recorre las decisiones. Es el orden de la declaración, nunca el de una cifra; dentro de un
#: grupo las trayectorias van por caso y por camino, que son nombres.
BRIDGE_ORDER_EXTRA = ("C-L1", "GI-D3", "M-3", "GI-D1", "GI-D2", "GI-D4")

# ---------------------------------------------------------------------------------------------------------------------
# La regla de orden, declarada. Lexicográfica sobre cantidades medidas, y cada una se muestra en el documento.
# ---------------------------------------------------------------------------------------------------------------------
ORDER_RULE = (
    ("revisable_hoy", "desc", "un grupo que hoy nadie puede abrir no desbloquea nada hasta que su bloqueo se levante"),
    ("decisiones_que_informaria", "desc", "cuántas decisiones del registro único informaría una revisión de este grupo, medido trayectoria por trayectoria"),
    ("compuertas_aguas_abajo", "desc", "cuántas compuertas nombradas del árbol quedan aguas abajo de esa revisión"),
    ("trayectorias_sin_veredicto", "desc", "cuántas trayectorias del grupo esperan todavía un juicio humano"),
    ("set_id", "asc", "a igualdad de todo lo anterior, por nombre: nunca por una cifra"),
)

ORDER_IS_NOT = (
    "No es un puntaje: ninguna de las cantidades se suma, se pondera ni se convierte en un número único.",
    "No es un ranking de calidad clínica: el orden dice qué trabajo destraba más, no qué trayectoria es mejor.",
    "No es un juicio: las cinco cantidades van mostradas una por una para que cualquiera rehaga el orden con otro criterio.",
)

# ---------------------------------------------------------------------------------------------------------------------
# Las compuertas nombradas del árbol, con DÓNDE se lee su estado. Este paquete NO copia su valor: un valor copiado se
# desfasa, y la certificación de la séptima enmienda está en vuelo en otra línea de esta misma jornada.
# ---------------------------------------------------------------------------------------------------------------------
GATES = (
    {"id": "ACTIVE_CORE_IS_A_CERTIFIED_MEMBER_OF_THE_LINEAGE",
     "what": "la compuerta de linaje exige que el núcleo activo sea un miembro certificado; mientras no lo sea, "
             "`runtime_tone_support.availability()` rehúsa y el mapeo del tono no se puede ni probar",
     "where": "docs/revision/PHASE2_AMENDMENT_7.json · certification.status",
     "source": "TD-843, puerta 1 de 2"},
    {"id": "THE_TONE_WITNESS_IS_DECLARED_IN_THE_FAMILY_ADAPTER",
     "what": "`tone_support_witness` debe estar declarado en el adaptador registrado de la familia para que el lector del "
             "tono común entre en esa familia",
     "where": "runtime_tone_support.summary() · adapters_declaring_the_witness",
     "source": "TD-843, puerta 2 de 2"},
    {"id": "A_ROUTE_EXISTS_FOR_THE_SET",
     "what": "que exista una pantalla por la que una persona docente abra el conjunto; sin ruta, el conjunto está sellado "
             "y nadie lo puede revisar",
     "where": "trajectory_package.census.sets() · route.has_a_route, y `MRS_TRAJECTORY_PACKAGE` para el paquete de P10-TP",
     "source": "P10-TP §5"},
    {"id": "THE_SET_DECLARES_ITS_CORE_CANDIDATE",
     "what": "un conjunto que no declara de qué candidato del núcleo salió no puede entrar en ningún paquete: declararlo "
             "exige un registro sucesor",
     "where": "trajectory_package.census.sets() · candidate.how",
     "source": "P10-TP §7.3, TD-770"},
    {"id": "COMMON_CORE_RUNTIME_AUTHORITY",
     "what": "la bandera general de autoridad del núcleo común, que ninguna revisión de trayectorias mueve",
     "where": "CLAUDE.md · «Restricciones vigentes de esta etapa»; hoy `False`",
     "source": "Decision File"},
)


#: Mediciones de ESTA jornada, hechas en OTRA línea de trabajo, que cambian qué decisión se te pide. Van citadas con su
#: fuente y con ``verified_by_this_layer`` en ``False``: esta capa no las volvió a medir y no las presenta como propias.
MEASURED_TONIGHT = (
    {"id": "GI_D3_IS_NOT_A_MAGNITUDE_DECISION",
     "what": ("Las tres ganancias que la vía ácido-base del núcleo exige juntas valen LO MISMO en las 13 familias que las "
              "declaran —`deficit_to_acid_gain` 0,16166666666666665, `acid_clearance_tau_min` 120,0, `acid_to_drive_gain` "
              "2,0— y coinciden dígito a dígito con el candidato que el núcleo validó por su cuenta. No hay región "
              "candidata que recorrer: la hemorragia digestiva es la única familia que no las declara."),
     "what_it_changes": ("`GI-D3` deja de ser una decisión de magnitud y pasa a ser una decisión clínica: si una hemorragia "
                         "digestiva produce ácido por el mismo acoplamiento déficit→ácido que un infarto o una crisis "
                         "asmática. El residuo de su fila, que pedía «la posición dentro de la región candidata», queda "
                         "superado por medición."),
     "source": "medición del 2026-12-30 sobre los 15 casos con adaptador registrado, línea de la hemorragia digestiva",
     "verified_by_this_layer": False},
    {"id": "ARRIVAL_BICARBONATE_AND_PACO2_WERE_NOT_CARRIED_TO_THE_TWO_GI_CASES",
     "what": ("El bicarbonato y la PaCO₂ de llegada los escribe el banco de casos. En 13 de 15 casos el ancla es "
              "exactamente el valor que el banco calcula de su propio gas; a los dos casos de la hemorragia digestiva no "
              "se les trasladaba, y tenían `None` mientras el banco sí declara el suyo (7,37/31 → HCO3 17,3 y 7,40/33 → "
              "HCO3 19,8), de modo que el núcleo les imponía la referencia universal 24,0/40,0."),
     "what_it_changes": ("Nada que decidir: es un hueco de TRASLADO, no una decisión clínica. Importa aquí porque explica "
                         "en parte por qué la respiración y el lactato de estas trayectorias no se mueven, y por tanto por "
                         "qué el expediente A pregunta primero qué mecanismo encender."),
     "source": "medición del 2026-12-30 sobre los 15 casos con adaptador registrado, línea de la hemorragia digestiva",
     "verified_by_this_layer": False},
)


def gates(environ: Mapping[str, str] | None = None) -> dict:
    """El estado de las compuertas AHORA, leído y no copiado. Herramienta de lectura: el documento la nombra y no la embute.

    Lee sólo archivos: ningún módulo de autoridad, de tono ni del núcleo se importa desde aquí, de modo que llamar a esta
    función no puede abrir nada ni cambiar nada.
    """
    out: dict = {"read_on_demand": True, "gates": []}
    for gate in GATES:
        value: Any = "lee la fuente que indica `where`"
        if gate["id"] == "ACTIVE_CORE_IS_A_CERTIFIED_MEMBER_OF_THE_LINEAGE":
            value = _lineage_status()
        out["gates"].append(dict(gate, value_now=value))
    return out


def _lineage_status() -> dict:
    """El estado de certificación de cada enmienda del linaje, leído de su registro. Un registro ilegible se informa."""
    out = {}
    for path in sorted(REVISION.glob("PHASE2_AMENDMENT_*.json")):
        try:
            record = json.loads(path.read_text(encoding="utf-8"))
        except Exception as error:                                     # pragma: no cover - no ocurre hoy
            out[path.name] = f"unreadable: {type(error).__name__}"
            continue
        certification = record.get("certification")
        out[path.name] = (certification or {}).get("status") if isinstance(certification, Mapping) else None
    return out


def order_of(rows: Sequence[Mapping]) -> list:
    """Las filas en el orden de desbloqueo que ``ORDER_RULE`` declara. Puro: no mide nada, sólo ordena lo ya medido."""
    def key(row: Mapping) -> tuple:
        parts: list = []
        for name, direction, _ in ORDER_RULE:
            value = row.get(name)
            if name == "revisable_hoy":
                value = 1 if value else 0
            if isinstance(value, bool):
                value = int(value)
            if isinstance(value, (int, float)):
                parts.append(-value if direction == "desc" else value)
            else:
                parts.append(str(value))
        return tuple(parts)
    return sorted(rows, key=key)
