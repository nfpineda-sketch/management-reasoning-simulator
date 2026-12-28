"""La cola de familias excluye por tener adaptador, y así no puede ver la familia que traería mecanismo nuevo.

Arnés de **sólo lectura**. No elige familia, no abre ninguna a la sombra, no registra ningún adaptador, no declara
ninguna oportunidad, no toca `clinical_core/` ni el lector, y no aprueba nada.

QUÉ FALTABA. `TD-353` concluyó que «**ninguna familia candidata pasa a la vez las dos medidas publicadas**»: la cola,
ordenada por vías comunes que mueven sus propias órdenes, deja al síndrome coronario agudo (6 vías, **0** cursos
distinguibles) y a la embolia pulmonar (5 vías, **1** curso), y la compuerta medida de la secuencia única pide un mínimo
de **2**. Lo que no se midió es **qué deja fuera esa cola antes de ordenar nada**.

LO QUE RESULTA

  * **Cinco familias pasan la compuerta y están fuera de la cola.** `anaphylaxis` (3 cursos), `trauma` (3), `asthma`
    (3), `bradycardia` (2) y `pneumonia` (2). Cuatro de ellas quedan fuera por `NO_TIENE_ADAPTADOR_DE_SOMBRA` y la
    quinta, `asthma`, por `NINGUNA_VIA_COMUN_MUEVEN_SUS_ORDENES`.
  * **La condición de entrada a la cola es tener adaptador de sombra**, y el criterio de orden —cuántas vías comunes
    mueven sus propias órdenes— **sólo se puede calcular donde ya hay adaptador**. Es decir: la cola premia a las
    familias cuyos mecanismos **ya están migrados**, de modo que **estructuralmente no puede proponer** una familia que
    **añadiría** un mecanismo, que es justamente lo que el encargo pide al ampliar «sin duplicar mecanismos».
  * **Y la familia que `TD-537` identificó como la única de la cola con mecanismo propio nuevo —`bradycardia`, con sus
    tres mecanismos y ninguna de sus seis acciones mapeada— PASA la compuerta**, con 2 cursos distinguibles. `TD-353` no
    la vio porque la excluyó antes de medir, por no tener adaptador.
  * Cruce con `TD-532`, que midió tres adaptadores **escritos y no registrados** —anafilaxia, hipoglucemia e infección
    respiratoria—: **dos de ellos** (`anaphylaxis` y `pneumonia`) están entre las cinco que pasan la compuerta y quedan
    fuera, de modo que su exclusión depende de una **decisión de registro pendiente**, no de que les falte el trabajo.
    `bradycardia` y `trauma`, en cambio, no tienen adaptador escrito en absoluto.

LO QUE ESTO NO RESUELVE. No elige familia ni propone abrir ninguna. `TD-353` sigue abierta en sus dos decisiones —qué se
hace con las familias que la compuerta rechaza (`FD-CASES-06`, `TD-226`) y cuál de las dos compuertas es la de registro
(`FD-CASES-05`)—, y ahora con una tercera a la vista: **si la cola debe ordenarse por un criterio que sólo pueden
cumplir las familias ya migradas**.
"""
from __future__ import annotations

import pytest

import test_family_priorities_analysis as fp

MINIMO = fp.MINIMUM_DISTINGUISHABLE
#: Lo que `TD-353` midió dentro de la cola: las dos únicas candidatas, y las dos rechazadas por la compuerta.
EN_LA_COLA = ("acs", "pulmonary_embolism")
#: Fuera de la cola y pasando la compuerta, medido.
FUERA_Y_PASAN = ("anaphylaxis", "asthma", "bradycardia", "pneumonia", "trauma")
#: La razón de exclusión de cuatro de esas cinco.
SIN_ADAPTADOR = "NO_TIENE_ADAPTADOR_DE_SOMBRA"


def _prioridad() -> dict:
    return fp.priority(fp.families())


def _por_familia(entradas) -> dict:
    return {entrada["family"]: entrada for entrada in entradas}


# == 1 · lo que TD-353 midió, reproducido ==========================================================================
def test_a1_la_cola_tiene_dos_candidatas_y_la_compuerta_rechaza_a_las_dos():
    cola = _por_familia(_prioridad()["queue"])
    assert tuple(sorted(cola)) == tuple(sorted(EN_LA_COLA)), sorted(cola)
    for familia, entrada in cola.items():
        assert entrada["the_measured_gate_refuses_it"] is True, (familia, entrada)
        assert entrada["distinguishable_courses"] < MINIMO, (familia, entrada)


# == 2 · cinco familias pasan la compuerta y están fuera de la cola =================================================
def test_b1_cinco_familias_pasan_la_compuerta_fuera_de_la_cola():
    fuera = _por_familia(_prioridad()["left_out"])
    pasan = sorted(familia for familia, entrada in fuera.items()
                   if entrada["the_measured_gate_refuses_it"] is False
                   and entrada["reason"] != "CONSOLIDADA_EN_ESTE_CICLO")
    assert tuple(pasan) == FUERA_Y_PASAN, pasan


@pytest.mark.parametrize("familia", [f for f in FUERA_Y_PASAN if f != "asthma"])
def test_b2_cuatro_de_ellas_quedan_fuera_por_no_tener_adaptador(familia):
    entrada = _por_familia(_prioridad()["left_out"])[familia]
    assert entrada["reason"] == SIN_ADAPTADOR, entrada
    assert entrada["distinguishable_courses"] >= MINIMO, entrada


def test_b3_y_la_quinta_por_no_mover_ninguna_via_comun():
    entrada = _por_familia(_prioridad()["left_out"])["asthma"]
    assert entrada["reason"] == "NINGUNA_VIA_COMUN_MUEVEN_SUS_ORDENES", entrada
    assert entrada["shared_pathways"] == 0, entrada


# == 3 · la condición de entrada es tener adaptador, y el criterio sólo se calcula donde lo hay ====================
def test_c1_entrar_en_la_cola_exige_adaptador_de_sombra():
    for entrada in _prioridad()["queue"]:
        assert entrada["has_an_adapter"] is True, entrada


def test_c2_sin_adaptador_el_criterio_de_orden_ni_siquiera_tiene_valor():
    """Por eso la cola no puede proponer una familia que **añadiría** una vía: no sabe contarle ninguna."""
    fuera = _por_familia(_prioridad()["left_out"])
    for familia, entrada in fuera.items():
        if entrada["reason"] == SIN_ADAPTADOR:
            assert entrada["shared_pathways"] is None, (familia, entrada)


def test_c3_el_criterio_declarado_es_el_de_las_vias_ya_movidas():
    criterio = str(_prioridad()["criterion"])
    assert "vías comunes" in criterio and "órdenes" in criterio, criterio


# == 4 · la bradicardia pasa la compuerta y la cola no la vio ======================================================
def test_d1_la_bradicardia_pasa_la_compuerta():
    entrada = _por_familia(_prioridad()["left_out"])["bradycardia"]
    assert entrada["distinguishable_courses"] == 2, entrada
    assert entrada["the_measured_gate_refuses_it"] is False, entrada


def test_d2_y_es_la_que_TD_537_midio_sin_ninguna_accion_mapeada():
    """`TD-537` midió que sus seis acciones no las mapea ningún adaptador registrado. Aquí sólo se comprueba el enlace,
    no se vuelve a medir: la bradicardia es la familia de la cola con mecanismo propio nuevo, y pasa la compuerta."""
    import test_family_queue_requirements as fq
    assert "bradycardia" in fq.COLA
    acciones = fq._acciones("bradycardia")
    mapeado = fq._mapeado_por_la_sombra()
    todas = {accion for lista in acciones.values() for accion in lista}
    assert todas and not (todas & mapeado), (sorted(todas), sorted(todas & mapeado))


def test_d3_la_conclusion_de_TD_353_vale_dentro_de_la_cola_no_fuera():
    """Esto es el hallazgo: la frase «ninguna candidata pasa a la vez las dos medidas» es cierta **de la cola**."""
    prioridad = _prioridad()
    dentro = [e for e in prioridad["queue"] if e["the_measured_gate_refuses_it"] is False]
    fuera = [e for e in prioridad["left_out"]
             if e["the_measured_gate_refuses_it"] is False and e["reason"] != "CONSOLIDADA_EN_ESTE_CICLO"]
    assert dentro == [], dentro
    assert len(fuera) == len(FUERA_Y_PASAN), [e["family"] for e in fuera]


# == 5 · nada se abrió =============================================================================================
def test_e1_este_arnes_no_registra_adaptadores_ni_abre_familias():
    import runtime_shadow_families as rsf
    assert len(rsf.ADAPTERS) == 6, sorted(rsf.ADAPTERS)
    assert "bradycardia" not in rsf.ADAPTERS


def test_e2_y_no_edita_el_nucleo():
    import subprocess
    salida = subprocess.run(["git", "status", "--short", "clinical_core/"],
                            capture_output=True, text=True, check=True).stdout.strip()
    assert salida == "", salida
