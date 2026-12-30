"""Los tres escritores de TD-596, cada uno en su clase. Punto 3 del mandato del 2026-12-29."""

from __future__ import annotations

import pytest

import test_silent_writers_diagnosis_analysis as d


def test_a1_el_diagnostico_no_tiene_defectos_propios():
    assert d.diagnosis_problems() == []
    assert len(d.diagnosis()) == 3
    assert len(d.CLASSES) == 4


def test_b1_la_diferencia_se_mide_con_y_sin_el_escritor_no_de_inicio_a_fin():
    """Comparar el minuto 0 con el 20 le atribuiría al escritor la deriva del propio núcleo.

    Esta prueba fija el criterio, no un número: lo que se compara son dos corridas del mismo paciente.
    """
    source = __import__("pathlib").Path("test_silent_writers_diagnosis_analysis.py").read_text()
    assert "integration.run(anchors, [], MINUTES, profile)" in source, "la corrida sin ningún escritor"
    assert "diferencia **atribuible**" in source


def test_b2_dos_de_los_tres_no_son_un_defecto():
    """**El resultado del punto 3.** Una condición que no se cumple no es un mecanismo roto."""
    how = d.how_many_are_defects()
    assert how["defects"] == ("asthma:p3-asthma-obstruction",)
    assert how["not_defects"] == ("acs:acs-congestion", "pulmonary_embolism:pe-lung-water")
    assert how[d.WRITES_NOTHING] == (), "ninguno contribuye siempre y aun así no escribe nada"


def test_b3_la_congestion_isquemica_si_aporta_junto_a_su_companero():
    """Aislada, `state.P` nunca baja y por eso no contribuye; con `acs-pump`, que es quien lo baja, sí.

    Es la distinción que el mandato pide: «No confundas la ausencia de un cambio visible inmediato con la ausencia
    de efecto fisiológico.»
    """
    import runtime_shadow_families as fam
    from clinical_core import integration
    adapter = fam.REGISTERED_ADAPTERS["acs"]
    # *[2026-12-30, `TD-862`]* Antes pedía el perfil, el arribo y los escritores por `"CENTER_REFERENCE"`, que NO es un
    # punto de perfil declarado sino el nombre de un testigo de región: `_point_index` devolvía en silencio el extremo
    # SUPERIOR del tramo. ANTES y DESPUÉS de moverlo al punto comprometido, medido:
    #
    #     `both - only_pump`   **0,061781 → 0,015445**  (cuatro veces menos: lo publicado era el extremo de la región)
    #
    # Lo que esta prueba protege NO cambia y por eso el pin se mueve sin debilitarla: `both > only_pump` sigue siendo
    # True en los dos puntos, que es la afirmación —la congestión aporta agua pulmonar cuando la bomba ya cayó por
    # debajo del arribo—. Lo que cambia es sólo la magnitud, y cambia porque la anterior se midió donde nadie eligió.
    profile = adapter.profile(fam.COMMITTED)
    anchors = adapter.anchors("acs_70f_left_main", fam.COMMITTED)
    writers = list(adapter.writers("acs_70f_left_main", fam.COMMITTED))
    pump = [w for w in writers if str(getattr(w, "id", w)) == "acs-pump"]
    only_pump = integration.run(anchors, pump, 20, profile).states[-1].to_dict()["L"]
    both = integration.run(anchors, writers, 20, profile).states[-1].to_dict()["L"]
    assert both > only_pump, "la congestión aporta agua pulmonar cuando la bomba ya cayó por debajo del arribo"
    assert both - only_pump == pytest.approx(0.015445, abs=1e-5)
    assert d.diagnosis()["acs:acs-congestion"]["activation"]["holds_in_the_real_course"] is True


def test_b4_el_agua_pulmonar_de_la_embolia_vale_cero_porque_el_caso_no_la_declara():
    """Y el cero es clínicamente correcto: no toda embolia tiene edema pulmonar independiente."""
    import runtime_shadow_families as fam
    adapter = fam.REGISTERED_ADAPTERS["pulmonary_embolism"]
    for case in adapter.cases:
        writer = [w for w in adapter.writers(case, fam.COMMITTED)   # `TD-862`: era `"CENTER_REFERENCE"`
                  if str(getattr(w, "id", w)) == "pe-lung-water"]
        assert writer, case
        assert float(getattr(writer[0], "congestion_per_min", -1)) == 0.0, case
    gate = d.diagnosis()["pulmonary_embolism:pe-lung-water"]["activation"]
    assert gate["holds_in_the_real_course"] is False, "no se cumple en ningún caso de la familia, y está bien"


def test_c1_el_unico_defecto_es_el_asma_y_lo_que_falta_es_la_LECTURA():
    """El escritor del asma escribe física real y ningún observable la lee: el hueco está en la lectura."""
    row = d.diagnosis()["asthma:p3-asthma-obstruction"]
    assert row["class"] == d.DISCONNECTED
    assert "aux.mechanics_efficiency" in row["what_it_writes"]
    assert row["observables"] == ()
    assert row["activation"]["holds_in_isolation"] is True, "contribuye siempre: no es una condición ausente"
    needs = {entry["writer"]: entry for entry in d.what_each_one_needs()}
    assert "no lee el trabajo respiratorio" in needs["asthma:p3-asthma-obstruction"]["needs"]
    assert "falta la lectura" in needs["asthma:p3-asthma-obstruction"]["not_a_parameter"]


def test_d1_ninguna_necesidad_propone_un_parametro():
    for entry in d.what_each_one_needs():
        assert entry["needs"], entry["writer"]
        assert "not_a_parameter" in entry, entry["writer"]
