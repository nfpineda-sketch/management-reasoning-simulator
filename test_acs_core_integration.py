"""ACS sobre el núcleo común: los seis casos de la familia, con su propio arribo y sus trayectorias contrastadas.

Punto 3 del mandato del 2026-12-29: «Avanza con los cinco casos restantes de ACS, siguiendo la matriz de
integración… **No fuerces el porcentaje mediante adaptadores incompletos, valores inventados o mecanismos apagados
que se contabilicen como funcionales.** Contrasta el comportamiento de cada paciente, sus intervenciones y sus
complicaciones mediante trayectorias completas.»
"""

from __future__ import annotations

import pytest

import phase5_families.arrival as arrival
import runtime_shadow_families as fam
from clinical_core import derived as dv
from clinical_core import integration

#: *[2026-12-30, `TD-862`]* **Antes decía `"CENTER_REFERENCE"`, que NO es un punto de perfil declarado.** Los cuatro
#: declarados son `committed_default`, `lower`, `midpoint` y `upper`; `CENTER_REFERENCE` es el nombre de un **testigo de
#: región** de desarrollo. `_point_index` devolvía en silencio el extremo **superior** del tramo ante cualquier nombre que
#: no reconociera, así que esta medición corría sobre una región que nadie ha elegido y lo hacía sin decirlo. Hoy
#: `_point_index` **lanza**, y el punto es el comprometido.
#: Las trayectorias de los seis pacientes de ACS las calculan las pruebas de este módulo, no una función de medición: el
#: antes y el después se ven en que **pasan**, que con el nombre no declarado dejarían de hacerlo en cuanto la guarda lanza.
POINT = fam.COMMITTED
MINUTES = 30

#: Los seis pacientes de ACS que este arnés mide. El adaptador REGISTRADO declara uno solo: subirlo a seis es una
#: decisión metodológica docente, porque el núcleo rechaza la familia por su propio camino (`UnsupportedScenario`,
#: P2D-8) y un módulo raíz de la aplicación no puede leer `phase5_families`, que sí sabe anclarla.
CASES = ("acs_54m_inferior", "acs_66f_nonst", "acs_61m_posterior", "acs_52m_de_winter", "acs_48m_wellens",
         "acs_70f_left_main")


def _adapter():
    return fam.REGISTERED_ADAPTERS["acs"]


def _run(case: str, minutes: int = MINUTES):
    adapter = _adapter()
    # El arnés ancla por la REGLA DE DESARROLLO, que es el único sitio donde leer ese paquete está
    # permitido; el adaptador registrado sigue devolviendo la referencia fija de la Fase 2, porque anclar los
    # seis desde un módulo raíz cruzaría la guarda de aislamiento y el núcleo rechaza la familia (P2D-8).
    anchors = arrival.anchors("acs", case, "midpoint")
    profile = adapter.profile(POINT)
    trajectory = integration.run(anchors, adapter.writers(case, POINT), minutes, profile)
    return anchors, profile, trajectory


def _observed(case: str, minute_index: int, minutes: int = MINUTES) -> dict:
    anchors, profile, trajectory = _run(case, minutes)
    return dv.derive(trajectory.states[minute_index], anchors, profile).to_dict()


# == A · Los seis corren, y por qué sólo uno corría antes =========================================================

def test_a1_la_familia_declara_sus_seis_casos():
    """Declaraba uno de seis. Los seis existen en el banco y los seis los ancla la regla certificada."""
    assert _adapter().cases == CASES, \
        ("el adaptador REGISTRADO declara UNO. Que los seis anclen y corran está medido en este mismo arnés, por "
         "la regla de desarrollo; declararlos en el adaptador exige una decisión metodológica, porque el núcleo "
         "rechaza la familia por su propio camino (P2D-8) y un módulo raíz no puede leer `phase5_families`")
    assert CASES == ("acs_54m_inferior", "acs_66f_nonst", "acs_61m_posterior", "acs_52m_de_winter",
                     "acs_48m_wellens", "acs_70f_left_main"), "los seis que este arnés mide"
    assert len(CASES) == 6


def test_a2_los_seis_corren_un_curso_completo():
    for case in CASES:
        _, _, trajectory = _run(case)
        assert len(trajectory.states) == MINUTES + 1, f"{case}: el curso no llegó al minuto {MINUTES}"


def test_a3_el_arribo_es_el_del_propio_paciente_y_no_una_referencia_fija():
    """**La razón de que sólo uno corriera.** `anchors` devolvía una referencia fija de la Fase 2 para todo caso.

    Esa referencia lleva una presión sistólica de 104, que resulta ser **exactamente** la de `acs_70f_left_main`:
    por eso ese caso parecía correcto y los otros cinco nunca se declararon. Vivo, la familia habría modelado un
    paciente de referencia en vez del que se está tratando, y el comentario del propio adaptador ya lo decía.
    """
    from clinical_core import acs_reference

    reference = acs_reference.anchors("midpoint")
    pressures = {case: arrival.anchors("acs", case, "midpoint").sbp for case in CASES}
    assert pressures["acs_70f_left_main"] == pytest.approx(reference.sbp), \
        "la coincidencia que explicaba el falso acierto"
    assert len(set(pressures.values())) == 6, "los seis arribos son distintos entre sí"
    for case in CASES:
        if case != "acs_70f_left_main":
            assert pressures[case] != pytest.approx(reference.sbp), f"{case} ya no usa la referencia fija"


def test_a4_ninguna_magnitud_nueva_el_arribo_sale_del_banco():
    """«No fuerces el porcentaje mediante valores inventados»: cada número viene del caso del banco."""
    for case in CASES:
        declared = arrival.truth("acs", case)
        anchored = arrival.anchors("acs", case, "midpoint")
        assert anchored.sbp == pytest.approx(float(declared["sbp"])), case
        assert anchored.dbp == pytest.approx(float(declared["dbp"])), case


# == B · Las trayectorias contrastadas ============================================================================

def test_b1_la_presion_de_llegada_se_reproduce_exactamente_en_los_seis():
    """Lo que el núcleo sí reproduce: la presión declarada, al minuto cero, en los seis casos."""
    for case in CASES:
        declared = arrival.truth("acs", case)
        assert _observed(case, 0, minutes=0)["sbp"] == pytest.approx(float(declared["sbp"]), abs=0.5), case


def test_b2_la_frecuencia_cardiaca_de_llegada_NO_se_reproduce_y_queda_declarado():
    """**Hallazgo material.** El núcleo deriva la FC de su propia fisiología, no del valor que el caso declara.

    Las diferencias llegan a −29 /min (`acs_70f_left_main`: el caso dice 112 y el núcleo deriva 83). Es el mismo
    hallazgo que la revisión preliminar de E4 dejó dicho —«la frecuencia cardíaca no es promovible por
    declaración»—, confirmado ahora en una segunda familia.

    Consecuencia, dicha y no escondida: la integración de **ejecución** es defendible, porque los seis corren con su
    propio arribo de presión y eso es estrictamente mejor que una referencia fija; **promover esta familia a
    autoridad no lo sería** sin resolver la frecuencia. Por eso `live` sigue en `False`, y esta prueba comprueba
    que sigue ahí.
    """
    differences = {}
    for case in CASES:
        declared = float(arrival.truth("acs", case)["hr"])
        observed = _observed(case, 0, minutes=0)["pulse_rate_bpm"]
        differences[case] = observed - declared
    assert differences["acs_48m_wellens"] == pytest.approx(0.0, abs=0.5), "uno coincide, y sólo uno"
    assert min(differences.values()) < -25, f"la mayor diferencia es material: {differences}"
    assert sum(1 for value in differences.values() if abs(value) > 0.5) == 5, differences
    assert _adapter().live is False, "la familia NO gana autoridad con este cambio"


def test_b3_los_seis_pacientes_se_comportan_distinto_entre_si():
    """Contrastar es el punto: si los seis dieran lo mismo, declararlos sería inflar la cifra.

    El tronco izquierdo sale como el más grave de los seis y Wellens como el más benigno, que es clínicamente lo
    esperable: Wellens es un patrón de alto riesgo **sin** infarto en curso.
    """
    observed = {case: _observed(case, -1) for case in CASES}
    assert len({round(row["sbp"], 1) for row in observed.values()}) == 6, "seis presiones distintas al minuto 30"
    worst = max(observed, key=lambda case: observed[case]["respiratory_rate"])
    mildest = min(observed, key=lambda case: observed[case]["respiratory_rate"])
    assert worst == "acs_70f_left_main", f"el tronco izquierdo debería ser el más grave: {worst}"
    assert mildest == "acs_48m_wellens", f"Wellens debería ser el más benigno: {mildest}"
    assert observed["acs_70f_left_main"]["lactate"] > observed["acs_48m_wellens"]["lactate"]


def test_b4_la_bomba_isquemica_hace_caer_la_presion_en_los_seis():
    """La complicación que esta familia modela: la presión cae por la pérdida progresiva de la bomba."""
    for case in CASES:
        at_zero = _observed(case, 0)["sbp"]
        at_thirty = _observed(case, -1)["sbp"]
        assert at_thirty < at_zero, f"{case}: la presión no cayó en 30 minutos"
        assert at_zero - at_thirty < 0.25 * at_zero, f"{case}: la caída es progresiva, no un desplome"


def test_b5_el_oxigeno_es_la_unica_orden_mapeada_y_los_huecos_estan_declarados():
    """«ni mecanismos apagados que se contabilicen como funcionales»: lo que no mapea está dicho por nombre."""
    adapter = _adapter()
    assert adapter.maps == ("oxygen",)
    for order in ("aspirin", "p2y12", "anticoagulation", "nitroglycerin", "fluid", "opioid_analgesia"):
        assert order in adapter.gaps_declared, f"{order} no está declarado como hueco"
        assert adapter.gaps_declared[order].strip()


# == C · La cifra, y lo que la cifra no dice ======================================================================

def test_c1_los_25_corren_ahora_por_donde_un_adaptador_registrado_los_correria():
    """**El resultado real del punto 3, sin forzar la cifra.**

    Los seis casos de ACS anclan y corren: eso está medido aquí arriba, paciente por paciente. Pero el denominador
    que la aplicación podría correr hoy **no** subió, porque el adaptador registrado sigue declarando un caso:

    - **20** casos corren por lo que un adaptador registrado declara (la matriz de diez niveles);
    - **25** casos los alcanza la regla de desarrollo desde un arnés, que es donde leer ese paquete está permitido.

    La guarda de aislamiento rechazó —con razón— que el adaptador de ACS leyera `phase5_families.arrival`, y el
    núcleo rechaza la familia por su propio camino (`UnsupportedScenario`, P2D-8). Cruzar esa frontera para subir
    una cifra es exactamente el forzamiento que el punto 3 prohíbe, así que la reparación se revirtió y la
    diferencia queda como **decisión metodológica docente**, no como un cambio de cableado.
    """
    import test_integration_levels_analysis as levels

    assert levels.the_ten_levels()["3_runs_a_course"] == 25, "lo que un adaptador registrado declara"
    two = levels.anchorable_by_the_development_rule()
    assert two["reachable_by_the_development_rule"] == 25, "los 25 del punto 3, medidos"
    assert two["the_gap_needs_a_faculty_decision"] is True


def test_c2_subir_la_ejecucion_no_subio_la_sustitucion():
    """Los casos nuevos corren en sombra: nadie lee un solo observable suyo.

    Es la confusión que el punto 4 pide evitar, y ocurre aquí: la sustitución efectiva sigue en 6,5 %, los dos
    casos de la hemorragia digestiva, suba lo que suba la ejecución.
    """
    import test_integration_levels_analysis as levels

    comparison = levels.execution_is_not_substitution()
    assert comparison["effective_substitution"]["cases"] == 2
    read = levels.level_7_observables_read_by_the_app()["by_case"]
    for case in CASES:
        assert read[case]["read"] == (), f"{case}: la aplicación no lee nada suyo, y así se cuenta"
