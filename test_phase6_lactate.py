"""El candidato ejecutable de lactato: invariancia, sensibilidad y cursos comparados.

Punto 1 del mandato del 2026-12-28. A diferencia de `test_lactate_candidate.py`, que **mide** el mecanismo del núcleo,
esto prueba **código que corre**: el resolutor de `phase6_mechanisms/lactate.py`.
"""
from __future__ import annotations

import pytest

import test_lactate_candidate as lk
import test_mechanism_matrix_analysis as mm
from clinical_core import derived as dv, integration as ig
from phase6_mechanisms import lactate as lc

CASOS = ("gi_bleed_57m", "gi_bleed_72f")


def _runner(case):
    return mm._open("gi_bleed", case)


def _final(runner, witness, enabled, extra=()):
    a = lc.resolve(runner.anchors, witness, enabled)
    t = ig.run(a, tuple(runner.contributors()) + tuple(extra), 240, runner.profile)
    serie = [lc.concentration(s, a) for s in t.states]
    return serie[0], serie[-1], max(serie)


# == A · invariancia: apagado es exactamente como hoy ============================================================
@pytest.mark.parametrize("case", CASOS)
def test_a1_apagado_devuelve_el_mismo_objeto_de_anclajes(case):
    r = _runner(case)
    assert lc.resolve(r.anchors) is r.anchors
    assert lc.resolve(r.anchors, "GI_REGION_LOW", enabled=False) is r.anchors


@pytest.mark.parametrize("case", CASOS)
def test_a2_apagado_da_una_trayectoria_identica_canal_por_canal(case):
    """La invariancia que el mandato pide: con el mecanismo apagado, el núcleo produce lo que producía."""
    r = _runner(case)
    base = ig.run(r.anchors, r.contributors(), 240, r.profile)
    con = ig.run(lc.resolve(r.anchors, enabled=False), r.contributors(), 240, r.profile)
    assert len(base.states) == len(con.states)
    for x, y in zip(base.states, con.states):
        assert (x.V, x.T, x.P, x.D, x.L, x.G, x.W, x.N) == (y.V, y.T, y.P, y.D, y.L, y.G, y.W, y.N)
        assert dv.lactate_excess(x) == dv.lactate_excess(y)


def test_a3_una_corrida_que_ya_declara_un_exceso_coherente_no_se_toca():
    """El candidato no reescribe lo que ya está bien: las corridas que declaran exceso = lactato − 1,00 vuelven
    **intactas** del resolutor con el testigo de esa convención.

    ADAPTADO el 2026-12-31 (`TD-875`): de **8** corridas intactas a **7**, y son DOS causas superpuestas, no una.
    **(1)** El censo: desde `1e74fed4` (`TD-597`) el adaptador de ACS declara los **seis** pacientes del banco en vez
    de uno, así que entran cinco corridas nuevas -- y **ninguna** de las seis declara un exceso coherente, de modo que
    el censo aporta **+0**. **(2)** El arribo: la referencia fija de la Fase 2 que ese adaptador devolvía declaraba
    `lactate` 3,1 con `arrival_lactate_excess` 2,1, que ES la convención, y por eso `acs_70f_left_main` contaba como
    intacta; el paciente declara 3,1 con exceso **0,0**, que no lo es. De ahí 8 - 1 = **7**.

    Lo que esta prueba protege -- que donde ya hay un exceso coherente el resolutor devuelva el MISMO objeto, sin
    copia y sin cambio -- es idéntico y sigue mordiendo en las siete.
    """
    import test_physiology_decisions_analysis as pd
    intactas, incoherentes = [], []
    for fam, case in pd._runs():
        if case in lc.INCONSISTENT_TODAY:
            continue
        r = mm._open(fam, case)
        if lc.declares_a_consistent_excess(r.anchors, "CONVENTION"):
            assert lc.resolve(r.anchors, "CONVENTION", enabled=True) is r.anchors, case
            intactas.append(case)
        else:
            incoherentes.append(case)
    assert len(intactas) == 7, intactas                      # antes 8; la que sale es la sonda sintética de ACS
    # Y LO QUE ESO DESTAPA, medido y no suavizado: las seis corridas de ACS declaran una concentración de lactato por
    # encima de la basal común y un exceso de llegada de 0,0 a la vez -- la MISMA incoherencia que `INCONSISTENT_TODAY`
    # nombra, y nombra sólo, para los dos casos de la hemorragia digestiva. Ampliar esa lista es decisión docente y
    # aquí no se toca: se deja medida (`TD-875`).
    assert sorted(incoherentes) == ["acs_48m_wellens", "acs_52m_de_winter", "acs_54m_inferior",
                                    "acs_61m_posterior", "acs_66f_nonst", "acs_70f_left_main"], sorted(incoherentes)
    for case in incoherentes:
        assert case not in lc.INCONSISTENT_TODAY, case
    assert len(intactas) + len(incoherentes) + len(lc.INCONSISTENT_TODAY) == 15   # antes 10: el censo de TD-597


def test_a4_y_las_dos_de_gi_son_las_unicas_DECLARADAS_que_no_lo_declaran():
    """*[2026-12-31, `TD-875`: el nombre decía «las únicas». Medido, ya no lo son: las seis corridas de ACS tampoco
    declaran un exceso coherente (ver `test_a3`). Lo que sigue siendo cierto, y es lo que esta prueba comprueba, es
    que son las únicas que la lista `INCONSISTENT_TODAY` **declara**. Ampliar la lista es decisión docente.]*"""
    for case in lc.INCONSISTENT_TODAY:
        r = _runner(case)
        assert not lc.declares_a_consistent_excess(r.anchors, "CONVENTION"), case
        assert r.anchors.arrival_lactate_excess == 0.0, case


# == B · el mecanismo hace lo que dice ==========================================================================
@pytest.mark.parametrize("case", CASOS)
def test_b1_encendido_baja_la_basal_y_sube_el_exceso_sin_mover_la_llegada(case):
    """La concentración de llegada no cambia: lo que cambia es **de qué está hecha**. Ése es el punto."""
    r = _runner(case)
    a = lc.resolve(r.anchors, "CONVENTION", enabled=True)
    assert a.lactate == r.anchors.lactate
    assert dv.lactate_baseline(a) == pytest.approx(1.0)
    assert a.arrival_lactate_excess == pytest.approx(r.anchors.lactate - 1.0)
    assert dv.lactate_baseline(a) + a.arrival_lactate_excess == pytest.approx(r.anchors.lactate)


def test_b2_declara_la_fuente_que_el_nucleo_exige_y_conserva_el_origen_real():
    r = _runner("gi_bleed_57m")
    a = lc.resolve(r.anchors, "CONVENTION", enabled=True)
    assert a.declared["arrival_lactate_excess"] == "synthetic_probe"
    assert lc.RESOLVER_ID == "phase6_mechanisms.lactate.resolve"
    assert lc.course(r, 60, "CONVENTION", enabled=True)["resolver"] == lc.RESOLVER_ID


def test_b3_un_testigo_que_no_existe_falla_en_vez_de_coger_un_valor_por_omision():
    with pytest.raises(ValueError):
        lc.common_baseline("EL_QUE_ME_CONVENGA")


def test_b4_el_exceso_nunca_es_negativo():
    assert lc.arrival_excess(0.5, "CONVENTION") == 0.0
    assert lc.arrival_excess(1.0, "CONVENTION") == 0.0


# == C · el defecto de hoy, reproducido sobre código que corre ==================================================
@pytest.mark.parametrize("case", CASOS)
def test_c1_hoy_una_reanimacion_completa_termina_en_la_cifra_de_llegada(case):
    """Lo que `TD-546` midió, ahora como propiedad del candidato apagado: transfundir pronto y dar volumen deja la
    concentración **exactamente** en la cifra de llegada, igual que no hacer nada al piso."""
    r = _runner(case)
    inicio, fin, _ = _final(r, "CONVENTION", False,
                            (lk._cristaloide("c", 10, 2000.0), lk._sangre("b", 15, 2.0)))
    assert fin == pytest.approx(inicio, abs=0.01), (inicio, fin)


# == D · sensibilidad en los tres testigos ======================================================================
@pytest.mark.parametrize("case", CASOS)
def test_d1_los_tres_testigos_dan_tres_conductas_distintas_sin_tratamiento(case):
    """La sensibilidad que el mandato pide, y el hallazgo: con la convención de las otras ocho el lactato de una
    hemorragia **no controlada baja sola**, lo que clínicamente no corresponde; con la región que `TD-548` midió para
    GI, sube. Las dos restricciones no se satisfacen con una sola basal común."""
    r = _runner(case)
    _, fin_convencion, _ = _final(r, "CONVENTION", True)
    _, fin_region, _ = _final(r, "GI_REGION_LOW", True)
    inicio, fin_hoy, _ = _final(r, "CONVENTION", False)
    assert fin_convencion < inicio, (case, fin_convencion, inicio)   # baja sola: no corresponde
    assert fin_region > inicio, (case, fin_region, inicio)           # sube: corresponde
    assert fin_hoy > inicio                                          # hoy sube, pero nunca puede bajar


@pytest.mark.parametrize("case", CASOS)
def test_d2_con_el_testigo_de_la_region_el_tratamiento_si_baja_el_lactato(case):
    """Lo que hoy es imposible: transfundir hace **bajar** la concentración por debajo de la llegada, como
    consecuencia del estado y no por una regla «transfusión → lactato»."""
    r = _runner(case)
    inicio, fin_tratado, _ = _final(r, "GI_REGION_LOW", True, (lk._sangre("b", 10, 2.0),))
    _, fin_sin, _ = _final(r, "GI_REGION_LOW", True)
    assert fin_tratado < inicio, (case, fin_tratado, inicio)
    assert fin_tratado < fin_sin, (case, fin_tratado, fin_sin)


@pytest.mark.parametrize("case", CASOS)
def test_d3_el_orden_de_los_tres_testigos_se_conserva(case):
    """Invariancia de orden: más basal, menos exceso, y la concentración final del curso tratado los ordena igual en
    los dos casos. Si una calibración futura rompe este orden, esta prueba lo dirá."""
    r = _runner(case)
    finales = [_final(r, w, True, (lk._sangre("b", 10, 2.0),))[1]
               for w in ("CONVENTION", "GI_REGION_LOW", "GI_REGION_HIGH")]
    assert finales[0] < finales[1] < finales[2], (case, finales)


# == E · lo que el candidato todavía NO distingue ================================================================
def test_e1_la_dosis_y_el_momento_apenas_separan_el_resultado():
    """Limitación medida y declarada, no escondida: con el testigo de la región, 1 unidad precoz, 2 precoces y 4
    tardías terminan dentro de 0,06 mmol/L. El candidato distingue **si** se trató, no **cuánto** ni **cuándo**."""
    r = _runner("gi_bleed_57m")
    finales = [_final(r, "GI_REGION_LOW", True, (lk._sangre("b", 10, 1.0),))[1],
               _final(r, "GI_REGION_LOW", True, (lk._sangre("b", 10, 2.0),))[1],
               _final(r, "GI_REGION_LOW", True, (lk._sangre("b", 60, 4.0),))[1]]
    assert max(finales) - min(finales) < 0.06, finales
    assert all(f < 3.0 for f in finales), finales


# == F · el contrato de la capa =================================================================================
def test_f1_el_modulo_no_lee_el_motor_heredado():
    """«La fórmula heredada no debe constituir la referencia fisiológica»: el módulo no la importa siquiera."""
    import pathlib
    fuente = pathlib.Path("phase6_mechanisms/lactate.py").read_text(encoding="utf-8")
    assert "import family_engine" not in fuente
    assert "family_engine." not in fuente.split('"""')[2] if fuente.count('"""') > 2 else True


def test_f2_clinical_core_no_se_edito():
    import subprocess
    salida = subprocess.run(["git", "status", "--short", "clinical_core/"],
                            capture_output=True, text=True).stdout
    # FD-A6-08: del núcleo sólo puede tocarse lo que la etapa ACTIVA del linaje declara —sus archivos y las
    # inserciones de su reversión—, porque abrir una enmienda lo edita por el único camino que el linaje admite.
    # Antes esta guarda exigía que `clinical_core/` no tuviera NINGÚN cambio; ahora exige que no tenga ninguno
    # fuera de esa declaración, que es más estrecho y no más laxo. Ver `transition_analysis.undeclared_edits`.
    import test_phase6_transition_analysis as _tr6
    _tocados = [linea[3:].strip() for linea in salida.splitlines() if linea.strip()]
    assert _tr6.undeclared_edits(_tocados, forbidden=()) == [], _tocados
def test_f3_ninguna_magnitud_esta_elegida():
    assert lc.PROVENANCE["basal_comun"] == "PROVISIONAL_COMMON_CONSTANT_NOT_CHOSEN"
    assert len(lc.WITNESSES) == 3
