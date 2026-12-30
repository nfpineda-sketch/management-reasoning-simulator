"""P13-05: la palabra del estado mental, por el mapeo que el motor heredado ya declara. `C-D4` se estrecha.

QUÉ MIDE. Que la palabra **no había que inventarla**: `family_engine._NAME_OF` declara el mapeo nivel -> palabra uno
a uno, y el núcleo publica un índice de categoría en el **mismo rango y el mismo orden**, con dos de los cuatro
escalones coincidiendo **literalmente**. Lo que queda de `C-D4` es otra pregunta, más estrecha y mucho más
contestable: si el índice que el núcleo deriva de la carga y el nivel que el motor deriva de sus escaleras son el
mismo nivel clínico. Esta capa **no lo declara**.

SÓLO LECTURA. No escribe registros, no toca `clinical_core/`, no registra adaptadores y no concede autoridad.
"""

from __future__ import annotations

import ast
import os
from pathlib import Path

import pytest

import runtime_shadow_families as fam
from candidate_lab import bedside

RAIZ = Path(__file__).resolve().parent
MOTOR = RAIZ / "family_engine.py"
NUCLEO = RAIZ / "clinical_core" / "systemic_consciousness.py"


def _constante(ruta: Path, nombre: str):
    """El valor literal de una constante de módulo, leído del AST y **sin importar el módulo**."""
    arbol = ast.parse(ruta.read_text(encoding="utf-8"))
    for nodo in arbol.body:
        if isinstance(nodo, ast.Assign) and any(
                isinstance(d, ast.Name) and d.id == nombre for d in nodo.targets):
            return ast.literal_eval(nodo.value)
    raise AssertionError(f"{nombre} no está en {ruta.name}")


def test_a1_la_copia_del_mapeo_coincide_con_la_fuente_del_motor():
    """La prueba que impide que la copia sea una segunda versión que se desvía."""
    fuente = _constante(MOTOR, "_NAME_OF")
    assert fam.CONSCIOUSNESS_WORD_OF == fuente, (fam.CONSCIOUSNESS_WORD_OF, fuente)
    # Y el mapeo inverso del motor es consistente con el directo: uno a uno de verdad, no una tabla con huecos.
    inverso = _constante(MOTOR, "_LEVEL_OF")
    assert {palabra: nivel for nivel, palabra in fuente.items()} == inverso, inverso


def test_a2_la_copia_de_las_categorias_coincide_con_la_fuente_del_nucleo():
    fuente = _constante(NUCLEO, "CATEGORIES")
    assert fam.CONSCIOUSNESS_CATEGORIES == tuple(fuente), (fam.CONSCIOUSNESS_CATEGORIES, fuente)


def test_a3_los_dos_rangos_son_el_mismo_y_las_coincidencias_literales_estan_medidas():
    """Cuatro escalones a cada lado, los mismos índices, y **dos** que coinciden palabra por palabra."""
    assert sorted(fam.CONSCIOUSNESS_WORD_OF) == list(range(len(fam.CONSCIOUSNESS_CATEGORIES))) == [0, 1, 2, 3]
    literales = tuple(indice for indice, categoria in enumerate(fam.CONSCIOUSNESS_CATEGORIES)
                      if categoria.upper() == str(fam.CONSCIOUSNESS_WORD_OF[indice]).upper())
    assert literales == fam.CONSCIOUSNESS_LITERAL_MATCHES == (2, 3), literales
    # Y los otros dos **no** coinciden literalmente: eso es exactamente lo que queda abierto y no se declara igual.
    assert fam.CONSCIOUSNESS_CATEGORIES[0] != fam.CONSCIOUSNESS_WORD_OF[0]
    assert fam.CONSCIOUSNESS_CATEGORIES[1] != fam.CONSCIOUSNESS_WORD_OF[1]


@pytest.mark.parametrize("nivel,palabra", [(0, "Alert"), (1, "Drowsy"), (2, "Obtunded"), (3, "Unresponsive")])
def test_b1_cada_nivel_da_su_palabra(nivel, palabra):
    assert fam.consciousness_word(nivel) == palabra
    lectura = fam.consciousness_reading({"consciousness_level": nivel})
    assert lectura["mental_status"] == palabra
    assert lectura["consciousness_level"] == nivel
    assert lectura["core_category"] == fam.CONSCIOUSNESS_CATEGORIES[nivel]
    assert lectura["open_decision"] == "C-D4"


def test_b2_un_indice_que_no_es_uno_de_los_cuatro_no_da_palabra():
    """No interpola, no redondea y no devuelve la palabra más cercana: devuelve nada."""
    for valor in (4, -1, 99, None, "dos", 1.5, 2.0, True, False, object()):
        assert fam.consciousness_word(valor) is None, valor
    # Y el entero sí, para que la guarda anterior no pase por vacía.
    assert fam.consciousness_word(2) == "Obtunded"
    assert fam.consciousness_reading({"consciousness_level": 7}) is None
    assert fam.consciousness_reading({"minute": 3}) is None
    assert fam.consciousness_reading(None) is None


def test_c1_el_panel_publica_la_palabra_con_su_decision_abierta():
    derivado = {"minute": 30, "consciousness_level": 1, "hr": 118}
    con = bedside.panel(derivado, labels={"mental_status": fam.consciousness_word(1)})
    celda = {item["key"]: item for item in con["cells"]}["mental_status"]
    assert celda["value"] == "Drowsy"
    assert celda["provenance"] == bedside.FROM_THE_CORE_NUMBER_BY_A_LEGACY_LABEL_RULE
    assert celda["open_decision"] == "C-D4"
    assert celda["engine"] and celda["from_a_pinned_label_rule"] is True
    assert "mental_status" in con["by_a_pinned_label_rule"]


def test_c2_sin_la_palabra_la_celda_vuelve_a_su_clase_de_antes_y_no_a_no_producido():
    """El núcleo **sí** produce el entero, así que decir «no producido» perdería la información de antes."""
    derivado = {"minute": 30, "consciousness_level": 1, "hr": 118}
    sin = bedside.panel(derivado)
    celda = {item["key"]: item for item in sin["cells"]}["mental_status"]
    assert celda["provenance"] == bedside.ANOTHER_QUANTITY, celda["provenance"]
    assert celda["value"] is None and celda["raw"] is None and celda["engine"] is None
    assert celda["open_decision"] is None
    # Y las dos etiquetas del relleno sí vuelven a «no producido», porque de ellas el núcleo no produce nada.
    otras = {item["key"]: item for item in sin["cells"]}
    for clave in ("extremities", "peripheral_perfusion"):
        assert otras[clave]["provenance"] == bedside.NOT_PRODUCED, clave


def test_c3_la_celda_nunca_se_rellena_con_el_estado_mental_del_motor_heredado():
    """Control positivo: una etiqueta de otro nombre no puede entrar por esta puerta."""
    derivado = {"minute": 30, "consciousness_level": 3, "hr": 118}
    panel = bedside.panel(derivado, labels={"otra_cosa": "Alert"})
    celda = {item["key"]: item for item in panel["cells"]}["mental_status"]
    assert celda["value"] is None and celda["provenance"] == bedside.ANOTHER_QUANTITY


def test_c4_el_nombre_de_la_decision_no_esta_declarado_dos_veces():
    assert bedside.CONSCIOUSNESS_OPEN_DECISION == fam.CONSCIOUSNESS_OPEN_DECISION == "C-D4"


def test_d1_apagado_por_omision_y_con_su_propia_bandera():
    """Las dos banderas son distintas a propósito: lo abierto de `C-D4` no es lo abierto del relleno, que es nada."""
    from candidate_lab.session import LabSession
    assert LabSession.CONSCIOUSNESS_FLAG != LabSession.LABELS_FLAG
    sesion = LabSession.__new__(LabSession)
    original = os.environ.get(LabSession.CONSCIOUSNESS_FLAG)
    try:
        for valor, esperado in ((None, False), ("", False), ("off", False), ("0", False), ("false", False),
                                ("si", False), ("yes", False), ("true", False), ("on", True), ("ON", True)):
            if valor is None:
                os.environ.pop(LabSession.CONSCIOUSNESS_FLAG, None)
            else:
                os.environ[LabSession.CONSCIOUSNESS_FLAG] = valor
            assert LabSession.consciousness_word_declared(sesion) is esperado, valor
    finally:
        if original is None:
            os.environ.pop(LabSession.CONSCIOUSNESS_FLAG, None)
        else:
            os.environ[LabSession.CONSCIOUSNESS_FLAG] = original


def test_d2_la_pregunta_que_queda_abierta_esta_escrita_y_no_es_la_de_antes():
    """Que `C-D4` se **estrecha** y no se cierra tiene que estar dicho donde se lea, no sólo en un documento."""
    pregunta = fam.CONSCIOUSNESS_OPEN_QUESTION
    assert "mismo nivel clínico" in pregunta
    assert "PALABRA ya no está en discusión" in pregunta
    assert "0,25" in pregunta and "0,80" in pregunta


def test_d3_este_arnes_no_escribe_nada():
    arbol = ast.parse(Path(__file__).read_text(encoding="utf-8"))
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.Call) and isinstance(nodo.func, ast.Attribute):
            assert nodo.func.attr not in {"write_text", "write_bytes", "mkdir", "unlink", "dump"}, nodo.func.attr
