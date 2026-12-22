"""FD-ADAPT-01: la ADAPTACIÓN ante nueva información, medida como relación entre pasos CONSECUTIVOS y sobre material real.

QUÉ YA ESTABA MEDIDO, y no se rehace aquí. `test_reasoning_evidence` (FD-REASON-01) lee los siete eslabones del
encargo por CICLO: ancla un paso, liga todos los pasos posteriores que el reloj permite y devuelve, con sus cuatro
estados y sus cuatro clases de limitación, si había una expectativa escrita antes del resultado y si el registro
conserva palabras escritas después. `test_curricular_strategy_space_analysis.adaptation_series` dejó esbozada la
serie y `FD-CURR3-06` dejó declarado el hueco: la adaptación **no tiene campo**, porque es una relación ENTRE pasos.
Todo eso se importa y se usa; nada de eso se copia.

QUÉ AÑADE ESTE MÓDULO, que es lo que el encargo pide y ninguna capa anterior tiene:

1. **El par consecutivo como unidad.** Un ciclo liga el ancla con *todos* los pasos posteriores; el encargo pregunta
   por «pares consecutivos». Un par es (k, k+1) y nada más: si el residente no dijo nada en k+1 y sí en k+3, el par
   (k, k+1) no tiene lado retrospectivo, y decir lo contrario sería ensanchar la ventana hasta que algo entre.
2. **El MISMO indicador en los dos lados.** Que haya expectativa antes y palabras después no es todavía lo que el
   encargo cuenta: pide «una interpretación POSTERIOR **del mismo indicador**». Aquí se cruzan los dos lados por el
   léxico ya declarado (`mre.variables_named`) y se exige, además, que el encuentro HAYA MOVIDO ese indicador entre
   los dos minutos. Las tres condiciones se miden por separado y se reportan por separado.
3. **La adaptación como cruce**, no como suma: un cambio de decisión que CITA una respuesta observada y uno que no
   la cita son dos celdas distintas, y una continuación que la cita es una tercera. Ninguna celda está por encima de
   otra, y el cruce es lo que ninguna de las dos capas anteriores hacía: una medía el cambio de órdenes, la otra las
   palabras posteriores, y nadie las juntaba.
4. **El mecanismo de exteriorización que YA existe** (`app.REVIEW_RESPONSE_FIELDS`, el `decision_review` del
   intento): se lee campo por campo, con la pregunta que cada campo hace, porque el bloque entero viaja marcado
   `"retrospective": True` y **tres de sus cuatro preguntas no preguntan por lo que ya pasó**. Contar el bloque
   como evidencia retrospectiva es exactamente la confusión que el encargo prohíbe, y aquí la impide el código.
5. **El material real, con su número.** Cuántos pasos y cuántos pares consecutivos existen hoy, por fuente y sin
   sumarlos a ciegas, separando lo que es un encuentro con texto del residente de lo que es un camino guionado.

LA PROHIBICIÓN ES UNA COMPUERTA. «No utilices una declaración prospectiva como evidencia de que ocurrió una
comparación retrospectiva.» Toda pieza que este módulo cuenta como retrospectiva pasa por `as_retrospective`, que
**levanta** si la pieza es del lado prospectivo, si es del mismo paso ancla, si su minuto es anterior al minuto de
respuesta del ancla o si sus palabras no son nuevas en ese minuto (origen `carried`: son las de antes, readjuntadas).
`conflate` fabrica la confusión a propósito y `conflate_the_same_indicator` la fabrica en el caso peor, el del mismo
indicador en los dos lados, que es donde una lectura descuidada las fundiría.

LA AUSENCIA NO ES UNA FALTA. Cada eslabón que falta lleva una de las cuatro clases de limitación del encargo
(oportunidad ofrecida · diseño del caso · mecanismo de captura · interpretación del lenguaje), con su porqué medido,
por `mre.limitation`, y el estado es uno de los cuatro del repositorio. Ninguna salida dice «desempeño insuficiente».

NINGÚN PUNTAJE. No hay grado, porcentaje, promedio ni orden. Los conteos son del REGISTRO y de lo que el encuentro
ofreció: `the_count_follows_the_material` lo demuestra con dos encuentros donde el residente dice exactamente lo
mismo y el conteo cambia porque cambió el caso. Un conteo que se mueve con el material no ordena a dos personas.

SIN IA, sin reloj, sin azar y sin escritura: no se importa ningún proveedor, no se llama a ningún modelo, no se
persiste nada, no se toca `clinical_core/`, el lector, las instantáneas ni las concesiones, y ninguna pantalla
importa este módulo. El prefijo `test_` es el que exigen las guardas de conteo de módulos raíz del repositorio.
"""
from __future__ import annotations

import ast
import json
import pathlib
from copy import deepcopy
from typing import Any, Mapping, Sequence

import clinical_trace as ct
import curricular_behaviors as cb
import reasoning_provenance as rp
import test_reasoning_evidence as mre

SCHEMA = "management_reasoning_adaptation_v1"
VERSION = "MRA-1"
ROOT = pathlib.Path(__file__).resolve().parent

#: Hasta que una decisión docente diga otra cosa. Viaja con todo lo que este módulo construye.
PROPOSED = mre.PROPOSED

WHAT_THIS_IS_NOT: tuple = (
    "No es un juicio: que un par tenga los dos lados no es mejor manejo, y que no los tenga no es peor.",
    "No mide a nadie: ninguna cifra resume un encuentro, nada se divide entre nada y nada se ordena; los conteos "
    "no se suman entre sí.",
    "No compara a dos residentes: los conteos se mueven con el material del encuentro, no con la persona.",
    "No dice que una comparación retrospectiva ocurrió: dice que el registro conserva, o no, palabras suyas "
    "escritas en una entrada posterior sobre un indicador que el encuentro movió.",
    "No añade ninguna casilla, ninguna pregunta y ningún cuestionario: lee lo que el encuentro ya registra.",
)


class AdaptationError(ValueError):
    """Una lectura que este módulo no puede construir como exige, o una confusión de momentos que la guarda caza."""


# == la compuerta ==================================================================================================
PROSPECTIVE, RETROSPECTIVE = "PROSPECTIVE", "RETROSPECTIVE"

#: HACIA DÓNDE MIRA CADA CASILLA, que es la distinción que el encargo obliga a hacer y que ninguna capa anterior
#: necesitaba. En una entrada POSTERIOR conviven dos cosas: lo que el residente dice que está pasando ahora -- que
#: sólo pudo escribir con la respuesta delante -- y la expectativa y el plan de la decisión NUEVA, que miran
#: adelante. Contar los segundos como interpretación de la respuesta anterior sería exactamente usar una
#: declaración prospectiva como evidencia de una comparación retrospectiva. La separación no es una impresión: el
#: propio repositorio ya la lleva dentro (`reasoning_provenance.CARRYABLE` deja fuera la expectativa y la
#: reevaluación «because they were about a different action», decisión docente del 2026-09-25).
BACKWARD_FACING_SLOTS: tuple = ("problem_representation", "rationale")
NEW_DECISION_SLOTS: tuple = ("management_priority",)
FORWARD_FACING_SLOTS: tuple = ("expected_effect", "reassessment_target", "preservation_goal")

SLOT_DIRECTION: dict = {
    "BACKWARD": ("Lo que el residente dice que está pasando. En una entrada posterior sólo pudo escribirlo con la "
                 "respuesta delante, y es la única casilla donde este módulo cuenta una interpretación."),
    "NEW_DECISION": ("La prioridad de la decisión nueva: la primera mitad de lo que decide ahora, no una lectura de "
                     "lo que pasó. Se conserva al lado y no se cuenta como interpretación."),
    "FORWARD": ("La expectativa, el plan de reevaluación y el objetivo de preservación pertenecen a la ACCIÓN que "
                "esa entrada acaba de ordenar y a la ventana que viene. Que repitan el indicador de la expectativa "
                "anterior no los convierte en una comparación de ella."),
}


def slot_direction(slot: str) -> str:
    name = str(slot or "")
    if name in BACKWARD_FACING_SLOTS:
        return "BACKWARD"
    if name in NEW_DECISION_SLOTS:
        return "NEW_DECISION"
    if name in FORWARD_FACING_SLOTS:
        return "FORWARD"
    raise AdaptationError(f"{slot!r} no es una casilla de razonamiento de este encuentro")


#: Por qué una pieza no puede contarse como comparación retrospectiva. Son las razones que la guarda devuelve, una
#: por una, para que el control positivo compruebe cuál se aplicó y no sólo que algo falló.
SAME_SIDE = "A_PROSPECTIVE_STATEMENT_IS_NOT_A_RETROSPECTIVE_COMPARISON"
SAME_STEP = "THE_SAME_ENTRY_THAT_TOOK_THE_DECISION_IS_NOT_A_LATER_ONE"
TOO_EARLY = "WRITTEN_BEFORE_THE_RESPONSE_WAS_ON_SCREEN"
NOT_NEW = "WORDS_THE_APPLICATION_RE_ATTACHED_FROM_AN_EARLIER_ENTRY"
NOT_PLACEABLE = "THE_RECORD_DOES_NOT_SAY_WHEN_THESE_WORDS_WERE_WRITTEN"
NOT_THE_RESIDENT = "THESE_WORDS_ARE_NOT_THE_RESIDENTS"
FORWARD_SLOT = "A_FORWARD_FACING_SLOT_OF_THE_LATER_ENTRY_IS_THAT_DECISIONS_OWN_EXPECTATION"
GATE_REASONS: tuple = (SAME_SIDE, SAME_STEP, TOO_EARLY, NOT_NEW, NOT_PLACEABLE, NOT_THE_RESIDENT, FORWARD_SLOT)


def as_retrospective(piece: Mapping, *, anchor_step: int, response_minute: Any) -> dict:
    """La misma pieza, admitida como retrospectiva, o `AdaptationError` con la razón exacta.

    Es la regla dura del encargo hecha cumplir por el código y no por la redacción: toda pieza que este módulo
    cuenta del lado retrospectivo pasa por aquí. Cinco negativas, todas medibles sobre la propia pieza:

    * es del lado prospectivo (la declaración de la misma entrada con la que decidió);
    * es del paso ancla (la misma entrada, mirada otra vez);
    * su minuto es anterior al minuto en que la respuesta estuvo delante;
    * sus palabras no son nuevas en ese minuto (origen `carried`: la aplicación readjuntó las de antes);
    * el registro no dice cuándo se escribieron, y suponerlo sería afirmar algo sobre la persona;
    * la casilla no mira hacia atrás: la expectativa y el plan de la entrada posterior son de la decisión NUEVA
      (`SLOT_DIRECTION`), y contarlos como lectura de la respuesta anterior es la confusión que esto impide.
    """
    item = dict(piece or {})
    if item.get("provenance") != ct.RESIDENT_EXPRESSED:
        raise AdaptationError(f"{NOT_THE_RESIDENT}: provenance={item.get('provenance')!r}")
    if item.get("side") != RETROSPECTIVE:
        raise AdaptationError(f"{SAME_SIDE}: side={item.get('side')!r}, paso {item.get('step')!r}")
    if item.get("step") == anchor_step:
        raise AdaptationError(f"{SAME_STEP}: paso {item.get('step')!r} es el ancla")
    minute, response = item.get("minute"), response_minute
    if minute is None or response is None:
        raise AdaptationError(f"{NOT_PLACEABLE}: minute={minute!r}, response_minute={response!r}")
    if minute < response:
        raise AdaptationError(f"{TOO_EARLY}: minuto {minute!r} < minuto de respuesta {response!r}")
    if item.get("words_are_new_at_this_minute") is not True:
        raise AdaptationError(f"{NOT_NEW}: words_are_new_at_this_minute={item.get('words_are_new_at_this_minute')!r}")
    direction = slot_direction(item.get("slot"))
    if direction != "BACKWARD":
        raise AdaptationError(f"{FORWARD_SLOT}: casilla {item.get('slot')!r} mira {direction}")
    return {**item, "slot_direction": direction}


def conflate(pair: Mapping) -> dict:
    """Fabrica la confusión que el encargo prohíbe y devuelve lo que dijo la guarda.

    Toma la declaración PROSPECTIVA del par y la presenta como si fuera la comparación retrospectiva. No se usa en
    ninguna lectura: existe para que el control positivo compruebe que el código, y no la redacción, lo impide.
    """
    pieces = list(pair.get("prospective_evidence") or ())
    if not pieces:
        raise AdaptationError("este par no lleva ninguna declaración prospectiva que confundir")
    try:
        as_retrospective(pieces[0], anchor_step=pair["from_step"], response_minute=pair.get("response_minute"))
    except AdaptationError as caught:
        return {"the_guard_refused": True, "reason": str(caught).split(":")[0], "detail": str(caught),
                "what_was_offered": deepcopy(pieces[0]), "approval": PROPOSED}
    raise AdaptationError("la guarda admitió una declaración prospectiva como retrospectiva")


def conflate_the_same_indicator(pair: Mapping) -> dict:
    """La misma confusión en el caso PEOR: la expectativa y las palabras posteriores hablan del mismo indicador.

    Es el caso donde una lectura descuidada fundiría las dos: la misma variable, el mismo encuentro, el mismo
    residente. Aquí la expectativa se presenta como la interpretación posterior del indicador que comparten, y la
    guarda tiene que negarse igual, porque lo que la distingue no es el indicador: es el momento.
    """
    shared = list((pair.get("about_the_same_indicator") or {}).get("the_same_indicator") or ())
    if not shared:
        raise AdaptationError("este par no tiene ningún indicador en los dos lados")
    found = conflate(pair)
    return {**found, "the_indicator_they_share": shared,
             "why_sharing_an_indicator_changes_nothing": (
                 "Que las dos piezas nombren el mismo indicador es justamente lo que hace tentadora la confusión. "
                 "La guarda no mira el indicador: mira el paso, el minuto y el origen.")}


def the_two_sides_are_disjoint(pairs_read: Sequence[Mapping]) -> list:
    """Cada sitio donde una misma pieza aparece en los dos lados de un par. Vacío es la única respuesta aceptable."""
    problems = []
    for pair in pairs_read or ():
        before = {(item.get("step"), item.get("slot"), str(item.get("quoted")))
                  for item in pair.get("prospective_evidence") or ()}
        after = {(item.get("step"), item.get("slot"), str(item.get("quoted")))
                 for item in pair.get("retrospective_evidence") or ()}
        for key in sorted(before & after):
            problems.append({"pair": [pair.get("from_step"), pair.get("to_step")], "piece": list(key),
                             "problem": "la misma pieza está en los dos lados del mismo par"})
    return problems


# == el par consecutivo ============================================================================================
BOTH_SIDES = "AN_EXPECTATION_BEFORE_AND_WORDS_AFTER"
ONLY_BEFORE = "ONLY_AN_EXPECTATION_BEFORE_THE_RESULT"
ONLY_AFTER = "ONLY_WORDS_WRITTEN_AFTER_THE_RESPONSE"
NEITHER = "NEITHER_SIDE_IS_IN_THE_RECORD"
PAIR_CELLS: tuple = (BOTH_SIDES, ONLY_BEFORE, ONLY_AFTER, NEITHER)

PAIR_CELL_MEANING: dict = {
    BOTH_SIDES: ("El registro conserva, en el paso k, lo que el residente dijo que esperaba antes de que el reloj "
                 "avanzara, y en el paso k+1 palabras suyas escritas con la respuesta ya delante. Son dos actos en "
                 "dos momentos; que estén los dos no dice que el segundo sea una comparación del primero."),
    ONLY_BEFORE: ("El registro conserva la expectativa y, en el paso siguiente, ninguna palabra escrita en ese "
                  "minuto. No es que no comparara: es que el registro no lo lleva."),
    ONLY_AFTER: ("El registro conserva palabras escritas después y ninguna expectativa en el paso que decidió. La "
                 "comparación retrospectiva no se hereda de la nada, y la prospectiva tampoco se deduce de ella."),
    NEITHER: "El registro no lleva ninguno de los dos lados en este par. Es la forma del registro, no una conducta.",
}

#: Lo que un par NO puede decidir por sí solo, dicho con cada par.
PAIR_CAVEAT = ("La celda es de la pareja de pasos, no de la persona: dice qué conserva el registro en esos dos "
               "minutos. Qué significan esas palabras lo lee una persona docente con la evidencia delante.")


def _step_of(trace: Mapping, number: int) -> Mapping:
    found = next((step for step in trace.get("steps") or () if step.get("n") == number), None)
    if found is None:
        raise AdaptationError(f"el registro no lleva el paso {number!r}")
    return found


def _restricted_cycle(cycle: Mapping, to_step: int) -> dict:
    """El mismo ciclo, con el paso POSTERIOR reducido al consecutivo. No ensancha nada: sólo estrecha."""
    later = [item for item in cycle.get("later_steps") or () if item.get("step") == to_step]
    return {**deepcopy(dict(cycle)), "later_steps": later}


def _moved_fields(step: Mapping) -> list:
    return [str(item.get("field")) for item in mre._moved(step) if item.get("field")]


def _indicators(pieces: Sequence[Mapping]) -> dict:
    """Los indicadores que nombran esas piezas, por el léxico YA declarado, con lo que quedó sin ligar."""
    fields, phrases, unbound, unspecific = [], [], [], []
    for item in pieces or ():
        found = mre.variables_named(item.get("quoted"))
        for name in found["fields"]:
            if name not in fields:
                fields.append(name)
        phrases += found["matched_phrases"]
        unspecific += found["named_without_saying_which"]
        if found["nothing_bound"]:
            unbound.append({"step": item.get("step"), "slot": item.get("slot"), "quoted": item.get("quoted")})
    return {"fields": sorted(fields), "matched_phrases": sorted(set(phrases)),
            "named_without_saying_which": sorted(set(unspecific)),
            "pieces_this_lexicon_could_not_bind": unbound}


def pairs(trace: Mapping) -> list:
    """Cada par de pasos CONSECUTIVOS de este encuentro, con los dos lados situados en el tiempo.

    Cada lado se construye con las lecturas ya certificadas de `test_reasoning_evidence`; lo que esta capa añade es
    la ventana (sólo k+1), el cruce por indicador y la celda. Toda pieza del lado retrospectivo pasa por la
    compuerta, y la que no pasa se conserva aparte con la razón por la que no pasó: ocultarla sería esconder lo que
    el registro lleva.
    """
    problems = ct.problems(trace)
    if problems:
        raise AdaptationError("; ".join(problems))
    by_anchor = {cycle["anchor_step"]: cycle for cycle in mre.cycles(trace)}
    steps = list(trace.get("steps") or ())
    rows = []
    for previous, current in zip(steps, steps[1:]):
        anchor, nxt = previous["n"], current["n"]
        cycle = by_anchor[anchor]
        narrowed = _restricted_cycle(cycle, nxt)
        before = mre.expectation_before_the_result(previous, cycle)
        after = mre.interpretation_after_the_findings(trace, narrowed)
        admitted, refused = [], []
        for item in mre._retrospective(trace, narrowed):
            try:
                admitted.append(as_retrospective(item, anchor_step=anchor, response_minute=cycle["response_minute"]))
            except AdaptationError as caught:
                refused.append({**deepcopy(dict(item)), "the_guard_refused": str(caught).split(":")[0],
                                "detail": str(caught)})
        prospective = [item for item in mre._prospective(previous) if item.get("slot") == "expected_effect"]
        named_before = _indicators(prospective)
        named_after = _indicators(admitted)
        moved = _moved_fields(previous)
        shared = [name for name in named_before["fields"] if name in named_after["fields"]]
        shared_and_moved = [name for name in shared if name in moved]
        mine = _interpretation(trace, cycle, current, admitted, refused)
        has_before = before.get("written_before_the_result") is True
        has_after = mine["state"] == cb.OBSERVED
        cell = (BOTH_SIDES if has_before and has_after else ONLY_BEFORE if has_before
                else ONLY_AFTER if has_after else NEITHER)
        rows.append({
            "from_step": anchor, "to_step": nxt,
            "decision_minute": cycle["decision_minute"], "response_minute": cycle["response_minute"],
            "advance_minutes": cycle["advance_minutes"],
            "next_decision_minute": mre._minute(current, "decision_minute"),
            "cell": cell, "cell_means": PAIR_CELL_MEANING[cell],
            "expectation_before_the_result": before,
            "interpretation_of_the_response": mine,
            "words_after_the_response": after,
            "prospective_evidence": prospective,
            "retrospective_evidence": admitted,
            "pieces_the_gate_refused": refused or None,
            "words_the_later_entry_carries_that_are_not_counted": _not_counted(refused),
            "the_wider_reading_of_the_previous_layer": _wider(after, admitted, refused),
            "about_the_same_indicator": {
                "named_before": named_before, "named_after": named_after,
                "fields_the_encounter_moved_between_the_two_minutes": moved,
                "the_same_indicator": shared,
                "the_same_indicator_and_the_encounter_moved_it": shared_and_moved,
                "state": ("THE_SAME_INDICATOR_ON_BOTH_SIDES_AND_IT_MOVED" if shared_and_moved else
                          "THE_SAME_INDICATOR_ON_BOTH_SIDES_AND_THE_RECORD_SHOWS_NO_MOVEMENT" if shared else
                          "NO_INDICATOR_IS_NAMED_ON_BOTH_SIDES"),
                "limitation": _indicator_limitation(previous, cycle, named_before, named_after, shared, moved),
                "what_it_is_not": ("Que el indicador coincida no dice que comparara, y que no coincida no dice que "
                                   "no lo hiciera: dice qué nombran sus palabras a cada lado."),
            },
            "caveat": PAIR_CAVEAT, "approval": PROPOSED,
        })
    return rows


def _interpretation(trace: Mapping, cycle: Mapping, nxt: Mapping, admitted: Sequence[Mapping],
                    refused: Sequence[Mapping]) -> dict:
    """La lectura PROPIA del lado posterior, con los cuatro estados del repositorio y su clase de limitación.

    No se hereda de la capa anterior porque la ventana es otra: ésta sólo mira el paso consecutivo y sólo cuenta
    las casillas que miran hacia atrás. El estado es el del repositorio para que nadie tenga que traducir, y
    ninguno de los cuatro dice nada de la persona.
    """
    kinds = mre._limitation_kinds(nxt)
    if not cycle["a_result_followed"]:
        return mre._answer(cb.NOT_ASSESSABLE,
                           ("Después de esta decisión el reloj no avanzó: no hubo respuesta de la que el paso "
                            "siguiente pudiera decir nada."),
                           limitation_of=mre.limitation(
                               offered=False, simulator_decided=kinds,
                               why_no_opportunity=("El reloj no avanzó después de esta decisión "
                                                   f"(advance_minutes = {cycle['advance_minutes']!r}).")))
    if not mre._runtime_recorded_reasoning(nxt):
        return mre._answer(cb.INSUFFICIENT,
                           "El encuentro no registró razonamiento en el paso siguiente.",
                           limitation_of=mre.limitation(offered=True, runtime_recorded_nothing=True))
    if admitted:
        return mre._answer(cb.OBSERVED,
                           ("El paso siguiente lleva palabras que el residente escribió en ese minuto, con la "
                            "respuesta ya delante, en una casilla que mira hacia atrás. Qué dicen esas palabras lo "
                            "lee una persona."),
                           evidence=[deepcopy(dict(item)) for item in admitted],
                           the_slots_they_landed_in=sorted({str(item.get("slot")) for item in admitted}))
    reasons = {str(item.get("the_guard_refused")) for item in refused or ()}
    if FORWARD_SLOT in reasons:
        limitation = mre.limitation(
            offered=True, simulator_decided=kinds,
            record_has_no_field=("Todo lo que el paso siguiente lleva está en casillas de la decisión nueva. El "
                                 "encuentro no tiene ninguna casilla donde el residente diga qué vio."))
    elif reasons <= {NOT_NEW} and reasons:
        limitation = mre.limitation(offered=True, simulator_decided=kinds, words_present_but_unbound={
            "why": ("Lo único que el paso siguiente lleva son palabras que el residente dijo antes en este "
                    "encuentro y que la aplicación volvió a adjuntar ahí."),
            "source": f"clinical_trace: origen {rp.CARRIED!r} de la casilla"})
    else:
        limitation = mre.limitation(offered=True, simulator_decided=kinds)
    return mre._answer(cb.NOT_OBSERVED_WITH_OPPORTUNITY,
                       ("El reloj avanzó y el paso siguiente no lleva ninguna palabra que el residente escribiera "
                        "en ese minuto en una casilla que mire hacia atrás."),
                       limitation_of=limitation,
                       words_the_gate_did_not_count=[deepcopy(dict(item)) for item in refused or ()] or None)


def _wider(after: Mapping, admitted: Sequence[Mapping], refused: Sequence[Mapping]) -> dict:
    """Dónde esta capa cuenta MENOS que la anterior, y por qué. La diferencia se declara; no se esconde.

    `test_reasoning_evidence` admite del lado posterior cualquier casilla escrita en ese minuto y dice, con cada
    lectura, que qué son esas palabras lo decide quien las lee. Esta capa CUENTA, y para contar necesita una regla
    más estrecha: cuenta sólo las casillas que miran hacia atrás. Las dos lecturas viajan juntas.
    """
    state = (after or {}).get("state")
    narrower = bool(not admitted and refused and state == cb.OBSERVED)
    return {
        "its_state": state, "this_layer_admitted": len(list(admitted)),
        "this_layer_counts_fewer": narrower,
        "why": ("La capa anterior admite cualquier casilla escrita en el minuto posterior y deja la lectura a una "
                "persona; ésta cuenta, y sólo cuenta las casillas que miran hacia atrás (`SLOT_DIRECTION`). "
                "Cuando todas las palabras del paso siguiente están en casillas de la decisión nueva, la anterior "
                "las muestra y ésta no las cuenta: las dos cosas son ciertas y ninguna corrige a la otra."
                if narrower else None),
        "neither_reading_corrects_the_other": True,
    }


def _not_counted(refused: Sequence[Mapping]) -> dict:
    """Lo que el paso siguiente SÍ lleva y este módulo no cuenta, agrupado por la razón de la compuerta.

    Se muestra entero. Esconderlo sería esconder lo que el registro lleva, y una persona que lo lea puede
    encontrar ahí una lectura de la respuesta que esta capa no cuenta: esa es una limitación declarada del
    mecanismo de captura, porque la casilla no separa los dos momentos.
    """
    by_reason: dict = {}
    for item in refused or ():
        by_reason.setdefault(str(item.get("the_guard_refused")), []).append(deepcopy(dict(item)))
    forward = by_reason.get(FORWARD_SLOT) or []
    return {
        "by_reason": by_reason or None,
        "words_in_a_forward_facing_slot_of_the_later_entry": forward or None,
        "what_a_person_may_still_find_there": (
            "La expectativa y el plan de la entrada posterior son de la decisión nueva, y aun así el residente "
            "puede haber escrito dentro de ellos lo que vio. La casilla no distingue los dos momentos, así que "
            "esta capa no los cuenta y los deja citados para que una persona los lea." if forward else None),
        "which_class_of_limitation_that_is": (mre.CAPTURE if forward else None),
    }


def _indicator_limitation(step: Mapping, cycle: Mapping, before: Mapping, after: Mapping,
                          shared: Sequence[str], moved: Sequence[str]) -> dict:
    """La clase de limitación del cruce por indicador, cuando no hay cruce. Por criterio medido, no por impresión."""
    if shared and [name for name in shared if name in moved]:
        return {}
    kinds = mre._limitation_kinds(step)
    unbound = (before["pieces_this_lexicon_could_not_bind"] or []) + (after["pieces_this_lexicon_could_not_bind"] or [])
    unspecific = sorted(set(before["named_without_saying_which"]) | set(after["named_without_saying_which"]))
    if shared and not moved:
        return mre.limitation(offered=False, simulator_decided=kinds,
                              why_no_opportunity=("El encuentro no movió ninguna variable entre el minuto de la "
                                                  "decisión y el de la respuesta: no hubo respuesta observada de la "
                                                  "que el indicador compartido pudiera hablar."))
    if unbound or unspecific:
        return mre.limitation(
            offered=bool(cycle["a_result_followed"]), simulator_decided=kinds,
            words_present_but_unbound={
                "why": ("El residente escribió palabras que este léxico declarado no ligó a ninguna variable"
                        + (f", o nombró la presión sin decir cuál ({', '.join(unspecific)})" if unspecific else "")
                        + "."),
                "source": "test_reasoning_evidence.VARIABLE_LEXICON / UNSPECIFIC_PRESSURE"})
    if not before["fields"] and not after["fields"]:
        return mre.limitation(offered=bool(cycle["a_result_followed"]), simulator_decided=kinds)
    return mre.limitation(
        offered=bool(cycle["a_result_followed"]), simulator_decided=kinds,
        record_has_no_field=("Ningún campo del registro liga la expectativa con la interpretación posterior: la "
                             "relación entre los dos pasos no tiene casilla (FD-CURR3-06), y el cruce que esta capa "
                             "hace es por el texto de los dos lados, no por un campo del encuentro."))


# == la adaptación ==================================================================================================
CHANGED_CITING = "THE_DECISION_CHANGED_AND_THE_RECORD_CITES_AN_OBSERVED_RESPONSE"
CHANGED_NOT_CITING = "THE_DECISION_CHANGED_AND_THE_RECORD_CITES_NO_OBSERVED_RESPONSE"
CONTINUED_CITING = "THE_DECISION_CONTINUED_AND_THE_RECORD_CITES_AN_OBSERVED_RESPONSE"
CONTINUED_NOT_CITING = "THE_DECISION_CONTINUED_AND_THE_RECORD_CITES_NO_OBSERVED_RESPONSE"
NO_LATER_DECISION = "THE_ENCOUNTER_OFFERED_NO_LATER_DECISION"
ADAPTATION_CELLS: tuple = (CHANGED_CITING, CHANGED_NOT_CITING, CONTINUED_CITING, CONTINUED_NOT_CITING,
                           NO_LATER_DECISION)

ADAPTATION_CELL_MEANING: dict = {
    CHANGED_CITING: ("Las clases de órdenes ejecutadas cambiaron en el paso siguiente y, en ese mismo minuto, el "
                     "residente escribió palabras que nombran un indicador que el encuentro había movido."),
    CHANGED_NOT_CITING: ("Las clases de órdenes cambiaron y el registro no lleva, en ese minuto, ninguna palabra "
                         "suya que nombre un indicador movido. El cambio está; su motivo no está registrado."),
    CONTINUED_CITING: ("Las clases de órdenes son las mismas y el residente escribió palabras que nombran un "
                       "indicador movido. Continuar con la respuesta delante es también una decisión de manejo."),
    CONTINUED_NOT_CITING: ("Las clases de órdenes son las mismas y el registro no lleva palabras suyas en ese "
                           "minuto. No es ni inercia ni decisión: es lo que el registro conserva."),
    NO_LATER_DECISION: ("El encuentro no ofreció ninguna decisión posterior a ésta, así que no hay nada que "
                        "adaptar. No es un hallazgo sobre nadie."),
}

#: Las cuatro celdas con decisión posterior, dichas una vez: ninguna está por encima de otra.
ADAPTATION_IS_NOT_A_LADDER = ("Las cuatro celdas son cuatro formas del registro, no cuatro grados. Un cambio no es "
                              "mejor que una continuación, citar no es mejor que no citar, y nada aquí se ordena.")


def adaptations(trace: Mapping) -> list:
    """El cruce que el encargo pide: cambio de decisión × cita de una respuesta observada, par por par.

    El cambio se mide sobre las clases de órdenes EJECUTADAS, como las nombra el libro de órdenes y sin filtrar
    ninguna. La cita se mide sobre las piezas que la compuerta admitió: palabras escritas en el minuto posterior que
    nombran un indicador que el registro muestra que se movió. Las dos mitades se miden por separado y se cruzan.
    """
    rows = []
    for pair in pairs(trace):
        previous, current = _step_of(trace, pair["from_step"]), _step_of(trace, pair["to_step"])
        before, after = mre._executed_classes(previous), mre._executed_classes(current)
        added = [name for name in after if name not in before]
        dropped = [name for name in before if name not in after]
        changed = bool(added or dropped)
        shared_moved = list(pair["about_the_same_indicator"]["the_same_indicator_and_the_encounter_moved_it"])
        moved = list(pair["about_the_same_indicator"]["fields_the_encounter_moved_between_the_two_minutes"])
        cited = []
        for item in pair["retrospective_evidence"]:
            named = mre.variables_named(item.get("quoted"))
            hit = [name for name in named["fields"] if name in moved]
            if hit:
                cited.append({"step": item.get("step"), "minute": item.get("minute"), "slot": item.get("slot"),
                              "quoted": item.get("quoted"), "indicators_it_names_that_moved": hit,
                              "how": item.get("how"), "how_label": item.get("how_label")})
        cites = bool(cited)
        if pair["advance_minutes"] in (None, 0):
            cell = NO_LATER_DECISION
        else:
            cell = (CHANGED_CITING if changed and cites else CHANGED_NOT_CITING if changed else
                    CONTINUED_CITING if cites else CONTINUED_NOT_CITING)
        limitation = {}
        if cell in (CHANGED_NOT_CITING, CONTINUED_NOT_CITING):
            limitation = _citation_limitation(pair, previous, current, moved)
        elif cell == NO_LATER_DECISION:
            limitation = mre.limitation(offered=False, simulator_decided=mre._limitation_kinds(previous),
                                        why_no_opportunity=("El reloj no avanzó después de esta decisión "
                                                            f"(advance_minutes = {pair['advance_minutes']!r})."))
        rows.append({
            "from_step": pair["from_step"], "to_step": pair["to_step"],
            "cell": cell, "cell_means": ADAPTATION_CELL_MEANING[cell],
            "orders": {"executed_at_the_anchor": before, "executed_at_the_next_decision": after,
                       "added": added, "dropped": dropped,
                       "repeated": [name for name in after if name in before],
                       "the_decision_changed": changed,
                       "note": ("Las clases van tal como el libro de órdenes las nombra. Filtrar la reevaluación "
                                "sería decidir aquí qué cuenta como manejo, y no se decide.")},
            "citation": {"cites_an_observed_response": cites, "evidence": cited,
                         "fields_the_encounter_moved": moved,
                         "indicators_named_on_both_sides_that_moved": shared_moved,
                         "what_a_citation_is": ("Palabras del residente escritas en el minuto posterior que nombran "
                                                "un indicador que el registro muestra que se movió. No se lee si la "
                                                "dirección es la que esperaba: atribuir una dirección a cada "
                                                "variable dentro de una cláusula con varias es la heurística que "
                                                "FD-ORDER-01 rechazó.")},
            "limitation": limitation,
            "is_not_a_ladder": ADAPTATION_IS_NOT_A_LADDER,
            "approval": PROPOSED,
        })
    return rows


def _citation_limitation(pair: Mapping, step: Mapping, nxt: Mapping, moved: Sequence[str]) -> dict:
    """Por qué no hay cita, en una de las cuatro clases y con su porqué medido."""
    kinds = mre._limitation_kinds(step)
    if not moved:
        return mre.limitation(offered=False, simulator_decided=kinds,
                              why_no_opportunity=("El encuentro no movió ninguna variable entre los dos minutos: no "
                                                 "había respuesta observada que citar."))
    refused = pair.get("pieces_the_gate_refused") or []
    reasons = {str(item.get("the_guard_refused")) for item in refused}
    if reasons and reasons <= {NOT_NEW}:
        return mre.limitation(offered=True, simulator_decided=kinds, words_present_but_unbound={
            "why": ("Lo único que el paso siguiente lleva son palabras que el residente dijo antes en este "
                    "encuentro y que la aplicación volvió a adjuntar ahí."),
            "source": f"clinical_trace: origen {rp.CARRIED!r} de la casilla"})
    if FORWARD_SLOT in reasons:
        return mre.limitation(
            offered=True, simulator_decided=kinds,
            record_has_no_field=("El paso siguiente lleva palabras del residente y todas están en casillas de la "
                                 "decisión nueva —la expectativa, el plan de reevaluación o la prioridad—, que "
                                 "miran a la acción que acaba de ordenar. El registro no tiene ninguna casilla "
                                 "donde diga qué vio, así que una cita de la respuesta observada no tiene dónde "
                                 "ponerse dentro del encuentro."))
    if not mre._runtime_recorded_reasoning(nxt):
        return mre.limitation(offered=True, runtime_recorded_nothing=True)
    unbound = (pair["about_the_same_indicator"]["named_after"]["pieces_this_lexicon_could_not_bind"] or [])
    if unbound:
        return mre.limitation(offered=True, simulator_decided=kinds, words_present_but_unbound={
            "why": "El residente escribió palabras en el minuto posterior y este léxico no ligó ninguna variable.",
            "source": "test_reasoning_evidence.VARIABLE_LEXICON"})
    return mre.limitation(
        offered=True, simulator_decided=kinds,
        record_has_no_field=("El encuentro no tiene ninguna casilla donde el residente diga qué vio: las cuatro que "
                             "el formulario guiado pide —modelo, prioridad, efecto esperado y reevaluación— "
                             "preguntan por lo que cree, por lo que quiere lograr y por lo que mirará. La cita de "
                             "la respuesta observada no tiene dónde ponerse dentro del encuentro."))


# == el mecanismo que ya existe: la revisión posterior ==============================================================
#: De dónde salen los campos de la revisión. No se copian: se LEEN del módulo de la aplicación, con `ast` y sin
#: importarlo (importar `app` arrastra Streamlit, y este arnés no mueve ninguna pantalla).
APP_SOURCE = ROOT / "app.py"
REVIEW_FIELDS_NAME = "REVIEW_RESPONSE_FIELDS"
PLAN_FIELDS_NAME = "ADAPTATION_PLAN_FIELDS"

#: Las dos marcas que el propio intento le pone a cada bloque, citadas tal cual para que la prueba las confronte.
BLOCK_FLAGS: dict = {"decision_review": '"decision_review": {\n            "retrospective": True,',
                     "adaptation_plan": '"adaptation_plan": {\n            "prospective": True,'}

#: Cómo se clasifica una PREGUNTA por su propio tiempo verbal. Es un léxico declarado, igual que el de las
#: variables: se aplica igual a todas, se reporta con las palabras que coincidieron y una pregunta que no coincide
#: con nada queda sin clasificar, nunca adivinada. Clasifica la PREGUNTA, jamás la respuesta.
ASKS_ABOUT_WHAT_HAPPENED = "ASKS_ABOUT_WHAT_ALREADY_HAPPENED"
ASKS_ABOUT_WHAT_COMES_NEXT = "ASKS_WHAT_WOULD_BE_DONE_NEXT"
ASKS_BOTH = "ASKS_FOR_A_PAST_FINDING_AND_A_NEXT_STEP_IN_ONE_QUESTION"
ASKS_UNCLASSIFIED = "THIS_LEXICON_CANNOT_CLASSIFY_THIS_QUESTION"
QUESTION_TENSES: tuple = (ASKS_ABOUT_WHAT_HAPPENED, ASKS_ABOUT_WHAT_COMES_NEXT, ASKS_BOTH, ASKS_UNCLASSIFIED)

PAST_MARKERS: tuple = ("has changed", "has your", "did you", "what finding", "observed", "happened", "already")
FUTURE_MARKERS: tuple = ("would you", "will you", "next", "expect", "alternative", "going to")


def question_tense(question: str) -> dict:
    """Por qué tiempo pregunta esa pregunta, con las frases que coincidieron. Determinista y sin IA."""
    said = str(question or "").lower()
    past = [word for word in PAST_MARKERS if word in said]
    future = [word for word in FUTURE_MARKERS if word in said]
    tense = (ASKS_BOTH if past and future else ASKS_ABOUT_WHAT_HAPPENED if past
             else ASKS_ABOUT_WHAT_COMES_NEXT if future else ASKS_UNCLASSIFIED)
    found = {"question": str(question or ""), "tense": tense, "past_markers": past, "future_markers": future,
             "approval": PROPOSED,
             "what_it_classifies": ("La PREGUNTA, no la respuesta. Lo que el residente escriba debajo puede hablar "
                                    "de lo que vio aunque la pregunta mire adelante, y al revés.")}
    if tense == ASKS_UNCLASSIFIED:
        found["limitation"] = mre.limitation(offered=True, words_present_but_unbound={
            "why": "Ninguna frase del léxico declarado coincide con esta pregunta.",
            "source": "test_reasoning_adaptation_analysis.PAST_MARKERS / FUTURE_MARKERS"})
    return found


def _literal_tuple(name: str) -> list:
    """Una tupla de pares (campo, pregunta) del módulo de la aplicación, leída con `ast` y sin ejecutarlo."""
    tree = ast.parse(APP_SOURCE.read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(getattr(target, "id", None) == name for target in node.targets):
            value = ast.literal_eval(node.value)
            return [[str(item[0]), str(item[1])] for item in value]
    raise AdaptationError(f"{name!r} no está declarado en {APP_SOURCE.name}")


def review_fields() -> dict:
    """Los campos de la revisión posterior tal como la aplicación los declara, con el tiempo de cada pregunta."""
    fields = [{"field": name, "question": question, **question_tense(question)}
              for name, question in _literal_tuple(REVIEW_FIELDS_NAME)]
    plan = [{"field": name, "label": label} for name, label in _literal_tuple(PLAN_FIELDS_NAME)]
    source = APP_SOURCE.read_text(encoding="utf-8")
    counted = {tense: sum(1 for item in fields if item["tense"] == tense) for tense in QUESTION_TENSES}
    return {
        "source": f"{APP_SOURCE.name}:{REVIEW_FIELDS_NAME} / {PLAN_FIELDS_NAME}, leídos con ast",
        "fields": fields, "adaptation_plan_fields": plan,
        "questions_by_tense": counted,
        "the_block_flags": {name: {"declared_in_the_attempt": flag in source, "flag": flag.strip()}
                            for name, flag in BLOCK_FLAGS.items()},
        "what_the_flag_does_not_settle": (
            "El intento marca el bloque entero como `retrospective: True`. De sus cuatro preguntas, "
            f"{counted[ASKS_ABOUT_WHAT_HAPPENED]} pregunta por lo que ya pasó, "
            f"{counted[ASKS_ABOUT_WHAT_COMES_NEXT]} preguntan qué haría después y "
            f"{counted[ASKS_BOTH]} pide las dos cosas en una sola pregunta. Contar el bloque como evidencia de una "
            "comparación retrospectiva sería contar declaraciones prospectivas como si lo fueran: por eso esta capa "
            "lee campo por campo y nunca la marca del bloque."),
        "approval": PROPOSED,
    }


def answers_of(record: Mapping | None) -> dict:
    """Las respuestas de la revisión posterior, campo por campo y ligadas al paso del que hablan.

    Se leen del intento (`payload.session`), que es donde la aplicación las guarda, y viajan bajo su propia fuente
    (`curricular_behaviors.AFTER_THE_ENCOUNTER`): son de otro momento y nunca son conducta del encuentro. La
    pregunta es de la aplicación y la respuesta es del residente: las dos no se mezclan nunca.
    """
    session = dict((dict(record or {}).get("payload") or {}).get("session") or {})
    stored = dict(session.get("precomparison_decision_review") or session.get("decision_review") or {})
    declared = {item["field"]: item for item in review_fields()["fields"]}
    rows = []
    for review_id in sorted(stored):
        raw = stored.get(review_id)
        step = _step_of_review_id(review_id)
        if not isinstance(raw, Mapping):
            # 2026-12-22: el almacén no siempre guarda las respuestas por campo. Un intento puede llevar una sola
            # cadena bajo el identificador, y esta lectura la daba por un diccionario. Se conserva citada y SIN
            # pregunta: decir a cuál de las cuatro contesta sería adivinarlo, y el tiempo verbal queda sin clasificar.
            text = str(raw or "").strip()
            if text:
                rows.append({"review_id": review_id, "about_decision": step["decision"],
                             "how_it_links": step["how"], "field": None, "the_question_it_answers": None,
                             "the_question_asks_about": ASKS_UNCLASSIFIED, "quoted": text,
                             "the_attempt_did_not_name_the_question": True,
                             "provenance": ct.RESIDENT_EXPRESSED, "source": cb.AFTER_THE_ENCOUNTER})
            continue
        answers = dict(raw)
        for name in sorted(answers):
            text = str(answers.get(name) or "").strip()
            if not text:
                continue
            tense = declared.get(name, {}).get("tense", ASKS_UNCLASSIFIED)
            rows.append({"review_id": review_id, "about_decision": step["decision"], "how_it_links": step["how"],
                         "field": name, "the_question_it_answers": declared.get(name, {}).get("question"),
                         "the_question_asks_about": tense, "quoted": text,
                         "provenance": ct.RESIDENT_EXPRESSED, "source": cb.AFTER_THE_ENCOUNTER})
    return {
        "source": cb.AFTER_THE_ENCOUNTER, "present": bool(rows), "answers": rows,
        "answers_by_tense": {tense: sum(1 for item in rows if item["the_question_asks_about"] == tense)
                             for tense in QUESTION_TENSES},
        "adaptation_plan_present": bool(dict(session.get("adaptation_plan") or {})),
        "what_this_is_not": ("Una respuesta posterior no es conducta del encuentro y no cierra ningún eslabón de un "
                             "paso: se escribió después, con todo el encuentro delante, y así viaja."),
        "the_prompt_is_not_the_resident": ("El texto de la pregunta lo compone la aplicación a partir de la "
                                           "expectativa y de los hallazgos («You expected X. Instead, Y»). Es la "
                                           "frase de la aplicación, nunca la comparación del residente, y por eso "
                                           "no entra como evidencia: sólo entra lo que él escribió debajo."),
        "approval": PROPOSED,
    }


def _step_of_review_id(review_id: str) -> dict:
    """De qué decisión habla un `review_id`, por la forma que la aplicación le da. Lo que no encaja, no se adivina."""
    text = str(review_id or "")
    if text.startswith("decision-") and text[len("decision-"):].isdigit():
        return {"decision": int(text[len("decision-"):]), "how": "app._review_prompt_records: 'decision-{n}'"}
    if text.startswith("decisions-"):
        parts = text[len("decisions-"):].split("-")
        if len(parts) == 2 and all(part.isdigit() for part in parts):
            return {"decision": [int(parts[0]), int(parts[1])],
                    "how": "app._review_prompt_records: 'decisions-{first}-{last}' (longitudinal)"}
    return {"decision": None, "how": "la forma de este identificador no está declarada: no se adivina a qué paso va"}


def as_the_residents_words(piece: Mapping) -> dict:
    """La segunda compuerta: la pregunta de la aplicación y el modelo del experto no son palabras del residente."""
    item = dict(piece or {})
    if item.get("provenance") != ct.RESIDENT_EXPRESSED:
        raise AdaptationError(f"{NOT_THE_RESIDENT}: provenance={item.get('provenance')!r}")
    if item.get("source") not in (cb.AFTER_THE_ENCOUNTER, cb.DURING_THE_ENCOUNTER, None):
        raise AdaptationError(f"{NOT_THE_RESIDENT}: source={item.get('source')!r}")
    return item


# == el material real ===============================================================================================
#: Las fuentes reales que este repositorio tiene hoy, cada una con lo que es. No se suman a ciegas: la segunda y la
#: tercera se solapan, y se dice dónde.
PAGE_ENCOUNTER = ROOT / "test_data" / "clinical_trace_example_events.json"
GI_SET = ROOT / "docs" / "revision" / "PHASE3_GI_MANAGEMENT_TRACE_V1_REVIEW_SET.json"
STAGE_3B_SET = ROOT / "docs" / "revision" / "PHASE3_GI_STAGE_3B_REVIEW_SET_SUCCESSOR_2.json"

TIER_PAGE = "A_REAL_PAGE_SUBMISSION"
TIER_ENGINE = "THE_REAL_ENGINE_WITH_AUTHORED_DECISIONS"
TIER_SCRIPTED = "A_SCRIPTED_DEVELOPMENT_PATH_WITH_NO_RESIDENT_TEXT"
TIERS: tuple = (TIER_PAGE, TIER_ENGINE, TIER_SCRIPTED)

TIER_MEANING: dict = {
    TIER_PAGE: ("Una persona escribió el texto en la página del encuentro y el registro lo conserva como "
                "`RESIDENT_EXPRESSED` con el origen de cada casilla."),
    TIER_ENGINE: ("El motor real juega el encuentro y las decisiones las escribió el arnés. Las palabras llegan a "
                  "las mismas casillas y no son de ningún residente: sirven para medir la capa de lectura."),
    TIER_SCRIPTED: ("Un camino guionado de desarrollo. El texto es `AUTHORED`, el razonamiento del residente es "
                    "`NOT_EXPRESSED` en cada paso y la única expectativa que llevan es la del modelo o la del "
                    "escenario. Contar ésa como la suya sería exactamente la confusión que el encargo prohíbe."),
}


def _pairs_of(steps: int) -> int:
    return max(0, int(steps) - 1)


def material() -> dict:
    """Cuántos pasos y cuántos pares consecutivos REALES hay hoy, fuente por fuente y con su tipo."""
    page_events = json.loads(PAGE_ENCOUNTER.read_text(encoding="utf-8"))["events"]
    page_trace = ct.read(page_events)
    page_steps = list(page_trace.get("steps") or ())
    with_reasoning = [step["n"] for step in page_steps if mre._runtime_recorded_reasoning(step)]
    gi = json.loads(GI_SET.read_text(encoding="utf-8"))
    stage = json.loads(STAGE_3B_SET.read_text(encoding="utf-8"))
    gi_paths = dict(gi["audit"]["paths"])
    gi_steps = {key: len(value["trace"]["steps"]) for key, value in sorted(gi_paths.items())}
    gi_resident = sum(1 for value in gi_paths.values() for step in value["trace"]["steps"]
                      if ((step.get("expected") or {}).get("resident") or {}).get("value") != ct.NOT_EXPRESSED)
    gi_model = sum(1 for value in gi_paths.values() for step in value["trace"]["steps"]
                   if ((step.get("expected") or {}).get("model") or {}).get("value"))
    stage_steps = {item["scenario_id"]: len(item["timeline"]) for item in stage["items"]}
    sources = [
        {"tier": TIER_PAGE, "source": str(PAGE_ENCOUNTER.relative_to(ROOT)),
         "what_it_is": "El encuentro de desarrollo publicado (FD-CT-01), capturado de la página real.",
         "encounters": 1, "steps": len(page_steps), "consecutive_pairs": _pairs_of(len(page_steps)),
         "steps_where_the_runtime_recorded_reasoning": with_reasoning},
        {"tier": TIER_ENGINE, "source": "test_competency_e2e_chain.SETS",
         "what_it_is": "Dos encuentros del banco jugados por el motor real con decisiones autoradas (FD-CURR-xx).",
         "encounters": None, "steps": None, "consecutive_pairs": None,
         "note": ("Se cuentan al leerlos, porque jugarlos cuesta: `played_material` los mide cuando quien llama "
                  "ya los jugó. Aquí no se juega ningún encuentro.")},
        {"tier": TIER_SCRIPTED, "source": str(GI_SET.relative_to(ROOT)),
         "what_it_is": f"{gi['set_id']}: los diez caminos A-J sobre `gi_bleed_57m`.",
         "encounters": len(gi["items"]), "steps": sum(gi_steps.values()),
         "consecutive_pairs": sum(_pairs_of(value) for value in gi_steps.values()),
         "steps_per_path": gi_steps,
         "steps_with_a_resident_expectation": gi_resident,
         "steps_with_a_model_expectation": gi_model},
        {"tier": TIER_SCRIPTED, "source": str(STAGE_3B_SET.relative_to(ROOT)),
         "what_it_is": f"{stage['set_id']}: los mismos diez caminos sobre los DOS casos.",
         "encounters": len(stage["items"]), "steps": sum(stage_steps.values()),
         "consecutive_pairs": sum(_pairs_of(value) for value in stage_steps.values()),
         "steps_per_trajectory": stage_steps,
         "trajectories_that_repeat_another_course": [item["scenario_id"] for item in stage["items"]
                                                     if item.get("same_course_as")],
         "steps_of_a_plan_that_never_happened": {item["scenario_id"]: len(item.get("not_reached") or [])
                                                 for item in stage["items"] if item.get("not_reached")}},
    ]
    scripted = [item for item in sources if item["tier"] == TIER_SCRIPTED]
    return {
        "schema": "management_reasoning_adaptation_material_v1",
        "tiers": {name: TIER_MEANING[name] for name in TIERS},
        "sources": sources,
        "the_overlap": ("Los diez caminos del primer conjunto y los diez del varón en el segundo son el MISMO plan "
                        "de manejo sobre el mismo caso, registrado dos veces (FD-3B-01). Sumar los dos conjuntos "
                        "contaría dos veces ese material, así que se reportan aparte y no se suman."),
        "steps_with_text_a_resident_wrote_on_the_page": len(with_reasoning),
        "consecutive_pairs_with_text_a_resident_wrote_on_the_page": _pairs_of(len(with_reasoning)),
        "steps_of_a_scripted_path_with_no_resident_text": sum(item["steps"] for item in scripted),
        "what_the_scripted_material_can_and_cannot_show": (
            "Puede medir la capa de lectura y la compuerta, porque lleva expectativas PROSPECTIVAS en abundancia: "
            "la del modelo en cada paso y la del escenario escrita antes de la corrida. No puede mostrar ninguna "
            "adaptación de nadie, porque no lleva una sola palabra de un residente."),
        "approval": PROPOSED,
    }


def played_material(traces: Mapping) -> dict:
    """Pasos y pares de los encuentros que quien llama YA jugó. No juega ninguno: sólo cuenta lo que recibe."""
    rows = []
    for name in sorted(traces):
        trace = traces[name]
        steps = list(trace.get("steps") or ())
        rows.append({"id": str(name), "tier": TIER_ENGINE, "steps": len(steps),
                     "consecutive_pairs": _pairs_of(len(steps)),
                     "steps_where_the_runtime_recorded_reasoning":
                         [step["n"] for step in steps if mre._runtime_recorded_reasoning(step)]})
    return {"tier": TIER_ENGINE, "tier_means": TIER_MEANING[TIER_ENGINE], "encounters": rows,
            "steps": sum(item["steps"] for item in rows),
            "consecutive_pairs": sum(item["consecutive_pairs"] for item in rows), "approval": PROPOSED}


# == la lectura entera ==============================================================================================
def read(trace: Mapping, *, record: Mapping | None = None) -> dict:
    """La relación temporal de este encuentro: los pares, el cruce por indicador y la adaptación. Función pura."""
    rows = pairs(trace)
    adapted = adaptations(trace)
    body = {
        "schema": SCHEMA, "version": VERSION,
        "trace": {"schema": trace.get("schema"), "version": trace.get("version"),
                  "trace_digest": trace.get("trace_digest"), "turns": len(trace.get("steps") or ())},
        "pairs": rows,
        "pairs_by_cell": {cell: sum(1 for item in rows if item["cell"] == cell) for cell in PAIR_CELLS},
        "pairs_with_an_expectation_before_and_an_interpretation_after_of_the_same_indicator": sum(
            1 for item in rows if item["cell"] == BOTH_SIDES
            and item["about_the_same_indicator"]["the_same_indicator_and_the_encounter_moved_it"]),
        "adaptation": adapted,
        "adaptation_by_cell": {cell: sum(1 for item in adapted if item["cell"] == cell)
                               for cell in ADAPTATION_CELLS},
        "the_review_after_the_encounter": answers_of(record) if record is not None else None,
        "review_fields": review_fields(),
        "limitation_classes": {name: {"meaning": mre.LIMITATION_MEANING[name],
                                      "what_would_close_it": mre.LIMITATION_WOULD_CLOSE_IT[name]}
                               for name in mre.LIMITATION_CLASSES},
        "limitation_precedence": list(mre.LIMITATION_PRECEDENCE),
        "limitations_by_class": _limitations_by_class(rows, adapted),
        "cells_are_not_grades": ADAPTATION_IS_NOT_A_LADDER,
        "the_counts_are_of_the_record": (
            "Cada conteo dice cuántos pares del REGISTRO quedaron en cada celda de este encuentro. No se suman "
            "entre sí, no se dividen por nada, no se comparan con los de otro encuentro y ninguno mide a nadie: un "
            "mismo residente diciendo lo mismo en dos casos distintos da dos conteos distintos, porque lo que "
            "cambia es el material."),
        "what_this_is_not": list(WHAT_THIS_IS_NOT),
        "approval": PROPOSED,
    }
    body["reading_digest"] = ct.digest(body)
    return body


def _limitations_by_class(rows: Sequence[Mapping], adapted: Sequence[Mapping]) -> dict:
    """Cuántas ausencias quedaron explicadas por cada una de las cuatro clases, y cuántas por ninguna."""
    found = {name: 0 for name in mre.LIMITATION_CLASSES}
    found[mre.NONE_OF_THE_FOUR] = 0
    for item in rows:
        for place in (item["expectation_before_the_result"].get("limitation"),
                      item["interpretation_of_the_response"].get("limitation"),
                      item["about_the_same_indicator"].get("limitation")):
            name = (place or {}).get("class")
            if name in found:
                found[name] += 1
    for item in adapted:
        name = (item.get("limitation") or {}).get("class")
        if name in found:
            found[name] += 1
    return found


# == las guardas de salida ==========================================================================================
#: Palabras que ninguna salida de este módulo puede llevar. Las del registro (`clinical_trace`) más las del puntaje.
FORBIDDEN_WORDS: tuple = tuple(ct.FORBIDDEN_MODEL_CLAIMS) + (
    "insufficient performance", "desempeño insuficiente", "porcentaje", "percentage", "percent", "ranking",
    "puntaje", "calificación", "nota final", "average", "promedio", "out of 4", "out of four")


def score_problems(value: Any) -> list:
    """Cada sitio de la salida donde aparece una palabra de puntaje o de juicio. Vacío es lo único aceptable.

    Las palabras del propio residente nunca se revisan: son suyas. Tampoco se revisan las rutas de procedencia
    (`source`, `path`): el nombre de un archivo o de un módulo es de dónde sale un dato, no una afirmación. Se
    revisa lo que ESTE módulo afirma, que es lo único de lo que responde.
    """
    problems = []

    def walk(node: Any, path: str) -> None:
        if isinstance(node, Mapping):
            for key in node:
                if str(key) in ("quoted", "question", "the_question_it_answers", "answers", "evidence", "source",
                                "path", "prospective_evidence", "retrospective_evidence", "pieces_the_gate_refused",
                                "words_the_later_entry_carries_that_are_not_counted"):
                    continue
                walk(node[key], f"{path}.{key}")
            return
        if isinstance(node, (list, tuple)):
            for index, item in enumerate(node):
                walk(item, f"{path}[{index}]")
            return
        if isinstance(node, str):
            said = node.lower()
            for word in FORBIDDEN_WORDS:
                if word in said:
                    problems.append({"path": path, "word": word, "text": node})

    walk(value, "$")
    return problems


def the_count_follows_the_material(first: Mapping, second: Mapping) -> dict:
    """Dos lecturas de LO MISMO dicho en dos encuentros distintos: si el conteo cambia, no mide a la persona.

    El control que el encargo pide del lado de «ningún puntaje». Quien llama trae dos registros con el MISMO texto
    del residente y distinto material del encuentro; esta función sólo dice qué conteo dio cada uno y qué se sigue.
    """
    return {
        "the_same_words": True, "counts": {"first": dict(first.get("pairs_by_cell") or {}),
                                           "second": dict(second.get("pairs_by_cell") or {})},
        "pairs": {"first": len(first.get("pairs") or ()), "second": len(second.get("pairs") or ())},
        "the_counts_differ": dict(first.get("pairs_by_cell") or {}) != dict(second.get("pairs_by_cell") or {})
                             or len(first.get("pairs") or ()) != len(second.get("pairs") or ()),
        "what_follows": ("El mismo residente, con las mismas palabras, da conteos distintos según lo que el "
                         "encuentro ofreció. Un conteo que se mueve con el material no ordena a dos personas, y "
                         "por eso este módulo no da ninguna cifra por residente."),
        "approval": PROPOSED,
    }


def report(trace: Mapping, *, record: Mapping | None = None) -> dict:
    """Todo lo de arriba en una sola llamada, sin modelo, sin azar y sin reloj."""
    reading = read(trace, record=record)
    return {"schema": "management_reasoning_adaptation_report_v1", "version": VERSION,
            "reading": reading, "material": material(),
            "score_problems": score_problems(reading), "approval": PROPOSED}
