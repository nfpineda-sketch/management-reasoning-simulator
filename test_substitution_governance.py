"""La GOBERNANZA efectiva: que motor determina cada observable, y la prueba que FALLA si es sobrescritura.

Las cuatro familias de prueba, y por que son cuatro:

* **A · la cifra de la sala.** Que la configuracion por omision no entregue ningun numero del nucleo, medido en un
  encuentro real y no leido del codigo, y que la cifra de la matriz diga su configuracion.
* **B · los tres regimenes.** El mismo recorrido por omision, con la configuracion de desarrollo autorizada y con la
  capa de sustitucion. Incluye la declaracion incomoda: la ATRIBUCION sola no distingue sobrescribir de sustituir.
* **C · el centinela.** El motor heredado escribe un numero que no es el del nucleo. Con la capa el encuentro es el
  mismo paciente; sin ella el encuentro se vuelve otro. Es lo que demuestra que el heredado **dejo de gobernar**.
* **D · el observable siguiente.** Que falta para el cuarto campo, medido, y por que esta linea no puede darlo.

Ninguna de estas configuraciones es validacion clinica ni educativa, y ninguna persona docente ha revisado nada de
esto. `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False` y ninguna prueba de aqui lo cambia.
"""
from __future__ import annotations

import pathlib

import pytest

import test_substitution_governance_analysis as gov

AQUI = pathlib.Path(__file__).resolve().parent
DOCUMENTO = AQUI / "docs" / "PHASE15_EFFECTIVE_GOVERNANCE.md"


# == A · la cifra de la sala ====================================================================================
def test_a1_la_bandera_global_sigue_apagada():
    """Lo primero, porque todo lo demas se mide contra esto."""
    import runtime_shadow as rs
    assert rs.COMMON_CORE_RUNTIME_AUTHORITY is False


def test_a2_por_omision_este_proceso_no_nombra_ninguna_bandera_de_autoridad():
    named = gov.this_process_names()
    assert named["how_many_named"] == 0, named["named"]
    gate = gov.the_authority_gate_in_this_process()
    assert gate["granted"] is False, gate


def test_a3_por_omision_un_encuentro_real_no_entrega_ningun_numero_del_nucleo(monkeypatch):
    """La medicion del 3 / 17: se ejecuta el encuentro, no se lee el codigo."""
    run = gov.walk(monkeypatch, None, mode=None)
    assert run["configuration"] == gov.BY_DEFAULT
    assert run["site_in_the_session"] is False, "por omision no hay sitio de autoridad en la sesion"
    assert run["committed"] == []
    assert run["legacy_surface_calls"] > 0, "el motor heredado si corre: es el unico que calcula"
    assert gov.governed_by_the_core(run) == (), gov.engines_seen(run)
    assert gov.refusals(run) == 0
    # Y los 17 campos, uno por uno, con una sola procedencia.
    import physiology_view as pv
    for field, engines in gov.engines_seen(run).items():
        assert engines == (pv.LEGACY_ENGINE,), (field, engines)


def test_a4_la_cifra_de_la_matriz_dice_su_configuracion():
    """La cifra de la sala no se publica sin decir bajo qué configuración se midió.

    *[2027-01-01, integración]* Dos líneas de la misma jornada repararon este mismo defecto del generador por
    separado, con dos formas distintas de la misma estructura. Al integrarlas se conservó la del generador de la
    línea de la certificación, que es **más fuerte** en un punto: declara en `measured_on` que la cifra sale de
    los motores que el encuentro REALMENTE mostró, campo por campo, y no de interrogar la compuerta. Esta prueba
    se **adapta a esa forma** y sigue protegiendo exactamente lo mismo que protegía:

      1. la cifra honesta de la sala es `0 / 17`;
      2. el `3 / 17` nunca aparece sin la configuración que lo produciría; y
      3. está marcado como hipotético y no como integración efectiva.

    Lo que cambió son los NOMBRES de las claves, no lo exigido. Si el generador volviera a publicar el 3 / 17 como
    la cifra de la sala, o a omitir bajo qué configuración lo calcula, esta prueba se pone roja igual que antes.
    """
    import physiology_view as pv
    import test_phase12_gi_matrix_analysis as mx
    room = mx.aggregate()["observables_the_core_effectively_governs"]["in_the_resident_room"]

    # 1 · la cifra honesta, y que se midió sobre el encuentro y no sobre la compuerta.
    assert room["fraction"] == "0 / 17", room
    assert room["count"] == 0 and list(room["which"]) == [], room
    # *[2027-01-01, `TD-2953`: **UN** motor, no dos.] Esta línea exigía `{"LEGACY_ENGINE", "LEGACY_FAMILY_ENGINE"}`, y
    # el primero **no es un motor**: es el NOMBRE del símbolo `physiology_view.LEGACY_ENGINE`, cuyo VALOR es
    # `'LEGACY_FAMILY_ENGINE'`. El generador escribía el literal `"LEGACY_ENGINE"` --el nombre de la variable-- donde
    # iba su valor, así que la matriz publicaba el nombre y el valor del mismo motor como si fueran dos. `TD-2801` lo
    # reparó en el generador y esta prueba seguía fijando el par inventado. Lo exigido no se afloja: se exige que sea
    # **exactamente uno**, que sea el valor real, y --control negativo del defecto-- que el nombre del símbolo NO
    # vuelva a publicarse como si fuera un motor.
    vistos = set(room["the_engines_the_resident_saw"])
    assert vistos == {pv.LEGACY_ENGINE}, room
    assert len(vistos) == 1 and "LEGACY_ENGINE" not in vistos, room
    assert "campo por campo" in room["measured_on"], room["measured_on"]

    # 2 · en el proceso de la aplicación la compuerta NO concede, y se nombra lo que le falta.
    assert room["but_the_gate_is_granted_today"] is False, room
    assert set(room["failing_gate_conditions"]) == {
        "approved_snapshot", "authority_flag", "environment", "explicit_development_grant"}, room

    # 3 · el 3 / 17 viaja SIEMPRE con la configuración que lo produciría y con su rótulo de hipotético.
    hipotetico = room["if_the_ten_development_flags_were_set"]
    assert hipotetico["hypothetical_fraction"] == "3 / 17", hipotetico
    assert list(hipotetico["it_would_name"]) == ["sbp", "dbp", "map"], hipotetico
    assert hipotetico["the_gate_grants"] is True, hipotetico
    assert "hipotético" in hipotetico["this_is_not_effective_integration"], hipotetico

    # Y la compuerta interrogada con las diez banderas concede: es una configuración de proceso, no una
    # aprobación que falte. Esto es lo que hace que el 3 / 17 sea un hipotético y no un bloqueo pendiente.
    puerta = mx.the_authority_gate_today()
    assert puerta["granted"] is True and list(puerta["failing_conditions"]) == [], puerta



# == B · los tres regimenes =====================================================================================
@pytest.mark.parametrize("case", gov.CASES)
def test_b1_los_tres_regimenes_sobre_los_dos_casos(monkeypatch, tmp_path, case):
    """El mismo recorrido en las tres configuraciones, sobre **los dos** casos que la concesion nombra."""
    medido = gov.regimes(monkeypatch, tmp_path, case=case)
    assert medido[gov.BY_DEFAULT]["fraction"] == "0 / 17", medido[gov.BY_DEFAULT]
    for name in (gov.AUTHORITY_WITHOUT_THE_LAYER, gov.AUTHORITY_WITH_THE_LAYER):
        assert medido[name]["fraction"] == "3 / 17", (name, medido[name])
        assert medido[name]["committed"], (name, "la autoridad viva tiene que comprometer minutos")
    # Sin la capa NINGUNA escritura heredada se rechaza: el motor calcula y escribe el dominio igual.
    assert medido[gov.AUTHORITY_WITHOUT_THE_LAYER]["legacy_domain_writes_refused"] == 0
    assert all(v is None for v in medido[gov.AUTHORITY_WITHOUT_THE_LAYER]["verdicts"])
    # Con la capa no aterriza ninguna, y cada turno cierra con el veredicto del nucleo.
    assert medido[gov.AUTHORITY_WITH_THE_LAYER]["legacy_domain_writes_refused"] > 0
    import substitution_site as sub
    assert set(medido[gov.AUTHORITY_WITH_THE_LAYER]["verdicts"]) == {sub.CORE_GOVERNED}, \
        medido[gov.AUTHORITY_WITH_THE_LAYER]["verdicts"]
    assert sub.LEGACY_LEAKED not in set(medido[gov.AUTHORITY_WITH_THE_LAYER]["verdicts"])


def test_b2_la_atribucion_sola_no_distingue_sobrescribir_de_sustituir(monkeypatch, tmp_path):
    """DECLARACION INCOMODA, medida: `engine_of_state` da `3 / 17` en los DOS regimenes de autoridad.

    Es la razon por la que el apartado 33 del mandato existe. La atribucion lee el ancla de procedencia, y el ancla
    dice la verdad en los dos casos --la autoridad comprometio ese minuto y su valor es el que el estado tiene--;
    lo que no dice es si el motor heredado calculo y escribio ese mismo campo 38 veces antes.
    """
    medido = gov.regimes(monkeypatch, tmp_path)
    assert medido["the_attribution_alone_does_not_distinguish"] is True
    assert medido[gov.AUTHORITY_WITHOUT_THE_LAYER]["governed"] == \
        medido[gov.AUTHORITY_WITH_THE_LAYER]["governed"]
    assert "centinela" in medido["what_distinguishes_them"]


# == C · el centinela: la prueba que FALLA si lo que hay es sobrescritura =======================================
@pytest.mark.parametrize("case", gov.CASES)
def test_c1_el_heredado_dejo_de_gobernar_el_dominio_transferido(monkeypatch, tmp_path, case):
    """La octava comprobacion del mandato, por el camino del paciente y en **los dos** casos.

    El rompedor hace que el motor heredado deje en el dominio un numero que no es el del nucleo. Si el nucleo
    SUSTITUYE, ese numero no tiene consecuencia alguna y el encuentro es identico al limpio. Si solo SOBRESCRIBE,
    el mismo numero cambia el recorrido del reloj aunque la presion final se reponga.
    """
    exp = gov.the_sentinel_experiment(monkeypatch, tmp_path, case=case)
    # Con la capa: el centinela no cambio NADA. Los cuatro aspectos, por separado, para que uno que falle diga cual.
    con = exp["the_sentinel_changed_nothing"]["con_capa"]
    assert con["same_committed_minutes"] is True, exp["arms"]
    assert con["same_legacy_surface_calls"] is True, exp["arms"]
    assert con["same_points"] is True, exp["arms"]
    assert con["same_trajectory"] is True, exp["arms"]
    # Sin la capa: el MISMO centinela convierte el encuentro en otro. Es la direccion que hace que esto muerda.
    sin = exp["the_sentinel_changed_nothing"]["sin_capa"]
    assert sin["same_trajectory"] is False, "sin la capa el centinela tiene que cambiar el encuentro"
    assert sin["same_committed_minutes"] is False, exp["arms"]["sin_capa__centinela"]["trajectory"]
    assert exp["it_fails_if_it_is_an_overwrite"] is True
    assert exp["the_legacy_engine_no_longer_governs_the_domain"] is True


@pytest.mark.parametrize("case", gov.CASES)
def test_c2_la_traza_nombra_el_sitio_del_interprete_que_intento_escribir(monkeypatch, tmp_path, case):
    """La trazabilidad de ejecucion: de donde vino cada escritura rechazada, leido del interprete."""
    run = gov.walk(monkeypatch, tmp_path / "traza", mode="substitute", case=case)
    assert gov.refusals(run) > 0
    assert gov.refusal_sites(run) == ("family_engine.py::_surface",), gov.refusal_sites(run)


def test_c3_con_el_centinela_la_traza_nombra_los_DOS_sitios(monkeypatch, tmp_path):
    """Control positivo de la traza: si escribe otro sitio, la traza lo nombra y no lo confunde con el motor."""
    run = gov.walk(monkeypatch, tmp_path / "traza", mode="substitute", sentinel=True)
    sites = gov.refusal_sites(run)
    assert "family_engine.py::_surface" in sites, sites
    assert any("surface" in site and "family_engine" not in site for site in sites), sites


def test_c4_el_rompedor_del_centinela_no_edita_el_motor_sellado():
    """El centinela envuelve `_surface` en memoria. `family_engine.py` no se toca, y se comprueba."""
    fuente = (AQUI / "family_engine.py").read_text(encoding="utf-8")
    assert "SENTINEL" not in fuente
    assert "substitution_site" not in fuente
    assert "test_substitution_governance" not in fuente


# == D · el observable siguiente ================================================================================
def test_d1_el_cuarto_observable_tiene_cerrado_lo_tecnico_y_abierto_lo_humano():
    """Medido contra la capa que mide los ocho requisitos, no supuesto ni leido de un documento."""
    nxt = gov.the_next_observable()
    assert nxt["field"] == ("crt",)
    assert nxt["technical_conditions_still_open"] == (), nxt
    assert len(nxt["technical_conditions_closed_in_the_tree"]) == 4, nxt
    assert len(nxt["conditions_that_are_a_faculty_decision"]) == 4, nxt
    assert "FACULTY_APPROVED_PERFUSION_SNAPSHOT" in nxt["conditions_that_are_a_faculty_decision"]
    # Y nada se activo: la concesion sigue nombrando las ocho y `permits()` sigue en False.
    assert nxt["activation_problems_still_names"] == 8
    assert nxt["permits_is_still_false"] is True
    assert nxt["a_live_development_authority_exists"] is False


def test_d1b_la_capa_ya_es_del_DOMINIO_y_no_de_la_presion_pero_le_falta_una_derivacion():
    """Medido sobre el contrato, sin pagina y sin conceder nada: ¿serviria la capa para el dominio siguiente?

    Las dos direcciones importan. La propiedad y el rechazo SI son del dominio: sobre el relleno capilar las tres
    escrituras heredadas se rechazan igual. La derivacion de pantalla NO: conoce una sola, la media arterial, asi
    que las dos etiquetas del relleno quedarian ausentes. Es el quinto requisito tecnico que la lista de ocho no
    nombra, y ademas tampoco es una eleccion libre (`C-D4` sigue abierta).
    """
    import runtime_authority as ra
    medido = gov.would_the_layer_serve_the_next_domain()
    presion = medido["by_domain"][ra.PRESSURE_DOMAIN_ID]
    perfusion = medido["by_domain"][ra.PERFUSION_DOMAIN_ID]
    # Direccion 1: el rechazo funciona igual en los dos dominios.
    assert presion["every_legacy_write_was_refused"] is True, presion
    assert perfusion["every_legacy_write_was_refused"] is True, perfusion
    assert perfusion["fields_refused"] == ("crt", "extremities", "peripheral_perfusion"), perfusion
    # Direccion 2: la derivacion de pantalla solo cubre la presion.
    assert presion["derived_fields_the_layer_wrote_instead"] == ("map",), presion
    assert presion["derived_fields_left_absent"] == (), presion
    assert presion["the_layer_serves_this_domain"] is True
    assert perfusion["derived_fields_the_layer_wrote_instead"] == (), perfusion
    assert perfusion["derived_fields_left_absent"] == ("extremities", "peripheral_perfusion"), perfusion
    assert perfusion["the_layer_serves_this_domain"] is False
    assert "C-D4" in medido["so_what_it_would_take"]


def test_d1c_ejercitar_el_contrato_no_enciende_nada():
    """El rompedor del control: la medicion anterior no toca el entorno ni abre ningun sitio."""
    import os
    import runtime_authority as ra
    antes = {name: value for name, value in os.environ.items() if name.startswith("MRS_")}
    gov.would_the_layer_serve_the_next_domain()
    assert {name: value for name, value in os.environ.items() if name.startswith("MRS_")} == antes
    assert not os.environ.get(ra.AUTHORITY_FLAG)
    assert gov.the_next_observable()["permits_is_still_false"] is True


def test_d2_los_once_campos_sin_dominio_registrado_dicen_que_les_falta():
    resto = gov.the_observables_with_no_domain_at_all()
    assert resto["how_many"] == 11, resto
    assert set(resto["by_what_the_core_publishes"]) == {
        "COMMON_CORE_SHADOW", "CORE_NUMBER_WITH_THE_LEGACY_LABEL_RULE",
        "CORE_PRODUCES_ANOTHER_QUANTITY", "CORE_REFUSES_FOR_THIS_PROFILE"}, resto


def test_d3_un_dominio_no_registrado_se_rechaza_por_nombre():
    """Lo que impide que esto sea una ampliacion: el registro rechaza cualquier dominio que no declare."""
    import runtime_authority as ra
    for intento in (("hr",), ("spo2",), ("sbp", "crt"), ("crt", "peripheral_perfusion")):
        ok, why = ra.admissible_domain(intento)
        assert ok is False, (intento, why)
        assert why, intento
    ok, _ = ra.admissible_domain(ra.AUTHORITY_DOMAIN)
    assert ok is True


# == E · la tabla publicada =====================================================================================
def test_e1_la_tabla_tiene_los_17_campos_con_una_sola_procedencia(monkeypatch, tmp_path):
    medido = gov.regimes(monkeypatch, tmp_path)
    tabla = gov.governance_table(medido)
    assert tabla["of"] == 17
    assert tabla["one_provenance_per_value"] is True
    assert tabla["governed_by_the_core_with_the_layer"] == ("sbp", "dbp", "map"), tabla
    assert len(tabla["governed_by_the_legacy_engine"]) == 14, tabla["governed_by_the_legacy_engine"]
    assert len(tabla["the_provenance_view_cannot_attribute"]) == 14, tabla


@pytest.mark.parametrize("case", gov.CASES)
def test_e3_la_consecuencia_de_cada_intervencion_tiene_su_motor(monkeypatch, tmp_path, case):
    """El apartado 5 de la autorizacion, aparte de los observables: quien determina cada CAMBIO.

    Lo que se exige aqui es la forma, no una cifra clinica: que cada campo que se movio lleve su motor, que la
    presion la determine el nucleo y que la via venosa --accion sin fisiologia-- no mueva nada.
    """
    import physiology_view as pv
    run = gov.walk(monkeypatch, tmp_path, mode="substitute", case=case)
    cons = gov.the_consequences_of_each_intervention(run)
    assert set(cons["fields_whose_consequences_the_core_determines"]) == {"sbp", "dbp", "map"}, cons
    assert cons["fields_whose_consequences_the_legacy_engine_determines"], cons
    assert not (set(cons["fields_whose_consequences_the_core_determines"])
                & set(cons["fields_whose_consequences_the_legacy_engine_determines"])), \
        "una sola procedencia por valor"
    pasos = {paso["step"]: paso for paso in cons["steps"]}
    assert pasos["iv_line"]["minutes_the_clock_advanced"] == 0
    assert pasos["iv_line"]["fields_that_moved"] == {}, pasos["iv_line"]
    # La transfusion mueve la presion, y la mueve el nucleo.
    movidos = pasos["blood"]["fields_that_moved"]
    for field in ("sbp", "dbp", "map"):
        assert field in movidos, movidos
        assert movidos[field]["engine_that_governs_the_field"] == pv.CERTIFIED_AUTHORITY, movidos[field]
    # Y mueve ademas campos que el heredado determina: los dos motores en el mismo paciente.
    heredados = [f for f, r in movidos.items() if r["engine_that_governs_the_field"] == pv.LEGACY_ENGINE]
    assert heredados, movidos


def test_e2_el_documento_publicado_dice_lo_que_la_medicion_dice():
    publicado = DOCUMENTO.read_text(encoding="utf-8")
    assert "`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`" in publicado
    assert "0 / 17" in publicado and "3 / 17" in publicado
    for prohibido in ("CLINICALLY_VALIDATED", "validado clínicamente", "aprobado para residentes",
                      "validación clínica se" ):
        assert prohibido not in publicado, prohibido
    bajo = publicado.lower()
    for exigido in ("ninguna persona docente", "no es una validación clínica", "el piloto formal sigue pospuesto"):
        assert exigido in bajo, exigido
