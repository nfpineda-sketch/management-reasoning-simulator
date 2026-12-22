"""FD-E2E5-01: un encuentro COMPLETO de principio a fin, por las pantallas reales de la aplicación.

QUÉ FALTABA. `test_competency_e2e_chain.py`, `test_phase3_competency_e2e.py` y `test_runtime_authority_e2e.py`
cierran la cadena eslabón por eslabón sobre un encuentro real, con control negativo por eslabón. Pero el primero
dice de sí mismo, literal: «Ninguna lectura llega a una pantalla». Nadie había comprobado que **un residente
complete un encuentro entero a través de las pantallas reales y que el Management Trace aparezca después**.

QUÉ HACE ESTE MÓDULO. Conduce `app.py` con `AppTest` —la aplicación real, no un envoltorio— de punta a punta:

    1 la cuenta entra                 `AppTest.from_file(app.py)` con el token de sesión de la tienda real
    2 se le abre un encuentro         `curriculum_runtime.start_encounter` -> `AccountStore.create_attempt`
      y se REANUDA si vuelve          una sesión de navegador nueva, el botón «Resume encounter» de la página
    3 varias decisiones de manejo     tres, una por el formulario de razonamiento que la página pide y dos en
                                      texto libre, por el lector y el motor reales
    4 el encuentro se cierra          «Complete Encounter & Begin Review» y la revisión completa en pantalla
    5 el Trace se lee en DOS          residente: «My encounters», antes de cualquier puntaje
      pantallas reales                docente: «Resident activity and recorded evidence» -> el intento
    6 ligado a su evidencia           `events_digest`, y la escritura es idempotente

NO SE REIMPLEMENTA NADA. Cada eslabón pasa por el módulo que lo posee, y el encuentro lo juega el motor real con
el caso del banco `gi_bleed_57m`. Lo único que este módulo fija —y lo dice en vez de dejarlo descubrir— es la
elección curricular del reto (`assign_challenge`, el mismo patrón que `test_encounter_screen.py`), para que dos
corridas den el mismo encuentro; el resto es la aplicación tal como está publicada.

LO QUE SE COMPRUEBA QUE **NO** PASA. Que el residente vea un puntaje antes de tiempo; que leer el Trace escriba
algo (ni intento, ni revisión, ni objetivo, ni una fila nueva de representación); que aparezca un valor
`MODEL_DERIVED` en la pantalla; que alguna ruta del registro llame a un modelo de lenguaje —`openai.OpenAI` está
sustituido por un constructor que levanta, para todo el módulo—; que el estado del intento cambie por leerlo.

SOBRE DOS MOTORES. Todo esto corre sobre SQLite y, con `MRS_TEST_POSTGRES_URL` puesta, también sobre PostgreSQL,
que es el motor de un piloto desplegado: la reanudación depende de un índice único **parcial** y la persistencia
del Trace cruza una clave foránea, y ninguna de las dos se escribe igual en los dos motores.

NADA DE ESTO APRUEBA NADA. Es verificación: no cambia lo que ve el residente, no aprueba ningún marco, no amplía
ninguna autoridad, no inicia el piloto y no toca `clinical_core/`, el lector ni ningún registro sellado. Cuentas
sintéticas, sin red y sin credenciales.

POR QUÉ EL ARCHIVO SE LLAMA `test_*`. Por lo mismo que los otros arneses: el censo sellado de módulos raíz de la
aplicación y el aislamiento de la sombra excluyen ese prefijo, y esto es arnés de desarrollo que no importa
ningún módulo del runtime fuera de la propia aplicación bajo prueba.
"""
from __future__ import annotations

import json
import os
import time
import uuid
from copy import deepcopy
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import clinical_trace as ct
import clinical_trace_view as view
from account_store import AccountError, AccountStore
from clinical_trace_store import ClinicalTraceStore
from progress_store import ProgressStore

APP = str(Path(__file__).with_name("app.py"))

#: El caso del banco que este encuentro juega, fijado por `MRS_DEFAULT_VARIANT`.
CASE = "gi_bleed_57m"
#: El reto que se fija para que dos corridas den el mismo encuentro (ver el encabezado).
CHALLENGE = "R2-05"
#: El índice único parcial que sostiene la reanudación.
INDEX = "mrs_active_resident_attempt"

#: Palabras que un puntaje diría. La sala no las dice.
SCORE_WORDS = ("Satisfactory", "Needs improvement", "overall score", "percentile", "leaderboard", "ranked")

#: Las cuatro casillas que la página pide cuando retiene una orden.
HELD_FIELDS = {
    "What do you think is going on?": "Hypovolaemic shock from an upper gastrointestinal bleed.",
    "What do you expect to happen, or what are you trying to clarify?":
        "A higher blood pressure and a shorter capillary refill.",
    "What will you check, and when?": "Blood pressure, heart rate and capillary refill in five minutes.",
}

#: Las dos decisiones que se escriben en texto libre, con su razonamiento en la misma frase.
FREE_TEXT = (
    "My working model is ongoing upper gastrointestinal bleeding with hypovolaemia. My priority is oxygen "
    "delivery. Transfuse 1 unit of packed red blood cells now. I expect a higher haemoglobin and better "
    "perfusion. I will reassess blood pressure and capillary refill in 10 minutes.",
    "The bleeding is not controlled by volume alone. My priority is the source. Start pantoprazole 80 mg IV "
    "bolus now. I expect less acid-driven clot lysis. I will reassess haemoglobin and bleeding in 15 minutes.",
)

REVIEW_ANSWER = {
    "working_model_update": "The bleeding is ongoing and volume alone is not holding the pressure.",
    "priority_trigger": "A systolic pressure under 90 after a litre of crystalloid.",
    "alternative_action": "I would have transfused before the second litre of crystalloid.",
    "expected_response_reassessment": "A higher pressure; I would reassess pressure and refill in 10 minutes.",
}
COMPARISON_ANSWER = {
    "alignment": "We both put perfusion first and both treated the bleeding as ongoing.",
    "adjustment": "Next time I would call endoscopy earlier instead of waiting for the second unit.",
}
PLAN_ANSWER = {
    "cue": "Systolic pressure and capillary refill together.",
    "threshold": "Systolic under 90 after a litre of crystalloid.",
    "next_priority": "Definitive source control by endoscopy.",
    "alternative_action": "Transfuse before the second litre of crystalloid.",
    "expected_effect": "A higher pressure and a refill under three seconds.",
    "reassessment_plan": "Pressure, refill and haemoglobin at ten minutes.",
}


# -- el arnés ------------------------------------------------------------------------------------------------
class ReachedAModel(AssertionError):
    """Alguna ruta construyó un cliente de modelo de lenguaje. Para este módulo, eso es el defecto."""


@pytest.fixture(autouse=True)
def no_language_model(monkeypatch):
    """Ninguna ruta de este módulo puede construir un cliente de modelo. Ya no hay clave ni socket; esto cierra
    la tercera puerta, la de un cliente que se construya con una clave de otro origen."""
    import openai

    def refuse(*args, **kwargs):
        raise ReachedAModel("openai.OpenAI was constructed on a route of the deterministic record.")

    monkeypatch.setattr(openai, "OpenAI", refuse)
    return refuse


#: TD-457 (2026-12-22): los dos motores se parametrizan SIEMPRE, y el de PostgreSQL se omite en tiempo de
#: ejecución si el entorno no lo trae. Antes la lista se decidía al importar, leyendo `MRS_TEST_POSTGRES_URL`, y eso
#: hacía que el manifiesto y la corrida no coincidieran: la certificación integral 51116568346 corrió el fragmento 9
#: con **2 939 pruebas, 0 fallas y 0 errores** y quedó en rojo igual, con **8 inesperadas** -- las ocho
#: parametrizaciones `[postgres]` que la recolección del manifiesto, un subproceso aparte, no había visto. La
#: omisión nombra la variable a propósito: el ejecutor la cuenta como OMISIÓN POR CONFIGURACIÓN, de modo que una
#: corrida local sin PostgreSQL sigue sin ser satisfactoria y la certificación, que sí lo levanta, las ejecuta.
ENGINES = ("sqlite", "postgres")


@pytest.fixture(params=ENGINES)
def program(request, tmp_path, monkeypatch):
    """Un programa real: una cuenta de residente y una docente, el caso del banco, sin red y sin credenciales."""
    return _un_programa(request.param, tmp_path, monkeypatch, reto_fijo=True)


#: `TD-441`, y lo que medir el tramo real destapó. La semilla que `curriculum_runtime` saca de `secrets.randbelow`
#: resultó **irrelevante**: con el desempate por situaciones no vistas que `challenge_targeting.unmet` calcula, el
#: primer encuentro de un residente de tercer año recibe **siempre `R2-04`** —600 de 600 semillas probadas—, porque
#: ofrece 13 situaciones no vistas, el máximo de los ocho elegibles, y `_targeted` deja un solo candidato. Así que
#: aquí no hay nada que fijar: el tramo curricular es determinista por sí mismo.
#:
#: Lo que sí hay que cambiar es el CASO. `R2-04` admite `acs`, `pulmonary_embolism`, `bradycardia` y `trauma`, y
#: **no** `gi_bleed`: el caso que las nueve pruebas de arriba fijan no se puede abrir con el reto que el currículo
#: de verdad asigna. Por eso esta fixture fija uno de la familia que ese reto sí admite. Es exactamente el agujero
#: que `TD-441` describía: el arnés no sólo fijaba el reto, lo fijaba **a uno que el currículo no daría**.
RETO_DEL_CURRICULO = "R2-04"
CASO_DEL_RETO_DEL_CURRICULO = "acs_54m_inferior"


@pytest.fixture()
def programa_con_el_reto_real(tmp_path, monkeypatch):
    """`TD-441`: lo mismo que `program`, pero **sin** sustituir la elección curricular del reto, y con un caso del
    banco que el reto elegido admite. Sólo SQLite: lo que esta fixture añade es el tramo curricular, no el motor, y
    los dos motores ya están cubiertos por `program`."""
    programa = _un_programa("sqlite", tmp_path, monkeypatch, reto_fijo=False)
    monkeypatch.setenv("MRS_DEFAULT_VARIANT", CASO_DEL_RETO_DEL_CURRICULO)
    return programa


def _un_programa(motor, tmp_path, monkeypatch, *, reto_fijo):
    """El cuerpo de las dos fixtures. `reto_fijo` es la ÚNICA diferencia, y existe porque la elección curricular
    real toma su semilla de `secrets.randbelow`: fijarla es lo que hace que dos corridas den el mismo encuentro."""
    if motor == "postgres":
        if not str(os.environ.get("MRS_TEST_POSTGRES_URL", "")).startswith("postgres"):
            pytest.skip("MRS_TEST_POSTGRES_URL no está en el entorno: PostgreSQL lo levanta el ejecutor, no la prueba")
        url = os.environ["MRS_TEST_POSTGRES_URL"]
        import psycopg
        with psycopg.connect(url, autocommit=True) as connection:
            connection.execute("DROP SCHEMA public CASCADE")
            connection.execute("CREATE SCHEMA public")
        allow_sqlite = False
    else:
        url = f"sqlite:///{tmp_path / 'accounts.sqlite3'}"
        allow_sqlite = True
    AccountStore.forget_schemas()
    store = AccountStore(url, allow_sqlite=allow_sqlite)
    for name, value in (("MRS_AUTH_MODE", "accounts"), ("MRS_DATABASE_URL", url),
                        ("MRS_ALLOW_LOCAL_SQLITE", "true" if allow_sqlite else ""),
                        ("MRS_OFFLINE_CASES", "1"), ("MRS_DEFAULT_VARIANT", CASE)):
        monkeypatch.setenv(name, value)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    if reto_fijo:
        import curriculum_runtime
        monkeypatch.setattr(curriculum_runtime, "assign_challenge", lambda *a, **k: {
            "challenge_id": CHALLENGE, "reason": "e2e_fixture", "assignment_seed": 17,
            "competence_decision": "Not assessed automatically"})
    from resident_profile import ProfileStore
    people = {}
    for role, year in (("resident", 3), ("faculty", None)):
        with store._transaction(write=True) as connection:
            user_id = uuid.uuid4().hex
            store._execute(connection, "INSERT INTO mrs_users VALUES (?, ?, ?, ?, ?, 1, ?)",
                           (user_id, f"{role}_{user_id[:6]}", "unused-fixture-hash", role, year, int(time.time())))
            token = store._new_session(connection, user_id)
        ProfileStore(store).decline(token)            # el acuerdo de fotografía, respondido como lo haría alguien
        people[role] = {"token": token, "id": user_id}
    return store, people, motor


def open_app(token, timeout=180):
    """Una sesión de navegador nueva para esa cuenta: lo que ocurre cuando alguien vuelve a entrar."""
    at = AppTest.from_file(APP, default_timeout=timeout)
    at.session_state["_account_token"] = token
    at.run()
    assert not at.exception, [str(item.value)[:400] for item in at.exception]
    return at


def widget(elements, label):
    return next(item for item in elements if item.label == label)


def text_of(at):
    parts = []
    for kind in ("title", "header", "subheader", "markdown", "caption", "info", "success", "warning", "error"):
        parts += [str(getattr(item, "value", "")) for item in getattr(at, kind)]
    parts += [str(item.label) for item in at.expander]
    return " ".join(parts)


def send(at, text):
    widget(at.text_area, "Enter your clinical reasoning and/or actions").set_value(text)
    widget(at.button, "Send").click().run()
    assert not at.exception, [str(item.value)[:400] for item in at.exception]


def begin(at):
    widget(at.button, "Begin Encounter").click().run()
    assert not at.exception, [str(item.value)[:400] for item in at.exception]
    assert at.session_state["state"]["encounter_spec"]["variant_id"] == CASE
    return at.session_state["_attempt_id"]


def three_decisions(at):
    """Tres decisiones de manejo: la primera con el razonamiento DONDE LA PÁGINA LO PIDE, dos en texto libre."""
    send(at, "Give 500 mL normal saline IV now.")
    assert at.session_state["pending_reasoning"], "la página tiene que pedir el razonamiento de una orden sola"
    for label, answer in HELD_FIELDS.items():
        widget(at.text_area, label).set_value(answer)
    widget(at.button, "Complete reasoning & execute held order").click().run()
    assert not at.exception, [str(item.value)[:400] for item in at.exception]
    assert not at.session_state["pending_reasoning"]
    for text in FREE_TEXT:
        send(at, text)
    return deepcopy(at.session_state["management_trace"])


def close_and_review(at):
    """El cierre por la página: el encuentro, los dos puntos de revisión, la comparación y el plan."""
    widget(at.button, "Complete Encounter & Begin Review").click().run()
    if any(item.label == "Finish now" for item in at.button):
        widget(at.button, "Finish now").click().run()
    assert not at.exception, [str(item.value)[:400] for item in at.exception]
    assert at.session_state["encounter_ended"]
    prompts = [item["review_id"] for item in at.session_state["review_prompts"]]
    assert len(prompts) >= 2, prompts
    for index, review_id in enumerate(prompts):
        if index:
            widget(at.button, "Next decision").click().run()
        for field, answer in REVIEW_ANSWER.items():
            at.text_area(key=f"decision_review__{review_id}__{field}").set_value(answer)
        widget(at.button, "Save my answer").click().run()
        assert not at.exception, [str(item.value)[:400] for item in at.exception]
    widget(at.button, "Lock Decision Review & Reveal Expert Comparison").click().run()
    assert not at.exception, [str(item.value)[:400] for item in at.exception]
    for index, review_id in enumerate(prompts):
        if index:
            widget(at.button, "Next comparison").click().run()
        for field, answer in COMPARISON_ANSWER.items():
            at.text_area(key=f"expert_comparison__{review_id}__{field}").set_value(answer)
        widget(at.button, "Save my answer").click().run()
        assert not at.exception, [str(item.value)[:400] for item in at.exception]
    widget(at.button, "3 · Adaptation Plan").click().run()
    for field, answer in PLAN_ANSWER.items():
        at.text_area(key=f"adaptation_plan__{field}").set_value(answer)
    widget(at.button, "Save my answer").click().run()
    assert not at.exception, [str(item.value)[:400] for item in at.exception]
    assert at.session_state["review_completed"]


def completed_encounter(store, people):
    """El encuentro entero, por las pantallas: devuelve el identificador del intento cerrado."""
    token = people["resident"]["token"]
    at = open_app(token)
    attempt_id = begin(at)
    trace = three_decisions(at)
    close_and_review(at)
    record = store.get_attempt(token, attempt_id)
    assert record["status"] == "completed", record["status"]
    assert len(trace) == 3, len(trace)
    return attempt_id


def attempt_rows(store, user_id):
    with store._transaction() as connection:
        rows = store._execute(connection, """SELECT id, status, is_sandbox FROM mrs_attempts
            WHERE user_id = ? ORDER BY created_at, id""", (user_id,)).fetchall()
    return [(row["id"], row["status"], int(row["is_sandbox"])) for row in rows]


def faculty_attempt_screen(store, people, attempt_id):
    """La pantalla real del intento: el panel docente, el selector de encuentro y el intento elegido."""
    at = open_app(people["faculty"]["token"])
    selector = next(item for item in at.selectbox
                    if str(item.key or "").startswith("_faculty_encounter_"))
    # `options` llega ya formateada (el selector lleva `format_func`); el valor crudo es el identificador.
    assert len(selector.options) == 1, selector.options
    if selector.value != attempt_id:
        selector.set_value(attempt_id).run()
        assert not at.exception, [str(item.value)[:400] for item in at.exception]
    assert at.session_state["_faculty_encounter_" + people["faculty"]["id"]] == attempt_id
    return at


# -- 1 y 2 · la cuenta entra, el encuentro se abre, y vuelve a entrar ------------------------------------------
def test_e1_the_account_enters_and_exactly_one_encounter_is_opened(program):
    """El primer eslabón: la cuenta entra en la aplicación real y la página le abre UN encuentro."""
    store, people, _engine = program
    token, user_id = people["resident"]["token"], people["resident"]["id"]
    at = open_app(token)
    assert not attempt_rows(store, user_id), "antes de empezar no hay ningún intento"
    assert any(item.label == "Begin Encounter" for item in at.button)
    attempt_id = begin(at)
    assert attempt_rows(store, user_id) == [(attempt_id, "active", 0)]
    assert at.session_state["_attempt_status"] == "active"
    assert not at.sidebar.children, "dentro de la sala la barra lateral no se dibuja"


def test_e2_coming_back_resumes_the_same_encounter_and_writes_no_second_row(program):
    """La reparación de hoy, en la página: una sesión de navegador nueva reanuda el MISMO intento."""
    store, people, _engine = program
    token, user_id = people["resident"]["token"], people["resident"]["id"]
    at = open_app(token)
    attempt_id = begin(at)
    send(at, FREE_TEXT[0])
    minute, turns = at.session_state["state"]["sim_time"], len(at.session_state["management_trace"])
    assert minute > 0 and turns == 1
    again = open_app(token)
    assert any(item.label == "Resume encounter" for item in again.button), \
        "la página tiene que ofrecer reanudar, no abrir otro encuentro"
    assert not any(item.label == "Begin Encounter" for item in again.button)
    widget(again.button, "Resume encounter").click().run()
    assert not again.exception, [str(item.value)[:400] for item in again.exception]
    assert again.session_state["_attempt_id"] == attempt_id
    assert again.session_state["state"]["sim_time"] == minute
    assert len(again.session_state["management_trace"]) == turns
    assert attempt_rows(store, user_id) == [(attempt_id, "active", 0)], "reanudar no escribe una fila más"


def test_e3_control_a_closed_encounter_is_not_resumed_and_the_next_one_is_new(program):
    """Control negativo de `test_e2`: sin él, la prueba pasaría con una página que reanudara siempre."""
    store, people, _engine = program
    token, user_id = people["resident"]["token"], people["resident"]["id"]
    first = completed_encounter(store, people)
    again = open_app(token)
    assert any(item.label == "Begin Encounter" for item in again.button)
    assert not any(item.label == "Resume encounter" for item in again.button)
    second = begin(again)
    assert second != first
    assert attempt_rows(store, user_id) == [(first, "completed", 0), (second, "active", 0)]


def test_e4_the_first_barrier_holds_and_the_page_never_reaches_the_second(program):
    """Las dos barreras, medidas donde el encargo las pide: en la página.

    * **Primera barrera**, `mrs_active_resident_attempt`: en una base nueva el segundo intento activo de un
      residente **no se puede escribir**, así que el estado del que habría que elegir no existe.
    * **Segunda barrera**, la negativa de `create_attempt`: existe y la tienda la ejerce, pero **la página no la
      alcanza por el camino de la reanudación**. `curriculum_runtime.render_dashboard` elige el activo con
      `next((a for a in own if a["status"] == "active"), None)` sobre `list_attempts`, que ordena por
      `updated_at DESC, id`, y lo reanuda sin pasar por `create_attempt`. Con dos activos —el estado que sólo
      una base anterior al ciclo 10, sin el índice, alcanza— la página reanuda **el más recientemente
      actualizado**, en silencio, con otro criterio de desempate que el de la tienda (`created_at, id`).

    Esto se mide, no se repara: cambiarlo altera lo que ve el residente en un estado que no debería existir, y
    es decisión docente (`TD-440`, FD-E2E5-05).
    """
    store, people, _engine = program
    token, user_id = people["resident"]["token"], people["resident"]["id"]
    at = open_app(token)
    attempt_id = begin(at)
    live = store.get_attempt(token, attempt_id)

    # Primera barrera: el segundo activo no se escribe.
    with pytest.raises(AccountError):
        with store._transaction(write=True) as connection:
            store._execute(connection, """INSERT INTO mrs_attempts
                (id, user_id, challenge_id, encounter_json, payload_json, status, is_sandbox, created_at,
                 updated_at) VALUES (?, ?, ?, ?, '{}', 'active', 0, ?, ?)""",
                ("b" * 32, user_id, CHALLENGE, json.dumps(live["encounter"]), 10, 10))
    assert attempt_rows(store, user_id) == [(attempt_id, "active", 0)]

    # La puerta documentada: una base a la que `store_integrity.enforce` dejó sin el índice. El segundo activo se
    # escribe MÁS NUEVO en los dos relojes, para que los dos criterios no coincidan: el de la tienda
    # (`created_at, id`) nombra primero al real, y el de la página (`updated_at DESC, id`) al otro.
    later = int(time.time()) + 600
    with store._transaction(write=True) as connection:
        store._execute(connection, f"DROP INDEX IF EXISTS {INDEX}")
        store._execute(connection, """INSERT INTO mrs_attempts
            (id, user_id, challenge_id, encounter_json, payload_json, status, is_sandbox, created_at, updated_at)
            VALUES (?, ?, ?, ?, '{}', 'active', 0, ?, ?)""",
            ("b" * 32, user_id, CHALLENGE, json.dumps(live["encounter"]), later, later))
    assert len(attempt_rows(store, user_id)) == 2
    assert attempt_rows(store, user_id)[0][0] == attempt_id, "el criterio de la tienda nombra primero al real"

    # La tienda no elige: avisa. La página no pasa por aquí, y por eso nunca ve esta negativa.
    with pytest.raises(AccountError) as refusal:
        store.create_attempt(token, CHALLENGE, live["encounter"])
    assert "more than one open encounter" in str(refusal.value)

    again = open_app(token)
    widget(again.button, "Resume encounter").click().run()
    assert not again.exception, [str(item.value)[:400] for item in again.exception]
    assert again.session_state["_attempt_id"] == "b" * 32, \
        "medido: la página reanuda el activo más recientemente ACTUALIZADO, no el que la tienda nombra primero"
    assert "more than one open encounter" not in text_of(again), \
        "medido: la página no dice nada del invariante roto"
    assert len(attempt_rows(store, user_id)) == 2, "y no escribe un tercero"


# -- 3, 4 y 6 · las decisiones, el cierre, y el registro ligado a su evidencia ----------------------------------
def test_e5_several_decisions_with_their_reasoning_close_the_encounter_and_keep_the_record(program):
    """Los eslabones del medio: tres decisiones con su razonamiento escrito, el cierre, y la representación."""
    store, people, _engine = program
    token = people["resident"]["token"]
    at = open_app(token)
    attempt_id = begin(at)
    trace = three_decisions(at)

    # Lo que el residente escribió está en el registro del encuentro, con el origen que la página le dio.
    assert [item["decision_time_min"] for item in trace] == sorted(item["decision_time_min"] for item in trace)
    first = trace[0]["reasoning"]
    assert first["problem_representation"].startswith("Hypovolaemic shock")
    assert first["slot_provenance"]["problem_representation"] == "completed", first["slot_provenance"]
    stated = trace[1]["reasoning"]
    assert stated["slot_provenance"]["expected_effect"] == "stated", stated["slot_provenance"]
    assert all(item["execution_status"] == "executed" for item in trace), [i["execution_status"] for i in trace]

    # Y la sala no dijo nada que un puntaje diría.
    room = text_of(at)
    for word in SCORE_WORDS:
        assert word not in room, word

    close_and_review(at)
    record = store.get_attempt(token, attempt_id)
    assert record["status"] == "completed"
    assert (record["payload"]["session"]["review_completed"]) is True
    # Y la página de la revisión, ya completa, tampoco dice nada que un puntaje diría.
    for word in SCORE_WORDS:
        assert word not in text_of(at), word

    # La representación quedó guardada al cerrar, y está LIGADA a la evidencia de este encuentro.
    kept = ClinicalTraceStore(store).for_this_encounter(token, attempt_id)
    assert kept is not None, "la representación tiene que quedar guardada cuando la evidencia es final"
    assert kept["events_digest"] == ct.digest([dict(e) for e in view.events_of(record)])
    assert kept["trace_digest"] == view.trace_of(record)["trace_digest"]
    assert kept["version"] == ct.VERSION
    assert kept["supersedes"] is None
    # Mordida del lazo: otra evidencia da otro digesto, así que el enlace no es decorativo.
    mutated = [dict(e) for e in view.events_of(record)]
    mutated[0]["learner_input"] = mutated[0]["learner_input"] + " (otra cosa)"
    assert ct.digest(mutated) != kept["events_digest"]


# -- 5 · las dos pantallas reales -------------------------------------------------------------------------------
def test_e6_the_resident_reads_the_record_in_my_encounters_before_any_score(program):
    """La pantalla del residente: el Trace está, antes de cualquier puntaje, y con sus propias palabras."""
    store, people, _engine = program
    token = people["resident"]["token"]
    attempt_id = completed_encounter(store, people)
    at = open_app(token)
    widget(at.sidebar.radio, "Navigation").set_value("My encounters").run()
    assert not at.exception, [str(item.value)[:400] for item in at.exception]
    page = text_of(at)

    assert view.NOTICE[:60] in page, "el registro tiene que estar en la página del residente"
    assert "It is not an AI analysis" in page
    labels = [item.label for item in at.expander]
    assert [label for label in labels if label.startswith("Decision ")] == \
        ["Decision 1 · minute 0", "Decision 2 · minute 5", "Decision 3 · minute 15"], labels
    # Antes de cualquier puntaje: el Trace es la sección 1 y la rúbrica la 3, en ese orden en la página.
    assert page.index("1 · Management Trace") < page.index("3 · Management reasoning rubric")
    assert "Read it before any score" in page
    assert "No confirmed rubric assessment yet" in page
    assert "No observation has been recorded for this encounter yet" in page
    # Y sus propias palabras, como se guardaron.
    assert HELD_FIELDS["What do you expect to happen, or what are you trying to clarify?"].rstrip(".") in page

    # La aplicación lee SIN perfil, así que ningún valor del registro es del modelo.
    record = store.get_attempt(token, attempt_id)
    trace = view.trace_of(record)
    assert view.PROFILE is ct.NO_PROFILE
    assert trace["encounter"]["profile"]["value"] == "NONE"
    assert all(step["expected_by_model"]["value"] is None for step in trace["steps"])
    assert ct.MODEL_DERIVED not in page, "ninguna procedencia del modelo llega a la pantalla"
    assert "What the declared model represents" not in page, \
        "sin perfil declarado no hay nada del modelo que mostrar"


def test_e7_the_faculty_reads_the_same_record_on_the_attempt_and_reading_records_nothing(program):
    """La pantalla docente del intento, por la aplicación real; y leerla no registra nada."""
    store, people, _engine = program
    resident, faculty = people["resident"], people["faculty"]
    attempt_id = completed_encounter(store, people)

    before = store.get_attempt(resident["token"], attempt_id)
    goals_before = ProgressStore(store).get_progress(faculty["token"], resident["id"])["objectives"]
    rows_before = len(ClinicalTraceStore(store).representations(resident["token"], attempt_id))

    at = faculty_attempt_screen(store, people, attempt_id)
    labels = [item.label for item in at.expander]
    assert "Read the recorded Management Trace" in labels, labels
    page = text_of(at)
    assert view.FACULTY_NOTE[:40] in page, "la pantalla docente muestra el MISMO registro"
    assert "Where each line of this record comes from" in labels
    assert [label for label in labels if label.startswith("Decision ")] == \
        ["Decision 1 · minute 0", "Decision 2 · minute 5", "Decision 3 · minute 15"], labels
    # Tampoco la pantalla docente, que es la que mostraría un perfil declarado, muestra nada del modelo.
    assert "What the declared model represents" not in page, (view.PROFILE, "la aplicación lee con NO_PROFILE")
    assert ct.MODEL_DERIVED not in page

    after = store.get_attempt(resident["token"], attempt_id)
    assert after == before, "leer no cambia el intento: ni estado, ni revisión, ni carga"
    assert json.dumps(ProgressStore(store).get_progress(faculty["token"], resident["id"])["objectives"],
                      sort_keys=True) == json.dumps(goals_before, sort_keys=True)
    assert len(ClinicalTraceStore(store).representations(resident["token"], attempt_id)) == rows_before
    assert rows_before == 1
    # Y ninguna lectura curricular: la capa C no se escribe desde una pantalla (FD-CT-21, FD-E4).
    assert ClinicalTraceStore(store).interpretations(resident["token"], attempt_id) == []


def test_e8_the_same_record_is_read_twice_and_no_second_row_is_written(program):
    """La escritura es idempotente, y una versión nueva es una SUCESORA, nunca una corrección."""
    store, people, _engine = program
    token = people["resident"]["token"]
    attempt_id = completed_encounter(store, people)
    trace_store = ClinicalTraceStore(store)
    kept = trace_store.for_this_encounter(token, attempt_id)

    # Dos lecturas más por las dos pantallas: ninguna escribe.
    at = open_app(token)
    widget(at.sidebar.radio, "Navigation").set_value("My encounters").run()
    assert not at.exception
    faculty_attempt_screen(store, people, attempt_id)
    assert len(trace_store.representations(token, attempt_id)) == 1

    # Y pedir la representación otra vez devuelve la guardada, con los mismos bytes.
    again = trace_store.record(token, attempt_id)
    assert again["trace_digest"] == kept["trace_digest"]
    assert again["created_at"] == kept["created_at"]
    assert len(trace_store.representations(token, attempt_id)) == 1

    # Y el enlace con la evidencia no es decorativo: si los eventos del intento ya no son los que esa lectura
    # leyó, la guardada deja de ofrecerse como la de ESTE encuentro, y la pantalla deja de decir que la hay.
    record = store.get_attempt(token, attempt_id)
    payload = deepcopy(record["payload"])
    payload["session"]["management_trace"][0]["learner_input"] += " (otra cosa)"
    with store._transaction(write=True) as connection:
        store._execute(connection, "UPDATE mrs_attempts SET payload_json = ? WHERE id = ?",
                       (json.dumps(payload), attempt_id))
    assert trace_store.for_this_encounter(token, attempt_id) is None, \
        "una lectura de otra evidencia no es la de este encuentro"
    assert len(trace_store.representations(token, attempt_id)) == 1, "y nada se reescribió"
    tampered = open_app(token)
    widget(tampered.sidebar.radio, "Navigation").set_value("My encounters").run()
    assert not tampered.exception, [str(item.value)[:400] for item in tampered.exception]
    page = text_of(tampered)
    assert view.NOTICE[:60] in page, "el registro se sigue leyendo en vivo"
    assert "This is the record kept with the encounter when it closed." not in page


def test_e9_control_the_language_model_guard_of_this_module_actually_fires(no_language_model):
    """Control positivo: sin él, «ninguna ruta llamó a un modelo» sólo diría que el parche no se usó."""
    import openai
    with pytest.raises(ReachedAModel):
        openai.OpenAI(api_key="not-a-key")
    assert openai.OpenAI is no_language_model


# -- 10 · el único tramo que este arnés no ejercitaba: la elección curricular del reto (`TD-441`) ------------------
def test_e10_the_curriculum_itself_assigns_the_challenge_and_the_attempt_records_it(programa_con_el_reto_real):
    """`TD-441`. Las nueve pruebas de arriba sustituyen `assign_challenge` por una que devuelve siempre el mismo
    reto, porque la real toma su semilla de `secrets.randbelow` y el reto grabado cambiaría en cada corrida. Esta lo
    deja en su sitio: el currículo elige de verdad y la prueba comprueba **que el reto es uno de los elegibles y por
    qué**, no cuál. Lo que se afirma es la FORMA de la asignación, nunca un valor: fijar el valor exigiría fijar la
    semilla, que es justo lo que esta prueba existe para no hacer."""
    import curriculum
    store, people, _engine = programa_con_el_reto_real
    token, user_id = people["resident"]["token"], people["resident"]["id"]
    at = open_app(token)
    widget(at.button, "Begin Encounter").click().run()
    assert not at.exception, [str(item.value)[:400] for item in at.exception]
    attempt_id = at.session_state["_attempt_id"]
    assert attempt_rows(store, user_id) == [(attempt_id, "active", 0)]
    assert at.session_state["state"]["encounter_spec"]["variant_id"] == CASO_DEL_RETO_DEL_CURRICULO

    elegibles = curriculum.assignable_challenges(3)         # el residente de la fixture es de tercer año
    assert len(elegibles) == 8 and RETO_DEL_CURRICULO in elegibles, sorted(elegibles)
    # Lo que el currículo REAL elige, calculado aparte con su propio desempate y comparado con lo que se grabó.
    import challenge_targeting
    esperado = curriculum.assign_challenge(3, [], 0, challenge_targeting.unmet([], curriculum.CHALLENGES))
    assert esperado["challenge_id"] == RETO_DEL_CURRICULO, esperado
    assert esperado["reason"] == "initial_exposure", esperado      # primer intento: exposición inicial
    assert esperado["targeting"] == "unmet_situations", esperado   # y el desempate es el que decide, no la semilla
    assert esperado["curriculum_version"] == curriculum.CURRICULUM_VERSION
    # El reto queda EN LA FILA del intento, que es de donde se lee después.
    with store._transaction() as connection:
        filas = store._execute(connection, "SELECT challenge_id FROM mrs_attempts WHERE id = ?",
                               (attempt_id,)).fetchall()
    grabado = [fila["challenge_id"] for fila in filas]
    assert grabado == [RETO_DEL_CURRICULO], (grabado, RETO_DEL_CURRICULO)
    # Control de que la sustitución del arnés está DE VERDAD fuera: el reto que fijaba a mano no es éste, y su
    # motivo, `e2e_fixture`, no lo emite el currículo nunca.
    assert CHALLENGE != RETO_DEL_CURRICULO and esperado["reason"] != "e2e_fixture"
