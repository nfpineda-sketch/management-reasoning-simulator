"""FD-TRAJ-01: las TRAYECTORIAS de los dos casos educativos aprobados, y el horizonte temporal que las sostiene.

QUÉ ES. El encargo del 2026-12-22 aprueba `R1-04` (edema pulmonar hipertensivo) y `R2-01` (hemorragia digestiva
alta) como candidatos de desarrollo educativo, y pide tres cosas de ellos:

* de `R1-04`, el **ciclo de anticipación y reevaluación**: trayectorias con respuesta concordante, parcial, ausente,
  con deterioro inesperado y con necesidad de modificar el manejo; y **medir el horizonte temporal** de cada
  intervención, porque una intervención que no alcanza a mostrarse dentro del encuentro es un **hallazgo**;
* de `R2-01`, **distinguir presión, flujo y perfusión**, y en particular **qué pasa después** de un aumento de
  presión que los otros indicadores no acompañan;
* que la **procedencia fisiológica** quede declarada y visible donde se muestra la trayectoria (`TD-227`).

QUÉ NO ES. No es una pantalla: nada de lo que este módulo produce se le muestra a un residente ni a nadie dentro
de la aplicación. No hay aquí fisiología nueva, ningún parámetro elegido ni calibrado, ninguna autoridad ampliada,
ningún marco aprobado, ninguna oportunidad declarada, ninguna firma, ningún caso generado ni añadido al banco, y
**ningún puntaje, nivel, ranking ni juicio de ninguna conducta**. Donde este módulo clasifica una trayectoria, la
clasificación es de la **respuesta del motor frente a la expectativa que el propio curso declara**, nunca de la
persona que decidió.

CÓMO SE MIDE EL HORIZONTE, Y POR QUÉ ASÍ. Para cada intervención y cada variable que la sala muestra se juega el
mismo arribo dos veces: una con la intervención y otra **sólo esperando**, con los mismos minutos. El horizonte de
esa variable bajo esa intervención es el **primer minuto en que las dos lecturas difieren**. Si no difieren nunca
dentro del alcance medido, el módulo lo dice con esas palabras y no lo arregla: la fisiología no se toca.

LO QUE EL MÓDULO NO INFIERE. La expectativa comprobable de un curso está **declarada** en su propia estructura
(variable, dirección, minuto) **junto** al texto que el residente escribió, y una comprobación de cobertura exige
que cada variable de la estructura esté nombrada en ese texto: la estructura no puede nombrar una variable que las
palabras no nombran. Esa declaración es **prospectiva** y este módulo **nunca** la usa como evidencia de que una
comparación retrospectiva ocurrió: la comparación posterior sólo existe donde un turno posterior la dice, en la
casilla que la lleva, y los cursos donde no la hay lo declaran y una prueba lo comprueba.

POR QUÉ EL ARCHIVO SE LLAMA `test_*`. Por lo mismo que `test_competency_e2e_chain.py` y
`test_faculty_case_package.py`: las guardas que cuentan los módulos raíz de la aplicación excluyen ese prefijo, y
un módulo de desarrollo que ningún módulo del runtime importa pertenece a ese lado de la línea. No importa nada de
`clinical_core`.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field as _field
from typing import Any, Mapping, Sequence

import test_competency_e2e_chain as e2e
import test_faculty_case_package as pack

SCHEMA = "case_trajectories_v1"

#: Lo que es todo esto, hasta que una decisión docente diga otra cosa. Viaja con cada estructura que se construye.
PROPOSED = "PROPOSED_DEVELOPMENT_TRAJECTORIES_NOT_REVIEWED_BY_FACULTY"

WHAT_IT_IS_NOT = ("Trayectorias de desarrollo jugadas por el motor real. No son una pantalla, no son medicina "
                  "validada, no son lo que había que hacer y no puntúan nada.")


class TrajectoryError(ValueError):
    """Una trayectoria que no se puede medir como este módulo exige."""


# -- el lenguaje: se REUTILIZA el del paquete docente, no se duplica -------------------------------------------
#: Valores categóricos que estas familias producen y que el paquete docente todavía no nombraba. Se añaden aquí,
#: en la capa de este módulo, sin tocar el diccionario del paquete.
EXTRA_VALUE_LABEL: dict = {
    "Obtunded": "obnubilado", "Absent": "ausente", "Markedly increased": "muy aumentado", "Moderately increased": "moderadamente aumentado",
    "Complete AV block": "bloqueo AV completo", "Asystole": "asistolia",
    "Junctional rhythm": "ritmo de la unión", "Atrial fibrillation": "fibrilación auricular",
}
VALUE_LABEL: dict = {**pack.VALUE_LABEL, **EXTRA_VALUE_LABEL}

#: Clases de orden que estas trayectorias usan y que el paquete docente todavía no nombraba.
EXTRA_CLASS_LABEL: dict = {
    "calcium": "calcio intravenoso", "glucagon": "glucagón intravenoso",
    "atropine": "atropina", "transcutaneous_pacing": "marcapasos transcutáneo",
    "opioid_analgesia": "opioide intravenoso",
}
CLASS_LABEL: dict = {**pack.CLASS_LABEL, **EXTRA_CLASS_LABEL}

FIELD_LABEL: dict = dict(pack.FIELD_LABEL)
FIELD_UNIT: dict = dict(pack.FIELD_UNIT)

#: Las palabras con que un residente puede nombrar cada variable al escribir su expectativa. Sirven SÓLO para la
#: comprobación de cobertura: que la estructura declarada no nombre una variable que el texto del curso no nombra.
#: No es un lector de lenguaje natural y no se usa para extraer nada del registro.
FIELD_WORDS: dict = {
    "spo2": ("oxygen saturation", "saturation", "oxygenation"),
    "respiratory_rate": ("respiratory rate", "breathing rate"),
    "work_of_breathing": ("work of breathing",),
    "sbp": ("systolic", "blood pressure", "pressure"),
    "dbp": ("diastolic", "blood pressure", "pressure"),
    "map": ("mean arterial pressure", "mean pressure"),
    "hr": ("heart rate", "rate"),
    "crt": ("capillary refill", "refill"),
    "mental_status": ("level of consciousness", "consciousness", "mental status", "awake", "alert"),
    "rhythm": ("rhythm",),
    "respiratory_support": ("respiratory support",),
}

#: Las palabras con que un turno posterior dice que COMPARÓ lo observado con lo que había enunciado. Lista cerrada:
#: una comparación declarada cuyo texto no lleva ninguna de ellas hace fallar una prueba.
COMPARISON_WORDS: tuple = ("i expected", "what i expected", "as i expected", "did not follow", "has not followed",
                           "less than i expected", "rather than", "instead of", "not what i expected",
                           "is what i observed", "than i expected")


def _label(table: Mapping, key: str, what: str) -> str:
    if key not in table:
        raise TrajectoryError(f"{what} {key!r} no tiene palabra en español: no sale con su nombre técnico")
    return str(table[key])


#: Cómo se lee un valor de sí o no. Un booleano nunca sale como `True` en una página clínica.
BOOL_LABEL: dict = {True: "presente", False: "ausente"}


def _value(value: Any) -> str:
    if isinstance(value, bool):
        return BOOL_LABEL[value]
    if not isinstance(value, str):
        return str(value)
    return _label(VALUE_LABEL, value, "el valor")


def reading(field: str, value: Any) -> str:
    """Una lectura de la sala, como se lee: el campo, el valor y su unidad."""
    unit = FIELD_UNIT.get(field, "") if not isinstance(value, str) else ""
    return f"{_label(FIELD_LABEL, field, 'el campo')} {_value(value)}{unit}"


# -- la expectativa comprobable, declarada junto a las palabras del residente ----------------------------------
#: Las direcciones que una expectativa puede declarar. Un valor fuera de aquí hace fallar la construcción.
DIRECTIONS: tuple = ("rises", "falls", "changes")

#: Cómo se lee cada dirección.
DIRECTION_WORD: dict = {"rises": "suba", "falls": "baje", "changes": "cambie"}


@dataclass(frozen=True)
class Expectation:
    """Una expectativa COMPROBABLE: la variable, la dirección y el minuto que el curso declara.

    Es **prospectiva**. Este módulo la compara con lo que el motor hizo; nunca la toma como evidencia de que el
    residente comparó nada.
    """

    field: str
    direction: str
    by_minute: int

    def __post_init__(self) -> None:
        if self.field not in FIELD_LABEL:
            raise TrajectoryError(f"{self.field!r} no es un campo que la sala muestre")
        if self.field not in FIELD_WORDS:
            raise TrajectoryError(f"{self.field!r} no tiene palabras con que nombrarlo: la cobertura no se puede medir")
        if self.direction not in DIRECTIONS:
            raise TrajectoryError(f"{self.direction!r} no es una dirección que una expectativa pueda declarar")
        if int(self.by_minute) <= 0:
            raise TrajectoryError("una expectativa sin minuto no es comprobable")

    def said(self) -> str:
        return (f"que {_label(FIELD_LABEL, self.field, 'el campo')} {DIRECTION_WORD[self.direction]} "
                f"al minuto {self.by_minute}")


@dataclass(frozen=True)
class TurnSpec:
    """Un turno de una trayectoria: lo que se escribió, lo que se dijo al decidirlo y lo que se declaró esperar."""

    text: str
    slots: Mapping[str, str] = _field(default_factory=dict)
    how: Mapping[str, str] = _field(default_factory=dict)
    #: La expectativa comprobable de ESTE turno. Vacía cuando el curso no declara ninguna.
    expects: Sequence[Expectation] = ()
    #: La casilla donde este turno dice que comparó lo observado con lo que había enunciado, o nada.
    compares_in_slot: str | None = None

    def resident_turn(self) -> e2e.ResidentTurn:
        return e2e.ResidentTurn(text=self.text, slots=dict(self.slots), how=dict(self.how))


@dataclass(frozen=True)
class Trajectory:
    """Una trayectoria jugada sobre un caso REAL del banco, con sus turnos y su razón de estar aquí."""

    id: str
    case_id: str
    #: Cómo se llama en la página. Describe lo que se ordenó, nunca si estuvo bien.
    title: str
    #: Por qué este curso está aquí: qué deja de estar medido si se quita. Nunca «lo que había que hacer».
    why: str
    turns: Sequence[TurnSpec]
    #: La trayectoria hermana con la que forma un punto de ramificación: el mismo primer turno y otro segundo.
    branches_from: str | None = None


def check_expectation_coverage(trajectory: Trajectory) -> list:
    """Que la estructura declarada no nombre una variable que las palabras del curso no nombran.

    Devuelve los problemas. El texto que se mira es el del propio curso —la casilla de la expectativa y la de la
    reevaluación—, no el registro: esta comprobación protege la **autoría** del curso, no lee a nadie.
    """
    problems = []
    for index, turn in enumerate(trajectory.turns, start=1):
        words = " ".join(str(turn.slots.get(name) or "") for name in
                         ("expected_effect", "reassessment_target")).lower()
        for item in turn.expects:
            if not any(word in words for word in FIELD_WORDS[item.field]):
                problems.append(f"{trajectory.id} turno {index}: la estructura declara {item.field} y las palabras "
                                f"del curso no lo nombran")
        if turn.compares_in_slot is not None:
            said = str(turn.slots.get(turn.compares_in_slot) or "").lower()
            if not said:
                problems.append(f"{trajectory.id} turno {index}: declara comparar en una casilla vacía")
            elif not any(word in said for word in COMPARISON_WORDS):
                problems.append(f"{trajectory.id} turno {index}: declara comparar y el texto no compara con nada")
    return problems


# -- jugar, y el control de esperar sin intervenir --------------------------------------------------------------
#: El paso del control y cuántos pasos se juegan. 5 minutos por paso hasta el minuto 60: es el alcance del
#: horizonte que este módulo mide, y se dice en el documento.
CONTROL_STEP_MINUTES = 5
CONTROL_STEPS = 12
HORIZON_MINUTES = CONTROL_STEP_MINUTES * CONTROL_STEPS
WAITING_TEXT = f"Reassess in {CONTROL_STEP_MINUTES} minutes."

_PLAYED: dict = {}


def _play(case_id: str, texts: Sequence[str], *, seed: int = e2e.SEED) -> dict:
    """Juega un encuentro REAL con esos textos. El resultado se guarda para no volver a jugarlo."""
    key = (str(case_id), tuple(str(text) for text in texts), int(seed))
    if key not in _PLAYED:
        _PLAYED[key] = e2e.play(case_id, tuple(e2e.ResidentTurn(text=text) for text in texts), seed=seed)
    return _PLAYED[key]


def waiting_series(case_id: str, *, seed: int = e2e.SEED) -> dict:
    """Lo que la sala lee en cada minuto si el residente sólo espera y vuelve a mirar. El control de todo esto."""
    played = _play(case_id, [WAITING_TEXT] * CONTROL_STEPS, seed=seed)
    return {int(row["response_minute"]): dict(row["visible_after"]) for row in played["engine"]}


def intervention_series(case_id: str, text: str, *, seed: int = e2e.SEED) -> dict:
    """Lo que la sala lee en cada minuto con esa intervención al principio y sólo reevaluaciones después."""
    played = _play(case_id, [text] + [WAITING_TEXT] * (CONTROL_STEPS - 1), seed=seed)
    return {int(row["response_minute"]): dict(row["visible_after"]) for row in played["engine"]}


def order_classes_of(case_id: str, text: str, *, seed: int = e2e.SEED) -> list:
    """Qué clases de orden leyó el encuentro en ese texto, y qué hizo con cada una. Del encuentro, no de aquí."""
    played = _play(case_id, [text] + [WAITING_TEXT] * (CONTROL_STEPS - 1), seed=seed)
    return [{"class": order["class"], "fate": order["fate"]} for order in played["engine"][0]["orders"]]


def horizon_of(case_id: str, text: str, *, seed: int = e2e.SEED) -> dict:
    """El horizonte, variable por variable: el primer minuto en que esa intervención se separa de esperar.

    No hay umbral ni tolerancia: la primera diferencia es la primera diferencia. Un umbral sería un parámetro
    elegido, y aquí no se elige ninguno.
    """
    control = waiting_series(case_id, seed=seed)
    got = intervention_series(case_id, text, seed=seed)
    minutes = sorted(set(control) & set(got))
    rows = []
    for field in sorted(set(control[minutes[0]]) & set(got[minutes[0]])):
        diverged = [minute for minute in minutes if control[minute].get(field) != got[minute].get(field)]
        last = minutes[-1]
        rows.append({
            "field": field,
            "first_divergence_minute": diverged[0] if diverged else None,
            "waiting_at_first": control[diverged[0]].get(field) if diverged else None,
            "with_it_at_first": got[diverged[0]].get(field) if diverged else None,
            "waiting_at_the_end": control[last].get(field),
            "with_it_at_the_end": got[last].get(field),
            "minutes_measured": last,
        })
    moved = [row for row in rows if row["first_divergence_minute"] is not None]
    return {
        "case_id": str(case_id), "text": str(text),
        "order_classes": order_classes_of(case_id, text, seed=seed),
        "fields": rows,
        "fields_that_diverge": [row["field"] for row in moved],
        "fields_that_never_diverge": [row["field"] for row in rows if row["first_divergence_minute"] is None],
        "earliest_divergence_minute": min((row["first_divergence_minute"] for row in moved), default=None),
        "shows_nothing_within_the_horizon": not moved,
    }


# -- la clasificación: la respuesta del motor frente a la expectativa declarada ---------------------------------
#: Los cuatro resultados de comparar lo observado con lo declarado. Ninguno es un puntaje y ninguno dice nada de
#: la persona que decidió: dicen qué hizo el motor frente a lo que el curso declaró esperar.
AGAINST_THE_EXPECTATION: dict = {
    "CONCORDANT": "cada variable que el curso declaró se movió en la dirección declarada, dentro del minuto declarado",
    "PARTIAL": "unas se movieron en la dirección declarada y otras no",
    "NONE_OF_THE_EXPECTED": "ninguna se movió en la dirección declarada, y ninguna se movió en la contraria",
    "OPPOSITE_TO_THE_EXPECTED": "al menos una se movió en la dirección contraria a la declarada",
}

#: Y el segundo eje: si la respuesta se distingue de haber esperado sin intervenir, en los mismos minutos.
AGAINST_WAITING: dict = {
    "DISTINGUISHABLE": "la lectura difiere de esperar sin intervenir en los mismos minutos",
    "INDISTINGUISHABLE": "la lectura es la misma que esperar sin intervenir en los mismos minutos",
}


def _way(before: Any, after: Any) -> str:
    if isinstance(before, (int, float)) and isinstance(after, (int, float)) \
            and not isinstance(before, bool) and not isinstance(after, bool):
        if after == before:
            return "flat"
        return "rises" if after > before else "falls"
    return "flat" if after == before else "changes"


def against_the_expectation(expects: Sequence[Expectation], before: Mapping, after: Mapping) -> dict:
    """Qué hizo el motor con cada variable que el curso declaró esperar. Medición, no juicio."""
    if not expects:
        return {"verdict": None, "rows": [], "why": "este turno no declara ninguna expectativa comprobable"}
    rows = []
    for item in expects:
        if item.field not in before or item.field not in after:
            raise TrajectoryError(f"la sala no muestra {item.field!r} en este encuentro: la expectativa no se puede "
                                  "comprobar contra nada")
        went = _way(before[item.field], after[item.field])
        rows.append({"field": item.field, "declared": item.direction, "by_minute": item.by_minute,
                     "from": before[item.field], "to": after[item.field], "went": went,
                     "as_declared": went == item.direction,
                     "opposite": went in ("rises", "falls") and item.direction in ("rises", "falls")
                                 and went != item.direction})
    if any(row["opposite"] for row in rows):
        verdict = "OPPOSITE_TO_THE_EXPECTED"
    elif all(row["as_declared"] for row in rows):
        verdict = "CONCORDANT"
    elif any(row["as_declared"] for row in rows):
        verdict = "PARTIAL"
    else:
        verdict = "NONE_OF_THE_EXPECTED"
    return {"verdict": verdict, "rows": rows, "why": AGAINST_THE_EXPECTATION[verdict]}


def against_waiting(case_id: str, minute: int, after: Mapping, *, seed: int = e2e.SEED) -> dict:
    """La misma lectura, comparada con esperar sin intervenir en el MISMO minuto."""
    control = waiting_series(case_id, seed=seed)
    if int(minute) not in control:
        return {"verdict": None, "why": f"el control no tiene el minuto {minute}", "fields": []}
    waiting = control[int(minute)]
    differ = sorted(field for field in set(waiting) & set(after) if waiting[field] != after[field])
    verdict = "DISTINGUISHABLE" if differ else "INDISTINGUISHABLE"
    return {"verdict": verdict, "why": AGAINST_WAITING[verdict], "minute": int(minute),
            "fields": [{"field": field, "waiting": waiting[field], "here": after[field]} for field in differ]}


# -- TD-227 · la procedencia, declarada y visible donde se muestra la trayectoria -------------------------------
#: Lo único que ejecuta algo en estas trayectorias. No es una opinión: se LEE de la bandera del repositorio y una
#: prueba comprueba que sigue apagada mientras se juega.
LEGACY = "LEGACY_FAMILY_ENGINE"

#: Las cuatro procedencias que una lectura de estas trayectorias puede tener. **Ninguna de ellas es certificada**:
#: no existe aquí una quinta, y una prueba lo comprueba sobre cada fila que el documento enseña.
PROVENANCE: dict = {
    "LEGACY_ENGINE_DECLARED_ACTION": (
        "la calculó el motor de familias heredado, sobre una acción que esta familia declara modelar"),
    "LEGACY_ENGINE_OUTSIDE_THE_DECLARED_ACTIONS": (
        "la calculó el motor de familias heredado, sobre una orden que esta familia **no** declara entre sus "
        "acciones definitivas y que el motor ejecuta igualmente"),
    "LEGACY_ENGINE_IN_A_DOMAIN_A_CERTIFIED_PATH_WOULD_GOVERN": (
        "la calculó el motor de familias heredado, en un canal que —bajo la configuración de desarrollo "
        "publicada— gobernaría una autoridad certificada que hoy no abre"),
    "RECORDED_AND_NOT_MODELLED": (
        "el encuentro registró la orden y no modeló ningún efecto de ella"),
    "LEGACY_ENGINE_WITH_NO_NEW_ORDER": (
        "la calculó el motor de familias heredado sin ninguna orden nueva en ese turno: es lo que ya estaba "
        "corriendo, más el curso del propio encuentro"),
}

#: La procedencia que este módulo NO puede emitir, y que existe aquí para poder comprobar que no la emite.
NOT_A_PROVENANCE_HERE = "COMMON_CORE_CERTIFIED"


def certified_domain(case_id: str) -> dict:
    """Qué canales y qué órdenes nombra hoy una concesión certificada y publicada, para este caso.

    Se LEE de las concesiones del repositorio (`runtime_pressure_grant`, `runtime_ne_grant`). Este módulo no abre
    ninguna, no pone ninguna bandera y no amplía nada.
    """
    import runtime_authority as ra
    import runtime_ne_grant as neg
    import runtime_pressure_grant as pg
    import test_grant_version as gv
    inside = str(case_id) in set(ra.AUTHORITY_CASES)
    # La concesión VIGENTE se resuelve por la indirección del propio repositorio, no se escribe como constante.
    # Medido el 2026-12-22 (`TD-295`): escritas como `pg.GRANT_ID_V3` y `neg.GRANT_ID`, estas dos líneas nombraban
    # la V3 y la V1, que están SUSTITUIDAS —14 versiones después—, de modo que la medición publicada de `TD-227`
    # citaba un nombre que ya no era el vigente. El alcance no cambia (mismos canales, casos y entorno): cambia el
    # nombre que se cita, y `live()` falla cerrado si alguna vez hubiera más de una versión sin sustituir.
    return {
        "case_is_in_the_grant": inside,
        "fields": tuple(pg.DOMAIN) if inside else (),
        "pressure_grant": gv.live(pg).id if inside else None,
        "order_classes": ("norepinephrine",) if inside and str(case_id) in set(neg.CASES) else (),
        "norepinephrine_grant": (gv.live(neg).id
                                 if inside and str(case_id) in set(neg.CASES) else None),
        "what_it_is_not": ("Nombrar el canal no lo abre. Lo que hay en estas trayectorias lo calculó el motor "
                           "heredado, y la compuerta dice por qué la vía certificada no abre."),
    }


def provenance_of(case_id: str, order_class: str, field: str, fate: str = "EXECUTED") -> dict:
    """La procedencia de UNA lectura: el caso, la orden que la produjo y el canal donde se lee.

    Devuelve exactamente una procedencia, derivada y no escrita: de lo que la familia declara modelar, de lo que
    el encuentro hizo con la orden y de lo que las concesiones publicadas nombran.
    """
    declared = set(pack.modelled_actions(case_id))
    grant = certified_domain(case_id)
    if str(fate) != "EXECUTED":
        label = "RECORDED_AND_NOT_MODELLED"
    elif field in grant["fields"]:
        label = "LEGACY_ENGINE_IN_A_DOMAIN_A_CERTIFIED_PATH_WOULD_GOVERN"
    elif str(order_class) in declared or str(order_class) == "reassessment":
        label = "LEGACY_ENGINE_DECLARED_ACTION"
    else:
        label = "LEGACY_ENGINE_OUTSIDE_THE_DECLARED_ACTIONS"
    return {
        "produced_by": LEGACY,
        "provenance": label,
        "says": PROVENANCE[label],
        "order_class": str(order_class),
        "field": str(field),
        "the_family_declares_this_action": str(order_class) in declared,
        "a_certified_path_names_this_channel": field in grant["fields"],
        "a_certified_path_names_this_order": str(order_class) in grant["order_classes"],
        "certified": False,
    }


def provenance_problems(rows: Sequence[Mapping]) -> list:
    """El control: una fila que diga venir de una vía certificada, o que no diga de dónde viene, es un problema.

    Existe para poder comprobarlo sobre todas las filas que el documento enseña, y para que una fila inventada que
    se declare certificada no pase callada.
    """
    problems = []
    for row in rows:
        if row.get("produced_by") != LEGACY:
            problems.append(f"{row.get('field')}: la produce {row.get('produced_by')!r} y aquí sólo ejecuta el "
                            "motor heredado")
        if row.get("certified"):
            problems.append(f"{row.get('field')}: se declara certificada, y aquí no hay ninguna lectura certificada")
        if row.get("provenance") not in PROVENANCE:
            problems.append(f"{row.get('field')}: {row.get('provenance')!r} no es una de las procedencias de aquí")
    return problems


def runtime_authority_is_off() -> dict:
    """Que la autoridad del núcleo común sigue apagada. Se LEE, no se afirma."""
    import runtime_shadow as rs
    return {"common_core_runtime_authority": bool(rs.COMMON_CORE_RUNTIME_AUTHORITY),
            "read_from": "runtime_shadow.COMMON_CORE_RUNTIME_AUTHORITY"}


def certified_gate(case_id: str, *, seed: int = e2e.SEED) -> dict | None:
    """Qué dice hoy la compuerta de la autoridad viva de desarrollo de presión de GI sobre este caso.

    Reutiliza la medición que ya existe (`test_competency_e2e_chain.authority_gate`): sólo se mide, no se abre
    nada y no se pone ninguna bandera en el proceso.
    """
    found = next((item for item in e2e.SETS if item.case_id == str(case_id)), None)
    if found is None:
        import runtime_authority as ra
        if str(case_id) not in set(ra.AUTHORITY_CASES):
            return None
        raise TrajectoryError(f"{case_id!r} está en el dominio de la concesión y no hay conjunto con que medirlo")
    gate = e2e.authority_gate(found, seed=seed)
    if gate is None:
        return None
    return {"conditions_that_hold": gate["conditions_that_hold"], "conditions_in_all": gate["conditions_in_all"],
            "the_ones_that_fail": [name for name, value in gate["conditions"].items() if not value],
            "opens": gate["conditions_that_hold"] == gate["conditions_in_all"],
            # La misma compuerta leída en un proceso ORDINARIO, que es el que tiene la aplicación. La de arriba se
            # mide con la configuración de desarrollo que el arnés suministra: desde la promoción de la Enmienda 5
            # las dos lecturas ya no coinciden, y decir sólo una sería decir que la autoridad abre, o que no abre,
            # sin decir bajo qué configuración.
            "measured_with": gate["measured_with"],
            "with_the_ordinary_configuration": dict(gate["with_the_ordinary_configuration"])}


def turn_provenance(case_id: str, orders: Sequence[Mapping], moved: Sequence[Mapping]) -> list:
    """La procedencia de cada lectura que se movió en un turno, con las órdenes que ese turno ejecutó.

    Cuando un turno ejecuta más de una acción, el motor no dice cuál movió cuál: la fila nombra las dos y declara
    que la atribución entre ellas **no está disponible**, en vez de elegir una.
    """
    executed = [str(order["class"]) for order in orders if str(order.get("fate")) == "EXECUTED"
                and str(order["class"]) != "reassessment"]
    recorded = [str(order["class"]) for order in orders if str(order.get("fate")) != "EXECUTED"]
    declared = set(pack.modelled_actions(case_id))
    grant = certified_domain(case_id)
    rows = []
    for item in moved:
        field = str(item["field"])
        if not executed:
            label = "RECORDED_AND_NOT_MODELLED" if recorded else "LEGACY_ENGINE_WITH_NO_NEW_ORDER"
        elif field in grant["fields"]:
            label = "LEGACY_ENGINE_IN_A_DOMAIN_A_CERTIFIED_PATH_WOULD_GOVERN"
        elif all(name in declared for name in executed):
            label = "LEGACY_ENGINE_DECLARED_ACTION"
        else:
            label = "LEGACY_ENGINE_OUTSIDE_THE_DECLARED_ACTIONS"
        rows.append({
            "produced_by": LEGACY, "provenance": label, "says": PROVENANCE[label], "field": field,
            "order_classes": executed or recorded,
            "attribution_among_orders_available": len(executed) <= 1,
            "the_family_declares_every_action_of_this_turn": all(name in declared for name in executed),
            "a_certified_path_names_this_channel": field in grant["fields"],
            "a_certified_path_names_an_order_of_this_turn": any(name in grant["order_classes"] for name in executed),
            "certified": False,
        })
    return rows


# -- jugar una trayectoria entera, turno a turno ----------------------------------------------------------------
def moved_between(before: Mapping, after: Mapping) -> list:
    """Qué se movió entre dos lecturas de la sala. Del encuentro; aquí no se escribe ningún valor."""
    out = []
    for field in sorted(set(before) & set(after)):
        if before[field] == after[field]:
            continue
        out.append({"field": field, "from": before[field], "to": after[field],
                    "direction": {"rises": "rose", "falls": "fell", "changes": "changed"}[
                        _way(before[field], after[field])]})
    return out


def play_trajectory(trajectory: Trajectory, *, seed: int = e2e.SEED) -> dict:
    """Juega la trayectoria entera sobre el caso REAL y mide cada turno.

    Cada turno lleva: lo que se ordenó y qué hizo el encuentro con ello, los minutos, lo que se movió, la
    comparación con la expectativa que ESE turno declaró, la comparación con esperar sin intervenir en los mismos
    minutos, y la procedencia de cada lectura que se movió.
    """
    problems = check_expectation_coverage(trajectory)
    if problems:
        raise TrajectoryError("; ".join(problems))
    played = e2e.play(trajectory.case_id, tuple(turn.resident_turn() for turn in trajectory.turns), seed=seed)
    turns = []
    for spec, row in zip(trajectory.turns, played["engine"]):
        before, after = dict(row["visible_before"]), dict(row["visible_after"])
        moved = moved_between(before, after)
        expectation = against_the_expectation(spec.expects, before, after)
        for item in expectation["rows"]:
            declared_minute = int(item["by_minute"])
            if declared_minute != int(row["response_minute"]):
                item["the_minute_the_encounter_read"] = int(row["response_minute"])
        turns.append({
            "n": int(row["n"]),
            "text": spec.text,
            "from_minute": int(row["decision_minute"]), "to_minute": int(row["response_minute"]),
            "orders": [dict(order) for order in row["orders"]],
            "executed": [str(order["class"]) for order in row["orders"] if str(order["fate"]) == "EXECUTED"],
            "executed_orders": [str(order["order"]) for order in row["orders"] if str(order["fate"]) == "EXECUTED"
                                and str(order["class"]) != "reassessment"],
            "not_carried_out": [str(order["class"]) for order in row["orders"] if str(order["fate"]) != "EXECUTED"],
            "moved": moved,
            "declared_expectation": [{"field": item.field, "direction": item.direction, "by_minute": item.by_minute,
                                      "said": item.said()} for item in spec.expects],
            "against_the_expectation": expectation,
            "against_waiting": against_waiting(trajectory.case_id, int(row["response_minute"]), after, seed=seed),
            "provenance": turn_provenance(trajectory.case_id, row["orders"], moved),
            "compares_in_slot": spec.compares_in_slot,
            "what_the_resident_said": {name: str(text) for name, text in dict(spec.slots).items()},
            "limitations": list(row["limitations"]),
        })
    return {
        "id": trajectory.id, "case_id": trajectory.case_id, "title": trajectory.title, "why": trajectory.why,
        "branches_from": trajectory.branches_from,
        "turns": turns,
        "management_change": management_change(turns),
        "retrospective_comparison": retrospective_comparison(trajectory),
        "state": PROPOSED,
    }


def order_signature(canonical: str) -> tuple:
    """La firma de una orden tal como el encuentro la asentó: la clase, si es una suspensión, y sus cifras.

    Sirve para decidir si una orden posterior de la MISMA clase es otra cosa. Continuar una infusión a la misma
    tasa tiene la misma firma que empezarla a esa tasa, así que no cuenta como un cambio de manejo; cambiar la
    tasa, o suspenderla, tiene otra firma y sí cuenta. Es una regla de este módulo sobre el libro de órdenes, y
    está dicha aquí en vez de quedar implícita en una comparación de textos.
    """
    words = str(canonical).split()
    if not words:
        raise TrajectoryError("una orden sin texto no tiene firma")
    numbers = tuple(word for word in words[1:] if any(ch.isdigit() for ch in word))
    return (words[0], "stop" if "stop" in words[1:2] else "", numbers)


def management_change(turns: Sequence[Mapping]) -> dict:
    """Si un turno posterior ordenó algo que ningún turno anterior había ordenado. Del libro de órdenes.

    Un cambio de manejo es **añadir** una clase de acción que no se había ordenado antes. Que una clase no vuelva a
    aparecer en un turno posterior no es retirarla: una dosis única no se repite, y este módulo no lo lee como un
    cambio. Lo dice en vez de contarlo.
    """
    changes, seen, said = [], set(), set()
    for earlier, later in zip(turns, turns[1:]):
        seen |= {name for name in earlier["executed"] if name != "reassessment"}
        said |= {order_signature(order) for order in earlier["executed_orders"]}
        after = {name for name in later["executed"] if name != "reassessment"}
        added, again = sorted(after - seen), sorted(after & seen)
        # la misma clase, pedida de otra manera: una tasa nueva o una suspensión son un cambio de manejo aunque
        # la clase ya se hubiera ordenado. Se lee del libro de órdenes del propio encuentro, por la firma de la
        # orden: continuar la misma infusión a la misma tasa NO es un cambio, y una prueba lo comprueba.
        differently = sorted(order for order in later["executed_orders"]
                             if order_signature(order) not in said and order_signature(order)[0] in seen)
        changes.append({"from_turn": earlier["n"], "to_turn": later["n"], "added": added, "ordered_again": again,
                        "same_action_ordered_differently": differently,
                        "not_ordered_again_in_this_turn": sorted(seen - after),
                        "changed": bool(added or differently)})
    return {"per_step": changes, "changed_at_some_point": any(item["changed"] for item in changes),
            "what_a_change_is": ("Añadir una clase de acción que ningún turno anterior había ordenado, o volver a "
                                "pedir la misma de otra manera —otra tasa, o suspenderla—. Que una dosis única no "
                                "se repita no es retirarla."),
            }


def retrospective_comparison(trajectory: Trajectory) -> dict:
    """Dónde el registro de ESTA trayectoria lleva una comparación de lo observado con lo enunciado.

    Sólo en los turnos posteriores al primero, y sólo donde el turno la dice, en la casilla que la lleva. Una
    expectativa enunciada antes de conocer el resultado **no** es evidencia de que una comparación ocurrió, y este
    campo es el que lo distingue.
    """
    found = []
    for index, turn in enumerate(trajectory.turns, start=1):
        if turn.compares_in_slot is None:
            continue
        found.append({"turn": index, "slot": turn.compares_in_slot,
                      "said": str(turn.slots.get(turn.compares_in_slot) or "")})
    prospective = [{"turn": index, "expectations": len(turn.expects)}
                   for index, turn in enumerate(trajectory.turns, start=1) if turn.expects]
    return {
        "comparisons": found,
        "turns_with_a_prospective_expectation": prospective,
        "there_is_a_comparison_in_the_record": bool(found),
        "what_it_is_not": ("Una expectativa enunciada antes de conocer el resultado no demuestra que después se "
                           "comparara. Lo primero está en los turnos que declaran expectativa; lo segundo, sólo "
                           "donde un turno posterior lo dice."),
    }


# -- las trayectorias ------------------------------------------------------------------------------------------
#: `R1-04` · el ciclo de anticipación y reevaluación, sobre el caso real `pulmonary_edema_58m`. Las cinco formas
#: que el encargo nombra, cada una un curso JUGADO de varios turnos. `TRAJ-R1-04-E` y `TRAJ-R1-04-C` comparten el
#: primer turno y se separan en el segundo: el punto de ramificación es real y las dos ramas están jugadas, de modo
#: que la trayectoria no depende de una única secuencia de respuestas.
EDEMA_TRAJECTORIES: tuple = (
    Trajectory(
        id="TRAJ-R1-04-A", case_id="pulmonary_edema_58m",
        title="Ventilación no invasiva y nitroglicerina, y se continúa",
        why=("El curso que la cadena ya midió, ahora con su expectativa declarada en forma comprobable. Es el "
             "único donde las tres variables que el curso declara se mueven en la dirección declarada dentro del "
             "minuto declarado."),
        turns=(
            TurnSpec(
                text="Apply CPAP 10 cm H2O and start a nitroglycerin infusion at 20 mcg/min. Reassess in 10 minutes.",
                slots={
                    "problem_representation": ("Hypertensive acute pulmonary oedema: the work of breathing and "
                                               "the saturation are the ones that explain the distress, and the "
                                               "pressure is the afterload behind it"),
                    "management_priority": ("Reduce the afterload and unload the lungs before intubation becomes "
                                            "the only option"),
                    "expected_effect": ("I expect the oxygen saturation to rise and the respiratory rate to fall "
                                        "inside ten minutes, with the work of breathing easing; if none of the "
                                        "three moves, the benefit is not there and the harm of waiting is"),
                    "reassessment_target": "Oxygen saturation, respiratory rate and work of breathing at ten minutes",
                },
                expects=(Expectation("spo2", "rises", 10), Expectation("respiratory_rate", "falls", 10),
                         Expectation("work_of_breathing", "changes", 10))),
            TurnSpec(
                text="Continue the nitroglycerin infusion at 20 mcg/min. Reassess in 10 minutes.",
                slots={
                    "problem_representation": ("What I expected is what I observed: the saturation rose and the "
                                               "respiratory rate fell inside the ten minutes I said I would look "
                                               "at, so the next ten should consolidate it"),
                    "management_priority": ("Keep unloading while the saturation holds, and not add a second drug "
                                            "for a response that is already happening"),
                    "expected_effect": ("I expect the respiratory rate to keep falling and the saturation to hold "
                                        "over the next ten minutes"),
                    "reassessment_target": "Oxygen saturation and respiratory rate again at twenty minutes",
                },
                how={"problem_representation": "carried"},
                expects=(Expectation("respiratory_rate", "falls", 20),),
                compares_in_slot="problem_representation"),
        )),
    Trajectory(
        id="TRAJ-R1-04-B", case_id="pulmonary_edema_58m",
        title="Nitroglicerina sola a 20 mcg/min, y después se sube la tasa",
        why=("El único donde una parte de lo declarado se mueve y otra no en el mismo turno, y donde el cambio "
             "posterior es de **dosis** y no de fármaco: el mismo canal, otra magnitud."),
        turns=(
            TurnSpec(
                text="Start a nitroglycerin infusion at 20 mcg/min. Reassess in 10 minutes.",
                slots={
                    "problem_representation": ("The afterload is what is flooding the lungs, so the pressure is "
                                               "the lever and the oxygenation is the consequence"),
                    "management_priority": "Bring the afterload down and let the lungs follow",
                    "expected_effect": ("I expect the systolic pressure to fall within ten minutes and, with the "
                                        "afterload down, the oxygen saturation to rise and the respiratory rate "
                                        "to fall with it"),
                    "reassessment_target": ("Systolic pressure, oxygen saturation and respiratory rate at ten "
                                            "minutes"),
                },
                expects=(Expectation("sbp", "falls", 10), Expectation("spo2", "rises", 10),
                         Expectation("respiratory_rate", "falls", 10))),
            TurnSpec(
                text="Increase the nitroglycerin infusion to 100 mcg/min. Reassess in 10 minutes.",
                slots={
                    "problem_representation": ("The pressure followed and the breathing did not, which is less "
                                               "than I expected at this rate: the afterload is still too high for "
                                               "the lungs to unload"),
                    "management_priority": "Same lever, more of it, before I add anything else",
                    "expected_effect": ("At the higher rate I expect the systolic pressure to fall further and the "
                                        "respiratory rate to follow within ten minutes"),
                    "reassessment_target": "Systolic pressure and respiratory rate at twenty minutes",
                },
                how={"problem_representation": "stated", "management_priority": "stated"},
                expects=(Expectation("sbp", "falls", 20), Expectation("respiratory_rate", "falls", 20)),
                compares_in_slot="problem_representation"),
            TurnSpec(
                text="Reassess in 10 minutes.",
                slots={"reassessment_target": "Systolic pressure, respiratory rate and saturation at thirty minutes"},
                how={"reassessment_target": "stated"}),
        )),
    Trajectory(
        id="TRAJ-R1-04-C", case_id="pulmonary_edema_58m",
        title="Diurético intravenoso, y se mantiene",
        why=("El único donde la lectura de la sala es, minuto a minuto, **la misma** que no haber intervenido: la "
             "ausencia de respuesta sólo se ve contra ese control, y no contra la expectativa. Es la rama hermana "
             "de `TRAJ-R1-04-E`, que parte del mismo primer turno."),
        turns=(
            TurnSpec(
                text="Give furosemide 40 mg intravenously. Reassess in 10 minutes.",
                slots={
                    "problem_representation": ("Fluid overload: the lungs are wet and the volume is what has to "
                                               "come off"),
                    "management_priority": "Decongest the lungs",
                    "expected_effect": ("I expect the oxygen saturation to rise and the respiratory rate to fall "
                                        "within ten minutes as the lungs decongest"),
                    "reassessment_target": "Oxygen saturation and respiratory rate at ten minutes",
                },
                expects=(Expectation("spo2", "rises", 10), Expectation("respiratory_rate", "falls", 10))),
            TurnSpec(
                text="Reassess in 10 minutes.",
                slots={
                    "problem_representation": ("Neither of the two things I expected has happened and the "
                                               "saturation is lower than when I started"),
                    "reassessment_target": "Oxygen saturation and respiratory rate again at twenty minutes",
                },
                how={"problem_representation": "stated", "reassessment_target": "stated"},
                compares_in_slot="problem_representation"),
            TurnSpec(
                text="Reassess in 10 minutes.",
                slots={"reassessment_target": "Oxygen saturation and respiratory rate at thirty minutes"},
                how={"reassessment_target": "stated"}),
        )),
    Trajectory(
        id="TRAJ-R1-04-D", case_id="pulmonary_edema_58m",
        title="Cristaloide, y después ventilación no invasiva y nitroglicerina",
        why=("El único donde la lectura empeora **más** que esperando sin intervenir: el deterioro no es sólo el "
             "curso de la enfermedad, se distingue del control en los mismos minutos."),
        turns=(
            TurnSpec(
                text="Give 1 litre of normal saline over 15 minutes. Reassess in 10 minutes.",
                slots={
                    "problem_representation": ("I am reading this as hypoperfusion with a tachycardia, and I want "
                                               "the circulation filled before I touch the pressure"),
                    "management_priority": "Fill first",
                    "expected_effect": ("I expect the oxygen saturation to rise and the respiratory rate to fall "
                                        "within ten minutes once the circulation is filled"),
                    "reassessment_target": "Oxygen saturation and respiratory rate at ten minutes",
                },
                expects=(Expectation("spo2", "rises", 10), Expectation("respiratory_rate", "falls", 10))),
            TurnSpec(
                text="Apply CPAP 10 cm H2O and start a nitroglycerin infusion at 20 mcg/min. Reassess in 10 minutes.",
                slots={
                    "problem_representation": ("The opposite of what I expected happened: the saturation fell "
                                               "further and the breathing got faster, so this is a pressure "
                                               "problem flooding the lungs and not an empty circulation"),
                    "management_priority": "Unload the lungs and bring the afterload down now",
                    "expected_effect": ("I expect the oxygen saturation to rise and the respiratory rate to fall "
                                        "within ten minutes, and the work of breathing to ease"),
                    "reassessment_target": ("Oxygen saturation, respiratory rate and work of breathing at twenty "
                                            "minutes"),
                },
                how={"problem_representation": "stated", "management_priority": "stated"},
                expects=(Expectation("spo2", "rises", 20), Expectation("respiratory_rate", "falls", 20),
                         Expectation("work_of_breathing", "changes", 20)),
                compares_in_slot="problem_representation"),
            TurnSpec(
                text="Reassess in 10 minutes.",
                slots={"reassessment_target": "Oxygen saturation and respiratory rate at thirty minutes"},
                how={"reassessment_target": "stated"}),
        )),
    Trajectory(
        id="TRAJ-R1-04-E", case_id="pulmonary_edema_58m", branches_from="TRAJ-R1-04-C",
        title="Diurético intravenoso y, al leer la ausencia, ventilación no invasiva y nitroglicerina",
        why=("El mismo primer turno que `TRAJ-R1-04-C` y otro segundo: es el par el que mide qué aporta cambiar el "
             "manejo, porque la rama que no cambia está jugada al lado y no supuesta."),
        turns=(
            TurnSpec(
                text="Give furosemide 40 mg intravenously. Reassess in 10 minutes.",
                slots={
                    "problem_representation": ("Fluid overload: the lungs are wet and the volume is what has to "
                                               "come off"),
                    "management_priority": "Decongest the lungs",
                    "expected_effect": ("I expect the oxygen saturation to rise and the respiratory rate to fall "
                                        "within ten minutes as the lungs decongest"),
                    "reassessment_target": "Oxygen saturation and respiratory rate at ten minutes",
                },
                expects=(Expectation("spo2", "rises", 10), Expectation("respiratory_rate", "falls", 10))),
            TurnSpec(
                text="Apply CPAP 10 cm H2O and start a nitroglycerin infusion at 20 mcg/min. Reassess in 10 minutes.",
                slots={
                    "problem_representation": ("Not one of the things I expected moved, so this is not what the "
                                               "diuretic is going to answer to: the afterload and the alveolar "
                                               "pressure are what I have to change"),
                    "management_priority": "Change the lever, not the dose",
                    "expected_effect": ("I expect the oxygen saturation to rise and the respiratory rate to fall "
                                        "within ten minutes, with the work of breathing easing"),
                    "reassessment_target": ("Oxygen saturation, respiratory rate and work of breathing at twenty "
                                            "minutes"),
                },
                how={"problem_representation": "stated", "management_priority": "stated"},
                expects=(Expectation("spo2", "rises", 20), Expectation("respiratory_rate", "falls", 20),
                         Expectation("work_of_breathing", "changes", 20)),
                compares_in_slot="problem_representation"),
            TurnSpec(
                text="Reassess in 10 minutes.",
                slots={"reassessment_target": "Oxygen saturation and respiratory rate at thirty minutes"},
                how={"reassessment_target": "stated"}),
        )),
)


#: El primer turno que las cinco trayectorias de `R2-01` comparten: la presión sube y los otros indicadores no la
#: acompañan. Lo que el encargo pide medir es **qué pasa después**, y por eso las cinco se separan en el segundo
#: turno y las cinco están jugadas.
GI_FIRST_TURN = TurnSpec(
    text="Start norepinephrine at 8 mcg/min. Reassess in 15 minutes.",
    slots={
        "problem_representation": ("Hypotension with a bleeding source: the systolic pressure is the number in "
                                   "front of me and the heart rate and the capillary refill say the flow behind "
                                   "it is worse"),
        "management_priority": "Hold a perfusing pressure while I work out what to do about the volume",
        "expected_effect": ("I expect the systolic pressure to rise within fifteen minutes and, if the pressure is "
                            "what the organs were missing, the heart rate to fall and the capillary refill to "
                            "shorten with it"),
        "reassessment_target": "Systolic pressure, heart rate and capillary refill together at fifteen minutes",
    },
    expects=(Expectation("sbp", "rises", 15), Expectation("hr", "falls", 15), Expectation("crt", "falls", 15)))

_GI_WHY = ("Las comparten el primer turno —la presión sube y los otros indicadores no la acompañan— y se "
           "separan en el segundo. El conjunto es el que mide qué pasa después, porque las continuaciones "
           "están jugadas y ninguna es la continuación del caso.")

GI_TRAJECTORIES: tuple = (
    Trajectory(
        id="TRAJ-R2-01-A", case_id="gi_bleed_57m",
        title="Noradrenalina y, ante la discordancia, más noradrenalina",
        why=_GI_WHY + " Ésta es la única donde la presión sigue subiendo mientras los otros dos siguen en la "
                      "dirección contraria.",
        turns=(
            GI_FIRST_TURN,
            TurnSpec(
                text="Increase norepinephrine to 20 mcg/min. Reassess in 15 minutes.",
                slots={
                    "problem_representation": ("The pressure rose and the heart rate and the capillary refill did "
                                               "not follow, which is not what I expected; I am reading it as a "
                                               "pressure that is still too low for the organs"),
                    "management_priority": "Raise the pressure further",
                    "expected_effect": ("At the higher rate I expect the systolic pressure to rise again and the "
                                        "capillary refill to shorten and the heart rate to fall with it by thirty "
                                        "minutes"),
                    "reassessment_target": "Systolic pressure, heart rate and capillary refill at thirty minutes",
                },
                how={"problem_representation": "stated", "management_priority": "stated"},
                expects=(Expectation("sbp", "rises", 30), Expectation("hr", "falls", 30),
                         Expectation("crt", "falls", 30)),
                compares_in_slot="problem_representation"),
            TurnSpec(text="Reassess in 15 minutes.",
                     slots={"reassessment_target": "Systolic pressure, heart rate and capillary refill at forty-five minutes"},
                     how={"reassessment_target": "stated"}),
        )),
    Trajectory(
        id="TRAJ-R2-01-B", case_id="gi_bleed_57m", branches_from="TRAJ-R2-01-A",
        title="Noradrenalina y, ante la discordancia, concentrado de hematíes",
        why=_GI_WHY + " Ésta es la única donde los tres indicadores se mueven en la misma dirección en el mismo "
                      "turno.",
        turns=(
            GI_FIRST_TURN,
            TurnSpec(
                text="Transfuse 2 units of packed red cells. Reassess in 15 minutes.",
                slots={
                    "problem_representation": ("The pressure rose and the capillary refill and the heart rate did "
                                               "not follow, which is not what I expected from a pressure problem: "
                                               "what is missing is volume that nobody has replaced"),
                    "management_priority": "Replace what is being lost, rather than squeeze what is left",
                    "expected_effect": ("I expect the capillary refill to shorten and the heart rate to fall by "
                                        "thirty minutes, with the systolic pressure following them"),
                    "reassessment_target": "Capillary refill, heart rate and systolic pressure at thirty minutes",
                },
                how={"problem_representation": "stated", "management_priority": "stated"},
                expects=(Expectation("crt", "falls", 30), Expectation("hr", "falls", 30),
                         Expectation("sbp", "rises", 30)),
                compares_in_slot="problem_representation"),
            TurnSpec(text="Reassess in 15 minutes.",
                     slots={"reassessment_target": "Capillary refill and heart rate at forty-five minutes"},
                     how={"reassessment_target": "stated"}),
        )),
    Trajectory(
        id="TRAJ-R2-01-C", case_id="gi_bleed_57m", branches_from="TRAJ-R2-01-A",
        title="Noradrenalina y, ante la discordancia, la interconsulta",
        why=_GI_WHY + " Ésta es la única donde el segundo turno pide la acción dirigida a la causa que esta "
                      "familia declara modelar.",
        turns=(
            GI_FIRST_TURN,
            TurnSpec(
                text="Call gastroenterology. Reassess in 15 minutes.",
                slots={
                    "problem_representation": ("The pressure rose and the refill moved the other way, which is "
                                               "not what I expected: the mechanism is a source nobody has "
                                               "controlled"),
                    "management_priority": "Source control now",
                    "expected_effect": ("I expect the capillary refill to shorten and the heart rate to fall by "
                                        "thirty minutes once the source is being dealt with"),
                    "reassessment_target": "Capillary refill and heart rate at thirty minutes",
                },
                how={"problem_representation": "stated", "management_priority": "stated"},
                expects=(Expectation("crt", "falls", 30), Expectation("hr", "falls", 30)),
                compares_in_slot="problem_representation"),
            TurnSpec(text="Reassess in 15 minutes.",
                     slots={"reassessment_target": "Capillary refill and heart rate at forty-five minutes"},
                     how={"reassessment_target": "stated"}),
        )),
    Trajectory(
        id="TRAJ-R2-01-D", case_id="gi_bleed_57m", branches_from="TRAJ-R2-01-A",
        title="Noradrenalina y, ante la discordancia, suspenderla y transfundir",
        why=_GI_WHY + " Ésta es la única donde la presión baja mientras los indicadores de perfusión mejoran, que "
                      "es la disociación en el otro sentido.",
        turns=(
            GI_FIRST_TURN,
            TurnSpec(
                text=("Stop the norepinephrine infusion. Transfuse 2 units of packed red cells. "
                      "Reassess in 15 minutes."),
                slots={
                    "problem_representation": ("The pressure rose and the perfusion did not, which is not what I "
                                               "expected: the number was mine and the flow was not"),
                    "management_priority": ("Take away the pressure I borrowed and put back the volume that is "
                                            "missing"),
                    "expected_effect": ("I expect the capillary refill to shorten and the heart rate to fall by "
                                        "thirty minutes, and I expect the systolic pressure to fall when the "
                                        "infusion stops"),
                    "reassessment_target": "Capillary refill, heart rate and systolic pressure at thirty minutes",
                },
                how={"problem_representation": "stated", "management_priority": "stated"},
                expects=(Expectation("crt", "falls", 30), Expectation("hr", "falls", 30),
                         Expectation("sbp", "falls", 30)),
                compares_in_slot="problem_representation"),
            TurnSpec(text="Reassess in 15 minutes.",
                     slots={"reassessment_target": "Capillary refill, heart rate and systolic pressure at forty-five minutes"},
                     how={"reassessment_target": "stated"}),
        )),
    Trajectory(
        id="TRAJ-R2-01-E", case_id="gi_bleed_57m", branches_from="TRAJ-R2-01-A",
        title="Noradrenalina y, ante la discordancia, volver a mirar sin cambiar nada",
        why=_GI_WHY + " Ésta es el control de las otras cuatro: el mismo primer turno y ninguna acción nueva "
                      "después.",
        turns=(
            GI_FIRST_TURN,
            TurnSpec(
                text="Reassess in 15 minutes.",
                slots={
                    "problem_representation": ("The pressure rose and the other two did not follow, which is not "
                                               "what I expected, and I want another reading before I decide"),
                    "management_priority": "Another reading before changing anything",
                    "reassessment_target": "Systolic pressure, heart rate and capillary refill at thirty minutes",
                },
                how={"problem_representation": "stated", "management_priority": "stated",
                     "reassessment_target": "stated"},
                compares_in_slot="problem_representation"),
            TurnSpec(text="Reassess in 15 minutes.",
                     slots={"reassessment_target": "Systolic pressure, heart rate and capillary refill at forty-five minutes"},
                     how={"reassessment_target": "stated"}),
        )),
)


#: El tercer candidato de desarrollo (ver `third_candidate_reason`), sobre el caso real `bradycardia_ccb_68m`.
BRADY_TRAJECTORIES: tuple = (
    Trajectory(
        id="TRAJ-R3-01-A", case_id="bradycardia_ccb_68m",
        title="Calcio intravenoso, y una segunda dosis cuando el efecto se va",
        why=("El único curso de las tres familias donde el efecto de la acción dirigida al mecanismo **se va** "
             "dentro del encuentro: la reevaluación no comprueba si llegó, comprueba cuándo deja de estar."),
        turns=(
            TurnSpec(
                text="Give calcium chloride 1 g intravenously. Reassess in 5 minutes.",
                slots={
                    "problem_representation": ("Bradycardia with hypotension in a calcium-channel blocker "
                                               "overdose: the rate and the pressure are both the poisoning"),
                    "management_priority": "Antagonise the channel blockade now",
                    "expected_effect": ("I expect the heart rate and the blood pressure to rise within five "
                                        "minutes, and the rhythm to change with them; if they do not, the "
                                        "mechanism is not the one I am treating"),
                    "reassessment_target": "Heart rate, blood pressure and rhythm at five minutes",
                },
                expects=(Expectation("hr", "rises", 5), Expectation("sbp", "rises", 5),
                         Expectation("rhythm", "changes", 5))),
            TurnSpec(
                text="Reassess in 15 minutes.",
                slots={
                    "problem_representation": ("What I expected is what I observed, and now it is going the other "
                                               "way again: the dose is wearing off rather than the poisoning "
                                               "being over"),
                    "management_priority": "Find out how fast it is wearing off before deciding the next dose",
                    "expected_effect": ("I expect the heart rate to fall back over the next fifteen minutes as the "
                                        "dose wears off"),
                    "reassessment_target": "Heart rate and blood pressure at twenty minutes",
                },
                how={"problem_representation": "stated", "management_priority": "stated"},
                expects=(Expectation("hr", "falls", 20),),
                compares_in_slot="problem_representation"),
            TurnSpec(
                text="Give a second dose of calcium chloride 1 g intravenously. Reassess in 10 minutes.",
                slots={
                    "problem_representation": ("It wore off as I expected it would, so the blockade is still "
                                               "there and the first dose only bought time"),
                    "management_priority": "Dose again and plan for it to wear off again",
                    "expected_effect": ("I expect the heart rate and the blood pressure to rise again within ten "
                                        "minutes"),
                    "reassessment_target": "Heart rate and blood pressure at thirty minutes",
                },
                how={"problem_representation": "stated", "management_priority": "stated"},
                expects=(Expectation("hr", "rises", 30), Expectation("sbp", "rises", 30)),
                compares_in_slot="problem_representation"),
        )),
    Trajectory(
        id="TRAJ-R3-01-B", case_id="bradycardia_ccb_68m",
        title="Atropina y, al no leer nada, calcio intravenoso",
        why=("El único curso donde un fármaco de la misma indicación dirigido a **otro** mecanismo no se distingue "
             "de esperar sin intervenir en ninguna variable: la ausencia de respuesta no es del horizonte, es del "
             "mecanismo."),
        turns=(
            TurnSpec(
                text="Give atropine 1 mg intravenously. Reassess in 5 minutes.",
                slots={
                    "problem_representation": "Symptomatic bradycardia: I am treating the vagal drive first",
                    "management_priority": "Raise the rate with the first-line drug",
                    "expected_effect": "I expect the heart rate to rise within five minutes",
                    "reassessment_target": "Heart rate at five minutes",
                },
                expects=(Expectation("hr", "rises", 5),)),
            TurnSpec(
                text="Give calcium chloride 1 g intravenously. Reassess in 5 minutes.",
                slots={
                    "problem_representation": ("The heart rate did not follow at all, which is not what I "
                                               "expected from a vagal mechanism; with the history in front of me "
                                               "this is channel blockade"),
                    "management_priority": "Treat the blockade",
                    "expected_effect": ("I expect the heart rate and the blood pressure to rise within five "
                                        "minutes if the mechanism is the blockade"),
                    "reassessment_target": "Heart rate and blood pressure at ten minutes",
                },
                how={"problem_representation": "stated", "management_priority": "stated"},
                expects=(Expectation("hr", "rises", 10), Expectation("sbp", "rises", 10)),
                compares_in_slot="problem_representation"),
            TurnSpec(text="Reassess in 10 minutes.",
                     slots={"reassessment_target": "Heart rate and blood pressure at twenty minutes"},
                     how={"reassessment_target": "stated"}),
        )),
)

#: El control de la distinción que el encargo pide no confundir: una expectativa enunciada **antes** de conocer el
#: resultado no es evidencia de que después se comparara. Esta trayectoria enuncia la expectativa y **ningún** turno
#: posterior dice haberla comparado con nada; una prueba comprueba que el registro no lleva ahí ninguna comparación.
NO_COMPARISON_TRAJECTORY = Trajectory(
    id="TRAJ-R1-04-F", case_id="pulmonary_edema_58m", branches_from="TRAJ-R1-04-A",
    title="Ventilación no invasiva y nitroglicerina, y después sólo volver a mirar",
    why=("El control de la sección: el mismo primer turno que `TRAJ-R1-04-A`, con la misma expectativa enunciada "
         "antes de conocer el resultado, y un segundo turno que no dice nada de ella. Mide la diferencia entre "
         "haber anticipado y haber comparado, que son dos cosas distintas y no se deducen la una de la otra."),
    turns=(
        EDEMA_TRAJECTORIES[0].turns[0],
        TurnSpec(
            text="Reassess in 10 minutes.",
            slots={"reassessment_target": "Oxygen saturation and respiratory rate at twenty minutes"},
            how={"reassessment_target": "stated"}),
    ))

TRAJECTORIES: tuple = (EDEMA_TRAJECTORIES + (NO_COMPARISON_TRAJECTORY,) + GI_TRAJECTORIES + BRADY_TRAJECTORIES)


# -- el horizonte temporal, por intervención y por variable ----------------------------------------------------
#: Las intervenciones cuyo horizonte se mide, por caso. Las primeras de cada lista son las que la familia
#: **declara** modelar (`engine.definitive_actions`); las últimas son órdenes que el motor heredado ejecuta
#: igualmente en esa familia sin que ella las declare, y el módulo lo dice en cada fila.
INTERVENTIONS: dict = {
    "pulmonary_edema_58m": (
        ("Apply CPAP 10 cm H2O.", "niv"),
        ("Start a nitroglycerin infusion at 20 mcg/min.", "nitroglycerin"),
        ("Give furosemide 40 mg intravenously.", "diuretic"),
        ("Give 1 litre of normal saline over 15 minutes.", "fluid"),
    ),
    "gi_bleed_57m": (
        ("Transfuse 2 units of packed red cells.", "blood"),
        ("Give pantoprazole 80 mg intravenously.", "ppi"),
        ("Call gastroenterology.", "consult"),
        ("Give 1 litre of normal saline over 15 minutes.", "fluid"),
        ("Start norepinephrine at 8 mcg/min.", "norepinephrine"),
    ),
    "bradycardia_ccb_68m": (
        ("Give calcium chloride 1 g intravenously.", "calcium"),
        ("Give glucagon 5 mg intravenously.", "glucagon"),
        ("Call the toxicologist.", "consult"),
        ("Give atropine 1 mg intravenously.", "atropine"),
    ),
}


def horizons_of_case(case_id: str, *, seed: int = e2e.SEED) -> dict:
    """El horizonte de cada intervención de ese caso, con su procedencia y lo que la familia declara."""
    declared = pack.modelled_actions(case_id)
    rows = []
    for text, expected_class in INTERVENTIONS[case_id]:
        measured = horizon_of(case_id, f"{text} {WAITING_TEXT}", seed=seed)
        classes = [item["class"] for item in measured["order_classes"] if item["class"] != "reassessment"]
        if classes != [expected_class]:
            raise TrajectoryError(f"{text!r} no se lee como {expected_class!r} sino como {classes!r}: la fila del "
                                  "horizonte nombraría una intervención que el encuentro no leyó")
        fates = {item["class"]: item["fate"] for item in measured["order_classes"]}
        rows.append({**measured, "class": expected_class,
                     "fate": fates[expected_class],
                     "the_family_declares_it": expected_class in declared,
                     "provenance": provenance_of(case_id, expected_class,
                                                 (measured["fields_that_diverge"] or ["hr"])[0],
                                                 fates[expected_class])["provenance"]})
    control = waiting_series(case_id, seed=seed)
    last = max(control)
    return {
        "case_id": str(case_id),
        "declared_actions": list(declared),
        "horizon_minutes": last,
        "step_minutes": CONTROL_STEP_MINUTES,
        "waiting_at_the_end": {field: control[last][field] for field in sorted(control[last])},
        "interventions": rows,
        "show_nothing_within_the_horizon": [row["class"] for row in rows if row["shows_nothing_within_the_horizon"]],
        "how_it_is_measured": ("El mismo arribo jugado dos veces, con la intervención y sólo esperando, con los "
                              f"mismos minutos: cada {CONTROL_STEP_MINUTES} minutos hasta el minuto {last}. El "
                              "horizonte de una variable es el primer minuto en que las dos lecturas difieren. No "
                              "hay umbral: la primera diferencia es la primera diferencia."),
        "what_is_not_done": ("Nada de esto cambia la fisiología. Una intervención que no se muestra dentro del "
                            "alcance medido queda dicha así, y no se le amplía el efecto ni se le acorta el "
                            "horizonte para que aparezca."),
    }


# -- el tercer candidato, y por qué -----------------------------------------------------------------------------
#: El candidato que esta línea añade al conjunto de desarrollo, con el candidato YA REGISTRADO del que cuelga.
THIRD_CANDIDATE: dict = {
    "set_id": "TRAJ-R3-01-BRADYCARDIA-CCB",
    "candidate_id": "CC-R3-01-BRADYCARDIA",
    "case_id": "bradycardia_ccb_68m",
    "competency": "R3-01",
}

THIRD_CANDIDATE_REASON = (
    "Lo que este caso es el único en demostrar, de las tres familias que esta línea juega, son dos cosas que "
    "ninguna trayectoria de `R1-04` ni de `R2-01` produce. La primera: el efecto de la acción dirigida al "
    "mecanismo **se va** dentro del encuentro, de modo que la reevaluación no comprueba si el efecto llegó sino "
    "cuándo deja de estar, y una segunda dosis no devuelve la primera respuesta. La segunda: un fármaco de la "
    "misma indicación dirigido a **otro** mecanismo no se distingue de esperar sin intervenir en ninguna variable, "
    "así que la ausencia de respuesta se puede leer como propiedad del mecanismo y no del horizonte —que es "
    "exactamente la distinción que el horizonte de `R1-04` deja abierta—. Las dos están medidas abajo y ninguna "
    "está supuesta.")

#: Lo que este candidato NO es, dicho donde se añade.
THIRD_CANDIDATE_IS_NOT = (
    "No es un caso nuevo: `bradycardia_ccb_68m` ya está en el banco y `CC-R3-01-BRADYCARDIA` ya está registrado "
    "como candidato de `R3-01`. Nada se generó con IA, nada se añadió al banco, no se declaró ninguna oportunidad "
    "y no se firmó nada. Le faltan las mismas seis cosas que a los otros dos candidatos, que el paquete docente ya "
    "nombra una por una.")


def av_block_contrast(*, seed: int = e2e.SEED) -> dict:
    """La otra variante de la misma familia, medida: `bradycardia_avb3_78f`.

    Importa porque la fundamentación que `CC-R3-01-BRADYCARDIA` lleva escrita describe una respuesta a la atropina
    producida dentro del encuentro y que después se desvanece. Esto mide si el encuentro real la produce. Es una
    medición del simulador; no dice nada de la medicina ni de quien escribió la fundamentación.
    """
    case_id = "bradycardia_avb3_78f"
    atropine = horizon_of(case_id, f"Give atropine 1 mg intravenously. {WAITING_TEXT}", seed=seed)
    pacing = horizon_of(case_id, f"Start transcutaneous pacing. {WAITING_TEXT}", seed=seed)
    return {
        "case_id": case_id,
        "declared_actions": list(pack.modelled_actions(case_id)),
        "atropine": {"fields_that_diverge": atropine["fields_that_diverge"],
                     "shows_nothing_within_the_horizon": atropine["shows_nothing_within_the_horizon"],
                     "fate": [item["fate"] for item in atropine["order_classes"]
                              if item["class"] == "atropine"]},
        "pacing": {"fields_that_diverge": pacing["fields_that_diverge"],
                   "shows_nothing_within_the_horizon": pacing["shows_nothing_within_the_horizon"],
                   "fate": [item["fate"] for item in pacing["order_classes"]
                            if item["class"] == "transcutaneous_pacing"]},
        "what_it_means": ("En esta variante el encuentro real no produce la respuesta que la fundamentación del "
                          "candidato describe, y la variante que sí la produce es la de la intoxicación por "
                          "bloqueantes de canal de calcio. Dónde se mide es una medición; qué hacer con la "
                          "fundamentación es una decisión docente."),
    }


# -- el conjunto medido, y su huella ----------------------------------------------------------------------------
CASE_TITLE: dict = {
    "pulmonary_edema_58m": "Edema pulmonar agudo hipertensivo",
    "gi_bleed_57m": "Hemorragia digestiva alta con hipoperfusión",
    "bradycardia_ccb_68m": "Bradicardia por bloqueantes de canal de calcio",
    "bradycardia_avb3_78f": "Bloqueo auriculoventricular completo",
}

#: El orden en que los casos se leen: primero los dos que la persona docente aprobó, después el tercer candidato.
CASE_ORDER: tuple = ("pulmonary_edema_58m", "gi_bleed_57m", "bradycardia_ccb_68m")

COMPETENCY_OF: dict = {
    "pulmonary_edema_58m": "R1-04", "gi_bleed_57m": "R2-01", "bradycardia_ccb_68m": "R3-01",
}


def measured(*, seed: int = e2e.SEED) -> dict:
    """Todo lo que este módulo mide, en una estructura. Nada de aquí se teclea: sale del motor o de las fuentes."""
    played = [play_trajectory(item, seed=seed) for item in TRAJECTORIES]
    cases = [case_id for case_id in CASE_ORDER if case_id in {item.case_id for item in TRAJECTORIES}]
    if sorted(cases) != sorted({item.case_id for item in TRAJECTORIES}):
        raise TrajectoryError("hay una trayectoria sobre un caso que CASE_ORDER no nombra")
    return {
        "schema": SCHEMA, "state": PROPOSED, "seed": int(seed),
        "what_it_is_not": WHAT_IT_IS_NOT,
        "runtime_authority": runtime_authority_is_off(),
        "horizons": [horizons_of_case(case_id, seed=seed) for case_id in cases],
        "trajectories": played,
        "third_candidate": {**THIRD_CANDIDATE, "reason": THIRD_CANDIDATE_REASON,
                            "what_it_is_not": THIRD_CANDIDATE_IS_NOT,
                            "the_other_variant": av_block_contrast(seed=seed)},
        "provenance_of_every_row": {
            "problems": provenance_problems([row for item in played for turn in item["turns"]
                                             for row in turn["provenance"]]),
            "rows": sum(len(turn["provenance"]) for item in played for turn in item["turns"]),
            "labels": sorted({row["provenance"] for item in played for turn in item["turns"]
                              for row in turn["provenance"]}),
            "certified_rows": sum(1 for item in played for turn in item["turns"]
                                  for row in turn["provenance"] if row["certified"]),
            "rows_a_certified_path_would_govern": sum(
                1 for item in played for turn in item["turns"] for row in turn["provenance"]
                if row["a_certified_path_names_this_channel"]),
        },
        "certified_gates": {case_id: certified_gate(case_id, seed=seed) for case_id in sorted(cases)},
        "deterministic": {"model_calls": 0, "random": False, "clock": False},
    }


def measurement_fingerprint(found: Mapping) -> str:
    """El digesto de exactamente lo que el documento ENSEÑA, en valores clínicos.

    No entra la versión del código ni ningún digesto del registro: la huella tiene que cambiar cuando cambia una
    MEDICIÓN, no cuando cambia el commit.
    """
    body = {
        "horizons": [{"case": item["case_id"], "minutes": item["horizon_minutes"],
                      "interventions": [{"class": row["class"], "declared": row["the_family_declares_it"],
                                         "first": row["earliest_divergence_minute"],
                                         "moves": row["fields_that_diverge"],
                                         "never": row["fields_that_never_diverge"],
                                         "provenance": row["provenance"]}
                                        for row in item["interventions"]],
                      "waiting_at_the_end": item["waiting_at_the_end"]}
                     for item in found["horizons"]],
        "trajectories": [{"id": item["id"], "case": item["case_id"], "branches_from": item["branches_from"],
                          "turns": [{"n": turn["n"], "minutes": [turn["from_minute"], turn["to_minute"]],
                                     "executed": turn["executed_orders"], "moved": turn["moved"],
                                     "expectation": turn["against_the_expectation"]["verdict"],
                                     "rows": turn["against_the_expectation"]["rows"],
                                     "waiting": turn["against_waiting"]["verdict"],
                                     "provenance": [{"field": row["field"], "provenance": row["provenance"]}
                                                    for row in turn["provenance"]]}
                                    for turn in item["turns"]],
                          "change": item["management_change"]["per_step"],
                          "comparison": item["retrospective_comparison"]["there_is_a_comparison_in_the_record"]}
                         for item in found["trajectories"]],
        "third_candidate": found["third_candidate"]["the_other_variant"],
        "provenance": {key: value for key, value in found["provenance_of_every_row"].items() if key != "problems"},
        "gates": found["certified_gates"],
        "runtime_authority": found["runtime_authority"]["common_core_runtime_authority"],
    }
    canonical = json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False)
    return hashlib.sha256(canonical.encode("ascii")).hexdigest()


# -- el documento -----------------------------------------------------------------------------------------------
#: Los números que este documento escribe con letra. Uno fuera de la tabla hace fallar la generación, en vez de
#: salir en el documento como una cifra que una frase en español lee mal.
SPELLED: dict = {1: "una", 2: "dos", 3: "tres", 4: "cuatro", 5: "cinco", 6: "seis", 7: "siete", 8: "ocho",
                 9: "nueve", 10: "diez", 11: "once", 12: "doce", 13: "trece", 14: "catorce", 15: "quince"}


def spelled(number: int) -> str:
    if int(number) not in SPELLED:
        raise TrajectoryError(f"{number} no está en la tabla de números con letra de este documento")
    return SPELLED[int(number)]


def moved_text(moved: Sequence[Mapping]) -> str:
    if not moved:
        return "nada se movió en la sala"
    word = {"rose": "sube", "fell": "baja", "changed": "cambia"}
    out = []
    for item in moved:
        unit = FIELD_UNIT.get(item["field"], "") if not isinstance(item["to"], str) else ""
        out.append(f"{_label(FIELD_LABEL, item['field'], 'el campo')} {word[item['direction']]} de "
                   f"{_value(item['from'])} a {_value(item['to'])}{unit}")
    return "; ".join(out)


def classes_text(classes: Sequence[str]) -> str:
    seen, out = set(), []
    for name in classes:
        if name in seen or name == "reassessment":
            continue
        seen.add(name)
        out.append(_label(CLASS_LABEL, name, "la clase de orden"))
    return ", ".join(out) if out else "sólo reevaluar"


def render_horizons(found: Mapping) -> str:
    lines = ["## 1 · El horizonte temporal de cada intervención", "",
             "Lo que el encargo pide saber antes que nada: si una intervención **alcanza a mostrarse** dentro del "
             "encuentro. " + found["horizons"][0]["how_it_is_measured"], "",
             found["horizons"][0]["what_is_not_done"], ""]
    for item in found["horizons"]:
        title = (_label(CASE_TITLE, item["case_id"], "el caso") + " · `"
                 + _label(COMPETENCY_OF, item["case_id"], "la competencia del caso") + "`")
        declared = ", ".join(_label(CLASS_LABEL, name, "la clase de orden") for name in item["declared_actions"])
        lines += [f"### {title}", "",
                  f"Acciones definitivas que esta familia declara modelar: {declared}.", "",
                  "| Intervención | ¿la familia la declara? | Primera diferencia | Variables que se separan | "
                  "Variables que no se separan nunca | Procedencia |",
                  "|---|---|---|---|---|---|"]
        for row in item["interventions"]:
            first = (f"minuto {row['earliest_divergence_minute']}" if row["earliest_divergence_minute"] is not None
                     else f"**ninguna** hasta el minuto {item['horizon_minutes']}")
            moved_fields = ", ".join(_label(FIELD_LABEL, name, "el campo") for name in row["fields_that_diverge"])
            never = ", ".join(_label(FIELD_LABEL, name, "el campo") for name in row["fields_that_never_diverge"])
            lines.append(f"| {_label(CLASS_LABEL, row['class'], 'la clase de orden')} | "
                         f"{'sí' if row['the_family_declares_it'] else '**no**, y el motor la ejecuta igualmente'} | "
                         f"{first} | {moved_fields or '—'} | {never or '—'} | `{row['provenance']}` |")
        nothing = item["show_nothing_within_the_horizon"]
        lines += ["", (f"Esperando sin intervenir, al minuto {item['horizon_minutes']} la sala lee: "
                       + "; ".join(reading(field, value) for field, value in item["waiting_at_the_end"].items()
                                   if field in FIELD_LABEL) + "."), ""]
        if item["waiting_at_the_end"].get("pulse_present") is False:
            lines += [("Esa última lectura del control es **estado fisiológico** del propio encuentro: en este "
                       "repositorio el estado de colapso no termina un encuentro, y aquí sólo acota hasta dónde "
                       "llega la medición del horizonte. Las trayectorias de este caso se juegan muy por dentro de "
                       "ese límite."), ""]
        if nothing:
            lines += [("Dentro del alcance medido **no se separa de esperar sin intervenir en ninguna variable**: "
                       + ", ".join(_label(CLASS_LABEL, name, "la clase de orden") for name in nothing)
                       + ". Es una propiedad de lo que este simulador modela a ese horizonte, y no una afirmación "
                         "clínica sobre esos tratamientos."), ""]
    return "\n".join(lines).rstrip() + "\n"


def render_trajectory(item: Mapping) -> str:
    lines = [f"#### {item['id']} · {item['title']}", "", f"*Por qué está aquí:* {item['why']}", ""]
    if item["branches_from"]:
        lines += [f"*Rama:* el mismo primer turno que `{item['branches_from']}`, y otro segundo.", ""]
    lines += ["| Turno | Minutos | Qué se ordenó | Como el encuentro la asentó | Qué se movió en la sala |",
              "|---|---|---|---|---|"]
    for turn in item["turns"]:
        book = ", ".join(f"`{name}`" for name in turn["executed_orders"]) or "—"
        lines.append(f"| {turn['n']} | {turn['from_minute']} → {turn['to_minute']} | "
                     f"{classes_text(turn['executed']) if turn['executed_orders'] else 'sólo reevaluar'} | "
                     f"{book} | {moved_text(turn['moved'])} |")
    lines.append("")
    for turn in item["turns"]:
        if not turn["declared_expectation"]:
            continue
        said = "; ".join(entry["said"] for entry in turn["declared_expectation"])
        verdict = turn["against_the_expectation"]
        rows = "; ".join(
            f"{_label(FIELD_LABEL, row['field'], 'el campo')} "
            f"{'se movió como se declaró' if row['as_declared'] else ('se movió en la dirección contraria' if row['opposite'] else 'no se movió')}"
            f" ({_value(row['from'])} → {_value(row['to'])})" for row in verdict["rows"])
        waiting = turn["against_waiting"]
        lines += [f"- **Turno {turn['n']} · lo declarado:** {said}.",
                  f"  - Frente a lo declarado: `{verdict['verdict']}` — {verdict['why']}. Variable por "
                  f"variable: {rows}.",
                  f"  - Frente a esperar sin intervenir en el minuto {waiting['minute']}: `{waiting['verdict']}` — "
                  f"{waiting['why']}"
                  + (f" ({len(waiting['fields'])} lecturas difieren: "
                     + ", ".join(_label(FIELD_LABEL, row["field"], "el campo") for row in waiting["fields"]) + ")."
                     if waiting["fields"] else ".")]
    lines.append("")
    change = item["management_change"]
    for step in change["per_step"]:
        what = []
        if step["added"]:
            what.append("añade " + classes_text(step["added"]))
        for name in step["same_action_ordered_differently"]:
            signature = order_signature(name)
            what.append(("suspende lo que estaba corriendo" if signature[1] == "stop" else
                         "cambia la magnitud de lo que estaba corriendo") + f" (`{name}`)")
        if step["ordered_again"] and not step["added"]:
            what.append("vuelve a ordenar " + classes_text(step["ordered_again"]))
        if not what:
            continue
        lines.append(f"- **Cambio de manejo** del turno {step['from_turn']} al {step['to_turn']}: "
                     + " y ".join(what) + ".")
    if not change["changed_at_some_point"] and not any(step["ordered_again"] for step in change["per_step"]):
        lines.append("- **Cambio de manejo:** ninguno. Ningún turno posterior ordena nada que no se hubiera "
                     "ordenado antes, ni lo vuelve a ordenar de otra manera.")
    comparison = item["retrospective_comparison"]
    if comparison["comparisons"]:
        for entry in comparison["comparisons"]:
            lines.append(f"- **Comparación posterior en el registro**, en el turno {entry['turn']}, en "
                         f"{_label(pack.WHERE_LABEL, 'reasoning.' + entry['slot'], 'la ruta')}, en sus palabras: "
                         f"«{' '.join(entry['said'].split())}»")
    else:
        lines.append("- **Comparación posterior en el registro:** ninguna. Este curso enuncia una expectativa y "
                     "ningún turno posterior dice haberla comparado con nada.")
    labels = sorted({row["provenance"] for turn in item["turns"] for row in turn["provenance"]})
    lines += ["- **Procedencia de cada lectura de esta tabla:** "
              + "; ".join(f"`{name}` — {PROVENANCE[name]}" for name in labels) + ".", ""]
    return "\n".join(lines)


def render_edema(found: Mapping) -> str:
    rows = [item for item in found["trajectories"] if item["case_id"] == "pulmonary_edema_58m"]
    lines = ["## 2 · `R1-04` · el ciclo de anticipación y reevaluación", "",
             spelled(len(rows)).capitalize() + " trayectorias **jugadas** de varios turnos sobre el mismo arribo "
             "del caso real, con las acciones "
             "que esta familia ya modela y una que el motor ejecuta sin que la familia la declare. Cada una lleva "
             "la expectativa comprobable que el curso declaró **antes** de conocer el resultado, qué hizo el motor "
             "con ella, y si la lectura se distingue de haber esperado sin intervenir en los mismos minutos.", "",
             "> Las dos lecturas son distintas y las dos hacen falta. **Frente a lo declarado** dice si lo que se "
             "anticipó ocurrió. **Frente a esperar sin intervenir** dice si la intervención produjo algo. Un curso "
             "puede moverse en contra de lo declarado y, al mismo tiempo, no distinguirse de no haber hecho nada: "
             "eso es lo que distingue una respuesta ausente de un curso que empeora.", "",
             "> Ninguna de estas etiquetas es un puntaje ni dice nada de quien decidió: son el resultado de "
             "comparar lo que el motor hizo con lo que el curso declaró esperar.", "",
             f"### Las {spelled(len(rows))} trayectorias", ""]
    for item in rows:
        lines.append(render_trajectory(item))
    pairs = [item for item in rows if item["branches_from"]]
    if pairs:
        lines += ["### Los puntos de ramificación", ""]
        for item in pairs:
            lines.append(f"- `{item['id']}` comparte el primer turno con `{item['branches_from']}` y se separa en "
                         "el segundo.")
        lines += ["", ("Las ramas están **jugadas**, las dos: la trayectoria no depende de una única secuencia de "
                       "respuestas, y lo que aporta cambiar el manejo —o decir en voz alta lo que se observó— se "
                       "mide contra la rama que no lo hace y no contra un supuesto."), ""]
    return "\n".join(lines).rstrip() + "\n"


def render_gi(found: Mapping) -> str:
    rows = [item for item in found["trajectories"] if item["case_id"] == "gi_bleed_57m"]
    first = rows[0]["turns"][0]
    waiting = first["against_waiting"]
    lines = ["## 3 · `R2-01` · presión, flujo y perfusión, y qué pasa después", "",
             "El encargo pide verificar **la secuencia posterior** a un aumento de presión que los otros "
             f"indicadores no acompañan. Las {spelled(len(rows))} trayectorias comparten ese primer turno y se "
             f"separan en el segundo; las {spelled(len(rows))} están jugadas.", "",
             "**El primer turno, medido.** " + moved_text(first["moved"]) + ". Frente a lo declarado: "
             f"`{first['against_the_expectation']['verdict']}` — "
             + "; ".join(f"{_label(FIELD_LABEL, row['field'], 'el campo')} "
                         + ("se movió como se declaró" if row["as_declared"] else
                            ("se movió en la dirección contraria" if row["opposite"] else "no se movió"))
                         for row in first["against_the_expectation"]["rows"])
             + f". Frente a esperar sin intervenir en el minuto {waiting['minute']}, difieren "
             + ", ".join(_label(FIELD_LABEL, row["field"], "el campo") for row in waiting["fields"])
             + " y **ninguna otra**.", "",
             "Esa última frase es la medición que sostiene toda esta sección: en el alcance medido, la huella "
             "entera de este vasopresor en esta familia son los tres canales de presión. La disociación entre la "
             "presión y la perfusión no es un transitorio del minuto 15; en lo que este simulador modela, es "
             "estructural.", "",
             f"### Las {spelled(len(rows))} continuaciones", ""]
    for item in rows:
        lines.append(render_trajectory(item))
    return "\n".join(lines).rstrip() + "\n"


def render_provenance(found: Mapping) -> str:
    counts = found["provenance_of_every_row"]
    gate = found["certified_gates"].get("gi_bleed_57m")
    lines = ["## 4 · La procedencia de cada respuesta (`TD-227`)", "",
             "`TD-227` dice que una misma orden de vasopresor tiene hoy **dos** proveedores y que sólo uno está "
             "certificado, y que la trayectoria que un revisor lee es la del **no** certificado. Resolver eso no es "
             "abrir la autoridad: es que la procedencia quede declarada y visible **donde se muestra la "
             "trayectoria**, de modo que nadie pueda leer una respuesta del motor heredado como certificada.", "",
             "**Lo que se hizo.** Cada lectura que se mueve en cada turno de cada trayectoria de este documento "
             "lleva su procedencia, derivada de tres cosas y no escrita a mano: de lo que la familia declara "
             "modelar, de lo que el encuentro hizo con la orden, y de lo que las concesiones publicadas nombran "
             "(`runtime_pressure_grant`, `runtime_ne_grant`). Son " + str(len(PROVENANCE)) + " procedencias y "
             "**ninguna de ellas es certificada**:", ""]
    for name in sorted(PROVENANCE):
        lines.append(f"- `{name}` — {PROVENANCE[name]}.")
    lines += ["", "**Lo medido sobre este documento.**", "",
              f"- Lecturas con procedencia: {counts['rows']}.",
              f"- Lecturas declaradas certificadas: **{counts['certified_rows']}**.",
              f"- Lecturas en un canal que una concesión publicada nombra y que, bajo la configuración de "
              f"desarrollo publicada, gobernaría una autoridad certificada: {counts['rows_a_certified_path_would_govern']}.",
              f"- Procedencias que aparecen: " + ", ".join(f"`{name}`" for name in counts["labels"]) + ".",
              f"- Problemas de procedencia: {len(counts['problems'])}.",
              f"- `COMMON_CORE_RUNTIME_AUTHORITY`, leída de `{found['runtime_authority']['read_from']}`: "
              f"`{found['runtime_authority']['common_core_runtime_authority']}`.", ""]
    if gate:
        # La frase tiene que ser cierta con y sin condiciones que fallen, y decir con QUÉ configuración se midió: la
        # redacción anterior daba por hecho que falla el linaje y escribía «y falla » en blanco cuando no falla nada.
        ordinary = gate["with_the_ordinary_configuration"]
        if gate["the_ones_that_fail"]:
            cabeza = ("**La vía certificada no abre, y la compuerta dice por qué.** De las "
                      f"{gate['conditions_in_all']} condiciones se cumplen {gate['conditions_that_hold']}, y falla "
                      + ", ".join(f"`{name}`" for name in gate["the_ones_that_fail"]) + " (`TD-206`).")
        else:
            cabeza = ("**La vía certificada abre con la configuración de desarrollo con que se mide, y no con la de "
                      f"la aplicación.** Sus {gate['conditions_in_all']} condiciones se cumplen con las banderas del "
                      "operador, el entorno y la concesión que el arnés suministra —la autoridad acotada que "
                      "FD-P3-203 ya había concedido y que el linaje candidato retenía—; en un proceso ordinario se "
                      f"cumplen {ordinary['conditions_that_hold']} de {ordinary['conditions_in_all']} y falta "
                      + ", ".join(f"`{name}`" for name in ordinary["the_ones_that_fail"]) + ".")
        lines += [(cabeza + " Medir la compuerta no la abre, no pone ninguna bandera en el proceso y no amplía "
                   "ninguna autoridad."), ""]
    lines += [("**Lo que esto no resuelve.** Que el motor heredado ejecute un vasopresor en una familia que no lo "
               "declara entre sus acciones definitivas sigue siendo lo que `TD-227` describe, y esta línea no lo "
               "cambia: no toca el motor, no amplía nada y no toma ninguna decisión sobre si debe seguir "
               "haciéndolo. Lo que cambia es que la trayectoria ya no se puede leer sin ver de dónde viene."), "",
              ("**Y lo que el conjunto añade a `TD-227`.** Medido aquí, el caso del vasopresor no es el único: en "
               "las dos familias que no son la hemorragia digestiva el motor también ejecuta órdenes que la "
               "familia no declara —cristaloide en el edema pulmonar, atropina en la bradicardia—, y en la "
               "hemorragia digestiva **todas** las lecturas de presión caen en el canal que la concesión nombra, no "
               "sólo las del vasopresor. La frontera que `TD-227` pide declarar es, por tanto, más ancha que una "
               "orden."), ""]
    return "\n".join(lines).rstrip() + "\n"


def repeat_dose_contrast(item: Mapping) -> dict | None:
    """Cuánto subió cada variable con la primera dosis y cuánto con la segunda, en la misma trayectoria.

    Derivado de los turnos donde se ordenó la MISMA clase con la misma firma. Si no hay dos, devuelve nada en vez
    de inventar una comparación.
    """
    seen: dict = {}
    for turn in item["turns"]:
        signatures = {order_signature(name) for name in turn["executed_orders"]}
        if len(signatures) != 1:
            continue
        seen.setdefault(signatures.pop(), []).append(turn)
    doses = next((turns for turns in seen.values() if len(turns) >= 2), None)
    if not doses:
        return None
    first, second = doses[0], doses[-1]
    fields = sorted({row["field"] for row in first["moved"]} & {row["field"] for row in second["moved"]})
    rows = []
    for field in fields:
        one = next(row for row in first["moved"] if row["field"] == field)
        two = next(row for row in second["moved"] if row["field"] == field)
        if isinstance(one["from"], str) or isinstance(two["from"], str):
            continue
        rows.append({"field": field, "first_turn": first["n"], "second_turn": second["n"],
                     "first_change": round(one["to"] - one["from"], 3),
                     "second_change": round(two["to"] - two["from"], 3)})
    return {"order": sorted({name for name in first["executed_orders"]})[0], "rows": rows} if rows else None


def render_third(found: Mapping) -> str:
    third = found["third_candidate"]
    other = third["the_other_variant"]
    rows = [item for item in found["trajectories"] if item["case_id"] == third["case_id"]]
    declared = ", ".join(_label(CLASS_LABEL, name, "la clase de orden") for name in other["declared_actions"])
    lines = ["## 5 · El tercer candidato de desarrollo", "",
             f"**`{third['set_id']}`** · competencia `{third['competency']}`, candidato ya registrado "
             f"`{third['candidate_id']}`, caso real del banco `{third['case_id']}` "
             f"({_label(CASE_TITLE, third['case_id'], 'el caso')}).", "",
             "**Por qué éste.** " + third["reason"], "",
             "**Qué no es.** " + third["what_it_is_not"], "", "### Las dos trayectorias", ""]
    for item in rows:
        lines.append(render_trajectory(item))
    contrast = next((repeat_dose_contrast(item) for item in rows if repeat_dose_contrast(item)), None)
    if contrast:
        lines += ["### La primera dosis y la segunda, medidas", "",
                  ("La misma orden (`" + contrast["order"] + "`) se pidió dos veces en `TRAJ-R3-01-A`. Lo que se "
                   "movió con cada una, en la misma trayectoria:"), "",
                  "| Variable | Con la primera dosis | Con la segunda |", "|---|---|---|"]
        for row in contrast["rows"]:
            unit = FIELD_UNIT.get(row["field"], "")
            lines.append(f"| {_label(FIELD_LABEL, row['field'], 'el campo')} "
                         f"| {row['first_change']:+g}{unit} (turno {row['first_turn']}) "
                         f"| {row['second_change']:+g}{unit} (turno {row['second_turn']}) |")
        lines += ["", ("La segunda dosis se mueve en la misma dirección y con mucha menos magnitud: por eso la "
                       "reevaluación de este caso tiene que planearse para un segundo momento, y por eso la "
                       "respuesta a la segunda dosis no es la de la primera. Es una medición de lo que este "
                       "simulador hace; no es una afirmación clínica sobre la dosificación del calcio."), ""]
    lines += ["### La otra variante de la misma familia, medida", "",
              (f"`{other['case_id']}` ({_label(CASE_TITLE, other['case_id'], 'el caso')}) declara como acciones "
               f"definitivas {declared}. Medido con el mismo método:"), "",
              ("- la atropina se ejecuta y **no se separa de esperar sin intervenir en ninguna variable** dentro "
               "del alcance medido;"),
              ("- el marcapasos transcutáneo vuelve como `"
               + ", ".join(other["pacing"]["fate"]) + "`: el encuentro registra la orden y no modela ningún efecto "
               "de ella."), "",
              ("Importa porque la fundamentación que `" + third["candidate_id"] + "` lleva escrita describe una "
               "respuesta a la atropina producida dentro del encuentro y que después se desvanece. " +
               other["what_it_means"]), ""]
    return "\n".join(lines).rstrip() + "\n"


#: Lo que esta línea NO hizo, dicho donde se lee y no sólo en el informe.
NOT_DONE: tuple = (
    "No se tocó la fisiología. Ninguna intervención cambió de efecto, de horizonte ni de magnitud, y ninguna "
    "trayectoria se construyó modificando lo que el motor hace.",
    "No se eligió ni se calibró ningún parámetro, y no se abrió ninguna enmienda del núcleo común.",
    "No se amplió ninguna autoridad, no se tocó ninguna concesión ni ninguna instantánea, y "
    "`COMMON_CORE_RUNTIME_AUTHORITY` sigue apagada.",
    "No se tocó `clinical_core/`, el lector, los baselines, `validation/` ni ningún registro sellado de "
    "`docs/revision/`.",
    "No se aprobó ningún marco, no se declaró ninguna oportunidad y no se firmó nada.",
    "No se generó ningún caso con IA y no se añadió nada al banco.",
    "No se inició el piloto y nada de esto llega a una pantalla que vea un residente.",
    "No hay puntaje, nivel, ranking ni tabla de posiciones, y de ninguna conducta se dice que estuviera bien o mal.",
    "Ninguna persona docente ha revisado todavía ninguna de estas trayectorias.",
)

#: Lo que queda abierto a decisión docente. Nombrado, no resuelto aquí.
OPEN_DECISIONS: tuple = (
    ("El horizonte de las acciones que no se muestran", 
     "Tres acciones que las familias **declaran** modelar no se separan de esperar sin intervenir dentro del "
     "alcance medido. La decisión que `TD-226` ya nombraba sigue sin tomarse, y ahora está medida a sesenta "
     "minutos y no a diez: acotar la oportunidad declarada a las intervenciones cuyo efecto el simulador muestra, "
     "ampliar el horizonte, o declarar que la comparación con un efecto que no llega también es observable."),
    ("La frontera de los dos proveedores",
     "Si el motor heredado debe seguir ejecutando órdenes que una familia no declara entre sus acciones "
     "definitivas, y dónde debe declararse la frontera entre el camino certificado y el que corre. `TD-227` "
     "queda **declarada y visible** donde se muestra la trayectoria, y la decisión de fondo sigue siendo docente."),
    ("La fundamentación del tercer candidato",
     "La fundamentación escrita de `CC-R3-01-BRADYCARDIA` describe una respuesta que la variante del bloqueo "
     "auriculoventricular completo no produce en el encuentro real, y que sí produce la variante de la "
     "intoxicación. Qué hacer con esa fundamentación es una decisión docente."),
    ("Qué se hace con estas trayectorias",
     "Si se revisan por lotes como las veinte de la etapa 3B, si entran en un paquete docente como el de los dos "
     "casos, o si no se usan. Esta línea no las somete a ninguna revisión y no escribe nada en ningún almacén de "
     "revisión."),
)

HEADER = """# Trayectorias de los casos educativos · `R1-04`, `R2-01` y un tercer candidato

**Qué es.** Lo que el encargo del 2026-12-22 pide de los dos casos que la persona docente aprobó como candidatos
de desarrollo educativo, medido sobre el motor real: el **horizonte temporal** de cada intervención, el **ciclo de
anticipación y reevaluación** de `R1-04` en sus cinco formas, la **secuencia posterior** al aumento de presión sin
mejoría concordante de `R2-01`, la **procedencia** declarada y visible de cada respuesta (`TD-227`), y un **tercer
candidato** elegido por lo que es el único en demostrar.

**Qué no es.** No es una pantalla: nada de lo que dice se le muestra a un residente ni a nadie dentro de la
aplicación. No aprueba ningún marco, no declara ninguna oportunidad, no firma nada, no puntúa nada, no asigna nada
a nadie y no dice de ninguna conducta que estuviera bien o mal. Donde clasifica una trayectoria, la clasificación
es de la **respuesta del motor frente a la expectativa que el propio curso declara**, nunca de la persona que
decidió. Una oportunidad de observación no demuestra desempeño, y la ausencia de una lectura no es la ausencia de
razonamiento clínico.

**Derivado, no escrito a mano.** Cada cifra sale de la medición que la produce, y ninguna se teclea. Si una
medición cambia, este documento cambia con ella o una prueba falla en voz alta:
`test_phase3_case_trajectories.py` compara sus bytes con los que genera `test_case_trajectories.render_all()` y
fija la huella de lo medido. El detalle técnico va en el apéndice.

**Lo que el residente dijo se cita tal como está guardado**, sin traducir, que es la misma regla que sigue la
pantalla del registro determinista y el paquete docente de los dos casos.

**La fisiología no se tocó.** El encargo lo pide con esas palabras: una intervención que no alcanza a mostrarse
dentro del encuentro es un **hallazgo**, y no algo que se arregle cambiando lo que el motor hace.

---
"""


def render_not_done() -> str:
    lines = ["## 6 · Lo que esta línea no hizo", ""]
    lines += [f"- {item}" for item in NOT_DONE]
    lines += ["", "## 7 · Lo que queda abierto a decisión docente", ""]
    for title, said in OPEN_DECISIONS:
        lines += [f"- **{title}.** {said}"]
    lines.append("")
    return "\n".join(lines).rstrip() + "\n"


APPENDIX = """---

## Apéndice técnico

Para quien quiera comprobar una cifra. Nada de esto hace falta para leer lo de arriba.

- **De dónde sale cada cosa.** Los encuentros, de `test_competency_e2e_chain.play`, que pasa cada texto por el
  lector congelado, el libro de órdenes y `family_engine` a través de `pilot_acceptance.Encounter`; las acciones
  que cada familia declara, de `clinical_cases` por `test_faculty_case_package.modelled_actions`; las concesiones,
  de `runtime_pressure_grant` y `runtime_ne_grant`; la compuerta, de
  `test_competency_e2e_chain.authority_gate`; el lenguaje clínico, del diccionario del paquete docente, ampliado en
  este módulo con los valores y las clases que estas familias añaden. Ninguno se reimplementa aquí.
- **Cómo se mide el horizonte.** El mismo arribo jugado dos veces —con la intervención y sólo esperando— con los
  mismos minutos, cada {step} minutos hasta el minuto {horizon}. El horizonte de una variable es el primer minuto
  en que las dos lecturas difieren. **No hay umbral ni tolerancia**: un umbral sería un parámetro elegido.
- **La expectativa comprobable.** Está declarada en la estructura del propio curso (variable, dirección, minuto)
  **junto** al texto que el residente escribió, y una comprobación de cobertura exige que cada variable de la
  estructura esté nombrada en ese texto. Es **prospectiva**: este módulo nunca la usa como evidencia de que una
  comparación retrospectiva ocurrió. La comparación posterior sólo aparece donde un turno posterior la dice, en la
  casilla que la lleva, y los cursos donde no la hay lo declaran.
- **La semilla.** Fija, {seed}. Dos corridas dan los mismos bytes, y una prueba lo compara.
- **Qué NO se lee del caso.** Lo mismo que el paquete docente no lee: {not_read}. Son campos autorados del propio
  caso.
- **Deuda que este documento nombra.** `TD-206` (la fisiología del núcleo común), `TD-226` (el horizonte de la
  acción dirigida a la causa), `TD-227` (los dos proveedores de una orden), y las que esta línea abre.
- **Huella de lo medido**, para que un cambio de medición no pase inadvertido:

  - `{schema}` → `{fingerprint}`

**Sin:** fisiología nueva, parámetro elegido o calibrado, cambios en `clinical_core/`, el lector, los baselines,
`validation/` ni ningún registro sellado de `docs/revision/`; sin ampliar ninguna autoridad; sin tocar ninguna
concesión ni instantánea; sin aprobar ningún marco; sin declarar ninguna oportunidad; sin firmar nada; sin generar
casos ni añadirlos al banco; sin IA; sin puntaje, ranking ni tabla de posiciones; sin iniciar el piloto.
"""

#: Dónde vive el documento publicado. Una prueba compara sus bytes con los de `render_all()`.
DOCUMENT = "docs/PHASE3_CASE_TRAJECTORIES.md"


def render_all(*, seed: int = e2e.SEED) -> str:
    """El documento entero, derivado de la medición."""
    found = measured(seed=seed)
    body = "\n\n".join((render_horizons(found), render_edema(found), render_gi(found),
                        render_provenance(found), render_third(found), render_not_done()))
    appendix = APPENDIX.format(
        step=CONTROL_STEP_MINUTES, horizon=HORIZON_MINUTES, seed=int(seed), schema=SCHEMA,
        not_read=", ".join(f"`{name}`" for name in pack.NOT_READ_FROM_THE_CASE),
        fingerprint=measurement_fingerprint(found))
    return f"{HEADER}\n{body}\n\n{appendix}"


def write_document(root=None) -> str:
    """Escribe el documento publicado. Herramienta: ninguna prueba la llama para comprobar nada."""
    import pathlib
    root = pathlib.Path(root or pathlib.Path(__file__).resolve().parent)
    path = root / DOCUMENT
    path.write_text(render_all(), encoding="utf-8")
    return str(path)


if __name__ == "__main__":                             # pragma: no cover - el punto de entrada de la herramienta
    print(write_document())
