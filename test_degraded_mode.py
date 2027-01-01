"""P16-DEG (`TD-2851`): los tres estados de la capa de sustitucion, DECLARADOS y comprobados en encuentros reales.

Es el cierre del silencio que `docs/PHASE16_ENGINE_ATTRIBUTION.md` §4.2 midio: la capa de sustitucion efectiva de la
presion de GI no tenia modo degradado y sus dos modos de fallo no se decian en ninguna parte. Aqui la capa declara en
cada turno cual de los estados esta en curso --la autoridad gobierna, la autoridad se detuvo, el nucleo no produjo
valor--, la procedencia del turno lo lleva, y un campo congelado deja de atribuirse al motor heredado.

QUE NO ES. **No decide que debe pasar** en ninguno de los dos modos de fallo: si el encuentro se detiene, si el
residente ve un aviso o si hay retroceso declarado al motor heredado sigue siendo **decision docente**. No es
integracion fisiologica --el apartado 33 del mandato dice que «mostrar etiquetas sin gobernar su fuente» no cuenta, y
esto ni siquiera muestra una etiqueta: cierra un silencio del registro--. No cambia lo que ve el residente, no
amplia ninguna autoridad, no elige ninguna magnitud y no toca `clinical_core/`, el lector, `family_engine.py` ni
ningun registro sellado. `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`. **Ninguna persona docente ha revisado
nada de esto y no es una validacion clinica ni educativa.**

Las familias, y por que son estas:

* **A · el instrumento.** Que los estados son constantes explicitas y exhaustivas, que esta capa solo lee y que nada
  se movio.
* **B · el control negativo, en las dos direcciones.** Con la autoridad sana el estado es «gobierna» en todos sus
  minutos y ningun turno se declara degradado; con cada rompedor puesto el estado cambia **y nombra su razon**.
* **C · el lector falso revienta.** La misma comprobacion sobre una lectura falsificada que siempre dice «gobierna»,
  y sobre una muda. Si cualquiera de las dos pasara, la prueba no probaria nada.
* **D · el modo (a)**, la autoridad se detiene.
* **E · el modo (b)**, el nucleo calla, que es el que se leia como un paciente estable.
* **F · la procedencia**, que es donde el estado tiene que poder leerse.
* **G · la ruta de produccion**, que esta etapa no puede cambiar.
* **H · la pantalla**, que no cambia.
* **I · los limites**, declarados y medidos, incluido uno que la medicion desmintio.
* **J · la replicacion** en el segundo caso de la concesion.
* **K · las cifras del documento**, construidas desde la medicion y no copiadas a mano.

**COSTE.** Este modulo abre **diez encuentros reales** por las pantallas de Streamlit --cinco brazos por caso-- y
tarda unos cuatro minutos. Se mide UNA vez en una instalacion de modulo y todas las pruebas leen el mismo resultado.
"""
from __future__ import annotations

import ast
import pathlib

import pytest

import substitution_site as sub
import test_degraded_mode_analysis as deg

AQUI = pathlib.Path(__file__).resolve().parent
DOCUMENTO = AQUI / "docs" / "PHASE16_DEGRADED_MODE.md"
DOMAIN = deg.DOMAIN


@pytest.fixture(scope="module")
def measured(tmp_path_factory):
    """UNA sola medicion para todo el modulo: los cinco brazos sobre los dos casos de la concesion.

    El `MonkeyPatch` es propio --no el de una prueba-- porque la medicion es de modulo; cada recorrido abre ademas su
    propio contexto y lo cierra, que es la reparacion que una etapa anterior dejo declarada (`TD-2603`). Al final se
    deshace entero: ninguna prueba posterior hereda nada.
    """
    patch = pytest.MonkeyPatch()
    try:
        base = tmp_path_factory.mktemp("p16deg")
        one, two = deg.CASES
        first = deg.the_declared_states(patch, base / "uno", case=one)
        return {"one": first, "two": deg.the_declared_states(patch, base / "dos", case=two),
                "modes": deg.the_two_failure_modes(first),
                "refusals": deg.the_refusals_are_no_longer_the_same_report_ten_times(first),
                "named_minute": deg.the_stop_that_names_the_minute_it_governed_until(first),
                "headline": deg.headline_numbers(first)}
    finally:
        patch.undo()


# == A · el instrumento =========================================================================================
def test_a1_la_bandera_global_sigue_apagada():
    """Lo primero, porque todo lo demas se mide contra esto."""
    import runtime_shadow as rs
    assert rs.COMMON_CORE_RUNTIME_AUTHORITY is False


def test_a2_los_estados_son_constantes_explicitas_y_exhaustivas():
    """Siete estados con nombre, tres de ellos degradados, ninguno vacio y ninguno repetido.

    *[2027-01-01, punto 7: eran seis y dos. El septimo, `NEVER_GOVERNED`, se separo de `STOPPED` al medir que en el
    brazo alcanzable la autoridad no goberno ningun minuto, de modo que no habia estado experimental que conservar.]*
    """
    said = deg.the_states_are_exhaustive_and_named()
    assert said["how_many"] == 7 and said["how_many_degraded"] == 3
    assert said["all_distinct"] and said["none_is_empty"] and said["degraded_are_states"]
    assert set(said["degraded"]) == {sub.STOPPED, sub.NEVER_GOVERNED, sub.NO_CORE_VALUE}
    assert sub.GOVERNING not in said["degraded"] and sub.NOT_INSTALLED_STATE not in said["degraded"]


def test_a3_esta_capa_solo_lee():
    """Ninguno de los dos archivos de esta capa escribe en el arbol: ni un `open(..., 'w')`, ni un `write_text`."""
    prohibido = {"write_text", "write_bytes", "mkdir", "unlink", "rmtree", "rename", "replace"}
    for name in ("test_degraded_mode_analysis.py", "test_degraded_mode.py"):
        tree = ast.parse((AQUI / name).read_text(encoding="utf-8"), filename=name)
        for node in ast.walk(tree):
            if isinstance(node, ast.Attribute) and node.attr in prohibido:
                raise AssertionError(f"{name} llama a {node.attr}")
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "open":
                raise AssertionError(f"{name} llama a open()")


def test_a4_el_censo_de_modulos_raiz_no_se_movio():
    """Los dos archivos de esta capa son `test_*`: el censo sigue donde estaba."""
    import test_physiology_provenance as provenance
    assert provenance.reader_census()["application_root_modules"] == 370
    for name in ("test_degraded_mode_analysis.py", "test_degraded_mode.py"):
        assert (AQUI / name).exists() and name.startswith("test_")


def test_a5_el_motor_heredado_y_el_lector_siguen_sellados():
    """Esta etapa no toca el motor heredado ni el lector, y su fuente no nombra nada de esta capa."""
    for name in ("family_engine.py", "family_parser.py", "active_order_context.py"):
        source = (AQUI / name).read_text(encoding="utf-8")
        for needle in ("governance_state", "degraded_turn", "substitution_site", "NO_CORE_VALUE",
                       "GOVERNS_THE_TRANSFERRED"):
            assert needle not in source, f"`{name}` nombra {needle!r}"


def test_a6_ninguna_concesion_ni_instantanea_se_movio():
    """La compuerta del dominio vivo y la concesion de perfusion siguen exactamente donde estaban."""
    import runtime_authority as ra
    from perfusion_authority import requirements as pr
    assert ra.AUTHORITY_DOMAINS[ra.PERFUSION_DOMAIN_ID].live is False
    assert pr.status()["permits_is_still_false"] is True
    assert ra.AUTHORITY_DOMAINS[ra.PRESSURE_DOMAIN_ID].live is True
    assert tuple(ra.AUTHORITY_DOMAINS[ra.PRESSURE_DOMAIN_ID].fields) == DOMAIN


def test_a7_los_rompedores_son_los_que_ya_existian(measured):
    """No se escribio ningun rompedor nuevo: el guion de diez turnos es el de la etapa anterior, y los brazos usan el
    centinela, el nucleo mudo y la orden no soportada que ya estaban medidos."""
    said = deg.scripts_used()
    assert said["the_ten_turn_script_is_the_one_of_the_previous_stage"] is True
    assert said["ten_turns"] == ("question", "labs_early", "crystalloid", "oxygen", "iv_line", "blood", "ppi",
                                 "labs_late", "wait20", "source_control")
    assert said["stop_after_governing"] == ("question", "norepinephrine", "wait10")
    import test_engine_attribution_analysis as att
    assert deg.SCRIPT is att.SCRIPT and deg.CASES is att.CASES and deg.DOMAIN is att.DOMAIN


# == B · el control negativo, en las dos direcciones ============================================================
def test_b1_con_la_autoridad_sana_el_estado_es_gobierna_en_todos_sus_minutos(measured):
    """LA PRIMERA DIRECCION. Diez turnos, diez veces «gobierna», ningun turno degradado y ningun campo sin producir."""
    healthy = measured["one"]["arms"][deg.HEALTHY]
    assert healthy["how_many_turns"] == 10
    assert set(healthy["states"]) == {sub.GOVERNING}, healthy["states"]
    assert healthy["degraded_turns"] == 0
    assert all(not turn["fields_no_engine_produced"] for turn in healthy["turns"])
    assert all(turn["governed_until"] == turn["minute"] for turn in healthy["turns"]), (
        "con la autoridad sana el ancla nombra el minuto del propio turno")


def test_b2_con_cada_rompedor_el_estado_cambia_y_nombra_su_razon(measured):
    """LA SEGUNDA DIRECCION, que es la que importa: el estado no se queda en «gobierna» con el rompedor puesto, y
    cada turno degradado dice POR QUE."""
    arms = measured["one"]["arms"]
    for name in (deg.AUTHORITY_STOPS_AT_THE_FIRST_TURN, deg.THE_CORE_IS_MUTE):
        arm = arms[name]
        assert sub.GOVERNING not in arm["states"], (name, arm["states"])
        assert arm["degraded_turns"] > 0, name
        for turn in arm["turns"]:
            if turn["degraded"]:
                assert turn["why"].strip(), (name, turn["step"])
                assert turn["state"] in sub.DEGRADED_STATES, (name, turn["step"], turn["state"])


def test_b3_la_comprobacion_entera_pasa_sobre_la_medicion_real(measured):
    """Una sola funcion contesta por los cinco brazos: si algun estado no fuera el suyo, saldria con su nombre."""
    assert deg.problems_of(measured["one"]) == []
    assert deg.problems_of(measured["two"]) == []


def test_b4_ningun_turno_con_la_capa_puesta_se_queda_sin_estado(measured):
    """Un silencio seria el defecto otra vez: todos los turnos de los cuatro brazos con capa declaran uno."""
    for case in ("one", "two"):
        said = deg.every_turn_declares_a_state(measured[case])
        assert said["every_turn_declares_one"] is True, said["turns_without_a_state"]
        assert said["turns_measured"] >= 22, said


# == C · el lector falso revienta ===============================================================================
def test_c1_un_lector_que_siempre_dice_gobierna_revienta_la_comprobacion(measured):
    """EL CONTROL NEGATIVO DEL INSTRUMENTO. Si la comprobacion aceptara una etiqueta puesta a mano, no probaria nada."""
    liar = deg.a_reader_that_always_says_it_governs(measured["one"])
    problems = deg.problems_of(liar)
    assert problems, "un lector que siempre dice «gobierna» tiene que salir con problemas"
    broken = deg.which_arms_a_liar_breaks(measured["one"], liar)
    assert deg.AUTHORITY_STOPS_AT_THE_FIRST_TURN in broken and deg.THE_CORE_IS_MUTE in broken, broken
    assert deg.HEALTHY not in broken, "el brazo sano ya dice «gobierna»: la mentira no lo cambia, y eso es correcto"
    assert any(deg.AUTHORITY_STOPS_AT_THE_FIRST_TURN in problem for problem in problems)
    assert any(deg.THE_CORE_IS_MUTE in problem for problem in problems)


def test_c2_un_lector_mudo_tambien_revienta(measured):
    """El silencio de antes de `TD-2851` no pasa: un turno sin estado no se lee como «gobierna»."""
    silent = deg.a_reader_that_never_says_anything(measured["one"])
    problems = deg.problems_of(silent)
    assert problems, "un lector que no dice nada tiene que salir con problemas"
    assert any(deg.HEALTHY in problem for problem in problems), problems[:3]


def test_c3_la_falsificacion_es_de_la_LECTURA_y_no_de_la_medicion(measured):
    """La lectura falsificada conserva la medicion: los minutos, el reloj y la presion son los mismos."""
    liar = deg.a_reader_that_always_says_it_governs(measured["one"])
    for name in deg.ARMS:
        real, fake = measured["one"]["arms"][name], liar["arms"][name]
        assert [turn["minute"] for turn in real["turns"]] == [turn["minute"] for turn in fake["turns"]]
        assert [turn["domain"] for turn in real["turns"]] == [turn["domain"] for turn in fake["turns"]]
        assert real["committed"] == fake["committed"] and real["halt_reason"] == fake["halt_reason"]


# == D · el modo (a): la autoridad se detiene ====================================================================
def test_d1_la_autoridad_se_detiene_y_el_estado_lo_dice_turno_a_turno(measured):
    """Nueve de los diez turnos declaran que la autoridad se detuvo, y el primero que nadie produjo valor.

    *[2027-01-01, punto 7: los nueve declaran `NEVER_GOVERNED` y no `STOPPED`. Lo decide el ultimo aserto de esta
    misma prueba, que ya estaba aqui antes del cambio: `committed == []`. La autoridad no comprometio ningun minuto,
    asi que no hay estado experimental que conservar, y pausar el dominio congelaria la LLEGADA del caso durante los
    45 minutos del encuentro --medido: 88/54/65--, que es lo que el punto 7 prohibe presentar como estabilidad.]*
    """
    arm = measured["one"]["arms"][deg.AUTHORITY_STOPS_AT_THE_FIRST_TURN]
    assert arm["states"][0] == sub.NO_CORE_VALUE, arm["states"]
    assert set(arm["states"][1:]) == {sub.NEVER_GOVERNED}, arm["states"]
    assert arm["degraded_turns"] == 10
    assert arm["halt_reason"] == "VALIDATION_REFUSED: ['no_legacy_arrest']", arm["halt_reason"]
    assert arm["committed"] == [], "la autoridad no comprometio ningun minuto en este brazo"


def test_d2_el_estado_detenido_nombra_la_razon_de_la_autoridad(measured):
    """La razon de la detencion viaja en el estado, no sólo en el sitio: quien lee el turno la tiene delante."""
    arm = measured["one"]["arms"][deg.AUTHORITY_STOPS_AT_THE_FIRST_TURN]
    for turn in arm["turns"][1:]:
        assert sub.SITE_HALTED in turn["why"] or "no_legacy_arrest" in turn["why"], (turn["step"], turn["why"])
        assert "motor heredado" in turn["why"], (turn["step"], turn["why"])


def test_d3_el_residente_lee_otra_presion_y_el_encuentro_no_se_detiene(measured):
    """La evidencia que la decision docente pendiente necesita: que cambia de verdad cuando la autoridad se detiene."""
    said = measured["modes"]["a_the_authority_stops"]
    assert said["the_encounter_stopped"] is False, "el encuentro sigue, y es parte del problema"
    assert said["the_domain_the_resident_reads_at_the_end"] != said["the_same_domain_with_a_healthy_authority"]
    assert said["the_domain_the_resident_reads_at_the_end"] == {"sbp": 104, "dbp": 63, "map": 77}
    assert said["the_same_domain_with_a_healthy_authority"] == {"sbp": 114, "dbp": 70, "map": 85}
    assert said["with_a_healthy_authority"] == 138


def test_d4_las_escrituras_rechazadas_ya_no_son_el_mismo_informe_diez_veces(measured):
    """La cifra publicada «138 -> 60» era el informe de UN turno contado diez veces. Medido aqui sobre el arbol de hoy:
    cada turno publica el suyo, el primero es el unico que rechaza algo y el total es el suyo."""
    said = measured["refusals"]
    assert said["only_the_first_turn_refused_anything"] is True, said["legacy_writes_refused_per_turn"]
    assert said["legacy_writes_refused_per_turn"] == [6] + [0] * 9, said["legacy_writes_refused_per_turn"]
    assert said["the_total_is_the_first_turns_own_count"] is True
    assert said["the_published_figure_was_that_count_times_the_turns"] == 60
    assert said["the_domain_is_owned_only_while_the_layer_is_installed"] is True


def test_d5_una_detencion_posterior_a_un_compromiso_nombra_el_minuto_que_goberno(measured):
    """La frase «dejo de gobernar en el minuto N» es leible: la capa lo saca del ancla que el compromiso real dejo."""
    said = measured["named_minute"]
    assert said["the_anchor_verifies"] == [], said["the_anchor_verifies"]
    assert said["with_an_anchor"]["state"] == sub.STOPPED
    assert said["with_an_anchor"]["governed_until"] == said[
        "the_point_and_the_minute_come_from_the_measurement"]["minute"]
    assert str(said["with_an_anchor"]["governed_until"]) in said["with_an_anchor"]["why"]
    assert said["without_an_anchor"]["governed_until"] is None
    assert said["the_two_stops_are_told_apart"] is True
    assert said["with_an_anchor"]["degraded"] is True and said["without_an_anchor"]["degraded"] is True


# == E · el modo (b): el nucleo calla ===========================================================================
def test_e1_el_nucleo_calla_y_el_estado_lo_dice_en_los_minutos_que_pasaron(measured):
    """Nueve turnos sin valor del nucleo y uno en el que ningun minuto paso: el reloj los separa."""
    arm = measured["one"]["arms"][deg.THE_CORE_IS_MUTE]
    said = measured["modes"]["b_the_core_is_mute"]
    assert said["turns_declared_without_a_core_value"] == 9
    assert said["turns_in_which_no_minute_was_due"] == 1
    assert said["of_how_many_turns"] == 10 and arm["degraded_turns"] == 9
    sin_avance = [turn for turn in arm["turns"] if turn["state"] == sub.NO_MINUTE_DUE]
    assert [turn["step"] for turn in sin_avance] == ["iv_line"], [turn["step"] for turn in sin_avance]


def test_e2_el_campo_se_congela_y_no_es_una_medicion_de_ese_minuto(measured):
    """Lo que `TD-2851` llamo «peor que ausente»: queda QUIETO. Ahora queda quieto **y dicho**."""
    said = measured["modes"]["b_the_core_is_mute"]
    assert said["the_field_is_frozen"] is True
    assert said["minutes_the_authority_committed"] == []
    assert said["the_encounter_stopped"] is False
    assert said["the_domain_the_resident_reads_at_the_end"] == {"sbp": 88, "dbp": 54, "map": 65}
    assert said["the_fields_no_engine_produced"] == sorted(DOMAIN)


def test_e3_la_capa_no_deja_de_rechazar_cuando_el_nucleo_calla(measured):
    """Es lo que distingue este modo del otro, y sigue siendo cierto: las mismas escrituras heredadas se rechazan."""
    said = measured["modes"]["b_the_core_is_mute"]
    assert said["legacy_writes_refused_total"] == said["with_a_healthy_authority"] == 138


def test_e4_el_valor_congelado_viene_marcado_como_no_producido_por_nadie(measured):
    """El punto 3 del encargo, en el REGISTRO: la procedencia de los tres campos deja de nombrar al motor heredado."""
    import physiology_view as pv
    arm = measured["one"]["arms"][deg.THE_CORE_IS_MUTE]
    marcados = [turn for turn in arm["turns"] if turn["state"] == sub.NO_CORE_VALUE]
    assert len(marcados) == 9
    for turn in marcados:
        assert tuple(turn["fields_no_engine_produced"]) == tuple(sorted(DOMAIN)), turn["step"]
        for field in DOMAIN:
            assert turn["view_verdict"][field] == pv.PRODUCED_BY_NO_ENGINE, (turn["step"], field)
            assert turn["view_verdict"][field] != pv.GOVERNED_BY_THE_LEGACY_ENGINE


# == F · la procedencia, que es donde el estado tiene que poder leerse ===========================================
def test_f1_la_vista_lee_el_estado_del_mismo_informe():
    """`physiology_view` lo lee por clave, sin importar la capa, y un informe sin el campo se lee como «no lo dice»."""
    import physiology_view as pv
    assert pv.turn_governance_state(None)["state"] is None
    assert pv.turn_governance_state({})["state"] is None
    assert pv.turn_governance_state({"ownership": {}})["degraded"] is None, (
        "un informe de antes de `TD-2851` no se rellena con la respuesta buena")
    leido = pv.turn_governance_state({"governance_state": sub.NO_CORE_VALUE, "governance_why": "porque si",
                                      "degraded": True, "last_minute_the_authority_governed": 12,
                                      "fields_no_engine_produced_in_this_minute": ["sbp"]})
    assert leido == {"state": sub.NO_CORE_VALUE, "why": "porque si", "degraded": True,
                     "last_minute_the_authority_governed": 12,
                     "fields_no_engine_produced_in_this_minute": ("sbp",)}


def test_f2_la_vista_solo_cambia_su_veredicto_en_el_estado_que_lo_justifica(measured):
    """Ni un campo de mas: con la autoridad sana, con la capa apagada y en el turno sin avance la vista contesta lo
    mismo que contestaba."""
    import physiology_view as pv
    arms = measured["one"]["arms"]
    for turn in arms[deg.HEALTHY]["turns"] + arms[deg.THE_LAYER_IS_OFF]["turns"]:
        for field in DOMAIN:
            assert turn["view_verdict"][field] == pv.GOVERNED_BY_A_CERTIFIED_AUTHORITY, (turn["step"], field)
    sin_avance = [turn for turn in arms[deg.THE_CORE_IS_MUTE]["turns"] if turn["state"] == sub.NO_MINUTE_DUE]
    for turn in sin_avance:
        for field in DOMAIN:
            assert turn["view_verdict"][field] != pv.PRODUCED_BY_NO_ENGINE, (
                "un turno en el que ningun minuto paso no lleva la marca: no habia valor que producir")


def test_f3_el_estado_detenido_no_le_pone_la_marca_a_ningun_campo(measured):
    """Cuando la autoridad se detiene el valor SI lo produjo el motor heredado: la marca no se reparte de mas."""
    import physiology_view as pv
    arm = measured["one"]["arms"][deg.AUTHORITY_STOPS_AT_THE_FIRST_TURN]
    for turn in arm["turns"]:
        if turn["state"] != sub.NEVER_GOVERNED:                   # punto 7: este brazo nunca goberno un minuto
            continue
        assert not turn["fields_no_engine_produced"], turn["step"]
        for field in DOMAIN:
            assert turn["view_verdict"][field] == pv.GOVERNED_BY_THE_LEGACY_ENGINE, (turn["step"], field)


# == P7 · la semantica que el punto 7 del mandato resuelve ======================================================
def test_p7_1_la_pausa_conserva_el_dominio_que_la_autoridad_goberno(measured):
    """*[2027-01-01, punto 7]* «Conserva el estado y pausa la evolucion experimental afectada».

    Las dos mitades, y la segunda es la que impide que esto sea «revertir siempre»:
      - donde la autoridad GOBERNO, el dominio queda con lo que ella goberno y la escritura del motor heredado se
        retira, una por una y nombrada en el registro;
      - donde NO goberno, no se pausa nada y lo que el motor heredado escribio se queda.
    """
    said = deg.the_pause_preserves_the_domain_it_governed(measured["one"])
    gobernó = said["governed_then_stopped"]
    assert gobernó["state"] == sub.STOPPED, gobernó["state"]
    assert gobernó["it_is_what_the_authority_governed"] is True, gobernó["domain_at_close"]
    assert gobernó["it_is_what_the_legacy_engine_wrote"] is False, gobernó["domain_at_close"]
    assert sorted(gobernó["paused_fields"]) == said["fields"], gobernó["paused_fields"]
    assert len(gobernó["legacy_writes_undone"]) == len(said["fields"]), gobernó["legacy_writes_undone"]
    for item in gobernó["legacy_writes_undone"]:
        assert item["restored_to"] == said["the_point_comes_from_the_measurement"][item["field"]], item

    nunca = said["never_governed"]
    assert nunca["state"] == sub.NEVER_GOVERNED, nunca["state"]
    assert nunca["it_is_what_the_legacy_engine_wrote"] is True, nunca["domain_at_close"]
    assert nunca["paused_fields"] == [] and nunca["legacy_writes_undone"] == []
    assert said["the_pause_applies_only_where_the_authority_governed"] is True


def test_p7_2_ninguno_de_los_dos_se_presenta_como_un_hallazgo_clinico(measured):
    """*[2027-01-01, punto 7]* «Distingue muerte, paro o deterioro fisiologico genuino de un fallo tecnico»."""
    said = deg.the_pause_preserves_the_domain_it_governed(measured["one"])
    assert said["and_it_is_never_called_a_clinical_finding"] is True
    # y el motivo se dice, en los dos: el punto 7 exige indicarlo explicitamente
    assert "pausa" in said["governed_then_stopped"]["why"], said["governed_then_stopped"]["why"]
    assert "no hay estado experimental que conservar" in said["never_governed"]["why"], said["never_governed"]["why"]
    # el estado sano NO es un fallo tecnico: si lo fuera, el campo no distinguiria nada
    healthy = measured["one"]["arms"][deg.HEALTHY]["turns"][-1]
    assert healthy["state"] == sub.GOVERNING, healthy["state"]


def test_p7_3_la_pausa_no_existe_fuera_del_estado_que_la_justifica():
    """Sin bandera no se pausa, no se lee el almacen y no se toca un solo campo: la produccion cuesta lo que costaba."""
    observable = {"sbp": 100, "dbp": 60, "map": 73}
    store = {"state": {"observable": observable}}
    turn = sub._NoSubstitution(None, "probe", store=store, port=None)
    assert turn.governance_state == sub.NOT_INSTALLED_STATE
    with turn:
        observable["sbp"] = 77                                       # el motor heredado, haciendo su trabajo
    assert observable["sbp"] == 77, "sin capa la pausa no puede tocar nada"
    assert turn.paused_fields == () and turn.paused_writes == ()
    assert turn.report()["this_is"] == sub.A_GENUINE_PHYSIOLOGICAL_COURSE


# == G · la ruta de produccion ==================================================================================
def test_g1_con_la_bandera_apagada_no_se_publica_nada_y_el_turno_es_el_de_siempre(monkeypatch):
    """La otra direccion: publicar la procedencia de un turno degradado no puede volverse una escritura por turno."""
    monkeypatch.delenv(sub.FLAG, raising=False)
    said = deg.the_production_path_is_untouched()
    assert said["authority_turn_is_not_wrapped"] is True
    assert said["nothing_was_published"] is True
    assert said["the_state_it_declares"] == sub.NOT_INSTALLED_STATE
    assert said["it_is_not_degraded"] is True
    assert said["the_reason"] == sub.NO_FLAG


def test_g2_el_brazo_sin_capa_no_declara_ningun_estado(measured):
    """Y en un encuentro real con la bandera apagada no hay informe de turno en absoluto."""
    for case in ("one", "two"):
        arm = measured[case]["arms"][deg.THE_LAYER_IS_OFF]
        assert set(arm["states"]) == {None}, arm["states"]
        assert arm["degraded_turns"] == 0
        assert arm["legacy_writes_refused_total"] == 0
        assert all(turn["owned"] is False for turn in arm["turns"])


def test_g3_un_turno_no_degradado_sin_capa_no_toca_el_almacen():
    """`degraded_turn` corta en la bandera: la ruta de produccion no consulta el sitio ni el ancla."""
    class _ExplodingStore(dict):
        def get(self, *args, **kwargs):                              # pragma: no cover - no debe llamarse
            raise AssertionError("la ruta de produccion consulto el almacen")

    turn = sub._NoSubstitution(sub.Ownership(sub.MODE_OFF, "", (), (), "", "", sub.NO_FLAG), "probe",
                               store=_ExplodingStore(), port=None)
    assert turn.governance_state == sub.NOT_INSTALLED_STATE
    assert sub.degraded_turn(turn) is False


# == H · la pantalla ============================================================================================
def test_h1_ninguna_pantalla_nombra_el_estado_ni_esta_capa(measured):
    """El estado va en el registro y en la procedencia: ni una etiqueta nueva en lo que el residente puede leer."""
    for case in ("one", "two"):
        for name, arm in measured[case]["arms"].items():
            assert arm["the_screen_names_no_state"] is True, (case, name)
            assert arm["the_screen_names_no_word_of_this_layer"] is True, (case, name)


# == I · los limites, medidos ===================================================================================
def test_i1_la_detencion_despues_de_gobernar_no_es_alcanzable_por_la_pagina(measured):
    """UNA PREMISA QUE LA MEDICION DESMINTIO. La unica detencion posterior a un compromiso real que esta
    configuracion permite --la orden no soportada de `TD-2852`-- **termina el encuentro**, de modo que no hay ningun
    turno posterior que pueda declarar `STOPPED`. Se dice en vez de fabricarse."""
    arm = measured["one"]["arms"][deg.AUTHORITY_STOPS_AFTER_GOVERNING]
    said = measured["modes"]["a_stopped_after_governing"]
    assert said["halt_reason"] == "UNSUPPORTED_AUTHORITY_ACTION: ['norepinephrine']", said["halt_reason"]
    assert said["minutes_the_authority_committed"] == [2]
    assert said["the_encounter_stopped"] is True and said["broke_at"] == "wait10"
    assert set(arm["states"]) == {sub.GOVERNING}, arm["states"]
    assert arm["degraded_turns"] == 0
    assert said["the_minute_it_governed_until"] == [2, 2]


def test_i2_el_turno_que_no_mueve_el_reloj_no_se_declara_degradado(measured):
    """El otro limite: la marca sólo cubre los minutos que pasaron. Un turno sin avance no tiene valor que producir,
    y que su numero tampoco lo produjera nadie no se dice aqui. Queda declarado."""
    arms = measured["one"]["arms"]
    sin_avance = [turn for turn in arms[deg.THE_CORE_IS_MUTE]["turns"] if turn["state"] == sub.NO_MINUTE_DUE]
    assert sin_avance and all(turn["degraded"] is False for turn in sin_avance)
    assert all(not turn["fields_no_engine_produced"] for turn in sin_avance)


def test_i3_un_dominio_y_dos_casos(measured):
    """El alcance declarado: el unico dominio con autoridad viva y los dos casos que la concesion nombra."""
    assert deg.CASES == ("gi_bleed_57m", "gi_bleed_72f")
    assert measured["one"]["case"] == deg.CASES[0] and measured["two"]["case"] == deg.CASES[1]
    assert DOMAIN == ("sbp", "dbp", "map")


# == J · la replicacion en el segundo caso ======================================================================
def test_j1_los_tres_estados_replican_en_el_segundo_caso(measured):
    """Los numeros son del paciente y por eso son otros; el patron de estados es el mismo."""
    uno, dos = measured["one"]["arms"], measured["two"]["arms"]
    assert set(dos[deg.HEALTHY]["states"]) == {sub.GOVERNING} and dos[deg.HEALTHY]["degraded_turns"] == 0
    assert dos[deg.AUTHORITY_STOPS_AT_THE_FIRST_TURN]["states"] == uno[
        deg.AUTHORITY_STOPS_AT_THE_FIRST_TURN]["states"]
    assert dos[deg.THE_CORE_IS_MUTE]["states"] == uno[deg.THE_CORE_IS_MUTE]["states"]
    assert set(dos[deg.THE_LAYER_IS_OFF]["states"]) == {None}


def test_j2_el_segundo_caso_se_congela_en_SU_llegada(measured):
    """El campo congelado es el del paciente, no el del primer caso: la marca no arrastra ningun numero."""
    dos = measured["two"]["arms"][deg.THE_CORE_IS_MUTE]
    modes = deg.the_two_failure_modes(measured["two"])["b_the_core_is_mute"]
    assert modes["the_field_is_frozen"] is True
    assert modes["the_fields_no_engine_produced"] == sorted(DOMAIN)
    primero = measured["one"]["arms"][deg.THE_CORE_IS_MUTE]["turns"][-1]["domain"]
    assert dos["turns"][-1]["domain"] != primero, (dos["turns"][-1]["domain"], primero)


# == K · las cifras del documento ===============================================================================
def test_k1_cada_cifra_de_cabecera_del_documento_es_la_que_salio_de_la_medicion(measured):
    """Construidas desde el resultado medido, no desde un literal copiado a mano: si una celda del codigo cambia y el
    documento no, esta prueba falla."""
    assert DOCUMENTO.exists(), DOCUMENTO
    texto = DOCUMENTO.read_text(encoding="utf-8")
    cifras = measured["headline"]
    assert cifras == {"healthy_turns": 10, "healthy_governing_turns": 10, "healthy_degraded_turns": 0,
                      # *[2027-01-01, punto 7: eran 9 `STOPPED`. Ahora son 0 `STOPPED` y 9 `NEVER_GOVERNED`,
                      # porque la autoridad no goberno ningun minuto en este brazo y ahi no se pausa nada.]*
                      "stopped_turns": 0, "never_governed_turns": 9,
                      "stopped_of": 10, "mute_no_core_value_turns": 9,
                      "mute_no_minute_due_turns": 1, "mute_of": 10,
                      "fields_no_engine_produced": ("dbp", "map", "sbp"),
                      "layer_off_turns": 10, "layer_off_degraded_turns": 0,
                      "governed_until_in_the_stop_arm": (2, 2)}, cifras
    for frase in (f"**{cifras['healthy_governing_turns']} / {cifras['healthy_turns']}**",
                  f"**{cifras['never_governed_turns']} de {cifras['stopped_of']}**",
                  f"**{cifras['mute_no_core_value_turns']} de {cifras['mute_of']}**",
                  "138", "60", "104/63", "114/70", "88/54/65"):
        assert frase in texto, frase


def test_k2_el_documento_dice_lo_que_NO_se_decide(measured):
    """La decision docente pendiente viaja en el documento con su medicion al lado, que es el encargo."""
    texto = DOCUMENTO.read_text(encoding="utf-8")
    for frase in ("decisión docente", "no decide qué debe pasar", "COMMON_CORE_RUNTIME_AUTHORITY", "TD-2851"):
        assert frase in texto, frase
    said = measured["modes"]["what_is_still_a_faculty_decision"]
    assert "retroceso" in said and "aviso" in said and "detiene" in said
