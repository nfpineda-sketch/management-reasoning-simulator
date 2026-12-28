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

#: `TD-549`, 2026-12-28: `anaphylaxis` y `pneumonia` ya tienen adaptador registrado (sin autoridad de ejecución),
#: así que **no** salen por no tenerlo. Salen por otra razón, y el defecto de `TD-543` sigue en pie: la cola las
#: sigue dejando fuera y sigue sin poder decir qué mecanismo les falta.
#: 2026-12-28, al abrir la Enmienda 6: `bradycardia` **ganó** su adaptador registrado (décimo del registro), así que
#: dejó de salir por no tenerlo y pasó a salir por no estar medida. Para que este arnés no vuelva a quedarse con una
#: lista vieja cada vez que se registra uno, la partición se **deriva** del registro en vez de fijarse aquí: lo único
#: declarado es qué familias se esperan en total.
_CANDIDATAS = ("anaphylaxis", "bradycardia", "hypoglycemia", "pneumonia", "renal_colic", "trauma")


def _sin_adaptador_hoy() -> tuple:
    import runtime_shadow_families as rsf
    return tuple(f for f in _CANDIDATAS if f not in rsf.REGISTERED_ADAPTERS)


def _registradas_sin_medicion() -> tuple:
    import runtime_shadow_families as rsf
    return tuple(f for f in _CANDIDATAS if f in rsf.REGISTERED_ADAPTERS)


SIN_ADAPTADOR_HOY = _sin_adaptador_hoy()
REGISTRADAS_SIN_MEDICION = _registradas_sin_medicion()
NO_MEDIDA = "LA_MATRIZ_DE_MECANISMOS_NO_LA_MIDIO"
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
    """`TD-549`: de las cinco, las que salen por no tener adaptador son hoy `bradycardia` y `trauma`;
    `anaphylaxis` y `pneumonia` ya lo tienen y salen por no estar medidas por la matriz. En las cuatro el defecto
    de `TD-543` es el mismo: quedan fuera y la cola no dice qué mecanismo les falta.
    """
    entrada = _por_familia(_prioridad()["left_out"])[familia]
    esperado = SIN_ADAPTADOR if familia in SIN_ADAPTADOR_HOY else NO_MEDIDA
    assert entrada["reason"] == esperado, entrada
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
    """`TD-549`: el registro creció por autorizaciones del 2026-12-28, no por este arnés, y las familias vivas de la
    sombra siguen siendo dos.

    Lo que esta prueba protege es que **importar este arnés no registre nada**, no un número concreto: el número lo
    mueven otras líneas (el décimo adaptador, el de `bradycardia`, se registró al abrir la Enmienda 6) y fijarlo aquí
    sólo hacía que esta prueba se pusiera roja por el trabajo legítimo de otra. Se mide la invariancia de verdad:
    el registro es el mismo antes y después de ejercitar este arnés, y los certificados siguen siendo seis.
    """
    import runtime_shadow as rs
    import runtime_shadow_families as rsf
    antes = sorted(rsf.REGISTERED_ADAPTERS)
    _prioridad(), _huecos()
    assert sorted(rsf.REGISTERED_ADAPTERS) == antes, "este arnés registró un adaptador"
    assert len(rsf.ADAPTERS) == 6, sorted(rsf.ADAPTERS)
    assert set(rsf.ADAPTERS) <= set(rsf.REGISTERED_ADAPTERS)
    assert sorted(f for f, a in rsf.REGISTERED_ADAPTERS.items() if a.live) == sorted(rs.LIVE_FAMILIES) \
        == ["gi_bleed", "opioid"]


def test_e2_y_no_edita_el_nucleo():
    import subprocess
    salida = subprocess.run(["git", "status", "--short", "clinical_core/"],
                            capture_output=True, text=True, check=True).stdout
    # FD-A6-08: del núcleo sólo puede tocarse lo que la etapa ACTIVA del linaje declara —sus archivos y las
    # inserciones de su reversión—, porque abrir una enmienda lo edita por el único camino que el linaje admite.
    # Antes se exigía que `clinical_core/` no tuviera NINGÚN cambio; ahora, ninguno fuera de esa declaración: es
    # más estrecho, no más laxo. Ver `test_phase6_transition_analysis.undeclared_edits`.
    import test_phase6_transition_analysis as _tr6
    _tocados = [linea[3:].strip() for linea in salida.splitlines() if linea.strip()]
    assert _tr6.undeclared_edits(_tocados, forbidden=()) == [], _tocados


# == 6 · la lectura de huecos: tener adaptador ya no los oculta (`TD-549`) =========================================
def _huecos():
    return {e["family"]: e for e in fp.missing_mechanisms(fp.families())["families"]}


def test_f1_la_lectura_cubre_las_doce_familias():
    """La cola propone candidatas y por eso excluye; esta lectura recorre **todas**, con adaptador o sin él."""
    huecos = _huecos()
    cola = _prioridad()
    assert len(huecos) == 12, sorted(huecos)
    assert len(cola["queue"]) + len(cola["left_out"]) == 12
    assert set(huecos) == {e["family"] for e in cola["queue"] + cola["left_out"]}


def test_f2_la_cabeza_de_la_cola_no_mapea_ninguna_de_sus_acciones():
    """El hallazgo: `acs` encabeza la cola por vías comunes y, medido aparte, **ninguna** de sus tres acciones
    definitivas llega a un contribuyente del núcleo. Tener adaptador estaba ocultando exactamente esto.
    """
    cabeza = _prioridad()["queue"][0]["family"]
    entrada = _huecos()[cabeza]
    assert entrada["has_an_adapter"] is True
    assert len(entrada["declared_actions_with_no_core_contributor"]) == entrada["declared_actions"], entrada


def test_f3_una_familia_sin_adaptador_ya_no_queda_muda():
    """Antes salía de la cola con `NO_TIENE_ADAPTADOR_DE_SOMBRA` y nada más. Ahora dice cuántas acciones declara
    que ningún contribuyente recibe, que es la pregunta del mandato.
    """
    for familia in SIN_ADAPTADOR_HOY:
        entrada = _huecos()[familia]
        assert entrada["has_an_adapter"] is False
        assert entrada["declared_actions"] > 0
        assert len(entrada["declared_actions_with_no_core_contributor"]) == entrada["declared_actions"]
        assert entrada["its_magnitudes_are_inside_the_core_digest"] is None


def test_f4_las_tres_registradas_tienen_sus_magnitudes_fuera_del_digesto():
    huecos = _huecos()
    for familia in REGISTRADAS_SIN_MEDICION:
        assert huecos[familia]["its_magnitudes_are_inside_the_core_digest"] is False, familia
    import runtime_shadow_families as rsf
    for familia in rsf.CERTIFIED_FAMILIES:
        assert huecos[familia]["its_magnitudes_are_inside_the_core_digest"] is True, familia


def test_f5_la_lectura_no_ordena_ni_abre_nada():
    lectura = fp.missing_mechanisms(fp.families())
    assert "queue" not in lectura and "head" not in lectura
    assert "No es un orden" in lectura["what_it_is_not"]
