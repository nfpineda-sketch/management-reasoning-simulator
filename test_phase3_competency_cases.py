"""FD-CURR-08: the flow CLOSES -- competency to observed evidence -- measured on the candidate set.

WHAT IS MEASURED HERE, and what each test is for. ``test_competency_case_candidates`` declares six candidates and
the deterministic road each one travels. These tests measure that the road closes at every link, that each link is
the repository's OWN module and not a second implementation of it, and that what comes out the other end is
evidence and never a judgment, a score or a level.

WHAT IS NOT MEASURED HERE, because it is not true: that any of these candidates may be used. None is reviewed,
none is written, no framework is approved, no reading reaches a screen, and the pilot is postponed. The last two
tests measure exactly that, so the claim cannot be made by silence.

NOTHING HERE GENERATES, REVIEWS, VALIDATES OR APPROVES, and no number of it is a score.
"""
from __future__ import annotations

import json
import pathlib

import pytest

import case_pipeline as pipe
import case_specification as csp
import clinical_trace as ct
import curricular_behaviors as cb
import curricular_program as cp
import curricular_registry as cr
import curricular_sources as cs
import curricular_view as cv
import observation_opportunities as oo
import test_competency_case_candidates as ccc
from test_tree_sources import python_files

#: Explicit ids: pytest puts a parameter's VALUE in the test id, a manifest collects the ids and the output
#: reviewer reads them, so a parameter is never given to it raw.
CANDIDATE_IDS = [candidate.id for candidate in ccc.CANDIDATES]


@pytest.fixture(scope="module")
def report():
    return ccc.set_report()


@pytest.fixture(scope="module")
def programme():
    return ccc.program()


# -- the set ------------------------------------------------------------------------------------------------------
def test_k1_the_set_is_small_representative_and_says_why_each_member_is_in_it(report):
    """Six candidates, each the only one that demonstrates its own piece, and the five left out are named."""
    assert report["candidates"] == 6
    assert len(report["competencies_covered"]) == 6 and report["competencies_of_the_programme"] == 11
    assert len(report["clinical_contexts_covered"]) == 6 and report["clinical_contexts_modelled"] == 12
    assert report["training_levels_covered"] == [1, 2, 3], "the set spans the three training years"
    # no competency and no clinical context is used twice: six candidates, six of each
    assert len({item["competency"] for item in report["flows"]}) == 6
    assert len({item["clinical_context"] for item in report["flows"]}) == 6
    # every member says which piece of the flow it is here for, and no two say the same thing
    reasons = [item["demonstrates"] for item in report["flows"]]
    assert all(reason.strip() for reason in reasons) and len(set(reasons)) == 6
    # and the five competencies left out are named, with the reason -- the set is a choice, not a sample
    left_out = {entry["code"] for entry in ccc.program()["competencies"]} - set(report["competencies_covered"])
    assert set(report["not_in_the_set"]) == left_out == {"R1-03", "R1-05", "R1-07", "R2-02", "R2-05"}
    assert all(reason.strip() for reason in report["not_in_the_set"].values())


@pytest.mark.parametrize("candidate_id", CANDIDATE_IDS, ids=CANDIDATE_IDS)
def test_k2_the_behaviors_and_the_expected_evidence_are_derived_and_never_written_here(candidate_id, programme):
    """A candidate declares no curriculum: its behaviors are the programme's bindings, read at run time."""
    candidate = ccc.by_id(candidate_id)
    found = ccc.behaviors_of(candidate, programme)
    entry = next(item for item in programme["competencies"] if item["code"] == candidate.competency)
    assert found["training_year"] == entry["training_year"]
    assert [item["behavior_id"] for item in found["offered"]] == [item["behavior_id"] for item in entry["bindings"]
                                                                 if item["bound"]]
    assert [item["behavior_id"] for item in found["outside"]] == [item["behavior_id"] for item in entry["bindings"]
                                                                 if not item["bound"]]
    assert found["offered"], "a candidate whose competency binds nothing could declare no opportunity at all"
    # the expected evidence is the union of what those behaviors read, and every path is a REAL field of a step
    paths = ccc.expected_evidence(candidate, programme)
    assert paths == sorted({path for item in found["offered"] for path in item["records_in"]})
    assert set(paths) <= set(cv.STEP_PATHS)
    # and the behaviors nothing binds travel BESIDE the declaration with the class the repository gave them
    for item in found["outside"]:
        assert item["declared_gap"] is None or item["declared_gap"]["class"] in cb.GAP_CLASSES


# -- the declaration --------------------------------------------------------------------------------------------
@pytest.mark.parametrize("candidate_id", CANDIDATE_IDS, ids=CANDIDATE_IDS)
def test_k3_a_candidate_proposes_an_opportunity_and_signs_nothing(candidate_id, programme):
    """The one thing this line does not do. The repository's own verifier refuses it for that, and only that."""
    candidate = ccc.by_id(candidate_id)
    proposed = ccc.proposed_declaration(candidate, programme)
    said = proposed[candidate.competency]
    # the three fields a 'yes' needs are there, in the repository's own vocabulary
    assert said["opportunity"] == "yes"
    for name in oo._NEEDS["yes"]:
        assert said.get(name), f"a proposed opportunity carries its {name}"
    # and the signature is NOT there, so every entry fails verification with exactly that one problem
    assert all("reviewed" not in dict(entry) for entry in proposed.values())
    problems = ccc.declaration_problems(proposed, case_id=candidate.id)
    assert len(problems) == len(proposed)
    assert all(problem.endswith("a declaration says who reviewed it and when.") for problem in problems)
    # with a signature the caller supplies, the same block verifies clean -- and the only one declared in this
    # module says in its own words that it is not a review
    signed = ccc.signed_declaration(candidate, signature=ccc.FLOW_FIXTURE_SIGNATURE, programme=programme)
    assert ccc.declaration_problems(signed, case_id=candidate.id) == []
    assert "NOBODY" in ccc.FLOW_FIXTURE_SIGNATURE["by"] and "not reviewed" == ccc.FLOW_FIXTURE_SIGNATURE["on"]
    with pytest.raises(ccc.CandidateError):
        ccc.signed_declaration(candidate, signature={}, programme=programme)


def test_k3b_a_declared_no_is_not_the_same_thing_as_nobody_having_looked(report):
    """Three states, never merged. One candidate declares a 'no' with its reason, and it resolves as declared."""
    found = next(item for item in report["flows"] if item["opportunity_of_the_declared_no"])
    assert found["candidate"] == "CC-R2-04-PULMONARY-EMBOLISM"
    said = found["opportunity_of_the_declared_no"]["R1-07"]
    assert said == {"state": "no", "eligible": False, "rule": "declared"}
    # and a competency nobody declared anything for is 'not_reviewed' under the transition, never 'no'
    assert report["contrast_with_the_bank"]["opportunity"]["state"] == "not_reviewed"
    assert report["opportunity_states_declared"] == ["no", "yes"]


# -- the opportunity, through the repository's own gate ------------------------------------------------------------
@pytest.mark.parametrize("candidate_id", CANDIDATE_IDS, ids=CANDIDATE_IDS)
def test_k4_the_declared_opportunity_resolves_from_the_copy_frozen_with_the_encounter(candidate_id):
    """``observation_opportunities.resolve`` is the only gate, and it reads a frozen copy and nothing else."""
    import evaluation_basis as eb
    candidate = ccc.by_id(candidate_id)
    record = ccc.fixture_record(candidate)
    basis = record["encounter"]["evaluation_basis"]
    # the basis is the repository's own freeze, not a dict this module wrote: it matches its own fingerprint and
    # names the reading of the objectives block that produced it
    assert basis["schema"] == eb.SCHEMA and basis["source"] == "catalog_candidate"
    assert eb.fingerprint(basis["declaration"]) == basis["fingerprint"]
    assert basis["versions"]["opportunities"] == oo.VERSION
    said = oo.resolve(candidate.competency, record)
    assert said["rule"] == "declared" and said["state"] == "yes" and said["eligible"] is True
    assert said["declaration_source"] == "frozen_declaration" and said["basis_status"] == "frozen"
    assert list(said["expected_evidence"]) == ccc.expected_evidence(candidate)
    # the environment's own declaration still wins where it applies, candidate or not
    assert oo.resolve("C4", record)["eligible"] is False
    # and the candidate never shadows a case of this repository
    import case_assessment_bank as bank
    assert candidate.id not in bank.CASES and candidate.id not in bank.CANDIDATES


def test_k4b_without_a_declaration_the_same_competency_is_offered_by_no_rule(report):
    """FD-CURR-04 at the only place it bites, measured on a REAL bank case and with no fixture in the way."""
    found = report["contrast_with_the_bank"]
    assert found["bank_case"] == "gi_bleed_57m" and found["competency"] == "R2-01"
    assert found["codes_that_case_declares"] == ["C1", "C14", "C3", "C4", "F1", "TD1"]
    assert found["opportunity"]["rule"] == "transition_fallback" and found["opportunity"]["eligible"] is False
    assert "faculty decision, case by case" in found["what_it_means"]
    # and the measurement of FD-CURR-04 is untouched: this line adds nothing to the bank
    measured = csp.coverage(cr.emergency_medicine())["declared_opportunities"]
    assert measured["cases_in_the_bank"] == 31 and measured["codes_both_vocabularies_share"] == []


# -- the Management Trace captures the evidence ---------------------------------------------------------------------
@pytest.mark.parametrize("candidate_id", CANDIDATE_IDS, ids=CANDIDATE_IDS)
def test_k5_the_record_is_readable_reproducible_and_carries_what_the_declaration_names(candidate_id):
    """The record is a pure function of the events it names, and the declared paths are where the evidence is."""
    candidate = ccc.by_id(candidate_id)
    events = ccc.events_of(candidate)
    trace = ccc.trace_of(candidate)
    assert ct.problems(trace) == [] and ct.claim_problems(trace) == []
    assert ct.reads_the_same_events(trace, events) and ct.reproduces(
        trace, events, encounter={"candidate_id": candidate.id, "fixture": True},
        arrival={"family": candidate.family})
    # no MODEL_DERIVED value at all: the application reads with NO_PROFILE and so does this
    assert trace["encounter"]["profile"]["value"] == ct.NO_PROFILE.id
    assert not [path for path, item in ct._walk(trace) if item.get("provenance") == ct.MODEL_DERIVED]
    # every path the declaration names is a field of a step, and the evidence of the declared behaviors is there
    carried = {path for path in ccc.expected_evidence(candidate)
               for step in trace["steps"] if cv._evidence(step, path)[0]}
    assert carried, "the record carries nothing where this candidate declared its evidence would be"


def test_k5b_every_declared_path_that_carries_nothing_is_measured_and_its_reason_is_named(report):
    """`FD-GREEN-30`. Five (candidate, path) pairs carry nothing. One is designed; the other four are a FINDING.

    2026-12-29, inventario actualizado: de tres pares a **cinco**. Los dos que entraron no son un conteo que se
    ajusta: cada uno tiene su motivo, y los dos son de la misma clase que los que ya estaban --una ruta declarada
    que el registro no llena--, no un cambio de lo que esta línea protege.
      · `CC-R2-01-GI-BLEED / reassessment.timing` se suma al hallazgo nº 2 de abajo, que ya decía que el lector
        congelado no convierte en una hora ni un intervalo recurrente ni una condición. Lo destapó la decisión
        docente del 2026-12-28 sobre `TD-250`, que al separar los campos EXIGIDOS de los corroborantes hizo que
        este candidato declarara también esa ruta.
      · `CC-R2-03-ACS / framing_use.recent_case_context.words` es la ranura que `CT-4` (`9147db22`) abrió para la
        respuesta del residente: el candidato declara ahí su evidencia y **ningún llamador entrega todavía
        `framing_responses`** (`FD-GREEN-26`), así que rinde `UNKNOWN`. Es oportunidad no ofrecida, **no** una
        omisión del residente, y se exige abajo que el estado lo diga con esas palabras.
    """
    empty = []
    for candidate in ccc.CANDIDATES:
        trace = ccc.trace_of(candidate)
        for path in ccc.expected_evidence(candidate):
            if not any(cv._evidence(step, path)[0] for step in trace["steps"]):
                empty.append((candidate.id, path))
    assert empty == [("CC-R2-01-GI-BLEED", "reassessment.timing"),
                     ("CC-R1-06-HYPOGLYCEMIA", "reassessment.timing"),
                     ("CC-R3-01-BRADYCARDIA", "expected_by_resident"),
                     ("CC-R3-01-BRADYCARDIA", "reassessment.timing"),
                     ("CC-R2-03-ACS", "framing_use.recent_case_context.words")]
    # 1 - the designed one: the opportunity was offered and the resident did not express the expectation
    found = next(item for item in report["flows"] if item["candidate"] == "CC-R3-01-BRADYCARDIA")
    withheld = next(item for item in found["reading"]["behaviors"] if item["behavior_id"] == "R3-01·b1")
    assert withheld["state"] == cb.NOT_OBSERVED_WITH_OPPORTUNITY
    assert "not a finding about the resident" in cb.STATE_MEANING[cb.NOT_OBSERVED_WITH_OPPORTUNITY]
    # 2 - the finding: ``reassessment.timing`` is the ENCOUNTER's own reading of the time words, not the
    # resident's, and the frozen reader turns neither a recurring interval ("every thirty minutes for six hours")
    # nor a condition ("if the rate falls below 40 again") into one. The behavior is still OBSERVED, because the
    # resident's own half of the reassessment is there -- which is exactly why the two halves are separate fields.
    for candidate_id, behavior_id in (("CC-R1-06-HYPOGLYCEMIA", "R1-06·b3"),
                                      ("CC-R3-01-BRADYCARDIA", "R3-01·b3")):
        found = next(item for item in report["flows"] if item["candidate"] == candidate_id)
        item = next(entry for entry in found["reading"]["behaviors"] if entry["behavior_id"] == behavior_id)
        assert item["state"] == cb.OBSERVED and "reassessment.timing" in item["reads"]
        trace = ccc.trace_of(ccc.by_id(candidate_id))
        assert any(step["reassessment"]["resident"]["provenance"] == ct.RESIDENT_EXPRESSED
                   and step["reassessment"]["resident"]["value"] != ct.NOT_EXPRESSED for step in trace["steps"])
        assert all(step["reassessment"]["timing"]["value"] is None for step in trace["steps"])
    # 3 - el hallazgo del encuadre: la ranura del USO existe, el candidato declara ahí su evidencia y nadie la
    #     llena, así que el estado es «el registro no lleva nada donde estaría» y NO una ausencia de conducta
    acs = next(item for item in report["flows"] if item["candidate"] == "CC-R2-03-ACS")
    marco = next(entry for entry in acs["reading"]["behaviors"] if entry["behavior_id"] == "R2-03·b2")
    assert marco["state"] == cb.INSUFFICIENT
    assert marco["reads"] == ["framing_use.recent_case_context.words"]
    assert marco["context"] == ["context.recent_cases"], "el material sigue al lado, no contado como conducta"
    assert "not an absence of conduct" in cb.STATE_MEANING[cb.INSUFFICIENT]
    traza = ccc.trace_of(ccc.by_id("CC-R2-03-ACS"))
    assert all(campo["provenance"] == ct.UNKNOWN
               for step in traza["steps"]
               for campo in step["framing_use"]["recent_case_context"].values())


# -- the four states, each from a real situation -------------------------------------------------------------------
def test_k6_the_four_states_are_all_reached_and_each_one_is_named_with_its_candidate(report):
    """Not a scale and not a score: four different things, each produced by a different situation of the set."""
    assert set(report["behavior_states_reached"]) == set(cb.STATES)
    # 2026-12-28 (`TD-556`): las cifras se repuntaron de 14/1/3/3 a 15/1/3/2 porque UN comportamiento del encuentro
    # histórico cambió de estado, y la razón es un defecto conocido y abierto, no un conteo que se ajusta: ver
    # `test_k6c`, que lo mide. No se adopta aquí ninguna regla nueva.
    # 2026-12-28 (`TD-250` resuelta): 13 · 1 · 5 · 2, y eran 15 · 1 · 3 · 2. Dos comportamientos que se leían
    # `OBSERVED` pasaron a `NOT_ASSESSABLE`: pretenden observar razonamiento y su única evidencia era una orden o
    # una prioridad. Bajar aquí es el efecto buscado, no una pérdida: lo que la lectura decía antes era que el
    # registro mostraba comprensión donde sólo mostraba ejecución.
    # 2026-12-29 (`FD-GREEN-31`), conteo actualizado: 13 · 1 · **4** · **3**, y eran 13 · 1 · 5 · 2. UN
    # comportamiento pasó de `NOT_ASSESSABLE` a `INSUFFICIENT`, y es `R2-03·b2`: el trabajo del encuadre (AJ6/AI3,
    # versión `CT-4`, `9147db22`) le dio al registro una ranura propia para la respuesta del residente, así que ya
    # no es «no evaluable en este encuentro» --no había campo-- sino «el registro no lleva nada donde estaría»,
    # porque el campo existe y nadie lo llena (`FD-GREEN-26`). Las cuatro siguen alcanzadas, que es lo que esta
    # prueba protege, y **ninguna es un puntaje**; la suma de las cuatro no se movió.
    # 2026-12-31 (`TD-1050`), conteo actualizado: **12** · 1 · **5** · 3, y eran 13 · 1 · 4 · 3. UN comportamiento
    # pasó de `OBSERVED` a `NOT_ASSESSABLE`, y es `R3-01·b2`. La causa es declarada y ajena: `a1f8ac25` (2026-12-30),
    # de la línea de currículo y Management Trace, implementó la tercera afirmación del mandato --«registrar una
    # decisión o una reevaluación no demuestra que el residente comprende sus consecuencias»-- **derivando** el
    # conjunto débil de las propias declaraciones del repositorio, y midió su efecto en su propio mensaje: «30
    # vinculados y 3 huecos → 29 y 4», «el único comportamiento que se mueve es R3-01·b2», con la consecuencia
    # material de que «la equifinalidad de R3-01 deja de demostrarse entera (2 de 3), con el tercero
    # NOT_ASSESSABLE_IN_THIS_ENCOUNTER en los cuatro manejos». Bajar aquí vuelve a ser el efecto buscado y no una
    # pérdida. Las cuatro siguen alcanzadas, que es lo que esta prueba protege, **ninguna es un puntaje**, y la suma
    # de las cuatro no se movió.
    assert report["behavior_states_reached"] == {cb.OBSERVED: 12, cb.NOT_OBSERVED_WITH_OPPORTUNITY: 1,
                                                 cb.NOT_ASSESSABLE: 5, cb.INSUFFICIENT: 3}
    assert sum(report["behavior_states_reached"].values()) == 21
    where = {}
    for found in report["flows"]:
        for item in found["reading"]["behaviors"]:
            where.setdefault(item["state"], set()).add(f"{found['candidate']}:{item['behavior_id']}")
    assert where[cb.NOT_OBSERVED_WITH_OPPORTUNITY] == {"CC-R3-01-BRADYCARDIA:R3-01·b1"}
    # 2026-12-28 (`TD-250`): dos más, los dos de R2-01 («Proposes a mechanism and an action directed at it» y
    # «Revisits the mechanism and the priority after the response»). Piden una explicación y su evidencia era una
    # orden y una prioridad; ahora el estado dice que no se pueden observar, con la clase y el campo que lo llevaría.
    # 2026-12-29 (`FD-GREEN-31`): el conjunto de los no evaluables cambia de miembros, y cada movimiento tiene su
    # motivo medido. Ninguno es una pérdida y ninguno atribuye comprensión donde sólo hay ejecución:
    #   · `CC-R2-03-ACS:R2-03·b2` sale a `INSUFFICIENT`: el encuadre (`CT-4`) le dio campo propio a la respuesta
    #     del residente, y el campo existe y está vacío en vez de no existir;
    #   · `CC-R2-01-GI-BLEED:R2-01·b2` y `:b3` vuelven a `OBSERVED`, y **no** por una orden: los dos leen ahora
    #     `reasoning.problem_representation`, que es la casilla donde el residente habló, y el registro la lleva
    #     (2 y 4 piezas de evidencia). Eso es exactamente lo que `TD-250` pedía: que la decisión se tome sobre el
    #     campo EXIGIDO y que la orden acompañe sin sustituirlo;
    #   · `CC-R2-04-PULMONARY-EMBOLISM:R2-04·b3` entra, y es el mismo movimiento que `test_k6c` mide: pretende
    #     observar razonamiento y sus campos son de otra clase de observación.
    # `TD-1050` (2026-12-31): `CC-R3-01-BRADYCARDIA:R3-01·b2` se suma a este conjunto por la causa declarada y ajena
    # que explica el conteo de arriba (`a1f8ac25`). Los tres que ya estaban siguen estando, cada uno con su candidato.
    assert where[cb.NOT_ASSESSABLE] == {"CC-R1-06-HYPOGLYCEMIA:R1-06·b1", "CC-R1-06-HYPOGLYCEMIA:R1-06·b2",
                                        "CC-R2-04-PULMONARY-EMBOLISM:R2-04·b3",
                                        "CC-R3-01-BRADYCARDIA:R3-01·b2"}
    assert where[cb.INSUFFICIENT] == {"CC-R2-03-ACS:R2-03·b2"}
    # y las dos que volvieron lo hicieron por la casilla del razonamiento, no por el libro de órdenes
    gi_vuelto = next(item for item in report["flows"] if item["candidate"] == "CC-R2-01-GI-BLEED")
    for behavior_id in ("R2-01·b2", "R2-01·b3"):
        item = next(entry for entry in gi_vuelto["reading"]["behaviors"]
                    if entry["behavior_id"] == behavior_id)
        assert item["state"] == cb.OBSERVED
        assert "reasoning.problem_representation" in item["reads"]
    # the fourth is about the RUNTIME, and it comes from an encounter that recorded no reasoning at all
    historical = report["an_encounter_that_recorded_no_reasoning"]
    assert historical["candidate"] == "CC-R2-04-PULMONARY-EMBOLISM"
    assert historical["states"][cb.INSUFFICIENT] == 2
    assert "not an absence of conduct" in historical["what_it_means"]


def test_k6c_en_el_encuentro_sin_razonamiento_ya_ningun_comportamiento_sale_observado_por_las_ordenes():
    """DEFECTO CERRADO, con su evidencia (`FD-GREEN-34`). Reemplaza a
    `test_k6c_en_el_encuentro_sin_razonamiento_un_comportamiento_sale_observado_solo_por_las_ordenes`, que decía
    literalmente: «si alguien cambia la regla, esta prueba se pone roja y la decisión se discute». La regla cambió,
    la prueba se puso roja, y la decisión **ya está tomada y publicada**: es la docente del 2026-12-28 sobre
    `TD-250` (`23b952e3`), que separó los campos EXIGIDOS de los corroborantes mediante `observation_kinds` y
    `requirement_of`.

    El encuentro histórico de este conjunto **sigue sin registrar razonamiento ninguno**, y ahora los tres
    comportamientos lo dicen: `R2-04·b3` ya no se lee `OBSERVED` por tener una orden y una prioridad, sino
    `NOT_ASSESSABLE_IN_THIS_ENCOUNTER` **nombrando la clase de observación** que pretende y por qué esos campos no
    la sirven. El vínculo **no se tocó** --sigue leyendo `action.orders` y `priority`--: lo que cambió es que una
    orden ya no satisface una frase que pretende razonamiento.

    Y por qué el cierre no es vacío, que es lo que una retirada tiene que demostrar: el mismo comportamiento, en un
    encuentro que SÍ registra razonamiento, se sigue leyendo `OBSERVED` --`R2-01·b2` y `R2-01·b3` de la hemorragia
    digestiva, por `reasoning.problem_representation`--. Un cierre que viniera de una lectura rota apagaría los dos
    lados.
    """
    import test_competency_case_candidates as candidates
    informe = candidates.set_report()
    historico = informe["an_encounter_that_recorded_no_reasoning"]
    por_id = {dict(item)["behavior_id"]: dict(item) for item in historico["behaviors"]}
    assert por_id["R2-04·b3"]["state"] == cb.NOT_ASSESSABLE
    assert por_id["R2-04·b1"]["state"] == por_id["R2-04·b2"]["state"] == cb.INSUFFICIENT
    # el motivo va escrito, con la clase de observación y con lo que una orden sí demuestra y lo que no
    razon = por_id["R2-04·b3"]["why"]
    assert "CAUSAL_REASONING" in razon and "otra clase de observación" in razon, razon
    assert "no demuestra que el residente comprendiera" in razon, razon
    # el vínculo NO se tocó: sigue leyendo los mismos dos campos
    atado = {b["behavior_id"]: b for b in cb.bindings_of("R2-04")}
    assert sorted(atado["R2-04·b3"]["reads"]) == ["action.orders", "priority"]
    assert "expected_by_resident" in atado["R2-04·b1"]["reads"]
    assert any(path.startswith("reasoning.") for path in atado["R2-04·b2"]["reads"])
    # y el otro lado sigue encendido: con razonamiento registrado, se observa
    gi = next(item for item in informe["flows"] if item["candidate"] == "CC-R2-01-GI-BLEED")
    observados = [item["behavior_id"] for item in gi["reading"]["behaviors"]
                  if item["state"] == cb.OBSERVED and "reasoning.problem_representation" in item["reads"]]
    assert {"R2-01·b2", "R2-01·b3"} <= set(observados), observados


def test_k6b_a_declared_gap_stays_a_gap_however_the_opportunity_is_declared(report):
    """The two gap classes, and the sharpest case: the encounter SUPPLIES the material and the record cannot hold it."""
    # 2026-12-28 (`TD-250`): el conjunto alcanza ahora TRES clases, la tercera por los dos de R2-01
    # 2026-12-29 (`FD-GREEN-32`): vuelven a ser **dos**, y la que desaparece es `GAP_AUTHORED_FRAMING`, porque el
    # trabajo del encuadre (`CT-4`, `9147db22`) **cerró** los dos huecos de esa clase: ya no quedaba ninguno vivo.
    # No es una clase que se pierda --`cb.GAP_AUTHORED_FRAMING` sigue declarada y `test_curricular_gap_closure`
    # sigue exigiendo que los dos huecos retirados digan su clase y qué los cerró--, es que este conjunto ya no la
    # alcanza. Queda declarado en `FD-GREEN-25`, no tapado, y se exige aquí para que se vea.
    assert set(report["gap_classes_reached"]) == {cb.GAP_REFLECTION, cb.GAP_EVIDENCE_CLASS}
    assert cb.GAP_AUTHORED_FRAMING not in report["gap_classes_reached"]
    assert set(cb.CLOSED_GAPS) and all(cb.DECLARED_GAPS[item]["class"] == cb.GAP_AUTHORED_FRAMING
                                       for item in cb.CLOSED_GAPS)
    # the reflection gaps: declared for the observable component only, and the two gaps are outside the declaration
    hypo = next(item for item in report["flows"] if item["candidate"] == "CC-R1-06-HYPOGLYCEMIA")
    assert [item["behavior_id"] for item in hypo["behaviors"]["offered"]] == ["R1-06·b3"]
    assert hypo["expected_evidence"] == ["reassessment.resident", "reassessment.timing"]
    assert {item["behavior_id"] for item in hypo["behaviors"]["outside"]} == {"R1-06·b1", "R1-06·b2"}
    assert all(item["declared_gap"]["class"] == cb.GAP_REFLECTION for item in hypo["behaviors"]["outside"])
    assert all(item["declared_gap"]["what_would_close_it"] for item in hypo["behaviors"]["outside"])
    # el encuadre: el encuentro SÍ entrega el contexto de caso reciente, y el comportamiento sigue sin poder
    # leerse --ahora porque la casilla de la respuesta está vacía, no porque no exista--, que es lo que esta parte
    # protege: entregar el material no observa nada. El material y el uso siguen en campos distintos.
    acs = next(item for item in report["flows"] if item["candidate"] == "CC-R2-03-ACS")
    assert acs["encounter_framing"]["supplied"] == ["RECENT_CASE_CONTEXT"]
    b2 = next(item for item in acs["reading"]["behaviors"] if item["behavior_id"] == "R2-03·b2")
    assert b2["state"] == cb.INSUFFICIENT
    assert b2["reads"] == ["framing_use.recent_case_context.words"]
    assert b2["context"] == ["context.recent_cases"]
    assert not set(b2["reads"]) & set(b2["context"])


def test_k6c_the_resident_s_own_evidence_is_never_mixed_with_what_the_encounter_showed_them(report):
    """A behavior bound to an evidence path AND a context path reports the two apart, and counts only the first."""
    gi = next(item for item in report["flows"] if item["candidate"] == "CC-R2-01-GI-BLEED")
    b1 = next(item for item in gi["reading"]["behaviors"] if item["behavior_id"] == "R2-01·b1")
    assert b1["reads"] == ["reasoning.problem_representation"]
    assert b1["context"] == ["available_information.visible_at_the_decision"]
    assert b1["evidence"] and b1["context_evidence"], "both are present, and they are reported in separate fields"
    assert b1["state"] == cb.OBSERVED and "the resident's own evidence" in b1["why"]
    # and the reflection is carried as a different SOURCE, never merged into the conduct
    assert gi["reading"]["reflection_is_a_separate_source"] == cb.AFTER_THE_ENCOUNTER


# -- the curricular layer returns evidence, never a judgment ---------------------------------------------------------
def test_k7_nothing_in_the_whole_set_is_a_score_a_rank_or_a_judgment(report):
    """Walked, key by key and value by value, over everything this line produces."""
    forbidden_keys = {"score", "scores", "rank", "ranking", "grade", "grades", "points", "percent",
                      "verdict_level", "total", "weight"}
    found_keys, found_words = [], []
    words = tuple(word.lower() for word in ct.FORBIDDEN_MODEL_CLAIMS)

    def walk(value, path=""):
        if isinstance(value, dict):
            if value.get("provenance") == ct.MODEL_DERIVED:
                text = ct.canonical(value.get("value")).lower()
                found_words.extend(f"{path}: {word}" for word in words if word in text)
            for key, item in value.items():
                if str(key).lower() in forbidden_keys:
                    found_keys.append(f"{path}.{key}")
                walk(item, f"{path}.{key}")
        elif isinstance(value, (list, tuple)):
            for index, item in enumerate(value):
                walk(item, f"{path}[{index}]")

    walk(report)
    assert found_keys == [] and found_words == []
    assert report["usable_with_residents"] is False
    assert report["approval"] == cs.NOT_APPROVED and report["state"] == ccc.PROPOSED
    assert all(item["reading"]["approval"] == cb.PROPOSED for item in report["flows"])
    assert all(item["what_this_is_not"] == ccc.WHAT_THIS_IS_NOT for item in report["flows"])
    assert "scores anything" in ccc.WHAT_THIS_IS_NOT and "reaches a resident" in ccc.WHAT_THIS_IS_NOT


def test_k8_the_same_record_is_read_from_two_frameworks_and_neither_owns_it(programme):
    """The trace belongs to no curriculum: two frameworks read it, it is the same record, and nothing edits it."""
    candidate = ccc.by_id("CC-R1-04-PULMONARY-EDEMA")
    trace = ccc.trace_of(candidate)
    before = ct.digest(trace)
    framework = cr.framework_for(programme, level=1)
    assert cs.may_read_evidence(framework) is True
    mine = cs.read(trace, framework)
    theirs = cs.read(trace, cv.EMERGENCY_MEDICINE)
    assert mine["trace"]["trace_digest"] == theirs["trace"]["trace_digest"] == trace["trace_digest"]
    assert ct.digest(trace) == before, "reading a record never changes it"
    # the programme's reading reports EVIDENCE on the behaviors the candidate declared, and judges none of them
    statuses = {item["criterion_id"]: item["status"] for item in mine["criteria"]}
    for item in ccc.behaviors_of(candidate, programme)["offered"]:
        assert statuses[item["behavior_id"]] == cv.EVIDENCE_PRESENT
    assert "never a judgment" in mine["what_this_is_not"]
    # what the curriculum asks for and no record can carry travels APART from the criteria, as it must
    # 2026-12-29 (`FD-GREEN-33`), inventario actualizado: `R1-07·b1` **salió** --el encuadre (`CT-4`, `9147db22`)
    # cerró su mitad de conducta-- y `R2-04·b3` **entró**, por la decisión docente del 2026-12-28 sobre `TD-250`.
    # Lo que esta línea protege no es qué comportamientos son: es que lo que el currículo pide y ningún registro
    # puede llevar viaje APARTE de los criterios, y eso lo exige la línea siguiente, que no se tocó.
    gaps = {item["evidence_field"] for item in framework.not_yet_readable}
    assert {"R1-06·b1", "R1-06·b2", "R2-04·b3"} <= gaps
    assert "R1-07·b1" not in gaps, "el encuadre lo cerró: ver FD-GREEN-02"
    assert gaps.isdisjoint({item["criterion_id"] for item in mine["criteria"]})


def test_k8b_a_provisional_programme_still_reads_nothing_of_a_candidate():
    """Internal / Hospital Medicine is not promoted by any of this: it may read no real encounter's evidence."""
    provisional = cr.internal_hospital_medicine()
    assert provisional["document_state"] == cp.PROVISIONAL and cr.may_read_evidence(provisional) is False
    with pytest.raises(cp.ProgramError):
        cr.framework_for(provisional, level=None)
    # and it specifies no candidate either: its cells are all INCOMPLETE
    found = csp.coverage(provisional)
    assert found["totals"]["specifications_complete"] == 0


# -- the pipeline, which nothing of this line walks past the human ---------------------------------------------------
@pytest.mark.parametrize("candidate_id", CANDIDATE_IDS, ids=CANDIDATE_IDS)
def test_k9_a_candidate_produces_a_complete_specification_and_starts_one_pipeline(candidate_id, programme):
    """The candidate's own road, through ``case_specification`` and ``case_pipeline`` unchanged."""
    candidate = ccc.by_id(candidate_id)
    level = ccc.behaviors_of(candidate, programme)["training_year"]
    found = csp.bridge(programme, candidate.competency, training_level=level, family=candidate.family)
    assert found["completeness"]["state"] == csp.COMPLETE
    assert found["completeness"]["reaches_state"] == pipe.SPECIFIED
    pipeline = pipe.start(found["specification"])
    assert pipeline["state"] == pipe.SPECIFIED and pipeline["usable_with_residents"] is False
    assert pipe.verify(pipeline, found["specification"])["matches"] is True
    # what the curricular review will be asked to confirm is EXACTLY what this candidate declares it offers
    asked = {item["behavior_id"] for item in pipeline["specification"]["behaviors_to_observe"]}
    assert asked == {item["behavior_id"] for item in ccc.behaviors_of(candidate, programme)["offered"]}
    # and the declaration it will be asked for carries the three fields that step requires
    signed = ccc.signed_declaration(candidate, signature=ccc.FLOW_FIXTURE_SIGNATURE, programme=programme)
    declared = signed[candidate.competency]
    assert all(declared.get(name) for name in pipe._opportunity_fields())
    # the one thing still missing at this point is the people, and the machine says so
    assert [item["state"] for item in pipe.blocked_by(pipeline)][-1] == pipe.PILOT_DECISION


def test_k9b_walking_the_whole_machine_still_reaches_no_resident(programme):
    """With fixture review evidence -- which is not a review -- the last state is still not permission."""
    candidate = ccc.by_id("CC-R1-04-PULMONARY-EDEMA")
    level = ccc.behaviors_of(candidate, programme)["training_year"]
    specification = csp.bridge(programme, candidate.competency, training_level=level,
                               family=candidate.family)["specification"]
    signed = ccc.signed_declaration(candidate, signature=ccc.FLOW_FIXTURE_SIGNATURE, programme=programme)
    pipeline = pipe.start(specification)
    steps = [
        (pipe.DRAFTED, {"origin": "ai_proposal", "draft_id": "fixture-draft"}),
        (pipe.CURRICULAR_REVIEWED, {"reviewer": ccc.FLOW_FIXTURE_SIGNATURE["by"], "decision": pipe.PASSES,
                                    "behaviors_confirmed": [item["behavior_id"] for item in
                                                            specification["behaviors_to_observe"]],
                                    "opportunity_declared": signed[candidate.competency]}),
        (pipe.CLINICALLY_VALIDATED, {"reviewer": ccc.FLOW_FIXTURE_SIGNATURE["by"], "decision": pipe.PASSES,
                                     "configuration_id": "fixture-configuration"}),
        (pipe.APPROVED_FOR_DEVELOPMENT, {"approved_by": ccc.FLOW_FIXTURE_SIGNATURE["by"]}),
    ]
    for state, evidence in steps:
        pipeline = pipe.advance(pipeline, state, evidence, specification=specification)
        assert pipeline["usable_with_residents"] is False
    assert pipeline["state"] == pipe.APPROVED_FOR_DEVELOPMENT
    assert pipe.usable_with_residents(pipeline) is False
    assert [item["state"] for item in pipe.blocked_by(pipeline)] == [pipe.PILOT_DECISION]
    # a step confirming other behaviors than the specification asked for does not happen
    with pytest.raises(pipe.PipelineError):
        pipe.advance(pipe.start(specification), pipe.DRAFTED,
                     {"origin": "ai_proposal", "draft_id": "x"}, specification=dict(specification, training_level=9))


# -- determinism, and what this line did not do -----------------------------------------------------------------------
def test_k10_the_whole_set_is_deterministic_to_the_byte_and_calls_no_model():
    """Two runs, the same bytes. No model is called, imported or needed, here or in the candidates."""
    one = json.dumps(ccc.set_report(), sort_keys=True, ensure_ascii=False, default=str)
    other = json.dumps(ccc.set_report(), sort_keys=True, ensure_ascii=False, default=str)
    assert one == other
    assert ccc.set_report()["deterministic"] == {"model_calls": 0, "random": False, "clock": False}
    # measured on the source, not promised: no provider, client, key or request anywhere in these two files
    import ast
    for name in ("test_competency_case_candidates.py", "test_phase3_competency_cases.py"):
        text = pathlib.Path(name).read_text(encoding="utf-8")
        imported = set()
        for node in ast.walk(ast.parse(text)):
            if isinstance(node, ast.Import):
                imported.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.level == 0:
                imported.add((node.module or "").split(".")[0])
        assert not imported & {"anthropic", "openai", "httpx", "requests", "urllib", "socket", "random", "time",
                               "datetime", "clinical_core"}, sorted(imported)


def test_k11_what_is_still_missing_is_named_and_measured_and_nothing_here_grants_it(report):
    """Six things, six different answerers. None follows from another, and no state of any machine grants one."""
    found = report["still_missing"]
    named = {item["what"] for item in found["missing"]}
    assert named == {"THE_FACULTY_SIGNATURE_OF_THE_OPPORTUNITY", "THE_CLINICAL_AUTHORSHIP_OF_THE_CASE",
                     pipe.CURRICULAR_REVIEWED, pipe.CLINICALLY_VALIDATED, "THE_TWO_FRAMEWORK_APPROVALS",
                     pipe.PILOT_DECISION}
    assert all(item["who"].strip() and item["why"].strip() for item in found["missing"])
    authorship = next(item for item in found["missing"] if item["what"] == "THE_CLINICAL_AUTHORSHIP_OF_THE_CASE")
    assert authorship["measured"]["fields"] == 12
    assert authorship["measured"]["constructor"] == "clinical_cases._case"
    approvals = next(item for item in found["missing"] if item["what"] == "THE_TWO_FRAMEWORK_APPROVALS")
    assert approvals["measured"] == {"approval_today": cr.NOT_APPROVED, "may_be_read_formatively": False,
                                     "may_assess_competence": False}
    assert found["usable_with_residents"] is False
    # and the three limitations of this module itself are declared, not left to be discovered
    assert {item["limitation"] for item in found["limitations_of_this_module"]} == {
        "THE_FIXTURE_ENCOUNTERS_ARE_NOT_ENCOUNTERS", "NO_CURRICULAR_READING_REACHES_ANY_SCREEN",
        "NOTHING_OF_THIS_LINE_IS_PERSISTED", "THE_CANDIDATES_ARE_NOT_IN_THE_BANK"}
    assert all(item["why"].strip() for item in found["limitations_of_this_module"])


def test_k12_no_runtime_module_imports_this_line_and_no_screen_shows_it():
    """Measured over the repository: these two files are read by tests and by nothing the application runs."""
    import ast
    root = pathlib.Path(__file__).resolve().parent
    mine = {"test_competency_case_candidates", "test_phase3_competency_cases"}
    importers = []
    for path in python_files(root):
        if path.relative_to(root).parts[0] in {".venv", ".claude", "clinical_core"} or path.name.startswith("test_"):
            continue
        names = set()
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Import):
                names.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.level == 0:
                names.add((node.module or "").split(".")[0])
        if names & mine:
            importers.append(path.relative_to(root).as_posix())
    assert importers == [], importers


# -- the document says what the code measured -------------------------------------------------------------------------
DOCUMENT = "docs/PHASE3_COMPETENCY_CASE_CANDIDATES.md"


def test_k13_the_document_quotes_the_numbers_this_code_measures(report):
    """A document that states a measurement is bound to it: the numbers come from here, not from memory."""
    text = " ".join(pathlib.Path(DOCUMENT).read_text(encoding="utf-8").split())
    states = report["behavior_states_reached"]
    for quoted in (f"**{report['candidates']}**",
                   f"**{len(report['competencies_covered'])} de {report['competencies_of_the_programme']}**",
                   f"**{len(report['clinical_contexts_covered'])} de {report['clinical_contexts_modelled']}**",
                   f"**{states['OBSERVED']} · {states['NOT_OBSERVED_DESPITE_AN_OPPORTUNITY']} · "
                   f"{states['NOT_ASSESSABLE_IN_THIS_ENCOUNTER']} · {states['INSUFFICIENT_INFORMATION']}**"):
        assert quoted in text, f"the document does not quote {quoted}"
    for candidate in ccc.CANDIDATES:
        assert f"`{candidate.id}`" in text
    for code in report["not_in_the_set"]:
        assert f"`{code}`" in text
    assert report["contrast_with_the_bank"]["bank_case"] in text


def test_k14_the_document_states_what_this_line_did_not_do():
    # normalised: emphasis and capitals are presentation, and a claim must be stated whichever way it is written
    text = " ".join(pathlib.Path(DOCUMENT).read_text(encoding="utf-8").split()).replace("*", "").lower()
    for claim in ("no aprueba ningún marco", "no declara ninguna oportunidad", "no genera ningún caso",
                  "no se añadió ningún caso al banco", "el piloto con residentes sigue pospuesto",
                  "ninguna lectura curricular aparece en pantalla"):
        assert claim in text, f"the document does not state: {claim}"
