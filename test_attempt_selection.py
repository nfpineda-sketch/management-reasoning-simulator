"""La elección del intento activo: determinista, con el desempate escrito, y sin tapar la falta de unicidad.

Hasta el 2026-12-22 `AccountStore.create_attempt` elegía el intento activo de un residente con

    SELECT id FROM mrs_attempts WHERE user_id = ? AND status = 'active' AND is_sandbox = 0

y tomaba `fetchone()`. **Sin `ORDER BY` y sin `LIMIT`**: con una sola fila daba igual, pero con dos el resultado
quedaba sin especificar, y dos versiones del motor podían devolver intentos distintos para la misma cuenta. Lo halló
la investigación de `TD-277` —no era su causa, que resultó ser el cluster compartido del verificador (`TD-278`)— y el
mandato del 2026-12-22 autorizó repararlo con tres exigencias explícitas: **selección determinista**, **semántica
preservada** y **criterios de desempate explícitos**, sin «ocultar una violación del invariante de unicidad mediante
la selección arbitraria de un intento».

Escribir estas pruebas obligó a corregir dos supuestos míos:

1. **La unicidad ya está en el esquema.** `store_integrity.UNIQUE_KEYS` declara `mrs_active_resident_attempt`, un
   índice único parcial sobre `mrs_attempts(user_id)` con `status = 'active' AND is_sandbox = 0`. En una base nueva
   dos intentos activos de un residente **no se pueden escribir**: lo impide el motor, no la aplicación. La primera
   versión de `test_c1` intentaba construir ese estado con dos `INSERT` y fallaba con `IntegrityError` —el defecto
   era de la prueba, no de la tienda—.
2. **El estado de dos activos sí es alcanzable, pero sólo por una puerta documentada.** `store_integrity.enforce`
   **no** crea el índice sobre una base que ya repetía la clave, para que una base anterior al ciclo 10 siga
   abriendo; deja el aviso en el log y los repetidos los lista `check_database.py --integrity`. Esa base —y sólo
   ésa— llega a `create_attempt` con dos filas activas. Es el caso que el mandato describe, y es el que `test_c2`
   reproduce quitando el índice.

Y una tercera cosa que conviene decir en vez de dejarla implícita: con la regla «una o se avisa», el `ORDER BY` **no
decide ningún resultado** (con una fila es esa fila; con dos se levanta `AccountError`). Lo que hace determinista la
selección es la negativa a elegir. El orden queda igualmente escrito porque hace determinista *la lectura* y porque
deja el criterio de desempate en la consulta y no en el criterio del motor, que es lo que el mandato pedía; pero no
se afirma aquí que sea lo que sostiene la garantía.
"""
from __future__ import annotations

import inspect
import re
import time
import uuid

import pytest

import store_integrity
from account_store import AccountError, AccountStore

ENCUENTRO = {"case_id": "CE-prueba", "variant": "gi_bleed_57m"}
INDICE = "mrs_active_resident_attempt"


def _tienda(tmp_path, nombre: str = "accounts.sqlite3") -> AccountStore:
    AccountStore.forget_schemas()
    return AccountStore(f"sqlite:///{tmp_path / nombre}", allow_sqlite=True)


def _usuario(tienda: AccountStore, conexion, *, rol: str = "resident", anio: int | None = 3) -> str:
    user_id = uuid.uuid4().hex
    tienda._execute(conexion, "INSERT INTO mrs_users VALUES (?, ?, ?, ?, ?, 1, ?)",
                    (user_id, f"u-{user_id[:8]}", "unused-fixture-hash", rol, anio, int(time.time())))
    return user_id


def _residente(tienda: AccountStore, *, anio: int = 3) -> tuple[str, str]:
    """Un residente con su sesión abierta, que es lo que `create_attempt` necesita. Devuelve (token, user_id)."""
    with tienda._transaction(write=True) as conexion:
        user_id = _usuario(tienda, conexion, anio=anio)
        return tienda._new_session(conexion, user_id), user_id


@pytest.fixture
def residente(tmp_path):
    tienda = _tienda(tmp_path)
    token, user_id = _residente(tienda)
    return tienda, token, user_id


def _insertar(tienda: AccountStore, user_id: str, creado: int, *, estado: str = "active", sandbox: int = 0,
              attempt_id: str | None = None) -> str:
    """Un intento escrito directamente, para construir los casos que la aplicación no deja construir."""
    attempt_id = attempt_id or uuid.uuid4().hex
    with tienda._transaction(write=True) as conexion:
        tienda._execute(conexion, """INSERT INTO mrs_attempts
            (id, user_id, challenge_id, encounter_json, payload_json, status, is_sandbox, created_at, updated_at)
            VALUES (?, ?, 'R2-01', '{}', '{}', ?, ?, ?, ?)""",
            (attempt_id, user_id, estado, sandbox, creado, creado))
    return attempt_id


def _sin_indice(tienda: AccountStore) -> None:
    """La base anterior al ciclo 10 a la que `enforce` dejó sin su índice, que es donde el defecto vivía."""
    with tienda._transaction(write=True) as conexion:
        tienda._execute(conexion, f"DROP INDEX IF EXISTS {INDICE}")


def _fuente_de_la_consulta() -> str:
    fuente = inspect.getsource(AccountStore.create_attempt)
    return fuente[fuente.index("SELECT id FROM mrs_attempts"):][:400]


# -- A. la semántica de siempre, preservada ------------------------------------------------------------------------
def test_a1_el_primer_encuentro_se_crea_y_el_segundo_devuelve_el_mismo(residente):
    """Lo que la aplicación hace de verdad: un residente tiene un encuentro abierto y volver a entrar lo reanuda."""
    tienda, token, _user = residente
    primero = tienda.create_attempt(token, "R2-01", ENCUENTRO)
    segundo = tienda.create_attempt(token, "R2-01", ENCUENTRO)
    assert primero == segundo, "volver a entrar tiene que devolver el encuentro abierto, no abrir otro"


def test_a2_un_encuentro_cerrado_no_cuenta_como_activo(residente):
    """La condición es `status = 'active'`: cerrado el primero, el siguiente es uno nuevo.

    El estado cerrado es `completed`: `ATTEMPT_STATUSES` y el `CHECK` de la tabla admiten `active`, `completed` y
    `abandoned`, y la primera versión de esta prueba usaba `submitted`, que no existe.
    """
    tienda, token, _user = residente
    primero = tienda.create_attempt(token, "R2-01", ENCUENTRO)
    tienda.save_attempt(token, primero, {"session": {}}, status="completed")
    segundo = tienda.create_attempt(token, "R2-01", ENCUENTRO)
    assert segundo != primero


def test_a3_el_sandbox_de_un_residente_sigue_rechazado(residente):
    tienda, token, _user = residente
    with pytest.raises(AccountError):
        tienda.create_attempt(token, "R2-01", ENCUENTRO, is_sandbox=True)


def test_a4_el_reto_por_encima_de_la_etapa_sigue_rechazado(tmp_path):
    """La condición es `int(challenge_id[1]) > training_year`. La primera versión de esta prueba esperaba que un
    residente de año 3 no pudiera abrir `R3-01`, y 3 > 3 es falso: sí puede. El límite está un escalón más arriba."""
    tienda = _tienda(tmp_path)
    primero, _ = _residente(tienda, anio=1)
    with pytest.raises(AccountError) as error:
        tienda.create_attempt(primero, "R2-01", ENCUENTRO)
    assert "training stage" in str(error.value)


def test_a5_control_el_reto_de_la_propia_etapa_se_abre(residente):
    """Control de `test_a4`: sin él, la prueba pasaría con una tienda que rechazara todo."""
    tienda, token, _user = residente
    assert tienda.create_attempt(token, "R3-01", ENCUENTRO)


# -- B. la lectura es determinista, y el desempate está escrito ------------------------------------------------------
def test_b1_el_orden_es_por_created_at_y_luego_por_id():
    """El reloj de esta tabla son SEGUNDOS enteros, así que dos intentos pueden empatar: el desempate es el `id`, y
    está escrito en la consulta en vez de quedar al criterio del motor."""
    consulta = re.search(r"SELECT id FROM mrs_attempts[\s\S]*?ORDER BY ([a-z_, ]+)", _fuente_de_la_consulta())
    assert consulta, "la consulta del intento activo tiene que declarar su orden"
    assert consulta.group(1).strip() == "created_at, id", consulta.group(1)


def test_b2_la_consulta_lee_todas_las_filas_y_no_una():
    """`fetchone()` sobre una consulta sin orden era el defecto. Ahora se leen todas **para poder contarlas**: ésa es
    la diferencia entre elegir de forma determinista y tapar que hay dos."""
    trozo = _fuente_de_la_consulta()
    assert ".fetchall()" in trozo, "tiene que leer todas las filas activas"
    assert ".fetchone()" not in trozo, "una sola fila no permitiría ver la falta de unicidad"


def test_b3_no_hay_limit_que_esconda_la_segunda_fila():
    assert "LIMIT" not in _fuente_de_la_consulta().upper(), "un LIMIT 1 volvería a tapar la falta de unicidad"


# -- C. la falta de unicidad NO se tapa ------------------------------------------------------------------------------
def test_c1_en_una_base_nueva_el_esquema_impide_el_segundo_activo(residente):
    """Primera barrera, y la que ya existía: `mrs_active_resident_attempt`. En una base nueva el estado de dos
    intentos activos no se puede ni escribir."""
    tienda, _token, user_id = residente
    _insertar(tienda, user_id, creado=1000)
    with pytest.raises(AccountError):
        _insertar(tienda, user_id, creado=2000)


def test_c2_sin_ese_indice_y_con_dos_activos_la_tienda_lo_dice(residente):
    """Segunda barrera, la que el mandato pedía: «no ocultes una violación del invariante de unicidad mediante la
    selección arbitraria de un intento».

    El estado se construye como de verdad ocurre: una base a la que `store_integrity.enforce` dejó sin el índice
    porque ya repetía la clave. Con dos abiertos, la tienda no elige: avisa.
    """
    tienda, token, user_id = residente
    _sin_indice(tienda)
    _insertar(tienda, user_id, creado=1000, attempt_id="a" * 32)
    _insertar(tienda, user_id, creado=2000, attempt_id="b" * 32)
    with pytest.raises(AccountError) as error:
        tienda.create_attempt(token, "R2-01", ENCUENTRO)
    mensaje = str(error.value)
    assert "more than one open encounter" in mensaje, mensaje
    assert "should not be possible" in mensaje, "tiene que decir que es un estado que no debería existir"
    assert "a" * 32 not in mensaje and "b" * 32 not in mensaje, "el mensaje de la página no lleva identificadores"


def test_c3_y_no_escribe_un_tercero(residente):
    """Lo que el aviso tiene que evitar además de la elección arbitraria: que el encuentro siga abriendo filas."""
    tienda, token, user_id = residente
    _sin_indice(tienda)
    _insertar(tienda, user_id, creado=1000)
    _insertar(tienda, user_id, creado=2000)
    with pytest.raises(AccountError):
        tienda.create_attempt(token, "R2-01", ENCUENTRO)
    with tienda._transaction() as conexion:
        filas = tienda._execute(conexion, "SELECT COUNT(*) AS n FROM mrs_attempts WHERE user_id = ?",
                                (user_id,)).fetchone()
    assert int(filas["n"]) == 2, "la negativa no crea un intento más"


def test_c4_control_con_uno_solo_no_avisa_y_lo_devuelve(residente):
    """Control: sin él, `test_c2` pasaría con una tienda que avisara siempre."""
    tienda, token, user_id = residente
    uno = _insertar(tienda, user_id, creado=1000)
    assert tienda.create_attempt(token, "R2-01", ENCUENTRO) == uno


def test_c5_control_dos_filas_de_las_que_una_esta_cerrada_no_son_dos_activas(residente):
    """Control del otro lado: la condición de unicidad es sobre los ACTIVOS, no sobre todos los intentos."""
    tienda, token, user_id = residente
    _insertar(tienda, user_id, creado=1000, estado="completed")
    uno = _insertar(tienda, user_id, creado=2000)
    assert tienda.create_attempt(token, "R2-01", ENCUENTRO) == uno


def test_c6_el_sandbox_y_el_intento_de_otra_cuenta_no_rompen_la_unicidad(residente):
    """Y el alcance: la condición lleva `is_sandbox = 0` y `user_id`, así que ni un sandbox del propio residente
    —que el índice tampoco cubre— ni el intento de otra cuenta cuentan."""
    tienda, token, user_id = residente
    uno = _insertar(tienda, user_id, creado=1000)
    _insertar(tienda, user_id, creado=1100, sandbox=1)
    with tienda._transaction(write=True) as conexion:
        otro = _usuario(tienda, conexion, rol="faculty", anio=None)
    _insertar(tienda, otro, creado=1500, sandbox=1)
    _insertar(tienda, otro, creado=1600)
    assert tienda.create_attempt(token, "R2-01", ENCUENTRO) == uno


def test_c7_la_puerta_por_la_que_ese_estado_entra_sigue_abierta(tmp_path):
    """La rama de `create_attempt` no es código muerto: `store_integrity.enforce` deja sin índice a la base que ya
    repetía la clave, y es ahí donde las dos filas conviven. Si esto dejara de ser cierto, `test_c2` estaría
    probando un estado inalcanzable y habría que decirlo."""
    tienda = _tienda(tmp_path)
    _, user_id = _residente(tienda)
    _sin_indice(tienda)
    _insertar(tienda, user_id, creado=1000)
    _insertar(tienda, user_id, creado=2000)
    with tienda._transaction(write=True) as conexion:
        repetidos = store_integrity.enforce(tienda._execute, conexion, INDICE)
        indices = [fila["name"] for fila in tienda._execute(
            conexion, "SELECT name FROM sqlite_master WHERE type = 'index'").fetchall()]
    assert repetidos and repetidos[0]["copies"] == 2, repetidos
    assert INDICE not in indices, "una base que ya repetía la clave abre SIN el índice: por eso hace falta la rama"


# -- D. lo que esta reparación NO cambia -----------------------------------------------------------------------------
def test_d1_la_directiva_docente_sigue_consumiendose_solo_al_crear(residente):
    """`then(...)` corre sólo cuando se ESCRIBE un registro nuevo, no cuando se devuelve el activo. La reparación
    tocó la consulta, no esa regla."""
    tienda, token, _user = residente
    llamadas = []
    primero = tienda.create_attempt(token, "R2-01", ENCUENTRO,
                                    then=lambda _c, _a, attempt_id: llamadas.append(attempt_id))
    assert llamadas == [primero]
    tienda.create_attempt(token, "R2-01", ENCUENTRO, then=lambda _c, _a, attempt_id: llamadas.append(attempt_id))
    assert llamadas == [primero], "al devolver el activo no se consume ninguna directiva"


def test_d2_el_encuentro_docente_sigue_abriendo_uno_nuevo_cada_vez(tmp_path):
    """La rama del residente es la única que reanuda. La de docencia escribe un intento nuevo en cada llamada, y la
    reparación no la tocó."""
    tienda = _tienda(tmp_path)
    with tienda._transaction(write=True) as conexion:
        token = tienda._new_session(conexion, _usuario(tienda, conexion, rol="faculty", anio=None))
    assert tienda.create_attempt(token, "R2-01", ENCUENTRO) != tienda.create_attempt(token, "R2-01", ENCUENTRO)
