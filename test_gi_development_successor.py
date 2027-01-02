"""Explicit successor must keep the sealed turn semantics outside its two ports."""
import ast
import inspect

import pytest

import family_engine as predecessor
import pilot_acceptance
from laboratory_route import successor


def test_only_explicit_ports_change_the_sealed_turn_coordinator():
    old = ast.parse(inspect.getsource(predecessor.execute_family_bundle)).body[0]
    new = ast.parse(inspect.getsource(successor.execute)).body[0]
    # The successor is GI-only and adds two explicit required dependencies.
    assert [arg.arg for arg in new.args.kwonlyargs] == ["collector", "release_due_orders", "before_minute", "specimen_waits"]
    assert len(new.args.kw_defaults) == 4 and new.args.kw_defaults[:2] == [None, None]
    assert isinstance(new.args.kw_defaults[2], ast.Constant) and new.args.kw_defaults[2].value is None
    assert isinstance(new.args.kw_defaults[3], ast.Constant) and new.args.kw_defaults[3].value is None
    new.args = old.args
    new.name = old.name
    # Drop only dispatch guards: both implementations then run the same GI body.
    assert isinstance(old.body[1], ast.If) and isinstance(old.body[2], ast.If)
    assert isinstance(new.body[1], ast.If)
    assert "gi_bleed" in ast.unparse(new.body[1].test)
    old.body = old.body[3:]
    new.body = new.body[2:]
    loop = next(n for n in ast.walk(new) if isinstance(n, ast.For)
                and isinstance(n.target, ast.Name) and n.target.id == "minute")
    assert ast.unparse(loop.body[0]) == "if before_minute is not None:\n    before_minute(candidate, parsed, summaries)"
    loop.body.pop(0)
    # The only new scheduling steps are the declared optional port: register
    # before the initial result releases, and read after a result could arrive.
    port_nodes = [n for n in new.body if isinstance(n, ast.If)
                  and ast.unparse(n.test) == "specimen_waits is not None"]
    assert [ast.unparse(n.body[0]) for n in port_nodes] == [
        "waiting_orders = specimen_waits.register(candidate, waiting_orders, summaries, started_at)",
        "summaries.extend(specimen_waits.release(candidate))",
    ]
    watch = next(n for n in new.body if isinstance(n, ast.Assign)
                 and any(isinstance(t, ast.Name) and t.id == "watch" for t in n.targets))
    assert new.body.index(watch) < new.body.index(port_nodes[0]) < new.body.index(loop)
    for n in port_nodes:
        new.body.remove(n)
    in_loop = [n for n in loop.body if isinstance(n, ast.If)
               and ast.unparse(n.test) == "specimen_waits is not None"]
    assert [ast.unparse(n.body[0]) for n in in_loop] == [
        "summaries.extend(specimen_waits.release(candidate))"]
    loop.body.remove(in_loop[0])
    names = {"collector": "_diagnostic", "release_due_orders": "_release_due_orders"}
    counts = dict.fromkeys(names, 0)
    for n in ast.walk(new):
        if isinstance(n, ast.Name) and n.id in names:
            counts[n.id] += 1
            n.id = names[n.id]
    assert counts == {"collector": 1, "release_due_orders": 2}
    assert ast.dump(new, include_attributes=False) == ast.dump(old, include_attributes=False)


@pytest.mark.parametrize("case", ("gi_bleed_57m", "gi_bleed_72f"))
def test_original_ports_give_identical_turns(case):
    from functools import partial
    original = pilot_acceptance.Encounter(case)
    candidate = pilot_acceptance.Encounter(case)
    candidate._development_bundle_executor = partial(
        successor.execute, collector=predecessor._diagnostic,
        release_due_orders=predecessor._release_due_orders)
    for text in (
        "Send a hemoglobin and lactate. Reassess in 1 minute.",
        "Reassess in 10 minutes.",
        "Give 1 litre of normal saline over 15 minutes. Transfuse 2 units of packed red cells. Reassess in 15 minutes.",
        "Consult gastroenterology for urgent endoscopy. Reassess in 15 minutes.",
        "Reassess in 30 minutes.",
        "Reassess in 30 minutes.",
    ):
        assert candidate.order(text) == original.order(text)
        assert candidate.state == original.state
        assert candidate.ledger == original.ledger


def test_non_gi_fails_closed_before_calling_ports():
    def must_not_run(*args):
        raise AssertionError("unsupported family reached port")
    state = {"engine_family": "asthma"}
    outcome = successor.execute(state, {}, collector=must_not_run,
                                release_due_orders=must_not_run)
    assert not outcome["executed"] and state == {"engine_family": "asthma"}


@pytest.mark.parametrize("case", ("gi_bleed_57m", "gi_bleed_72f"))
def test_activity_without_overdue_specimens_preserves_original_clock(case):
    original = pilot_acceptance.Encounter(case)
    candidate = pilot_acceptance.Encounter(case)
    text = "Send a hemoglobin and lactate. Reassess in 1 minute."
    assert candidate.order(text) == original.order(text)
    assert successor.advance_activity(candidate.state, 20, label="information activity",
                                      release_due_orders=predecessor._release_due_orders) == (
        predecessor.advance_clinical_time(original.state, 20, label="information activity"))
    assert candidate.state == original.state
