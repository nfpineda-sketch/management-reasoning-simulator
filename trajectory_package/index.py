"""P10-TP · El ÍNDICE del paquete: qué trayectoria entra, cuál no, y por qué (puro: sin Streamlit, sin motor, sin autoridad, sin núcleo común).

DOS REGLAS DURAS, LAS DOS CON SU CONTROL NEGATIVO Y SU CONTROL POSITIVO:

* **sin procedencia declarada no entra.** Una trayectoria cuya representación no trae el bloque del contrato de versionado no
  dice de qué código ni de qué candidato salió, y revisarla no se podría atribuir a nada.
* **dos candidatos distintos no se mezclan.** Es el punto 10 del mandato: «No transfieras automáticamente evidencia entre
  candidatos diferentes». Un conjunto de revisión pertenece a UN candidato; juntar dos haría que un veredicto no supiera de
  cuál habla.

Y tres reglas más, que no protegen contra una mezcla sino contra la redundancia y contra contar dos veces lo mismo: una
trayectoria que **ya tiene veredicto humano** no está pendiente de revisión; una que **ya tiene ruta** no necesita otra; y una
representación **superada** por un sucesor no se vuelve a contar (sus bytes siguen donde estaban).

NINGUNA ORDENACIÓN POR PUNTAJE. El orden es por grupo de decisión, caso y camino: nombres, no cifras.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Mapping, Sequence

from . import census, groups, pin

VERSION = "P10-TP-INDEX"
ROOT = Path(__file__).resolve().parent.parent
RECORD_PATH = ROOT / "docs" / "revision" / "PHASE10_TRAJECTORY_REVIEW_PACKAGE_V3.json"
RECORD_TYPE = "PHASE10_TRAJECTORY_REVIEW_PACKAGE"
PACKAGE_ID = "TRAJECTORY_REVIEW_PACKAGE_V3"

#: El registro ANTECESOR, que no se reescribe (`TD-2403`). La V1 nombraba las 18 trayectorias del opioide y las 5 del
#: conjunto multiescenario del tono **en sus representaciones de entonces**. El 2026-12-31 esas dos representaciones
#: ganaron un sucesor sellado (`PHASE4_OPIOID_REVIEW_SET_SUCCESSOR.json` y
#: `PHASE3_COMMON_TONE_V1_MULTIFAMILY_REVIEW_SET_SUCCESSOR.json`), así que las que la V1 nombra quedaron **superadas** y
#: la propia regla `A_SUPERSEDED_REPRESENTATION` del paquete las rechaza: el paquete había dejado de poder formar su
#: propio conjunto, y la ruta de revisión apuntaba a una representación superada. Un registro generado es inmutable y una
#: representación nueva es un **sucesor** que nombra al anterior (FD-RECORD-01 a FD-RECORD-04): la V1 sigue donde está,
#: byte por byte, y la V2 nombra las representaciones VIVAS.
#: *[2027-01-01, `TD-2556`]* **Tercera** representación. La V2 guarda, por cada una de sus 23 trayectorias, el estado
#: del candidato en el linaje (`candidate_certification_at_lineage`) y la limitación que de ahí sale. La certificación
#: técnica de `PHASE2_AMENDMENT_8` (apartado 4 del mandato del 2026-12-31) cambió ese estado, así que el constructor de
#: hoy ya no produce lo que la V2 guarda: eso es exactamente una **sucesión** y no una corrección. La V1 y la V2 siguen
#: donde están, byte por byte.
ANTECESOR = "PHASE10_TRAJECTORY_REVIEW_PACKAGE_V2.json"
ANTECESOR_ID = "TRAJECTORY_REVIEW_PACKAGE_V2"
ANTECESOR_SHA256 = "c7ffd0689da559f3ca0000a490932744a6d08c26d8a07c40ca78b287d55ddd14"
ANTECESOR_WHY = ("la V2 guarda en cada una de sus 23 trayectorias el estado del candidato en el linaje, y lo guardaba "
                 "como CANDIDATE. La certificación técnica de `PHASE2_AMENDMENT_8` (apartado 4 del mandato del "
                 "2026-12-31, corrida 53053992665) lo pasó a CERTIFIED, de modo que la limitación "
                 "`THE_CANDIDATE_IS_NOT_A_CERTIFIED_MEMBER_TODAY` deja de acompañar a esas trayectorias. La V3 guarda "
                 "el estado de hoy. Lo que NO cambia: las mismas 23 trayectorias, las mismas representaciones vivas, "
                 "ninguna trayectoria regenerada, ningún digesto histórico recalculado, ninguna autoridad ampliada y "
                 "ninguna revisión humana registrada. La limitación "
                 "`THE_LINEAGE_DOES_NOT_CERTIFY_THE_CORE_IT_RAN_AGAINST` se conserva, porque la sesión de sombra de "
                 "esas trayectorias se abrió de verdad con la compuerta rechazando y certificar después no borra cómo "
                 "corrieron.")
#: El digesto del registro del paquete, fijado en código y **fuera** de la huella del código que lo genera (ver ``pin.py``).
PINNED_RECORD_DIGEST = pin.RECORD_DIGEST
_PIN = object()

NO_PROVENANCE = "NO_DECLARED_PROVENANCE"
NO_CANDIDATE = "THE_CANDIDATE_IS_NOT_DECLARED"
ANOTHER_CANDIDATE = "ANOTHER_CANDIDATE"
HAS_A_VERDICT = "ALREADY_CARRIES_A_HUMAN_VERDICT"
HAS_A_ROUTE = "ALREADY_HAS_A_ROUTE"
SUPERSEDED = "A_SUPERSEDED_REPRESENTATION"
#: `TD-2405`. La sexta razón, y la única que mira el ÍTEM y no el conjunto: un ítem almacenado al que le falte alguno de
#: los campos que la revisión dibuja **no se admite**. Antes el contrato de campos vivía sólo en `review.load`, que al
#: encontrarlo lo informaba como problema del paquete ENTERO y dejaba la página sin abrir (la condición `package` de la
#: compuerta falla cerrado). Medido sobre el árbol: el conjunto multiescenario del tono guarda sus ítems con otra forma
#: --`common`, `intervention`, `table_minutes`, `baseline_facts`-- y no trae `series`, `room`, `consciousness`,
#: `markers`, `boundary`, `not_reached` ni `same_course_as`, así que la revisión no puede dibujarlo. Mientras su
#: representación llevaba veredicto humano la regla `ALREADY_CARRIES_A_HUMAN_VERDICT` lo mantenía fuera y esto no se
#: notaba; su sucesor, que declara que el veredicto **no viaja**, lo dejó admisible y el paquete entero dejó de abrirse.
#: La razón no es una deselección: es el MISMO contrato de campos, aplicado una trayectoria a la vez y con su motivo
#: escrito en el registro, en vez de tumbar el conjunto completo.
NOT_DRAWABLE = "THE_STORED_ITEM_IS_NOT_A_DRAWABLE_TRAJECTORY"
REASONS = (NO_PROVENANCE, NO_CANDIDATE, ANOTHER_CANDIDATE, HAS_A_VERDICT, HAS_A_ROUTE, SUPERSEDED, NOT_DRAWABLE)

#: Los campos que un ítem tiene que traer para que la revisión lo dibuje. Viven aquí, y no en ``review``, porque la
#: admisión los necesita y ``review`` importa a ``index`` (``review.REQUIRED_FIELDS`` los lee de aquí): un solo contrato
#: de campos, leído por los dos.
DRAWABLE_FIELDS = ("scenario_id", "short", "title", "banner", "note", "purpose", "arrival", "timeline", "series", "room",
                   "consciousness", "markers", "boundary", "not_reached", "same_course_as")

STATEMENT = ("Casos sintéticos de desarrollo. Un paquete de trayectorias ya almacenadas para que una persona docente las "
             "revise de una sentada: no es validación clínica, no es una certificación, no es una calibración, no es un "
             "puntaje y no concede ninguna autoridad.")
WHAT_IT_IS = ("El índice de cada trayectoria sellada del árbol y el conjunto de las que hoy no tienen ninguna ruta por la "
              "que revisarlas, agrupadas por la decisión clínica que informan.")
WHAT_IT_IS_NOT = {
    "physiology": "NO_TRAJECTORY_IS_GENERATED_OR_REGENERATED_HERE",
    "digests": "NO_HISTORICAL_DIGEST_IS_RECOMPUTED_AS_THIS_PACKAGES_OWN",
    "authority": "PACKAGING_GRANTS_NO_AUTHORITY_AND_COMMON_CORE_RUNTIME_AUTHORITY_STAYS_FALSE",
    "scoring": "NO_TRAJECTORY_IS_ORDERED_BY_ANY_SCORE_RANKING_OR_LEAGUE_TABLE",
    "faculty_review": "NO_FACULTY_PERSON_HAS_REVIEWED_ANY_TRAJECTORY_OF_THIS_PACKAGE",
    "decisions": "NO_PENDING_CLINICAL_OR_EDUCATIONAL_DECISION_IS_DECIDED_HERE",
}


def trajectories(census_entries: Sequence | None = None) -> list:
    """Cada trayectoria del árbol como un descriptor, con su procedencia y sus rasgos medidos. Una por representación."""
    entries = list(census_entries) if census_entries is not None else census.sets()
    superseded = census.superseded_files(entries)
    out = []
    for entry in entries:
        items = _items_of(entry["file"])
        for scenario in entry["scenarios"]:
            item = items.get(str(scenario).split("#")[0], {})
            observables = entry["observables"][scenario]
            out.append({
                "trajectory_id": f"{entry['file']}::{scenario}",
                "set_file": entry["file"], "set_id": entry["set_id"], "scenario_id": scenario,
                "candidate": entry["candidate"]["candidate"],
                "candidate_how": entry["candidate"]["how"],
                "candidate_certification_at_lineage": entry["candidate"]["certification_at_lineage"],
                "provenance_declared": entry["provenance_declared"],
                "ran_against_a_noncertified_core": entry["preview"]["ran_against_a_noncertified_core"],
                "human_verdict": [record["record"] for record in entry["human_review"]],
                "route": entry["route"]["page_in_app"],
                "superseded_representation": entry["file"] in superseded,
                "observables": observables,
                "features": groups.features_of(item, observables),
                "case_id": item.get("case_id") or _case_of(item, scenario),
                "title": item.get("title"), "short": item.get("short"),
                "missing_fields": [field for field in DRAWABLE_FIELDS if field not in item],
            })
    return out


def _items_of(file_name: str) -> dict:
    record = json.loads((census.REVISION / file_name).read_text(encoding="utf-8"))
    listed = record.get("items")
    if isinstance(listed, Mapping):
        return {str(key): value for key, value in listed.items()}
    return {str((item or {}).get("scenario_id")): item for item in (listed or []) if isinstance(item, Mapping)}


def _case_of(item: Mapping, scenario: Any) -> str | None:
    arrival = item.get("arrival")
    if item.get("case_id"):
        return str(item["case_id"])
    text = str(scenario)
    return text.split(":")[0] if ":" in text else None


def refusals(trajectory: Mapping, *, candidate: Any) -> list:
    """Por qué esta trayectoria no entra en un conjunto de ESTE candidato. Vacío significa que entra."""
    reasons = []
    if not trajectory.get("provenance_declared"):
        reasons.append(NO_PROVENANCE)
    if trajectory.get("candidate") in (None, "None", ""):
        reasons.append(NO_CANDIDATE)
    elif candidate not in (None, "") and trajectory.get("candidate") != candidate:
        reasons.append(ANOTHER_CANDIDATE)
    if trajectory.get("human_verdict"):
        reasons.append(HAS_A_VERDICT)
    if trajectory.get("route"):
        reasons.append(HAS_A_ROUTE)
    if trajectory.get("superseded_representation"):
        reasons.append(SUPERSEDED)
    if trajectory.get("missing_fields"):
        reasons.append(NOT_DRAWABLE)
    return reasons


def admission_problems(selected: Sequence) -> list:
    """Por qué estas trayectorias no pueden formar UN conjunto de revisión. Vacío significa que sí pueden.

    Es la guarda que el paquete expone al resto del árbol, y la que sus controles negativos atacan: si aceptara una
    trayectoria sin procedencia o dos candidatos en el mismo conjunto, no protegería nada.
    """
    problems = []
    if not selected:
        return ["a review set with no trajectory is not a review set"]
    without = sorted(entry.get("trajectory_id") for entry in selected if not entry.get("provenance_declared"))
    if without:
        problems.append(f"{NO_PROVENANCE}: " + ", ".join(str(name) for name in without))
    unnamed = sorted(entry.get("trajectory_id") for entry in selected if entry.get("candidate") in (None, "None", ""))
    if unnamed:
        problems.append(f"{NO_CANDIDATE}: " + ", ".join(str(name) for name in unnamed))
    found = sorted({str(entry.get("candidate")) for entry in selected if entry.get("candidate") not in (None, "None", "")})
    if len(found) > 1:
        problems.append(f"{ANOTHER_CANDIDATE}: one review set is one candidate, and these are {', '.join(found)}")
    repeated = sorted({str(entry.get("trajectory_id")) for entry in selected
                       if [other.get("trajectory_id") for other in selected].count(entry.get("trajectory_id")) > 1})
    if repeated:
        problems.append("THE_SAME_TRAJECTORY_TWICE: " + ", ".join(repeated))
    stale = sorted(str(entry.get("trajectory_id")) for entry in selected if entry.get("superseded_representation"))
    if stale:
        problems.append(f"{SUPERSEDED}: " + ", ".join(stale))
    blank = sorted(str(entry.get("trajectory_id")) for entry in selected if entry.get("missing_fields"))
    if blank:                                                          # `TD-2405`: lo que la revisión no puede dibujar no entra
        problems.append(f"{NOT_DRAWABLE}: " + ", ".join(blank))
    return problems


def cannot_conclude(trajectory: Mapping) -> list:
    """Qué NO se podría concluir de revisar ESTA trayectoria. Medido por trayectoria, no declarado por conjunto.

    Importa más que el tamaño del paquete: una trayectoria que corre contra un núcleo que el linaje no certifica no dice que
    el linaje real la acepte, y un observable que nunca se mueve no informa nada de su mecanismo.
    """
    out = []
    if trajectory.get("ran_against_a_noncertified_core"):
        out.append({"id": "THE_LINEAGE_DOES_NOT_CERTIFY_THE_CORE_IT_RAN_AGAINST",
                    "text": ("La sesión de sombra de esta trayectoria se abrió con el núcleo activo declarado CANDIDATO por la "
                             "compuerta del linaje. Un juicio sobre ella no dice que el linaje real la acepte: dice qué produjo "
                             "ese candidato.")})
    certification = str(trajectory.get("candidate_certification_at_lineage") or "")
    if certification and certification != "CERTIFIED":
        out.append({"id": "THE_CANDIDATE_IS_NOT_A_CERTIFIED_MEMBER_TODAY",
                    "text": (f"El candidato del que salió ({trajectory.get('candidate')}) figura hoy en el linaje como "
                             f"{certification}. Revisarla no lo certifica y certificarlo no la valida clínicamente.")})
    still = trajectory.get("observables", {}).get("never_moves") or []
    if still:
        out.append({"id": "SOME_OBSERVABLES_NEVER_MOVE",
                    "text": ("Estos observables mantienen un solo valor en toda la trayectoria y revisarlos no informa nada de su "
                             "mecanismo: " + ", ".join(still) + ".")})
    empty = trajectory.get("observables", {}).get("empty") or []
    if empty:
        out.append({"id": "SOME_OBSERVABLES_CARRY_NO_VALUE",
                    "text": "Estos observables no traen ningún valor en esta trayectoria: " + ", ".join(empty) + "."})
    if trajectory.get("observables", {}).get("not_reached"):
        out.append({"id": "A_STEP_OF_THE_PLAN_NEVER_OCCURRED",
                    "text": ("El plan de esta trayectoria declara un paso que el encuentro no dio, así que su título promete un "
                             "manejo que el curso no contiene: " + "; ".join(trajectory["observables"]["not_reached"]) + ".")})
    if trajectory.get("observables", {}).get("same_course_as"):
        out.append({"id": "THIS_SCREEN_REPEATS_ANOTHER_COURSE",
                    "text": (f"Esta pantalla repite el curso de {trajectory['observables']['same_course_as']}: un juicio sobre ella "
                             f"es un juicio sobre esa otra, no sobre un manejo distinto.")})
    if not trajectory.get("route"):
        out.append({"id": "NO_AUTHORITY_OWNS_THESE_VALUES",
                    "text": ("Ninguna autoridad posee las variables de esta familia: lo que un residente vería lo produce el motor "
                             "heredado, y la lectura del mecanismo compartido va al lado sin autoridad.")})
    legacy = trajectory.get("observables", {}).get("shown_from_the_legacy_engine") or []
    if legacy:
        out.append({"id": "NEITHER_ENGINE_IS_A_REFERENCE_STANDARD",
                    "text": ("Al lado de cada lectura va lo que el motor heredado mostraba en el mismo minuto. Una diferencia no es "
                             "un error y la cercanía no es un acierto: ninguno de los dos es patrón de referencia.")})
    return out


def grouping(selected: Sequence, *, classification: Mapping | None = None) -> list:
    """Las trayectorias agrupadas por la decisión que informan, en el orden declarado. Una trayectoria puede informar varias."""
    out = []
    for decision in groups.GROUP_ORDER:
        declared = groups.group_of(decision)
        asked = declared.get("asks_for") or ()
        members = [entry for entry in selected
                   if not asked or all(feature in entry["features"]["present"] for feature in asked)]
        members = sorted(members, key=lambda entry: (str(entry.get("case_id") or ""), str(entry.get("scenario_id"))))
        out.append({
            "decision": decision,
            "class": (dict((classification or {}).get(decision) or {}).get("clase")),
            "what_the_registry_asks": declared.get("quoted"),
            "what_a_review_decides": declared.get("what_a_review_decides"),
            "asks_for": list(asked), "link": declared.get("link"),
            "trajectories": [entry["trajectory_id"] for entry in members],
            "trajectories_that_do_not_carry_it": sorted(entry["trajectory_id"] for entry in selected
                                                        if entry not in members),
            "ordered_by": "decision group, then case, then scenario -- names, never a score",
        })
    return out


def order(selected: Sequence, *, classification: Mapping | None = None) -> list:
    """El orden en que la revisión recorre el paquete: grupo por grupo, sin repetir una trayectoria y **sin ninguna cifra**.

    Una trayectoria que informa varias decisiones aparece **una sola vez**, en el primer grupo que la nombra: una pantalla
    repetida sería un segundo juicio sobre el mismo material.
    """
    seen, out = set(), []
    for group in grouping(selected, classification=classification):
        for identifier in group["trajectories"]:
            if identifier not in seen:
                seen.add(identifier)
                out.append(identifier)
    return out


# -- leer el registro del paquete -------------------------------------------------------------------------------------------

def load(path: Path | None = None, *, expected_digest: Any = _PIN) -> dict:
    """El registro del paquete, verificado. ``{"ok", "problems", "digest", "record"}``. Nunca lanza."""
    result: dict = {"ok": False, "problems": [], "digest": None, "record": {}}
    try:
        record = json.loads(Path(path or RECORD_PATH).read_text(encoding="utf-8"))
    except Exception as error:
        return {**result, "problems": [f"the package record cannot be read ({type(error).__name__})"]}
    if not isinstance(record, dict):
        return {**result, "problems": ["the package record is not a record"]}
    claimed = record.get("record_digest")
    body = {key: value for key, value in record.items() if key != "record_digest"}
    try:
        recomputes = record.get("record_type") == RECORD_TYPE and claimed == census._digest(body)
    except (TypeError, ValueError):                                    # pragma: no cover - no ocurre hoy
        recomputes = False
    if not recomputes:
        return {**result, "problems": ["the package record is not the stored one (its digest does not recompute)"]}
    pin = PINNED_RECORD_DIGEST if expected_digest is _PIN else expected_digest
    if pin is not None and claimed != pin:
        return {**result, "problems": ["the package record is not the pinned one (a regenerated package is refused until its digest is pinned in code)"]}
    if record.get("package_id") != PACKAGE_ID:
        return {**result, "problems": ["the package record is not this package"]}
    return {"ok": True, "problems": [], "digest": claimed, "record": record}
