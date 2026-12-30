"""Lo que la matriz fisiológica dice de las competencias, y lo que no.

Punto 7 del mandato del 2026-12-29. Ninguna prueba aquí aprueba un marco, declara una oportunidad ni genera un caso.
"""

from __future__ import annotations

import pytest

import test_curricular_physiology_matrix_analysis as m


def test_a1_el_puente_no_tiene_defectos_propios_y_declara_su_razon():
    assert m.matrix_problems() == []
    assert len(m.NEEDS) == 11, "las once competencias del marco de Urgencia"
    for code, row in m.NEEDS.items():
        assert row["observables"], code
        assert row["why"].strip(), f"{code}: el puente de una competencia a un observable se DECLARA"


def test_b1_agregado_por_el_simulador_entero_las_once_salen_ejercitables():
    """Y por eso la cifra agregada no sirve para generar un caso: contesta otra pregunta.

    «¿Existe en el simulador alguna fisiología que mueva esto?» tiene respuesta afirmativa para los nueve
    observables, y eso no dice nada sobre el paciente que un residente va a atender.
    """
    coverage = m.coverage()
    assert coverage["declared"] == 11
    assert coverage["exercisable_today"] == 11
    assert coverage["roadmap_entries"] == 0, "agregado, no falta ningún observable, y eso engaña"


def test_b2_por_familia_la_cobertura_real_es_muy_distinta():
    """**El resultado del punto 7.** Un residente no atiende «el simulador»: atiende un paciente de una familia."""
    per_family = m.coverage_by_family()["per_family"]
    assert per_family == {"acs": 3, "asthma": 0, "gi_bleed": 7, "opioid": 0, "pulmonary_edema": 1,
                          "pulmonary_embolism": 4}
    assert m.coverage_by_family()["all_eleven"] == (), "ninguna familia permite ejercitar las once"
    assert m.coverage_by_family()["none_at_all"] == ("asthma", "opioid"), \
        "dos familias no permiten ejercitar NINGUNA competencia, y el motivo está medido en TD-596"


def test_b3_las_seis_entradas_del_roadmap_fisiologico_nombran_la_necesidad():
    """«Identifica esa necesidad como entrada del roadmap fisiológico»: seis, una por familia, sin parámetros."""
    entries = m.roadmap_entries_by_family()
    assert len(entries) == 6
    by_family = {entry["family"]: entry for entry in entries}
    assert set(by_family) == {"acs", "asthma", "gi_bleed", "opioid", "pulmonary_edema", "pulmonary_embolism"}
    for entry in entries:
        assert entry["kind"] == m.ROADMAP
        assert entry["observables_no_writer_moves"], entry["family"]
        assert entry["competencies_blocked"], entry["family"]
        assert "decisión clínica" in entry["not_a_parameter"], "nombra la necesidad, no elige cómo se mueve"


def test_b4_el_observable_mas_esperado_es_la_consciencia():
    """**Cinco** de las seis familias no mueven `consciousness_level`, que es lo que más competencias esperan.

    Encaja con lo que el registro ya declara abierto: `CONSCIOUSNESS_UNDER_TONE_UNRESOLVED`.

    *[2026-12-30, `TD-848`]* Eran cuatro, y la quinta es el **edema**. No cambió la fisiología: cambió de dónde se
    lee. La medición de la que cuelga esta lista corría en `CENTER_REFERENCE`, que **no es un punto declarado**, y que
    en los cinco adaptadores que no validan el nombre cae en silencio al extremo **`upper`** de una región de
    desarrollo que nadie ha elegido; ahí el escritor del edema progresa al doble (0,01 frente a 0,005) y alcanzaba un
    escalón de consciencia en treinta minutos. Leída en el punto **comprometido**, la familia espera como las otras
    cuatro. Lo que esta prueba protege —que la consciencia es el observable que más competencias esperan, y que eso
    es lo que el registro ya declara abierto— **sigue protegido, y más fuerte**: la lista crece en vez de encogerse.
    """
    entries = m.roadmap_entries_by_family()
    waiting = [entry["family"] for entry in entries
               if "consciousness_level" in entry["observables_no_writer_moves"]]
    assert sorted(waiting) == ["acs", "asthma", "gi_bleed", "opioid", "pulmonary_edema"]
    # Lo que la lista de arriba ilustra, afirmado sobre los datos y no sobre un literal: ningún otro observable es
    # esperado por más familias. Una lista fijada a mano no dice esto, y es lo que la prueba existe para decir.
    pending = {}
    for entry in entries:
        for observable in entry["observables_no_writer_moves"]:
            pending[observable] = pending.get(observable, 0) + 1
    assert pending["consciousness_level"] == max(pending.values()) == len(waiting)


def test_c1_la_familia_con_mas_cobertura_es_la_unica_con_autoridad_de_desarrollo():
    """No es casualidad y conviene decirlo: la hemorragia digestiva es la más trabajada y la única con autoridad."""
    per_family = m.coverage_by_family()["per_family"]
    assert max(per_family, key=lambda family: per_family[family]) == "gi_bleed"
    import runtime_pressure_grant as grant
    assert set(dict(grant.LIVE_GRANT).get("cases", ())) == {"gi_bleed_57m", "gi_bleed_72f"}


def test_d1_el_puente_no_aprueba_nada_ni_juzga_a_nadie():
    nots = m.what_this_bridge_does_not_do()
    assert len(nots) == 5
    assert any("no genera ningún caso" in text for text in nots)
    assert any("no juzga a ningún residente" in text for text in nots)
    assert any("no se mueva BIEN" in text or "no dice que se mueva BIEN" in text for text in nots)
