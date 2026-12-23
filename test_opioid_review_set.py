"""El conjunto almacenado de las dieciocho trayectorias de la intoxicación por opioides, listo para revisión humana.

Qué es. El registro sellado que una persona docente necesitaría para revisar por lotes los nueve manejos del mismo
arribo sobre los dos casos de la familia: el cuadro completo de cada trayectoria, lo que la sala mostró al lado, los
pasos del plan que el encuentro no dio y **las limitaciones declaradas**, con el alcance de 20 minutos del control
entre ellas. El constructor **sólo lee** lo que `test_next_family_analysis` ya midió: no vuelve a jugar nada por su
cuenta y no reimplementa ninguna fisiología.

Qué NO es. No es una pantalla, y no está cableado a ninguna: el lanzador docente no lo ofrece y ninguna retención
cambió. Que un conjunto exista y valide no es que alguien lo haya revisado: **ninguna persona docente ha revisado
todavía ninguna de estas dieciocho trayectorias**, y nada se escribió en ningún almacén de revisión. Enchufarlo a la
*Faculty Trajectory Review* es una decisión docente y arquitectónica que este módulo deja medida y no toma.

El prefijo `test_` es deliberado: es código de pruebas y de herramienta, las guardas que cuentan los módulos raíz de
la aplicación lo excluyen y ningún módulo del runtime lo importa.

Sin IA: ninguna ruta de este módulo llama a ningún modelo.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Mapping, Sequence

import historical_records as hr

ROOT = Path(__file__).resolve().parent

#: El registro, su identidad y su sitio. Un registro generado es inmutable: una representación nueva es un registro
#: SUCESOR y no una corrección (`P3-388_HISTORICAL_RECORD_VERSIONING`).
SET_ID = "OPIOID_ALTERNATIVE_TRAJECTORY_FACULTY_REVIEW_V1"
SET_TYPE = "PHASE4_OPIOID_REVIEW_SET"
SET_PATH = ROOT / "docs" / "revision" / "PHASE4_OPIOID_REVIEW_SET.json"
GENERATED_ON = "2026-12-22"
#: El digesto del registro publicado NO se escribe aquí: lo fija el índice de registros históricos
#: (`docs/revision/HISTORICAL_RECORD_INDEX.json`), que es donde el contrato pone los bytes de cada registro. Fijarlo
#: también en este archivo sería circular, porque la huella del código generador incluye este archivo.
#: El código que lo genera, por contenido. La huella viaja con el registro y se puede recomputar de sus partes.
#: De este archivo se nombran las **declaraciones** que determinan el contenido, no el archivo entero: el
#: documento publicado y el lector viven aquí también y no deciden ni un valor del registro, así que incluir el
#: archivo entero haría que una línea de prosa convirtiera el registro en otro.
GENERATING_FILES = ("test_next_family_analysis.py", "development_trajectory.py")

FAMILY = "opioid"
CASES = ("opioid_35m", "opioid_67f")
CASE_SHORT = {"opioid_35m": "35-year-old man", "opioid_67f": "67-year-old woman"}
CASE_TITLE = {"opioid_35m": "Opioid poisoning, 35-year-old man", "opioid_67f": "Opioid poisoning, 67-year-old woman"}
KIND_CASE = "AUTHORED_DEVELOPMENT_CASE"
CASE_BANNER = "Synthetic development case. Not a patient, not a clinical recommendation."
CASE_NOTE = ("One management of one arrival, played on the development model. The management category beside it is "
             "authored and proposed: it is not a score and it is not a faculty judgment.")
STATEMENT = ("Synthetic development cases. A faculty judgment of stored development trajectories of two opioid "
             "poisonings, played through the development model: not a clinical validation, not an approval for "
             "residents and not a score.")
WHAT_IT_IS = ("Nine management paths from the same arrival, on both development cases of the opioid poisoning, each "
              "recorded as one clinical picture over one hour. The paths are authored; no resident typed them.")

#: La frontera de desarrollo de este paquete. Dice lo que el encuentro NO significa, y se comprueba por igualdad.
BOUNDARY_MESSAGE = ("Development boundary: the encounter stops here. It does not mean the poisoning is over, the "
                    "ventilation is secured, the management is complete or the patient could be discharged.")

#: Las variables numéricas que el paquete enseña. La consciencia va aparte porque tiene DOS lecturas.
SHOWN_VARIABLES = (
    {"key": "respiratory_rate", "label": "Respiratory rate", "units": "/min"},
    {"key": "spo2", "label": "Oxygen saturation", "units": "%"},
    {"key": "hr", "label": "Heart rate", "units": "/min"},
    {"key": "sbp", "label": "Systolic pressure", "units": "mmHg"},
    {"key": "map", "label": "Mean arterial pressure", "units": "mmHg"},
    {"key": "dbp", "label": "Diastolic pressure", "units": "mmHg"},
    {"key": "crt_s", "label": "Capillary refill", "units": "s"},
)
SHOWN_KEYS = tuple(variable["key"] for variable in SHOWN_VARIABLES)
#: La escala de sedación con que se lee la consciencia del núcleo común, de menor a mayor. Es la misma que la capa
#: de medición ya usa, y no se redefine aquí.
SEDATION_LADDER = ("Unresponsive", "Obtunded", "Drowsy", "Alert")

#: El muestreo de las series: el primer minuto del encuentro y después cada cinco. Es el del paquete de la etapa 3B,
#: reutilizado para que las dos revisiones se lean igual.
FIRST_MINUTE = 1
STEP = 5

LIMITATION_IDS = ("UNTREATED_COURSE_ENDS_AT_MINUTE_20", "NO_AUTHORITY_OWNS_ANY_VARIABLE_HERE", "TWO_ENGINES_IN_ONE_ROOM",
                  "CONSCIOUSNESS_HAS_TWO_READINGS", "THE_FAMILY_DECLARES_TWO_DEFINITIVE_ACTIONS",
                  "THE_CORE_LINEAGE_IS_A_CANDIDATE", "A_CONDITIONAL_STEP_NEVER_OCCURRED", "SCRIPTED_PATHS")
LIMITATIONS = (
    {"id": LIMITATION_IDS[0],
     "text": ("The untreated course of this family reaches minute 20 and the engine then stops advancing the clock. "
              "Whatever happens after that minute -- the fading of the reversal among it -- is visible in these "
              "trajectories and cannot be compared with waiting: minutes 25 to 60 have no control. This is a "
              "measured limit of the family, not something that was fixed by lengthening the untreated course.")},
    {"id": LIMITATION_IDS[1],
     "text": ("No authority owns any variable in this family: it is read from the published grants, not asserted. "
              "Every reading a resident would see is produced by the earlier engine, and the shared mechanism beside "
              "it governs nothing. The inherited invariant that calls a difference a violation 'at a minute the "
              "authority owns' therefore has no premise here, and its findings are published in full beside the "
              "reason their premise does not hold.")},
    {"id": LIMITATION_IDS[2],
     "text": ("The findings beside each reading are what the earlier engine showed at the same minute. The two "
              "differ, and the difference is reported with the review: neither is a reference standard for the "
              "other.")},
    {"id": LIMITATION_IDS[3],
     "text": ("Consciousness is shown twice: as the room showed it, and as the shared mechanism would read it on its "
              "own sedation scale. Neither reaches a resident today, and the choice between them is a faculty "
              "decision this review feeds.")},
    {"id": LIMITATION_IDS[4],
     "text": ("This family declares two definitive actions it models -- the reversal and bag-mask ventilation. "
              "Supplemental oxygen, non-invasive ventilation and crystalloid are executed by the engine all the "
              "same, without being declared, and crystalloid shows nothing at all within the measured scope.")},
    {"id": LIMITATION_IDS[5],
     "text": ("The shadow session of these trajectories opened with a declared failure that is older than them: the "
              "live common core of this tree is a CANDIDATE of the lineage and the gate says so. The session opens "
              "all the same and delivers its minutes. It is published because a reader has to know which core the "
              "measurement was made with.")},
    {"id": LIMITATION_IDS[6],
     "text": ("One path is conditional and its second order was never given, on either case: the record says which "
              "step did not happen, in the plan's own words, and whose course the screen repeats. A title never "
              "promises an order the encounter did not give.")},
    {"id": LIMITATION_IDS[7],
     "text": ("Every path is a scripted development path: no resident typed these orders and no resident reasoning "
              "is shown. The priorities and the proposed categories are proposals for faculty review.")},
)

#: Lo que este paquete NO tiene todavía, dicho en el propio registro para que no haga falta creerlo de palabra.
#: La condición y la razón de un paso que el encuentro no dio se CITAN de la capa de medición, en su propio
#: idioma: traducirlas sería reescribir una medición, que es la misma regla con que se cita lo que un residente
#: escribió.
QUOTED_VERBATIM = ("The condition and the reason of a step the encounter never took are quoted from the measuring "
                   "layer in its own language and are not translated: translating a measurement would rewrite it.")

#: La vista previa de certificación se pide DOS veces —la variable y el plugin de pytest— y sólo entonces un
#: estado CANDIDATE se lee como CERTIFIED. Medido sobre las cuatro combinaciones (2026-12-22): el fallo de linaje
#: que la sombra registra al abrirse aparece sin nada, con la variable sola y con el plugin solo, y **no** aparece
#: con las dos. El registro dice bajo cuál de las dos condiciones se midió, para que una regeneración bajo la otra
#: se lea como lo que es y no como un defecto.
PREVIEW_FLAG = "MRS_CORE_CERTIFICATION_PREVIEW"
PREVIEW_NOTE = ("The lineage gate refuses the active core unless the certification preview is asked for twice (the "
                "flag and the pytest plugin). This record says which of the two conditions it was measured under: a "
                "regeneration under the other condition differs in the shadow failures and in nothing else, and that "
                "difference is a property of the preview, not a defect of either record.")

NOT_REVIEWED_YET = "NO_FACULTY_PERSON_HAS_REVIEWED_ANY_OF_THESE_TRAJECTORIES"
NOT_WIRED = "THE_FACULTY_LAUNCHER_DOES_NOT_OFFER_THIS_SET_AND_NO_RETENTION_CHANGED"

#: Cómo se llama en la lectura de llegada cada campo que el paquete enseña. La presión media **no** está en esa
#: lectura, así que el bloque del arribo no la trae: derivarla sería inventar un valor que nadie midió.
ARRIVAL_SOURCE = {"respiratory_rate": "respiratory_rate", "spo2": "spo2", "hr": "hr", "sbp": "sbp", "dbp": "dbp",
                  "crt_s": "crt", "consciousness": "mental_status"}
ARRIVAL_KEYS = frozenset(ARRIVAL_SOURCE)

#: Lo que el modelo espera de un turno, por la clase de orden que ese turno dio. De autor, y nunca un juicio de
#: quien decidió: dice lo que el modelo hace con la orden, no si la orden estuvo bien.
WHAT_THE_MODEL_EXPECTS = {
    "naloxone": ("A reversal displaces the opioid while it lasts, and it lasts less than the opioid. "
                 "Time passes. The poisoning continues."),
    "bag_mask": ("Bag-mask ventilation carries the breathing while it is applied. It does not remove the opioid. "
                 "Time passes. The poisoning continues."),
    "oxygen": ("Supplemental oxygen raises what the blood carries while the breathing stays as it is. It does not "
               "remove the opioid. Time passes. The poisoning continues."),
    "niv": ("Positive pressure supports the oxygenation while it is applied. It does not restore the respiratory "
            "drive and it does not remove the opioid. Time passes. The poisoning continues."),
    "fluid": ("Crystalloid adds circulating volume. Nothing this family models reads it. Time passes. The "
              "poisoning continues."),
}
NOTHING_WAS_ORDERED = "Time passes. The poisoning continues."
ROW_KEYS = frozenset({"n", "minute", "action", "executed", "result", "advance", "intervention", "expected"})
ROOM_KEYS = frozenset({"minute", "room", "core"})
CONSCIOUSNESS_KEYS = frozenset({"minute", "room", "shared_mechanism"})
MARKER_KEYS = frozenset({"minute", "label"})
BOUNDARY_KEYS = frozenset({"minute", "message"})
NOT_REACHED_KEYS = frozenset({"n", "order", "condition", "why"})
POINT_KEYS = frozenset({"minute", "value"})
LIMITATION_KEYS = frozenset({"id", "text"})
ITEM_KEYS = frozenset({"scenario_id", "case_id", "path_id", "short", "title", "kind", "banner", "note", "purpose",
                       "expected_before_it_ran", "category_proposed", "arrival", "timeline", "series", "room",
                       "consciousness", "markers", "boundary", "not_reached", "same_course_as", "coherence"})
#: Las clases de orden que se marcan en el gráfico, con las palabras del tratamiento y nunca una dosis ni una tasa.
INTERVENTION_WORDS = {"naloxone": "reversal", "bag_mask": "bag-mask ventilation", "oxygen": "oxygen",
                      "niv": "non-invasive ventilation", "fluid": "crystalloid"}


class OpioidSetError(ValueError):
    """El conjunto no se puede construir con este material. Falla cerrado."""


# -- el constructor: sólo lee lo que la capa de medición ya midió ------------------------------------------------
def declarations() -> dict:
    """Lo que de ESTE archivo determina el contenido del registro: los textos y las formas que declara."""
    return {
        "set_id": SET_ID, "set_type": SET_TYPE, "family": FAMILY, "cases": list(CASES),
        "statement": STATEMENT, "what_it_is": WHAT_IT_IS, "boundary_message": BOUNDARY_MESSAGE,
        "banner": CASE_BANNER, "note": CASE_NOTE, "kind": KIND_CASE,
        "case_short": dict(CASE_SHORT), "case_title": dict(CASE_TITLE),
        "shown_variables": [dict(variable) for variable in SHOWN_VARIABLES],
        "sedation_ladder": list(SEDATION_LADDER), "first_minute": FIRST_MINUTE, "step": STEP,
        "arrival_source": dict(ARRIVAL_SOURCE), "intervention_words": dict(INTERVENTION_WORDS),
        "what_the_model_expects": dict(WHAT_THE_MODEL_EXPECTS), "nothing_was_ordered": NOTHING_WAS_ORDERED,
        "limitations": [dict(entry) for entry in LIMITATIONS], "quoted_verbatim": QUOTED_VERBATIM,
        "not_reviewed_yet": NOT_REVIEWED_YET, "not_wired": NOT_WIRED,
    }


def generating_code() -> dict:
    parts = {name: hr.file_sha256(ROOT / name) for name in GENERATING_FILES}
    parts["test_opioid_review_set.py::declarations"] = hr.digest_of(declarations())
    return parts


def _plain(value: Any) -> Any:
    """Un valor que JSON puede guardar, con los flotantes redondeados a dos decimales y sin tocar nada más."""
    if isinstance(value, bool) or value is None or isinstance(value, (str, int)):
        return value
    if isinstance(value, float):
        return round(value, 2)
    if isinstance(value, Mapping):
        return {str(key): _plain(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_plain(item) for item in value]
    return str(value)


def _sampled(minutes: Sequence[Mapping]) -> list:
    """Los minutos que las series guardan: el primero del encuentro y después cada cinco."""
    numbers = [int(entry["minute"]) for entry in minutes]
    return [number for number in numbers
            if number <= FIRST_MINUTE or number % STEP == 0 or number == numbers[-1]]


def _series(picture: Mapping) -> dict:
    """El cuadro completo del núcleo común, variable por variable, en los mismos minutos para todas."""
    by_minute = {int(entry["minute"]): entry for entry in picture["minutes"]}
    wanted = _sampled(picture["minutes"])
    out: dict = {}
    for key in SHOWN_KEYS:
        points = []
        for minute in wanted:
            value = dict(by_minute[minute]["observables"]).get(key)
            if value is None:
                raise OpioidSetError(f"el núcleo no trae {key!r} en el minuto {minute}: la serie no se publica")
            points.append({"minute": minute, "value": round(float(value), 2)})
        out[key] = points
    return out


def _room_and_consciousness(picture: Mapping) -> tuple:
    """Lo que la sala mostró en cada punto de decisión, y la consciencia con sus DOS lecturas."""
    by_minute = {int(entry["minute"]): entry for entry in picture["minutes"]}
    rows, levels = [], []
    for minute in picture["decision_points"]:
        entry = by_minute[int(minute)]
        legacy = dict(dict(entry.get("legacy") or {}).get("visible") or {})
        if not legacy:
            raise OpioidSetError(f"el minuto {minute} es un punto de decisión y la sala no mostró nada")
        core = dict(entry["observables"])
        rows.append({"minute": int(minute),
                     "room": {key: _plain(legacy.get(key)) for key in SHOWN_KEYS},
                     "core": {key: round(float(core[key]), 2) for key in SHOWN_KEYS}})
        rank = int(core["consciousness"])
        if not 0 <= rank < len(SEDATION_LADDER):
            raise OpioidSetError(f"el núcleo lee la consciencia como {rank!r}, que no está en la escala")
        levels.append({"minute": int(minute), "room": str(legacy.get("consciousness")),
                       "shared_mechanism": SEDATION_LADDER[rank]})
    return rows, levels


def _timeline(item: Mapping) -> list:
    """Lo que se hizo, turno por turno, con lo que el modelo espera de cada turno. Numerado en orden."""
    picture = item["picture"]
    given = {int(step["minute"]): step for step in picture["steps_given"]}
    classes = {int(act["minute"]): str(act["class"]) for act in picture["interventions"]
               if str(act["class"]) != "reassessment"}
    step = int(picture["horizon_min"]) // max(len(picture["decision_points"]), 1)
    rows = []
    for number, minute in enumerate(sorted({0, *(point - step for point in picture["decision_points"])}), start=1):
        order = given.get(int(minute))
        kind = classes.get(int(minute))
        if order is not None and kind is None:
            raise OpioidSetError(f"el minuto {minute} dio una orden que el encuentro no ejecutó como ninguna clase")
        if kind is not None and kind not in WHAT_THE_MODEL_EXPECTS:
            raise OpioidSetError(f"{kind!r} es una clase de orden de la que este paquete no dice qué espera")
        rows.append({
            "n": number, "minute": int(minute),
            "action": f"{order['text']} Reassess in {step} minutes." if order else f"Reassess in {step} minutes.",
            "executed": True, "result": "carried out", "advance": step,
            "intervention": order is not None,
            "expected": WHAT_THE_MODEL_EXPECTS[kind] if kind is not None else NOTHING_WAS_ORDERED,
        })
    return rows


def _arrival(arrival: Mapping, identifier: str) -> dict:
    """La lectura de llegada, con los nombres del paquete. Un campo que la lectura no trae detiene la construcción."""
    out: dict = {}
    for key, source in ARRIVAL_SOURCE.items():
        if source not in arrival or arrival[source] is None:
            raise OpioidSetError(f"{identifier}: la lectura de llegada no trae {source!r}")
        value = arrival[source]
        out[key] = str(value) if key == "consciousness" else _plain(value)
    return out


def _markers(picture: Mapping) -> list:
    """Cada intervención marcada en el gráfico, con las palabras del tratamiento y nunca una dosis."""
    out = []
    for act in picture["interventions"]:
        label = INTERVENTION_WORDS.get(str(act["class"]))
        if label is None:
            continue
        marker = {"minute": int(act["minute"]), "label": label}
        if marker not in out:
            out.append(marker)
    return out


#: Las rutas del registro que dependen de la condición del linaje, y ninguna otra. Son cinco y se dicen enteras: el
#: fallo de linaje que la sombra registra, la bandera de la vista previa, la condición que el propio registro declara,
#: el digesto de los datos de origen —que incluye ese fallo— y el sello, que cubre todo lo anterior.
#:
#: FD-A5-PROMO-03: la condición se alcanza de DOS maneras, no de una. Cuando esta tupla se escribió sólo existía la
#: primera —pedir la vista previa dentro de una corrida de pruebas—, y entonces las cinco rutas se movían juntas. La
#: segunda es que el núcleo activo esté CERTIFICADO de verdad, como desde la promoción de la Enmienda 5: ahí la
#: bandera de la vista previa vale `None` en el registro y en la regeneración, así que esa ruta NO difiere y las que
#: se mueven son cuatro. Por eso quien compara mira la bandera, en vez de dar por hecho que difiere.
PREVIEW_DEPENDENT_PATHS = (".summary.shadow_failures",
                           ".generated_under.core_certification_preview_requested",
                           ".generated_under.the_lineage_gate_refused_the_active_core",
                           ".provenance.source_data_digest", ".record_digest")


def _generated_under(summary: Mapping) -> dict:
    """Bajo qué condición se midió, leído y no supuesto: lo que la compuerta del linaje dijo al abrir la sombra."""
    failures = [failure for failure in summary.get("shadow_failures") or () if "lineage" in str(failure)]
    return {"core_certification_preview_requested": os.environ.get(PREVIEW_FLAG) or None,
            "the_lineage_gate_refused_the_active_core": bool(failures)}


def current_condition() -> bool:
    """Si, AQUÍ Y AHORA, la compuerta del linaje refusa el núcleo activo. Se mide abriendo la sombra, no se afirma."""
    import test_next_family_analysis as nf
    picture = nf.whole_picture(CASES[0], "A")
    return any("lineage" in str(failure) for failure in picture["shadow_failures"])


def regeneration_difference(stored: Mapping, built: Mapping) -> list:
    """Las rutas en que una regeneración difiere del registro almacenado. Vacío es que son el mismo registro."""
    out: list = []

    def walk(left: Any, right: Any, where: str) -> None:
        if type(left) is not type(right):
            out.append(where)
        elif isinstance(left, dict):
            if set(left) != set(right):
                out.append(where)
            else:
                for key in left:
                    walk(left[key], right[key], f"{where}.{key}")
        elif isinstance(left, list):
            if len(left) != len(right):
                out.append(where)
            else:
                for index, (one, other) in enumerate(zip(left, right)):
                    walk(one, other, f"{where}[{index}]")
        elif left != right:
            out.append(where)
    walk(dict(stored), dict(built), "")
    return sorted(set(out))


def build() -> dict:
    """El registro sellado. Función pura de lo que la capa de medición mide y del código que lo genera."""
    import test_next_family_analysis as nf
    measured = nf.trajectory_set()
    if measured["family"] != FAMILY or tuple(measured["cases"]) != CASES:
        raise OpioidSetError(f"la medición no es de esta familia: {measured['family']} {measured['cases']}")
    items: dict = {}
    for item in measured["items"]:
        picture = item["picture"]
        rows, levels = _room_and_consciousness(picture)
        arrival = dict(picture["arrival"])
        items[item["scenario_id"]] = {
            "scenario_id": item["scenario_id"], "case_id": item["case_id"], "path_id": item["path_id"],
            "short": f"{CASE_SHORT[item['case_id']]} · {item['short']}",
            "title": f"{CASE_TITLE[item['case_id']]} · {item['title']}",
            "kind": KIND_CASE, "banner": CASE_BANNER, "note": CASE_NOTE,
            "purpose": item["purpose"], "expected_before_it_ran": item["expected_before_it_ran"],
            "category_proposed": item["category_proposed"],
            "arrival": _arrival(arrival, item["scenario_id"]),
            "timeline": _timeline(item), "series": _series(picture), "room": rows, "consciousness": levels,
            "markers": _markers(picture),
            "boundary": {"minute": int(picture["terminal_at_minute"] or picture["horizon_min"]),
                         "message": BOUNDARY_MESSAGE},
            "not_reached": list(picture["not_reached"]), "same_course_as": item["same_course_as"],
            "coherence": {"violations_as_the_inherited_layer_counts_them": int(item["coherence"]["violations"]),
                          "requalified_because_no_authority_owns_the_variable": len(item["requalified"]),
                          "added_here_violations": int(item["coherence"]["added_here"]["violations"]),
                          "divergences": int(item["coherence"]["divergences"])},
        }
    body = {
        "record_type": SET_TYPE, "set_id": SET_ID, "family": FAMILY, "cases": list(CASES),
        "paths": list(measured["paths"]), "state": measured["state"],
        "statement": STATEMENT, "what_it_is": WHAT_IT_IS,
        "shown_variables": [dict(variable) for variable in SHOWN_VARIABLES],
        "sedation_ladder": list(SEDATION_LADDER),
        "limitations": [dict(entry) for entry in LIMITATIONS],
        "what_this_set_is_not": {"faculty_review": NOT_REVIEWED_YET, "wiring": NOT_WIRED},
        "quoted_verbatim": QUOTED_VERBATIM,
        "generated_under": _generated_under(nf.set_summary(measured)),
        "preview_note": PREVIEW_NOTE,
        "summary": _plain(nf.set_summary(measured)),
        "cross_trajectory": _plain(measured["cross_trajectory"]),
        "inherited_silence": _plain(measured["inherited_silence"]),
        "items": items,
    }
    body["provenance"] = hr.provenance(record_id=SET_ID, generating_code=generating_code(),
                                       source_data=_plain(body["summary"]), generated_on=GENERATED_ON)
    return hr.seal(body)


# -- el lector: por qué un escenario almacenado NO se puede revisar ----------------------------------------------
def _exact(value: Any, keys: frozenset) -> bool:
    return isinstance(value, dict) and set(value) == keys


def item_problems(item: Mapping) -> list:
    """Todo aquello por lo que un escenario almacenado no se puede revisar. Vacío significa que se puede.

    Un escenario mal formado es un problema, nunca una excepción: el lector de un paquete de revisión no puede
    romperse en la cara de quien revisa.
    """
    identifier = item.get("scenario_id") if isinstance(item, dict) else None
    try:
        return _item_problems(item)
    except Exception as error:
        return [f"{identifier or 'a scenario'}: the stored scenario cannot be checked ({type(error).__name__})"]


def _item_problems(item: Any) -> list:
    if not isinstance(item, dict):
        return ["a stored scenario is not an object"]
    body, problems = dict(item), []
    identifier = str(body.get("scenario_id") or "")
    if set(body) != ITEM_KEYS:
        return [f"{identifier or 'a scenario'}: it does not have exactly the stored keys of a scenario "
                f"(extra: {sorted(set(body) - ITEM_KEYS)}, missing: {sorted(ITEM_KEYS - set(body))})"]
    if body["case_id"] not in CASES or f"{body['case_id']}:{body['path_id']}" != identifier:
        problems.append(f"{identifier}: the scenario does not name its own case and path")
    for key in ("short", "title", "purpose", "expected_before_it_ran", "category_proposed"):
        if not isinstance(body[key], str) or not body[key].strip():
            problems.append(f"{identifier}: {key} is missing")
    if body["kind"] != KIND_CASE or body["banner"] != CASE_BANNER or body["note"] != CASE_NOTE:
        problems.append(f"{identifier}: an authored case must carry its own label")
    if problems:
        return problems
    if not _exact(body["arrival"], ARRIVAL_KEYS) or any(not _exact(row, ROW_KEYS) for row in body["timeline"]) \
            or any(not _exact(row, ROOM_KEYS) for row in body["room"]) \
            or any(not _exact(row, CONSCIOUSNESS_KEYS) for row in body["consciousness"]) \
            or any(not _exact(marker, MARKER_KEYS) for marker in body["markers"]) \
            or not _exact(body["boundary"], BOUNDARY_KEYS):
        return [f"{identifier}: the arrival, a timeline row, a room row, a consciousness row, a marker or the "
                "boundary does not have exactly the stored keys"]
    rows = list(body["timeline"])
    if [row["n"] for row in rows] != list(range(1, len(rows) + 1)):
        problems.append(f"{identifier}: the rows of what was done are not numbered in order")
    if any(not isinstance(row["expected"], str) or not row["expected"] for row in rows):
        problems.append(f"{identifier}: a turn does not say what the model expects of it")
    if any(marker["minute"] not in {row["minute"] for row in rows} for marker in body["markers"]):
        problems.append(f"{identifier}: a marker is not at the minute of an action")
    if body["boundary"]["message"] != BOUNDARY_MESSAGE or not isinstance(body["boundary"]["minute"], int):
        problems.append(f"{identifier}: the boundary is not the development boundary of this package")
    problems += _plan_problems(identifier, body)
    problems += _series_problems(identifier, body)
    if body["consciousness"] and [row["minute"] for row in body["consciousness"]] != \
            [row["minute"] for row in body["room"]]:
        problems.append(f"{identifier}: the two readings of consciousness are not on the room's own minutes")
    return problems


def _plan_problems(identifier: str, body: Mapping) -> list:
    """Un escenario tiene que decir qué pasos de su plan el encuentro no dio, y de quién repite el curso."""
    problems, rows = [], list(body["not_reached"])
    if any(not _exact(row, NOT_REACHED_KEYS) for row in rows):
        return [f"{identifier}: a step the encounter never took does not have exactly the stored keys"]
    if [row["n"] for row in rows] != list(range(1, len(rows) + 1)) \
            or any(not isinstance(row[key], str) or not row[key] for row in rows for key in ("order", "why")):
        problems.append(f"{identifier}: the steps the encounter never took are not numbered in order with an order "
                        "and a reason")
    given = {str(row["action"]) for row in body["timeline"]}
    if any(any(row["order"] in action for action in given) for row in rows):
        problems.append(f"{identifier}: a step it says the encounter never took is one of the turns it ran")
    other = body["same_course_as"]
    if other is not None and (not isinstance(other, str) or other == identifier):
        problems.append(f"{identifier}: the scenario it says it repeats is not another scenario of this set")
    return problems


def _series_problems(identifier: str, body: Mapping) -> list:
    """Las series SON el cuadro: todas en los mismos minutos del propio encuentro, y ninguna que falte."""
    problems, series = [], dict(body["series"])
    missing = [key for key in SHOWN_KEYS if key not in series]
    if missing or any(key not in SHOWN_KEYS for key in series):
        return [f"{identifier}: the series are not the clinical variables of this package "
                f"(missing: {missing}, extra: {sorted(set(series) - set(SHOWN_KEYS))})"]
    spine = None
    for key, points in series.items():
        if not isinstance(points, list) or not points or any(not _exact(point, POINT_KEYS) for point in points):
            return problems + [f"{identifier}: the series of {key} does not have exactly the stored keys"]
        minutes = [point["minute"] for point in points]
        if not isinstance(minutes[0], int) or minutes[0] > FIRST_MINUTE or minutes[0] < 0 \
                or any(not isinstance(a, int) or not isinstance(b, int) or b <= a
                       for a, b in zip(minutes, minutes[1:])):
            problems.append(f"{identifier}: the minutes of {key} do not start at the first minute of the encounter "
                            "and increase")
        if spine is None:
            spine = minutes
        elif minutes != spine:
            problems.append(f"{identifier}: the series of {key} is not on the same minutes as the others")
        if any(not isinstance(point["value"], (int, float)) or isinstance(point["value"], bool)
               for point in points):
            problems.append(f"{identifier}: a value of {key} is not a number")
    return problems


def _limitation_problems(limitations: Any) -> list:
    if not isinstance(limitations, list) \
            or [entry.get("id") if isinstance(entry, dict) else None for entry in limitations] != list(LIMITATION_IDS) \
            or any(not _exact(entry, LIMITATION_KEYS) or not isinstance(entry["text"], str) or not entry["text"]
                   for entry in limitations):
        return ["the limitations of the review are not the ones the review states"]
    return []


_PIN = object()


def pinned_digest() -> str | None:
    """El digesto que el índice de registros históricos fija para este registro, o None si no está indexado."""
    try:
        entry = dict(hr.load_index(ROOT)["records"][SET_PATH.name])
    except Exception:
        return None
    return entry.get("record_digest")


def load_set(path: Path | None = None, *, expected_digest: Any = _PIN) -> dict:
    """El conjunto almacenado, verificado. `{"ok", "problems", "digest", "items", "limitations", "summary"}`.

    Nunca levanta una excepción: un paquete de revisión que no carga tiene que decir por qué, no romperse.
    """
    result: dict = {"ok": False, "problems": [], "digest": None, "items": {}, "limitations": [], "summary": {}}
    try:
        record = json.loads(Path(path or SET_PATH).read_text(encoding="utf-8"))
    except Exception as error:
        return {**result, "problems": [f"the review set cannot be read ({type(error).__name__})"]}
    if not isinstance(record, dict):
        return {**result, "problems": ["the review set is not the stored one (it is not a record)"]}
    problems = list(hr.record_problems(record))
    digest = record.get("record_digest")
    wanted = pinned_digest() if expected_digest is _PIN else expected_digest
    if wanted is None:
        problems.append("the review set is not pinned by the historical record index")
    elif digest != wanted:
        problems.append("the review set is not the pinned one (its digest is not the one the index pins)")
    if record.get("set_id") != SET_ID or record.get("record_type") != SET_TYPE:
        problems.append("the review set is not this package")
    if record.get("what_this_set_is_not") != {"faculty_review": NOT_REVIEWED_YET, "wiring": NOT_WIRED}:
        problems.append("the review set no longer says what it is not")
    if record.get("quoted_verbatim") != QUOTED_VERBATIM:
        problems.append("the review set no longer says which of its texts are quoted and not translated")
    if record.get("preview_note") != PREVIEW_NOTE:
        problems.append("the review set no longer says which preview condition it was measured under")
    under = record.get("generated_under")
    if not isinstance(under, dict) or set(under) != {"core_certification_preview_requested",
                                                     "the_lineage_gate_refused_the_active_core"}:
        problems.append("the review set does not say under which condition it was generated")
    problems += _limitation_problems(record.get("limitations"))
    items = record.get("items")
    if not isinstance(items, dict) or len(items) != len(CASES) * len(record.get("paths") or ()):
        problems.append("the review set does not hold one scenario per path and case")
        items = items if isinstance(items, dict) else {}
    for identifier in sorted(items):
        problems += item_problems(items[identifier])
    return {"ok": not problems, "problems": problems, "digest": digest,
            "items": dict(items), "limitations": list(record.get("limitations") or ()),
            "summary": dict(record.get("summary") or {}), "record": record}


def write_set() -> str:
    """Escribe el registro. Herramienta: ninguna prueba la llama para comprobar nada, y un registro ya escrito con
    otros bytes NO se sobrescribe —eso sería la regeneración silenciosa que el contrato prohíbe—."""
    return hr.write(SET_PATH, build())


if __name__ == "__main__":                             # pragma: no cover - el punto de entrada de la herramienta
    print(f"{SET_PATH}: {write_set()}")


# ================================================================================================================
# El documento publicado de la consolidación. Va aquí, y no en un módulo aparte, porque todo lo que dice sale del
# registro que este mismo archivo construye y del resumen que la capa de medición ya produjo: no hay una segunda
# medición que separar.
# ================================================================================================================
DOCUMENT = "docs/PHASE4_OPIOID_CONSOLIDATION.md"
SCHEMA = "opioid_consolidation_v1"
WIDTH = 118

#: Lo que costaría enchufar este paquete a la *Faculty Trajectory Review*, medido sobre el paquete que ya está
#: enchufado (la etapa 3B) en vez de estimado. No es una propuesta: es el tamaño de la decisión.
WIRING_PARTS = ("faculty_gi_review.py", "faculty_gi_review_ui.py")


def wiring_cost() -> dict:
    """El tamaño medido de enchufar un paquete de revisión, leído del que ya está enchufado."""
    import re
    app = (ROOT / "app.py").read_text(encoding="utf-8")
    flags = sorted({match for match in re.findall(r"MRS_FACULTY_[A-Z0-9_]+_GATE", app)}
                   | {match for name in ROOT.glob("faculty_*_ui.py")
                      for match in re.findall(r"MRS_FACULTY_[A-Z0-9_]+_GATE",
                                              name.read_text(encoding="utf-8"))})
    return {
        "modules_the_wired_package_needs": {name: len((ROOT / name).read_text(encoding="utf-8").splitlines())
                                            for name in WIRING_PARTS},
        "touch_points_in_app": app.count("_faculty_gi_ui"),
        "operator_gates_today": flags,
        "what_it_would_change": ("Un lector fuera de `test_`, una pantalla, un punto de importación y una retención "
                                "en `app.py`, y un interruptor de operador. Es decir: lo que el residente y la "
                                "persona docente ven al iniciar sesión."),
        "why_it_is_not_done_here": ("Cambiar lo que el lanzador ofrece es una decisión docente y arquitectónica, y "
                                   "el encargo de esta línea no la incluye. El paquete queda listo, verificado y "
                                   "sin cablear."),
    }


def consolidation() -> dict:
    """Todo lo que el documento enseña: lo que corre, lo que los invariantes dicen y lo que falta."""
    import runtime_shadow as rs
    import runtime_shadow_families as rsf
    import test_next_family_analysis as nf
    loaded = load_set()
    if not loaded["ok"]:
        raise OpioidSetError(f"el registro publicado no carga: {loaded['problems']}")
    adapter = rsf.adapter_for(FAMILY)
    if adapter is None:
        raise OpioidSetError(f"no hay adaptador de sombra para {FAMILY!r}")
    items = loaded["items"]
    return {
        "set_id": SET_ID, "digest": loaded["digest"], "indexed_digest": pinned_digest(),
        "scenarios": len(items),
        "runs_in_the_shadow": FAMILY in tuple(rs.LIVE_FAMILIES),
        "live_families": tuple(rs.LIVE_FAMILIES),
        "adapter": {"version": adapter.version, "cases": tuple(adapter.cases), "maps": tuple(adapter.maps),
                    "live_flag_of_the_adapter": bool(adapter.live),
                    "gaps_declared": tuple(sorted(adapter.gaps_declared))},
        "authority_is_off": rs.COMMON_CORE_RUNTIME_AUTHORITY is False,
        "summary": dict(loaded["summary"]),
        "inherited_silence": dict(loaded["record"]["inherited_silence"]),
        "added_checks": tuple(nf.ADDED_CHECK_NAMES),
        "cross_trajectory": dict(loaded["record"]["cross_trajectory"]),
        "limitations": list(loaded["limitations"]),
        "categories": {path_id: items[f"{CASES[0]}:{path_id}"]["category_proposed"]
                       for path_id in loaded["record"]["paths"]},
        "same_course_as": {identifier: items[identifier]["same_course_as"]
                           for identifier in sorted(items) if items[identifier]["same_course_as"]},
        "not_reached": {identifier: items[identifier]["not_reached"]
                        for identifier in sorted(items) if items[identifier]["not_reached"]},
        "what_this_set_is_not": dict(loaded["record"]["what_this_set_is_not"]),
        "wiring": wiring_cost(),
        "generated_under": dict(loaded["record"]["generated_under"]),
        "preview_dependent_paths": tuple(PREVIEW_DEPENDENT_PATHS),
    }


def consolidation_fingerprint(found: Mapping) -> str:
    """La huella de lo medido. Un cambio de medición la cambia; un cambio de redacción no."""
    payload = {key: found[key] for key in ("set_id", "digest", "indexed_digest", "scenarios", "runs_in_the_shadow",
                                           "live_families", "adapter", "authority_is_off", "summary",
                                           "added_checks", "categories", "same_course_as")}
    payload["cross_trajectory"] = {key: value for key, value in found["cross_trajectory"].items()
                                   if isinstance(value, (int, bool))}
    payload["inherited_silence"] = list(found["inherited_silence"].get("said_nothing_here") or ())
    payload["generated_under"] = dict(found["generated_under"])
    payload["preview_dependent_paths"] = list(found["preview_dependent_paths"])
    return hr.digest_of(payload)


HEADER = """# La intoxicación por opioides, consolidada sobre el núcleo común y lista para revisión humana

**Qué es.** El cierre técnico de la familia que la medición anterior recomendó: que corre por el núcleo común en sombra con sus invariantes, y que sus dieciocho trayectorias están **almacenadas, selladas, indexadas y verificadas por un lector** —es decir, listas para que una persona docente las revise por lotes—, con lo que falta dicho.

**Qué no es, y esto es la mitad del documento.** **Ninguna persona docente ha revisado todavía ninguna de estas dieciocho trayectorias.** El paquete **no está cableado** a ninguna pantalla: el lanzador docente no lo ofrece y ninguna retención cambió. Que un conjunto exista y valide no es que alguien lo haya revisado, y este documento no confunde las dos cosas.

**La limitación dura va delante, no al final.** El curso sin tratar de esta familia termina en el minuto 20, así que los minutos 25 a 60 **no tienen control con qué compararse**. Es una limitación medida y declarada en el propio registro, no un defecto que se tape alargando el curso sin tratar: el mandato prohíbe mover la fisiología para producir oportunidades, y no se movió.

**Derivado, no escrito a mano.** Cada cifra sale del registro sellado o de la medición que lo produjo, y ninguna se teclea.
"""

NOT_DONE = """## 6 · Lo que esta línea no hizo

- No tocó la fisiología: ni un parámetro elegido o calibrado, ni `clinical_core/`, ni el lector, ni
  `family_parser.py`, ni `active_order_context.py`, ni `validation/`, ni los baselines, ni ningún registro sellado
  anterior de `docs/revision/`.
- No amplió ninguna autoridad, no tocó ninguna concesión ni ninguna instantánea, no abrió ninguna familia nueva a
  la sombra y `COMMON_CORE_RUNTIME_AUTHORITY` sigue apagada.
- No cableó el paquete a ninguna pantalla, no cambió ninguna retención del lanzador y no escribió nada en ningún
  almacén de revisión.
- No sometió estas trayectorias a ninguna revisión, y no dice de ninguna conducta que estuviera bien o mal.
- No alargó el curso sin tratar para que el desvanecimiento de la reversión fuera medible contra esperar.
- No usó ningún modelo de lenguaje en ninguna ruta.
"""

APPENDIX = """---

## Apéndice técnico

- **El registro.** `docs/revision/PHASE4_OPIOID_REVIEW_SET.json`, identidad `{set_id}`, digesto `{digest}`, fijado
  por el índice de registros históricos bajo el contrato `P3-388_HISTORICAL_RECORD_VERSIONING`. Un registro
  generado es **inmutable**: una representación nueva sería un registro **sucesor**, nunca una corrección de éste.
- **Quién lo construye y quién lo lee.** `test_opioid_review_set.py`: el constructor **sólo lee** lo que
  `test_next_family_analysis` ya midió, y el lector (`load_set`) **nunca levanta una excepción** —un paquete de
  revisión que no carga dice por qué—. El prefijo `test_` es deliberado: las guardas que cuentan los módulos raíz
  de la aplicación lo excluyen y ningún módulo del runtime lo importa.
- **Determinismo.** 0 llamadas de IA, sin aleatoriedad y sin reloj. La semilla es la del motor y dos corridas dan
  los mismos bytes.
- **Deuda que este documento nombra.** `TD-300` (la premisa del invariante heredado), `TD-301` (el mensaje que
  nombra otro perfil), `TD-302` (el alcance de 20 minutos), `TD-303` (el linaje candidato) y la que esta línea
  abre: `TD-351`.
- **Huella de lo medido:**

  - `{schema}` → `{fingerprint}`

**Sin:** fisiología nueva, parámetro elegido o calibrado, cambios en `clinical_core/`, el lector, los baselines,
`validation/` ni ningún registro sellado anterior; sin ampliar ninguna autoridad; sin cablear ninguna pantalla; sin
revisión humana; sin IA; sin puntaje, ranking ni tabla de posiciones; sin iniciar el piloto.
"""


def render_runs(found: Mapping) -> str:
    adapter = found["adapter"]
    return "\n".join([
        "## 1 · Que la familia corre por el núcleo común, medido y no afirmado", "",
        f"La familia está en la lista de familias vivas de la sombra (`runtime_shadow.LIVE_FAMILIES`, leída): "
        f"**{'sí' if found['runs_in_the_shadow'] else 'no'}**. Las vivas son "
        f"{', '.join(f'`{name}`' for name in found['live_families'])}, y no se añadió ninguna.", "",
        "| qué | medido |", "|---|---|",
        f"| adaptador | `{adapter['version']}` |",
        f"| casos que nombra | {', '.join(f'`{case}`' for case in adapter['cases'])} |",
        f"| órdenes que mapea al núcleo | {', '.join(f'`{name}`' for name in adapter['maps'])} |",
        f"| huecos declarados | {', '.join(f'`{name}`' for name in adapter['gaps_declared'])} |",
        f"| autoridad en tiempo de ejecución | {'apagada' if found['authority_is_off'] else 'ENCENDIDA'} |",
        "",
        "**Lo que la sombra registró al abrirse.** El núcleo vivo de este árbol es un **candidato** del linaje y la "
        "compuerta lo dice; la sesión abre igual y entrega sus minutos. Es anterior a este trabajo y se publica "
        "porque un lector tiene que saber con qué núcleo se midió.",
        "",
        "**Y una cosa que hubo que medir para poder publicar el registro.** La vista previa de certificación se "
        "pide dos veces —la variable y el plugin de pytest—, y el fallo de linaje **desaparece sólo cuando están "
        "las dos**: con la variable sola, con el plugin solo y sin nada, aparece. Por eso el registro declara bajo "
        f"cuál condición se midió —vista previa pedida: "
        f"`{found['generated_under']['core_certification_preview_requested'] or 'ninguna'}`, la compuerta refusó "
        f"el núcleo activo: {'sí' if found['generated_under']['the_lineage_gate_refused_the_active_core'] else 'no'}— "
        "y una prueba comprueba que una regeneración bajo la otra condición difiere **exactamente** en estas rutas "
        "y en ninguna otra:",
        "",
    ] + [f"* `{route}`" for route in found["preview_dependent_paths"]] + [
        "",
        "Si la diferencia tocara una serie, un arribo o un título, esa prueba lo diría. `TD-351` recoge que la "
        "deuda anterior describía esto de forma incompleta.",
    ])


def render_invariants(found: Mapping) -> str:
    summary = found["summary"]
    silence = found["inherited_silence"]
    lines = [
        "## 2 · Los invariantes, sobre las dieciocho trayectorias", "",
        "Los once de la etapa 3B se corren **sin tocarlos**, y los que esta familia añade van aparte. Ninguno "
        "impone una presentación clínica.", "",
        "| qué | cuántos |", "|---|---|",
        f"| trayectorias | {summary['trajectories']} |",
        f"| violaciones, como las cuenta la capa heredada | "
        f"{summary['violations_as_the_inherited_layer_counts_them']} |",
        f"| requalificadas porque ninguna autoridad posee la variable | "
        f"{summary['requalified_because_no_authority_owns_the_variable']} |",
        f"| **violaciones tras la requalificación** | **{summary['violations_after_requalification']}** |",
        f"| violaciones de los invariantes que esta familia añade | {summary['added_here_violations']} |",
        f"| violaciones de los que cruzan las trayectorias | {summary['cross_trajectory_violations']} |",
        f"| divergencias entre los dos motores | {summary['divergences']} |",
        f"| invariantes que no pudieron correr | {len(summary['checks_that_could_not_run']) or 'ninguno'} |",
        "",
        f"**Lo que una requalificación NO es.** {summary['what_a_requalification_is_not']}",
        "",
        f"**Los invariantes que esta familia añade** ({len(found['added_checks'])}): "
        + ", ".join(f"`{name}`" for name in found["added_checks"]) + ".",
        "",
        f"**Los que cruzan las trayectorias** ({len(found['cross_trajectory'].get('checks') or ())}): "
        + ", ".join(f"`{check['name']}`" for check in found["cross_trajectory"].get("checks") or ())
        + ". Los dos últimos protegen el **registro** y no la fisiología, y se dicen así.",
    ]
    quiet = list(silence.get("said_nothing_here") or ())
    if quiet:
        lines += ["", f"**Los heredados que aquí no dijeron nada** ({len(quiet)}): "
                      + ", ".join(f"`{name}`" for name in quiet)
                      + ". Un invariante heredado que no dijo nada o bien no halló nada que decir o bien no tiene "
                        "entradas que leer en esta familia."]
    return "\n".join(lines)


def render_set(found: Mapping) -> str:
    lines = [
        "## 3 · Las dieciocho trayectorias, listas para revisión humana", "",
        f"El registro está sellado, indexado y **verificado por un lector**: carga sin un solo problema, con "
        f"{found['scenarios']} escenarios y el digesto que el índice fija. Cada escenario lleva su arribo, lo que "
        "se hizo turno por turno con lo que el modelo espera de cada turno, el cuadro completo del núcleo común, "
        "lo que la sala mostró al lado en cada punto de decisión, la consciencia con sus dos lecturas, las "
        "intervenciones marcadas, la frontera de desarrollo, los pasos del plan que el encuentro no dio y de quién "
        "repite el curso.", "",
        "| camino | categoría propuesta (de autor) |", "|---|---|"]
    for path_id, category in found["categories"].items():
        lines.append(f"| **{path_id}** | `{category}` |")
    lines += ["", "**Un plan cuyo paso no ocurrió, y el curso que por eso se repite.** Es el defecto que halló la "
                  "revisión preliminar de E4 convertido en propiedad del registro: el camino condicional se corrió "
                  "sobre los dos casos, su paso no ocurrió en ninguno, y el registro lo dice en vez de prometerlo "
                  "en el título.", "",
              "| escenario | repite el curso de | paso que no ocurrió |", "|---|---|---|"]
    for identifier, rows in found["not_reached"].items():
        repeats = found["same_course_as"].get(identifier) or "—"
        orders = "; ".join(f"«{row['order']}»" for row in rows)
        lines.append(f"| `{identifier}` | `{repeats}` | {orders} |")
    return "\n".join(lines)


def render_limitations(found: Mapping) -> str:
    lines = ["## 4 · Lo que falta, declarado en el propio registro", "",
             "No es una nota al pie de este documento: cada una está **dentro** del registro almacenado, de modo "
             "que quien lo abra las lea con él. Van **citadas tal como están guardadas**, en el idioma del "
             "paquete de revisión, que es el de la pantalla clínica: traducirlas aquí sería tener dos versiones "
             "de una misma limitación y que una de las dos envejeciera.", ""]
    for entry in found["limitations"]:
        lines += [f"**`{entry['id']}`** · {entry['text']}", ""]
    nots = found["what_this_set_is_not"]
    lines += [f"Y el registro dice de sí mismo lo que no es: `{nots['faculty_review']}` y `{nots['wiring']}`."]
    return "\n".join(lines)


def render_wiring(found: Mapping) -> str:
    wiring = found["wiring"]
    modules = ", ".join(f"`{name}` ({count} líneas)" for name, count in wiring["modules_the_wired_package_needs"].items())
    return "\n".join([
        "## 5 · Qué costaría enchufarlo, medido sobre el paquete que ya está enchufado", "",
        "No es una estimación: es el tamaño del paquete de la etapa 3B, que ya está cableado, leído de sus "
        "archivos.", "",
        f"* Módulos que un paquete cableado necesita: {modules}.",
        f"* Puntos de contacto en `app.py`: {wiring['touch_points_in_app']}.",
        f"* Interruptores de operador que hoy existen: "
        + ", ".join(f"`{flag}`" for flag in wiring["operator_gates_today"]) + ".",
        "",
        f"**Qué cambiaría.** {wiring['what_it_would_change']}",
        "",
        f"**Por qué no se hizo aquí.** {wiring['why_it_is_not_done_here']}",
    ])


def _wrapped(text: str) -> str:
    import textwrap
    out = []
    for line in text.split("\n"):
        if len(line) <= WIDTH or line.startswith(("|", "#")):
            out.append(line)
            continue
        marker = ""
        for candidate in ("* ", "- "):
            if line.startswith(candidate):
                marker, line = candidate, line[len(candidate):]
                break
        wrapped = textwrap.wrap(line, width=WIDTH - len(marker), break_long_words=False, break_on_hyphens=False)
        out.extend([f"{marker}{wrapped[0]}"] + [f"{' ' * len(marker)}{item}" for item in wrapped[1:]])
    return "\n".join(out)


def render_all() -> str:
    """El documento entero, derivado del registro sellado y de la medición que lo produjo."""
    found = consolidation()
    body = "\n\n".join((render_runs(found), render_invariants(found), render_set(found),
                        render_limitations(found), render_wiring(found), NOT_DONE))
    appendix = APPENDIX.format(set_id=found["set_id"], digest=found["digest"], schema=SCHEMA,
                               fingerprint=consolidation_fingerprint(found))
    return _wrapped(f"{HEADER}\n{body}\n\n{appendix}")


def write_document(root=None) -> str:
    """Escribe el documento publicado. Herramienta: ninguna prueba la llama para comprobar nada."""
    base = Path(root or ROOT)
    path = base / DOCUMENT
    path.write_text(render_all(), encoding="utf-8")
    return str(path)
