"""Dónde se pierde el registro al reanudar la sesión sobre PostgreSQL (`TD-277`).

`test_phase0_submission_guard_on_postgres.py::test_an_order_written_after_an_answer_is_saved_with_it_and_runs_once`
pasa en este contenedor (PostgreSQL 16.15) y falla en GitHub Actions (PostgreSQL 18.7) con

    assert [] == ['processed', 'processed', 'processed']

El almacén tiene sus tres entradas —`_saved_session` las lee directamente— y la sesión **reanudada** llega vacía. Lo
que ese mensaje NO dice es en qué punto se pierden, y sin eso no se puede atribuir la causa a nada: ni a la versión
del motor, ni a la aplicación, ni al propio arnés.

Esta sonda corre el **mismo** flujo y comprueba el **mismo** invariante, pero cuando falla dice:

  * si el intento que la pantalla reanudó es el mismo que el almacén guardó;
  * cuántos intentos activos tiene la cuenta, y cuántos de cada estado;
  * cuántas entradas tiene el registro en el almacén bajo el intento guardado, bajo el reanudado y en la sesión;
  * si el libro de órdenes sobrevive o no sobrevive junto con el registro;
  * la versión del motor y el orden físico de las columnas de `mrs_users`, porque la fixture compartida inserta por
    POSICIÓN y sin lista de columnas, y eso depende del orden físico de la tabla.

No repara nada, no toca la aplicación, no toca el almacén y no cambia ninguna prueba existente: sólo mide, y mide
**donde falla**. El nombre empieza por `test_` porque es código de pruebas y porque un módulo raíz sin ese prefijo
movería un conteo que un registro sellado fija.
"""
from __future__ import annotations

import json
import os

import pytest

import submission_guard as guard
from account_store import AccountStore
from test_phase0_order_ledger import submit
from test_phase0_submission_guard import _resume, _saved_session
from test_phase0_submission_guard_on_postgres import _raw, gi_bleed  # noqa: F401  (la fixture se usa por nombre)

URL = os.environ.get("MRS_TEST_POSTGRES_URL", "")
pytestmark = pytest.mark.skipif(not URL.startswith("postgres"), reason="MRS_TEST_POSTGRES_URL is not set")

ORDEN = ("I think this is an upper GI bleed with haemorrhagic shock. My priority is restoring perfusion. "
         "I expect the blood pressure to rise. Give normal saline. Reassess blood pressure in 10 minutes.")
RESPUESTA = "1000 mL, and give 500 mL LR."


def _entorno() -> dict:
    """Lo que distingue a las dos máquinas, leído del propio motor y no supuesto."""
    version = (_raw("SELECT version()") or [("desconocida",)])[0][0]
    columnas = [fila[0] for fila in (_raw(
        "SELECT column_name FROM information_schema.columns WHERE table_schema = current_schema() "
        "AND table_name = 'mrs_users' ORDER BY ordinal_position") or [])]
    return {"version": str(version)[:80], "columnas_de_mrs_users": columnas}


def _intentos() -> list:
    filas = _raw("SELECT id, status, is_sandbox, updated_at, length(payload_json) AS n "
                 "FROM mrs_attempts ORDER BY updated_at DESC, id") or []
    return [{"id": f[0], "status": f[1], "is_sandbox": f[2], "updated_at": f[3], "payload": f[4]} for f in filas]


def _registro_en_el_almacen(token: str, attempt_id: str) -> list:
    store = AccountStore(os.environ["MRS_DATABASE_URL"], allow_sqlite=True)
    record = store.get_attempt(token, attempt_id) or {}
    sesion = (record.get("payload") or {}).get("session") or {}
    return list(sesion.get("submission_log") or [])


def test_p1_el_intento_reanudado_es_el_guardado_y_su_registro_llega_entero(gi_bleed):  # noqa: F811
    at = gi_bleed
    submit(at, ORDEN)
    assert at.session_state.get("pending_action"), "la orden incompleta tiene que dejar una acción pendiente"
    submit(at, RESPUESTA)

    token = at.session_state["_account_token"]
    guardado = at.session_state["_attempt_id"]
    sesion_guardada = _saved_session(at)
    registro_guardado = list(sesion_guardada.get("submission_log") or [])
    assert registro_guardado, "el almacén tiene que tener el registro: si no, lo que falla es la escritura"

    again = _resume(token)
    reanudado = again.session_state.get("_attempt_id")
    registro_reanudado = list(guard.log(again.session_state) or [])

    diagnostico = {
        "intento_guardado": guardado,
        "intento_reanudado": reanudado,
        "es_el_mismo": reanudado == guardado,
        "entradas_en_la_sesion_guardada": len(registro_guardado),
        "entradas_en_la_sesion_reanudada": len(registro_reanudado),
        "entradas_en_el_almacen_bajo_el_guardado": len(_registro_en_el_almacen(token, guardado)),
        "entradas_en_el_almacen_bajo_el_reanudado": (
            len(_registro_en_el_almacen(token, reanudado)) if reanudado else None),
        "libro_de_ordenes_guardado": len(sesion_guardada.get("order_ledger") or []),
        "libro_de_ordenes_reanudado": len(again.session_state.get("order_ledger") or []),
        "intentos_en_la_base": _intentos(),
        "entorno": _entorno(),
    }
    mensaje = json.dumps(diagnostico, ensure_ascii=False, indent=1, default=str)

    # El invariante, en tres mitades separadas, para que el fallo diga CUÁL se rompe y no sólo que algo se rompió.
    assert reanudado == guardado, "la pantalla reanudó OTRO intento:\n" + mensaje
    assert len(_registro_en_el_almacen(token, guardado)) == len(registro_guardado), \
        "el registro cambió en el almacén entre guardar y reanudar:\n" + mensaje
    assert len(registro_reanudado) == len(registro_guardado), \
        "el registro está en el almacén y no llega a la sesión reanudada:\n" + mensaje


def test_p2_control_la_sonda_mide_algo_y_no_pasa_por_estar_vacia(gi_bleed):  # noqa: F811
    """Control: sin ninguna orden no hay registro que perder, así que la sonda no serviría de nada."""
    at = gi_bleed
    submit(at, ORDEN)
    submit(at, RESPUESTA)
    assert len(_saved_session(at).get("submission_log") or []) >= 1
    intentos = _intentos()
    assert intentos, "la base tiene que tener al menos un intento"
    assert all(i["payload"] for i in intentos), "un intento sin payload no mediría nada"


def test_p3_el_entorno_se_lee_del_motor_y_no_se_supone():
    """La versión y el orden físico de las columnas salen del motor. La fixture compartida inserta en `mrs_users`
    por POSICIÓN y sin lista de columnas, así que el orden físico es parte de lo que puede diferir."""
    entorno = _entorno()
    assert "PostgreSQL" in entorno["version"], entorno["version"]
    assert entorno["columnas_de_mrs_users"], "sin columnas no se puede comparar el orden físico"
    assert len(entorno["columnas_de_mrs_users"]) >= 6, entorno["columnas_de_mrs_users"]
