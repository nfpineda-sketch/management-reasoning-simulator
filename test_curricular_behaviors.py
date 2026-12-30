"""FD-CT-18: each observable behavior read on its own, and the four things the evidence can support.

What these tests protect.

* The behaviors are the curriculum's own, with the phrases that bound them shown; a behavior nothing binds is
  reported as unbound, never guessed and never reported as absent.
* The four states each come from a real situation, and each carries its meaning: observed, not observed despite an
  opportunity, not assessable in this encounter, insufficient information.
* **None of them is a score** and they do not add up to one.
* Whether the encounter offered an opportunity is NOT decided here: it is the repository's own gate, with its rule
  and note carried through.
* The reflection written after the encounter is a separate source and is never merged with conduct during it.
"""
import json
import re
import time
import uuid

import pytest

import clinical_trace as ct
import curricular_behaviors as cb
import curricular_view as cv
from account_store import AccountStore

SAID = {"problem_representation": "Hypoperfusion with a tachycardia the findings explain.",
        "management_priority": "Restore perfusion first.",
        "expected_effect": "I expect the heart rate to fall and the refill to shorten.",
        "reassessment_target": "Refill and heart rate in five minutes.",
        "slot_provenance": {"problem_representation": "stated", "management_priority": "stated",
                            "expected_effect": "stated", "reassessment_target": "stated"}}


def _event(reasoning=None, *, phase0=True):
    event = {"trace_schema": "management_trace_v1", "decision_time_min": 0, "response_time_min": 5,
             "learner_input": "Give 250 mL of crystalloid and reassess perfusion in five minutes.",
             "interpreted_action": ["fluid"], "execution_status": "executed",
             "reasoning": dict(reasoning if reasoning is not None else SAID),
             "state_before": {"observable": {"sbp": 88, "hr": 124, "crt": 4}},
             "state_after": {"observable": {"sbp": 96, "hr": 112, "crt": 3}}}
    if phase0:
        event["trace_extensions"] = ["phase0_v1"]
        event["orders"] = [{"order_id": "t0:0", "canonical": "fluid normal saline 250 mL", "class": "fluid",
                            "fate": "EXECUTED", "written_at_min": 0, "executed_at_min": 0}]
        event["events"] = []
        event["observation_snapshot"] = {"minute": 5, "visible": {"sbp": 96, "hr": 112, "crt": 3},
                                         "static_results_reported": [], "inconsistencies": []}
        event["limitations"] = []
        event["results_pending"] = []
        event["time_semantics"] = [{"phrase": "in five minutes", "minutes": 5}]
    return event


OFFERED = {"state": "yes", "eligible": True, "rule": "generation_target", "note": "The encounter was generated "
           "for this challenge."}
NOT_OFFERED = {"state": "no", "eligible": False, "rule": "declared", "note": "The case declares no opportunity."}


def test_b1_the_behaviors_are_the_curriculum_s_own_and_an_unbound_one_is_reported_not_guessed():
    import competency_mapping
    bindings = cb.bindings_of("R3-01")
    said = competency_mapping.CHALLENGE_MAPPINGS["R3-01"]["observable_behaviors"]
    assert [item["behavior"] for item in bindings] == list(said), "read as they are, not restated"
    assert all(item["approval"] == cb.PROPOSED for item in bindings)
    assert all(set(item["reads"]) <= cv.STEP_PATHS for item in bindings)
    assert all(item["matched_phrases"] for item in bindings if item["bound"]), "every binding shows WHY"
    # across the whole curriculum, what is bound and what is not is reported, and nothing is invented
    import curriculum
    every = [item for challenge in curriculum.CHALLENGES for item in cb.bindings_of(challenge)]
    assert len(every) == sum(len(competency_mapping.CHALLENGE_MAPPINGS[c]["observable_behaviors"])
                             for c in curriculum.CHALLENGES)
    unbound = [item for item in every if not item["bound"]]
    assert unbound, "the gaps are real and reported"
    # Sin ligar significa que NADA puede llevar la evidencia de la persona. Desde `CT-2` eso ya no obliga a no
    # haber casado ninguna frase: un comportamiento puede casar una frase que resuelve SOLO a rutas de
    # contexto --material que el encuentro produjo-- y seguir sin estar ligado. Lo que no puede es tener
    # rutas de evidencia, ni una frase casada que no se explique por el contexto que lleva.
    # 2026-12-28 (`TD-250`): y desde la decisión de las clases de observación hay una tercera forma de no estar
    # ligado -- tener campos y que sean de OTRA clase. Lo que ningún comportamiento sin ligar puede tener es
    # evidencia EXIGIDA: la que vuelve observado algo. Lo corroborante se muestra y no liga.
    assert all(not item["reads_required"] for item in unbound)
    for item in unbound:
        if item["reads"]:
            # tiene campos: entonces son todos corroborantes y dice de qué clase se quedó sin evidencia
            assert set(item["reads"]) == set(item["reads_corroborating"]), item
            assert item["missing_evidence_for"] and item["would_carry_it"], item
        elif item["matched_phrases"]:
            assert item["context"], item
            assert all(cb._is_context(path) for path in item["context"]), item
    with pytest.raises(cb.BehaviorBindingError):
        cb.bindings_of("NOT-A-CHALLENGE")


def test_b2_the_four_states_each_come_from_a_real_situation():
    bound = next(item for item in cb.bindings_of("R1-03") if item["bound"])
    # 1 · observed -- and observed because of the RESIDENT's own evidence, never because the encounter moved
    spoke = ct.read([_event()])
    observed = cb.classify(spoke, bound, opportunity=OFFERED)
    assert observed["state"] == cb.OBSERVED and observed["evidence"]
    assert all(not item["path"].startswith("observed.") for item in observed["evidence"])
    comparison = next(item for item in cb.bindings_of("R1-03") if item["context"])
    assert "observed.changes" in comparison["context"] and "observed.changes" not in comparison["reads"]
    silent_but_moving = cb.classify(ct.read([_event({})]), comparison, opportunity=OFFERED)
    assert silent_but_moving["state"] != cb.OBSERVED, "a change the engine produced is not the resident's conduct"
    # 2 · not observed, and there WAS an opportunity
    silent = ct.read([_event({})])
    missing = cb.classify(silent, bound, opportunity=OFFERED)
    assert missing["state"] == cb.NOT_OBSERVED_WITH_OPPORTUNITY and not missing["evidence"]
    assert "offered the opportunity" in missing["why"]
    # 3 · not assessable: this encounter offered no chance to show it
    none = cb.classify(silent, bound, opportunity=NOT_OFFERED)
    assert none["state"] == cb.NOT_ASSESSABLE and "no opportunity" in none["why"]
    # 3b · and an unbound behavior is not assessable either, for a different reason
    import curriculum
    unbound = next(item for challenge in curriculum.CHALLENGES for item in cb.bindings_of(challenge)
                   if not item["bound"])
    assert cb.classify(spoke, unbound, opportunity=OFFERED)["state"] == cb.NOT_ASSESSABLE
    # 4 · insufficient information: the runtime recorded nothing where the evidence would be
    older = _event({}, phase0=False)
    older.pop("reasoning")
    blind = ct.read([older])
    thin = cb.classify(blind, bound, opportunity=OFFERED)
    assert thin["state"] == cb.INSUFFICIENT and "recorded nothing" in thin["why"]


def test_b3_none_of_the_four_is_a_score_and_they_do_not_add_up():
    reading = cb.read(ct.read([_event()]), "R1-03")
    assert set(reading["states"]) == set(cb.STATES)
    assert sum(reading["states"].values()) == len(reading["behaviors"])
    said = json.dumps({key: value for key, value in reading.items() if key != "what_this_is_not"})
    for word in ("level", "percentile", "rank", "grade", "pass", "fail", "satisfactory", "entrustab"):
        assert not re.search(rf"\b{word}\w*\b", said, re.I), word
    assert "none of these states is a score" in reading["what_this_is_not"].lower()
    assert all(item["meaning"] for item in reading["behaviors"]), "the meaning travels with the state"
    assert reading["approval"] == cb.PROPOSED


def test_b4_whether_there_was_an_opportunity_is_the_repository_s_own_decision(tmp_path):
    """Not decided here: taken from ``observation_opportunities.resolve``, with its rule and note, from the
    declaration frozen WITH the encounter."""
    import observation_opportunities
    accounts = AccountStore(f"sqlite:///{tmp_path / 'accounts.sqlite3'}", allow_sqlite=True)
    with accounts._transaction(write=True) as connection:
        user_id = uuid.uuid4().hex
        accounts._execute(connection, "INSERT INTO mrs_users VALUES (?, ?, ?, ?, ?, 1, ?)",
                          (user_id, "resident", "unused-fixture-password-hash", "resident", 2, int(time.time())))
        token = accounts._new_session(connection, user_id)
    attempt_id = accounts.create_attempt(token, "R1-03", {"presentation": "Synthetic encounter"})
    accounts.save_attempt(token, attempt_id, {"schema_version": "mrs_attempt_v1", "session": {
        "review_completed": True, "management_trace": [_event()]}}, status="completed")
    record = accounts.get_attempt(token, attempt_id)
    reading = cb.read(ct.read([_event()]), "R1-03", record=record)
    said = observation_opportunities.resolve("R1-03", record)
    assert all(item["opportunity"]["rule"] == said["rule"] for item in reading["behaviors"])
    assert all(item["opportunity"]["note"] == said["note"] for item in reading["behaviors"])
    assert said["rule"] == "generation_target", "this encounter IS the challenge's own"


def test_b5_the_reflection_is_a_separate_source_and_is_never_merged_with_conduct():
    record = {"payload": {"session": {
        "precomparison_decision_review": {"r1": {"working_model_update": "I would compare the response sooner."}},
        "adaptation_plan": {"cue": "A refill that does not shorten."}}}}
    said = cb.reflection_of(record)
    assert said["source"] == cb.AFTER_THE_ENCOUNTER and said["present"] and said["answers"] == 1
    assert "not conduct during the encounter" in said["what_it_is_not"]
    reading = cb.read(ct.read([_event({})]), "R1-03", record=record)
    # the reflection is reported BESIDE the behaviors, and no behavior is observed because of it
    assert reading["reflection"]["source"] == cb.AFTER_THE_ENCOUNTER
    assert all(item["source"] == cb.DURING_THE_ENCOUNTER for item in reading["behaviors"])
    assert all(item["state"] != cb.OBSERVED for item in reading["behaviors"])
    assert "working_model_update" not in json.dumps(reading["behaviors"])
    # and an encounter with no reflection says so without calling it a shortcoming
    empty = cb.reflection_of({"payload": {"session": {}}})
    assert empty["present"] is False and "never merged" in empty["what_it_is_not"]


def test_b6_reading_the_behaviors_never_writes_the_record():
    trace = ct.read([_event()], encounter={"case_id": "synthetic"})
    before = ct.canonical(trace)
    reading = cb.read(trace, "R1-03")
    assert reading["trace_digest"] == trace["trace_digest"]
    assert ct.canonical(trace) == before
    assert ct.problems(trace) == []
    # the evidence it reports is a copy: editing it leaves the record alone
    for item in reading["behaviors"]:
        for found in item["evidence"]:
            found["value"] = "tampered"
    assert ct.canonical(trace) == before


#: Los cuatro huecos cerrados el 2026-12-21, con la ranura del registro que cada uno lee. La ranura tenía que
#: existir ya: ninguno de los cuatro se cerró inventando un campo ni ensanchando las palabras de otro.
CLOSED_ON_2026_12_21 = {"R2-01·b1": "reasoning.problem_representation",
                        "R2-04·b2": "reasoning.rationale",
                        # 2026-12-27 (`TD-497`), **cambiada la ranura, no aflojada la regla**. `R2-04·b3` es
                        # «Protects immediate patient needs while working through uncertainty», y la consolidación
                        # encontró que las dos líneas paralelas lo leían en ranuras distintas. Resuelto por contexto
                        # y por lo que el comportamiento deja ver: actuar sobre lo inmediato MIENTRAS el diagnóstico
                        # sigue abierto se observa en la **prioridad** que el residente fija y en lo que **ordena**;
                        # `preservation_goal` es una restricción enunciada («sin comprometer X») y el residente no
                        # enuncia ninguna aquí. Dejarlo en aquella ranura daba por observado el comportamiento desde
                        # una casilla vacía: inferir evidencia donde no la hay. Lo que esta prueba protege --que cada
                        # frase alcance exactamente un comportamiento-- no se toca.
                        "R2-04·b3": "priority",
                        "R2-05·b1": "reasoning.problem_representation"}

#: Las frases que se añadieron al léxico ese día. Cada una tiene que alcanzar **exactamente un** comportamiento de
#: los 33: así es como se comprueba que un hueco se cerró nombrando una ranura y no ensanchando las palabras.
#: `protect`, el prefijo ancho, se retiró el 2026-12-27 y en su lugar van las dos frases con su contexto.
ADDED_ON_2026_12_21 = ("justif", "using clinical evidence", "in consideration",
                       "protects immediate patient needs", "working through uncertainty", "unresolved",
                       "finding explains", "integrat")


def test_b7_the_consolidated_binding_closed_four_gaps_without_widening_any_phrase():
    """2026-12-21. Cerrar un hueco sólo puede hacerse nombrando una ranura que YA existe, y la prueba de que no se
    aflojó nada es que cada frase que cerró uno alcanza **exactamente un** comportamiento de los 33."""
    import competency_mapping
    import curriculum
    every = {item["behavior_id"]: item for challenge in curriculum.CHALLENGES
             for item in cb.bindings_of(challenge)}
    assert len(every) == 33
    # 2026-12-28 (mandato: «prioriza la vinculación con evidencia ya disponible»): 23 -> 30 vinculados y
    # 10 -> 3 huecos. Lo que lo movió NO fue relajar nada: `reasoning.problem_representation` y
    # `reasoning.rationale` ya se capturaban en cada decisión y el léxico no las nombraba para estas frases,
    # y los dos del encuadre pasaron a leer la RESPUESTA del residente (`framing_use`, lector `CT-4`), que
    # antes no existía en el registro. Cero preguntas nuevas al residente. `R2-04·b3` pasó de observado a
    # hueco al clasificarlo por lo que pretende observar, y por eso 30 y no 31.
    # 2026-12-30: 30 -> 29 vinculados y 3 -> 4 huecos. Lo movio la tercera afirmacion del mandato --«registrar
    # una decision o una reevaluacion no demuestra que el residente comprende sus consecuencias»--, aplicada
    # como regla derivada: es debil para razonamiento todo campo declarado para una clase que no exige
    # razonamiento, asi que entran los dos campos de la reevaluacion. El unico comportamiento que se mueve es
    # `R3-01.b2`, y los HUECOS SUBEN: es la unica direccion en que esta regla puede mover el conteo
    # (`docs/PHASE13_CURRICULAR_CAPTURE_BRIDGE.md`, TD-836).
    assert len([item for item in every.values() if item["bound"]]) == 29
    unbound = {key for key, item in every.items() if not item["bound"]}
    # 2026-12-28 (`TD-250`): diez, no cuatro. Los cuatro escritos siguen ahí y los seis nuevos son los que la clase
    # de observación dejó sin evidencia exigible; lo que esta prueba protege --que ninguno de los cuatro cerrados
    # el 2026-12-21 volvió a abrirse, y que ninguna frase se amplió-- sigue protegido más abajo.
    # los huecos declarados que siguen abiertos son subconjunto; los CERRADOS se declaran cerrados y no están
    # 2026-12-30: 3 -> 4 huecos, por la tercera afirmacion del mandato aplicada como regla derivada (`R3-01.b2`).
    assert (set(cb.DECLARED_GAPS) - set(cb.CLOSED_GAPS)) <= unbound and len(unbound) == 4, unbound
    assert not (set(cb.CLOSED_GAPS) & unbound), "un hueco declarado cerrado no puede seguir abierto"
    # 2026-12-28 (tarde): `R2-04·b3` es la ÚNICA excepción a esta guarda, y se nombra en vez de ablandarla. Se
    # cerró el 2026-12-21 ligándolo a `priority`, y esa vinculación es precisamente la que la decisión docente del
    # 2026-12-28 retira: «la clasificación debe depender de lo que pretende observar». Su frase une dos observables
    # y `priority` cubre sólo uno. Los otros tres cerrados aquel día siguen cerrados.
    REABIERTO_POR_DECISION_DOCENTE = {"R2-04·b3"}
    assert unbound & set(CLOSED_ON_2026_12_21) == REABIERTO_POR_DECISION_DOCENTE
    assert CLOSED_ON_2026_12_21["R2-04·b3"] == "priority", "lo que se retira es esa vinculación, no otra"
    assert not ((unbound & set(CLOSED_ON_2026_12_21)) - REABIERTO_POR_DECISION_DOCENTE)
    texts = {key: str(item["behavior"]).lower() for key, item in every.items()}
    for behavior_id, slot in CLOSED_ON_2026_12_21.items():
        item = every[behavior_id]
        if behavior_id in REABIERTO_POR_DECISION_DOCENTE:
            # el campo sigue leyéndose: lo que se retiró es que ese campo BASTE, no que exista
            assert slot in item["reads"] and not item["bound"]
            assert slot in item["reads_corroborating"], item
            continue
        assert item["bound"] and slot in item["reads"], item
        assert slot in cv.STEP_PATHS, "la ranura ya era un campo del registro"
        # al menos una de las frases que lo vincularon no alcanza a ningún otro comportamiento del currículo
        alone = [phrase for phrase in item["matched_phrases"]
                 if [key for key, text in texts.items() if phrase in text] == [behavior_id]]
        assert alone, (behavior_id, item["matched_phrases"])
    # la afirmación exacta, frase por frase: cada frase añadida alcanza un comportamiento y sólo uno
    for phrase in ADDED_ON_2026_12_21:
        reached = [key for key, text in texts.items() if phrase in text]
        assert len(reached) == 1, (phrase, reached)
        assert any(phrase in words for words, _ in cb.BEHAVIOR_LEXICON), phrase
    # y la ranura de la justificación la leen los comportamientos cuyas propias palabras piden que el residente
    # justifique, explique, relacione o conecte. 2026-12-28 (tarde): de dos pasó a los que dicen «explains»,
    # «relates» o «connects», y cada uno se justifica por lo que la ranura CONTIENE --la justificación que el
    # residente escribió en esa decisión-- y no por a cuántos comportamientos alcanza la palabra.
    justifying = {key for key, item in every.items() if "reasoning.rationale" in item["reads"]}
    PEDIAN_JUSTIFICAR = ("justif", "using clinical evidence", "in consideration")
    PIDEN_EXPLICAR = ("explains", "relates ", "connects ")
    for key in justifying:
        assert any(w in texts[key] for w in PEDIAN_JUSTIFICAR + PIDEN_EXPLICAR), (key, texts[key])
    # y ninguno que NO pida nada de eso quedó leyendo la ranura: la ampliación no se desbordó
    for key, text in texts.items():
        if not any(w in text for w in PEDIAN_JUSTIFICAR + PIDEN_EXPLICAR):
            assert key not in justifying, (key, text)


def test_b8_every_remaining_gap_says_which_problem_it_is_and_what_would_close_it():
    import curriculum
    every = [item for challenge in curriculum.CHALLENGES for item in cb.bindings_of(challenge)]
    for item in every:
        gap = item.get("declared_gap")
        if item["bound"]:
            assert gap is None, item["behavior_id"]
            continue
        assert gap is not None, item["behavior_id"]
        assert gap["class"] in cb.GAP_CLASSES and gap["behavior_id"] == item["behavior_id"]
        assert gap["source"] and gap["what_would_close_it"] and gap["why"]
        assert gap["approval"] == cb.PROPOSED
    # las clases que hoy se usan son distintas y dicen cosas distintas: no son grados de una escala
    classes = {cb.DECLARED_GAPS[key]["class"] for key in cb.DECLARED_GAPS if key not in cb.CLOSED_GAPS}
    # 2026-12-28: el encuadre dejó de ser hueco (el registro ya lo lleva) y entró la cuarta clase, la de un
    # comportamiento cuya frase une dos observables y sólo uno tiene campo (`R2-04·b3`).
    assert classes == {cb.GAP_REFLECTION}
    # la clase del encuadre sigue escrita, bajo los dos que se CERRARON: su texto no se borró
    assert {cb.DECLARED_GAPS[key]["class"] for key in cb.CLOSED_GAPS} == {cb.GAP_AUTHORED_FRAMING}
    # 2026-12-28 (`TD-250`): la cuarta clase no se escribe en esa tabla, se DERIVA, y por eso aparece en la lectura
    # sin figurar en `DECLARED_GAPS`. Son los comportamientos cuyos campos son de otra clase de observación.
    derived = {item["behavior_id"] for item in every
               if item.get("declared_gap") and item["declared_gap"]["class"] == cb.GAP_EVIDENCE_CLASS}
    # 2026-12-28 (tarde): cinco de los seis se cerraron nombrando en el léxico las ranuras de razonamiento que el
    # encuentro YA capturaba, sin añadir ninguna pregunta. Queda `R2-04·b3`, que entró por el otro lado: su frase
    # une dos observables con un «mientras» y sólo uno tiene campo.
    # 2026-12-30: 30 -> 29 vinculados y 3 -> 4 huecos. Lo movio la tercera afirmacion del mandato --«registrar
    # una decision o una reevaluacion no demuestra que el residente comprende sus consecuencias»--, aplicada
    # como regla derivada: es debil para razonamiento todo campo declarado para una clase que no exige
    # razonamiento, asi que entran los dos campos de la reevaluacion. El unico comportamiento que se mueve es
    # `R3-01.b2`, y los HUECOS SUBEN: es la unica direccion en que esta regla puede mover el conteo
    # (`docs/PHASE13_CURRICULAR_CAPTURE_BRIDGE.md`, TD-836).
    assert derived == {"R2-04·b3", "R3-01·b2"}, derived
    assert cb.COMPOUND_SENTENCE_NOTES["R2-04·b3"]["why"], "la razón del reparto viaja al lado del hueco"
    assert not (derived & set(cb.DECLARED_GAPS)), "una clase derivada no se escribe a mano"
    # un comportamiento con hueco sigue sin poder leerse, y el estado lo dice con su clase al lado
    said = cb.classify(ct.read([_event()]), next(item for item in every if not item["bound"]),
                       opportunity=OFFERED)
    assert said["state"] == cb.NOT_ASSESSABLE and said["gap_class"] in cb.GAP_CLASSES
    assert said["binding_note"], "la frase genérica se conserva al lado, nunca en lugar del motivo"
    # y un comportamiento ajeno al currículo, sin motivo declarado, lo dice como lo que es
    stranger = {"behavior_id": "X-1·b1", "behavior": "Hands over the plan.", "reads": [], "context": [],
                "bound": False}
    orphan = cb.classify(ct.read([_event()]), stranger, opportunity=OFFERED)
    assert orphan["declared_gap"] is None and orphan["gap_class"] == cb.GAP_NOT_DECLARED
