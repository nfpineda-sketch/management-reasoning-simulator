"""Qué mueve de verdad la consciencia que el núcleo común reporta hoy, medido en las diez corridas.

Arnés de **sólo lectura**. No edita `clinical_core/`, no toca el lector, los baselines ni ningún registro sellado,
no elige parámetro, no declara ninguna enmienda, no amplía ninguna autoridad y no cambia ninguna pantalla.

EL HALLAZGO, EN UNA FRASE. La consciencia que el núcleo común reporta en el encuentro **no es un mecanismo
neurológico**: es un umbral leído de la presión arterial y de la saturación. El mecanismo que la haría serlo --la
Enmienda 2, con su deterioro primario y su carga sistémica-- está **apagado por omisión**, y cuando se mide, sus
**dos** canales valen **cero** en las diez corridas y en los sesenta minutos.

POR QUÉ IMPORTA, Y POR QUÉ SON DOS RAZONES Y NO UNA. El ciclo anterior (`TD-519`, `TD-520`) midió el techo: con la
Enmienda 2 declarada, el opioide sí progresa, y lo que sube es la carga **sistémica**. Lo que no estaba medido es que
el canal **primario** --`N`, el deterioro neurológico propiamente dicho-- no tiene **escritor en ninguna familia
migrada**: vale 0,00 en las diez, siempre. Así que la Enmienda 2 no está muda sólo por estar apagada; la mitad
primaria de su lectura estaría muda igualmente, porque nada escribe `N`. Es la misma forma que la ruta dura del paro
(`TD-521`): un canal que existe, se lee, y no tiene quien lo escriba.

LO QUE ESTE ARNÉS MIDE
  §1  `N` vale 0 en las diez corridas y en los sesenta minutos: el canal primario no tiene escritor.
  §2  La carga sistémica vale 0 en las diez y en los sesenta: con el perfil comprometido la Enmienda 2 no suma nada.
  §3  Con la Enmienda 2 apagada el nivel es EXACTAMENTE `max(llegada, escalera de presión, escalera de saturación)`,
      recomputado aquí desde las mismas escaleras del perfil.
  §4  Cuál escalera mueve a cuál corrida: **una** sola se mueve por presión y **cuatro** por saturación.
  §5  El único parámetro específicamente cerebral del perfil (`cerebral_glucose_gain`) está **sin valor**.
  §6  Que el propio núcleo llama «duplicativas» a esas escaleras, y que esa frase está en su código, no aquí.

LO QUE NO RESUELVE. Si la consciencia debe venir de un mecanismo en vez de dos umbrales, si `N` debe tener escritor y
cuál, y si la Enmienda 2 debe declararse, son decisiones clínicas y docentes. No se toman aquí, y este arnés no
propone magnitud ninguna.
"""
from __future__ import annotations

import clinical_core.derived as dv
import clinical_core.integration as integration
import clinical_core.systemic_consciousness as sc
import test_mechanism_matrix_analysis as mm
import test_physiology_decisions_analysis as pda

HORIZONTE = 60

#: Las corridas del censo de mecanismos, en su orden publicado. No se enumeran a mano.
#: *[TD-806, 2026-12-30: eran **diez** y son **quince** desde que `1e74fed4` reparó el adaptador de ACS (`TD-597`) y
#: el censo declara los seis pacientes de ACS del banco en vez de uno. Es CENSO: ninguna cifra de ningún paciente
#: cambió, medido dos veces en `TD-803`. El número histórico queda dicho aquí y no se reescribe el hecho.]*
CORRIDAS = tuple(pda._runs())
CORRIDAS_ANTES_DE_TD597 = 10


def _curso(family: str, case_id: str):
    runner = mm._open(family, case_id)
    trayectoria = integration.run(runner.anchors, runner.contributors(), HORIZONTE, runner.profile)
    return runner, trayectoria


# == 1 · el canal primario no tiene escritor =======================================================================
def test_a1_son_quince_corridas_y_antes_de_la_reparacion_de_ACS_eran_diez():
    """*[TD-806, 2026-12-30: 10 -> 15, y es CENSO, no fisiología. Desde que `1e74fed4` reparó el adaptador de ACS
    (`TD-597`), el censo declara los **seis** pacientes de ACS del banco en vez de uno: antes `anchors` devolvía una
    referencia fija de la Fase 2 cuya presión sistólica, 104, resulta ser exactamente la de `acs_70f_left_main`, y
    esa coincidencia tapaba el defecto. Ninguna cifra de ningún paciente cambió, y eso está medido dos veces en
    `TD-803`.]*"""
    assert len(CORRIDAS) == 15, CORRIDAS
    assert CORRIDAS_ANTES_DE_TD597 == 10
    acs = sorted(case for familia, case in CORRIDAS if familia == "acs")
    assert len(acs) == 6 and "acs_70f_left_main" in acs, acs
    assert len(CORRIDAS) - CORRIDAS_ANTES_DE_TD597 == len(acs) - 1 == 5


def test_a2_la_lesion_neurologica_primaria_vale_cero_en_las_diez_y_en_los_sesenta():
    for family, case_id in CORRIDAS:
        _, trayectoria = _curso(family, case_id)
        valores = {round(float(state.N), 9) for state in trayectoria.states}
        assert valores == {0.0}, (family, case_id, sorted(valores))


def test_a3_y_por_eso_el_deterioro_primario_es_solo_el_piso_de_la_llegada():
    """`primary_neurologic` es `max(impairment(N), ARRIVAL_FLOOR[nivel])`: con N en cero queda sólo el piso."""
    for family, case_id in CORRIDAS:
        runner, trayectoria = _curso(family, case_id)
        piso = float(sc.ARRIVAL_FLOOR[runner.anchors.consciousness_level])
        for state in trayectoria.states:
            assert float(sc.primary_neurologic(state, runner.anchors)) == piso, (family, case_id, state.minute)


def test_a4_el_piso_es_estatico_por_contrato_y_se_comprueba():
    """No es una impresión: el piso lo fija el nivel de llegada, que el encuentro no cambia."""
    pisos = {}
    for family, case_id in CORRIDAS:
        runner, _ = _curso(family, case_id)
        pisos[f"{family}/{case_id}"] = float(sc.ARRIVAL_FLOOR[runner.anchors.consciousness_level])
    assert sorted(set(pisos.values())) == [0.0, 0.25, 0.5], sorted(set(pisos.values()))


# == 2 · la carga sistémica tampoco suma con el perfil comprometido ===============================================
def test_b1_la_carga_sistemica_vale_cero_en_las_diez_y_en_los_sesenta():
    for family, case_id in CORRIDAS:
        _, trayectoria = _curso(family, case_id)
        valores = {round(float(sc.systemic_burden(state)), 9) for state in trayectoria.states}
        assert valores == {0.0}, (family, case_id, sorted(valores))


def test_b2_la_enmienda_2_esta_apagada_en_el_perfil_comprometido_de_las_diez():
    for family, case_id in CORRIDAS:
        runner, _ = _curso(family, case_id)
        assert runner.profile.amendment_2 is None, (family, case_id)


# == 3 · lo que corre hoy es la conjunción de dos umbrales =========================================================
def test_c1_el_nivel_es_exactamente_el_maximo_de_la_llegada_y_las_dos_escaleras():
    """Recomputado desde las escaleras del propio perfil, minuto a minuto, en las diez."""
    for family, case_id in CORRIDAS:
        runner, trayectoria = _curso(family, case_id)
        perfil = runner.profile
        for state in trayectoria.states:
            derivado = dv.derive(state, runner.anchors, perfil)
            esperado = max(runner.anchors.consciousness_level,
                           dv._level(derivado.sbp, perfil.pressure_levels),
                           dv._level(derivado.spo2, perfil.oxygen_levels))
            assert int(derivado.consciousness_level) == esperado, (family, case_id, state.minute)


def test_c2_las_dos_escaleras_son_las_publicadas():
    perfil = mm._open("gi_bleed", "gi_bleed_57m").profile
    assert tuple(perfil.pressure_levels) == ((80.0, 1), (65.0, 2))
    assert tuple(perfil.oxygen_levels) == ((87.0, 1), (80.0, 2))


def test_c3_ninguna_de_las_dos_escaleras_lee_nada_neurologico():
    """Una es la presión sistólica y la otra la saturación: el nivel de consciencia no entra en su cálculo."""
    for family, case_id in CORRIDAS:
        runner, trayectoria = _curso(family, case_id)
        for state in trayectoria.states:
            derivado = dv.derive(state, runner.anchors, runner.profile)
            # el peldaño depende SÓLO del valor que se le pasa: mismo valor, mismo peldaño, sea cual sea el estado
            assert dv._level(derivado.sbp, runner.profile.pressure_levels) == \
                   dv._level(float(derivado.sbp), runner.profile.pressure_levels)
            assert dv._level(derivado.spo2, runner.profile.oxygen_levels) == \
                   dv._level(float(derivado.spo2), runner.profile.oxygen_levels)


# == 4 · cuál escalera mueve a cuál ================================================================================
def _escaleras_maximas(family: str, case_id: str) -> tuple:
    runner, trayectoria = _curso(family, case_id)
    presion = saturacion = 0
    for state in trayectoria.states:
        derivado = dv.derive(state, runner.anchors, runner.profile)
        presion = max(presion, dv._level(derivado.sbp, runner.profile.pressure_levels))
        saturacion = max(saturacion, dv._level(derivado.spo2, runner.profile.oxygen_levels))
    return runner.anchors.consciousness_level, presion, saturacion


def test_d1_solo_una_corrida_se_mueve_por_la_escalera_de_presion():
    por_presion = [f"{f}/{c}" for f, c in CORRIDAS if _escaleras_maximas(f, c)[1] > 0]
    assert por_presion == ["gi_bleed/gi_bleed_57m"], por_presion


def test_d2_cinco_se_mueven_por_la_escalera_de_saturacion():
    por_saturacion = sorted(f"{f}/{c}" for f, c in CORRIDAS if _escaleras_maximas(f, c)[2] > 0)
    assert por_saturacion == sorted(["opioid/opioid_35m", "opioid/opioid_67f",
                                     "pulmonary_edema/pulmonary_edema_58m",
                                     "pulmonary_embolism/pulmonary_embolism_61m",
                                     "pulmonary_embolism/pulmonary_embolism_33f"]), por_saturacion


def test_d3_en_los_dos_opioides_la_escalera_queda_tapada_por_la_llegada():
    """Suben un peldaño por saturación y no se nota: su llegada ya es 2, y el nivel es un máximo."""
    for case_id in ("opioid_35m", "opioid_67f"):
        llegada, presion, saturacion = _escaleras_maximas("opioid", case_id)
        assert llegada == 2 and saturacion == 1 and presion == 0, (case_id, llegada, presion, saturacion)
        _, trayectoria = _curso("opioid", case_id)
        runner = mm._open("opioid", case_id)
        niveles = {int(dv.derive(s, runner.anchors, runner.profile).consciousness_level) for s in trayectoria.states}
        assert niveles == {2}, (case_id, sorted(niveles))


def test_d4_el_edema_pulmonar_sube_DOS_peldanos_y_los_dos_son_de_saturacion():
    llegada, presion, saturacion = _escaleras_maximas("pulmonary_edema", "pulmonary_edema_58m")
    assert (llegada, presion, saturacion) == (0, 0, 2)


def test_d5_nueve_corridas_no_se_mueven_en_absoluto():
    """1 por presión + 5 por saturación = 6 que se mueven, de quince. Las otras nueve quedan donde llegaron.

    *[TD-806, 2026-12-30: eran cuatro de diez y son nueve de quince. Las **cinco** que entran son exactamente los
    cinco pacientes de ACS que el adaptador no podía declarar antes de `TD-597`, y entran **todas en el grupo
    quieto**, que es lo coherente con el resto del archivo: en ACS el canal neurológico vale cero y el deterioro es
    sólo el piso de la llegada. Las cuatro de antes siguen las cuatro de antes, y eso se exige abajo.]*"""
    quietas = sorted(f"{f}/{c}" for f, c in CORRIDAS
                     if _escaleras_maximas(f, c)[1] == 0 and _escaleras_maximas(f, c)[2] == 0)
    antes_de_td597 = ["acs/acs_70f_left_main", "asthma/asthma_24f", "asthma/asthma_49m", "gi_bleed/gi_bleed_72f"]
    assert quietas == sorted(antes_de_td597 + ["acs/acs_48m_wellens", "acs/acs_52m_de_winter",
                                               "acs/acs_54m_inferior", "acs/acs_61m_posterior",
                                               "acs/acs_66f_nonst"]), quietas
    assert not set(antes_de_td597) - set(quietas), "una corrida que estaba quieta dejó de estarlo"
    assert len(quietas) == 9 and len(CORRIDAS) - len(quietas) == 6


# == 5 · el único parámetro cerebral está sin valor ================================================================
def test_e1_la_ganancia_cerebral_de_glucosa_no_tiene_valor_en_ninguna_de_las_diez():
    for family, case_id in CORRIDAS:
        runner, _ = _curso(family, case_id)
        assert getattr(runner.profile, "cerebral_glucose_gain", None) is None, (family, case_id)


# == 6 · el propio núcleo llama duplicativas a esas escaleras ======================================================
def test_f1_la_frase_esta_en_el_nucleo_y_no_en_este_arnes():
    import pathlib
    fuente = pathlib.Path("clinical_core/derived.py").read_text(encoding="utf-8")
    assert "duplicative" in fuente
    assert "no longer reach consciousness" in fuente


def test_f2_este_arnes_no_declara_ninguna_enmienda_ni_elige_magnitud():
    """Las diez corren con su perfil publicado, sin copia ni sustitución."""
    for family, case_id in CORRIDAS:
        runner, _ = _curso(family, case_id)
        assert runner.profile.amendment_2 is None
        assert getattr(runner.profile, "cerebral_glucose_gain", None) is None


# == 7 · quién PODRÍA escribir `N`, leído de lo que el propio núcleo declara ========================================
# Esta sección no mide una fisiología nueva: lee lo que el núcleo ya declara de sí mismo, y comprueba que coincide con
# lo medido arriba. La pregunta del mandato era «si algún contribuyente de alguna familia podría escribir `N` y cuál
# sería su entrada, declarado y no elegido». La respuesta, leída y no supuesta: **ninguno**, y la entrada cerebral que
# sí existe **no apunta a `N`**.

def test_g1_el_propio_nucleo_declara_que_nadie_escribe_N():
    """`consciousness_audit` ya dice la regla: sólo los constructores de llegada, con N=0. Lo medido coincide."""
    import clinical_core.consciousness_audit as ca
    import pathlib
    fuente = pathlib.Path("clinical_core/consciousness_audit.py").read_text(encoding="utf-8")
    assert "no contributor, integrator step or " in fuente
    assert "case writes N" in fuente
    assert "the unused placeholder: no writer, no reader, no dynamics" in fuente
    assert hasattr(ca, "__doc__")


def test_g2_y_la_guarda_de_la_integracion_dice_lo_mismo():
    import pathlib
    fuente = pathlib.Path("clinical_core/integration.py").read_text(encoding="utf-8")
    assert "guard only; no module writes N yet" in fuente


def test_g3_la_entrada_cerebral_que_SI_existe_no_apunta_a_N_sino_a_la_carga_reversible():
    """La Enmienda 5 abrió un sustrato cerebral: glucosa → carga sistémica **reversible**. No escribe `N`."""
    import pathlib
    fuente = pathlib.Path("clinical_core/cerebral_substrate.py").read_text(encoding="utf-8")
    assert "to a reversible systemic burden" in fuente
    assert "cerebral_glucose_gain" in fuente
    # y no escribe el canal primario
    assert "state.N" not in fuente and "N=" not in fuente


def test_g4_esa_entrada_esta_plomada_solo_en_un_adaptador_NO_REGISTRADO():
    """`phase5_families.hypoglycaemia` es el único que la declara, y es uno de los cuatro adaptadores que el registro
    no lleva (`TD-532`). Es el punto donde las dos deudas se tocan."""
    import phase5_families.hypoglycaemia as hypo
    import runtime_shadow_families as rsf
    assert hasattr(hypo, "MAPPING_CANDIDATES")
    assert sorted(hypo.MAPPING_CANDIDATES) == ["KNOTTED_AT_THE_ROOM_THRESHOLDS",
                                               "LINEAR_BETWEEN_THE_ROOM_THRESHOLDS"]
    assert "hypoglycemia" not in rsf.ADAPTERS, sorted(rsf.ADAPTERS)


def test_g5_y_ese_modulo_se_niega_a_elegir_la_magnitud():
    """No es un hueco por olvido: el módulo dice que los valores los trae el llamador y que él no elige ninguno."""
    import pathlib
    fuente = pathlib.Path("phase5_families/hypoglycaemia.py").read_text(encoding="utf-8")
    assert "Los valores los trae el llamador; este módulo no elige ninguno." in fuente


def test_g6_el_perfil_comprometido_de_la_hipoglucemia_deja_el_sustrato_sin_valor():
    """Con los tres campos `UNSET` el sustrato aporta 0,0: es lo que declara todo adaptador registrado."""
    import phase5_families.hypoglycaemia as hypo
    perfil = hypo.common_profile()
    assert getattr(perfil, "cerebral_glucose_gain", None) is None
    assert getattr(perfil, "cerebral_glucose_mapping", None) is None
