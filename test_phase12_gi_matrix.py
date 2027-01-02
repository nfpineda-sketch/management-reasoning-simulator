"""Las pruebas de la matriz efectiva de los 17 campos y los nueve dominios de GI (FD-P12-01).

Arnés de **sólo lectura**. No edita `clinical_core/`, el lector, `family_engine.py`, `active_order_context.py`,
`clinical_cases.py`, `validation/`, los baselines, las instantáneas, las concesiones ni ningún registro sellado. No
amplía ninguna autoridad, no elige ningún parámetro, no cambia ninguna pantalla y no escribe en ningún almacén.

La medición vive en `test_phase12_gi_matrix_analysis.py`; aquí se comprueba que dice la verdad. Cada prueba exige
una afirmación que se pueda **romper**: una celda sin procedencia, una fila de más, un control de censo que no
cuadre, un número que el documento afirme y la corrida no.
"""
from __future__ import annotations

import pathlib

import pytest

import test_phase12_gi_matrix_analysis as mx

AQUI = pathlib.Path(__file__).resolve().parent


# -- A · las filas y las columnas son las del mandato -------------------------------------------------------
def test_a1_las_filas_son_diecisiete_campos_y_nueve_dominios():
    rows = mx.the_rows()
    assert len(rows) == 26, len(rows)
    assert sum(1 for row in rows if row["kind"] == mx.FIELD_ROW) == 17
    assert sum(1 for row in rows if row["kind"] == mx.DOMAIN_ROW) == 9


def test_a2_los_diecisiete_campos_son_exactamente_los_del_laboratorio():
    """No se declaran aquí: se leen de `candidate_lab.bedside`, que es el entorno de integración."""
    from candidate_lab import bedside
    keys = tuple(row["key"] for row in mx.the_rows() if row["kind"] == mx.FIELD_ROW)
    assert keys == bedside.FIELD_KEYS, keys


def test_a3_los_nueve_dominios_son_los_del_punto_seis_en_su_orden():
    import test_gi_domain_sequence_analysis as seq
    keys = tuple(row["key"] for row in mx.the_rows() if row["kind"] == mx.DOMAIN_ROW)
    assert keys == seq.THE_NINE, keys
    assert len(keys) == 9


def test_a4_las_columnas_son_las_ocho_del_mandato_y_no_los_ocho_pasos():
    import test_gi_domain_sequence_analysis as seq
    assert len(mx.COLUMNS) == 8, mx.COLUMNS
    assert set(mx.COLUMNS).isdisjoint(set(seq.THE_EIGHT_STEPS))
    assert "PHASE9" in mx.NOT_THE_SAME_AS_THE_NINE_STEPS


def test_a5_cada_celda_de_la_matriz_nombra_su_procedencia():
    """Una celda sin procedencia es una celda declarada, que es lo que este encargo prohíbe."""
    for entry in mx.matrix()["rows"]:
        for name in mx.COLUMNS:
            cell = entry["cells"][name]
            assert isinstance(cell, dict), (entry["row"]["key"], name)
            assert cell.get("provenance"), (entry["row"]["key"], name)


def test_a6_la_compuerta_de_la_medicion_esta_verde():
    assert mx.problems() == [], mx.problems()


# -- B · el censo, con su control de fidelidad ---------------------------------------------------------------
def test_b1_el_control_del_censo_cuadra_exactamente():
    """Sumar los tres campos de la presión tiene que dar lo mismo que censar el dominio de una vez."""
    control = mx.field_census()["control_pressure_domain"]
    assert control["they_agree"], control
    assert control["sites_measured_in_one_pass"] == control["sites_from_summing_the_three_fields"]
    assert control["reads_in_one_pass"] == control["reads_from_summing"]


def test_b2_el_censo_de_los_dominios_reproduce_las_cifras_publicadas_de_la_fase_9():
    """El control de fidelidad de la reutilización: la presión, el relleno, la frecuencia y los baratos."""
    reads = mx.who_reads()
    assert reads["arterial_pressure"]["census_sites"] == 115
    assert reads["perfusion_and_capillary_refill"]["census_sites"] == 51
    assert reads["heart_rate"]["census_sites"] == 44
    assert reads["volume_and_haemoglobin"]["census_sites"] == 7
    assert reads["lactate"]["census_sites"] == 10
    assert reads["consciousness"]["census_sites"] == 67


def test_b3_ninguna_vista_le_da_hoy_el_valor_comun_a_ningun_lector():
    for key, cell in mx.who_reads().items():
        assert cell["readers_allowed_the_common_value_in_total"] == 0, key


# -- C · quién calcula y quién escribe ------------------------------------------------------------------------
def test_c1_el_nucleo_se_niega_al_gas_de_esta_familia_y_la_negativa_es_la_medicion():
    refusal = mx.core_publication()["refuses_for_this_profile"]["acid_base"]
    assert refusal and "CoreInvariantError" in refusal, refusal
    assert "acid-base" in refusal and "P2K-2" in refusal, refusal


def test_c2_las_tres_celdas_del_gas_no_se_cuentan_como_huecos_del_modelo():
    """La diferencia entre «no existe» y «se niega» es la información que le falta a quien revisa.

    *[`TD-1004`, 2026-12-31: la segunda mitad esperaba `NOT_PRODUCED_BY_THE_CORE` en CUATRO campos --`extremities`,
    `peripheral_perfusion`, `respiratory_support` y `work_of_breathing`--, que era cierto cuando se escribió esta
    matriz (P12-01) y dejó de serlo con tres avances declarados del laboratorio: P13-03 reclasificó las dos
    etiquetas de perfusión a `CORE_NUMBER_WITH_THE_LEGACY_LABEL_RULE` --el número es del núcleo y la regla es la
    del heredado--, P13-05 hizo lo mismo con la palabra del estado mental, y P14-01 llevó `respiratory_support` a
    `CORE_PRODUCES_ANOTHER_QUANTITY`, porque el núcleo sí recibe la fracción inspirada y un ajuste de soporte no
    cuenta entre los observables que gobierna. Hoy el único hueco del modelo entre los diecisiete es
    `work_of_breathing`, y su propia celda dice qué le falta. La prueba comprueba ahora la PARTICIÓN ENTERA de los
    diecisiete campos por clase, que es lo mismo que protegía y además se rompe si un campo cambia de clase en
    silencio en cualquier dirección.]*
    """
    from candidate_lab import bedside
    computes = mx.who_computes()
    for key in ("ph", "pco2_mm_hg", "bicarbonate_mmol_l"):
        assert computes[key]["core_class_in_the_lab"] == bedside.REFUSED_FOR_THIS_PROFILE, key
        assert computes[key]["core_refuses"], key
    # *[`TD-1800`, 2026-12-31: **ya no queda ninguno**. P14-03 midió que la carga respiratoria de esta familia no es
    # el canal de distrés del núcleo --que sigue vacío, sin lector y sin regla-- sino su circulación, que el núcleo
    # calcula y la tabla certificada declara `exact` contra `state.V`, así que el campo pasó a la clase de la regla
    # de etiqueta fijada. Lo que esta prueba protege se conserva y se amplía: comprueba la partición entera, y el
    # campo **conserva** el texto de qué mecanismo le falta al canal de distrés, porque su celda vuelve a «no
    # producido» cuando la palabra no viaja.]*
    assert computes["work_of_breathing"]["core_class_in_the_lab"] == (
        bedside.FROM_THE_CORE_NUMBER_BY_A_LEGACY_LABEL_RULE)
    assert computes["work_of_breathing"]["core_refuses"] is None
    assert bedside.BY_KEY["work_of_breathing"].missing, "un hueco sin decir QUÉ falta es un problema de presentación"
    assert computes["work_of_breathing"]["the_number_each_label_translates"] == (("work_of_breathing", "V"),)
    # y los otros tres ya no son huecos: cada uno está en su propia clase, que dice algo distinto
    assert computes["respiratory_support"]["core_class_in_the_lab"] == bedside.ANOTHER_QUANTITY
    for key in ("extremities", "peripheral_perfusion"):
        assert computes[key]["core_class_in_the_lab"] == bedside.FROM_THE_CORE_NUMBER_BY_A_LEGACY_LABEL_RULE, key
        assert computes[key]["the_number_each_label_translates"] == ((key, "crt_s"),), key
    # la partición entera, para que ningún campo cambie de clase sin que esta prueba lo diga
    por_clase: dict = {}
    for field in bedside.FIELDS:
        por_clase.setdefault(field.provenance, []).append(field.key)
    assert {name: tuple(sorted(keys)) for name, keys in por_clase.items()} == {
        bedside.FROM_THE_CORE: ("crt", "dbp", "hemoglobin_g_dl", "hr", "lactate_mmol_l", "map",
                                "respiratory_rate", "sbp", "spo2"),
        bedside.FROM_THE_CORE_NUMBER_BY_A_LEGACY_LABEL_RULE: ("extremities", "mental_status",
                                                              "peripheral_perfusion", "work_of_breathing"),
        bedside.ANOTHER_QUANTITY: ("respiratory_support",),
        bedside.REFUSED_FOR_THIS_PROFILE: ("bicarbonate_mmol_l", "pco2_mm_hg", "ph"),
    }, por_clase


def test_c3_solo_la_presion_tiene_concesion_y_el_laboratorio_no_tiene_sitio_donde_escribir():
    writes = mx.who_may_write()
    granted = sorted(key for key, cell in writes.items()
                     if cell["who"] == "AUTORIDAD_VIVA_DE_DESARROLLO_DE_PRESION_DE_GI")
    assert granted == ["arterial_pressure", "dbp", "map", "sbp"], granted
    for key in ("hemoglobin_g_dl", "lactate_mmol_l", "ph", "pco2_mm_hg", "bicarbonate_mmol_l"):
        assert writes[key]["who"] == "SOLO_EL_MOTOR_HEREDADO_Y_NO_HAY_SITIO_DONDE_ESCRIBIR", key
        assert writes[key]["fields_in_state_observable"] == (), key


def test_c4_la_hemoglobina_del_nucleo_viaja_por_un_canal_de_estado_y_no_por_la_vista_derivada():
    cell = mx.who_computes()["hemoglobin_g_dl"]
    assert cell["core_keys"] == ("state:hb",), cell["core_keys"]
    assert any("canal de estado" in where for where in cell["core_where"]), cell["core_where"]


def test_c5_un_dominio_toma_sus_claves_del_nucleo_de_sus_campos_y_no_de_core_fields():
    """Tomarlas de `core_fields` habría dicho que el núcleo no produce la hemoglobina. Lo produce, en un canal."""
    import test_gi_domain_sequence_analysis as seq
    assert seq.DOMAINS["volume_and_haemoglobin"]["core_fields"] == ()
    assert mx.who_computes()["volume_and_haemoglobin"]["core_keys"] == ("state:hb",)
    assert mx.who_computes()["volume_and_haemoglobin"]["verdict"] == "LOS_DOS_MOTORES"


# -- D · la compuerta de autoridad, que decide la primera cifra -----------------------------------------------
# P14-09 (`TD-1902`, mandato del 2026-12-31): CONTROL NEGATIVO DEL LINAJE REAL. Lo que afirma es que el
# nucleo comun activo NO esta certificado, y eso sigue siendo cierto bajo la vista previa de certificacion,
# que solo cambia como lo LEE una prueba sin marcar. La marca `real_core_lineage` es la adaptacion declarada
# del precedente (Enmiendas 3, 4 y 5) --ver la lectura real, nunca la previsualizada--, no una compuerta
# aflojada: bajo ella este control pasa en las dos direcciones y sigue mordiendo si la condicion se falsea.
@pytest.mark.real_core_lineage
def test_d1_la_compuerta_de_autoridad_no_se_abre_hoy():
    """*[2027-01-01, `TD-2550`: **INVERTIDA**, no borrada.]* La sonda de DESARROLLO concede desde que la octava
    quedó certificada: era la condición del linaje la que la cerraba. Lo que el nombre afirma sigue siendo cierto
    **donde importa** --en el proceso de la aplicación, que es donde vive el residente-- y es eso lo que se exige
    aquí, junto con el cambio real, declarado y no escondido."""
    gate = mx.the_authority_gate_today()
    ordinary = mx.the_authority_gate_in_an_ordinary_process()
    from test_core_stage import declared_active_status
    assert gate["granted"] is (declared_active_status() == "CERTIFIED"), gate["failing_conditions"]
    assert ordinary["granted"] is False, ordinary["conditions"]
    assert gate["the_grant_names"] == ("sbp", "dbp", "map"), gate["the_grant_names"]


# P14-09 (`TD-1902`, mandato del 2026-12-31): CONTROL NEGATIVO DEL LINAJE REAL. Lo que afirma es que el
# nucleo comun activo NO esta certificado, y eso sigue siendo cierto bajo la vista previa de certificacion,
# que solo cambia como lo LEE una prueba sin marcar. La marca `real_core_lineage` es la adaptacion declarada
# del precedente (Enmiendas 3, 4 y 5) --ver la lectura real, nunca la previsualizada--, no una compuerta
# aflojada: bajo ella este control pasa en las dos direcciones y sigue mordiendo si la condicion se falsea.
@pytest.mark.real_core_lineage
def test_d2_y_lo_unico_que_la_cierra_es_el_linaje():
    """*[2027-01-01, `TD-2550`: **INVERTIDA**, no borrada.]* El nombre guarda el pasado: la del linaje **era** la
    única condición que cerraba la sonda de desarrollo, y al cumplirse no queda ninguna. Lo que esta prueba protege
    --que se sepa exactamente qué cierra la compuerta, y que no se diga «cerrada» sin nombrar la condición-- queda
    igual de exigido y ahora sobre las dos configuraciones: con las diez banderas no falla ninguna condición, y en
    el proceso de la aplicación fallan exactamente las cuatro que la aplicación no suministra.
    """
    gate = mx.the_authority_gate_today()
    from test_core_stage import declared_active_status
    certified = declared_active_status() == "CERTIFIED"
    assert gate["failing_conditions"] == (() if certified else ("phase2_digest",)), gate["failing_conditions"]
    assert gate["conditions"]["phase2_digest"] is certified, gate["conditions"]
    assert any("not a certified member of the core lineage" in reason for reason in gate["reasons"]) is not certified
    ordinary = mx.the_authority_gate_in_an_ordinary_process()
    expected = {"approved_snapshot", "authority_flag", "environment", "explicit_development_grant"}
    if not certified:
        expected.add("phase2_digest")
    assert set(ordinary["failing_conditions"]) == expected, ordinary["failing_conditions"]
    assert ordinary["the_lineage_condition_holds_here_too"] is certified, ordinary["conditions"]


def test_d3_consultar_la_compuerta_no_enciende_ninguna_bandera():
    """La consulta construye su entorno como argumento: `os.environ` no se toca."""
    import os
    import runtime_authority as ra
    before = {name: value for name, value in os.environ.items() if name.startswith("MRS_")}
    mx.the_authority_gate_today.cache_clear()
    mx.the_authority_gate_today()
    after = {name: value for name, value in os.environ.items() if name.startswith("MRS_")}
    assert after == before, (before, after)
    assert not os.environ.get(ra.AUTHORITY_FLAG)


# P14-09 (`TD-1902`, mandato del 2026-12-31): CONTROL NEGATIVO DEL LINAJE REAL. Lo que afirma es que el
# nucleo comun activo NO esta certificado, y eso sigue siendo cierto bajo la vista previa de certificacion,
# que solo cambia como lo LEE una prueba sin marcar. La marca `real_core_lineage` es la adaptacion declarada
# del precedente (Enmiendas 3, 4 y 5) --ver la lectura real, nunca la previsualizada--, no una compuerta
# aflojada: bajo ella este control pasa en las dos direcciones y sigue mordiendo si la condicion se falsea.
@pytest.mark.real_core_lineage
def test_d4_la_cifra_de_la_sala_sigue_a_la_compuerta_y_no_a_la_concesion():
    """*[2027-01-01, `TD-2550`]* **La cifra no se movió, y eso es el hallazgo.** Lo que cambió es de dónde sale: la
    sonda de desarrollo concede desde la certificación, así que leer la cifra de allí habría dado `3 / 17` y habría
    afirmado una integración efectiva que no ocurrió --justo lo que el apartado 33 del mandato prohíbe--. Ahora la
    cifra se mide sobre los motores que el encuentro REALMENTE mostró, y la compuerta que la acompaña es la del
    proceso de la aplicación. El cómputo hipotético se declara al lado, rotulado, y **no** es la cifra.
    """
    room = mx.aggregate()["observables_the_core_effectively_governs"]["in_the_resident_room"]
    assert room["but_the_gate_is_granted_today"] is False
    assert room["count"] == 0 and room["fraction"] == "0 / 17", room
    # Medido sobre el encuentro y no sobre una compuerta: ningún campo viene del núcleo común.
    assert room["which"] == (), room["which"]
    assert "CERTIFIED_DEVELOPMENT_PRESSURE_AUTHORITY" not in room["the_engines_the_resident_saw"], room
    # Y el cómputo hipotético, que SÍ se movió, va declarado como tal y no como la cifra.
    hypothetical = room["if_the_ten_development_flags_were_set"]
    from test_core_stage import declared_active_status
    assert hypothetical["the_gate_grants"] is (declared_active_status() == "CERTIFIED"), hypothetical
    assert hypothetical["hypothetical_fraction"] == "3 / 17", hypothetical
    assert "hipotético" in hypothetical["this_is_not_effective_integration"], hypothetical


def test_d5_una_lista_de_condiciones_vacia_se_escribe_y_no_se_interpola():
    """El control del defecto de presentación que la certificación destapó (`TD-2550`).

    El generador daba por hecho que siempre quedaría al menos una condición sin cumplir e interpolaba la lista a
    secas: con la lista vacía salía un par de comillas vacías y una frase que se contradecía. Se exige aquí que la
    redacción diga que no queda ninguna, y que con condiciones siga nombrándolas una por una: si alguien volviera a
    interpolar la lista a pelo, esto se pondría rojo.
    """
    assert mx._the_conditions_or_none(()) == "**ninguna: las diez se cumplen**"
    assert mx._the_conditions_or_none(None) == "**ninguna: las diez se cumplen**"
    assert mx._the_conditions_or_none(("phase2_digest",)) == "`phase2_digest`"
    assert mx._the_conditions_or_none(("a", "b")) == "`a`, `b`"


# -- E · las órdenes contra el mecanismo ------------------------------------------------------------------------
def test_e1_cuatro_tipos_de_orden_llegan_al_mecanismo_del_nucleo_y_dos_no():
    moved = mx.quantities_moved_by_each_order()
    reach = sorted(label for label, row in moved.items() if row["reaches_the_mechanism"])
    assert reach == ["dos_unidades_de_sangre", "inhibidor_de_bomba_de_protones",
                     "oxigeno_al_40_por_ciento", "un_litro_de_cristaloide"], reach
    for label in ("norepinefrina_a_10_mcg_min", "hemostasia_endoscopica"):
        assert moved[label]["reaches_the_mechanism"] is False, label
        assert moved[label]["gaps"], label
        assert moved[label]["quantities_moved"] == (), label


def test_e2_un_hueco_de_mapeo_no_se_lee_como_una_fisiologia_que_no_responde():
    """Cero efecto con `writers_built = 0` es una orden que no llegó, no un mecanismo que no responde."""
    moved = mx.quantities_moved_by_each_order()
    assert moved["norepinefrina_a_10_mcg_min"]["writers_built"] == 0
    assert moved["dos_unidades_de_sangre"]["writers_built"] == 1
    assert moved["dos_unidades_de_sangre"]["quantities_moved"], moved["dos_unidades_de_sangre"]


def test_e3_la_saturacion_solo_la_mueve_el_oxigeno():
    moved = mx.quantities_moved_by_each_order()
    movers = sorted(label for label, row in moved.items() if "spo2" in row["quantities_moved"])
    assert movers == ["oxigeno_al_40_por_ciento"], movers


def test_e4_el_adaptador_registrado_declara_cuatro_tipos_y_el_control_lo_comprueba():
    assert mx.order_response()["the_adapter_declares_it_maps"] == ("fluid", "blood", "oxygen", "ppi")


# -- F · los dos hallazgos del encargo --------------------------------------------------------------------------
def test_f1_el_nucleo_publica_mas_de_lo_que_cualquier_parte_de_la_aplicacion_lee():
    found = mx.computed_but_not_read()
    lab = found[mx.READ_BY_THE_FACULTY_LAB]
    assert found["how_many"] > lab["how_many"], found["how_many"]
    assert lab["how_many"] + lab["how_many_not_read"] == found["how_many"]
    assert lab["how_many_not_read"] > 0


def test_f2_la_sala_lee_a_lo_sumo_el_dominio_de_la_concesion():
    import runtime_authority as ra
    room = mx.computed_but_not_read()[mx.READ_BY_THE_ROOM]
    assert set(room["reads"]) == set(ra.AUTHORITY_DOMAIN), room["reads"]


def test_f3_las_dos_lecturas_nunca_ocurren_en_el_mismo_proceso():
    """La compuerta del laboratorio rechaza un proceso que nombre una bandera de autoridad: se comprueba."""
    import candidate_lab
    environ = {candidate_lab.FLAG: "on", "MRS_PHASE3_SHADOW": "shadow_compare",
               "MRS_PHASE3_SHADOW_FAMILIES": "gi_bleed", "MRS_OFFLINE_CASES": "1",
               "MRS_PHASE3_AUTHORITY": "limited_common_authority"}
    decision = candidate_lab.decide(environ, accounts=True, role="faculty")
    assert decision["conditions"]["no_authority_flag"] is False, decision["conditions"]
    assert decision["enabled"] is False


def test_f4_las_dos_etiquetas_de_perfusion_son_las_unicas_sustituciones_silenciosas():
    """*[`TD-1004`, 2026-12-31: esta prueba exigía `silent_substitutions == ()`, y era cierto cuando se escribió,
    porque entonces el laboratorio declaraba las dos etiquetas de perfusión como cantidades que el núcleo **no**
    produce: donde no hay cantidad del núcleo no hay nada que sustituir. P13-03 midió que esa declaración era falsa
    --el relleno capilar es uno de los observables que el núcleo YA gobierna, y la etiqueta es ese número con la
    regla de corte del motor heredado-- y al reclasificarlas las dos celdas entraron, por la definición que este
    módulo mide, en la clase «el número es del heredado y nada lo dice»: la pantalla no nombra el motor (la marca
    está apagada por omisión, `test_f5`) y la tabla de comparación certificada **no las nombra**, porque compara
    números y nombra `crt_s` bajo el campo `crt`, no las dos palabras que ese número produce.

    ESTO NO ES UN DEFECTO DE ESTE CICLO NI SE REPARA AQUÍ. Lo que se reparó es una contradicción de código: el
    módulo declaraba sustitución silenciosa en `respiratory_support` mientras su propio campo
    `the_core_computes_this_quantity` decía `False` en la misma fila, porque la rama de
    `CORE_PRODUCES_ANOTHER_QUANTITY` no existía. Con esa rama puesta, `respiratory_support` sale de la lista.

    LO QUE QUEDA ES UNA DECISIÓN DOCENTE, nombrada y no tomada (`TD-1005`): si el registro de divergencia del
    NÚMERO (`crt_s`, que sí se compara y sí se escribe) cubre a las dos PALABRAS que ese número traduce por una
    regla fijada, o si cada palabra necesita su propio nombre en la tabla certificada. Mientras no se decida, la
    medición dice lo que mide y esta prueba lo fija: estas dos y ninguna más.]*

    *[`TD-1800`, 2026-12-31: son **TRES**. `work_of_breathing` entró en la misma clase y por la misma razón medida
    --P14-03: la carga respiratoria de esta familia es su circulación, que la tabla certificada del núcleo declara
    `exact` contra `state.V`, y la regla que la convierte en palabra es la del motor heredado--, así que la sala
    enseña la palabra del heredado bajo el nombre clínico de una cantidad que el núcleo **sí** calcula y nada de lo
    que se ve ni de lo que queda registrado dice de qué motor viene. **No es un defecto de este ciclo y tampoco se
    repara aquí**: es la misma decisión docente de `TD-1005`, con un tercer campo dentro, y la palabra del esfuerzo
    está además un paso más lejos del número que la tabla compara --`V`, no `crt_s`--. La prueba sigue fijando la
    lista entera, de modo que un cuarto campo que entre en silencio se sigue viendo.]*"""
    watch = mx.substitution_watch()
    assert watch["silent_substitutions"] == ("extremities", "peripheral_perfusion",
                                             "work_of_breathing"), watch["silent_substitutions"]
    # y las dos lo son por la razón dicha, no por otra: el núcleo sí calcula el número, la pantalla no nombra el
    # motor y la tabla certificada no nombra la etiqueta
    for key in watch["silent_substitutions"]:
        row = watch["per_field"][key]
        assert row["the_core_computes_this_quantity"] is True, key
        assert row["the_app_shows_a_number"] is True, key
        assert row["the_screen_names_the_engine"] is False, key
        assert row["named_in_the_certified_comparison_table"] == (), key
        assert row["the_lab_class"] == "CORE_NUMBER_WITH_THE_LEGACY_LABEL_RULE", key
    # el número que dos de las tres traducen sí está en la tabla, bajo el campo del número; el de la tercera es el
    # volumen, que la tabla también compara pero bajo su propio nombre y no bajo ningún campo del panel
    assert watch["per_field"]["crt"]["named_in_the_certified_comparison_table"] == ("crt_s",)
    from clinical_core import comparison
    assert "V_ml_eq" in {item.name for item in comparison.VARIABLES}
    assert "V_ml_eq" not in {name for row in watch["per_field"].values()
                             for name in row["named_in_the_certified_comparison_table"]}
    # y un ajuste de soporte no es una sustitución: el núcleo produce OTRA cantidad
    assert "respiratory_support" not in watch["silent_substitutions"]
    assert watch["per_field"]["respiratory_support"]["verdict"] == mx.SUBSTITUTION_NONE


def test_f5_y_lo_que_lo_impide_es_el_registro_y_no_la_pantalla():
    """La marca de procedencia está apagada por omisión: si fuera ella la que salva, esta prueba estaría mal."""
    import physiology_view as pv
    watch = mx.substitution_watch()
    assert pv.mark_mode({}) == pv.MARK_OFF
    assert pv.mode({}) == pv.MODE_OFF
    covered = watch["by_verdict"][mx.SUBSTITUTION_RECORDED]
    assert len(covered) == 10, covered
    for key in covered:
        assert watch["per_field"][key]["the_screen_names_the_engine"] is False, key
        assert watch["per_field"][key]["the_record_names_both_engines"] is True, key


def test_f6_el_registro_solo_cubre_los_puntos_de_decision_y_no_cada_minuto():
    cover = mx.substitution_watch()["the_record_only_covers_the_compared_minutes"]
    assert cover["core_minutes_in_the_measured_run"] > cover["minutes_compared_against_the_legacy_engine"]
    assert cover["minutes_compared_against_the_legacy_engine"] > 0


def test_f7_en_la_configuracion_por_omision_no_hay_nucleo_que_sustituir():
    without = mx.substitution_watch()["without_the_shadow"]
    assert without["the_shadow_session_opened"] is False, without
    assert without["core_minutes"] == 0 and without["divergence_records"] == 0, without
    assert without["verdict"] == "NO_HAY_VALOR_DEL_NUCLEO_QUE_SUSTITUIR"


def test_f8_medir_la_configuracion_por_omision_devuelve_el_entorno_como_estaba():
    import os
    before = {name: value for name, value in os.environ.items() if name.startswith("MRS_")}
    mx.default_configuration_watch.cache_clear()
    mx.default_configuration_watch()
    after = {name: value for name, value in os.environ.items() if name.startswith("MRS_")}
    assert after == before, (before, after)


# -- J · el patrón de `pump_reserve`, comprobado en la fuente de esta familia ---------------------------------
def test_j1_clinical_cases_no_menciona_la_reserva_de_bomba_ni_una_vez():
    """El dato que otra línea midió, recomprobado aquí sobre el archivo, no sobre un documento."""
    assert mx.provenance_of_the_arrival_numbers()["clinical_cases_mentions_pump_reserve"] == 0


def test_j2_el_perfil_del_adaptador_no_recibe_el_caso():
    """Estructural: todo lo que vive en el perfil es una referencia de la FAMILIA, no del paciente."""
    import inspect
    import runtime_shadow_families as fam
    firma = inspect.signature(type(fam.ADAPTERS["gi_bleed"]).profile)
    assert "case_id" not in firma.parameters and "case" not in firma.parameters, firma
    assert mx.provenance_of_the_arrival_numbers()["the_profile_takes_no_case_id"] is True


def test_j3_solo_los_signos_que_el_residente_ve_distinguen_a_los_dos_pacientes():
    origin = mx.provenance_of_the_arrival_numbers()
    assert origin["how_many_tell_them_apart"] == 10, origin["fields_that_tell_the_two_patients_apart"]
    assert set(origin["fields_that_tell_the_two_patients_apart"]) == {
        "sbp", "dbp", "hr", "spo2", "respiratory_rate", "crt_s", "lactate", "hb", "glucose", "rhythm"}


def test_j4_las_tres_capas_que_explicarian_una_respuesta_distinta_no_distinguen_nada():
    """Capa 1 (estado basal), capa 4 (deuda acumulada) y capa 7 (características individuales)."""
    layers = mx.provenance_of_the_arrival_numbers()["the_seven_layers_of_arrival"]
    for name in ("1_basal_physiological_state", "4_accumulated_debt", "7_individual_patient_characteristics"):
        assert layers[name]["fields_that_tell_the_patients_apart"] == (), (name, layers[name])
        assert layers[name]["fields_at_the_neutral_or_absent"], name


def test_j5_la_reserva_de_bomba_de_los_dos_casos_de_gi_es_el_neutro_declarado():
    """No es «0,5 del paciente» ni «1,0 del paciente»: es el neutro de la familia, y ningún caso lo declara."""
    import runtime_arrival_state as arrival
    import runtime_shadow_families as fam
    assert arrival.NEUTRAL["pump_reserve"] == 1.0
    for case in mx.CASES:
        anchors = fam.ADAPTERS["gi_bleed"].anchors(case, "midpoint")
        assert anchors.pump_reserve == arrival.NEUTRAL["pump_reserve"], case
        assert "pump_reserve" not in dict(anchors.declared), case


def test_j6_la_familia_de_referencia_no_declara_mapeo_de_arribo_certificado():
    import runtime_shadow_families as fam
    assert "gi_bleed" not in fam.CERTIFIED_ARRIVAL_MAPPINGS
    assert tuple(fam.CERTIFIED_ARRIVAL_MAPPINGS) == ("acs",), tuple(fam.CERTIFIED_ARRIVAL_MAPPINGS)
    assert mx.provenance_of_the_arrival_numbers()["gi_declares_a_certified_arrival_mapping"] is False


def test_j7_la_ruta_viva_descarta_tres_anclas_que_el_caso_si_declara():
    drops = mx.provenance_of_the_arrival_numbers()["what_the_live_route_drops"]
    for case in mx.CASES:
        fields = {item["field"] for item in drops[case]["fields_the_two_routes_disagree_on"]}
        assert {"arrival_bicarbonate", "arrival_paco2", "intrinsic_sinus_rate"} <= fields, (case, fields)
        for item in drops[case]["fields_the_two_routes_disagree_on"]:
            if item["field"] in ("arrival_bicarbonate", "arrival_paco2"):
                assert item["live_route"] == "None", (case, item)
                assert item["route_from_the_cases_own_truth"] != "None", (case, item)
        assert drops[case]["the_case_declares"]["abg_hco3"] is not None, case


def test_j8_medir_las_dos_rutas_no_declara_ningun_mapeo():
    """La medición construye la segunda ruta a mano: `CERTIFIED_ARRIVAL_MAPPINGS` no se toca."""
    import runtime_shadow_families as fam
    antes = tuple(fam.CERTIFIED_ARRIVAL_MAPPINGS)
    mx.provenance_of_the_arrival_numbers.cache_clear()
    mx.provenance_of_the_arrival_numbers()
    assert tuple(fam.CERTIFIED_ARRIVAL_MAPPINGS) == antes == ("acs",)


def test_j9_la_negativa_del_gas_es_del_perfil_y_no_del_arribo():
    """Los dos hallazgos son independientes: entregar las anclas del gas no levantaría la negativa."""
    origin = mx.provenance_of_the_arrival_numbers()
    assert origin["the_refusal_is_a_profile_matter_not_an_anchor_one"] is True
    assert all(value is None for value in origin["the_acid_base_gains_of_the_committed_profile"].values()), origin


def test_j10_el_documento_nombra_los_dos_hallazgos_con_su_fuente():
    publicado = (AQUI / mx.DOCUMENT).read_text(encoding="utf-8")
    assert "P12-H3" in publicado and "P12-H4" in publicado
    assert "`clinical_cases.py` menciona `pump_reserve` **0 veces**" in publicado
    assert "CERTIFIED_ARRIVAL_MAPPINGS" in publicado
    assert "**No** se añadió `gi_bleed` a" in publicado


# -- K · los campos del control de la fuente que el residente no ve --------------------------------------------
def test_k1_el_laboratorio_declara_veintiuno_y_los_diecisiete_son_los_primeros():
    counted = mx.the_labs_declared_fields()
    assert counted["the_mandate_names"] == 17
    assert counted["what_the_resident_sees"] == 17
    assert counted["what_the_lab_declares_in_total"] == 21
    assert counted["how_many_extra"] == 4
    assert counted["none_of_the_seventeen_is_missing"] is True


def test_k2_los_cuatro_extra_son_canales_de_estado_del_nucleo():
    counted = mx.the_labs_declared_fields()
    assert counted["they_are_all_from_the_core"] and counted["they_are_all_state_channels"]
    claves = {field["key"] for field in counted["the_source_fields_the_resident_never_sees"]}
    assert claves == {"source_shed_ml", "source_bleeding_fraction", "source_controlled_at",
                      "circulating_volume_ml"}, claves


def test_k3_el_laboratorio_lee_esos_canales_y_la_cuenta_no_los_duplica():
    found = mx.computed_but_not_read()
    lab = found[mx.READ_BY_THE_FACULTY_LAB]
    assert lab["how_many"] + lab["how_many_not_read"] == found["how_many"] == 42
    assert "V" in lab["reads"] and "blood.shed_ml" in lab["reads"]
    assert "disease.gi_haemorrhage" in lab["reads"]
    assert "disease.gi_haemorrhage" not in lab["not_read"]


def test_k4_de_los_cinco_desenlaces_del_control_de_la_fuente_el_laboratorio_ensena_uno():
    counted = mx.the_labs_declared_fields()
    assert len(counted["the_five_outcomes_of_source_control"]) == 5
    assert counted["the_only_one_the_lab_can_show"] == "SUCCESSFUL_HAEMOSTASIS"
    assert len(counted["why_the_other_four_cannot"]) == 4


# -- G · las contradicciones se señalan y no se resuelven --------------------------------------------------------
def test_g1_las_dos_contradicciones_se_senalan_con_sus_dos_fuentes():
    found = mx.contradictions()
    assert len(found) == 2, [item["id"] for item in found]
    for item in found:
        assert item["it_is_not_resolved_here"] is True, item["id"]
        for key in ("source_a", "source_b", "measured", "consequence", "the_decision_asked_for"):
            assert item[key], (item["id"], key)


def test_g2_la_primera_contradiccion_es_medida_y_no_supuesta():
    """`development_trajectory` dice que el heredado no muestra el lactato ni la hemoglobina; la corrida los tiene."""
    import development_trajectory as dt
    from clinical_core import comparison
    legacy = {variable.key: variable.legacy for variable in dt.VARIABLES}
    assert legacy["lactate"] is None and legacy["hb"] is None, legacy
    table = {variable.name: bool(variable.legacy) for variable in comparison.VARIABLES}
    assert table["lactate_mmol_l"] and table["hb_g_dl"], table
    run = mx.live_run()["per_case"][mx.CASES[0]]
    variables = {str(item["variable"]) for item in run["divergences"]}
    assert {"lactate_mmol_l", "hb_g_dl"} <= variables, sorted(variables)


def test_g3_la_segunda_contradiccion_nombra_los_tres_sitios_que_declaran_la_palabra():
    item = next(x for x in mx.contradictions() if x["id"] == "P12-C2")
    for name in ("comparison", "acs_reference", "legacy_adapter"):
        assert f"clinical_core/{name}.py::LEVEL_OF" in item["source_b"], name
    assert "C-D4" in item["source_a"]


# -- H · el documento se genera, no se escribe --------------------------------------------------------------------
# P14-09 (`TD-1902`, mandato del 2026-12-31): CONTROL NEGATIVO DEL LINAJE REAL. Lo que afirma es que el
# nucleo comun activo NO esta certificado, y eso sigue siendo cierto bajo la vista previa de certificacion,
# que solo cambia como lo LEE una prueba sin marcar. La marca `real_core_lineage` es la adaptacion declarada
# del precedente (Enmiendas 3, 4 y 5) --ver la lectura real, nunca la previsualizada--, no una compuerta
# aflojada: bajo ella este control pasa en las dos direcciones y sigue mordiendo si la condicion se falsea.
@pytest.mark.real_core_lineage
def test_h1_el_documento_publicado_es_exactamente_el_generado():
    """Como los otros documentos generados del repositorio: editarlo a mano pone esta prueba roja."""
    publicado = (AQUI / mx.DOCUMENT).read_text(encoding="utf-8")
    assert publicado == mx.render(), ("regenerar con: python3.11 -c \"import pathlib, "
                                      "test_phase12_gi_matrix_analysis as m; "
                                      "pathlib.Path(m.DOCUMENT).write_text(m.render(), encoding='utf-8')\"")


def test_h2_el_documento_dice_que_no_se_edita_a_mano_y_que_nada_se_decidio():
    publicado = (AQUI / mx.DOCUMENT).read_text(encoding="utf-8")
    assert "No editar a mano" in publicado
    assert "Ninguna decisión tomada" in publicado
    assert mx.PROPOSED in publicado


def test_h3_el_documento_trae_las_dos_tablas_con_sus_veintiseis_filas():
    publicado = (AQUI / mx.DOCUMENT).read_text(encoding="utf-8")
    for row in mx.the_rows():
        assert f"| `{row['key']}` |" in publicado, row["key"]
    assert publicado.count("| fila | 1 quién lo calcula |") == 2


def test_h4_el_documento_no_promete_lo_que_la_corrida_no_mide():
    publicado = (AQUI / mx.DOCUMENT).read_text(encoding="utf-8")
    assert "La cifra honesta de la sala es **0 / 17**" in publicado
    assert "`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`" in publicado
    for forbidden in ("CLINICALLY_VALIDATED", "validado clínicamente", "aprobado para residentes"):
        assert forbidden not in publicado, forbidden
    # *[2027-01-01, `TD-2550`]* El apartado 33 del mandato: `3 / 17` **nunca** puede aparecer como la cifra de la
    # sala. Donde aparezca, el documento tiene que decir en la misma línea que es un cómputo hipotético.
    for linea in publicado.splitlines():
        if "3 / 17" in linea:
            assert "hipotético" in linea, linea
    # Y el defecto de presentación que la certificación destapó: ni una condición vacía, ni una frase contradictoria.
    assert "condición: ``" not in publicado
    assert "le falta `` " not in publicado and "le falta ``" not in publicado
    assert "**3 / 17**, no 3 / 17" not in publicado
    assert "**0 / 17**, no 0 / 17" not in publicado


# -- I · lo que esta capa no hace ------------------------------------------------------------------------------
def test_i1_la_bandera_de_autoridad_del_tiempo_de_ejecucion_sigue_apagada():
    import runtime_shadow as rs
    assert rs.COMMON_CORE_RUNTIME_AUTHORITY is False


def test_i2_esta_capa_no_cuenta_en_el_censo_de_modulos_raiz():
    """Los dos archivos empiezan por `test_` y por tanto no entran en el censo sellado de 370."""
    modules = [path.name for path in AQUI.glob("*.py") if not path.name.startswith("test_")]
    assert len(modules) == 370, len(modules)
    assert "phase12_gi_matrix_analysis.py" not in modules


def test_i3_la_lista_de_lo_que_no_hace_viaja_con_la_medicion():
    items = mx.what_this_does_not_do()
    assert len(items) >= 8
    assert any("COMMON_CORE_RUNTIME_AUTHORITY" in item for item in items)
    assert any("clinical_core/" in item for item in items)
