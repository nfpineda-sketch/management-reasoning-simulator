"""La declaración estructurada de oportunidades educativas. Punto 6 del mandato del 2026-12-29 (`TD-602`)."""

from __future__ import annotations

import pytest

import curricular_chain.opportunity as o


def _valid(**changes):
    fields = dict(competency="R2-01", situation="llegada con hipotensión compensada",
                  management_alternatives=("transfundir ahora", "cristaloide y reevaluar",
                                           "no intervenir y reevaluar a los 10 minutos"),
                  observable_evidence=("la orden emitida", "el razonamiento expresado"),
                  physiological_capabilities=("presión que responde al volumen", "relleno capilar"),
                  observation_limitations=("no hay casilla donde el residente diga qué vio",))
    fields.update(changes)
    return o.declare(**fields)


def test_a1_los_seis_campos_del_mandato_estan_en_su_orden():
    assert o.FIELDS == ("competency", "situation", "management_alternatives", "observable_evidence",
                        "physiological_capabilities", "observation_limitations")
    assert len(o.FIELDS) == 6
    data = _valid().to_dict()
    for field in o.FIELDS:
        assert field in data and data[field], field


@pytest.mark.parametrize("field", o.FIELDS)
def test_a2_ningun_campo_admite_un_relleno_vacio(field):
    empty = "" if field in ("competency", "situation") else ()
    with pytest.raises(o.OpportunityError):
        _valid(**{field: empty})


def test_a3_falta_de_un_campo_es_un_error_y_no_una_declaracion_incompleta_que_ya_sirva():
    fields = _valid().to_dict()
    for field in o.FIELDS:
        partial = {k: v for k, v in fields.items() if k in o.FIELDS and k != field}
        with pytest.raises(o.OpportunityError, match="faltan campos obligatorios"):
            o.declare(**partial)


def test_b1_la_guarda_contra_el_guion_muerde_en_los_dos_sentidos():
    """«La declaración curricular tampoco debe convertirse en un guion que fuerce una única trayectoria o una
    única respuesta correcta.»"""
    with pytest.raises(o.OpportunityError, match="una única trayectoria"):
        _valid(management_alternatives=("transfundir ahora",))
    with pytest.raises(o.OpportunityError, match="una única respuesta correcta"):
        _valid(observable_evidence=("la orden emitida",))
    assert "ninguna de las alternativas declaradas es la respuesta correcta" in o.NOT_A_SCRIPT


def test_c1_el_estado_es_dinamico_y_se_calcula_del_curso_no_se_escribe():
    """«La oportunidad puede ser dinámica y aparecer, mantenerse o desaparecer.»"""
    d = _valid()
    assert d.state(situation_present=False) == o.ABSENT
    assert d.state(situation_present=True) == o.AVAILABLE
    assert d.state(situation_present=True, steps_open=3) == o.SUSTAINED
    assert d.state(situation_present=True, closed_by="control de la fuente") == o.CLOSED
    assert set(o.STATES) == {o.ABSENT, o.AVAILABLE, o.SUSTAINED, o.CLOSED}
    assert "state" not in o.FIELDS, "el estado no es un campo de la declaración: se calcula"


def test_c2_ningun_estado_es_un_juicio_ni_un_puntaje():
    assert "es un juicio" in o.NOT_A_SCORE and "puntaje" in o.NOT_A_SCORE
    for state in o.STATES:
        assert not any(word in state.lower() for word in ("fail", "pass", "score", "good", "poor")), state


def test_d1_una_oportunidad_no_necesita_un_deterioro_fisiologico():
    """«Prevenir una complicación, mantener estabilidad, decidir no intervenir y planificar una reevaluación son
    oportunidades legítimas.»"""
    assert o.WITHOUT_DETERIORATION == ("preventing_a_complication", "maintaining_stability",
                                       "deciding_not_to_intervene", "planning_a_reassessment")
    d = _valid()
    assert d.requires_deterioration is False, "por omisión no exige deterioro"
    assert d.to_dict()["requires_deterioration"] is False


def test_e1_no_se_declaro_ninguna_oportunidad_para_ningun_caso_del_banco():
    bank = o.declared_for_the_bank()
    assert bank["count"] == 0
    assert "decisión docente" in bank["why"]
    nots = o.what_this_does_not_do()
    assert any("no juzga" in text for text in nots)
    assert any("no elige una respuesta correcta" in text for text in nots)


def test_e2_la_declaracion_vive_en_el_paquete_y_no_mueve_el_censo():
    """Está en `curricular_chain/`, que es un paquete, no un módulo raíz de la aplicación."""
    import test_physiology_provenance as prov
    # *[2026-12-29]* 369 -> 370: lo movió `runtime_respiratory_view.py`, el módulo raíz que publica la
    # PaCO2 y el pH (`TD-605`). Lo que esta guarda protege —que el censo no crezca sin que alguien lo note y
    # diga por qué— sigue protegido: aquí está el motivo, y el módulo no importa `clinical_core`.
    assert prov.reader_census()["application_root_modules"] == 370
    assert o.__name__ == "curricular_chain.opportunity"
