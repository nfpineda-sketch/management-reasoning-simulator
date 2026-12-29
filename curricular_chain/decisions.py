"""La decisión docente de ALCANCE DE USO, como datos y no como código.

*[2026-12-29, punto 7 del mandato: «Quiero que agregar una especialidad sea principalmente un proceso de
incorporación curricular y diseño de casos, **no la construcción de una nueva aplicación**.»]*

EL PROBLEMA QUE CIERRA, medido y no supuesto. Desde el 2026-12-28 declarar una especialidad cuesta **un archivo de
datos**: `curricular_intake` acepta la declaración que llenó quien abrió el documento y `curricular_registry.programs`
la sirve, sin tocar un módulo. Pero con eso la especialidad nueva llega hasta la lectura y **no** hasta el diseño de
casos: `curricular_chain.candidates` exige `may_be_used_for_synthetic_cases`, que exige una decisión docente de
alcance de uso, y esa decisión vivía **sólo** en el diccionario `FACULTY_USE_DECISIONS` de `curricular_registry.py`.
Es decir: para que una especialidad pudiera generar un caso candidato había que **editar un módulo**, y quien toma
una decisión docente no es quien edita módulos. Mismo defecto que `TD-526` ya corrigió para la declaración, un paso
más allá en la cadena.

LA PUERTA, que es lo único que importa de aquí. Un archivo no se concede a sí mismo nada:

    1 · están los cinco campos que una decisión docente exige (`DECISION_FIELDS`), los mismos que exigen la escalera
        de seis etapas y `curricular_registry.APPROVAL_DECISION_FIELDS`, porque es el mismo acto: una persona, en una
        fecha, decidiendo una cosa sobre un programa;
    2 · ninguno de ellos es un **marcador de posición**, con la misma regla por texto que ya aplica la entrada
        curricular (`curricular_intake.PLACEHOLDERS`): una sola regla, en un solo sitio;
    3 · `decided_on` es una fecha ISO y no está en el futuro;
    4 · `scope` **nombra al programa** del que habla, y una decisión copiada de otro no concede nada aquí;
    5 · `grants` es **exactamente** el alcance de desarrollo (`DEVELOPMENT_FORMATIVE_USE`) y nada más;
    6 · la decisión trae sus palabras (`as_worded`) y su audiencia (`audience`).

LO QUE ESTA RUTA **NO PUEDE** CONCEDER, por construcción y con su motivo escrito. Un archivo que pida uno de los
tres niveles de aprobación —leer formativamente, evaluar competencia— o una de las seis etapas de la escalera se
**rechaza por nombre**, no se ignora en silencio. El alcance de uso no es un cuarto nivel ni un grado de los tres:
contesta «¿qué trabajo puede hacerse con este marco?», y la respuesta más alta que esta puerta deja pasar es
trabajo de **desarrollo** —casos sintéticos candidatos y demostraciones docentes— que no llega a ningún residente.
Un nivel de aprobación y una etapa siguen concediéndose sólo donde ya se concedían, y hoy no hay ninguno concedido.

LO QUE NO HACE. No escribe nada, no concede nada por omisión, no aprueba ningún marco, no abre ninguna etapa, no
verifica ningún documento y no genera ningún caso. **El directorio de decisiones está vacío**: leer este módulo hoy
devuelve cero decisiones, y un directorio ausente no es un error — significa que nadie ha entregado una.
"""

from __future__ import annotations

import datetime
import json
import os
import pathlib
from typing import Any, Mapping

import curricular_intake as ci

VERSION = "CURR7-DECISIONS-1"

#: Dónde viven las decisiones de alcance de uso. Un directorio que no existe significa que nadie entregó una.
DECISION_DIR = "curricular_decisions"

#: La variable que mueve el directorio, para una revisión docente que trabaje sobre una copia.
DECISION_DIR_ENV = "MRS_CURRICULAR_DECISION_DIR"

#: Los cinco campos de una decisión docente. Son los mismos que `curricular_registry.APPROVAL_DECISION_FIELDS` y los
#: de la escalera de seis etapas, salvo que allí el cuarto se llama `stage`: una prueba mide esa correspondencia en
#: vez de confiar en este comentario.
DECISION_FIELDS = ("decision_id", "decided_on", "decided_by", "scope", "grants")

#: Y lo que además tiene que traer, porque una decisión sin sus palabras ni su audiencia no se puede releer.
REQUIRED_BESIDES = ("as_worded", "audience")

#: El único alcance que esta ruta puede conceder. Escrito aquí y comprobado contra `curricular_registry.USE_SCOPES`.
DEVELOPMENT_FORMATIVE_USE = ("AUTHORIZED_FOR_DEVELOPMENT_FORMATIVE_USE_SYNTHETIC_CASES_AND_FACULTY_DEMONSTRATIONS")
GRANTABLE_HERE = (DEVELOPMENT_FORMATIVE_USE,)

#: Lo que un archivo **no puede** conceder, por nombre. Los tres niveles de aprobación y las seis etapas, escritos
#: para que el rechazo diga cuál se pidió en vez de limitarse a «no».
NEVER_GRANTABLE_HERE = (
    "APPROVED_AS_A_FORMATIVE_READING_FRAMEWORK",
    "APPROVED_AS_AN_INSTRUMENT_OF_COMPETENCE_ASSESSMENT",
    "S1_TECHNICAL_BINDING_OF_COMPETENCIES",
    "S2_FACULTY_DECLARATION_OF_CLINICAL_OPPORTUNITIES",
    "S3_CURRICULAR_REVIEW",
    "S4_FORMATIVE_USE",
    "S5_EDUCATIONAL_VALIDATION",
    "S6_USE_AS_AN_INSTRUMENT_OF_COMPETENCE_ASSESSMENT",
)

WHY_NOT_GRANTABLE_HERE = ("un nivel de aprobación y una etapa de la escalera se conceden donde ya se concedían, con "
                          "la evidencia que cada uno exige; esta ruta sólo registra el alcance de uso de desarrollo, "
                          "que no llega a ningún residente")


class DecisionError(ValueError):
    """Una decisión que esta puerta no deja pasar. Nunca se corrige: se rechaza con el motivo."""


def directory() -> pathlib.Path:
    """El directorio de decisiones, como el entorno lo declare."""
    return pathlib.Path(os.environ.get(DECISION_DIR_ENV) or DECISION_DIR)


def _a_date(value: Any) -> datetime.date:
    """``decided_on`` como fecha ISO, y nunca en el futuro: nadie decidió mañana."""
    try:
        when = datetime.date.fromisoformat(str(value).strip())
    except (TypeError, ValueError):
        raise DecisionError(f"decided_on is an ISO date (YYYY-MM-DD): {value!r} is not one")
    if when > datetime.date.today():
        raise DecisionError(f"decided_on is in the future: nobody decided anything on {when.isoformat()}")
    return when


def check(declaration: Mapping, *, program_id: str | None = None) -> dict:
    """La puerta. Devuelve la decisión tal como quedaría, o levanta con el motivo exacto. No cambia nada."""
    if not isinstance(declaration, Mapping):
        raise DecisionError(f"a decision is one object with {', '.join(DECISION_FIELDS)}")
    missing = [name for name in DECISION_FIELDS + REQUIRED_BESIDES
               if not str(declaration.get(name) or "").strip()]
    if missing:
        raise DecisionError(f"a faculty decision needs {', '.join(missing)}")
    # La misma regla de marcadores de posición que la entrada curricular, importada y no reescrita.
    puestos = [name for name in DECISION_FIELDS if ci._is_a_placeholder(declaration.get(name))]
    if puestos:
        raise DecisionError(f"{', '.join(puestos)} still reads as a placeholder, so nobody decided this")
    _a_date(declaration["decided_on"])
    grants = str(declaration["grants"]).strip()
    if grants in NEVER_GRANTABLE_HERE:
        raise DecisionError(f"{grants} cannot be granted by a decision file: {WHY_NOT_GRANTABLE_HERE}")
    if grants not in GRANTABLE_HERE:
        raise DecisionError(f"grants is {DEVELOPMENT_FORMATIVE_USE}, not {grants!r}")
    scope = str(declaration["scope"]).strip()
    if program_id is not None and scope != str(program_id).strip():
        raise DecisionError(f"this decision's scope names {scope}, not {program_id}: a decision copied from "
                            f"elsewhere grants nothing here")
    return {**{name: str(declaration[name]).strip() for name in DECISION_FIELDS},
            **{name: declaration[name] for name in REQUIRED_BESIDES},
            "does_not_grant": tuple(declaration.get("does_not_grant") or NEVER_GRANTABLE_HERE[:2]),
            "what_it_is_not": str(declaration.get("what_it_is_not") or WHY_NOT_GRANTABLE_HERE),
            "source": "a decision file a person filled in, read and never written by this module",
            "version": VERSION}


def load(path: Any) -> dict:
    """Una decisión desde su archivo. El archivo es datos: se lee, nunca se ejecuta."""
    path = pathlib.Path(path)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise DecisionError(f"{path}: there is no decision there")
    except json.JSONDecodeError as error:
        raise DecisionError(f"{path}: a decision is one JSON object ({error})")
    return {**check(data), "decision_path": path.name}


def declared() -> dict:
    """Cada decisión del directorio, por programa, y cada rechazo con su motivo. Nunca completa una decisión.

    Un directorio ausente devuelve los dos mapas vacíos: nadie entregó nada, que no es lo mismo que un error.
    """
    carpeta = directory()
    decisions: dict = {}
    refused: dict = {}
    if not carpeta.is_dir():
        return {"directory": str(carpeta), "exists": False, "decisions": decisions, "refused": refused}
    for archivo in sorted(carpeta.glob("*.json")):
        try:
            decision = load(archivo)
        except DecisionError as error:
            refused[archivo.name] = str(error)
            continue
        if decision["scope"] in decisions:
            refused[archivo.name] = (f"{decision['scope']} already has a decision from "
                                     f"{decisions[decision['scope']]['decision_path']}: one file a programme")
            continue
        decisions[decision["scope"]] = decision
    return {"directory": str(carpeta), "exists": True, "decisions": decisions, "refused": refused}


def decision_for(program_id: str) -> dict | None:
    """La decisión que el directorio declara para este programa, o None. No concede nada por omisión."""
    return declared()["decisions"].get(str(program_id or "").strip()) or None


def what_this_does_not_do() -> tuple:
    return ("no concede ningún nivel de aprobación: los tres se rechazan por nombre",
            "no abre ninguna etapa de la escalera de seis: las seis se rechazan por nombre",
            "no verifica ningún documento oficial ni completa una verificación",
            "no escribe ningún archivo, y leer una decisión no deja rastro",
            "no genera ningún caso ni declara ninguna oportunidad",
            "no alcanza a ningún residente: el alcance de desarrollo es trabajo de desarrollo")
