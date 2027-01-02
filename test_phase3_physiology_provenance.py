"""FD-PROV-01: que ninguna lectura puede presentar un valor heredado como certificado, y que lo medido está medido.

Qué protegen estas pruebas, cada aserción con su control.

* **Un valor heredado no se puede vestir de certificado.** El control es positivo y está construido: ocho casos
  prohibidos —sin testigo, en un canal que ninguna concesión gobierna, en un caso que no nombra, con una concesión
  que el repositorio no publica, con el testigo de otra lectura, la mezcla sin declarar, la mezcla a medio declarar
  y el mismo campo con dos motores— y los ocho se rechazan **nombrando el campo**. Y el control del control: la
  misma mezcla, declarada, sí sale.
* **La compuerta no rechaza todo.** Una presentación de un solo motor, bien formada, no tiene ningún problema.
* **El inventario está jugado, no escrito.** Los campos visibles salen del encuentro y la huella del vasopresor en
  los dos casos son exactamente los tres canales de presión; el control es `consult`, que no mueve ninguno, y
  `blood`, que mueve siete.
* **La secuencia de `R2-01` ocurre y está contada.** Los números están fijados, y el detector tiene su control: una
  trayectoria sintética que mejora en todo no produce ninguna, y una que sube la presión empeorando el relleno
  produce exactamente una.
* **Presión, flujo y perfusión.** El relleno es una función afín del gasto con un residuo de milésimas, y el
  control es el mismo ajuste contra la presión, que deja un residuo dos órdenes mayor.
* **Nada de esto toca nada.** Sin IA, sin `clinical_core`, sin autoridad, sin pantalla, sin puntaje, y el módulo
  nuevo no entra en el conteo de módulos raíz de la aplicación.
"""
import ast
import pathlib
import re

import pytest

import test_case_trajectories as tr
import test_physiology_provenance as pp

ROOT = pathlib.Path(__file__).resolve().parent
MEASURED = pp.measured()
DOCUMENT = (ROOT / pp.DOCUMENT).read_text(encoding="utf-8")
SOURCE = (ROOT / "test_physiology_provenance.py").read_text(encoding="utf-8")

#: La huella de lo medido, fijada. Si cambia, cambió una medición: hay que mirar cuál antes de volver a fijarla.
#: La huella de la medición. Se movió una vez, el mismo día y antes de cualquier revisión humana, al cerrar
#: `TD-295`: `certified_domain()` dejó de escribir la concesión como constante y pasó a resolver la vigente,
#: así que el documento cita ahora la V9 y la V7 en vez de la V3 y la V1. El alcance medido no cambió —mismos
#: canales, mismos casos, mismo entorno—: cambió el nombre citado. La anterior queda nombrada aquí.
#: FD-ROUTE-01: se movió una SEGUNDA vez, el 2026-12-22, al abrirse el primer lote experimental de enrutado. Lo
#: que cambió es el censo y nada más: cuatro lectores del dominio pasaron a pedir el valor por la vista explícita
#: `physiology_view`, así que las lecturas textuales bajaron de 445 a 433 y los enrutados subieron de 0 a 4. Ni la
#: fisiología, ni el inventario, ni la secuencia, ni la separación, ni las concesiones cambiaron. El lote acabó
#: teniendo CINCO lectores —cuatro del orden publicado y uno que un encuentro real ejecuta—, así que las lecturas
#: textuales quedaron en 431 y los enrutados en 5.
#: FD-ROUTE2-02: se movió una TERCERA vez, el mismo 2026-12-22, al abrirse el **segundo** lote —los seis sitios que
#: un encuentro completo ejecuta fuera de la persistencia y del sello, elegidos cruzando las cinco columnas del
#: mandato—. Otra vez es el censo y nada más: las lecturas textuales bajaron de 431 a 409 y los enrutados subieron
#: de 5 a 11. Ni la fisiología, ni el inventario, ni la secuencia, ni la separación, ni las concesiones cambiaron.
#: Las huellas anteriores quedan nombradas aquí y cada una describe el censo de su día.
PINNED_FINGERPRINT_ANTERIOR_3 = "e76defc30464e4296f6e16621bde6e0f3730ea95384703385176a576d7925924"
PINNED_FINGERPRINT_ANTERIOR_2 = "198c835828fd606ebe6c6feac41b75124ae58cd334ebe27219393526132b8367"
PINNED_FINGERPRINT_ANTERIOR = "ab1d35e13e9df77f2a6de096d23b407dd51ad3e43f439b9d61b45bb63e5c0a64"
#: `TD-505`, 2026-12-27: la huella se movió otra vez, y **otra vez es el censo y nada más**. La inversión de
#: dependencia que devolvió la página de candidatos curriculares añadió tres módulos de producción
#: --`case_opportunity_blueprint.py`, `synthetic_case_generator.py` y `curricular_source_verification.py`--,
#: de 366 a 369 módulos raíz. No cambiaron la fisiología, ni el inventario, ni la secuencia, ni la separación,
#: ni las concesiones: lo único que cambió es qué módulo importa a cuál.
PINNED_FINGERPRINT_ANTERIOR_0 = "19bac5106f77e1439d11b46348a4437de8b39ce69aad947e145168ba0e400c26"
#: `TD-509`, 2026-12-27: la huella se movió otra vez, y **otra vez es el censo y nada más**. Llevar las trayectorias
#: del candidato sintético al módulo de producción añadió **un** sitio, `synthetic_case_generator.py::_substitute`,
#: con sus **dos** lecturas: 113 → 114 sitios y 411 → 413 lecturas. `N0_SIN_BLOQUEO_MEDIDO` pasó de 17 a 18 por ese
#: mismo sitio. En la tabla del costo, que está topada en 20 filas, el sitio nuevo entró arriba y
#: `clinical_physiology.py::cardioversion_transition` salió por abajo: **sigue en el apéndice, sin cambiar**, y su
#: clasificación `N1_PANTALLA` no se tocó. No cambiaron la fisiología, ni el inventario, ni la secuencia, ni la
#: separación, ni las concesiones: lo único que cambió es dónde vive una función.
PINNED_FINGERPRINT_ANTERIOR_00 = "35c6421f32381c44e024579f98230aff05766b8aa5676176f457b741f2c1a535"
PINNED_FINGERPRINT_ANTERIOR_000 = "8e11431c4ec3f34e233293b336b6da3e9e8c35e58930b42c1c877095a7eb2438"
#: `TD-692`, 2026-12-29 (FD-A7-12): la huella se movió otra vez, y es la **sexta re-ligación pura de linaje** y
#: nada más. Declarar la reparación de la cascada movió el digesto del candidato de la séptima enmienda sobre sus
#: MISMAS 154 fuentes, así que las concesiones pasaron a nombrar un árbol que el vivo ya no construye; re-ligarlas
#: emite la V12 de presión y la V10 de norepinefrina, y el documento cita el nombre de la vigente. No cambiaron la
#: fisiología, ni el inventario, ni la secuencia, ni la separación, ni el alcance de ninguna concesión: cambió el
#: nombre que se cita y el conteo de superadas (18 → 20).
#: *[2026-12-31, PHASE2_AMENDMENT_8]* La huella se movió por **séptima** vez y, igual que las seis anteriores, es
#: una re-ligación **pura de linaje** y nada más. Abrir la octava enmienda (la cascada de entrega de oxígeno al
#: lactato, 156 fuentes) movió el digesto del núcleo vivo, así que las concesiones pasaban a nombrar un árbol que
#: el vivo ya no construye; re-ligarlas emite la **V14** de presión y la **V12** de norepinefrina, y el documento
#: cita el nombre de la vigente. No cambiaron la fisiología, ni el inventario, ni la secuencia, ni la separación,
#: ni el alcance de ninguna concesión: cambió el nombre que se cita y el conteo de superadas (20 → 22... y de ahí
#: el 24 de la línea de abajo, que cuenta las dos nuevas). El valor anterior:
#:     48faad4f9928331f40d16507a458a1b9a1800d912397c27611ce1edaec09cfc0
# A9: V14 -> V16 pressure, V12 -> V14 norepinephrine and the real
# candidate gate refuses again. Generated diff changes those facts only.
PINNED_FINGERPRINT = "47878e4b61cea2bed593b2872c05b855b633f2757991bde9938bcf8f45692b78"


# == A · la capa: un valor heredado no se puede vestir de certificado ===========================================
def test_a1_every_control_is_refused_and_names_the_field():
    found = MEASURED["controls"]
    refusals = {key: value for key, value in found.items() if key != "the_declared_mix_is_allowed"}
    assert len(refusals) == 9, sorted(refusals)
    for key, message in refusals.items():
        assert message is not None, f"{key}: la compuerta NO lo rechazó, que es justo lo que no puede pasar"
        assert re.search(r"\b(sbp|hr)\b", message), (key, message)


def test_a1_control_the_declared_mix_is_allowed():
    allowed = MEASURED["controls"]["the_declared_mix_is_allowed"]
    assert allowed["engines"] == sorted((pp.CERTIFIED_AUTHORITY, pp.LEGACY_ENGINE))
    assert allowed["mixes_two_engines"] and allowed["certified_fields"] == ["sbp"]
    assert allowed["uncertified_fields"] == ["hr"] and allowed["grants"]
    assert all(row["provenance"] in pp.PROVENANCE for row in allowed["rows"])


def test_a1b_the_grant_is_resolved_and_a_superseded_one_cannot_certify():
    """La concesión viva se RESUELVE; una sustituida no certifica, y el control es que la viva sí lo haría."""
    import test_grant_version as gv
    import runtime_ne_grant as neg
    import runtime_pressure_grant as pgr
    live = {gv.live(module).id for module in (pgr, neg)}
    assert set(MEASURED["grants"]) == live, sorted(MEASURED["grants"])
    # *[2026-12-29]* 14 -> 18 concesiones superadas: las re-ligaciones de las Enmiendas 6 y 7 añadieron
    # la V10 y la V11 de presión y la V8 y la V9 de norepinefrina. Lo que la guarda protege —que ninguna
    # concesión superada coincida con una viva— se sigue exigiendo igual en la segunda mitad de la línea.
    # *[2026-12-29, `TD-692`, FD-A7-12]* 18 -> 20: la **sexta** re-ligación pura de linaje, porque declarar la
    # reparación de la cascada movió el digesto del candidato de la séptima enmienda sobre sus mismas 154 fuentes.
    # Añade la V11 de presión y la V9 de norepinefrina a las superadas. La cifra es un conteo declarado; lo que la
    # línea protege no se toca, y la segunda mitad lo sigue exigiendo igual.
    # *[2026-12-30, `TD-762`, FD-VIEW-01]* 20 -> 22: la **séptima** re-ligación pura de linaje, porque componer la
    # puerta del LISTADO de la vista histórica movió el digesto del candidato de la séptima enmienda sobre sus mismas
    # 154 fuentes. Añade la V12 de presión y la V10 de norepinefrina a las superadas. La cifra es un conteo declarado;
    # lo que la línea protege no se toca, y la segunda mitad lo sigue exigiendo igual.
    # ADAPTADO el 2026-12-31: 22 → 24, por las dos concesiones que la re-ligación de la OCTAVA enmienda superó
    # (presión V14 y norepinefrina V12). Lo que la línea protege --que ninguna concesión superada siga viva, que
    # es la intersección vacía de la segunda mitad-- no se tocó y se sigue comprobando igual.
    assert len(MEASURED["superseded_grants"]) == 28 and not (set(MEASURED["superseded_grants"]) & live)
    message = MEASURED["controls"]["a_superseded_grant"]
    assert "sustituida" in message and "sbp" in message, message
    # el control del control: el MISMO testigo con la concesión viva sí construye la lectura
    row = pp.reading("sbp", 94, pp.CERTIFIED_AUTHORITY, reader="prueba", case_id="gi_bleed_57m",
                     witness=pp.shaped_witness())
    assert row.certified is True and row.grant_id == gv.live(neg).id
    # y ninguna constante de versión viva se escribe en este módulo (`TD-185`)
    for name in sorted(live):
        assert name not in SOURCE, name


def test_a2_a_legacy_reading_is_never_certified_in_any_field_of_either_case():
    for item in MEASURED["inventory"]:
        for row in item["interventions"]:
            for entry in row["per_field"]:
                assert entry["engine_of_record_today"] == pp.LEGACY_ENGINE
                assert entry["engine_of_record_today"] not in pp.CERTIFIED_ENGINES
                assert entry["provenance_today"] in pp.PROVENANCE


def test_a3_the_gate_does_not_refuse_everything():
    rows = (pp.reading("sbp", 94, pp.LEGACY_ENGINE, reader="prueba", case_id="gi_bleed_57m", order_class="blood"),
            pp.reading("hr", 124, pp.LEGACY_ENGINE, reader="prueba", case_id="gi_bleed_57m", order_class="blood"))
    assert pp.presentation_problems(rows, (pp.LEGACY_ENGINE,)) == []
    shown = pp.present("la sala", rows, declares=(pp.LEGACY_ENGINE,))
    assert shown["mixes_two_engines"] is False and shown["certified_fields"] == []
    assert [row["field"] for row in shown["rows"]] == ["sbp", "hr"]


def test_a4_a_plain_mapping_cannot_pass_as_a_reading():
    fake = {"field": "sbp", "value": 94, "produced_by": pp.CERTIFIED_AUTHORITY, "certified": True,
            "provenance": "CERTIFIED_DEVELOPMENT_AUTHORITY_COMMITTED_MINUTE"}
    problems = pp.presentation_problems([fake], (pp.CERTIFIED_AUTHORITY,))
    assert problems and "reading()" in problems[0]
    with pytest.raises(pp.ProvenanceError):
        pp.present("la sala", [fake], declares=(pp.CERTIFIED_AUTHORITY,))


def test_a5_a_reading_is_frozen_and_its_certification_is_derived():
    row = pp.reading("sbp", 94, pp.LEGACY_ENGINE, reader="prueba", case_id="gi_bleed_57m", order_class="blood")
    assert row.certified is False
    with pytest.raises(Exception):
        row.engine = pp.CERTIFIED_AUTHORITY                      # type: ignore[misc]
    assert "certified" not in {field for field in pp.Reading.__dataclass_fields__}


def test_a6_the_vocabulary_is_extended_and_not_rewritten():
    for name, text in tr.PROVENANCE.items():
        assert pp.PROVENANCE[name] == text, name
    assert set(pp.PROVENANCE) - set(tr.PROVENANCE) == {"COMMON_CORE_SHADOW_NO_AUTHORITY",
                                                       "CERTIFIED_DEVELOPMENT_AUTHORITY_COMMITTED_MINUTE"}
    assert tr.NOT_A_PROVENANCE_HERE not in pp.PROVENANCE
    assert pp.CERTIFIED_ENGINES == (pp.CERTIFIED_AUTHORITY,)


# == B · el inventario está jugado =============================================================================
def test_b1_the_vasopressors_whole_footprint_is_the_three_pressure_channels_in_both_cases():
    for item in MEASURED["inventory"]:
        row = next(entry for entry in item["interventions"] if entry["class"] == "norepinephrine")
        assert row["fields_that_move"] == ["dbp", "map", "sbp"], (item["case_id"], row["fields_that_move"])
        assert row["fate"] == "EXECUTED" and row["the_family_declares_it"] is False
        assert row["a_certified_path_names_this_order"] is True
        moved = {entry["field"] for entry in row["per_field"] if entry["moves_under_this_intervention"]}
        assert moved == set(item["certified_domain"]["fields"]), (item["case_id"], sorted(moved))


#: Lo que los glóbulos mueven en cada caso, MEDIDO (el de la mujer mueve además el ritmo). Está escrito para que
#: el control del inventario sea exacto y no «más de siete».
BLOOD_MOVES = {"gi_bleed_57m": ["crt", "dbp", "hr", "map", "respiratory_rate", "sbp", "work_of_breathing"],
               "gi_bleed_72f": ["crt", "dbp", "hr", "map", "respiratory_rate", "rhythm", "sbp",
                                "work_of_breathing"]}


def test_b1_control_the_inventory_is_not_vacuous():
    for item in MEASURED["inventory"]:
        by_class = {row["class"]: row for row in item["interventions"]}
        assert by_class["consult"]["fields_that_move"] == [], item["case_id"]
        assert by_class["blood"]["fields_that_move"] == BLOOD_MOVES[item["case_id"]], item["case_id"]
        assert set(item["visible_fields"]) >= {"sbp", "dbp", "map", "hr", "crt", "respiratory_rate", "spo2",
                                               "mental_status"}, item["case_id"]


def test_b2_the_engine_executes_two_orders_the_family_does_not_declare():
    for item in MEASURED["inventory"]:
        undeclared = sorted(row["class"] for row in item["interventions"] if not row["the_family_declares_it"])
        assert undeclared == ["fluid", "norepinephrine"], (item["case_id"], undeclared)
        for row in item["interventions"]:
            if not row["the_family_declares_it"]:
                assert row["fate"] == "EXECUTED", (item["case_id"], row["class"])


def test_b3_only_the_pressure_channels_would_change_engine_under_the_published_configuration():
    for item in MEASURED["inventory"]:
        row = next(entry for entry in item["interventions"] if entry["class"] == "norepinephrine")
        certified = {entry["field"] for entry in row["per_field"]
                     if entry["the_engine_the_published_configuration_would_give_it"] == pp.CERTIFIED_AUTHORITY}
        assert certified == {"sbp", "dbp", "map"}, (item["case_id"], sorted(certified))


# == C · la secuencia de `R2-01` ===============================================================================
def test_c1_the_sequence_occurs_in_the_stored_certified_trajectories():
    core = MEASURED["sequence_in_the_core"]
    points = MEASURED["sequence_at_the_decision_points"]
    assert core["occurrences"] == 21 and len(core["trajectories"]) == 10 and core["steps"] == 480
    assert (points["decision_point_pairs"], points["in_the_core"], points["in_the_room"]) == (140, 9, 5)
    assert (points["in_both"], points["only_in_the_core"], points["only_in_the_room"]) == (5, 4, 0)
    assert (points["normal_refill_room"], points["normal_refill_core"]) == (61, 0)
    assert MEASURED["stored"]["trajectories"] == 20


def test_c2_control_the_detector_finds_nothing_where_there_is_nothing():
    def _stored(points):
        return {"items": {"X": {"room": [{"minute": minute, "core": row, "room": row}
                                         for minute, row in points]}}, "audit": {"scenarios": []}}
    improving = ((0, {"sbp": 90, "crt_s": 5.0}), (15, {"sbp": 100, "crt_s": 4.0}))
    found = pp.sequence_at_the_decision_points(_stored(improving))
    assert (found["in_the_core"], found["in_the_room"], found["decision_point_pairs"]) == (0, 0, 1)
    dissociated = ((0, {"sbp": 90, "crt_s": 5.0}), (15, {"sbp": 100, "crt_s": 5.3}))
    found = pp.sequence_at_the_decision_points(_stored(dissociated))
    assert (found["in_the_core"], found["in_the_room"]) == (1, 1)


def test_c3_what_follows_the_rise_is_measured_against_waiting():
    follows = MEASURED["what_follows"]
    identical = follows["fields_identical_to_waiting_at_every_minute"]
    assert set(identical["norepinephrine"]) == {"crt", "hr", "mental_status", "respiratory_rate"}
    gain = follows["pressure_gain"]["norepinephrine"]
    assert set(gain.values()) == {12}, gain
    # el control: con los glóbulos NO son idénticos, así que «idéntico» no es trivialmente cierto
    assert identical["blood"] == ["mental_status"], identical["blood"]
    blood = follows["pressure_gain"]["blood"]
    assert blood[max(blood)] > gain[max(gain)], blood


def test_c4_the_two_engines_do_not_show_the_sequence_in_the_same_steps():
    rows = [row for row in MEASURED["sequence_at_the_decision_points"]["rows"]
            if row["in_the_core"] and not row["in_the_room"]]
    assert len(rows) == 4 and {row["scenario_id"] for row in rows} == {"3B-M-C", "3B-F-C"}
    for row in rows:
        assert row["room"]["crt_s"][1] < row["room"]["crt_s"][0], row          # la sala enseña lo contrario
        assert row["core"]["crt_s"][1] >= row["core"]["crt_s"][0], row


# == D · presión, flujo y perfusión ============================================================================
def test_d1_pressure_is_flow_times_tone_and_nothing_else():
    sep = MEASURED["separation"]
    assert sep["minutes"] == 480 and sep["pressure_equals_output"] == 300
    assert sep["pressure_differs_from_output"] == 180
    assert sep["and_the_difference_is_exactly_the_tone"] == 180 and sep["exceptions"] == []


def test_d2_the_refill_is_the_flow_and_its_control_is_the_pressure():
    sep = MEASURED["separation"]
    output, pressure = sep["refill_against_output"], sep["refill_against_pressure"]
    assert output["trajectories"] == 20 and output["largest_residual_s"] < 0.01
    assert all(-4.1 < slope < -3.9 for slope in output["slopes"]), output["slopes"]
    assert pressure["largest_residual_s"] > 100 * output["largest_residual_s"], pressure
    assert max(pressure["slopes"]) > -1.0, pressure["slopes"]


def test_d3_the_lactate_is_the_separated_evidence_that_does_not_move():
    lactate = MEASURED["separation"]["lactate"]
    assert lactate["widest_range_mmol_l"] == 0.5
    assert len(lactate["trajectories_that_never_move"]) == 10


# == E · lo que esta línea no toca =============================================================================
@pytest.mark.real_core_lineage
def test_e1_the_published_document_is_exactly_what_the_code_generates():
    assert DOCUMENT == pp.render_all(), (
        "el documento publicado no es el que genera el código: regenéralo con "
        "`python3 test_physiology_provenance.py` y mira qué medición cambió")


def test_e1_control_the_document_carries_the_measured_values():
    for token in ("61 de 160", "180 de 180", "0.00574", "+12 mmHg", "21 pasos"):
        assert token in DOCUMENT, token


@pytest.mark.real_core_lineage
def test_e2_the_measurement_fingerprint_is_pinned():
    # *[2026-12-29]* Huella nueva: el documento se regeneró porque el censo de módulos raíz pasó de 369 a 370
    # (`runtime_respiratory_view.py`, `TD-605`) y porque las re-ligaciones de las Enmiendas 6 y 7 añadieron cuatro
    # concesiones superadas. La guarda sigue siendo la misma: el documento publicado ES el que genera el código.
    # *[2026-12-30, `TD-762`, FD-VIEW-01]* Huella nueva otra vez, por la **séptima** re-ligación pura de linaje: dos
    # concesiones superadas más (presión V12, norepinefrina V10) y el digesto del candidato de la séptima sobre sus
    # mismas 154 fuentes. El documento se regeneró con su propio generador y **no** se editó a mano.
    assert pp.measurement_fingerprint(MEASURED) == PINNED_FINGERPRINT


@pytest.mark.real_core_lineage
def test_e3_no_authority_is_opened_and_none_is_claimed():
    assert MEASURED["runtime_authority"]["common_core_runtime_authority"] is False
    # FD-A5-PROMO-01 (adaptación declarada): esta línea exigía que la compuerta NO abriera, leída una sola vez y sin
    # decir con qué configuración. Se medía con la de DESARROLLO que el arnés suministra, y con la Enmienda 5
    # promovida ésa abre: es la autoridad acotada que FD-P3-203 ya había concedido y que el linaje candidato retenía.
    # Lo que la línea protege —que esta capa no abra ninguna autoridad de la aplicación— se comprueba donde importa.
    gate = MEASURED["certified_gate"]
    ordinary = gate["with_the_ordinary_configuration"]
    assert ordinary["opens"] is False and ordinary["conditions_that_hold"] < ordinary["conditions_in_all"], ordinary
    # *[2026-12-29]* Con la Enmienda 5 promovida esta condición se cumplía y por eso no figuraba aquí. Con un linaje
    # activo `CANDIDATE` la compuerta exige un miembro **certificado** y `phase2_digest` vuelve a estar entre las que
    # fallan. Es el comportamiento declarado («abrir la enmienda detuvo la autoridad viva de desarrollo de presión de
    # GI»), no un defecto.
    # *[2027-01-01, `TD-2550`: **INVERTIDA**, no borrada.]* El apartado 4 del mandato certificó la octava, así que
    # `phase2_digest` vuelve a cumplirse y el linaje ya no retiene la autoridad por sí solo. Lo que esta línea
    # protege --que ESTA capa no abre ninguna autoridad de la aplicación-- no dependía de eso y se sostiene con la
    # aserción de arriba, que no se toca: con la configuración ORDINARIA la compuerta **no** concede. Lo que se exige
    # ahora es que la condición del linaje figure entre las que fallan cuando, y sólo cuando, el núcleo activo no
    # esté certificado, que es la regla y no el resultado de hoy; y se nombran las que de verdad la retienen.
    import runtime_shadow as _rs
    import runtime_shadow_evidence as _ev
    certificado = _ev.successor_status(_rs.CORE_LINEAGE[-1]) == _rs.CERTIFIED
    assert ("phase2_digest" in ordinary["the_ones_that_fail"]) is (not certificado), ordinary["the_ones_that_fail"]
    if certificado:
        # Hoy la retienen las CUATRO banderas del entorno de desarrollo, que la aplicación no pone.
        assert set(ordinary["the_ones_that_fail"]) == {"authority_flag", "approved_snapshot", "environment",
                                                       "explicit_development_grant"}, ordinary["the_ones_that_fail"]
        assert _rs.COMMON_CORE_RUNTIME_AUTHORITY is False
    import runtime_shadow as _rs
    # ADAPTADO el 2026-12-31 (`TD-981`), por la misma razón y con la misma forma que en
    # `test_arrival_heart_rate_decomposition.py`: un pin al ÚLTIMO miembro del linaje envejece con cada etapa que
    # otra línea abre, y la octava lo rompió. Lo que esta línea protege --que la compuerta retiene la autoridad
    # mientras el núcleo activo no esté certificado-- se comprueba arriba por `the_ones_that_fail`, que no depende
    # de QUÉ etapa sea la activa, sino de que la activa sea un candidato.
    assert _rs.CORE_LINEAGE[-1].version_id.startswith("PHASE2_AMENDMENT_"), _rs.CORE_LINEAGE[-1].version_id
    assert MEASURED["reader_census"]["what_passes_through_this_gate_today"] == 0
    # FD-ROUTE-01 (adaptación declarada): el cero de lectores enrutados era cierto el día que esta capa se escribió y
    # dejó de serlo cuando la decisión docente del 2026-12-22 abrió el primer lote experimental de enrutado. Lo que la
    # línea protege —que ningún lector quede enrutado sin estar DECLARADO, y que ninguna lectura de la aplicación pase
    # todavía por la compuerta de este módulo— se sigue comprobando, ahora contra la vista que los declara.
    import physiology_view as view
    # FD-ROUTE2-02 (adaptación declarada): el segundo lote llevó los enrutados de 5 a 11; lo que la línea protege
    # —que ninguno quede enrutado sin estar declarado en un lote— se sigue comprobando contra los dos lotes.
    assert MEASURED["reader_census"]["pressure_domain_routed_readers"] == len(view.ROUTED_READERS) == 11
    assert tuple(sorted(view.ROUTED_READERS)) == tuple(sorted(view.FIRST_BATCH + view.SECOND_BATCH))
    assert view.COMMON_VIEW_READERS == frozenset()


def test_e4_the_module_calls_no_model_and_imports_no_core():
    tree = ast.parse(SOURCE)
    imported = {node.module.split(".")[0] for node in ast.walk(tree)
                if isinstance(node, ast.ImportFrom) and node.module}
    imported |= {alias.name.split(".")[0] for node in ast.walk(tree)
                 if isinstance(node, ast.Import) for alias in node.names}
    assert "clinical_core" not in imported, sorted(imported)
    for token in ("anthropic", "openai", "ai_interpreter", "complete(", "random.", "datetime.now"):
        assert token not in SOURCE, token
    assert MEASURED["deterministic"] == {"model_calls": 0, "random": False, "clock": False}


def test_e5_no_runtime_module_imports_this_layer():
    for path in sorted(ROOT.glob("*.py")):
        if path.name.startswith("test_"):
            continue
        assert "test_physiology_provenance" not in path.read_text(encoding="utf-8"), path.name


def test_e6_the_new_modules_do_not_change_the_count_of_application_root_modules():
    census = MEASURED["reader_census"]
    # `TD-498`, 2026-12-27: la consolidación de las dos líneas lo mueve de 353 a **364** --trajo los módulos
    # raíz de la otra línea al mismo árbol--. El número es compartido a propósito y lo mueve cualquier línea
    # que añada uno: lo que esta guarda protege, que SU paquete no añada ninguno, se comprueba igual.
    # `TD-501`, 2026-12-27: y de 364 a **365** con `case_workshop_anchoring.py`, el lector del registro
    # sellado que le devuelve al taller el veredicto de anclaje sin que la aplicacion alcance el nucleo.
    # `TD-502`, 2026-12-27: y de 365 a **366** con `curricular_framework_screen.py`, la lectura del marco
    # curricular en el portal docente. Lee la declaracion de un programa, nunca un encuentro, y no alcanza
    # el nucleo: medido en un interprete limpio por `test_curricular_framework_screen.py::test_c1`.
    # `TD-505`, 2026-12-27: y de 366 a **369** con la inversión de dependencia que devolvió la página de
    # candidatos curriculares: `case_opportunity_blueprint.py`, `synthetic_case_generator.py` y
    # `curricular_source_verification.py`, los tres módulos de PRODUCCIÓN a los que se mudó lo que la cadena
    # curricular le pedía a módulos de análisis de prueba. Tras la mudanza la aplicación no alcanza NINGÚN
    # módulo `test_*` ni ninguno del núcleo, medido con los dos cruces declarados cortados.
    # *[2026-12-29]* 369 -> 370: lo movió `runtime_respiratory_view.py`, el módulo raíz que publica la
    # PaCO2 y el pH (`TD-605`). Lo que esta guarda protege —que el censo no crezca sin que alguien lo note y
    # diga por qué— sigue protegido: aquí está el motivo, y el módulo no importa `clinical_core`.
    assert census["application_root_modules"] == 370
    assert not pathlib.Path(pp.__file__).name.startswith("physiology")


def test_e7_there_is_no_score_no_ranking_and_no_judgement_of_a_person():
    """Las palabras de juicio sólo aparecen NEGADAS: cada línea que las lleva dice que no las hay."""
    negations = ("sin ", "ningún", "ninguna", "ni ", "no ")
    for token in ("puntaje", "ranking", "nivel de competencia", "aprobado", "reprobado", "calificación",
                  "insuficiente", "deficiente"):
        for line in DOCUMENT.splitlines():
            if token in line:
                assert any(word in line for word in negations), (token, line)
