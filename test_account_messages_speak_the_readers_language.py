"""Los mensajes de cuenta que una persona lee en pantalla, y en qué idioma los lee (`TD-479`).

QUÉ PROTEGE. El censo de idioma de las pantallas (`test_screens_speak_the_readers_language.py`) mira las cadenas que
cada módulo de pantalla **escribe**. Los mensajes de `AccountError` no son de esos: los levanta `account_store.py` y
la pantalla los muestra tal cual. Mientras el censo no los miraba, un residente podía leer en inglés que su
contraseña es corta o que su reto no está asignado a su nivel, con toda la aplicación en español.

CÓMO LO MIDE. Dos cosas, por separado, y ninguna se declara:

1. Cada mensaje que `account_store.py` levanta tiene su español, salvo los que esta prueba **exime declarándolos** y
   diciendo por qué: los de configuración del despliegue, que sólo aparecen si el entorno está mal montado y nunca
   en operación normal, y el del freno de intentos, que lleva un número interpolado y por eso no puede casar con una
   clave del catálogo sin cambiar lo que la excepción transporta —que es contrato de la tienda, no presentación—.
2. Ninguna pantalla muestra ya una excepción de cuenta **sin pasarla por el catálogo**: el `st.error(str(exc))` que
   la dejaba en inglés pasó a `st.error(_t(str(exc)))` en los 34 sitios que lo hacían. `_t` devuelve el texto tal
   cual cuando no está en el catálogo o cuando quien lee no lee español, así que ningún mensaje cambia para nadie
   salvo el que se tradujo.

LO QUE NO HACE. No aprueba la redacción en español: la propone esta línea y la revisa una persona docente. Y no
toca las UI de revisión docente, que muestran un aviso guardado en la sesión (`notice`), no una excepción: eso no es
un mensaje de cuenta y queda fuera, dicho aquí y no en silencio.
"""
from __future__ import annotations

import ast
import pathlib
import re

import pytest

import report_language

ROOT = pathlib.Path(__file__).resolve().parent

#: Los mensajes que NO se traducen, y por qué. Declarados uno por uno: eximir en bloque sería no medir.
EXENTOS = {
    "Hosted accounts require a PostgreSQL database URL.": "configuración del despliegue",
    "SQLite is available only in explicit local development mode.": "configuración del despliegue",
    "The PostgreSQL account driver is not installed.": "configuración del despliegue",
    "The PostgreSQL connection pool is not installed.": "configuración del despliegue",
    "The account database has not been configured.": "configuración del despliegue",
    "The account database is temporarily unavailable. Please try again.": "configuración del despliegue",
    "The account session lifetime is invalid.": "configuración del despliegue",
    "The local account database could not be opened.": "configuración del despliegue",
    "The local database needs an absolute filesystem path.": "configuración del despliegue",
    "The administrator password hash is unusable: {…}": "configuración del despliegue, y lleva un valor interpolado",
    "Too many sign-in attempts. Try again in {…} minute(s).":
        "lleva un número interpolado: traducirlo exige que la tienda transporte una plantilla, que es contrato suyo",
}

#: Los módulos de pantalla que muestran una excepción de cuenta. Se leen del árbol, no se escriben a mano.
PATRON_CRUDO = re.compile(r"st\.(?:error|warning|info)\(\s*str\(\s*(?:exc|error|e)\s*\)\s*\)")
PATRON_TRADUCIDO = re.compile(r"st\.(?:error|warning|info)\(\s*_t\(\s*str\(\s*(?:exc|error|e)\s*\)\s*\)\s*\)")


def mensajes_de_la_tienda() -> list:
    """Cada mensaje literal que `account_store.py` levanta como error, con el número interpolado normalizado."""
    tree = ast.parse((ROOT / "account_store.py").read_text(encoding="utf-8"))
    found = []
    for node in ast.walk(tree):
        if not (isinstance(node, ast.Raise) and isinstance(node.exc, ast.Call)
                and isinstance(node.exc.func, ast.Name) and "Error" in node.exc.func.id
                or isinstance(node, ast.Raise) and isinstance(node.exc, ast.Call)
                and isinstance(node.exc.func, ast.Name) and node.exc.func.id == "AccountLocked"):
            continue
        for arg in node.exc.args:
            if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                found.append(arg.value)
            elif isinstance(arg, ast.JoinedStr):
                found.append("".join(p.value if isinstance(p, ast.Constant) else "{…}" for p in arg.values))
    return sorted(set(found))


def _sin_prosa(fuente: str) -> str:
    """El código sin sus comentarios: un comentario que HABLA de `st.error(str(exc))` no lo hace.

    Sin esto, `report_language.py` daba positivo por el comentario que explica este mismo hueco, que es prosa y no
    una pantalla mostrando nada.
    """
    return "\n".join(linea.split("#", 1)[0] if "#" in linea and not linea.strip().startswith(("'", '"'))
                      else linea for linea in fuente.split("\n"))


def modulos_de_la_aplicacion() -> list:
    return sorted(path.name for path in ROOT.glob("*.py") if not path.name.startswith("test_"))


# -- a · cada mensaje tiene su español, o está declarado ---------------------------------------------------------
def test_a1_cada_mensaje_de_cuenta_tiene_su_espanol_o_esta_exento():
    sin_es = [m for m in mensajes_de_la_tienda()
              if report_language.missing([m], "es") and m not in EXENTOS]
    assert sin_es == [], f"{len(sin_es)} mensaje(s) que una persona puede leer no tienen español:\n  " + \
                         "\n  ".join(map(repr, sin_es))


def test_a2_los_exentos_existen_de_verdad_y_siguen_sin_traducirse():
    """Control: una exención que ya no corresponde a ningún mensaje es una exención que esconde algo."""
    mensajes = set(mensajes_de_la_tienda())
    huerfanos = sorted(set(EXENTOS) - mensajes)
    assert huerfanos == [], f"exenciones sin mensaje: {huerfanos}"
    traducidos = sorted(m for m in EXENTOS if not report_language.missing([m], "es"))
    assert traducidos == [], f"están exentos y traducidos a la vez, hay que quitarlos de la lista: {traducidos}"


def test_a3_control_el_censo_detecta_un_mensaje_nuevo_sin_traducir():
    """Si la prueba no siguiera a la tienda, fijar la lista no protegería nada."""
    inventado = "This message was never written anywhere and has no Spanish."
    assert report_language.missing([inventado], "es")
    assert inventado not in EXENTOS


# -- b · ninguna pantalla los muestra ya sin pasar por el catálogo ------------------------------------------------
@pytest.mark.parametrize("nombre", modulos_de_la_aplicacion())
def test_b1_ninguna_pantalla_muestra_una_excepcion_de_cuenta_sin_traducir(nombre):
    fuente = _sin_prosa((ROOT / nombre).read_text(encoding="utf-8"))
    # Los sitios ya traducidos llevan `_t(str(...))`, así que se quitan antes de buscar los crudos.
    assert PATRON_CRUDO.search(PATRON_TRADUCIDO.sub("", fuente)) is None, (
        f"{nombre} muestra una excepción sin pasarla por el catálogo")


def test_b2_los_sitios_traducidos_siguen_ahi():
    """Control del control: si nadie mostrara ya una excepción, la prueba de arriba pasaría sin medir nada."""
    cuantos = sum(len(PATRON_TRADUCIDO.findall((ROOT / nombre).read_text(encoding="utf-8")))
                  for nombre in modulos_de_la_aplicacion())
    assert cuantos >= 30, f"sólo {cuantos} sitios pasan la excepción por el catálogo"


def test_b3_traducir_no_cambia_lo_que_lee_quien_no_lee_espanol():
    """`_t` devuelve el texto tal cual en inglés y para una clave que no está: nadie más ve un cambio."""
    for mensaje in mensajes_de_la_tienda():
        assert report_language.t(mensaje, "en") == mensaje
        assert report_language.t(mensaje, None) == mensaje
    assert report_language.t("una clave que no existe en el catálogo", "es") == "una clave que no existe en el catálogo"
