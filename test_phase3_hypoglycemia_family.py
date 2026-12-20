"""W6: la tercera familia clínica, con una dimensión fisiopatológica que las dos migradas no tienen.

Lo que protege: que la familia sea de verdad distinta (el sustrato, no el oxígeno); que reutilice el mecanismo común
en vez de construir uno propio; que exija **una sola** capacidad nueva y que lo que no exige esté dicho; y que las
dos limitaciones que la medición dejó abiertas se declaren en vez de ajustarse.

Lo que NO protege: ningún umbral está aprobado, la familia no está migrada y ningún adaptador la lee.
"""
from __future__ import annotations

import os

import pytest

pytestmark = pytest.mark.skipif(
    not os.environ.get("MRS_CORE_CERTIFICATION_PREVIEW", "").strip(),
    reason="needs MRS_CORE_CERTIFICATION_PREVIEW: the Amendment-4 lineage is still a CANDIDATE and the gate "
           "refuses it, which is the declared state of the amendment and not a defect")

import test_core_hypoglycemia_family as hg


# -- A. que sea otra familia, y otra dimensión ------------------------------------------------------------------
def test_a1_es_distinta_de_las_dos_migradas_y_lo_dice_por_su_dimension():
    said = hg.statement()
    assert said["migrated"] is False and said["read_by_any_registered_adapter"] is False
    assert said["second_engine"] is False and said["edits_the_core"] is False
    assert any("gi_bleed" in text for text in said["distinct_from"])
    assert any("opioid" in text for text in said["distinct_from"])
    import runtime_shadow_families as rsf
    assert "hypoglycemia" not in rsf.ADAPTERS, "no está migrada: eso es lo que este candidato NO hace"


def test_a2_el_paciente_queda_arreactivo_con_la_entrega_de_oxigeno_intacta():
    """La prueba de que la dimensión es nueva: ni la hemorragia ni el opioide pueden producir este cuadro."""
    said = hg.the_oxygen_path_is_untouched()
    assert said["consciousness_level"] == 3 and said["glucose_mg_dl"] == 26.0
    assert said["oxygen_delivery_relative"] == 1.0 and said["lactate_from_the_oxygen_deficit"] == 0.0
    assert said["haemoglobin_unchanged"] and said["saturation_unchanged"]


def test_a3_el_nucleo_ya_lee_la_glucosa_para_lo_adrenergico_y_no_para_lo_cerebral():
    """CORRECCIÓN de lo que esta prueba suponía: el núcleo **sí** lee la glucosa. La mitad adrenérgica de esta
    familia ya existe —`sympathetic_per_hypoglycaemia_mg_dl` con umbral 70 mg/dL— y lo que falta es la mitad
    CEREBRAL. Eso hace el hueco más pequeño y más preciso, no más grande."""
    from clinical_core.state import CoreState
    from clinical_core import derived as dv
    assert "glucose" in CoreState.__dataclass_fields__
    # la mitad que YA está
    assert "sympathetic_per_hypoglycaemia_mg_dl" in dv.CoreProfile.__dataclass_fields__
    assert dv.DEFAULT_PROFILE.hypoglycaemia_threshold_mg_dl == 70.0
    assert dv.PARAMETERS["hypoglycaemia_threshold_mg_dl"][0] == dv.PROVISIONAL
    texto = open(dv.__file__, encoding="utf-8").read()
    assert "profile.hypoglycaemia_threshold_mg_dl - state.glucose" in texto
    # la mitad que NO está: ningún campo del perfil lleva la glucosa a la consciencia
    cerebral = [name for name in dv.CoreProfile.__dataclass_fields__
                if "glyc" in name and ("conscious" in name or "cerebral" in name or "burden" in name)]
    assert cerebral == [], "si algún día el núcleo lo lee, esta prueba lo dice y la capacidad deja de ser nueva"
    assert hg.statement()["candidate_mapping"][0][0] == dv.DEFAULT_PROFILE.hypoglycaemia_threshold_mg_dl


# -- B. qué reutiliza y qué exige -------------------------------------------------------------------------------
def test_b1_reutiliza_el_mecanismo_comun_y_no_construye_uno_propio():
    said = hg.statement()
    assert "REVERSIBLE_SYSTEMIC" in said["reuses"]["consciousness"]
    assert "sympathetic_per_hypoglycaemia_mg_dl" in said["reuses"]["adrenergic_response"]
    assert "NO hay que construirla" in said["reuses"]["adrenergic_response"]
    assert "CoreState.glucose" in said["reuses"]["state_field"]
    import test_core_bidirectional_consciousness as bc
    assert "REVERSIBLE_SYSTEMIC" in bc.CAUSES, "la causa que reutiliza es una de las tres que ya existen"


def test_b2_exige_una_sola_capacidad_y_las_demas_estan_descartadas_por_nombre():
    said = hg.statement()
    assert len(said["requires"]) == 1 and "glucose_to_systemic_burden_mapping" in said["requires"]
    assert "hypoxaemic_drive_mapping" in said["requires"]["glucose_to_systemic_burden_mapping"]
    assert len(said["does_not_require"]) >= 5
    assert any("contrarregulación hormonal" in text for text in said["does_not_require"])
    assert any("segundo motor" in text for text in said["does_not_require"])


def test_b3_nada_esta_elegido_ni_aprobado_y_falla_cerrado():
    said = hg.statement()
    assert said["chosen"] is None and said["approved_threshold"] is None
    assert said["clinically_approved"] is False
    for bad in ("MEDIUM", "", None, 1.0):
        with pytest.raises(hg.NotPartOfThisFamily):
            hg.systemic_burden(50.0, witness=bad)
    for bad in (-1.0, float("nan")):
        with pytest.raises(hg.NotPartOfThisFamily):
            hg.systemic_burden(bad)
    with pytest.raises(hg.NotPartOfThisFamily):
        hg.trajectory("no_existe")


# -- C. las cinco trayectorias ----------------------------------------------------------------------------------
def test_c1_la_carga_es_cero_en_normoglucemia_y_monotona_hacia_abajo():
    assert hg.systemic_burden(118.0) == 0.0 and hg.systemic_burden(70.0) == 0.0
    valores = [hg.systemic_burden(g) for g in (70.0, 60.0, 54.0, 45.0, 40.0, 30.0, 20.0, 10.0)]
    assert all(later >= earlier for earlier, later in zip(valores, valores[1:]))
    assert valores[-1] == valores[-2] == 1.0, "por debajo del punto más bajo se sostiene, no se extrapola"


@pytest.mark.parametrize("witness", sorted(hg.WITNESSES))
def test_c2_sin_dextrosa_se_deteriora_en_los_tres_testigos_y_solo_dos_llegan_a_arreactivo(witness):
    """Medido, no forzado: con 26 mg/dL el testigo BAJO llega a nivel 2 y los otros dos a 3. La diferencia entre
    testigos es lo que un testigo es para: no se ajustó la ganancia para que los tres dieran lo mismo."""
    said = hg.trajectory("untreated", witness=witness)
    assert said["arrival_level"] == 0 and said["outcome"] == "DETERIORATED"
    assert said["worst_level"] == (2 if witness == "LOW" else 3), (witness, said["worst_level"])


def test_c3_la_dextrosa_suficiente_recupera_y_la_recurrencia_vuelve_a_caer():
    buena = hg.trajectory("dextrose_appropriate")
    assert buena["final_level"] == 0 and buena["outcome"] == "RECOVERED"
    recurrencia = hg.trajectory("sulfonylurea_recurrence")
    assert recurrencia["rows"][2]["consciousness_level"] == 0 and recurrencia["final_level"] == 2
    assert recurrencia["outcome"] == "DETERIORATED", "la recurrencia no es un mecanismo nuevo: es otra duración"


def test_c4_las_dos_limitaciones_se_declaran_en_vez_de_ajustarse():
    """La dextrosa corta deja 58 mg/dL y el nivel vuelve a 0, así que se lee RECUPERADA. No se tocó el corte."""
    corta = hg.trajectory("dextrose_insufficient")
    assert corta["rows"][-1]["glucose_mg_dl"] == 58.0 and corta["final_level"] == 0
    assert corta["outcome"] == "RECOVERED"
    assert "INSUFFICIENT_DEXTROSE_READS_AS_RECOVERED" in hg.LIMITATIONS
    assert "decisión docente" in hg.LIMITATIONS["INSUFFICIENT_DEXTROSE_READS_AS_RECOVERED"]
    tardia = hg.trajectory("dextrose_late")
    assert tardia["final_level"] == 0, "la tardía recupera igual que la precoz: no hay secuela representada"
    assert "NO_NEUROGLYCOPENIC_SEQUELAE" in hg.LIMITATIONS


def test_c5_lo_que_la_migracion_pondria_a_prueba_esta_escrito_antes_de_migrarla():
    said = hg.what_the_migration_would_reveal()
    assert "no viene del oxígeno" in said["the_common_consciousness_takes_a_fourth_input"]
    assert "un solo dueño" in said["the_sympathetic_channel_gets_a_second_writer"]
    assert "al revés" in said["what_would_break_first"]
