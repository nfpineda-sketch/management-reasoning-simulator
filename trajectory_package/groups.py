"""P10-TP · Las DECISIONES que una revisión de trayectorias podría informar, y qué pide cada una (declaración, sin medición).

POR QUÉ ESTO ES UNA DECLARACIÓN Y NO UNA MEDICIÓN. Qué pide una decisión está escrito en su fila del registro único; qué trae
una trayectoria se **mide** (``census.observables_of`` y ``features_of``). Este módulo sólo declara el **puente**: qué rasgo
medible pide cada decisión. El puente es el único juicio que esta capa aporta, y por eso va aquí, nombrado, con el estado del
enlace dicho en voz alta: ``PROPOSED_NOT_DECIDED`` mientras ninguna persona docente lo confirme.

AGRUPAR POR LA DECISIÓN, NO POR LA ETAPA NI POR LA FAMILIA. Una persona docente necesita ver juntas las trayectorias que
deciden una misma cosa. El orden dentro de un grupo es por caso y por camino, que son nombres: **ninguna ordenación por
puntaje, ranking ni tabla de posiciones**, que el proyecto prohíbe.
"""
from __future__ import annotations

from typing import Any, Mapping

VERSION = "P10-TP-GROUPS"

#: Los rasgos que una trayectoria puede traer, medidos sobre el ítem almacenado. Un rasgo **no** es una virtud ni un puntaje:
#: es si la trayectoria contiene aquello sobre lo que la decisión pregunta. Si no lo contiene, revisarla no informa esa
#: decisión, y eso es lo que el paquete dice en vez de callarlo.
FEATURES = {
    "TWO_CONSCIOUSNESS_READINGS_THAT_DIFFER": "en al menos un minuto, la consciencia de la sala y la del mecanismo compartido no coinciden",
    "TWO_ENGINE_READINGS_OF_THE_SAME_VARIABLE": "cada lectura trae al lado lo que el motor heredado mostraba en el mismo minuto",
    "AN_SPO2_DIFFERENCE_BETWEEN_THE_TWO_ENGINES": "en al menos un minuto, la saturación del núcleo y la de la sala no coinciden",
    "A_COURSE_BEYOND_MINUTE_20": "la trayectoria llega más allá del minuto 20",
    "A_VARIABLE_THAT_NEVER_MOVES": "al menos un observable mantiene un solo valor en toda la trayectoria",
    "A_PLAN_STEP_THAT_NEVER_OCCURRED": "el registro declara un paso del plan que el encuentro no dio",
    "DEFINITIVE_SOURCE_CONTROL": "la trayectoria muestra el control definitivo de la fuente",
    "A_CONDUCTION_BLOCK": "la trayectoria muestra un bloqueo de la conducción o su ritmo",
}

#: El puente, decisión por decisión. ``asks_for`` son los rasgos que la fila del registro pide; ``quoted`` es lo que la fila
#: dice, copiado y no parafraseado; ``link`` es el estado del enlace. Sólo se declaran decisiones que el registro único ya
#: clasifica: una clave que la reconciliación no conozca deja el paquete incompleto y su prueba roja.
BRIDGE: dict = {
    "M-4": {"asks_for": (), "link": "DECLARED_BY_THE_REGISTRY_ITSELF",
            "quoted": "revisar las 18 trayectorias del opioide y cablear el paquete",
            "what_a_review_decides": "si las dieciocho trayectorias del opioide son aceptables para desarrollo, y con qué limitación."},
    "M-5": {"asks_for": ("A_COURSE_BEYOND_MINUTE_20",), "link": "PROPOSED_NOT_DECIDED",
            "quoted": "control más allá del minuto 20 del opioide",
            "what_a_review_decides": "si el desvanecimiento de la reversión se puede juzgar sin un curso sin tratar que llegue tan lejos como el tratado."},
    "canales_consciencia": {"asks_for": ("TWO_CONSCIOUSNESS_READINGS_THAT_DIFFER",), "link": "PROPOSED_NOT_DECIDED",
                            "quoted": "cuántos canales hay es la pregunta, y de eso depende si una intervención puede revertir lo que causó",
                            "what_a_review_decides": "cuál de las dos lecturas de la consciencia describe a este paciente, cuando no coinciden."},
    "C-D18": {"asks_for": ("AN_SPO2_DIFFERENCE_BETWEEN_THE_TWO_ENGINES",), "link": "PROPOSED_NOT_DECIDED",
              "quoted": "Una decisión docente por entrada, con la referencia de una revisión de trayectoria que la lleve",
              "what_a_review_decides": "si conceder la entrada de diferencia deliberada de la saturación, que hoy espera exactamente una revisión de trayectoria que la lleve."},
    "C-D17": {"asks_for": ("DEFINITIVE_SOURCE_CONTROL",), "link": "PROPOSED_NOT_DECIDED",
              "quoted": "Decisión clínica sobre qué consigue el procedimiento, con revisión docente de las trayectorias de control de la fuente",
              "what_a_review_decides": "si tras la hemostasia la pérdida debe poder detenerse del todo."},
    "C-D19": {"asks_for": ("A_CONDUCTION_BLOCK",), "link": "PROPOSED_NOT_DECIDED",
              "quoted": "el punto de la conducción por potasio, dicho en dos potasios y no en milivoltios por milimol",
              "what_a_review_decides": "dónde cae el punto de la conducción por potasio, leído sobre un paciente y no sobre una constante."},
    "C-D23": {"asks_for": ("A_CONDUCTION_BLOCK",), "link": "PROPOSED_NOT_DECIDED",
              "quoted": "el limite inferior de autorregulacion",
              "what_a_review_decides": "dónde está el límite inferior de autorregulación, que va delante de las reglas de reserva vasodilatadora."},
}

#: El orden en que una persona docente recorre el paquete: por decisión, y dentro de cada decisión por caso y por camino.
#: Los grupos van en el orden en que esta tupla los nombra, que es el orden de la declaración y no el de ninguna cifra.
GROUP_ORDER = ("M-4", "M-5", "canales_consciencia", "C-D18", "C-D17", "C-D19", "C-D23")


def features_of(item: Mapping, observables: Mapping) -> dict:
    """Qué rasgos trae esta trayectoria. Todo medido sobre el ítem almacenado; nada declarado.

    ``observables`` es lo que ``census.observables_of`` ya midió: no se recalcula aquí.
    """
    consciousness = item.get("consciousness") if isinstance(item.get("consciousness"), list) else []
    differing = [point.get("minute") for point in consciousness
                 if isinstance(point, Mapping) and point.get("room") != point.get("shared_mechanism")]
    room = item.get("room") if isinstance(item.get("room"), list) else []
    both, spo2_apart = [], []
    for point in room:
        if not isinstance(point, Mapping):
            continue
        core = point.get("core") if isinstance(point.get("core"), Mapping) else {}
        legacy = point.get("room") if isinstance(point.get("room"), Mapping) else {}
        shared = sorted(set(core) & set(legacy))
        if shared:
            both.append(point.get("minute"))
        try:
            if core.get("spo2") is not None and legacy.get("spo2") is not None and abs(float(core["spo2"]) - float(legacy["spo2"])) > 1e-9:
                spo2_apart.append(point.get("minute"))
        except (TypeError, ValueError):                                # pragma: no cover - no ocurre hoy
            pass
    series = item.get("series") if isinstance(item.get("series"), Mapping) else {}
    minutes = [point.get("minute") for points in series.values() if isinstance(points, list)
               for point in points if isinstance(point, Mapping) and isinstance(point.get("minute"), (int, float))]
    last = max(minutes) if minutes else None
    text = " ".join(str(value) for value in (item.get("purpose"), item.get("title"), item.get("boundary"))).lower()
    present = {
        "TWO_CONSCIOUSNESS_READINGS_THAT_DIFFER": bool(differing),
        "TWO_ENGINE_READINGS_OF_THE_SAME_VARIABLE": bool(both),
        "AN_SPO2_DIFFERENCE_BETWEEN_THE_TWO_ENGINES": bool(spo2_apart),
        "A_COURSE_BEYOND_MINUTE_20": bool(last is not None and last > 20),
        "A_VARIABLE_THAT_NEVER_MOVES": bool(observables.get("never_moves")),
        "A_PLAN_STEP_THAT_NEVER_OCCURRED": bool(observables.get("not_reached")),
        # Medido y NO declarado: ninguna trayectoria almacenada del árbol muestra el control definitivo de la fuente ni un
        # bloqueo de la conducción. Se busca en el texto aprobado de la propia trayectoria, que es donde estaría si existiera.
        "DEFINITIVE_SOURCE_CONTROL": "definitive control" in text and "no definitive control" not in text,
        "A_CONDUCTION_BLOCK": any(word in text for word in ("conduction block", "atrioventricular", "bloqueo av")),
    }
    return {"present": sorted(name for name, yes in present.items() if yes),
            "absent": sorted(name for name, yes in present.items() if not yes),
            "consciousness_minutes_that_differ": [minute for minute in differing if minute is not None],
            "spo2_minutes_that_differ": [minute for minute in spo2_apart if minute is not None],
            "last_minute": last}


def group_of(decision: str) -> dict:
    """La declaración del puente de una decisión. Una decisión que el puente no declara no tiene grupo, y se dice."""
    entry = BRIDGE.get(decision)
    return {} if entry is None else dict(entry, decision=decision)


def bridge_problems(classification: Mapping) -> list:
    """Por qué el puente no es válido contra el registro único. Vacío significa que cada decisión que nombra existe y está clasificada."""
    problems = []
    for decision in GROUP_ORDER:
        if decision not in BRIDGE:
            problems.append(f"the group order names a decision the bridge does not declare: {decision}")
    for decision in sorted(BRIDGE):
        if decision not in GROUP_ORDER:
            problems.append(f"the bridge declares a decision the group order leaves out: {decision}")
        if decision not in classification:
            problems.append(f"the bridge names a decision the single registry does not classify: {decision}")
        for feature in BRIDGE[decision]["asks_for"]:
            if feature not in FEATURES:
                problems.append(f"{decision} asks for a feature that is not declared: {feature}")
        if BRIDGE[decision]["link"] not in ("PROPOSED_NOT_DECIDED", "DECLARED_BY_THE_REGISTRY_ITSELF"):
            problems.append(f"{decision} declares a link state that is not one of the two allowed: {BRIDGE[decision]['link']}")
    return problems
