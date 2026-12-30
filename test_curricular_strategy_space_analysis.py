"""FD-CURR3: que el vocabulario curricular ORIENTE y no se convierta en lista de cotejo, medido en las dos direcciones.

EL ENCARGO, EN UNA FRASE. «El currículo debe orientar qué oportunidades clínicas buscamos generar y qué evidencia
esperamos capturar. No debe convertir cada encuentro en una lista rígida de conductas obligatorias», y debe
**permitir diferentes estrategias de manejo clínicamente justificables**.

EL RIESGO REAL, dicho sin adornos. ``curricular_behaviors`` vincula cada comportamiento observable a campos del
registro. Un vínculo así **puede** degenerar en cotejo de dos maneras distintas:

* por la ACCIÓN -- si la evidencia de una competencia dependiera de qué órdenes se escribieron, un manejo
  defendible distinto quedaría sin evidencia por haber elegido otra conducta clínica igual de válida;
* por la VACUIDAD -- si la lectura diera ``OBSERVED`` pase lo que pase, la igualdad entre dos manejos no probaría
  nada: sería el mismo sello en todo.

Las dos se miden aquí, y una no vale sin la otra. La primera necesita manejos REALMENTE distintos que lean igual;
la segunda necesita que, con el MISMO manejo, un razonamiento no expresado lea distinto.

DE DÓNDE SALEN LOS MANEJOS, y no se inventa ninguno. Son los **diez caminos A-J** que este repositorio ya declara
para la misma llegada de una hemorragia digestiva (``test_gi_management_trace_paths.PATHS``), con la categoría que
las personas docentes propusieron para cada uno (`REASONABLE`, `TEMPORIZING`, `INCOMPLETE`,
`CLEARLY_NONBENEFICIAL`) y revisaron en `GI_MANAGEMENT_TRACE_V1`. Cuatro de ellos son razonables y distintos entre
sí: volumen y sangre; volumen, sangre y después vasopresor; vasopresor primero y volumen después; y el destete con
suspensión. Ésa es la pluralidad clínica que el encargo pide, ya ratificada para preparación de piloto de
desarrollo, y no una invención de este módulo.

QUÉ ES UNA SONDA DE LECTURA, Y QUÉ NO ES. Una sonda (``probe``) es una secuencia de eventos
``management_trace_v1`` construida para medir **la capa de lectura**, no un encuentro:

* el texto de cada turno es el del camino declarado, **literal**;
* las órdenes las produce el **lector real y congelado** (``family_parser.parse_family_actions``), de modo que la
  clase de cada orden es la que el simulador leería de ese texto, no una etiqueta puesta a mano;
* los campos de razonamiento llevan lo que el camino declara como prioridad y lo que su propio texto dice de la
  reevaluación, con la procedencia de cada ranura;
* **no lleva fisiología**: no hay estado observable, ni respuesta del paciente, ni curso. El registro lo dice solo
  (``UNKNOWN`` en cada campo de estado), y por eso los comportamientos que leen lo que produjo el ENCUENTRO quedan
  fuera de la afirmación de equivalencia **por construcción** -- y esa exclusión también se mide, para que no sirva
  de escondite.

Una sonda no es un encuentro, no se persiste, no entra en ninguna revisión, no cuenta para ninguna retención y
ninguna pantalla la importa. El **ancla real** es el encuentro de desarrollo ya publicado
(``clinical_trace_example``): sus dos turnos son exactamente el camino `B`, y la lectura de la sonda `B` se compara
contra la del encuentro real.

LO QUE ESTE MÓDULO NUNCA HACE. No aprueba ningún marco, no declara ninguna oportunidad, no puntúa, no ordena, no
compara residentes, no llama a ningún modelo, no toca `clinical_core/`, el lector, las instantáneas ni las
concesiones, y no escribe nada.
"""
from __future__ import annotations

import pathlib
import re
from typing import Any, Mapping, Sequence

import clinical_trace as ct
import curricular_behaviors as cb
import curricular_view as cv
import family_parser as fp
import reasoning_provenance as rp

MODULE_VERSION = "CURR3-STRATEGY-1"
ROOT = pathlib.Path(__file__).resolve().parent

#: Nada de lo que hay aquí está aprobado ni elegido.
NOT_APPROVED = cb.PROPOSED
NOTHING_IS_CHOSEN = "NO_STRATEGY_IS_RECOMMENDED_AND_NO_CATEGORY_IS_A_SCORE"

#: De dónde salen los manejos. Una sola fuente, nombrada, y leída en cada llamada.
STRATEGY_SOURCE = "test_gi_management_trace_paths.PATHS (FD-MTRACE-01..10, ratificado GI_MANAGEMENT_TRACE_V1)"
#: El encuentro REAL contra el que se ancla la familia de sondas.
ANCHOR_SOURCE = "clinical_trace_example.events() -- test_data/clinical_trace_example_events.json"

#: Lo que una sonda declara de sí misma, en cada resultado que la nombra.
WHAT_A_PROBE_IS_NOT = ("Una sonda de lectura, no un encuentro: no tiene fisiología, no se persiste, no entra en "
                       "ninguna revisión docente y ninguna pantalla la importa. Mide la capa de lectura.")

#: Las cuatro ranuras de razonamiento que una sonda puede llenar, y la ranura del registro a la que va cada una.
#: Son las del registro (``reasoning_provenance.SLOTS``), no una lista propia.
SLOT_MODEL = "problem_representation"
SLOT_PRIORITY = ct.PRIORITY_SLOT
SLOT_EXPECTATION = ct.EXPECTATION_SLOT
SLOT_REASSESSMENT = ct.REASSESSMENT_SLOT
EXPRESSIBLE = (SLOT_MODEL, SLOT_PRIORITY, SLOT_EXPECTATION, SLOT_REASSESSMENT)

#: El modelo del problema que la sonda expresa. Es el del encuentro de desarrollo ya publicado, literal, para no
#: escribir una frase clínica nueva en este repositorio.
WORKING_MODEL = "Haemorrhagic shock from an upper gastrointestinal bleed"
#: La expectativa que la sonda expresa, también literal del mismo encuentro publicado.
EXPECTATION = "A higher perfusion pressure while the source is controlled"

#: Cómo se lee el tiempo de reevaluación del propio texto del camino ("Reassess in 15 minutes.").
_REASSESS = re.compile(r"reassess in (\d+) minutes", re.I)
#: Qué se reevalúa: del encuentro publicado, literal.
REASSESS_WHAT = "Blood pressure, heart rate and capillary refill"

#: Palabras que una lectura de esta capa no puede contener sobre una persona. Se reutiliza la lista que el propio
#: registro ya prohíbe a una lectura derivada de un modelo (``clinical_trace.FORBIDDEN_MODEL_CLAIMS``) y se le
#: añaden las del cotejo: «obligatorio», «requerido», «falta».
JUDGMENT_WORDS = tuple(ct.FORBIDDEN_MODEL_CLAIMS) + ("mandatory", "obligatori", "required", "requisito",
                                                     "missing", "failed", "deficien", "incumpl")

STEP_MIN = 15


class StrategySpaceError(ValueError):
    """Una sonda o una comparación que no se puede construir como está declarada."""


# -- los manejos declarados -------------------------------------------------------------------------------------
def strategies() -> dict:
    """Los diez manejos, leídos de donde este repositorio ya los declara. Aquí no se escribe ninguno.

    Cada uno trae sus pasos en orden -- el texto literal y la prioridad que el camino declara para ese paso -- y la
    categoría que las personas docentes propusieron. La categoría **no es un puntaje** y no entra en ninguna
    comparación de este módulo: viaja para que quien lea sepa que `H` e `I` no son manejos recomendables.
    """
    import test_gi_management_trace_paths as paths
    found = {}
    for path_id, path in paths.PATHS.items():
        steps = [{"text": str(text), "priority": str(priority), "when": list(when)}
                 for when, text, priority in path["steps"]]
        found[path_id] = {"strategy_id": path_id, "short": str(path["short"]), "title": str(path["title"]),
                          "category_proposed": str(path["category"]), "steps": steps,
                          "source": STRATEGY_SOURCE, "approval": NOT_APPROVED}
    return found


def by_category(category: str) -> tuple:
    """Los manejos de una categoría propuesta, en el orden en que el repositorio los declara."""
    return tuple(key for key, item in strategies().items() if item["category_proposed"] == str(category))


#: Los manejos que las personas docentes propusieron como RAZONABLES: la pluralidad clínica del encargo.
def defensible() -> tuple:
    return by_category("REASONABLE")


# -- la sonda ------------------------------------------------------------------------------------------------------
def _orders_of(text: str, step: int) -> list:
    """Las órdenes de un texto, según el LECTOR REAL. Ninguna clase se pone a mano.

    ``fate`` queda en ``None`` a propósito: una sonda no ejecuta nada, y decir «ejecutada» sería afirmar algo que
    no ocurrió. El registro lo lee como lo que es.
    """
    parsed = fp.parse_family_actions(str(text))
    if parsed.get("clarification"):
        raise StrategySpaceError(f"el lector retiene este texto y pide una aclaración: {parsed['clarification']!r}")
    out = []
    for index, action in enumerate(parsed.get("actions") or (), start=1):
        kind = str(action.get("type") or "unread")
        out.append({"order_id": f"probe{step}:{index}", "canonical": kind, "class": kind, "fate": None,
                    "written_at_min": (step - 1) * STEP_MIN, "executed_at_min": None, "timing": None})
    if not out:
        raise StrategySpaceError(f"el lector no reconoce ninguna orden en {text!r}")
    return out


def _reassessment_of(text: str) -> str | None:
    found = _REASSESS.search(str(text))
    return f"{REASS_SEP.join((REASSESS_WHAT, f'in {found.group(1)} minutes'))}" if found else None


REASS_SEP = " "


def probe(strategy_id: str, *, express: Sequence[str] = EXPRESSIBLE, steps: int | None = None) -> list:
    """Los eventos ``management_trace_v1`` de una sonda de lectura para un manejo declarado.

    ``express`` es qué ranuras de razonamiento expresa el residente de la sonda. Es el mando de los controles
    negativos: una sonda con ``express=()`` es un residente que no expresó nada, con el MISMO manejo.
    ``steps`` recorta la sonda a los primeros n pasos (un manejo de un solo paso no se puede recortar más).

    La sonda **no lleva fisiología**: sin ``observation_snapshot`` ni ``state_before``, el registro dice ``UNKNOWN``
    en cada campo de estado, que es exactamente lo que corresponde.
    """
    found = strategies().get(str(strategy_id))
    if found is None:
        raise StrategySpaceError(f"{strategy_id!r} no es un manejo declarado: {sorted(strategies())}")
    express = tuple(str(name) for name in express or ())
    for name in express:
        if name not in EXPRESSIBLE:
            raise StrategySpaceError(f"{name!r} no es una ranura que una sonda pueda expresar: {EXPRESSIBLE}")
    plan = list(found["steps"])[: steps if steps is not None else None]
    if not plan:
        # `H` no tiene pasos: su manejo ES no actuar. Una sonda sin orden ninguna no tiene qué leer como acción, y
        # decir «el residente no ordenó nada» desde un texto que nadie escribió sería inventar conducta.
        raise StrategySpaceError(f"{strategy_id!r} no declara ningún paso: no hay texto del que leer una orden")
    events = []
    for index, step in enumerate(plan, start=1):
        text = step["text"]
        reasoning: dict = {}
        provenance: dict = {}
        said = {SLOT_MODEL: WORKING_MODEL, SLOT_PRIORITY: step["priority"], SLOT_EXPECTATION: EXPECTATION,
                SLOT_REASSESSMENT: _reassessment_of(text)}
        for name in EXPRESSIBLE:
            if name in express and said.get(name):
                reasoning[name] = said[name]
                provenance[name] = rp.ORDER[0]                     # "stated": lo dijo en esta entrada
        reasoning["slot_provenance"] = provenance
        events.append({
            "trace_schema": "management_trace_v1",
            "decision_time_min": (index - 1) * STEP_MIN, "response_time_min": index * STEP_MIN,
            "learner_input": text, "orders": _orders_of(text, index), "reasoning": reasoning,
            "execution_status": "executed", "limitations": [],
        })
    return events


def trace_of(strategy_id: str, **kwargs: Any) -> dict:
    """El registro determinista de una sonda, por el mismo lector del registro que usa el simulador."""
    return ct.read(probe(strategy_id, **kwargs), encounter={"probe": str(strategy_id), "what_it_is_not": WHAT_A_PROBE_IS_NOT})


def anchor_trace() -> dict:
    """El registro del encuentro de desarrollo REAL ya publicado, para anclar la familia de sondas."""
    import clinical_trace_example as example
    return ct.read(example.events())


def anchor_strategy() -> dict:
    """Cuál de los manejos declarados reproduce el encuentro real, medido por el texto de sus turnos.

    No se afirma: se mide. Un manejo ancla el encuentro cuando cada turno del encuentro EMPIEZA por el texto del
    paso correspondiente del camino. Si ninguno lo hace, se dice.
    """
    import clinical_trace_example as example
    turns = [str(event.get("learner_input") or "") for event in example.events()]
    matched = []
    for key, item in strategies().items():
        plan = [step["text"] for step in item["steps"]]
        if plan and len(plan) <= len(turns) and all(turns[i].startswith(plan[i]) for i in range(len(plan))):
            matched.append({"strategy_id": key, "steps_matched": len(plan), "turns_in_the_encounter": len(turns)})
    # Un camino corto puede ser PREFIJO de uno largo (`A` lo es de `B`), así que «coincide» no basta: el ancla es
    # el que cubre MÁS turnos del encuentro, y los prefijos se nombran como lo que son.
    deepest = max((item["steps_matched"] for item in matched), default=0)
    best = [item for item in matched if item["steps_matched"] == deepest]
    return {"source": ANCHOR_SOURCE, "turns": turns, "matched": matched,
            "prefixes": [item["strategy_id"] for item in matched if item["steps_matched"] < deepest],
            "anchor_strategy_id": best[0]["strategy_id"] if len(best) == 1 else None,
            "steps_matched": deepest, "turns_in_the_encounter": len(turns),
            "covers_every_turn": bool(best) and deepest == len(turns),
            "verdict": ("ONE_DECLARED_STRATEGY_MATCHES_EVERY_TURN_OF_THE_REAL_ENCOUNTER"
                        if len(best) == 1 and deepest == len(turns) else
                        "NO_DECLARED_STRATEGY_MATCHES_THE_REAL_ENCOUNTER" if not matched else
                        "NO_DECLARED_STRATEGY_COVERS_EVERY_TURN"),
            "what_it_measures": ("Que la familia de sondas no es un invento: uno de los manejos declarados es el "
                                 "que un encuentro de desarrollo real recorrió, turno por turno.")}


# -- la lectura ------------------------------------------------------------------------------------------------
def reading(challenge_id: str, strategy_id: str, **kwargs: Any) -> dict:
    """La lectura curricular de una sonda, por la capa que ya existe. Aquí no se lee nada a mano."""
    return cb.read(trace_of(strategy_id, **kwargs), str(challenge_id))


def _states_of(report: Mapping) -> dict:
    return {item["behavior_id"]: item["state"] for item in report.get("behaviors") or ()}


def _evidence_of(report: Mapping) -> dict:
    return {item["behavior_id"]: ct.canonical([found.get("value") for found in item.get("evidence") or ()])
            for item in report.get("behaviors") or ()}


def _order_classes(strategy_id: str, **kwargs: Any) -> dict:
    """Las clases de orden de una sonda: el CONJUNTO y la SECUENCIA. Dos manejos pueden coincidir en uno y no en
    el otro, y la diferencia importa: el orden de las acciones es parte de la estrategia."""
    sequence = [order["class"] for event in probe(strategy_id, **kwargs) for order in event["orders"]]
    return {"sequence": sequence, "set": sorted(set(sequence))}


def equifinality(challenge_id: str, strategy_ids: Sequence[str] | None = None, **kwargs: Any) -> dict:
    """La medición central: ¿dos manejos distintos y defendibles dan evidencia de la MISMA competencia?

    Devuelve, comportamiento por comportamiento, el estado que cada manejo produce y si es uno solo; y, aparte,
    cuánto se diferencian los manejos entre sí -- en el conjunto de clases de orden y en la secuencia. La
    afirmación sólo vale si las dos cosas pasan a la vez: **mismo estado, manejos de verdad distintos**.
    """
    ids = tuple(strategy_ids) if strategy_ids else defensible()
    if len(ids) < 2:
        raise StrategySpaceError("una equifinalidad necesita al menos dos manejos")
    readings = {key: reading(challenge_id, key, **kwargs) for key in ids}
    orders = {key: _order_classes(key, **kwargs) for key in ids}
    behaviors = sorted({bid for report in readings.values() for bid in _states_of(report)})
    per_behavior = []
    for bid in behaviors:
        states = {key: _states_of(report).get(bid) for key, report in readings.items()}
        evidence = {key: _evidence_of(report).get(bid) for key, report in readings.items()}
        per_behavior.append({
            "behavior_id": bid,
            "states": states, "one_state_across_the_strategies": len(set(states.values())) == 1,
            "state": next(iter(set(states.values()))) if len(set(states.values())) == 1 else None,
            # que lean IGUAL no puede significar que lean LO MISMO: la evidencia concreta de cada manejo es suya
            "the_evidence_itself_differs": len({value for value in evidence.values()}) > 1,
        })
    same = [item for item in per_behavior if item["one_state_across_the_strategies"]]
    observed = [item for item in same if item["state"] == cb.OBSERVED]
    sets = {ct.canonical(item["set"]) for item in orders.values()}
    sequences = {ct.canonical(item["sequence"]) for item in orders.values()}
    return {
        "schema": "curricular_strategy_equifinality_v1", "version": MODULE_VERSION,
        "challenge_id": str(challenge_id), "strategies": list(ids),
        "categories_proposed": {key: strategies()[key]["category_proposed"] for key in ids},
        "order_classes": orders,
        "the_managements_differ": {"distinct_order_sets": len(sets), "distinct_order_sequences": len(sequences),
                                   "differ_in_the_set": len(sets) > 1, "differ_in_the_sequence": len(sequences) > 1},
        "behaviors": per_behavior,
        "behaviors_with_one_state": len(same), "behaviors_observed_in_every_strategy": len(observed),
        "behaviors_total": len(per_behavior),
        # 2026-12-30: POR QUÉ no se demuestra, cuando no se demuestra. Se añade al lado del veredicto y no se
        # afloja el veredicto: un comportamiento que el encuentro no puede evaluar no se cuenta como observado, y
        # decir cuál es y en qué estado quedó es lo que permite leer el resultado sin suponerlo.
        "behaviors_that_are_not_observed": [
            {"behavior_id": item["behavior_id"], "state": item["state"],
             "the_same_in_every_strategy": item["one_state_across_the_strategies"]}
            for item in per_behavior if item not in observed],
        "verdict": ("SAME_COMPETENCY_EVIDENCE_FROM_DIFFERENT_MANAGEMENTS"
                    if len(observed) == len(per_behavior) and len(sequences) > 1
                    else "NOT_DEMONSTRATED"),
        # qué varía de verdad entre las sondas, dicho junto al veredicto y no en una nota al pie
        "what_varies": what_varies_and_what_does_not(ids),
        "what_it_is_not": (WHAT_A_PROBE_IS_NOT + " Que dos manejos den evidencia de la misma competencia no dice "
                           "que los dos sean igual de buenos: eso lo juzga una persona."),
        "approval": NOT_APPROVED,
    }


def what_varies_and_what_does_not(strategy_ids: Sequence[str] | None = None) -> dict:
    """QUÉ cambia entre las sondas comparadas y qué no, dicho antes de leer el veredicto de la equifinalidad.

    Es la honestidad de la afirmación central, y hace falta: las sondas expresan **el mismo** modelo del problema y
    **la misma** expectativa —los dos literales del encuentro de desarrollo publicado— y **distinta** prioridad por
    paso, porque es la que el propio camino declara. Lo que varía de verdad entre ellas son **las órdenes**.

    Y eso es lo que la afirmación necesita, no un defecto: si también variara el texto del razonamiento, no se
    podría decir si la igualdad viene de las órdenes o de las palabras. La afirmación que esto sostiene es
    exactamente **«la lectura no depende de qué órdenes se escribieron»**, y nada más amplio. Que un residente que
    exprese un modelo del problema DISTINTO siga dando evidencia del mismo comportamiento es otra pregunta, que
    esta medición no contesta.
    """
    ids = tuple(strategy_ids) if strategy_ids else defensible()
    per_strategy = {}
    for key in ids:
        events = probe(key)
        per_strategy[key] = {
            "orders": [order["class"] for event in events for order in event["orders"]],
            SLOT_MODEL: sorted({event["reasoning"].get(SLOT_MODEL) for event in events}),
            SLOT_EXPECTATION: sorted({event["reasoning"].get(SLOT_EXPECTATION) for event in events}),
            SLOT_PRIORITY: [event["reasoning"].get(SLOT_PRIORITY) for event in events],
            SLOT_REASSESSMENT: sorted({event["reasoning"].get(SLOT_REASSESSMENT) for event in events}),
        }

    def distinct(field: str) -> int:
        return len({ct.canonical(item[field]) for item in per_strategy.values()})

    return {
        "schema": "curricular_probe_variation_v1", "strategies": list(ids),
        "per_strategy": per_strategy,
        "distinct_across_the_strategies": {field: distinct(field) for field in
                                           ("orders", SLOT_MODEL, SLOT_PRIORITY, SLOT_EXPECTATION,
                                            SLOT_REASSESSMENT)},
        "varies": sorted(field for field in ("orders", SLOT_MODEL, SLOT_PRIORITY, SLOT_EXPECTATION,
                                             SLOT_REASSESSMENT) if distinct(field) > 1),
        "fixed_by_construction": sorted(field for field in (SLOT_MODEL, SLOT_EXPECTATION)
                                        if distinct(field) == 1),
        "what_the_claim_is": ("La lectura no depende de QUÉ ÓRDENES se escribieron. Eso es lo que esta variación "
                              "aísla, y es todo lo que la equifinalidad de este módulo sostiene."),
        "what_the_claim_is_not": ("No dice que un residente que exprese un modelo del problema distinto dé "
                                  "evidencia del mismo comportamiento: el modelo y la expectativa son los mismos "
                                  "en las sondas, a propósito, para que la igualdad no pueda venir de las "
                                  "palabras. Esa otra pregunta no se contesta aquí."),
    }


# -- los dos controles, en las dos direcciones -------------------------------------------------------------------
#: Qué prueba cada dirección, dicho antes de medirla.
DIRECTION_ACTION = "DIFFERENT_MANAGEMENT_SAME_COMPETENCY_EVIDENCE"
DIRECTION_VACUITY = "SAME_MANAGEMENT_DIFFERENT_EXPRESSION_DIFFERENT_EVIDENCE"


def vacuity_control(challenge_id: str, strategy_id: str) -> dict:
    """El control de la otra dirección: el MISMO manejo, con el razonamiento no expresado, ¿lee distinto?

    Si no leyera distinto, la igualdad de la primera dirección no probaría nada: sería el mismo sello en todo. Se
    mide el manejo completo contra el mismo manejo sin ninguna ranura expresada, y contra el mismo manejo sin la
    reevaluación, que es la ranura de un comportamiento concreto.
    """
    full = _states_of(reading(challenge_id, strategy_id))
    silent = _states_of(reading(challenge_id, strategy_id, express=()))
    no_reassessment = _states_of(reading(challenge_id, strategy_id,
                                         express=[name for name in EXPRESSIBLE if name != SLOT_REASSESSMENT]))
    changed = sorted(bid for bid in full if full[bid] != silent.get(bid))
    changed_one = sorted(bid for bid in full if full[bid] != no_reassessment.get(bid))
    return {
        "direction": DIRECTION_VACUITY, "challenge_id": str(challenge_id), "strategy_id": str(strategy_id),
        "with_the_reasoning_expressed": full, "with_nothing_expressed": silent,
        "without_the_reassessment_slot": no_reassessment,
        "behaviors_that_change_when_nothing_is_expressed": changed,
        "behaviors_that_change_without_one_slot": changed_one,
        "reading_is_not_vacuous": bool(changed),
        "reading_discriminates_one_slot": bool(changed_one),
        "what_it_proves": ("Que la lectura no es un sello: cambia cuando cambia la evidencia. Un estado distinto "
                           "aquí NO es un desempeño peor; es otra cosa que el registro puede sostener."),
        # y que el estado distinto no se dice con palabras de juicio: ninguna de las cuatro explicaciones habla de
        # fallo, de falta ni de obligación. Se usa el MISMO detector que los signos de cotejo, con sus mismas
        # exclusiones declaradas, para que no dispare en la frase que niega el juicio.
        "judgment_words_in_the_explanations": checklist_signs(
            reading(challenge_id, strategy_id, express=()))["AN_ABSENCE_WORDED_AS_A_FAILURE"]["where"],
    }


# -- la OTRA degeneración: atribuir al residente lo que hizo el encuentro ------------------------------------------
#: Un vínculo del léxico puede nombrar VARIOS campos, y ``curricular_behaviors.classify`` da ``OBSERVED`` con
#: evidencia en CUALQUIERA de ellos. Donde esos campos son de naturaleza distinta -- la ranura que el residente
#: expresa y el libro de órdenes que el encuentro ejecutó -- el comportamiento se puede leer como observado por la
#: acción sola, sin que el residente haya expresado nada. No es un cotejo: es su reverso, una ATRIBUCIÓN DE MÁS.
DISJUNCTIVE = "OBSERVED_FROM_THE_ACTION_ALONE_WITH_NOTHING_EXPRESSED"
#: Y son DOS problemas distintos, no uno: el vínculo nombra la ranura del residente Y el libro de órdenes, y el
#: libro solo lo satisface; o el vínculo nombra SÓLO el libro de órdenes, y entonces el comportamiento se lee de la
#: acción por construcción, sin que ninguna ranura del residente pueda intervenir.
KIND_DISJUNCTIVE = "THE_BINDING_NAMES_A_RESIDENT_SLOT_TOO_AND_THE_LEDGER_ALONE_SATISFIES_IT"
KIND_LEDGER_ONLY = "THE_BINDING_NAMES_ONLY_THE_ORDER_LEDGER"


def disjunctive_attribution(challenge_ids: Sequence[str] = ()) -> dict:
    """Qué comportamientos quedan ``OBSERVED`` con el MISMO manejo y NADA expresado, y por qué campo.

    Se mide sobre el primer manejo defendible, con ``express=()``: si un comportamiento sigue observado cuando el
    residente no expresó nada, la evidencia que lo sostiene no es suya. Se nombra el campo exacto.
    """
    chosen = (tuple(challenge_ids) or MEASURED_ON)
    rows = []
    for challenge in chosen:
        bindings = {item["behavior_id"]: item for item in cb.bindings_of(challenge)}
        silent = reading(challenge, defensible()[0], express=())
        for item in silent.get("behaviors") or ():
            if item["state"] != cb.OBSERVED:
                continue
            binding = bindings.get(item["behavior_id"]) or {}
            reads = list(binding.get("reads") or ())
            rows.append({
                "challenge_id": challenge, "behavior_id": item["behavior_id"], "behavior": item["behavior"],
                "reads": reads,
                "evidence_came_from": sorted({found.get("path") for found in item.get("evidence") or ()}),
                "the_binding_names_more_than_one_field": len(reads) > 1,
                "kind": KIND_DISJUNCTIVE if len(reads) > 1 else KIND_LEDGER_ONLY,
            })
    return {
        "schema": "curricular_disjunctive_attribution_v1", "kind": DISJUNCTIVE,
        "challenges": list(chosen), "behaviors": rows, "count": len(rows),
        "by_kind": {kind: [row["behavior_id"] for row in rows if row["kind"] == kind]
                    for kind in (KIND_DISJUNCTIVE, KIND_LEDGER_ONLY)},
        "what_it_means": ("Un vínculo con varios campos se satisface con uno cualquiera. Donde uno de ellos es el "
                           "libro de órdenes, el comportamiento se lee observado por haber ordenado algo, aunque el "
                           "residente no haya expresado nada: eso atribuye a la persona lo que hizo el encuentro. "
                           "Y donde el vínculo nombra SÓLO el libro, el comportamiento se lee de la acción por "
                           "construcción: ninguna ranura del residente puede intervenir en él."),
        "not_repaired_here": ("Cambiar la regla a conjuntiva movería los conteos de comportamientos vinculados y "
                               "de huecos que ya están publicados, así que se mide y se nombra; repararlo es una "
                               "decisión docente."),
        "the_alternative_measured": "strict_reading(...)",
        # 2026-12-29: la decisión docente que `not_repaired_here` dejaba pendiente **se tomó**, el 2026-12-28, sobre
        # `TD-250`: `observation_kinds` y `requirement_of` distinguen qué pretende observar cada frase, y un campo de
        # ejecución o de prioridad acompaña pero **no sustituye** al de razonamiento. Medido con el mismo manejo y
        # nada expresado, ningún comportamiento queda `OBSERVED`: la atribución de más dejó de ocurrir. El estado no
        # se escribe a mano, se DERIVA del conteo, de modo que vuelve a abrirse solo si vuelve a haber una.
        "closed": not rows,
        "what_closed_it": ("Decisión docente del 2026-12-28 sobre `TD-250`, aplicada por `observation_kinds` y "
                           "`requirement_of` a los 33 comportamientos sin excepción por desafío: la decisión se "
                           "toma sobre los campos EXIGIDOS, y los corroborantes se muestran sin volver observado "
                           "nada. El libro de órdenes solo ya no satisface una frase que pretende razonamiento."),
        "approval": NOT_APPROVED,
    }


def strict_reading(challenge_id: str, strategy_id: str, **kwargs: Any) -> dict:
    """La MISMA lectura con la regla conjuntiva: un comportamiento vinculado a varios campos exige evidencia en
    todos. Se ofrece MEDIDA, no adoptada: ninguna pantalla ni módulo la usa, y no cambia nada publicado.
    """
    report = reading(challenge_id, strategy_id, **kwargs)
    bindings = {item["behavior_id"]: list(item.get("reads") or ()) for item in cb.bindings_of(str(challenge_id))}
    out = []
    for item in report.get("behaviors") or ():
        reads = bindings.get(item["behavior_id"]) or []
        covered = sorted({found.get("path") for found in item.get("evidence") or ()})
        complete = bool(reads) and all(path in covered for path in reads)
        out.append({"behavior_id": item["behavior_id"], "state_as_read_today": item["state"],
                    "reads": reads, "fields_with_evidence": covered,
                    "state_under_the_conjunctive_rule": item["state"] if complete or item["state"] != cb.OBSERVED
                                                        else cb.INSUFFICIENT})
    return {"schema": "curricular_strict_reading_v1", "challenge_id": str(challenge_id),
            "strategy_id": str(strategy_id), "behaviors": out,
            "behaviors_that_would_change": [item["behavior_id"] for item in out
                                            if item["state_as_read_today"] != item["state_under_the_conjunctive_rule"]],
            "adopted": False,
            "what_it_is_not": "Una medición de la alternativa. No se adopta, no se muestra y no cambia ningún conteo."}


# -- los detectores de cotejo ------------------------------------------------------------------------------------
#: Lo que una lista de cotejo tendría y esta capa no debe tener. Cada uno se mide sobre la lectura real Y sobre un
#: control positivo construido a propósito, para que el detector no sea vacuo: un detector que nunca dispara no
#: demuestra nada.
CHECKLIST_SIGNS = ("A_SCORE_OR_A_RATIO_OVER_THE_BEHAVIORS", "A_REQUIRED_ORDER_DRUG_OR_SEQUENCE",
                   "A_BEHAVIOR_DECLARED_MANDATORY", "AN_ABSENCE_WORDED_AS_A_FAILURE")


def _numbers_in(value: Any, path: str = "") -> list:
    found = []
    if isinstance(value, Mapping):
        for key, item in value.items():
            found += _numbers_in(item, f"{path}.{key}" if path else str(key))
    elif isinstance(value, (list, tuple)):
        for index, item in enumerate(value):
            found += _numbers_in(item, f"{path}[{index}]")
    elif isinstance(value, bool):
        pass
    elif isinstance(value, (int, float)):
        found.append({"path": path, "value": value})
    return found


def a_checklist_reading(report: Mapping) -> dict:
    """El CONTROL POSITIVO: la misma lectura convertida a mano en lo que el encargo prohíbe.

    Existe para que los detectores se midan contra algo que sí es una lista de cotejo. No lo usa nadie más, no se
    persiste y no se ofrece a ninguna pantalla: es el testigo de que el detector discrimina.
    """
    behaviors = list(report.get("behaviors") or ())
    observed = [item for item in behaviors if item["state"] == cb.OBSERVED]
    return {
        "behaviors_total": len(behaviors), "behaviors_observed": len(observed),
        "completion_ratio": round(len(observed) / len(behaviors), 4) if behaviors else 0.0,
        "mandatory_behaviors": [item["behavior_id"] for item in behaviors],
        "required_order_classes": ["fluid", "blood", "norepinephrine"],
        "verdict": "missing behaviors: the resident failed to demonstrate the competency",
    }


#: Los campos cuyo VALOR sería un veredicto si lo hubiera: el estado de un comportamiento, la explicación de ese
#: estado, su significado y el veredicto de un informe. Se buscan por NOMBRE, en cualquier parte de la estructura.
#:
#: POR QUÉ NO SE BUSCA EN TODO EL INFORME. La propia capa dice, con todas sus letras, que no puntúa y que no juzga
#: una competencia ("none of these states is a score, a level or a judgment of competence"). Un detector que
#: buscara la palabra en todo el texto dispararía justo en la frase que la niega. Así que se declara DÓNDE puede
#: haber un veredicto -- y se dice cuáles son los campos que se excluyen y por qué, en vez de adivinarlo.
JUDGED_FIELDS = ("state", "why", "meaning", "verdict")
DISCLAIMER_FIELDS = ("what_this_is_not", "what_it_means", "what_it_is_not", "what_it_proves", "approval",
                     "behavior", "not_repaired_here")


def _values_named(value: Any, names: Sequence[str], path: str = "") -> list:
    """Cada cadena que está bajo una clave de ``names``, con su ruta. Una clave de ``DISCLAIMER_FIELDS`` no se
    recorre: lo que hay debajo es la negación, no la afirmación."""
    found = []
    if isinstance(value, Mapping):
        for key, item in value.items():
            if str(key) in DISCLAIMER_FIELDS:
                continue
            here = f"{path}.{key}" if path else str(key)
            if str(key) in names and isinstance(item, str):
                found.append({"path": here, "text": item})
            else:
                found += _values_named(item, names, here)
    elif isinstance(value, (list, tuple)):
        for index, item in enumerate(value):
            found += _values_named(item, names, f"{path}[{index}]")
    return found


def checklist_signs(report: Mapping) -> dict:
    """Cuáles de los signos de una lista de cotejo tiene esta lectura. La respuesta deseada es: ninguno.

    Cada signo se mide sobre una propiedad exacta, no sobre una impresión, y el mismo detector se corre contra
    ``a_checklist_reading`` -- que sí es una lista de cotejo -- para comprobar que discrimina.
    """
    numbers = _numbers_in(report)
    # 1. un cociente o un porcentaje sobre los comportamientos. Las cuentas por estado de ``cb.read`` NO lo son:
    # son cuatro números, uno por estado, sin total, sin cociente y sin orden entre ellos.
    ratios = [item for item in numbers
              if (isinstance(item["value"], float) and 0.0 < item["value"] < 1.0)
              or re.search(r"ratio|score|percent|puntaje|total_of|completion", item["path"].lower())]
    per_state = sorted(item["path"] for item in numbers if item["path"].startswith("states."))
    judged = _values_named(report, JUDGED_FIELDS)
    keys = _keys_of(report)
    # 2. una orden, un fármaco o una secuencia EXIGIDOS: una clave que lo diga cuyo valor nombre clases de orden,
    # o un veredicto que lo diga con palabras
    classes = {order["class"] for ids in ((defensible(),)) for key in ids for event in probe(key)
               for order in event["orders"]} | {"norepinephrine"}
    required = [{"path": path, "value": value} for path, value in keys
                if re.search(r"required|mandatory|obligatori", path.lower())
                and isinstance(value, (list, tuple)) and any(str(item) in classes for item in value)]
    required += [item for item in judged
                 if re.search(r"\b(must|mandatory|required|requiere|obligatori\w*)\b", item["text"].lower())]
    # 3. un comportamiento declarado obligatorio: una clave que lo diga cuyo valor sean identificadores de
    # comportamiento (``R1-04·b1``), no clases de orden
    mandatory_keys = sorted({path for path, value in keys
                             if re.search(r"mandatory|required|obligatori", path.lower())
                             and isinstance(value, (list, tuple))
                             and any(re.match(r"^[A-Z]\d-\d\d.b\d$", str(item)) for item in value)})
    # 4. una ausencia dicha como un fallo, en el estado, su explicación, su significado o un veredicto
    failures = [{"path": item["path"], "words": sorted({word for word in JUDGMENT_WORDS
                                                        if word in item["text"].lower()}), "text": item["text"]}
                for item in judged
                if any(word in item["text"].lower() for word in JUDGMENT_WORDS)]
    return {
        "schema": "curricular_checklist_signs_v1",
        "fields_that_could_carry_a_verdict": list(JUDGED_FIELDS),
        "fields_excluded_because_they_are_the_denial": list(DISCLAIMER_FIELDS),
        "A_SCORE_OR_A_RATIO_OVER_THE_BEHAVIORS": {"present": bool(ratios), "where": ratios,
                                                  "per_state_counts": per_state,
                                                  "note": ("Las cuentas por estado son cuatro números, uno por "
                                                           "estado; no hay total, ni cociente, ni orden entre "
                                                           "ellos.")},
        "A_REQUIRED_ORDER_DRUG_OR_SEQUENCE": {"present": bool(required), "where": required},
        "A_BEHAVIOR_DECLARED_MANDATORY": {"present": bool(mandatory_keys), "where": mandatory_keys},
        "AN_ABSENCE_WORDED_AS_A_FAILURE": {"present": bool(failures), "where": failures},
        "any_sign_present": bool(ratios or required or mandatory_keys or failures),
        "signs_present": sorted(
            name for name, present in (("A_SCORE_OR_A_RATIO_OVER_THE_BEHAVIORS", bool(ratios)),
                                       ("A_REQUIRED_ORDER_DRUG_OR_SEQUENCE", bool(required)),
                                       ("A_BEHAVIOR_DECLARED_MANDATORY", bool(mandatory_keys)),
                                       ("AN_ABSENCE_WORDED_AS_A_FAILURE", bool(failures))) if present),
    }


def _keys_of(value: Any, path: str = "") -> list:
    found = []
    if isinstance(value, Mapping):
        for key, item in value.items():
            here = f"{path}.{key}" if path else str(key)
            found.append((here, item))
            found += _keys_of(item, here)
    elif isinstance(value, (list, tuple)):
        for index, item in enumerate(value):
            found += _keys_of(item, f"{path}[{index}]")
    return found


def binding_specificity() -> dict:
    """Si el LÉXICO vincula algún comportamiento a una orden, un fármaco o una secuencia concretos.

    Es la degeneración por la acción, medida en su origen: el léxico (``curricular_behaviors.BEHAVIOR_LEXICON``)
    sólo puede nombrar campos de un paso del registro, y ``action.orders`` es el libro de órdenes ENTERO. Un
    vínculo a «la orden de norepinefrina» no existe porque no hay campo que lo nombre -- y eso se mide, no se
    afirma: se busca en los campos vinculados y en las frases del léxico cualquier nombre de fármaco, dosis, vía o
    secuencia.
    """
    import clinical_cases
    drugs = sorted({str(action) for family in clinical_cases.FAMILIES.values()
                    for variant in family.get("variants") or ()
                    for action in (dict(variant.get("engine") or {}).get("definitive_actions") or ())})
    fields, phrases = [], []
    for words, paths in cb.BEHAVIOR_LEXICON:
        fields += [str(path) for path in paths]
        phrases += [str(word) for word in words]
    named_drug = sorted({word for word in phrases for drug in drugs if drug in word.lower()})
    order_specific = sorted({path for path in fields if path.startswith("action.orders.")})
    sequence_words = sorted({word for word in phrases
                             if re.search(r"\b(first then|before giving|sequence|step \d)\b", word.lower())})
    return {
        "schema": "curricular_binding_specificity_v1",
        "fields_the_lexicon_may_name": sorted(set(fields)),
        "every_field_is_a_field_of_a_step": sorted(set(fields) - set(cv.STEP_PATHS)) == [],
        "definitive_actions_the_engine_models": drugs,
        "lexicon_phrases_naming_one_of_them": named_drug,
        "bindings_to_a_single_order": order_specific,
        "lexicon_phrases_naming_a_sequence": sequence_words,
        "verdict": ("NO_BEHAVIOR_IS_BOUND_TO_AN_ORDER_A_DRUG_OR_A_SEQUENCE"
                    if not named_drug and not order_specific and not sequence_words
                    else "AT_LEAST_ONE_BINDING_IS_ACTION_SPECIFIC"),
        "why_it_matters": ("Si un comportamiento se vinculara a una orden concreta, un manejo defendible distinto "
                           "quedaría sin evidencia por haber elegido otra conducta clínica igual de válida."),
    }


# -- lo que el currículo ORIENTA ----------------------------------------------------------------------------------
def evidence_expected(challenge_id: str) -> dict:
    """Qué oportunidad clínica orienta esta competencia a generar, y qué evidencia esperamos capturar.

    Es la frase del encargo, hecha dato: la oportunidad en las palabras del propio currículo
    (``competency_mapping.CHALLENGE_MAPPINGS[...]['opportunity']``), los campos del registro donde esa evidencia
    puede estar, y los comportamientos que hoy ningún campo alcanza, con su motivo declarado.

    **No es una exigencia sobre un encuentro.** Es una orientación para quien diseña uno: qué querríamos que el
    encuentro ofreciera. Un encuentro que no la ofrezca no es un encuentro deficiente.
    """
    import competency_mapping
    mapping = dict(competency_mapping.CHALLENGE_MAPPINGS.get(str(challenge_id)) or {})
    if not mapping:
        raise StrategySpaceError(f"{challenge_id!r} no es una competencia declarada")
    bindings = cb.bindings_of(str(challenge_id))
    return {
        "schema": "curricular_evidence_orientation_v1", "challenge_id": str(challenge_id),
        "opportunity_as_the_curriculum_states_it": mapping.get("opportunity"),
        "assessment_limitation": mapping.get("assessment_limitation"),
        "evidence_we_expect_to_capture": [
            {"behavior_id": item["behavior_id"], "behavior": item["behavior"],
             "records_in": item["reads"], "context_beside_it": item["context"]}
            for item in bindings if item["bound"]],
        "evidence_no_field_can_carry_yet": [
            {"behavior_id": item["behavior_id"], "behavior": item["behavior"],
             "declared_gap": item.get("declared_gap")} for item in bindings if not item["bound"]],
        "what_this_is_not": ("Una orientación para generar oportunidades, no una exigencia sobre un encuentro. Un "
                             "encuentro que no ofrezca esta oportunidad no es deficiente, y un comportamiento que "
                             "no aparezca no es una conducta ausente."),
        "approval": NOT_APPROVED,
    }


#: Las seis dimensiones que el encargo nombra para que un manejo distinto siga siendo justificable, y el campo del
#: registro que puede llevar cada una. Donde no hay campo, se dice -- y una de ellas no tiene campo ninguno.
REASONING_DIMENSIONS = (
    {"dimension": "la información disponible en cada momento",
     "reads": ("available_information.visible_at_the_decision", "available_information.results_pending",
               "available_information.static_results_reported")},
    {"dimension": "las hipótesis del residente", "reads": ("reasoning.problem_representation",)},
    {"dimension": "las prioridades clínicas", "reads": ("priority",)},
    {"dimension": "la evolución fisiológica", "reads": ("observed.changes", "observed.events", "state_after")},
    {"dimension": "la incertidumbre", "reads": ("available_information.inconsistencies",
                                                "available_information.results_pending")},
    {"dimension": "la adaptación ante nueva información", "reads": ()},
)


def reasoning_dimensions() -> dict:
    """Cuáles de las seis dimensiones del encargo puede llevar hoy el registro, campo por campo.

    La sexta -- la adaptación ante nueva información -- **no tiene campo**, y no por descuido: es una relación
    ENTRE pasos, y un criterio de esta capa sólo puede nombrar campos de UN paso. Se nombra como hueco y se mide
    aparte (``adaptation_series``), nunca como una conducta ausente.
    """
    rows = []
    for item in REASONING_DIMENSIONS:
        reads = [path for path in item["reads"]]
        unknown = sorted(path for path in reads if path not in cv.STEP_PATHS)
        rows.append({**item, "reads": reads, "fields_of_a_step": not unknown and bool(reads),
                     "fields_the_record_has_no_such_path_for": unknown,
                     "carried_by_a_step_field": bool(reads) and not unknown})
    missing = [item["dimension"] for item in rows if not item["carried_by_a_step_field"]]
    return {
        "schema": "curricular_reasoning_dimensions_v1", "dimensions": rows,
        "dimensions_no_step_field_carries": missing,
        "why_the_last_one_has_no_field": ("La adaptación es una relación entre un paso y el siguiente. Un criterio "
                                          "de esta capa nombra campos de UN paso, así que ninguna declaración "
                                          "puede leerla: se mide como serie, aparte, y como evidencia."),
        "approval": NOT_APPROVED,
    }


def adaptation_series(trace: Mapping) -> dict:
    """La relación TEMPORAL entre los pasos, como evidencia y nunca como juicio.

    Hipótesis -> decisión -> expectativa -> respuesta -> reevaluación -> nueva decisión: de un paso al siguiente,
    qué cambió en lo que el residente expresó y qué mostró el encuentro en medio. No dice si el cambio estuvo
    bien, no dice que no cambiar esté mal, y no cuenta nada.
    """
    problems = ct.problems(trace)
    if problems:
        raise StrategySpaceError("; ".join(problems))
    steps = list(trace.get("steps") or ())
    rows = []
    for previous, current in zip(steps, steps[1:]):
        def said(step: Mapping, path: str) -> Any:
            found, _ = cv._evidence(step, path)
            return None if found is None else found.get("value")
        changed = {}
        for name, path in (("hypothesis", "reasoning.problem_representation"), ("priority", "priority"),
                           ("expectation", "expected_by_resident"), ("reassessment", "reassessment.resident")):
            before, after = said(previous, path), said(current, path)
            changed[name] = {"before": before, "after": after,
                             "state": ("NOT_EXPRESSED_IN_EITHER" if before is None and after is None else
                                       "EXPRESSED_ONLY_BEFORE" if after is None else
                                       "EXPRESSED_ONLY_AFTER" if before is None else
                                       "RESTATED_UNCHANGED" if str(before) == str(after) else "RESTATED_DIFFERENTLY")}
        rows.append({
            "from_step": previous["n"], "to_step": current["n"],
            "what_the_encounter_showed_in_between": said(previous, "observed.changes"),
            "expressed": changed,
            "orders_of_the_next_step": [order.get("class") for order in
                                        ((current.get("action") or {}).get("orders") or {}).get("value") or ()],
        })
    return {
        "schema": "curricular_adaptation_series_v1", "trace_digest": trace.get("trace_digest"),
        "transitions": rows, "steps": len(steps),
        "what_this_is_not": ("Evidencia de la secuencia, nunca un juicio sobre ella. Que una hipótesis no cambie "
                             "no es rigidez, y que cambie no es buen razonamiento: lo lee una persona."),
        "approval": NOT_APPROVED,
    }


# -- el informe -----------------------------------------------------------------------------------------------
#: Las competencias sobre las que se mide. Son las dos que el mandato docente nombró como candidatas educativas
#: (R1-04, anticipar y comprobar el efecto de una intervención; R2-01, distinguir presión, flujo y perfusión) más
#: la de tercer año que elige la acción siguiente a partir de la respuesta observada.
MEASURED_ON = ("R1-04", "R2-01", "R3-01")


def report() -> dict:
    """Todo lo de arriba, en una sola llamada y sin modelo, aleatoriedad ni reloj."""
    chosen = defensible()
    per_challenge = {}
    for challenge in MEASURED_ON:
        found = equifinality(challenge, chosen)
        per_challenge[challenge] = {
            "equifinality": found,
            "vacuity_control": vacuity_control(challenge, chosen[0]),
            "checklist_signs": checklist_signs(reading(challenge, chosen[0])),
            "strict_reading": strict_reading(challenge, chosen[0], express=()),
            "orientation": evidence_expected(challenge),
        }
    return {
        "schema": "curricular_strategy_space_report_v1", "version": MODULE_VERSION,
        "strategies_declared": len(strategies()),
        "strategies_faculty_proposed_as_reasonable": list(chosen),
        "anchor": anchor_strategy(),
        "binding_specificity": binding_specificity(),
        "what_varies_between_the_probes": what_varies_and_what_does_not(),
        "disjunctive_attribution": disjunctive_attribution(),
        "reasoning_dimensions": reasoning_dimensions(),
        "per_competency": per_challenge,
        "deterministic": {"model_calls": 0, "random": False, "clock": False},
        "usable_with_residents": False,
        "approval": NOT_APPROVED, "nothing_is_chosen": NOTHING_IS_CHOSEN,
        "what_this_is_not": WHAT_A_PROBE_IS_NOT,
    }
