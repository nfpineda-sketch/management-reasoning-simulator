"""El puente entre una competencia y la MATRIZ DE CAPACIDADES FISIOLÓGICAS, para cualquier especialidad.

*[2026-12-29, punto 7 del mandato: «Vincula ese proceso con la matriz de capacidades fisiológicas para identificar
qué casos pueden construirse con los mecanismos existentes y cuáles necesitan capacidades nuevas.»]*

QUÉ FALTABA. El puente ya existía y servía a **una** especialidad: `test_curricular_physiology_matrix_analysis`
declara, para las once competencias de Urgencia, qué observable tiene que moverse para que cada una pueda
ejercitarse, y lo cruza con lo que los escritores certificados mueven, familia por familia. Esa tabla está escrita
con los códigos de Urgencia, así que la competencia de otra especialidad **no tenía puente**: ni «se puede», ni «no
se puede», ni «falta un mecanismo» — nada. Esta capa generaliza el puente sin reescribir la tabla.

LA REGLA, y es la que impide inventar currículo. Lo que una competencia necesita que se mueva **se declara**, con su
procedencia, y jamás se infiere de su texto:

* `COMPETENCY_DECLARATION` — lo declara la propia declaración de la competencia, en el campo `observables` que la
  entrada curricular transporta. Lo llena quien abrió el documento oficial.
* `REPOSITORY_DECLARATION` — lo declara una tabla que **este repositorio publicó** y alguien puede leer, como la de
  Urgencia. No es lo que dice el documento: es lo que este repositorio dedujo del enunciado, y se nombra así.
* `NOT_DECLARED` — **nadie lo ha dicho**, y entonces la respuesta es que nadie lo ha dicho. No es «bloqueada», no es
  una entrada del roadmap fisiológico y no es un cero: es la ausencia de una declaración, que es un hueco curricular
  y no un hueco de fisiología.

LA MEDICIÓN SE INYECTA, Y NO SE IMPORTA. Qué observables mueve de verdad cada familia lo mide un arnés de análisis
que recorre el núcleo común en sombra. Importarlo desde aquí volvería a abrir el camino que `TD-446` cerró —la
aplicación alcanzando `clinical_core` a través de módulos de prueba—, así que este módulo **no importa ningún
módulo de prueba y nada que llegue al núcleo**: recibe la medición como argumento, y sin ella contesta
`NOT_MEASURED`, nunca una suposición.

LO QUE NO HACE. No declara el requisito de ninguna competencia, no elige ningún parámetro, no propone ninguna
ecuación, no genera ningún caso, no aprueba ningún marco y no juzga a nadie. Que un observable se mueva no dice que
se mueva **bien**: eso es validación clínica, que no existe.
"""

from __future__ import annotations

from typing import Iterable, Mapping, Sequence

VERSION = "CURR7-PHYSIOLOGY-CAPABILITY-1"

#: De dónde sale el requisito de una competencia. Las tres son distintas y la diferencia importa.
COMPETENCY_DECLARATION = "DECLARED_BY_THE_COMPETENCY_ITSELF_IN_ITS_INTAKE"
REPOSITORY_DECLARATION = "DECLARED_BY_A_TABLE_THIS_REPOSITORY_PUBLISHED_NOT_BY_THE_DOCUMENT"
NOT_DECLARED = "NOT_DECLARED_BY_ANYBODY"
SOURCES = (COMPETENCY_DECLARATION, REPOSITORY_DECLARATION, NOT_DECLARED)

SOURCE_MEANING = {
    COMPETENCY_DECLARATION: ("Lo declaró quien llenó la entrada curricular de esta competencia, que es quien abrió "
                             "el documento oficial. Es la única procedencia que habla por el documento."),
    REPOSITORY_DECLARATION: ("Lo declara una tabla publicada de este repositorio, deducida del enunciado de la "
                             "competencia. No es lo que el documento dice, y se nombra así para que nadie lo lea "
                             "como si lo fuera."),
    NOT_DECLARED: ("Nadie ha dicho qué tendría que moverse para que esta competencia pueda ejercitarse. No es un "
                   "mecanismo que falte: es una declaración que falta, y la pone una persona."),
}

#: Los veredictos. Ninguno es un juicio sobre un residente ni sobre un caso.
EXERCISABLE = "EXERCISABLE_WITH_THE_MECHANISMS_THAT_ALREADY_EXIST"
NEEDS_CAPABILITY = "NEEDS_A_PHYSIOLOGICAL_CAPABILITY_THAT_DOES_NOT_EXIST_HERE"
NOT_MEASURED = "NOT_MEASURED_NO_MEASUREMENT_OF_WHAT_MOVES_WAS_SUPPLIED"
VERDICTS = (EXERCISABLE, NEEDS_CAPABILITY, NOT_DECLARED, NOT_MEASURED)

VERDICT_MEANING = {
    EXERCISABLE: ("Cada observable que esta competencia necesita lo mueve algún escritor certificado en esta "
                  "familia. El caso **podría** construirse con lo que hay; si vale la pena construirlo, y si lo "
                  "que se mueve es clínicamente correcto, lo decide una persona."),
    NEEDS_CAPABILITY: ("Al menos un observable que esta competencia necesita no lo mueve nadie en esta familia, "
                       "así que el razonamiento que la competencia pide no tendría de qué agarrarse. Es una "
                       "entrada del roadmap fisiológico: nombra la necesidad y no elige cómo se cubre."),
    NOT_DECLARED: SOURCE_MEANING[NOT_DECLARED],
    NOT_MEASURED: ("No se entregó la medición de qué mueve esta familia. Sin ella no hay respuesta, y esta capa "
                   "no la inventa."),
}

#: Lo que un veredicto NUNCA dice, escrito donde se lee el veredicto.
NOT_A_JUDGMENT = ("ningún veredicto de esta capa juzga a un residente, puntúa un caso ni valida fisiología: dice "
                  "qué podría ejercitarse con lo que el simulador ya mueve, y nombra lo que falta")


class CapabilityError(ValueError):
    """Un puente que no se puede construir con lo que se entregó."""


def _competencies(program: Mapping) -> dict:
    return {str(item.get("code")): dict(item) for item in dict(program or {}).get("competencies") or ()}


def required_observables(program: Mapping, competency_code: str, *,
                         published: Mapping | None = None) -> dict:
    """Qué tiene que moverse para que esta competencia pueda ejercitarse, y **quién lo dijo**.

    ``published`` es una tabla que este repositorio publicó, por código de competencia, con sus observables y su
    razón. Se consulta **después** de la declaración de la competencia: lo que dijo quien abrió el documento manda
    sobre lo que este repositorio dedujo.
    """
    found = _competencies(program)
    if competency_code not in found:
        raise CapabilityError(f"{competency_code!r} is not a competency of "
                              f"{dict(program or {}).get('program_id')}: {sorted(found)}")
    competency = found[competency_code]
    declared = tuple(str(name).strip() for name in (competency.get("observables") or ()) if str(name).strip())
    if declared:
        return {"competency": competency_code, "observables": declared, "source": COMPETENCY_DECLARATION,
                "why": str(competency.get("observables_why") or "").strip() or
                       "la entrada curricular lo declara y no da una razón escrita",
                "meaning": SOURCE_MEANING[COMPETENCY_DECLARATION]}
    said = dict(dict(published or {}).get(competency_code) or {})
    observables = tuple(str(name).strip() for name in (said.get("observables") or ()) if str(name).strip())
    if observables:
        return {"competency": competency_code, "observables": observables, "source": REPOSITORY_DECLARATION,
                "why": str(said.get("why") or "").strip() or "la tabla publicada no da una razón escrita",
                "meaning": SOURCE_MEANING[REPOSITORY_DECLARATION]}
    return {"competency": competency_code, "observables": (), "source": NOT_DECLARED,
            "why": SOURCE_MEANING[NOT_DECLARED], "meaning": SOURCE_MEANING[NOT_DECLARED]}


def verdict(requirement: Mapping, *, moves: Iterable | None = None, family: str = "") -> dict:
    """El veredicto de UNA competencia en UNA familia, con la medición que se le entregó.

    ``moves`` son los observables que esa familia mueve de verdad, medidos fuera y entregados aquí. ``None`` --que
    no es lo mismo que un conjunto vacío-- significa que nadie midió, y entonces el veredicto es `NOT_MEASURED`.
    """
    requirement = dict(requirement or {})
    needed = tuple(requirement.get("observables") or ())
    base = {"competency": requirement.get("competency"), "family": family or None,
            "needs": needed, "declared_by": requirement.get("source"), "why": requirement.get("why"),
            "not_a_judgment": NOT_A_JUDGMENT, "version": VERSION}
    if requirement.get("source") == NOT_DECLARED or not needed:
        return {**base, "verdict": NOT_DECLARED, "meaning": VERDICT_MEANING[NOT_DECLARED],
                "no_writer_moves": (), "covered": ()}
    if moves is None:
        return {**base, "verdict": NOT_MEASURED, "meaning": VERDICT_MEANING[NOT_MEASURED],
                "no_writer_moves": (), "covered": ()}
    moved = {str(name) for name in moves}
    missing = tuple(sorted(name for name in needed if name not in moved))
    covered = tuple(sorted(name for name in needed if name in moved))
    state = EXERCISABLE if not missing else NEEDS_CAPABILITY
    return {**base, "verdict": state, "meaning": VERDICT_MEANING[state],
            "no_writer_moves": missing, "covered": covered}


def roadmap_entry(said: Mapping) -> dict | None:
    """La entrada del roadmap fisiológico de un veredicto, o None si no hay necesidad que nombrar.

    Nombra la necesidad y nada más. Elegir cómo se mueve un observable es una decisión clínica, y `NOT_DECLARED` no
    genera entrada: lo que falta ahí es una declaración curricular, no un mecanismo.
    """
    said = dict(said or {})
    if said.get("verdict") != NEEDS_CAPABILITY:
        return None
    missing = tuple(said.get("no_writer_moves") or ())
    return {"kind": "PHYSIOLOGY_ROADMAP_ENTRY", "family": said.get("family"),
            "competency": said.get("competency"), "observables_no_writer_moves": missing,
            "need": (f"en {said.get('family')} ningún escritor certificado mueve {', '.join(missing)}, así que lo "
                     f"que {said.get('competency')} pide observar no puede ocurrir"),
            "not_a_parameter": "esto nombra la necesidad; cómo se mueve es una decisión clínica",
            "version": VERSION}


def bridge(program: Mapping, *, moves_by_family: Mapping | None = None,
           published: Mapping | None = None, competencies: Sequence[str] = ()) -> dict:
    """El puente entero de un programa: cada competencia por cada familia medida, con su procedencia y su veredicto.

    ``moves_by_family`` es la medición inyectada: familia -> observables que mueve. Ausente, cada celda contesta
    `NOT_MEASURED` y el puente lo dice en voz alta en vez de parecer una respuesta.
    """
    program = dict(program or {})
    codes = list(competencies) or sorted(_competencies(program))
    families = sorted(dict(moves_by_family or {}))
    cells, roadmap = [], []
    for code in codes:
        requirement = required_observables(program, code, published=published)
        if not families:
            cells.append(verdict(requirement, moves=None))
            continue
        for family in families:
            said = verdict(requirement, moves=(moves_by_family or {})[family], family=family)
            cells.append(said)
            entry = roadmap_entry(said)
            if entry:
                roadmap.append(entry)
    counted = {name: len([cell for cell in cells if cell["verdict"] == name]) for name in VERDICTS}
    return {"schema": "curricular_physiology_bridge_v1", "version": VERSION,
            "program_id": program.get("program_id"),
            "document_state": program.get("document_state"),
            "competencies": len(codes), "families": families, "cells": cells,
            "totals": counted,
            "declared_by": {name: len([cell for cell in cells if cell["declared_by"] == name])
                            for name in SOURCES},
            "roadmap_entries": tuple(roadmap),
            "measurement_supplied": moves_by_family is not None,
            "not_a_judgment": NOT_A_JUDGMENT,
            "what_this_is_not": ("Un puente de lectura. No genera ningún caso, no declara ninguna oportunidad, no "
                                 "aprueba ningún marco y no valida ninguna fisiología.")}


def what_this_does_not_do() -> tuple:
    return ("no declara qué observable necesita ninguna competencia: lo lee de quien lo declaró, o dice que nadie",
            "no infiere el requisito del texto de la competencia",
            "no importa ningún módulo de prueba ni nada que llegue a `clinical_core`: la medición se inyecta",
            "no elige ningún parámetro ni propone ninguna ecuación",
            "no genera ningún caso, no aprueba ningún marco y no concede ninguna etapa",
            "no dice que un observable se mueva BIEN: eso es validación clínica, que no existe")
