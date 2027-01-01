"""P16-01: QUE MOTOR determina cada observable, cada transicion y cada consecuencia, medido por comportamiento.

Es el apartado 5 del mandato del 2027-01-01 --«comprueba mediante encuentros completos y trazabilidad de ejecucion
que motor determina cada observable, cada transicion fisiologica y cada consecuencia de las intervenciones»-- y la
octava comprobacion del apartado 26 del mandato base --«demostrar que el mecanismo heredado correspondiente dejo de
gobernar el dominio transferido»--, extendidos mas alla de la presion con el metodo que ya funciona: **el
centinela**.

Las familias de prueba, y por que son estas:

* **A · el instrumento.** Que los tres rompedores son en memoria, que `family_engine.py` sigue sellado y no nombra
  ninguno, que esta capa solo lee, y que ninguna bandera, concesion o instantanea se movio.
* **B · la autoria, minuto a minuto.** El marcador: quien escribio cada campo en cada minuto, en las DOS direcciones
  --con la capa y sin ella--, con el control positivo de que el recorrido del marcador es el encuentro limpio.
* **C · el centinela por campo.** Si el numero que el motor heredado calculo tiene CONSECUENCIAS, campo por campo.
* **D · el nucleo mudo.** El control opuesto, que es la otra mitad de la atribucion.
* **E · las consecuencias de las intervenciones**, con la reproduccion de lo ya publicado y el control del reloj sin
  ninguna orden.
* **F · los canales del laboratorio**, que no viajan en el observable.
* **G · la tabla**, que es el entregable.
* **H · la replicacion** en el segundo caso de la concesion.
* **I · lo que la cifra «de 17» no cubre.**
* **J · la norepinefrina** en esta configuracion.

**COSTE.** Este modulo abre **46 encuentros reales** por las pantallas de Streamlit, y tarda unos 18 minutos. Es una
medicion, no una suite de desarrollo: la mide UNA vez por sesion en una instalacion de modulo y todas las pruebas
leen el mismo resultado. `test_substitution_governance.py`, la etapa anterior, tarda 6,5 minutos por la misma razon.

Ninguna de estas configuraciones es validacion clinica ni educativa, y **ninguna persona docente ha revisado nada de
esto**. `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False` y ninguna prueba de aqui lo cambia: esta capa **solo mide**.
"""
from __future__ import annotations

import ast
import pathlib

import pytest

import test_engine_attribution_analysis as att

AQUI = pathlib.Path(__file__).resolve().parent
DOCUMENTO = AQUI / "docs" / "PHASE16_ENGINE_ATTRIBUTION.md"

#: Los campos del segundo caso. Es un subconjunto DECLARADO y su razon se dice: los tres del dominio transferido
#: --los unicos con un veredicto que no es el motor heredado-- mas cinco controles del motor heredado, entre ellos el
#: unico campo cuyo centinela cambia el encuentro entero. Medir los 19 en los dos casos costaria otros nueve minutos
#: y repetiria 14 veredictos que el primer caso ya fija.
REPLICATION_FIELDS = ("sbp", "dbp", "map", "hr", "crt", "spo2", "mental_status", "pulse_present")

#: Los tres campos del dominio transferido vivo, y los 16 que quedan. Se DERIVAN de la medicion, no se copian.
DOMAIN = att.DOMAIN


@pytest.fixture(scope="module")
def measured(tmp_path_factory):
    """UNA sola medicion para todo el modulo: 46 encuentros reales, medidos una vez y leidos por todas las pruebas.

    El `MonkeyPatch` es propio --no el de una prueba-- porque la medicion es de modulo; cada recorrido abre ademas su
    **propio** contexto y lo cierra, que es la reparacion que la etapa anterior dejo declarada (`TD-2603`). Al final
    se deshace entero: ninguna prueba posterior hereda nada.
    """
    patch = pytest.MonkeyPatch()
    try:
        base = tmp_path_factory.mktemp("p16")
        one, two = att.CASES
        author = att.the_authorship_map(patch, base / "a", case=one)
        sentinel = att.the_sentinel_map(patch, base / "a", fields=author["observable_keys_measured"], case=one)
        mute = att.the_core_is_mute(patch, base / "a", case=one)
        labs = att.the_lab_channel_sentinels(patch, base / "a", case=one)
        clean = att.clean_run(patch, base / "a" / "limpio", case=one)
        consequences = att.the_consequences_by_intervention(clean, sentinel, author)
        untreated = att.the_clock_with_no_intervention(patch, base / "a", case=one)
        table = att.attribution_table(author, sentinel, mute, consequences, labs, untreated)
        author2 = att.the_authorship_map(patch, base / "b", case=two)
        sentinel2 = att.the_sentinel_map(patch, base / "b", fields=REPLICATION_FIELDS, case=two)
        mute2 = att.the_core_is_mute(patch, base / "b", case=two)
        labs2 = att.the_lab_channel_sentinels(patch, base / "b", case=two)
        clean2 = att.clean_run(patch, base / "b" / "limpio", case=two)
        consequences2 = att.the_consequences_by_intervention(clean2, sentinel2, author2)
        return {
            "clean": clean, "authorship": author, "sentinel": sentinel, "mute": mute, "labs": labs,
            "consequences": consequences, "table": table,
            "published": att.reproduce_the_published_transfusion(patch, base / "a", case=one),
            "published_without_the_layer": att.the_published_sentinel_without_the_layer(patch, base / "a", case=one),
            "untreated": untreated,
            "norepinephrine": att.the_norepinephrine_probe(patch, base / "a", case=one),
            "extra": att.the_observables_the_bedside_seventeen_do_not_name(author, labs),
            "two": {"clean": clean2, "authorship": author2, "sentinel": sentinel2, "mute": mute2, "labs": labs2,
                    "consequences": consequences2,
                    "table": att.attribution_table(author2, sentinel2, mute2, consequences2, labs2)},
        }
    finally:
        patch.undo()


# == A · el instrumento =========================================================================================
def test_a1_la_bandera_global_sigue_apagada():
    """Lo primero, porque todo lo demas se mide contra esto."""
    import runtime_shadow as rs
    assert rs.COMMON_CORE_RUNTIME_AUTHORITY is False


def test_a2_el_motor_heredado_sigue_sellado_y_no_nombra_ninguno_de_los_rompedores():
    """`family_engine.py` no se edita: su fuente no nombra el centinela, ni el marcador, ni la capa, ni esta capa."""
    source = (AQUI / "family_engine.py").read_text(encoding="utf-8")
    for needle in ("SENTINEL", "MARKER", "substitution_site", "engine_attribution", "OwnedObservable",
                   att.MARKER):
        assert needle not in source, f"`family_engine.py` nombra {needle!r}"


def test_a3_esta_capa_solo_lee(): 
    """Ninguno de los dos modulos de esta capa escribe en el arbol: ni un `open(..., 'w')`, ni un `write_text`.

    Lo unico que se escribe es el directorio temporal que la propia prueba crea, y lo crea el arnes de la pagina.
    """
    # La comprobacion es por NOMBRE, no por objeto, asi que `replace` cae aunque sea el de una cadena: es el precio
    # de que `Path.replace` mueva un archivo. Por eso este modulo escribe la coma decimal con `partition` y no con
    # `str.replace`. La guarda no se afloja para que una comodidad de formato pase.
    prohibido = {"write_text", "write_bytes", "mkdir", "unlink", "rmtree", "rename", "replace"}
    for name in ("test_engine_attribution_analysis.py", "test_engine_attribution.py"):
        tree = ast.parse((AQUI / name).read_text(encoding="utf-8"), filename=name)
        for node in ast.walk(tree):
            if isinstance(node, ast.Attribute) and node.attr in prohibido:
                raise AssertionError(f"{name} llama a {node.attr}")
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "open":
                modes = [arg for arg in node.args[1:2]]
                raise AssertionError(f"{name} llama a open() {modes}")


def test_a4_el_censo_de_modulos_raiz_no_se_movio():
    """Los dos archivos de esta capa son `test_*`: el censo sigue donde estaba."""
    import test_physiology_provenance as provenance
    assert provenance.reader_census()["application_root_modules"] == 370
    for name in ("test_engine_attribution_analysis.py", "test_engine_attribution.py"):
        assert (AQUI / name).exists() and name.startswith("test_")


def test_a5_ninguna_concesion_ni_instantanea_se_movio():
    """La concesion de perfusion sigue preparada y sin permitir, y la compuerta del dominio vivo no se toco."""
    import runtime_authority as ra
    from perfusion_authority import requirements as pr
    assert ra.AUTHORITY_DOMAINS[ra.PERFUSION_DOMAIN_ID].live is False
    assert pr.status()["permits_is_still_false"] is True
    assert ra.AUTHORITY_DOMAINS[ra.PRESSURE_DOMAIN_ID].live is True
    assert tuple(ra.AUTHORITY_DOMAINS[ra.PRESSURE_DOMAIN_ID].fields) == DOMAIN


def test_a6_el_centinela_declarado_cubre_exactamente_los_observables_del_encuentro(measured):
    """Los valores del centinela se declaran a mano; que cubran el encuentro entero se MIDE."""
    keys = set(measured["authorship"]["observable_keys_measured"])
    assert keys == set(att.SENTINEL_VALUES), (sorted(keys - set(att.SENTINEL_VALUES)),
                                              sorted(set(att.SENTINEL_VALUES) - keys))
    assert len(keys) == 19


# == B · la autoria, minuto a minuto ============================================================================
def test_b1_el_recorrido_del_marcador_es_el_encuentro_limpio(measured):
    """EL CONTROL POSITIVO DEL INSTRUMENTO. Si el marcador cambiara el encuentro, no mediria el encuentro."""
    author = measured["authorship"]
    assert author["the_marker_run_is_the_clean_encounter"] is True
    inflation = author["the_marker_inflates_only_the_refusal_count"]
    assert inflation["marker"] > inflation["clean"]
    assert inflation["the_difference_is_the_markers_of_the_owned_fields"] is True, inflation


def test_b2_las_dos_direcciones_el_heredado_escribe_el_dominio_y_con_la_capa_no(measured):
    """La octava comprobacion, campo a campo: **sin** la capa el motor heredado escribe el dominio transferido en
    cada minuto; **con** ella la misma escritura no aterriza en ninguno."""
    rows = measured["authorship"]["by_field"]
    for field in DOMAIN:
        row = rows[field]
        assert row["without_the_layer"] == att.OVERWRITTEN, (field, row)
        assert row["with_the_layer"] == att.REFUSED, (field, row)
        assert row["minutes_the_legacy_surface_wrote_it"] == row["minutes_present_without_the_layer"] > 0
        assert row["minutes_the_layer_refused_the_legacy_write"] == row["minutes_present_with_the_layer"] > 0
        assert row["the_legacy_engine_stopped_writing_it"] is True
    assert set(measured["authorship"]["fields_the_legacy_engine_stopped_writing"]) == set(DOMAIN)


def test_b3_los_demas_observables_los_sigue_escribiendo_el_motor_heredado(measured):
    """El mapa REAL, no un verde: de los 19, 16 los escribe el motor heredado en los dos regimenes."""
    author = measured["authorship"]
    others = sorted(set(author["observable_keys_measured"]) - set(DOMAIN))
    assert len(others) == 16
    for field in others:
        row = author["by_field"][field]
        assert row["with_the_layer"] == att.OVERWRITTEN, (field, row)
        assert row["without_the_layer"] == att.OVERWRITTEN, (field, row)
        assert row["minutes_the_layer_refused_the_legacy_write"] == 0
        assert row["the_legacy_engine_stopped_writing_it"] is False
    assert set(author["fields_the_legacy_engine_still_writes"]) == set(others)


def test_b4_ningun_observable_queda_sin_que_nadie_lo_reescriba(measured):
    """El tercer desenlace del marcador existe y se mide; en este encuentro esta vacio, y eso se dice."""
    assert measured["authorship"]["fields_nothing_rewrites"] == ()


# == C · el centinela por campo =================================================================================
def test_c1_sobre_el_dominio_transferido_el_centinela_no_cambia_nada(measured):
    """Con la capa, el numero que el motor heredado calculo para el dominio no tiene NINGUNA consecuencia."""
    rows = measured["sentinel"]["by_field"]
    for field in DOMAIN:
        row = rows[field]
        assert row["the_sentinel_changed_the_turn_values"] is False, (field, row["sentinel_turn_values"])
        assert row["the_sentinel_changed_what_the_minute_left"] is False, field
        assert row["the_encounter_is_the_same_patient"] is True, (field, row["sentinel_shape"])
        assert row["other_fields_whose_minute_changed"] == {}, (field, row["other_fields_whose_minute_changed"])
    assert set(measured["sentinel"]["fields_whose_value_the_sentinel_did_not_change"]) == set(DOMAIN)


def test_c2_y_sin_la_capa_el_mismo_centinela_convierte_el_encuentro_en_otro_paciente(measured):
    """La otra mitad, y sin ella la primera no demuestra nada: es una propiedad de la CAPA, no del arbol."""
    out = measured["published_without_the_layer"]
    assert out["the_encounter_is_the_same_patient"] is False, out
    assert out["clean_shape"]["minutes"] != out["sentinel_shape"]["minutes"]
    assert out["clean_pressure"][-1] != out["sentinel_pressure"][-1]
    assert out["legacy_domain_writes_refused"] == {"clean": 0, "sentinel": 0}, out


def test_c3_la_traza_de_ejecucion_nombra_los_dos_sitios_y_no_los_confunde(measured):
    """La trazabilidad de ejecucion que el apartado 5 pide: quien escribio de verdad, leido del interprete."""
    clean_sites = att.refusal_sites(measured["clean"])
    assert clean_sites == ("family_engine.py::_surface",), clean_sites
    spiked = measured["sentinel"]["by_field"]["sbp"]["refusal_sites"]
    assert "family_engine.py::_surface" in spiked
    assert "test_engine_attribution_analysis.py::surface" in spiked, spiked
    assert len(spiked) == 2, spiked


def test_c4_sobre_los_demas_campos_el_centinela_si_cambia_lo_que_el_residente_lee(measured):
    """El resultado CORRECTO que hay que publicar con su cifra: 16 de 19 siguen gobernados por el motor heredado."""
    sentinel = measured["sentinel"]
    changed = set(sentinel["fields_whose_value_the_sentinel_changed"])
    assert changed == set(measured["authorship"]["observable_keys_measured"]) - set(DOMAIN)
    assert len(changed) == 16
    for field in sorted(changed):
        row = sentinel["by_field"][field]
        assert row["the_sentinel_changed_the_turn_values"] is True, field
        assert row["clean_turn_values"] != row["sentinel_turn_values"]


def test_c5_el_observable_es_una_salida_que_nadie_vuelve_a_leer_salvo_el_pulso(measured):
    """Hallazgo material: de los 16 campos del motor heredado, el centinela de **uno** solo cambia el encuentro.

    El motor heredado recalcula su observable de su propio estado en cada minuto, asi que un numero absurdo escrito
    en el observable no llega al minuto siguiente. La excepcion es `pulse_present`, que la autoridad si lee.
    """
    sentinel = measured["sentinel"]
    assert sentinel["fields_whose_sentinel_changed_the_whole_encounter"] == ("pulse_present",), (
        sentinel["fields_whose_sentinel_changed_the_whole_encounter"])
    for field in sorted(set(sentinel["by_field"]) - {"pulse_present"}):
        assert sentinel["by_field"][field]["the_encounter_is_the_same_patient"] is True, field


def test_c6_cuando_la_autoridad_se_detiene_la_presion_vuelve_al_motor_heredado(measured):
    """EL HALLAZGO MATERIAL DE ESTA ETAPA, y es una deuda: `TD-2851`.

    Un solo observable absurdo --el pulso ausente-- detiene la autoridad. En cuanto se detiene, la capa de
    sustitucion deja de rechazar y el motor heredado **vuelve a gobernar la presion en medio del encuentro**, sin que
    nada en la pantalla diga que el motor cambio. La sustitucion depende de que la autoridad siga viva.
    """
    row = measured["sentinel"]["by_field"]["pulse_present"]
    assert row["sentinel_shape"]["halted"] is True and row["clean_shape"]["halted"] is False
    assert row["sentinel_shape"]["committed"] == [] and row["clean_shape"]["committed"], row["clean_shape"]
    assert set(row["other_fields_whose_minute_changed"]) == set(DOMAIN), row["other_fields_whose_minute_changed"]
    for field in DOMAIN:
        moved = row["other_fields_whose_minute_changed"][field]
        assert moved["clean_last"] != moved["sentinel_last"], (field, moved)
    assert row["legacy_domain_writes_refused"] < att.refusals(measured["clean"]), (
        "la capa deja de rechazar en cuanto la autoridad se detiene")



def test_c7_cada_campo_del_motor_heredado_es_una_salida_independiente(measured):
    """El complemento exacto de `test_c6`, y lo que hace que la tabla se pueda leer campo a campo.

    Si el centinela de un campo moviera lo que otro campo deja, la celda de ese otro campo no seria suya. Medido: de
    los 19 campos, el centinela de **uno** --el pulso-- cambia lo que otro campo deja, y son exactamente los tres de
    la presion, porque la autoridad lee el pulso. Los otros 18 no mueven ningun campo ajeno ni ningun canal del
    laboratorio. Por eso cada fila de la tabla se sostiene en su propio brazo y no en el conjunto.
    """
    sentinel = measured["sentinel"]
    cross = sentinel["fields_whose_sentinel_changed_what_another_field_left"]
    assert set(cross) == {"pulse_present"}, cross
    assert set(cross["pulse_present"]) == set(DOMAIN), cross
    for field, row in sentinel["by_field"].items():
        assert row["lab_channels_that_changed"] == {}, (field, row["lab_channels_that_changed"])

# == D · el nucleo mudo =========================================================================================
def test_d1_sin_el_numero_del_nucleo_el_dominio_se_congela_en_la_llegada(measured):
    """El control opuesto, y su resultado NO es el que el control negativo anterior preveia.

    `docs/PHASE14_EFFECTIVE_SUBSTITUTION.md` esperaba que sin el numero del nucleo el campo quedara **ausente**. Con
    la capa puesta no queda ausente y tampoco vuelve al motor heredado --las 138 escrituras heredadas se siguen
    rechazando igual--: se **congela** en el valor con el que el paciente llego, durante los 45 minutos. Es el
    segundo modo de fallo silencioso de `TD-2851`, y es distinto del de la detencion.
    """
    mute = measured["mute"]
    assert set(mute["fields_the_mute_core_changed"]) == set(DOMAIN), mute["fields_the_mute_core_changed"]
    assert mute["fields_that_vanish_without_the_core"] == (), mute["fields_that_vanish_without_the_core"]
    assert set(mute["fields_that_freeze_at_their_arrival_value"]) == set(DOMAIN), (
        mute["fields_that_freeze_at_their_arrival_value"])
    assert mute["the_layer_stops_refusing_when_the_core_is_mute"] is False
    assert (mute["legacy_domain_writes_refused_when_the_core_is_mute"]
            == mute["legacy_domain_writes_refused_clean"]), mute
    assert mute["mute_shape"]["committed"] == []
    assert mute["mute_shape"]["halted"] is False
    assert mute["mute_shape"]["legacy_surface_calls"] == mute["clean_shape"]["legacy_surface_calls"]
    # Y el valor congelado es el de la llegada, no uno cualquiera.
    arrival = measured["clean"]["turns"][0]["observable"]
    for field in DOMAIN:
        if arrival.get(field) is not None:
            assert mute["by_field"][field]["mute_last"] == arrival[field], field


def test_d2_el_nucleo_mudo_no_cambia_ningun_otro_observable(measured):
    """La atribucion por el otro lado: los 16 campos del motor heredado no dependen del nucleo en nada."""
    mute = measured["mute"]
    for field in sorted(set(mute["by_field"]) - set(DOMAIN)):
        assert mute["by_field"][field]["muting_the_core_changed_it"] is False, field


# == E · las consecuencias de las intervenciones ================================================================
def test_e1_la_consecuencia_de_una_misma_transfusion_la_calculan_dos_motores_a_la_vez(measured):
    """El hallazgo que el encargo manda VERIFICAR, no heredar: se corre el mismo guion y se compara con el documento."""
    out = measured["published"]
    assert out["every_published_delta_reproduces"] is True, (out["fields_that_moved"], out["published"])
    for field, delta in att.PUBLISHED_TRANSFUSION["by_the_core"].items():
        assert out["fields_that_moved"][field] == delta, field
    for field, delta in att.PUBLISHED_TRANSFUSION["by_the_legacy_engine"].items():
        assert out["fields_that_moved"][field] == delta, field
    assert out["fields_that_moved_and_the_document_does_not_name"] == (), out


def test_e2_siete_de_los_diez_turnos_los_calculan_dos_motores(measured):
    """Extendido a las demas intervenciones del encuentro: la division de motores no es cosa de la transfusion."""
    consequences = measured["consequences"]
    multi = set(consequences["turns_computed_by_more_than_one_engine"])
    assert multi == {"question", "crystalloid", "oxygen", "blood", "ppi", "wait20", "source_control"}, multi
    by_engine = consequences["fields_by_the_engine_that_computes_their_consequences"]
    assert set(by_engine[att.CORE]) == set(DOMAIN), by_engine[att.CORE]
    assert set(by_engine[att.LEGACY]) and not set(by_engine[att.LEGACY]) & set(DOMAIN)
    # Y cuantas intervenciones mueven campos de los DOS motores. Medido, no supuesto: son CUATRO de las cinco, y la
    # quinta --el litro de cristaloide-- mueve en este recorrido **solo** la presion, es decir solo el nucleo. Esa
    # asimetria es el resultado y se publica asi; afirmar «todas» habria sido una afirmacion que la medicion no
    # sostiene, y la primera version de esta prueba la hacia.
    both, only_the_core, only_the_legacy = [], [], []
    for turn in consequences["by_turn"]:
        if turn["kind"] != "intervention" or not turn["observable_consequences"]:
            continue
        engines = {row["engine"] for row in turn["observable_consequences"].values()}
        (both if engines == {att.CORE, att.LEGACY} else
         only_the_core if engines == {att.CORE} else only_the_legacy).append(turn["step"])
    assert both == ["oxygen", "blood", "ppi", "source_control"], both
    assert only_the_core == ["crystalloid"], only_the_core
    assert only_the_legacy == [], only_the_legacy


def test_e3_la_via_venosa_no_mueve_ninguna_fisiologia(measured):
    """La separacion entre accion y fisiologia se declara en el guion y se COMPRUEBA aqui."""
    turn = next(row for row in measured["consequences"]["by_turn"] if row["step"] == "iv_line")
    assert turn["kind"] == "no_physiology"
    assert turn["minutes_the_clock_advanced"] == 0
    assert turn["observable_consequences"] == {} and turn["lab_consequences"] == {}


def test_e4_el_reloj_solo_mueve_casi_todo_lo_que_un_turno_parece_mover(measured):
    """El control que impide atribuirle a un farmaco lo que hizo el minuto.

    Es la limitacion propia de la tabla de consecuencias, medida en vez de declarada: el delta de un turno mezcla la
    orden con el tiempo del turno. El brazo sin ninguna intervencion dice que habria hecho el reloj solo.
    """
    out = measured["untreated"]
    assert out["common_minutes"] > 0, out
    assert set(out["fields_the_interventions_moved"]) >= set(DOMAIN), out["fields_the_interventions_moved"]
    # Y los campos que el tratamiento NO movio en ningun minuto comun quedan dichos, no escondidos.
    assert isinstance(out["fields_the_interventions_did_not_move"], tuple)


# == F · los canales del laboratorio ============================================================================
def test_f1_los_cinco_canales_del_laboratorio_los_calcula_el_motor_heredado(measured):
    """Los cinco canales que **no** viajan en el observable, cada uno con el centinela que le corresponde.

    La hemoglobina y el lactato salen de una variable que el motor heredado evoluciona, y su centinela es esa
    variable. Las tres de la gasometria no salen de ninguna: `family_engine._diagnostic` las copia **verbatim** del
    dato que el caso trae, y su centinela es ese dato, cambiado en memoria --`clinical_cases.py` no se toca--.
    """
    channels = measured["labs"]["by_channel"]
    assert set(channels) == {"hemoglobin", "lactate", "vbg"}, sorted(channels)
    for channel, row in channels.items():
        assert row["the_sentinel_changed_what_the_resident_reads"] is True, channel
        assert row["the_encounter_is_the_same_patient"] is True, channel
        assert row["the_sentinel_reached_the_screen"] is True, channel
    assert channels["vbg"]["engine_state_field"] is None
    assert channels["hemoglobin"]["engine_state_field"] == "hemoglobin"


def test_f2_la_gasometria_no_cambia_con_el_nucleo_mudo(measured):
    """El nucleo REHUSA las tres cantidades de la gasometria para este perfil, y se mide: siguen apareciendo igual."""
    mute_labs = measured["mute"]["lab_channels_when_the_core_is_mute"]
    clean_labs = measured["clean"]["turns"][-1]["labs"]
    for key in ("ph", "pco2_mm_hg", "bicarbonate_mmol_l"):
        assert mute_labs[key] == clean_labs[key] is not None, (key, mute_labs[key], clean_labs[key])


# == G · la tabla, que es el entregable =========================================================================
def test_g1_cada_celda_lleva_evidencia_de_comportamiento_y_una_sola_procedencia(measured):
    table = measured["table"]
    assert table["one_provenance_per_cell"] is True
    for row in table["rows"]:
        evidence = row["behaviour_evidence"]
        assert evidence["the_marker_with_the_layer"] in (att.REFUSED, att.OVERWRITTEN, att.SURVIVED)
        assert evidence["the_sentinel_changed_the_value"] in (True, False)
        assert evidence["muting_the_core_changed_it"] in (True, False)
        assert row["verdict_evidence"], row["observable"]
        assert not row["who_writes_the_value"].startswith("UNRESOLVED"), row


def test_g2_el_mapa_real_tres_del_nucleo_y_dieciseis_del_motor_heredado(measured):
    """El mapa, con su cifra. No es un verde y no se presenta como uno."""
    table = measured["table"]
    assert set(table["by_verdict"][att.CORE]) == set(DOMAIN)
    assert len(table["by_verdict"][att.LEGACY]) == 16
    assert table["by_verdict"][att.NOBODY] == ()
    assert table["observables"] == 24, table["observables"]
    assert len(table["rows"]) == 19 and len(table["lab_rows"]) == 5
    assert all(row["who_writes_the_value"] == att.LEGACY for row in table["lab_rows"]), table["lab_rows"]


def test_g3_el_valor_y_la_trayectoria_se_miden_aparte(measured):
    """El apartado 5 pide las dos, y se contestan con evidencias DISTINTAS: el centinela y el marcador."""
    table = measured["table"]
    for row in table["rows"]:
        minutes = row["minutes_of_the_trajectory_by_engine"]
        assert minutes[att.CORE] + minutes[att.LEGACY] == minutes["minutes_the_field_is_present"] > 0
        if row["observable"] in DOMAIN:
            assert row["who_computes_the_trajectory"] == att.CORE
            assert minutes[att.LEGACY] == 0
        else:
            assert row["who_computes_the_trajectory"] == att.LEGACY
            assert minutes[att.CORE] == 0
    assert table["the_value_and_the_trajectory_disagree_for"] == ()


def test_g4_la_tabla_no_se_apoya_en_la_vista_de_procedencia(measured):
    """La columna de la etiqueta va APARTE y rotulada: el veredicto es del comportamiento, no de la vista.

    Otra linea esta levantando el techo de lectura de `physiology_view`; esta no lo toca, y por eso la tabla tiene
    catorce campos cuyo veredicto es del motor heredado **y** que la vista tampoco podria atribuir.
    """
    import physiology_view as pv
    table = measured["table"]
    attributable = {row["observable"] for row in table["rows"] if row["what_the_provenance_view_can_attribute"]}
    assert attributable == set(pv.FIELDS) == set(DOMAIN)
    # La prueba de que las dos columnas son independientes: hay campos que la vista no atribuye y cuyo veredicto de
    # comportamiento tampoco es el nucleo, y ninguno al reves.
    for row in table["rows"] + table["lab_rows"]:
        if row["who_writes_the_value"] == att.CORE:
            assert row["what_the_provenance_view_can_attribute"] is True, row["observable"]


# == H · la replicacion en el segundo caso ======================================================================
def test_h1_el_segundo_caso_da_los_mismos_veredictos(measured):
    """Los dos casos que la concesion nombra. El subconjunto de campos esta declarado y su razon dicha."""
    two = measured["two"]
    for field in DOMAIN:
        assert two["authorship"]["by_field"][field]["with_the_layer"] == att.REFUSED, field
        assert two["authorship"]["by_field"][field]["without_the_layer"] == att.OVERWRITTEN, field
        assert two["sentinel"]["by_field"][field]["the_sentinel_changed_the_turn_values"] is False, field
    for field in sorted(set(REPLICATION_FIELDS) - set(DOMAIN)):
        assert two["authorship"]["by_field"][field]["with_the_layer"] == att.OVERWRITTEN, field
        assert two["sentinel"]["by_field"][field]["the_sentinel_changed_the_turn_values"] is True, field
    assert two["sentinel"]["fields_whose_sentinel_changed_the_whole_encounter"] == ("pulse_present",)
    assert set(two["mute"]["fields_the_mute_core_changed"]) == set(DOMAIN)


def test_h2_y_la_division_de_motores_de_la_transfusion_tambien(measured):
    """El segundo caso tiene sus propios numeros y la MISMA division: la presion el nucleo, lo demas el heredado."""
    turn = next(row for row in measured["two"]["consequences"]["by_turn"] if row["step"] == "blood")
    engines = {field: row["engine"] for field, row in turn["observable_consequences"].items()}
    assert {field for field, engine in engines.items() if engine == att.CORE} == set(DOMAIN), engines
    assert {field for field, engine in engines.items() if engine == att.LEGACY}, engines


# == I · lo que la cifra «de 17» no cubre =======================================================================
def test_i1_los_17_campos_de_la_sala_no_son_los_observables_del_encuentro(measured):
    """`TD-2850`: medido, el encuentro tiene 24 observables y la tabla de la sala nombra 17, y no son un subconjunto."""
    extra = measured["extra"]
    assert extra["the_bedside_names"] == 17
    assert extra["the_encounter_has"] == 24, extra
    assert len(extra["in_the_encounter_and_not_in_the_bedside_seventeen"]) == 7, extra
    assert len(extra["in_the_bedside_seventeen_and_not_in_the_observable"]) == 5, extra


# == J · la norepinefrina en esta configuracion =================================================================
def test_j1_la_autoridad_viva_se_detiene_ante_la_norepinefrina_en_esta_configuracion(measured):
    """`TD-2852`: medido, no supuesto. El estado aprobado de esta pagina es el de la concesion de PRESION.

    No se mueve ninguna bandera ni se concede nada para cambiarlo: se dice lo que la configuracion hace.
    """
    out = measured["norepinephrine"]
    assert out["halted"] is True, out
    assert out["halt_reason"], out


def test_g5_la_tabla_dice_ademas_si_la_intervencion_lo_mueve_o_solo_el_reloj(measured):
    """La cuarta columna del entregable, y es la que impide leer las otras tres de mas."""
    table = measured["table"]
    assert set(table["observables_the_interventions_move"]) == {
        "sbp", "dbp", "map", "hr", "crt", "spo2", "respiratory_rate", "respiratory_support"}, (
        table["observables_the_interventions_move"])
    assert len(table["observables_only_the_clock_moves"]) == 11, table["observables_only_the_clock_moves"]
    for row in table["rows"]:
        assert row["the_interventions_move_it_against_the_clock_alone"] in (True, False)
        assert isinstance(row["minutes_that_differ_from_the_clock_alone"], int)
        if row["the_interventions_move_it_against_the_clock_alone"]:
            assert row["minutes_that_differ_from_the_clock_alone"] > 0, row["observable"]
        else:
            assert row["minutes_that_differ_from_the_clock_alone"] == 0, row["observable"]


# == K · que esta medicion no deje nada puesto ==================================================================
def test_k1_la_medicion_no_deja_ninguna_bandera_puesta_en_el_proceso(measured):
    """Va la ultima a proposito: la instalacion de modulo ya corrio, y el entorno tiene que estar como estaba.

    Una medicion que dejara la bandera de sustitucion o una de la configuracion de desarrollo autorizada puesta
    cambiaria el resultado de cualquier prueba que corriera despues en el mismo proceso. El `MonkeyPatch` de la
    instalacion se deshace dentro de ella misma, y aqui se comprueba con la misma lectura que usa la etapa anterior.
    """
    import os
    import test_substitution_governance_analysis as gov
    named = gov.this_process_names()
    assert named["how_many_named"] == 0, named["named"]
    assert measured["clean"]["mode"] == "substitute", "y aun asi la medicion SI corrio con la capa puesta"
    assert os.environ.get("MRS_DEFAULT_VARIANT") is None and os.environ.get("MRS_OFFLINE_CASES") is None


# == L · que el documento publicado diga lo que la medicion midio ===============================================
def test_l1_el_documento_publicado_dice_las_cifras_medidas(measured):
    """La tabla del documento es el entregable, y sin esta guarda puede apartarse de la medicion en silencio.

    No comprueba la redaccion: comprueba que cada cifra de cabecera del documento es **la que salio de la medicion**,
    construyendo el texto que se busca desde el resultado medido y no desde un literal copiado a mano. Si una celda
    del codigo cambia y el documento no, esta prueba falla.
    """
    import pathlib
    documento = pathlib.Path(__file__).resolve().parent / "docs" / "PHASE16_ENGINE_ATTRIBUTION.md"
    assert documento.exists(), documento
    texto = documento.read_text(encoding="utf-8")

    table, extra, clean = measured["table"], measured["extra"], measured["clean"]
    mute, sentinel = measured["mute"], measured["sentinel"]
    esperado = {
        f'**{table["observables"]}** | {len(table["rows"])} en el observable + {len(table["lab_rows"])} en el laboratorio':
            "el recuento de observables",
        f'{len(table["by_verdict"][att.CORE])} observables de {table["observables"]} los gobierna el n\u00facleo':
            "la cifra del mapa",
        f'y {len(table["by_verdict"][att.LEGACY]) + len(table["lab_rows"])} el motor heredado': "su complemento",
        f'**{len(extra["in_the_encounter_and_not_in_the_bedside_seventeen"])}** | ': "los que los 17 no nombran",
        f'las {att.refusals(clean)} escrituras rechazadas': "las escrituras rechazadas del recorrido limpio",
        f'caen de {att.refusals(clean)} a **{sentinel["by_field"]["pulse_present"]["legacy_domain_writes_refused"]}**':
            "la caida de los rechazos cuando la autoridad se detiene",
        "/".join(str(mute["by_field"][f]["mute_last"]) for f in DOMAIN): "el valor congelado de la llegada",
    }
    faltan = {frase: por_que for frase, por_que in esperado.items() if frase not in texto}
    assert not faltan, faltan

    # Y los deltas publicados de la transfusion, tal como el documento los escribe (coma decimal incluida).
    def coma(valor) -> str:
        entero, punto, decimal = str(valor).partition(".")
        return f"{entero},{decimal}" if punto else entero

    movidos = measured["published"]["fields_that_moved"]
    assert movidos, "la transfusion tiene que haber movido algo"
    for field, (desde, hasta) in movidos.items():
        linea = f'| `{field}` | {coma(desde)} \u2192 {coma(hasta)} |'
        assert linea in texto, (field, linea)
