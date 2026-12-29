"""Las ocho cantidades cronotrópicas, separadas, con la incertidumbre de las no declaradas **explícita**.

EL PATRÓN, que no se inventa aquí: ya existe en el repositorio para la frecuencia respiratoria.
``clinical_core.derived.intrinsic_respiratory_rate`` devuelve ``anchors.respiratory_rate`` cuando
``anchors.intrinsic_respiratory_rate`` es ``None``, y el campo del basal es **otro** campo que el de la observada. La
frecuencia cardíaca tiene el mismo par de campos (``hr`` e ``intrinsic_sinus_rate``) y el mismo respaldo
(``derived.intrinsic_sinus_rate``), así que la pieza que falta **no es un campo nuevo ni una constante**: es separar
el **valor que se ejecuta** del **estado de declaración** de ese valor, y no dejar que el segundo se deduzca del
primero.

EL CANAL SIMPÁTICO **SÍ EXISTE**, y esta capa no construye otro (corrección del 2026-12-29 noche, FD-RATE3-02,
`docs/PHASE7_ARRIVAL_RATE_DISCREPANCY.md`). El núcleo deriva el pulso como ``rhythm.rate_bpm +
sympathetic_increment(sympathetic_drive(...), ..., anchors.chronotropic_reserve_bpm)``: el impulso es estado
(``aux.sympathetic_drive``), llega a la frecuencia y **varía entre pacientes** (embolia 0,6315; bradicardia por
calcioantagonista 0,4000; ACS inferior 0,1556; asma 0,0000). Lo que falta **no es el canal: es su entrada**. De las
ocho cantidades del punto 3, **seis ya tienen sitio** en el núcleo, así que esta etapa **cierra lo que falta y
conecta las entradas**, y no duplica nada.

LAS TRES CANTIDADES QUE HOY SE CONFUNDEN EN UNA, que es el defecto que esta capa nombra:

1. **la parte informada** — ``heart_rate_decomposition['arrival_sympathetic_bpm']``, que es la **resta** entre la
   observada y el basal con respaldo. Cuando el basal se lee de la observada, la resta vale ``0.0``, y eso **no es
   una medición de la fisiología**: es la consecuencia aritmética del respaldo;
2. **el impulso fisiológico** — ``aux.sympathetic_drive``, que sale de las entradas del estado y que en el asma vale
   ``0.0000`` aunque la parte informada valga 52 /min;
3. **el incremento que llega a la frecuencia** — ``sympathetic_increment``, topado por la reserva cronotrópica, que
   es la **única** de las tres que mueve el pulso.

Las tres se presentan hoy como «la compensación», y entre (1) y (3) hay discrepancias de hasta 52 /min que nada
reconcilia: el propio núcleo las informa como ``mismatch_bpm`` y **no las absorbe**, que es lo correcto.

QUÉ CONSERVA Y QUÉ ELIMINA. Conserva que un caso que sólo declara la observada **siga corriendo** con el mismo
número, ahora bajo un respaldo **con nombre**; elimina que de un basal no declarado se afirme una compensación de
``0.0``: no declarado produce **desconocido**, nunca cero.

QUÉ NO HACE. No elige un basal, no declara una reserva, no elige una ruta de compensación, no toca el núcleo y no
introduce ninguna constante: una prueba de AST comprueba sobre la fuente que este módulo no declara **ninguna**
constante numérica propia.
"""
from __future__ import annotations

from clinical_core import chronotropic_reserve as _reserve
from clinical_core import collapse_architecture as _collapse
from clinical_core import conduction as _conduction
from clinical_core import derived as _dv
from clinical_core.state import ARRIVAL_LAYERS, DECLARED_SOURCES, UNMAPPED, CoreInvariantError, RhythmCode

# -- 1 · los estados de declaración ---------------------------------------------------------------------------
#: Declarada **por el caso**: su procedencia es una de las que el núcleo reconoce como del caso.
DECLARED = "DECLARED_BY_THE_CASE"
#: Lleva un valor, pero su procedencia es una sonda sintética: **no** es una declaración del caso. Es el estado real
#: de la intrínseca en los adaptadores que la traen, y distinguirlo es la mitad del punto 3.
SYNTHETIC_PROBE = "A_SYNTHETIC_PROBE_NOT_A_CASE_DECLARATION"
#: No declarada: ni normal ni patológica. El mismo principio que el mandato fijó para el potasio.
NOT_DECLARED = "NOT_DECLARED_BY_THE_CASE"
#: El canal existe y está conectado; lo que no está declarado es su **entrada de llegada**. Sustituye al antiguo
#: «no tiene campo», que `docs/PHASE7_ARRIVAL_RATE_DISCREPANCY.md` §2 midió como falso.
CHANNEL_EXISTS_INPUT_NOT_DECLARED = "THE_CHANNEL_EXISTS_AND_ITS_ARRIVAL_INPUT_IS_NOT_DECLARED"
#: El estado de conducción manda sobre esta cantidad, y entonces el basal no es una cuestión de compensación.
GOVERNED_BY_CONDUCTION = "THE_CONDUCTION_STATE_GOVERNS_IT"
#: El campo funciona y este caso no lo ejercita.
NOT_EXERCISED = "THE_FIELD_WORKS_AND_THIS_CASE_DOES_NOT_EXERCISE_IT"

# -- 2 · las reglas, definidas y NO elegidas -------------------------------------------------------------------
#: Sólo un basal declarado es un basal. Sin declaración, el basal queda **desconocido**.
DECLARED_BASELINE_ONLY = "DECLARED_BASELINE_ONLY"
#: Lo mismo, y además: cuando la conducción manda, el basal es la frecuencia de escape. Es lo que la Enmienda 6 ya
#: hace, leído desde aquí y no reimplementado.
DECLARED_BASELINE_OR_CONDUCTION = "DECLARED_BASELINE_OR_CONDUCTION"
BASELINE_RULES = (DECLARED_BASELINE_ONLY, DECLARED_BASELINE_OR_CONDUCTION)
#: La regla que un perfil declararía. ``None`` por omisión: **sin regla no hay lector**, y el núcleo lee lo que lee
#: hoy. Elegirla es una decisión docente.
BASELINE_RULE_UNSET = None
#: El respaldo de ejecución, **con nombre**. No es una regla de basal: es el número con el que se corre cuando no hay
#: basal declarado, y lo que lo hace distinto de hoy es que la lectura dice que **no es una afirmación de basal**.
OBSERVED_READ_AS_BASELINE = "OBSERVED_READ_AS_BASELINE_EXECUTION_FALLBACK"

# -- 3 · las rutas de la compensación, ninguna elegida ---------------------------------------------------------
#: Hoy: la diferencia se informa y **no llega a la frecuencia** (P2I-2AF, «no drive is solved from it»).
REPORTED_NOT_CONDUCTED = "REPORTED_NOT_CONDUCTED"
#: Candidata: la diferencia se conduce como el impulso de llegada que el núcleo ya sabe calcular
#: (``derived.arrival_sympathetic_drive``, a la respuesta cronotrópica ya ADOPTADA) y decae con la constante de
#: tiempo que el núcleo **ya declara** (``sympathetic_decay_tau_min``). Ninguna constante nueva.
CONDUCTED_AND_DECAYING = "CONDUCTED_AS_AN_ARRIVAL_DRIVE_AND_DECAYING_WITH_THE_CORE_OWN_TAU"
#: Candidata: lo mismo, pero sostenida sin causa que la sostenga. Es una afirmación de permanencia sin mecanismo, el
#: mismo defecto que la Enmienda 7 midió en el piso de consciencia de llegada.
CONDUCTED_AND_PERSISTENT = "CONDUCTED_AND_HELD_PERMANENTLY_WITHOUT_A_SUSTAINING_CAUSE"
COMPENSATION_ROUTES = (REPORTED_NOT_CONDUCTED, CONDUCTED_AND_DECAYING, CONDUCTED_AND_PERSISTENT)
#: Ninguna elegida. Elegir es una decisión docente y clínica, y el análisis de sensibilidad es lo que la informa.
CHOSEN_ROUTE = None

#: De dónde sale cada cosa. Ninguna magnitud se declara aquí.
PROVENANCE = {
    "observed_rate": "DECLARED_BY_THE_CASE_hr",
    "declared_baseline": "READ_FROM_Anchors_intrinsic_sinus_rate_WITHOUT_THE_FALLBACK",
    "execution_fallback": "THE_OBSERVED_RATE_NAMED_AS_A_FALLBACK_NOT_AS_A_BASELINE",
    "sympathetic_compensation": "THE_CHANNEL_IS_THE_CORE_OWN_aux_sympathetic_drive_READ_NOT_REBUILT",
    "reported_share": "A_SUBTRACTION_UNKNOWN_WHEN_THE_BASELINE_IS_UNKNOWN_NEVER_ZERO",
    "chronotropic_reserve": "READ_FROM_clinical_core_chronotropic_reserve_AMENDMENT_4",
    "rhythm": "READ_FROM_state_RhythmState_code",
    "conduction": "READ_FROM_clinical_core_conduction_AMENDMENT_6_UNSET_BY_DEFAULT",
    "escape_rate": "THE_PATIENT_OWN_RHYTHM_RATE_ELSE_collapse_architecture_AVB_UNCHANGED",
    "witnesses": "READ_FROM_clinical_core_gi_reference_RESTING_HR_NONE_CHOSEN",
}

#: Dónde vive hoy cada una de las ocho. Es el índice del punto 3, y ninguna hace falta inventarla.
WHERE_EACH_QUANTITY_LIVES = {
    "pre_encounter_state": "`state.ARRIVAL_LAYERS['physiological_reference']`, más la deuda acumulada antes de "
                           "llegar (`arrival_oxygen_debt`), que es lo único que el núcleo lleva del antes",
    "intrinsic_rate": "`Anchors.intrinsic_sinus_rate`, con el respaldo `derived.intrinsic_sinus_rate`",
    "observed_rate": "`Anchors.hr` (capa `authored_observation`)",
    "sympathetic_compensation": "`aux.sympathetic_drive`, escrito por `derived.sympathetic_target` y leído por "
                                "`derive` (~2045) a través de `sympathetic_increment`, topado por la reserva: el "
                                "canal existe y varía entre pacientes. Lo que no está declarado es su ENTRADA de "
                                "llegada (`distress_to_sympathetic_gain` UNSET, `arrival_respiratory_distress` 0)",
    "chronotropic_reserve": "`Anchors.chronotropic_reserve_bpm` y `chronotropic_reserve.reserve_bpm` (Enmienda 4)",
    "rhythm": "`state.RhythmState.code` y `state.RhythmCode`",
    "conduction": "`clinical_core.conduction` (Enmienda 6), con `conduction_block_rule` apagada por omisión",
    "escape_rate": "`RhythmState.rate_bpm` bajo bloqueo, o `collapse_architecture.AVB` como referencia declarada",
}


#: El lector del núcleo **capturado al importar**, como hace cada etapa del linaje con lo que necesita leer de
#: verdad. Importa porque la prueba de invariancia sustituye `derived.intrinsic_sinus_rate` por el lector de esta
#: capa: sin la captura, leer «lo que el núcleo lee» llamaría al sustituto y la lectura se llamaría a sí misma.
_CORE_BASELINE_READER = _dv.intrinsic_sinus_rate


def _source(anchors, name: str) -> str:
    return anchors.declared.get(name, UNMAPPED)


def _declaration_state(anchors, name: str) -> str:
    """El estado de declaración de un campo, por la procedencia que el propio núcleo lleva.

    Un valor presente con procedencia `synthetic_probe` **no** es una declaración del caso, y por eso tiene estado
    propio: es exactamente la situación de la intrínseca en los adaptadores que la traen.
    """
    value = getattr(anchors, name, None)
    if value is None:
        return NOT_DECLARED
    source = _source(anchors, name)
    if source == "synthetic_probe":
        return SYNTHETIC_PROBE
    return DECLARED if source in DECLARED_SOURCES else NOT_DECLARED


# -- 4 · las ocho cantidades, una por una ----------------------------------------------------------------------
def observed_rate(anchors) -> dict:
    """La observada: la única de las ocho que todo caso declara."""
    return {"rate_bpm": float(anchors.hr), "state": DECLARED, "source": _source(anchors, "hr")}


def declared_baseline(anchors) -> dict:
    """La intrínseca **tal como el caso la declara**, sin el respaldo que cae a la observada.

    La caída a ``hr`` es correcta como respaldo de ejecución e incorrecta como lectura del estado basal, y separar
    las dos es lo que pide el punto 3. Devuelve ``rate_bpm: None`` cuando no hay declaración.
    """
    state = _declaration_state(anchors, "intrinsic_sinus_rate")
    value = anchors.intrinsic_sinus_rate
    return {"rate_bpm": None if value is None else float(value), "state": state,
            "source": _source(anchors, "intrinsic_sinus_rate"),
            "equals_the_observed_rate": value is not None and float(value) == float(anchors.hr),
            "what_the_core_reads_as_the_baseline": float(_CORE_BASELINE_READER(anchors))}


def conduction_and_escape(anchors, profile) -> dict:
    """El ritmo, la conducción y el escape, **leídos** de la Enmienda 6 y de la arquitectura del colapso.

    No reimplementa nada: el bloqueo declarado es el ritmo de llegada del propio caso, el lector es
    ``conduction.rhythm_under_block`` con la regla del perfil (apagada por omisión) y el factor de gasto sale de
    ``collapse_architecture.AVB`` sin tocarlo.
    """
    rhythm = anchors.rhythm
    block_declared = rhythm.code is RhythmCode.COMPLETE_AV_BLOCK
    escape_bpm = float(rhythm.rate_bpm) if block_declared and rhythm.rate_bpm is not None else None
    reading = _conduction.rhythm_under_block(block_is_declared=block_declared, declared_escape_bpm=escape_bpm,
                                             rule=getattr(profile, "conduction_block_rule", None))
    return {
        "rhythm": {"code": rhythm.code.value, "state": DECLARED,
                   "rate_carried_by_the_rhythm": None if rhythm.rate_bpm is None else float(rhythm.rate_bpm),
                   "output_factor": float(rhythm.output_factor)},
        "conduction": {"structural_block_declared": block_declared,
                       "impairment": _conduction.structural_impairment(block_declared),
                       "state": DECLARED if block_declared else NOT_EXERCISED,
                       "rule": getattr(profile, "conduction_block_rule", None),
                       "rule_consulted": reading["consulted"]},
        "escape_rate": {"rate_bpm": escape_bpm, "state": DECLARED if block_declared else NOT_EXERCISED,
                        "reference_when_undeclared": float(_collapse.AVB.rate_bpm),
                        "output_factor_from": "collapse_architecture.AVB, sin tocar"},
        "governs_the_baseline": block_declared,
    }


def baseline_rate(anchors, profile, *, rule: str | None = BASELINE_RULE_UNSET) -> dict:
    """El basal **como estado fisiológico**, o nada en absoluto cuando la regla está apagada.

    Devuelve ``consulted: False`` y ningún basal cuando ``rule`` es ``None``, que es la omisión y el comportamiento
    comprometido: quien llame se queda con lo que ya tenía. Falla cerrado ante una regla que no conoce.
    """
    if rule is None:
        return {"consulted": False, "rate_bpm": None, "state": None,
                "why": "la regla del basal está apagada: el núcleo lee lo que lee hoy, exactamente igual"}
    if rule not in BASELINE_RULES:
        raise CoreInvariantError(f"{rule!r} no es una regla de basal que esta capa defina: {BASELINE_RULES}")
    conduction = conduction_and_escape(anchors, profile)
    if rule == DECLARED_BASELINE_OR_CONDUCTION and conduction["governs_the_baseline"]:
        return {"consulted": True, "rate_bpm": conduction["escape_rate"]["rate_bpm"],
                "state": GOVERNED_BY_CONDUCTION, "rule": rule,
                "why": "hay un bloqueo declarado: el basal es la frecuencia de escape del propio paciente, que es lo "
                       "que la Enmienda 6 ya resuelve"}
    declared = declared_baseline(anchors)
    if declared["rate_bpm"] is not None:
        # Hay un basal EN LAS ANCLAS. Esta capa lo lee y nunca lo pone: la distinción que conserva es de dónde
        # viene, porque de los adaptadores del banco los que traen una intrínseca la traen como sonda sintética.
        return {"consulted": True, "rate_bpm": declared["rate_bpm"], "state": declared["state"], "rule": rule,
                "is_a_case_declaration": declared["state"] == DECLARED,
                "why": ("el caso declara su basal" if declared["state"] == DECLARED else
                        "las anclas traen un basal cuya procedencia es una sonda sintética: se lee como lo que es, "
                        "no se asciende a declaración del caso")}
    return {"consulted": True, "rate_bpm": None, "state": declared["state"], "rule": rule,
            "is_a_case_declaration": False,
            "why": "el caso no declara un basal, así que no hay basal: ni normal, ni igual a la observada, ni "
                   "patológico. Lo que falta es un dato, no un valor por omisión"}


def executable_baseline_rate(anchors, profile, *, rule: str | None = BASELINE_RULE_UNSET) -> dict:
    """El número con el que **se corre**, y si ese número es o no una afirmación de basal.

    Un caso que sólo declara la observada sigue corriendo, con el mismo número que hoy: lo que cambia es que el
    respaldo tiene nombre y que la lectura dice ``is_a_baseline_claim: False``. Nada de esto inventa un basal.
    """
    reading = baseline_rate(anchors, profile, rule=rule)
    if not reading["consulted"]:
        # LA REGLA ESTÁ APAGADA, y apagada tiene que significar **exactamente** lo que el núcleo hace hoy, que es
        # `anchors.intrinsic_sinus_rate` cuando las anclas traen una y la observada cuando no. Antes esta rama caía
        # en el respaldo de abajo y devolvía siempre la observada, de modo que el modo inerte **no era inerte**: en
        # los 9 casos del banco cuyas anclas traen una sonda de 80 /min sin topar, el curso cambiaba. No se vio
        # porque la invariancia se midió sólo sobre los dos pacientes de GI, los únicos cuya intrínseca es `None`,
        # donde las dos ramas coinciden. Medido en `test_phase8_arrival_state_space.test_b4`.
        # Sin `float(...)`: devolver **exactamente** lo que el núcleo devuelve, también en el tipo. Coercionarlo
        # convertía el 68 entero que traen las anclas de opioide en 68,0 y los estados dejaban de ser idénticos
        # carácter por carácter, aunque las derivadas sí lo fueran. Detectado por `test_g1[opioid-*]`.
        return {"rate_bpm": _CORE_BASELINE_READER(anchors), "is_a_baseline_claim": False, "state": None,
                "is_a_case_declaration": False, "fallback": None, "why": reading["why"]}
    if reading["rate_bpm"] is not None:
        # El número con el que se **corre** sale de las anclas **tal cual**, también en el tipo: la lectura de
        # `declared_baseline` lo presenta como `float` para que una lectura sea legible, pero ejecutar con ese
        # `float` convertía el 68 entero de las anclas de opioide en 68,0 y movía el digesto de la trayectoria sin
        # mover ninguna cifra. Lo que esta capa cambia es lo que el modelo **afirma** del número, nunca el número ni
        # su tipo. (La rama de conducción no pasa por aquí: su valor es el escape, otra cantidad.)
        executable = (anchors.intrinsic_sinus_rate if reading["state"] != GOVERNED_BY_CONDUCTION
                      and anchors.intrinsic_sinus_rate is not None else reading["rate_bpm"])
        return {"rate_bpm": executable, "is_a_baseline_claim": True, "state": reading["state"],
                "is_a_case_declaration": reading.get("is_a_case_declaration", False),
                "fallback": None, "why": reading["why"]}
    return {"rate_bpm": float(anchors.hr), "is_a_baseline_claim": False, "state": NOT_DECLARED,
            "is_a_case_declaration": False, "fallback": OBSERVED_READ_AS_BASELINE,
            "why": "se corre con la observada porque hay que correr con algún número, y la lectura declara que ese "
                   "número NO es el estado basal del paciente"}


def core_reader_substitute(profile, *, rule: str | None = BASELINE_RULE_UNSET):
    """La función de un solo argumento que sustituiría a ``derived.intrinsic_sinus_rate``, para medir la invariancia.

    Devuelve el mismo ``float`` que el núcleo devuelve hoy siempre que no haya basal declarado, que es lo que la
    prueba de invariancia comprueba sobre los dos pacientes de la familia migrada. Existe para **medir**, no para
    instalarse: ninguna ruta de la aplicación la llama.
    """
    def read(anchors) -> float:
        return executable_baseline_rate(anchors, profile, rule=rule)["rate_bpm"]
    return read


def sympathetic_compensation(anchors, profile, *, rule: str | None = BASELINE_RULE_UNSET) -> dict:
    """La compensación simpática de llegada: **desconocida** cuando el basal es desconocido, nunca cero.

    Es la cantidad que el punto 3 nombra y la única de las ocho sin campo propio. Aquí no gana un campo en el
    núcleo: gana un estado honesto y tres rutas posibles, ninguna elegida.
    """
    baseline = baseline_rate(anchors, profile, rule=rule)
    observed = float(anchors.hr)
    core_reports = observed - float(_CORE_BASELINE_READER(anchors))
    common = {"state": CHANNEL_EXISTS_INPUT_NOT_DECLARED, "conducted": False, "routes": COMPENSATION_ROUTES, "chosen_route": CHOSEN_ROUTE,
              "what_the_core_reports_today_bpm": core_reports,
              "how_the_core_reports_it": "`heart_rate_decomposition['arrival_sympathetic_bpm']`, una resta contra el "
                                         "basal con respaldo: cuando no hay basal declarado da 0.0, que se lee como "
                                         "«no hay compensación» y no como «no se sabe»"}
    if not baseline["consulted"]:
        return {**common, "bpm": None, "inferable": False,
                "why": "la regla del basal está apagada: esta capa no afirma nada"}
    if baseline["rate_bpm"] is None:
        return {**common, "bpm": None, "inferable": False,
                "why": "el basal no está declarado, así que la compensación no se puede inferir: una resta contra un "
                       "número desconocido no es cero, es desconocida"}
    if baseline["state"] == GOVERNED_BY_CONDUCTION:
        return {**common, "bpm": None, "inferable": False,
                "why": "manda la conducción: con un bloqueo completo la diferencia entre la observada y el escape no "
                       "es compensación simpática, y nombrarla así sería un error de categoría"}
    compensation = observed - baseline["rate_bpm"]
    from_declaration = bool(baseline.get("is_a_case_declaration"))
    if compensation < 0.0:
        raise CoreInvariantError("un basal por encima de la observada no es un basal: el núcleo ya lo rechaza en "
                                 "`Anchors`, y esta lectura no lo tapa")
    return {**common, "bpm": compensation, "inferable": True, "from_a_case_declaration": from_declaration,
            "why": ("el basal está declarado, así que la diferencia es una cantidad y no una suposición"
                    if from_declaration else
                    "la diferencia se calcula contra un basal que viene de una sonda sintética: es una medición de "
                    "sensibilidad, no una cantidad del paciente")}


def chronotropic_reserve(anchors, profile, base_rate: float) -> dict:
    """La reserva, **leída** de la Enmienda 4. El campo existe desde entonces y ningún caso del banco lo declara."""
    declared = anchors.chronotropic_reserve_bpm
    return {"reserve_bpm": _reserve.reserve_bpm(float(base_rate), profile.sinus_rate_ceiling_bpm, declared),
            "state": DECLARED if _reserve.is_declared(declared) else NOT_DECLARED,
            "is_the_patient_own": _reserve.is_declared(declared),
            "family_ceiling_bpm": float(profile.sinus_rate_ceiling_bpm),
            "note": "sin reserva declarada la cota es el techo de la familia menos el basal, exactamente como antes "
                    "de la Enmienda 4"}


def pre_encounter_state(anchors) -> dict:
    """El estado fisiológico **previo al encuentro**: la capa de referencia del paciente y lo acumulado antes.

    No es una cantidad: es la capa que el núcleo ya separa (``ARRIVAL_LAYERS['physiological_reference']``) más el
    único campo que lleva lo acumulado antes de llegar. Se lee campo por campo, con su estado de declaración, para
    que «no declarado» sea visible en vez de inferirse de un valor neutro.
    """
    reference = {name: {"value": getattr(anchors, name, None), "state": _declaration_state(anchors, name),
                        "source": _source(anchors, name)}
                 for name in ARRIVAL_LAYERS["physiological_reference"]}
    accrued = {"arrival_oxygen_debt": {"value": anchors.arrival_oxygen_debt,
                                       "state": _declaration_state(anchors, "arrival_oxygen_debt"),
                                       "source": _source(anchors, "arrival_oxygen_debt")}}
    declared = sorted(name for name, row in reference.items() if row["state"] == DECLARED)
    return {"physiological_reference": reference, "accrued_before_arrival": accrued,
            "declared_by_the_case": tuple(declared), "how_many_declared": len(declared),
            "note": "un campo neutro no es un campo declarado: `beta_blockade = 0.0` y `pump_reserve = 1.0` son los "
                    "valores que el núcleo asume cuando el caso no dice nada"}


def reading(anchors, profile, *, rule: str | None = BASELINE_RULE_UNSET) -> dict:
    """Las ocho cantidades de un paciente, juntas, con el estado de declaración de cada una."""
    conduction = conduction_and_escape(anchors, profile)
    executable = executable_baseline_rate(anchors, profile, rule=rule)
    return {
        "rule": rule,
        "pre_encounter_state": pre_encounter_state(anchors),
        "intrinsic_rate": declared_baseline(anchors),
        "observed_rate": observed_rate(anchors),
        "sympathetic_compensation": sympathetic_compensation(anchors, profile, rule=rule),
        "chronotropic_reserve": chronotropic_reserve(anchors, profile, executable["rate_bpm"]),
        "rhythm": conduction["rhythm"],
        "conduction": conduction["conduction"],
        "escape_rate": conduction["escape_rate"],
        "executable_baseline": executable,
    }


#: Las entradas declaradas del impulso común, cada una con la GANANCIA del perfil que la lee y, cuando el caso la
#: trae, el ESTÍMULO de llegada que la alimenta. La lista es la del propio núcleo (`derived.sympathetic_target` y su
#: docstring), no una de esta capa: aquí sólo se lee en qué estado está cada una.
DRIVE_INPUTS = (
    ("acute_deficit", "acute_deficit_to_sympathetic_gain", None),
    ("oxygen_debt", "debt_to_sympathetic_gain", "arrival_oxygen_debt"),
    ("respiratory_distress", "distress_to_sympathetic_gain", "arrival_respiratory_distress"),
    ("systemic_stress", "systemic_stress_to_sympathetic_gain", "arrival_systemic_stress"),
    ("hypoxaemia", "sympathetic_per_hypoxaemia_point", None),
    ("hypoglycaemia", "sympathetic_per_hypoglycaemia_mg_dl", None),
    ("pressure_deficit", "sympathetic_per_pressure_deficit", None),
    ("baroreflex", "baroreflex_to_sympathetic_gain", None),
)
#: El estado de una entrada: su lector no está declarado, su ganancia es cero, o la ganancia está viva.
GAIN_UNSET = "THE_READER_IS_UNSET"
GAIN_ZERO = "THE_GAIN_IS_ZERO_IN_THIS_PROFILE"
GAIN_LIVE = "THE_GAIN_IS_LIVE"


def drive_inputs(anchors, profile) -> dict:
    """**Las entradas del canal, no el canal:** en qué estado está cada entrada del impulso común.

    Separa a propósito la GANANCIA (del perfil, una constante común) del ESTÍMULO de llegada (del caso, una cantidad
    del paciente). Una ganancia viva con un estímulo en cero no aporta nada, y un estímulo que ningún caso declara no
    se puede arreglar eligiendo una ganancia: es lo que `docs/PHASE7_DISTRESS_GAIN.md` dejó dicho y lo que esta
    lectura comprueba sobre el árbol real.
    """
    rows = {}
    for name, gain_field, stimulus_field in DRIVE_INPUTS:
        gain = getattr(profile, gain_field, None)
        if gain is None:
            state = GAIN_UNSET
        elif gain == 0.0:
            state = GAIN_ZERO
        else:
            state = GAIN_LIVE
        stimulus = None if stimulus_field is None else getattr(anchors, stimulus_field, None)
        rows[name] = {"gain_field": gain_field, "gain": gain, "gain_state": state,
                      "arrival_stimulus_field": stimulus_field, "arrival_stimulus": stimulus,
                      "the_arrival_stimulus_is_zero": stimulus == 0.0 if stimulus is not None else None}
    live = sorted(name for name, row in rows.items() if row["gain_state"] == GAIN_LIVE)
    unset = sorted(name for name, row in rows.items() if row["gain_state"] == GAIN_UNSET)
    declared_stimuli = [row for row in rows.values() if row["arrival_stimulus"] is not None]
    return {"inputs": rows, "gains_live": tuple(live), "gains_unset": tuple(unset),
            "arrival_stimuli_all_zero": all(row["the_arrival_stimulus_is_zero"] for row in declared_stimuli),
            "note": "una ganancia viva con el estímulo de llegada en cero no aporta nada al impulso de llegada"}


def the_three_compensations(anchors, profile) -> dict:
    """Las tres cantidades que hoy se presentan como «la compensación», medidas por separado y comparadas.

    (1) la parte informada, que es una resta; (2) el impulso fisiológico, que es estado; (3) el incremento que de
    verdad llega a la frecuencia, topado por la reserva. El propio núcleo informa la discrepancia entre la primera y
    la tercera como ``mismatch_bpm`` y **no la absorbe**.
    """
    decomposition = _dv.heart_rate_decomposition(anchors, profile)
    return {
        "reported_share_bpm": decomposition["arrival_sympathetic_bpm"],
        "physiological_drive": decomposition["arrival_drive"],
        "increment_that_reaches_the_rate_bpm": decomposition["saturated_bpm"],
        "predicted_arrival_hr": decomposition["predicted_arrival_hr"],
        "observed_arrival_hr": decomposition["observed_arrival_hr"],
        "mismatch_bpm": decomposition["mismatch_bpm"],
        "they_agree": abs(decomposition["mismatch_bpm"]) < 1.0,
        "why_they_can_disagree": ("la parte informada es la resta contra el basal y el incremento sale del impulso "
                                  "que el estado calcula: nada obliga a que coincidan, y el núcleo informa la "
                                  "diferencia en vez de absorberla con un residuo"),
    }


def what_this_layer_does_not_do() -> tuple:
    return (
        "no edita `clinical_core/`: la Enmienda 8 del linaje no se abre y ninguna concesión se re-liga",
        "no elige un basal para ningún caso, ni siquiera el punto medio de la banda de su propia familia",
        "no declara una reserva cronotrópica para ningún caso",
        "no elige una ruta de compensación: las tres están medidas y ninguna aprobada",
        "no introduce ninguna constante: los tres testigos se leen de `gi_reference.RESTING_HR`",
        "no cambia la frecuencia que ve el residente, que sigue viniendo del motor heredado",
        "no amplía ninguna autoridad: `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`",
    )
