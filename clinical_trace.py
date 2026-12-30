"""FD-MANDATE-06: the DETERMINISTIC MANAGEMENT TRACE, independent of the specialty and of every curriculum.

WHAT IT IS. A structured, reproducible reading of ONE encounter, derived from that encounter's own recorded events
and from nothing else. One step per turn:

    STATE -> AVAILABLE INFORMATION -> EXPRESSED PRIORITY -> DECISION AND ORDERS -> EXPECTED RESPONSE
          -> OBSERVED EVOLUTION -> REASSESSMENT -> NEW STATE

WHAT IT IS NOT. It is not a summary, not an interpretation and not an assessment. It names no competency, no
milestone, no training stage and no objective: a criterion belongs to a CURRICULAR layer that reads a trace and
never writes one (``curricular_view``). The same trace is readable from several frameworks at once, and reading it
from one of them cannot change it.

NO MODEL WRITES IT. No language model is called, imported or needed, here or below. The reading is a pure function
of the stored events: the same events give the same record, byte for byte, and the record says which code wrote it.

WHAT IT NEVER DOES. It never attributes a reasoning, an intention or a piece of knowledge that the resident did not
express: a slot nobody filled is ``NOT_EXPRESSED``, never an omission and never a failure. It never says a conduct
was right or wrong: correctness is a judgment, and judgments are made elsewhere, by people, with a framework.

THE THREE ABSENCES, kept apart (the reader must never collapse them):

* ``NOT_EXPRESSED``  -- the resident did not say it. It is not an omission: the record simply does not carry it.
* ``UNKNOWN``        -- the runtime did not record it (an older encounter, a field that did not exist yet).
* ``limitations``    -- the SIMULATOR, not the resident, decided what happened here, so no conduct can be read from
                        this step at all (``trace_phase0.limitations``: an unrecognised order, a scripted event, a
                        static result, a treatment that is recorded and not modelled, an engine inconsistency).

PROVENANCE. Every value carries exactly one class, and they are never collapsed:

* ``OBSERVED``           -- produced by the runtime of this encounter (the clock, the order ledger, what was shown);
* ``RESIDENT_EXPRESSED`` -- what the resident typed or answered, with the slot's own provenance beside it;
* ``AUTHORED``           -- written before the encounter (the case's arrival, a scripted step);
* ``MODEL_DERIVED``      -- a fixed reading a declared PROFILE supplies; with no profile there are none;
* ``UNKNOWN``            -- the runtime did not say.

THE PROFILE is where a specialty may add readings, and it is optional, declared and inert by default. It can say
what an order class is expected to do and how to read a state; it can never add a judgment, a score or a criterion.
Without a profile the trace is still complete as a RECORD: what happened, when, what was available, what was said.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field as _dataclass_field
from typing import Any, Callable, Mapping, Sequence

import framing_capture
import non_intervention_capture
import reasoning_provenance as slots
import retrospective_capture

#: La version del lector. `CT-2` (2026-12-28) nacio porque el encuadre autorizado del encuentro llega ahora al
#: registro: la impresion de la entrega que seis casos del banco anexan a la presentacion que el residente lee
#: deja de ser un campo vacio y pasa a llevar su texto, con procedencia AUTHORED. El contrato de versionado
#: (FD-RECORD-01..04) manda que eso sea una VERSION NUEVA y un registro SUCESOR, nunca una correccion: una
#: representacion ya almacenada bajo `CT-1` no se reescribe, y el almacen rehusa con CONFLICT si alguien lo
#: intentara sin subir la version. El contexto de caso reciente NO entra aqui: no es recuperable despues del
#: encuentro, y sigue declarado como hueco abierto (`R2-03.b2`).
#: `CT-3` (2026-12-28) nacio porque el **segundo** hueco del encuadre resulto ser recuperable igual que el primero, y
#: por la misma razon: el contexto de caso reciente se indexa por el SESGO del desafio, y el desafio es justo lo que el
#: intento ya guarda (`challenge_id`), asi que la cadena `challenge_id` -> `bias_id` -> texto de cebado esta completa sin
#: que el encuentro retenga nada. Lo que `R2-03.b2` declaraba --que leerlo despues exigiria retener algo-- era falso, y
#: es el segundo hueco cuya razon declarada se cae al medirla. Igual que `CT-2`, esto cierra la mitad MATERIAL y no la
#: de conducta: el campo lleva lo que el encuentro ofrecio, nunca que el residente lo haya puesto aparte.
#: `CT-4` (2026-12-28): el registro lleva ahora el USO que el residente hizo del encuadre, aparte del material que el
#: encuentro le entregó. Es una **sucesora** y no una corrección: las representaciones `CT-3` siguen donde están,
#: byte por byte, y una lectura con este código produce una fila nueva ligada a los mismos eventos.
#: `CT-5` (2026-12-30): el registro lee **las tres capturas del encuentro donde el encuentro las escribe**, y no una
#: sola a traves de un puente que nadie armaba. `TD-837` midio, leyendo el registro, que ninguna de las tres llegaba:
#: `retrospective_comparison` y `non_intervention` no tenian lector, y el unico que existia --el del encuadre-- pedia
#: una clave de contexto (`framing_responses`) que ningun modulo de produccion entregaba, de modo que `framing_use`
#: salia vacio en **todo** encuentro aunque la casilla hubiera escrito. Esta version no anade ninguna casilla, ninguna
#: pregunta y ningun campo al encuentro: lee los campos que las tres capturas **ya** escriben, cada uno en su ranura,
#: con su procedencia y con el minuto en que se escribio. Es una **sucesora** y no una correccion: las
#: representaciones `CT-4` siguen donde estan, byte por byte, y una lectura con este codigo produce una fila nueva
#: ligada a los mismos eventos.
VERSION = "CT-5"
SCHEMA = "clinical_management_trace_v1"
RECORD_TYPE = "CLINICAL_MANAGEMENT_TRACE"

# -- provenance, the same words the development trace already uses -------------------------------------------------
OBSERVED, AUTHORED, MODEL_DERIVED, RESIDENT_EXPRESSED, UNKNOWN = (
    "OBSERVED", "AUTHORED", "MODEL_DERIVED", "RESIDENT_EXPRESSED", "UNKNOWN")
PROVENANCE = (OBSERVED, AUTHORED, MODEL_DERIVED, RESIDENT_EXPRESSED, UNKNOWN)
NOT_EXPRESSED = "NOT_EXPRESSED"
NOT_RECORDED = "NOT_RECORDED"

#: The reasoning slots of the record, as the encounter writes them. ``expected_effect`` is the resident's OWN
#: expectation and is never mixed with what a model would expect (that one lives under ``expected_by_model``).
RESIDENT_SLOTS = tuple(slots.SLOTS)
PRIORITY_SLOT = "management_priority"
EXPECTATION_SLOT = "expected_effect"
REASSESSMENT_SLOT = "reassessment_target"

#: What the encounter calls a turn that did or did not run. Read as given; never rewritten.
EXECUTED, NOT_EXECUTED = "executed", "not_executed"

#: What a resident could see. The list is NOT this module's: it is the one the encounter itself persists into every
#: Management-Trace event (``trace_phase0._VISIBLE``), read from there on purpose. A second copy would drift, and a
#: record that read the raw observable would both show fields the encounter hides (``extremities``) and miss fields
#: it shows (the derived mean pressure, the temperature, the glucose, the respiratory support).
def _visible_fields() -> tuple:
    import trace_phase0
    return tuple(trace_phase0._VISIBLE)


#: Where the text of a step came from, in the words the development trace already uses. A scripted development path
#: is AUTHORED -- nobody typed it -- and only the page's own record is the resident's.
SCRIPTED_TEXT, PAGE_TEXT = "SCRIPTED_DEVELOPMENT_PATH", "PAGE_MANAGEMENT_TRACE"

#: Words a MODEL-DERIVED reading may never contain, whatever profile is declared. A profile adds READINGS; the one
#: thing it must not be able to do is assess, score or name a criterion, and that is not left to the profile's own
#: honesty (FD-CT-03). The resident's words are never checked: they are theirs.
FORBIDDEN_MODEL_CLAIMS = ("score", "grade", "milestone", "competenc", "satisfactory", "unsatisfactory",
                          "should have", "failed to", "inappropriate", "incorrect", "correctly", "pgy",
                          "below expectation", "meets expectation", "entrustab", "proficien")


def canonical(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False, default=str)


def digest(value: Any) -> str:
    return hashlib.sha256(canonical(value).encode("ascii")).hexdigest()


def field(value: Any, provenance: str, source: str | None = None) -> dict:
    """One value with where it comes from. The pair travels together or not at all."""
    if provenance not in PROVENANCE:
        raise ValueError(f"unknown provenance {provenance!r}")
    out = {"value": value, "provenance": provenance}
    if source:
        out["source"] = source
    return out


def _plain(value: Any) -> Any:
    """A plain, writable copy: a record file holds no frozen mapping and no tuple."""
    if isinstance(value, Mapping):
        return {str(key): _plain(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_plain(item) for item in value]
    if isinstance(value, (set, frozenset)):
        return sorted((_plain(item) for item in value), key=canonical)    # a set has no order; a record needs one
    return value


def _int(value: Any, default: Any = None) -> Any:
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


# -- the profile: a specialty may add readings, and nothing else ---------------------------------------------------
@dataclass(frozen=True)
class Profile:
    """What a specialty adds to a trace. Every part is optional and every part is a READING, never a judgment.

    ``expected_effects`` maps an order class to the one sentence the declared model stands behind. ``state_reading``
    turns an observable into a phrase. ``forbidden_claims`` are words this specialty's readings must never contain
    (``claim_problems`` enforces them). Nothing here can assess, score or name a criterion: a profile that tried
    would still only produce text under ``MODEL_DERIVED`` provenance, which the curricular layer never reads as a
    judgment.
    """

    id: str
    expected_effects: Mapping[str, str] = _dataclass_field(default_factory=dict)
    key_of: Callable[[Mapping], str | None] | None = None
    state_reading: Callable[[Mapping], str] | None = None
    forbidden_claims: Sequence[str] = ()

    def effect_of(self, order: Mapping | str) -> str | None:
        """The sentence this specialty's model stands behind for that order, or None.

        An order falls under its ledger ``class`` unless the profile supplies ``key_of``: a model that represents
        starting and stopping an infusion differently needs the ledger's own record of which it was, and nothing
        here derives it. ``key_of`` reads the ledger entry; it never reads the resident."""
        if isinstance(order, Mapping):
            key = (self.key_of(order) if self.key_of is not None else None) or order.get("class")
        else:
            key = order
        return dict(self.expected_effects).get(str(key or "")) or None

    def read_state(self, visible: Mapping | None) -> str | None:
        if self.state_reading is None or not visible:
            return None
        return self.state_reading(dict(visible)) or None


#: The default: no specialty, no reading. A trace built without a profile carries no ``MODEL_DERIVED`` value at all.
NO_PROFILE = Profile(id="NONE")


# -- reading one recorded turn -------------------------------------------------------------------------------------
def _visible(event: Mapping) -> dict:
    """What the resident could see at the end of this turn, as the encounter recorded it."""
    snapshot = dict(event.get("observation_snapshot") or {})
    seen = dict(snapshot.get("visible") or {})
    if seen:
        return dict(seen)
    after = dict(dict(event.get("state_after") or {}).get("observable") or {})
    return {key: after[key] for key in _visible_fields() if key in after}


def _before(event: Mapping) -> dict:
    """The reading the turn STARTED from, through the same list of visible fields as the closing one. The raw
    observable is not that list: filtering it is what keeps the two readings comparable."""
    before = dict(dict(event.get("state_before") or {}).get("observable") or {})
    return {key: before[key] for key in _visible_fields() if key in before}


def _orders(event: Mapping) -> list:
    """Every order of the turn with its fate, as the ledger wrote it. An encounter without a ledger has none."""
    out = []
    for order in event.get("orders") or ():
        if not isinstance(order, Mapping):
            continue
        out.append({"order_id": order.get("order_id"), "order": order.get("canonical") or order.get("span"),
                    "class": order.get("class"), "fate": order.get("fate"),
                    "written_at_min": _int(order.get("written_at_min")), "executed_at_min": _int(order.get("executed_at_min")),
                    "timing": _plain(order.get("timing")) if order.get("timing") else None})
    return out


def _resident_slots(event: Mapping) -> dict:
    """What the resident expressed, slot by slot, with the slot's own provenance. Absence is NOT_EXPRESSED.

    The encounter keeps that provenance INSIDE the reasoning it recorded (``reasoning["slot_provenance"]``); an
    older record may keep it beside the reasoning instead. Where neither place records it the slot's origin is
    ``NOT_RECORDED``: it is never read as ``stated``, because "the resident stated it" is a claim about the
    resident and this record makes no claim the encounter did not. ``own_words`` is the one derived reading the
    curricular layer needs -- false exactly where the application composed the phrase -- and is null when the
    origin was not recorded.
    """
    reasoning = dict(event.get("reasoning") or {})
    recorded = dict(reasoning.get("slot_provenance") or event.get("reasoning_provenance") or {})
    # An encounter that recorded NO reasoning at all did not record whether the resident expressed any: saying "they
    # did not say it" would be a claim about the person that the record cannot support (FD-CT-05).
    if "reasoning" not in event:
        return {name: {"value": NOT_RECORDED, "provenance": UNKNOWN, "how": None, "how_label": None,
                       "own_words": None} for name in RESIDENT_SLOTS}
    out = {}
    for name in RESIDENT_SLOTS:
        text = reasoning.get(name)
        if isinstance(text, str) and text.strip():
            how = recorded.get(name)
            how = how if how in slots.ORDER else NOT_RECORDED
            out[name] = {"value": text.strip(), "provenance": RESIDENT_EXPRESSED, "how": how,
                         "how_label": slots.LABELS.get(how) if how in slots.ORDER else NOT_RECORDED,
                         "own_words": None if how == NOT_RECORDED else how != slots.COMPOSED}
        else:
            out[name] = {"value": NOT_EXPRESSED, "provenance": RESIDENT_EXPRESSED, "how": None,
                         "how_label": None, "own_words": None}
    return out


def _events_of(event: Mapping) -> list:
    """Every event of the course this turn produced, with the provenance the encounter attributed to it."""
    out = []
    for item in event.get("events") or ():
        if not isinstance(item, Mapping):
            continue
        out.append({"kind": item.get("kind"), "minute": _int(item.get("minute")),
                    "label": item.get("label"), "source": item.get("source") or item.get("provenance"),
                    "follows_orders": _plain(item.get("follows_orders") or item.get("orders") or [])})
    return out


def _not_comparable(before: Mapping, after: Mapping) -> list:
    """Fields one reading has and the other does not. A direction needs two values, so these are reported instead
    of dropped: the derived mean pressure, for one, is absent from the opening reading of a first turn."""
    return [{"field": key, "in_the_opening_reading": key in before, "in_the_closing_reading": key in after}
            for key in sorted(set(before) ^ set(after))]


def _changes(before: Mapping, after: Mapping) -> list:
    """What moved between the two readings of this turn: the field, both values and the DIRECTION. No threshold,
    no label, no judgment -- a direction is what the record itself can support."""
    found = []
    for key in sorted(set(before) & set(after)):
        first, second = before.get(key), after.get(key)
        if isinstance(first, bool) or isinstance(second, bool) or not isinstance(first, (int, float)) or not isinstance(second, (int, float)):
            if first != second:
                found.append({"field": key, "from": first, "to": second, "direction": "changed"})
            continue
        if abs(float(second) - float(first)) < 1e-9:
            continue
        found.append({"field": key, "from": first, "to": second,
                      "direction": "rose" if second > first else "fell"})
    return found


# -- las tres capturas del encuentro, leidas donde el encuentro las escribe (CT-5) ---------------------------------
#: Lo que una captura SUSTITUYE, dicho dentro del registro y no solo en el modulo de la captura.
#: `retrospective_capture` lo declara con todas sus letras: «donde hay captura, la lectura parasita queda
#: **sustituida** y viaja declarada como sustituida, no sumada». La lectura parasita es la que
#: `test_reasoning_evidence.DIMENSIONS` hace de las piezas «que observa» y «como lo interpreta» desde las casillas de
#: la decision SIGUIENTE (`AT_A_LATER_DECISION`). Este registro no manda sobre esa capa; lo que si puede hacer, y hace
#: aqui, es decir en el propio paso que esas palabras existen, de que momento son y que vienen con su minuto, para que
#: leerlas de otro paso sea una decision visible y no un descuido.
SUBSTITUTES_A_LATER_DECISION = ("THE_RESIDENTS_OWN_WORDS_ABOUT_WHAT_THEY_SAW_STAND_IN_PLACE_OF_READING_IT_FROM_THE_"
                                "BOXES_OF_A_LATER_DECISION")

#: Lo que la AUSENCIA de una captura significa, dicho una vez y sin suavizarlo. El registro **no puede** distinguir
#: una casilla que no se ofrecio (la compuerta cerrada, que es lo normal) de una que se ofrecio y se dejo en blanco:
#: en los dos casos el evento no lleva la clave. Decir «el residente no lo dijo» seria una afirmacion sobre la
#: persona que el registro no puede sostener, asi que la ausencia es `UNKNOWN` y esta frase dice por que.
CAPTURE_ABSENCE = ("the encounter carries no capture here. It does NOT distinguish a box that was never offered --the "
                   "gate is off by default-- from one that was offered and left blank, so it is read as UNKNOWN and "
                   "never as an omission, a shortcoming or absent conduct.")


def _capture_words(escrito: Mapping, key: str = "text") -> tuple:
    """Las palabras de una captura y como viajan: el texto tal cual, su procedencia declarada y si son suyas.

    El `how` sale de la propia captura (`provenance`) y se comprueba contra `reasoning_provenance.ORDER`, que es el
    mismo vocabulario con el que el registro ya lee las seis ranuras: una captura no estrena una septima palabra.
    Una captura nunca la compone la aplicacion, asi que `own_words` es cierto siempre que haya palabras.
    """
    palabras = str(escrito.get(key) or "").strip() or None
    how = escrito.get("provenance")
    how = how if how in slots.ORDER else NOT_RECORDED
    return palabras, how


def _capture_field(palabras, how, fuente: str) -> dict:
    """Una ranura de captura, con la misma forma que una ranura del razonamiento: valor, procedencia, origen."""
    if palabras is None:
        return {"value": None, "provenance": UNKNOWN, "how": None, "how_label": None, "own_words": None}
    return {"value": palabras, "provenance": RESIDENT_EXPRESSED, "source": fuente, "how": how,
            "how_label": slots.LABELS.get(how) if how in slots.ORDER else NOT_RECORDED,
            "own_words": True}


def _observed_by_resident(event: Mapping) -> dict:
    """La pieza 6 y la 7 del mandato: QUE VIO el residente despues de su orden y COMO lo compara con lo que esperaba.

    POR QUE ESTA APARTE DE ``observed``. `observed.*` lleva lo que el ENCUENTRO produjo, con procedencia `OBSERVED`:
    que algo cambiara no es que el residente lo viera. Esto lleva lo que el residente escribio sobre eso, con la suya.
    Es la misma pareja que el registro ya mantiene entre `expected_by_resident` y `expected_by_model`, y por eso se
    nombra igual: nadie puede confundir una con otra leyendo el nombre.

    NO ANADE NINGUNA PREGUNTA. La casilla ya existe (`retrospective_capture`, compuerta apagada por omision) y ya
    escribe esto en el propio evento del turno. Lo que faltaba era el lector, y un lector nuevo es una VERSION nueva
    del registro (FD-RECORD-01..04): por eso esta version es `CT-5` y las anteriores siguen byte por byte.

    EL MINUTO IMPORTA Y VIAJA. Estas palabras se escribieron con la respuesta ya delante, no al decidir, y el registro
    lo dice en tres campos distintos --el minuto de la decision de la que hablan, el de la respuesta y el minuto en
    que se escribieron-- para que ninguna lectura las presente como el razonamiento que mostro al decidir.
    """
    escrito = dict(event.get(retrospective_capture.KEY) or {})
    palabras, how = _capture_words(escrito)
    presente = palabras is not None
    return {
        "words": _capture_field(palabras, how, "retrospective capture"),
        "written_at_min": field(_int(escrito.get("written_at_min")) if presente else None,
                                OBSERVED if presente else UNKNOWN, "retrospective capture" if presente else None),
        "about_decision": field(_int(escrito.get("about_decision")) if presente else None,
                                OBSERVED if presente else UNKNOWN, "retrospective capture" if presente else None),
        "about_step": field(_int(escrito.get("step")) if presente else None,
                            OBSERVED if presente else UNKNOWN, "retrospective capture" if presente else None),
        # que pregunta tenia delante, nunca una clasificacion de lo que contesto
        "answers": field(str(escrito.get("question")) if presente and escrito.get("question") else None,
                         AUTHORED if presente and escrito.get("question") else UNKNOWN,
                         "retrospective capture" if presente else None),
        "stands_in_place_of": field(SUBSTITUTES_A_LATER_DECISION if presente else None,
                                    AUTHORED if presente else UNKNOWN, "capture contract" if presente else None),
    }


def _non_intervention(event: Mapping) -> dict:
    """La pieza 8 cuando lo que el residente decidio fue NO intervenir: sus palabras sobre un turno sin ninguna orden.

    POR QUE NO SE DERIVA DE LA AUSENCIA DE ORDENES. Que un turno no lleve orden es un hecho del libro de ordenes y
    esta aqui con procedencia `OBSERVED`; que haya sido una DECISION son palabras del residente y estan aparte, con la
    suya. Juntarlas haria que un turno en blanco se leyera como una decision que nadie declaro, que es exactamente lo
    contrario de lo que el registro hace con una ausencia.

    LA OCASION SE DECLARA Y NO SE RECONSTRUYE. Un turno sin orden que movio el reloj se nombra como lo que es --los
    dos hechos los miden las funciones del propio modulo de la captura, no una regla copiada aqui-- y la frase dice
    que eso NO es una oportunidad de observacion declarada ni un hallazgo sobre nadie. Hoy, ademas, **ninguna pantalla
    dibuja esta casilla**: el modulo existe, su compuerta esta apagada y la aplicacion no la ofrece, de modo que el
    campo rinde `UNKNOWN` en todo encuentro real hasta que una decision docente cablee la pagina.
    """
    escrito = dict(event.get(non_intervention_capture.KEY) or {})
    palabras, how = _capture_words(escrito)
    presente = palabras is not None
    sin_orden = non_intervention_capture.ordered_nothing(event) and non_intervention_capture.clock_moved(event)
    return {
        "words": _capture_field(palabras, how, "non-intervention capture"),
        "written_at_min": field(_int(escrito.get("written_at_min")) if presente else None,
                                OBSERVED if presente else UNKNOWN, "non-intervention capture" if presente else None),
        "answers": field(str(escrito.get("question")) if presente and escrito.get("question") else None,
                         AUTHORED if presente and escrito.get("question") else UNKNOWN,
                         "non-intervention capture" if presente else None),
        # el hecho estructural, que es del libro de ordenes y del reloj, nunca de nadie
        "the_turn_carried_no_order_and_the_clock_moved": field(
            bool(sin_orden), OBSERVED, "order ledger and clock"),
        "is_not": field("A_DECLARED_OBSERVATION_OPPORTUNITY_AND_NOT_A_FINDING_ABOUT_THE_RESIDENT", AUTHORED,
                        "capture contract"),
    }


def _framing_use(event: Mapping, responses: Mapping | None, decision_minute: Any) -> dict:
    """Lo que el residente HIZO con el encuadre que el encuentro le entregó, en sus propias palabras.

    POR QUÉ ESTÁ APARTE DE ``context``. El mandato del 2026-12-28 lo pide con esas palabras: «separa la información
    entregada de la forma en que el residente la utiliza». `context` lleva el material —la interpretación de otro
    clínico, los casos que esta persona vio antes— con procedencia `AUTHORED`, porque no es suyo. Esto lleva su
    respuesta, con procedencia de lo que **dijo**, porque sí lo es. Son dos ranuras y no hay ninguna ruta que las
    junte: juntarlas sería dar por observado un razonamiento desde un texto que el residente no escribió.

    NO AÑADE NINGUNA PREGUNTA. Lo que llega aquí ya lo capturaba `framing_capture` en la página del encuentro; lo que
    faltaba era que el registro lo leyera. Un encuentro que no ofreció la casilla, o en el que nadie la contestó,
    rinde `UNKNOWN`, que **no** es una omisión del residente: es que no hubo oportunidad.

    DE DÓNDE LO LEE, Y POR QUÉ DE DOS SITIOS (`CT-5`, 2026-12-30). `framing_capture.record` escribe en el **estado**
    del encuentro, no en el evento del turno, porque la respuesta es de todo el encuentro y no de un turno: por eso
    el lector admite el puente de contexto (`context['framing_responses']`), que es lo que la pantalla real arma
    desde el estado que el intento ya guarda. Admite además la clave en el **propio evento**, que es donde un turno
    la llevaría si alguna vez se escribiera ahí, y dice cuál de los dos la trajo. Hasta `CT-4` sólo existía el
    puente y **ningún módulo de producción lo entregaba**, así que esta ranura salía vacía en todo encuentro
    (`TD-837`).

    EL MINUTO DE LA RESPUESTA SE COMPARA CON EL DE LA DECISIÓN. La misma respuesta aparece en cada paso, igual que el
    material del encuadre, porque es del encuentro entero; pero un paso cuyo minuto de decisión es ANTERIOR al minuto
    en que se escribió no la tuvo delante, y el registro lo dice en un campo propio. Sin él, unas palabras escritas en
    el minuto 40 se leerían, paso por paso, como si las hubiera dicho en el minuto 0.
    """
    del_evento = dict(dict(event or {}).get(framing_capture.KEY) or {})
    escrito = del_evento or dict(responses or {})
    fuente = "framing capture (event)" if del_evento else "framing capture (encounter state)"
    salida = {}
    for elemento in ("HANDOVER_IMPRESSION", "RECENT_CASE_CONTEXT"):
        dicho = dict(escrito.get(elemento) or {})
        palabras, how = _capture_words(dicho, "words")
        presente = palabras is not None
        minuto = _int(dicho.get("written_at_minute")) if presente else None
        # 2026-12-29, DEFECTO REPARADO (`FD-GREEN-12`): aquí decía `STATED`, que **no existe en este módulo** --su
        # vocabulario de procedencia es `PROVENANCE`, y la palabra para lo que el residente escribió o contestó es
        # `RESIDENT_EXPRESSED`--. La consecuencia no era un número: la ÚNICA rama que puede llevar las palabras del
        # residente levantaba `NameError` y tumbaba el lector entero, de modo que el registro sólo se podía leer
        # mientras nadie contestara la casilla. Ninguna representación sellada cambia: ninguna llegó a esta rama.
        salida[elemento.lower()] = {
            "words": _capture_field(palabras, how, fuente),
            "written_at_min": field(minuto, OBSERVED if presente else UNKNOWN, fuente if presente else None),
            # qué contesta, nunca el texto de lo que contesta: el material vive en `context`
            "answers": field(elemento if presente else None, AUTHORED if presente else UNKNOWN,
                             fuente if presente else None),
            # si este paso ya tenía esas palabras delante, o si se escribieron después de que decidiera
            "written_after_this_decision": field(
                (minuto > int(decision_minute)) if (presente and minuto is not None and decision_minute is not None)
                else None,
                OBSERVED if (presente and minuto is not None and decision_minute is not None) else UNKNOWN,
                "clock" if (presente and minuto is not None and decision_minute is not None) else None),
        }
    return salida


def _context(context: Mapping | None) -> dict:
    """The clinical CONTEXT the encounter brought to every decision, read as given and never merged.

    Two things live here, and they are here because the encounter CARRIED them, not because a curriculum asked for
    them: the handover another clinician gave at arrival, and what this person saw before (the recent-case context).
    The trace stays independent of specialty and curriculum (FD-MANDATE-06): it records the context, and a curricular
    layer may read it as evidence of a behaviour without this record naming any behaviour.

    THE HANDOVER TRAVELS IN TWO FIELDS AND IS NEVER JOINED. ``interpretation`` is what the other clinician CONCLUDED;
    ``observations`` are the findings it rests on. Joining them is exactly the defect a handover behaviour looks for,
    so this reader takes each from its own key and has no path that merges them: a caller that hands a single blob
    gets an interpretation with no observations, which is what it gave.
    """
    data = dict(context or {})
    handover = dict(data.get("handover") or {})
    recent = data.get("recent_cases")
    return {
        "handover": {
            "interpretation": field(_plain(handover.get("interpretation")) if handover.get("interpretation") is not None else None,
                                    AUTHORED if handover.get("interpretation") is not None else UNKNOWN,
                                    "handover at arrival" if handover.get("interpretation") is not None else None),
            "observations": field(_plain(handover.get("observations")) if handover.get("observations") is not None else None,
                                  AUTHORED if handover.get("observations") is not None else UNKNOWN,
                                  "handover at arrival" if handover.get("observations") is not None else None),
            "from_whom": field(_plain(handover.get("from_whom")) if handover.get("from_whom") is not None else None,
                               AUTHORED if handover.get("from_whom") is not None else UNKNOWN,
                               "handover at arrival" if handover.get("from_whom") is not None else None),
            "minutes_before_arrival": field(_int(handover.get("minutes_before_arrival"), None) if handover.get("minutes_before_arrival") is not None else None,
                                            AUTHORED if handover.get("minutes_before_arrival") is not None else UNKNOWN,
                                            "handover at arrival" if handover.get("minutes_before_arrival") is not None else None),
        },
        "recent_cases": field(_plain(recent) if recent is not None else None,
                              AUTHORED if recent is not None else UNKNOWN,
                              "recent-case context" if recent is not None else None),
    }


def _step(event: Mapping, number: int, profile: Profile, previous: Mapping | None = None,
          context: Mapping | None = None) -> dict:
    before, after = _before(event), _visible(event)
    before_source = "state_before.observable, through the encounter's own list of visible fields"
    # The reading the resident actually had when this turn opened is the previous turn's own closing reading, when
    # the clock says they are the same minute: it is the screen they were looking at. It is PREFERRED over the raw
    # observable because it is the same structure as the closing reading of this turn -- otherwise a field the
    # encounter derives for the screen (the mean pressure) could never be compared with itself.
    if previous is not None and _int(event.get("decision_time_min")) is not None \
            and _int(event.get("decision_time_min")) == _int(previous.get("response_time_min")) and _visible(previous):
        before, before_source = _visible(previous), "previous turn's observation_snapshot (same minute)"
    snapshot = dict(event.get("observation_snapshot") or {})
    submission = dict(event.get("submission") or {})
    orders = _orders(event)
    resident = _resident_slots(event)
    decision_minute = _int(event.get("decision_time_min"), None)
    response_minute = _int(event.get("response_time_min"), None)
    # An encounter that recorded neither word says nothing about execution: it is NOT read as "not executed",
    # which is a conduct, and other readers of this repository read the same absence the opposite way.
    if event.get("execution_status"):
        status, status_provenance = str(event["execution_status"]), OBSERVED
    elif event.get("executed") is not None:
        status, status_provenance = (EXECUTED if event.get("executed") else NOT_EXECUTED), OBSERVED
    else:
        status, status_provenance = None, UNKNOWN
    # WHO wrote the text of this step. Only the page's own record is the resident's: a scripted development path is
    # AUTHORED, because nobody typed it, and that is the same rule the ratified GI trace applies.
    written = str(event.get("learner_input") or event.get("text") or "") or None
    source_of_text = event.get("text_source")
    if written is None:
        text_provenance, text_source = UNKNOWN, "submission"
    elif source_of_text == PAGE_TEXT or event.get("learner_input") or submission:
        text_provenance, text_source = RESIDENT_EXPRESSED, "submission"
    else:
        text_provenance, text_source = AUTHORED, ("scripted step" if source_of_text == SCRIPTED_TEXT
                                                  else "no page submission is recorded for this text")
    # Every executed order of the turn, read through the declared profile and nothing else. Two orders of the same
    # class carry the same sentence once; an order the profile represents nothing for simply has none.
    expected_by_model, seen = [], set()
    for order in orders:
        if order.get("fate") != "EXECUTED":
            continue
        effect = profile.effect_of(order)
        if effect and (order.get("class"), effect) not in seen:
            seen.add((order.get("class"), effect))
            expected_by_model.append({"order_class": order.get("class"), "order": order.get("order"), "effect": effect})
    reading = profile.read_state(after)
    step = {
        "n": number,
        "decision_minute": field(decision_minute, OBSERVED if decision_minute is not None else UNKNOWN, "clock"),
        "response_minute": field(response_minute, OBSERVED if response_minute is not None else UNKNOWN, "clock"),
        "advance_minutes": field((response_minute - decision_minute) if None not in (decision_minute, response_minute) else None,
                                 OBSERVED if None not in (decision_minute, response_minute) else UNKNOWN, "clock"),
        # 1. the state the turn started from, and 8. the one it ended in
        "state_before": field(before or None, OBSERVED if before else UNKNOWN, before_source),
        "state_after": field(after or None, OBSERVED if after else UNKNOWN, "observation_snapshot.visible"),
        # 2. what the resident could consult at that moment. The reading that CLOSES the turn is not what they had
        # when they decided: it is what the clock then produced, and the next decision is the one that consults it.
        "available_information": {
            "visible_at_the_decision": field(before or None, OBSERVED if before else UNKNOWN, before_source),
            "visible_after_the_turn": field(after or None, OBSERVED if after else UNKNOWN, "observation_snapshot.visible"),
            "results_pending": field(_plain(event.get("results_pending")) if event.get("results_pending") is not None else None,
                                     OBSERVED if event.get("results_pending") is not None else UNKNOWN, "results_pending"),
            "static_results_reported": field(_plain(snapshot.get("static_results_reported")) if snapshot else None,
                                             OBSERVED if snapshot else UNKNOWN, "observation_snapshot"),
            "inconsistencies": field(_plain(snapshot.get("inconsistencies")) if snapshot else None,
                                     OBSERVED if snapshot else UNKNOWN, "observation_snapshot"),
        },
        # 2b. the context the encounter BROUGHT to this decision: the handover and what this person saw before. It is
        # beside the screen, never inside it: another clinician's interpretation is not an observation of this patient.
        "context": _context(context),
        # 2c. lo que el residente HIZO con ese contexto, en sus palabras y bajo su propia procedencia. Aparte del
        # material, siempre: el material es de otro, la respuesta es suya.
        "framing_use": _framing_use(event, (context or {}).get("framing_responses"), decision_minute),
        # 2d. lo que el residente dijo QUE VIO tras su orden, y lo que dijo de un turno sin ninguna orden. Las dos
        # son palabras suyas, de un momento declarado, y ninguna se deriva de lo que el encuentro produjo.
        "observed_by_resident": _observed_by_resident(event),
        "non_intervention": _non_intervention(event),
        # 3. the priority the resident expressed, and every other slot beside it
        "priority": resident[PRIORITY_SLOT],
        "reasoning": {name: resident[name] for name in RESIDENT_SLOTS if name != PRIORITY_SLOT},
        # 4. what was decided and what became of it
        "action": {
            "text": field(written, text_provenance, text_source),
            # WHERE that text came from: an order typed on the page, or a guided form the page asked for after the
            # order was held. The record keeps the text as the encounter wrote it and says which it was.
            "submission": field({"entry_point": submission.get("entry_point"), "id": submission.get("id"),
                                 "written_at_min": _int(submission.get("written_at_min"))} if submission else None,
                                OBSERVED if submission else UNKNOWN, "submission"),
            "interpreted": field(_plain(event.get("interpreted_action")) if event.get("interpreted_action") is not None else None,
                                 OBSERVED if event.get("interpreted_action") is not None else UNKNOWN, "reader"),
            "orders": field(orders or None, OBSERVED if orders else UNKNOWN, "order ledger"),
            "execution_status": field(status, status_provenance, "order ledger"),
        },
        # 5. the two expectations, never mixed
        "expected_by_resident": resident[EXPECTATION_SLOT],
        "expected_by_model": field(expected_by_model or None, MODEL_DERIVED if expected_by_model else UNKNOWN,
                                   f"profile:{profile.id}" if expected_by_model else None),
        # 6. what the encounter then produced
        "observed": {
            "events": field(_events_of(event) or None, OBSERVED if _events_of(event) else UNKNOWN, "course events"),
            "changes": field(_changes(before, after) or None, OBSERVED if (before and after) else UNKNOWN,
                             f"{before_source} vs observation_snapshot"),
            "not_comparable": field(_not_comparable(before, after) or None,
                                    OBSERVED if (before and after) else UNKNOWN,
                                    f"{before_source} vs observation_snapshot"),
            "reading": field(reading, MODEL_DERIVED if reading else UNKNOWN, f"profile:{profile.id}" if reading else None),
        },
        # 7. the reassessment the resident named, and the time words the encounter applied
        "reassessment": {
            "resident": resident[REASSESSMENT_SLOT],
            "timing": field(_plain(event.get("time_semantics")) if event.get("time_semantics") else None,
                            OBSERVED if event.get("time_semantics") else UNKNOWN, "time semantics"),
        },
        # where the SIMULATOR decided, so that no conduct is read from it
        "limitations": field(_plain(event.get("limitations")) if event.get("limitations") is not None else None,
                             OBSERVED if event.get("limitations") is not None else UNKNOWN, "trace_phase0.limitations"),
        "versions": field(_plain(event.get("versions")) if event.get("versions") else None,
                          OBSERVED if event.get("versions") else UNKNOWN, "trace_phase0.versions"),
    }
    step["links"] = {
        "follows_step": number - 1 if number > 1 else None,
        "orders_of_this_step": [order["order_id"] for order in orders if order.get("order_id")],
        "events_follow_orders": sorted({str(ref) for item in _events_of(event) for ref in item["follows_orders"] or []}),
    }
    return step


# -- the record ----------------------------------------------------------------------------------------------------
def read(events: Sequence[Mapping], *, encounter: Mapping | None = None, arrival: Mapping | None = None,
         profile: Profile | None = None, context: Mapping | None = None) -> dict:
    """The deterministic trace of one encounter, from its recorded events and nothing else.

    ``events`` are the encounter's own Management Trace turns (``management_trace_v1``, with or without its Phase-0
    extensions: an older encounter simply yields ``UNKNOWN`` where the extensions would be). ``encounter`` and
    ``arrival`` are whatever identifiers the caller already holds, recorded as given and never invented. ``context``
    is the clinical context the encounter BROUGHT -- a handover (interpretation and observations in separate fields)
    and the recent-case context -- read as given; an encounter that carried none yields ``UNKNOWN`` there. Its
    ``framing_responses`` key, if present, carries what the RESIDENT made of that context, and lands in a separate
    slot of every step (``framing_use``): the material and the use of it never share a field.
    """
    profile = profile or NO_PROFILE
    turns = [item for item in (events or ()) if isinstance(item, Mapping)]
    steps = [_step(event, number, profile, turns[number - 2] if number > 1 else None, context)
             for number, event in enumerate(turns, start=1)]
    minutes = [step["response_minute"]["value"] for step in steps if step["response_minute"]["value"] is not None]
    body = {
        "record_type": RECORD_TYPE, "schema": SCHEMA, "version": VERSION,
        "encounter": {
            "declared": field(_plain(encounter) if encounter else None, AUTHORED if encounter else UNKNOWN, "caller"),
            "arrival": field(_plain(arrival) if arrival else None, AUTHORED if arrival else UNKNOWN, "case"),
            "turns": field(len(steps), OBSERVED, "management trace"),
            # WHICH events this record was computed from. It is what binds the representation to the encounter's
            # own evidence: a later reader can recompute it from the stored events and see that they are the same
            # ones, and no change of this code can make a record claim other evidence than the one it read.
            "events_digest": field(digest(_plain(turns)), OBSERVED, "management trace"),
            # Entries that are not records of a turn are not read -- and not swallowed: a record that says "two
            # turns" where the encounter stored three would be a lie of omission.
            "entries_that_are_not_turns": field(len(list(events or ())) - len(turns), OBSERVED, "management trace"),
            "last_minute": field(max(minutes) if minutes else None, OBSERVED if minutes else UNKNOWN, "clock"),
            "profile": field(profile.id, AUTHORED, "profile"),
        },
        "steps": steps,
        "absences": {
            NOT_EXPRESSED: "the resident did not express it. It is not an omission and not a failure.",
            UNKNOWN: "the runtime did not record it (an older encounter, or a field that did not exist yet).",
            NOT_RECORDED: "the encounter recorded no value here at all (and, for a reasoning slot, did not "
                          "record where it came from). It is not read as stated and not read as absent conduct.",
            "limitations": "the simulator, not the resident, decided what happened: no conduct is read from it.",
        },
        # The three capture slots, said once: WHERE each lives, and what an empty one means. It is deliberately NOT a
        # fourth absence -- an empty capture is UNKNOWN, like any other field the runtime did not record -- and it is
        # here, in the legend, and never inside a step: a fixed sentence about absence has no business travelling in
        # the DATA of a record, where a reader could take it for something the encounter said about this resident.
        "capture_legend": {
            "observed_by_resident": "what the resident said they SAW after their order, in their own words.",
            "non_intervention": "what the resident said about a turn in which they ordered nothing.",
            "framing_use": "what the resident said they made of the framing the encounter handed them.",
            "an empty capture": CAPTURE_ABSENCE,
            "what they are not": ("None of the three is a declared observation opportunity, a score, an assessment "
                                  "or a finding about the resident. A full box does not demonstrate a competency, "
                                  "and an empty one does not demonstrate its absence."),
        },
        "provenance_legend": {
            OBSERVED: "produced by the runtime of this encounter",
            RESIDENT_EXPRESSED: "what the resident typed or answered",
            AUTHORED: "written before the encounter: the case's arrival, or a scripted step nobody typed",
            MODEL_DERIVED: "a fixed reading the declared profile supplies",
            UNKNOWN: "the runtime did not say",
        },
        "how_legend": dict(slots.LABELS, **{NOT_RECORDED: "the encounter did not record where this slot came "
                                                          "from; it is NOT read as stated"}),
        "what_it_is_not": ("This record names no competency, milestone, training stage or objective, and says of no "
                           "conduct that it was right or wrong. A criterion is read onto it by a curricular layer "
                           "that never writes it."),
    }
    body["trace_digest"] = digest(body)
    return body


# -- checks ----------------------------------------------------------------------------------------------------------
def _walk(value: Any, path: str = "") -> list:
    """Every provenance-carrying field of a record, with its path."""
    found = []
    if isinstance(value, Mapping):
        if set(value) >= {"value", "provenance"}:
            found.append((path, value))
        for key, item in value.items():
            found += _walk(item, f"{path}.{key}" if path else str(key))
    elif isinstance(value, list):
        for index, item in enumerate(value):
            found += _walk(item, f"{path}[{index}]")
    return found


def claim_problems(trace: Mapping, profile: Profile | None = None) -> list:
    """Words a MODEL-DERIVED reading must never contain. The list is this MODULE's (``FORBIDDEN_MODEL_CLAIMS``)
    plus whatever the profile adds: a profile that wanted to judge cannot simply declare no forbidden word of its
    own. The resident's words are never checked -- they are theirs, and this record never censors them."""
    forbidden = sorted({*(word.lower() for word in FORBIDDEN_MODEL_CLAIMS),
                        *(str(word).lower() for word in (profile or NO_PROFILE).forbidden_claims)})
    found = []
    for path, item in _walk(trace):
        if item.get("provenance") != MODEL_DERIVED:
            continue                                      # only what the model says; never the resident's words
        text = canonical(item.get("value")).lower()
        found += [f"{path}: {word}" for word in forbidden if word in text]
    return found


def problems(trace: Mapping) -> list:
    """Why a record cannot be read. Empty means it can. Structural only: it judges no content. It NEVER raises:
    a malformed record is named, not thrown, because the curricular layer refuses to read on this answer alone."""
    try:
        return _problems(trace)
    except Exception as exc:                              # noqa: BLE001 -- a record that cannot even be walked
        return [f"the record cannot be read: {type(exc).__name__}: {exc}"]


def _problems(trace: Mapping) -> list:
    found = []
    if not isinstance(trace, Mapping):
        return ["the trace is not a record"]
    for key in ("record_type", "schema", "version", "encounter", "steps", "trace_digest"):
        if key not in trace:
            found.append(f"missing field: {key}")
    if found:
        return found
    if trace["record_type"] != RECORD_TYPE or trace["schema"] != SCHEMA:
        found.append("the record is not a clinical management trace")
    body = {key: value for key, value in trace.items() if key != "trace_digest"}
    if digest(body) != trace["trace_digest"]:
        found.append("the trace digest does not recompute: the record was edited")
    if not isinstance(trace["steps"], list) or any(not isinstance(step, Mapping) for step in trace["steps"]):
        return found + ["the steps are not a list of records"]
    numbers = [step.get("n") for step in trace["steps"]]
    if numbers != list(range(1, len(numbers) + 1)):
        found.append("the steps are not numbered in order")
    # The legends are part of the record: they are what tells a reader that an absence is not a failure. A record
    # that lost them is not readable, however well it is sealed.
    for key in ("absences", "provenance_legend", "how_legend", "capture_legend", "what_it_is_not"):
        if not trace.get(key):
            found.append(f"missing field: {key}")
    found += claim_problems(trace)                        # a judgment under MODEL_DERIVED makes a record unreadable
    for path, item in _walk(trace):
        if item.get("provenance") not in PROVENANCE:
            found.append(f"{path}: unknown provenance {item.get('provenance')!r}")
    for step in trace["steps"]:
        decision = step["decision_minute"]["value"]
        response = step["response_minute"]["value"]
        if None not in (decision, response) and response < decision:
            found.append(f"step {step['n']}: the response precedes the decision")
        # EVERY slot that is about the resident, not only the expectation: a model's sentence must never reach one.
        # ...y las ranuras de captura, que tambien llevan palabras del residente: una procedencia que no sea la suya
        # o un origen que el encuentro no tenga palabra para hacen el registro ilegible igual que en una ranura.
        capturas = [("observed_by_resident", (step.get("observed_by_resident") or {}).get("words")),
                    ("non_intervention", (step.get("non_intervention") or {}).get("words"))]
        capturas += [(f"framing_use.{name}", (part or {}).get("words"))
                     for name, part in (step.get("framing_use") or {}).items()]
        for name, part in [(PRIORITY_SLOT, step["priority"]), (EXPECTATION_SLOT, step["expected_by_resident"]),
                           (REASSESSMENT_SLOT, step["reassessment"]["resident"]),
                           *[(name, part) for name, part in step["reasoning"].items()],
                           *[(name, part) for name, part in capturas if isinstance(part, Mapping)]]:
            if part.get("provenance") not in (RESIDENT_EXPRESSED, UNKNOWN):
                found.append(f"step {step['n']}: {name} is not read as the resident's")
            if part.get("how") is not None and part["how"] not in (*slots.ORDER, NOT_RECORDED):
                found.append(f"step {step['n']}: {name} claims an origin the encounter has no word for")
        if step["expected_by_model"]["provenance"] not in (MODEL_DERIVED, UNKNOWN):
            found.append(f"step {step['n']}: the model's expectation is not read as the model's")
    return found


def representation(trace: Mapping) -> dict:
    """The identity of one representation of one encounter: WHAT it read, WHICH code read it, WHAT came out.

    These four values are the contract between a stored encounter and a stored reading of it. ``events_digest``
    names the evidence, ``version`` the code that read it, ``trace_digest`` the result. Two representations of the
    same encounter under different code share the first and differ in the last two, which is what makes a newer
    reading a SUCCESSOR of the older one instead of a correction of it.
    """
    encounter = dict(trace.get("encounter") or {})
    return {"schema": trace.get("schema"), "version": trace.get("version"),
            "events_digest": (encounter.get("events_digest") or {}).get("value"),
            "trace_digest": trace.get("trace_digest")}


def reads_the_same_events(trace: Mapping, events: Sequence[Mapping]) -> bool:
    """Whether this record was computed from THESE events, whatever code computed it. The question a store asks
    before showing a stored representation beside a stored encounter."""
    turns = [item for item in (events or ()) if isinstance(item, Mapping)]
    return (dict(trace.get("encounter") or {}).get("events_digest") or {}).get("value") == digest(_plain(turns))


def reproduces(trace: Mapping, events: Sequence[Mapping], **kwargs) -> bool:
    """The same events give the same record. The check a caller runs before trusting a stored trace."""
    return digest({key: value for key, value in read(events, **kwargs).items() if key != "trace_digest"}) == \
        digest({key: value for key, value in dict(trace).items() if key != "trace_digest"})


# -- reading it as text ------------------------------------------------------------------------------------------
#: The seven questions of one step, in the order a reader follows them. The label is the question; the value comes
#: from the record and nothing else, and a value the record does not carry is printed as the absence it is.
STEP_LINES = (
    ("State at the decision", "state_before"),
    ("Visible when they decided", "available_information.visible_at_the_decision"),
    ("Results still pending", "available_information.results_pending"),
    ("Priority expressed", "priority"),
    ("Working model expressed", "reasoning.problem_representation"),
    ("Action, as written", "action.text"),
    ("Written through", "action.submission"),
    ("Orders and their fate", "action.orders"),
    ("Expected by the resident", "expected_by_resident"),
    ("Expected by the model", "expected_by_model"),
    ("Observed response", "observed.changes"),
    ("Events of the course", "observed.events"),
    ("Reassessment named", "reassessment.resident"),
    ("What they said they saw after", "observed_by_resident.words"),
    ("What they said about ordering nothing", "non_intervention.words"),
    ("What they made of the handover", "framing_use.handover_impression.words"),
    ("What they made of the recent-case context", "framing_use.recent_case_context.words"),
    ("Where the simulator decided", "limitations"),
    ("State after", "state_after"),
)


def _field_at(step: Mapping, path: str) -> Mapping | None:
    value: Any = step
    for part in str(path).split("."):
        if not isinstance(value, Mapping) or part not in value:
            return None
        value = value[part]
    return value if isinstance(value, Mapping) and set(value) >= {"value", "provenance"} else None


def _as_text(value: Any) -> str:
    if value is None:
        return NOT_RECORDED
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        # An empty list is the encounter saying "none of these happened"; a missing value is it saying nothing.
        # Printing one token for both would put two different absences behind the same word.
        return "; ".join(_as_text(item) for item in value) if value else "none"
    if isinstance(value, Mapping):
        return ", ".join(f"{key} {_as_text(item)}" for key, item in sorted(value.items()) if item is not None)
    return str(value)


def render(trace: Mapping) -> str:
    """The record as text a person can read, with no language model and no curriculum.

    Every line is one field of the record, with its provenance in brackets and, for the resident's own slots, how
    it reached the record. Nothing is summarised, inferred or re-ordered: a reader who holds this text and the
    record sees the same thing, which is why a surface can show it without a model call.
    """
    encounter = dict(trace.get("encounter") or {})
    out = [f"{trace.get('record_type')} {trace.get('version')} · {trace.get('schema')}",
           f"encounter: {_as_text((encounter.get('declared') or {}).get('value'))}",
           f"turns: {_as_text((encounter.get('turns') or {}).get('value'))} · "
           f"last minute: {_as_text((encounter.get('last_minute') or {}).get('value'))} · "
           f"profile: {_as_text((encounter.get('profile') or {}).get('value'))}", ""]
    for step in trace.get("steps") or ():
        decision = _as_text((step.get("decision_minute") or {}).get("value"))
        response = _as_text((step.get("response_minute") or {}).get("value"))
        out.append(f"-- step {step.get('n')}: minute {decision} -> {response}")
        for label, path in STEP_LINES:
            item = _field_at(step, path)
            if item is None:
                out.append(f"   {label} [this record has no such field]")
                continue
            mark = f"[{item.get('provenance')}"
            if item.get("how"):
                mark += f", {item['how']}"
            mark += "]"
            text = _as_text(item.get("value"))
            # A field whose value runs over several lines keeps ONE label and one mark, and every line of it is
            # marked as part of that field: a line of the resident's text must never float free of its provenance,
            # and a phrase the application composed must never read as something they wrote.
            lines = text.split("\n")
            out.append(f"   {label} {mark}: {lines[0]}")
            out += [f"     | {line}" for line in lines[1:]]
        out.append("")
    out.append("What this is not: " + str(trace.get("what_it_is_not") or ""))
    return "\n".join(out)
