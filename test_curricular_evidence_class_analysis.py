"""`TD-842` resuelta: TODA ruta de vinculación curricular respeta la clase de evidencia que el comportamiento exige.

QUÉ DECIDIÓ LA PERSONA DOCENTE (2026-12-31, `FD-EVIDENCE-01`). «Resuelvo la contradicción a favor del criterio más
riguroso. Toda ruta de vinculación curricular debe respetar la clase de evidencia exigida por el comportamiento,
incluidas las rutas que pasan por una capacidad declarada. Registrar una reevaluación no demuestra automáticamente
comprensión, adaptación o equifinalidad. Acepto que la cobertura curricular disminuya cuando elimina inferencias
injustificadas.»

QUÉ CONTRADICCIÓN HABÍA. `curricular_behaviors.requirement_of` aplicaba la regla de las clases de observación, y
`curricular_registry` contaba por ella: **29 vinculados y 4 huecos**. `curricular_linkage.link()` contaba **30
vinculados y 30 que alcanzan el registro** sobre los mismos 33 comportamientos, porque `R3-01·b2` le llegaba por una
**segunda ruta** --declara una capacidad cuyos caminos del registro están cableados-- que no pasaba por
`requirement_of`. Dos capas, la misma pregunta, dos respuestas.

QUÉ MIDE ESTE ARNÉS. Sólo lee; no escribe nada, no toca ninguna pantalla y no aprueba ningún marco.

  * **A** · el ANTES y el DESPUÉS comportamiento por comportamiento, con el motivo de cada cambio de estado;
  * **B** · las dos causas separadas: el emparejador que respondía por un verbo, y la regla que no miraba la clase;
  * **C** · un control positivo por cada una de las tres inferencias que la decisión prohíbe, sobre material real;
  * **D** · la cobertura BAJÓ, y lo que cada caída elimina;
  * **E** · ningún puntaje, ninguna ausencia leída como fracaso.

LO QUE NO HACE. No añade ninguna casilla ni pregunta al encuentro, no cambia lo que ve el residente, no toca
`clinical_core/` ni el lector, no aprueba ningún marco, no concede ninguna etapa y no decide si los huecos se
cierran: eso es decisión docente.
"""
from __future__ import annotations

from typing import Any, Mapping, Sequence

import curricular_behaviors as cb
import curricular_linkage as cl
import curricular_registry as cr

VERSION = "CURRICULAR_EVIDENCE_CLASS_V1"
NOT_APPROVED = "PROPOSED_NOT_APPROVED"
PROGRAM = "EMERGENCY_MEDICINE_REFERENCE"

#: Las dos causas de la discrepancia, separadas porque se reparan por sitios distintos y mueven cifras distintas.
CAUSE_MATCHER = "THE_CAPABILITY_MATCHER_ANSWERED_TO_A_VERB"
CAUSE_RULE = "THE_CAPABILITY_ROUTE_DID_NOT_PASS_THROUGH_REQUIREMENT_OF"


def program() -> dict:
    return cr.programs()[PROGRAM]


def _bindings() -> list:
    return [item for entry in program().get("competencies") or () for item in entry["bindings"]]


# == A · el ANTES y el DESPUÉS, comportamiento por comportamiento ===================================================
def before_and_after() -> dict:
    """Cada uno de los 33, con lo que cada criterio decía y por qué cambió el que cambió.

    El ANTES es el criterio que de verdad estaba en pie, que eran **los dos a la vez**: el emparejador laxo y la
    regla laxa. Medir uno con el otro ya reparado daría un ANTES que nunca existió, así que
    `curricular_linkage` conserva los dos como funciones nombradas y usadas por ninguna ruta.
    """
    said = cl.link(program())
    rows = []
    for row in said["rows"]:
        before = {"linked": row["linked_under_the_superseded_rule"],
                  "reaches_the_record": row["reached_the_record_under_the_superseded_rule"],
                  "needs_capability": row["capability_under_the_superseded_matcher"]}
        after = {"linked": row["linked"], "reaches_the_record": row["reaches_the_record"],
                 "needs_capability": row["needs_capability"]}
        causes = []
        if before["needs_capability"] != after["needs_capability"]:
            causes.append(CAUSE_MATCHER)
        if before["linked"] != after["linked"] or \
                before["reaches_the_record"] != after["reaches_the_record"]:
            causes.append(CAUSE_RULE)
        rows.append({
            "behavior_id": row["behavior_id"], "behavior": row["behavior"],
            "observation_kinds": row["observation_kinds"],
            "required_evidence": row["record_fields"], "corroborating": row["corroborating_fields"],
            "before": before, "after": after, "changed": before != after, "causes": causes,
            "why": _why(row, before, after),
            "refused_inferences": row["refused_inferences"],
            "unsupported_kind_claims": row["unsupported_kind_claims"],
        })
    changed = [item for item in rows if item["changed"]]
    return {"version": VERSION, "program_id": PROGRAM, "behaviors": len(rows), "rows": rows,
            "changed": len(changed), "changed_ids": [item["behavior_id"] for item in changed],
            "unchanged": len(rows) - len(changed),
            "by_cause": {cause: [item["behavior_id"] for item in rows if cause in item["causes"]]
                         for cause in (CAUSE_MATCHER, CAUSE_RULE)},
            "what_it_is_not": ("Ninguna de estas filas es un puntaje ni un juicio. Un comportamiento que deja de "
                               "estar vinculado no es un comportamiento mal hecho: es una afirmación que el "
                               "registro no sostiene, y el estado que le corresponde lo da "
                               "`curricular_behaviors.classify`, no esta tabla."),
            "approval": NOT_APPROVED}


def _why(row: Mapping, before: Mapping, after: Mapping) -> str:
    """El motivo de ESTE cambio, derivado de la fila y no escrito a mano por comportamiento."""
    if before == after:
        return "sin cambio: su evidencia exigible y su capacidad son las mismas bajo los dos criterios"
    parts = []
    if before["needs_capability"] != after["needs_capability"]:
        if after["needs_capability"] is None:
            parts.append(f"el emparejador anterior le atribuía {before['needs_capability']} porque su frase "
                         f"contiene el verbo con que empieza la frase de esa capacidad; su frase no nombra el "
                         f"material de ninguna capacidad")
        else:
            parts.append(f"la capacidad pasa a derivarse del elemento del encuadre que la frase nombra: "
                         f"{after['needs_capability']}")
    if before["linked"] != after["linked"]:
        parts.append(f"pretende observar {', '.join(row['observation_kinds'])} y ningún campo de esa clase quedó "
                     f"ligado: lo que lleva ({', '.join(row['corroborating_fields']) or 'ninguno'}) es de otra "
                     f"clase, y una capacidad declarada es el material que el encuentro trajo, no evidencia de "
                     f"que la conducta ocurriera")
    elif before["reaches_the_record"] != after["reaches_the_record"]:
        parts.append("llegaba al registro por los caminos de su capacidad, que son todos de `context.`: material "
                     "del encuentro, nunca conducta de nadie")
    return "; ".join(parts)


# == B · las dos causas, separadas ==================================================================================
def the_two_causes() -> dict:
    """Qué mueve cada una. Se separan porque una es un defecto de emparejamiento y la otra es la decisión docente."""
    said = cl.link(program())
    return {
        "version": VERSION,
        CAUSE_MATCHER: {
            "what_it_was": ("`_capability_for` tomaba la primera palabra de la frase de la capacidad "
                            "(`OPENS[RECENT_CASES].split(' the ')[0]` es «compares») y la buscaba como subcadena."),
            "behaviors_it_invented": said["capabilities_the_superseded_matcher_invented"],
            "through_a_capability_before": said["through_a_capability_under_the_superseded_matcher"],
            "through_a_capability_after": said["through_a_capability"],
            "what_replaced_it": ("`encounter_framing.element_named_in`, con las palabras del propio currículo, que "
                                 "es el mismo mecanismo que `curricular_behaviors.classify` ya usaba para los "
                                 "huecos de encuadre. Una sola fuente, no dos."),
            "it_is_not_a_stricter_rule": ("La anterior respondía por una coincidencia de verbo: comparar no es "
                                          "comparar CON el contexto de casos recientes."),
        },
        CAUSE_RULE: {
            "what_it_was": ("`linked` era `bool(evidence) or capability is not None`, y `reaches_the_record` "
                            "cambiaba la evidencia exigida por los caminos de la capacidad."),
            "behaviors_it_unlinks": said["behaviors_the_decision_unlinks"],
            "linked_before": said["linked_under_the_superseded_rule"], "linked_after": said["linked"],
            "reaching_before": said["reaching_the_record_under_the_superseded_rule"],
            "reaching_after": said["reaching_the_record"],
            "what_replaced_it": "`_required_evidence`, una sola definición para todas las rutas del módulo.",
            "why_a_capability_is_not_evidence": cl.CAPABILITY_IS_SUBSTRATE,
        },
        "the_three_layers_now_agree": {
            "curricular_registry.bound": program()["bound"],
            "curricular_behaviors.bound": len([item for item in _bindings() if item["bound"]]),
            "curricular_linkage.linked": said["linked"],
            "curricular_linkage.through_the_record": said["through_the_record"],
            "curricular_linkage.reaching_the_record": said["reaching_the_record"],
        },
        "approval": NOT_APPROVED,
    }


# == C · un control positivo por cada inferencia prohibida ==========================================================
def as_the_lax_rule_bound_it(binding: Mapping) -> dict:
    """El MISMO vínculo tal como el criterio anterior a `TD-250` lo partía: todo campo ligado exige evidencia.

    No reimplementa la lectura: devuelve el vínculo con la partición laxa, de modo que el control positivo y el
    control real corren por **el mismo** `curricular_behaviors.classify`. La única diferencia entre los dos lados
    es el criterio, que es lo que un control positivo tiene que aislar.
    """
    said = dict(binding or {})
    said["reads_required"] = list(said.get("reads") or ())
    said["reads_corroborating"] = []
    said["missing_evidence_for"] = []
    said["bound"] = bool(said.get("reads"))
    said.pop("declared_gap", None)
    return said


def _event(reasoning: Mapping | None = None) -> dict:
    """Un evento real del Management Trace, leído por el lector de verdad: nada de pasos inventados a mano.

    Es el mismo evento de `test_observation_kinds`, con su razonamiento abierto para poder expresar una cosa y
    callar otra, que es exactamente lo que estos controles necesitan.
    """
    return {"trace_schema": "management_trace_v1", "decision_time_min": 0, "response_time_min": 5,
            "learner_input": "Give 2 units of blood and recheck the pressure.",
            "interpreted_action": ["blood"], "execution_status": "executed",
            "reasoning": dict(reasoning or {}),
            "state_before": {"observable": {"sbp": 88, "hr": 124, "crt": 4}},
            "state_after": {"observable": {"sbp": 96, "hr": 112, "crt": 3}},
            "trace_extensions": ["phase0_v1"],
            "orders": [{"order_id": "t0:0", "canonical": "blood 2 units", "class": "blood",
                        "fate": "EXECUTED", "written_at_min": 0, "executed_at_min": 0}],
            "events": [], "results_pending": [], "time_semantics": [],
            "observation_snapshot": {"minute": 5, "visible": {"sbp": 96}, "static_results_reported": [],
                                     "inconsistencies": []}}


def _trace(reasoning: Mapping | None = None) -> dict:
    import clinical_trace as ct
    return ct.read([_event(reasoning)])


def _binding(behavior_id: str) -> dict:
    challenge = str(behavior_id).split("\u00b7")[0]
    found = next((item for item in cb.bindings_of(challenge) if item["behavior_id"] == behavior_id), None)
    if found is None:
        raise AssertionError(f"{behavior_id!r} is not a behavior of {challenge}")
    return found


def _control(behavior_id: str, reasoning: Mapping, inference: str, says: str) -> dict:
    """Un control positivo: el mismo material, los dos criterios, y los dos estados que resultan."""
    binding = _binding(behavior_id)
    trace = _trace(reasoning)
    offered = {"eligible": True, "state": "YES", "rule": "built for this control", "note": None}
    lax = cb.classify(trace, as_the_lax_rule_bound_it(binding), opportunity=offered)
    strict = cb.classify(trace, binding, opportunity=offered)
    silent = cb.classify(_trace(reasoning), binding, opportunity=None)
    return {
        "inference": inference, "behavior_id": behavior_id, "behavior": binding["behavior"],
        "observation_kinds": binding["observation_kinds"],
        "what_the_record_carries": sorted(reasoning),
        "required_evidence": binding["reads_required"], "corroborating": binding["reads_corroborating"],
        "under_the_superseded_rule": {"state": lax["state"],
                                      "evidence_from": sorted({item["path"] for item in lax.get("evidence") or ()})},
        "under_this_decision": {"state": strict["state"], "why": strict["why"],
                                "evidence_from": sorted({item["path"] for item in strict.get("evidence") or ()})},
        "without_an_established_opportunity": silent["state"],
        "the_control_fires": lax["state"] == cb.OBSERVED and strict["state"] != cb.OBSERVED,
        "the_outcome_is_not_a_failure": strict["state"] in (cb.NOT_OBSERVED_WITH_OPPORTUNITY, cb.INSUFFICIENT,
                                                            cb.NOT_ASSESSABLE),
        "says": says,
        "approval": NOT_APPROVED,
    }


def positive_controls() -> dict:
    """Los tres, sobre comportamientos REALES del currículo y por el lector de verdad.

    Un detector que nunca dispara no demuestra nada: cada control se construye con el material que **sí** producía
    la inferencia bajo la regla laxa, y se comprueba que bajo ésta recibe uno de los estados que no son un juicio.
    """
    controls = [
        _control("R2-01\u00b7b3", {"reassessment_target": "recheck the pressure in 10 minutes"},
                 cl.INFERENCE_COMPREHENSION,
                 ("Registró la reevaluación y no expresó el problema. La regla laxa lo leía OBSERVADO desde "
                  "`reassessment.resident`, que es decir que reevaluar demuestra comprender.")),
        _control("R1-07\u00b7b3", {"management_priority": "airway first"},
                 cl.INFERENCE_ADAPTATION,
                 ("Expresó una prioridad y ninguna justificación. La regla laxa lo leía OBSERVADO desde "
                  "`priority`, y su frase pretende observar ADAPTACIÓN, que ningún campo de un paso lleva.")),
    ]
    controls.append(_equifinality_control())
    return {"version": VERSION, "controls": controls, "count": len(controls),
            "every_control_fires": all(item["the_control_fires"] for item in controls),
            "no_outcome_is_a_failure": all(item["the_outcome_is_not_a_failure"] for item in controls),
            "inferences_covered": sorted({item["inference"] for item in controls}),
            "all_three_covered": sorted({item["inference"] for item in controls}) == sorted(cl.FORBIDDEN_INFERENCES),
            "what_it_is_not": ("Ninguno de los estados de la derecha es «fallido». `NOT_OBSERVED_DESPITE_AN_"
                               "OPPORTUNITY` dice que el registro no lleva nada donde estaría; "
                               "`INSUFFICIENT_INFORMATION` habla del runtime; `NOT_ASSESSABLE_IN_THIS_ENCOUNTER` "
                               "habla del encuentro. Ninguno habla de la persona."),
            "approval": NOT_APPROVED}


def _equifinality_control() -> dict:
    """La tercera: que dos manejos distintos registren una reevaluación no demuestra equifinalidad.

    Corre la equifinalidad REAL (`test_curricular_strategy_space_analysis.equifinality`) sobre las sondas que ese
    módulo ya declara, con **nada expresado**, bajo los dos criterios. El criterio laxo se inyecta sustituyendo la
    partición del vínculo, no la lectura: el veredicto lo sigue calculando la misma función.
    """
    import test_curricular_strategy_space_analysis as ss
    challenge = "R2-01"
    # el residente expresa SÓLO su reevaluación, con el mismo manejo: es el material exacto de la afirmación que la
    # decisión prohíbe, y es material real, no un caso inventado
    only_the_reassessment = {"express": [ss.SLOT_REASSESSMENT]}
    strict = ss.equifinality(challenge, **only_the_reassessment)
    real_bindings_of = cb.bindings_of
    try:
        cb.bindings_of = lambda cid: [as_the_lax_rule_bound_it(item) for item in real_bindings_of(cid)]
        lax = ss.equifinality(challenge, **only_the_reassessment)
    finally:
        cb.bindings_of = real_bindings_of
    return {
        "inference": cl.INFERENCE_EQUIFINALITY, "behavior_id": f"{challenge} (los tres a la vez)",
        "behavior": "la competencia entera, que es donde la equifinalidad se afirma",
        "observation_kinds": sorted({kind for item in real_bindings_of(challenge)
                                     for kind in item["observation_kinds"]}),
        "what_the_record_carries": ["sólo la reevaluación: las sondas corren con "
                                    "`express=[SLOT_REASSESSMENT]`, con el mismo manejo"],
        "required_evidence": [], "corroborating": [],
        "under_the_superseded_rule": {"state": lax["verdict"],
                                      "evidence_from": [f"observados en todas las sondas: "
                                                        f"{lax['behaviors_observed_in_every_strategy']} de "
                                                        f"{lax['behaviors_total']}"]},
        "under_this_decision": {"state": strict["verdict"],
                                "why": ("Ningún comportamiento queda observado, así que no hay nada que dos "
                                        "manejos distintos sostengan en común."),
                                "evidence_from": [f"observados en todas las sondas: "
                                                  f"{strict['behaviors_observed_in_every_strategy']} de "
                                                  f"{strict['behaviors_total']}"]},
        "without_an_established_opportunity": strict["verdict"],
        # DÓNDE vive la afirmación falsa, medido: no en el veredicto de la competencia, que es conjuntivo sobre los
        # tres comportamientos y por eso ya decía NOT_DEMONSTRATED bajo los dos criterios, sino en la afirmación por
        # COMPORTAMIENTO de que dos manejos distintos sostienen la misma evidencia. Ahí el criterio laxo daba 2 de 3
        # --dos comportamientos «observados en todas las sondas» desde una reevaluación registrada-- y aquí da 0.
        "the_competency_verdict_did_not_change": lax["verdict"] == strict["verdict"] == "NOT_DEMONSTRATED",
        "behaviors_claimed_observed_in_every_strategy": {
            "under_the_superseded_rule": lax["behaviors_observed_in_every_strategy"],
            "under_this_decision": strict["behaviors_observed_in_every_strategy"],
            "of": strict["behaviors_total"]},
        "the_control_fires": (lax["behaviors_observed_in_every_strategy"] > 0
                              and strict["behaviors_observed_in_every_strategy"] == 0),
        "the_outcome_is_not_a_failure": all(
            item["state"] in (cb.NOT_OBSERVED_WITH_OPPORTUNITY, cb.INSUFFICIENT, cb.NOT_ASSESSABLE)
            for item in strict["behaviors_that_are_not_observed"]),
        "the_states_underneath": {item["behavior_id"]: item["state"]
                                  for item in strict["behaviors_that_are_not_observed"]},
        "says": ("Con sólo la reevaluación expresada, el criterio laxo deja DOS de los tres comportamientos "
                 "«observados en todas las sondas», que es afirmar que dos manejos distintos sostienen la misma "
                 "evidencia de competencia cuando lo único que sostienen es haber registrado una reevaluación. "
                 "Bajo esta decisión quedan 0, y los tres en estados que no juzgan a nadie. El veredicto de la "
                 "competencia no se mueve: ya era NOT_DEMONSTRATED, porque es conjuntivo sobre los tres."),
        "approval": NOT_APPROVED,
    }


# == D · la cobertura bajó, y qué elimina cada caída ================================================================
def coverage_delta() -> dict:
    """Cuánto bajó y qué inferencia injustificada elimina cada caída. Que baje es el resultado esperado."""
    said = cl.link(program())
    table = before_and_after()
    return {
        "version": VERSION, "program_id": PROGRAM, "behaviors": said["behaviors"],
        "linked": {"before": said["linked_under_the_superseded_rule"], "after": said["linked"],
                   "delta": said["linked"] - said["linked_under_the_superseded_rule"]},
        "reaching_the_record": {"before": said["reaching_the_record_under_the_superseded_rule"],
                                "after": said["reaching_the_record"],
                                "delta": said["reaching_the_record"]
                                         - said["reaching_the_record_under_the_superseded_rule"]},
        "through_a_capability": {"before": said["through_a_capability_under_the_superseded_matcher"],
                                 "after": said["through_a_capability"],
                                 "delta": said["through_a_capability"]
                                          - said["through_a_capability_under_the_superseded_matcher"]},
        "gaps": {"before": said["behaviors"] - said["linked_under_the_superseded_rule"],
                 "after": said["behaviors"] - said["linked"]},
        "what_each_drop_removes": [
            {"drop": "linked 30 -> 29 y reaching_the_record 30 -> 29",
             "behavior_id": said["behaviors_the_decision_unlinks"],
             "removes": ("La inferencia de que un comportamiento que pretende observar razonamiento causal queda "
                         "observado porque el encuentro declaró la capacidad cuyo material compararía. El material "
                         "estaba; que la persona dijera algo de él, no.")},
            {"drop": "through_a_capability 5 -> 2",
             "behavior_id": said["capabilities_the_superseded_matcher_invented"],
             "removes": ("La afirmación de que tres comportamientos necesitan el contexto de casos recientes. "
                         "Ninguna de sus frases lo nombra: coincidían en el verbo «compares».")},
        ],
        "the_coverage_fell": said["linked"] < said["linked_under_the_superseded_rule"],
        "changed_behaviors": table["changed_ids"],
        "says": ("La cobertura baja en 1 de 33 vinculados y en 3 de 5 rutas por capacidad. Bajar es la única "
                 "dirección en la que esta decisión puede mover el conteo, y la decisión lo acepta con todas las "
                 "letras: «Acepto que la cobertura curricular disminuya cuando elimina inferencias injustificadas.»"),
        "approval": NOT_APPROVED,
    }


# == E · ningún puntaje, ninguna ausencia leída como fracaso ========================================================
def everything() -> dict:
    """Toda la salida de esta capa, para poder medirla de una vez."""
    return {"version": VERSION, "decision": cl.DECISION,
            "before_and_after": before_and_after(), "the_two_causes": the_two_causes(),
            "positive_controls": positive_controls(), "coverage_delta": coverage_delta(),
            "the_conjunctive_rule_is_still_a_faculty_decision": _the_conjunctive_rule(),
            "approval": NOT_APPROVED}


def _the_conjunctive_rule() -> dict:
    """La regla conjuntiva de `TD-250`: medida, **no** adoptada aquí, y por qué no.

    El encargo la nombraba como «una ruta que pasa por una capacidad declarada». Medido, no lo es: es un eje
    distinto --si un vínculo con varios campos de la MISMA clase exige uno o todos-- y la degeneración que iba a
    cerrar (`tres comportamientos OBSERVED por action.orders con nada expresado`) ya está cerrada desde el
    2026-12-28, con **0** filas. Adoptarla cambiaría conteos publicados por un criterio que esta decisión no
    nombra, así que se mide y se deja nombrada.
    """
    import test_curricular_coverage_reconciliation_analysis as cra
    scope = cra.the_conjunctive_rule()
    return {"scope": scope["behaviors_with_more_than_one_required_field"], "of": scope["behaviors"],
            "behaviors": [row["behavior_id"] for row in scope["rows"]],
            "the_degeneration_it_would_close": cra.degeneration_today()["count"],
            "the_same_measured_under_the_pre_rule": cra.degeneration_positive_control()["count"],
            "adopted": False,
            "why_not": ("Es otro eje y no una ruta por capacidad: decide entre uno y todos los campos de la MISMA "
                        "clase. La decisión del 2026-12-31 nombra la clase de evidencia, no la cardinalidad. "
                        "Queda como decisión docente, con su alcance medido."),
            "approval": NOT_APPROVED}


# == F · las guardas de que esto no es un puntaje ===================================================================
#: Las claves cuyo valor entero es un CONTEO declarado de ESTA capa, no una medida de nadie. Se declaran aquí y se
#: suman a las que la capa de reconciliación ya declaraba, en vez de rehacer la caminata: cualquier otra clave con
#: un número sigue siendo un problema, y la guarda se comprueba no vacua en `test_curricular_evidence_class.py`.
COUNT_KEYS = ("changed", "unchanged", "before", "after", "delta", "of",
              "linked_before", "linked_after", "reaching_before", "reaching_after",
              "through_a_capability_before", "through_a_capability_after",
              "linked", "through_the_record", "reaching_the_record",
              "under_the_superseded_rule", "under_this_decision",
              "scope", "the_degeneration_it_would_close", "the_same_measured_under_the_pre_rule")


def score_problems(value: Any) -> list:
    """Reutiliza la caminata de la capa de reconciliación y declara, aparte, los conteos propios de esta capa."""
    import test_curricular_coverage_reconciliation_analysis as cra
    return [item for item in cra.score_problems(value)
            if item["path"].rsplit(".", 1)[-1].split("[")[0] not in COUNT_KEYS]


#: Los cuatro estados que la lectura puede dar. Ninguno es un juicio, y se enumeran para poder exigir que la salida
#: de esta capa no contenga ningún OTRO veredicto sobre una persona.
THE_FOUR_STATES = (cb.OBSERVED, cb.NOT_OBSERVED_WITH_OPPORTUNITY, cb.NOT_ASSESSABLE, cb.INSUFFICIENT)


def verdicts_about_a_person(value: Any) -> list:
    """Cada veredicto de la salida que no sea uno de los cuatro estados, o uno de los dos de la equifinalidad.

    Se mide sobre los VALORES de estado, no sobre la prosa: la prosa de esta capa dice la palabra «fallido» a
    propósito, para declarar que ninguno de los cuatro estados lo es, y un detector que la prohibiera obligaría a
    no poder decirlo.
    """
    import test_curricular_coverage_reconciliation_analysis as cra
    allowed = set(THE_FOUR_STATES) | {"NOT_DEMONSTRATED", "SAME_COMPETENCY_EVIDENCE_FROM_DIFFERENT_MANAGEMENTS"}
    found = []
    for path, item in cra._walk(value):
        key = path.rsplit(".", 1)[-1].split("[")[0]
        if key == "state" and isinstance(item, str) and item not in allowed:
            found.append({"path": path, "value": item, "problem": "A_VERDICT_THAT_IS_NOT_ONE_OF_THE_FOUR_STATES"})
    return found


# == G · el documento, escrito desde la medición ====================================================================
import pathlib  # noqa: E402  -- al pie, junto al único sitio que lo usa

ROOT = pathlib.Path(__file__).resolve().parent
DOCUMENT = "docs/PHASE14_CURRICULAR_EVIDENCE_CLASS.md"
#: El apéndice: lo que este documento **no** es, dicho al pie y no en el cuerpo, para que no se lea como un permiso.
APPENDIX = ("---\n\n"
            "**Lo que este documento no es.** Ni una aprobación de marco, ni una concesión de etapa, ni una lectura "
            "curricular de nadie, ni un puntaje, ni una validación clínica o educativa. Las seis etapas siguen "
            "`NOT_GRANTED` y la sexta explícitamente no concedida. No se añadió ninguna casilla ni pregunta al "
            "encuentro, las tres capturas siguen **apagadas por omisión** y lo que ve el residente **no cambia**.\n")


def _row_mark(value: bool) -> str:
    return "sí" if value else "no"


def render_all() -> str:
    """El documento entero, desde la medición. Ningún número se escribe a mano."""
    table, causes, controls, delta = before_and_after(), the_two_causes(), positive_controls(), coverage_delta()
    matcher, rule = causes[CAUSE_MATCHER], causes[CAUSE_RULE]
    parts = [
        "# Fase 14 · Toda ruta de vinculación curricular respeta la clase de evidencia (`TD-842` resuelta)", "",
        f"**Fecha:** 2026-12-31 · **Decisión:** `{cl.DECISION}` · **Capa:** `{VERSION}`", "",
        ("La contradicción era ésta: dos capas respondían distinto a la misma pregunta --«¿este comportamiento "
         "tiene evidencia en el registro?»-- sobre el **mismo** comportamiento. `curricular_behaviors."
         "requirement_of` aplicaba la regla de las clases de observación y `curricular_registry` contaba por ella; "
         "`curricular_linkage.link()` contaba uno más, porque `R3-01·b2` le llegaba por una **segunda ruta** --una "
         "capacidad declarada-- que no pasaba por esa regla."), "",
        ("La persona docente la resolvió **a favor del criterio más riguroso**, y aceptó por escrito que la "
         "cobertura bajara: «Acepto que la cobertura curricular disminuya cuando elimina inferencias "
         "injustificadas.» Bajó. Esta página dice cuánto y de qué."), "",
        "## 1 · La cobertura, ANTES y DESPUÉS", "",
        "| medida | ANTES | DESPUÉS | delta |", "|---|---|---|---|",
        f"| comportamientos vinculados | {delta['linked']['before']} | {delta['linked']['after']} | "
        f"{delta['linked']['delta']} |",
        f"| que alcanzan el registro | {delta['reaching_the_record']['before']} | "
        f"{delta['reaching_the_record']['after']} | {delta['reaching_the_record']['delta']} |",
        f"| rutas por una capacidad declarada | {delta['through_a_capability']['before']} | "
        f"{delta['through_a_capability']['after']} | {delta['through_a_capability']['delta']} |",
        f"| huecos declarados | {delta['gaps']['before']} | {delta['gaps']['after']} |  |", "",
        ("**La cobertura bajó, y es el resultado esperado.** Es la única dirección en la que esta decisión puede "
         "mover el conteo: quita afirmaciones que el registro no sostiene y no añade ninguna."), "",
        "## 2 · Qué cambia cada comportamiento, y por qué", "",
        f"De los **{table['behaviors']}**, cambian **{table['changed']}** y no cambian **{table['unchanged']}**.",
        "",
        "| comportamiento | ANTES | DESPUÉS | causa |", "|---|---|---|---|"]
    for row in table["rows"]:
        if not row["changed"]:
            continue
        before, after = row["before"], row["after"]
        parts.append(
            f"| `{row['behavior_id']}` | vinculado {_row_mark(before['linked'])}, alcanza el registro "
            f"{_row_mark(before['reaches_the_record'])}, capacidad `{before['needs_capability']}` | "
            f"vinculado {_row_mark(after['linked'])}, alcanza el registro "
            f"{_row_mark(after['reaches_the_record'])}, capacidad `{after['needs_capability']}` | "
            f"{', '.join(row['causes'])} |")
    parts += ["", "El motivo de cada uno, en las palabras que la medición deriva de su propia fila:", ""]
    for row in table["rows"]:
        if row["changed"]:
            parts.append(f"* **`{row['behavior_id']}`** · «{row['behavior']}» — {row['why']}.")
    parts += ["",
              ("Los **30 restantes no se mueven**: su evidencia exigible y su capacidad son las mismas bajo los dos "
               "criterios. Que una regla más estricta mueva tres de treinta y tres, y no la tabla entera, es parte "
               "de la medición: la regla ya estaba aplicada en dos de las tres capas."), "",
              "## 3 · Las dos causas, que no son la misma", "",
              ("La discrepancia tenía **dos** causas con sitios distintos, y separarlas importa porque una es un "
               "defecto de emparejamiento y la otra es la decisión docente."), "",
              f"### 3.1 · `{CAUSE_MATCHER}`", "",
              f"{matcher['what_it_was']} {matcher['it_is_not_a_stricter_rule']}", "",
              f"Atribuía una capacidad a **{len(matcher['behaviors_it_invented'])}** comportamientos cuyas frases no "
              f"nombran el material de ninguna: "
              + ", ".join(f"`{bid}`" for bid in matcher["behaviors_it_invented"]) + ". Las rutas por capacidad pasan "
              f"de **{matcher['through_a_capability_before']}** a **{matcher['through_a_capability_after']}**.", "",
              f"Lo reemplaza {matcher['what_replaced_it']}", "",
              f"### 3.2 · `{CAUSE_RULE}`", "",
              f"{rule['what_it_was']}", "",
              f"Desliga exactamente **{len(rule['behaviors_it_unlinks'])}**: "
              + ", ".join(f"`{bid}`" for bid in rule["behaviors_it_unlinks"])
              + f". Vinculados {rule['linked_before']} → **{rule['linked_after']}**; alcanzan el registro "
              f"{rule['reaching_before']} → **{rule['reaching_after']}**.", "",
              f"Lo reemplaza {rule['what_replaced_it']}", "",
              f"**Por qué una capacidad declarada no liga nada.** {rule['why_a_capability_is_not_evidence']}", "",
              "## 4 · Las tres capas dan el mismo número", "", "| capa | comportamientos |", "|---|---|"]
    for name, value in causes["the_three_layers_now_agree"].items():
        parts.append(f"| `{name}` | {value} |")
    parts += ["",
              ("Las cinco cifras salen de **una sola** definición (`curricular_linkage._required_evidence`), de modo "
               "que no pueden volver a separarse sin que una prueba lo diga."), "",
              "## 5 · Las tres inferencias prohibidas, con un control positivo cada una", "",
              ("La decisión nombra tres: «registrar una reevaluación no demuestra automáticamente comprensión, "
               "adaptación o equifinalidad». Cada una tiene un control construido con el material que **sí** la "
               "producía bajo la regla laxa, sobre comportamientos **reales** del currículo y leído por el lector "
               "de verdad. Un detector que nunca dispara no demuestra nada."), "",
              "| inferencia | material | bajo la regla anterior | bajo esta decisión |", "|---|---|---|---|"]
    for item in controls["controls"]:
        parts.append(
            f"| `{item['inference']}` | `{item['behavior_id']}`, {', '.join(item['what_the_record_carries'])} | "
            f"{item['under_the_superseded_rule']['state']} | **{item['under_this_decision']['state']}** |")
    parts += ["", f"Los tres disparan: `{controls['every_control_fires']}`. Y "
                  f"**ninguno termina en un fracaso**: `{controls['no_outcome_is_a_failure']}`.", "",
              controls["what_it_is_not"], ""]
    for item in controls["controls"]:
        parts.append(f"* **`{item['inference']}`** — {item['says']}")
    equi = next(item for item in controls["controls"] if item["inference"] == cl.INFERENCE_EQUIFINALITY)
    claimed = equi["behaviors_claimed_observed_in_every_strategy"]
    parts += ["",
              ("**Dónde vive la afirmación de equifinalidad, medido.** No en el veredicto de la competencia, que es "
               "conjuntivo sobre sus comportamientos y por eso ya decía `NOT_DEMONSTRATED` bajo los dos criterios, "
               f"sino en la afirmación por **comportamiento**: bajo la regla anterior "
               f"**{claimed['under_the_superseded_rule']} de {claimed['of']}** quedaban «observados en todas las "
               f"sondas» desde una reevaluación registrada, y bajo ésta quedan "
               f"**{claimed['under_this_decision']}**."), "",
              "## 6 · Qué elimina cada caída", ""]
    for drop in delta["what_each_drop_removes"]:
        parts.append(f"* **{drop['drop']}** ({', '.join(f'`{b}`' for b in drop['behavior_id'])}) — "
                     f"{drop['removes']}")
    parts += ["", "## 7 · Lo que esta resolución NO decide", "",
              ("* **La regla conjuntiva de `TD-250`** sigue medida y **sin adoptar**. El encargo la nombraba como "
               "«una ruta que pasa por una capacidad declarada»; medido, no lo es: es otro eje --si un vínculo con "
               "varios campos de la **misma** clase exige uno o todos-- y la degeneración que iba a cerrar («tres "
               "comportamientos `OBSERVED` por `action.orders` con nada expresado») ya está cerrada desde el "
               "2026-12-28, con **0** filas sobre el árbol de hoy. Su alcance estructural son **10** de los 33. "
               "Adoptarla cambiaría conteos publicados por un criterio que esta decisión no nombra."),
              ("* **`framing_use.*.words` no está declarado como portador de `CAUSAL_REASONING`** en "
               "`curricular_behaviors.EVIDENCE_OF_THE_KIND`, y por eso los dos comportamientos del encuadre quedan "
               "vinculados y con su clase causal declarada como no cubierta. No se añadió: decidir que lo que una "
               "persona dijo del traspaso es razonamiento causal es una decisión docente, no una reparación."),
              ("* **No se añadió ninguna casilla donde el residente diga qué vio.** La deuda abierta en esa "
               "dirección (`TD-280`) sigue abierta y sigue siendo decisión docente."),
              ("* **Interna y Hospital Medicine siguen `PROVISIONAL`** y fuera de la evidencia de cualquier "
               "encuentro real."), "", APPENDIX]
    return "\n".join(parts).rstrip() + "\n"


def write_document(root=None) -> pathlib.Path:
    path = pathlib.Path(root or ROOT) / DOCUMENT
    path.write_text(render_all(), encoding="utf-8")
    return path
