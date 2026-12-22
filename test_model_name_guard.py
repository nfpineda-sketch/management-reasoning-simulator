"""Las pruebas de la guarda de privacidad. Lo que importa no es que la guarda calle, sino que siga gritando donde
debe: cada caso que ya no dispara va acompañado del caso real que sí tiene que disparar."""
from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent
RUTA = RAIZ / "test_model_name_guard_analysis.py"


def _cargar():
    spec = importlib.util.spec_from_file_location("guarda_bajo_prueba", RUTA)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


G = _cargar()
LISTA = ("sonnet", "opus", "haiku", "fable", "claude-", "gpt", "gemini")
LISTA_LARGA = ("claude-", "sonnet", "opus", "haiku", "fable", "anthropic",
               "password", "api_key", "secret_key", "BEGIN PRIVATE")


# -- A. lo que ya no dispara, y es castellano corriente --------------------------------------------------------
@pytest.mark.parametrize("texto", [
    "cada una se propuso con `TD-198` y `TD-199`",
    "las filas que propusieron las personas docentes",
    "una propuesta de desarrollo, no una calibración",
    "el propósito del simulador",
    "se opuso a la lectura anterior",
])
def test_a1_una_palabra_castellana_que_contiene_el_nombre_no_dispara(texto):
    """El fallo real del 2026-12-22: «se propuso» contiene «opus» y tumbaba tres guardas."""
    assert G.encontrados(texto, LISTA) == [], texto


# -- B. lo que SÍ dispara, que es lo que hace que la de arriba no sea un agujero ---------------------------------
@pytest.mark.parametrize("texto,espera", [
    ("Claude Opus 5", "opus"),
    ("claude-opus-5-6", "claude-"),
    ("generado por opus5", "opus"),
    ("revisado con Sonnet", "sonnet"),
    ("el modelo HAIKU", "haiku"),
    ("Fable 5.2", "fable"),
    ("gpt-4o", "gpt"),
    ("usamos GPT para esto", "gpt"),
    ("Gemini lo sugirió", "gemini"),
    ("(opus)", "opus"),
    ["opus, sonnet y haiku", "opus"],
])
def test_b1_un_nombre_de_modelo_de_verdad_sigue_disparando(texto, espera):
    hallados = [h["prohibido"] for h in G.encontrados(texto, LISTA)]
    assert espera in hallados, (texto, hallados)


def test_b2_los_secretos_siguen_disparando():
    """La lista larga lleva también credenciales: nada de esto cambia para ellas."""
    for texto, espera in (("api_key = x", "api_key"), ("password: x", "password"),
                          ("-----BEGIN PRIVATE KEY-----", "BEGIN PRIVATE"), ("Anthropic", "anthropic")):
        hallados = [h["prohibido"] for h in G.encontrados(texto, LISTA_LARGA)]
        assert espera in hallados, (texto, hallados)


def test_b3_el_hallazgo_dice_que_y_donde():
    """Una guarda que sólo dice «hay algo» obliga a buscar a mano."""
    hallado = G.encontrados("texto previo Claude Opus 5 texto posterior", LISTA)
    assert hallado and hallado[0]["prohibido"] == "opus"
    assert "Opus" in hallado[0]["fragmento"] and "texto previo" in hallado[0]["fragmento"]
    assert hallado[0]["modo"] == "palabra"


# -- C. la frontera de la regla, declarada -----------------------------------------------------------------------
def test_c1_el_limite_es_no_una_letra_y_eso_incluye_digitos_y_guiones():
    assert G.encontrados("opus5", LISTA), "un dígito después es límite: tiene que disparar"
    assert G.encontrados("opus-5", LISTA), "un guion después es límite: tiene que disparar"
    assert G.encontrados("5opus", LISTA), "un dígito antes también es límite"
    assert G.encontrados("propuso", LISTA) == [], "una letra antes no es límite: no dispara"


def test_c2_las_formas_ancladas_siguen_siendo_subcadena():
    """`claude-` y `gpt-` llevan el guion dentro: ahí la subcadena ES la forma buscada."""
    hallado = G.encontrados("el identificador claude-sonnet-5-6", ("claude-",))
    assert hallado and hallado[0]["modo"] == "subcadena"


def test_c3_la_frontera_que_la_regla_NO_cubre_queda_dicha():
    """Honestidad sobre el alcance: un nombre pegado a otras letras sin ningún límite no se encuentra por palabra.
    Se declara aquí en vez de dejarlo implícito; `claude-` lo cubre en la forma que el repositorio usa de verdad."""
    assert G.encontrados("claudeopus", ("opus",)) == []
    assert G.encontrados("claudeopus", ("claude-",)) == []
    # Y la forma que el repositorio sí usa de verdad queda cubierta, que es lo que hace aceptable la frontera.
    assert G.encontrados("claude-opus-5-6", ("claude-", "opus"))


# -- D. lo que esta capa NO hace ----------------------------------------------------------------------------------
def test_d1_solo_lee():
    fuente = RUTA.read_text(encoding="utf-8")
    for prohibido in ("write_text", "clinical_core", "anthropic.", "openai", "requests", "subprocess"):
        assert prohibido not in fuente, prohibido
