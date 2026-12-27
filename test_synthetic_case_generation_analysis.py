"""FD-CURR4: la generación de casos candidatos SINTÉTICOS: narrativa, fisiología inicial, oportunidades, trayectorias.

EL ENCARGO (decisión docente del 2026-12-22): «**Autorizo la generación de nuevos casos candidatos sintéticos y el
desarrollo de su infraestructura, incluyendo narrativa, fisiología inicial, oportunidades clínicas y trayectorias
alternativas.** No autorices automáticamente casos para residentes, no utilices datos sensibles y no incurras en
gastos adicionales no aprobados.» Y la prohibición que ya regía y sigue rigiendo: «No diseñes casos cuya resolución
dependa de una única secuencia de respuestas predeterminadas.»

LO QUE CAMBIA RESPECTO DE LO QUE YA HABÍA. ``curricular_program.propose`` arma la especificación y se detiene;
``case_specification`` mide la distancia a un caso ejecutable; ``test_case_opportunity_blueprint_analysis`` mide si
el motor soporta lo que el caso necesitaría. Los tres se detenían **antes de escribir el caso**, porque escribirlo
«usa un modelo de lenguaje y no está autorizado». Esta línea escribe el caso y **no usa ningún modelo**: la
narrativa se compone, no se redacta.

SIN IA, Y ESO ES UNA PROPIEDAD MEDIDA, NO UNA PROMESA. Ninguna ruta de este módulo llama a un modelo, y una prueba
lo comprueba sobre el AST. La narrativa se compone de dos cosas y de nada más:

* **frases reusadas literalmente** de los casos de la MISMA familia que las personas docentes ya revisaron, cada
  una con el caso y el campo de donde salió -- así ninguna afirmación clínica nueva entra en el repositorio por
  aquí;
* **frases recompuestas** por plantillas declaradas en este módulo, que sólo tocan lo que no es una afirmación
  clínica: la edad, el sexo y el pronombre.

Lo que el generador compone de verdad es el PACIENTE -- una combinación nueva de material ya revisado -- y su
llegada. Cada elemento de la narrativa lleva su procedencia, y un elemento sin procedencia hace fallar la
construcción.

LA FISIOLOGÍA INICIAL, DENTRO DE LA ENVOLVENTE DE LA FAMILIA. Cada valor de llegada y cada laboratorio se
comprueban contra el rango que los casos de esa familia ya tienen (``arrival_envelope``, medido sobre el banco), y
cada uno dice si está **copiado** de un caso o **dentro del rango** y de cuál a cuál. Un valor fuera de la
envolvente **rechaza** la construcción (``PhysiologyOutsideTheEnvelope``): no se inventa un parámetro, se elige
dentro de lo que la familia ya muestra.

LAS OPORTUNIDADES, DERIVADAS DE UNA COMPETENCIA Y NO DECLARADAS. De la competencia salen los comportamientos que el
encuentro tendría que permitir mostrar y el campo del registro donde iría la evidencia de cada uno. La declaración
de oportunidad que el caso necesitaría se **propone**, con sus tres campos en el vocabulario del repositorio
(``observation_opportunities``) y tomados de las palabras de la propia competencia -- y queda
``PROPOSED_NOT_DECLARED``: declarar una oportunidad es una decisión docente caso por caso, y aquí no se toma
ninguna.

LAS TRAYECTORIAS ALTERNATIVAS, CORRIDAS DE VERDAD. Cada manejo se escribe como lo escribiría un residente y pasa
por el **lector real y congelado**, la tubería de órdenes de la página y el **motor heredado**, que es la única
autoridad en tiempo de ejecución. Lo que se mide es lo que el encuentro devolvió: las clases de orden que el lector
leyó y el curso observable minuto a minuto. De ahí sale la respuesta a la prohibición: **dos secuencias distintas
llevan al paciente al mismo sitio y una tercera, incompleta, se separa**, así que la resolución no depende de una
secuencia predeterminada.

LO QUE ESTE MÓDULO NUNCA HACE. No llama a ningún modelo. No registra el caso en ninguna parte: no entra en
``clinical_cases.FAMILIES``, ni en los candidatos de revisión, ni en el banco de evaluación, y ninguna pantalla
puede alcanzarlo. No declara ninguna oportunidad, no avanza ninguna etapa de ``case_pipeline``, no valida nada
clínicamente, no aprueba ningún marco, no puntúa y ``usable_with_residents`` es ``False`` en todo lo que devuelve.
No usa datos de ninguna persona real: el paciente es una combinación de material ya publicado de este repositorio.
"""
from __future__ import annotations

import ast
import functools
import hashlib
import json
import pathlib
import re
from copy import deepcopy
from typing import Any, Mapping, Sequence

import curricular_registry as cr
import curricular_sources as cs
import test_curriculum_trajectories as ct

# `TD-505`: todo esto vive ahora en `synthetic_case_generator.py`, un módulo de PRODUCCIÓN, y se importa
# de ahí. La dependencia quedó invertida --el módulo de análisis importa al de producción y no al revés--,
# que es la condición que `TD-446` dejó escrita para poder volver a cablear la página de candidatos.
# Nada cambia para quien ya llamaba estos nombres: siguen estando aquí, y son los MISMOS objetos.
from synthetic_case_generator import (   # noqa: F401,E402
    ARRIVAL_CATEGORIES, ARRIVAL_NUMBERS, BODY_NUMBERS, CANDIDATE_CONFIGURATION, COHERENCE_CHECKS, COHERENCE_MEANING,
    COMORBIDITIES, CONSCIOUSNESS, COPIED, FORBIDDEN_IMPORTS, INSIDE_THE_RANGE, IncoherentComposition, LAB_NUMBERS,
    LATERALITY, MODULE_VERSION, NOT_APPROVED, NotAuthorized, PERSON, PRESENTATION_TEMPLATE, PRONOUN, PRONOUNS,
    PROPOSED_NOT_DECLARED, PROVENANCES, PhysiologyOutsideTheEnvelope, RECOMPOSED, REUSED_VERBATIM, ROOT,
    RUN_NOT_REVIEWED, SEED, SYNTHETIC_CANDIDATE, SingleSequenceRefused, SyntheticCaseError, VOICE, _PRESENTATION,
    _PRONOUN_WORDS, _SIDES, _family_comorbidities, _family_variants, _lab_values, _placed, _recompose_presentation,
    _require_authorized, _sentences_of, _sides_in, _variant_by_id_refuses, arrival_envelope, authorization,
    build_case, case_digest, coherence, initial_physiology, narrative, nothing_was_registered, opportunities,
)


# == 5 · las trayectorias alternativas, corridas de verdad ==========================================================
#: Los manejos que se corren sobre el caso candidato, escritos como los escribiría un residente. La categoría es
#: **autorada y propuesta**, igual que las de los diez caminos de GI: no es de la persona docente, no es del
#: residente y no es un puntaje.
TRAJECTORIES: dict = {
    "pneumonia": {
        "A": {"short": "Antibiótico y oxígeno, después volumen", "category": "REASONABLE",
              "orders": ("Give piperacillin-tazobactam 4.5 g IV. Give oxygen by nasal cannula at 4 L/min. "
                         "Reassess in 15 minutes.",
                         "Give 1 liter of lactated Ringer's IV. Reassess in 15 minutes."),
              "expected": ("la saturación sube con el oxígeno en el primer turno y la perfusión mejora cuando "
                           "llega el volumen")},
        "B": {"short": "Oxígeno y volumen, después antibiótico", "category": "REASONABLE",
              "orders": ("Give oxygen by nasal cannula at 4 L/min. Give 1 liter of lactated Ringer's IV. "
                         "Reassess in 15 minutes.",
                         "Give piperacillin-tazobactam 4.5 g IV. Reassess in 15 minutes."),
              "expected": ("la saturación y la perfusión mejoran en el primer turno, en otro orden y con el mismo "
                           "destino")},
        "C": {"short": "Sólo oxígeno y esperar", "category": "INCOMPLETE",
              "orders": ("Give oxygen by nasal cannula at 4 L/min. Reassess in 15 minutes.",
                         "Reassess in 15 minutes."),
              "expected": "la saturación sube y la perfusión no: sin volumen el curso se separa de los otros dos"},
    },
}

#: Las variables observables cuyo curso se compara entre trayectorias.
COURSE_FIELDS = ("sbp", "dbp", "hr", "spo2", "respiratory_rate", "crt")


@functools.lru_cache(maxsize=4)
def _anchor_state(family: str, anchor_case: str, seed: int = SEED) -> str:
    """El estado de un encuentro REAL de esta familia, generado por la ruta real y en modo autorado.

    Se guarda serializado para que la caché no entregue el mismo objeto mutable a dos trayectorias: cada corrida
    parte de una copia propia.
    """
    import encounter_generator
    import pilot_acceptance as pa
    from test_curriculum_trajectories import load_engine
    found = encounter_generator.generate_encounter(
        pa.LAUNCH[str(family)], load_engine()["INITIAL_STATE"], seed=int(seed), family_id=str(family),
        variant_id=str(anchor_case), generation_mode="authored")
    return json.dumps(found["state"], sort_keys=True)


def _substitute(state: Mapping, case: Mapping, *, challenge_id: str, seed: int = SEED) -> dict:
    """El estado del encuentro con el caso candidato dentro, por el mismo camino que lo pone el generador real.

    Se recalcula exactamente lo que el generador deriva del caso -- el identificador del encuentro, la llegada, las
    variables ocultas de perfusión, la especificación congelada y su huella -- y nada más. Que la sustitución sea
    fiel no se promete: ``substitution_is_faithful`` la aplica con el caso del PROPIO encuentro y comprueba que
    reproduce su estado byte por byte.
    """
    from cognitive_catalog import BIAS_CHALLENGES, BIAS_CONTEXTS
    state = deepcopy(dict(state))
    case = deepcopy(dict(case))
    context = deepcopy(BIAS_CONTEXTS.get(BIAS_CHALLENGES[str(challenge_id)]["bias_id"], {}))
    presentation = case["presentation"]
    if context.get("prime_text"):
        presentation = context["prime_text"] + "\n\n" + presentation
    state["case_id"] = "CE-" + hashlib.sha256(f"{int(seed)}:{case['id']}".encode()).hexdigest()[:10]
    state["observable"] = deepcopy(case["observable"])
    state["ecg_profile"] = case["ecg_profile"]
    observable, hidden = state["observable"], state["hidden"]
    hidden.update(effective_map=(observable["sbp"] + 2 * observable["dbp"]) / 3,
                  tissue_perfusion=.8 if observable.get("crt", 2) <= 2 else .3,
                  oxygen_delivery=.8 if observable.get("spo2", 95) >= 94 else .4,
                  pulmonary_congestion=.65 if state["engine_family"] == "pulmonary_edema" else 0,
                  cardiac_output_index=.7 if observable.get("crt", 2) <= 2 else .35,
                  effective_volume=.7, fluid_tolerance=.5, contractile_reserve=1.0)
    spec = state["encounter_spec"]
    spec.update(variant_id=case["id"], patient_facts=deepcopy(case["patient"]), clinical_case=case,
                visual_profile=deepcopy(case["visual_profile"]), ecg_profile=case["ecg_profile"],
                initial_observable=deepcopy(observable), presentation=presentation)
    spec.pop("content_sha256", None)
    spec["content_sha256"] = hashlib.sha256(
        json.dumps(spec, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest()
    state["encounter_spec"] = deepcopy(spec)
    state["encounter_facts"] = deepcopy(case["patient"])
    return state


def substitution_is_faithful(family: str, anchor_case: str) -> dict:
    """El control de identidad: sustituir el caso del propio encuentro reproduce su estado byte por byte.

    Es lo que hace que ``_substitute`` no sea un segundo generador. Si el generador real cambiara lo que deriva de
    un caso, esto deja de cuadrar y una prueba lo dice, en vez de que un encuentro sintético corra con un estado
    silenciosamente distinto del de un encuentro real.
    """
    import pilot_acceptance as pa
    state = json.loads(_anchor_state(str(family), str(anchor_case)))
    again = _substitute(state, state["encounter_spec"]["clinical_case"], challenge_id=pa.LAUNCH[str(family)])
    return {"schema": "synthetic_substitution_identity_v1", "family": str(family), "anchor_case": str(anchor_case),
            "identical": again == state,
            "fields_that_differ": sorted(key for key in set(again) | set(state)
                                         if again.get(key) != state.get(key)),
            "what_it_proves": ("Que la sustitución deriva del caso exactamente lo que deriva el generador real: "
                               "aplicada con el caso del propio encuentro, no cambia un byte.")}


class SyntheticEncounter:
    """Un encuentro de desarrollo sobre un caso candidato, por la ruta de órdenes real de la página.

    Es ``pilot_acceptance.Encounter`` -- el lector congelado, la tubería de órdenes, el libro y el motor heredado --
    con una sola diferencia: su estado se construye desde un caso que no está en el banco. No abre sesión de
    sombra, no toca ninguna autoridad y no escribe nada.
    """

    def __init__(self, case: Mapping, *, seed: int = SEED):
        import pilot_acceptance as pa
        case = deepcopy(dict(case))
        family = str(dict(case.get("engine") or {}).get("family"))
        base = json.loads(_anchor_state(family, str(dict(case.get("synthetic") or {}).get("anchor_case"))))
        self._delegate = pa.Encounter.__new__(pa.Encounter)
        self._delegate.variant = case["id"]
        self._delegate.state = _substitute(base, case, challenge_id=pa.LAUNCH[family], seed=seed)
        self._delegate.arrival = deepcopy(self._delegate.state["observable"])
        self._delegate.ledger, self._delegate.entries, self._delegate._turns = [], [], 0

    @property
    def state(self) -> dict:
        return self._delegate.state

    @property
    def minute(self) -> int:
        return self._delegate.minute

    @property
    def entries(self) -> list:
        return self._delegate.entries

    def order(self, text: str) -> dict:
        return self._delegate.order(text)

    def course(self) -> dict:
        observable = dict(self.state.get("observable") or {})
        return {"minute": self.minute, **{name: observable.get(name) for name in COURSE_FIELDS}}


def run_trajectory(case: Mapping, trajectory_id: str) -> dict:
    """Un manejo corrido sobre el caso candidato, con lo que el encuentro devolvió y nada más.

    Las clases de orden son las que el **lector real** leyó de ese texto, no etiquetas puestas a mano; el curso es
    el observable del encuentro al final de cada turno.
    """
    case = dict(case)
    family = str(dict(case.get("engine") or {}).get("family"))
    declared = dict((TRAJECTORIES.get(family) or {}).get(str(trajectory_id)) or {})
    if not declared:
        raise SyntheticCaseError(f"{trajectory_id!r} no es un manejo declarado para {family}")
    encounter = SyntheticEncounter(case)
    course, turns, classes = [encounter.course()], [], []
    for text in declared["orders"]:
        entry = encounter.order(text)
        read = [order["class"] for order in entry["orders"]]
        classes += read
        turns.append({"text": text, "executed": bool(entry["executed"]),
                      "clarification": entry["clarification"],
                      "order_classes_the_reader_read": read,
                      "fates": sorted({order["fate"] for order in entry["orders"]})})
        course.append(encounter.course())
    return {
        "schema": "synthetic_case_trajectory_v1", "trajectory": str(trajectory_id),
        "short": declared["short"], "category_proposed": declared["category"],
        "expected_before_it_ran": declared["expected"],
        "case_id": case["id"], "family": family,
        "turns": turns, "course": course,
        "order_classes": sorted(set(classes) - {"reassessment"}),
        # el CONJUNTO de clases puede coincidir entre dos manejos que se diferencian en el orden: la secuencia por
        # turnos es lo que lo muestra, y por eso va junto al conjunto y no en su lugar
        "order_classes_by_turn": [[name for name in turn["order_classes_the_reader_read"]
                                   if name != "reassessment"] for turn in turns],
        "every_turn_executed": all(item["executed"] for item in turns),
        "final": course[-1],
        "state": RUN_NOT_REVIEWED,
        "authority": ("El motor heredado, que es la única autoridad en tiempo de ejecución "
                      "(COMMON_CORE_RUNTIME_AUTHORITY = False). Ninguna autoridad de desarrollo se abrió aquí."),
    }


def not_a_single_sequence(case: Mapping) -> dict:
    """La prohibición del encargo, medida sobre lo que el motor hizo con este caso candidato.

    Tres preguntas distintas, y las tres hacen falta:

    * **¿hay más de una secuencia?** Dos manejos cuyas clases de orden difieren;
    * **¿llegan al mismo sitio?** Sus cursos finales se parecen en las variables comparadas -- si sólo una secuencia
      resolviera el caso, el otro manejo no llegaría;
    * **¿el motor distingue?** Un tercer manejo, incompleto, se separa de los dos -- si todo diera igual, la
      igualdad de los dos primeros no probaría nada.
    """
    case = dict(case)
    family = str(dict(case.get("engine") or {}).get("family"))
    supported = sorted(dict(case.get("engine") or {}).get("definitive_actions") or ())
    if len(supported) < 2:
        raise SingleSequenceRefused(
            f"{family}: el caso declara {len(supported)} intervención(es) definitiva(s), así que se resolvería por "
            f"una sola secuencia")
    runs = {name: run_trajectory(case, name) for name in sorted(TRAJECTORIES[family])}
    reasonable = [name for name, item in runs.items() if item["category_proposed"] == "REASONABLE"]
    if len(reasonable) < 2:
        raise SingleSequenceRefused(f"{family}: menos de dos manejos razonables declarados")
    first, second = runs[reasonable[0]], runs[reasonable[1]]
    others = [name for name in runs if name not in reasonable]
    distance = {name: round(abs(first["final"][name] - second["final"][name]), 3) for name in COURSE_FIELDS}
    spread = {name: {key: runs[key]["final"][name] for key in runs} for name in COURSE_FIELDS}
    separated = {name: {field: round(abs(first["final"][field] - runs[name]["final"][field]), 3)
                        for field in COURSE_FIELDS} for name in others}
    return {
        "schema": "synthetic_case_plurality_v1", "case_id": case["id"], "family": family,
        "definitive_interventions_the_case_declares": supported,
        "trajectories_run": sorted(runs),
        "order_class_sets": {name: item["order_classes"] for name, item in runs.items()},
        "order_class_sequences": {name: item["order_classes_by_turn"] for name, item in runs.items()},
        "the_two_reasonable_managements_differ": (
            first["order_classes_by_turn"] != second["order_classes_by_turn"]),
        "and_they_give_the_same_orders_in_a_different_order": (
            first["order_classes"] == second["order_classes"]
            and first["order_classes_by_turn"] != second["order_classes_by_turn"]),
        "they_reach_a_comparable_state": {"distance": distance,
                                          "compared": [reasonable[0], reasonable[1]]},
        "the_incomplete_management_separates": separated,
        "final_spread": spread,
        "every_turn_executed": all(item["every_turn_executed"] for item in runs.values()),
        "state": RUN_NOT_REVIEWED,
        "what_this_is_not": ("Una revisión. Las trayectorias se corrieron y ninguna persona docente las ha mirado, "
                             "así que esto no es el estado «corridas y revisadas» que la capa de los planos exige, "
                             "y la categoría propuesta de cada manejo no es un juicio ni un puntaje."),
    }


# == 6 · sin modelo, sin red, sin gasto =============================================================================
def deterministic_and_free() -> dict:
    """Que no hay modelo, red ni gasto en ninguna ruta de este módulo, medido sobre su propio AST."""
    tree = ast.parse((ROOT / pathlib.Path(__file__).name).read_text(encoding="utf-8"))
    imported = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported |= {alias.name.split(".")[0] for alias in node.names}
        elif isinstance(node, ast.ImportFrom) and node.module:
            imported.add(node.module.split(".")[0])
    offenders = sorted(imported & {name.split(".")[0] for name in FORBIDDEN_IMPORTS})
    return {"schema": "synthetic_case_cost_v1", "module": pathlib.Path(__file__).name,
            "imports": sorted(imported), "forbidden_imports_found": offenders,
            "model_calls": 0, "network_calls": 0, "paid_calls": 0,
            "free_of_models_and_network": not offenders,
            "statement": ("La narrativa se compone de material ya publicado de este repositorio y de plantillas "
                          "declaradas aquí. No hay llamada a ningún modelo, ninguna llamada de red y ningún gasto.")}




def generated_candidate(*, program: Mapping | None = None, run: bool = True) -> dict:
    """El caso candidato de extremo a extremo: autorización, narrativa, fisiología, oportunidades y trayectorias.

    ``run=False`` deja fuera las corridas del motor, que son lo caro: todo lo demás es inmediato y determinista.
    """
    program = dict(program or cr.emergency_medicine())
    case = build_case(CANDIDATE_CONFIGURATION, program=program)
    found = {
        "schema": "synthetic_case_candidate_v1", "version": MODULE_VERSION,
        "authorization": authorization(program),
        "configuration": deepcopy(CANDIDATE_CONFIGURATION),
        "narrative": narrative(CANDIDATE_CONFIGURATION),
        "initial_physiology": initial_physiology(CANDIDATE_CONFIGURATION),
        "opportunities": opportunities(CANDIDATE_CONFIGURATION, program=program),
        "case": case,
        "digest": case_digest(case),
        "registration": nothing_was_registered(case),
        "cost": deterministic_and_free(),
        "state": SYNTHETIC_CANDIDATE,
        "usable_with_residents": False, "clinically_validated": False, "approval": NOT_APPROVED,
        "what_this_is_not": ("Un caso de uso. Es un candidato sintético: no está en el banco, nadie validó su "
                             "medicina, ninguna oportunidad suya está declarada y no llega a ningún residente."),
    }
    if run:
        found["substitution_identity"] = substitution_is_faithful(
            CANDIDATE_CONFIGURATION["family"], CANDIDATE_CONFIGURATION["anchor_case"])
        found["plurality"] = not_a_single_sequence(case)
    return found


def report(*, run: bool = True) -> dict:
    """Todo lo de esta línea en una llamada, sobre el programa de referencia."""
    return {**generated_candidate(run=run),
            "schema": "synthetic_case_generation_report_v1",
            "arrival_envelope": arrival_envelope(CANDIDATE_CONFIGURATION["family"]),
            "trajectories_declared": {key: {name: item["short"] for name, item in value.items()}
                                      for key, value in TRAJECTORIES.items()},
            "stages_advanced": [], "cases_registered": [], "opportunities_declared": [],
            "deterministic": {"model_calls": 0, "random": False, "clock": False, "network_calls": 0}}
