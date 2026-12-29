"""Lo que los pacientes con mecanismos simultáneos demuestran, y lo que no.

Punto 5 del mandato del 2026-12-29. Ninguna de estas pruebas valida fisiología: miden si el núcleo **representa**
una interacción, que es la pregunta que el punto hace.
"""

from __future__ import annotations

import pytest

import test_concurrent_mechanisms_analysis as cm


def test_a1_la_capa_no_tiene_defectos_propios():
    assert cm.concurrent_problems() == []
    assert len(cm.CONCURRENT) == 4
    for name, row in cm.CONCURRENT.items():
        assert len(row["mechanisms"]) >= 2, name


def test_a2_no_hay_segundo_motor_ni_resultado_escrito_por_diagnostico():
    """**La prohibición del punto 5.** Los escritores son prestados y el integrador es el del núcleo."""
    borrowed = cm.nothing_is_hardcoded_by_diagnosis()
    assert borrowed["results_written_here_by_diagnosis"] == 0
    assert borrowed["count"] == 9, "nueve préstamos: 2 + 3 + 2 + 2"
    assert all(row["from"] == "certified adapter" for row in borrowed["writers_are_borrowed"])
    assert borrowed["single_mechanism_is_identical_through_both_paths"] is True


def test_b1_el_nucleo_SI_representa_la_interaccion_en_dos_de_los_cuatro():
    """Hemorragia con isquemia de demanda, y embolia que además sangra: los efectos **se componen**.

    Componerse significa que el paciente con los dos mecanismos está peor que con el peor de los dos por separado.
    No es una suma declarada: sale del integrador.
    """
    composed = cm.mechanisms_compose()
    bleeding = composed["bleeding_with_demand_ischaemia"]
    assert bleeding["sbp"]["composes"] is True
    assert bleeding["delivery_rel"]["composes"] is True
    assert bleeding["lactate"]["composes"] is True
    assert bleeding["crt_s"]["composes"] is True
    embolism = composed["embolism_that_also_bleeds"]
    assert embolism["sbp"]["composes"] is True
    assert embolism["delivery_rel"]["composes"] is True


def test_b2_y_en_los_otros_dos_no_compone_nada_con_la_razon_medida():
    """**Hallazgo material.** En dos pacientes ningún observable se compone, y la razón no es que el núcleo no sepa.

    Es que uno de los dos mecanismos **no llega a ningún observable**: el del asma escribe `mechanics_efficiency`
    (1,0 → 0,905) y el del edema escribe el agua pulmonar, y ni uno ni otro mueve una cifra que el paciente
    muestre a los 30 minutos. Componer algo que no se ve es imposible por construcción.
    """
    composed = cm.mechanisms_compose()
    for name in ("opioid_on_a_congested_lung", "asthma_with_ischaemia"):
        assert not any(row["composes"] for row in composed[name].values()), name
        assert all(row["one_dominates"] for row in composed[name].values()), name
    silent = cm.writers_that_are_silent_in_the_observables()
    assert silent["asthma:p3-asthma-obstruction"]["writes_into_the_core_state"] is True
    assert silent["asthma:p3-asthma-obstruction"]["observables_it_moves"] == (), \
        "escribe en el estado y no mueve ningún observable"
    assert silent["asthma:p3-asthma-obstruction"]["silent_in_the_observables"] is True


def test_b3_los_nueve_escritores_certificados_caen_en_TRES_clases_medidas():
    """**El hallazgo que el punto 3 obliga a declarar:** «mecanismos apagados que se contabilicen como funcionales».

    Medido sobre la **propia familia** de cada escritor, los nueve escritores de los seis adaptadores certificados
    no son dos clases sino tres:

    - **seis** escriben en el estado y mueven observables (entre 1 y 11 cada uno);
    - **uno** escribe en el estado y no mueve ningún observable: el del asma, que baja la eficiencia mecánica de
      1,0 a 0,905 sin que el paciente muestre nada;
    - **dos no escriben nada en absoluto**: `acs-congestion` y `pe-lung-water`.

    Los tres últimos cuentan hoy como «mecanismo activo» en el nivel 4 de la matriz de integración. Que lo hagan
    es lo que esta prueba deja medido, no una interpretación.
    """
    rows = {key: row for key, row in cm.writers_that_are_silent_in_the_observables().items() if "error" not in row}
    assert len(rows) == 9, sorted(rows)
    speaking = sorted(key for key, row in rows.items() if row["observables_it_moves"])
    mute = sorted(key for key, row in rows.items() if row["silent_in_the_observables"])
    dead = sorted(key for key, row in rows.items()
                  if not row["writes_into_the_core_state"] and not row["observables_it_moves"])
    assert len(speaking) == 6, speaking
    assert mute == ["asthma:p3-asthma-obstruction"], mute
    assert dead == ["acs:acs-congestion", "pulmonary_embolism:pe-lung-water"], dead
    assert len(speaking) + len(mute) + len(dead) == 9, "las tres clases cubren los nueve, sin solaparse"
    # El más expresivo y el más escaso, con su cifra, para que un cambio de fisiología lo mueva y se note.
    assert len(rows["gi_bleed:gi_haemorrhage"]["observables_it_moves"]) == 11
    assert len(rows["opioid:p2u1-opioid"]["observables_it_moves"]) == 1, \
        "una sobredosis de opioide mueve UN observable: la frecuencia respiratoria"


def test_c1_un_tratamiento_con_efectos_contrapuestos_se_puede_representar():
    """«Incluyendo respuestas parciales y **efectos contrapuestos**»: sangrar con el pulmón congestionado."""
    opposed = cm.a_treatment_with_opposed_effects()
    assert opposed["pressure_is_untouched_by_congestion"] is True, \
        "la congestión no toca la presión: son canales distintos, y eso es correcto"
    assert set(opposed["with_congestion"]) == {"spo2", "respiratory_rate", "delivery_rel", "sbp"}


def test_c2_el_arribo_es_prestado_y_esta_capa_no_inventa_estados_de_llegada():
    """El punto 2 del mandato anterior: «No modifiques silenciosamente los casos históricos»."""
    import clinical_cases as cc
    for row in cm.CONCURRENT.values():
        family, case_id = row["borrows_arrival_from"]
        assert family in cc.FAMILIES, family
        assert case_id in cm._adapters()[family].cases, case_id


def test_d1_estos_pacientes_no_son_del_banco_ni_tienen_autoridad():
    import clinical_cases as cc
    declared = {case for family in cc.FAMILIES.values() for case in family}
    for name in cm.CONCURRENT:
        assert name not in declared, f"{name} no puede estar en el banco"
    nots = cm.what_these_patients_are_not()
    assert len(nots) == 5
    assert any("no están validados clínicamente" in text for text in nots)
    assert any("no hay segundo motor" in text for text in nots)


def test_d2_el_catalogo_crece_por_mecanismos_y_no_por_diagnosticos():
    """Lo que hace a un paciente concurrente es la **combinación de mecanismos**, no su etiqueta diagnóstica."""
    pairs = {tuple(sorted(row["mechanisms"])) for row in cm.CONCURRENT.values()}
    assert len(pairs) == len(cm.CONCURRENT), "no hay dos pacientes con la misma combinación"
    families = {fam for row in cm.CONCURRENT.values() for fam, _ in row["mechanisms"]}
    assert len(families) >= 5, families
