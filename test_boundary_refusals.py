"""`C-D34`: las pruebas de la explicación de los rechazos del denominador del nivel 2.

Lo que estas pruebas protegen es que las tres razones **no se promedien**: un hueco de mapeo de arribo, una frontera
que la enfermedad alcanza sin tratar, y un artefacto del propio sondeo son tres cosas distintas, y hoy la cifra
publicada las asienta con el mismo nombre de excepción.

Ninguna de estas pruebas trata al paciente antes de medir, ninguna declara la regla de colapso y ninguna mueve la
cifra publicada: la última lo comprueba.
"""
from __future__ import annotations

import test_boundary_refusals_analysis as an
import test_integration_levels_analysis as levels


def test_a1_la_medicion_no_se_denuncia_a_si_misma():
    assert an.problems() == []


def test_a2_las_tres_razones_estan_separadas_y_cada_rechazo_cae_en_una():
    """Cuatro rechazos, tres clases, y ninguna quinta razón escondida bajo el nombre de una excepción."""
    explained = an.the_boundary_refusals_explained()
    assert set(explained["refusals"]) == {"anaphylaxis_63m_betablocked", "bradycardia_avb3_78f",
                                          "trauma_limb_hemorrhage_27m", "trauma_hemothorax_41m"}
    assert explained["core_declines_to_anchor"] == ("anaphylaxis_63m_betablocked", "bradycardia_avb3_78f")
    assert explained["the_disease_reaches_the_boundary"] == ("trauma_limb_hemorrhage_27m",)
    assert explained["artefacts_of_the_probe"] == ("trauma_hemothorax_41m",)
    todas = set(explained["core_declines_to_anchor"]) | set(explained["the_disease_reaches_the_boundary"]) \
        | set(explained["artefacts_of_the_probe"])
    assert todas == set(explained["refusals"])


def test_a3_el_unico_que_alcanza_la_frontera_sin_tratar_lo_hace_por_sus_propios_escritores():
    """La parte de `C-D34` que **es** la enfermedad: sobrevive cuando se le mide con lo suyo.

    `trauma_limb_hemorrhage_27m` es el primer caso de su adaptador, así que el sondeo ya lo medía con sus propios
    escritores: el rechazo no tiene dónde esconderse.
    """
    fila = an.the_boundary_refusals_explained()["refusals"]["trauma_limb_hemorrhage_27m"]
    assert fila["the_probe_measured_another_case"] is False
    assert fila["exception_as_the_figure_records_it"] == "UnresolvedBoundary"
    assert fila["exception_on_its_own_writers"] == "UnresolvedBoundary"
    assert fila["survives_on_its_own_writers"] is True
    assert "effective output reached zero while a pulse is present" in fila["message"]
    assert f"minute {an.PROBE_MINUTES}" in fila["message"]


def test_a4_control_el_otro_caso_del_trauma_si_completa_sus_cinco_minutos_con_los_suyos():
    """El control que hace morder al anterior: el mismo sondeo, la misma familia, **otros** escritores.

    `trauma_hemothorax_41m` se sondea con los escritores de la hemorragia de extremidad --una herida arterial de
    145 mL/min-- porque el sondeo toma `adapter.cases[0]`. Con los suyos corre los cinco minutos y no hay frontera.
    Sin este control, «dos casos del trauma alcanzan la frontera» se leería como enfermedad en los dos.
    """
    fila = an.the_boundary_refusals_explained()["refusals"]["trauma_hemothorax_41m"]
    assert fila["the_probe_measured_another_case"] is True
    assert fila["the_probe_used_the_writers_of"] == "trauma_limb_hemorrhage_27m"
    assert fila["exception_as_the_figure_records_it"] == "UnresolvedBoundary"
    assert fila["exception_on_its_own_writers"] is None
    assert fila["survives_on_its_own_writers"] is False
    assert fila["classification"] == an.AN_ARTEFACT


def test_a5_los_dos_que_no_anclan_no_se_confunden_con_una_frontera():
    """Y los otros dos rechazos siguen siendo lo que eran: el núcleo no ancla un arribo que no es sinusal."""
    explained = an.the_boundary_refusals_explained()
    for case in explained["core_declines_to_anchor"]:
        fila = explained["refusals"][case]
        assert fila["exception_as_the_figure_records_it"] == "ArrivalNotAnchorable"
        assert fila["survives_on_its_own_writers"] is True
        assert "only a sinus arrival is anchored" in fila["message"]
        assert "effective output" not in fila["message"]


def test_a6_no_se_declara_ningun_umbral_y_el_nucleo_lo_dice_de_si_mismo():
    """`C-D34` opción (a) --declarar la regla de colapso-- elegiría dos magnitudes TBD, y no se elige ninguna."""
    explained = an.the_boundary_refusals_explained()
    assert explained["the_core_says_its_own_threshold_is_unset"] is True
    fila = explained["refusals"]["trauma_limb_hemorrhage_27m"]
    assert "the collapse rule is off or its criterion is not met" in fila["message"]
    assert "threshold and dwell are TBD" in fila["message"]


def test_a7_el_sondeo_sigue_corriendo_sin_tratar_y_la_cifra_publicada_no_se_movio():
    """`C-D34` opción (c) --tratar antes de medir-- escondería la frontera, y el apartado 22 lo prohíbe.

    Aquí no se trata a nadie: el horizonte sigue siendo el del sondeo publicado, sin ninguna orden, y la cifra
    publicada sigue valiendo lo que valía. Lo que se añade es el tamaño medido de la decisión pendiente.
    """
    explained = an.the_boundary_refusals_explained()
    figura = an.the_figure_if_each_case_were_probed_on_its_own_writers()
    assert explained["the_probe_treats_nothing"] is True
    assert an.PROBE_MINUTES == 5
    # la cifra publicada, leída de la medición publicada y no de un literal de aquí
    publicada = levels.anchorable_by_the_development_rule()["reachable_by_the_development_rule"]
    assert publicada == 25 == figura["published"] == explained["published_reachable"]
    assert figura["if_probed_on_its_own_writers"] == 26
    assert figura["the_cases_that_would_move"] == ("trauma_hemothorax_41m",)
    assert figura["the_published_figure_is_unchanged_by_this_module"] is True
    assert figura["debt"] == "TD-2651"


def test_a8_esta_capa_no_escribe_nada_en_el_arbol():
    """Sólo lectura: ni un registro, ni un documento, ni un archivo."""
    import ast
    import pathlib
    for name in ("test_boundary_refusals_analysis.py", "test_boundary_refusals.py"):
        tree = ast.parse(pathlib.Path(name).read_text(encoding="utf-8"))
        escrituras = [node.func.attr for node in ast.walk(tree)
                      if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                      and node.func.attr in ("write_text", "write_bytes", "mkdir", "unlink", "seal", "write")]
        assert escrituras == [], (name, escrituras)
