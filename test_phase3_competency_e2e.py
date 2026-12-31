"""FD-E2E-01: la demostración de que la cadena cierra, eslabón por eslabón, sobre un encuentro REAL.

Qué protegen estas pruebas, y qué NO dan por supuesto.

* Cada eslabón se mide por el módulo que lo posee y ninguno se vuelve a implementar. Lo que una prueba afirma, lo
  afirma leyendo el artefacto de ese módulo.
* **Cada aserción lleva su control negativo**: hay una prueba por eslabón que comprueba que la medición FALLA
  cuando debe fallar —sin oportunidad declarada, sin palabras del residente, con una decisión que el lector no
  reconoce, con un evento alterado, con una frase de juicio, con un marco cuyo documento nadie verificó—.
* La fisiología no está escrita: el mismo caso, con la misma semilla y los mismos minutos, da lecturas distintas
  cuando cambia la decisión. Ése es el control que ningún arnés podría falsificar.
* Nada de esta línea asigna, puntúa, ordena ni compara: la retroalimentación es evidencia y lectura, y una guarda
  lo mide sobre sus frases propias.
* Nada de esta línea llega a una pantalla, aprueba un marco, declara una oportunidad, amplía una autoridad, toca
  `clinical_core/` ni el lector, ni llama a ningún modelo.
"""
import json
import time
import uuid

import pytest

import clinical_trace as ct
import curricular_behaviors as cb
import curricular_registry as cr
import curricular_sources as cs
import curricular_view as cv
import test_competency_case_candidates as candidates
import test_competency_e2e_chain as e2e
from account_store import AccountError, AccountStore
from clinical_trace_store import ClinicalTraceStore, TraceStoreError

#: Las dos cadenas, jugadas una sola vez: cada `chain()` juega encuentros reales y no hace falta repetirlos.
PROGRAMME = e2e.program()
CHAINS = {item.id: e2e.chain(item, programme=PROGRAMME) for item in e2e.SETS}
EDEMA = CHAINS[e2e.EDEMA.id]
GI = CHAINS[e2e.GI.id]


def _fields_with_provenance(trace, provenance):
    """Cada campo del registro cuya procedencia es ésta. Un campo es el par (valor, procedencia), nunca el texto."""
    found = []

    def walk(value, path=""):
        if isinstance(value, dict):
            if set(value) >= {"value", "provenance"}:
                if value.get("provenance") == provenance:
                    found.append(path)
            for name, item in value.items():
                walk(item, f"{path}.{name}" if path else str(name))
        elif isinstance(value, list):
            for index, item in enumerate(value):
                walk(item, f"{path}[{index}]")

    walk(trace)
    return found


def _link(built, number):
    found = next((item for item in built["links"] if item["n"] == number), None)
    assert found is not None, f"la cadena no tiene eslabón {number}"
    return found


@pytest.fixture(scope="module")
def cohort(tmp_path_factory):
    """Una base de cuentas real y un residente, para medir la persistencia de las tres capas."""
    path = tmp_path_factory.mktemp("e2e-store") / "accounts.sqlite3"
    accounts = AccountStore(f"sqlite:///{path}", allow_sqlite=True)
    tokens = {}
    with accounts._transaction(write=True) as connection:
        for username, year in (("resident_y1", 1), ("resident_y2", 2)):
            user_id = uuid.uuid4().hex
            accounts._execute(connection, "INSERT INTO mrs_users VALUES (?, ?, ?, ?, ?, 1, ?)",
                              (user_id, username, "unused-fixture-password-hash", "resident", year,
                               int(time.time())))
            tokens[year] = accounts._new_session(connection, user_id)
    return accounts, ClinicalTraceStore(accounts), tokens


# == eslabón 1 · la competencia =====================================================================================
def test_l1_the_competency_comes_from_the_verified_programme():
    assert cr.may_read_evidence(PROGRAMME), "el programa de referencia tiene su documento verificado"
    for built in CHAINS.values():
        measured = _link(built, 1)["measured"]
        assert measured["document_state"] == cr.VERIFIED
        assert measured["training_year"] in PROGRAMME["training_levels"]
        found = next(item for item in PROGRAMME["competencies"] if item["code"] == built["competency"])
        assert measured["label"] == found["label"], "la etiqueta es la del currículo, no una escrita aquí"
    assert {built["competency"] for built in CHAINS.values()} == {"R1-04", "R2-01"}


def test_l1_control_a_competency_outside_the_programme_is_refused():
    """Control negativo: el eslabón 1 no inventa competencias."""
    with pytest.raises(candidates.CandidateError):
        candidates._entry(PROGRAMME, "R9-99")


# == eslabón 2 · el comportamiento observable =======================================================================
def test_l2_every_offered_behavior_binds_to_real_fields_of_the_record():
    for built in CHAINS.values():
        measured = _link(built, 2)["measured"]
        assert measured["offered"], "la competencia ofrece al menos un comportamiento ligado"
        for item in measured["offered"]:
            assert item["records_in"], f"{item['behavior_id']} sin ruta de evidencia"
            for path in item["records_in"] + item["context"]:
                assert path in cv.STEP_PATHS, f"{path} no es un campo de un paso del registro"
        # la evidencia esperada se DERIVA de las ligaduras: ni una ruta de más, ni una de menos
        assert measured["expected_evidence"] == sorted(
            {path for item in measured["offered"] for path in item["records_in"]})


def test_l2_control_a_lexicon_entry_that_names_no_field_is_refused(monkeypatch):
    """Control negativo: si el léxico apuntara a un campo que no existe, la ligadura falla, no adivina."""
    broken = (("expect", "benefit", "harm", "intended effect"), ("no.such.field",))
    monkeypatch.setattr(cb, "BEHAVIOR_LEXICON", (broken,) + tuple(cb.BEHAVIOR_LEXICON[1:]))
    with pytest.raises(cb.BehaviorBindingError):
        cb.bindings_of("R1-04")


def test_l2_only_the_gi_set_binds_a_behavior_to_a_context_path():
    """Por qué el conjunto son dos: cada uno es el único que demuestra su pieza."""
    with_context = {built["set_id"] for built in CHAINS.values()
                    if any(item["context"] for item in _link(built, 2)["measured"]["offered"])}
    assert with_context == {e2e.GI.id}
    gi = next(item for item in _link(GI, 2)["measured"]["offered"] if item["context"])
    assert set(gi["context"]).isdisjoint(set(gi["records_in"])), \
        "lo que el encuentro mostró nunca es también la evidencia de la conducta"
    # y el conjunto del edema es el único cuyos tres comportamientos leen tres grupos de campos distintos
    groups = {frozenset(item["records_in"]) for item in _link(EDEMA, 2)["measured"]["offered"]}
    assert len(groups) == 3


# == eslabón 3 · la oportunidad clínica =============================================================================
def test_l3_control_the_real_case_declares_nothing_for_this_competency():
    """Control negativo del eslabón 3, y el hallazgo de FD-CURR-04 donde muerde: sin declaración no hay compuerta."""
    for built in CHAINS.values():
        said = _link(built, 3)["measured"]["against_the_real_case"]
        assert said["eligible"] is False
        assert said["state"] == "not_reviewed" and said["rule"] == "transition_fallback"
        assert said["basis_status"] == "frozen", "la base del caso real se congela igual"
        assert built["competency"] not in said["codes_that_case_declares"]
        assert said["codes_that_case_declares"], "el caso declara sus propios códigos de objetivo"


def test_l3_the_declaration_opens_the_gate_and_the_only_difference_is_a_signature():
    for built in CHAINS.values():
        said = _link(built, 3)["measured"]["against_the_declaration"]
        assert said["eligible"] is True and said["state"] == "yes" and said["rule"] == "declared"
        assert said["declaration_source"] == "frozen_declaration"
        # la firma que aparece dice en sus propias palabras que no es una revisión
        assert "not a faculty review" in said["signature"]["by"]
        problems = _link(built, 3)["measured"]["problems_of_the_proposed_declaration"]
        assert problems, "sin firma, el verificador del repositorio rechaza la declaración propuesta"
        assert all("reviewed" in str(problem) for problem in problems), \
            "y la rechaza por eso y sólo por eso"


# == eslabón 4 · la decisión del residente ==========================================================================
def test_l4_the_decision_goes_through_the_real_reader_and_the_real_ledger():
    for built in CHAINS.values():
        measured = _link(built, 4)["measured"]
        assert measured["text_provenance"] == [ct.RESIDENT_EXPRESSED]
        assert measured["orders"], "el libro de órdenes real tiene órdenes"
        assert any(order["fate"] == "EXECUTED" for order in measured["orders"])
        for step in built["trace"]["steps"]:
            submission = step["action"]["submission"]["value"]
            assert submission and submission["entry_point"] == "free_text"
            for order in step["action"]["orders"]["value"] or ():
                assert order["order_id"] and order["class"], "cada orden viene del libro, con su id y su clase"
        assert set(measured["reasoning_slots_recorded"]) <= set(
            __import__("reasoning_provenance").SLOTS)


def test_l4_control_a_silent_resident_is_never_read_as_a_judgment():
    """Control negativo: el mismo encuentro real, con un residente que no dice nada."""
    # 2026-12-29 (`FD-GREEN-35`): la segunda aserción decía «y donde la evidencia son sus órdenes, sigue estando:
    # una orden también es conducta», y esa premisa la **revocó una decisión docente**, la del 2026-12-28 sobre
    # `TD-250`: una orden sigue siendo conducta, pero **no demuestra** el razonamiento que la frase pretende
    # observar, así que ya no basta por sí sola. Medido: con el residente callado, los tres comportamientos de cada
    # conjunto quedan `NOT_OBSERVED_DESPITE_AN_OPPORTUNITY` y **ninguno** `OBSERVED`.
    # Lo que esta prueba protege --que a un residente callado no se le lea un juicio-- no sólo sigue en pie: es más
    # fuerte, porque antes el control positivo venía de observar algo por las órdenes. Se exige ahora en las dos
    # direcciones y con la palabra del propio estado: callado, **todo** cae en el estado que el proyecto declara
    # «no es un hallazgo sobre el residente»; hablando, el MISMO encuentro observa.
    for item in e2e.SETS:
        said = e2e.silent_resident(item, programme=PROGRAMME)
        assert said["states"][cb.NOT_OBSERVED_WITH_OPPORTUNITY] >= 1, \
            "donde la evidencia serían sus palabras, el registro no lleva nada"
        assert said["states"][cb.OBSERVED] == 0, "una orden sola ya no observa un razonamiento"
        assert "not a finding about the resident" in cb.STATE_MEANING[cb.NOT_OBSERVED_WITH_OPPORTUNITY]
        for behavior in said["behaviors"]:
            assert behavior["state"] in cb.STATES
            assert "fail" not in str(behavior["why"]).lower()
            assert "omission" not in str(behavior["why"]).lower()
        assert e2e.judgment_problems(said["feedback"]) == []
        # control positivo, para que el cero no sea el de una lectura rota: el MISMO encuentro, con el residente
        # hablando, sí observa, y lo observa por las casillas del razonamiento
        hablando = CHAINS[item.id]["reading"]
        observados = [entry for entry in hablando["behaviors"] if entry["state"] == cb.OBSERVED]
        assert observados, item.id
        assert any(path.startswith("reasoning.") or path.startswith("expected_by_resident")
                   or path.startswith("reassessment.") for entry in observados for path in entry["reads"]), item.id


def test_l4_control_a_decision_the_frozen_reader_does_not_recognise():
    """Control negativo de la frontera: ahí decidió el simulador, y de ese paso no se lee conducta."""
    for item in e2e.SETS:
        said = e2e.unreadable_decision(item)
        assert said["limitations_of_the_turn"] == ["unrecognized_order"]
        assert said["the_record_says_the_simulator_decided"] == ["unrecognized_order"]
        assert said["execution_status"] == ct.NOT_EXECUTED
        assert all(order["fate"] == "UNRECOGNIZED" for order in said["orders"])


# == eslabón 5 · la respuesta fisiológica ===========================================================================
def test_l5_the_harness_authors_no_physiology():
    """Cada valor observable del evento es el que el encuentro guardó. El arnés no escribe ninguno."""
    for built in CHAINS.values():
        events, engine = built["played"]["events"], built["played"]["engine"]
        for event, row in zip(events, engine):
            assert event["state_after"]["observable"] == event["observation_snapshot"]["visible"], \
                "el cierre del turno es la instantánea del encuentro, no una copia escrita"
            assert row["visible_after"] == event["observation_snapshot"]["visible"]
        for first, second in zip(engine, engine[1:]):
            assert second["visible_before"] == first["visible_after"], \
                "el turno siguiente abre donde el anterior cerró: el estado es el del encuentro"
        assert built["played"]["arrival"] == engine[0]["visible_before"]


def test_l5_control_the_response_follows_the_decision():
    """EL control del eslabón 5: mismo caso, misma semilla, mismos minutos, distinta decisión."""
    for item in e2e.SETS:
        said = e2e.physiology_contrast(item)
        assert said["arrival_is_the_same"] is True
        assert said["same_minutes"] is True, "el reloj avanza lo mismo en las dos ramas"
        assert said["treated_order"] != said["waited_order"]
        differ = {row["field"] for row in said["fields_that_differ"]}
        assert len(differ) >= 4, f"{item.id}: la respuesta no dependió de la decisión ({sorted(differ)})"
        assert {"sbp", "hr"} <= differ


def test_l5_the_record_reads_the_change_the_engine_produced():
    for built in CHAINS.values():
        for step, row in zip(built["trace"]["steps"], built["played"]["engine"]):
            changes = step["observed"]["changes"]["value"] or []
            assert step["observed"]["changes"]["provenance"] == ct.OBSERVED
            for change in changes:
                field = change["field"]
                if field in row["visible_before"] and field in row["visible_after"]:
                    assert change["from"] == row["visible_before"][field]
                    assert change["to"] == row["visible_after"][field]


def test_l5_control_two_identical_readings_produce_no_change():
    """Control negativo del lector del cambio: sin diferencia no hay dirección."""
    same = {"sbp": 100, "hr": 110}
    assert ct._changes(same, dict(same)) == []
    # ``_changes`` recorre los campos por nombre, así que ``hr`` va antes que ``sbp``
    assert ct._changes(same, {"sbp": 110, "hr": 100}) == [
        {"field": "hr", "from": 110, "to": 100, "direction": "fell"},
        {"field": "sbp", "from": 100, "to": 110, "direction": "rose"}]


@pytest.mark.real_core_lineage
def test_l5_the_live_development_gi_authority_does_not_open_on_this_branch(monkeypatch):
    """Medido, no supuesto: la fisiología de esta cadena la produce el motor heredado.

    Y se mide sin poner ninguna bandera en el proceso: la configuración se le pasa a la compuerta.
    """
    import runtime_authority as ra
    before = dict(__import__("os").environ)
    assert e2e.authority_gate(e2e.EDEMA) is None, "al edema no se le hace esta pregunta"
    gate = e2e.authority_gate(e2e.GI)
    assert gate is not None and gate["case_id"] in set(ra.AUTHORITY_CASES)
    # FD-A5-PROMO-01 (adaptación declarada): con la Enmienda 5 promovida, `phase2_digest` se cumple y, con la
    # configuración de DESARROLLO que este arnés suministra, no falla ninguna. Lo que la línea protege —que la cadena
    # mide la compuerta sin abrirla y que la aplicación no abre ninguna autoridad— se comprueba en las dos lecturas:
    # la de desarrollo, completa, y la ORDINARIA, que es la del proceso de la aplicación y sigue sin abrir.
    # *[2026-12-31, `TD-896`: la condición del LINAJE se lee en vez de afirmarse, igual y por lo mismo que
    # `test_phase3_case_trajectories.test_p3`. La adaptación de FD-A5-PROMO-01 fijó «con la Enmienda 5 promovida no
    # falla ninguna», y eso vale mientras la cabeza del linaje esté certificada: hoy la Enmienda 7 está abierta y es
    # `CANDIDATE`, de modo que `phase2_digest` falla **por diseño** (FD-A7 re-ligó las concesiones sin tocar la
    # condición `certified` de la compuerta). Lo que esta línea protege --que la cadena MIDE la compuerta sin abrirla,
    # que la aplicación no abre ninguna autoridad y que medirla no deja una bandera puesta-- se comprueba igual, y la
    # única condición que puede fallar con la configuración de desarrollo es la del linaje: cualquier otra la pone
    # roja nombrándola.]*
    failed = [name for name, value in gate["conditions"].items() if not value]
    assert set(failed) <= {"phase2_digest"}, f"con la configuración de desarrollo sólo puede faltar el linaje: {failed}"
    assert gate["conditions_in_all"] == 10
    assert gate["conditions_that_hold"] == 10 - len(failed)
    ordinary = gate["with_the_ordinary_configuration"]
    assert ordinary["opens"] is False
    # la del linaje es la misma en las dos lecturas: ninguna bandera del operador la arregla
    assert ("phase2_digest" in ordinary["the_ones_that_fail"]) is ("phase2_digest" in failed), ordinary
    if not failed:
        assert not any("not a certified member of the core lineage" in reason for reason in gate["reasons"])
    assert dict(__import__("os").environ) == before, "medir la compuerta no deja ninguna bandera puesta"


# == eslabón 6 · el Management Trace ================================================================================
def test_l6_the_record_reads_its_own_events_and_carries_no_model_claim():
    for built in CHAINS.values():
        measured = _link(built, 6)["measured"]
        assert measured["reads_the_same_events"] is True
        assert measured["problems"] == [] and measured["model_claims"] == []
        assert measured["profile"] == ct.NO_PROFILE.id
        assert measured["turns"] == len(built["played"]["events"])
        # sin perfil no hay ni un solo CAMPO con procedencia MODEL_DERIVED en todo el registro (la palabra sí
        # aparece una vez: en la leyenda que explica las cinco clases, que es la leyenda y no un valor)
        assert _fields_with_provenance(built["trace"], ct.MODEL_DERIVED) == []
        assert built["trace"]["provenance_legend"][ct.MODEL_DERIVED]


def test_l6_control_an_altered_event_is_no_longer_the_evidence_of_this_record():
    """Control negativo: la representación está ligada a la evidencia que leyó."""
    events = [dict(event) for event in EDEMA["played"]["events"]]
    assert ct.reads_the_same_events(EDEMA["trace"], events) is True
    tampered = [dict(events[0], learner_input="otra cosa")] + events[1:]
    assert ct.reads_the_same_events(EDEMA["trace"], tampered) is False


def test_l6_the_chain_is_deterministic():
    again = e2e.chain(e2e.EDEMA, programme=PROGRAMME)
    assert again["trace"]["trace_digest"] == EDEMA["trace"]["trace_digest"]
    assert ct.canonical(again["played"]["events"]) == ct.canonical(EDEMA["played"]["events"])
    assert ct.canonical(again["feedback"]) == ct.canonical(EDEMA["feedback"])
    assert EDEMA["deterministic"] == {"model_calls": 0, "random": False, "clock": False, "seed": e2e.SEED}


# == eslabón 7 · la retroalimentación formativa =====================================================================
def test_l7_the_feedback_is_evidence_and_a_reading_and_never_a_judgment():
    for built in CHAINS.values():
        feedback = built["feedback"]
        assert feedback["competency"] == built["competency"]
        assert feedback["trace_digest"] == built["trace"]["trace_digest"], "ligada al registro que leyó"
        assert feedback["approval"] == cb.PROPOSED
        assert e2e.judgment_problems(feedback) == []
        assert e2e.total_problems(feedback) == []
        assert feedback["entries"], "una entrada por comportamiento"
        for entry in feedback["entries"]:
            assert entry["state"] in cb.STATES
            assert entry["meaning"] == cb.STATE_MEANING[entry["state"]], "el significado es el del repositorio"
            assert entry["says"] == e2e.SAYS[entry["state"]]
            for row in entry["evidence"]:
                assert row["path"] in entry["reads"]
                assert row["provenance"] in ct.PROVENANCE
                assert row["step"] in [step["n"] for step in built["trace"]["steps"]]


def test_l7_control_the_guard_bites_on_a_judgment_and_never_on_the_resident():
    """Control negativo del eslabón 7, en las dos direcciones que importan."""
    feedback = json.loads(json.dumps(EDEMA["feedback"]))
    feedback["entries"][0]["says"] = "El desempeño fue satisfactorio y la conducta, correcta."
    problems = e2e.judgment_problems(feedback)
    assert {item["word"] for item in problems} >= {"satisfactori", "correct"}
    # y lo CITADO no se vigila: las palabras del residente son suyas
    quoted = json.loads(json.dumps(EDEMA["feedback"]))
    quoted["entries"][0]["evidence"] = [{"path": "priority", "provenance": ct.RESIDENT_EXPRESSED,
                                         "step": 1, "quoted": "creo que mi lectura fue incorrecta"}]
    quoted["entries"][0]["behavior"] = "Justifies the priority, in consideration of a satisfactory alternative."
    assert e2e.judgment_problems(quoted) == []
    # y un total con un número tampoco pasa
    with_total = json.loads(json.dumps(EDEMA["feedback"]))
    with_total["puntaje_global"] = 3
    assert e2e.total_problems(with_total) == [{"path": "puntaje_global", "value": 3}]


def test_l7_control_the_feedback_is_not_offered_while_the_framework_is_not_approved():
    """Control negativo: construirla es una cosa, ofrecérsela a alguien es otra, y la segunda no está concedida."""
    assert cr.approval_of(PROGRAMME) == cr.NOT_APPROVED
    assert cr.may_be_read_formatively(PROGRAMME) is False
    assert cr.may_assess_competence(PROGRAMME) is False
    for built in CHAINS.values():
        assert built["feedback"]["offered_to_anyone"] is False
        with pytest.raises(e2e.ChainError):
            e2e.formative_feedback(built["reading"], built["trace"], programme=PROGRAMME, offer=True)


def test_l7_an_opportunity_is_not_a_demonstration_and_an_absence_is_not_a_shortcoming():
    for built in CHAINS.values():
        text = " ".join(e2e.own_sentences(built["feedback"])).lower()
        assert "no demuestra desempeño" in text
        assert "no es desempeño insuficiente" in text
        assert "aquí no hay suma" in text, "ni suma, ni orden, ni comparación"
    # y los cuatro estados siguen siendo los del repositorio, ninguno un puntaje
    assert set(e2e.SAYS) == set(cb.STATES)


def test_l7_the_context_is_shown_beside_the_behavior_and_never_counted_as_it():
    entry = next(item for item in GI["feedback"]["entries"] if item["what_the_encounter_showed"])
    assert entry["evidence"], "el comportamiento tiene su propia evidencia"
    shown = {row["path"] for row in entry["what_the_encounter_showed"]}
    assert all(path.startswith("available_information.") for path in shown)
    assert shown.isdisjoint({row["path"] for row in entry["evidence"]})
    # la reflexión posterior es otra fuente y nunca se mezcla
    assert GI["feedback"]["reflection"]["source"] == cb.AFTER_THE_ENCOUNTER


# == la cadena persistida ===========================================================================================
def test_p1_the_three_layers_are_stored_once_each_and_bound_to_each_other(cohort):
    accounts, store, tokens = cohort
    said = e2e.persist(store, accounts, tokens[2], EDEMA)
    assert said["representation"]["events_digest"] == said["events_digest_of_the_attempt"], \
        "la representación es la lectura de los eventos de ESTE encuentro"
    assert said["idempotent"] is True and said["representations_stored"] == 1
    assert said["interpretation_is_bound_to_the_representation"] is True
    assert said["reads_the_same_events"] is True
    assert said["representation"]["version"] == ct.VERSION
    assert said["interpretation"]["framework_id"] == f"CURRICULUM::{EDEMA['competency']}"
    # y el intento vive bajo el reto de la propia competencia: la base rechaza uno por encima del año del residente
    with pytest.raises(AccountError):
        accounts.create_attempt(tokens[1], GI["competency"], {"presentation": "por encima de su año"})


def test_p2_control_an_unfinalized_encounter_stores_nothing(cohort):
    """Control negativo: la evidencia de un encuentro sin cerrar no es final, así que no se representa."""
    accounts, store, tokens = cohort
    token = tokens[2]
    attempt_id = accounts.create_attempt(token, EDEMA["competency"], {"presentation": "sin cerrar"})
    accounts.save_attempt(token, attempt_id,
                          {"schema_version": "mrs_attempt_v1",
                           "session": {"review_completed": False,
                                       "management_trace": list(EDEMA["played"]["events"])}},
                          status="active")
    with pytest.raises(TraceStoreError):
        store.record(token, attempt_id)
    assert store.representations(token, attempt_id) == []


def test_p3_control_a_framework_whose_document_nobody_verified_may_not_read_it(cohort):
    """Control negativo: Interna / Hospital Medicine sigue provisional y no lee la evidencia de ningún encuentro."""
    accounts, store, tokens = cohort
    token = tokens[2]
    said = e2e.persist(store, accounts, token, GI)
    provisional = cr.internal_hospital_medicine()
    assert cr.may_read_evidence(provisional) is False
    framework = cs.framework_from_declaration(
        {"id": "IM::SAMPLE-HM1", "label": "muestra de la prueba de adaptabilidad",
         "criteria": [{"id": "c1", "label": "prioridad", "question": "¿cuál?", "reads": ["priority"]}],
         "source": {"organization": "(to be supplied by the programme)",
                    "document": "Internal / Hospital Medicine — official document NOT yet obtained",
                    "document_state": cs.NOT_VERIFIED}})
    assert cs.may_read_evidence(framework) is False
    with pytest.raises(TraceStoreError):
        store.interpret(token, said["attempt_id"], framework)
    assert [item["framework_id"] for item in store.interpretations(token, said["attempt_id"])] == \
        [f"CURRICULUM::{GI['competency']}"]


# == el informe, el hallazgo y las fronteras ========================================================================
def test_r1_the_report_covers_both_sets_and_is_deterministic():
    first = e2e.report()
    assert first["sets"] == 2 and first["set_ids"] == [item.id for item in e2e.SETS]
    assert first["competencies"] == ["R1-04", "R2-01"]
    assert first["cases_played"] == ["gi_bleed_57m", "pulmonary_edema_58m"]
    assert first["every_record_reads_its_own_events"] is True
    assert first["no_record_carries_a_model_claim"] is True
    assert first["no_feedback_carries_a_judgment"] is True
    assert first["no_feedback_carries_a_total"] is True
    assert first["usable_with_residents"] is False
    # los cuatro estados del repositorio están declarados, y los que esta línea alcanza se dicen como son
    reached = {name for name, count in first["behavior_states_reached"].items() if count}
    assert reached == {cb.OBSERVED}, f"la cadena directa alcanza sólo este estado: {sorted(reached)}"
    assert set(first["behavior_states_reached"]) == set(cb.STATES)
    assert ct.canonical(first["chains"]) == ct.canonical(e2e.report()["chains"])


def test_r2_the_timing_field_carries_evidence_only_together_with_a_limitation():
    """El hallazgo material de esta línea, medido sobre el motor real y no afirmado."""
    probe = e2e.timing_evidence_probe()
    recognised, noted = probe["probes"]
    assert recognised["timing_in_the_record"] is None
    assert recognised["timing_provenance"] == ct.UNKNOWN
    assert recognised["advance_minutes"] == 20, "y aun así el reloj respetó los minutos que el residente nombró"
    assert recognised["limitations"] == []
    assert noted["timing_in_the_record"], "el otro texto sí llena el campo"
    assert noted["timing_provenance"] == ct.OBSERVED
    assert noted["limitations"] == ["unrecognized_order"], "y trae una limitación al mismo paso"
    # el campo es la lectura del ENCUENTRO, no las palabras del residente: las suyas están en la otra mitad
    for built in CHAINS.values():
        for step in built["trace"]["steps"]:
            assert step["reassessment"]["timing"]["value"] is None
            assert step["reassessment"]["resident"]["value"] != ct.NOT_EXPRESSED


def test_r3_nothing_of_this_line_reaches_a_screen_or_the_common_core():
    """Medido sobre el repositorio entero: ningún módulo del runtime importa estos dos archivos."""
    import ast
    import pathlib
    import re
    root = pathlib.Path(__file__).resolve().parent
    names = ("test_competency_e2e_chain", "test_phase3_competency_e2e")
    importers = []
    for path in sorted(root.glob("*.py")):
        if path.name.startswith("test_"):
            continue
        text = path.read_text(encoding="utf-8")
        if any(re.search(rf"\b(?:import|from)\s+{name}\b", text) for name in names):
            importers.append(path.name)
    assert importers == [], f"un módulo de la aplicación importa esta línea: {importers}"
    # y ninguno de los dos alcanza el núcleo común ni llama a ningún proveedor de IA
    for name in names:
        tree = ast.parse((root / f"{name}.py").read_text(encoding="utf-8"))
        imported = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported.update(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imported.add(node.module)
        assert not [item for item in imported if item.split(".")[0] == "clinical_core"], \
            f"{name} importa el núcleo común"
        for forbidden in ("anthropic", "openai", "ai_client", "ai_analysis", "llm"):
            assert not [item for item in imported if forbidden in item.lower()], \
                f"{name} importa {forbidden}"


def test_r4_the_chain_claims_nothing_it_did_not_measure():
    for built in CHAINS.values():
        assert built["approval"] == candidates.NOT_APPROVED
        assert built["state"] == e2e.PROPOSED
        assert built["usable_with_residents"] is False
        assert len(built["links"]) == 7 and [item["n"] for item in built["links"]] == list(range(1, 8))
        for link in built["links"]:
            assert link["not_demonstrated"], f"el eslabón {link['n']} dice qué quedó sin demostrar"
            assert link["module"], "y por qué módulo pasó"
    # las cuatro piezas que esta línea deja fuera del conjunto se nombran con su razón
    assert set(e2e.NOT_IN_THE_SET) == {item.id for item in candidates.CANDIDATES} - {
        e2e.EDEMA.candidate_id, e2e.GI.candidate_id}


# == los controles que hacen falsificables las aserciones de arriba ================================================
def test_c1_control_the_harness_names_no_observable_field_of_its_own():
    """La afirmación «el arnés no escribe fisiología» se mide: su código no nombra ni uno de esos campos."""
    import ast
    import pathlib
    import trace_phase0
    source = (pathlib.Path(__file__).resolve().parent / "test_competency_e2e_chain.py").read_text(encoding="utf-8")
    literals = {node.value for node in ast.walk(ast.parse(source))
                if isinstance(node, ast.Constant) and isinstance(node.value, str)}
    named = sorted(set(trace_phase0._VISIBLE) & literals)
    assert named == [], f"el arnés nombra campos observables: {named}"
    # y tampoco lleva un número que pudiera ser una constante vital: los únicos que hay son los siete números de
    # los eslabones, el 0 y el 1 de los índices, y la semilla
    numbers = sorted({node.value for node in ast.walk(ast.parse(source))
                      if isinstance(node, ast.Constant) and isinstance(node.value, (int, float))
                      and not isinstance(node.value, bool)})
    assert numbers == [0, 1, 2, 3, 4, 5, 6, 7, e2e.SEED], \
        f"el arnés lleva números que no son un eslabón, un índice ni la semilla: {numbers}"


def test_c2_control_the_seed_is_what_makes_the_chain_reproducible():
    """Control del determinismo: si la semilla no mandara, cambiarla no cambiaría nada y la igualdad sería vacía."""
    other = e2e.play(e2e.EDEMA.case_id, e2e.EDEMA.turns, seed=e2e.SEED + 1)
    same = e2e.play(e2e.EDEMA.case_id, e2e.EDEMA.turns, seed=e2e.SEED)
    assert ct.canonical(same["events"]) == ct.canonical(EDEMA["played"]["events"])
    assert ct.canonical(other["events"]) != ct.canonical(EDEMA["played"]["events"]), \
        "con otra semilla el encuentro es otro: la reproducibilidad no es una tautología"


def test_c3_control_the_offer_gate_opens_only_with_a_faculty_approval():
    """La otra dirección del control del eslabón 7: con una aprobación, la misma lectura sí se ofrece.

    El programa aprobado se construye AQUÍ, en memoria, para medir que la compuerta es real y no decorativa. No se
    aprueba ningún marco: nada de esto se guarda y `curricular_registry` sigue devolviendo `NOT_APPROVED`.
    """
    # 2026-12-22 (FD-CURR4-05, cierra `TD-251`): una aprobación se honra sólo CON la decisión que la concede, así
    # que el programa hipotético la lleva. El campo solo ya no basta, y eso se mide dos líneas más abajo.
    claim = {**PROGRAMME, "approval": cr.APPROVED_FOR_FORMATIVE_READING}
    assert cr.approval_of(claim) == cr.NOT_APPROVED, "un campo no es una decisión"
    hypothetical = {**claim, "approval_decision": {
        "decision_id": "HYPOTHETICAL", "decided_on": "2026-12-22", "decided_by": "esta prueba",
        "scope": PROGRAMME["program_id"], "grants": cr.APPROVED_FOR_FORMATIVE_READING,
        "evidence": {"program_id": PROGRAMME["program_id"], "audience": "nadie: es una medición",
                     "when_it_is_shown": "nunca"}}}
    assert cr.may_be_read_formatively(hypothetical) is True
    offered = e2e.formative_feedback(EDEMA["reading"], EDEMA["trace"], programme=hypothetical, offer=True)
    assert offered["offered_to_anyone"] is True
    assert offered["framework_approval"] == cr.APPROVED_FOR_FORMATIVE_READING
    assert e2e.judgment_problems(offered) == [] and e2e.total_problems(offered) == []
    # y el marco real sigue sin aprobar, aquí y después de esta prueba
    assert cr.approval_of(e2e.program()) == cr.NOT_APPROVED
    assert EDEMA["feedback"]["offered_to_anyone"] is False


def test_c4_control_a_total_is_about_a_number_and_never_about_a_word():
    """La guarda de los totales mide números bajo claves de total, no palabras: una y otra cosa son distintas."""
    assert e2e.total_problems({"puntaje": "no hay ninguno"}) == []
    assert e2e.total_problems({"puntaje": 0}) == [{"path": "puntaje", "value": 0}]
    assert e2e.total_problems({"entries": [{"nivel_alcanzado": 2}]}) == \
        [{"path": "entries[0].nivel_alcanzado", "value": 2}]
    assert e2e.total_problems({"step": 3}) == [], "un número de paso no es un total"


def test_c5_control_a_value_the_record_cannot_carry_is_a_failure_and_never_a_string():
    """Control del arnés: convertir calladamente un valor que el motor calculó sería cambiarlo."""
    entry = {"text": "x", "decision_time_min": 0, "response_time_min": 1, "executed": True,
             "observation_snapshot": {"minute": 1, "visible": {}}, "orders": [], "events": [],
             "limitations": [], "versions": {"code_version": object()}}
    with pytest.raises(e2e.ChainError):
        e2e._event(0, e2e.ResidentTurn(text="x"), entry, {})
    # y un turno bien formado sí se construye
    entry["versions"] = {"code_version": "abc"}
    built = e2e._event(0, e2e.ResidentTurn(text="x"), entry, {})
    assert built["learner_input"] == "x" and built["versions"]["code_version"] == "abc"
