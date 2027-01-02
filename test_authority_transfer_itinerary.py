"""El itinerario de transferencia de autoridad. Punto 1 del mandato del 2026-12-29, la prioridad principal.

Ninguna prueba aquí transfiere autoridad, abre una concesión ni toca una bandera.
"""

from __future__ import annotations

import pytest

import test_authority_transfer_itinerary_analysis as it


def test_a1_el_itinerario_no_tiene_defectos_propios():
    assert it.itinerary_problems() == []
    counts = it.counts()
    assert counts["cells"] == 54, "seis familias certificadas por nueve observables del dominio"
    assert sum(counts[state] for state in (it.TRANSFERRED, it.READY, it.NEEDS_PHYSICS, it.NEEDS_READING)) == 54


def test_a2_las_diez_condiciones_son_las_que_la_compuerta_REAL_evalua():
    """Medidas contra la compuerta en ejecución, no contra el texto de su fuente.

    *[2026-12-29: la primera versión de esta prueba buscaba cada nombre en `inspect.getsource(gate)` y
    `active_core_certified` no aparece ahí porque la compuerta lo compone desde el módulo del linaje. Buscar en el
    texto habría dado un falso negativo; preguntarle a la compuerta es más estrecho y no más laxo.]*
    """
    import runtime_authority as ra
    assert len(it.GATE_CONDITIONS) == 10
    verdict = ra.gate({}, environ={})
    assert set(verdict.conditions) == set(it.GATE_CONDITIONS), \
        "si la compuerta gana o pierde una condición, este itinerario queda desactualizado y hay que rehacerlo"


def test_b1_la_brecha_tiene_veinte_celdas_con_nombre():
    """**Lo que el punto 1 manda cerrar, celda por celda:** el núcleo lo produce y nada lo lee."""
    counts = it.counts()
    # *[2026-12-30, `TD-856`]* Eran 20. La celda que se fue es `pulmonary_edema:consciousness_level`, y **no la quitó
    # un cambio de fisiología**: la medición de la que cuelga corría en `CENTER_REFERENCE`, un punto NO declarado que
    # en los cinco adaptadores que no validan el nombre cae en silencio al extremo `upper` de una región que nadie ha
    # elegido. En el punto comprometido el escritor del edema progresa a la mitad y no alcanza el escalón. La brecha
    # es de 19 celdas reales en vez de 20 medidas en un testigo no elegido.
    assert counts[it.NEEDS_READING] == 19
    assert counts[it.TRANSFERRED] == 3, "sólo sbp, dbp y map de la hemorragia digestiva"
    rows = it.itinerary()
    transferred = sorted(k for k, r in rows.items() if r["state"] == it.TRANSFERRED)
    assert transferred == ["gi_bleed:dbp", "gi_bleed:map", "gi_bleed:sbp"]


# P14-09 (`TD-1902`, mandato del 2026-12-31): CONTROL NEGATIVO DEL LINAJE REAL. Lo que afirma es que el
# nucleo comun activo NO esta certificado, y eso sigue siendo cierto bajo la vista previa de certificacion,
# que solo cambia como lo LEE una prueba sin marcar. La marca `real_core_lineage` es la adaptacion declarada
# del precedente (Enmiendas 3, 4 y 5) --ver la lectura real, nunca la previsualizada--, no una compuerta
# aflojada: bajo ella este control pasa en las dos direcciones y sigue mordiendo si la condicion se falsea.
@pytest.mark.real_core_lineage
def test_b2_ninguna_celda_esta_lista_porque_el_linaje_es_CANDIDATE():
    """**El hallazgo del itinerario**, medido otra vez después de certificar.

    *[2027-01-01, `TD-2552`: **INVERTIDA**, no borrada.]* Era cierto: mientras el núcleo activo fue `CANDIDATE`,
    `active_core_certified` negaba toda transferencia y las 19 celdas de la brecha caían por esa única condición.
    El apartado 4 del mandato ordenó certificar la octava y eso se cumplió, así que **la condición del linaje ya no
    bloquea ninguna celda: 0 de 19**.

    Lo que el título sigue diciendo con razón es lo que importaba: **ninguna celda está lista**. Certificar el núcleo
    no transfirió nada. Lo que las bloquea ahora está medido y es otra cosa --el ALCANCE de la concesión viva, que
    nombra dos casos y tres observables--, y eso es un hallazgo, no un detalle: la prioridad principal no estaba
    bloqueada sólo por la certificación.
    """
    assert it.counts()[it.READY] == 0, "certificar el núcleo no deja ninguna celda a un solo paso"
    rows = it.itinerary()
    blocked_by_lineage = [k for k, r in rows.items()
                          if any("active_core_certified" in reason for reason in r["blocked_by"])]
    from test_core_stage import declared_active_status
    certified = declared_active_status() == "CERTIFIED"
    assert len(blocked_by_lineage) == (0 if certified else 19)
    # Y la brecha sigue entera: las mismas 19 celdas, bloqueadas por el alcance de la concesión y no por el linaje.
    gap = [k for k, r in rows.items() if r["state"] == it.NEEDS_READING]
    assert len(gap) == it.counts()[it.NEEDS_READING] == 19
    causes = {reason.split(":")[0] for k in gap for reason in rows[k]["blocked_by"]}
    assert set(blocked_by_lineage) == (set() if certified else set(gap))
    if certified:
        assert causes == {"family_and_case", "authority_domain"}, causes
    else:
        assert causes == {"family_and_case", "authority_domain", "phase2_digest (motivo active_core_certified)"}, causes
    assert all(rows[k]["blocked_by"] for k in gap), "ninguna celda de la brecha queda sin causa nombrada"
    import test_candidate_failure_classification as classification
    assert classification.the_gate_refusal()["active_core_status"] == declared_active_status()


def test_b3_el_siguiente_dominio_se_elige_midiendo_no_opinando():
    """«No impongas como requisito previo resolver toda la fisiología … para avanzar con un dominio que ya tenga
    condiciones suficientes de aceptación.»"""
    nxt = it.the_next_domain_ready()
    assert nxt["the_recommendation"] == "pulse_rate_bpm"
    ranked = dict((name, produced) for name, produced, _ in nxt["ranked_by_how_many_families_produce_it"])
    assert ranked["pulse_rate_bpm"] == 4, "el observable que más familias ya producen"
    assert ranked["lactate"] == 1, "el que menos"
    assert nxt["by_observable"]["pulse_rate_bpm"]["read_in_families"] == [], "y la aplicación no lo lee en ninguna"


def test_c1_cada_celda_no_transferida_nombra_su_bloqueo_y_sus_requisitos():
    for key, row in it.itinerary().items():
        if row["state"] == it.TRANSFERRED:
            continue
        assert row["blocked_by"], key
        assert row["the_transfer_needs"], key
        if row["the_core_computes_it"]:
            assert any("concesión versionada" in need for need in row["the_transfer_needs"]), key
            assert any("revisión docente" in need for need in row["the_transfer_needs"]), key


def test_c2_el_heredado_se_retira_por_observable_y_no_por_familia():
    for row in it.itinerary().values():
        assert "por observable" in row["how_the_legacy_is_retired"]
        assert "TODAS las familias" in row["how_the_legacy_is_retired"]


def test_d1_el_itinerario_no_transfiere_nada():
    nots = it.what_this_itinerary_does_not_do()
    assert len(nots) == 5
    assert any("no transfiere ninguna autoridad" in text for text in nots)
    import runtime_shadow as rs
    assert rs.COMMON_CORE_RUNTIME_AUTHORITY is False
