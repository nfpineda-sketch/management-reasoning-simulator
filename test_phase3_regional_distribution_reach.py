"""W4, tercer paso: hasta dónde alcanza el costo de distribución en las familias ya migradas, comprobado.

Lo que protege: que el alcance del término quede MEDIDO sobre los nueve cursos de referencia de las familias
migradas y no extrapolado del único caso que W4 e Y1 recorrieron; que la razón por la que un curso queda fuera sea
estructural y comprobada minuto a minuto (o no hay vasoconstricción, o no hay déficit de llenado), no declarada; que
un curso fuera de alcance dé la MISMA serie que el cortocircuito constante **bit a bit** y no «aproximadamente»; que
la respuesta dependa de una referencia euvolémica que ningún caso declara, y que eso se vea; y que el término esté
apagado cuando sus dos entradas valen cero, con la medición de que apagar una sola no lo apaga.

Lo que NO protege: ninguna magnitud está elegida ni aprobada —ni la ganancia, ni la pendiente por déficit, ni la
base, ni la referencia euvolémica—, el término no está promovido, no edita `clinical_core/` y nada de esto corre en
ninguna pantalla ni en ningún runtime.

POR QUÉ NO LLEVA LA COMPUERTA DEL LINAJE. Este estudio lee `clinical_core` directamente —los cursos de referencia que
el propio núcleo publica— y no pasa por la capa sombra ni por ninguna concesión, así que no necesita que el linaje
activo esté certificado y corre igual en cualquier corrida, con o sin la vista previa de certificación.
"""
from __future__ import annotations

import pytest

import test_core_filling_dependent_shunt as y1
import test_core_regional_distribution_reach as reach
import test_core_regional_perfusion as w4

GAIN = 0.35  # el mismo de W4 e Y1, para que la comparación sea con lo ya medido y no con otra cosa


# -- A. qué es, y qué no toca -------------------------------------------------------------------------------------
def test_a1_no_edita_el_nucleo_no_corre_en_runtime_y_no_elige_nada():
    said = reach.statement()
    assert said["edits_the_core"] is False
    assert said["clinically_approved"] is False
    assert said["active_in_any_runtime"] is False
    assert said["chosen"] is None
    assert said["builds_on"] == (w4.CANDIDATE_ID, y1.CANDIDATE_ID)
    assert any("se importa y no se redefine" in text for text in said["what_it_does_not_change"])
    assert any("entrega GLOBAL" in text for text in said["what_it_does_not_change"])


def test_a2_reusa_la_fraccion_de_w4_y_los_testigos_de_y1_sin_redefinirlos():
    """Que esto no sea una tercera implementación de la misma física: la fracción y los testigos son los de antes."""
    assert reach.RULES is y1.SHUNT_RULES
    serie = reach.series("pulmonary_embolism", rule=y1.CONSTANT, gain=GAIN, base=0.4)
    assert serie["shunt"][0] == 0.4
    esperado = w4.fraction(serie["tone"][0], gain=GAIN, shunt=0.4) * serie["global_delivery"][0]
    assert serie["regional_delivery"][0] == esperado


def test_a3_falla_cerrado_ante_lo_que_no_representa():
    for curso in ("sepsis", "", None, "gi_bleed_57m"):   # el último es un caso, no un curso de referencia
        with pytest.raises(reach.NotPartOfThisStudy):
            reach.series(curso)
    with pytest.raises(reach.NotPartOfThisStudy):
        reach.series("acs", rule="OTRA_REGLA")
    with pytest.raises(reach.NotPartOfThisStudy):
        reach.series("acs", reference="EUVOLEMIA_CLINICA")
    with pytest.raises(reach.NotPartOfThisStudy):
        reach.series("acs", witness="MEDIUM")
    for malo in (-0.1, float("nan"), float("inf"), True):
        with pytest.raises(reach.NotPartOfThisStudy):
            reach.series("acs", gain=malo)
    for malo in (-0.1, 1.0, 1.5, float("nan"), True):
        with pytest.raises(reach.NotPartOfThisStudy):
            reach.series("acs", base=malo)


# -- B. el alcance, medido ----------------------------------------------------------------------------------------
def test_b1_la_regla_alcanza_UNA_de_las_nueve_familias_migradas():
    """EL RESULTADO. Con la regla y la referencia que Y1 usó, el costo de distribución leído del llenado no toca ocho
    de los nueve cursos de referencia: la única familia migrada que alcanza es la embolia pulmonar."""
    said = reach.survey(rule=y1.INTERACTION, reference=reach.CORE_ARRIVAL, gain=GAIN)
    assert said["courses"] == 9
    assert said["reached"] == ("pulmonary_embolism",)
    assert said["out_of_reach"] == 8


def test_b2_y_lo_que_le_falta_a_cada_curso_fuera_de_alcance_es_estructural():
    """Las dos condiciones, medidas curso a curso: siete no suben el tono por encima del de llegada, y el que lo sube
    (el SCA) no baja el lecho por debajo de la referencia."""
    said = reach.survey(rule=y1.INTERACTION, reference=reach.CORE_ARRIVAL, gain=GAIN)
    veredictos = said["verdicts"]
    assert veredictos["pulmonary_embolism"] == reach.REACHED
    assert veredictos["acs"] == reach.NO_FILLING_DEFICIT
    sin_tono = sorted(n for n, v in veredictos.items() if v == reach.NO_VASOCONSTRICTION)
    assert sin_tono == ["asthma_49m", "gi_57m", "opioid_35m_opioid", "opioid_67f_opioid", "p2p2_hypoxaemic",
                        "p2s2_mechanics", "pulmonary_edema"], sin_tono
    assert said["by_course"]["acs"]["max_tone"] > 1.0
    assert said["by_course"]["acs"]["max_filling_deficit"] == 0.0


def test_b3_la_hemorragia_digestiva_queda_fuera_en_su_PROPIO_curso_de_referencia():
    """HALLAZGO QUE MATIZA A Y1, y es el más importante de este paso. Y1 midió el costo de distribución sobre el curso
    con VASOPRESOR del experimento de desarrollo de GI. En el curso de referencia de la familia GI —el que el núcleo
    publica— el término no cambia nada, y no por falta de llenado (el déficit llega a 0,74, el mayor de los nueve)
    sino porque **nada vasoconstriñe**: el perfil de GI tiene la respuesta compensatoria apagada y no hay orden. Lo
    que el término carga, entonces, no es una propiedad de la familia migrada: es una propiedad de la orden."""
    fila = reach.reach("gi_57m", rule=y1.INTERACTION, reference=reach.CORE_ARRIVAL, gain=GAIN)
    assert fila["verdict"] == reach.NO_VASOCONSTRICTION
    assert fila["max_tone"] == 1.0
    assert fila["there_is_a_filling_deficit"] is True
    assert fila["max_filling_deficit"] == pytest.approx(0.7448, abs=0.0001)
    assert fila["difference"] == 0.0


def test_b4_un_curso_fuera_de_alcance_da_la_MISMA_serie_bit_a_bit():
    """Control negativo del alcance: en los ocho cursos fuera de alcance la serie de entrega regional es idéntica a la
    del cortocircuito constante. Igualdad exacta, no aproximada: si la regla tocara algo, esto fallaría."""
    for name in reach.course_names():
        nuestra = reach.series(name, rule=y1.INTERACTION, reference=reach.CORE_ARRIVAL, gain=GAIN)
        plana = reach.series(name, rule=y1.CONSTANT, reference=reach.CORE_ARRIVAL, gain=GAIN)
        iguales = tuple(nuestra["regional_delivery"]) == tuple(plana["regional_delivery"])
        assert iguales is (name != "pulmonary_embolism"), name


def test_b5_el_tamano_del_unico_efecto_se_dice_y_es_pequeno():
    """Y cuando alcanza, cuánto: +0,544 de privación regional acumulada sobre 45,41, que es +1,20 %. Se reporta el
    número para que la decisión no se tome sobre la palabra «alcanza»."""
    fila = reach.reach("pulmonary_embolism", rule=y1.INTERACTION, reference=reach.CORE_ARRIVAL, gain=GAIN)
    assert fila["verdict"] == reach.REACHED
    assert fila["regional_deprivation_with_a_constant_shunt"] == pytest.approx(45.41, abs=0.01)
    assert fila["regional_deprivation_with_the_rule"] == pytest.approx(45.95, abs=0.01)
    assert fila["difference"] == pytest.approx(0.544, abs=0.001)
    assert fila["relative_difference_pct"] == pytest.approx(1.20, abs=0.01)
    assert fila["max_shunt"] == pytest.approx(0.2586, abs=0.0001)


def test_b6_la_regla_de_la_suma_si_toca_mas_cursos_y_por_eso_no_distingue_nada():
    """Por qué la regla que Y1 refutó no se recupera aquí: la suma alcanza los dos cursos que llegan con el lecho por
    debajo de la referencia —GI y embolia— porque no exige vasoconstricción, y por eso carga igual a quien
    vasoconstriñe y a quien no. Es la misma refutación de Y1, vista ahora sobre las familias."""
    said = reach.survey(rule=y1.SUM, reference=reach.CORE_ARRIVAL, gain=GAIN)
    assert sorted(said["reached"]) == ["gi_57m", "pulmonary_embolism"]
    assert reach.reach("gi_57m", rule=y1.SUM, reference=reach.CORE_ARRIVAL,
                       gain=GAIN)["relative_difference_pct"] == pytest.approx(30.15, abs=0.05)


# -- C. la referencia euvolémica, que es la decisión ----------------------------------------------------------------
def test_c1_la_referencia_decide_que_familia_alcanza_el_termino():
    """LA DECISIÓN QUE ESTE PASO DEJA SOBRE LA MESA. «Dónde está lleno» no está declarado en ningún caso. Leído como
    el punto absoluto del núcleo (0,5), la embolia entra. Leído como la llegada del propio caso, no entra **ninguna**
    familia migrada. La misma regla, los mismos cursos y dos respuestas distintas: elegir entre ellas es clínico."""
    said = reach.the_reference_decides_which_family_is_reached(rule=y1.INTERACTION, gain=GAIN)
    assert said["the_reference_changes_the_answer"] is True
    assert said["courses_whose_verdict_the_reference_flips"] == ("pulmonary_embolism",)
    assert said["reached_by_reference"][reach.CORE_ARRIVAL] == ("pulmonary_embolism",)
    assert said["reached_by_reference"][reach.CASE_ARRIVAL] == ()
    assert said["the_relative_reading_reaches_nothing"] is True
    assert said["chosen"] is None


def test_c2_con_la_llegada_del_caso_la_regla_es_inerte_en_las_nueve_bit_a_bit():
    """Control negativo de la segunda lectura: con la referencia relativa a la llegada, la interacción no cambia ni un
    minuto de ningún curso. El déficit es 0 en el minuto de llegada por construcción, y en los dos cursos cuyo tono
    sube el lecho **se llena**, no se vacía."""
    for name in reach.course_names():
        nuestra = reach.series(name, rule=y1.INTERACTION, reference=reach.CASE_ARRIVAL, gain=GAIN)
        plana = reach.series(name, rule=y1.CONSTANT, reference=reach.CASE_ARRIVAL, gain=GAIN)
        assert tuple(nuestra["regional_delivery"]) == tuple(plana["regional_delivery"]), name
        assert nuestra["filling_deficit"][0] == 0.0, name


def test_c3_el_punto_euvolemico_de_y1_es_la_llegada_de_siete_de_los_nueve_cursos():
    """Que el 0,5 de Y1 no es un número neutral: es exactamente la posición de precarga de llegada de siete cursos, y
    por eso siete quedan justo en el filo. GI y la embolia llegan por debajo (0,35)."""
    llegada = {name: round(reach.series(name, rule=y1.CONSTANT, gain=GAIN)["preload"][0], 4)
               for name in reach.course_names()}
    assert sorted(n for n, v in llegada.items() if v == y1.FULL_ENOUGH) == [
        "acs", "asthma_49m", "opioid_35m_opioid", "opioid_67f_opioid", "p2p2_hypoxaemic", "p2s2_mechanics",
        "pulmonary_edema"], llegada
    assert llegada["gi_57m"] == 0.35 and llegada["pulmonary_embolism"] == 0.35


# -- D. controles negativos del término -----------------------------------------------------------------------------
def test_d1_el_termino_esta_apagado_solo_con_sus_DOS_entradas_en_cero():
    """Y apagar una sola no lo apaga: con la ganancia en 0 el cortocircuito sigue multiplicando. Se mide en los tres
    cursos que importan, porque en el único curso alcanzado tampoco basta con la base en 0."""
    for name in ("pulmonary_embolism", "gi_57m", "acs"):
        said = reach.the_term_is_off_when_both_inputs_are_zero(name)
        assert said["both_inputs_zero_is_exactly_global"] is True, name
        assert said["a_zero_gain_alone_is_exactly_global"] is False, name
    # y la base en 0 sola deja de bastar exactamente donde la interacción sí carga
    assert reach.the_term_is_off_when_both_inputs_are_zero(
        "pulmonary_embolism")["a_zero_base_alone_is_exactly_global"] is False
    assert reach.the_term_is_off_when_both_inputs_are_zero("gi_57m")["a_zero_base_alone_is_exactly_global"] is True


def test_d2_la_segunda_entrada_de_la_fraccion_no_la_ejercita_ninguna_familia_migrada():
    """El cortocircuito que este estudio mueve es enteramente una construcción de desarrollo: el lector de la carga
    vasodilatadora está UNSET en los siete perfiles comprometidos y la carga vale 0 en los nueve cursos. La base de
    Y1 (0,25) es el testigo central de W4 para una familia distributiva que todavía no existe."""
    said = reach.the_shunt_input_is_unexercised()
    assert said["committed_profiles"] == 7
    assert said["every_committed_reader_is_unset"] is True
    assert said["every_course_has_zero_burden"] is True
    assert said["the_base_is_a_development_construction"] is True
    assert said["y1_base_shunt"] == w4.SHUNT_WITNESSES["CENTER_REFERENCE"]


def test_d3_el_estudio_no_escribe_ningun_estado_del_nucleo():
    """Control negativo de efecto: correr la encuesta entera deja los cursos de referencia idénticos, campo a campo."""
    from dataclasses import astuple
    antes = {name: tuple(astuple(state) for state in states)
             for name, (states, _, _) in reach._courses().items()}
    reach.the_reference_decides_which_family_is_reached(rule=y1.INTERACTION, gain=GAIN)
    reach.survey(rule=y1.SUM, gain=GAIN)
    despues = {name: tuple(astuple(state) for state in states)
               for name, (states, _, _) in reach._courses().items()}
    assert antes == despues


def test_d4_promover_esto_anade_dos_exigencias_nuevas_a_las_de_w4():
    """Y se dicen: la referencia euvolémica que ningún caso declara, y que ninguna familia migrada ejercita el término
    de forma material — quien lo ejercita es la orden de vasopresor, que no es una familia."""
    said = reach.what_promoting_it_would_require()
    assert "NUEVO" in said["an_euvolemic_reference_the_cases_do_not_carry"]
    assert "NUEVO" in said["a_family_whose_tone_rises_on_an_empty_bed"]
    assert said["a_core_amendment"] == w4.what_promoting_it_would_require()["a_core_amendment"]


def test_d5_el_suelo_de_la_fraccion_no_se_alcanza_en_ninguna_familia_migrada():
    """Una guarda que ninguna medición ejercita, dicho con su distancia. La fracción más baja de los nueve cursos es
    0,7127 (la embolia) y el suelo está en 0,20: a 0,51 de distancia. Y en seis de los nueve la fracción vale
    exactamente 0,75, es decir, **todo** el costo de distribución es la base y el tono no aporta nada: un recorte
    plano del 25 % que por construcción no puede distinguir una familia de otra.

    Y una distinción que conviene no perder: el suelo del que Y1 habla cuando explica por qué la lectura absoluta no
    ordena es la cota de la propia privación, no éste."""
    said = reach.the_floor_is_never_reached(rule=y1.INTERACTION, gain=GAIN)
    assert said["floor"] == w4.NUTRITIVE_FLOOR == 0.20
    assert said["the_floor_is_reached"] is False
    assert said["lowest"] == pytest.approx(0.7127, abs=0.0001)
    assert said["distance_to_the_floor"] == pytest.approx(0.5127, abs=0.0001)
    planos = sorted(n for n, v in said["minimum_fraction_by_course"].items() if v == 0.75)
    assert len(planos) == 7, planos
    assert "pulmonary_embolism" not in planos and "acs" not in planos


# -- E. el estado real de W4, leído del código -----------------------------------------------------------------------
def test_e1_la_fraccion_nutritiva_no_esta_en_el_nucleo_y_la_fila_derivada_tampoco_la_tiene():
    """Medido sobre las fuentes del núcleo y sobre los campos de su fila derivada, no sobre los informes."""
    said = reach.the_state_of_w4_in_the_code()
    assert said["implemented_in_the_core"] == {}
    assert said["the_nutritive_fraction_is_not_in_the_core"] is True
    assert said["the_derived_row_has_no_peripheral_or_regional_field"] is True
    assert "delivery_rel" in said["derived_fields"] and "output_rel" in said["derived_fields"]


def test_e2_el_nombre_perfusion_periferica_SI_esta_y_es_otra_cosa():
    """Honestidad de la medición anterior: `peripheral_perfusion` aparece en ocho fuentes del núcleo, y medirlo sin
    mirar daría un falso positivo. Es el observable que el caso escribe, mapeado a `arrival_delivery_ratio`: una
    entrada del escenario, nunca una cantidad que el núcleo derive."""
    said = reach.the_state_of_w4_in_the_code()["peripheral_perfusion_in_the_core_is_an_authored_arrival_observable"]
    assert len(said["files"]) == 8, said["files"]
    assert "gi_reference.py" in said["files"] and "acs_reference.py" in said["files"]
    assert said["it_is_not_a_derived_field"] is True


def test_e3_lo_que_esta_SOLO_declarado_es_la_deuda_y_la_clasifico_una_decision_docente():
    """La diferencia que este paso tiene que dejar clara: la maldistribución no está implementada **y** está
    clasificada. La decisión 6 del cierre de la Fase 2 la deja en `FUTURE_RESEARCH_DEBT`, fuera de ese alcance, así
    que promover W4 reabre una clasificación docente y no sólo añade un parámetro."""
    said = reach.the_state_of_w4_in_the_code()["the_core_declares_maldistribution_as_debt"]
    assert said["classification"] == "FUTURE_RESEARCH_DEBT"
    assert said["is_future_research_debt"] is True
    assert "maldistribution" in said["what_it_covers"]
    assert "FUTURE_RESEARCH_DEBT" in said["what_it_covers"]


def test_e4_lo_que_el_nucleo_SI_tiene_sigue_leyendo_lo_global():
    """Las dos lecturas que W4 nombró y que no cambiaron: D integra la entrega global y el relleno capilar lee el
    déficit de GASTO. Comprobado sobre las líneas de la fuente, que es lo que tocaría una promoción."""
    said = reach.the_state_of_w4_in_the_code()
    assert said["the_debt_still_integrates_global_delivery"] is True
    assert said["the_capillary_refill_still_reads_the_output_deficit"] is True


def test_e5_los_tres_candidatos_son_codigo_de_pruebas_y_ninguno_esta_elegido():
    """Control negativo de alcance: ningún módulo de aplicación del repositorio importa ninguno de los tres."""
    said = reach.the_state_of_w4_in_the_code()
    assert said["application_modules_importing_the_candidates"] == []
    assert said["the_candidates_are_test_code_only"] is True
    for candidate, declared in said["candidate_declarations"].items():
        assert declared == {"edits_the_core": False, "chosen": None, "clinically_approved": False}, candidate
    assert len(said["candidate_declarations"]) == 3


def test_e6_la_unica_entrada_distributiva_del_nucleo_escribe_el_TONO_no_la_distribucion():
    """Y por eso W4 no es redundante con P2W-1: la carga vasodilatadora multiplica el objetivo de tono, que es `T`, y
    `T` entra en la presión. Ninguna de las dos cosas reparte el flujo entre lechos."""
    said = reach.the_state_of_w4_in_the_code()["the_only_distributive_input_writes_the_tone"]
    assert said["auxiliary_state_field"] == "vasodilatory_burden"
    assert "not the distribution of the flow" in said["what_it_writes"]
    assert said["every_committed_reader_is_unset"] is True
    assert said["every_reference_course_has_zero_burden"] is True

