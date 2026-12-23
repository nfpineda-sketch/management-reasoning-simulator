"""`TD-440`: la página elige el intento activo en UN solo sitio, y puede pasar por la misma barrera que la tienda.

QUÉ MIDE. Cuatro cosas, y la primera es la que hace reversible al resto:

* **apagado el interruptor, la página se comporta bit a bit como antes** -- con dos activos devuelve el mismo que
  devolvía `next((a for a in own if a["status"] == "active"), None)`, que es el primero de `list_attempts` y, por su
  orden, el más recientemente actualizado. Ésa es la condición del apartado 5 del mandato: una interfaz reversible
  preserva el comportamiento vigente cuando está desactivada;
* **encendido, la página no elige**: dice lo mismo que la tienda en vez de esconder el invariante roto;
* **el texto es el mismo** que `AccountStore.create_attempt` levanta, comprobado contra el código de la tienda y no
  contra una copia de este módulo;
* **el sitio es uno solo**: el censo del propio archivo de producción comprueba que la selección con `next(...)` ya
  no aparece y que la función nueva se usa en los dos lugares donde estaba.

LO QUE NO HACE. No cambia lo que ve un residente hoy: con un solo intento activo --el único estado alcanzable
mientras el índice único parcial exista-- las dos ramas devuelven lo mismo, y el interruptor viene apagado. No toca
la tienda, ni el índice, ni `store_integrity`.
"""
from __future__ import annotations

import pathlib

import pytest

import curriculum_runtime as cr
from account_store import AccountError

RAIZ = pathlib.Path(__file__).resolve().parent


def _fila(attempt_id: str, status: str = "active"):
    return {"id": attempt_id, "status": status, "user_id": "u1"}


#: Dos activos **en el orden en que `list_attempts` los devuelve**: `updated_at DESC, id`, así que el primero es el
#: más recientemente actualizado. Es el estado roto que `TD-440` midió.
DOS_ACTIVOS = [_fila("el-mas-reciente"), _fila("el-mas-antiguo")]


def test_a1_apagado_el_interruptor_devuelve_exactamente_lo_que_devolvia_antes(monkeypatch):
    """La reversibilidad, medida contra la expresión original y no contra una descripción de ella."""
    monkeypatch.delenv(cr.SINGLE_ACTIVE_ATTEMPT_BARRIER, raising=False)
    for own in (DOS_ACTIVOS, [_fila("solo-uno")], [_fila("x", "completed")], []):
        antes = next((item for item in own if item["status"] == "active"), None)
        assert cr.active_attempt_of(own) == antes, own


def test_a2_un_valor_en_blanco_no_enciende_nada(monkeypatch):
    """El control del interruptor: sólo un valor con contenido lo enciende, como el resto de los `MRS_`."""
    for valor in ("", "   ", "\t"):
        monkeypatch.setenv(cr.SINGLE_ACTIVE_ATTEMPT_BARRIER, valor)
        assert cr.active_attempt_of(DOS_ACTIVOS) == DOS_ACTIVOS[0], valor


def test_b1_encendido_la_pagina_no_elige_y_dice_lo_mismo_que_la_tienda(monkeypatch):
    monkeypatch.setenv(cr.SINGLE_ACTIVE_ATTEMPT_BARRIER, "on")
    with pytest.raises(AccountError) as error:
        cr.active_attempt_of(DOS_ACTIVOS)
    assert str(error.value) == cr.MORE_THAN_ONE_OPEN


def test_b2_encendido_no_cambia_nada_cuando_el_invariante_esta_sano(monkeypatch):
    """El control negativo: encendido, un solo activo --o ninguno-- se resuelve igual que apagado."""
    monkeypatch.setenv(cr.SINGLE_ACTIVE_ATTEMPT_BARRIER, "on")
    assert cr.active_attempt_of([_fila("solo-uno")])["id"] == "solo-uno"
    assert cr.active_attempt_of([_fila("x", "completed")]) is None
    assert cr.active_attempt_of([]) is None


def test_c1_el_texto_es_el_de_la_tienda_leido_de_la_tienda():
    """No se compara con una copia de este módulo: se lee el texto donde la tienda lo levanta."""
    fuente = (RAIZ / "account_store.py").read_text(encoding="utf-8")
    assert "Your account has more than one open encounter, which should not be possible. " in fuente
    assert "Ask a faculty member to close the extra one before continuing." in fuente
    # Y las dos mitades, juntas, son exactamente lo que este módulo levanta.
    assert cr.MORE_THAN_ONE_OPEN == ("Your account has more than one open encounter, which should not be possible. "
                                     "Ask a faculty member to close the extra one before continuing.")


def _selecciones_con_next(ruta) -> list:
    """Las selecciones `next(<generador sobre `own`>, ...)` del módulo, leídas del ÁRBOL SINTÁCTICO.

    Por texto no sirve: la docstring de `active_attempt_of` **cita** la expresión que reemplazó, y una prueba que
    mirase el texto la contaría como si siguiera ahí. Una cita no es una selección.
    """
    import ast
    arbol = ast.parse(ruta.read_text(encoding="utf-8"))
    found = []
    for nodo in ast.walk(arbol):
        if not (isinstance(nodo, ast.Call) and isinstance(nodo.func, ast.Name) and nodo.func.id == "next"):
            continue
        if not (nodo.args and isinstance(nodo.args[0], ast.GeneratorExp)):
            continue
        fuentes = {generador.iter.id for generador in nodo.args[0].generators
                   if isinstance(generador.iter, ast.Name)}
        if "own" in fuentes:
            found.append(f"linea {nodo.lineno}")
    return found


def test_c2_la_seleccion_vive_en_un_solo_sitio():
    """El censo: la selección duplicada ya no está en el código, y la función nueva se usa en sus dos lugares."""
    ruta = RAIZ / "curriculum_runtime.py"
    assert _selecciones_con_next(ruta) == []
    fuente = ruta.read_text(encoding="utf-8")
    assert fuente.count("active = active_attempt_of(own)") == 2
    assert fuente.count("def active_attempt_of(") == 1
    # El control positivo del detector: sobre el código que se reemplazó, lo encuentra.
    import tempfile
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as handle:
        handle.write('own = []\nactive = next((a for a in own if a["status"] == "active"), None)\n')
        sonda = pathlib.Path(handle.name)
    try:
        assert len(_selecciones_con_next(sonda)) == 1
    finally:
        sonda.unlink()
