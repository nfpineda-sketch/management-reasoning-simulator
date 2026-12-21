"""Enmienda 5: lo que la implementación candidata de su primera pieza mide, y lo que no decide.

Lo que protege: que la pieza entre por donde el contrato de inserción dice y por ningún otro sitio; que las tres
reglas de combinación den resultados **distintos** sobre el mismo paciente, que es la razón por la que la elección
es una decisión y no un detalle; y que lo que la pieza cambia en la tercera familia sea exactamente lo que faltaba.

Lo que NO protege: ninguna regla está elegida, ninguna ganancia aprobada, la enmienda no está abierta y nada de esto
corre en ninguna pantalla.
"""
from __future__ import annotations

# La condición es el ESTADO REAL del linaje, no una variable de entorno: mientras un sucesor está en certificación la
# compuerta rechaza el núcleo activo —y hace bien—, y entonces estas pruebas se saltan solas.
import pytest


# PHASE2_AMENDMENT_5: el porton va por MARCA y no por `skipif`, porque un `skipif` se evalua al importar el modulo y
# la vista previa de certificacion instala su parche despues: asi estas mediciones se saltaban tambien con la vista
# previa puesta. La garantia no cambia; la comprobacion vive en `conftest._lineage_gated_marker`.
pytestmark = pytest.mark.lineage_gated

import test_core_amendment_5_candidate as candidate            # noqa: E402
import test_core_hypoglycemia_family as hypoglycemia           # noqa: E402


# -- A. qué es y qué no es --------------------------------------------------------------------------------------
def test_a1_no_edita_el_nucleo_ni_escribe_su_nivel_y_nada_esta_elegido():
    said = candidate.statement()
    assert said["edits_the_core"] is False and said["writes_the_core_level"] is False
    assert said["read_by_any_registered_adapter"] is False and said["clinically_approved"] is False
    assert said["chosen_rule"] is None and said["approved_gain"] is None
    assert len(said["rules"]) == 3
    # y lo que reutiliza son las piezas del núcleo, nombradas
    assert "encephalopathy.burden_after" in said["reuses"]
    assert "systemic_consciousness.category_index" in said["reuses"]


def test_a2_la_combinacion_falla_cerrado_ante_una_regla_o_una_senal_que_no_representa():
    for bad in ("AVERAGE", "", None, 1):
        with pytest.raises(candidate.NotPartOfThisCandidate):
            candidate.combine(0.5, 0.5, bad)
    for bad in (-0.1, 1.1, float("nan")):
        with pytest.raises(candidate.NotPartOfThisCandidate):
            candidate.combine(bad, 0.5, candidate.MAXIMUM)
        with pytest.raises(candidate.NotPartOfThisCandidate):
            candidate.combine(0.5, bad, candidate.MAXIMUM)


def test_a3_cada_regla_hace_lo_que_su_nombre_dice():
    assert candidate.combine(0.4, 0.7, candidate.MAXIMUM) == 0.7
    assert candidate.combine(0.4, 0.7, candidate.BOUNDED_SUM) == pytest.approx(1.0)
    assert candidate.combine(0.4, 0.3, candidate.BOUNDED_SUM) == pytest.approx(0.7)
    assert candidate.combine(0.4, 0.7, candidate.OXYGEN_PRIORITY) == 0.4
    assert candidate.combine(0.0, 0.7, candidate.OXYGEN_PRIORITY) == 0.7, "sin déficit, la glucosa cuenta"


# -- B. la decisión que la inserción obliga a tomar, medida ------------------------------------------------------
def test_b1_las_tres_reglas_dan_niveles_distintos_sobre_el_mismo_paciente():
    """EL NÚMERO QUE LA DECISIÓN NECESITA. Una hemorragia digestiva con rescate tardío y una hipoglucemia
    concurrente: elegir la regla mueve el nivel observable **dos categorías**, de 1 a 3. No es un detalle de
    implementación, y por eso la elección es una decisión docente y no una preferencia técnica."""
    said = candidate.the_double_insult()
    por_regla = said["by_rule"]
    assert por_regla[candidate.OXYGEN_PRIORITY]["worst_level"] == 1
    assert por_regla[candidate.MAXIMUM]["worst_level"] == 2
    assert por_regla[candidate.BOUNDED_SUM]["worst_level"] == 3
    # y las cargas ordenan igual que los niveles: prioridad < máximo < suma
    cargas = [por_regla[rule]["peak_burden"] for rule in
              (candidate.OXYGEN_PRIORITY, candidate.MAXIMUM, candidate.BOUNDED_SUM)]
    assert cargas == sorted(cargas) and cargas[0] < cargas[-1]
    assert said["chosen_rule"] is None and said["clinically_approved"] is False


def test_b2_el_nucleo_de_hoy_ve_menos_que_cualquiera_de_las_tres():
    """Hoy el compuesto sólo mira la entrega, así que de las dos cosas que tiene el paciente ve una."""
    said = candidate.the_double_insult()
    assert said["core_worst_level"] == 1
    assert all(item["worst_level"] >= said["core_worst_level"] for item in said["by_rule"].values())
    assert said["by_rule"][candidate.BOUNDED_SUM]["worst_level"] > said["core_worst_level"]


def test_b3_todas_recuperan_al_rescate_porque_la_dinamica_es_la_del_nucleo():
    """La pieza no cambia la reversibilidad: con las tres reglas el paciente vuelve al nivel 0 tras el rescate."""
    said = candidate.the_double_insult()
    assert {item["final_level"] for item in said["by_rule"].values()} == {0}


# -- C. lo que la pieza cambia en la tercera familia ---------------------------------------------------------------
def test_c1_con_la_pieza_el_paciente_deja_de_llegar_despierto_a_26_mg_dl():
    """El cierre del bucle: medido en el motor, hoy una glucemia de 118 a 26 mg/dL no mueve la consciencia en
    ninguna de las 181 filas. Con la pieza puesta, el mismo paciente llega a nivel 3."""
    said = candidate.the_hypoglycaemia_alone()
    assert said["engine_levels_today"] == [0], "hoy: despierto todo el curso"
    assert said["with_the_piece_worst_level"] == 3
    assert said["with_the_piece_levels"] == [0, 0, 2, 3]
    assert said["heart_rate"] == [80.0, 91.0], "la mitad adrenérgica ya corría, y sigue igual"


def test_c2_el_compuesto_sale_del_nucleo_y_el_candidato_solo_pone_la_fuente():
    """Que la pieza no traiga física propia: el nivel de cada fila sale de `category_index` sobre la carga que
    `burden_after` integró, con las constantes del perfil."""
    from clinical_core import systemic_consciousness as sc
    said = candidate.the_double_insult()
    assert said["states"] == 301
    lectura = candidate.course(*candidate_states(), rule=candidate.MAXIMUM)
    for row in lectura["rows"]:
        assert row["consciousness_level"] == sc.category_index(row["systemic_burden"])
        assert row["signal"] == pytest.approx(max(row["oxygen_signal"], row["glucose_signal"]))


def candidate_states():
    """La misma trayectoria del doble insulto, para una prueba que mire fila por fila."""
    import test_core_bidirectional_consciousness as bidirectional
    states, anchors, profile = bidirectional.late_rescue_states(rescue_at=120, horizon=300)
    glucose = [118.0 + (38.0 - 118.0) * min(minute, 120) / 120 if minute <= 120
               else 38.0 + (112.0 - 38.0) * min(1.0, (minute - 120) / 60.0) for minute in range(len(states))]
    return states, anchors, profile, glucose
