"""P11-06: **los efectos del control definitivo de la fuente** en el laboratorio del candidato, con sus controles.

CÓMO SE LEE. Cada bloque mide **una** cosa y lleva su control positivo y su control negativo **al lado**, sobre los
**dos** casos de la familia (`gi_bleed_57m`, `gi_bleed_72f`). El par es siempre el mismo y se construye cambiando
**una** sola cosa:

  * el **brazo controlado** -- se consulta a gastroenterología y se transfunde;
  * el **brazo no controlado** -- exactamente las mismas órdenes **menos la interconsulta**.

La regla heredada es la que decide el procedimiento (`family_engine::_endoscopy_minute`: 60 minutos tras la consulta,
y sólo con el paciente reanimado), así que la transfusión no es un adorno: **sin sangre corriendo la hemostasia no
ocurre**, y eso está medido aquí abajo, no supuesto.

LO QUE ESTAS PRUEBAS **NO** DICEN. No validan clínicamente ninguna cifra, no aprueban ningún parámetro, no eligen
ninguna magnitud y no son una certificación. El candidato que corre es `PHASE2_AMENDMENT_7`, cuyo propio registro
dice `CANDIDATE`. **Ninguna persona docente ha revisado ninguna trayectoria de este laboratorio**, y los cinco
desenlaces del procedimiento siguen detrás de su propia compuerta, que este laboratorio no nombra ni lee.
"""
from __future__ import annotations

import ast
import os
import re
from contextlib import contextmanager
from pathlib import Path

import pytest

import candidate_lab
from candidate_lab import bedside, source_effect

ROOT = Path(__file__).resolve().parent
PACKAGE = ROOT / "candidate_lab"
CASES = ("gi_bleed_57m", "gi_bleed_72f")

#: El par. La única diferencia entre los dos brazos es la primera orden.
CONSULT = "Consult gastroenterology for urgent endoscopy. Reassess in 10 minutes."
NO_CONSULT = "Reassess in 10 minutes."
REST = ("Transfuse 2 units of packed red cells.", "Reassess in 30 minutes.",
        "Reassess in 30 minutes.", "Reassess in 30 minutes.")
#: Sin sangre corriendo la regla heredada difiere el procedimiento: este brazo es el control negativo de que la
#: hemostasia **no** es alcanzable sólo pidiéndola.
CRYSTALLOID_ONLY = ("Give 1 L of normal saline over 20 minutes.", "Reassess in 30 minutes.",
                    "Reassess in 30 minutes.", "Reassess in 30 minutes.")

#: Lo que el par mide, caso por caso. Son **lecturas**, no magnitudes elegidas: salen del propio núcleo.
CONTROL_MINUTE = 60
BLOOD_NOT_SHED_ML = 227.25
#: Los campos del panel en los que **un residente ve** la diferencia, y los que **no**. Medidos de uno en uno.
SEEN_BY_A_READER = ("sbp", "dbp", "map", "crt")
NO_SEPARATION_AT_ALL = ("hr", "spo2", "respiratory_rate", "mental_status", "lactate_mmol_l")
SEPARATES_BUT_NOT_AT_THE_READERS_ROUNDING = ("hemoglobin_g_dl",)


def _complete(store: str) -> dict:
    return {candidate_lab.FLAG: candidate_lab.MODE_ON,
            candidate_lab.SHADOW_FLAG: candidate_lab.SHADOW_MODE,
            candidate_lab.OFFLINE_CASES_FLAG: "1",
            candidate_lab.STORE_FLAG: str(store)}


@contextmanager
def _process(environ: dict):
    names = (set(environ) | {candidate_lab.FLAG, candidate_lab.SHADOW_FLAG, candidate_lab.OFFLINE_CASES_FLAG,
                             candidate_lab.STORE_FLAG, candidate_lab.SHADOW_FAMILIES_FLAG,
                             candidate_lab.CERTIFICATION_PREVIEW_FLAG}
             | set(candidate_lab.AUTHORITY_FLAGS) | set(candidate_lab.OTHER_ENVIRONMENTS)
             | set(candidate_lab.PILOT_FLAGS))
    saved = {name: os.environ.get(name) for name in names}
    try:
        for name in names:
            os.environ.pop(name, None)
        os.environ.update({key: str(value) for key, value in environ.items()})
        yield
    finally:
        for name, value in saved.items():
            if value is None:
                os.environ.pop(name, None)
            else:
                os.environ[name] = value


def _play(store: str, case_id: str, opening: str, rest=REST):
    from candidate_lab import session as session_module
    with _process(_complete(store)):
        lab = session_module.LabSession(case_id)
        for text in (opening,) + tuple(rest):
            lab.order(text)
        return lab


@pytest.fixture(scope="module")
def store(tmp_path_factory):
    return str(tmp_path_factory.mktemp("candidate_lab_source_effect"))


@pytest.fixture(scope="module")
def pair(store):
    """Los cuatro encuentros del par, jugados UNA vez: dos casos por dos brazos. Cuestan minutos de núcleo."""
    played = {}
    for case_id in CASES:
        played[(case_id, True)] = _play(store, case_id, CONSULT)
        played[(case_id, False)] = _play(store, case_id, NO_CONSULT)
    return played


# == a · el método: el contrafactual NO es un modelo del curso sin control =========================================

@pytest.mark.parametrize("case_id", CASES)
def test_a1_the_counterfactual_reproduces_the_real_uncontrolled_encounter_to_the_last_digit(pair, case_id):
    """El control positivo del MÉTODO entero, y el que lo sostiene todo.

    Si el curso contrafactual —el mismo insumo capturado repetido sin el contribuidor de la hemostasia— no fuera
    exactamente el que produce el mismo encuentro jugado sin la interconsulta, todo lo demás sería una comparación
    contra un curso inventado. Se mide, minuto a minuto, sobre los observables derivados y sobre los canales.
    """
    import runtime_shadow_families as layer
    controlled, uncontrolled = pair[(case_id, True)], pair[(case_id, False)]
    scenario = dict(controlled.enc.shadow.runner.replay_input().to_dict()["scenario"])
    hemostasis = layer._source_control_contributor_type()
    kept = [item for item in scenario["contributors"] if str(item.get("type")) != hemostasis]
    assert len(kept) == len(scenario["contributors"]) - 1, "the controlled arm carries exactly one haemostasis"
    trajectory, _anchors, _profile = layer.replay_trajectory({**scenario, "contributors": kept})
    derived = {int(item.minute): item for item in trajectory.derived()}
    real = {int(item.minute): dict(item.derived) for item in uncontrolled.core_minutes}
    assert real, "the uncontrolled arm ran minutes"
    for minute, row in real.items():
        counterfactual = derived.get(minute)
        assert counterfactual is not None, f"minute {minute} is missing from the counterfactual"
        for name in ("sbp", "dbp", "map", "monitor_rate_bpm", "spo2", "respiratory_rate", "crt_s", "lactate",
                     "consciousness_level"):
            assert getattr(counterfactual, name) == row[name], f"{name} at minute {minute}"
    channels = uncontrolled.state_channels()
    assert channels, "the uncontrolled arm's state channels travelled"
    for minute, row in channels.items():
        state = trajectory.states[int(minute)]
        assert layer._channels_of_state(state) == row, f"the state channels differ at minute {minute}"


@pytest.mark.parametrize("case_id", CASES)
def test_a2_the_only_difference_between_the_two_arms_is_the_haemostasis(pair, case_id):
    """El control negativo del método: quitado el contribuidor, los dos insumos capturados son el MISMO."""
    import json
    import runtime_shadow_families as layer
    hemostasis = layer._source_control_contributor_type()
    controlled = pair[(case_id, True)].enc.shadow.runner.replay_input().to_dict()["scenario"]
    uncontrolled = pair[(case_id, False)].enc.shadow.runner.replay_input().to_dict()["scenario"]
    assert controlled["anchors"] == uncontrolled["anchors"]
    assert controlled["profile"] == uncontrolled["profile"]
    assert controlled["minutes"] == uncontrolled["minutes"]
    assert sorted(json.dumps(item, sort_keys=True) for item in controlled["contributors"]
                  if str(item.get("type")) != hemostasis) == sorted(
        json.dumps(item, sort_keys=True) for item in uncontrolled["contributors"])
    assert [str(item.get("type")) for item in uncontrolled["contributors"]].count(hemostasis) == 0


# == b · el control POSITIVO: con el control, qué separó ===========================================================

@pytest.mark.parametrize("case_id", CASES)
def test_b1_with_the_control_the_source_separates_by_the_blood_it_did_not_shed(pair, case_id):
    effect = pair[(case_id, True)].source_control_effect()
    assert effect["refused"] is None, effect["refused"]
    assert effect["controlled_at"] == CONTROL_MINUTE
    assert effect["blood_not_shed_ml"] == BLOOD_NOT_SHED_ML
    identity = effect["the_volume_identity"]
    assert identity["holds"] is True, identity
    assert identity["difference_in_the_volume_channel_ml"] == BLOOD_NOT_SHED_ML
    assert source_effect.presentation_problems(effect) == []


@pytest.mark.parametrize("case_id", CASES)
def test_b2_exactly_four_of_the_panels_fields_show_the_difference_to_a_reader(pair, case_id):
    """Qué se **ve**, no qué se mueve: el redondeo del panel es el del motor heredado y decide lo que sirve."""
    effect = pair[(case_id, True)].source_control_effect()
    rows = {row["key"]: row for row in effect["rows"]}
    panel_keys = set(bedside.FIELD_KEYS)
    seen = sorted(key for key in effect["the_reader_sees_a_difference_in"] if key in panel_keys)
    assert seen == sorted(SEEN_BY_A_READER), seen
    for key in SEEN_BY_A_READER:
        row = rows[key]
        assert row["separates_in_the_core"] is True
        assert row["first_minute_this_quantity_separates"] == CONTROL_MINUTE
        assert row["the_reader_sees_with_the_control"] != row["the_reader_sees_without_the_control"]
        assert row["provenance"] == bedside.FROM_THE_CORE


@pytest.mark.parametrize("case_id", CASES)
def test_b3_five_fields_do_not_separate_at_all_and_one_separates_below_the_rounding(pair, case_id):
    """El control negativo **por campo**: cinco no se mueven en absoluto, y la hemoglobina se mueve y no se ve."""
    effect = pair[(case_id, True)].source_control_effect()
    rows = {row["key"]: row for row in effect["rows"]}
    for key in NO_SEPARATION_AT_ALL:
        row = rows[key]
        assert row["separates_in_the_core"] is False, f"{key} separates and it was not expected to"
        assert row["the_reader_sees_a_difference"] is False
        # *[`TD-1050`, 2026-12-31: `mental_status` sale de la comparación numérica y se exige por separado, abajo.
        # Su clave del núcleo es `label:mental_status`: nombra la PALABRA, y la capa declarada publica el número que
        # esa palabra traduce con otro nombre (`consciousness_level`), así que no hay serie de la etiqueta que
        # comparar y su diferencia es `None`, no 0,0. Antes el bucle la incluía y exigía `difference == 0.0`, que
        # pasaba cuando el campo era «no producido» y dejó de pasar cuando P13-05 lo convirtió en número del núcleo
        # con la regla de etiqueta del heredado. Lo que la sección afirma --que el control no separa nada que el
        # residente vea en estos cinco-- se sigue exigiendo para los cinco, y para éste con el enunciado que le
        # corresponde.]*
        if key == "mental_status":
            assert row["difference"] is None and row["largest_absolute_difference"] is None
            assert "WORD" in (row["nothing_to_compare_because"] or "")
            continue
        assert row["difference"] == 0.0
        assert row["largest_absolute_difference"] is None
    assert sorted(effect["the_core_separates_but_the_reader_does_not_see_it_in"]) == sorted(
        SEPARATES_BUT_NOT_AT_THE_READERS_ROUNDING)
    haemoglobin = rows["hemoglobin_g_dl"]
    assert haemoglobin["separates_in_the_core"] is True
    assert haemoglobin["the_reader_sees_a_difference"] is False
    assert 0.0 < abs(haemoglobin["difference"]) < 0.05, haemoglobin["difference"]


@pytest.mark.parametrize("case_id", CASES)
def test_b4_the_two_courses_are_identical_before_the_control_minute(pair, case_id):
    """El control negativo más fuerte: antes del minuto del control no hay **ninguna** diferencia que atribuir."""
    effect = pair[(case_id, True)].source_control_effect()
    assert effect["identical_before_the_control"] is True
    assert effect["first_minute_they_differ"] == CONTROL_MINUTE


@pytest.mark.parametrize("case_id", CASES)
def test_b6_the_blood_not_shed_is_a_reading_of_this_runs_own_series_and_not_a_parameter(pair, case_id):
    """La cifra se puede reconstruir **del propio libro de sangre** de la corrida controlada, minuto a minuto.

    Antes del control la fuente pierde una cantidad constante por minuto; desde el control pierde otra. La sangre que
    no se derramó es la suma de las diferencias, minuto por minuto, desde el minuto del control. Si la cifra no
    saliera de ahí, sería un parámetro disfrazado de medición.
    """
    lab = pair[(case_id, True)]
    channels = lab.state_channels()
    minutes = sorted(channels)
    control = CONTROL_MINUTE

    def shed(minute):
        return float((channels[minute].get("blood") or {}).get("shed_ml"))

    before = {round(shed(minute) - shed(minute - 1), 6) for minute in minutes
              if minutes[0] < minute < control}
    assert len(before) == 1, f"the untreated loss is not one constant: {sorted(before)}"
    untreated = before.pop()
    spared = sum(untreated - (shed(minute) - shed(minute - 1))
                 for minute in minutes if minute >= control)
    assert round(spared, 6) == BLOOD_NOT_SHED_ML
    assert lab.source_control_effect()["blood_not_shed_ml"] == BLOOD_NOT_SHED_ML


@pytest.mark.parametrize("case_id", CASES)
def test_b7_the_oxygen_debt_does_not_tell_a_controlled_source_from_an_uncontrolled_one(pair, case_id):
    """Reproduce, **de forma independiente**, la limitación que el cierre de la etapa 5 ya había declarado.

    «En un paciente bien reanimado la deuda se aclara a su propia constante y **no distingue** un control logrado de
    uno fallido: la presión y el relleno sí.» Aquí la deuda sale **idéntica al último dígito** en los dos brazos,
    mientras la presión y el relleno separan. No se corrige: se mide y se dice.
    """
    raw = pair[(case_id, True)].enc.shadow.source_control_effect()
    debt = raw["quantities"]["D"]
    assert debt["separates"] is False
    assert debt["with_the_control_at_the_last_minute"] == debt["without_the_control_at_the_last_minute"]
    for name in ("map", "crt_s"):
        assert raw["quantities"][name]["separates"] is True


@pytest.mark.parametrize("case_id", CASES)
def test_b5_the_fields_the_core_does_not_produce_carry_no_value_and_say_why(pair, case_id):
    effect = pair[(case_id, True)].source_control_effect()
    for row in effect["rows"]:
        if row["provenance"] in (bedside.NOT_PRODUCED, bedside.REFUSED_FOR_THIS_PROFILE):
            assert row["with_the_control"] is None and row["without_the_control"] is None
            assert str(row["nothing_to_compare_because"]).strip()
            assert row["the_reader_sees_a_difference"] is False


# == c · el control NEGATIVO: sin el control, nada que leer y lo dice ==============================================

@pytest.mark.parametrize("case_id", CASES)
def test_c1_without_the_consult_there_is_no_control_and_the_reading_refuses(pair, case_id):
    """Fallar cerrado: la lectura **dice** que la fuente nunca se controló, en vez de enseñar ceros."""
    import runtime_shadow_families as layer
    lab = pair[(case_id, False)]
    raw = lab.enc.shadow.source_control_effect()
    assert raw["refused"] == layer.SOURCE_CONTROL_NEVER_HAPPENED
    assert raw["controlled_at"] is None
    assert raw["quantities"] == {}
    assert str(raw.get("why") or "").strip(), "a refusal says why, and this one names the legacy rule"
    effect = lab.source_control_effect()
    assert effect["refused"] == layer.SOURCE_CONTROL_NEVER_HAPPENED
    assert effect["blood_not_shed_ml"] is None, "no blood was spared, and None is not 0.0"
    assert effect["the_reader_sees_a_difference_in"] == []


@pytest.mark.parametrize("case_id", CASES)
def test_c2_without_the_control_no_row_carries_a_value(pair, case_id):
    effect = pair[(case_id, False)].source_control_effect()
    for row in effect["rows"]:
        assert row["with_the_control"] is None, row["key"]
        assert row["without_the_control"] is None, row["key"]
        assert row["separates_in_the_core"] is False
        assert str(row["nothing_to_compare_because"]).strip(), row["key"]


@pytest.mark.parametrize("case_id", CASES)
def test_c3_the_source_record_agrees_with_the_two_arms(pair, case_id):
    """P11-03 y P11-06 leen el mismo núcleo: el registro y el efecto no pueden decir cosas distintas."""
    controlled = pair[(case_id, True)].source_control()["modules"]["gi_haemorrhage"]
    uncontrolled = pair[(case_id, False)].source_control()["modules"]["gi_haemorrhage"]
    assert controlled["controlled_at"] == CONTROL_MINUTE
    assert uncontrolled["the_source_was_never_controlled_in_this_run"] is True
    assert uncontrolled["controlled_at"] is None
    effect = pair[(case_id, True)].source_control_effect()
    shed = next(row for row in effect["rows"] if row["key"] == "source_shed_ml")
    assert shed["per_minute_before_the_control"] == controlled["rate_ml_per_min_before"]
    assert shed["per_minute_after_the_control"] == controlled["rate_ml_per_min_after"]


@pytest.mark.parametrize("case_id", CASES)
def test_c4_asking_for_the_endoscopy_without_resuscitating_does_not_control_the_source(store, case_id):
    """Por qué la transfusión está en el par: la regla heredada difiere el procedimiento sin reanimación.

    Es un control negativo del propio montaje. Si la hemostasia ocurriera sólo por pedirla, el par mediría otra
    cosa, y la lectura del efecto no podría distinguir el control de la reanimación que lo hace posible.
    """
    lab = _play(store, case_id, CONSULT, rest=CRYSTALLOID_ONLY)
    assert lab.enc.state.get("family_state", {}).get("endoscopy_at") is None
    assert lab.source_control()["modules"]["gi_haemorrhage"][
        "the_source_was_never_controlled_in_this_run"] is True


# == d · los CINCO desenlaces: uno se puede mostrar y cuatro no, con la razón ======================================

def test_d1_the_five_names_are_exactly_the_ones_the_declared_study_names():
    """La copia de los cinco nombres queda **fijada** a su origen: no hay una segunda declaración que se desvíe."""
    import test_gi_source_control_closure as closure
    import test_gi_source_control_stages as stages
    assert source_effect.THE_FIVE_OUTCOMES == tuple(stages.OUTCOME_NAMES) + (closure.REPEAT,)
    assert source_effect.THE_FIVE_OUTCOMES == tuple(closure.OUTCOME_NAMES)
    assert source_effect.THE_ONE_THE_LAB_CAN_SHOW == stages.SUCCESSFUL


def test_d2_the_one_the_lab_can_show_is_the_one_whose_share_the_cases_declare():
    """Medido, no supuesto: el único desenlace que el laboratorio puede mostrar es el que coincide con la fracción
    residual que el adaptador registrado lee del propio caso, en **los dos** casos."""
    import test_gi_source_control_stages as stages
    from clinical_core import legacy_adapter
    declared = float(stages.OUTCOMES[source_effect.THE_ONE_THE_LAB_CAN_SHOW]["bleeding_after"])
    for case_id in CASES:
        writer = legacy_adapter.haemorrhage_from_legacy(legacy_adapter.bank_case(case_id))
        assert float(writer.fraction_after_hemostasis) == declared, case_id
    # Y los otros cuatro: cada uno necesita algo que el módulo certificado no tiene -- otra fracción, o que la
    # fracción cambie una segunda vez. El quinto no vive en la declaración de las cuatro etapas y por eso no está.
    for name in source_effect.WHY_THE_OTHER_FOUR_HAVE_NO_OBSERVABLE:
        row = stages.OUTCOMES.get(name)
        if row is None:
            assert name == source_effect.THE_FIVE_OUTCOMES[-1], name
            continue
        assert float(row["bleeding_after"]) != declared or row["rebleeds_after_min"] is not None, name


@pytest.mark.parametrize("case_id", CASES)
def test_d3_the_run_shows_that_one_outcome_and_names_the_four_it_cannot(pair, case_id):
    effect = pair[(case_id, True)].source_control_effect()
    five = effect["the_five_outcomes"]
    assert five["the_one_this_lab_can_show"] == source_effect.THE_ONE_THE_LAB_CAN_SHOW
    assert sorted(five["the_four_with_no_observable_here"]) == sorted(
        name for name in source_effect.THE_FIVE_OUTCOMES if name != source_effect.THE_ONE_THE_LAB_CAN_SHOW)
    for name, reason in five["the_four_with_no_observable_here"].items():
        assert str(reason).strip(), name
    fraction = next(row for row in effect["rows"] if row["key"] == "source_bleeding_fraction")
    assert fraction["with_the_control"] == 0.1 and fraction["without_the_control"] == 1.0


@pytest.mark.parametrize("case_id", CASES)
def test_d4_the_share_never_goes_back_up_so_a_rebleed_has_no_observable_here(pair, case_id):
    """La razón estructural de dos de los cuatro, medida sobre la corrida: la fracción no vuelve a subir."""
    lab = pair[(case_id, True)]
    changes = lab.source_control()["modules"]["gi_haemorrhage"]["every_change_of_the_remaining_share"]
    shares = [row["share"] for row in changes]
    assert shares == sorted(shares, reverse=True), shares
    assert len(set(shares)) == 2, shares


# == e · el laboratorio no nombra la compuerta del estudio ni importa sus módulos ==================================

def test_e1_the_package_names_neither_the_studys_gate_nor_its_modules():
    """Lo que la frontera promete, comprobado sobre la fuente: el laboratorio **no** lee el mecanismo cerrado."""
    forbidden_text = "MRS_PHASE5_GI_SOURCE_CONTROL"
    forbidden_imports = {"test_gi_source_control_stages", "test_gi_source_control_closure"}
    for path in sorted(PACKAGE.rglob("*.py")):
        text = path.read_text(encoding="utf-8")
        assert forbidden_text not in text, f"{path.name} names the study's gate"
        names = set()
        for node in ast.walk(ast.parse(text)):
            if isinstance(node, ast.Import):
                names.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.level == 0:
                names.add((node.module or "").split(".")[0])
        assert not (names & forbidden_imports), f"{path.name} imports {names & forbidden_imports}"


def _top_level_imports(text: str) -> set:
    names = set()
    for node in ast.walk(ast.parse(text)):
        if isinstance(node, ast.Import):
            names.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.level == 0:
            names.add((node.module or "").split(".")[0])
    return names


#: Lo ÚNICO del repositorio que la capa de presentación puede importar, y el motivo es medido y no una concesión:
#: *[2027-01-01, `TD-3201`: `source_control_outcomes` es la capa importable de los cinco desenlaces que
#: `docs/PHASE13_GI_SOURCE_CONTROL_REACH.md` §6 declaró como entregable, y **no importa nada del repositorio**. Esa
#: es la razón por la que se admite, y por eso la segunda aserción de esta prueba la **mide** en vez de suponerla:
#: mientras lo admitido no importe nada, admitirlo no puede abrir ningún camino al núcleo ni a la capa de la Fase 3.
#: Si algún día esa capa importara algo del repositorio, esta prueba falla antes de que el camino exista.]*
THE_ONLY_REPOSITORY_IMPORT_ALLOWED = "source_control_outcomes"
#: Lo que esa capa sí puede importar: nada del repositorio. `ast` y `pathlib` son de la biblioteca estándar y los
#: usa dentro de su propia comprobación de que no hay ningún sorteo en su fuente.
WHAT_THE_ALLOWED_LAYER_MAY_IMPORT = {"typing", "types", "__future__", "ast", "pathlib"}


def test_e2_the_presentation_module_imports_nothing_but_its_own_package():
    """El mismo aislamiento del resto del paquete: no importa la capa de la Fase 3 ni el núcleo.

    Y la transitividad del único import del repositorio que se admite queda **medida**, no supuesta.
    """
    text = (PACKAGE / "source_effect.py").read_text(encoding="utf-8")
    names = _top_level_imports(text)
    assert names <= {"typing", "__future__", THE_ONLY_REPOSITORY_IMPORT_ALLOWED}, names
    assert "clinical_core" not in text and "runtime_shadow" not in text
    allowed = Path(__file__).resolve().parent / THE_ONLY_REPOSITORY_IMPORT_ALLOWED / "__init__.py"
    allowed_text = allowed.read_text(encoding="utf-8")
    assert _top_level_imports(allowed_text) <= WHAT_THE_ALLOWED_LAYER_MAY_IMPORT, _top_level_imports(allowed_text)
    assert "clinical_core" not in _top_level_imports(allowed_text)


# == f · la frontera de desarrollo, literal y dentro del dato ======================================================

@pytest.mark.parametrize("case_id", CASES)
def test_f1_the_development_boundary_travels_inside_the_reading_word_for_word(pair, case_id):
    from candidate_lab import session as session_module
    effect = pair[(case_id, True)].source_control_effect()
    assert effect["what_control_does_not_mean"] == session_module.SOURCE_CONTROL_IS_NOT
    for claim in ("cured", "bleeding is over", "management is complete", "discharge is safe"):
        assert claim in effect["what_control_does_not_mean"], claim
    assert str(effect["is_not"]).strip() and str(effect["is_not_the_failed_outcome"]).strip()
    assert "FAILED" in effect["is_not_the_failed_outcome"]


@pytest.mark.parametrize("breakage,expected", [
    ({"what_control_does_not_mean": ""}, "the development boundary does not travel inside the reading"),
    ({"what_control_does_not_mean": "the bleeding stopped"}, "the development boundary is not the published one"),
    ({"record_type": "SOMETHING_ELSE"}, "the reading does not say what it is"),
])
def test_f2_the_presentation_gate_speaks_when_the_boundary_is_lost(pair, breakage, expected):
    """Control positivo de la compuerta de presentación: cada rotura inyectada la hace hablar."""
    effect = dict(pair[(CASES[0], True)].source_control_effect())
    assert source_effect.presentation_problems(effect) == []
    effect.update(breakage)
    problems = source_effect.presentation_problems(effect)
    assert any(expected in str(problem) for problem in problems), problems


def test_f3_the_gate_refuses_a_difference_the_core_does_not_produce(pair):
    """Y la rotura que de verdad importa: enseñar una diferencia que el núcleo no produjo."""
    effect = dict(pair[(CASES[0], True)].source_control_effect())
    rows = [dict(row) for row in effect["rows"]]
    quiet = next(row for row in rows if row["key"] == "hr")
    quiet["the_reader_sees_a_difference"] = True
    effect["rows"] = rows
    problems = source_effect.presentation_problems(effect)
    assert any("a difference the core does not produce" in str(problem) for problem in problems), problems


def test_f4_the_gate_refuses_a_value_in_a_field_the_core_does_not_produce(pair):
    effect = dict(pair[(CASES[0], True)].source_control_effect())
    rows = [dict(row) for row in effect["rows"]]
    refused = next(row for row in rows if row["provenance"] == bedside.REFUSED_FOR_THIS_PROFILE)
    refused["with_the_control"] = 7.35
    effect["rows"] = rows
    problems = source_effect.presentation_problems(effect)
    assert any("carries a value" in str(problem) for problem in problems), problems


# == g · el expediente y la página ================================================================================

@pytest.mark.parametrize("case_id", CASES)
def test_g1_the_dossier_carries_the_effect_and_still_passes_its_own_gate(pair, case_id):
    from candidate_lab import session as session_module
    dossier = pair[(case_id, True)].dossier("source_effect_positive_control")
    assert session_module.panel_problems(dossier) == []
    effect = dossier["source_control_effect"]
    assert effect["record_type"] == "CANDIDATE_PHYSIOLOGY_LAB_SOURCE_EFFECT"
    assert effect["controlled_at"] == CONTROL_MINUTE
    assert source_effect.presentation_problems(effect) == []


def test_g2_the_declared_fields_are_the_panels_plus_the_sources_own():
    assert source_effect.FIELD_KEYS[:len(bedside.FIELD_KEYS)] == bedside.FIELD_KEYS
    assert source_effect.FIELD_KEYS[len(bedside.FIELD_KEYS):] == tuple(
        field.key for field in source_effect.SOURCE_FIELDS)
    for field in source_effect.SOURCE_FIELDS:
        assert field.key not in bedside.BY_KEY, f"{field.key} would be a second declaration of a panel field"
        assert field.core and field.core.startswith(bedside.STATE_PREFIX)
        assert bedside.ROUNDING.get(field.key) is None, "no resident reads these, so no rounding is copied"


def test_g3_the_quantity_of_each_field_is_derived_from_the_panel_and_not_a_second_table():
    # *[`TD-1050`, 2026-12-31: antes se exigía `name == str(field.core).removeprefix(bedside.STATE_PREFIX)`, que
    # escribía aquí el único prefijo que esta capa conocía. El laboratorio declara CUATRO --`state:`, `gas:`,
    # `setting:` y `label:`-- y la resolución los lee ahora de `bedside`. Lo que la sección protege no cambia: el
    # nombre sale del propio campo y no de una segunda tabla; por eso los prefijos se leen de allí también aquí, y
    # la clave de etiqueta se exige aparte, porque NO nombra una cantidad publicada.]*
    numericos = (bedside.STATE_PREFIX, bedside.GAS_PREFIX, bedside.SETTING_PREFIX)
    for field in bedside.FIELDS:
        name = source_effect._quantity_of(field)
        if field.core is None or str(field.core).startswith(bedside.LABEL_PREFIX):
            assert name is None
            continue
        esperado = str(field.core)
        for prefix in numericos:
            esperado = esperado.removeprefix(prefix)
        assert name == esperado
    assert any(str(f.core or "").startswith(bedside.LABEL_PREFIX) for f in bedside.FIELDS), "sin campo de etiqueta la rama anterior no se ejercita"


# == h · la página: los efectos se VEN, y una página que revienta es peor que una sección ausente ==================

def test_h1_the_page_draws_the_effects_once_the_control_has_happened(tmp_path):
    """Que sea «visible en el laboratorio» se comprueba dibujando la página real, no leyendo el código.

    Se abre **el mismo archivo** que se le dice a una persona que abra (`candidate_lab/launch.py`), se juega la
    secuencia que lleva al control —la interconsulta y la transfusión, porque sin sangre corriendo la regla heredada
    difiere el procedimiento— y se exige que la sección esté, que no haya **ni una** excepción y que lo que se
    enseñe lleve la frontera de desarrollo.
    """
    pytest.importorskip("streamlit.testing.v1")
    from streamlit.testing.v1 import AppTest
    from candidate_lab import session as session_module
    where = tmp_path / "store"
    where.mkdir()
    with _process(_complete(str(where))):
        app = AppTest.from_file(str(PACKAGE / "launch.py"), default_timeout=900)
        try:
            app.run()
        except RuntimeError as error:                      # pragma: no cover - tiempos de espera ambientales
            pytest.skip(f"AppTest could not run in this environment: {error}")
        assert [str(item.value) for item in app.exception] == []
        app.button[0].click().run()
        assert [str(item.value) for item in app.exception] == []
        for text in (CONSULT, "Transfuse 2 units of packed red cells.", "Reassess in 30 minutes.",
                     "Reassess in 30 minutes."):
            app.text_area[0].set_value(text)
            [button for button in app.button if button.label == "Send"][0].click().run()
            assert [str(item.value) for item in app.exception] == [], text
    headings = [item.value for item in app.subheader]
    assert any("What controlling the source changed in the patient" in text for text in headings), headings
    body = " ".join([str(item.value) for item in app.markdown] + [str(item.value) for item in app.caption]
                    + [str(item.value) for item in app.warning])
    # La cifra de sangre no derramada **depende del horizonte**, y por eso aquí se exige su forma y su signo y no
    # un número: la página no tiene por qué llegar al mismo minuto que el par de arriba, y fijar la cifra aquí
    # confundiría una lectura con una constante.
    spared = re.search(r"blood NOT shed: \*\*([0-9.]+) mL\*\*", body)
    assert spared is not None, body[:2000]
    assert float(spared.group(1)) > 0.0
    assert f"Control at minute **{CONTROL_MINUTE}**" in body
    assert session_module.SOURCE_CONTROL_IS_NOT in body, "the development boundary is on the page"
    assert "declared outcomes" in body and "this lab can show" in body
