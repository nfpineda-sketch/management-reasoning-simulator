"""`TD-863`: las tres frecuencias cardíacas, los tres regímenes y la región admisible. Mandato del 2026-12-31.

Ninguna prueba de aquí edita el núcleo, elige una magnitud, declara una reserva o un bloqueo en un caso, baja un
estímulo simpático ni excluye a un paciente del mecanismo.
"""

from __future__ import annotations

import pytest

import test_heart_rate_three_rates_analysis as h

ACS = ("acs", "acs_54m_inferior")


@pytest.fixture(scope="module")
def census():
    return h.census()


# == A · las tres frecuencias existen, están separadas y la identidad de la brecha se cumple =================

def test_a1_la_medicion_esta_sana_y_cubre_el_banco_entero(census):
    assert h.problems() == []
    assert len(census) == 31, "los 31 casos del banco, ninguno excluido por no tener adaptador"
    anchorable = [case for case, entry in census.items()
                  if any(h._ok(entry.get(config)) for config in (h.BANK, h.COMMITTED))]
    assert len(anchorable) == 30, "30 anclables; el de fibrilación auricular se RECHAZA y se dice"
    refused = [case for case, entry in census.items()
               if not any(h._ok(entry.get(config)) for config in (h.BANK, h.COMMITTED))]
    assert refused == ["anaphylaxis_63m_betablocked"]


def test_a2_las_tres_frecuencias_son_tres_cantidades_del_nucleo_y_la_suma_es_exacta(census):
    """La basal es `R.rate_bpm`, la compensada es la diferencia que `derive` sumó y la observada es `Anchors.hr`.
    Ninguna se recalcula aquí, y por eso la suma cierra con exactitud de coma flotante."""
    seen = 0
    for entry in census.values():
        for config in (h.BANK, h.COMMITTED):
            row = entry.get(config)
            if not h._ok(row):
                continue
            seen += 1
            assert row[h.BASAL] is not None and row[h.OBSERVED] is not None
            if row["total_rate"] is not None:
                assert abs(row[h.BASAL] + row[h.COMPENSATED] - row["total_rate"]) < 1e-9, entry["case"]
    assert seen >= 40, "las dos configuraciones de cada caso anclable"


def test_a3_el_caso_del_mandato_reproduce_las_cifras_medidas_y_el_estimulo_no_se_toca(census):
    """Las cifras que el encargo fija, contra el código: 58,0 autorizados, 0,155556 de impulso, 61,8875 predicha."""
    row = census["acs_54m_inferior"][h.COMMITTED]
    assert row[h.OBSERVED] == 58.0 and row["declared_basal"] == 58.0
    assert row["arrival_drive"] == pytest.approx(0.155556, abs=5e-7)
    assert row["predicted_arrival_hr"] == pytest.approx(61.8875, abs=5e-5)
    assert row["core_mismatch_bpm"] == pytest.approx(3.8875, abs=5e-5)
    # **El diagnóstico**: el caso implica compensación CERO y la fisiología produce 3,89.
    assert row["compensation"][h.IMPLIED] == 0.0
    assert row["compensation"][h.MODELLED] == pytest.approx(3.8875, abs=5e-5)
    assert row["disagreement_bpm"] == pytest.approx(row["core_mismatch_bpm"], abs=1e-9)


def test_a4_la_brecha_publicada_es_la_diferencia_entre_DOS_compensaciones(census):
    """`mismatch_bpm == modelada − implícita` en toda llegada sinusal. La identidad se **mide**, no se supone."""
    checked = 0
    for case, entry in census.items():
        for config in (h.BANK, h.COMMITTED):
            row = entry.get(config)
            if not h._ok(row) or row["gap_class"] == h.GAP_ESCAPE:
                continue
            checked += 1
            assert abs(row["disagreement_bpm"] - row["core_mismatch_bpm"]) < 1e-6, (case, config)
    assert checked >= 40


def test_a5_hay_TRES_clases_de_brecha_y_hoy_las_tres_se_llaman_igual():
    """Dos de las tres **no son brechas de compensación**, y tratarlas como una sola es la confusión de `TD-863`."""
    classes = h.gap_classes()
    assert classes["counts"] == {h.GAP_COMPENSATION: 27, h.GAP_ESCAPE: 1,
                                 h.GAP_HIDDEN_BY_THE_FALLBACK: 2}
    # El bloqueo AV: el impulso se CALCULA (0,370) y deliberadamente no se aplica; los 2 /min no son compensación.
    block = classes[h.GAP_ESCAPE][0]
    assert block["case"] == "bradycardia_avb3_78f"
    assert (block["observed"], block["basal"], block["compensated"]) == (32.0, 30.0, 0.0)
    assert block["drive"] == pytest.approx(0.370370, abs=1e-6) and block["mismatch"] == -2.0
    # Y la clase que se lee como exactitud y esconde la pregunta: sin basal declarado, el basal ES la observada.
    hidden = {row["case"] for row in classes[h.GAP_HIDDEN_BY_THE_FALLBACK]}
    assert hidden == {"gi_bleed_57m", "gi_bleed_72f"}
    for row in classes[h.GAP_HIDDEN_BY_THE_FALLBACK]:
        assert row["mismatch"] == 0.0 and row["basal"] == row["observed"]


def test_a6_una_declaracion_haciendo_dos_trabajos_contada_en_tres_grupos():
    jobs = h.the_two_jobs()
    assert jobs["counts"] == {h.BASAL_FROM_THE_OBSERVED: 3, "DECLARED_EQUAL_TO_THE_OBSERVED": 7,
                              "DECLARED_BELOW_THE_OBSERVED": 20}
    assert sum(jobs["counts"].values()) == 30
    assert "acs_54m_inferior" in jobs["DECLARED_EQUAL_TO_THE_OBSERVED"]


# == B · los tres regímenes, no sólo el minuto cero ==========================================================

@pytest.fixture(scope="module")
def regimes():
    return h.regime_findings()


def test_b1_los_tres_regimenes_se_miden_sobre_pacientes_y_no_sobre_el_minuto_cero(regimes):
    """**El punto que más fácil se queda sin hacer.** 25 pacientes, 60 minutos, los tres regímenes."""
    proof = h.what_the_regimes_prove()
    assert proof["patients"] == 25 and proof["regimes"] == h.REGIMES
    # *[2026-12-31, `TD-1100`: los **dos** del trauma fallan el curso sin intervención, y es la enfermedad y no un
    #  defecto: a 145 y 70 mL/min el núcleo llega a gasto efectivo cero antes de los 60 minutos y **detiene** la
    #  corrida (`UnresolvedBoundary`). Son los únicos del banco a los que les pasa, y el denominador de pacientes
    #  medidos sigue en **25** porque entran a `failed` y no al conteo. Decisión abierta: `C-D34`.]*
    assert set(regimes["failed"]) == {"trauma_limb_hemorrhage_27m", "trauma_hemothorax_41m"}, regimes["failed"]
    assert all("UnresolvedBoundary" in str(reason) for reason in regimes["failed"].values()), regimes["failed"]
    assert list(regimes["refused"]) == ["anaphylaxis_63m_betablocked"]


def test_b2_la_basal_es_el_eje_y_no_se_mueve_en_ningun_regimen(regimes):
    """La afirmación estructural del encargo, medida: la compensada lleva TODO el cambio."""
    assert regimes["cases_where_the_basal_moved"] == ()
    assert regimes["cases_where_the_sum_is_not_exact"] == ()


def test_b3_deterioro_la_compensada_sube_y_la_observada_no_es_una_serie(regimes):
    assert len(regimes["cases_that_deteriorate"]) == 13
    course = h.regimes(*ACS)
    deterioration = course[h.DETERIORATION]
    assert deterioration["shape"] == h.RISES and deterioration["basal_moved"] is False
    assert deterioration["compensated_first"] == pytest.approx(3.8875, abs=5e-5)
    assert deterioration["compensated_last"] == pytest.approx(5.9947, abs=5e-5)
    # La basal es la misma en el minuto 0 y en el 60: el que sube es el término de compensación.
    rows = deterioration["rows"]
    assert rows[0][h.BASAL] == rows[-1][h.BASAL] == 58.0
    assert "error de categoría" in course["the_observed_is_a_minute_zero_fact"]


def test_b4_reanimacion_y_recuperacion_la_compensada_se_devuelve_por_la_via_de_decaimiento():
    """El opioide es donde los tres regímenes están completos, y la recuperación devuelve el 100 %."""
    course = h.regimes("opioid", "opioid_35m")
    assert course["regimes_measured"] == h.REGIMES and course["intervention_error"] is None
    assert course[h.DETERIORATION]["shape"] == h.FLAT
    assert course[h.RESUSCITATION]["shape"] == h.FALLS
    assert course[h.RESUSCITATION]["the_order_changed_the_course"] is True
    recovery = course[h.RECOVERY]
    assert recovery["fell"] is True and recovery["shape"] == h.FALLS
    assert recovery["compensated_at_the_order"] == pytest.approx(3.3323, abs=5e-5)
    assert recovery["compensated_last"] == pytest.approx(0.0002, abs=5e-4)
    assert recovery["fraction_given_back"] == pytest.approx(1.0, abs=1e-3)
    # Y la basal del paciente sigue siendo la que el caso declara, antes y después de recuperarse.
    assert course[h.RECOVERY]["shape"] == h.FALLS
    assert course[h.RESUSCITATION]["rows"][0][h.BASAL] == course[h.RESUSCITATION]["rows"][-1][h.BASAL] == 68.0


#: Los cuatro casos de la familia que `TD-982` dejaba sin leer la orden compartida. Ver `test_b5`.
BRADICARDIA = ("bradycardia_avb3_78f", "bradycardia_bb_54f", "bradycardia_ccb_68m", "bradycardia_hyperk_63m")


def test_b5_siete_casos_recuperan_y_de_los_demas_se_dice_por_que_no(regimes):
    """Un régimen que no ocurre se **declara**: ni se cuenta como medido ni se deja en silencio.

    *[`TD-2500`, 2026-12-31: INVERTIDA, porque una reparación anterior cerró lo que medía. Esta prueba asentaba el
    defecto de `TD-982` --la familia de la bradicardia era la única de las diez registradas que leía cada evento
    espejado como un diccionario, así que cualquier orden compartida moría con `'MirroredAction' object is not
    iterable`-- y lo reparó otra línea el 2026-12-31 a las 18:13, leyendo por atributo como hacen las otras nueve. Así
    que `cases_whose_family_cannot_read_the_shared_order` es hoy `{}` y los cuatro casos pasaron a
    `cases_where_the_order_is_inert`, que subió de 11 a 15. Borrarla perdería lo que protege; se invierte para que mida
    la conducta nueva. QUÉ PROTEGÍA ANTES: que de la familia que NO podía leer la orden se midiera el deterioro y se
    declararan por su nombre los dos regímenes que no ocurrían. QUÉ PROTEGE AHORA: que **ninguna** familia registrada
    deje de leer la orden compartida --si una volviera a no leerla, el diccionario deja de estar vacío y la nombra--,
    que los cuatro casos se declaren con la clase honesta (la orden se lee y **no mueve nada**: inerte, ni contada como
    reanimación ni callada) y que la reparación **no movió ninguna cifra de ningún paciente**, que es lo que de verdad
    había que comprobar de ella: la compensada de los cuatro es exactamente la de antes.]*
    """
    assert len(regimes["cases_that_recover_after_the_order"]) == 7
    # Ninguna familia registrada se queda sin leer la orden compartida: el defecto de `TD-982`, cerrado.
    assert regimes["cases_whose_family_cannot_read_the_shared_order"] == {}, (
        "si una familia volviera a no leer la orden espejada, aparecería aquí con su error")
    # Y la orden que la familia SÍ lee pero que no mueve nada: inerte, dicho y no disfrazado de reanimación.
    inerte = regimes["cases_where_the_order_is_inert"]
    assert "acs_54m_inferior" in inerte
    assert set(BRADICARDIA) <= set(inerte), inerte
    assert len(inerte) == 15
    # La cifra que la reparación NO movió: la misma compensada de antes, caso por caso, y ahora con los tres
    # regímenes medidos en vez de uno declarado y dos ausentes.
    antes = {"bradycardia_avb3_78f": 0.0, "bradycardia_bb_54f": 8.6917, "bradycardia_ccb_68m": 9.9823,
             "bradycardia_hyperk_63m": 7.9540}
    for caso in BRADICARDIA:
        brady = h.regimes("bradycardia", caso)
        assert brady["intervention_error"] is None, caso
        assert brady["regimes_measured"] == h.REGIMES, caso
        assert brady[h.DETERIORATION]["compensated_first"] == pytest.approx(antes[caso], abs=5e-5), caso
        assert brady[h.RESUSCITATION]["the_order_changed_the_course"] is False, caso


# == C · la intrínseca inferida: un candidato explícito, rotulado por lo que es ===============================

def test_c1_la_inferida_reproduce_la_observada_y_sale_rotulada_como_ajuste():
    """«Reconociendo que una inferencia ajustada a la frecuencia observada no es una medición independiente.»"""
    inferred = h.inferred_basal(*ACS)
    assert inferred["exact"] is True
    assert inferred["reproduces_the_observed"] == pytest.approx(58.0, abs=1e-6)
    assert inferred["inferred_basal"] == pytest.approx(54.1125, abs=5e-5)
    assert inferred["delta_bpm"] == pytest.approx(-3.8875, abs=5e-5)
    assert inferred["label"] == h.BASAL_FITTED
    assert "NOT_AN_INDEPENDENT_MEASUREMENT" in h.BASAL_FITTED
    assert "ajustando a la observada" in inferred["what_this_is_not"]


def test_c2_la_declaracion_anterior_se_conserva_y_el_estimulo_no_baja():
    """Las dos prohibiciones del mandato, comprobadas sobre el resultado y no prometidas en un comentario."""
    inferred = h.inferred_basal(*ACS)
    assert inferred["the_previous_declaration_is_kept"] == 58.0
    assert inferred["the_drive_is_unchanged"] is True
    assert inferred["drive_before"] == inferred["drive_after"] == pytest.approx(0.155556, abs=5e-7)
    # Y el caso sigue declarando sus 58 lpm en el banco: esta capa no escribe en `clinical_cases.py`.
    import clinical_cases as cc
    variant = next(v for v in cc.FAMILIES["acs"]["variants"] if v["id"] == "acs_54m_inferior")
    assert float(variant["observable"]["hr"]) == 58.0
    assert variant["observable"]["rhythm"] == "Sinus bradycardia"


def test_c3_la_misma_metodologia_corre_en_los_otros_dos_casos_que_el_encargo_nombra():
    """«Extiende la misma metodología a los casos de opioides.» Mismo solver, sin un camino por familia."""
    for family, case, observed, delta in (("opioid", "opioid_35m", 68.0, -3.3323),
                                          ("opioid", "opioid_67f", 62.0, -3.8875)):
        inferred = h.inferred_basal(family, case)
        assert inferred["exact"] is True, case
        assert inferred["reproduces_the_observed"] == pytest.approx(observed, abs=1e-6), case
        assert inferred["delta_bpm"] == pytest.approx(delta, abs=5e-4), case
        assert inferred["label"] == h.BASAL_FITTED and inferred["the_drive_is_unchanged"] is True, case


# == D · la región admisible y sus testigos, ninguno elegido =================================================

@pytest.fixture(scope="module")
def region():
    return h.admissible_region(*ACS)


def test_d1_una_observacion_contra_TRES_palancas_del_propio_paciente(region):
    assert region["observations"] == 1 and region["free_levers"] == 3
    assert tuple(region["levers"]) == h.LEVERS
    assert region["status"] == "ADMISSIBLE_REGION_PRESERVED_NO_POINT_SELECTED"
    assert region["none_is_chosen"] is True


def test_d2_los_tres_testigos_reproducen_la_misma_llegada_y_son_pacientes_distintos(region):
    witnesses = region["witnesses"]
    assert set(witnesses) == {"W_SLOWER_NODE", "W_EXHAUSTED_RESERVE", "W_COMPLETE_BLOCKADE"}
    assert witnesses["W_SLOWER_NODE"]["reproduces"] == pytest.approx(58.0, abs=1e-6)
    assert witnesses["W_COMPLETE_BLOCKADE"]["reproduces"] == pytest.approx(58.0, abs=1e-6)
    assert witnesses["W_COMPLETE_BLOCKADE"]["levers"]["beta_blockade"] == pytest.approx(1.0, abs=1e-6)
    for witness in witnesses.values():
        assert witness["clinical_reading"], "cada testigo dice qué paciente sería"


def test_d3_la_palanca_de_la_reserva_sola_NO_llega_y_eso_es_estructura_no_magnitud(region):
    """El incremento satura EN la reserva, así que la reserva sola se acerca por arriba y nunca llega."""
    witness = region["witnesses"]["W_EXHAUSTED_RESERVE"]
    assert witness["exact"] is False and witness["reproduces"] is None
    assert witness["label"] == "A_STRUCTURAL_LIMIT_OF_THE_LEVER_NOT_A_MAGNITUDE"
    approach = [row for row in witness["approach"] if "error" not in row]
    assert len(approach) == 8, "la reserva positiva es válida: el contrato de la Enmienda 4 sólo excluye el cero"
    assert all(row["reproduces"] > 58.0 for row in approach), "siempre por encima"
    assert approach[-1]["reproduces"] == pytest.approx(58.001, abs=1e-6)
    assert "no es una reserva" in witness["why_not_exact"]


def test_d4_el_interior_de_la_region_es_una_curva_y_no_un_punto(region):
    """Para cada reserva hay **una** intrínseca que reproduce la observada: el conjunto admisible es continuo."""
    curve = region["interior_curve"]
    assert len(curve) == 7 and all(row["exact"] for row in curve)
    intrinsics = [row["intrinsic_sinus_rate"] for row in curve]
    # Cuanto menor la reserva, mayor la intrínseca que hace falta: la frontera se acerca a la declaración.
    assert intrinsics == sorted(intrinsics), "monótona en la reserva"
    assert intrinsics[0] == pytest.approx(54.1125, abs=5e-5)
    assert intrinsics[-1] == pytest.approx(57.5, abs=5e-4)
    assert all(row["reproduces"] == pytest.approx(58.0, abs=1e-6) for row in curve)


def test_d5_la_reserva_cronotropica_de_la_Enmienda_4_existe_y_nadie_la_declara():
    """La palanca que la región necesita es la que la Enmienda 4 ya certificó, y el banco la deja en `None`."""
    from clinical_core import chronotropic_reserve as cr
    assert cr.STAGE == "PHASE2_AMENDMENT_4" and cr.NEW_ANCHOR == "chronotropic_reserve_bpm"
    assert cr.valid(None) and cr.valid(5.0) and not cr.valid(0.0) and not cr.valid(-1.0)
    declared = {case: entry[h.COMMITTED]["declared_reserve"]
                for case, entry in h.census().items() if h._ok(entry.get(h.COMMITTED))}
    assert declared and set(declared.values()) == {None}, "ningún caso del banco declara reserva"
    # Y el bloqueo farmacológico, la otra palanca, vale 0,0 incluso en el caso de sobredosis de betabloqueante.
    betas = {case: entry[h.COMMITTED]["beta_blockade"]
             for case, entry in h.census().items() if h._ok(entry.get(h.COMMITTED))}
    assert betas["bradycardia_bb_54f"] == 0.0 and set(betas.values()) == {0.0}


def test_d6_el_estado_de_las_tres_palancas_en_el_banco_es_el_que_el_documento_publica():
    """Las tres cifras del §5 del documento, fijadas contra la medición para que no envejezcan en silencio."""
    best = {case: (entry[h.COMMITTED] if h._ok(entry.get(h.COMMITTED)) else entry.get(h.BANK))
            for case, entry in h.census().items()}
    best = {case: row for case, row in best.items() if h._ok(row)}
    assert len(best) == 30
    assert sum(1 for row in best.values() if row["declared_basal"] is not None) == 27
    assert {row["declared_reserve"] for row in best.values()} == {None}
    assert {row["beta_blockade"] for row in best.values()} == {0.0}


# == E · ¿se identifica de forma única? Medido, y con la razón ================================================

@pytest.fixture(scope="module")
def identification():
    return h.identification(*ACS)


def test_e1_el_minuto_cero_no_identifica_nada(identification):
    assert identification["unique_at_minute_zero"] is False
    assert identification["verdict"] == "NOT_UNIQUELY_IDENTIFIED_REGION_AND_WITNESSES_PRESERVED"
    assert "subdeterminado por construcción" in identification["why_not"]
    totals = {name: row["total"][0] for name, row in identification["series"].items() if "total" in row}
    for name in ("W_SLOWER_NODE", "W_COMPLETE_BLOCKADE"):
        assert totals[name] == pytest.approx(58.0, abs=1e-6), name
    assert totals["W_EXHAUSTED_RESERVE"] == pytest.approx(58.0, abs=2e-3)


def test_e2_el_curso_SI_separa_dos_clases_de_equivalencia(identification):
    """**Lo que el minuto 0 no puede y el deterioro sí**: un nodo que puede acelerar y otro que no."""
    assert identification["the_course_separates_two_classes"] is True
    series = identification["series"]
    slower, exhausted = series["W_SLOWER_NODE"]["total"], series["W_EXHAUSTED_RESERVE"]["total"]
    assert slower[0] == pytest.approx(exhausted[0], abs=2e-3), "iguales al llegar"
    assert slower[60] - exhausted[60] > 2.0, "y separados a los 60 minutos"
    assert slower[60] == pytest.approx(60.1075, abs=5e-4)
    assert exhausted[60] == pytest.approx(58.001, abs=5e-4)


def test_e3_dentro_de_la_clase_que_no_compensa_dos_palancas_son_INDISTINGUIBLES(identification):
    """Y eso es **estructura**, no un hueco de medición: las dos anulan el MISMO término."""
    assert identification["within_the_non_compensating_class_two_levers_are_indistinguishable"] is True
    series = identification["series"]
    exhausted, blocked = series["W_EXHAUSTED_RESERVE"]["total"], series["W_COMPLETE_BLOCKADE"]["total"]
    assert len(exhausted) == len(blocked) == h.HORIZON + 1
    assert all(abs(a - b) < 2e-3 for a, b in zip(exhausted, blocked))
    assert "ninguna observación de frecuencia los separa" in identification["why_structural"]


# == F · la extensión a las demás familias, con los dos lados al mismo nivel ==================================

@pytest.fixture(scope="module")
def sides():
    return h.who_the_channel_helps_and_who_it_hurts()


def test_f1_el_canal_mejora_a_unos_y_empeora_a_otros_y_se_cuentan_los_dos(sides):
    """El encargo pide **cuántos de cada uno**: 6 pierden exactitud, **9** reducen una brecha previa.

    *[2026-12-31, `TD-1100`: 7 -> 9. Los dos del trauma entran por el lado que **mejora**, y encajan en el predicado
    sin excepción: llegan taquicárdicos (132 y 126 /min) con una brecha de banco de −52 y −46, y el canal del
    impulso la reduce a −45,90 y −38,42. El lado que **empeora** no se mueve: sigue en los mismos 6.]*
    """
    assert sides["counts"]["worse"] == 6 and sides["counts"]["better"] == 9
    assert sides["counts"]["with_drive"] == 15
    assert sides["counts"]["unmoved"] == 0
    assert {row["case"] for row in sides["worse"]} == {
        "acs_54m_inferior", "opioid_35m", "opioid_67f",
        "bradycardia_bb_54f", "bradycardia_ccb_68m", "bradycardia_hyperk_63m"}
    assert {row["case"] for row in sides["better"]} == {
        "acs_70f_left_main", "anaphylaxis_29f", "hypoglycemia_54m_thiamine",
        "pneumonia_46f", "pneumonia_83m", "pulmonary_embolism_33f", "pulmonary_embolism_61m",
        "trauma_limb_hemorrhage_27m", "trauma_hemothorax_41m"}


def test_f2_los_tres_casos_publicados_son_un_subconjunto_del_doble(sides):
    """La cifra publicada era 3 y 3 sobre los **seis** adaptadores certificados; medida sobre los **diez**
    registrados es 6 y 7, y los tres anteriores siguen ahí con su magnitud."""
    worse = {row["case"]: row["gap_committed"] for row in sides["worse"]}
    assert worse["acs_54m_inferior"] == pytest.approx(3.8875, abs=5e-5)
    assert worse["opioid_35m"] == pytest.approx(3.3323, abs=5e-5)
    assert worse["opioid_67f"] == pytest.approx(3.8874, abs=5e-5)
    better = {row["case"]: (row["gap_bank"], row["gap_committed"]) for row in sides["better"]}
    assert better["acs_70f_left_main"][0] == pytest.approx(-32.0, abs=1e-6)
    assert better["acs_70f_left_main"][1] == pytest.approx(-28.853, abs=5e-4)
    assert better["pulmonary_embolism_33f"][1] == pytest.approx(-42.1484, abs=5e-4)
    assert better["pulmonary_embolism_61m"][1] == pytest.approx(-36.3567, abs=5e-4)
    # Los tres que la medición anterior no alcanzaba, y son los peores de todo el banco.
    assert worse["bradycardia_ccb_68m"] == pytest.approx(9.9823, abs=5e-5)
    assert max(worse.values()) == worse["bradycardia_ccb_68m"]


def test_f3_el_predicado_que_separa_los_dos_lados_es_UNO_y_separa_perfecto(sides):
    """«qué los distingue clínicamente»: no es la familia ni el diagnóstico, es si el caso implica compensación."""
    predicate = sides["the_predicate_that_separates_them"]
    assert predicate["separates_perfectly"] is True
    assert predicate["worse_with_zero_implied"] == predicate["worse_total"] == 6
    assert predicate["better_with_zero_implied"] == 0 and predicate["better_total"] == 9
    # Y se lee en las frecuencias: los que empeoran llegan sin taquicardia, los que mejoran llegan taquicárdicos.
    assert max(row["observed"] for row in sides["worse"]) == 68.0
    assert min(row["observed"] for row in sides["better"]) == 104.0


def test_f4_los_tres_peores_son_los_tres_pacientes_que_por_definicion_no_pueden_compensar(sides):
    """El hallazgo clínico de la extensión, y no es una nota al pie."""
    brady = {row["case"]: row for row in sides["worse"] if row["case"].startswith("bradycardia")}
    assert len(brady) == 3
    for case, row in brady.items():
        assert row["implied"] == 0.0, case
        assert row["modelled"] > 7.0, case
        assert row["observed"] <= 40.0, case
    # El núcleo tiene DOS palancas para decir «este nodo no puede acelerar» y esta familia no declara ninguna.
    census = h.census()
    for case in brady:
        row = census[case][h.COMMITTED]
        assert row["declared_reserve"] is None and row["beta_blockade"] == 0.0, case


# == G · lo que esto NO hizo: ninguna enmienda, ninguna autoridad, ningún archivo del núcleo =================

def test_g1_no_se_abrio_ninguna_enmienda_y_el_nucleo_no_se_toco():
    """La novena está **autorizada** por el mandato «si resulta necesaria»; medido, no lo es.

    El pin es a la etapa **por su nombre** y no a ``CORE_LINEAGE[-1]``, que es la lección de `TD-860`: un pin al
    último miembro cambia de significado en cuanto otra línea abre una etapa, y así es como dos pines quedaron
    rotos en este mismo árbol (`TD-981`).
    """
    import runtime_shadow as rs
    assert rs.COMMON_CORE_RUNTIME_AUTHORITY is False
    ids = [version.version_id for version in rs.CORE_LINEAGE]
    assert h.MEASURED_ON_CORE_STAGE in ids, "la etapa sobre la que esto se mide está en el linaje"
    # The rate study made no amendment. A later A9 exists for assisted
    # ventilation, not for this rate study; its predecessor is still A8.
    from test_core_stage import stage
    if h.THE_AMENDMENT_NOT_OPENED in ids:
        ninth = stage(h.THE_AMENDMENT_NOT_OPENED)
        assert ninth.PREDECESSOR == h.MEASURED_ON_CORE_STAGE
        assert ninth.amendment_8_digest_now() == next(v.digest for v in rs.CORE_LINEAGE if v.version_id == h.MEASURED_ON_CORE_STAGE)
    else:
        assert ids[-1] == h.MEASURED_ON_CORE_STAGE


def test_g2_las_tres_palancas_que_la_region_necesita_ya_estaban_certificadas():
    """Por eso no hace falta una etapa nueva: no hay campo nuevo, regla nueva ni magnitud nueva que añadir."""
    import dataclasses
    from clinical_core.state import Anchors
    fields = {field.name for field in dataclasses.fields(Anchors)}
    for lever in h.LEVERS:
        assert lever in fields, lever
    # Y el campo que una medición anterior leyó y que NO existe, fijado para que no vuelva a leerse.
    assert "intrinsic_heart_rate" not in fields


def test_g3_la_configuracion_experimental_se_construye_desde_FUERA_del_nucleo():
    """Y la negativa del núcleo a que se le declare procedencia a una entrada candidata está ejercitada."""
    import dataclasses
    import runtime_shadow_families as fam
    from clinical_core.state import CoreInvariantError, FrozenRecord
    adapter = fam.REGISTERED_ADAPTERS["acs"]
    anchors = adapter.anchors("acs_54m_inferior", fam.COMMITTED)
    probe = h._relabel(anchors, intrinsic_sinus_rate=54.0, chronotropic_reserve_bpm=7.0)
    assert probe.intrinsic_sinus_rate == 54.0 and probe.chronotropic_reserve_bpm == 7.0
    assert probe.declared["intrinsic_sinus_rate"] == "synthetic_probe"
    assert anchors.intrinsic_sinus_rate == 58.0, "las anclas del adaptador no se mutaron"
    with pytest.raises(CoreInvariantError):
        dataclasses.replace(anchors, chronotropic_reserve_bpm=7.0,
                            declared=FrozenRecord({**dict(anchors.declared),
                                                   "chronotropic_reserve_bpm": "synthetic_probe"}))


def test_g4_ningun_archivo_del_nucleo_cambio_en_esta_rama():
    """La afirmación «no se tocó `clinical_core/`» se **mide** contra el digesto de la etapa, no se promete."""
    import hashlib
    import json
    import pathlib
    import runtime_shadow as rs
    root = pathlib.Path(__file__).resolve().parent
    from test_core_stage import NEWEST, through_the_newest
    measured = next(version for version in rs.CORE_LINEAGE
                    if version.version_id == h.MEASURED_ON_CORE_STAGE)
    if rs.CORE_LINEAGE[-1].version_id == h.MEASURED_ON_CORE_STAGE:
        sources = {path.relative_to(root).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
                   for path in sorted((root / "clinical_core").rglob("*.py"))
                   if "__pycache__" not in path.parts and path.is_file() and not path.name.startswith(".")}
        assert len(sources) == 156
        digest = hashlib.sha256(json.dumps(sources, sort_keys=True).encode()).hexdigest()
    else:
        digest = through_the_newest("amendment_8_digest_now")
    assert digest == measured.digest == "ddb546186e49dccb7dc151c05d7e74e8cfae4b372fb32d94e7e82ca24ddfaf5b"



def test_g5_la_capa_declara_lo_que_no_hace_y_la_huella_es_estable():
    claims = h.what_this_does_not_do()
    assert len(claims) == 8
    for needle in ("no edita `clinical_core/`", "no baja el estímulo simpático",
                   "no excluye a ningún paciente", "se conservan en `clinical_cases.py`",
                   "no elige ningún testigo", "no amplía ninguna autoridad"):
        assert any(needle in claim for claim in claims), needle
    assert h.fingerprint() == h.fingerprint(), "determinista"
    assert len(h.fingerprint()) == 64
    assert h.DEBT_ID == "TD-980"
