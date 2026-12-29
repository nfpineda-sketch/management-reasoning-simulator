"""La SÉPTIMA familia: que no la haya sale de la medición, y lo que queda en su lugar está medido con su control.

Tres series, y ninguna repite el trabajo de otra:

* **A** -- la regla de la sexta, aplicada con las seis migradas, da **cero** candidatas, y cada familia del banco
  queda descartada por un motivo con su cifra. El control negativo es que la regla **sí** elige cuando algo queda
  por estrenar: se comprueba que con las cinco de entonces elegía `pneumonia`, que es lo que hizo.
* **B** -- el alcance de `preload_congestion` en el único paciente del banco que puede tenerla, con el control
  negativo que separa sus dos barreras y con la sonda del propio núcleo al lado.
* **C** -- el defecto de medición declarado: `congestion_visible` se cumple por empate.

Ninguna prueba toca `clinical_core/`, ninguna elige una magnitud y ninguna corrige un registro sellado.
"""
from __future__ import annotations

import pytest

from phase5_families import seventh_census as s7
from phase5_families import sixth_census as sc


# -- A · la regla, y que no haya séptima ----------------------------------------------------------------------------

def test_a1_las_seis_migradas_salen_del_censo_anterior_y_no_de_una_lista_a_mano():
    """`MIGRATED` se deriva de `sixth_census`: las dos listas no pueden discrepar sin que esto falle."""
    assert s7.MIGRATED == sc.MIGRATED + (sc.CHOSEN,)
    assert len(s7.MIGRATED) == 6
    assert sc.CHOSEN in s7.MIGRATED_BECAUSE and s7.MIGRATED_BECAUSE[sc.CHOSEN]
    assert set(sc.MIGRATED_BECAUSE) < set(s7.MIGRATED_BECAUSE)


def test_a2_lo_que_sigue_sin_estreno_son_los_dos_que_no_son_entradas_de_ninguna_familia():
    found = s7.still_without_a_premiere()
    assert set(found["without_a_premiere_today"]) == {"collapse", "preload_congestion"}
    # El descuento es exacto: lo de antes, menos lo que la quinta y la sexta estrenaron, y nada más.
    assert set(found["before_the_sixth"]) - set(s7.PREMIERED_BY_THE_SIXTH) == \
        set(found["without_a_premiere_today"])
    # Y los dos controles de la lista citada, en los dos sentidos.
    assert found["names_the_core_no_longer_declares"] == ()
    assert found["names_claimed_premiered_that_were_not_pending"] == ()


def test_a3_no_hay_septima_familia_y_cada_una_queda_descartada_con_su_motivo():
    import clinical_cases
    found = s7.the_seventh()
    assert found["candidates_in_order"] == []
    assert found["chosen"] is None
    assert found["there_is_no_seventh_by_this_rule"] is True
    # Ninguna familia del banco queda sin clasificar, y los motivos son los de la regla.
    assert set(found["rejected"]) == set(clinical_cases.FAMILIES)
    assert {row["why"] for row in found["rejected"].values()} <= {
        "YA_MIGRADA", "NINGUN_ARRIBO_SE_ANCLA", "LA_COMPUERTA_DE_LA_SECUENCIA_UNICA_LA_RECHAZA",
        "NO_ESTRENA_NINGUN_MECANISMO_COMUN"}
    migradas = {name for name, row in found["rejected"].items() if row["why"] == "YA_MIGRADA"}
    assert migradas == set(s7.MIGRATED)
    assert found["rule"] == list(sc.RULE)


def test_a4_el_control_negativo_la_regla_si_elige_cuando_queda_algo_por_estrenar():
    """Sin este control, «cero candidatas» no distinguiría una regla que mide de una regla que nunca elige."""
    anterior = sc.the_sixth()
    assert anterior["chosen"] == sc.CHOSEN
    assert anterior["candidates_in_order"], anterior
    # La diferencia entre las dos lecturas es exactamente qué quedaba sin estrenar, no otra cosa de la regla.
    assert anterior["rule"] == s7.the_seventh()["rule"]


# -- B · el alcance de la congestión por precarga --------------------------------------------------------------------

def test_b1_ningun_paciente_del_banco_declara_una_reserva_de_bomba_reducida():
    """HALLAZGO DECLARADO, no un conteo repuntado (`FD-GREEN-21`). Reemplaza a
    `test_b1_el_paciente_no_se_elige_es_el_unico_con_reserva_de_bomba_reducida`, cuya premisa resultó falsa al
    medirla.

    Lo que aquella prueba protegía, y esta sigue protegiendo: que el paciente con el que se mide la congestión por
    precarga **no se elija a mano**, que salga del censo del banco, y que la razón por la que la reserva importa sea
    del núcleo y no de esta capa.

    Lo que cambió, medido: la reserva de 0,5 **no era del paciente**. Hasta `TD-597` (2026-12-29) el adaptador de ACS
    devolvía para sus seis casos una referencia fija de la Fase 2, y esa referencia lleva `pump_reserve = 0.5`; como
    su `sbp = 104` es justo la de `acs_70f_left_main`, la coincidencia tapaba el defecto. Desde que el adaptador
    ancla desde el banco, cada caso ancla **lo que declara**, y ningún caso de `clinical_cases.py` declara reserva
    reducida: el neutro es 1,0. El censo lo mide en vez de afirmarlo
    (`the_reduced_reserve_came_from_the_reference_and_not_from_the_case`).

    La conclusión publicada «no hay séptima familia» **no se invalida: se refuerza**. La congestión por precarga
    pasa de alcanzar **un** paciente a alcanzar **ninguno**, porque `clinical_core.derived.congestion_rate` exige
    reserva menor que la plena. Declarar una reserva reducida para un caso es una **decisión clínica no tomada**, y
    esta prueba no la toma.
    """
    found = s7.pump_reserve_census()
    assert found["with_a_reduced_pump"] == []
    assert found["preload_congestion_reaches_this_many_patients"] == 0
    assert found["the_declared_case_is_the_only_one"] is False
    # el censo creció de 10 a 25 casos anclables, y la guarda del ciclo publicado sigue valiendo en su dirección
    assert found["anchorable_cases"] >= 10
    # la atribución, medida: la referencia la traía y el caso no
    assert found["the_phase_2_reference_reserve"] < 1.0
    assert found["its_reserve_today"] == 1.0
    assert found["the_reduced_reserve_came_from_the_reference_and_not_from_the_case"] is True
    # y el invariante del núcleo que aquella prueba fijaba, intacto: ninguna reserva pasa de la plena
    assert all(row["pump_reserve"] <= 1.0 for row in found["anchorable"].values())


@pytest.fixture(scope="module")
def alcance():
    return s7.preload_reach()


def test_b2_con_sus_escritores_el_volumen_no_cambia_el_agua_pulmonar_a_ningun_volumen(alcance):
    """El hallazgo: el dueño del agua pulmonar la fija y veinte litros la dejan igual que cero."""
    row = alcance["scenarios"]["with_its_writers"]
    assert row["congests_at_any_volume"] is False
    assert row["lowest_volume_that_adds_lung_water_ml"] is None
    assert row["lung_water_is_the_same_at_every_volume"] is True
    assert row["highest_volume_measured_ml"] >= 20000.0
    # Y hay un dueño declarado, que es lo que la regla P2O-3 del núcleo lee.
    assert alcance["lung_water_owners"], alcance
    assert all(row["congestion_writes"] == {} for row in row["per_volume"].values())


def test_b3_el_control_negativo_quitado_el_dueno_el_acoplamiento_si_actua(alcance):
    """Separa las dos barreras: sin el dueño hay congestión, así que no es sólo la rodilla."""
    row = alcance["scenarios"]["without_the_lung_water_owner"]
    assert row["congests_at_any_volume"] is True
    assert row["lowest_volume_that_adds_lung_water_ml"] is not None
    assert row["lung_water_is_the_same_at_every_volume"] is False
    assert row["baseline_without_any_fluid"]["lung_water_at_the_end"] == 0.0
    # La procedencia es la que hace que esto sea un estreno y no un valor que se mueve.
    escriben = [key for volume in row["per_volume"].values() for key in volume["congestion_writes"]]
    assert escriben and all("preload_congestion" in key for key in escriben)


def test_b4_hasta_los_volumenes_clinicos_los_dos_escenarios_son_indistinguibles(alcance):
    """Por qué el control tiene que llegar alto: con los volúmenes que un residente ordena, las dos barreras se ven
    iguales, y de ahí saldría la conclusión equivocada de que la causa es sólo la rodilla."""
    con = alcance["scenarios"]["with_its_writers"]["per_volume"]
    sin = alcance["scenarios"]["without_the_lung_water_owner"]["per_volume"]
    clinicos = [key for key in con if float(key) <= 4000.0]
    assert clinicos, con
    for key in clinicos:
        assert con[key]["congestion_writes"] == sin[key]["congestion_writes"] == {}
        assert con[key]["highest_preload_position"] == pytest.approx(sin[key]["highest_preload_position"])
        assert con[key]["highest_preload_position"] < alcance["the_knee"]


def test_b5_la_rodilla_es_la_segunda_barrera_y_la_sonda_del_nucleo_dice_a_que_volumen_cede(alcance):
    sonda = alcance["the_core_s_own_synthetic_probe"]
    assert sonda["lowest_volume_that_adds_lung_water_ml"] is not None
    # La sonda parte de un llenado más alto, así que cede con menos volumen que el paciente real: eso es la rodilla.
    real = alcance["scenarios"]["without_the_lung_water_owner"]["lowest_volume_that_adds_lung_water_ml"]
    assert sonda["lowest_volume_that_adds_lung_water_ml"] < real
    assert alcance["the_knee"] == pytest.approx(0.85)
    assert alcance["case"]["preload_position_at_arrival"] < alcance["the_knee"]


# -- C · el defecto de medición, declarado y no corregido -------------------------------------------------------------

def test_c1_congestion_visible_se_cumple_por_empate_y_no_por_haber_congestion():
    found = s7.congestion_visible_is_a_tautology()
    assert found["it_is_true"] is True
    assert found["and_there_was_no_congestion"] is True
    assert found["so_it_holds_by_a_tie"] is True
    assert found["lung_water_with_fluid"] == found["lung_water_without_fluid"] == 0.0
    assert found["published_in"].endswith(".json")


#: Lo que persistiría algo si este módulo lo llamara. Se buscan como **llamadas** en el árbol sintáctico y no como
#: texto: `ShadowPhysiologyRunner.open` lleva la palabra `open` y no escribe nada, y una prueba que mirase el texto
#: la denunciaría. El nombre desnudo `open` sí cuenta, porque es el incorporado.
ESCRITORES = ("write_text", "write_bytes", "writelines", "write", "mkdir", "unlink", "rmtree", "dump", "touch")


def _llamadas_que_escriben(ruta) -> list:
    """Las llamadas de un módulo que persistirían algo, leídas del árbol sintáctico y no de su texto."""
    import ast
    arbol = ast.parse(ruta.read_text(encoding="utf-8"))
    found = []
    for nodo in ast.walk(arbol):
        if not isinstance(nodo, ast.Call):
            continue
        func = nodo.func
        if isinstance(func, ast.Attribute) and func.attr in ESCRITORES:
            found.append(f"{func.attr} (linea {nodo.lineno})")
        if isinstance(func, ast.Name) and func.id == "open":
            found.append(f"open (linea {nodo.lineno})")
    return found


def test_c2_el_defecto_se_declara_y_esta_capa_no_persiste_nada():
    """El control de frontera: este módulo declara el defecto y **no escribe** nada, ni en el núcleo ni fuera."""
    import pathlib
    ruta = pathlib.Path(s7.__file__)
    assert "not_repaired_here" in ruta.read_text(encoding="utf-8")
    assert _llamadas_que_escriben(ruta) == []
    # El control positivo del propio detector: sobre un módulo que SÍ escribe, encuentra la llamada.
    import tempfile
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as handle:
        handle.write("import pathlib\npathlib.Path('x').write_text('y')\nopen('z', 'w')\n")
        sonda = pathlib.Path(handle.name)
    try:
        assert len(_llamadas_que_escriben(sonda)) == 2, _llamadas_que_escriben(sonda)
    finally:
        sonda.unlink()


# -- D · el otro acoplamiento sin estreno ----------------------------------------------------------------------------

def test_d1_el_colapso_no_dispara_porque_su_regla_esta_apagada_y_nadie_la_declara():
    """La respuesta no necesita una trayectoria: no hay paciente al que llevar hasta ahí sin elegir dos cifras."""
    found = s7.collapse_reach()
    assert found["the_rule_is_off_by_default"] is True
    assert found["the_default_profile"] == {"collapse_output_threshold": None, "collapse_burden_limit": None}
    assert found["nobody_declares_it"] is True
    assert found["cases_that_declare_the_rule"] == []
    assert found["anchorable_cases"] >= 10
    assert all(row["collapse_output_threshold"] is None and row["collapse_burden_limit"] is None
               for row in found["per_case"].values())


def test_d2_encenderla_exige_las_dos_magnitudes_a_la_vez_y_el_nucleo_falla_cerrado_con_una_sola():
    """El control positivo de la razón que se declara: con una sola de las dos, el núcleo rechaza el perfil."""
    import dataclasses

    import pytest as _pytest
    from clinical_core.derived import DEFAULT_PROFILE
    from clinical_core.state import CoreInvariantError

    for solo_una in ({"collapse_output_threshold": 0.4}, {"collapse_burden_limit": 10.0}):
        with _pytest.raises(CoreInvariantError):
            dataclasses.replace(DEFAULT_PROFILE, **solo_una)
    # Y con las dos, el núcleo lo acepta: lo que falta es elegirlas, no que no se pueda.
    con_las_dos = dataclasses.replace(DEFAULT_PROFILE, collapse_output_threshold=0.4, collapse_burden_limit=10.0)
    assert con_las_dos.collapse_output_threshold == 0.4
    assert con_las_dos.collapse_burden_limit == 10.0


def test_d3_los_dos_acoplamientos_sin_estreno_quedan_explicados_y_ninguno_es_una_familia():
    """El cierre del ciclo: lo que la regla deja sin candidata está contestado uno por uno, con su cifra."""
    pendientes = set(s7.still_without_a_premiere()["without_a_premiere_today"])
    assert pendientes == {"collapse", "preload_congestion"}
    # El colapso: medido, nadie declara su regla.
    assert s7.collapse_reach()["nobody_declares_it"] is True
    # La congestión: medido, hoy no hay NINGÚN paciente posible, y las dos barreras siguen.
    # 2026-12-29 (`FD-GREEN-22`): antes se exigía aquí «un solo paciente posible». La reserva reducida que lo hacía
    # posible venía de la referencia fija de la Fase 2 del adaptador de ACS y no del caso, y `TD-597` la retiró al
    # hacer que los seis anclen desde el banco (ver `test_b1`). Lo que esta prueba protege —que lo que la regla deja
    # sin candidata esté contestado uno por uno, con su cifra— no cambia: la cifra es ahora cero en vez de uno, y
    # cero es una respuesta más fuerte para «no se arregla abriendo una familia», no más débil.
    censo = s7.pump_reserve_census()
    assert censo["preload_congestion_reaches_this_many_patients"] == 0
    assert censo["the_reduced_reserve_came_from_the_reference_and_not_from_the_case"] is True
    # Y ninguno de los dos se arregla abriendo una familia, que es lo que la regla buscaba.
    assert s7.the_seventh()["there_is_no_seventh_by_this_rule"] is True
