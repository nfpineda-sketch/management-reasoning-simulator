"""FD-PACK-01: el PAQUETE DE REVISIÓN DOCENTE de los dos casos de la cadena, derivado de lo medido.

QUÉ ES. Las siete secciones que el encargo del 2026-12-22 pide —presentación inicial, competencias y
comportamientos observables, oportunidades clínicas declaradas, trayectorias alternativas, decisiones que el caso
ofrece observar, respuesta fisiológica y evidencia capturada— para `E2E-R1-04-PULMONARY-EDEMA` y
`E2E-R2-01-GI-BLEED`, en una página por caso y en el lenguaje de la clínica.

QUÉ NO ES. No hay aquí ninguna pieza nueva de fisiología ni de currículo. Es la PRESENTACIÓN de lo que
`test_competency_e2e_chain` ya midió, más cinco cursos alternativos por caso que se juegan con las acciones que
cada familia **ya modela**. No aprueba ningún marco, no declara ninguna oportunidad, no firma nada, no genera
ningún caso y no llega a ninguna pantalla: es un documento.

DERIVADO, NO ESCRITO A MANO. Cada dato del paquete sale de la medición que lo produce, y ninguna cifra se teclea
aquí. Si una medición cambia, el paquete cambia con ella o falla en voz alta:

* `measurement_fingerprint` es el digesto de **exactamente lo que el paquete muestra** —valores clínicos, sin
  versión de código ni digestos del registro—, y una prueba lo fija;
* el documento publicado es `render_all()`, y una prueba compara sus bytes con los del archivo;
* los diccionarios de lenguaje clínico (clase de orden, campo observable, lugar del registro) se comprueban por
  **cobertura**: una clase, un campo o una ruta que aparezca y no tenga palabra en español hace fallar la prueba,
  en vez de salir en el documento con su nombre técnico.

LO QUE EL PAQUETE NUNCA PUEDE SER. Una pauta de respuesta correcta. La sección de las decisiones dice, dentro del
propio paquete, que son decisiones que el caso ofrece la **oportunidad de observar**, no respuestas que se esperan
ni criterios de aprobación, y que la ausencia de una no es desempeño insuficiente. Una prueba comprueba que esa
sección no contiene **ninguna** de las órdenes que se jugaron: la lista de lo ordenado vive donde es una medición
—las trayectorias— y no donde podría leerse como lo que había que hacer.

IDIOMA. El paquete está en español. Lo que el caso y el residente dicen se cita **tal como está guardado**, sin
traducir, que es la misma regla que sigue la pantalla del registro determinista.

POR QUÉ EL ARCHIVO SE LLAMA `test_*`. Por lo mismo que `test_competency_e2e_chain.py`: las dos guardas que cuentan
los módulos raíz de la aplicación excluyen ese prefijo, y un módulo de desarrollo que no importa ningún módulo del
runtime pertenece a ese lado de la línea. No importa nada de `clinical_core`.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Any, Mapping, Sequence

import test_competency_e2e_chain as e2e

SCHEMA = "faculty_case_package_v1"

#: Lo que es este paquete, hasta que una decisión docente diga otra cosa.
PROPOSED = "PROPOSED_FACULTY_REVIEW_PACKAGE_NOT_REVIEWED"

#: Un documento, no una pantalla. TD-46 rige los textos que llegan a una pantalla; éstos no llegan a ninguna.
WHAT_IT_IS = ("Un documento de revisión docente. No es una pantalla del simulador: nada de lo que dice se le "
              "muestra a un residente ni a nadie dentro de la aplicación.")


class PackageError(ValueError):
    """Un paquete que no se puede derivar como este módulo exige."""


# -- el lenguaje clínico, comprobado por cobertura ------------------------------------------------------------
#: Clase de orden → cómo se llama en la sala. Una clase que aparezca y no esté aquí hace fallar una prueba.
CLASS_LABEL: dict = {
    "niv": "ventilación no invasiva",
    "nitroglycerin": "nitroglicerina en infusión",
    "diuretic": "diurético intravenoso",
    "fluid": "cristaloide",
    "blood": "concentrado de hematíes",
    "ppi": "inhibidor de la bomba de protones",
    "consult": "interconsulta",
    "norepinephrine": "noradrenalina en infusión",
    "reassessment": "reevaluación",
}

#: Campo que la sala muestra → cómo se lee. Un campo que aparezca y no esté aquí hace fallar una prueba.
FIELD_LABEL: dict = {
    "sbp": "presión sistólica", "dbp": "presión diastólica", "map": "presión media",
    "hr": "frecuencia cardíaca", "spo2": "saturación", "respiratory_rate": "frecuencia respiratoria",
    "rhythm": "ritmo", "pulse_present": "pulso", "mental_status": "estado de consciencia",
    "work_of_breathing": "trabajo respiratorio", "crt": "relleno capilar",
    "temperature_c": "temperatura", "glucose_mg_dl": "glucemia", "respiratory_support": "soporte respiratorio",
}

#: La unidad con que se lee cada campo. Un campo sin entrada sale sin unidad, que es lo correcto para los
#: categóricos; lo que no puede pasar es que un número salga sin ella.
FIELD_UNIT: dict = {
    "sbp": " mmHg", "dbp": " mmHg", "map": " mmHg", "hr": " /min", "spo2": " %",
    "respiratory_rate": " /min", "crt": " s", "temperature_c": " °C", "glucose_mg_dl": " mg/dL",
}

#: Los valores categóricos que el motor produce, como se leen en español. Un valor que aparezca y no esté aquí
#: hace fallar una prueba, en vez de salir en el documento en inglés.
VALUE_LABEL: dict = {
    "Alert": "alerta", "Drowsy": "somnoliento", "Confused": "confuso", "Unresponsive": "sin respuesta",
    "Normal": "normal", "Mildly increased": "levemente aumentado", "Increased": "aumentado",
    "Severe": "severo", "Room air": "aire ambiente", "NIV": "ventilación no invasiva",
    "Oxygen by mask": "oxígeno con mascarilla", "Nasal cannula": "cánula nasal",
    "Mechanical ventilation": "ventilación mecánica", "High-flow nasal oxygen": "alto flujo nasal",
    "Sinus tachycardia": "taquicardia sinusal", "Sinus rhythm": "ritmo sinusal",
    "Sinus bradycardia": "bradicardia sinusal",
}

#: Dónde quedó la evidencia, dicho sin nombrar un campo del registro. Una ruta sin palabra hace fallar una prueba.
WHERE_LABEL: dict = {
    "priority": "la prioridad que enunció",
    "expected_by_resident": "lo que dijo que esperaba de la intervención",
    "action.orders": "las órdenes que dio",
    "reassessment.resident": "lo que dijo que reevaluaría",
    "reassessment.timing": "la lectura que el encuentro hizo de sus palabras de tiempo",
    "reasoning.problem_representation": "cómo explicó el problema",
    "reasoning.rationale": "la justificación que dio",
    "reasoning.preservation_goal": "lo que dijo que protegía",
    "available_information.visible_at_the_decision": "lo que la sala le mostraba al decidir",
}

#: Cómo se dice una dirección de cambio.
DIRECTION = {"rose": "sube", "fell": "baja", "changed": "cambia"}

#: Qué dice el paquete de cada estado de la lectura, sin una palabra de juicio.
STATE_SENTENCE: dict = {
    "OBSERVED": "el registro conserva palabras o acciones suyas donde esto se vería",
    "NOT_OBSERVED_DESPITE_AN_OPPORTUNITY": "el encuentro ofreció la ocasión y el registro no guarda nada ahí",
    "NOT_ASSESSABLE_IN_THIS_ENCOUNTER": "este encuentro no pudo mostrarlo",
    "INSUFFICIENT_INFORMATION": "el simulador no guardó nada donde estaría esta evidencia",
}


def _label(table: Mapping, key: str, what: str) -> str:
    if key not in table:
        raise PackageError(f"{what} {key!r} no tiene palabra en español: el paquete no lo saca con su nombre técnico")
    return str(table[key])


def _value(value: Any) -> str:
    """Un valor como se lee: los categóricos en español, los números tal cual."""
    if isinstance(value, bool) or not isinstance(value, str):
        return str(value)
    return _label(VALUE_LABEL, value, "el valor")


def _vital(field: str, value: Any) -> str:
    unit = FIELD_UNIT.get(field, "") if not isinstance(value, str) else ""
    return f"{_label(FIELD_LABEL, field, 'el campo')} {_value(value)}{unit}"


# -- las trayectorias, jugadas y no inventadas ------------------------------------------------------------------
@dataclass(frozen=True)
class Course:
    """Un curso jugado sobre el mismo arribo. ``text`` es lo que se escribió; lo demás lo calcula el motor."""

    id: str
    #: Por qué este curso está en el paquete. Nunca «lo que había que hacer».
    why: str
    text: str
    #: Verdadero sólo para el curso que la cadena de FD-E2E-01 ya midió con las palabras del residente.
    is_the_measured_chain: bool = False


#: Cinco cursos por caso. Los tres del medio existen porque la familia **ya modela** esas acciones
#: (``clinical_cases`` → ``engine.definitive_actions``): no se inventó ninguna intervención, y una prueba comprueba
#: que cada clase de orden que aparece es una de las que esa familia declara o una reevaluación.
COURSES: dict = {
    "E2E-R1-04-PULMONARY-EDEMA": (
        Course("A", "El curso que la cadena ya midió, con las palabras del residente.",
               "Apply CPAP 10 cm H2O and start a nitroglycerin infusion at 20 mcg/min. Reassess in 10 minutes.",
               is_the_measured_chain=True),
        Course("B", "Esperar y volver a mirar, sin intervenir: el contraste que mide si la respuesta depende de "
                    "la decisión.",
               "Reassess in 10 minutes."),
        Course("C", "Una sola de las dos intervenciones del curso A.",
               "Apply CPAP 10 cm H2O. Reassess in 10 minutes."),
        Course("D", "La otra sola.",
               "Start a nitroglycerin infusion at 20 mcg/min. Reassess in 10 minutes."),
        Course("E", "La tercera acción que esta familia modela y que el curso A no usa.",
               "Give furosemide 40 mg intravenously. Reassess in 10 minutes."),
    ),
    "E2E-R2-01-GI-BLEED": (
        Course("A", "El curso que la cadena ya midió, con las palabras del residente.",
               "Give 1 litre of normal saline over 15 minutes. Transfuse 2 units of packed red cells. "
               "Reassess in 15 minutes.", is_the_measured_chain=True),
        Course("B", "Esperar y volver a mirar, sin intervenir: el contraste que mide si la respuesta depende de "
                    "la decisión.",
               "Reassess in 15 minutes."),
        Course("C", "Una sola de las dos intervenciones del curso A.",
               "Give 1 litre of normal saline over 15 minutes. Reassess in 15 minutes."),
        Course("D", "La otra sola.",
               "Transfuse 2 units of packed red cells. Reassess in 15 minutes."),
        Course("E", "La acción dirigida a la causa que esta familia modela y que el curso A no usa.",
               "Give pantoprazole 80 mg intravenously. Reassess in 15 minutes."),
        Course("F", "El curso que la decisión declarada de esta competencia describe y que ningún otro produce: "
                    "subir la presión con un vasopresor. El motor heredado lo ejecuta, aunque no sea una de las "
                    "acciones definitivas que esta familia declara.",
               "Start norepinephrine at 8 mcg/min. Reassess in 15 minutes."),
    ),
}

#: Lo que NO está construido, dicho en vez de describirse como si existiera.
NOT_BUILT = ("No hay en este paquete ninguna trayectoria descrita y no jugada: no se construyeron cursos de "
             "varios turnos distintos del A, ni cursos con las acciones combinadas de otra forma, ni ninguno que "
             "llegue al control definitivo de la causa. Lo que no está en la tabla, no está construido.")


def play_course(case_id: str, course: Course, *, seed: int = e2e.SEED) -> dict:
    """Un curso jugado: lo que se ordenó, cuánto avanzó el reloj y qué se movió en la sala.

    Sólo el curso A lleva las palabras del residente (las de la cadena ya medida). Los otros cuatro se juegan
    **para la respuesta fisiológica** y no llevan ninguna: el paquete lo dice donde los muestra.
    """
    played = e2e.play(case_id, (e2e.ResidentTurn(text=course.text),), seed=seed)
    row = played["engine"][0]
    before, after = row["visible_before"], row["visible_after"]
    moved = []
    for field in sorted(set(before) & set(after)):
        first, second = before[field], after[field]
        if first == second:
            continue
        if isinstance(first, (int, float)) and isinstance(second, (int, float)) \
                and not isinstance(first, bool) and not isinstance(second, bool):
            way = "rose" if second > first else "fell"
        else:
            way = "changed"
        moved.append({"field": field, "from": first, "to": second, "direction": way})
    return {
        "id": course.id, "why": course.why, "is_the_measured_chain": course.is_the_measured_chain,
        "ordered": [order["class"] for order in row["orders"] if order["fate"] == "EXECUTED"],
        "not_carried_out": [order["class"] for order in row["orders"] if order["fate"] != "EXECUTED"],
        "minutes": row["response_minute"] - row["decision_minute"],
        "moved": moved,
        "limitations": row["limitations"],
    }


def courses_of(chain_set: e2e.ChainSet, *, seed: int = e2e.SEED) -> list:
    return [play_course(chain_set.case_id, course, seed=seed) for course in COURSES[chain_set.id]]


def modelled_actions(case_id: str) -> list:
    """Las acciones que esta familia declara modelar. Es cobertura del simulador, no lo que había que hacer."""
    import clinical_cases
    for family in clinical_cases.FAMILIES.values():
        for variant in family.get("variants") or ():
            if variant.get("id") == str(case_id):
                return [str(name) for name in (variant.get("engine") or {}).get("definitive_actions") or ()]
    raise PackageError(f"{case_id!r} no es un caso del banco")


# -- las siete secciones, cada una derivada de su medición ----------------------------------------------------
def _case(case_id: str) -> dict:
    """Lo que el banco declara de este caso. Leído, nunca escrito aquí."""
    import clinical_cases
    for family in clinical_cases.FAMILIES.values():
        for variant in family.get("variants") or ():
            if variant.get("id") == str(case_id):
                return dict(variant)
    raise PackageError(f"{case_id!r} no es un caso del banco")


#: Campos que el paquete NO lee del caso, y se dice cuáles son para que nadie los busque en él. `faculty` lleva el
#: diagnóstico y el foco de manejo que el caso tiene autorados: ponerlos al lado de «las decisiones que el caso
#: ofrece observar» es justo la confusión que este paquete existe para no cometer.
NOT_READ_FROM_THE_CASE = ("faculty.diagnosis", "faculty.management_focus", "faculty.discriminating_findings")


def arrival_of(chain_set: e2e.ChainSet, built: Mapping) -> dict:
    """La presentación inicial: lo que el caso dice de sí mismo y lo que la sala mostró al llegar.

    Las constantes son las del propio encuentro (`built`), no las del banco: lo que el paquete enseña es lo que un
    residente habría visto.
    """
    case = _case(chain_set.case_id)
    patient = dict(case.get("patient") or {})
    complaint = list(dict(case.get("history") or {}).get("chief_complaint") or ())
    arrival = dict(built["played"]["arrival"])
    return {
        "case_id": chain_set.case_id,
        "presentation": str(case.get("presentation") or ""),
        "chief_complaint": str(complaint[0]) if complaint else None,
        "age_years": patient.get("age_years"),
        "comorbidities": [str(item) for item in patient.get("comorbidities") or ()],
        "room_on_arrival": [{"field": field, "value": arrival[field]}
                            for field in ("sbp", "dbp", "hr", "spo2", "respiratory_rate", "work_of_breathing",
                                          "crt", "mental_status") if field in arrival],
        "quoted_as_stored": "El caso y el paciente se citan tal como están guardados, sin traducir.",
        "not_read_from_the_case": list(NOT_READ_FROM_THE_CASE),
    }


def behaviors_of(built: Mapping) -> dict:
    """Competencia y comportamientos observables, en las palabras del currículo."""
    link = next(item for item in built["links"] if item["n"] == 1)
    second = next(item for item in built["links"] if item["n"] == 2)
    reading = {item["behavior_id"]: item for item in built["reading"]["behaviors"]}
    return {
        "competency": link["measured"]["competency"],
        "label": link["measured"]["label"],
        "training_year": link["measured"]["training_year"],
        "behaviors": [{"id": item["behavior_id"], "behavior": reading[item["behavior_id"]]["behavior"],
                       "where": [_label(WHERE_LABEL, path, "la ruta") for path in item["records_in"]],
                       "context": [_label(WHERE_LABEL, path, "la ruta") for path in item["context"]]}
                      for item in second["measured"]["offered"]],
        "gaps": list(second["measured"]["gaps"]),
    }


def opportunity_of(built: Mapping) -> dict:
    """La oportunidad declarada, y la misma competencia contra el caso del banco. Las dos, siempre."""
    link = next(item for item in built["links"] if item["n"] == 3)
    candidate = e2e.candidates.by_id(built["candidate"])
    declared = link["measured"]["against_the_declaration"]
    bank = link["measured"]["against_the_real_case"]
    return {
        "rationale": candidate.rationale,
        "observable_component": candidate.observable_component,
        "declared": {"opens": bool(declared["eligible"]), "signed": False,
                     "who_signed": str(declared["signature"]["by"])},
        "against_the_bank_case": {"opens": bool(bank["eligible"]),
                                  "codes_the_case_declares": list(bank["codes_that_case_declares"])},
        "what_separates_them": ("Una firma docente. El encuentro, el registro y el código son los mismos en las "
                               "dos lecturas."),
    }


#: Los tres avisos que esta sección lleva SIEMPRE, dentro del propio paquete.
DECISION_WARNINGS = (
    "Son decisiones que este caso ofrece la oportunidad de observar. No son respuestas que se esperen.",
    "No son criterios de aprobación, y aquí no se señala ninguna respuesta por encima de otra.",
    "Que una no aparezca en un encuentro no es desempeño insuficiente: puede ser que el caso no la ofreciera, "
    "o que el registro no la recogiera.",
)


def pressure_without_flow(courses: Sequence[Mapping]) -> list:
    """Los cursos donde la presión sube y ni la frecuencia ni el relleno la siguen. MEDIDO sobre lo jugado.

    Es la situación que la frase de la decisión declarada de R2-01 describe. Decir dónde aparece es una medición;
    no dice qué había que hacer en ella, que es juicio clínico y no sale de aquí.
    """
    found = []
    for course in courses:
        moved = {item["field"]: item for item in course["moved"]}
        rising = moved.get("sbp", {}).get("direction") == "rose"
        hr_followed = moved.get("hr", {}).get("direction") == "fell"
        refill_followed = moved.get("crt", {}).get("direction") == "fell"
        if rising and not hr_followed and not refill_followed:
            found.append(course["id"])
    return found


def decisions_of(built: Mapping, courses: Sequence[Mapping] = ()) -> dict:
    """Las decisiones que el caso ofrece la oportunidad de observar — y nunca una pauta de respuesta.

    Se derivan de dos frases que el propio candidato declara: qué obliga a decidir el encuentro, y qué parte de la
    competencia este encuentro puede realmente mostrar. **Ninguna orden jugada entra aquí**: la lista de lo que se
    ordenó vive donde es una medición —las trayectorias— y no donde podría leerse como lo que había que hacer. Una
    prueba lo comprueba.
    """
    candidate = e2e.candidates.by_id(built["candidate"])
    return {
        "what_the_encounter_forces": candidate.decision,
        "what_this_encounter_can_show": candidate.observable_component,
        # Medido sobre los cursos jugados: dónde aparece la situación que la frase de arriba describe. No dice
        # qué hacer en ella.
        "pressure_without_flow_in_courses": pressure_without_flow(courses),
        "warnings": list(DECISION_WARNINGS),
        "faculty_decision": ("Qué hacer con esta sección —usarla, reescribirla o quitarla— es una decisión "
                            "docente. Este paquete la presenta con sus avisos y no la convierte en instrumento."),
    }


def physiology_of(built: Mapping) -> dict:
    """La respuesta fisiológica del curso medido, turno a turno, y de dónde viene."""
    link = next(item for item in built["links"] if item["n"] == 5)
    turns = []
    for turn, changes in zip(link["measured"]["per_turn"], link["measured"]["changes_the_record_reads"]):
        turns.append({"n": turn["n"], "from_minute": turn["minutes"][0], "to_minute": turn["minutes"][1],
                      "moved": [dict(item) for item in changes["changes"] or ()]})
    gate = link["measured"]["live_development_authority"]
    contrast = link["measured"]["contrast"]
    return {
        "engine": "el motor de familias heredado, única autoridad en tiempo de ejecución",
        "turns": turns,
        "contrast": {"fields": [row["field"] for row in contrast["fields_that_differ"]],
                     "same_minutes": bool(contrast["same_minutes"])},
        # `opens` se MIDE: antes estaba escrito a mano como `False`, lo que era cierto mientras el linaje del núcleo
        # activo era un candidato y dejó de serlo con la promoción de la Enmienda 5. La lectura de un proceso
        # ordinario —el de la aplicación— va al lado, porque es la que dice qué ve el residente.
        "common_core": ({"opens": all(gate["conditions"].values()),
                         "conditions_that_hold": gate["conditions_that_hold"],
                         "conditions_in_all": gate["conditions_in_all"],
                         "the_one_that_fails": [name for name, value in gate["conditions"].items() if not value],
                         "ordinary": dict(gate["with_the_ordinary_configuration"])}
                        if gate else {"opens": False, "not_asked": True}),
    }


#: *[`TD-1050`, 2026-12-31: CÓMO SE NOMBRA EN EL CUERPO UNA CONDICIÓN DE LA COMPUERTA, sin sacar el nombre del campo.
#: El cuerpo del paquete no puede llevar vocabulario del repositorio --lo exige `test_l1`-- y la frase de la compuerta
#: escribía el nombre técnico de la condición que falla. Mientras el núcleo estuvo certificado no fallaba ninguna y la
#: rama no se recorría; al abrirse la Enmienda 8 el documento regenerado sacó `phase2_digest` al cuerpo y su propia
#: regla lo rechazó. Cada condición tiene ahora su palabra, y una sin palabra **hace fallar** una prueba en vez de
#: filtrar el campo, que es el idioma que este generador ya usa para las rutas y los estados. El apéndice técnico sigue
#: llevando los nombres: para eso está.]*
GATE_CONDITION_LABEL: dict = {
    "authority_flag": "la bandera del proceso que pediría esa vía",
    "approved_snapshot": "la instantánea de parámetros aprobada",
    "family_and_case": "que el caso esté entre los que la concesión nombra",
    "environment": "el entorno de desarrollo declarado",
    "authority_domain": "el dominio de variables que esa vía puede escribir",
    "no_pilot": "que no haya un piloto en curso",
    "no_unsupported_action": "que ninguna acción del encuentro quede fuera de lo soportado",
    "phase2_digest": "que el núcleo común activo esté certificado",
    "layer_version": "la versión de la capa",
    "explicit_development_grant": "la concesión explícita de la corrida",
}


def _core_sentence(core: Mapping) -> str:
    """Qué dice hoy la compuerta del núcleo común sobre este caso, con y sin condiciones que fallen.

    La redacción anterior afirmaba que falla «una sola», el linaje, y que el núcleo activo «hoy es una enmienda
    candidata». Las dos cosas dejaron de ser ciertas con la promoción de la Enmienda 5, así que la frase se construye
    de lo medido y nombra las dos configuraciones: la de desarrollo, con que se mide la compuerta, y la de un proceso
    ordinario, que es la de la aplicación y la que decide lo que el residente ve en esta página.
    """
    ordinary = core.get("ordinary") or {}
    failing = list(core.get("the_one_that_fails") or ())
    if failing:
        head = (f"De las {core['conditions_in_all']} condiciones que abrirían esa vía en este caso se cumplen "
                f"{core['conditions_that_hold']}, y falla"
                + (" una sola: " if len(failing) == 1 else "n: ")
                + ", ".join(_label(GATE_CONDITION_LABEL, name, "la condición de la compuerta") for name in failing)
                + " (`TD-206`)")
    else:
        head = (f"Las {core['conditions_in_all']} condiciones que abrirían esa vía en este caso se cumplen con la "
                "configuración de desarrollo con que se mide la compuerta —lo que la decisión docente de FD-P3-203 "
                "ya autorizaba—, y esta página no la enciende")
    if ordinary.get("the_ones_that_fail"):
        return (head + f". En el proceso ORDINARIO con que corre la aplicación se cumplen "
                f"{ordinary['conditions_that_hold']} de {ordinary['conditions_in_all']}: la respuesta de la sección 6 "
                "es la del motor heredado y no la del núcleo común.")
    return head + ". La respuesta de la sección 6 la produce el motor heredado."


#: Cuánto de un ejemplo cabe en una página. Lo que se corta se marca, nunca se deja a medias en silencio.
EXAMPLE_CHARS = 150


def _example(evidence: Sequence[Mapping]) -> str | None:
    """La primera pieza de evidencia, citada. Lo que el residente dijo, tal como está guardado."""
    for row in evidence:
        value = row.get("value")
        if isinstance(value, str) and value.strip():
            text = " ".join(value.split())
            return text if len(text) <= EXAMPLE_CHARS else text[:EXAMPLE_CHARS].rstrip() + "…"
    return None


def evidence_of(built: Mapping) -> dict:
    """Qué conservó el registro, dicho sin nombrar un campo del registro."""
    link = next(item for item in built["links"] if item["n"] == 7)
    reading = {item["behavior_id"]: item for item in built["reading"]["behaviors"]}
    rows = []
    for item in link["measured"]["behaviors"]:
        found = reading[item["behavior_id"]]
        rows.append({
            "id": item["behavior_id"],
            "state": item["state"],
            "says": STATE_SENTENCE[item["state"]],
            "where": sorted({_label(WHERE_LABEL, row["path"], "la ruta")
                             for row in found.get("evidence") or ()}),
            # un ejemplo citado, para que se pueda juzgar lo que el registro guarda y no sólo cuánto
            "example": _example(found.get("evidence") or ()),
            "pieces": item["evidence"],
            "context_pieces": item["context_evidence"],
        })
    return {
        "behaviors": rows,
        "reflection_is_separate": True,
        "silent_variant": None,          # lo rellena `package()`, que es quien juega el control
        "what_it_is_not": ("Una lectura de lo que el registro puede sostener. No es una evaluación, no hay en ella "
                           "ningún puntaje ni nivel, y no dice de ninguna conducta que estuviera bien o mal."),
    }


#: Las seis faltas, en el lenguaje de la clínica. Un código que aparezca y no esté aquí hace fallar una prueba.
MISSING_LABEL: dict = {
    "THE_FACULTY_SIGNATURE_OF_THE_OPPORTUNITY":
        "La firma docente de la oportunidad, caso por caso. Es lo único que separa las dos lecturas de la "
        "sección 3 (`TD-207`).",
    "THE_CLINICAL_AUTHORSHIP_OF_THE_CASE":
        "La autoría clínica del caso: el relato, la historia, la exploración, las constantes del arribo y las "
        "investigaciones son contenido clínico que nada determinista produce.",
    "CURRICULAR_REVIEW_PASSED":
        "La revisión curricular, hecha por una persona con el documento oficial delante.",
    "CLINICALLY_VALIDATED":
        "La validación clínica, por la revisión del catálogo.",
    "THE_TWO_FRAMEWORK_APPROVALS":
        "Las **dos** aprobaciones del marco, que son dos preguntas distintas y la segunda no se sigue de la "
        "primera: que el marco pueda leerse junto a un encuentro, y que pueda tomar parte en decidir que una "
        "competencia quedó demostrada.",
    "THE_PILOT_DECISION_WITH_RESIDENTS":
        "La decisión del piloto con residentes, que no es un estado de ninguna máquina de este repositorio.",
}


def missing_of(built: Mapping) -> dict:
    """Qué le falta a este caso para usarse con residentes. Nombrado y medido, nunca supuesto."""
    import curricular_registry as cr
    missing = e2e.candidates.still_missing(e2e.candidates.by_id(built["candidate"]))
    programme = e2e.program()
    return {
        "six": [str(item["what"]) for item in missing["missing"]],
        "faculty_signature": "TD-207",
        "two_framework_approvals": {
            "may_be_read_formatively": cr.may_be_read_formatively(programme),
            "may_assess_competence": cr.may_assess_competence(programme),
            "note": ("Son dos preguntas distintas y la segunda no se sigue de la primera. Hoy no está concedida "
                     "ninguna de las dos."),
        },
        "physiology_from_the_common_core": "TD-206",
        "usable_with_residents": False,
    }


# -- el paquete, y su huella ---------------------------------------------------------------------------------
def _courses_section(chain_set: e2e.ChainSet, *, seed: int = e2e.SEED) -> dict:
    """Los cursos jugados, las acciones que la familia declara, y las que el motor ejecuta igualmente.

    La distinción importa y no se tapa: una clase de orden que el motor ejecute sin estar entre las acciones
    definitivas de la familia se nombra como lo que es.
    """
    courses = courses_of(chain_set, seed=seed)
    declared = modelled_actions(chain_set.case_id)
    seen = [name for course in courses for name in course["ordered"]]
    outside = sorted({name for name in seen if name not in declared and name != "reassessment"})
    return {"courses": courses, "modelled_actions": declared, "not_built": NOT_BUILT,
            "ordered_outside_the_declared_actions": outside}


def package(chain_set: e2e.ChainSet, *, built: Mapping | None = None, seed: int = e2e.SEED) -> dict:
    """Las siete secciones de un caso, derivadas de la cadena ya medida y de los cursos jugados."""
    built = built or e2e.chain(chain_set, seed=seed)
    courses = _courses_section(chain_set, seed=seed)
    silent = e2e.silent_resident(chain_set, seed=seed)
    evidence = evidence_of(built)
    evidence["silent_variant"] = {
        "states": dict(silent["states"]),
        "what_it_shows": ("Jugado el mismo curso sin que el residente escriba una palabra, el motor hace lo mismo "
                          "y el registro conserva igualmente sus órdenes. Una ocasión ofrecida no demuestra "
                          "desempeño, y lo que falta en el registro no es una falta de la persona."),
    }
    return {
        "schema": SCHEMA, "set_id": chain_set.id, "candidate": built["candidate"],
        "case_id": chain_set.case_id, "competency": built["competency"],
        "what_it_is": WHAT_IT_IS,
        "sections": {
            "1_presentacion_inicial": arrival_of(chain_set, built),
            "2_competencias_y_comportamientos": behaviors_of(built),
            "3_oportunidades_declaradas": opportunity_of(built),
            "4_trayectorias_alternativas": courses,
            "5_decisiones_que_ofrece_observar": decisions_of(built, courses["courses"]),
            "6_respuesta_fisiologica": physiology_of(built),
            "7_evidencia_capturada": evidence,
        },
        "missing": missing_of(built),
        "state": PROPOSED,
        "deterministic": {"model_calls": 0, "random": False, "clock": False, "seed": int(seed)},
    }


#: Lo que la huella mide: exactamente lo que el paquete ENSEÑA, en valores clínicos. No entra la versión del
#: código ni ningún digesto del registro, porque ésos cambian con cada commit y la huella tiene que cambiar
#: cuando cambia una MEDICIÓN, no cuando cambia el commit.
def measurement_fingerprint(built_package: Mapping) -> str:
    sections = dict(built_package["sections"])
    measured = {
        "case": built_package["case_id"], "competency": built_package["competency"],
        "arrival": sections["1_presentacion_inicial"]["room_on_arrival"],
        "behaviors": [{"id": item["id"], "where": item["where"], "context": item["context"]}
                      for item in sections["2_competencias_y_comportamientos"]["behaviors"]],
        "opportunity": {"declared_opens": sections["3_oportunidades_declaradas"]["declared"]["opens"],
                        "bank_opens": sections["3_oportunidades_declaradas"]["against_the_bank_case"]["opens"]},
        "courses": [{"id": item["id"], "ordered": item["ordered"], "minutes": item["minutes"],
                     "moved": item["moved"], "limitations": item["limitations"]}
                    for item in sections["4_trayectorias_alternativas"]["courses"]],
        "physiology": {"turns": sections["6_respuesta_fisiologica"]["turns"],
                       "contrast": sections["6_respuesta_fisiologica"]["contrast"],
                       "common_core": sections["6_respuesta_fisiologica"]["common_core"]},
        "evidence": [{"id": item["id"], "state": item["state"], "where": item["where"],
                      "pieces": item["pieces"], "context_pieces": item["context_pieces"]}
                     for item in sections["7_evidencia_capturada"]["behaviors"]],
        "silent": sections["7_evidencia_capturada"]["silent_variant"]["states"],
        "missing": built_package["missing"]["six"],
        "approvals": {key: value for key, value in
                      built_package["missing"]["two_framework_approvals"].items() if key != "note"},
    }
    canonical = json.dumps(measured, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False)
    return hashlib.sha256(canonical.encode("ascii")).hexdigest()


def packages(*, seed: int = e2e.SEED) -> list:
    return [package(item, seed=seed) for item in e2e.SETS]


# -- el documento --------------------------------------------------------------------------------------------
CASE_TITLE: dict = {
    "pulmonary_edema_58m": "Edema pulmonar agudo hipertensivo",
    "gi_bleed_57m": "Hemorragia digestiva alta con hipoperfusión",
}


def _moved_text(moved: Sequence[Mapping]) -> str:
    if not moved:
        return "nada se movió en la sala"
    out = []
    for item in moved:
        unit = FIELD_UNIT.get(item["field"], "") if not isinstance(item["to"], str) else ""
        out.append(f"{_label(FIELD_LABEL, item['field'], 'el campo')} {DIRECTION[item['direction']]} de "
                   f"{_value(item['from'])} a {_value(item['to'])}{unit}")
    return "; ".join(out)


def _ordered_text(classes: Sequence[str]) -> str:
    seen, out = set(), []
    for name in classes:
        if name in seen:
            continue
        seen.add(name)
        out.append(_label(CLASS_LABEL, name, "la clase de orden"))
    return ", ".join(out) if out else "nada"


def render(built_package: Mapping) -> str:
    """Una página por caso, en el lenguaje de la clínica. El detalle técnico no se intercala: va en el apéndice."""
    sections = dict(built_package["sections"])
    first = sections["1_presentacion_inicial"]
    second = sections["2_competencias_y_comportamientos"]
    third = sections["3_oportunidades_declaradas"]
    fourth = sections["4_trayectorias_alternativas"]
    fifth = sections["5_decisiones_que_ofrece_observar"]
    sixth = sections["6_respuesta_fisiologica"]
    seventh = sections["7_evidencia_capturada"]
    missing = dict(built_package["missing"])
    title = _label(CASE_TITLE, built_package["case_id"], "el caso")
    lines = [f"## {title}", ""]

    # 1
    room = "; ".join(_vital(item["field"], item["value"]) for item in first["room_on_arrival"])
    comorbid = f" Antecedente: {', '.join(first['comorbidities'])}." if first["comorbidities"] else ""
    lines += ["**1 · Presentación inicial.** " + first["presentation"] + comorbid
              + (f" Motivo, en sus palabras: «{first['chief_complaint'].rstrip('.')}»."
                 if first["chief_complaint"] else "")
              + f" Al llegar, la sala muestra {room}.", ""]

    # 2
    lines += [f"**2 · Competencia y comportamientos observables.** {second['competency']} · "
              f"«{second['label']}», que el currículo sitúa en el año {second['training_year']}. "
              f"{len(second['behaviors'])} comportamientos, en las palabras del currículo:", ""]
    for item in second["behaviors"]:
        where = " / ".join(item["where"])
        context = f" Al lado, y nunca como la conducta: {', '.join(item['context'])}." if item["context"] else ""
        lines.append(f"- «{item['behavior']}» — se vería en {where}.{context}")
    if second["gaps"]:
        lines.append(f"- Huecos declarados de esta competencia: {len(second['gaps'])}.")
    lines.append("")

    # 3
    lines += ["**3 · Oportunidad clínica declarada.** " + third["rationale"], "",
              "Lo que este encuentro puede mostrar de la competencia: " + third["observable_component"], "",
              ("La oportunidad está **propuesta y sin firmar**: "
               f"quien figura como revisor es «{third['declared']['who_signed']}». "
               "Leída así, la oportunidad **abre**. "
               "Leída contra la declaración que el caso del banco lleva de verdad —que declara "
               f"{', '.join(third['against_the_bank_case']['codes_the_case_declares'])} y nada para esta "
               "competencia—, **no abre**. " + third["what_separates_them"]), ""]

    # 4
    outside = fourth["ordered_outside_the_declared_actions"]
    extra = ("" if not outside else
             " Los cursos usan además " + _ordered_text(outside) + ", que el motor heredado ejecuta en esta "
             "familia aunque no estén entre las acciones definitivas que declara; la vía de desarrollo que "
             "gobernaría el vasopresor está cerrada (sección 6).")
    lines += [f"**4 · Trayectorias alternativas.** {len(fourth['courses'])} cursos, todos **jugados** sobre este "
              f"mismo arribo, con las acciones que esta familia ya modela "
              f"({_ordered_text(fourth['modelled_actions'])}).{extra}", "",
              "| Curso | Qué se ordenó | Minutos | Qué se movió en la sala |", "|---|---|---|---|"]
    for item in fourth["courses"]:
        mark = " *(el curso medido)*" if item["is_the_measured_chain"] else ""
        lines.append(f"| **{item['id']}**{mark} | {_ordered_text(item['ordered'])} | {item['minutes']} | "
                     f"{_moved_text(item['moved'])} |")
    lines += ["", f"Sólo el curso A lleva las palabras del residente; los otros {len(fourth['courses']) - 1} se "
              "jugaron para la respuesta fisiológica y no llevan ninguna. " + fourth["not_built"], ""]

    # 5
    lines += ["**5 · Decisiones que el caso ofrece la oportunidad de observar.**", "",
              "- Lo que el encuentro obliga a decidir: " + fifth["what_the_encounter_forces"],
              "- Lo que este encuentro puede mostrar de ello: " + fifth["what_this_encounter_can_show"], ""]
    for warning in fifth["warnings"]:
        lines.append(f"> {warning}")
    if fifth["pressure_without_flow_in_courses"]:
        lines += ["", "Medido sobre los cursos de la sección 4: la situación que esa frase describe —la presión "
                  "sube y ni la frecuencia cardíaca ni el relleno capilar la siguen— aparece en "
                  + ", ".join(f"el curso {name}" for name in fifth["pressure_without_flow_in_courses"])
                  + ". Dónde aparece es una medición; qué hacer en ella no sale de este paquete."]
    lines += ["", fifth["faculty_decision"], ""]

    # 6
    core = sixth["common_core"]
    lines += [f"**6 · Respuesta fisiológica.** La produce {sixth['engine']}."]
    for turn in sixth["turns"]:
        lines.append(f"- Del minuto {turn['from_minute']} al {turn['to_minute']}: {_moved_text(turn['moved'])}.")
    lines += ["",
              ("Que la respuesta venga de la decisión y no esté escrita se mide con el curso B: el mismo arribo, "
               f"los mismos minutos y otra decisión dan {len(sixth['contrast']['fields'])} lecturas distintas "
               f"({', '.join(_label(FIELD_LABEL, name, 'el campo') for name in sixth['contrast']['fields'])})."),
              "",
              ("**No es la fisiología del núcleo común.** " + (
                  "A esta familia no se le hace esa pregunta: la vía de desarrollo del núcleo común sólo alcanza "
                  "los dos casos de hemorragia digestiva."
                  if core.get("not_asked") else _core_sentence(core))), ""]

    # 7
    lines += ["**7 · Evidencia capturada.** Lo que el registro de ese encuentro conserva:", ""]
    for item in seventh["behaviors"]:
        where = f" en {', '.join(item['where'])}" if item["where"] else ""
        context = (f"; y {item['context_pieces']} de lo que la sala le mostraba, al lado y nunca como su conducta"
                   if item["context_pieces"] else "")
        lines.append(f"- {item['id']}: {item['says']}{where} ({item['pieces']} piezas){context}.")
        if item["example"]:
            lines.append(f"  Por ejemplo, en sus palabras: «{item['example']}»")
    lines += ["",
              ("Jugado el mismo curso con el residente en silencio, "
               f"{seventh['silent_variant']['states']['OBSERVED']} de los comportamientos sigue conservando "
               "evidencia —el que se ve en las órdenes— y "
               f"{seventh['silent_variant']['states']['NOT_OBSERVED_DESPITE_AN_OPPORTUNITY']} pasan a «el "
               "encuentro ofreció la ocasión y el registro no guarda nada ahí». "
               + seventh["silent_variant"]["what_it_shows"]), ""]

    # lo que falta
    return "\n".join(lines).rstrip() + "\n"


def render_missing(built_packages: Sequence[Mapping]) -> str:
    """Las seis faltas, una vez. Son las mismas para los dos casos porque ninguna es de un caso en particular."""
    every = [dict(item["missing"]) for item in built_packages]
    if len({tuple(item["six"]) for item in every}) != 1:
        raise PackageError("los casos no comparten las mismas faltas: esta sección tendría que ir por caso")
    missing = every[0]
    approvals = dict(missing["two_framework_approvals"])
    granted = ("concedida", "no concedida")
    lines = ["## Qué les falta a los dos casos para usarse con residentes", "",
             "Nombrado y medido, no supuesto. Son las mismas para los dos, porque ninguna de las seis es de un "
             "caso en particular, y ninguna se sigue de otra:", ""]
    for code in missing["six"]:
        said = _label(MISSING_LABEL, code, "la falta")
        if code == "THE_TWO_FRAMEWORK_APPROVALS":
            said += (" Hoy no está concedida ninguna de las dos."
                     if not (approvals["may_be_read_formatively"] or approvals["may_assess_competence"]) else
                     f" Hoy, la lectura formativa {granted[not approvals['may_be_read_formatively']]} y el "
                     f"instrumento de evaluación {granted[not approvals['may_assess_competence']]}.")
        lines.append(f"- {said}")
    lines += ["", "Y, sobre la sección 6 de cada página: la respuesta fisiológica es la del motor heredado, no la "
              f"del núcleo común (`{missing['physiology_from_the_common_core']}`).", ""]
    return "\n".join(lines).rstrip() + "\n"


#: Dónde vive el documento publicado. Una prueba compara sus bytes con los de `render_all()`.
DOCUMENT = "docs/PHASE3_FACULTY_CASE_PACKAGE.md"

HEADER = """# Paquete de revisión docente · dos casos orientados a competencias

**Qué es.** Una página por caso para que puedas leerla de una vez y decidir. Son los dos casos cuya cadena entera
—competencia, comportamiento observable, oportunidad clínica, decisión del residente, respuesta fisiológica,
Management Trace y retroalimentación— ya quedó medida (`docs/PHASE3_COMPETENCY_E2E_CHAIN.md`, filas FD-E2E-01 a
FD-E2E-13). **No hay aquí ninguna pieza nueva de fisiología ni de currículo.**

**Qué no es.** No es una pantalla: nada de lo que dice se le muestra a un residente ni a nadie dentro de la
aplicación. No aprueba ningún marco, no declara ninguna oportunidad, no firma nada, no puntúa nada y no dice de
ninguna conducta que estuviera bien o mal. Donde cada página dice qué conservó el registro, es una lectura de lo
que ese registro puede sostener: no hay en ella ningún puntaje ni nivel.

**Derivado, no escrito a mano.** Cada cifra sale de la medición que la produce. Si una medición cambia, este
documento cambia con ella o una prueba falla en voz alta: `test_phase3_faculty_case_package.py` compara sus bytes
con los que genera `test_faculty_case_package.render_all()` y fija la huella de lo medido. El detalle técnico no
se intercala: está en el apéndice.

**Lo que el caso y el paciente dicen se cita tal como está guardado**, sin traducir, que es la misma regla que
sigue la pantalla del registro determinista.

---
"""

APPENDIX = """---

## Apéndice técnico

Para quien quiera comprobar una cifra. Nada de esto hace falta para leer las dos páginas de arriba.

- **De dónde sale cada sección.** La competencia y sus comportamientos, de `curricular_registry` y
  `curricular_behaviors`; la oportunidad, de `evaluation_basis.freeze` y `observation_opportunities.resolve`; la
  decisión del residente, del lector congelado, `order_pipeline` y el libro de órdenes; la respuesta fisiológica,
  de `family_engine` a través de `pilot_acceptance.Encounter`; el registro, de `clinical_trace.read` sin perfil; la
  evidencia, de `curricular_behaviors.read`. Ninguno se reimplementa en este paquete.
- **Las trayectorias.** Se juegan con `test_faculty_case_package.COURSES`, con la semilla fija {seed}. Las clases
  de orden de los cinco cursos son las que la familia declara en `engine.definitive_actions`, más la reevaluación.
- **Lo que el paquete NO lee del caso.** {not_read}. Son campos autorados del propio caso; ponerlos al lado de
  «las decisiones que el caso ofrece observar» es la confusión que este paquete existe para no cometer.
- **Dónde está cada afirmación medida.** `docs/PHASE3_COMPETENCY_E2E_CHAIN.md` §3 (la cadena, eslabón por eslabón),
  §4 (los catorce controles negativos) y §5 (los tres hallazgos materiales).
- **Deuda abierta que este paquete nombra.** `TD-204` (la lectura del tiempo), `TD-205` (los textos en español sin
  aprobar), `TD-206` (la fisiología del núcleo común), `TD-207` (la firma docente de la oportunidad).
- **Huella de lo medido**, para que un cambio de medición no pase inadvertido:

{fingerprints}

**Sin:** fisiología nueva, parámetro elegido o calibrado, cambios en `clinical_core/`, el lector, los baselines,
`validation/` ni ningún registro sellado de `docs/revision/`; sin ampliar ninguna autoridad; sin aprobar ningún
marco; sin declarar ninguna oportunidad; sin firmar nada; sin generar casos ni añadirlos al banco; sin IA; sin
puntaje, ranking ni tabla de posiciones; sin iniciar el piloto.
"""


def render_all(*, seed: int = e2e.SEED) -> str:
    """El documento entero: la cabecera, una página por caso y el apéndice técnico."""
    built = packages(seed=seed)
    body = "\n\n".join(render(item) for item in built) + "\n\n" + render_missing(built)
    fingerprints = "\n".join(f"  - `{item['set_id']}` → `{measurement_fingerprint(item)}`" for item in built)
    appendix = APPENDIX.format(seed=seed, not_read=", ".join(f"`{name}`" for name in NOT_READ_FROM_THE_CASE),
                               fingerprints=fingerprints)
    return f"{HEADER}\n{body}\n\n{appendix}"


def write_document(root=None) -> str:
    """Escribe el documento publicado. Herramienta: ninguna prueba la llama para comprobar nada."""
    import pathlib
    root = pathlib.Path(root or pathlib.Path(__file__).resolve().parent)
    path = root / DOCUMENT
    text = render_all()
    path.write_text(text, encoding="utf-8")
    return str(path)


if __name__ == "__main__":                                   # pragma: no cover - el punto de entrada de la herramienta
    print(write_document())
