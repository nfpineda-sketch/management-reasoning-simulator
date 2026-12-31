"""Las cinco causas separadas, la equivalencia del bloqueo y el itinerario de cada mecanismo.

Mandato del 2026-12-29: punto 1 (equivalencia con la capa transitoria antes de retirarla), punto 2 (separación entre
presión, perfusión, entrega de oxígeno, sustrato metabólico y depresión farmacológica) y punto 6 (itinerario explícito
de cada mecanismo). SÓLO LECTURA: ninguna prueba de aquí escribe fisiología, elige una magnitud ni activa nada.
"""
from __future__ import annotations

import pytest

from clinical_core import arrival_consciousness as x7
import test_phase6_transition_analysis as tr


# == A · las cinco causas, separadas y con su canal medido ========================================================
def test_a1_son_cinco_causas_y_la_separacion_que_el_mandato_pide_NO_existe_hoy():
    """Punto 2: «preservando la separación entre presión, perfusión, entrega de oxígeno, sustrato metabólico y
    depresión farmacológica». Medido: las cinco llegan a TRES destinos, así que hoy no están separadas.
    """
    assert len(x7.CAUSES) == 5
    destinos = {str(x7.CAUSE_CHANNELS[causa]["channel"]) for causa in x7.CAUSES}
    assert destinos == {"F", "N", "None"}, destinos
    comparten_F = sorted(c for c in x7.CAUSES if x7.CAUSE_CHANNELS[c]["channel"] == "F")
    assert len(comparten_F) == 3, comparten_F


def test_a2_dos_causas_no_tienen_canal_propio_y_el_paquete_lo_declara():
    sin_canal = x7.causes_without_a_channel_of_their_own()
    assert set(sin_canal) == {x7.DRUG_DEPRESSION, x7.SUBSTRATE_SUPPLY}, sin_canal
    assert x7.CAUSE_CHANNELS[x7.SUBSTRATE_SUPPLY]["channel"] is None
    assert x7.CAUSE_CHANNELS[x7.DRUG_DEPRESSION]["channel"] == "N"
    assert x7.CAUSE_CHANNELS[x7.DRUG_DEPRESSION]["reverts"] is False
    for causa in sin_canal:
        assert causa in x7.CHANNELS_THAT_DO_NOT_FIT, causa


def test_a3_la_causa_mas_reversible_es_la_unica_que_no_puede_revertir():
    """El defecto medido sobre el paciente opioide, dicho dentro del propio paquete."""
    pueden = x7.causes_that_can_revert()
    assert x7.DRUG_DEPRESSION not in pueden
    assert x7.SUBSTRATE_SUPPLY not in pueden
    assert set(pueden) == {x7.DELIVERY, x7.PERFUSION, x7.PRESSURE}, pueden


# == B · la procedencia del piso: partición exacta, sin magnitud nueva ============================================
def test_b1_la_particion_suma_el_piso_exactamente_y_no_inventa_ningun_numero():
    from clinical_core import systemic_consciousness as sc
    for nivel in range(len(sc.ARRIVAL_FLOOR)):
        assert x7.arrival_floor(nivel) == sc.ARRIVAL_FLOOR[nivel], nivel
        for declarada in (None,) + x7.PROVENANCES:
            parte = x7.partition(nivel, declared=declarada, rule=x7.DECLARED_PROVENANCE_ATTRIBUTES)
            assert round(sum(parte["parts"].values()), 12) == parte["floor"], (nivel, declarada)


def test_b2_sin_regla_no_hay_lector_y_el_piso_queda_sin_atribuir():
    """Apagado por omisión: un perfil que no nombra la regla ve exactamente lo que veía antes."""
    apagado = x7.partition(2)
    assert apagado["attributed"] is False
    assert apagado["undetermined"] == 0.50
    assert apagado["reversible_in_principle"] == 0.0
    assert apagado["irreversible_in_the_encounter"] == 0.0
    assert x7.NEW_PROFILE_FIELDS == ("arrival_impairment_provenance_rule",)


def test_b3_un_caso_que_no_declara_procedencia_NO_se_trata_como_estructural_ni_como_reversible():
    """La misma distinción que el potasio conserva: desconocido no es normal, y no declarado no es ninguna de las
    cuatro clases por defecto.
    """
    callado = x7.partition(1, rule=x7.DECLARED_PROVENANCE_ATTRIBUTES)
    assert callado["parts"][x7.UNDETERMINED] == 0.25
    assert callado["reversible_in_principle"] == 0.0
    assert callado["irreversible_in_the_encounter"] == 0.0


def test_b4_una_procedencia_que_la_etapa_no_modela_se_rechaza_en_vez_de_plegarse():
    with pytest.raises(ValueError, match="does not model"):
        x7.partition(2, declared="POST_ICTAL", rule=x7.DECLARED_PROVENANCE_ATTRIBUTES)
    with pytest.raises(ValueError, match="no such arrival provenance rule"):
        x7.partition(2, rule="SOMETHING_ELSE")


def test_b5_la_etapa_declara_lo_que_NO_hace():
    no = x7.what_this_stage_does_not_do()
    for clave in ("no_discharge", "no_composition_rule", "no_cuts_moved", "no_new_magnitude", "N_untouched",
                  "nothing_executable"):
        assert str(no[clave]).strip(), clave
    assert "time constant" in no["no_discharge"]


# == C · punto 1: la equivalencia del bloqueo estructural con la capa transitoria =================================
def test_c1_solo_UN_caso_del_banco_declara_bloqueo_completo():
    """«los casos pertinentes» es exactamente uno: declarar la regla en los otros tres inventaría un bloqueo que su
    propio caso niega (CCB, betabloqueante e hiperkalemia declaran `block=False`).
    """
    import clinical_cases as cc
    import phase5_families.bradycardia as fam
    declaran = {}
    for case_id in fam.CASES:
        variant = next(v for v in cc.FAMILIES[fam.FAMILY]["variants"] if v["id"] == case_id)
        engine = dict(dict(variant.get("engine") or {}).get("bradycardia") or {})
        declaran[case_id] = bool(engine.get("block"))
    assert sorted(c for c, v in declaran.items() if v) == ["bradycardia_avb3_78f"], declaran


def test_c2_la_capa_y_el_nucleo_coinciden_EXACTAMENTE_en_ese_caso():
    """Punto 1: «Comprueba el curso completo y la equivalencia con la capa transitoria antes de retirarla»."""
    import phase5_families.bradycardia as fam
    from clinical_core import conduction as x6
    capa = fam.conduction_reading("bradycardia_avb3_78f")
    nucleo = x6.rhythm_under_block(block_is_declared=True, declared_escape_bpm=32,
                                   rule=x6.DECLARED_BLOCK_GOVERNS)
    assert capa["conduction_impairment"] == nucleo["impairment"] == 1.0
    assert capa["conduction_state"] == "complete_block"
    assert capa["rhythm"] == nucleo["rhythm"].code.value == "complete_av_block"
    assert nucleo["escape"]["rate_bpm"] == 32.0
    assert nucleo["escape"]["is_the_patient_own"] is True


def test_c3_el_potasio_del_paciente_existe_y_el_residente_no_lo_conoce_todavia():
    """Repuntada el 2026-12-29 por el punto 1 del mandato, que cerró lo que esta prueba afirmaba (`TD-590`).

    Afirmaba que el caso no declaraba potasio. Era falso: el caso **sí** lo declara, en
    `investigations.basic_labs.result.potassium_mmol_l`, y lo que miraba la capa era el parámetro del motor, no el
    dato del paciente. La pregunta siguiente es más estrecha, no más laxa — que el residente no lo sepa no
    significa que el paciente no tenga una concentración de potasio:

    - el valor **existe** y el núcleo puede usarlo;
    - el residente **no lo conoce** hasta pedir el examen;
    - y la procedencia es la **ruta**, no una afirmación sobre el valor.
    """
    import phase5_families.bradycardia as fam
    import phase5_families.knowledge_state as ks
    capa = fam.conduction_reading("bradycardia_avb3_78f")
    assert capa["potassium_is_declared"] is True, "el paciente TIENE un potasio"
    assert capa["potassium_state"] == "DECLARED_BY_THE_CASE"
    assert capa["potassium_mmol_l"] == pytest.approx(4.8)
    assert capa["potassium_pathway_not_read"] is False
    assert capa["potassium_signals"] == {"hyperkalaemia": 0.0, "hypokalaemia": 0.0}, \
        "4,8 mmol/L no desvía la membrana en ninguna dirección, que es lo correcto"
    resolved = ks.resolve_in_bank("bradycardia", "bradycardia_avb3_78f", "potassium_mmol_l")
    assert resolved["class"] == ks.PHYSIOLOGICAL_AVAILABLE_IF_REQUESTED
    assert resolved["known_to_the_resident"] is False, "y el residente no lo conoce hasta pedirlo"
    assert resolved["usable_by_the_core"] is True


def test_c4_todos_los_adaptadores_registrados_corren_un_curso_por_el_nucleo():
    """Esta prueba medía una CARENCIA —«la bradicardia es el único adaptador que no corre»— y el 2026-12-29 el punto
    1 del mandato la cerró: el adaptador implementó `anchors` y `profile`, y sus cuatro pacientes corren.

    No se afloja el arnés: la carencia se sustituye por la pregunta siguiente, que es más estrecha. **¿Siguen
    corriendo todos?** Si mañana uno dejara de correr, esta prueba se pone roja igual que cuando exigía que
    fuera exactamente la bradicardia la que faltaba. Y el paso que ahora falta —la revisión de pacientes completos—
    lo comprueba `test_d3`, para que no quede como «pendiente» sin nombre.

    *[2026-12-31, `TD-1701`]* Aquí iba `len(corren) == 10`. Esa cifra no medía una conducta: `adapters_that_run_a_course`
    **itera el registro**, así que `len(corren)` es por construcción el tamaño del registro, y la integración de la
    duodécima familia (`92cce6c8`) lo subió a 11 al registrar el adaptador del trauma. Lo que la sustituye es más
    estrecho y no vuelve a envejecer con la decimotercera, porque se **deriva** de los dos grupos que el propio
    registro declara en vez de contar: los certificados y los registrados de la Fase 5, **cada uno entero**, tienen
    que correr. Eso delata además un cambio que el conteo no veía —uno que entra y otro que sale a la vez—, y el
    piso `>= 10` cierra la única dirección que queda, la pérdida neta. Los diez de 2026-12-29 eran los seis
    certificados más los cuatro del 2026-12-28, y siguen ahí.
    """
    import runtime_shadow_families as rsf
    corren = tr.adapters_that_run_a_course()
    assert set(corren) == set(rsf.REGISTERED_ADAPTERS), "el censo dejó de ser el registro"
    assert set(rsf.CERTIFIED_FAMILIES) | set(rsf.PHASE5_REGISTERED_FAMILIES) <= set(corren), corren
    assert len(corren) >= 10, corren
    no_corren = sorted(nombre for nombre, puede in corren.items() if puede is not True)
    assert no_corren == [], f"dejaron de correr: {no_corren}"
    # Y registrado NO es certificado: correr un curso por el núcleo es una respuesta de sombra, no de linaje.
    assert set(rsf.CERTIFIED_FAMILIES) < set(corren) and len(rsf.CERTIFIED_FAMILIES) == 6
    assert all(rsf.REGISTERED_ADAPTERS[f].live is False for f in rsf.PHASE5_REGISTERED_FAMILIES)


# == D · punto 6: el itinerario de cada mecanismo =================================================================
def test_d1_la_escalera_tiene_seis_etapas_en_orden():
    assert tr.ITINERARY[0] == "EXPERIMENTAL_CANDIDATE"
    assert tr.ITINERARY[-1] == "CLINICALLY_VALIDATED"
    assert len(tr.ITINERARY) == 6
    assert len(set(tr.ITINERARY)) == 6


def test_d2_cada_mecanismo_declara_su_etapa_su_paso_siguiente_y_su_bloqueo():
    assert tr.itinerary_problems() == [], tr.itinerary_problems()
    assert len(tr.MECHANISM_ITINERARY) >= 3


def test_d3_el_bloqueo_del_mecanismo_integrado_es_el_que_la_medicion_encontro():
    """El bloqueo de la conducción cambió porque el paso anterior se dio, y la fila lo dice.

    Hasta el 2026-12-29 su bloqueo era que ningún paciente de la familia corría por el núcleo. Ese paso se dio, así
    que la etapa avanzó a `CONTROLLED_ACTIVATION` y el bloqueo es ahora el siguiente de la escalera: nadie ha
    revisado todavía a esos cuatro pacientes completos. Lo que esta prueba protege es que la fila **no se declare
    lista**: la etapa avanza sólo cuando el bloqueo anterior deja de ser cierto, y el nuevo se nombra.
    """
    fila = tr.MECHANISM_ITINERARY["structural_conduction_block"]
    assert fila["stage"] == "CONTROLLED_ACTIVATION"
    assert fila["next_step"] == "COMPLETE_PATIENT_REVIEW"
    assert "revisado" in fila["blocked_by"], "el bloqueo nuevo es la revisión de pacientes completos"
    assert "no corre un curso por el núcleo" not in fila["blocked_by"], \
        "el bloqueo anterior dejó de ser cierto y no puede seguir escrito"
    assert fila["equivalence_with_the_layer"].startswith("MEASURED_AND_EXACT")


def test_d4_ninguna_fila_del_itinerario_se_declara_lista_sin_decir_por_que_no_avanza():
    for nombre, fila in tr.MECHANISM_ITINERARY.items():
        if fila["stage"] == tr.ITINERARY[-1]:
            continue
        assert str(fila.get("blocked_by") or "").strip(), nombre
        assert str(fila.get("retirement_plan") or "").strip(), nombre
