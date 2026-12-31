"""El arnés de la lectura de recuperación de consciencia: ejecuta sus mecanismos, uno por uno.

*[2026-12-31, `TD-869`]* `test_consciousness_recovery_analysis.py` tenía **ocho funciones, cero pruebas y cero módulos
que lo importaran**, así que su defecto de contrato -- un adaptador entregado donde va el nombre del punto, la misma
confusión de `TD-865` -- no tenía cómo manifestarse. Este archivo es su **consumidor real**: ejecuta cada uno de sus
mecanismos sobre pacientes completos, fija el contrato con un control negativo que **debe** disparar, y deja por
escrito de dónde salió la tabla publicada.

ANTES DE REPARAR SE COMPROBÓ SI DUPLICABA una medición que ya existe, que es lo que el mandato pide primero. No
duplica, y se midió en vez de suponerse: ningún otro módulo del árbol calcula el minuto en que la entrega relativa
cruza el umbral de fallo de las seis familias, ni contrasta el antídoto certificado contra el deterioro observable.
Lo más cercano es `test_consciousness_ceiling.py`, que mide **otra** cosa -- que el techo del nivel es una escalera
declarada y que con el mecanismo declarado el opioide sí progresa, sobre **una** familia y con una sonda respiratoria
sintética --, y `test_consciousness_causes.py`, que mide la partición del piso de llegada de la Enmienda 7 **sin**
correr las seis familias. De modo que el camino del mandato es conservar la medición, no retirarla.

SÓLO LECTURA. Este archivo no escribe fisiología, no toca `clinical_core/`, no elige ninguna magnitud, no mueve ningún
corte, no persiste nada y no amplía ninguna autoridad.
"""
from __future__ import annotations

import inspect

import pytest

import runtime_shadow_families as rsf
import test_consciousness_recovery_analysis as cr

#: Los mecanismos del módulo, declarados aquí para que una prueba compruebe que **todos** se ejecutan.
MECHANISMS = ("_profile", "_adapter_and_point", "the_witness_adapter_changes", "delivery_course",
              "where_the_impairment_comes_from", "the_antidote_changes_nothing",
              "the_published_reading_was_the_upper_edge", "the_finding")

#: La lectura del punto **comprometido**, medida el 2026-12-31 sobre el árbol de hoy: familia -> (entrega relativa al
#: minuto 60, carga sistémica al 60, minuto en que cruza el umbral de fallo). No es la tabla publicada, y la diferencia
#: es el hallazgo de esta reparación, no un ajuste.
AT_THE_COMMITTED_POINT = {
    "gi_bleed": (0.8219, 0.0, 85),
    "acs": (0.9, 0.0, 150),
    "pulmonary_edema": (0.9836, 0.0, None),
    "pulmonary_embolism": (0.8465, 0.0, 101),
    "opioid": (1.0, 0.0, None),
    "asthma": (1.0, 0.0, None),
}


@pytest.fixture(scope="module")
def published():
    return cr.the_published_reading_was_the_upper_edge()


@pytest.fixture(scope="module")
def courses():
    return {family: cr.delivery_course(family) for family in cr.FAMILIES}


# == A · el contrato de argumentos, con su control negativo =======================================================

def test_a1_el_segundo_argumento_es_un_NOMBRE_DE_PUNTO_y_no_un_adaptador():
    """Lo que el defecto confundía: `witness(nombre)` devuelve **otro adaptador** y `anchors`, `writers` y `profile`
    piden el **nombre del punto**. Las dos cosas se parecen en la línea y no son lo mismo."""
    for family in cr.FAMILIES:
        adapter, point = cr._adapter_and_point(rsf.REGISTERED_ADAPTERS[family])
        assert isinstance(point, str), (family, point)
        assert point in rsf.POINT_NAMES and point == rsf.COMMITTED, (family, point)
        assert adapter is rsf.REGISTERED_ADAPTERS[family], family
        assert hasattr(adapter, "anchors") and hasattr(adapter, "writers") and hasattr(adapter, "profile")
    take = getattr(rsf.REGISTERED_ADAPTERS["gi_bleed"], "witness")
    assert not isinstance(take("CENTER_REFERENCE"), str), "un testigo devuelve un adaptador, no un punto"


def test_a2_el_control_negativo_que_DEBE_disparar_el_nucleo_rechaza_un_adaptador_donde_va_un_punto():
    """El control que hace de esta compuerta una compuerta: con la forma **anterior** de la llamada el núcleo rechaza.

    Antes de la guarda de `TD-862` un nombre de punto no declarado resolvía **en silencio** al extremo superior de la
    región; hoy falla. Si este `raises` dejara de disparar, el defecto habría vuelto a quedar silencioso.
    """
    adapter = rsf.REGISTERED_ADAPTERS["gi_bleed"]
    not_a_point = adapter.witness("CENTER_REFERENCE")
    with pytest.raises(ValueError, match="no es un punto de perfil declarado"):
        adapter.profile(not_a_point)
    with pytest.raises(ValueError, match="no es un punto de perfil declarado"):
        adapter.profile(None)
    # Y la forma reparada no levanta nada.
    repaired, point = cr._adapter_and_point(adapter)
    assert repaired.profile(point) is not None


def test_a3_el_caso_de_cada_familia_se_NOMBRA_y_el_orden_del_censo_ya_no_lo_decide():
    """La segunda mitad del defecto: `list(adapter.cases)[0]` decidía el paciente, y el censo de ACS creció de uno a
    seis. Hoy esa expresión devuelve otro paciente que el publicado, y por eso los seis se nombran."""
    assert set(cr.PUBLISHED_CASES) == set(cr.FAMILIES) == set(cr.PUBLISHED_READING)
    drifted = {}
    for family, case_id in cr.PUBLISHED_CASES.items():
        adapter = rsf.REGISTERED_ADAPTERS[family]
        assert case_id in adapter.cases, (family, case_id)
        if list(adapter.cases)[0] != case_id:
            drifted[family] = (list(adapter.cases)[0], case_id)
    assert drifted == {"acs": ("acs_54m_inferior", "acs_70f_left_main")}, drifted


def test_a4_declarar_el_testigo_se_midio_antes_de_elegir():
    """Como en `TD-865`: la diferencia se mide y después se decide. Dos familias ofrecen testigos, y en una sola el
    testigo cambia la lectura; esta capa usa el adaptador **registrado**, que es el que su procedencia declara."""
    measured = cr.the_witness_adapter_changes()
    assert measured["families_that_offer_witnesses"] == 2
    assert measured["families_where_the_witness_changes_the_reading"] == 1
    assert measured["per_family"]["gi_bleed"]["differs"] is False
    assert measured["per_family"]["opioid"]["differs"] is True
    assert measured["per_family"]["gi_bleed"]["with_the_development_witness"] == measured["per_family"][
        "gi_bleed"]["registered"]


def test_a5_el_perfil_declara_la_enmienda_2_y_no_cambia_nada_mas():
    """El sexto mecanismo, ejecutado: el perfil del adaptador **en ese punto**, con la Enmienda 2 declarada para esta
    lectura de desarrollo y ningún otro campo tocado. Declararla aquí no la enciende en ninguna sesión."""
    import dataclasses

    from clinical_core import systemic_consciousness as sc

    for family in cr.FAMILIES:
        adapter, point = cr._adapter_and_point(rsf.REGISTERED_ADAPTERS[family])
        plain, declared = adapter.profile(point), cr._profile(adapter, point)
        assert plain.amendment_2 is None, f"{family}: el perfil comprometido la tiene APAGADA"
        assert declared.amendment_2 == sc.development_profile(), family
        changed = {field.name for field in dataclasses.fields(declared)
                   if getattr(declared, field.name) != getattr(plain, field.name)}
        assert changed == {"amendment_2"}, (family, changed)


# == B · los tres mecanismos de lectura, ejecutados sobre pacientes completos ======================================

def test_b1_la_cadena_de_entrega_corre_en_las_SEIS_familias(courses):
    """El mecanismo que antes no se podía ejecutar en cinco de las seis: ahora corre en las seis y devuelve cifras."""
    assert set(courses) == set(cr.FAMILIES) and len(courses) == 6
    for family, row in courses.items():
        assert row["has_an_adapter"] is True, family
        assert row["case_id"] == cr.PUBLISHED_CASES[family], family
        assert row["delivery_normal"] == 0.75 and row["delivery_severe"] == 0.5, family
        got = (row["relative_delivery_at_60"], row["systemic_burden_at_60"],
               row["minute_it_crosses_delivery_normal"])
        assert got == AT_THE_COMMITTED_POINT[family], (family, got)
        assert row["inside_the_60_minute_encounter"] is False, family


def test_b2_una_familia_sin_adaptador_se_declara_en_vez_de_reventar():
    assert cr.delivery_course("no_such_family") == {"family": "no_such_family", "has_an_adapter": False}


def test_b3_el_deterioro_observable_es_el_piso_de_llegada_y_no_se_mueve():
    """El hallazgo que abrió la Enmienda 7, recalculado aquí en las seis familias con el contrato reparado."""
    from clinical_core import systemic_consciousness as sc

    for family in cr.FAMILIES:
        row = cr.where_the_impairment_comes_from(family)
        assert row["case_id"] == cr.PUBLISHED_CASES[family], family
        assert row["N_is_always_zero"] is True, family
        assert row["contributions_that_move"] == (), family
        assert row["impairment_equals_the_arrival_floor_throughout"] is True, family
        assert row["impairment_values"] == (round(sc.ARRIVAL_FLOOR[row["arrival_consciousness_level"]], 4),), family
        assert len(row["categories"]) == 1, family


def test_b4_el_antidoto_certificado_no_mueve_el_deterioro():
    """El control decisivo del expediente: la naloxona del **propio núcleo**, y la consciencia no se mueve ni una
    milésima en 61 minutos. Es la medición que ningún otro arnés del árbol hace."""
    row = cr.the_antidote_changes_nothing()
    assert row["reversal_type"] == "NaloxoneReversal"
    assert row["case_id"] == cr.PUBLISHED_CASES["opioid"] == "opioid_35m"
    assert row["without_naloxone"] == row["with_naloxone"]
    assert row["the_antidote_moves_the_consciousness"] is False
    assert row["with_naloxone"]["distinct_values"] == (0.5,)
    assert row["with_naloxone"]["at_0"] == row["with_naloxone"]["at_30"] == row["with_naloxone"]["at_60"] == 0.5


# == C · de dónde salió la tabla publicada ==========================================================================

def test_c1_la_tabla_publicada_es_la_del_EXTREMO_SUPERIOR_de_cada_region(published):
    """Los dos defectos compuestos, medidos: un adaptador donde va un punto, más un resolvedor que ante un nombre no
    declarado devolvía el extremo superior **sin validar**. La tabla publicada se reproduce en `upper` y en ningún
    otro punto declarado."""
    assert published["verdict"] == cr.THE_PUBLISHED_READING_WAS_THE_UPPER_EDGE
    assert published["the_point_that_reproduces_the_most_rows"] == "upper"
    counts = published["families_each_point_reproduces"]
    assert counts["upper"] == 4 and counts["upper"] > counts["midpoint"] and counts["upper"] > counts["lower"]
    for family in ("gi_bleed", "pulmonary_edema"):
        assert published["per_family"][family]["the_point_it_reproduces"] == ("upper",), family
    # Las dos filas que NO se reproducen son las dos familias con cambios posteriores del árbol, y se dicen.
    unreproduced = tuple(sorted(family for family, row in published["per_family"].items()
                                if not row["the_point_it_reproduces"]))
    assert unreproduced == ("acs", "pulmonary_embolism"), unreproduced


def test_c2_en_el_punto_comprometido_dos_frases_publicadas_se_INVIERTEN(published):
    """Y se dicen, en vez de dejarlas pasar: en el punto comprometido ninguna de las seis cruza dentro del encuentro de
    60 minutos, y la hemorragia digestiva no es la más lenta de las seis sino la **primera** de las tres que cruzan."""
    assert published["any_family_crosses_inside_the_60_minute_encounter"] is False
    assert published["gi_is_the_slowest_of_the_six"] is False
    assert published["the_earliest_crossing_at_the_committed_point"] == "gi_bleed"
    assert len(published["the_two_published_sentences_that_invert"]) == 2
    assert published["at_the_committed_point"] == AT_THE_COMMITTED_POINT


def test_c3_nada_publicado_se_reescribe_y_los_valores_anteriores_se_conservan(published):
    """La regla del mandato: conservar el valor anterior y su explicación histórica, sin reescribir lo publicado."""
    assert cr.PUBLISHED_READING["gi_bleed"] == ("gi_bleed_57m", 0.9560, 0.0, 331)
    assert cr.PUBLISHED_READING["pulmonary_embolism"] == ("pulmonary_embolism_61m", 0.7437, 0.0043, 59)
    for family, row in published["per_family"].items():
        assert row["published"] == cr.PUBLISHED_READING[family][1:], family
    assert "no reescribe el expediente publicado" in published["what_this_does_NOT_say"]


# == D · el módulo ya no es código que nadie ejecuta ===============================================================

def test_d1_este_arnes_ejecuta_TODOS_los_mecanismos_del_modulo():
    """La condición que el mandato pone: pruebas que ejecuten sus mecanismos, no una que lo importe y lo deje quieto."""
    declared = tuple(name for name, value in vars(cr).items()
                     if inspect.isfunction(value) and value.__module__ == cr.__name__)
    assert sorted(declared) == sorted(MECHANISMS), declared
    source = __import__("pathlib").Path(__file__).read_text(encoding="utf-8")
    for name in MECHANISMS:
        assert f"cr.{name}(" in source, f"{name} no se ejecuta en este arnés"


def test_d2_el_modulo_sigue_siendo_de_solo_lectura():
    """Y la reparación no lo convirtió en otra cosa: ni escribe, ni persiste, ni toca `clinical_core/`."""
    source = __import__("pathlib").Path(cr.__file__).read_text(encoding="utf-8")
    for forbidden in ("open(", "write_text", "json.dump", "Path(", "requests", "subprocess"):
        assert forbidden not in source, forbidden
    assert cr.PROVENANCE["writes"] == "NOTHING_READ_ONLY"
    assert cr.PROVENANCE["cuts"] == "CATEGORY_CUTS_AND_ARRIVAL_FLOOR_READ_NEVER_MOVED"


def test_d3_el_hallazgo_en_texto_sigue_devolviendose_y_no_se_escribe():
    finding = cr.the_finding()
    assert set(finding) == {"the_channel_is_not_dead", "the_gi_measurement_did_not_generalise",
                            "the_real_defect_is_reversibility", "what_this_does_NOT_say",
                            "what_it_changes_about_the_matrix"}
    for key, text in finding.items():
        assert text.strip(), key
    assert "no elige" in finding["what_this_does_NOT_say"]
