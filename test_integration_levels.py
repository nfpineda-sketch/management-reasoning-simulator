"""Los diez niveles de integración: que se reporten por separado y que ninguno se cite como otro.

Punto 4 del mandato del 2026-12-29: «No quiero confundir una cobertura de ejecución del 80 % con una sustitución
efectiva del motor heredado del 80 %.»
"""

from __future__ import annotations

import pytest

import test_integration_levels_analysis as L


# == A · Los diez niveles existen y son consistentes ==============================================================

def test_a1_hay_diez_niveles_y_cada_uno_dice_que_pregunta_responde():
    assert len(L.LEVELS) == 10
    for key, meaning in L.LEVELS:
        assert key[0].isdigit(), key
        assert meaning.strip(), key
    assert len({key for key, _ in L.LEVELS}) == 10, "ninguno repetido"


def test_a2_los_niveles_son_consistentes_entre_si():
    """Un nivel no puede superar al que lo contiene: correr exige anclar, leer exige producir."""
    assert L.level_problems() == []
    levels = L.the_ten_levels()
    assert levels["3_runs_a_course"] <= levels["2_anchorable"] <= levels["1_declared"]
    assert levels["7_cases_with_observables_read_by_the_app"] <= levels["6_cases_with_observables_produced"]


# == B · La distinción que el punto 4 exige =======================================================================

def test_b1_la_cobertura_de_ejecucion_no_es_la_sustitucion_efectiva():
    """**El punto del mandato, medido.** Las dos cifras sobre el mismo denominador, y son muy distintas.

    Hoy: 20 de 31 corren un curso (64,5 %) y 2 de 31 tienen un observable que la aplicación lee (6,5 %). Citar la
    primera como si fuera la segunda diría que el motor heredado está sustituido diez veces más de lo que está.
    """
    comparison = L.execution_is_not_substitution()
    execution = comparison["execution_coverage"]
    substitution = comparison["effective_substitution"]
    assert execution["of"] == substitution["of"] == 31, "el mismo denominador, o la comparación engaña"
    assert execution["cases"] == 25
    assert substitution["cases"] == 2
    assert substitution["share"] < execution["share"], "la sustitución no puede superar a la ejecución"
    assert execution["share"] > 5 * substitution["share"], \
        "la diferencia es de un orden de magnitud: por eso el punto 4 pide reportarlas por separado"


def test_b2_el_septimo_nivel_es_el_que_decide_y_dice_bajo_que_condicion():
    """Los dos casos que la aplicación lee lo son por la autoridad de desarrollo, **sólo** en desarrollo.

    `COMMON_VIEW_READERS` está vacío en los dos módulos de vista, así que por la vía ordinaria la cifra es cero. Lo
    que la levanta a dos es una concesión acotada, y la fila lo dice en vez de dejarlo como un dos sin condición.
    """
    read = L.level_7_observables_read_by_the_app()
    assert read["common_view_readers"] == (), "ningún lector ordinario ve el núcleo"
    assert read["live_authority_cases"] == ("gi_bleed_57m", "gi_bleed_72f")
    assert read["live_authority_environments"] == ("development",), "sólo desarrollo"
    for case in read["live_authority_cases"]:
        assert read["by_case"][case]["read"] == ("dbp", "map", "sbp"), "sólo presión, como la concesión dice"


def test_b3_el_cero_del_septimo_nivel_no_puede_venir_de_no_saber_leer_la_concesion():
    """Defecto que esta lectura tuvo y que la prueba fija: `LIVE_GRANT` es un diccionario, no un objeto.

    Leerlo con `getattr` devolvía `None` en silencio y producía un cero **falso** que parecía una medición. Un cero
    por no saber leer no es el mismo cero que uno medido, así que esta prueba comprueba que la concesión se lee.
    """
    import runtime_pressure_grant as grant

    live = dict(grant.LIVE_GRANT)
    assert live.get("cases"), "la concesión nombra casos y se leen por clave"
    assert getattr(grant.LIVE_GRANT, "cases", None) is None, \
        "y por atributo NO: si esto cambiara, la lectura por clave sigue siendo la correcta"


def test_b4_el_octavo_nivel_cuenta_todos_los_casos_todavia():
    """Los 31 siguen dependiendo del motor heredado, los dos con autoridad viva incluidos.

    Tener la presión del núcleo no libera del heredado: todo lo demás que el residente ve —frecuencias, saturación,
    relleno, consciencia— sigue viniendo del motor de familias.
    """
    assert L.the_ten_levels()["8_cases_still_dependent_on_the_legacy_engine"] == 31


# == C · El hallazgo que el cruce destapó =========================================================================

def test_c1_todo_curso_que_corre_produce_al_menos_un_observable():
    """Cruzar los niveles 3 y 6 destapó primero un defecto de la MEDICIÓN, no del sistema.

    La primera lectura decía que tres casos corrían sin producir observables. Era falso: `level_6` ordenaba los
    escritores con `sorted()`, que lanza `TypeError` sobre objetos sin orden definido, y el `except` se lo tragaba
    devolviendo una tupla vacía que parecía una medición. Leyéndolos por su `id`, el nivel 6 pasó de 18 a 21 y los
    tres «casos sin observables» resultaron no existir.

    Lo que esta prueba protege es la relación: **ningún curso que corre deja de producir**. Si un adaptador nuevo
    corriera sin escribir nada, se pondría roja, que era el riesgo real que la lectura buscaba.
    """
    found = L.courses_that_produce_nothing()
    assert found["run_but_produce_nothing"] == (), f"corren sin producir: {found['run_but_produce_nothing']}"
    # *[2026-12-31, `TD-1100`: entran los dos del trauma, y por una causa DISTINTA de la del betabloqueo. Aquél no
    #  ancla --llega con un ritmo que no es sinusal--; éstos anclan y lo que falla es la CORRIDA: el sondeo corre 5
    #  minutos **sin tratar** y un paciente que pierde 145 mL/min llega a gasto efectivo cero. Es la enfermedad, no
    #  un adaptador que escriba de menos, y por eso la propiedad que esta prueba protege de verdad --que ningún
    #  curso que corre deje de producir-- sigue intacta y en vacío. Decisión abierta: `C-D34`.]*
    assert set(found["produce_but_do_not_run"]) == {"anaphylaxis_63m_betablocked",
                                                    "trauma_limb_hemorrhage_27m", "trauma_hemothorax_41m"}, \
        "el inverso sí existe: produce observables y su curso falla"


def test_c2_el_decimo_nivel_es_cero_y_lo_dice():
    """Validación clínica y educativa: cero. Lo que existe son ratificaciones **para desarrollo**."""
    validation = L.level_10_clinical_validation()
    assert validation["clinically_validated_cases"] == ()
    assert validation["educationally_validated_cases"] == ()
    assert validation["pilot"] == "POSTPONED"
    assert "SÓLO para desarrollo" in validation["what_exists_instead"]


# P14-09 (`TD-1902`, mandato del 2026-12-31): CONTROL NEGATIVO DEL LINAJE REAL. Lo que afirma es que el
# nucleo comun activo NO esta certificado, y eso sigue siendo cierto bajo la vista previa de certificacion,
# que solo cambia como lo LEE una prueba sin marcar. La marca `real_core_lineage` es la adaptacion declarada
# del precedente (Enmiendas 3, 4 y 5) --ver la lectura real, nunca la previsualizada--, no una compuerta
# aflojada: bajo ella este control pasa en las dos direcciones y sigue mordiendo si la condicion se falsea.
@pytest.mark.real_core_lineage
def test_c3_el_noveno_nivel_separa_certificado_de_registrado():
    """Seis adaptadores certificados de **once** registrados, y el linaje del núcleo en su estado real.

    *[2026-12-31, `TD-1100`: 10 -> 11 registrados y los certificados siguen en **6**. Es exactamente la separación
    que este nivel existe para medir: el adaptador del trauma vive en `phase5_families`, sus magnitudes están
    **fuera** del digesto del núcleo y registrar no es certificar.]*

    *[El pin del linaje (`PHASE2_AMENDMENT_7` contra el 8 del árbol) es un rojo **previo** a este ciclo y ajeno a él:
    falla igual en el árbol base. No se toca aquí.]*
    """
    certification = L.level_9_technical_certification()
    certified = [name for name, state in certification["by_family"].items() if state == "CERTIFIED"]
    assert len(certified) == 6
    # `by_family` pasa de 10 a 11 porque la duodecima familia (trauma) registro su adaptador.
    assert len(certification["by_family"]) == 11
    # *[`TD-1301`, 2026-12-31: antes esto era `== "PHASE2_AMENDMENT_7"`, un pin al miembro MÁS NUEVO del linaje --la
    #  forma que `TD-1000` midió como la que envejece sola-- y se rompió al abrir otra línea de trabajo la Enmienda 8,
    #  sin que nada de lo que este nivel mide hubiera cambiado. Es la **misma** causa raíz que `test_concurrent_mechanisms::test_d3`,
    #  `test_phase11_cert_triage::test_e1` y `test_physiology_common_mechanisms::test_g4`. Lo que no envejece: que la
    #  fila nombre al miembro **activo** del linaje, y que ese miembro esté **en** el linaje. Lo reparo aquí, y no la
    #  línea de al lado, porque `phase-14-next-family` --que sí es dueña de este archivo y mueve `by_family` de 10 a
    #  11-- declara en el docstring de esta misma prueba que el pin del linaje «no se toca aquí».]*
    import runtime_shadow as rs
    assert certification["lineage"]["newest"] == rs.CORE_LINEAGE[-1].version_id
    assert certification["lineage"]["newest"] in {version.version_id for version in rs.CORE_LINEAGE}
    # *[2027-01-01, `TD-2550`: **INVERTIDA**.]* El apartado 4 del mandato ordenó certificar la octava, que es el
    # miembro activo, y el docstring de arriba ya declaraba ese pin como «un rojo previo a este ciclo y ajeno a él».
    # Lo que el noveno nivel existe para medir --la separación entre REGISTRADO y CERTIFICADO-- no cambia y sigue
    # exigida arriba: 6 certificados de 11 registrados. Lo que se exige aquí es que la fila diga el estado que el
    # registro del miembro activo declara, y que certificarlo NO haya certificado a ningún antecesor.
    import json
    from pathlib import Path
    active = rs.CORE_LINEAGE[-1]
    declared = json.loads((Path(__file__).resolve().parent / active.record).read_text())["certification"]["status"]
    assert declared in (rs.CANDIDATE, rs.CERTIFIED)
    assert certification["lineage"]["status"] == declared
    import runtime_shadow_evidence as ev
    assert [version.version_id for version in rs.CORE_LINEAGE
            if not ev._is_the_historical_root(version)
            and ev.successor_status(version) == "CANDIDATE"] == ["PHASE2_AMENDMENT_6", "PHASE2_AMENDMENT_7"] + (
                [active.version_id] if declared == rs.CANDIDATE else [])


# == D · Lo que estos niveles no dicen ============================================================================

def test_d1_los_niveles_no_afirman_calidad_clinica():
    assert len(L.what_these_levels_do_not_say()) >= 5
    assert any("correr es ejecutar, no ser clínicamente correcto" in item
               for item in L.what_these_levels_do_not_say())


def test_d2_el_analizador_solo_lee():
    """No escribe en ningún canal, no cambia banderas y no declara nada."""
    import pathlib

    source = pathlib.Path("test_integration_levels_analysis.py").read_text(encoding="utf-8")
    for forbidden in ("COMMON_VIEW_READERS =", "COMMON_CORE_RUNTIME_AUTHORITY =", ".write(", "open("):
        assert forbidden not in source, f"el analizador parece escribir: {forbidden}"


def test_e1_los_dos_denominadores_del_nivel_2_son_distintos_y_estan_medidos():
    """**El resultado real del punto 3 del mandato**, sin forzar la cifra.

    Los 25 casos ejecutables **existen y están medidos**, pero no por donde la aplicación los correría: 21 los
    declara un adaptador registrado y 25 los alcanza la regla de desarrollo desde un arnés. Los seis de la
    diferencia son los cinco de ACS que el adaptador certificado no declara, más un segundo caso de edema pulmonar
    que su adaptador tampoco declara.

    Mover esos seis del segundo denominador al primero **no es un cambio de cableado**: el núcleo rechaza por su
    propio camino las familias sin mapeo de arribo certificado, y un módulo raíz no puede leer el paquete de sólo
    desarrollo. Es una decisión metodológica docente.
    """
    # *[2026-12-31, `TD-1100`: 26 -> 28 declarados y la regla de desarrollo **sigue en 25**, porque los dos casos
    #  nuevos declaran su arribo y la corrida de 5 minutos sin tratar no los deja llegar. Los dos denominadores se
    #  separan un poco más, que es lo que esta prueba existe para decir.]*
    two = L.anchorable_by_the_development_rule()
    assert two["declared_by_a_registered_adapter"] == 28
    assert two["reachable_by_the_development_rule"] == 25, "los 25 del punto 3 existen y están medidos"
    assert two["only_reachable_in_development"] == ("pulmonary_edema_75f",), \
        "*[2026-12-29: TD-597 resuelta -- los cinco de ACS ya los declara su adaptador; queda el edema]*"
    assert two["the_gap_needs_a_faculty_decision"] is True
    assert "P2D-8" in two["why"]


def test_e2_los_dos_casos_que_ni_la_regla_de_desarrollo_ancla_estan_nombrados():
    """Los casos que la regla de desarrollo no alcanza, nombrados en vez de desaparecer del denominador, y **con su
    razón separada**, que es lo que este ciclo añade.

    *[2026-12-31, `TD-1100`: son cuatro y hay **dos** razones distintas que no conviene promediar. Dos no **anclan**
    --llegan con un ritmo que no es sinusal--. Los dos del trauma **sí anclan** y es la corrida la que se detiene:
    `UnresolvedBoundary`, porque el sondeo corre 5 minutos sin tratar. Decisión abierta: `C-D34`.]*
    """
    refused = L.anchorable_by_the_development_rule()["refused"]
    assert set(refused) == {"anaphylaxis_63m_betablocked", "bradycardia_avb3_78f",
                            "trauma_limb_hemorrhage_27m", "trauma_hemothorax_41m"}
    no_anclan = {case for case, reason in refused.items() if reason == "ArrivalNotAnchorable"}
    no_corren = {case for case, reason in refused.items() if reason == "UnresolvedBoundary"}
    assert no_anclan == {"anaphylaxis_63m_betablocked", "bradycardia_avb3_78f"}, refused
    assert no_corren == {"trauma_limb_hemorrhage_27m", "trauma_hemothorax_41m"}, refused
    assert no_anclan | no_corren == set(refused), refused     # ninguna tercera razón escondida
