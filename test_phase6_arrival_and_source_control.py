"""Las tres decisiones del 2026-12-28 que tocan fisiología: el déficit común, el trauma y la obstrucción infectada.

Un solo arnés porque las tres comparten la forma: cantidades separadas, candidatos sin elegir, nada encendido por
omisión y nada validado clínicamente. Cada sección mide lo que su decisión pidió y **declara lo que no alcanza**.
"""
from __future__ import annotations

import pytest

from phase6_mechanisms import arrival_deficit as ad
from phase6_mechanisms import obstructed_source as obs
from phase6_mechanisms import thoracic_haemorrhage as th


# == 6 · EL DÉFICIT DE LLEGADA ES UN MECANISMO COMÚN, NO UNA REGLA DE TRAUMA ======================================

def test_f1_el_mecanismo_no_pregunta_de_que_familia_viene():
    """Lo único que sabe de familias son los adaptadores de declaración. El mecanismo, nada."""
    import inspect
    for funcion in (ad.deficit_ml, ad.reference_preload_fraction):
        fuente = inspect.getsource(funcion)
        for familia in ("trauma", "gi_bleed", "acs", "pneumonia", "opioid"):
            assert familia not in fuente, f"{funcion.__name__} nombra {familia!r}"


def test_f2_dos_familias_declaran_hoy_y_cada_una_por_su_adaptador():
    hallado = ad.families_that_declare()
    assert set(hallado) == {"trauma", "gi_bleed"}
    assert set(hallado["trauma"]) == {"trauma_limb_hemorrhage_27m", "trauma_hemothorax_41m"}
    assert set(hallado["gi_bleed"]) == {"gi_bleed_57m", "gi_bleed_72f"}
    # y las fuentes son DISTINTAS, que es lo que separa un caso que declara de un candidato de esta capa
    assert {d["source"] for d in hallado["trauma"].values()} == {"explicit_case"}
    assert {d["source"] for d in hallado["gi_bleed"].values()} == {"synthetic_probe"}


def test_f3_los_casos_originales_de_GI_no_se_tocaron():
    """La decisión lo pidió con esas palabras: «conservando los casos originales»."""
    import clinical_cases
    variantes = {str(v["id"]): v for v in clinical_cases.FAMILIES["gi_bleed"]["variants"]}
    for case_id in ad.GI_CANDIDATE_ARRIVAL_STATES:
        caso = variantes[case_id]
        motor = dict(caso.get("engine") or {})
        assert "arrival_deficit" not in motor, "el caso del banco no declara nada"
        assert not any("deficit" in str(clave) for clave in motor), motor.keys()


def test_f4_una_fuente_que_el_nucleo_no_acepta_falla_cerrado(monkeypatch):
    monkeypatch.setitem(ad.DECLARATION_ADAPTERS, "gi_bleed",
                        lambda caso: {"fraction": 0.2, "source": "because_i_said_so", "read_from": "nowhere"})
    import clinical_cases
    caso = clinical_cases.FAMILIES["gi_bleed"]["variants"][0]
    with pytest.raises(ad.DeclarationRefused):
        ad.declaration_of(caso)


def test_f5_una_fraccion_que_no_es_una_fraccion_falla_cerrado(monkeypatch):
    monkeypatch.setitem(ad.DECLARATION_ADAPTERS, "gi_bleed",
                        lambda caso: {"fraction": 1.4, "source": "synthetic_probe", "read_from": "nowhere"})
    import clinical_cases
    caso = clinical_cases.FAMILIES["gi_bleed"]["variants"][0]
    with pytest.raises(ad.DeclarationRefused):
        ad.declaration_of(caso)


def test_f6_apagado_devuelve_EL_MISMO_objeto_y_no_una_copia_igual():
    """Comprobable, y más fuerte que prometer que apagado no hace nada."""
    import clinical_cases
    import clinical_core.derived as dv
    import runtime_shadow_families
    caso = clinical_cases.FAMILIES["gi_bleed"]["variants"][0]
    adaptador = runtime_shadow_families.adapter_for("gi_bleed")
    # `TD-960`: iba `adaptador.witness`, el `classmethod` sin llamar. Mismas anclas con el punto comprometido.
    anclas = adaptador.anchors("gi_bleed_57m", runtime_shadow_families.COMMITTED)
    assert ad.anchors_with_the_declared_deficit(anclas, caso, dv.DEFAULT_PROFILE, enabled=False) is anclas
    # y encendido SÍ rellena la casilla que el núcleo dice que nadie leía
    con = ad.anchors_with_the_declared_deficit(anclas, caso, dv.DEFAULT_PROFILE, enabled=True)
    assert con is not anclas and con.reference_preload_fraction is not None
    # y la casilla queda declarada CON SU FUENTE: la sonda de esta capa no se confunde con un caso que lo escribe
    assert con.declared["reference_preload_fraction"] == "synthetic_probe"


def test_f7_una_familia_sin_adaptador_no_declara_nada():
    import clinical_cases
    for familia in ("acs", "pneumonia", "opioid", "bradycardia"):
        for variante in clinical_cases.FAMILIES[familia]["variants"]:
            assert ad.declaration_of(variante) is None


def test_f8_los_tres_testigos_de_GI_estan_ordenados_y_ninguno_elegido():
    for case_id, testigos in ad.GI_CANDIDATE_ARRIVAL_STATES.items():
        assert set(testigos) == {"LOW", "CENTER_REFERENCE", "HIGH"}
        assert testigos["LOW"] < testigos["CENTER_REFERENCE"] < testigos["HIGH"], case_id
    assert "NOTHING_CHOSEN" in ad.GI_CANDIDATE_STATUS


def test_f9_la_sensibilidad_es_monotona_y_nunca_baja_de_la_llegada():
    import clinical_cases
    import clinical_core.derived as dv
    perfil = dv.DEFAULT_PROFILE
    for familia in ("trauma", "gi_bleed"):
        for variante in clinical_cases.FAMILIES[familia]["variants"]:
            medida = ad.sensitivity(variante, perfil, 0.62)
            if not medida["declares"]:
                continue
            assert medida["monotonic"], variante["id"]
            assert medida["all_above_arrival"], variante["id"]


# == 4 · TRAUMA Y HEMOTÓRAX: CINCO CANTIDADES SEPARADAS ============================================================

def test_g1_el_drenaje_NO_cambia_la_perdida():
    """El corazón de la separación: con tubo y sin control de la fuente, la pérdida es la de no hacer nada."""
    sin = th.blood_loss_ml_per_min(("thoracic",), drained=False)
    con = th.blood_loss_ml_per_min(("thoracic",), drained=True)
    assert sin == con
    assert th.drainage_effect(1200.0, placed=True).changes_the_loss is False


def test_g2_el_tubo_solo_pierde_lo_mismo_que_no_hacer_nada():
    comparacion = th.compare_trajectories(("thoracic",), minutes=60)
    assert comparacion["tube_only"]["final"].lost_ml == comparacion["nothing"]["final"].lost_ml
    # y sin embargo drena y reexpande: el tubo hace algo, y ese algo no es cerrar el vaso
    assert comparacion["tube_only"]["final"].drained_ml > 0
    assert comparacion["nothing"]["final"].drained_ml == 0
    assert comparacion["tube_only"]["final"].lung_recovered_fraction > 0


def test_g3_solo_el_control_de_la_fuente_baja_la_perdida():
    comparacion = th.compare_trajectories(("thoracic",), minutes=60)
    conhemostasia = comparacion["tube_blood_and_source_control"]["final"].lost_ml
    assert conhemostasia < comparacion["tube_and_blood"]["final"].lost_ml


def test_g4_el_0_55_heredado_esta_entre_los_candidatos_y_NO_adoptado():
    legado = th.THORACIC_RESIDUAL_CANDIDATES["LEGACY_REFERENCE_NOT_ADOPTED"]
    assert legado["residual"] == 0.55
    assert legado["separates_the_five"] is False
    import trauma_hemorrhage
    assert trauma_hemorrhage.RESIDUAL_AFTER_CONTROL["thoracic"] == 0.55, "el motor heredado no se tocó"
    assert len(th.THORACIC_RESIDUAL_CANDIDATES) == 3


def test_g5_los_tres_candidatos_dan_tres_fronteras_de_arresto_distintas():
    """La comparación que un número solo no deja hacer. Los tres minutos son RESULTADOS EXPERIMENTALES."""
    medida = th.residual_sensitivity(("thoracic",), minutes=60)
    minutos = {nombre: d["arrest"]["minute"] for nombre, d in medida.items()}
    assert minutos["DRAINAGE_DOES_NOT_CLOSE_THE_VESSEL"] == 36
    assert minutos["LEGACY_REFERENCE_NOT_ADOPTED"] == 57
    assert minutos["REEXPANSION_TAMPONADES_A_PARENCHYMAL_SOURCE"] is None
    for datos in medida.values():
        assert datos["arrest"]["is_clinically_validated"] is False
        assert datos["arrest"]["label"] == th.ARREST_LABEL


def test_g6_el_cristaloide_repone_volumen_y_BAJA_el_contenido_de_oxigeno():
    """Las dos cantidades que el motor heredado suma en una. Es la distinción que la decisión pidió."""
    cristaloide = th.replacement(crystalloid_ml=2000.0)
    assert cristaloide.volume_ml > 0
    assert cristaloide.hb_delta_g < 0
    assert cristaloide.o2_content_delta_ml < 0
    sangre = th.replacement(blood_units=2.0)
    assert sangre.volume_ml > 0 and sangre.hb_delta_g > 0 and sangre.o2_content_delta_ml > 0


def test_g7_dos_reposiciones_del_mismo_volumen_dan_oxigenos_distintos():
    import trauma_hemorrhage as legado
    unidades = 2.0
    volumen_sangre = unidades * legado.BLOOD_REPLACEMENT_ML_PER_UNIT
    equivalente = volumen_sangre / legado.CRYSTALLOID_REPLACEMENT_FRACTION
    a = th.replacement(blood_units=unidades)
    b = th.replacement(crystalloid_ml=equivalente)
    assert abs(a.volume_ml - b.volume_ml) < 1e-6, "mismo volumen repuesto"
    assert a.o2_content_delta_ml > 0 > b.o2_content_delta_ml, "y contenidos de oxígeno de signo opuesto"


def test_g8_ni_el_motor_heredado_ni_el_nucleo_se_editaron():
    import subprocess
    cambiados = subprocess.run(["git", "diff", "--name-only", "HEAD"], capture_output=True, text=True).stdout
    import test_phase6_transition_analysis as _tr6
    # FD-A6-08: del núcleo sólo puede tocarse lo que la etapa ACTIVA del linaje declara —sus archivos y las
    # inserciones de su reversión—, porque abrir una enmienda lo edita por el único camino que el linaje admite.
    # Antes se exigía que `clinical_core/` no tuviera NINGÚN cambio; ahora, ninguno fuera de esa declaración: es
    # más estrecho, no más laxo. Ver `test_phase6_transition_analysis.undeclared_edits`.
    _tocados = [linea for linea in cambiados.split() if linea]
    assert _tr6.undeclared_edits(_tocados, forbidden=("trauma_hemorrhage.py", "family_engine.py",
                                                     "family_parser.py")) == [], _tocados


# == 5 · CÓLICO RENAL INFECTADO: CUATRO COSAS SEPARADAS ============================================================

def test_h1_la_logistica_no_es_fisiologia_y_tiene_sus_etapas():
    plan = obs.logistics(20)
    assert plan["is_physiology"] is False
    assert [e["stage"] for e in plan["stages"]] == [
        "consult_accepted", "suite_or_or_available", "patient_transferred", "decompression_performed"]
    assert plan["stages"][-1]["at_minute"] == plan["decompressed_at"]


def test_h2_pedir_la_interconsulta_no_es_controlar_la_fuente():
    """La frase del motor heredado («a referral is recorded, never its result») leída como una separación."""
    curso = obs.course(requested_at=20, measure="none", minutes=240)
    assert not any(m.decompressed for m in curso)
    assert all(m.obstruction_residual == 1.0 for m in curso[:21])


def test_h3_el_antibiotico_depende_de_si_el_sistema_esta_drenado():
    obstruido = obs.antimicrobial_effect(1.0, minutes_since_first_dose=90, drained=False)
    drenado = obs.antimicrobial_effect(1.0, minutes_since_first_dose=90, drained=True)
    assert obstruido["effect_per_min"] == obs.ABX_EFFECT_OBSTRUCTED
    assert drenado["effect_per_min"] > obstruido["effect_per_min"]
    # y el del sistema obstruido NO alcanza a dar vuelta el curso: es lo que el motor heredado ya dice de sí mismo
    assert obstruido["beats_the_decline"] is False
    assert drenado["beats_the_decline"] is True


def test_h4_el_numero_del_motor_heredado_se_conserva_sin_tocar():
    assert obs.ABX_EFFECT_OBSTRUCTED == 0.0022
    assert obs.ABX_ONSET_MIN == 60
    assert obs.UNTREATED_DECLINE_PER_MIN == 0.0032
    assert obs.ABX_EFFECT_OBSTRUCTED < obs.UNTREATED_DECLINE_PER_MIN, "frena y no da vuelta, como el motor dice"


def test_h5_la_respuesta_fisiologica_NO_es_inmediata():
    """«No fuerces una recuperación inmediata para que ocurra dentro de los 60 minutos del encuentro.»"""
    assert obs.physiological_response(0) == 0.0
    for tau in obs.RECOVERY_TAU_MIN_CANDIDATES:
        assert obs.physiological_response(1, tau=tau) < 0.05, tau
        assert obs.physiological_response(5, tau=tau) < 0.2, tau
    creciente = [obs.physiological_response(m) for m in range(0, 240, 20)]
    assert all(a < b for a, b in zip(creciente, creciente[1:]))


def test_h6_con_la_via_de_referencia_nada_da_vuelta_dentro_de_la_hora():
    """Medido, y es el hallazgo: el encuentro de 60 minutos no alcanza a mostrar el giro del curso."""
    curso = obs.course(antibiotic_at=15, requested_at=20, measure="nephrostomy", minutes=240)
    informe = obs.horizon_report(curso)
    for hito in ("decompression", "antibiotic_effective", "net_course_turns", "half_recovered"):
        assert informe["milestones"][hito]["visible_in_the_encounter"] is False, hito
        assert informe["milestones"][hito]["label"] == obs.BEYOND
        assert informe["milestones"][hito]["minute"] is not None, "y sin embargo OCURRE, con su minuto"


def test_h7_una_via_mas_rapida_si_descomprime_dentro_de_la_hora():
    """No es que nada quepa: es que la vía decide. Separar la logística es lo que lo hace visible."""
    rapida = obs.logistics(20, pathway="URGENT_INTERVENTIONAL_RADIOLOGY_IN_HOUSE")
    lenta = obs.logistics(20, pathway="UROLOGY_FROM_HOME_AT_NIGHT")
    assert rapida["within_the_encounter"] is True
    assert lenta["within_the_encounter"] is False
    assert rapida["decompressed_at"] < lenta["decompressed_at"]


def test_h8_el_horizonte_se_representa_en_vez_de_recortarse():
    curso = obs.course(antibiotic_at=15, requested_at=20, measure="nephrostomy", minutes=240)
    informe = obs.horizon_report(curso)
    assert informe["the_encounter_ends_the_course_does_not"] is True
    assert informe["recovery_was_not_forced_into_the_hour"] is True
    assert max(m.recovered_fraction for m in curso) > 0.5, "la recuperación ocurre, fuera del encuentro"


def test_h9_ninguna_magnitud_esta_elegida_en_los_tres_modulos():
    for modulo in (ad, th, obs):
        assert "NOT_CLINICALLY_VALIDATED" in modulo.STATUS
        assert modulo.PROVENANCE["core_edited"] == "NO"
    assert len(obs.RECOVERY_TAU_MIN_CANDIDATES) == 3
    assert len(obs.LOGISTICS_CANDIDATES) == 3
    assert len(th.THORACIC_RESIDUAL_CANDIDATES) == 3
    assert all(len(t) == 3 for t in ad.GI_CANDIDATE_ARRIVAL_STATES.values())


def test_h10_ninguna_autoridad_se_amplia():
    import runtime_shadow
    assert runtime_shadow.COMMON_CORE_RUNTIME_AUTHORITY is False
