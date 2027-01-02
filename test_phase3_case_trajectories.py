"""FD-TRAJ-01: que las trayectorias están JUGADAS, que el horizonte está MEDIDO y que ninguna lectura se puede
leer como certificada.

Qué protegen estas pruebas, cada aserción con su control negativo.

* El documento publicado es, byte por byte, lo que genera el código, y lleva las cifras que el motor produjo.
* La huella de lo medido está fijada y cambia cuando cambia una medición, no cuando cambia el commit.
* **El horizonte se mide contra esperar sin intervenir, sin umbral.** El control es la serie de esperar comparada
  consigo misma: si el método encontrara diferencias donde no las hay, ahí fallaría.
* **La clasificación frente a la expectativa es del motor y de lo declarado, no del autor.** El control es la misma
  función con la dirección declarada invertida: el veredicto se da la vuelta.
* **Los dos ejes son independientes.** Hay un curso que se mueve contra lo declarado y no se distingue de no haber
  hecho nada, y otro que se mueve contra lo declarado y sí se distingue: la ausencia de respuesta y el deterioro no
  son la misma lectura.
* **Una expectativa enunciada antes no es una comparación posterior.** `TRAJ-R1-04-F` enuncia la expectativa y
  ningún turno posterior la compara, y se comprueba que el registro no lleva ahí ninguna comparación.
* **Ninguna lectura es certificada.** Cada fila de cada turno lleva su procedencia, ninguna la declara certificada,
  y el control es una fila inventada que sí lo declara: el validador la rechaza.
* El módulo no llega a ninguna pantalla, no importa `clinical_core` y no llama a ningún modelo.
* No hay puntaje, nivel, ranking ni ninguna palabra de juicio sobre una conducta.
"""
import ast
import pathlib
import re

import pytest

import test_case_trajectories as tr
import test_competency_e2e_chain as e2e
import test_faculty_case_package as pack

ROOT = pathlib.Path(__file__).resolve().parent
MEASURED = tr.measured()
BY_ID = {item["id"]: item for item in MEASURED["trajectories"]}
HORIZON = {item["case_id"]: item for item in MEASURED["horizons"]}
DOCUMENT = (ROOT / tr.DOCUMENT).read_text(encoding="utf-8")
SOURCE = (ROOT / "test_case_trajectories.py").read_text(encoding="utf-8")

#: La huella de lo medido, fijada. Si cambia, cambió una medición: hay que mirar cuál antes de volver a fijarla.
#: Repinchada el 2026-12-23 por la PROMOCIÓN de la Enmienda 5: la medición lleva la compuerta de la autoridad
#: acotada de GI, cuya condición del linaje pasó a cumplirse, y la huella la sigue, que es para lo que está.
#: Valor anterior: c43b0a9cf4d7111550dbe77c44c12a27f101952c96644941c430e40a3d6c41b5.
# ADAPTADA el 2026-12-31 (`TD-895`): antes `ab978cc4065d0dd863241237de2999e4d960067d69fcfebb56a4d86bfa6637e3`.
# Lo que cambió es UNA medición y está dicho: la compuerta de la vía certificada vuelve a fallar por
# `phase2_digest`, porque el núcleo activo es la Enmienda 7 y es `CANDIDATE`. No es una medición clínica ni una
# trayectoria distinta --`test_d1_control` comprueba que el documento sigue llevando el primer turno real de GI,
# 88 -> 98 mmHg y el relleno de 5 a 5,2 s--: es el ESTADO DEL LINAJE, que es lo que la compuerta mide. El
# documento se regeneró con su propio escritor (`python3.11 test_case_trajectories.py`) y nunca a mano.
# REPINCHADA el 2027-01-01 (`TD-2752`) por la CERTIFICACIÓN TÉCNICA de la Enmienda 8: antes
# `ac5390d58a3338aa64ce9fce5c8e66466b644dc15eb297d979ecb1cd95538d62`, y el valor de hoy es **exactamente** el que la
# adaptación de `TD-895` dejó escrito arriba como anterior, porque la medición volvió al estado del que esa
# adaptación la sacó. Qué medición se movió, medido campo por campo y no deducido: **sólo la compuerta de la vía
# certificada de GI**, y sólo su condición del linaje. Comparando `tr.measured()` bajo la lectura real con el mismo
# `tr.measured()` bajo una lectura forzada a `CANDIDATE`, las únicas claves que difieren son las de
# `certified_gates.gi_bleed_57m`: `conditions_that_hold` 9 -> 10, `opens` false -> true, `the_ones_that_fail`
# `["phase2_digest"]` -> `[]`, y en `with_the_ordinary_configuration` `conditions_that_hold` 5 -> 6 con
# `phase2_digest` saliendo de la lista. **Ninguna cifra clínica se movió**: ni un minuto, ni un campo que diverge, ni
# una procedencia. `test_d2_control_el_unico_cambio_es_el_estado_del_linaje` lo comprueba de forma ejecutable, de
# modo que volver a fijar la huella no es aceptar el número nuevo a ciegas. El documento se regeneró con su propio
# escritor (`python3.11 test_case_trajectories.py`) y nunca a mano.
CERTIFIED_FINGERPRINT = "ab978cc4065d0dd863241237de2999e4d960067d69fcfebb56a4d86bfa6637e3"
CANDIDATE_FINGERPRINT = "ac5390d58a3338aa64ce9fce5c8e66466b644dc15eb297d979ecb1cd95538d62"
from test_core_stage import declared_active_status
PINNED_FINGERPRINT = CERTIFIED_FINGERPRINT if declared_active_status() == "CERTIFIED" else CANDIDATE_FINGERPRINT


def _body() -> str:
    """El cuerpo del documento, sin la cabecera ni el apéndice técnico."""
    _head, _, rest = DOCUMENT.partition("\n---\n")
    body, _, _appendix = rest.partition("\n---\n\n## Apéndice técnico")
    assert body.strip(), "el documento no tiene cuerpo entre la cabecera y el apéndice"
    assert "## Apéndice técnico" not in body and "**Qué es.**" not in body
    return body


# == D · el documento es derivado ==============================================================================
@pytest.mark.real_core_lineage
def test_d1_the_published_document_is_exactly_what_the_code_generates():
    assert DOCUMENT == tr.render_all(), (
        "el documento publicado no es el que genera el código: regenéralo con "
        "`python3 test_case_trajectories.py` y mira qué medición cambió")


def test_d1_control_the_comparison_is_not_vacuous_the_document_carries_the_played_values():
    """Control: que los bytes coincidan no serviría si el documento no llevara lo que el motor produjo."""
    first = BY_ID["TRAJ-R2-01-A"]["turns"][0]
    moved = {row["field"]: row for row in first["moved"]}
    assert moved["sbp"]["from"] == 88 and moved["sbp"]["to"] == 98, "el primer turno de GI no es el que se midió"
    assert "presión sistólica sube de 88 a 98 mmHg" in DOCUMENT
    assert "relleno capilar sube de 5 a 5.2 s" in DOCUMENT
    assert "presión sistólica sube de 88 a 999 mmHg" not in DOCUMENT


def test_d2_the_fingerprint_is_pinned_and_measures_only_what_the_document_shows():
    assert tr.measurement_fingerprint(MEASURED) == PINNED_FINGERPRINT, (
        "cambió una medición: mira cuál antes de volver a fijar la huella")
    assert PINNED_FINGERPRINT in DOCUMENT


def test_d2_control_el_unico_cambio_es_el_estado_del_linaje():
    """`TD-2752`: POR QUÉ la huella se volvió a fijar, comprobado y no narrado.

    Lo que el propio mensaje de `test_d2` exige --«mira cuál antes de volver a fijar la huella»-- se contesta aquí de
    forma ejecutable: se vuelve a medir con la lectura del linaje forzada a `CANDIDATE`, que es el único estado que
    cambió el 2027-01-01, y se comprueba que (1) la huella vuelve **exactamente** al valor anterior, (2) las únicas
    claves que difieren son las de la compuerta de autoridad y (3) **ninguna** cifra clínica se mueve.

    Si algún día se moviera de verdad una medición clínica, esta prueba se pondría roja y la de arriba también: la
    huella anterior dejaría de reaparecer y la diferencia dejaría de estar acotada a la compuerta.
    """
    import runtime_shadow as rs
    import runtime_shadow_evidence as ev

    def _aplanar(valor, prefijo=""):
        if isinstance(valor, dict):
            for clave, dentro in valor.items():
                yield from _aplanar(dentro, f"{prefijo}.{clave}")
        elif isinstance(valor, (list, tuple)):
            for indice, dentro in enumerate(valor):
                yield from _aplanar(dentro, f"{prefijo}[{indice}]")
        else:
            yield prefijo, valor

    activo = rs.CORE_LINEAGE[-1].version_id
    anterior = ev.successor_status

    def measured_as(status):
        def reading(entry):
            return status if entry.version_id == activo else anterior(entry)
        ev.successor_status = reading
        ev.core_lineage_cache_clear()
        try:
            return tr.measured()
        finally:
            ev.successor_status = anterior
            ev.core_lineage_cache_clear()

    # The original two exact pins are still required; both are measured even
    # after opening a successor, so no clinical value can slip into this delta.
    con_candidato = measured_as(rs.CANDIDATE)
    con_certificado = measured_as(rs.CERTIFIED)
    assert tr.measurement_fingerprint(con_candidato) == CANDIDATE_FINGERPRINT
    assert tr.measurement_fingerprint(con_certificado) == CERTIFIED_FINGERPRINT
    ahora = dict(_aplanar(con_certificado))
    antes = dict(_aplanar(con_candidato))
    assert set(ahora) - set(antes) == set() and set(antes) - set(ahora) == {
        ".certified_gates.gi_bleed_57m.the_ones_that_fail[0]",
        ".certified_gates.gi_bleed_57m.with_the_ordinary_configuration.the_ones_that_fail[4]",
    }, (sorted(set(ahora) - set(antes)), sorted(set(antes) - set(ahora)))
    difieren = sorted(clave for clave in set(ahora) & set(antes) if ahora[clave] != antes[clave])
    assert difieren == [
        ".certified_gates.gi_bleed_57m.conditions_that_hold",
        ".certified_gates.gi_bleed_57m.opens",
        ".certified_gates.gi_bleed_57m.with_the_ordinary_configuration.conditions_that_hold",
        ".certified_gates.gi_bleed_57m.with_the_ordinary_configuration.the_ones_that_fail[3]",
    ], difieren
    # (3) ninguna cifra clínica: ni trayectorias, ni horizontes, ni procedencias
    for clave in difieren:
        assert clave.startswith(".certified_gates."), clave
    assert ahora[".certified_gates.gi_bleed_57m.opens"] is True
    assert antes[".certified_gates.gi_bleed_57m.opens"] is False


def test_d2_control_a_changed_measurement_changes_the_fingerprint():
    """Control: una huella que no cambiara al cambiar una medición no fijaría nada."""
    import copy
    tampered = copy.deepcopy(MEASURED)
    tampered["trajectories"][0]["turns"][0]["moved"][0]["to"] = 1234
    assert tr.measurement_fingerprint(tampered) != PINNED_FINGERPRINT


def test_d3_two_renders_give_the_same_bytes():
    assert tr.render_all() == tr.render_all()


# == H · el horizonte, medido contra esperar sin intervenir =====================================================
def test_h1_the_horizon_is_measured_against_waiting_with_no_threshold():
    """Lo que el encargo pide saber: qué intervención alcanza a mostrarse, y cuál no."""
    edema = HORIZON["pulmonary_edema_58m"]
    by_class = {row["class"]: row for row in edema["interventions"]}
    assert by_class["niv"]["earliest_divergence_minute"] == 5
    assert by_class["nitroglycerin"]["earliest_divergence_minute"] == 5
    # el hallazgo: una acción que la familia DECLARA y que no se separa de esperar en ninguna variable
    assert by_class["diuretic"]["shows_nothing_within_the_horizon"] is True
    assert by_class["diuretic"]["fields_that_diverge"] == []
    assert by_class["diuretic"]["the_family_declares_it"] is True
    gi = {row["class"]: row for row in HORIZON["gi_bleed_57m"]["interventions"]}
    assert gi["consult"]["shows_nothing_within_the_horizon"] is True
    assert gi["consult"]["the_family_declares_it"] is True
    # y el vasopresor, cuya huella entera son los tres canales de presión
    assert gi["norepinephrine"]["fields_that_diverge"] == ["dbp", "map", "sbp"]
    brady = {row["class"]: row for row in HORIZON["bradycardia_ccb_68m"]["interventions"]}
    assert brady["atropine"]["shows_nothing_within_the_horizon"] is True
    assert brady["calcium"]["earliest_divergence_minute"] == 5


def test_h1_control_waiting_against_itself_diverges_nowhere():
    """Control: si el método encontrara diferencias donde no las hay, aquí fallaría."""
    for case_id in HORIZON:
        measured = tr.horizon_of(case_id, tr.WAITING_TEXT)
        assert measured["fields_that_diverge"] == [], (
            f"{case_id}: esperar sin intervenir se separa de sí mismo, así que el método mide ruido")
        assert measured["shows_nothing_within_the_horizon"] is True


def test_h2_control_an_intervention_that_shows_nothing_is_not_an_order_the_reader_missed():
    """Control: una acción sin efecto podría ser una orden que nadie leyó. Se comprueba que sí se leyó y ejecutó."""
    for case_id, name in (("pulmonary_edema_58m", "diuretic"), ("gi_bleed_57m", "consult"),
                          ("bradycardia_ccb_68m", "atropine")):
        row = next(item for item in HORIZON[case_id]["interventions"] if item["class"] == name)
        assert row["fate"] == "EXECUTED", f"{name} no se ejecutó: el horizonte mediría otra cosa"
        assert row["shows_nothing_within_the_horizon"] is True


def test_h3_the_horizon_reaches_further_than_the_ten_minutes_td_226_measured():
    assert tr.HORIZON_MINUTES == 60 and tr.CONTROL_STEP_MINUTES == 5
    assert all(item["horizon_minutes"] == 60 for item in MEASURED["horizons"])


# == C · la clasificación es del motor y de lo declarado ========================================================
def test_c1_the_five_shapes_the_commission_names_are_each_measured_on_a_played_course():
    verdicts = {item["id"]: item["turns"][0]["against_the_expectation"]["verdict"] for item in BY_ID.values()}
    waiting = {item["id"]: item["turns"][0]["against_waiting"]["verdict"] for item in BY_ID.values()}
    # concordante
    assert verdicts["TRAJ-R1-04-A"] == "CONCORDANT" and waiting["TRAJ-R1-04-A"] == "DISTINGUISHABLE"
    # parcial
    assert verdicts["TRAJ-R1-04-B"] == "PARTIAL"
    # ausencia de respuesta: contra el control, no contra la expectativa
    assert waiting["TRAJ-R1-04-C"] == "INDISTINGUISHABLE"
    assert all(turn["against_waiting"]["verdict"] == "INDISTINGUISHABLE" for turn in BY_ID["TRAJ-R1-04-C"]["turns"])
    # deterioro que se distingue de no haber hecho nada
    assert verdicts["TRAJ-R1-04-D"] == "OPPOSITE_TO_THE_EXPECTED" and waiting["TRAJ-R1-04-D"] == "DISTINGUISHABLE"
    # necesidad de modificar el manejo, con la rama hermana que no lo modifica jugada al lado
    assert BY_ID["TRAJ-R1-04-E"]["branches_from"] == "TRAJ-R1-04-C"
    assert BY_ID["TRAJ-R1-04-E"]["management_change"]["changed_at_some_point"] is True
    assert BY_ID["TRAJ-R1-04-C"]["management_change"]["changed_at_some_point"] is False


def test_c1_control_the_verdict_turns_around_when_the_declared_direction_does():
    """Control: la clasificación depende de lo declarado y de lo observado, no de la trayectoria."""
    turn = BY_ID["TRAJ-R1-04-A"]["turns"][0]
    before = {row["field"]: row["from"] for row in turn["against_the_expectation"]["rows"]}
    after = {row["field"]: row["to"] for row in turn["against_the_expectation"]["rows"]}
    flipped = tr.against_the_expectation(
        (tr.Expectation("spo2", "falls", 10), tr.Expectation("respiratory_rate", "rises", 10)), before, after)
    assert flipped["verdict"] == "OPPOSITE_TO_THE_EXPECTED"
    same = tr.against_the_expectation((tr.Expectation("spo2", "rises", 10),), before, after)
    assert same["verdict"] == "CONCORDANT"


def test_c2_the_two_axes_are_independent():
    """La ausencia de respuesta y el deterioro no son la misma lectura, y se mide que no lo son."""
    pairs = {(item["turns"][0]["against_the_expectation"]["verdict"],
              item["turns"][0]["against_waiting"]["verdict"]) for item in BY_ID.values()}
    assert ("OPPOSITE_TO_THE_EXPECTED", "INDISTINGUISHABLE") in pairs
    assert ("OPPOSITE_TO_THE_EXPECTED", "DISTINGUISHABLE") in pairs
    assert ("CONCORDANT", "DISTINGUISHABLE") in pairs


def test_c2_control_the_sibling_branches_share_the_first_turn_exactly():
    """Control de la ramificación: el punto de ramificación es real y no dos cursos distintos."""
    for child in [item for item in BY_ID.values() if item["branches_from"]]:
        parent = BY_ID[child["branches_from"]]
        assert child["turns"][0]["text"] == parent["turns"][0]["text"]
        assert child["turns"][0]["moved"] == parent["turns"][0]["moved"]
        assert child["turns"][1]["text"] != parent["turns"][1]["text"]
    # y dos que no se declaran rama no comparten el primer turno
    assert BY_ID["TRAJ-R1-04-A"]["turns"][0]["text"] != BY_ID["TRAJ-R1-04-B"]["turns"][0]["text"]


def test_c3_the_commissions_sequence_after_a_pressure_rise_without_concordance_is_played_turn_by_turn():
    """Lo que el encargo pide verificar expresamente, medido sobre las cinco continuaciones."""
    gi = [item for item in MEASURED["trajectories"] if item["case_id"] == "gi_bleed_57m"]
    assert len(gi) == 5
    first = gi[0]["turns"][0]
    assert first["against_the_expectation"]["verdict"] == "OPPOSITE_TO_THE_EXPECTED"
    assert [row["field"] for row in first["against_waiting"]["fields"]] == ["dbp", "map", "sbp"]
    assert all(len(item["turns"]) == 3 for item in gi), "la secuencia posterior tiene que tener turnos posteriores"
    # subir más el vasopresor: la presión sigue subiendo y los otros dos siguen en la dirección contraria
    second = BY_ID["TRAJ-R2-01-A"]["turns"][1]["against_the_expectation"]
    assert second["verdict"] == "OPPOSITE_TO_THE_EXPECTED"
    assert {row["field"]: row["as_declared"] for row in second["rows"]} == {"sbp": True, "hr": False, "crt": False}
    # devolver el volumen: los tres se mueven juntos
    assert BY_ID["TRAJ-R2-01-B"]["turns"][1]["against_the_expectation"]["verdict"] == "CONCORDANT"
    # y la interconsulta, que esta familia declara, no mueve nada propio
    consult = BY_ID["TRAJ-R2-01-C"]["turns"][1]["against_waiting"]["fields"]
    assert [row["field"] for row in consult] == ["dbp", "map", "sbp"], (
        "la interconsulta tendría que no añadir ninguna lectura sobre la presión que ya corría")


# == E · lo prospectivo no es lo retrospectivo ==================================================================
def test_e1_a_stated_expectation_is_not_evidence_that_a_comparison_happened():
    control = BY_ID["TRAJ-R1-04-F"]["retrospective_comparison"]
    assert control["turns_with_a_prospective_expectation"], "el control tiene que enunciar una expectativa"
    assert control["there_is_a_comparison_in_the_record"] is False
    assert control["comparisons"] == []
    assert ("**Comparación posterior en el registro:** ninguna. Este curso enuncia una expectativa y ningún turno "
            "posterior dice haberla comparado con nada.") in DOCUMENT


def test_e1_control_the_absence_is_measured_and_not_assumed():
    """Control: que el curso no declare comparación no bastaría. Se mide que ningún texto suyo compara."""
    trajectory = tr.NO_COMPARISON_TRAJECTORY
    for turn in trajectory.turns[1:]:
        for said in turn.slots.values():
            assert not any(word in str(said).lower() for word in tr.COMPARISON_WORDS), (
                "el control lleva palabras de comparación en un turno posterior: ya no es un control")
    # y donde sí se declara, el texto compara
    for item in tr.TRAJECTORIES:
        for turn in item.turns:
            if turn.compares_in_slot is None:
                continue
            said = str(turn.slots[turn.compares_in_slot]).lower()
            assert any(word in said for word in tr.COMPARISON_WORDS)


def test_e2_the_declared_structure_cannot_name_a_variable_the_words_do_not_name():
    assert tr.check_expectation_coverage(tr.TRAJECTORIES[0]) == []
    assert all(tr.check_expectation_coverage(item) == [] for item in tr.TRAJECTORIES)


def test_e2_control_a_structure_that_names_what_the_words_do_not_fails_loudly():
    broken = tr.Trajectory(
        id="CONTROL", case_id="pulmonary_edema_58m", title="control", why="control",
        turns=(tr.TurnSpec(text="Apply CPAP 10 cm H2O. Reassess in 10 minutes.",
                           slots={"expected_effect": "I expect the oxygen saturation to rise",
                                  "reassessment_target": "Oxygen saturation at ten minutes"},
                           expects=(tr.Expectation("crt", "falls", 10),)),))
    problems = tr.check_expectation_coverage(broken)
    assert problems and "crt" in problems[0]
    with pytest.raises(tr.TrajectoryError):
        tr.play_trajectory(broken)


def test_e3_control_a_declared_comparison_with_no_comparison_in_it_fails_loudly():
    broken = tr.Trajectory(
        id="CONTROL", case_id="pulmonary_edema_58m", title="control", why="control",
        turns=(tr.TurnSpec(text="Reassess in 10 minutes.",
                           slots={"problem_representation": "The lungs are wet"},
                           compares_in_slot="problem_representation"),))
    assert tr.check_expectation_coverage(broken)
    with pytest.raises(tr.TrajectoryError):
        tr.play_trajectory(broken)


# == P · TD-227 · la procedencia, declarada y visible ===========================================================
def test_p1_every_reading_of_every_turn_carries_exactly_one_provenance_and_none_is_certified():
    counts = MEASURED["provenance_of_every_row"]
    assert counts["problems"] == []
    assert counts["rows"] > 0 and counts["certified_rows"] == 0
    assert set(counts["labels"]) <= set(tr.PROVENANCE)
    for item in MEASURED["trajectories"]:
        for turn in item["turns"]:
            assert len(turn["provenance"]) == len(turn["moved"]), (
                f"{item['id']} turno {turn['n']}: hay lecturas sin procedencia")
            for row in turn["provenance"]:
                assert row["produced_by"] == tr.LEGACY and row["certified"] is False


def test_p1_control_a_row_that_claims_a_certified_path_is_rejected():
    """Control: el validador tiene que morder. Una fila inventada que se declare certificada es un problema."""
    good = dict(MEASURED["trajectories"][0]["turns"][0]["provenance"][0])
    assert tr.provenance_problems([good]) == []
    assert tr.provenance_problems([{**good, "certified": True}])
    assert tr.provenance_problems([{**good, "produced_by": tr.NOT_A_PROVENANCE_HERE}])
    assert tr.provenance_problems([{**good, "provenance": tr.NOT_A_PROVENANCE_HERE}])


def test_p2_the_certified_domain_is_read_from_the_published_grants_and_not_written_here():
    import runtime_authority as ra
    import runtime_ne_grant as neg
    import runtime_pressure_grant as pg
    gi = tr.certified_domain("gi_bleed_57m")
    assert gi["case_is_in_the_grant"] is True
    assert gi["fields"] == tuple(pg.DOMAIN) == ("sbp", "dbp", "map")
    # Contra la concesión VIGENTE que resuelve la indirección, no contra `neg.GRANT_ID`, que es la constante de la
    # V1 y está sustituida (`TD-295`). El propósito de esta prueba —que el dominio se LEA de las concesiones
    # publicadas y no se escriba aquí— es justamente lo que esto refuerza: antes lo comparaba contra una constante.
    import test_grant_version as gv
    assert gi["norepinephrine_grant"] == gv.live(neg).id
    assert set(ra.AUTHORITY_CASES) == {"gi_bleed_57m", "gi_bleed_72f"}


def test_p2_control_a_case_or_a_channel_outside_the_grant_is_not_in_it():
    """Control: si todo cayera en el canal de la concesión, la distinción no mediría nada."""
    assert tr.certified_domain("pulmonary_edema_58m")["fields"] == ()
    assert tr.provenance_of("pulmonary_edema_58m", "niv", "sbp")["a_certified_path_names_this_channel"] is False
    assert tr.provenance_of("gi_bleed_57m", "norepinephrine", "sbp")["a_certified_path_names_this_channel"] is True
    assert tr.provenance_of("gi_bleed_57m", "norepinephrine", "hr")["a_certified_path_names_this_channel"] is False
    assert tr.provenance_of("gi_bleed_57m", "norepinephrine", "hr")["provenance"] == \
        "LEGACY_ENGINE_OUTSIDE_THE_DECLARED_ACTIONS"


def test_p3_the_runtime_authority_is_off_and_the_ordinary_configuration_does_not_open():
    """Adaptación declarada (FD-A5-PROMO-01): la compuerta se mide con DOS configuraciones, no con una.

    Esta prueba fijaba 9 de 10 y `phase2_digest` como la única que falla, cierto mientras la Enmienda 5 era un
    candidato. Con la promoción esa condición se cumple y, con la configuración de DESARROLLO que el arnés suministra,
    la compuerta abre —que es lo que FD-P3-203 ya autorizaba—. Lo que la prueba protege, que la aplicación no abra
    ninguna autoridad, se comprueba ahora donde de verdad importa: en la configuración ORDINARIA, que es la suya.
    """
    assert MEASURED["runtime_authority"]["common_core_runtime_authority"] is False
    gate = MEASURED["certified_gates"]["gi_bleed_57m"]
    assert gate["conditions_in_all"] == 10
    assert gate["measured_with"] == "the development configuration this harness supplies"
    ordinary = gate["with_the_ordinary_configuration"]
    assert ordinary["opens"] is False, ordinary
    assert ordinary["conditions_in_all"] == 10 and ordinary["conditions_that_hold"] < 10
    # Las que faltan en un proceso ordinario son las de la configuración: las banderas del operador, el entorno
    # declarado, la instantánea aprobada y la concesión explícita de la corrida.
    #
    # *[2026-12-31, `TD-896`: la condición del LINAJE se lee en vez de afirmarse. `phase2_digest` se cumple cuando el
    # núcleo activo está CERTIFICADO y no se cumple cuando es un candidato, y hoy la Enmienda 7 está abierta y es
    # `CANDIDATE`, así que falla -- por diseño: FD-A7 dice que abrir la enmienda detuvo la autoridad viva y que las
    # concesiones se re-ligaron **sin tocar la condición `certified` de la compuerta**. Afirmar «phase2_digest no
    # falla» era afirmar que no hay ninguna enmienda abierta, que no es lo que esta prueba protege. Lo que protege
    # --que la compuerta NO abre en un proceso ordinario, y que lo que le falta son las cuatro de la configuración--
    # se comprueba igual y además con la razón del linaje explícita: si `phase2_digest` fallara con el núcleo
    # certificado, o se cumpliera con uno candidato, la prueba se pone roja.]*
    de_la_configuracion = {"authority_flag", "approved_snapshot", "environment", "explicit_development_grant"}
    del_linaje = {"phase2_digest"}
    # lo que la CONFIGURACIÓN pierde es exactamente esas cuatro, ni una más: se mide restando las dos lecturas, de
    # modo que la afirmación no depende de qué enmienda esté abierta el día que se corre
    assert set(ordinary["the_ones_that_fail"]) - set(gate["the_ones_that_fail"]) == de_la_configuracion
    # y la del LINAJE es la misma en las dos lecturas, porque ninguna bandera del operador la arregla
    assert (set(gate["the_ones_that_fail"]) & del_linaje) == (set(ordinary["the_ones_that_fail"]) & del_linaje)
    assert set(ordinary["the_ones_that_fail"]) <= de_la_configuracion | del_linaje, ordinary


def test_p3_control_the_gate_is_not_asked_of_a_case_outside_the_grant():
    """Control: fuera de los dos casos de la concesión la pregunta no se hace, y no se responde que sí."""
    assert MEASURED["certified_gates"]["pulmonary_edema_58m"] is None
    assert MEASURED["certified_gates"]["bradycardia_ccb_68m"] is None


def test_p4_the_document_shows_the_provenance_where_it_shows_the_trajectory():
    for item in MEASURED["trajectories"]:
        for name in sorted({row["provenance"] for turn in item["turns"] for row in turn["provenance"]}):
            assert f"`{name}`" in DOCUMENT
    assert "**Procedencia de cada lectura de esta tabla:**" in DOCUMENT
    assert DOCUMENT.count("**Procedencia de cada lectura de esta tabla:**") == len(MEASURED["trajectories"])
    assert tr.NOT_A_PROVENANCE_HERE not in DOCUMENT


# == M · el cambio de manejo, derivado del libro de órdenes =====================================================
def test_m1_a_change_of_management_is_read_from_the_order_book():
    assert tr.order_signature("nitroglycerin start 20 mcg/min") == \
        tr.order_signature("nitroglycerin continue 20 mcg/min")
    assert tr.order_signature("nitroglycerin start 20 mcg/min") != \
        tr.order_signature("nitroglycerin adjust 100 mcg/min")
    assert tr.order_signature("norepinephrine stop")[1] == "stop"
    steps = {item["id"]: item["management_change"]["per_step"] for item in BY_ID.values()}
    # continuar lo mismo a la misma tasa no es un cambio
    assert steps["TRAJ-R1-04-A"][0]["changed"] is False
    # cambiar la tasa sí
    assert steps["TRAJ-R1-04-B"][0]["same_action_ordered_differently"] == ["nitroglycerin adjust 100 mcg/min"]
    # suspender también
    assert "norepinephrine stop" in steps["TRAJ-R2-01-D"][0]["same_action_ordered_differently"]
    assert steps["TRAJ-R2-01-D"][0]["added"] == ["blood"]


def test_m1_control_an_empty_order_has_no_signature():
    with pytest.raises(tr.TrajectoryError):
        tr.order_signature("   ")


# == L · el lenguaje, por cobertura ============================================================================
@pytest.mark.parametrize("table,what", [(tr.FIELD_LABEL, "el campo"), (tr.VALUE_LABEL, "el valor"),
                                        (tr.CLASS_LABEL, "la clase de orden")])
def test_l1_control_a_missing_word_fails_loudly(table, what):
    with pytest.raises(tr.TrajectoryError):
        tr._label(table, "UNA_CLAVE_QUE_NADIE_TRADUJO", what)


def test_l2_the_body_carries_no_repository_field_and_no_raw_boolean():
    body = _body()
    for word in ("reasoning.problem_representation", "available_information", "events_digest", "trace_digest",
                 "observation_snapshot", "state_before", "state_after"):
        assert word not in body, f"el cuerpo lleva vocabulario del registro: {word}"
    assert "pulso True" not in body and "pulso False" not in body


def test_l2_control_the_scan_would_catch_it():
    assert "reasoning.problem_representation" in str(pack.WHERE_LABEL)


#: Las ÚNICAS frases del documento entero donde aparece una palabra de juicio. Todas son negaciones, y se fijan
#: una por una: una frase nueva con una palabra de juicio hace fallar la prueba en vez de pasar inadvertida.
PINNED_JUDGMENT_LINES = (
    "aplicación. No aprueba ningún marco, no declara ninguna oportunidad, no firma nada, no puntúa nada, no asigna "
    "nada",
    "> Ninguna de estas etiquetas es un puntaje ni dice nada de quien decidió: son el resultado de comparar lo que "
    "el motor hizo con lo que el curso declaró esperar.",
    "- No hay puntaje, nivel, ranking ni tabla de posiciones, y de ninguna conducta se dice que estuviera bien o "
    "mal.",
    "casos ni añadirlos al banco; sin IA; sin puntaje, ranking ni tabla de posiciones; sin iniciar el piloto.",
)


def judgment_lines(text: str) -> list:
    """Cada línea donde aparece una palabra de juicio de la lista del repositorio."""
    found = []
    for line in text.splitlines():
        lowered = line.lower()
        if any(word in lowered for word in e2e.JUDGMENT_WORDS):
            found.append(line.strip())
    return found


def test_l3_every_judgment_word_in_the_document_is_a_pinned_negation():
    assert judgment_lines(DOCUMENT) == list(PINNED_JUDGMENT_LINES), (
        "el documento lleva una frase con una palabra de juicio que no está fijada; si es nueva, léela antes de "
        "fijarla")
    for line in PINNED_JUDGMENT_LINES:
        assert any(word in line for word in ("Ninguna", "No hay", "no puntúa", "sin puntaje")), (
            "una frase fijada tiene que ser una negación")


def test_l3_control_the_judgment_scan_is_not_vacuous():
    assert judgment_lines("este texto trae un puntaje y un ranking") == ["este texto trae un puntaje y un ranking"]
    assert judgment_lines("este texto no trae ninguna") == []
    assert any(word in str(e2e.JUDGMENT_WORDS) for word in ("puntaje", "correct"))


# == F · fuera de la aplicación ================================================================================
def test_f1_no_application_module_imports_this_and_nothing_here_touches_the_common_core_or_a_model():
    names = ("test_case_trajectories", "test_phase3_case_trajectories")
    importers = []
    for path in sorted(ROOT.glob("*.py")):
        if path.name.startswith("test_"):
            continue
        text = path.read_text(encoding="utf-8")
        if any(re.search(rf"\b(?:import|from)\s+{name}\b", text) for name in names):
            importers.append(path.name)
    assert importers == [], f"un módulo de la aplicación importa esto: {importers}"
    for name in names:
        tree = ast.parse((ROOT / f"{name}.py").read_text(encoding="utf-8"))
        imported = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported.update(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imported.add(node.module)
        assert not [item for item in imported if item.split(".")[0] == "clinical_core"]
        for forbidden in ("anthropic", "openai", "ai_client", "ai_analysis", "ai_interpreter", "llm"):
            assert not [item for item in imported if forbidden in item.lower()]
    assert MEASURED["deterministic"] == {"model_calls": 0, "random": False, "clock": False}


def test_f2_the_document_says_what_it_is_not():
    assert "No es una pantalla" in DOCUMENT
    assert "no declara ninguna oportunidad" in DOCUMENT or "no declara ninguna oportunidad" in DOCUMENT.lower()
    assert "La fisiología no se tocó." in DOCUMENT
    for item in tr.NOT_DONE:
        assert item in DOCUMENT
    for title, said in tr.OPEN_DECISIONS:
        assert said in DOCUMENT


def test_f3_every_trajectory_is_played_with_real_orders_and_a_real_clock():
    for item in MEASURED["trajectories"]:
        assert item["turns"], f"{item['id']} no tiene turnos"
        for turn in item["turns"]:
            assert turn["to_minute"] > turn["from_minute"], f"{item['id']} turno {turn['n']}: el reloj no avanzó"
            assert turn["limitations"] == [], (
                f"{item['id']} turno {turn['n']} trae una limitación: {turn['limitations']}")
            assert turn["not_carried_out"] == [], (
                f"{item['id']} turno {turn['n']} tiene una orden que no se ejecutó")


def test_f3_control_an_order_the_reader_does_not_recognise_does_carry_a_limitation():
    """Control: que las limitaciones estén vacías no serviría si nunca se llenaran."""
    played = e2e.play("pulmonary_edema_58m",
                      (e2e.ResidentTurn(text="Reassure the patient and give them a cup of tea."),))
    assert played["engine"][0]["limitations"], "una orden que el lector no reconoce tendría que traer limitación"


# == T · el tercer candidato ===================================================================================
def test_t1_the_third_candidate_is_an_existing_candidate_on_an_existing_bank_case():
    third = MEASURED["third_candidate"]
    candidate = e2e.candidates.by_id(third["candidate_id"])
    assert candidate.competency == third["competency"] == "R3-01"
    assert pack.modelled_actions(third["case_id"]) == ["calcium", "glucagon", "consult"]
    assert third["case_id"] not in {item.case_id for item in e2e.SETS}, (
        "el tercer candidato tiene que añadir un caso que el conjunto medido no tenía")


def test_t1_control_nothing_was_added_to_the_bank_or_declared():
    import clinical_cases
    ids = {variant.get("id") for family in clinical_cases.FAMILIES.values()
           for variant in family.get("variants") or ()}
    assert MEASURED["third_candidate"]["case_id"] in ids, "el caso tiene que ser uno que el banco ya tenía"
    assert "TRAJ-R3-01-BRADYCARDIA-CCB" not in ids, "esta línea no añadió ningún caso al banco"
    assert {item.id for item in e2e.candidates.CANDIDATES} == {
        "CC-R1-04-PULMONARY-EDEMA", "CC-R2-01-GI-BLEED", "CC-R1-06-HYPOGLYCEMIA", "CC-R3-01-BRADYCARDIA",
        "CC-R2-04-PULMONARY-EMBOLISM", "CC-R2-03-ACS"}, "esta línea no añadió ningún candidato al registro"


def test_t2_what_the_third_candidate_is_the_only_one_to_show_is_measured():
    # el efecto se va dentro del encuentro, y la segunda dosis no devuelve la primera respuesta
    contrast = tr.repeat_dose_contrast(BY_ID["TRAJ-R3-01-A"])
    assert contrast is not None
    by_field = {row["field"]: row for row in contrast["rows"]}
    assert by_field["hr"]["first_change"] > by_field["hr"]["second_change"] > 0
    assert by_field["sbp"]["first_change"] > by_field["sbp"]["second_change"] > 0
    # y el fármaco dirigido a otro mecanismo no se distingue de esperar en ninguna variable
    assert BY_ID["TRAJ-R3-01-B"]["turns"][0]["against_waiting"]["verdict"] == "INDISTINGUISHABLE"
    assert BY_ID["TRAJ-R3-01-B"]["turns"][1]["against_waiting"]["verdict"] == "DISTINGUISHABLE"


def test_t2_control_no_other_family_of_this_set_shows_a_waning_effect():
    """Control: la razón del tercer candidato sólo vale si las otras dos no lo demuestran."""
    for item in MEASURED["trajectories"]:
        if item["case_id"] == "bradycardia_ccb_68m":
            continue
        assert tr.repeat_dose_contrast(item) is None or all(
            row["first_change"] * row["second_change"] >= 0 for row in tr.repeat_dose_contrast(item)["rows"])
    assert tr.repeat_dose_contrast(BY_ID["TRAJ-R1-04-A"]) is None


def test_t3_the_other_variant_of_the_family_is_measured_and_not_assumed():
    other = MEASURED["third_candidate"]["the_other_variant"]
    assert other["declared_actions"] == ["atropine", "transcutaneous_pacing", "consult"]
    assert other["atropine"]["shows_nothing_within_the_horizon"] is True
    assert other["atropine"]["fate"] == ["EXECUTED"]
    assert other["pacing"]["fate"] == ["RECORDED_NOT_MODELLED"]
    assert other["pacing"]["shows_nothing_within_the_horizon"] is True


# -- P4 · la concesión que se cita es la VIGENTE, no una constante escrita -----------------------------------------
def test_p4_certified_domain_nombra_la_concesion_viva_y_no_una_sustituida():
    """`TD-295`: escritas como constantes, estas dos líneas nombraban la V3 y la V1, sustituidas 14 versiones atrás.
    Lo que se exige aquí no es «la V9» —eso volvería a ser una constante— sino que coincida con lo que la indirección
    del repositorio resuelve como viva, y que esa versión no esté entre las sustituidas."""
    import runtime_ne_grant as neg
    import runtime_pressure_grant as pg
    import test_grant_version as gv
    d = tr.certified_domain("gi_bleed_57m")
    assert d["pressure_grant"] == gv.live(pg).id
    assert d["norepinephrine_grant"] == gv.live(neg).id
    assert d["pressure_grant"] not in set(getattr(pg, "SUPERSEDED", {}))
    assert d["norepinephrine_grant"] not in set(getattr(neg, "SUPERSEDED", {}))


def test_p4_control_una_concesion_sustituida_no_se_cita(monkeypatch):
    """Control: si la resolución devolviera una versión que el módulo declara sustituida, tiene que notarse."""
    import runtime_pressure_grant as pg
    sustituidas = set(getattr(pg, "SUPERSEDED", {}))
    assert sustituidas, "el módulo tiene que declarar al menos una versión sustituida, o este control no mide nada"
    assert tr.certified_domain("gi_bleed_57m")["pressure_grant"] not in sustituidas
    assert len(sustituidas) >= 2, f"versiones sustituidas: {len(sustituidas)}"


def test_p4_control_fuera_de_la_concesion_no_se_nombra_ninguna():
    assert tr.certified_domain("pulmonary_edema_58m")["pressure_grant"] is None
    assert tr.certified_domain("pulmonary_edema_58m")["norepinephrine_grant"] is None
