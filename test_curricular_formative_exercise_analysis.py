"""La lectura formativa de Medicina de Urgencia **en ejercicio**, sobre encuentros reales, y las dos prohibiciones
que la gobiernan. Capa de medición: sólo lee.

EL MANDATO, LITERAL (2026-12-31, apartado 27)
----------------------------------------------
«**Apruebo el marco de Medicina de Urgencia como marco de lectura formativa experimental. Esto no equivale a
aprobarlo como instrumento de evaluación sumativa.**» Y, con todas las letras: «**No conviertas una oportunidad
educativa en un guion que dicte la respuesta correcta.**» Del apartado 28, las dos que alcanzan a esta capa: «**No
atribuyas información del modelo al residente**» y «**Protege la reflexión original antes de mostrar la comparación
experta**».

LO QUE ESTA CAPA ENCONTRÓ YA HECHO, Y NO REHACE
------------------------------------------------
La concesión **ya existe en el árbol**: `curricular_chain.formative_grant` la firmó el 2026-12-29 (`FD-CURR10-01`)
con su digesto de procedencia, su `when_it_is_shown` apuntando a una regla comprobable y la segunda decisión
expresamente no concedida. El mandato del 2026-12-31 **reafirma el mismo nivel** y le añade la palabra
«experimental», que no es un cuarto nivel: `reaffirmation()` lo mide contra los tres que el registro declara.
Tampoco se rehacen `clinical_trace`, `curricular_view`, `curricular_behaviors`, `curricular_program`,
`curricular_registry`, `curricular_sources`, el detector de guiones de `curricular_chain.contextual_opportunities`
ni la cadena de siete eslabones de `test_competency_e2e_chain`: **se leen y se usan**.

LO QUE FALTABA, Y ES LO QUE ESTA CAPA MIDE
-------------------------------------------
Nada en el árbol **ejercía** la concesión. `formative_grant.granted_program()` lo importaba **sólo su propia
prueba**, y `test_competency_e2e_chain.formative_feedback(..., offer=True)` fallaba cerrado en todas partes porque
el programa que la cadena usa es `curricular_registry.emergency_medicine()`, que sigue sin aprobación. De modo que
la pregunta «¿qué devuelve el marco de Urgencia leído formativamente sobre un encuentro real?» no tenía respuesta
medida. Aquí se contesta: §1 construye la lectura **ofrecida** —`offer=True`, que por primera vez no levanta— sobre
los dos encuentros que el motor real juega, con la compuerta del momento educativo delante.

Y faltaba la prohibición del guion sobre las dos cosas que el apartado 27 autoriza: la **lectura** que un residente
vería (§3) y el **caso sintético** (§4). El detector de las cuatro señales existía y sólo miraba las siete
oportunidades contextuales declaradas; aquí se aplica a la salida y al candidato, con control positivo en cada uno.

LO QUE ESTA CAPA NO HACE
-------------------------
No aprueba nada: la concesión que lee es la que el árbol ya tiene, y `may_assess_competence` sigue en `False` por
las dos rutas (§2). No concede ninguna etapa de la escalera. No promueve Medicina Interna ni Hospital Medicine:
§5 mide **qué costaría** promoverlas y nada más. No declara ninguna oportunidad en el banco, no registra el caso
sintético en ningún banco, no cablea ninguna pantalla, no persiste nada, no toca la red, no usa IA y no puntúa:
`score_problems` recorre la salida entera y pide cero.

EL PREFIJO `test_` ES LA BARRERA, no un comentario: este módulo lee producción y nunca al revés, y que la
aplicación no lo alcance lo fija `test_the_application_reaches_no_analysis_harness.py`.
"""
from __future__ import annotations

from typing import Any, Mapping, Sequence

import clinical_trace as ct
import curricular_behaviors as cb
import curricular_program as cp
import curricular_registry as cr
from curricular_chain import contextual_opportunities as co
from curricular_chain import formative_grant as fg
from curricular_chain import moment as mo

VERSION = "FE-1"
NOT_APPROVED = cb.PROPOSED

#: Un marcador de ESTA medición, no una fecha de verificación de nadie. Tiene la forma que la puerta exige y no
#: nombra ningún día: sirve para medir qué cambiaría si una persona llenara el campo, y nada más. La misma
#: convención que `test_curriculum_specialty_separation_analysis` ya usa para su propio marcador.
STAND_IN_DATE = "0000-00-00"

#: Las claves cuyo valor numérico es un **conteo declarado** de esta capa, y por tanto no un puntaje. Cualquier otro
#: número en la salida es un problema, y `score_problems` lo nombra.
_COUNT_KEYS = frozenset({
    "turns", "behaviors", "evidence", "context_evidence", "entries", "orders", "steps", "answers",
    "observed", "not_observed_despite_an_opportunity", "not_assessable_in_this_encounter",
    "insufficient_information", "bound", "gaps", "minimum_turns_the_encounter_must_allow",
    "behaviors_bound", "declarations", "steps_a_machine_can_do", "steps_a_person_must_do",
    "steps_a_faculty_decision_must_do", "traps", "competencies", "levels", "n", "strategies",
    "distinct_order_sequences", "distinct_state_readings", "script_signals", "signals",
    "resident_expressed", "observed_by_the_encounter", "model_derived", "authored", "unknown",
    "granted_over_digest_length", "count", "own_sentences_checked", "model_derived_rows",
    "candidate_documents", "pieces_declared_by_the_repository", "fields",
})


# == 1 · la concesión en ejercicio, sobre encuentros reales ========================================================
#: Los dos encuentros que el motor real juega en la cadena de siete eslabones. No se escribe ninguno: se nombran.
EXERCISED_SETS = ("E2E-R1-04-PULMONARY-EDEMA", "E2E-R2-01-GI-BLEED")


def _chain_module():
    import test_competency_e2e_chain as e2e
    return e2e


def offered_reading(set_id: str = "E2E-R2-01-GI-BLEED", *, seed: int | None = None) -> dict:
    """La lectura formativa **ofrecida** de un encuentro real: la concesión, el momento y la retroalimentación.

    Es el ejercicio que faltaba. `offer=True` es lo que distingue construir una lectura de ofrecérsela a alguien, y
    hasta esta medición **nunca** se había ejecutado en ninguna parte del árbol: el programa de la cadena no lleva
    la aprobación, así que la llamada levantaba.

    Devuelve evidencia y conteos. Ni un juicio, ni un nivel, ni un puntaje, ni un orden entre comportamientos.
    """
    e2e = _chain_module()
    chain_set = next((item for item in e2e.SETS if item.id == set_id), None)
    if chain_set is None:
        raise ValueError(f"{set_id!r} no es uno de los encuentros reales de la cadena: "
                         f"{[item.id for item in e2e.SETS]}")
    programme = fg.granted_program()
    built = e2e.chain(chain_set, programme=programme, **({"seed": seed} if seed is not None else {}))
    record = built["feedback"]  # construida por la cadena, SIN ofrecer
    verdict = mo.may_show_now(
        e2e.opportunity_both_ways(chain_set, programme=programme)["the_record_used_downstream"],
        approved=cr.may_be_read_formatively(programme))
    offered = e2e.formative_feedback(built["reading"], built["trace"], programme=programme, offer=True)
    states = dict(built["reading"]["states"])
    return {
        "schema": "curricular_formative_exercise_v1", "set_id": set_id,
        "competency": built["competency"], "case_id": built["case_id"],
        # la compuerta, en dos mitades que no se suplen
        "the_gate": {"approval": cr.approval_of(programme), "grant_id": fg.GRANT_ID,
                     "may_be_read_formatively": cr.may_be_read_formatively(programme),
                     "moment": verdict["moment"], "may_show_now": verdict["may_show"],
                     "refusals": list(verdict["refusals"]),
                     "order": list(verdict["order"])},
        # lo que la lectura devuelve, por comportamiento. El estado es el de la capa curricular; nada se recalcula.
        "states": {"observed": states[cb.OBSERVED],
                   "not_observed_despite_an_opportunity": states[cb.NOT_OBSERVED_WITH_OPPORTUNITY],
                   "not_assessable_in_this_encounter": states[cb.NOT_ASSESSABLE],
                   "insufficient_information": states[cb.INSUFFICIENT]},
        "behaviors": [{"behavior_id": entry["behavior_id"], "state": entry["state"],
                       "evidence": len(entry["evidence"]),
                       "context_evidence": len(entry["what_the_encounter_showed"]),
                       "gap": entry["gap"], "opportunity": entry["opportunity"]}
                      for entry in offered["entries"]],
        "entries": len(offered["entries"]),
        # construirla y ofrecerla son dos cosas: ésta es la primera vez que la segunda ocurre
        "offered_to_anyone": offered["offered_to_anyone"],
        "was_only_built_before": record["offered_to_anyone"],
        # la reflexión posterior es una FUENTE distinta y nunca se mezcla con la conducta
        "reflection_source": (offered.get("reflection") or {}).get("source"),
        "reflection_present": bool((offered.get("reflection") or {}).get("present")),
        # las guardas propias del módulo que la construye, ejecutadas sobre la salida ofrecida
        "judgment_problems": e2e.judgment_problems(offered),
        "total_problems": e2e.total_problems(offered),
        "the_simulator_decided": list(offered["the_simulator_decided"]),
        "what_this_is_not": ("Una evaluación. Es evidencia con su procedencia, y una ausencia no es una falta: "
                             "cada estado dice en las palabras del repositorio qué significa."),
        "approval": NOT_APPROVED,
    }


def refused_without_the_grant(set_id: str = EXERCISED_SETS[1]) -> dict:
    """El control de §1: **sin** la concesión, ofrecer la misma lectura falla cerrado, y la razón la da el registro.

    Si la llamada no levantara sobre el programa sin aprobar, que levante sobre el aprobado no diría nada.
    """
    e2e = _chain_module()
    chain_set = next(item for item in e2e.SETS if item.id == set_id)
    plain = cr.emergency_medicine()
    built = e2e.chain(chain_set, programme=plain)
    refusal = None
    try:
        e2e.formative_feedback(built["reading"], built["trace"], programme=plain, offer=True)
    except e2e.ChainError as error:
        refusal = str(error)
    return {"set_id": set_id, "approval_without_the_grant": cr.approval_of(plain),
            "may_be_read_formatively": cr.may_be_read_formatively(plain),
            "offering_raises": refusal is not None, "refusal": refusal,
            # y la lectura se CONSTRUYE igual: lo que la aprobación gobierna es ofrecerla, no construirla
            "the_reading_is_still_built": bool(built["reading"]["behaviors"]),
            "built_but_not_offered": built["feedback"]["offered_to_anyone"]}


def refused_at_the_wrong_moment(set_id: str = EXERCISED_SETS[1]) -> dict:
    """El otro control de §1: con la concesión dada, el **momento** niega por su cuenta, y cada mitad por su razón.

    Se usa el MISMO intento real de la cadena, con los dos campos que `clinical_trace_store._finalized` lee puestos
    y quitados; no se escribe un intento de juguete.
    """
    e2e = _chain_module()
    chain_set = next(item for item in e2e.SETS if item.id == set_id)
    programme = fg.granted_program()
    record = e2e.opportunity_both_ways(chain_set, programme=programme)["the_record_used_downstream"]
    session = dict(dict(record["payload"])["session"])
    during = {**record, "status": "active", "payload": {**dict(record["payload"]), "session": dict(session)}}
    pending = {**record, "payload": {**dict(record["payload"]),
                                     "session": {key: value for key, value in session.items()
                                                 if key != mo.REVIEW_FIELD}}}
    approved = cr.may_be_read_formatively(programme)
    return {
        "set_id": set_id, "approved": approved,
        "during_the_encounter": {"moment": mo.moment_of(during),
                                 "may_show": mo.may_show_now(during, approved=approved)["may_show"],
                                 "refusals": list(mo.may_show_now(during, approved=approved)["refusals"])},
        "closed_reflection_pending": {"moment": mo.moment_of(pending),
                                      "may_show": mo.may_show_now(pending, approved=approved)["may_show"],
                                      "refusals": list(mo.may_show_now(pending, approved=approved)["refusals"])},
        "after_the_reflection": {"moment": mo.moment_of(record),
                                 "may_show": mo.may_show_now(record, approved=approved)["may_show"],
                                 "refusals": list(mo.may_show_now(record, approved=approved)["refusals"])},
        "each_half_has_its_own_refusal": (
            mo.may_show_now(during, approved=approved)["refusals"]
            != mo.may_show_now(pending, approved=approved)["refusals"]),
    }


# == 2 · la concesión no se desborda ===============================================================================
#: Los tres niveles del registro, para medir contra ellos que «experimental» no es un cuarto.
def reaffirmation() -> dict:
    """Qué concede el mandato del 2026-12-31, medido contra lo que el árbol ya tenía concedido.

    El árbol firmó esta aprobación el 2026-12-29 (`FD-CURR10-01`). El mandato de hoy **reafirma el mismo nivel** y
    lo llama «experimental». Esta función mide que esa palabra no añade un nivel: los niveles del registro son tres
    y `experimental` no es ninguno, así que la aprobación de hoy es **exactamente** la que ya estaba, y no hay nada
    que conceder.
    """
    programme = fg.granted_program()
    return {
        "the_grant_in_the_tree": {"grant_id": fg.GRANT_ID, "decision_id": fg.DECISION["decision_id"],
                                  "decided_on": fg.DECISION["decided_on"], "grants": fg.GRANTS,
                                  "does_not_grant": list(fg.DOES_NOT_GRANT)},
        "the_level_today": cr.approval_of(programme),
        "the_mandate_concedes": cr.APPROVED_FOR_FORMATIVE_READING,
        "they_are_the_same_level": cr.approval_of(programme) == cr.APPROVED_FOR_FORMATIVE_READING,
        "approval_levels": list(cr.APPROVAL_LEVELS),
        "experimental_is_not_a_level": "experimental" not in {str(level).lower() for level in cr.APPROVAL_LEVELS},
        "so_nothing_new_is_granted": True,
        "what_would_have_to_change_for_the_other_level": list(
            cr.APPROVAL_DECISION_EVIDENCE[cr.APPROVED_AS_ASSESSMENT_INSTRUMENT]),
    }


def does_not_overflow() -> dict:
    """Con la lectura concedida, «¿puede evaluar competencia?» sigue dando **no** por las dos rutas.

    Las dos rutas son las que `TD-251` y `FD-CURR4-05` dejaron reconciliadas: `curricular_registry.approval_of` y la
    escalera de seis etapas. Ninguna se reimplementa; las dos se llaman, con la escalera construida por
    `ladder_for`, que es como esa capa la construye.
    """
    import test_curriculum_stage_ladder_analysis as sl
    programme = fg.granted_program()
    ladder = sl.ladder_for(cr.emergency_medicine())
    granted = sl.ladder_for(programme)
    return {
        "route_registry": {"approval": cr.approval_of(programme),
                           "may_be_read_formatively": cr.may_be_read_formatively(programme),
                           "may_assess_competence": cr.may_assess_competence(programme),
                           "may_be_used_with_residents": cr.may_be_used_with_residents(programme)},
        "route_ladder": {"stages": {stage: ladder.state(stage) for stage in sl.STAGES},
                         "granted": list(ladder.granted()),
                         "sixth_stage": ladder.state(sl.ASSESSMENT_INSTRUMENT),
                         "may_read_formatively": sl.may_read_formatively(ladder),
                         "may_assess_competence": sl.may_assess_competence(ladder)},
        # la escalera construida SOBRE el programa concedido tampoco cambia: la concesión no es una etapa
        "the_ladder_of_the_granted_programme": {"granted": list(granted.granted()),
                                                "sixth_stage": granted.state(sl.ASSESSMENT_INSTRUMENT)},
        "both_routes_say_no": (cr.may_assess_competence(programme) is False
                               and sl.may_assess_competence(ladder) is False
                               and sl.may_assess_competence(granted) is False),
        "the_sixth_stage_stays_closed": (ladder.state(sl.ASSESSMENT_INSTRUMENT) == sl.NOT_GRANTED
                                         and granted.state(sl.ASSESSMENT_INSTRUMENT) == sl.NOT_GRANTED),
        # y la concesión alcanza a UN programa: copiarla a otro no concede nada ahí
        "reaches_one_programme_only": {
            key: cr.approval_of({**program, "approval_decision": dict(fg.DECISION)})
            for key, program in cr.programs().items() if key != cr.EMERGENCY_MEDICINE},
        # las dos rutas siguen difiriendo donde `TD-361` dice que difieren, y eso NO se resuelve aquí
        "the_two_routes_still_differ_in": ("el escalón: `approval_of` da el nivel más alto con una sola decisión y "
                                           "la escalera no abre una etapa sin las anteriores. Medido en "
                                           "`test_approval_routes_equivalence.py`; aquí sólo se comprueba que "
                                           "ninguna de las dos concede la evaluación de competencia."),
    }


def where_the_decision_lives() -> dict:
    """`TD-361` hoy: ¿la concesión firmada la cierra, o la deja igual? Se mide, no se opina.

    `TD-361` dice que una decisión de aprobación sigue siendo un **diccionario que el llamador trae**, sin almacén
    ni firma que diga que la decisión existió fuera del proceso. La concesión del 2026-12-29 añadió **firma y
    procedencia versionadas**; lo que no añadió es persistencia. Las dos cosas se miden por separado.
    """
    import pathlib
    root = pathlib.Path(__file__).resolve().parent
    stores = sorted(path.name for path in root.glob("*decision*store*.py"))
    signature = fg.signature()
    return {
        "td": "TD-361",
        "the_decision_is_a_dict_the_caller_brings": isinstance(fg.DECISION, dict),
        "there_is_a_signature_now": {"grant_id": signature["grant_id"], "version": signature["version"],
                                     "granted_over_digest_length": len(signature["granted_over_digest"]),
                                     "no_successor_is_needed_today":
                                         fg.successor_needed()["needed"] is False},
        "there_is_still_no_store": {"modules_that_persist_a_faculty_decision": stores,
                                    "count": len(stores)},
        "so_td_361_is": "NARROWED_NOT_CLOSED",
        "what_the_signature_does_close": ("que la aprobación siga viva sobre un marco distinto del que se aprobó: "
                                          "`granted_program()` falla cerrado si el digesto de la procedencia se "
                                          "mueve, y eso es comprobable sin almacén."),
        "what_it_does_not_close": ("que la decisión existiera fuera de este proceso. Sigue construyéndose en "
                                   "memoria, y dónde viven las decisiones docentes -- con qué firma y con qué "
                                   "política institucional -- es decisión de arquitectura y gobernanza, con la "
                                   "política de retención, que sigue pendiente por indicación expresa."),
    }


# == 3 · la lectura ofrecida no es un guion ========================================================================
#: Las cuatro señales y sus nombres se **leen** del detector que ya existe; aquí no se declara ninguna señal nueva.
SCRIPT_SIGNALS = co.SCRIPT_KEYS
SCRIPT_PHRASES = co.SCRIPT_PHRASES


def _walk(value: Any, path: str = ""):
    if isinstance(value, Mapping):
        for key, item in value.items():
            yield from _walk(item, f"{path}.{key}" if path else str(key))
    elif isinstance(value, (list, tuple)):
        for index, item in enumerate(value):
            yield from _walk(item, f"{path}[{index}]")
    else:
        yield path, value


def _keys_of(value: Any) -> list:
    found = []
    for path, _ in _walk(value):
        for part in path.replace("[", ".").split("."):
            name = part.split("]")[0]
            if name and not name.isdigit():
                found.append(name)
    return found


def script_problems_of(structure: Mapping, *, own_sentences: Sequence[str] = ()) -> list:
    """Cada señal de que algo se ha vuelto un guion, con las **mismas cuatro** señales del detector publicado.

    Dos diferencias de alcance, declaradas porque importan:

    * las **claves** se buscan en toda la estructura, porque una clave es estructural y no es de nadie;
    * las **frases** se buscan sólo en las frases PROPIAS que se pasen. Lo citado queda fuera a propósito: las
      palabras del residente son suyas y las del currículo son del currículo, y un detector que las vigilara
      estaría vigilando a la persona equivocada. Es la misma separación que `own_sentences` ya hace.
    """
    found = []
    for name in _keys_of(structure):
        if name in co._SCORE_KEYS:
            found.append({"problem": co.A_SCORE, "key": name})
        elif name in co._SEQUENCE_KEYS:
            found.append({"problem": co.A_SEQUENCE, "key": name})
        elif name in SCRIPT_SIGNALS:
            found.append({"problem": co.A_SCRIPT, "key": name})
    for text in own_sentences:
        lowered = str(text).lower()
        for phrase in SCRIPT_PHRASES:
            if phrase in lowered:
                found.append({"problem": co.A_CORRECT_ANSWER, "phrase": phrase})
    return found


def the_offered_reading_is_not_a_script(set_id: str = EXERCISED_SETS[1]) -> dict:
    """Las cuatro señales sobre la lectura que un residente vería, y lo que esa lectura sí dice en su lugar."""
    e2e = _chain_module()
    chain_set = next(item for item in e2e.SETS if item.id == set_id)
    programme = fg.granted_program()
    built = e2e.chain(chain_set, programme=programme)
    offered = e2e.formative_feedback(built["reading"], built["trace"], programme=programme, offer=True)
    signals = script_problems_of(offered, own_sentences=e2e.own_sentences(offered))
    return {
        "set_id": set_id, "script_signals": len(signals), "signals": signals,
        "own_sentences_checked": len(e2e.own_sentences(offered)),
        # lo que la lectura dice EN LUGAR de una acción esperada: campos del registro, y el significado del estado
        "what_each_entry_carries_instead": sorted({key for entry in offered["entries"] for key in dict(entry)}),
        "no_entry_names_an_expected_action": not any(
            key in dict(entry) for entry in offered["entries"] for key in SCRIPT_SIGNALS),
        "every_state_carries_its_meaning": all(
            str(dict(entry)["state"]) in cb.STATE_MEANING for entry in offered["entries"]),
        "judgment_problems": e2e.judgment_problems(offered),
    }


def scripted_reading_control(set_id: str = EXERCISED_SETS[1]) -> dict:
    """El control positivo de §3: una lectura a la que se le añade lo que la prohibición nombra **sí** dispara.

    Se añade una clave de acción esperada, una de orden, una de puntaje y una frase de respuesta correcta, y se
    exige que el detector encuentre las cuatro. Un detector que no disparase aquí no probaría nada allá.
    """
    e2e = _chain_module()
    chain_set = next(item for item in e2e.SETS if item.id == set_id)
    programme = fg.granted_program()
    built = e2e.chain(chain_set, programme=programme)
    offered = e2e.formative_feedback(built["reading"], built["trace"], programme=programme, offer=True)
    scripted = dict(offered)
    scripted["entries"] = [{**dict(entry), "expected_action": "transfundir una unidad de glóbulos rojos",
                            "expected_orders": ("transfuse 1 unit",), "score": 2}
                           for entry in offered["entries"]]
    sentences = list(e2e.own_sentences(offered)) + ["La respuesta correcta era transfundir primero."]
    signals = script_problems_of(scripted, own_sentences=sentences)
    kinds = sorted({str(item["problem"]) for item in signals})
    return {"set_id": set_id, "script_signals": len(signals), "kinds": kinds,
            "all_four_fire": kinds == sorted({co.A_SCRIPT, co.A_SEQUENCE, co.A_SCORE, co.A_CORRECT_ANSWER}),
            "the_real_one_fires_none": the_offered_reading_is_not_a_script(set_id)["script_signals"] == 0}


def plurality_of_the_offered_reading(challenge_id: str = "R2-01") -> dict:
    """La otra mitad de la prohibición: cuatro manejos razonables distintos, la **misma** lectura, y nada dictado.

    No se vuelve a medir la equifinalidad: `test_curricular_strategy_space_analysis` ya la midió sobre los cuatro
    manejos que las personas docentes propusieron como razonables para la misma llegada. Lo que se mide aquí es lo
    que faltaba: que la **retroalimentación ofrecida** de cada uno de los cuatro no nombre ninguna acción esperada,
    de modo que llegar por otro camino no se lea como llegar mal.
    """
    import test_curricular_strategy_space_analysis as ss
    e2e = _chain_module()
    # La equifinalidad NO se vuelve a medir: se lee de donde ya está medida, con su propio veredicto y sus propias
    # clases de orden. Lo que se añade es la lectura OFRECIDA de cada manejo.
    measured = ss.equifinality(challenge_id)
    rows = []
    for strategy_id in ss.defensible():
        reading = ss.reading(challenge_id, strategy_id)
        trace = ss.trace_of(strategy_id)
        offered = e2e.formative_feedback(reading, trace, programme=fg.granted_program(), offer=True)
        signals = script_problems_of(offered, own_sentences=e2e.own_sentences(offered))
        states = dict(reading["states"])
        rows.append({"strategy": strategy_id,
                     "states": {"observed": states[cb.OBSERVED],
                                "not_observed_despite_an_opportunity": states[cb.NOT_OBSERVED_WITH_OPPORTUNITY],
                                "not_assessable_in_this_encounter": states[cb.NOT_ASSESSABLE],
                                "insufficient_information": states[cb.INSUFFICIENT]},
                     "order_sequence": list(dict(measured["order_classes"])[strategy_id]["sequence"]),
                     "script_signals": len(signals),
                     "offered_to_anyone": offered["offered_to_anyone"]})
    readings = {tuple(sorted(row["states"].items())) for row in rows}
    return {
        "challenge_id": challenge_id, "strategies": len(rows), "rows": rows,
        "verdict_already_measured": measured["verdict"],
        "distinct_order_sequences": measured["the_managements_differ"]["distinct_order_sequences"],
        "distinct_state_readings": len(readings),
        "every_offered_reading_is_free_of_script_signals": all(row["script_signals"] == 0 for row in rows),
        "says": ("cuatro caminos distintos, la misma lectura, y ninguna de las cuatro lecturas nombra una acción "
                 "esperada: la oportunidad no se volvió un guion."),
        "what_this_does_not_say": ("que los cuatro manejos sean clínicamente equivalentes. Dice que la lectura no "
                                   "los ordena ni elige entre ellos, que es lo que la prohibición pide."),
    }


# == 4 · el caso sintético no es un guion ==========================================================================
def the_synthetic_case_is_not_a_script() -> dict:
    """La misma prohibición sobre lo **otro** que el apartado 27 autoriza: el caso sintético y sus oportunidades.

    El generador **propone** una declaración de oportunidad derivada de la competencia y la deja en propuesta
    (`PROPOSED_NOT_DECLARED`). Aquí se mide que esa propuesta no dicta la respuesta: ninguna de las cuatro señales,
    y su campo `expected_evidence` —que no es ninguna de ellas— nombra **campos del registro**, nunca acciones.
    """
    import synthetic_case_generator as sg
    candidate = sg.generated_candidate(program=fg.granted_program(), run=False)
    opportunities = candidate["opportunities"]
    proposal = dict(opportunities["proposed_declaration"])
    own = [str(value) for key, value in proposal.items() if isinstance(value, str)]
    signals = script_problems_of(opportunities, own_sentences=own)
    expected = [str(item) for item in (proposal.get("expected_evidence") or ())]
    fields = {path for paths in cb.EVIDENCE_OF_THE_KIND.values() for path in paths}
    named = [{"entry": item,
              "fields": [part.strip() for part in item.split(":", 1)[-1].split(",") if part.strip()]}
             for item in expected]
    return {
        "candidate": candidate["configuration"]["identifier"],
        "state": candidate["state"], "usable_with_residents": candidate["usable_with_residents"],
        "opportunity_state": opportunities["state"],
        "script_signals": len(signals), "signals": signals,
        "the_declaration_is_only_proposed": str(opportunities["state"]).startswith("PROPOSED"),
        "proposed_keys": sorted(proposal),
        # `expected_evidence` no está entre las cuatro señales, y lo que nombra se comprueba en vez de suponerse
        "expected_evidence_is_not_a_script_key": "expected_evidence" not in SCRIPT_SIGNALS,
        "expected_evidence_names_record_fields_only": all(
            field in fields for row in named for field in row["fields"]),
        "expected_evidence": named,
        "behaviors_bound": opportunities["behaviors_bound"],
        "minimum_turns_the_encounter_must_allow": opportunities["minimum_turns_the_encounter_must_allow"],
        "registered_nowhere": candidate["registration"],
    }


def scripted_candidate_control() -> dict:
    """El control positivo de §4, sobre el mismo material: añadidas las claves, el detector las encuentra."""
    import synthetic_case_generator as sg
    candidate = sg.generated_candidate(program=fg.granted_program(), run=False)
    opportunities = dict(candidate["opportunities"])
    opportunities["proposed_declaration"] = {
        **dict(opportunities["proposed_declaration"]),
        "expected_action": "iniciar antibióticos en la primera hora",
        "required_sequence": ("cultivos", "antibióticos"),
        "passing_mark": 3,
        "rationale": "La respuesta correcta es iniciar antibióticos antes de los cultivos.",
    }
    proposal = dict(opportunities["proposed_declaration"])
    own = [str(value) for key, value in proposal.items() if isinstance(value, str)]
    signals = script_problems_of(opportunities, own_sentences=own)
    kinds = sorted({str(item["problem"]) for item in signals})
    return {"script_signals": len(signals), "kinds": kinds,
            "all_four_fire": kinds == sorted({co.A_SCRIPT, co.A_SEQUENCE, co.A_SCORE, co.A_CORRECT_ANSWER}),
            "the_real_one_fires_none": the_synthetic_case_is_not_a_script()["script_signals"] == 0}


# == 5 · las dos prohibiciones del apartado 28 =====================================================================
def nothing_of_the_model_is_attributed_to_the_resident(set_id: str = EXERCISED_SETS[1]) -> dict:
    """«No atribuyas información del modelo al residente», medido sobre la lectura **ofrecida**.

    Cada fila de evidencia del registro viaja con su procedencia. Lo que se mide es (a) que ninguna procedencia de
    la lectura ofrecida sea `MODEL_DERIVED`, (b) que la evidencia de conducta lleve las palabras del residente
    (`own_words`) cuando su procedencia dice que las expresó, y (c) que lo que el encuentro le puso delante viaje
    **aparte**, bajo su propia clave, y nunca como su conducta.
    """
    e2e = _chain_module()
    chain_set = next(item for item in e2e.SETS if item.id == set_id)
    programme = fg.granted_program()
    built = e2e.chain(chain_set, programme=programme)
    offered = e2e.formative_feedback(built["reading"], built["trace"], programme=programme, offer=True)
    tally: dict = {}
    mismatched = []
    for entry in offered["entries"]:
        for key in ("evidence", "what_the_encounter_showed"):
            for row in dict(entry)[key]:
                provenance = str(dict(row).get("provenance"))
                tally[(key, provenance)] = tally.get((key, provenance), 0) + 1
                if key == "evidence" and provenance == ct.RESIDENT_EXPRESSED \
                        and dict(row).get("own_words") is not True:
                    mismatched.append({"behavior_id": entry["behavior_id"], "path": dict(row).get("path")})
    return {
        "set_id": set_id,
        "provenances": sorted({provenance for _, provenance in tally}),
        "by_key": [{"key": key, "provenance": provenance, "n": count}
                   for (key, provenance), count in sorted(tally.items())],
        "model_derived_rows": sum(count for (_, provenance), count in tally.items()
                                  if provenance == ct.MODEL_DERIVED),
        "resident_expressed_rows_without_own_words": mismatched,
        "the_context_travels_under_its_own_key": all(
            "what_the_encounter_showed" in dict(entry) and dict(entry).get("context_is_not_the_behavior")
            for entry in offered["entries"]),
        # y el registro del que se lee no admite afirmaciones del modelo: su propia guarda, ejecutada aquí
        "the_record_claims_nothing_of_a_model": ct.claim_problems(built["trace"]),
        "profile_the_reading_was_built_with": built["trace"]["encounter"]["profile"]["value"],
        "forbidden_claims": list(ct.FORBIDDEN_MODEL_CLAIMS),
    }


def the_reflection_is_protected_before_the_comparison() -> dict:
    """«Protege la reflexión original antes de mostrar la comparación experta», en sus dos condiciones.

    Es una condición de **momento** y una de **orden**, y ninguna suple a la otra: el momento niega la lectura
    mientras la reflexión esté pendiente, y el orden pone la lectura curricular después de la comparación. Las dos
    las decide `curricular_chain.moment`, que se llama; aquí no se reimplementa ninguna.
    """
    order = list(mo.reading_order())
    inverted = [mo.THE_RECORD, mo.THE_CURRICULAR_READING, mo.THE_COMPARISON]
    return {
        "the_moment": {"moments": list(mo.MOMENTS),
                       "pending_reflection_refuses_with": mo.WOULD_CONTAMINATE_THE_REFLECTION,
                       "during_the_encounter_refuses_with": mo.WOULD_CONTAMINATE_THE_REASONING,
                       "the_two_refusals_are_different":
                           mo.WOULD_CONTAMINATE_THE_REFLECTION != mo.WOULD_CONTAMINATE_THE_REASONING},
        "the_order": {"order": order, "problems": mo.order_problems(order),
                      "the_curricular_reading_comes_last": order[-1] == mo.THE_CURRICULAR_READING,
                      "an_inverted_order_is_detected": bool(mo.order_problems(inverted))},
        # y la reflexión es una FUENTE distinta de la conducta: lo dice la lectura, y se comprueba leyéndola
        "the_reflection_is_a_separate_source": (
            offered_reading(EXERCISED_SETS[1])["reflection_source"] == "REFLECTION_AFTER_THE_ENCOUNTER"),
    }


# == 6 · qué costaría promover Medicina Interna y Hospital Medicine =================================================
def promotion_cost() -> dict:
    """Las **dos** declaraciones provisionales, y qué costaría promover cada una si alguien verificara su documento.

    No se promueve ninguna, no se descarga nada y no se toca la red: el mandato prohíbe declarar verificada una
    fuente que no se haya obtenido, y esta sesión no tiene red. Lo que se mide, **por declaración**:

    * qué puede hacer hoy (nada con evidencia real: la capa de lectura la rechaza, y se comprueba llamándola);
    * qué campos del documento le **faltan** para que `declare_document(VERIFIED)` la acepte, y **quién** puede
      suministrar cada uno, según la clasificación que `curricular_source_verification` ya publica;
    * qué pasaría si los tuviera: se construye la declaración que **resultaría**, en memoria, y se mide lo que
      cambia. No se registra: es lo mismo que `attest` hace, y por la misma razón.
    """
    import curricular_intake as ci
    import curricular_source_verification as sv
    import curricular_sources as cs
    import test_curriculum_specialty_separation_analysis as sep
    who_of_field: dict = {}
    for step in sv.VERIFICATION_STEPS:
        for name in dict(step).get("supplies") or ():
            who_of_field.setdefault(str(name), str(dict(step)["who"]))
    rows = []
    for key, program in cr.programs().items():
        if key == cr.EMERGENCY_MEDICINE:
            continue
        document = dict(program["document"])
        specialty = str(document.get("specialty") or "")
        protocol = sep.verification_protocol(specialty)
        # lo que hoy puede hacer: se LLAMA a la capa de lectura, no se supone
        refusal = None
        try:
            cr.framework_for(program, level=1)
        except cp.ProgramError as refused:
            refusal = str(refused)
        # la declaración que RESULTARÍA, construida en memoria y nunca registrada. Dos ramas, porque la diferencia
        # entre ellas ES el costo: tal como está declarada hoy, y con los cuatro campos que sólo una persona puede
        # llenar ya llenos.
        would: dict = {name: str(document.get(name) or "").strip() for name in cp.DOCUMENT_FIELDS}
        missing = sorted(name for name, value in would.items() if not value)
        as_declared_error = None
        try:
            cp.declare_document(document_state=cp.VERIFIED, **would)
        except cp.ProgramError as error:
            as_declared_error = str(error)
        # Qué campos dicen, con las palabras del propio repositorio, «todavía no». El detector es el de
        # `curricular_intake`, que ya publica esa lista; aquí no se escribe ninguna palabra nueva.
        denied = sorted(name for name, value in would.items() if ci._is_a_placeholder(value))
        supplied, supplied_error = None, None
        try:
            filled = dict(would)
            filled["verified_on"] = STAND_IN_DATE
            filled["verified_by"] = "(marcador de esta medición: la persona que abriera el documento)"
            supplied = cp.declare_document(document_state=cp.VERIFIED, **filled)
        except cp.ProgramError as error:
            supplied_error = str(error)
        rows.append({
            "program_id": program.get("program_id"),
            "specialty": specialty,
            "organization": document.get("organization"),
            "document": document.get("document"),
            "document_state": program.get("document_state"),
            "is_provisional": program.get("document_state") == cp.PROVISIONAL,
            "today": {"may_read_evidence": cr.may_read_evidence(program),
                      "may_be_read_formatively": cr.may_be_read_formatively(program),
                      "reading_a_real_encounter_raises": refusal is not None,
                      "refusal": refusal},
            "fields_missing_for_a_verification": [{"field": name, "who_can_supply_it": who_of_field.get(name)}
                                                  for name in missing],
            "steps_a_machine_can_do": sum(1 for step in sv.VERIFICATION_STEPS
                                          if dict(step)["who"] == sv.BY_A_MACHINE),
            "steps_a_person_must_do": sum(1 for step in sv.VERIFICATION_STEPS
                                          if dict(step)["who"] == sv.BY_A_PERSON_WITH_THE_DOCUMENT),
            "steps_a_faculty_decision_must_do": sum(1 for step in sv.VERIFICATION_STEPS
                                                    if dict(step)["who"] == sv.BY_A_FACULTY_DECISION),
            "candidate_documents": len(protocol["candidates"]),
            "fields_a_machine_could_supply": list(protocol["fields_a_machine_could_supply"]),
            "candidates_verified_here": list(protocol["candidates_verified_here"]),
            # lo que resultaría, medido y NO registrado
            "as_declared_today_a_verified_claim_is_refused": as_declared_error is not None,
            "the_refusal": as_declared_error,
            "fields_that_deny_their_own_verification": denied,
            "with_the_person_fields_supplied": None if supplied is None else {
                "document_state": supplied["document_state"],
                "may_read_evidence": supplied["may_read_evidence"],
                "and_still_not_approved": cs.NOT_APPROVED == supplied["approval"],
                "stand_in_date": STAND_IN_DATE,
                "registered": False},
            "could_not_even_be_built": supplied_error,
        })
    return {
        "declarations": len(rows), "rows": rows,
        "none_was_promoted": all(row["document_state"] == cp.PROVISIONAL for row in rows),
        "none_reads_a_real_encounter": all(row["today"]["may_read_evidence"] is False for row in rows),
        "no_network_was_touched": True,
        "a_machine_can_supply_none_of_the_fields": all(not row["fields_a_machine_could_supply"] for row in rows),
        "the_gate_refuses_both_as_declared": all(row["as_declared_today_a_verified_claim_is_refused"]
                                                 for row in rows),
        "what_the_narrowing_does_not_cover": ("la FIRMA. `verified_by` sigue siendo una cadena no vacía "
                                              "cualquiera, y «nobody: the verification procedure is prepared and "
                                              "has not been carried out» lo es: con una fecha bien formada, una "
                                              "declaración todavía puede reclamar `VERIFIED` firmada por nadie. "
                                              "`curricular_intake` sí tiene la lista de marcadores que lo "
                                              "detectaría; `declare_document` no la mira. Queda medido y abierto "
                                              "a decisión docente."),
        "the_narrowing_of_2026_12_31": ("hasta hoy `declare_document` pedía que `verified_on` fuese una cadena no "
                                        "vacía, y «not verified» lo es: una declaración podía reclamar "
                                        "`VERIFIED` con una frase que niega su propia verificación y comprar con "
                                        "ella el derecho a leer la evidencia de un encuentro real. Ahora las dos "
                                        "puertas exigen la **forma** de fecha que este repositorio ya exige en "
                                        "`curricular_intake._a_date` y en `approval_decision_of`. Es una guarda "
                                        "más estricta, no una nueva: ninguna declaración del repositorio cambió "
                                        "de estado, medido."),
        "what_a_machine_cannot_do": ("obtener el documento y leerlo. Mientras no esté obtenido y verificado, su "
                                     "estado es el que es; la declaración que resultaría se construye en memoria "
                                     "para medir el costo y no se registra en ninguna parte."),
        "and_verifying_it_would_still_not_approve_it": ("verificar el documento abre `may_read_evidence`. No "
                                                        "concede lectura formativa ni evaluación de competencia: "
                                                        "esas son dos decisiones docentes más, y ninguna está dada."),
    }


# == 7 · qué piezas del registro llegan de verdad a la lectura ofrecida ==============================================
#: El mandato del 2026-12-31 enumera doce cosas observables en su apartado 28. **Esa lista no está en el
#: repositorio**: lo que el árbol declara son las **ocho** piezas del mandato del 2026-12-30
#: (`test_management_trace_eight_pieces_analysis.EIGHT_PIECES`) y las **siete** dimensiones del razonamiento
#: (`test_reasoning_evidence.DIMENSIONS`). Aquí se mide sobre lo declarado y se dice qué no se pudo medir: inventar
#: doce nombres para parecer completo sería lo contrario de medir.
THE_TWELVE_ARE_NOT_IN_THE_REPOSITORY = (
    "El apartado 28 del mandato del 2026-12-31 enumera doce observables. El repositorio no lleva esa lista, así "
    "que esta capa mide la cobertura sobre las OCHO piezas que sí declara, ya medidas pieza por pieza en "
    "`test_management_trace_eight_pieces_analysis.pieces()`, y añade lo que allí no se preguntaba: cuáles de ellas "
    "llegan a la lectura curricular que un residente vería. Las cuatro restantes no se nombran porque nadie las "
    "escribió aquí.")


def pieces_that_reach_the_offered_reading() -> dict:
    """De las ocho piezas que el repositorio declara, cuáles **llegan** a la lectura ofrecida, y cuáles no.

    Es una pregunta distinta de la que la capa de las ocho piezas contesta. Aquella mide qué campo del REGISTRO
    lleva cada pieza; ésta mide qué campos aparecen de verdad como evidencia en la lectura que se ofrece. La
    diferencia no es un defecto: la lectura curricular lee lo que la persona **expresó**, y los campos que el
    repositorio declara débiles para razonamiento (`WEAK_FOR_REASONING`) no la sostienen aunque el registro los
    lleve. Medirlo es lo que impide leer la lectura como un inventario del encuentro.
    """
    import test_management_trace_eight_pieces_analysis as ep
    e2e = _chain_module()
    programme = fg.granted_program()
    evidence_paths: set = set()
    context_paths: set = set()
    for set_id in EXERCISED_SETS:
        chain_set = next(item for item in e2e.SETS if item.id == set_id)
        built = e2e.chain(chain_set, programme=programme)
        offered = e2e.formative_feedback(built["reading"], built["trace"], programme=programme, offer=True)
        for entry in offered["entries"]:
            evidence_paths |= {str(dict(row).get("path")) for row in dict(entry)["evidence"]}
            context_paths |= {str(dict(row).get("path")) for row in dict(entry)["what_the_encounter_showed"]}
    rows = []
    for row in ep.pieces()["pieces"]:
        fields = [str(name) for name in dict(row)["fields"]]
        reaching = [name for name in fields if name in evidence_paths]
        rows.append({"piece": dict(row)["piece"], "dimension": dict(row)["dimension"],
                     "fields": fields, "fields_reaching_the_offered_reading": reaching,
                     "reaches_it": bool(reaching),
                     "weak_for_reasoning": [name for name in fields if name in cb.WEAK_FOR_REASONING]})
    return {
        "the_twelve": THE_TWELVE_ARE_NOT_IN_THE_REPOSITORY,
        "pieces_declared_by_the_repository": len(rows),
        "rows": rows,
        "evidence_paths_in_the_offered_reading": sorted(evidence_paths),
        "context_paths_in_the_offered_reading": sorted(context_paths),
        "pieces_that_reach_it": [row["piece"] for row in rows if row["reaches_it"]],
        "pieces_that_do_not": [row["piece"] for row in rows if not row["reaches_it"]],
        "why_some_do_not": ("porque la lectura curricular lee lo que la persona EXPRESÓ. `priority` y "
                            "`action.orders` están declarados débiles para razonamiento desde `TD-559`, y lo que "
                            "el reloj observó después lo produjo el simulador, no el residente: el registro los "
                            "lleva y la lectura no los cuenta como su conducta."),
        "what_this_is_not": ("un hueco de cobertura. Es la frontera entre el REGISTRO, que conserva todo lo que "
                             "pasó, y la LECTURA, que sólo mira lo que el comportamiento pide observar."),
    }


# == 8 · quién ofrece esta lectura hoy, medido sobre el árbol =======================================================
def nobody_offers_it_yet() -> dict:
    """Quién puede ofrecer esta lectura hoy, medido sobre el **grafo de importación** del repositorio.

    Es el límite de todo lo anterior, y conviene decirlo donde se mide: la lectura se ofrece **aquí**, en una capa
    de análisis, y la aplicación no llega hasta ella.

    **Cómo se mide, y por qué no se recorre el árbol desde este archivo.** El censo del repositorio ya está
    enumerado por la guarda de aislamiento (`test_the_application_reaches_no_analysis_harness._modules`, que arma
    nombre de módulo -> sus archivos) y la alcanzabilidad desde las cinco raíces del tiempo de ejecución la calcula
    `_reachable`. Las dos se **llaman**. Recorrer el árbol otra vez desde aquí sería un censo más —con su coste y su
    tiempo de espera— para contestar algo que la guarda de al lado ya tiene enumerado, y `TD-1651` cerró
    exactamente el defecto de barrer el árbol por la puerta de al lado.

    Se contestan dos preguntas distintas, que no se mezclan:

    1. **alcanzabilidad**: si el paquete que lleva la concesión (`curricular_chain`) es alcanzable desde las raíces
       del tiempo de ejecución. Es la defensa estructural, y la misma que `TD-446` y `TD-505` midieron;
    2. **quién la nombra**: qué módulos llevan en su texto la concesión, la regla del momento o la llamada que
       ofrece la lectura, separando los de producción de los arneses por el prefijo del nombre.
    """
    import test_the_application_reaches_no_analysis_harness as guard
    modules = guard._modules()
    graph = guard._graph()
    reachable = guard._reachable(graph)
    here = __name__.split(".")[-1]
    grant, when, offer = [], [], []
    for name, paths in modules.items():
        if name in ("curricular_chain", here):
            continue
        text = "\n".join(path.read_text(encoding="utf-8", errors="ignore") for path in paths)
        if "formative_grant" in text or "granted_program" in text:
            grant.append(name)
        if "may_show_now" in text:
            when.append(name)
        if "offer=True" in text:
            offer.append(name)

    def production(names):
        return sorted(item for item in names if not item.startswith("test_"))

    return {
        "the_package_that_carries_the_grant": "curricular_chain",
        "is_it_reachable_from_the_runtime_roots": "curricular_chain" in reachable,
        # Y **sí lo es**, por diseño: `TD-505` invirtió la dependencia para que el cargador del paquete fuese
        # producción, así que la aplicación llega al PAQUETE. Por eso la afirmación de que nadie ofrece esta
        # lectura no descansa en el aislamiento, sino en la segunda medición: ningún módulo de producción nombra
        # la concesión, llama a la regla del momento ni ofrece la lectura.
        "which_modules_import_the_package": sorted(name for name, edges in graph.items()
                                                   if "curricular_chain" in edges),
        "runtime_roots": sorted(guard.RUNTIME_ROOTS),
        "harnesses_reachable_from_the_application": guard._harnesses_reachable(graph),
        "names_the_grant": sorted(grant), "production_modules_that_name_the_grant": production(grant),
        "calls_the_moment_rule": sorted(when), "production_modules_that_call_it": production(when),
        "offers_the_reading": sorted(offer), "production_modules_that_offer_it": production(offer),
        "no_screen_offers_it": not (production(grant) or production(when) or production(offer)),
        "enumerated_with": "test_the_application_reaches_no_analysis_harness._modules + _reachable",
        "what_this_means": ("la concesión está firmada y la lectura se puede ofrecer, y hoy la ofrece una capa de "
                            "análisis y nadie más. Cablearla a una pantalla es decisión docente y arquitectónica: "
                            "`TD-446` y `TD-505` ya midieron qué cuesta hacerlo mal, y la política de retención "
                            "sigue pendiente por indicación expresa."),
    }


# == la salida entera, y el cero que se le exige ===================================================================
def score_problems(value: Any) -> list:
    """Cada señal de que esta salida lleva un puntaje. Se pide **vacía** sobre todo lo que esta capa devuelve."""
    found = []
    for path, item in _walk(value):
        key = path.rsplit(".", 1)[-1].split("[")[0]
        if isinstance(item, bool) or item is None:
            continue
        if isinstance(item, (int, float)) and key not in _COUNT_KEYS:
            found.append({"path": path, "value": item, "problem": "A_NUMBER_THAT_IS_NOT_A_DECLARED_COUNT"})
    return found


def report() -> dict:
    """Todo lo medido, de una vez. No aprueba nada, no persiste nada y no puntúa."""
    return {
        "version": VERSION, "schema": "curricular_formative_exercise_report_v1",
        "reaffirmation": reaffirmation(),
        "exercise": {set_id: offered_reading(set_id) for set_id in EXERCISED_SETS},
        "refused_without_the_grant": refused_without_the_grant(),
        "refused_at_the_wrong_moment": refused_at_the_wrong_moment(),
        "does_not_overflow": does_not_overflow(),
        "where_the_decision_lives": where_the_decision_lives(),
        "the_offered_reading_is_not_a_script": the_offered_reading_is_not_a_script(),
        "plurality": plurality_of_the_offered_reading(),
        "the_synthetic_case_is_not_a_script": the_synthetic_case_is_not_a_script(),
        "nothing_of_the_model": nothing_of_the_model_is_attributed_to_the_resident(),
        "the_reflection_is_protected": the_reflection_is_protected_before_the_comparison(),
        "promotion_cost": promotion_cost(),
        "pieces_that_reach_the_offered_reading": pieces_that_reach_the_offered_reading(),
        "nobody_offers_it_yet": nobody_offers_it_yet(),
        "adopted": False, "usable_with_residents": False, "clinically_validated": False,
        "approval": NOT_APPROVED,
    }
