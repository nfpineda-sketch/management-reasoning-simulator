"""Formative assignment and objective-visibility contracts for the pilot."""

import ast
import builtins
from copy import deepcopy
from datetime import datetime, timezone
import json
import os
from pathlib import Path
from types import SimpleNamespace
import unittest

from account_store import AccountError
from curriculum import (CHALLENGES, LEGACY_ENGINE_CHALLENGES, assign_challenge, assignable_challenges,
                        eligible_challenges, evidence_summary)


def evidence_payload(complete=False):
    if not complete:
        return {"session": {"management_trace": [], "decision_review": {}}}
    return {"session": {
        "management_trace": [{
            "execution_status": "executed",
            "reasoning": {
                "problem_representation": "The rhythm may be contributing to poor perfusion.",
                "management_priority": "Restore perfusion.",
                "expected_effect": "I expect improved perfusion if the rhythm is contributing.",
            },
            "interpreted_action": [{"type": "reassessment", "delay_min": 0}],
        }],
        "decision_review": {"d1": {
            "working_model_update": "Persistent poor perfusion suggests an additional process.",
            "priority_trigger": "The repeat examination remains abnormal.",
            "alternative_action": "Review evidence for other circulatory mechanisms.",
            "expected_response_reassessment": "Compare several perfusion observations again.",
        }},
    }}


def attempt(challenge_id, position, complete_evidence=False, **overrides):
    record = {
        "challenge_id": challenge_id, "status": "completed", "is_sandbox": False,
        "updated_at": f"2026-01-{position:02d}T12:00:00Z",
        "payload": evidence_payload(complete_evidence),
    }
    record.update(overrides)
    return record


class AssignmentTests(unittest.TestCase):
    def test_only_implemented_challenges_within_assigned_year_are_eligible(self):
        year_one = {"R1-03", "R1-04", "R1-05", "R1-06", "R1-07"}
        year_two = year_one | {"R2-01", "R2-02", "R2-03", "R2-04", "R2-05"}
        self.assertEqual(set(eligible_challenges(1)), year_one)
        self.assertEqual(set(eligible_challenges(2)), year_two)
        self.assertEqual(set(eligible_challenges(3)), year_two | {"R3-01"})
        for year in (0, 4, -1, True, False, 1.0, 1.9, "1", None):
            with self.subTest(year=year), self.assertRaises(ValueError):
                eligible_challenges(year)

    def test_new_resident_assignment_is_reproducible_and_never_uses_later_year(self):
        for seed in range(30):
            result = assign_challenge(1, [], seed)
            self.assertIn(result["challenge_id"], eligible_challenges(1))
            self.assertEqual(CHALLENGES[result["challenge_id"]]["year"], 1)
            self.assertEqual(result, assign_challenge(1, [], seed))
            self.assertEqual(result["reason"], "initial_exposure")

    def test_active_abandoned_and_sandbox_attempts_do_not_confer_exposure(self):
        excluded = [
            attempt("R1-03", 1, True, status="active"),
            attempt("R1-04", 2, True, status="abandoned"),
            attempt("R2-01", 3, True, status="active"),
            attempt("R1-03", 4, True, is_sandbox=True),
            attempt("R1-04", 5, True, is_sandbox=True),
            attempt("R2-01", 6, True, is_sandbox=True),
        ]
        for seed in range(10):
            self.assertEqual(assign_challenge(2, excluded, seed), assign_challenge(2, [], seed))

    def test_initial_exposure_precedes_repeating_an_evidence_gap(self):
        # Every other assignable challenge has been completed, with evidence gaps.
        attempts = [attempt(key, index) for index, key in enumerate(
            (key for key in assignable_challenges(2) if key != "R2-05"), 1)]
        result = assign_challenge(2, attempts, 17)
        self.assertEqual(result["challenge_id"], "R2-05")
        self.assertEqual(result["reason"], "initial_exposure")

    def test_revisit_uses_latest_evidence_and_interleaves(self):
        records = [attempt(key, index, True) for index, key in enumerate(
            (key for key in assignable_challenges(2) if key not in {"R1-05", "R1-06", "R2-02"}), 1)]
        offset = len(records)
        records.extend([
            attempt("R1-05", offset + 1),
            attempt("R1-05", offset + 2, True),  # Earlier absence is no longer the latest evidence.
            attempt("R1-06", offset + 3),
            attempt("R2-02", offset + 4, True),
        ])
        chosen = assign_challenge(2, records, 17)
        self.assertEqual(chosen["challenge_id"], "R1-06")
        self.assertEqual(chosen["reason"], "interleaved_evidence_review")
        records.append(attempt("R1-06", offset + 5))
        self.assertNotEqual(assign_challenge(2, records, 17)["challenge_id"], "R1-06")

    def test_a_resident_is_never_assigned_a_legacy_engine_challenge(self):
        # Phase 0 (0C): R1-03, R1-04 and R2-01 run on the legacy PS001 engine, which the
        # pilot excludes. Whatever the resident has completed, the automatic assignment
        # never gives them, and their past attempts never decide the next assignment.
        for year in (1, 2, 3):
            everything_else = [attempt(key, index, True) for index, key in enumerate(assignable_challenges(year), 1)]
            for seed in range(40):
                for records in ([], everything_else, everything_else + [attempt("R1-03", 90)]):
                    chosen = assign_challenge(year, records, seed)["challenge_id"]
                    self.assertNotIn(chosen, LEGACY_ENGINE_CHALLENGES)
        self.assertEqual(set(eligible_challenges(1)) - set(assignable_challenges(1)), {"R1-03", "R1-04"})
        self.assertEqual(set(eligible_challenges(2)) - set(assignable_challenges(2)), {"R1-03", "R1-04", "R2-01"})
        # The legacy challenges stay in the catalogue for the faculty sandbox and the migration.
        self.assertTrue(LEGACY_ENGINE_CHALLENGES <= set(CHALLENGES))

    def test_case_outcome_never_creates_evidence_or_mastery(self):
        records = [attempt(key, i) for i, key in enumerate(CHALLENGES, 1)]
        favorable = deepcopy(records)
        adverse = deepcopy(records)
        for record in favorable:
            record["payload"]["session"]["state"] = {"observable": {"sbp": 120, "rhythm": "Sinus rhythm"}}
        for record in adverse:
            record["payload"]["session"]["state"] = {"hidden": {"cardiac_arrest": True}, "observable": {"sbp": 0}}
        self.assertEqual(assign_challenge(2, favorable, 17), assign_challenge(2, adverse, 17))
        self.assertEqual(assign_challenge(2, favorable, 17)["competence_decision"], "Not assessed automatically")
        for result in (evidence_summary(favorable[0]["payload"]), evidence_summary(adverse[0]["payload"])):
            self.assertTrue(all(not value for value in result["recorded"].values()))

    def test_evidence_is_explicit_with_displayed_decision_ordinals(self):
        payload = evidence_payload(True)
        payload["session"]["management_trace"].insert(0, {
            "execution_status": "clarification_required",
            "reasoning": {"problem_representation": "An incomplete order requires clarification."},
            "interpreted_action": [{"type": "reassessment"}],
        })
        result = evidence_summary(payload)
        # These are the displayed Management Trace decision ordinals, not raw
        # array positions; clarification-only entries are not displayed decisions.
        self.assertEqual(result["recorded"]["working_model"], [1])
        self.assertEqual(result["recorded"]["reassessment"], [1])
        self.assertEqual(result["recorded"]["reflection"], ["d1"])
        self.assertIn("does not establish", result["interpretation"])

    def test_planned_reassessment_and_partial_reflection_are_not_counted_as_complete(self):
        payload = evidence_payload(True)
        event = payload["session"]["management_trace"][0]
        event["interpreted_action"] = [{"type": "cardioversion"}]
        event["reasoning"]["reassessment"] = "I will check perfusion later."
        payload["session"]["decision_review"]["d1"]["expected_response_reassessment"] = "  "
        result = evidence_summary(payload)["recorded"]
        self.assertEqual(result["reassessment"], [])
        self.assertEqual(result["reflection"], [])
        self.assertEqual(result["working_model"], [1])

    def test_deferred_or_terminal_locked_actions_do_not_supply_executed_evidence(self):
        payload = evidence_payload(True)
        event = payload["session"]["management_trace"][0]
        payload["session"]["management_trace"] = [
            dict(event, execution_status="deferred"),
            dict(event, execution_status="terminal_locked"),
            event,
        ]
        result = evidence_summary(payload)["recorded"]
        self.assertEqual(result["reassessment"], [2])
        self.assertEqual(result["working_model"], [2])


class FakeStreamlit:
    def __init__(self, session=None):
        self.session_state = session or {}
        self.query_params = {}
        self.rendered = []
        self.selectors = []
        self.sidebar = self
        self.navigation = []

    def subheader(self, value):
        self.rendered.append(str(value))

    caption = subheader
    write = subheader
    json = subheader
    dataframe = lambda self, value, **kwargs: self.subheader(value)

    def button(self, *args, **kwargs):
        return False

    def expander(self, value, **kwargs):
        self.rendered.append(str(value))
        return self

    def __enter__(self):
        return self

    def __exit__(self, *args):
        pass

    def selectbox(self, label, options, **kwargs):
        self.selectors.append(str(label))
        return list(options)[0]

    def radio(self, label, options, **kwargs):
        self.navigation.append((str(label), list(options)))
        return list(options)[kwargs.get("index", 0)]


#: Lo que se compila del módulo real, y no se sustituye por un doble. Las dos primeras son las pantallas que estas
#: pruebas miran; `active_attempt_of` es el ayudante de nivel de módulo que `render_dashboard` llama desde `TD-440`,
#: y se compila del MISMO archivo para que lo que corra aquí sea la elección del intento activo de la página y no
#: una lambda que diga que sí.
FROM_THE_MODULE = ("render_dashboard", "render_learning_focus", "active_attempt_of", "_date",
                   "faculty_encounter_labels")
#: Las constantes de nivel de módulo que esas funciones leen. Se compilan igual, del mismo archivo.
CONSTANTS_FROM_THE_MODULE = ("SINGLE_ACTIVE_ATTEMPT_BARRIER", "MORE_THAN_ONE_OPEN")


def module_nodes(include=None, constants=None):
    """Los nodos del módulo que este arnés compila, en el orden del archivo."""
    path = Path(__file__).with_name("curriculum_runtime.py")
    tree = ast.parse(path.read_text())
    want = set(FROM_THE_MODULE if include is None else include)
    want_constants = set(CONSTANTS_FROM_THE_MODULE if constants is None else constants)
    nodes = []
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name in want:
            nodes.append(node)
        elif isinstance(node, ast.Assign) and any(isinstance(target, ast.Name) and target.id in want_constants
                                                  for target in node.targets):
            nodes.append(node)
    return path, nodes


def free_names(nodes):
    """Los nombres que esos nodos LEEN y no atan ellos mismos: los que el arnés tiene que poner en el espacio."""
    bound, used = set(), set()
    for node in nodes:
        for inner in ast.walk(node):
            if isinstance(inner, ast.Name):
                (bound if isinstance(inner.ctx, (ast.Store, ast.Del)) else used).add(inner.id)
            elif isinstance(inner, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                bound.add(inner.name)
            elif isinstance(inner, ast.arg):
                bound.add(inner.arg)
            elif isinstance(inner, ast.ExceptHandler) and inner.name:
                bound.add(inner.name)
            elif isinstance(inner, (ast.Import, ast.ImportFrom)):
                for alias in inner.names:
                    bound.add((alias.asname or alias.name).split(".")[0])
    return used - bound


def namespace_gaps(fake_st, include=None):
    """Lo que al espacio enumerado a mano le falta para que esas funciones no se caigan con `NameError`."""
    _, nodes = module_nodes(include=include)
    namespace = runtime_namespace(fake_st)
    return sorted(free_names(nodes) - set(namespace) - {node.name for node in nodes
                                                        if isinstance(node, ast.FunctionDef)} - set(dir(builtins)))


def runtime_functions(fake_st):
    path, selected = module_nodes()
    namespace = runtime_namespace(fake_st)
    exec(compile(ast.Module(body=selected, type_ignores=[]), str(path), "exec"), namespace)
    return namespace


def runtime_namespace(fake_st):
    from screen_language import rows as _rows, t as _t  # the screens' own words (Idioma 4c)
    return {"st": fake_st, "CHALLENGES": CHALLENGES, "_t": _t, "_rows": _rows,
                 "render_progress_dashboard": lambda context, title=None: None,
                 # Separate panes with their own tests; what these tests watch
                 # is which objective labels reach a learner.
                 "_render_rubric_profile": lambda context, user_id=None: None,
                 "_render_resident_page": lambda context, view: None,
                 "_render_setup": lambda context: False,
                 "_awaiting_review": lambda context: {},
                 "_render_directives": lambda context: None,
                 # The catalogue's review cases and panel have their own tests
                 # (test_catalog_review_in_the_sandbox); none is offered here.
                 "review_options": lambda challenge_id: {},
                 "_render_catalog_review": lambda context: None,
                 # The image bank's panel too (test_the_room_shows_the_bank).
                 "render_image_bank": lambda context: None,
                 # And the review of the cases' Spanish (test_case_text).
                 "render_case_text_review": lambda context: None,
                 # And the review of the rubric descriptors' Spanish (test_rubric_text).
                 "render_rubric_text_review": lambda context: None,
                 # And the cohort of resident cards (test_faculty_cohort).
                 "render_cohort": lambda context, attempts: None,
                 "render_attempt_assessment": lambda context, record: None,
                 # Lo que `active_attempt_of` lee: el interruptor del operador y el error de la tienda. No son
                 # dobles: `AccountError` es la clase real y `os` el módulo real, así que con el interruptor
                 # encendido esta capa levanta aquí exactamente lo que levanta en la página.
                 "os": os, "AccountError": AccountError,
                 # Lo demás que las dos pantallas alcanzan. `datetime`, `timezone`, `json` y `deepcopy` son los
                 # módulos reales; las cuatro funciones son paneles y flujos con sus propias pruebas, y ninguna se
                 # ejecuta aquí: `FakeStreamlit.button` devuelve siempre `False`, así que la rama que inicia o
                 # reanuda un encuentro no se toma. Están para que el espacio NOMBRE todo lo que el módulo lee, que
                 # es lo que `namespace_gaps()` comprueba.
                 "datetime": datetime, "timezone": timezone, "json": json, "deepcopy": deepcopy,
                 "render_faculty_analysis": lambda context, attempt=None: None,
                 "render_resident_evidence": lambda context, attempt=None: None,
                 "start_encounter": lambda *args, **kwargs: None,
                 "restore_attempt": lambda *args, **kwargs: None}


class ObjectiveVisibilityTests(unittest.TestCase):
    def context(self, role="resident"):
        return {
            "user": {"id": "learner1", "role": role, "training_year": 1},
            "token": "test-token",
            "store": SimpleNamespace(list_attempts=lambda token: []),
        }

    def test_resident_dashboard_does_not_offer_a_challenge_selector_or_cue(self):
        st = FakeStreamlit()
        runtime_functions(st)["render_dashboard"](self.context(), {}, lambda: None)
        self.assertEqual(st.selectors, [])
        self.assertEqual(st.navigation, [("Navigation", ["Clinical encounters", "My progress",
                                                         "My encounters", "My portfolio"])])
        rendered = json.dumps(st.rendered)
        for key, challenge in CHALLENGES.items():
            self.assertNotIn(key, rendered)
            self.assertNotIn(challenge["title"], rendered)
            self.assertNotIn(challenge["objective"], rendered)

    def test_assigned_objective_is_revealed_only_after_encounter_end(self):
        st = FakeStreamlit({"encounter_ended": False, "encounter_assignment": {"challenge_id": "R1-03"}})
        render = runtime_functions(st)["render_learning_focus"]
        render(self.context())
        render(self.context("faculty"))
        self.assertEqual(st.rendered, [])
        st.session_state["encounter_ended"] = True
        render(self.context("faculty"))
        self.assertIn(CHALLENGES["R1-03"]["title"], st.rendered)
        self.assertIn(CHALLENGES["R1-03"]["objective"], st.rendered)
        # §154AB (faculty, 2026-09-29): the resident reads it once a faculty member has
        # reviewed the encounter, not at its end (test_learning_focus_waits_for_review).
        resident = FakeStreamlit({"encounter_ended": True, "encounter_assignment": {"challenge_id": "R1-03"}})
        runtime_functions(resident)["render_learning_focus"](self.context())
        self.assertNotIn(CHALLENGES["R1-03"]["title"], resident.rendered)
        self.assertTrue(any("after a faculty member reviews it" in str(text) for text in resident.rendered))

    def test_authorized_faculty_dashboard_has_sandbox_selector(self):
        st = FakeStreamlit()
        runtime_functions(st)["render_dashboard"](self.context("faculty"), {}, lambda: None)
        self.assertIn("Management challenge", st.selectors)
        self.assertIn("Faculty sandbox", st.rendered)


class TheHarnessNamesWhatThePageReaches(unittest.TestCase):
    """El defecto que esta capa cierra: el arnés enumera a mano los nombres del módulo, así que cuando la página
    gana un ayudante de nivel de módulo —`active_attempt_of`, de `TD-440`— las pruebas de visibilidad se caen con
    `NameError` dentro de `render_dashboard` en vez de medir lo que dicen medir, y el censo de arriba deja de
    proteger nada sin decirlo. Aquí el hueco se ve por su nombre, antes de ejecutar ninguna pantalla."""

    def test_the_namespace_names_everything_the_two_screens_read(self):
        self.assertEqual(namespace_gaps(FakeStreamlit()), [])

    def test_the_measurement_sees_a_gap_when_there_is_one(self):
        """El control: si el ayudante no se compilara, la medición lo diría por su nombre y no con un `NameError`."""
        gaps = namespace_gaps(FakeStreamlit(), include=("render_dashboard", "render_learning_focus", "_date",
                                                        "faculty_encounter_labels"))
        self.assertEqual(gaps, ["active_attempt_of"])

    def test_the_helper_that_runs_here_is_the_pages_own(self):
        """No es un doble: es la función del módulo, compilada del mismo archivo, con su elección de un solo sitio."""
        chosen = runtime_functions(FakeStreamlit())["active_attempt_of"]
        self.assertIsNone(chosen([{"status": "complete"}]))
        self.assertEqual(chosen([{"status": "active", "id": 7}])["id"], 7)

    def test_with_the_operator_switch_on_the_page_refuses_to_choose(self):
        """Y con el interruptor encendido levanta el error real de la tienda, no uno inventado por el arnés."""
        chosen = runtime_functions(FakeStreamlit())["active_attempt_of"]
        two = [{"status": "active", "id": 1}, {"status": "active", "id": 2}]
        previous = os.environ.get("MRS_SINGLE_ACTIVE_ATTEMPT_BARRIER")
        os.environ["MRS_SINGLE_ACTIVE_ATTEMPT_BARRIER"] = "on"
        try:
            with self.assertRaises(AccountError):
                chosen(two)
        finally:
            if previous is None:
                os.environ.pop("MRS_SINGLE_ACTIVE_ATTEMPT_BARRIER", None)
            else:
                os.environ["MRS_SINGLE_ACTIVE_ATTEMPT_BARRIER"] = previous
        self.assertEqual(chosen(two)["id"], 1, "apagado —lo de siempre— devuelve el primero y no levanta nada")


if __name__ == "__main__":
    unittest.main()
