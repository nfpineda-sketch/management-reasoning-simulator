"""Fisiología real contra información disponible: las cinco clases, medidas sobre las doce familias del banco.

Punto 1 del mandato del 2026-12-29. Cierra `TD-590` (dos fuentes del potasio que se contradecían) y `TD-591` (el
estado «no declarado» que ningún caso ejercitaba).
"""

from __future__ import annotations

import pytest

import clinical_cases as cc
import phase5_families.arrival as arrival
import phase5_families.bradycardia as brady
import phase5_families.knowledge_state as ks
from clinical_core.state import CoreInvariantError

BANK = tuple((family, variant["id"]) for family, row in cc.FAMILIES.items() for variant in row["variants"])


# == A · El principio, sobre las doce familias =====================================================================

def test_a1_las_cinco_distinciones_del_mandato_estan_representadas_en_cuatro_clases():
    """Cinco distinciones, cuatro clases ejecutables, y la diferencia **dicha** en vez de disimulada.

    El estado fisiológico real es transversal: no es una categoría paralela a las otras cuatro, sino lo que las dos
    primeras afirman y las dos últimas no pueden afirmar. Inventar una quinta constante para que el conteo cuadrara
    habría creado una categoría sin contenido propio; en cambio el mapeo deja a la vista dónde vive cada distinción.
    """
    assert len(ks.MANDATE_DISTINCTIONS) == 5, "las cinco del mandato están todas"
    assert len(ks.CLASSES) == 4
    for distinction, where in ks.MANDATE_DISTINCTIONS.items():
        assert where in ks.CLASSES or where.startswith("transversal:"), f"{distinction}: {where}"
    transversales = [w for w in ks.MANDATE_DISTINCTIONS.values() if w.startswith("transversal:")]
    assert len(transversales) == 1, "sólo el estado fisiológico real es transversal"
    assert set(ks.MANDATE_DISTINCTIONS.values()) >= set(ks.CLASSES), "ninguna clase queda sin distinción que la use"
    for kind in ks.CLASSES:
        assert ks.MEANING[kind].strip(), kind


def test_a2_el_principio_se_sostiene_en_los_31_casos_de_las_12_familias():
    """Generalizable no es una promesa del docstring: se mide sobre todo el banco."""
    assert len(BANK) == 31, BANK
    for family, case_id in BANK:
        case = arrival.bank_case(family, case_id)
        assert ks.knowledge_problems(case) == [], f"{family}/{case_id}: {ks.knowledge_problems(case)}"


def test_a3_lo_que_el_residente_ve_es_un_subconjunto_de_lo_que_el_nucleo_puede_usar():
    """La separación del mandato: el núcleo puede usar más de lo que el residente sabe, nunca menos.

    Ésta es la asimetría que el punto 1 pide. Si fuera una igualdad, el núcleo no podría usar un laboratorio sin
    enseñárselo; si fuera al revés, el residente vería algo que el núcleo no tiene.
    """
    strictly_more = 0
    for family, case_id in BANK:
        case = arrival.bank_case(family, case_id)
        known = set(ks.what_the_resident_knows(case))
        usable = set(ks.what_the_core_may_use(case))
        assert known <= usable, f"{family}/{case_id}"
        if known < usable:
            strictly_more += 1
    assert strictly_more > 0, "en algún caso el núcleo usa más de lo que el residente ve, o la separación no sirve"


def test_a4_la_clase_sale_de_la_ruta_y_no_de_una_lista_de_nombres():
    """Por eso es generalizable: una familia nueva hereda la clasificación sin declarar nada."""
    assert ks.class_of_path(("observable", "sbp")) == ks.PHYSIOLOGICAL_AND_KNOWN
    assert ks.class_of_path(("investigations", "basic_labs", "result", "x")) == \
        ks.PHYSIOLOGICAL_AVAILABLE_IF_REQUESTED
    assert ks.class_of_path(("engine", "whatever")) is None, "los parámetros del motor no son datos del paciente"
    assert ks.class_of_path(None) is None


# == B · TD-590: la fuente contradictoria, eliminada ==============================================================

def test_b1_el_potasio_de_los_cuatro_casos_es_fisiologia_real_y_no_un_desconocido():
    """**`TD-590` cerrado.** Los cuatro casos declaran su potasio en el laboratorio y el núcleo puede usarlo.

    Antes, `potassium_state` miraba sólo `engine.bradycardia.potassium` —los parámetros del motor— y por eso llamaba
    `UNKNOWN_NOT_A_NORMAL_VALUE` a tres casos que sí traen el valor en `investigations.basic_labs`. No eran dos
    verdades en conflicto: era una fuente mirando en el sitio equivocado.
    """
    esperado = {"bradycardia_ccb_68m": 4.4, "bradycardia_bb_54f": 4.2,
                "bradycardia_hyperk_63m": 7.6, "bradycardia_avb3_78f": 4.8}
    for case_id, k in esperado.items():
        state = brady.potassium_state(case_id)
        assert state["state"] == brady.K_DECLARED, f"{case_id}: {state}"
        assert state["k_mmol_l"] == pytest.approx(k), case_id
        assert state["knowledge_class"] == ks.PHYSIOLOGICAL_AVAILABLE_IF_REQUESTED
        assert state["known_to_the_resident"] is False, "usarlo NO se lo enseña al residente"


def test_b2_la_capa_de_la_familia_y_el_ancla_del_nucleo_leen_el_MISMO_potasio():
    """La prueba de que ya hay **una sola** resolución: las dos rutas antes discrepantes coinciden en los cuatro."""
    for case_id in brady.CASES:
        de_la_familia = brady.potassium_state(case_id)["k_mmol_l"]
        del_ancla = arrival.truth("bradycardia", case_id)["potassium_mmol_l"]
        assert de_la_familia == pytest.approx(float(del_ancla)), \
            f"{case_id}: la familia lee {de_la_familia} y el ancla {del_ancla}"


def test_b3_la_procedencia_es_explicita_y_nombra_la_ruta_del_dato():
    """«Construye una única resolución con procedencia explícita»: la procedencia es la ruta, no una etiqueta."""
    state = brady.potassium_state("bradycardia_hyperk_63m")
    assert "investigations.basic_labs.result.potassium_mmol_l" in state["source"]


# == C · TD-591: el estado no declarado, ejercitado sin tocar el banco ============================================

def test_c1_las_variantes_de_prueba_ejercitan_el_estado_no_declarado():
    """**`TD-591` cerrado.** El estado se comprueba sobre material derivado de un caso real, no descrito."""
    case = arrival.bank_case("bradycardia", "bradycardia_hyperk_63m")
    cubierto = ks.probe_covers_every_class(case, "potassium_mmol_l")
    assert cubierto["as_in_the_bank"] == ks.PHYSIOLOGICAL_AVAILABLE_IF_REQUESTED
    assert cubierto[ks.PROBE_WITHHELD] == ks.UNDECLARED


def test_c2_escribir_el_valor_fuera_de_su_ruta_NO_se_lo_ensena_al_residente():
    """**El control negativo de la capa.** La clase es del sistema, no del caso.

    Un caso no puede volver «visto al llegar» un potasio escribiéndolo en `observable`: la ruta la publica el núcleo.
    Y es clínicamente correcto —un potasio no se ve mirando al paciente, hay que pedir el laboratorio—, mientras que
    una glucemia capilar sí, y por eso su ruta publicada **es** `observable`.
    """
    case = arrival.bank_case("bradycardia", "bradycardia_hyperk_63m")
    movido = ks.probe_variant(case, "potassium_mmol_l", ks.PROBE_WRITTEN_SOMEWHERE_ELSE)
    resuelto = ks.resolve(movido, "potassium_mmol_l")
    assert resuelto["known_to_the_resident"] is False
    assert resuelto["class"] == ks.UNDECLARED, "escribirlo en otro sitio no lo declara"
    # y el contraste que lo hace clínicamente legible
    glucosa = ks.resolve(arrival.bank_case("hypoglycemia", cc.FAMILIES["hypoglycemia"]["variants"][0]["id"]),
                         "glucose_mg_dl")
    assert glucosa["class"] == ks.PHYSIOLOGICAL_AND_KNOWN, "la glucemia capilar SÍ se mide a la cabecera"


def test_c3_la_variante_de_prueba_no_modifica_el_banco_historico():
    """«sin modificar silenciosamente el banco histórico»: comprobado leyendo el banco después."""
    antes = arrival.bank_case("bradycardia", "bradycardia_hyperk_63m")
    ks.probe_variant(antes, "potassium_mmol_l", ks.PROBE_WITHHELD)
    despues = arrival.bank_case("bradycardia", "bradycardia_hyperk_63m")
    assert despues["investigations"]["basic_labs"]["result"]["potassium_mmol_l"] == pytest.approx(7.6)
    assert "_probe" not in despues, "la marca de la sonda no se filtró al banco"


def test_c4_la_variante_se_marca_para_que_nadie_la_confunda_con_un_caso_real():
    case = arrival.bank_case("bradycardia", "bradycardia_hyperk_63m")
    sonda = ks.probe_variant(case, "potassium_mmol_l", ks.PROBE_WITHHELD)
    assert sonda["_probe"]["of_case"] == "bradycardia_hyperk_63m"
    assert "el banco histórico no se modificó" in sonda["_probe"]["note"]
    with pytest.raises(CoreInvariantError):
        ks.probe_variant(case, "potassium_mmol_l", "INVENTADA")


# == D · La quinta clase, que no es la cuarta =====================================================================

def test_d1_no_determinable_no_es_lo_mismo_que_no_declarado():
    """La cuarta clase es una tarea; la quinta es un límite. Confundirlas invitaría a «arreglarla» declarando."""
    case = arrival.bank_case("bradycardia", "bradycardia_hyperk_63m")
    for name, row in ks.NOT_DETERMINABLE.items():
        resuelto = ks.resolve(case, name)
        assert resuelto["class"] == ks.NOT_DEFENSIBLY_DETERMINABLE, name
        assert resuelto["value"] is None
        assert resuelto["usable_by_the_core"] is False
        assert row["debt"].startswith("TD-"), f"{name} no cita su deuda"
        assert row["why"].strip(), name


def test_d2_una_variable_no_determinable_no_se_puede_declarar_con_una_sonda():
    """No hay camino de la quinta clase a la primera: su ruta no existe, así que la sonda se niega."""
    case = arrival.bank_case("bradycardia", "bradycardia_hyperk_63m")
    with pytest.raises(CoreInvariantError):
        ks.probe_variant(case, "arrival_oxygen_debt", ks.PROBE_WITHHELD)


# == E · Lo que la capa no hace ===================================================================================

def test_e1_nada_se_inventa_cuando_el_caso_calla():
    """La frase del mandato: «Si el caso no lo declara, no inventes un valor normal ni un valor patológico.»"""
    case = arrival.bank_case("bradycardia", "bradycardia_hyperk_63m")
    sonda = ks.probe_variant(case, "potassium_mmol_l", ks.PROBE_WITHHELD)
    resuelto = ks.resolve(sonda, "potassium_mmol_l")
    assert resuelto["value"] is None, "ni 4,2 ni ningún otro valor por omisión"
    assert brady.NEUTRAL_K_MMOL_L == pytest.approx(4.2), "el valor neutro existe y NO es el que se usa aquí"


def test_e2_la_capa_no_alcanza_la_aplicacion_ni_decide_la_pantalla():
    import pathlib

    source = pathlib.Path("phase5_families/knowledge_state.py").read_text(encoding="utf-8")
    for line in source.splitlines():
        stripped = line.strip()
        if stripped.startswith(("import ", "from ")) and "clinical_core" not in stripped:
            assert "streamlit" not in stripped and "app" != stripped.split()[-1], stripped
    assert len(ks.what_this_layer_does_not_do()) >= 5
