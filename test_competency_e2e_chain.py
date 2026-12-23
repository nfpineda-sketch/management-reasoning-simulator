"""FD-E2E-01: la CADENA COMPLETA, de la competencia a la retroalimentación formativa, sobre un encuentro REAL.

QUÉ FALTABA. Los seis candidatos de `test_competency_case_candidates.py` (FD-CURR-07) miden la LECTURA: la
competencia, los comportamientos, la declaración, el congelado, el registro y los cuatro estados. Sus encuentros
son **ficticios**: las constantes vitales de cada turno están escritas a mano, de modo que dos eslabones de la
cadena del encargo del 2026-12-21 no estaban demostrados en ninguna parte —la **decisión del residente** contra el
lector y el motor reales, y la **respuesta fisiológica** que esa decisión produce— y el séptimo, la
**retroalimentación formativa**, no existía como pieza.

QUÉ HACE ESTE MÓDULO. Cierra la cadena eslabón por eslabón sobre un encuentro que el motor real juega:

    1 competencia                curricular_registry.emergency_medicine()      el currículo ya verificado
    2 comportamiento observable  curricular_behaviors.bindings_of              ligado a campos del registro
    3 oportunidad clínica        evaluation_basis.freeze + observation_opportunities.resolve
    4 decisión del residente     family_parser -> order_pipeline -> el libro de órdenes real
    5 respuesta fisiológica      family_engine, a través de pilot_acceptance.Encounter
    6 Management Trace           clinical_trace.read, sin modelo, sin reloj, sin azar
    7 retroalimentación          curricular_behaviors.read + `formative_feedback` de aquí

NINGÚN ESLABÓN SE REIMPLEMENTA. Cada uno pasa por el módulo que lo posee. Lo único nuevo es (a) el arnés que une
la decisión del residente con el turno real del motor, sin escribir ni un valor fisiológico, y (b) la
retroalimentación formativa, que es evidencia y lectura y **nunca** un juicio ni un puntaje.

EL ARNÉS NO ESCRIBE FISIOLOGÍA. No hay en este archivo una sola constante vital. Cada valor del evento sale del
estado del encuentro (`trace_phase0._VISIBLE`) o de la instantánea que el propio encuentro guarda. La prueba de
que es así no es esta frase: es `physiology_contrast`, donde el MISMO caso, con el MISMO reloj y distinta
decisión, da lecturas distintas que el arnés no habría podido inventar.

QUÉ SIGUE SIENDO FICTICIO, y se dice en vez de dejarse descubrir: **el residente**. Sus órdenes y sus palabras
están escritas aquí; lo que no está escrito es lo que el simulador hace con ellas. Un residente humano es la
decisión docente del piloto, que sigue pospuesta.

NADA DE ESTO APRUEBA NADA. Ninguna lectura llega a una pantalla, no se aprueba ningún marco, no se declara ninguna
oportunidad (la única firma que aparece dice en sus propias palabras que no es una revisión), no se genera ningún
caso, no se llama a ningún modelo, no se amplía ninguna autoridad y no se toca `clinical_core/` ni el lector.

POR QUÉ EL ARCHIVO SE LLAMA `test_*`. Por lo mismo que `test_competency_case_candidates.py`: las dos guardas que
cuentan los módulos raíz de la aplicación —el conteo sellado de `test_phase3_tone_review_records.py::test_c2` y el
aislamiento de `test_shadow_core_isolation.py`— excluyen ese prefijo, y un módulo que sólo tiene arnés de
desarrollo y no lo importa ningún módulo del runtime pertenece a ese lado de la línea. No importa nada de
`clinical_core`.
"""
from __future__ import annotations

import json
from copy import deepcopy
from dataclasses import dataclass, field as _field
from typing import Any, Mapping, Sequence

import test_competency_case_candidates as candidates

SCHEMA = "competency_e2e_chain_v1"

#: Lo que es esta cadena, hasta que una decisión docente diga otra cosa. Viaja con todo lo que se construye aquí.
PROPOSED = "PROPOSED_CHAIN_DEMONSTRATION_NOT_REVIEWED_BY_FACULTY"
NOT_APPROVED = candidates.NOT_APPROVED

#: La firma que `test_competency_case_candidates` declara y que dice en sus propias palabras que no es una
#: revisión. Se reutiliza tal cual: este módulo tampoco firma ninguna oportunidad.
FLOW_FIXTURE_SIGNATURE = candidates.FLOW_FIXTURE_SIGNATURE

#: La semilla del generador de encuentros, fija: dos corridas dan el mismo encuentro.
SEED = 1234

WHAT_THIS_IS_NOT = ("La cadena de la competencia a la retroalimentación, medida sobre un encuentro que el motor "
                    "real jugó. No declara ninguna oportunidad, no aprueba ningún marco, no valida medicina, no "
                    "asigna nada a nadie y no llega a ninguna pantalla.")


class ChainError(ValueError):
    """Una cadena que no se puede medir como este módulo exige."""


# -- 4 + 5 · la decisión del residente, y lo que el motor hace con ella ---------------------------------------------
@dataclass(frozen=True)
class ResidentTurn:
    """Una decisión del residente: lo que escribe en la página y lo que dice al decidirlo.

    ``text`` va **sin tocar** al lector congelado y al motor. ``slots`` son las seis casillas de razonamiento que
    la página registra, y ``how`` es de dónde salió cada una, en las palabras que el propio encuentro usa
    (``reasoning_provenance.ORDER``). Nada de esto es fisiología: el arnés no escribe ni un valor observable.
    """

    text: str
    slots: Mapping[str, str] = _field(default_factory=dict)
    how: Mapping[str, str] = _field(default_factory=dict)
    #: Para el control negativo del eslabón 4: un turno en el que el residente no dice nada.
    silent: bool = False


def observable_of(state: Mapping | None) -> dict:
    """Lo que el encuentro muestra, leído del estado del encuentro y de ninguna otra parte.

    La lista de campos no es de este módulo: es la que el propio encuentro persiste en cada evento del Management
    Trace (``trace_phase0._VISIBLE``). Una segunda copia derivaría.
    """
    import trace_phase0
    found = dict((state or {}).get("observable") or {})
    return {key: deepcopy(found[key]) for key in trace_phase0._VISIBLE if key in found}


def time_words(text: str) -> list:
    """Lo que la capa de semántica del tiempo anota sobre ese texto, con las funciones del repositorio.

    Es una función pura del texto (el lector congelado lo parsea y `time_semantics` lo anota), así que volver a
    aplicarla al texto que el residente escribió da lo mismo que aplicarla dentro del turno. Una prueba lo mide.
    """
    import time_semantics
    from family_parser import parse_family_actions
    parsed = parse_family_actions(str(text))
    time_semantics.apply(str(text), parsed)
    return [dict(item) for item in parsed.get("time_semantics") or ()]


def _reasoning(turn: ResidentTurn) -> dict | None:
    """El bloque de razonamiento como la página lo registra, o nada cuando el residente no dijo nada."""
    import reasoning_provenance as rp
    said = {name: str(text) for name, text in dict(turn.slots or {}).items() if str(text).strip()}
    unknown = sorted(set(said) - set(rp.SLOTS))
    if unknown:
        raise ChainError(f"{', '.join(unknown)} no es una casilla de razonamiento de este encuentro")
    origin = {name: dict(turn.how or {}).get(name, rp.STATED) for name in said}
    bad = sorted({value for value in origin.values() if value not in rp.ORDER})
    if bad:
        raise ChainError(f"{', '.join(bad)} no es una palabra que este encuentro tenga para el origen de una casilla")
    if turn.silent:
        # El residente escribió la orden y no dijo nada. El registro lo lee como NOT_EXPRESSED, que no es una
        # omisión: es que el registro no lleva palabras suyas ahí.
        return {"slot_provenance": {}}
    return {**said, "slot_provenance": origin}


def _event(index: int, turn: ResidentTurn, entry: Mapping, before: Mapping) -> dict:
    """Un turno real, en la forma de evento que la aplicación guarda (``management_trace_v1`` + Fase 0).

    Todo lo fisiológico viene del turno del motor: ``observation_snapshot`` es la instantánea que el encuentro
    guardó, y ``state_after`` es esa misma instantánea. ``state_before`` es el observable del estado ANTES de la
    orden, leído por la lista del propio encuentro. El arnés no escribe ninguno de esos valores.
    """
    import clinical_trace as ct
    event = {
        "trace_schema": "management_trace_v1",
        "trace_extensions": ["phase0_v1"],
        "decision_time_min": int(entry["decision_time_min"]),
        "response_time_min": int(entry["response_time_min"]),
        "elapsed_minutes": int(entry["response_time_min"]) - int(entry["decision_time_min"]),
        "execution_status": "executed" if entry.get("executed") else "not_executed",
        "learner_input": str(entry["text"]),
        "text_source": ct.PAGE_TEXT,
        "submission": {"entry_point": "free_text", "id": f"t{index}",
                       "written_at_min": int(entry["decision_time_min"])},
        "state_before": {"observable": dict(before)},
        "state_after": {"observable": dict((entry.get("observation_snapshot") or {}).get("visible") or {})},
        "observation_snapshot": deepcopy(entry.get("observation_snapshot") or {}),
        "orders": deepcopy(entry.get("orders") or []),
        "events": deepcopy(entry.get("events") or []),
        "limitations": deepcopy(entry.get("limitations") or []),
        "results_pending": [],
        "time_semantics": time_words(entry["text"]),
        "versions": deepcopy(entry.get("versions")) if entry.get("versions") else None,
    }
    reasoning = _reasoning(turn)
    if reasoning is not None:
        event["reasoning"] = reasoning
    # Sin `default=str`: un valor que el registro no puede llevar es un fallo y no una cadena silenciosa, porque
    # convertirlo cambiaría calladamente un valor que el motor calculó.
    def refuse(value: Any) -> Any:
        raise ChainError(f"el turno trae un valor que un evento del registro no puede llevar: {value!r}")

    return json.loads(json.dumps({key: value for key, value in event.items() if value is not None},
                                 sort_keys=True, allow_nan=False, default=refuse))


def play(case_id: str, turns: Sequence[ResidentTurn], *, seed: int = SEED) -> dict:
    """Juega un encuentro REAL del banco con estas decisiones. Devuelve sus eventos y lo que el motor hizo.

    El texto de cada turno pasa por el lector congelado, el libro de órdenes y el motor de familias, que sigue
    siendo la única autoridad en tiempo de ejecución (``COMMON_CORE_RUNTIME_AUTHORITY`` es ``False``).
    """
    import pilot_acceptance
    import trace_phase0
    encounter = pilot_acceptance.Encounter(case_id, seed=seed)
    arrival = observable_of(encounter.state)
    events, engine = [], []
    for index, turn in enumerate(turns):
        before = observable_of(encounter.state)
        entry = encounter.order(turn.text)
        entry = {**dict(entry), "versions": trace_phase0.versions(encounter.state)}
        events.append(_event(index, turn, entry, before))
        engine.append({
            "n": index + 1,
            "decision_minute": int(entry["decision_time_min"]),
            "response_minute": int(entry["response_time_min"]),
            "executed": bool(entry.get("executed")),
            "clarification": entry.get("clarification"),
            "orders": [{"order": order.get("canonical") or order.get("span"), "class": order.get("class"),
                        "fate": order.get("fate")} for order in entry.get("orders") or ()],
            # la lectura que el ENCUENTRO produjo: no la escribe este módulo
            "visible_before": dict(before),
            "visible_after": dict((entry.get("observation_snapshot") or {}).get("visible") or {}),
            "limitations": [item.get("kind") for item in entry.get("limitations") or ()
                            if isinstance(item, Mapping)],
        })
    return {"case_id": str(case_id), "seed": int(seed), "arrival": arrival, "events": events, "engine": engine,
            "authority": "family_engine (la única autoridad en tiempo de ejecución)",
            "what_is_authored": "las órdenes del residente y sus palabras; nada de lo que el motor calculó"}


# -- el conjunto representativo -------------------------------------------------------------------------------------
@dataclass(frozen=True)
class ChainSet:
    """Un conjunto de la cadena: un candidato ya registrado, un caso REAL del banco y las decisiones del residente."""

    id: str
    candidate_id: str
    case_id: str
    #: Qué es este conjunto el único en demostrar. No es gusto: es lo que deja de estar demostrado si se quita.
    demonstrates: str
    turns: Sequence[ResidentTurn]


#: Conjunto 1 · el único donde los tres comportamientos de una competencia caen en TRES campos distintos del
#: registro, de modo que un solo encuentro real cierra tres eslabones a la vez; y la familia cuya respuesta el
#: motor produce de forma más visible DENTRO del encuentro (oxigenación y trabajo respiratorio), que es lo que la
#: frase de oportunidad de R1-04 pide.
EDEMA = ChainSet(
    id="E2E-R1-04-PULMONARY-EDEMA",
    candidate_id="CC-R1-04-PULMONARY-EDEMA",
    case_id="pulmonary_edema_58m",
    demonstrates=("Los tres comportamientos de la competencia caen en tres campos distintos del registro (la "
                  "expectativa enunciada, el libro de órdenes, y la reevaluación), así que un solo encuentro real "
                  "cierra tres eslabones a la vez. Es también la familia cuya respuesta el motor produce de forma "
                  "más visible dentro del encuentro, que es lo que la oportunidad de R1-04 exige."),
    turns=(
        ResidentTurn(
            text="Apply CPAP 10 cm H2O and start a nitroglycerin infusion at 20 mcg/min. Reassess in 10 minutes.",
            slots={
                "problem_representation": ("Hypertensive acute pulmonary oedema: the work of breathing and the "
                                           "saturation are the ones that explain the distress, and the pressure "
                                           "is the afterload behind it"),
                "management_priority": ("Reduce the afterload and unload the lungs before intubation becomes the "
                                        "only option"),
                "expected_effect": ("I expect the oxygen saturation to rise and the respiratory rate to fall "
                                    "inside ten minutes, with the work of breathing easing; if none of the three "
                                    "moves, the benefit is not there and the harm of waiting is"),
                "reassessment_target": ("Oxygen saturation, respiratory rate and work of breathing at ten "
                                        "minutes"),
            }),
        ResidentTurn(
            text="Continue the nitroglycerin infusion at 20 mcg/min. Reassess in 10 minutes.",
            slots={
                "problem_representation": "The afterload is coming down and the lungs are clearing",
                "management_priority": ("Keep unloading while the saturation holds, and not add a second drug "
                                        "for a response that is already happening"),
                "expected_effect": ("What I expected is what I observed: the saturation rose and the respiratory "
                                    "rate fell inside the ten minutes I said I would look at, so the next ten "
                                    "should consolidate it rather than need another drug"),
                "reassessment_target": "Oxygen saturation and respiratory rate again at twenty minutes",
            },
            how={"problem_representation": "carried"}),
    ),
)

#: Conjunto 2 · el único cuyo comportamiento está ligado a la vez a una ruta de EVIDENCIA y a una de CONTEXTO
#: (``reasoning.problem_representation`` y ``available_information.visible_at_the_decision``). Es por eso el único
#: donde la cadena tiene que mantener separada la integración propia del residente de lo que el encuentro le puso
#: delante —y aquí lo que le puso delante ya no está escrito a mano: lo calculó el motor—. Es además la familia
#: donde varias variables circulatorias se mueven de forma distinta bajo una misma decisión.
GI = ChainSet(
    id="E2E-R2-01-GI-BLEED",
    candidate_id="CC-R2-01-GI-BLEED",
    case_id="gi_bleed_57m",
    demonstrates=("El único comportamiento ligado a la vez a una ruta de evidencia y a una de contexto, así que "
                  "es el único conjunto donde la cadena tiene que mantener separada la integración propia del "
                  "residente de la lectura que el encuentro le puso delante; y esa lectura ya no está escrita a "
                  "mano, la calculó el motor. Es además la familia donde varias variables circulatorias se mueven "
                  "de forma distinta bajo una misma decisión."),
    turns=(
        ResidentTurn(
            text=("Give 1 litre of normal saline over 15 minutes. Transfuse 2 units of packed red cells. "
                  "Reassess in 15 minutes."),
            slots={
                "problem_representation": ("Haemorrhagic shock: I am integrating the pressure with the capillary "
                                           "refill and the heart rate in front of me, and together they say the "
                                           "flow is worse than the pressure alone would suggest"),
                "management_priority": "Restore circulating volume and oxygen carriage, not the pressure number",
                "expected_effect": ("I expect the capillary refill to shorten and the heart rate to fall, with "
                                    "the pressure following rather than leading"),
                "reassessment_target": "Capillary refill, heart rate and pressure together at fifteen minutes",
            }),
        ResidentTurn(
            text="Call gastroenterology. Reassess in 15 minutes.",
            slots={
                "problem_representation": ("The pressure rose and the refill moved far less, so the mechanism is "
                                           "still unreplaced volume from a source nobody has controlled, and not "
                                           "tone"),
                "management_priority": ("Source control now: the priority moves from filling to stopping the "
                                       "bleeding, which is what the response just told me"),
                "reassessment_target": "Capillary refill and heart rate again at thirty minutes",
            },
            how={"problem_representation": "stated", "management_priority": "stated"}),
    ),
)

SETS: tuple = (EDEMA, GI)

#: Por qué estos dos y no los otros cuatro. No es una muestra: es una elección, y se dice.
NOT_IN_THE_SET: dict = {
    "CC-R1-06-HYPOGLYCEMIA": ("Lo que demuestra —que declarar no vuelve observable un hueco de reflexión— es una "
                              "propiedad de la DECLARACIÓN y del léxico, no del encuentro: un encuentro real no "
                              "añade nada a esa demostración, que ya está medida en FD-CURR-09."),
    "CC-R3-01-BRADYCARDIA": ("Lo que demuestra —que una oportunidad no es una demostración— se mide aquí sobre un "
                             "encuentro REAL y sin necesidad de un candidato aparte: `silent_resident` juega el "
                             "mismo encuentro con un residente que no dice nada."),
    "CC-R2-04-PULMONARY-EMBOLISM": ("Sus tres ligaduras nuevas del léxico leen casillas de razonamiento, que son "
                                    "palabras del residente: la parte que un encuentro real añade —la fisiología— "
                                    "no toca ninguna de las tres."),
    "CC-R2-03-ACS": ("Su punto es que al registro le FALTA un campo. Un encuentro real no crea el campo que falta, "
                     "y añadir un segundo motor para demostrarlo sería demostrar lo contrario de lo que dice."),
}


def by_id(set_id: str) -> ChainSet:
    found = next((item for item in SETS if item.id == str(set_id)), None)
    if found is None:
        raise ChainError(f"{set_id!r} no es un conjunto de esta cadena")
    return found


# -- 1 + 2 · la competencia y sus comportamientos --------------------------------------------------------------------
def program() -> dict:
    """El programa de referencia, leído y no escrito aquí."""
    return candidates.program()


def behaviors(chain_set: ChainSet, programme: Mapping | None = None) -> dict:
    """Los comportamientos de la competencia de este conjunto. Derivados del currículo, nunca escritos aquí."""
    return candidates.behaviors_of(candidates.by_id(chain_set.candidate_id), programme or program())


# -- 3 · la oportunidad, en las dos configuraciones que importan --------------------------------------------------
def opportunity_both_ways(chain_set: ChainSet, *, signature: Mapping = FLOW_FIXTURE_SIGNATURE,
                          programme: Mapping | None = None) -> dict:
    """La MISMA competencia resuelta de las dos maneras, que es el control negativo de este eslabón.

    * ``against_the_real_case`` — la base congelada del caso REAL que este conjunto juega. Ese caso declara sus
      propios códigos de objetivo y nada para esta competencia, así que la compuerta no abre nada. No es un
      defecto del caso: declarar una oportunidad es una decisión docente, caso por caso.
    * ``against_the_declaration`` — la declaración que el candidato PROPONE, congelada por
      ``evaluation_basis.freeze``, con una firma que dice en sus propias palabras que no es una revisión.

    Entre las dos no hay ninguna diferencia de código ni de encuentro: la única diferencia es una firma docente.
    """
    import evaluation_basis as eb
    import observation_opportunities as oo
    candidate = candidates.by_id(chain_set.candidate_id)
    programme = programme or program()
    basis = eb.freeze(chain_set.case_id, frozen_at=candidates.FIXTURE_FROZEN_AT,
                      code_version=candidates.FIXTURE_CODE_VERSION)
    bank_record = {"status": "completed", "encounter": {"evaluation_basis": basis},
                   "payload": {"session": {"review_completed": True}}}
    against_the_real_case = oo.resolve(candidate.competency, bank_record)
    declared_record = candidates.fixture_record(candidate, signature=signature, programme=programme)
    against_the_declaration = oo.resolve(candidate.competency, declared_record)
    keys = ("state", "eligible", "rule", "note", "declaration_source", "basis_status")
    return {
        "competency": candidate.competency,
        "against_the_real_case": {
            "case_id": chain_set.case_id,
            "codes_that_case_declares": sorted(dict((basis.get("declaration") or {}).get("objectives") or {})),
            **{key: against_the_real_case.get(key) for key in keys}},
        "against_the_declaration": {
            "declared_under": candidate.id, "signature": dict(signature),
            "problems_of_the_proposed_declaration": candidates.declaration_problems(
                candidates.proposed_declaration(candidate, programme), case_id=candidate.id),
            **{key: against_the_declaration.get(key) for key in keys}},
        "the_only_difference": ("Una firma docente. El código, el encuentro y el registro son los mismos; lo que "
                                "cambia es si alguien revisó y declaró la oportunidad para este caso."),
        "the_record_used_downstream": declared_record,
        "what_it_is_not": ("Esto no declara ninguna oportunidad. La firma que aparece dice en sus propias palabras "
                           "que no es una revisión, y el verificador del repositorio rechaza la declaración "
                           "propuesta por eso y sólo por eso."),
    }


# -- 6 · el Management Trace ------------------------------------------------------------------------------------
def trace_of(played: Mapping, chain_set: ChainSet) -> dict:
    """El registro determinista del encuentro real, leído SIN PERFIL, como lo lee la aplicación."""
    import clinical_trace as ct
    return ct.read(list(played["events"]),
                   encounter={"case_id": played["case_id"], "chain_set": chain_set.id,
                              "engine": played["authority"]},
                   arrival={"family": candidates.by_id(chain_set.candidate_id).family},
                   profile=ct.NO_PROFILE)


# -- 7 · la retroalimentación formativa -----------------------------------------------------------------------
#: Palabras que una frase PROPIA de esta retroalimentación nunca puede contener. No se le deja a la honestidad de
#: quien la escriba: `judgment_problems` las mide. Lo CITADO —las palabras del currículo y las del residente— no se
#: revisa nunca: las del residente son suyas, y las del currículo son del currículo.
JUDGMENT_WORDS: tuple = (
    "puntaje", "puntúa", "puntua", "calificaci", "nota final", "aprobado", "reprobado",
    "satisfactori", "insatisfactori", "acertad", "desacertad", "correct", "incorrect",
    "adecuad", "inadecuad", "debió", "debio ", "debería haber", "tendría que haber", "no logró", "no logro ",
    "fracas", "deficien", "nivel alcanzado", "ranking", "tabla de posiciones", "mejor que", "peor que",
    "score", "grade", "milestone", "entrustab", "proficien", "competente", "incompetente",
    "below expectation", "meets expectation",
)

#: Nombres de clave que una retroalimentación formativa no puede llevar con un número dentro. Un total es el primer
#: paso hacia un puntaje, y aquí no hay ninguno: cada comportamiento se lee solo, con su evidencia al lado.
FORBIDDEN_TOTALS: tuple = ("score", "puntaje", "total", "nivel", "grade", "rank", "promedio", "average")

#: Lo que la retroalimentación dice por cada estado. En español, declarado aquí, y sin una sola palabra de juicio.
SAYS: dict = {
    "OBSERVED": ("El registro de este encuentro conserva palabras tuyas donde este comportamiento se vería, con el "
                 "origen de cada una. Qué significan lo lees tú con tu docente: el registro sólo dice que están."),
    "NOT_OBSERVED_DESPITE_AN_OPPORTUNITY": (
        "Este encuentro ofreció la ocasión de mostrarlo y el registro no guarda nada en ese lugar. No es una "
        "omisión tuya ni un hallazgo sobre lo que sabes hacer: es hasta dónde llega lo registrado."),
    "NOT_ASSESSABLE_IN_THIS_ENCOUNTER": (
        "Este encuentro no pudo mostrarlo. La razón va escrita al lado y es del encuentro o del registro, no tuya."),
    "INSUFFICIENT_INFORMATION": (
        "El simulador no guardó nada donde estaría esta evidencia. No es una ausencia de conducta."),
}

HEADER = ("Lo que el registro de este encuentro conserva, comportamiento por comportamiento, con la evidencia al "
          "lado y la razón de cada ausencia. Cada comportamiento se lee solo: aquí no hay suma, ni orden, ni "
          "comparación con nadie.")
CLOSING = ("Una ocasión de observación no demuestra desempeño, y la falta de ocasión o de evidencia no es "
           "desempeño insuficiente. Quien lee esto decide qué significa; este texto no lo decide.")
NOT_OFFERED = ("Construida y legible. No se le ofrece a nadie como lectura de su encuentro: eso exige una decisión "
               "docente sobre el marco, que no está concedida.")


def _evidence_rows(behavior: Mapping, key: str) -> list:
    """La evidencia tal como el registro la lleva: dónde, de qué paso, con qué procedencia y con qué palabras."""
    rows = []
    for item in behavior.get(key) or ():
        found = {"step": item.get("step"), "path": item.get("path"), "provenance": item.get("provenance")}
        for name in ("how", "how_label", "own_words"):
            if item.get(name) is not None:
                found[name] = item[name]
        # citado, nunca reescrito: son las palabras del residente o la lectura que el encuentro produjo
        found["quoted"] = deepcopy(item.get("value"))
        rows.append(found)
    return rows


def _limited_steps(trace: Mapping) -> list:
    """Los pasos donde decidió el SIMULADOR, con lo que decidió. De ellos no se lee ninguna conducta."""
    import curricular_view as cv
    found = []
    for step in trace.get("steps") or ():
        kinds = cv._limited(step)
        if kinds:
            found.append({"step": step["n"], "kinds": sorted(set(kinds))})
    return found


def formative_feedback(reading: Mapping, trace: Mapping, *, programme: Mapping | None = None,
                       offer: bool = False) -> dict:
    """La retroalimentación formativa: evidencia y lectura, nunca un juicio y nunca un puntaje.

    Qué lleva, por comportamiento: el estado que la capa curricular resolvió y su significado en las palabras del
    propio repositorio, la frase formativa de este módulo, la evidencia que el registro conserva con su
    procedencia, lo que el encuentro mostró alrededor —mostrado y nunca contado como la conducta—, la clase de
    cada ausencia, y los pasos donde decidió el simulador.

    Qué NO lleva: ninguna suma, ningún total, ningún nivel, ningún orden entre comportamientos y ninguna
    comparación con nadie. ``judgment_problems`` lo mide sobre las frases propias de este texto.

    ``offer=True`` falla cerrado mientras el marco no tenga la aprobación docente de lectura formativa: construir
    esta lectura es una cosa y ofrecérsela a alguien es otra, y la segunda no está concedida.
    """
    import curricular_behaviors as cb
    import curricular_registry as cr
    programme = programme or program()
    if offer and not cr.may_be_read_formatively(programme):
        raise ChainError(
            f"{cr.approval_of(programme)}: este marco no tiene la decisión docente de lectura formativa, así que "
            f"esta retroalimentación no se le ofrece a nadie. {cr.APPROVAL_MEANING[cr.approval_of(programme)]}")
    entries = []
    for behavior in reading.get("behaviors") or ():
        state = str(behavior.get("state"))
        entries.append({
            "behavior_id": behavior.get("behavior_id"),
            # citado del currículo, verbatim
            "behavior": behavior.get("behavior"),
            "state": state,
            "meaning": cb.STATE_MEANING.get(state),
            "says": SAYS[state],
            "reads": list(behavior.get("reads") or ()),
            "evidence": _evidence_rows(behavior, "evidence"),
            "what_the_encounter_showed": _evidence_rows(behavior, "context_evidence"),
            "context_is_not_the_behavior": ("Lo que el encuentro te puso delante se muestra al lado y nunca cuenta "
                                            "como tu conducta."),
            "absences": [dict(item) for item in behavior.get("absences") or ()],
            "gap": behavior.get("declared_gap"),
            "why": behavior.get("why"),
            "opportunity": behavior.get("opportunity"),
        })
    return {
        "schema": "competency_formative_feedback_v1",
        "competency": reading.get("challenge_id"),
        "trace_digest": reading.get("trace_digest"),
        "header": HEADER,
        "entries": entries,
        # la reflexión posterior es una FUENTE distinta y nunca se mezcla con la conducta del encuentro
        "reflection": reading.get("reflection"),
        "the_simulator_decided": _limited_steps(trace),
        "closing": CLOSING,
        # Construirla y ofrecérsela a alguien son dos cosas, y la segunda falla cerrado arriba: este campo dice
        # cuál de las dos ocurrió, no lo da por hecho.
        "offered_to_anyone": bool(offer),
        "why_it_is_not_offered": NOT_OFFERED,
        "framework_approval": cr.approval_of(programme),
        "approval": cb.PROPOSED,
        "what_this_is_not": WHAT_THIS_IS_NOT,
    }


def own_sentences(feedback: Mapping) -> list:
    """Las frases PROPIAS de esta retroalimentación: las únicas que `judgment_problems` revisa.

    Lo citado queda fuera a propósito: las palabras del residente son suyas y las del currículo son del currículo,
    y una guarda que las vigilara estaría vigilando a la persona equivocada.
    """
    found = [str(feedback.get(name) or "") for name in
             ("header", "closing", "why_it_is_not_offered", "what_this_is_not")]
    for entry in feedback.get("entries") or ():
        found.append(str(dict(entry).get("says") or ""))
        found.append(str(dict(entry).get("context_is_not_the_behavior") or ""))
    return [text for text in found if text]


def judgment_problems(feedback: Mapping) -> list:
    """Cada frase propia que contiene una palabra de juicio. Vacío es la única respuesta aceptable."""
    found = []
    for text in own_sentences(feedback):
        lowered = text.lower()
        for word in JUDGMENT_WORDS:
            if word in lowered:
                found.append({"word": word, "sentence": text})
    return found


def total_problems(feedback: Mapping) -> list:
    """Cada clave que parece un total y lleva un número. Un total es el primer paso hacia un puntaje."""
    found = []

    def walk(value: Any, path: str = "") -> None:
        if isinstance(value, Mapping):
            for name, item in value.items():
                here = f"{path}.{name}" if path else str(name)
                lowered = str(name).lower()
                if isinstance(item, (int, float)) and not isinstance(item, bool) \
                        and any(word in lowered for word in FORBIDDEN_TOTALS):
                    found.append({"path": here, "value": item})
                walk(item, here)
        elif isinstance(value, (list, tuple)):
            for index, item in enumerate(value):
                walk(item, f"{path}[{index}]")

    walk(feedback)
    return found


# -- los controles negativos ---------------------------------------------------------------------------------
def physiology_contrast(chain_set: ChainSet, *, seed: int = SEED) -> dict:
    """EL control del eslabón 5: el mismo caso, el mismo reloj, dos decisiones distintas.

    Si la respuesta no dependiera de la decisión, las dos lecturas serían la misma. Son distintas, y el arnés no
    pudo inventar ninguna de las dos: no escribe valores observables.
    """
    treated = play(chain_set.case_id, chain_set.turns[:1], seed=seed)
    waited = play(chain_set.case_id, (ResidentTurn(text=_waiting_text(chain_set)),), seed=seed)
    first_treated, first_waited = treated["engine"][0], waited["engine"][0]
    shared = sorted(set(first_treated["visible_after"]) & set(first_waited["visible_after"]))
    differ = [{"field": key, "treated": first_treated["visible_after"][key],
               "waited": first_waited["visible_after"][key]}
              for key in shared if first_treated["visible_after"][key] != first_waited["visible_after"][key]]
    return {
        "case_id": chain_set.case_id, "seed": int(seed),
        "arrival_is_the_same": treated["arrival"] == waited["arrival"],
        "same_minutes": (first_treated["decision_minute"], first_treated["response_minute"]) ==
                        (first_waited["decision_minute"], first_waited["response_minute"]),
        "treated_order": [order["order"] for order in first_treated["orders"]],
        "waited_order": [order["order"] for order in first_waited["orders"]],
        "fields_that_differ": differ,
        "what_it_proves": ("La respuesta fisiológica la produce el motor a partir de la decisión. Con el mismo "
                           "caso, la misma semilla y los mismos minutos, cambiar sólo la decisión cambia la "
                           "lectura; este módulo no escribe ninguno de esos valores."),
        "what_it_does_not_say": ("Nada sobre si una de las dos decisiones es mejor. Eso es juicio clínico y no "
                                 "sale de aquí."),
    }


def _waiting_text(chain_set: ChainSet) -> str:
    """La misma espera que la decisión tratada incluye, sola: el contraste cambia la decisión y no el reloj."""
    import re
    found = re.search(r"Reassess in \d+ minutes\.", str(chain_set.turns[0].text))
    if found is None:
        raise ChainError(f"{chain_set.id}: su primera decisión no nombra una reevaluación con su tiempo")
    return found.group(0)


def silent_resident(chain_set: ChainSet, *, signature: Mapping = FLOW_FIXTURE_SIGNATURE,
                    programme: Mapping | None = None, seed: int = SEED) -> dict:
    """EL control del eslabón 4: el mismo encuentro real, con un residente que no dice nada.

    La oportunidad es la misma y está declarada; el motor hace exactamente lo mismo. Lo único que cambia es que el
    registro no lleva palabras del residente, y la lectura tiene que decir «no observado pese a la oportunidad» —
    que no es un juicio sobre la persona— allí donde la evidencia serían sus palabras.
    """
    import curricular_behaviors as cb
    programme = programme or program()
    candidate = candidates.by_id(chain_set.candidate_id)
    silent = tuple(ResidentTurn(text=turn.text, silent=True) for turn in chain_set.turns)
    played = play(chain_set.case_id, silent, seed=seed)
    trace = trace_of(played, chain_set)
    record = candidates.fixture_record(candidate, signature=signature, programme=programme)
    reading = cb.read(trace, candidate.competency, record=record)
    return {"case_id": chain_set.case_id, "competency": candidate.competency,
            "states": reading["states"],
            "behaviors": [{"behavior_id": item["behavior_id"], "state": item["state"], "why": item.get("why"),
                           "evidence": len(item.get("evidence") or [])}
                          for item in reading["behaviors"]],
            "the_engine_did_the_same": [row["visible_after"] for row in played["engine"]],
            "what_it_means": ("El encuentro ofreció la ocasión y el registro no lleva palabras del residente ahí. "
                              "No es una omisión ni un hallazgo sobre su capacidad."),
            "feedback": formative_feedback(reading, trace, programme=programme)}


def unreadable_decision(chain_set: ChainSet, *, seed: int = SEED) -> dict:
    """EL control de la frontera: una decisión que el lector congelado no reconoce.

    El turno se registra con su limitación (`unrecognized_order`), el registro dice que ahí decidió el SIMULADOR y
    de ese paso no se lee ninguna conducta. Nada se repara y nada se toca: el lector está congelado.
    """
    import curricular_view as cv
    played = play(chain_set.case_id, (ResidentTurn(
        text="Reassure the patient and give them a cup of tea.",
        slots={"management_priority": "Settle the patient before anything else"}),), seed=seed)
    trace = trace_of(played, chain_set)
    step = (trace.get("steps") or [{}])[0]
    return {"case_id": chain_set.case_id,
            "orders": played["engine"][0]["orders"],
            "limitations_of_the_turn": played["engine"][0]["limitations"],
            "the_record_says_the_simulator_decided": cv._limited(step),
            "execution_status": (step.get("action") or {}).get("execution_status", {}).get("value"),
            "what_it_means": ("Donde el simulador decidió qué pasó, el registro lo dice y no se lee conducta de "
                              "ese paso. Reparar lo que el lector reconoce exige una sucesión nueva y una decisión "
                              "docente; esta línea no toma ninguna.")}


def authority_gate(chain_set: ChainSet, *, seed: int = SEED) -> dict | None:
    """Qué dice hoy la compuerta de la autoridad viva de desarrollo de presión de GI sobre este caso.

    Sólo se mide; no se abre nada, no se pone ninguna bandera en el proceso y no se amplía ninguna autoridad. Para
    un caso fuera de los dos de GI devuelve ``None``, porque la pregunta no se le hace.
    """
    import pilot_acceptance
    import runtime_authority as ra
    import test_gi_management_trace_paths as gi_paths
    if chain_set.case_id not in set(ra.AUTHORITY_CASES):
        return None
    # El almacén del sitio no se usa: esto MIDE la compuerta y no abre ningún sitio, así que no se crea ningún
    # directorio temporal que luego nadie recoja.
    environment = gi_paths.environment(store_dir="unused: the gate is measured and no site is opened")
    encounter = pilot_acceptance.Encounter(chain_set.case_id, seed=seed)
    gate = ra.gate(encounter.state, environ=environment, unsupported=[])
    # FD-A5-PROMO-01 (medición añadida): la compuerta se mide con la configuración de DESARROLLO que este arnés
    # suministra —banderas del operador, entorno y concesión—, no con la que tiene un proceso ordinario. Mientras el
    # linaje era un candidato la diferencia no se veía, porque `phase2_digest` cerraba la compuerta en las dos. Desde
    # la promoción de la Enmienda 5 sí se ve, así que la segunda lectura va al lado y ninguna de las dos se supone.
    ordinary = ra.gate(encounter.state, environ={}, unsupported=[])
    return {"case_id": chain_set.case_id, "snapshot_id": gate.snapshot_id,
            "conditions": dict(gate.conditions), "reasons": list(gate.reasons),
            "conditions_that_hold": sum(1 for value in gate.conditions.values() if value),
            "conditions_in_all": len(gate.conditions),
            "measured_with": "the development configuration this harness supplies",
            "with_the_ordinary_configuration": {
                "conditions_that_hold": sum(1 for value in ordinary.conditions.values() if value),
                "conditions_in_all": len(ordinary.conditions),
                "the_ones_that_fail": [name for name, value in ordinary.conditions.items() if not value],
                "opens": all(ordinary.conditions.values())},
            "what_it_means": ("La fisiología de esta cadena la produce el motor de familias, que es la única "
                              "autoridad en tiempo de ejecución: `COMMON_CORE_RUNTIME_AUTHORITY` sigue apagada y "
                              "esta cadena no la enciende. Lo que la compuerta dice es si la autoridad ACOTADA de "
                              "desarrollo de presión de GI podría abrirse, y se mide dos veces: con la "
                              "configuración de desarrollo que este arnés suministra y con la de un proceso "
                              "ordinario, que es la que tiene la aplicación.")}


# -- la cadena entera, eslabón por eslabón ------------------------------------------------------------------
def chain(chain_set: ChainSet, *, signature: Mapping = FLOW_FIXTURE_SIGNATURE,
          programme: Mapping | None = None, seed: int = SEED) -> dict:
    """Los siete eslabones del encargo, cada uno medido por el módulo que lo posee, sobre un encuentro REAL.

    Devuelve evidencia. No devuelve ningún juicio, ningún puntaje y ningún nivel, y una ausencia aquí no es una
    falta. Cada eslabón dice además qué quedó SIN demostrar en él.
    """
    import clinical_trace as ct
    import curricular_behaviors as cb
    import curricular_registry as cr
    import encounter_framing
    programme = programme or program()
    candidate = candidates.by_id(chain_set.candidate_id)
    found = behaviors(chain_set, programme)
    played = play(chain_set.case_id, chain_set.turns, seed=seed)
    opportunity = opportunity_both_ways(chain_set, signature=signature, programme=programme)
    record = opportunity["the_record_used_downstream"]
    trace = trace_of(played, chain_set)
    framing = encounter_framing.framing_of(dict(record["payload"]["session"]["encounter_closed_state"]))
    reading = cb.read(trace, candidate.competency, record=record, framing=framing)
    feedback = formative_feedback(reading, trace, programme=programme)
    links = [
        {"n": 1, "link": "competencia", "module": "curricular_registry.emergency_medicine()",
         "measured": {"competency": found["competency"], "label": found["label"],
                      "training_year": found["training_year"],
                      "document_state": programme.get("document_state"),
                      "read_from": found["read_from"]},
         "not_demonstrated": ("Ninguna aprobación del marco. `may_be_read_formatively` y `may_assess_competence` "
                              "son dos decisiones docentes distintas y ninguna está concedida.")},
        {"n": 2, "link": "comportamiento observable", "module": "curricular_behaviors.bindings_of",
         "measured": {"offered": [{"behavior_id": item["behavior_id"], "records_in": item["records_in"],
                                   "context": item["context"]} for item in found["offered"]],
                      "gaps": [item["behavior_id"] for item in found["outside"]],
                      "expected_evidence": candidates.expected_evidence(candidate, programme)},
         "not_demonstrated": ("El léxico que liga las palabras del currículo a los campos del registro sigue "
                              "`PROPOSED_NOT_APPROVED`.")},
        {"n": 3, "link": "oportunidad clínica",
         "module": "evaluation_basis.freeze + observation_opportunities.resolve",
         "measured": {"against_the_real_case": opportunity["against_the_real_case"],
                      "against_the_declaration": {key: value for key, value in
                                                  opportunity["against_the_declaration"].items()
                                                  if key != "problems_of_the_proposed_declaration"},
                      "problems_of_the_proposed_declaration":
                          opportunity["against_the_declaration"]["problems_of_the_proposed_declaration"],
                      "the_only_difference": opportunity["the_only_difference"]},
         "not_demonstrated": ("La firma docente. El caso real que este encuentro juega no declara nada para esta "
                              "competencia, y la declaración que abre la compuerta es la del candidato, con una "
                              "firma que dice que no es una revisión. Ésa es la costura de esta cadena.")},
        {"n": 4, "link": "decisión del residente",
         "module": "family_parser (congelado) -> order_pipeline -> order_ledger",
         "measured": {"turns": len(played["engine"]),
                      "orders": [order for row in played["engine"] for order in row["orders"]],
                      "reasoning_slots_recorded": sorted({name for event in played["events"]
                                                          for name in (event.get("reasoning") or {})
                                                          if name != "slot_provenance"}),
                      "text_provenance": sorted({str((step["action"]["text"] or {}).get("provenance"))
                                                 for step in trace["steps"]})},
         "not_demonstrated": ("El residente. Las órdenes y las palabras están escritas en este módulo; lo que no "
                              "está escrito es lo que el simulador hace con ellas. Un residente humano es la "
                              "decisión del piloto, que sigue pospuesta.")},
        {"n": 5, "link": "respuesta fisiológica", "module": played["authority"],
         "measured": {"arrival": played["arrival"],
                      "per_turn": [{"n": row["n"], "minutes": [row["decision_minute"], row["response_minute"]],
                                    "visible_after": row["visible_after"]} for row in played["engine"]],
                      "changes_the_record_reads": [
                          {"n": step["n"], "changes": (step["observed"]["changes"] or {}).get("value")}
                          for step in trace["steps"]],
                      "contrast": physiology_contrast(chain_set, seed=seed),
                      "live_development_authority": authority_gate(chain_set, seed=seed)},
         "not_demonstrated": ("La fisiología del núcleo común. En esta rama la autoridad viva de desarrollo de "
                              "presión de GI no abre, así que todo lo observable lo produce el motor heredado.")},
        {"n": 6, "link": "Management Trace", "module": "clinical_trace.read",
         "measured": {**ct.representation(trace), "turns": len(trace["steps"]),
                      "reads_the_same_events": ct.reads_the_same_events(trace, played["events"]),
                      "problems": ct.problems(trace), "model_claims": ct.claim_problems(trace),
                      "profile": trace["encounter"]["profile"]["value"]},
         "not_demonstrated": ("Nada de esta cadena llega a una pantalla. `clinical_trace_view` presenta este mismo "
                              "registro en la aplicación, y este encuentro no es un intento de la base de cuentas "
                              "salvo donde `persist` lo mide a propósito.")},
        {"n": 7, "link": "retroalimentación formativa",
         "module": "curricular_behaviors.read + formative_feedback",
         "measured": {"states": reading["states"],
                      "behaviors": [{"behavior_id": item["behavior_id"], "state": item["state"],
                                     "evidence": len(item.get("evidence") or []),
                                     "context_evidence": len(item.get("context_evidence") or [])}
                                    for item in reading["behaviors"]],
                      "reflection_is_a_separate_source": (reading.get("reflection") or {}).get("source"),
                      "judgment_problems": judgment_problems(feedback),
                      "total_problems": total_problems(feedback),
                      "offered_to_anyone": feedback["offered_to_anyone"],
                      "framework_approval": cr.approval_of(programme)},
         "not_demonstrated": ("Que alguien la lea. Se construye y se inspecciona; ofrecérsela a un residente o a "
                              "una persona docente exige la aprobación del marco, que no está concedida.")},
    ]
    return {
        "schema": SCHEMA, "set_id": chain_set.id, "candidate": candidate.id,
        "competency": candidate.competency, "case_id": chain_set.case_id,
        "demonstrates": chain_set.demonstrates,
        "links": links,
        "closed": all(link["n"] for link in links) and len(links) == 7,
        "trace": trace, "reading": reading, "feedback": feedback, "played": played,
        "usable_with_residents": False,
        "approval": NOT_APPROVED, "state": PROPOSED,
        "deterministic": {"model_calls": 0, "random": False, "clock": False, "seed": int(seed)},
        "what_this_is_not": WHAT_THIS_IS_NOT,
    }


# -- la cadena, persistida donde la evidencia queda final ------------------------------------------------------
def persist(store, accounts, token: str, built: Mapping, *, framework=None) -> dict:
    """Las tres capas de `clinical_trace_store` sobre un intento REAL que lleva los eventos de este encuentro.

    Esto es lo que la línea de los candidatos declaró que NO hacía: sus encuentros no son intentos, así que nada
    se persistía. Aquí el intento existe en la base de cuentas, sus eventos son los del encuentro real y las capas
    B y C se escriben una vez cada una. El llamador trae la base: este módulo no abre ninguna.

    No se escribe ningún objetivo, ningún crédito y ninguna rúbrica: `clinical_trace_store` no toca el intento.
    """
    import curricular_sources as cs
    import clinical_trace as ct
    import clinical_trace_view as view
    framework = framework or cs.framework_from_challenge(str(built["competency"]))
    attempt_id = accounts.create_attempt(token, str(built["competency"]),
                                         {"presentation": f"cadena {built['set_id']}"})
    accounts.save_attempt(token, attempt_id,
                          {"schema_version": "mrs_attempt_v1",
                           "session": {"review_completed": True,
                                       "selected_case": built["case_id"],
                                       "management_trace": [dict(event) for event in built["played"]["events"]]}},
                          status="completed")
    record = accounts.get_attempt(token, attempt_id)
    representation = store.record(token, attempt_id)
    again = store.record(token, attempt_id)
    interpretation = store.interpret(token, attempt_id, framework)
    return {
        "attempt_id": attempt_id,
        "events_digest_of_the_attempt": ct.digest(view.events_of(record)),
        "representation": {"version": representation["version"], "schema": representation["schema"],
                           "events_digest": representation["events_digest"],
                           "trace_digest": representation["trace_digest"],
                           "supersedes": representation["supersedes"]},
        "idempotent": (representation["trace_digest"] == again["trace_digest"]
                       and representation["created_at"] == again["created_at"]),
        "representations_stored": len(store.representations(token, attempt_id)),
        "interpretation": {"framework_id": interpretation["framework_id"],
                           "framework_version": interpretation["framework_version"],
                           "trace_digest": interpretation["trace_digest"],
                           "view_digest": interpretation["view_digest"]},
        "interpretation_is_bound_to_the_representation":
            interpretation["trace_digest"] == representation["trace_digest"],
        "reads_the_same_events": ct.reads_the_same_events(representation["record"], view.events_of(record)),
        "what_it_is_not": ("Ninguna evaluación, ningún crédito y ningún objetivo. El intento no cambia por "
                           "guardar una representación ni una interpretación de él."),
    }


def report(*, signature: Mapping = FLOW_FIXTURE_SIGNATURE, seed: int = SEED) -> dict:
    """Los dos conjuntos, medidos de una vez. Determinista: dos corridas dan los mismos bytes."""
    programme = program()
    built = [chain(item, signature=signature, programme=programme, seed=seed) for item in SETS]
    states: dict = {}
    for item in built:
        for name, count in item["reading"]["states"].items():
            states[name] = states.get(name, 0) + count
    return {
        "schema": "competency_e2e_report_v1", "program_id": programme.get("program_id"),
        "sets": len(built), "set_ids": [item["set_id"] for item in built],
        "competencies": sorted({item["competency"] for item in built}),
        "cases_played": sorted({item["case_id"] for item in built}),
        "behavior_states_reached": dict(sorted(states.items())),
        "every_record_reads_its_own_events": all(
            link["measured"]["reads_the_same_events"] for item in built for link in item["links"]
            if link["n"] == 6),
        "no_record_carries_a_model_claim": not any(
            link["measured"]["model_claims"] for item in built for link in item["links"] if link["n"] == 6),
        "no_feedback_carries_a_judgment": not any(judgment_problems(item["feedback"]) for item in built),
        "no_feedback_carries_a_total": not any(total_problems(item["feedback"]) for item in built),
        "silent_resident": {item.id: silent_resident(item, signature=signature, programme=programme, seed=seed)
                            for item in SETS},
        "unreadable_decision": {item.id: unreadable_decision(item, seed=seed) for item in SETS},
        "not_in_the_set": dict(NOT_IN_THE_SET),
        "still_missing": candidates.still_missing(candidates.by_id(SETS[0].candidate_id)),
        "chains": built,
        "usable_with_residents": False,
        "approval": NOT_APPROVED, "state": PROPOSED,
        "deterministic": {"model_calls": 0, "random": False, "clock": False, "seed": int(seed)},
        "what_this_is_not": WHAT_THIS_IS_NOT,
    }


# -- el hallazgo de `reassessment.timing`, medido y no afirmado ---------------------------------------------
#: Dos textos que un residente podría escribir para la MISMA reevaluación. El primero es el que el lector
#: congelado reconoce como orden de reevaluación; el segundo es el que hace que la capa de semántica del tiempo
#: tenga algo que anotar. Se miden los dos, en el motor real, porque la afirmación del registro de esta línea
#: depende de lo que pase con cada uno.
TIMING_TEXTS: tuple = ("Reassess in 20 minutes.", "Recheck the vital signs in 20 minutes.")


def timing_evidence_probe(chain_set: ChainSet = EDEMA, *, seed: int = SEED) -> dict:
    """Qué hace falta para que `reassessment.timing` lleve evidencia en un encuentro REAL.

    ``reassessment.timing`` no es lo que el residente dijo: es la nota que la capa de semántica del tiempo del
    ENCUENTRO tuvo que hacer sobre el texto. Una reevaluación bien formada que el lector congelado ya reconoce no
    necesita ninguna nota, así que el campo queda vacío aunque el residente nombrara un tiempo y el reloj lo
    respetara. Esto lo mide sobre el motor real, texto por texto.
    """
    rows = []
    for text in TIMING_TEXTS:
        played = play(chain_set.case_id, (ResidentTurn(text=text, slots={"reassessment_target": text}),), seed=seed)
        step = (trace_of(played, chain_set).get("steps") or [{}])[0]
        rows.append({
            "text": text,
            "time_semantics_notes": time_words(text),
            "timing_in_the_record": (step.get("reassessment") or {}).get("timing", {}).get("value"),
            "timing_provenance": (step.get("reassessment") or {}).get("timing", {}).get("provenance"),
            "advance_minutes": (step.get("advance_minutes") or {}).get("value"),
            "orders": played["engine"][0]["orders"],
            "limitations": played["engine"][0]["limitations"],
        })
    return {"case_id": chain_set.case_id, "probes": rows,
            "finding": ("En un encuentro real, el único de los dos textos que llena `reassessment.timing` es el "
                        "que el lector congelado NO reconoce como orden, y por eso el mismo paso queda con una "
                        "limitación `unrecognized_order`. El texto que el lector sí reconoce mueve el reloj "
                        "exactamente los minutos que el residente nombró y deja el campo vacío."),
            "what_was_not_done": ("Tocar el lector. Está congelado y su estado aceptado es su segundo sucesor; "
                                  "ampliar lo que reconoce exige una sucesión nueva y una decisión docente.")}
