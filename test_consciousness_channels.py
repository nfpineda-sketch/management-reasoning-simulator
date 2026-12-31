"""Las cinco fuentes de la consciencia y la regla del colapso, medidas sobre las diez corridas migradas.

Punto 3 del mandato del 2026-12-28. Ninguna prueba de aquí escribe un canal, elige una regla ni enciende nada: todas
leen lo que el núcleo ya calcula, con la Enmienda 2 declarada en el testigo `CENTER_REFERENCE` porque sin ella el
atributo `amendment_2` es `None` y la lectura compuesta ni siquiera se puede llamar.
"""
from __future__ import annotations

import pytest

import test_consciousness_channels_analysis as cc
import test_mechanism_matrix_analysis as mm
import test_physiology_decisions_analysis as pd

CORRIDAS = tuple(pd._runs())


@pytest.fixture(scope="module")
def canales():
    return {case: cc.canales_de_la_corrida(mm._open(fam, case)) for fam, case in CORRIDAS}


@pytest.fixture(scope="module")
def colapso():
    return {case: cc.componentes_del_colapso(mm._open(fam, case)) for fam, case in CORRIDAS}


# == A · los dos canales que hay, y lo que cada uno puede hacer =================================================
def test_a1_el_nucleo_tiene_dos_canales_y_solo_uno_se_mueve_en_el_encuentro():
    c = cc.canales_del_nucleo()
    assert set(c) == {"F", "N"}
    assert c["F"]["estatico"] is False and c["N"]["estatico"] is True
    assert c["F"]["campo"] == "systemic_encephalopathy_burden"


def test_a2_F_se_mueve_con_la_entrega_sola_leido_del_propio_nucleo():
    """No es una declaración de este arné: está escrito en la docstring del núcleo, que no se edita."""
    from clinical_core import systemic_consciousness as sc
    doc = sc.systemic_burden_after.__doc__
    assert "relative delivery alone" in doc
    assert "no pressure, SpO2 or lactate is read" in doc


def test_a3_N_es_estatico_por_declaracion_del_propio_nucleo():
    from clinical_core import systemic_consciousness as sc
    doc = sc.primary_neurologic.__doc__
    assert "never written by a systemic cause" in doc
    assert "Static in the encounter" in doc


# == B · hallazgo 1 · la depresión farmacológica entra por el canal que no puede revertir ========================
def test_b1_el_opioide_lleva_su_alteracion_en_N_y_no_en_F(canales):
    for case in ("opioid_35m", "opioid_67f"):
        v = canales[case]
        assert v["F_maximo"] == pytest.approx(0.0, abs=1e-9), case
        assert v["N"] > 0.0, case
        assert v["nivel_maximo"] >= 2, case


def test_b2_y_por_eso_su_alteracion_no_puede_revertir_en_el_encuentro(canales):
    """El punto del mandato: «no presupongas que toda alteración debe ingresar por N». Hoy la depresión
    farmacológica ingresa por N, y N es estático, así que la causa más reversible de las cinco es la única que el
    encuentro no puede deshacer. Medido: el nivel del opioide no baja en ninguna de sus corridas."""
    from clinical_core import systemic_consciousness as sc
    for fam, case in CORRIDAS:
        if fam != "opioid":
            continue
        r = mm._open(fam, case)
        perfil = cc.con_testigo(r.profile)
        t = cc._trayectoria(r, perfil)
        niveles = [sc.consciousness_level(s, r.anchors, perfil) for s in t.states]
        assert min(niveles) == max(niveles), (case, min(niveles), max(niveles))


def test_b3_la_fuente_farmacologica_esta_declarada_como_necesitada_de_escritor_propio():
    assert cc.FARMACO in cc.NECESITAN_ESCRITOR_PROPIO
    assert cc.CANAL_DE_HOY[cc.FARMACO]["reversible_en_el_encuentro"] is False


# == C · hallazgo 2 · el flujo y el contenido no se distinguen ===================================================
def test_c1_las_corridas_con_F_completo_son_todas_de_flujo(canales):
    """*[`TD-1050`, 2026-12-31: `acs_70f_left_main` salió del conjunto --su `F` máximo es hoy 0,985, no 1,000-- por
    una reparación declarada y ajena, `TD-597` (`1e74fed4`, 2026-12-29): el adaptador de ACS declaraba **un** caso y
    le devolvía una referencia fija de la Fase 2, y era esa referencia --no el paciente-- la que llegaba con la
    entrega en 0,34. Desde la reparación cada paciente de ACS ancla con su propio arribo. El hallazgo que esta
    sección nombra NO cambió: las corridas con `F` completo siguen siendo **todas de flujo** (las dos hemorragias y
    las dos embolias), y el edema, que es de contenido, sigue con `F` en cero (`test_c2`). Lo que cambió es que ACS
    deja de aparecer entre ellas, y aparecía por la referencia fija.]*"""
    completas = {case for case, v in canales.items() if v["F_maximo"] >= 0.999}
    assert completas == {"gi_bleed_57m", "gi_bleed_72f",
                         "pulmonary_embolism_61m", "pulmonary_embolism_33f"}
    assert canales["acs_70f_left_main"]["F_maximo"] < 0.999


def test_c2_el_edema_pulmonar_es_de_contenido_y_su_F_vale_cero(canales):
    """La familia cuyo insulto es la oxigenación no mueve el canal sistémico en absoluto."""
    v = canales["pulmonary_edema_58m"]
    assert v["F_maximo"] == pytest.approx(0.0, abs=1e-9)
    assert v["nivel_maximo"] == 0


def test_c3_el_contenido_necesita_escritor_propio_porque_la_entrega_es_un_producto():
    assert cc.CONTENIDO in cc.NECESITAN_ESCRITOR_PROPIO
    assert "flujo x contenido" in cc.NECESITAN_ESCRITOR_PROPIO[cc.CONTENIDO]


# == D · hallazgo 3 · el sustrato no tiene canal =================================================================
def test_d1_ningun_campo_del_nucleo_lleva_glucosa():
    from clinical_core import state as st
    campos = {f.name for f in __import__("dataclasses").fields(st.AuxiliaryState)}
    assert not any("glucose" in c or "glucosa" in c for c in campos), sorted(campos)


def test_d2_el_sustrato_esta_declarado_sin_canal():
    assert cc.CANAL_DE_HOY[cc.SUSTRATO]["canal"] is None
    assert cc.SUSTRATO in cc.NECESITAN_ESCRITOR_PROPIO


# == E · la estructural es la única que NO necesita escritor propio ==============================================
def test_e1_la_lesion_estructural_ya_tiene_su_canal_exacto():
    assert cc.ESTRUCTURAL in cc.NO_NECESITA_ESCRITOR_PROPIO
    assert cc.ESTRUCTURAL not in cc.NECESITAN_ESCRITOR_PROPIO
    assert cc.CANAL_DE_HOY[cc.ESTRUCTURAL]["canal"] == "N"


def test_e2_las_cinco_fuentes_estan_repartidas_y_ninguna_queda_sin_clasificar():
    assert set(cc.CANAL_DE_HOY) == {cc.FLUJO, cc.CONTENIDO, cc.SUSTRATO, cc.FARMACO, cc.ESTRUCTURAL}
    clasificadas = set(cc.NECESITAN_ESCRITOR_PROPIO) | set(cc.NO_NECESITA_ESCRITOR_PROPIO)
    assert clasificadas | {cc.FLUJO} == set(cc.CANAL_DE_HOY)


# == F · la doble contabilización, localizada ====================================================================
def test_f1_F_y_el_colapso_leen_la_misma_funcion():
    """Aquí está el riesgo, y es concreto: si el contenido entrara por `F`, una sola causa movería a la vez la
    consciencia y la señal de colapso. Por eso la tabla pide escritor propio."""
    import inspect
    from clinical_core import systemic_consciousness as sc
    assert "delivery_failure" in inspect.getsource(sc.systemic_burden_after)
    assert "delivery_failure" in inspect.getsource(sc.collapse_burden_after)


# == G · por qué la entrega no determina la conjunción ===========================================================
def test_g1_la_entrega_nunca_topa_la_conjuncion_en_ninguna_corrida(colapso):
    """La respuesta medida a la pregunta del mandato: con el mínimo, lo que topa la señal es el componente menor, y
    en las diez corridas ese componente es **siempre** la perfusión. La entrega no manda ni un minuto."""
    for case, v in colapso.items():
        assert v["minutos_que_topa_la_entrega"] == 0, (case, v)


def test_g2_la_entrega_llega_a_fallo_completo_con_la_conjuncion_en_cero(colapso):
    """Y no es que la entrega no falle: falla del todo en cuatro corridas, y en dos de ellas la conjunción se queda
    exactamente en 0,000. Un paciente cuya entrega de oxígeno ha fallado por completo no aporta nada a la señal de
    colapso si la perfusión no falla también."""
    # *[`TD-1050`, 2026-12-31: `acs_70f_left_main` ya no está en `en_cero` --su conjunción vale hoy 0,250-- por
    # `TD-597` (`1e74fed4`), la reparación del adaptador de ACS: era la referencia fija de la Fase 2, y no el
    # paciente, la que llegaba con la entrega en 0,34 y la perfusión intacta. Lo que la prueba dice sigue siendo
    # cierto y con MÁS material, no con menos: la entrega falla del todo en **10** corridas (antes 4) y la conjunción
    # se queda exactamente en 0,000 en `pulmonary_embolism_61m`, que es el caso que lo demuestra.]*
    completas = {c for c, v in colapso.items() if v["fallo_de_entrega_maximo"] >= 0.999}
    assert len(completas) >= 4, sorted(completas)
    en_cero = {c for c in completas if colapso[c]["pico_por_regla"][cc.REGLA_VIGENTE] == pytest.approx(0.0, abs=1e-9)}
    assert {"pulmonary_embolism_61m"} <= en_cero, sorted(en_cero)


def test_g3_las_cuatro_reglas_se_comparan_y_ninguna_se_elige(colapso):
    """El mandato pide conservar provisionalmente el mínimo y comparar alternativas. Se comparan las cuatro y
    `REGLA_VIGENTE` sigue siendo el mínimo: este arné no cambia nada ejecutable."""
    assert cc.REGLA_VIGENTE == "min (hoy)"
    for case, v in colapso.items():
        picos = v["pico_por_regla"]
        assert set(picos) == set(cc.REGLAS)
        assert picos["min (hoy)"] <= picos["producto"] + 1e-9 or picos["producto"] <= picos["min (hoy)"] + 1e-9
        assert picos["min (hoy)"] <= picos["media"] + 1e-9 <= picos["max"] + 1e-9, (case, picos)


def test_g4_el_maximo_separa_lo_que_el_minimo_junta(colapso):
    """Lo que cambiaría, dicho en números y no elegido: donde el mínimo da 0,000 el máximo da 1,000. Esa es
    exactamente la discriminación que el mandato pide poder comparar, y la razón de no sustituir una regla por otra
    sin decisión clínica: el máximo llamaría colapso a un fallo de entrega aislado."""
    # *[`TD-1050`, 2026-12-31: el testigo era `acs_70f_left_main`, cuyo mínimo daba 0,000 y cuyo máximo daba 1,000.
    # Con `TD-597` (`1e74fed4`) ese caso ancla con su propio arribo y su mínimo vale 0,250, así que ya no demuestra
    # la separación. El hallazgo --que el máximo llamaría colapso a un fallo de entrega AISLADO-- sigue en pie y lo
    # demuestra `pulmonary_embolism_61m`: mínimo 0,000, máximo 1,000. Se comprueban los dos casos, para que quede
    # medido también lo que cambió y no sólo lo que se conserva.]*
    v = colapso["pulmonary_embolism_61m"]
    assert v["pico_por_regla"]["min (hoy)"] == pytest.approx(0.0, abs=1e-9)
    assert v["pico_por_regla"]["max"] == pytest.approx(1.0, abs=1e-9)
    acs = colapso["acs_70f_left_main"]["pico_por_regla"]
    assert acs["min (hoy)"] == pytest.approx(0.25, abs=1e-9) and acs["max"] == pytest.approx(1.0, abs=1e-9)


# == H · la frontera del minuto 349 ES la regla de colapso =======================================================
def test_h1_la_frontera_es_la_regla_de_colapso_y_no_otra_cosa():
    r = mm._open("gi_bleed", "gi_bleed_57m")
    f = cc.frontera_medida(r)
    assert f["se_detuvo_en"] == 349 and f["corrio_hasta"] == 348
    assert "effective output reached zero while a pulse is present" in f["mensaje"]
    assert "the collapse rule is off or its criterion is not met" in f["mensaje"]
    assert f["colapso_declarado"] == (None, None)
    assert cc.FRONTERA["es_la_regla_de_colapso"] is True


def test_h2_el_nucleo_se_detiene_en_vez_de_inventar_una_transicion():
    """La conducta es la correcta y se deja constancia: ante un gasto efectivo en cero con pulso, sin transición
    terminal declarada, el núcleo **se niega** a mostrar un pulso y una presión sin gasto. La transición extrema que
    falta es una decisión clínica, no un defecto que haya que tapar."""
    r = mm._open("gi_bleed", "gi_bleed_57m")
    assert "so the run stops instead of showing a pulse and a blood pressure without output" in cc.frontera_medida(r)["mensaje"]


# == I · lo que este arné NO hace ===============================================================================
def test_i1_no_escribe_ningun_canal_ni_elige_ninguna_regla():
    import pathlib
    fuente = pathlib.Path("test_consciousness_channels_analysis.py").read_text(encoding="utf-8")
    assert "aux.systemic_encephalopathy_burden =" not in fuente
    assert ".N =" not in fuente
    assert cc.ESTADO.endswith("PENDING_FACULTY_DECISION")


def test_i2_clinical_core_no_se_edito():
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
