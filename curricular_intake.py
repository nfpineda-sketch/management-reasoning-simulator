"""La entrada de un currículo oficial verificado, como DATOS y no como código.

El problema que resuelve. Declarar una especialidad nueva ya costaba «una declaración» (FD-CT-23), pero esa
declaración era **código**: `curricular_registry.internal_hospital_medicine()` trae hoy una muestra provisional
escrita a mano, y convertirla en una fuente verificada exigía editar un módulo. Quien verifica un documento oficial
no es quien edita módulos. Así que la verificación entra por donde corresponde: un archivo de datos que la persona
que abrió el PDF llena, y que este módulo **acepta o rechaza, nunca completa**.

LA PUERTA, y es lo único que importa de aquí. Un documento no se verifica a sí mismo:

    1 · están los ocho campos que `curricular_program.declare_document` exige;
    2 · ninguno de los tres campos de la verificación —quién, cuándo y la convención de páginas— es un **marcador
        de posición**: «(a completar)», «nadie», «pendiente», «TBD», «no verificado» y las demás formas que este
        repositorio ya usa para decir «todavía no» se rechazan POR TEXTO, no por buena voluntad;
    3 · `verified_on` es una fecha ISO y no está en el futuro;
    4 · cada competencia trae su código, su etiqueta, dónde está en el documento y al menos un comportamiento
        observable **con las palabras del documento** y su propia localización.

Una entrada que no pasa la puerta **no se corrige**: se rechaza con el motivo, y la especialidad sigue sin fuente.
Una entrada que se declara a sí misma provisional (`document_state: PROVISIONAL`) se acepta con los marcadores de
posición puestos, y entonces **no puede leer la evidencia de ningún encuentro**, que es la regla que ya rige.

LO QUE NUNCA HACE. No escribe nada, no verifica nada, no aprueba ninguna competencia como criterio de evaluación,
no reemplaza un programa que el repositorio ya declara verificado, y no genera ningún caso. Leer una entrada no
deja rastro: es una lectura.
"""
from __future__ import annotations

import datetime
import json
import os
import pathlib
from typing import Any, Mapping

import curricular_program as cp

#: Dónde viven las entradas. Un directorio que no existe no es un error: significa que nadie ha entregado una.
INTAKE_DIR = "curricular_intake"

#: La variable que mueve el directorio, para una revisión docente que trabaje sobre una copia.
INTAKE_DIR_ENV = "MRS_CURRICULAR_INTAKE_DIR"

#: Los tres campos que una persona, y sólo una persona, puede llenar.
VERIFICATION_FIELDS = ("verified_by", "verified_on", "page_convention")

#: Las formas con que este repositorio dice «todavía no». Se comparan sobre el texto en minúsculas, sin acentos de
#: por medio: lo que se busca es la intención de dejarlo en blanco, no una ortografía.
PLACEHOLDERS = ("to be supplied", "to be completed", "a completar", "por completar", "nobody", "nadie",
                "not verified", "no verificado", "sin verificar", "pending", "pendiente", "tbd", "n/a", "na",
                "none", "ninguno", "ninguna", "unknown", "desconocido", "sample", "muestra", "placeholder",
                "xxx", "...", "…", "?")

VERIFIED = "VERIFIED_AGAINST_THE_OFFICIAL_DOCUMENT"
PROVISIONAL = "PROVISIONAL_SAMPLE_NOT_AN_OFFICIAL_CURRICULUM"


class IntakeError(ValueError):
    """Una entrada que esta puerta no deja pasar. Nunca se corrige: se rechaza con el motivo."""


def directory() -> pathlib.Path:
    """El directorio de entradas, como el entorno lo declare."""
    return pathlib.Path(os.environ.get(INTAKE_DIR_ENV) or INTAKE_DIR)


def _is_a_placeholder(value: Any) -> bool:
    """Si este texto es una de las formas en que este repositorio dice «todavía no»."""
    text = str(value or "").strip().lower()
    if not text:
        return True
    limpio = text.strip("()[]{}«»\"' .·-–—")
    if not limpio:
        return True
    if limpio in PLACEHOLDERS:
        return True
    return any(marca in text for marca in PLACEHOLDERS if len(marca) > 3)


def _a_date(value: Any) -> datetime.date:
    """``verified_on`` como fecha ISO, y nunca en el futuro: nadie verificó mañana."""
    try:
        when = datetime.date.fromisoformat(str(value).strip())
    except (TypeError, ValueError):
        raise IntakeError(f"verified_on is an ISO date (YYYY-MM-DD): {value!r} is not one")
    if when > datetime.date.today():
        raise IntakeError(f"verified_on is in the future: nobody verified a document on {when.isoformat()}")
    return when


def check(declaration: Mapping) -> str:
    """La puerta. Devuelve el estado del documento, o levanta con el motivo exacto. No cambia nada."""
    if not isinstance(declaration, Mapping):
        raise IntakeError("an intake is one object with program_id, document and competencies")
    program_id = str(declaration.get("program_id") or "").strip()
    if not program_id or _is_a_placeholder(program_id):
        raise IntakeError("an intake names the programme it declares")
    document = declaration.get("document")
    if not isinstance(document, Mapping):
        raise IntakeError(f"{program_id}: an intake carries the official document's eight declared fields")
    missing = [name for name in cp.DOCUMENT_FIELDS if not str(document.get(name) or "").strip()]
    if missing:
        raise IntakeError(f"{program_id}: the document needs {', '.join(missing)}")
    wanted = str(declaration.get("document_state") or VERIFIED).strip()
    if wanted not in (VERIFIED, PROVISIONAL):
        raise IntakeError(f"{program_id}: document_state is {VERIFIED} or {PROVISIONAL}, not {wanted!r}")
    competencies = declaration.get("competencies")
    if not isinstance(competencies, (list, tuple)) or not competencies:
        raise IntakeError(f"{program_id}: an intake declares at least one competency")
    if wanted == PROVISIONAL:
        return PROVISIONAL
    # Lo único que una persona puede llenar, y lo único que esta puerta mira de verdad.
    puestos = [name for name in VERIFICATION_FIELDS if _is_a_placeholder(document.get(name))]
    if puestos:
        raise IntakeError(f"{program_id}: {', '.join(puestos)} still reads as a placeholder, so this document is "
                          f"NOT verified. Declare it {PROVISIONAL} or have someone verify it.")
    _a_date(document["verified_on"])
    return VERIFIED


def declare(declaration: Mapping) -> dict:
    """Una entrada que pasó la puerta, construida por el MISMO flujo de seis etapas que todo lo demás."""
    state = check(declaration)
    document = cp.declare_document(**{name: declaration["document"][name] for name in cp.DOCUMENT_FIELDS})
    competencies = []
    for item in declaration["competencies"]:
        item = dict(item or {})
        competency = cp.declare_competency(item.get("code"), item.get("label"), item.get("locator"),
                                           item.get("behaviors") or ())
        # 2026-12-29 (punto 7 del mandato): la entrada transporta, si quien la llenó lo declaró, QUÉ OBSERVABLE
        # tendría que moverse para que esta competencia pueda ejercitarse, y por qué. Es la única procedencia que
        # habla por el documento oficial (`curricular_chain.physiology_capability.COMPETENCY_DECLARATION`). No se
        # completa, no se infiere del texto del comportamiento y su ausencia es `NOT_DECLARED`, que es una respuesta.
        observables = tuple(str(name).strip() for name in (item.get("observables") or ()) if str(name).strip())
        competencies.append({**competency, "training_year": item.get("training_year"),
                             "observables": observables,
                             "observables_why": str(item.get("observables_why") or "").strip()})
    program = cp.build(document, competencies)
    levels = sorted({item["training_year"] for item in competencies if item.get("training_year") is not None},
                    key=str)
    return {**program, "program_id": str(declaration["program_id"]).strip(), "document_state": state,
            "documents": {}, "training_levels": levels, "role": "intake",
            "intake": {"source": "a declaration file a person filled in, read and never written by this module",
                       "verification": {name: document[name] for name in VERIFICATION_FIELDS},
                       "what_it_is_not": ("Passing this gate does not approve these competencies as assessment "
                                          "criteria and does not make the simulator able to observe them.")}}


def load(path: Any) -> dict:
    """Una entrada desde su archivo. El archivo es datos: se lee, nunca se ejecuta."""
    path = pathlib.Path(path)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise IntakeError(f"{path}: there is no intake there")
    except json.JSONDecodeError as error:
        raise IntakeError(f"{path}: an intake is one JSON object ({error})")
    return {**declare(data), "intake_path": path.name}


def declared() -> dict:
    """Cada entrada del directorio, por programa, y cada rechazo con su motivo. Nunca completa una entrada.

    Un directorio ausente devuelve los dos mapas vacíos: nadie entregó nada, que no es lo mismo que un error.
    """
    carpeta = directory()
    programs: dict = {}
    refused: dict = {}
    if not carpeta.is_dir():
        return {"directory": str(carpeta), "exists": False, "programs": programs, "refused": refused}
    for archivo in sorted(carpeta.glob("*.json")):
        try:
            program = load(archivo)
        except (IntakeError, cp.ProgramError) as error:
            refused[archivo.name] = str(error)
            continue
        if program["program_id"] in programs:
            refused[archivo.name] = (f"{program['program_id']} is already declared by "
                                     f"{programs[program['program_id']]['intake_path']}: one file a programme")
            continue
        programs[program["program_id"]] = program
    return {"directory": str(carpeta), "exists": True, "programs": programs, "refused": refused}
