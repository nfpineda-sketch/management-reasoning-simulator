"""Qué lleva de verdad el registro determinista en un encuentro REAL, campo por campo, y por qué lo que falta falta.

EL ENCARGO, Y LA PREMISA QUE NO SE PUDO VERIFICAR
-------------------------------------------------
El apartado 28 del mandato habla de **doce** cosas observables. **Esa lista no está en el repositorio**, y
`TD-2352` ya lo dejó medido y dicho. Aquí no se inventan doce nombres para parecer completo: se mide sobre lo que el
árbol **declara**, que son las **ocho** piezas del mandato del 2026-12-30
(`test_management_trace_eight_pieces_analysis.EIGHT_PIECES`) y las **siete** dimensiones del razonamiento
(`test_reasoning_evidence.DIMENSIONS`), y se dice qué no se pudo medir.

LA PREGUNTA NUEVA, QUE NINGUNA CAPA ANTERIOR CONTESTA
-----------------------------------------------------
Las dos capas que ya existen miran otra cosa:

* `test_management_trace_eight_pieces_analysis.pieces()` mide **qué campo del registro lleva cada pieza**, derivado de
  las declaraciones. Es estructural: contesta «¿existe dónde ponerlo?», no «¿hay algo puesto?».
* `test_curricular_formative_exercise_analysis.pieces_that_reach_the_offered_reading()` mide cuáles llegan a la
  **lectura curricular** que se ofrece. Es la frontera registro/lectura, no la ocupación del registro.

Esta capa mide la tercera: **sobre el material real, ¿qué campo lleva un valor y cuál queda vacío, y por qué.** La
unidad es el **campo**, no la pieza, porque una pieza con dos campos de los que sólo uno se llena no está «presente»
ni «ausente», y decir cualquiera de las dos cosas sería falso. Las piezas se agregan desde los campos y se dice
cuántos de los suyos llevan algo.

LAS CUATRO RAZONES, Y LA QUINTA QUE NO ES UNA RAZÓN DEL SIMULADOR
------------------------------------------------------------------
Para lo vacío se reutilizan las **cuatro clases de limitación** que el repositorio ya declara y mide
(`test_reasoning_evidence.LIMITATION_CLASSES`, con su precedencia declarada), llamadas con hechos ya medidos sobre el
registro y nunca con una apreciación. Y se separa de ellas, con su propio estado, el caso en que el campo existe, la
casilla lo pregunta y **el residente no escribió nada**: eso es `NOT_EXPRESSED`, que el propio registro define como
«no es una omisión y no es un fallo», y **no** es una limitación del simulador ni un hallazgo sobre la persona.

LO QUE ESTA CAPA NO HACE
-------------------------
No añade ninguna casilla, ninguna pregunta y ningún campo: lo que exigiría una es una decisión docente y se declara
como tal. No toca `clinical_trace`, ni el lector, ni `clinical_core/`, ni la aplicación. No persiste nada. No aprueba
ningún marco ni concede ninguna etapa. No usa IA. **No puntúa**: `score_problems` recorre la salida entera y pide
cero, y ninguna cifra de aquí ordena, compara ni califica a nadie. Todo lo que devuelve queda `PROPOSED_NOT_APPROVED`.
"""
from __future__ import annotations

from typing import Any, Mapping, Sequence

import clinical_trace as ct
import curricular_behaviors as cb
import curricular_view as cv
import test_management_trace_eight_pieces_analysis as ep
import test_reasoning_evidence as mre

VERSION = "TP-1"
NOT_APPROVED = cb.PROPOSED

#: Dicho una vez, porque es la premisa del encargo que no se pudo verificar contra el árbol.
THE_TWELVE_ARE_NOT_IN_THE_TREE = (
    "El apartado 28 enumera DOCE cosas observables y esa lista no está en el repositorio (`TD-2352`). Esta capa "
    "mide sobre las OCHO piezas que el árbol declara y sobre las SIETE dimensiones del razonamiento, que son lo "
    "único declarado, y lo dice en vez de inventar doce nombres.")


# == 1 · los estados de ocupación de un campo, derivados del vocabulario del propio registro =========================
#: Ninguno es un grado, ninguno ordena y ninguno es un juicio sobre nadie. Los cuatro salen de lo que el registro ya
#: distingue: un valor, `NOT_EXPRESSED`, `NOT_RECORDED`/procedencia desconocida, y la ausencia del campo.
CARRIES = "A_VALUE_IS_THERE"
NOT_EXPRESSED = "THE_FIELD_IS_THERE_A_BOX_CAN_FILL_IT_AND_THE_RESIDENT_WROTE_NOTHING"
NOTHING_RECORDED = "THE_FIELD_IS_THERE_AND_THE_ENCOUNTER_RECORDED_NOTHING_WHERE_THE_VALUE_WOULD_BE"
NO_FIELD = "NO_FIELD_OF_THIS_VERSION_OF_THE_RECORD_CARRIES_IT"
POPULATION_STATES: tuple = (CARRIES, NOT_EXPRESSED, NOTHING_RECORDED, NO_FIELD)

POPULATION_MEANING: dict = {
    CARRIES: "El campo lleva un valor, y la procedencia dice quién lo puso.",
    NOT_EXPRESSED: ("El registro guardó `NOT_EXPRESSED` bajo la procedencia del residente: el campo existe y no "
                    "lleva palabras. El propio registro lo define como «no es una omisión y no es un fallo». **No "
                    "es un hallazgo sobre el residente.** Pero leerlo como SU silencio sólo es correcto si alguna "
                    "casilla de pantalla se lo preguntó: si ninguna lo hace, lo que no produjo nada fue la "
                    "composición del texto libre, y entonces el vacío es del mecanismo. Los dos casos van "
                    "separados, porque confundirlos atribuiría a una persona un silencio que nadie le pidió romper."),
    NOTHING_RECORDED: ("El campo existe en esta versión del registro y el encuentro no guardó nada donde estaría: "
                       "valor nulo o `NOT_RECORDED`, con la procedencia en desconocida. Es del mecanismo, no de la "
                       "persona."),
    NO_FIELD: ("Ninguna ruta de un paso de esta versión del registro (`curricular_view.STEP_PATHS`) lleva esto. Una "
               "pieza sin campo no es una conducta ausente."),
}

#: Quién puso el valor, con las palabras de la procedencia del registro y sin traducir ninguna a la otra. Es la
#: distinción que el apartado 28 exige: lo que produjo el motor NUNCA se cuenta como lo que hizo la persona.
THE_PERSON = "THE_RESIDENT_WROTE_IT"
THE_SIMULATOR = "THE_SIMULATOR_PRODUCED_IT"
THE_MODEL = "A_MODEL_DERIVED_IT"
UNATTRIBUTED = "THE_RECORD_DOES_NOT_SAY_WHO_PUT_IT"
WHO: dict = {ct.RESIDENT_EXPRESSED: THE_PERSON, ct.OBSERVED: THE_SIMULATOR, ct.AUTHORED: THE_SIMULATOR,
             ct.MODEL_DERIVED: THE_MODEL, ct.UNKNOWN: UNATTRIBUTED}

WHO_MEANING: dict = {
    THE_PERSON: "Palabras del residente, citadas y no reescritas.",
    THE_SIMULATOR: ("Lo produjo el encuentro: el reloj, el libro de órdenes, el motor o el propio caso. No es "
                    "conducta de nadie y no se lee como tal."),
    THE_MODEL: ("Lo derivó un modelo del simulador. El apartado 28 prohíbe atribuírselo al residente, y por eso "
                "viaja bajo su propia clave."),
    UNATTRIBUTED: "No hay valor, así que no hay a quién atribuirlo.",
}


# == 2 · los campos que se miden, tomados de las declaraciones y no elegidos aquí ===================================
def fields_of_the_pieces() -> dict:
    """Los campos de cada una de las ocho piezas, leídos de la dimensión que `EIGHT_PIECES` ya le asigna.

    Esta función **no elige** ningún campo: `ep.pieces()` ya dice cuáles son, y aquí sólo se recogen con la pieza.
    """
    rows = []
    for row in ep.pieces()["pieces"]:
        rows.append({"piece": row["piece"], "dimension": row["dimension"], "fields": tuple(row["fields"]),
                     "a_box_asks_for_it": bool(row["a_box_asks_for_it"]),
                     "structural_state": row["state"]})
    fields = tuple(sorted({f for row in rows for f in row["fields"]}))
    return {"version": VERSION, "pieces": rows, "count": len(rows), "fields": fields,
            "every_field_is_a_path_of_a_step": all(f in cv.STEP_PATHS for f in fields),
            "where_they_come_from": ("`test_management_trace_eight_pieces_analysis.pieces()`, que a su vez los lee de "
                                     "`test_reasoning_evidence.DIMENSIONS`. Ninguna tabla de este módulo asigna un "
                                     "campo a una pieza."),
            "the_twelve": THE_TWELVE_ARE_NOT_IN_THE_TREE, "approval": NOT_APPROVED}


def _carried(step: Mapping, path: str) -> dict:
    """El estado de ocupación de UN campo en UN paso, derivado del registro y no declarado."""
    if path not in cv.STEP_PATHS:
        return {"state": NO_FIELD, "provenance": None, "who": UNATTRIBUTED}
    found = mre._at(step, path)
    if isinstance(found, Mapping) and "value" in found:
        value, provenance = found.get("value"), str(found.get("provenance") or ct.UNKNOWN)
        if value in (None, "", (), [], {}, ct.NOT_RECORDED):
            state = NOTHING_RECORDED
        elif value == ct.NOT_EXPRESSED:
            state = NOT_EXPRESSED
        else:
            state = CARRIES
        row = {"state": state, "provenance": provenance,
               "who": WHO.get(provenance, UNATTRIBUTED) if state == CARRIES else UNATTRIBUTED}
        for key in ("how", "how_label", "own_words"):
            if isinstance(found.get(key), (str, bool)):
                row[key] = found[key]
        return row
    # una ruta compuesta (`reasoning`, `observed`) no es un campo con valor: lleva algo si alguno de los suyos lo lleva
    if isinstance(found, Mapping):
        inner = [key for key, item in found.items()
                 if isinstance(item, Mapping) and item.get("value") not in
                 (None, "", ct.NOT_EXPRESSED, ct.NOT_RECORDED)]
        return {"state": CARRIES if inner else NOTHING_RECORDED, "provenance": None,
                "who": UNATTRIBUTED, "the_inner_fields_that_carry": tuple(sorted(inner)),
                "it_is_a_group_not_a_field": True}
    return {"state": NOTHING_RECORDED, "provenance": None, "who": UNATTRIBUTED}


# == 3 · por qué lo vacío está vacío, con las cuatro clases que el repositorio ya declara ============================
def _why_empty(trace: Mapping, step: Mapping, path: str, state: str, *, asked: bool) -> dict:
    """La razón de un campo vacío, compuesta SÓLO de hechos ya medidos sobre el registro.

    `NOT_EXPRESSED` no recibe ninguna de las cuatro: el campo estaba, la casilla podía llenarlo y la persona no
    escribió. Decir ahí «limitación» sería convertir un silencio en un defecto de alguien.
    """
    if state == CARRIES:
        return {}
    if state == NOT_EXPRESSED and asked:
        # Una casilla de pantalla se lo preguntó y no escribió. Ninguna de las cuatro clases lo explica, y decir
        # «limitación» aquí convertiría un silencio en un defecto de alguien.
        return {"limitation": None, "is_one_of_the_four_classes": False,
                "a_box_on_screen_asked_for_it": True,
                "why": ("El campo existe, una de las cuatro casillas de pantalla lo pregunta y no lleva palabras. "
                        "Ninguna de las cuatro limitaciones del simulador lo explica, porque no hay nada que el "
                        "simulador dejara de ofrecer ni de guardar."),
                "what_it_is_not": ("Una omisión, un fallo, una conducta ausente ni un hallazgo sobre la persona. El "
                                   "registro lo dice con esas palabras."),
                "approval": NOT_APPROVED}
    if state == NOT_EXPRESSED:
        # Ninguna casilla lo pregunta: la aplicación compone esta ranura del texto libre y la composición no produjo
        # nada. El vacío es del MECANISMO, y leerlo como silencio del residente sería atribuirle algo que nadie le
        # pidió. Es la misma clase que el repositorio ya declara para el mecanismo de captura.
        found = mre.limitation(offered=True, record_has_no_field=(
            f"Ninguna de las cuatro casillas de pantalla pregunta por `{path}`: la aplicación la COMPONE del texto "
            f"libre del residente y en este paso la composición no produjo nada. El registro lo guarda como "
            f"`NOT_EXPRESSED` bajo la procedencia del residente, de modo que quien lea ese valor sin mirar si "
            f"alguna casilla lo pregunta leerá como silencio de una persona lo que es un vacío del mecanismo."))
        row = dict(found)
        row["a_box_on_screen_asked_for_it"] = False
        row["it_must_not_be_read_as_the_residents_silence"] = (
            "Nadie se lo preguntó. `NOT_EXPRESSED` aquí dice que la composición no produjo nada, no que la persona "
            "callara.")
        row["approval"] = NOT_APPROVED
        return row
    steps = list(trace.get("steps") or ())
    offered = bool(mre._minute(step, "advance_minutes")) and step["n"] < len(steps)
    found = mre.limitation(
        offered=offered,
        why_no_opportunity=(None if offered else
                            ("El reloj no avanzó tras esta decisión, o no hubo un paso posterior donde el residente "
                             "pudiera decir nada.")),
        simulator_decided=mre._limitation_kinds(step),
        record_has_no_field=(f"`{path}` no es una ruta de un paso de {ct.VERSION}." if state == NO_FIELD else None),
        runtime_recorded_nothing=(state == NOTHING_RECORDED),
    )
    row = dict(found)
    row["the_box_that_would_ask_it"] = (
        "Una de las cuatro casillas de pantalla la pregunta, y aun así el encuentro no guardó nada." if asked else
        "**Ninguna** de las cuatro casillas de pantalla la pregunta: esta ranura la COMPONE la aplicación a partir "
        "del texto libre, y en este paso la composición no produjo nada. Componer no es preguntar.")
    row["approval"] = NOT_APPROVED
    return row


def population(trace: Mapping, *, encounter: str) -> dict:
    """La tabla de ocupación de un encuentro: un renglón por paso y por campo, con su estado y su razón."""
    asked = set(ep.questions_on_screen()["paths_a_box_asks_for"])
    declared = fields_of_the_pieces()
    cells, rows = [], []
    for step in trace.get("steps") or ():
        for item in declared["pieces"]:
            carried = {path: _carried(step, path) for path in item["fields"]}
            for path, state in carried.items():
                cell = {"encounter": encounter, "step": step["n"],
                        "decision_minute": mre._minute(step, "decision_minute"),
                        "piece": item["piece"], "dimension": item["dimension"], "field": path,
                        "a_box_asks_for_this_field": path in asked, **state}
                cell["meaning"] = POPULATION_MEANING[state["state"]]
                cell["who_means"] = WHO_MEANING[cell["who"]]
                cell["why_it_is_empty"] = _why_empty(trace, step, path, state["state"],
                                                     asked=path in asked) or None
                cells.append(cell)
            carrying = tuple(sorted(p for p, s in carried.items() if s["state"] == CARRIES))
            rows.append({"encounter": encounter, "step": step["n"], "piece": item["piece"],
                         "dimension": item["dimension"],
                         "fields": item["fields"], "fields_that_carry": carrying,
                         "how_many_of_its_fields_carry": f"{len(carrying)} de {len(item['fields'])}",
                         "every_field_carries": len(carrying) == len(item["fields"]) and bool(item["fields"]),
                         "no_field_carries": not carrying,
                         "what_that_is_not": ("«Ningún campo lleva» no es «el residente no lo hizo», y «todos "
                                              "llevan» no es que lo hiciera bien. Es ocupación del registro.")})
    return {"version": VERSION, "encounter": encounter, "cells": cells, "pieces_by_step": rows,
            "cell_count": len(cells), "approval": NOT_APPROVED}


# == 4 · la reflexión posterior, que es otra fuente y nunca entra en la tabla =======================================
REFLECTION_IS_ANOTHER_SOURCE = (
    "La reflexión que el residente escribe DESPUÉS del encuentro (`decision_review` del intento) no es conducta "
    "dentro de él. Viaja bajo su propia fuente, con el minuto de la decisión de la que habla y no el de cuándo la "
    "escribió, y **no ocupa ningún campo de ningún paso**: por eso no aparece ni puede aparecer en la tabla de "
    "ocupación. Mezclarla con la conducta es exactamente lo que el apartado 28 prohíbe.")


def _texts_written_in_the_review(record: Mapping | None) -> list:
    """Las frases que el intento guardó en la revisión posterior, leídas del propio intento y no reescritas."""
    session = dict((dict(record or {}).get("payload") or {}).get("session") or {})
    found = []
    for value in (session.get("precomparison_decision_review") or {}).values():
        if isinstance(value, Mapping):
            found += [str(item).strip() for item in value.values() if str(item or "").strip()]
        elif str(value or "").strip():
            found.append(str(value).strip())
    return found


def _texts_carried_by_the_steps(traces: Mapping) -> list:
    """Todo texto que un campo de un paso lleva de verdad, sobre los campos de las ocho piezas."""
    paths = fields_of_the_pieces()["fields"]
    found = []
    for trace in traces.values():
        for step in trace.get("steps") or ():
            for path in paths:
                item = mre._at(step, path)
                if isinstance(item, Mapping) and isinstance(item.get("value"), str):
                    if item["value"] not in (ct.NOT_EXPRESSED, ct.NOT_RECORDED):
                        found.append({"path": path, "step": step["n"], "text": item["value"].strip()})
    return found


def the_reflection_is_not_in_the_record_of_the_steps(record: Mapping | None, traces: Mapping) -> dict:
    """Que ninguna palabra de la reflexión posterior haya aterrizado en un campo de un paso del encuentro.

    Se mide **por el texto** y no se afirma: cada frase guardada en la revisión se busca entre las que los campos de
    los pasos llevan de verdad. El control positivo de esta medición vive en la prueba, que mete una de esas frases
    en una casilla y comprueba que la medición la encuentra.
    """
    written = _texts_written_in_the_review(record)
    carried = _texts_carried_by_the_steps(traces)
    landed = [{"text": text[:120], **row} for text in written for row in carried
              if text and (text == row["text"] or text in row["text"])]
    answers = cb.reflection_of(record or {})
    return {"version": VERSION,
            "answers_written_in_the_review": len(written),
            "texts_the_steps_carry": len(carried),
            "answers_that_landed_in_a_field_of_a_step": tuple(landed),
            "it_never_lands": landed == [],
            "its_own_source": answers.get("source"),
            "answers_by_question": answers.get("answers_by_question"),
            "the_block_flag_is_not_the_evidence": answers.get("the_block_flag_is_not_the_evidence"),
            "what_this_is": REFLECTION_IS_ANOTHER_SOURCE, "approval": NOT_APPROVED}


# == 5 · el resumen sobre TODO el material real =====================================================================
def over(traces: Mapping) -> dict:
    """La lectura de los encuentros reales juntos, sin sumar a ciegas lo que es de fuentes distintas."""
    tables = {name: population(trace, encounter=name) for name, trace in traces.items()}
    cells = [cell for table in tables.values() for cell in table["cells"]]
    by_state = {state: [c for c in cells if c["state"] == state] for state in POPULATION_STATES}
    by_who = {who: [c for c in cells if c["state"] == CARRIES and c["who"] == who]
              for who in (THE_PERSON, THE_SIMULATOR, THE_MODEL, UNATTRIBUTED)}
    never: list = []
    for path in fields_of_the_pieces()["fields"]:
        of_this_field = [c for c in cells if c["field"] == path]
        if of_this_field and not any(c["state"] == CARRIES for c in of_this_field):
            state = of_this_field[0]["state"]
            never.append({"field": path, "in_every_step_it_is": state,
                          "steps": len(of_this_field),
                          "a_box_asks_for_it": of_this_field[0]["a_box_asks_for_this_field"],
                          "why": (of_this_field[0].get("why_it_is_empty") or {}).get("why"),
                          "class": (of_this_field[0].get("why_it_is_empty") or {}).get("class")})
    always = [path for path in fields_of_the_pieces()["fields"]
              if [c for c in cells if c["field"] == path]
              and all(c["state"] == CARRIES for c in cells if c["field"] == path)]
    return {
        "version": VERSION, "encounters": tuple(sorted(traces)), "tables": tables,
        "cell_count": len(cells),
        "by_state": {state: len(found) for state, found in by_state.items()},
        # Una misma ruta puede ser campo de DOS piezas (`expected_by_resident` lo es de la expectativa y de la
        # interpretación), así que la cuenta de celdas no es la de campos distintos. Se dice para que no se lea mal.
        "distinct_field_and_step_pairs": len({(c["encounter"], c["step"], c["field"]) for c in cells}),
        "a_field_can_belong_to_two_pieces": ("Las ocho piezas comparten campos, de modo que una ruta aparece más de "
                                             "una vez en el mismo paso. La cuenta de celdas cuenta pares "
                                             "pieza×campo, no campos distintos, y las dos cifras van juntas."),
        # Los dos sentidos de `NOT_EXPRESSED`, separados: sólo uno se puede leer como silencio de la persona.
        "silence_of_the_resident_in_a_field_a_box_asks_for": len(
            [c for c in by_state[NOT_EXPRESSED]
             if (c.get("why_it_is_empty") or {}).get("a_box_on_screen_asked_for_it")]),
        "empty_composition_in_a_field_no_box_asks_for": len(
            [c for c in by_state[NOT_EXPRESSED]
             if not (c.get("why_it_is_empty") or {}).get("a_box_on_screen_asked_for_it")]),
        "by_who": {who: len(found) for who, found in by_who.items()},
        "the_unattributed_carried_cells_are_group_paths": tuple(
            sorted({c["field"] for c in by_who[UNATTRIBUTED]})),
        "every_unattributed_carried_cell_is_a_group_path": all(
            c.get("it_is_a_group_not_a_field") for c in by_who[UNATTRIBUTED]),
        "the_four_who_add_up_to_the_carried_cells": (
            sum(len(found) for found in by_who.values()) == len(by_state[CARRIES])),
        "no_carried_cell_is_attributed_to_the_resident_without_its_provenance": all(
            c["provenance"] == ct.RESIDENT_EXPRESSED for c in by_who[THE_PERSON]),
        "model_derived_cells": len(by_who[THE_MODEL]),
        "why_no_cell_is_model_derived": (
            "La aplicación construye el registro con `NO_PROFILE`, de modo que `expected_by_model` queda vacío. El "
            "campo EXISTE y se llena cuando se pasa un perfil, así que su ausencia aquí dice algo en vez de no "
            "decir nada: es la garantía del apartado 28 medida, no supuesta. El control está en la prueba."),
        "fields_that_never_carry_in_any_real_step": tuple(never),
        "fields_that_carry_in_every_real_step": tuple(always),
        "the_twelve": THE_TWELVE_ARE_NOT_IN_THE_TREE,
        "what_this_is_not": ("Un inventario de lo que al residente le falta, ni una medida de nadie. Es qué lleva el "
                            "registro y qué no, campo por campo, con la razón de lo vacío."),
        "approval": NOT_APPROVED,
    }


# == 5b · la expectativa del modelo, que es un campo de otra pieza y de nadie más ====================================
#: Es la garantía del apartado 28 medida y no supuesta, y hay que decir POR QUÉ el cero de arriba es cero.
def the_model_expectation_is_a_field_of_its_own(traces: Mapping) -> dict:
    """Dónde vive la expectativa del modelo, y por qué ninguna celda de la tabla puede llevarla.

    Tres hechos, cada uno medido sobre el árbol y ninguno declarado aquí:

    1. `expected_by_model` **es** una ruta de un paso de esta versión del registro, así que el campo existe;
    2. **ninguna** de las ocho piezas lo nombra entre sus campos, de modo que la tabla de ocupación no puede
       llevarlo aunque estuviera lleno: la separación es estructural, no una consecuencia de que esté vacío;
    3. la aplicación construye el registro con `clinical_trace_view.PROFILE`, que **es** `NO_PROFILE`, de modo que
       en la pantalla tampoco se llena.

    El control de que el campo SÍ se llena con un perfil vive en la prueba: sin él, «0 filas del modelo» no diría
    nada, porque un campo que nunca se llena no demuestra ninguna separación.
    """
    import clinical_trace_view as ctv
    fields = set(fields_of_the_pieces()["fields"])
    carried = []
    for name, trace in traces.items():
        for step in trace.get("steps") or ():
            item = mre._at(step, "expected_by_model") or {}
            if item.get("value") not in (None, "", (), [], {}):
                carried.append({"encounter": name, "step": step["n"], "provenance": item.get("provenance")})
    return {"version": VERSION,
            "the_field_exists": "expected_by_model" in cv.STEP_PATHS,
            "it_is_a_field_of_one_of_the_eight_pieces": "expected_by_model" in fields,
            "the_resident_expectation_is_a_different_field": "expected_by_resident" in fields,
            "the_application_reads_with_no_profile": ctv.PROFILE is ct.NO_PROFILE,
            "steps_of_the_real_material_that_carry_it": tuple(carried),
            "why_it_matters": ("El apartado 28 prohíbe atribuir información del modelo al residente. El registro las "
                               "mantiene en DOS campos distintos, y la lectura de las ocho piezas no nombra el del "
                               "modelo: por eso ninguna celda puede confundirlos. Que además esté vacío en el "
                               "material real es una segunda barrera, no la primera."),
            "approval": NOT_APPROVED}


# == 6 · lo que exigiría una casilla nueva, declarado y NO añadido ==================================================
#: Una pieza cuya única vía sería preguntar algo que el encuentro hoy no pregunta. Se declara como decisión docente,
#: con el precedente que ya existe (`TD-280` a `TD-284`), y **no se añade**: este módulo no toca la aplicación.
def what_would_need_a_new_box(summary: Mapping) -> dict:
    rows = []
    for item in summary["fields_that_never_carry_in_any_real_step"]:
        rows.append({
            "field": item["field"],
            "a_box_asks_for_it": item["a_box_asks_for_it"],
            "what_it_would_take": (
                "Una casilla o una pregunta nueva en el encuentro, que **no se añade aquí**: cambia lo que ve el "
                "residente y es decisión docente, con el precedente de `TD-280` a `TD-284`."
                if not item["a_box_asks_for_it"] else
                "Nada nuevo en pantalla: la casilla ya está, y lo que falta es material de encuentros reales donde "
                "alguien la llene. Ampliar el material exige el piloto, que está pospuesto (`FD-MANDATE-01`)."),
            "it_is_not": "Una propuesta aprobada. Queda PROPOSED_NOT_APPROVED y la adopción es decisión docente.",
        })
    return {"version": VERSION, "rows": tuple(rows), "count": len(rows),
            "nothing_here_is_added": ("Ninguna casilla, ninguna pregunta y ningún campo se añaden en este módulo ni "
                                      "en su prueba. Se declara lo que haría falta y se deja la decisión donde está."),
            "approval": NOT_APPROVED}


# == 6b · la reflexión posterior en PRODUCCIÓN: quién la lee y con qué condición ======================================
#: Los dos módulos de producción que leen la reflexión posterior del intento. Se nombran, porque la afirmación de que
#: «nadie la mezcla con la conducta» hay que medirla sobre ellos y no suponerla.
PRODUCTION_READERS_OF_THE_REFLECTION: tuple = ("objectives", "curriculum")


def the_reflection_in_production() -> dict:
    """Cómo tratan la reflexión posterior los dos módulos de producción que la leen, medido ejecutándolos.

    Dos cosas distintas, y las dos importan para el apartado 28:

    1. **¿La mezclan con la conducta?** Se mide sobre la salida real: `objectives.evidence_items` la devuelve bajo
       `kind: "reflection"`, separada de `kind: "decision"`, y `curriculum.evidence_summary` bajo su propia clave.
    2. **¿Con qué condición la cuentan?** Las dos exigen que las **cuatro** respuestas lleven algo. Como de las
       cuatro preguntas sólo **una** pregunta por lo que ya pasó (`TD-281`), una reflexión que conteste **sólo** esa
       no aparece en ninguna de las dos salidas. Eso **no** es un fallo de nadie ni se lee como tal: es que la
       evidencia de haber mirado atrás está condicionada a tres respuestas que miran adelante.
    """
    import curriculum
    import objectives
    fields = tuple(objectives._REVIEW_FIELDS)
    full = {name: f"algo en {name}" for name in fields}
    only_backward = {name: ("the refill stayed long after the pressure rose" if name == fields[0] else "")
                     for name in fields}
    rows = []
    for label, answers in (("the_four_prompts_carry_something", full),
                           ("only_the_one_question_that_asks_about_what_already_happened", only_backward)):
        payload = {"session": {"precomparison_decision_review": {"decision-2": dict(answers)},
                               "management_trace": []}}
        items = [item for item in objectives.evidence_items(payload) if item.get("kind") == "reflection"]
        decisions = [item for item in objectives.evidence_items(payload) if item.get("kind") == "decision"]
        summary = curriculum.evidence_summary(payload)
        rows.append({"answers": label,
                     "objectives_reflection_items": len(items),
                     "objectives_decision_items": len(decisions),
                     "curriculum_reflection_keys": tuple(summary["recorded"]["reflection"]),
                     "the_reflection_travels_under_its_own_kind": all(
                         item.get("kind") == "reflection" for item in items)})
    return {"version": VERSION, "readers": PRODUCTION_READERS_OF_THE_REFLECTION,
            "review_fields": fields, "rows": tuple(rows),
            "it_is_never_merged_with_conduct": all(row["the_reflection_travels_under_its_own_kind"]
                                                   for row in rows),
            "both_readers_require_every_prompt": (rows[1]["objectives_reflection_items"] == 0
                                                  and rows[1]["curriculum_reflection_keys"] == ()),
            "what_that_means": ("De las cuatro preguntas de la revisión, **una** pregunta por lo que ya pasó. Las "
                               "dos lecturas de producción exigen las cuatro, de modo que una reflexión que "
                               "conteste sólo esa no aparece en ninguna. No se lee como un fallo de nadie: una "
                               "ausencia nunca es un fallo. Lo que se dice es que la evidencia de haber mirado "
                               "atrás está condicionada a tres respuestas que miran adelante, y que cambiar esa "
                               "condición cambia lo que la pantalla docente lista: es decisión docente y aquí no "
                               "se toma."),
            "what_this_layer_did_not_do": ("No cambiar la condición, no tocar `objectives.py` ni `curriculum.py`, y "
                                           "no tocar la marca del bloque que `app.py` escribe."),
            "approval": NOT_APPROVED}


# == 6c · el mapeo al revés del currículo, medido contra la ocupación real ===========================================
def population_of_paths(traces: Mapping, paths: Sequence[str]) -> dict:
    """La ocupación de CUALQUIER conjunto de rutas del registro sobre el material real, con el mismo criterio.

    Es la misma derivación que la tabla de las ocho piezas, aplicada a las rutas que otra capa declare. Ninguna ruta
    se elige aquí: se reciben.
    """
    rows = []
    for path in paths:
        states = []
        for name, trace in traces.items():
            for step in trace.get("steps") or ():
                states.append(_carried(step, str(path))["state"])
        rows.append({"path": str(path), "steps": len(states),
                     "steps_that_carry": states.count(CARRIES),
                     "it_never_carries": CARRIES not in states,
                     "states": tuple(sorted(set(states)))})
    return {"version": VERSION, "rows": tuple(rows), "count": len(rows),
            "paths_that_never_carry": tuple(row["path"] for row in rows if row["it_never_carries"]),
            "approval": NOT_APPROVED}


def the_reverse_mapping_against_the_real_material(traces: Mapping) -> dict:
    """Cuáles de las filas del mapeo al revés tienen, hoy, algo que leer en un encuentro real.

    El mapeo al revés de Medicina Interna / Hospital Medicine (`FD-IM-02`) declara una fila por campo del registro
    que el léxico compartido puede ligar, con la **competencia vacía** porque ningún documento verificado la puede
    llenar todavía. Esta capa añade la pregunta que faltaba y que no depende de ningún documento: **de esas filas,
    cuáles lleva de verdad un encuentro real y cuáles están vacías en los seis pasos del material**.

    Importa porque una fila que ningún encuentro llena seguiría vacía aunque mañana llegara el documento verificado:
    lo que le falta no es la competencia, es material. Y distinguirlas es lo que impide que quien rellene esa tabla
    crea que cada fila es una observación disponible.

    **No** decide ninguna fila, **no** declara ningún documento verificado y **no** asigna ninguna competencia: la
    columna sigue vacía y el estado sigue siendo el que esa capa declara.
    """
    import test_curricular_internal_medicine_analysis as im
    slots = im.record_slots()
    found = population_of_paths(traces, [slot["records_in"] for slot in slots])
    by_path = {row["path"]: row for row in found["rows"]}
    rows = []
    for slot in slots:
        row = by_path[slot["records_in"]]
        rows.append({"records_in": slot["records_in"],
                     "competency": slot["competency"], "state": slot["state"],
                     "is_context_not_conduct": slot["is_context_not_conduct"],
                     "steps_of_the_real_material_that_carry_it": row["steps_that_carry"],
                     "it_never_carries_in_the_real_material": row["it_never_carries"]})
    never = tuple(r["records_in"] for r in rows if r["it_never_carries_in_the_real_material"])
    return {"version": VERSION, "rows": tuple(rows), "count": len(rows),
            "rows_with_something_to_read_in_a_real_encounter": len(rows) - len(never),
            "rows_empty_in_every_real_step": never,
            "every_competency_column_is_still_empty": all(row["competency"] is None for row in rows),
            "every_state_is_still_awaiting": all(row["state"] == im.AWAITING for row in rows),
            "what_this_adds": ("La pregunta que el mapeo al revés no podía contestar desde el documento: qué filas "
                               "tienen hoy algo que leer. Una fila vacía en los seis pasos no está esperando una "
                               "competencia: está esperando material, y el piloto con residentes está pospuesto."),
            "what_this_is_not": ("Una decisión sobre ninguna fila, una competencia asignada, un documento declarado "
                                 "verificado ni una razón para quitar filas de esa tabla. La columna de la "
                                 "competencia sigue vacía y el estado sigue siendo el que esa capa declara."),
            "approval": NOT_APPROVED}


# == 6d · el caso candidato sintético: qué podría mostrar de razonamiento una revisión de sus trayectorias ===========
def the_synthetic_trajectories_carry_no_reasoning(traces: Mapping) -> dict:
    """Qué llevaría de razonamiento el registro de las tres trayectorias del caso candidato sintético: medido.

    Las tres trayectorias (`synthetic_case_generator.TRAJECTORIES`) están **corridas y no revisadas**
    (`TD-366`). Antes de que alguien las revise conviene saber qué podría ver: cada manejo declarado se compone de
    `orders`, `short`, `category` y `expected`, y **ninguna** de esas cuatro claves es una ranura de razonamiento
    (`reasoning_provenance.SLOTS`). De modo que un registro de esas trayectorias llevaría el libro de órdenes y el
    curso del motor, y **cero** campos con palabras del residente, frente a los del material real.

    Y hay una trampa que conviene decir antes de cablear nada: la clave `expected` de la tabla es la expectativa de
    **quien escribió la tabla**, no la de ningún residente. `run_trajectory` la devuelve bajo
    `expected_before_it_ran`, que es un nombre que lo dice; presentarla como `expected_by_resident` sería
    exactamente la atribución que el apartado 28 prohíbe. Se mide que hoy nada la mapea ahí.
    """
    import reasoning_provenance as rp
    import synthetic_case_generator as scg
    keys: set = set()
    managements = 0
    for table in scg.TRAJECTORIES.values():
        for declared in table.values():
            keys |= set(declared)
            managements += 1
    summary = over(traces)
    return {"version": VERSION,
            "declared_managements": managements,
            "keys_of_a_declared_management": tuple(sorted(keys)),
            "reasoning_slots": tuple(rp.SLOTS),
            "keys_that_are_a_reasoning_slot": tuple(sorted(keys & set(rp.SLOTS))),
            "a_record_of_them_would_carry_no_resident_words": not (keys & set(rp.SLOTS)),
            "resident_written_cells_in_the_real_material": summary["by_who"][THE_PERSON],
            "the_authors_expectation_is_not_the_residents": {
                "the_key_of_the_table": "expected",
                "the_name_it_travels_under": "expected_before_it_ran",
                "the_field_of_the_record_it_must_never_be": "expected_by_resident",
                "why": ("La escribió quien declaró la tabla. Mostrarla como la expectativa del residente sería "
                        "atribuirle información que no es suya, que es lo que el apartado 28 prohíbe."),
            },
            "what_this_means_for_a_review": ("Una revisión docente de estas tres trayectorias puede juzgar el curso "
                                             "que el motor produjo y la secuencia de órdenes que el lector leyó. No "
                                             "puede ver razonamiento, porque no hay ninguno registrado: no es que "
                                             "el residente no lo expresara, es que no hubo residente."),
            "what_this_is_not": ("Una razón para añadir ranuras a la tabla, ni para registrar el caso en ningún "
                                 "banco, ni para cablearlo a ninguna pantalla. Nada de eso se hizo."),
            "approval": NOT_APPROVED}


# == 7 · las guardas de que esto no es un puntaje ===================================================================
#: Mismo patrón que las capas anteriores: se recorre la salida entera y se pide cero.
FORBIDDEN_WORDS: tuple = ("score", "puntaje", "puntuación", "ranking", "grade", "calificación", "nota final",
                          "percentil", "rank", "tabla de posiciones")


def _walk(value: Any, path: str = ""):
    if isinstance(value, Mapping):
        for key, item in value.items():
            yield from _walk(item, f"{path}.{key}")
    elif isinstance(value, (list, tuple)):
        for index, item in enumerate(value):
            yield from _walk(item, f"{path}[{index}]")
    else:
        yield path, value


def score_problems(value: Any) -> list:
    """Cualquier cosa de la salida que se pudiera leer como un puntaje, un orden o un juicio sumativo."""
    found = []
    for path, item in _walk(value):
        if isinstance(item, str):
            low = item.lower()
            for word in FORBIDDEN_WORDS:
                if word in low and "no puntúa" not in low and "ningún puntaje" not in low:
                    found.append({"path": path, "word": word, "text": item[:120]})
        elif isinstance(item, float):
            found.append({"path": path, "why": "un número fraccionario puede leerse como una nota", "value": item})
    return found


def report(traces: Mapping, *, record: Mapping | None = None) -> dict:
    summary = over(traces)
    return {"version": VERSION, "fields_of_the_pieces": fields_of_the_pieces(), "over_the_real_material": summary,
            "what_would_need_a_new_box": what_would_need_a_new_box(summary),
            "the_model_expectation": the_model_expectation_is_a_field_of_its_own(traces),
            "the_reflection_never_lands": the_reflection_is_not_in_the_record_of_the_steps(record, traces),
            "the_reflection": REFLECTION_IS_ANOTHER_SOURCE,
            "the_reflection_in_production": the_reflection_in_production(),
            "the_reverse_mapping": the_reverse_mapping_against_the_real_material(traces),
            "the_synthetic_trajectories": the_synthetic_trajectories_carry_no_reasoning(traces),
            "approval": NOT_APPROVED}
