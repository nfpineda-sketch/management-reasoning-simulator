"""W6: la tercera familia clínica, con una dimensión fisiopatológica que las dos migradas no tienen.

Lo que protege: que la familia sea de verdad distinta (el sustrato, no el oxígeno); que reutilice el mecanismo común
en vez de construir uno propio; que exija **una sola** capacidad nueva y que lo que no exige esté dicho; y que las
dos limitaciones que la medición dejó abiertas se declaren en vez de ajustarse.

Lo que NO protege: ningún umbral está aprobado, la familia no está migrada y ningún adaptador la lee.
"""
from __future__ import annotations

# La condición es el ESTADO REAL del linaje, no una variable de entorno. Mientras lo fue, estas pruebas se
# saltaban en toda corrida que no declarara la vista previa, también con la enmienda ya certificada, sin que
# nada lo dijera. Certificada la Enmienda 4 (2026-12-20) corren en cualquier corrida, con o sin el complemento
# de vista previa, y vuelven a saltarse solas en la certificación del sucesor siguiente.
import pytest


# PHASE2_AMENDMENT_5: el porton va por MARCA y no por `skipif`, porque un `skipif` se evalua al importar el modulo y
# la vista previa de certificacion instala su parche despues: asi estas mediciones se saltaban tambien con la vista
# previa puesta. La garantia no cambia; la comprobacion vive en `conftest._lineage_gated_marker`.
pytestmark = pytest.mark.lineage_gated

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
    # La tercera, medida en el ciclo de consolidación al correr la familia por el mecanismo común de verdad.
    assert "COMMON_DYNAMICS_ATTENUATES_THE_PEAK" in hg.LIMITATIONS
    assert "decisión docente" in hg.LIMITATIONS["COMMON_DYNAMICS_ATTENUATES_THE_PEAK"]


def test_c5_lo_que_la_migracion_pondria_a_prueba_esta_escrito_antes_de_migrarla():
    said = hg.what_the_migration_would_reveal()
    assert "no viene del oxígeno" in said["the_common_consciousness_takes_a_fourth_input"]
    assert "un solo dueño" in said["the_sympathetic_channel_gets_a_second_writer"]
    assert "al revés" in said["what_would_break_first"]


# -- D. la familia corriendo por el núcleo DE VERDAD (ciclo de consolidación, 2026-12-20) -----------------------
def test_d1_la_escala_de_consciencia_se_lee_del_nucleo_y_no_es_una_copia():
    """El defecto que este ciclo encontró: `_level` tenía cortes propios (0,20 / 0,50 / 0,75) mientras su docstring
    afirmaba que eran los del mecanismo común. Los del núcleo son otros. Ahora se leen de ahí, así que mover los
    cortes del núcleo mueve a esta familia, que es lo que «la misma escala» tiene que significar."""
    from clinical_core import systemic_consciousness as sc
    assert sc.CATEGORY_CUTS == (0.25, 0.5, 0.8), "si el núcleo los cambia, esta prueba lo dice"
    for burden in (0.0, 0.19, 0.2, 0.249, 0.25, 0.49, 0.5, 0.74, 0.75, 0.799, 0.8, 1.0):
        assert hg._level(burden) == sc.category_index(burden)
    # las dos franjas en las que la copia difería del núcleo, nombradas para que no vuelvan
    assert hg._level(0.20) == 0 and hg._level(0.75) == 2


def test_d2_el_curso_comun_va_por_detras_de_la_glucemia_y_atenua_el_pico():
    """Medido, no contado: con la carga integrada por `burden_after` —tau_rise y tau_clear del perfil ratificado— el
    deterioro llega más tarde que en la lectura estacionaria y el pico se atenúa. Son dos lecturas de la misma
    trayectoria y la que manda es la común; la estacionaria queda declarada como límite superior."""
    sin_tratar = hg.course_vs_steady("untreated")
    assert sin_tratar["steady_levels"] == [0, 1, 2, 3]
    assert sin_tratar["common_levels"] == [0, 0, 2, 3], "al minuto 60 la carga es 0,2473, bajo el corte 0,25"
    assert sin_tratar["common_burden"] == [0.0, 0.2473, 0.6297, 0.8712]
    assert sin_tratar["common_worst"] == sin_tratar["steady_worst"] == 3
    recaida = hg.course_vs_steady("sulfonylurea_recurrence")
    assert recaida["steady_levels"] == [0, 1, 0, 2] and recaida["common_levels"] == [0, 1, 0, 1]
    # la carga de la recaída es MAYOR que la de la primera caída y aun así el nivel observable es el mismo
    assert recaida["common_burden"][3] > recaida["common_burden"][1]
    assert hg.course("untreated")["reading"] == "COMMON_MECHANISM"
    assert hg.trajectory("untreated")["reading"] == "STEADY_UPPER_BOUND"


def test_d3_la_mitad_adrenergica_corre_en_el_nucleo_y_la_perfusion_no_se_mueve():
    """El hallazgo positivo: el núcleo responde a la glucemia por el canal simpático que ya tiene, y **no** mueve el
    relleno capilar ni el lactato. `what_would_break_first` temía lo contrario y no pasa."""
    said = hg.the_adrenergic_half_measured()
    assert said["drive_target"] == 0.44 and said["heart_rate"] == [80.0, 91.0]
    assert said["crt_s"] == [2.0, 2.0] and said["lactate"] == [1.0, 1.0]
    assert said["delivery_rel"] == [1.0, 1.0]
    assert "PROVISIONAL" in said["parameter_status"], "la ganancia no está elegida: +11 lpm a 26 mg/dL es lo que hay"
    # y la consciencia NO se mueve por esta vía: la mitad cerebral es justo lo que falta
    assert said["consciousness_level"] == [0, 0]


def test_d4_la_intervencion_que_no_toca_el_sustrato_no_cambia_nada():
    """La cuarta categoría que el encargo pide junto a las tratadas y las no tratadas: claramente no beneficiosa."""
    assert hg.TRAJECTORIES["crystalloid_without_dextrose"]["category"] == "NOT_BENEFICIAL"
    assert hg.TRAJECTORIES["crystalloid_without_dextrose"]["repeats_the_course_of"] == "untreated"
    fluido, sin_tratar = hg.course("crystalloid_without_dextrose"), hg.course("untreated")
    assert fluido["rows"] == sin_tratar["rows"], "no toca el sustrato: el curso es el mismo, y se declara"
    assert {item["category"] for item in hg.TRAJECTORIES.values()} == {
        "UNTREATED", "APPROPRIATE", "INSUFFICIENT", "LATE", "RECURRENCE", "NOT_BENEFICIAL"}


def test_d5_la_familia_trae_sus_dos_escritores_porque_el_nucleo_no_escribe_la_glucosa():
    """La cuenta de «una sola capacidad» sigue siendo verdadera, y ahora completa: la capacidad que falta en el
    NÚCLEO es una (el mapeo cerebral), y los dos escritores son lo que toda familia aporta. Medido: el canal existe
    y ningún módulo de enfermedad lo escribe."""
    import pathlib
    from clinical_core import Channel, modules
    from clinical_core.integration import CHANNEL_BOUNDS
    assert CHANNEL_BOUNDS[Channel.GLUCOSE][:3] == (15.0, 350.0, "adopted"), "el canal existe, con su banda adoptada"
    carpeta = pathlib.Path(modules.__file__).parent
    archivos = sorted(path for path in carpeta.glob("*.py") if path.name != "__init__.py")
    assert len(archivos) >= 7, [path.name for path in archivos]
    escriben = [path.name for path in archivos if "Channel.GLUCOSE" in path.read_text(encoding="utf-8")]
    assert escriben == [], f"si algún día uno la escribe, esta prueba lo dice: {escriben}"
    assert len(hg.statement()["brings_its_own"]) == 2
    assert len(hg.statement()["requires"]) == 1, "la capacidad del núcleo sigue siendo UNA"


# -- E. el motor, de extremo a extremo --------------------------------------------------------------------------
def test_e1_el_motor_reproduce_la_glucemia_declarada_con_escritores_y_procedencia():
    """Los escritores son sondas que el núcleo reconoce como tales por el módulo que las define, y el canal de la
    glucosa existe con su banda: la trayectoria declarada se reproduce minuto a minuto sin tocar `clinical_core/`."""
    for name in ("untreated", "dextrose_appropriate", "sulfonylurea_recurrence"):
        said = hg.engine_course(name)
        assert said["engine_glucose"] == said["declared_glucose"], (name, said["engine_glucose"])
        assert said["reading"] == "THE_ENGINE"
    from clinical_core.integration import _is_a_probe
    escritores = hg.engine_writers("sulfonylurea_recurrence")
    assert len(escritores) == 3 and all(_is_a_probe(item) for item in escritores)
    assert len({item.id for item in escritores}) == 3, "dos contribuidores con la misma procedencia los rechaza el núcleo"


def test_e2_el_motor_lleva_una_hipoglucemia_grave_con_el_paciente_despierto():
    """EL ARGUMENTO CENTRAL DE ESTA FAMILIA, medido en el motor y no inferido: la glucemia cae de 118 a 26 mg/dL en
    tres horas y el paciente termina **despierto**, con el relleno capilar, el lactato y la entrega intactos y once
    latidos más. Falta exactamente una cosa, y aquí se ve faltar."""
    said = hg.engine_course("untreated")
    assert set(said["consciousness_levels"]) == {0}, "ninguna de las 181 filas mueve la consciencia"
    assert said["heart_rate"] == [80.0, 91.0]
    final = said["rows"][-1]
    assert final["glucose_mg_dl"] == 26.0 and final["sympathetic_drive"] == 0.44
    assert final["crt_s"] == 2.0 and final["lactate"] == 1.0 and final["delivery_rel"] == 1.0
    # y la dextrosa suficiente ni siquiera deja taquicardia al final
    assert hg.engine_course("dextrose_appropriate")["heart_rate"] == [80.0, 80.0]
