"""El itinerario de integración, mecanismo por mecanismo, con su condición de aceptación y su retiro.

POR QUÉ EXISTE. El punto 8 del mandato del 2026-12-22 lo exige para cada mecanismo: «Cada mecanismo debe tener un
itinerario de implementación, verificación, certificación, uso efectivo y retiro de su implementación transitoria».
Este módulo lo declara como **datos comprobables**, no como prosa: las cinco etapas están en un orden, ninguna etapa
se da por cumplida sin su condición, y **tener las anteriores no concede la siguiente**.

QUÉ ESTADO TIENE HOY CADA MECANISMO. Ninguno pasa de `IMPLEMENTED_IN_THE_LAYER`, salvo el ritmo, la conducción y el
escape, que **no son de esta etapa**: los implementó la Enmienda 6 y aquí se **leen**, con su propio itinerario de
retiro ya medido en `docs/PHASE2_AMENDMENT_6_CONDUCTION.md` §6. Esta etapa no lo rehace y no lo adelanta.
"""
from __future__ import annotations

#: Las cinco etapas, en orden. Saltarse una no es una opción, y estar en una no concede la siguiente.
STAGES = ("IMPLEMENTED_IN_THE_LAYER", "VERIFIED_ON_PATIENTS", "CERTIFIED", "IN_EFFECTIVE_USE",
          "TRANSITIONAL_LAYER_RETIRED")
#: El estado de quien todavía no empezó.
NOT_STARTED = "NOT_STARTED"

#: El itinerario. Cada mecanismo dice qué cubre, en qué etapa está, qué condición le falta para la siguiente, quién
#: decide y qué se retira cuando llegue al final.
ITINERARY = {
    "CHRONOTROPIC_BASELINE_SEPARATION": {
        "covers": ("pre_encounter_state", "intrinsic_rate", "observed_rate"),
        "stage": "VERIFIED_ON_PATIENTS",
        "what_is_implemented": ("la separación entre el valor que se ejecuta y su estado de declaración, con el "
                               "respaldo de ejecución nombrado (`OBSERVED_READ_AS_BASELINE_EXECUTION_FALLBACK`)"),
        "what_is_verified": ("los dos pacientes de la familia migrada corren 61 minutos con el lector de esta capa "
                            "sustituyendo al del núcleo y dan derivadas, estados y digesto IDÉNTICOS"),
        "next_condition": ("una decisión docente que abra la Enmienda 8 del linaje, con la sexta re-ligación de las "
                           "concesiones que `insertion.what_opening_it_would_require()` mide"),
        "decided_by": "FACULTY",
        "retires": ("`phase8_chronotropic/architecture.py` entero: cuando el núcleo lleve el campo y su lector, esta "
                    "capa no tiene nada propio que conservar"),
        "blocked_by": ("el encargo prohíbe tocar las concesiones, y abrir la enmienda obliga a re-ligarlas"),
    },
    "SYMPATHETIC_COMPENSATION_ARRIVAL_INPUT": {
        "covers": ("sympathetic_compensation",),
        # El CANAL ya está en el núcleo certificado y esta etapa no lo rehace: `aux.sympathetic_drive` llega a la
        # frecuencia y varía entre pacientes. Lo que esta etapa implementa es la separación de las TRES cantidades
        # que hoy se presentan como una, y lo que falta es la ENTRADA de llegada.
        "stage": "IMPLEMENTED_IN_THE_LAYER",
        "what_is_implemented": ("la separación de las tres cantidades —parte informada, impulso fisiológico e "
                               "incremento que llega a la frecuencia—, el estado honesto de la parte informada "
                               "(desconocida cuando el basal es desconocido, nunca cero) y el inventario de las "
                               "entradas del impulso común, leído del perfil real"),
        "what_is_verified": ("(1) y (3) discrepan 52,0 /min en el asma y 36,4 /min en la embolia, y el núcleo lo "
                            "informa sin absorberlo; las tres rutas de conducción dan tres trayectorias distintas y "
                            "la que decae con la constante que el núcleo ya declara deja al paciente NO TRATADO con "
                            "la taquicardia resuelta al minuto 60, que es clínicamente falso"),
        "next_condition": ("declarar la ENTRADA, no la ganancia: el distress de llegada por caso, que es una "
                           "cantidad del paciente. `distress_to_sympathetic_gain` y "
                           "`systemic_stress_to_sympathetic_gain` son los dos lectores UNSET, y la literatura "
                           "PROHÍBE derivar la ganancia de la obstrucción "
                           "(`ASTHMA_HEART_RATE_DOES_NOT_TRACK_OBSTRUCTION`, `docs/PHASE7_DISTRESS_GAIN.md` §4)"),
        "decided_by": "CLINICAL_AND_FACULTY",
        "retires": ("nada todavía: el canal es del núcleo certificado y la capa no lleva una segunda "
                    "implementación suya; revertir el mecanismo es **no declararlo**"),
        "blocked_by": ("ningún caso declara un distress de llegada, y ninguno de los tres testigos de la ganancia "
                       "está elegido (`docs/PHASE7_DISTRESS_GAIN.md` §5)"),
    },
    "CHRONOTROPIC_RESERVE_DECLARATION": {
        "covers": ("chronotropic_reserve",),
        "stage": "IMPLEMENTED_IN_THE_LAYER",
        "what_is_implemented": ("la lectura de la reserva de la Enmienda 4, que ya está en el núcleo y que **ningún "
                               "caso del banco declara**"),
        "what_is_verified": ("sin reserva declarada la cota es el techo de la familia menos el basal, exactamente "
                            "como antes de la Enmienda 4, y la saturación que de ahí sale es la que el análisis de "
                            "sensibilidad mide"),
        "next_condition": ("que un caso declare la reserva de su paciente, que es una decisión clínica por paciente "
                           "y no una constante común"),
        "decided_by": "CLINICAL",
        "retires": ("nada: el mecanismo ya vive en el núcleo certificado; lo que falta es un dato, no código"),
        "blocked_by": ("ningún caso del banco lo declara"),
    },
    "RHYTHM_CONDUCTION_AND_ESCAPE": {
        "covers": ("rhythm", "conduction", "escape_rate"),
        "stage": "CERTIFIED",
        "what_is_implemented": ("nada en esta etapa: lo implementó la Enmienda 6 y aquí se LEE"),
        "what_is_verified": ("su propia certificación; esta capa sólo comprueba que la lee sin reimplementarla"),
        "next_condition": ("su itinerario propio, en `docs/PHASE2_AMENDMENT_6_CONDUCTION.md` §6, que esta etapa no "
                           "adelanta"),
        "decided_by": "FACULTY",
        "retires": ("`phase6_mechanisms/bradycardia.py` pierde su pieza estructural cuando se cumpla el orden que "
                    "aquel documento ya fijó; potasio, membrana y bloqueo farmacológico siguen enteros en la capa"),
        "blocked_by": ("la Enmienda 6 sigue `CANDIDATE`: mientras su registro lo diga no se retira nada"),
    },
}

#: Lo que ninguna etapa de este itinerario concede, por mucho que se cumplan las anteriores.
NEVER_GRANTED_BY_THIS_ITINERARY = (
    "autoridad en tiempo de ejecución sobre la frecuencia cardíaca",
    "validación clínica de ninguna de las ocho cantidades",
    "aprobación de ninguna magnitud ni de ningún testigo",
    "cambio de lo que ve el residente",
    "inicio del piloto con residentes",
)


def stage_of(mechanism: str) -> str:
    return ITINERARY[mechanism]["stage"]


def reached(mechanism: str, stage: str) -> bool:
    """Si un mecanismo alcanzó una etapa. Estar en una **no** concede la siguiente: se compara por el orden."""
    if stage not in STAGES:
        raise KeyError(stage)
    current = stage_of(mechanism)
    if current == NOT_STARTED:
        return False
    return STAGES.index(current) >= STAGES.index(stage)


def problems() -> list:
    """El itinerario, comprobado contra sus propias reglas."""
    found = []
    for mechanism, row in ITINERARY.items():
        if row["stage"] != NOT_STARTED and row["stage"] not in STAGES:
            found.append(f"{mechanism}: etapa desconocida {row['stage']!r}")
        for field in ("covers", "what_is_implemented", "what_is_verified", "next_condition", "decided_by",
                      "retires", "blocked_by"):
            if not row.get(field):
                found.append(f"{mechanism}: sin {field}")
        if reached(mechanism, "IN_EFFECTIVE_USE"):
            found.append(f"{mechanism}: declara uso efectivo, y esta etapa no concede ninguno")
    covered = [quantity for row in ITINERARY.values() for quantity in row["covers"]]
    if sorted(covered) != sorted(set(covered)):
        found.append("una cantidad está cubierta por dos mecanismos")
    return found
