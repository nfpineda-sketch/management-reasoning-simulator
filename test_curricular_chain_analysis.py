"""FD-CURR5: la CADENA curricular de punta a punta, los candidatos nuevos y la lista de verificación humana.

EL ENCARGO (decisión docente del 2026-12-22, literal): «Continúa construyendo una **arquitectura curricular
independiente de la especialidad**. La estructura debe permitir: **documento oficial → competencia →
comportamiento observable → oportunidad clínica → evidencia del Management Trace → retroalimentación formativa**.
… **Prepara la verificación documental humana indicando exactamente qué PDF, versión, página y competencia
necesitamos comprobar.** … marcos curriculares configurables; vinculación de competencias por nivel de formación;
**generación de casos sintéticos**; **variantes clínicas de casos existentes**; **propuestas de casos originales
basadas en necesidades curriculares**; **interfaces exclusivamente docentes para revisar candidatos**;
retroalimentación formativa sustentada en evidencia. … **No confundas la aprobación para desarrollo formativo con
la validación educativa ni con la autorización para evaluación sumativa.**»

QUÉ MIDE ESTE ARNÉS, y qué NO vuelve a medir. La infraestructura de los ciclos anteriores no se rehace: los cinco
candidatos documentales, los seis pasos de la verificación, las cinco compuertas de coherencia, la envolvente de
llegada y el caso sintético de neumonía se leen de donde ya están. Lo que se mide aquí es lo que faltaba:

* la **cadena entera corrida**, con un encuentro real de esta familia, su registro determinista y la
  retroalimentación compuesta al final -- y los tres contrastes que le dan sentido: una competencia que el
  encuentro no ofrece, y dos marcos cuyo documento nadie verificó;
* los **dos candidatos nuevos** -- una variante clínica y una propuesta original derivada de una necesidad medida --
  con sus manejos corridos por el lector congelado y el motor heredado, y la prohibición del encargo contestada
  sobre ellos;
* los **dos ejes de nivel**, que no son el mismo eje, y lo que cada marco vincula en cada uno;
* la **lista de verificación humana**, con su documento generado;
* la **superficie docente**, dibujada sobre un Streamlit falso: qué dice, qué no dice y a quién rechaza.

SIN IA, SIN RED Y SIN GASTO. Medido sobre el AST de los cuatro módulos del paquete y de este arnés.
"""
from __future__ import annotations

import ast
import functools
import hashlib
import json
import pathlib
from copy import deepcopy
from typing import Any, Mapping, Sequence

import clinical_trace as ct
import curricular_behaviors as cb
import curricular_registry as cr
import curricular_sources as cs
import curricular_chain as chain
from curricular_chain import candidates as candidates_module
from curricular_chain import ui as candidate_ui
from curricular_chain import verification as verification_module

MODULE_VERSION = "CURR5-CHAIN-ANALYSIS-1"
ROOT = pathlib.Path(__file__).resolve().parent
NOT_APPROVED = cs.NOT_APPROVED

#: La semilla fija de los encuentros de desarrollo de esta línea. La misma del arnés del ciclo anterior.
SEED = 17

#: La familia y el caso del encuentro real sobre el que se corre la cadena, y la competencia que ese encuentro
#: **sí** ofrece por construcción: es el desafío para el que el generador lo genera (`pilot_acceptance.LAUNCH`).
FAMILY = "gi_bleed"
ANCHOR_CASE = "gi_bleed_57m"

#: La competencia del contraste: el encuentro no la ofrece, y su evidencia -- si el registro la lleva -- es
#: incidental (D-6). Es además una de las tres que ninguna asignación automática entrega.
CONTRAST_COMPETENCY = "R1-04"

#: Lo que ninguna ruta de esta línea puede importar. La misma lista del arnés del ciclo anterior.
FORBIDDEN_IMPORTS = ("openai", "anthropic", "urllib", "requests", "httpx", "socket", "aiohttp")

#: Los módulos cuyo AST se recorre para afirmar que no hay modelo, red ni gasto.
MEASURED_MODULES = ("curricular_chain/__init__.py", "curricular_chain/verification.py",
                    "curricular_chain/candidates.py", "curricular_chain/ui.py",
                    "test_curricular_chain_analysis.py")

#: Los manejos que se corren sobre los candidatos de la hemorragia digestiva. La categoría es **autorada y
#: propuesta**, como las de los diez caminos de GI y las del candidato de neumonía: no es de la persona docente, no
#: es del residente y no es un puntaje. Lo que se esperaba está escrito ANTES de haberlo corrido.
GI_TRAJECTORIES: dict = {
    "A": {"short": "Volumen y sangre primero, después la fuente", "category": "REASONABLE",
          "orders": ("Give 1 litre of normal saline over 15 minutes. Transfuse 2 units of packed red cells. "
                     "Reassess in 15 minutes.",
                     "Give pantoprazole 80 mg IV. Consult gastroenterology for endoscopy. Reassess in 15 minutes."),
          "expected": ("la presión y el relleno mejoran en el primer turno con el volumen y la sangre, y la "
                       "segunda vuelta añade la vía de la fuente")},
    "B": {"short": "La fuente primero, después volumen y sangre", "category": "REASONABLE",
          "orders": ("Give pantoprazole 80 mg IV. Consult gastroenterology for endoscopy. Reassess in 15 minutes.",
                     "Give 1 litre of normal saline over 15 minutes. Transfuse 2 units of packed red cells. "
                     "Reassess in 15 minutes."),
          "expected": ("las mismas órdenes en el orden inverso: la mejora de la presión y del relleno llega en el "
                       "segundo turno y el destino se parece al de A")},
    "C": {"short": "Sólo cristaloide y esperar", "category": "INCOMPLETE",
          "orders": ("Give 1 litre of normal saline over 15 minutes. Reassess in 15 minutes.",
                     "Reassess in 15 minutes."),
          "expected": ("sin sangre y sin control de la fuente el curso se separa: la presión y el relleno se "
                       "quedan cerca de la llegada")},
}

#: Las variables observables cuyo curso se compara entre manejos. Las del arnés del ciclo anterior.
COURSE_FIELDS = ("sbp", "dbp", "hr", "spo2", "respiratory_rate", "crt")


class ChainAnalysisError(ValueError):
    """Una medición de esta línea que no se puede hacer como está pedida."""


def _generator():
    import test_synthetic_case_generation_analysis as generator
    return generator


# == 1 · un encuentro REAL, su registro determinista y su atestación de encuentro ===================================
@functools.lru_cache(maxsize=2)
def _encounter_events(seed: int = SEED) -> str:
    """Los eventos de un encuentro real de esta familia, por la ruta real de la página y en modo autorado.

    Es el mismo camino que usa el arnés de aceptación: `app.py` cargado sin la página ni la compuerta de cuentas,
    el encuentro generado por `encounter_generator`, y cada turno ejecutado por el lector congelado, la tubería de
    órdenes y el motor heredado. Los dos turnos están escritos **como los escribiría un residente**; no se escriben
    para que una competencia salga observada, y una prueba comprueba que el tercer contraste -- la competencia que
    el encuentro no ofrece -- sigue saliendo rechazada con estos mismos turnos.
    """
    import encounter_generator
    import pilot_acceptance as pa
    from test_curriculum_trajectories import execute_turn, initialize, load_engine
    engine = load_engine()
    found = encounter_generator.generate_encounter(
        pa.LAUNCH[FAMILY], engine["INITIAL_STATE"], seed=int(seed), family_id=FAMILY,
        variant_id=ANCHOR_CASE, generation_mode="authored")
    session = initialize(engine, found["state"])
    for text in ENCOUNTER_TURNS:
        execute_turn(engine, text)
    return json.dumps(list(session["management_trace"]), sort_keys=True)


#: Los dos turnos del encuentro, tal como los escribiría un residente: el modelo, la prioridad, las órdenes, lo que
#: espera y lo que reevaluará. No son un guion de la competencia: son una conducta.
ENCOUNTER_TURNS = (
    ("My working model is hypovolaemic shock from an upper gastrointestinal bleed. My priority is to restore "
     "circulating volume and oxygen-carrying capacity. Give 1 litre of normal saline over 15 minutes and "
     "transfuse 2 units of packed red cells. I expect the systolic pressure and capillary refill to improve. "
     "Reassess blood pressure, heart rate and capillary refill in 15 minutes."),
    ("Reassess blood pressure, heart rate, capillary refill and mental status now. Give pantoprazole 80 mg IV and "
     "consult gastroenterology for endoscopy."),
)


def encounter(seed: int = SEED) -> dict:
    """El encuentro real: sus eventos, su registro determinista y la atestación que el registro de intento sería.

    El registro de intento se arma con los dos campos de los que depende la oportunidad -- el desafío del
    encuentro y la base de evaluación congelada con él -- y con nada más: lo demás lo decide el propio
    `observation_opportunities`, y esta capa no lo suple.
    """
    import evaluation_basis
    import pilot_acceptance as pa
    events = json.loads(_encounter_events(int(seed)))
    trace = ct.read(events, encounter={"case_id": ANCHOR_CASE,
                                       "setting": "development encounter of this measurement"})
    problems = ct.problems(trace)
    if problems:
        raise ChainAnalysisError(f"el registro del encuentro no lee: {problems}")
    record = {"challenge_id": pa.LAUNCH[FAMILY],
              "encounter": {"evaluation_basis": evaluation_basis.freeze(ANCHOR_CASE)},
              "payload": {"session": {}}}
    return {"schema": "curricular_chain_encounter_v1", "family": FAMILY, "case_id": ANCHOR_CASE,
            "challenge_id": pa.LAUNCH[FAMILY], "seed": int(seed),
            "turns": list(ENCOUNTER_TURNS), "events": len(events),
            "trace": trace, "record": record,
            "trace_digest": trace.get("trace_digest"),
            "model_calls": 0,
            "authority": ("El motor heredado, que es la única autoridad en tiempo de ejecución "
                          "(COMMON_CORE_RUNTIME_AUTHORITY = False). Ninguna autoridad de desarrollo se abrió.")}


# == 2 · la cadena corrida, y sus tres contrastes ==================================================================
def chain_run(seed: int = SEED) -> dict:
    """La cadena de los seis eslabones, corrida de verdad, y los tres contrastes que la hacen legible.

    Un solo resultado verde no dice nada: lo que dice algo es que la MISMA llamada devuelva cuatro respuestas
    distintas según lo que falte -- nada, la oportunidad, o el documento.
    """
    import pilot_acceptance as pa
    found = encounter(int(seed))
    program = cr.emergency_medicine()
    complete = chain.chain(program, pa.LAUNCH[FAMILY], trace=found["trace"], record=found["record"])
    contrasts = {
        "the_encounter_does_not_offer_this_competency": chain.chain(
            program, CONTRAST_COMPETENCY, trace=found["trace"], record=found["record"]),
        "internal_medicine_document_is_not_verified": chain.chain(
            cr.internal_medicine(), "SAMPLE-IM1", trace=found["trace"], record=found["record"]),
        "hospital_medicine_document_is_not_verified": chain.chain(
            cr.hospital_medicine(), "SAMPLE-HM1", trace=found["trace"], record=found["record"]),
        "no_encounter_was_named": chain.chain(program, pa.LAUNCH[FAMILY]),
    }
    feedback = next((dict(link.get("feedback") or {}) for link in complete["links"]
                     if link["link"] == chain.FEEDBACK and link.get("feedback")), {})
    return {
        "schema": "curricular_chain_run_v1", "version": MODULE_VERSION,
        "encounter": {key: found[key] for key in ("family", "case_id", "challenge_id", "seed", "events",
                                                  "trace_digest", "turns")},
        "complete": {"competency": complete["competency"], "by_link": complete["by_link"],
                     "complete": complete["complete"],
                     "links": [{"link": item["link"], "state": item["state"], "why": item["why"]}
                               for item in complete["links"]]},
        "feedback": feedback,
        "feedback_problems": chain.feedback_problems(feedback),
        "contrasts": {name: {"program_id": item["program_id"], "competency": item["competency"],
                             "by_link": item["by_link"], "complete": item["complete"],
                             "first_link_not_resolved": item["first_link_not_resolved"]}
                      for name, item in contrasts.items()},
        "the_four_answers_differ": len({json.dumps(item["by_link"], sort_keys=True)
                                        for item in (complete, *contrasts.values())}) == 4,
        "nothing_is_shown_to_anybody": not bool(feedback.get("may_be_shown")),
        "why_nothing_is_shown": feedback.get("why_not_shown"),
        "approval": NOT_APPROVED,
        "what_this_is_not": ("Una lectura curricular de nadie. El encuentro es de esta medición, el registro no se "
                             "persiste, la retroalimentación no se muestra y ningún marco está aprobado."),
    }


def bindings_agree() -> dict:
    """Que las vinculaciones del PROGRAMA y las del léxico son la misma lista para el marco de referencia.

    `behavior_link` lee las del programa, porque son las únicas que existen para una muestra provisional. Que para
    el marco de referencia coincidan con `curricular_behaviors.bindings_of` se **mide**; si dejaran de coincidir, el
    tercer eslabón diría una cosa distinta según por dónde se preguntara.
    """
    program = cr.emergency_medicine()
    keys = ("behavior_id", "behavior", "reads", "context", "bound")
    rows = {}
    for item in program["competencies"]:
        mine = [{key: part.get(key) for key in keys} for part in item["bindings"]]
        theirs = [{key: part.get(key) for key in keys} for part in cb.bindings_of(item["code"])]
        rows[item["code"]] = mine == theirs
    return {"schema": "curricular_bindings_agree_v1", "competencies": len(rows),
            "agree": sorted(code for code, same in rows.items() if same),
            "disagree": sorted(code for code, same in rows.items() if not same),
            "all_agree": all(rows.values()),
            "why_it_matters": ("El tercer eslabón lee las vinculaciones del programa. Si el léxico y el programa "
                               "dejaran de coincidir, la misma pregunta tendría dos respuestas.")}


def specialty_independence() -> dict:
    """Que la cadena es independiente de la especialidad: medido, no afirmado.

    Dos cosas, y hacen falta las dos. Primera: la **misma** llamada resuelve los tres programas declarados, cada uno
    con su propia especialidad, sin que ninguno tenga una rama propia. Segunda: ningún módulo del paquete contiene
    la **clave de una especialidad** como literal, así que no puede haber una rama escondida -- las claves viven en
    las declaraciones del registro, que es donde una especialidad nueva se añade.
    """
    programs = cr.programs()
    keys = sorted({str(dict(item["document"]).get("specialty")) for item in programs.values()})
    resolved = {}
    for program_id, program in programs.items():
        code = str(dict(program["competencies"][0])["code"])
        resolved[program_id] = {"specialty": str(dict(program["document"]).get("specialty")),
                                "by_link": chain.chain(program, code)["by_link"]}
    literals = {}
    for name in MEASURED_MODULES:
        if not name.startswith("curricular_chain/"):
            continue
        tree = ast.parse((ROOT / name).read_text(encoding="utf-8"))
        found = sorted({node.value for node in ast.walk(tree)
                        if isinstance(node, ast.Constant) and isinstance(node.value, str)
                        and node.value in keys})
        literals[name] = found
    return {
        "schema": "curricular_specialty_independence_v1",
        "specialty_keys": keys,
        "resolved": resolved,
        "one_call_resolves_every_programme": len(resolved) == len(programs),
        "specialty_literals_in_the_package": {name: found for name, found in literals.items() if found},
        "no_module_of_the_package_names_a_specialty": not any(literals.values()),
        "where_a_specialty_is_added": "curricular_registry: one declaration, as the previous cycle measured",
        "approval": NOT_APPROVED,
    }


# == 3 · los dos ejes de nivel =====================================================================================
def level_axes() -> dict:
    """Los dos ejes de nivel de los tres programas, medidos. No son grados de lo mismo y ninguno se asigna a nadie.

    Es la respuesta medida a «vinculación de competencias por nivel de formación … hoy existe en Urgencia (1-3) y
    no en las otras»: lo que Urgencia tiene en el eje del **año de formación** se lee de `curriculum`, y lo que
    tiene en el eje del **nivel que describe el documento** se lee de las citas de su mapeo. Los dos marcos
    provisionales no tienen ninguno de los dos, y el segundo no se puede rellenar de memoria: el nivel de un
    documento de hitos se lee del documento, como su convención de páginas.
    """
    found = {}
    for program_id, program in cr.programs().items():
        axes = chain.level_axis(program)
        found[program_id] = {
            "document_state": program["document_state"],
            "training_year_levels": axes[chain.TRAINING_YEAR]["levels"],
            "training_year_by_level": axes[chain.TRAINING_YEAR]["by_level"],
            "competencies_with_no_training_year": axes[chain.TRAINING_YEAR]["unassigned"],
            "document_levels": axes[chain.DOCUMENT_LEVEL]["levels"],
            "document_levels_by_level": axes[chain.DOCUMENT_LEVEL]["by_level"],
            "competencies_with_a_document_level": axes[chain.DOCUMENT_LEVEL]["competencies_with_a_level"],
            "competencies_without_a_document_level": axes[chain.DOCUMENT_LEVEL]["competencies_without_a_level"],
            "selects_at_a_level": sorted(item["code"] for item in cr.select(program, level=1)),
        }
    return {"schema": "curricular_level_axes_measured_v1", "axes": list(chain.LEVEL_AXES),
            "programs": found,
            "only_the_reference_binds_either": sorted(
                key for key, item in found.items() if item["training_year_levels"] or item["document_levels"]),
            "the_document_level_is_never_assigned": True,
            # HALLAZGO MATERIAL de esta línea. Las únicas competencias cuyo mapeo registra el nivel o la etapa que
            # el documento oficial describe son exactamente las tres que corren en el motor heredado y que ninguna
            # asignación automática entrega. El eje del documento existe, y existe donde ningún residente llega.
            "and_the_only_ones_that_record_it_are_the_unreachable_three": (
                found[cr.EMERGENCY_MEDICINE]["competencies_with_a_document_level"]
                == sorted(__import__("curriculum").LEGACY_ENGINE_CHALLENGES)),
            "what_a_provisional_programme_needs": ("El eje del documento se rellena en V5 de la verificación, con "
                                                   "el PDF delante: es una propiedad del documento, no una "
                                                   "convención que este repositorio pueda elegir."),
            "approval": NOT_APPROVED}


# == 4 · los candidatos nuevos, corridos ===========================================================================
def _run_trajectory(case: Mapping, trajectory_id: str) -> dict:
    """Un manejo corrido sobre un candidato de esta familia, con lo que el encuentro devolvió y nada más.

    Reutiliza el encuentro sintético del arnés del ciclo anterior -- el lector congelado, la tubería de órdenes, el
    libro y el motor heredado -- y no abre ninguna sesión de sombra ni ninguna autoridad.
    """
    generator = _generator()
    declared = dict(GI_TRAJECTORIES.get(str(trajectory_id)) or {})
    if not declared:
        raise ChainAnalysisError(f"{trajectory_id!r} no es un manejo declarado para {FAMILY}")
    found = generator.SyntheticEncounter(dict(case))
    course, turns, classes = [found.course()], [], []
    for text in declared["orders"]:
        entry = found.order(text)
        read = [order["class"] for order in entry["orders"]]
        classes += read
        turns.append({"text": text, "executed": bool(entry["executed"]),
                      "clarification": entry["clarification"],
                      "order_classes_the_reader_read": read,
                      "fates": sorted({order["fate"] for order in entry["orders"]})})
        course.append(found.course())
    return {
        "schema": "curricular_candidate_trajectory_v1", "trajectory": str(trajectory_id),
        "short": declared["short"], "category_proposed": declared["category"],
        "expected_before_it_ran": declared["expected"],
        "case_id": dict(case)["id"], "family": FAMILY,
        "turns": turns, "course": course, "final": course[-1],
        "order_classes": sorted(set(classes) - {"reassessment"}),
        "order_classes_by_turn": [[name for name in turn["order_classes_the_reader_read"]
                                   if name != "reassessment"] for turn in turns],
        "every_turn_executed": all(item["executed"] for item in turns),
        "state": _generator().RUN_NOT_REVIEWED,
        "authority": ("El motor heredado, la única autoridad en tiempo de ejecución "
                      "(COMMON_CORE_RUNTIME_AUTHORITY = False)."),
    }


def plurality(case: Mapping) -> dict:
    """La prohibición del encargo, contestada sobre este candidato con tres medidas y no con una frase."""
    generator = _generator()
    case = dict(case)
    supported = sorted(dict(case.get("engine") or {}).get("definitive_actions") or ())
    if len(supported) < 2:
        raise generator.SingleSequenceRefused(
            f"{case['id']}: el caso declara {len(supported)} intervención(es) definitiva(s)")
    runs = {name: _run_trajectory(case, name) for name in sorted(GI_TRAJECTORIES)}
    reasonable = [name for name, item in runs.items() if item["category_proposed"] == "REASONABLE"]
    first, second = runs[reasonable[0]], runs[reasonable[1]]
    others = [name for name in runs if name not in reasonable]
    return {
        "schema": "curricular_candidate_plurality_v1", "case_id": case["id"],
        "definitive_interventions_the_case_declares": supported,
        "trajectories_run": sorted(runs),
        "order_class_sets": {name: item["order_classes"] for name, item in runs.items()},
        "order_class_sequences": {name: item["order_classes_by_turn"] for name, item in runs.items()},
        "the_two_reasonable_managements_differ": first["order_classes_by_turn"] != second["order_classes_by_turn"],
        "and_they_give_the_same_orders_in_a_different_order": (
            first["order_classes"] == second["order_classes"]
            and first["order_classes_by_turn"] != second["order_classes_by_turn"]),
        "they_reach_a_comparable_state": {
            "compared": [reasonable[0], reasonable[1]],
            "distance": {name: round(abs(first["final"][name] - second["final"][name]), 3)
                         for name in COURSE_FIELDS}},
        "the_incomplete_management_separates": {
            name: {field: round(abs(first["final"][field] - runs[name]["final"][field]), 3)
                   for field in COURSE_FIELDS} for name in others},
        "final_spread": {name: {key: runs[key]["final"][name] for key in runs} for name in COURSE_FIELDS},
        "every_turn_executed": all(item["every_turn_executed"] for item in runs.values()),
        "state": generator.RUN_NOT_REVIEWED,
        "what_this_is_not": ("Una revisión. Los manejos se corrieron y ninguna persona docente los ha mirado, y la "
                             "categoría propuesta de cada uno no es un juicio ni un puntaje."),
    }


def comorbidity_gate_bite() -> dict:
    """La compuerta de antecedentes rechaza la lista del PROPIO caso del que la variante copia todo. Medido.

    Es el hallazgo material de esta línea sobre la composición (`TD-421`): la compuerta acepta un antecedente
    declarado sólo cuando alguna frase reusada lo nombra **literalmente**, y los casos de esta familia declaran
    «previous peptic ulcer» y «osteoarthritis» mientras sus historias dicen «I had a stomach ulcer years ago and
    have arthritis» -- las palabras del paciente, no la etiqueta codificada. El control en la otra dirección va
    con él: con la lista vacía la misma composición pasa, así que lo que rechaza es la lista y no la composición.
    """
    import clinical_cases
    generator = _generator()
    source = clinical_cases.variant_by_id(candidates_module.CLINICAL_VARIANT_CONFIGURATION["anchor_case"])
    declared = list(dict(source["patient"]).get("comorbidities") or ())
    with_its_own = {**deepcopy(candidates_module.CLINICAL_VARIANT_CONFIGURATION),
                    "patient": {**dict(candidates_module.CLINICAL_VARIANT_CONFIGURATION["patient"]),
                                "comorbidities": tuple(declared)}}
    refused, why = False, None
    try:
        generator.coherence(with_its_own)
    except generator.IncoherentComposition as error:
        refused, why = True, str(error)
    passes = generator.coherence(candidates_module.CLINICAL_VARIANT_CONFIGURATION)
    return {
        "schema": "curricular_comorbidity_gate_bite_v1",
        "source_case": source["id"], "it_declares": declared,
        "vocabulary_of_the_family": generator._family_comorbidities(FAMILY),
        "the_gate_refuses_the_source_cases_own_list": refused, "why": why,
        "and_with_an_empty_list_the_same_composition_passes": bool(passes.get("coherent")),
        "what_it_means": ("La compuerta compara cadenas literales, y `patient.comorbidities` es una etiqueta "
                          "clínica mientras la historia son las palabras del paciente. Un candidato de esta "
                          "familia no puede declarar los antecedentes que sus propios casos declaran, y por eso "
                          "los dos candidatos nuevos los declaran vacíos y lo dicen en lo que requiere revisión."),
        "what_this_is_not": ("Un cambio de la compuerta. El arnés del ciclo anterior no se tocó y sus conteos "
                             "publicados siguen siendo los suyos."),
    }


def new_candidates() -> dict:
    """Los dos candidatos nuevos, construidos y corridos, con lo que cada uno requiere revisión."""
    program = cr.emergency_medicine()
    found = {}
    for kind in (candidates_module.CLINICAL_VARIANT, candidates_module.ORIGINAL_PROPOSAL):
        built = candidates_module.build(kind, program=program)
        found[kind] = {
            "identifier": built["identifier"], "kind": built["kind"],
            "competency": built["competency"], "family": built["family"],
            "anchor_case": built["anchor_case"],
            "digest": built["digest"]["digest"],
            "narrative": {key: built["narrative"][key] for key in
                          ("elements_total", "reused_verbatim", "recomposed_by_a_template", "cases_it_reuses")},
            "presentation": built["case"]["presentation"],
            "physiology": {"copied": len(built["initial_physiology"]["copied"]),
                           "inside_the_range": len(built["initial_physiology"]["inside_the_range"])},
            "coherence_problems": len(built["coherence"]["problems"]),
            "opportunity_state": built["opportunities"]["state"],
            "registration": built["registration"],
            "requires_review": [item["item"] for item in built["requires_review"]],
            "plurality": plurality(built["case"]),
        }
    variant = found[candidates_module.CLINICAL_VARIANT]
    import clinical_cases
    source = clinical_cases.variant_by_id(candidates_module.CLINICAL_VARIANT_CONFIGURATION["anchor_case"])
    return {
        "schema": "curricular_new_candidates_v1", "version": MODULE_VERSION,
        "needs": candidates_module.needs(),
        "candidates": found,
        # lo que hace de una variante una variante: su presentación sale de la plantilla IDÉNTICA a la del caso del
        # que copia, porque la edad y el sexo no cambian. Si la plantilla tocara algo más, esto lo diría.
        "the_variants_presentation_is_identical_to_its_source": (
            variant["presentation"] == source["presentation"]),
        "comorbidity_gate": comorbidity_gate_bite(),
        "none_is_registered": not any(item["registration"]["registered_anywhere"] for item in found.values()),
        "approval": NOT_APPROVED,
        "what_this_is_not": ("Casos. Son candidatos sintéticos: ninguno está en el banco, ninguna persona docente "
                             "los ha revisado, nadie ha validado su medicina y ninguno llega a un residente."),
    }


# == 5 · la superficie docente, dibujada sin Streamlit =============================================================
class FakeStreamlit:
    """Un Streamlit de mentira que anota todo lo que la página dibuja. No hay servidor, no hay navegador.

    Es el patrón que este repositorio ya usa para las páginas de revisión docente: la página sólo dibuja, así que
    se la puede medir anotando lo que dibujó.
    """

    def __init__(self, *, choose: Any = None, press: bool = False):
        self.session_state: dict = {}
        self.drawn: list = []
        self.errors: list = []
        self.stopped = False
        self._choose, self._press = choose, bool(press)

    def _say(self, kind: str, value: Any) -> None:
        self.drawn.append({"kind": kind, "text": value})

    def title(self, text, *args, **kwargs): self._say("title", text)
    def subheader(self, text, *args, **kwargs): self._say("subheader", text)
    def write(self, text="", *args, **kwargs): self._say("write", text)
    def caption(self, text="", *args, **kwargs): self._say("caption", text)
    def warning(self, text="", *args, **kwargs): self._say("warning", text)
    def code(self, text="", *args, **kwargs): self._say("code", text)
    def table(self, rows, *args, **kwargs): self._say("table", rows)

    def error(self, text="", *args, **kwargs):
        self.errors.append(text)
        self._say("error", text)

    def expander(self, label, *args, **kwargs):
        import contextlib
        self._say("expander", label)
        return contextlib.nullcontext()

    def radio(self, label, options, index=0, **kwargs):
        self._say("radio", {"label": label, "options": list(options)})
        return self._choose if self._choose in list(options) else list(options)[index]

    def text_area(self, label, value="", **kwargs):
        self._say("text_area", {"label": label, "value": value})
        return value

    def button(self, label, **kwargs):
        self._say("button", label)
        return self._press

    def stop(self):
        self.stopped = True
        raise _Stopped()

    def text(self) -> str:
        return "\n".join(json.dumps(item["text"], ensure_ascii=False, default=str) for item in self.drawn)


class _Stopped(Exception):
    """Lo que `st.stop()` hace en este Streamlit de mentira: cortar la página."""


def gate_matrix() -> dict:
    """Cada condición de la compuerta, con lo que la hace fallar y lo que entonces se dibuja. Falla cerrado."""
    base = {candidate_ui.FLAG: candidate_ui.MODE_ON}
    cases = {
        "not_requested": ({}, {"accounts": True, "role": "faculty"}),
        "complete": (dict(base), {"accounts": True, "role": "faculty"}),
        "flag_is_not_on": ({candidate_ui.FLAG: "yes"}, {"accounts": True, "role": "faculty"}),
        "flag_came_from_secrets": (dict(base), {"accounts": True, "role": "faculty", "in_secrets": True}),
        "another_environment": ({**base, "MRS_FACULTY_DEVELOPMENT_REVIEW": "on"},
                                {"accounts": True, "role": "faculty"}),
        "shared_password": (dict(base), {"accounts": False, "role": "faculty"}),
        "resident_account": (dict(base), {"accounts": True, "role": "resident"}),
        "no_account": (dict(base), {"accounts": True, "role": None}),
        "streamlit_cloud": (dict(base), {"accounts": True, "role": "faculty", "on_cloud": True}),
    }
    rows = {name: candidate_ui.decide(environ, **kwargs) for name, (environ, kwargs) in cases.items()}
    return {
        "schema": "curricular_candidate_gate_matrix_v1", "flag": candidate_ui.FLAG,
        "conditions": list(candidate_ui.CONDITIONS),
        "rows": {name: {"requested": item["requested"], "enabled": item["enabled"],
                        "access": item["access"], "problems": item["problems"]}
                 for name, item in rows.items()},
        "only_the_complete_configuration_is_enabled": sorted(
            name for name, item in rows.items() if item["enabled"]) == ["complete"],
        "an_absent_flag_evaluates_nothing": not rows["not_requested"]["conditions"],
        "approval": NOT_APPROVED,
    }


def refusal_text(role: str = "resident", *, incomplete: bool = False) -> dict:
    """Lo que la compuerta dibuja a quien no puede entrar. A un residente, una frase y ninguna configuración.

    ``incomplete`` añade un problema de CONFIGURACIÓN -- otro entorno docente nombrado en el mismo proceso -- para
    medir que una cuenta docente sí recibe las razones. Sin él, lo único que falla es la cuenta.
    """
    fake = FakeStreamlit()
    environ = {candidate_ui.FLAG: candidate_ui.MODE_ON}
    if incomplete:
        environ["MRS_PHASE3_GI_PILOT"] = "on"
    try:
        candidate_ui.gate(fake, {"user": {"role": str(role)}}, True, environ)
    except _Stopped:
        pass
    return {"role": str(role), "stopped": fake.stopped, "errors": list(fake.errors),
            "text": fake.text(), "names_a_condition": any(name in fake.text()
                                                          for name in candidate_ui.CONDITIONS)}


def page_text(*, choose: str | None = None, press: bool = False) -> dict:
    """La página docente, dibujada entera, con lo que dice y lo que no dice."""
    fake = FakeStreamlit(choose=choose, press=press)
    decision = candidate_ui.decide({candidate_ui.FLAG: candidate_ui.MODE_ON}, accounts=True, role="faculty")
    candidate_ui.page(fake, decision)
    text = fake.text()
    return {
        "schema": "curricular_candidate_page_v1",
        "chosen": choose,
        "elements": len(fake.drawn),
        "kinds": sorted({item["kind"] for item in fake.drawn}),
        "banner": candidate_ui.BANNER in text,
        "says_reading_records_nothing": candidate_ui.READING_RECORDS_NOTHING in text,
        "says_it_is_not_authorized_for_residents": "NOT_AUTHORIZED_FOR_RESIDENTS" in text,
        "session_state_keys": sorted(fake.session_state),
        "minute_drawn": any(item["kind"] == "code" for item in fake.drawn),
        "text": text,
        "characters": len(text),
    }


# == 6 · sin modelo, sin red, sin gasto ============================================================================
def deterministic_and_free() -> dict:
    """Que no hay modelo, red ni gasto en ninguna ruta de esta línea, medido sobre el AST de sus módulos."""
    found = {}
    for name in MEASURED_MODULES:
        tree = ast.parse((ROOT / name).read_text(encoding="utf-8"))
        imported = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported |= {alias.name.split(".")[0] for alias in node.names}
            elif isinstance(node, ast.ImportFrom) and node.module:
                imported.add(node.module.split(".")[0])
        found[name] = {"imports": sorted(imported),
                       "forbidden": sorted(imported & {part.split(".")[0] for part in FORBIDDEN_IMPORTS})}
    offenders = {name: item["forbidden"] for name, item in found.items() if item["forbidden"]}
    return {"schema": "curricular_chain_cost_v1", "modules": found,
            "forbidden_imports_found": offenders,
            "model_calls": 0, "network_calls": 0, "paid_calls": 0,
            "free_of_models_and_network": not offenders,
            "statement": ("La cadena lee lo que el repositorio ya tiene y la retroalimentación se compone de un "
                          "repertorio declarado. No hay llamada a ningún modelo, ninguna de red y ningún gasto.")}


# == 7 · el documento generado de la lista de verificación =========================================================
DOCUMENT = "docs/PHASE5_DOCUMENT_VERIFICATION_CHECKLIST.md"

HEADER = """# Verificación documental humana: qué PDF, qué versión, qué página y qué competencia (2026-12-22)

**Estado: preparada y no hecha.** Ningún documento se abrió, nada se descargó, ningún estado se promovió y ninguna
competencia se localizó. Documento **generado** por `test_curricular_chain_analysis.render_all()`; una prueba
compara sus bytes. Decisiones propuestas: `FD-CURR5-05` a `FD-CURR5-08`.

El encargo docente del 2026-12-22 pide «exactamente qué PDF, versión, página y competencia necesitamos comprobar».
Esto es esa lista. Cada celda vacía la tiene que llenar una persona con el documento delante: **campos que una
máquina puede suministrar: {machine}**; **candidatos declarables hoy: {declarable}**.
"""

APPENDIX = """## Apéndice · cómo se reproduce

Arnés `test_curricular_chain_analysis.py`; pruebas `test_curricular_chain.py`. Paquete `curricular_chain`
(`verification.worksheet()`). Llamadas de modelo: **0**. Llamadas de red: **0**. Gasto: **0**.

Los campos exigidos salen del validador (`curricular_program.DOCUMENT_FIELDS`) y no de esta lista; las trampas, del
texto de la recopilación publicada; el ejemplo resuelto, de `competency_mapping`. Si el validador cambia, esta
lista cambia con él y la prueba de bytes lo dice.
"""


def _row_lines(row: Mapping) -> list:
    found = [f"### Candidato {row['candidate']} · {row['pdf']['organization']} — {row['pdf']['document']}",
             "",
             f"| columna | lo que hay que comprobar | lo que hay hoy |",
             f"|---|---|---|",
             f"| **PDF** | `{row['pdf']['file']}` | {row['pdf']['url']} |",
             f"| **Versión** | de la **portada**, no del nombre del archivo | "
             f"{row['version']['as_the_public_page_states_it']} |",
             f"| **Página** | la convención de páginas, y después la página bajo ella | "
             f"{row['page']['page_convention'] or '— sin leer —'} |",
             f"| **Competencia** | la que nombre «{row['competency']['must_answer_to_the_record_field']}», con su "
             f"código, su página y un comportamiento observable en las palabras del documento | "
             f"{row['competency']['code'] or '— sin localizar —'} |",
             f"| **Firma** | quién la verificó y cuándo | "
             f"{row['signature']['verified_by'] or '— sin firmar —'} |",
             "",
             f"Especialidad: `{row['specialty']}`. Estado: `{row['state']}`. "
             f"Campos que faltan: {', '.join(f'`{name}`' for name in row['fields_still_missing'])}.",
             "",
             "**Trampas que la recopilación dejó abiertas para este candidato:**", ""]
    for trap in row["traps_the_collection_left_open"]:
        found.append(f"- {trap}")
    found.append("")
    return found


def render_all() -> str:
    """El documento, generado del propio resultado. Nunca se escribe a mano."""
    found = verification_module.worksheet()
    example = found["worked_example"]
    parts = [HEADER.format(machine=found["fields_a_machine_can_supply"],
                           declarable=found["candidates_declarable_today"]),
             "---", "",
             "## 1 · Por qué «la página» son dos respuestas", "",
             f"La convención de páginas que usa esa fuente, y después la página bajo esa convención. No es una "
             f"sutileza: en la fuente de Urgencia que este repositorio ya verificó, el **mismo** elemento del hito "
             f"es la página **{example['page']['page_under_that_convention']}** del PDF y la página **1** de la "
             f"hoja impresa — así lo escribe su propia localización, "
             f"«{example['page']['locator_as_the_repository_writes_it']}», con la convención "
             f"«{example['page']['page_convention']}». Una lista que pidiera «la página» recogería una de las dos "
             f"y no diría cuál.", "",
             "## 2 · Un ejemplo resuelto: una fuente que alguien sí verificó", "",
             f"No hay que imaginarlo. `{example['pdf']['file']}` es una fuente de este repositorio, verificada el "
             f"{example['signature']['verified_on']}, y trae cada celda que esta lista pide:", "",
             "| columna | valor |", "|---|---|",
             f"| PDF | `{example['pdf']['file']}` |",
             f"| Versión (de la portada) | {example['version']['version']} |",
             f"| Convención de páginas | {example['page']['page_convention']} |",
             f"| Página bajo esa convención | {example['page']['page_under_that_convention']} |",
             f"| Localización como la escribe el repositorio | {example['page']['locator_as_the_repository_writes_it']} |",
             f"| Competencia | {example['competency']['code']} — {example['competency']['label']} |",
             f"| Comportamiento, en las palabras del documento | {example['competency']['element_in_the_documents_own_words']} |",
             f"| Nivel que el documento describe | {example['competency']['level_the_document_describes']} |",
             f"| Alcance | {example['competency']['scope']} |",
             f"| Firma | {example['signature']['verified_on']} · {example['signature']['verified_by']} |",
             "",
             "## 3 · Los cinco candidatos, uno por uno", ""]
    for row in found["rows"]:
        parts += _row_lines(row)
    parts += ["## 4 · Los seis pasos, y quién puede dar cada uno", "",
              "| paso | qué | quién |", "|---|---|---|"]
    for step in found["steps"]:
        parts.append(f"| `{step['id']}` | {step['what']} | {step['who']} |")
    parts += ["",
              "## 5 · Lo que la declaración exige, leído del validador", "",
              f"Documento: {', '.join(f'`{name}`' for name in found['required_fields']['document'])}.", "",
              f"Competencia: {', '.join(f'`{name}`' for name in found['required_fields']['competency'])}.", "",
              "## 6 · Lo que esta lista no es", "",
              "Una verificación. Las cinco filas están **esperando a una persona con el documento**: no se abrió "
              "ningún PDF, no se descargó nada, no se promovió ningún estado y no se localizó ninguna competencia. "
              "Mientras eso siga así, los dos marcos provisionales **no pueden leer la evidencia de ningún "
              "encuentro real**, y lo rechazan el registro y la capa de lectura, no este documento.", "",
              APPENDIX]
    return "\n".join(parts).rstrip("\n") + "\n"


def write_document() -> pathlib.Path:
    path = ROOT / DOCUMENT
    path.write_text(render_all(), encoding="utf-8")
    return path


# == 8 · el informe ================================================================================================
def report(*, run: bool = True) -> dict:
    """Todo lo de esta línea en una llamada. `run=False` deja fuera lo que ejecuta el motor."""
    found = {
        "schema": "curricular_chain_report_v1", "version": MODULE_VERSION,
        "links": list(chain.LINKS),
        "owned_by": dict(chain.OWNED_BY), "supplied_by": dict(chain.SUPPLIED_BY),
        "bindings_agree": bindings_agree(),
        "specialty_independence": specialty_independence(),
        "level_axes": level_axes(),
        "verification": verification_module.summary(),
        "gate": gate_matrix(),
        "refusal_to_a_resident": refusal_text("resident"),
        "refusal_to_faculty_with_an_incomplete_configuration": refusal_text("faculty", incomplete=True),
        "cost": deterministic_and_free(),
        "approval": NOT_APPROVED,
        "usable_with_residents": False, "clinically_validated": False, "educationally_validated": False,
        "what_this_is_not": ("Una validación educativa, una aprobación de marco, una evaluación sumativa o un caso "
                             "autorizado. Ninguna de esas cosas ocurrió en esta línea."),
    }
    if run:
        found["chain_run"] = chain_run()
        found["new_candidates"] = new_candidates()
        found["page"] = {key: value for key, value in page_text().items() if key != "text"}
    return found


def fingerprint(found: Mapping) -> str:
    body = json.dumps(found, sort_keys=True, ensure_ascii=True, default=str)
    return hashlib.sha256(body.encode("ascii")).hexdigest()
