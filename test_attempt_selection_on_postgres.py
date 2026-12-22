"""Creación, reanudación, persistencia e integridad del Management Trace sobre PostgreSQL (mandato del 2026-12-22).

`test_attempt_selection.py` comprueba la reparación de `create_attempt` sobre SQLite, que es donde corre el
desarrollo. El mandato pide verificarla **en PostgreSQL**, que es el motor de un piloto desplegado, y por cuatro
cosas distintas: creación, reanudación, persistencia e integridad del Management Trace. Son cuatro porque en
PostgreSQL pueden fallar por separado:

* la **creación** usa `pg_advisory_xact_lock` en vez de `BEGIN IMMEDIATE`, así que el camino de escritura no es el
  mismo que el de SQLite;
* la **reanudación** depende del índice único parcial `mrs_active_resident_attempt`, y un índice parcial no se
  escribe igual en los dos motores;
* la **persistencia** es lo único que estas pruebas pueden comprobar de verdad y SQLite no: que otra instancia de
  la tienda, con otra conexión, lee lo mismo;
* la **integridad del Trace** cruza las dos tablas por clave foránea (`mrs_trace_representations.attempt_id`
  referencia `mrs_attempts(id)`), de modo que un intento mal elegido rompería la representación, no sólo la página.

Corre sólo con `MRS_TEST_POSTGRES_URL` apuntando a una base desechable: cada prueba recrea el esquema `public`.
"""
from __future__ import annotations

import os
import time
import uuid

import pytest

import store_integrity
from account_store import AccountError, AccountStore
from clinical_trace_store import ClinicalTraceStore

URL = os.environ.get("MRS_TEST_POSTGRES_URL", "")
pytestmark = pytest.mark.skipif(not URL.startswith("postgres"), reason="MRS_TEST_POSTGRES_URL is not set")

ENCUENTRO = {"case_id": "CE-prueba", "variant": "gi_bleed_57m"}
INDICE = "mrs_active_resident_attempt"
EVENTOS = [
    {"trace_schema": "management_trace_v1", "decision_time_min": 0, "response_time_min": 5,
     "learner_input": "Give 250 mL of crystalloid and reassess perfusion in five minutes.",
     "reasoning": {"problem_representation": "Hypoperfusion with a tachycardia the findings explain.",
                   "management_priority": "Restore perfusion first.",
                   "expected_effect": "I expect the heart rate to fall.",
                   "reassessment_target": "Refill and heart rate in five minutes.",
                   "slot_provenance": {"problem_representation": "stated", "management_priority": "stated",
                                       "expected_effect": "stated", "reassessment_target": "stated"}},
     "execution_status": "executed",
     "state_before": {"observable": {"sbp": 88, "hr": 124, "crt": 4}},
     "state_after": {"observable": {"sbp": 96, "hr": 112, "crt": 3}}},
]


def _crudo(sql, parametros=()):
    import psycopg
    with psycopg.connect(URL, autocommit=True) as conexion:
        cursor = conexion.execute(sql, parametros)
        return cursor.fetchall() if cursor.description else None


def _tienda() -> AccountStore:
    """Otra instancia sobre la MISMA base: es lo que hace un proceso nuevo de la aplicación."""
    AccountStore.forget_schemas()
    return AccountStore(URL)


@pytest.fixture
def base():
    _crudo("DROP SCHEMA public CASCADE")
    _crudo("CREATE SCHEMA public")
    tienda = _tienda()
    with tienda._transaction(write=True) as conexion:
        user_id = uuid.uuid4().hex
        tienda._execute(conexion, "INSERT INTO mrs_users VALUES (?, ?, ?, ?, ?, 1, ?)",
                        (user_id, "resident_test", "unused-fixture-hash", "resident", 3, int(time.time())))
        token = tienda._new_session(conexion, user_id)
    return tienda, token, user_id


def _insertar(tienda: AccountStore, user_id: str, creado: int, *, estado: str = "active", sandbox: int = 0) -> str:
    attempt_id = uuid.uuid4().hex
    with tienda._transaction(write=True) as conexion:
        tienda._execute(conexion, """INSERT INTO mrs_attempts
            (id, user_id, challenge_id, encounter_json, payload_json, status, is_sandbox, created_at, updated_at)
            VALUES (?, ?, 'R2-01', '{}', '{}', ?, ?, ?, ?)""",
            (attempt_id, user_id, estado, sandbox, creado, creado))
    return attempt_id


# -- A. creación y reanudación ---------------------------------------------------------------------------------
def test_a1_se_crea_una_vez_y_se_reanuda(base):
    tienda, token, user_id = base
    primero = tienda.create_attempt(token, "R2-01", ENCUENTRO)
    assert tienda.create_attempt(token, "R2-01", ENCUENTRO) == primero
    filas = _crudo("SELECT COUNT(*) FROM mrs_attempts WHERE user_id = %s", (user_id,))
    assert filas[0][0] == 1, "reanudar no escribe un intento más"


def test_a2_el_indice_unico_parcial_existe_en_postgresql(base):
    """La primera barrera tiene que estar también aquí: un índice parcial se escribe distinto en cada motor, así que
    que exista en SQLite no dice nada de PostgreSQL."""
    nombres = {fila[0] for fila in _crudo("SELECT indexname FROM pg_indexes WHERE schemaname = 'public'")}
    assert INDICE in nombres, sorted(nombres)
    tienda, _token, user_id = base
    _insertar(tienda, user_id, creado=1000)
    with pytest.raises(AccountError):
        _insertar(tienda, user_id, creado=2000)


def test_a3_y_cubre_solo_lo_que_declara(base):
    """El `WHERE` del índice llegó entero: ni el sandbox del propio residente ni un intento cerrado lo activan."""
    tienda, token, user_id = base
    uno = _insertar(tienda, user_id, creado=1000)
    _insertar(tienda, user_id, creado=1100, sandbox=1)
    _insertar(tienda, user_id, creado=1200, estado="completed")
    assert tienda.create_attempt(token, "R2-01", ENCUENTRO) == uno


# -- B. la falta de unicidad no se tapa, tampoco aquí --------------------------------------------------------------
def test_b1_sin_el_indice_y_con_dos_activos_la_tienda_lo_dice(base):
    """La base que `store_integrity.enforce` dejó sin índice porque ya repetía la clave. Sobre PostgreSQL el camino
    de escritura pasa además por `pg_advisory_xact_lock`, así que el aviso se comprueba aquí por separado."""
    tienda, token, user_id = base
    _crudo(f"DROP INDEX {INDICE}")
    _insertar(tienda, user_id, creado=1000)
    _insertar(tienda, user_id, creado=2000)
    with pytest.raises(AccountError) as error:
        tienda.create_attempt(token, "R2-01", ENCUENTRO)
    assert "more than one open encounter" in str(error.value)
    assert _crudo("SELECT COUNT(*) FROM mrs_attempts WHERE user_id = %s", (user_id,))[0][0] == 2


def test_b2_y_esa_base_abre(base):
    """Control de que el estado es el documentado y no un invento de la prueba: `enforce` sobre una base que ya
    repite la clave no crea el índice, deja los repetidos y la tienda abre igual."""
    tienda, _token, user_id = base
    _crudo(f"DROP INDEX {INDICE}")
    _insertar(tienda, user_id, creado=1000)
    _insertar(tienda, user_id, creado=2000)
    with tienda._transaction(write=True) as conexion:
        repetidos = store_integrity.enforce(tienda._execute, conexion, INDICE)
    assert repetidos and repetidos[0]["copies"] == 2, repetidos
    nombres = {fila[0] for fila in _crudo("SELECT indexname FROM pg_indexes WHERE schemaname = 'public'")}
    assert INDICE not in nombres


# -- C. persistencia: otra instancia, otra conexión ------------------------------------------------------------------
def test_c1_otra_instancia_de_la_tienda_reanuda_el_mismo_intento(base):
    """Lo que SQLite en memoria no puede comprobar: un proceso nuevo de la aplicación encuentra el mismo encuentro."""
    tienda, token, _user = base
    primero = tienda.create_attempt(token, "R2-01", ENCUENTRO)
    tienda.save_attempt(token, primero, {"schema_version": "mrs_attempt_v1", "session": {"paso": 1}})
    otra = _tienda()
    assert otra.create_attempt(token, "R2-01", ENCUENTRO) == primero
    recuperado = otra.get_attempt(token, primero)
    assert recuperado["payload"]["session"] == {"paso": 1}, recuperado["payload"]
    assert recuperado["status"] == "active"


# -- D. integridad del Management Trace --------------------------------------------------------------------------
def _cerrado(tienda: AccountStore, token: str) -> str:
    attempt_id = tienda.create_attempt(token, "R1-03", {"presentation": "Synthetic encounter"})
    tienda.save_attempt(token, attempt_id,
                        {"schema_version": "mrs_attempt_v1",
                         "session": {"review_completed": True,
                                     "management_trace": [dict(evento) for evento in EVENTOS]}},
                        status="completed")
    return attempt_id


def test_d1_la_representacion_se_escribe_una_vez_y_se_lee_desde_otra_instancia(base):
    """La integridad que el mandato pide: la representación queda ligada al intento por clave foránea, se escribe
    una sola vez y otra instancia la lee con el mismo digesto."""
    tienda, token, _user = base
    attempt_id = _cerrado(tienda, token)
    primera = ClinicalTraceStore(tienda).record(token, attempt_id)
    otra = _tienda()
    trazas = ClinicalTraceStore(otra)
    segunda = trazas.record(token, attempt_id)
    assert segunda["trace_digest"] == primera["trace_digest"]
    assert segunda["events_digest"] == primera["events_digest"]
    assert len(trazas.representations(token, attempt_id)) == 1, "una segunda llamada no escribe otra fila"
    assert _crudo("SELECT COUNT(*) FROM mrs_trace_representations WHERE attempt_id = %s",
                  (attempt_id,))[0][0] == 1


def test_d2_la_representacion_pertenece_a_su_intento(base):
    """Y la clave foránea es real: la fila cuelga del intento, no de una cadena suelta."""
    tienda, token, _user = base
    attempt_id = _cerrado(tienda, token)
    ClinicalTraceStore(tienda).record(token, attempt_id)
    with pytest.raises(Exception):
        _crudo("INSERT INTO mrs_trace_representations (id, attempt_id, schema_name, version, events_digest, "
               "trace_digest, created_at, creator_user_id, record_json) "
               "VALUES ('x', 'no-existe', 's', 'v', 'd', 'd', 1, %s, '{}')", (base[2],))


def test_d3_la_representacion_corresponde_a_los_eventos_de_ese_encuentro(base):
    """`for_this_encounter` compara el digesto de los eventos del intento con el de la fila: si la reparación
    devolviera otro intento, la representación dejaría de corresponder y la pantalla lo diría."""
    tienda, token, _user = base
    attempt_id = _cerrado(tienda, token)
    trazas = ClinicalTraceStore(tienda)
    guardada = trazas.record(token, attempt_id)
    suya = trazas.for_this_encounter(token, attempt_id)
    assert suya is not None and suya["trace_digest"] == guardada["trace_digest"]
