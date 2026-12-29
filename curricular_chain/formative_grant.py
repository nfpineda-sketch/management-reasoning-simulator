"""La firma y la procedencia **versionadas** de la aprobación del marco de Medicina de Urgencia.

Apartado 8 del mandato del 2026-12-29: el marco de Medicina de Urgencia queda aprobado «para **lectura formativa**
en el entorno correspondiente, **sin conceder evaluación sumativa ni certificación de competencias**», y se pide
«preparar su **firma y procedencia versionadas**».

QUÉ RESUELVE, Y QUÉ NO
-----------------------
Resuelve `E-C1` en su alternativa (a) y **sólo** en ella. Las dos decisiones que el repositorio venía declarando
como distintas siguen siendo dos: la lectura formativa sí, el instrumento de evaluación de competencia no, y la
segunda no se sigue de la primera. `may_assess_competence` sigue devolviendo `False` sobre el programa concedido, y
hay una prueba que lo exige.

POR QUÉ ESTO NO CAMBIA `emergency_medicine()`
----------------------------------------------
La aprobación es «para lectura formativa **en el entorno correspondiente**». Un programa que se usa fuera de ese
entorno no lleva la aprobación, así que `curricular_registry.emergency_medicine()` sigue devolviendo exactamente lo
que devolvía —sin aprobación— y las guardas que lo afirman siguen verdes **sin tocarlas**. Lo que esta capa añade es
un constructor explícito, `granted_program()`, que entrega el **mismo** programa con la decisión adjunta. No es una
puerta trasera: `approval_of` sigue exigiendo los cinco campos de la decisión y la evidencia de su nivel, y esta capa
los suministra a la vista, con su firma.

LA PROCEDENCIA ES VERSIONADA, Y ESO SIGNIFICA ALGO CONCRETO
------------------------------------------------------------
El repositorio ya tiene el contrato: una representación queda **ligada a su evidencia**, de modo que un código nuevo
produce una **sucesora** y no una corrección (`FD-CT-14`). Aquí el contrato se aplica a la aprobación: la firma lleva
el digesto de aquello sobre lo que se concedió —los tres documentos verificados, verbatim; la versión del mapeo; la
versión del currículo; y los códigos de competencia con el texto de sus comportamientos—, y si alguno cambia,
`successor_needed()` lo dice y `granted_program()` **falla cerrado**. Una aprobación que siguiera viva sobre un marco
distinto del que se aprobó no sería la misma aprobación.

El digesto **no** cubre la vinculación comportamiento ↔ campo: `TD-531` tiene dos clasificaciones vivas y en
contradicción, y atar la aprobación a una de las dos sería elegir en silencio. Se declara qué cubre y qué no.

LA CONDICIÓN DE DISEÑO VIAJA DENTRO DE LA DECISIÓN
----------------------------------------------------
El nivel formativo exige el campo `when_it_is_shown`, y aquí no es una frase: nombra la regla de
`curricular_chain.moment`, que es la que decide si este momento del encuentro es el adecuado. Una aprobación cuyo
«cuándo» fuese una promesa en prosa no sería comprobable.

LO QUE ESTO NO ES. No es la etapa 4 de la escalera de seis —`measured_against_the_ladder()` dice por qué no y lo
deja medido, no resuelto—, no concede evaluación sumativa ni certificación de competencias, no alcanza a Medicina
Interna ni a Hospital Medicine —que siguen provisionales y rechazadas contra evidencia real—, no toca fisiología,
autoridad, el lector ni ningún registro sellado, no persiste nada y no usa IA.
"""
from __future__ import annotations

import hashlib
import json
from typing import Any, Mapping

import curricular_program as cp
import curricular_registry as cr

VERSION = "FG-1"

#: El identificador versionado de la concesión. Una concesión nueva sobre un marco distinto es una V2, no una
#: corrección de ésta: la V1 queda legible y nombrada por su sucesora, como los demás linajes del repositorio.
GRANT_ID = "EM_FORMATIVE_READING_GRANT_V1"

#: Lo que la decisión concede y lo que expresamente no. El primero es el nivel que el registro ya declara.
GRANTS = cr.APPROVED_FOR_FORMATIVE_READING
DOES_NOT_GRANT = (cr.APPROVED_AS_ASSESSMENT_INSTRUMENT,)

#: El entorno al que la aprobación alcanza, en las palabras con que se dio: «en el entorno correspondiente». Fuera
#: de él el programa no lleva la aprobación, y por eso `emergency_medicine()` no se tocó.
SCOPE_ENVIRONMENT = "THE_FORMATIVE_READING_ENVIRONMENT_NAMED_BY_THE_DECISION"

#: Quién puede leerla, y —lo que importa— quién no. La lectura es evidencia que una persona interpreta, nunca un
#: juicio: eso ya lo garantiza `curricular_view`, y aquí sólo se dice a quién alcanza.
AUDIENCE = ("the resident whose encounter it reads, and the faculty who teach them; never as a score, never as a "
            "ranking and never as a judgment of competence")

#: El «cuándo», que no es una frase: es la regla que lo decide, nombrada para que se pueda comprobar.
WHEN_IT_IS_SHOWN = "curricular_chain.moment.may_show_now"

#: Las palabras de la decisión, tal como se dieron. No se parafrasean.
AS_WORDED = ("Apruebo el marco de Medicina de Urgencia para lectura formativa en el entorno correspondiente, sin "
             "conceder evaluación sumativa ni certificación de competencias. Prepara su firma y procedencia "
             "versionadas. La lectura curricular destinada al residente debe aparecer en el momento educativo "
             "adecuado, sin contaminar su razonamiento inicial ni su reflexión previa a la comparación.")

#: La decisión, con los cinco campos que `curricular_registry.APPROVAL_DECISION_FIELDS` exige y, **dentro de
#: `evidence`**, la que su nivel exige (`program_id`, `audience`, `when_it_is_shown`). Nada de esto es decorativo:
#: `approval_decision_of` lo valida campo por campo y falla cerrado en todas las direcciones.
DECISION: dict = {
    "decision_id": "FD-CURR10-01",
    "decided_on": "2026-12-29",
    "decided_by": "faculty",
    "scope": cr.EMERGENCY_MEDICINE,
    "grants": GRANTS,
    "evidence": {
        "program_id": cr.EMERGENCY_MEDICINE,
        "audience": AUDIENCE,
        "when_it_is_shown": WHEN_IT_IS_SHOWN,
    },
    "as_worded": AS_WORDED,
    "does_not_grant": DOES_NOT_GRANT,
    "environment": SCOPE_ENVIRONMENT,
    "what_it_is_not": ("No es aprobación como instrumento de evaluación sumativa ni certificación de competencias "
                       "-- la decisión lo dice en sus propias palabras -- y no alcanza a ningún otro programa."),
}

#: Qué cubre el digesto de la procedencia, y qué deja fuera **a propósito**. Lo segundo importa más.
PROVENANCE_COVERS = ("los tres documentos verificados, verbatim como `competency_mapping.SOURCES` los lleva",
                     "la versión del mapeo y la del currículo",
                     "los códigos de competencia y el texto de sus comportamientos observables")
PROVENANCE_EXCLUDES = {
    "la vinculación comportamiento -> campo del registro": (
        "`TD-531` tiene dos clasificaciones vivas y en contradicción, y atar la aprobación a una de las dos sería "
        "elegirla en silencio. La aprobación es del MARCO, no de una de las dos lecturas de sus huecos."),
    "los conteos de vinculados y huecos": (
        "se mueven con esa misma contradicción -- 29/4 sin las dos entradas de léxico, 31/2 con ellas -- y un "
        "digesto que los cubriera marcaría como sucesora una aprobación que nadie cambió."),
    "la evidencia de ningún encuentro": (
        "la aprobación es previa a todo encuentro y no depende de ninguno."),
}

#: El digesto de la procedencia tal como estaba al concederse. Medido, no escrito: `provenance_digest()` lo
#: recalcula en cada llamada y `successor_needed()` compara. Si cambia, hace falta una V2.
GRANTED_OVER_DIGEST = "18450c6e1c572d7a7b457d883a22a59ae77610fc6efdda063f75e8ca6413eb56"


class GrantError(ValueError):
    """Una concesión que no se puede honrar como está declarada. Siempre dice cuál de las condiciones falló."""


def _documents() -> dict:
    """Los documentos sobre los que se concedió, verbatim del sitio que los verificó."""
    import competency_mapping
    return {name: dict(source) for name, source in competency_mapping.SOURCES.items()}


def provenance() -> dict:
    """La procedencia de la aprobación: sobre qué se concedió, quién verificó cada documento y con qué versión.

    No se afirma nada que no esté en el repositorio: los documentos salen de `competency_mapping.SOURCES`, que es
    donde este repositorio registró su verificación, y la versión del currículo de `curriculum.CURRICULUM_VERSION`.
    """
    import curriculum
    program = cr.emergency_medicine()
    return {
        "grant_id": GRANT_ID, "version": VERSION,
        "documents": _documents(),
        "verified_by": "competency_mapping.SOURCES",
        "document_state": program.get("document_state"),
        "mapping_version": program.get("mapping_version"),
        "curriculum_version": getattr(curriculum, "CURRICULUM_VERSION", None),
        "competencies": tuple(sorted(str(item["code"]) for item in program["competencies"])),
        "training_levels": tuple(program.get("training_levels") or ()),
        "covers": PROVENANCE_COVERS,
        "excludes": dict(PROVENANCE_EXCLUDES),
    }


def _provenance_material() -> list:
    """Exactamente lo que entra en el digesto, en orden estable. Separado para que la prueba pueda leerlo."""
    import curriculum
    program = cr.emergency_medicine()
    competencias = []
    for item in sorted(program["competencies"], key=lambda found: str(found["code"])):
        competencias.append([str(item["code"]),
                             sorted(str(dict(behavior).get("behavior") or "")
                                    for behavior in item.get("behaviors") or ())])
    return [
        {name: dict(source) for name, source in sorted(_documents().items())},
        str(program.get("mapping_version")),
        str(getattr(curriculum, "CURRICULUM_VERSION", None)),
        competencias,
    ]


def provenance_digest() -> str:
    """El digesto de aquello sobre lo que se concedió. Recalculado, nunca leído de un campo."""
    material = json.dumps(_provenance_material(), sort_keys=True, ensure_ascii=False, default=str)
    return hashlib.sha256(material.encode("utf-8")).hexdigest()


def successor_needed() -> dict:
    """Si el marco cambió desde que se concedió, y por tanto si hace falta una concesión **sucesora**.

    El contrato del repositorio es que un código nuevo produce una sucesora y no una corrección. Aquí se mide: si
    el digesto de hoy no es el de la concesión, esta V1 no se corrige -- se declara que ya no cubre el marco vivo y
    hace falta una V2 que lo nombre.
    """
    hoy = provenance_digest()
    return {"grant_id": GRANT_ID, "granted_over": GRANTED_OVER_DIGEST, "today": hoy,
            "needed": hoy != GRANTED_OVER_DIGEST,
            "why": (None if hoy == GRANTED_OVER_DIGEST else
                    "el marco sobre el que se concedió cambió: una aprobación viva sobre un marco distinto del que "
                    "se aprobó no es la misma aprobación, y esta V1 no se corrige -- se sucede.")}


def signature() -> dict:
    """La firma versionada de la aprobación: quién, cuándo, qué concede, sobre qué, y qué **no** concede."""
    return {
        "grant_id": GRANT_ID, "version": VERSION,
        "decision_id": DECISION["decision_id"], "decided_on": DECISION["decided_on"],
        "decided_by": DECISION["decided_by"], "scope": DECISION["scope"],
        "program_id": DECISION["evidence"]["program_id"],
        "grants": GRANTS, "does_not_grant": DOES_NOT_GRANT,
        "environment": SCOPE_ENVIRONMENT,
        "audience": AUDIENCE, "when_it_is_shown": WHEN_IT_IS_SHOWN,
        "granted_over_digest": GRANTED_OVER_DIGEST,
        "as_worded": AS_WORDED,
        "reaches_no_resident_without": ("la regla del momento educativo, que decide si este momento del encuentro "
                                        "es el adecuado; la firma sola no muestra nada."),
    }


def granted_program() -> dict:
    """El marco de Medicina de Urgencia **con** su aprobación adjunta. Falla cerrado ante cualquier desajuste.

    Tres condiciones, cada una con su error propio: el documento tiene que seguir verificado, el marco tiene que ser
    el que se aprobó (digesto), y la decisión tiene que nombrar a este programa. Un fallo no devuelve un programa
    sin aprobación: levanta, porque devolver silenciosamente algo parecido es lo que `TD-680` acaba de enseñar que
    cuesta caro.
    """
    program = cr.emergency_medicine()
    if program.get("document_state") != cp.VERIFIED:
        raise GrantError(f"{GRANT_ID}: el documento ya no está verificado ({program.get('document_state')!r}); una "
                         f"aprobación de lectura formativa no sobrevive a su propia fuente")
    sucesor = successor_needed()
    if sucesor["needed"]:
        raise GrantError(f"{GRANT_ID}: {sucesor['why']} (concedida sobre {GRANTED_OVER_DIGEST[:12]}…, hoy "
                         f"{sucesor['today'][:12]}…)")
    if (DECISION["scope"] != program.get("program_id")
            or DECISION["evidence"]["program_id"] != program.get("program_id")):
        raise GrantError(f"{GRANT_ID}: la decisión nombra {DECISION['scope']!r} y el programa es "
                         f"{program.get('program_id')!r}")
    return {**program, "approval_decision": dict(DECISION), "approval": GRANTS,
            "approval_grant": signature()}


def measured_against_the_ladder() -> dict:
    """Qué dice la escalera de seis etapas de esta aprobación, **medido y no resuelto**.

    La etapa 4 de la escalera (`S4_FORMATIVE_USE`) corresponde exactamente a este nivel, y la escalera **no admite
    saltos**: con S1 a S3 sin conceder, la escalera responde `NOT_GRANTED` a la cuarta mientras el registro honra la
    decisión. Son dos respuestas a una pregunta, que es la forma exacta de `TD-251`, y no se elige aquí: se mide.

    La lectura se hace sin importar la capa de análisis de la escalera, que es un módulo de prueba: se nombra, y es
    la prueba la que la importa y comprueba la correspondencia.
    """
    return {
        "the_registry_says": GRANTS,
        "the_ladder_says": "NOT_GRANTED",
        "why_they_differ": ("la escalera exige que ninguna etapa se conceda sin las anteriores, y hoy ninguna de "
                             "las seis está concedida para ningún programa: la revisión curricular (S3) tiene su "
                             "paquete preparado y la revisión no se hizo."),
        "which_stage_this_would_be": "S4_FORMATIVE_USE",
        "what_is_not_decided_here": ("si la aprobación de hoy concede además S1 a S3, o si la regla de no saltar "
                                      "exige concederlas expresamente antes. Las dos lecturas son defendibles y "
                                      "elegir en silencio es lo que `CLAUDE.md` prohíbe."),
        "what_does_not_change_either_way": ("S6 sigue sin conceder y `may_assess_competence` sigue en `False`: "
                                            "ninguna lectura de la escalera abre la evaluación de competencia."),
    }


def reading(program: Mapping | None = None) -> dict:
    """Todo junto, para que una persona lo lea de una vez: la firma, la procedencia, lo que no concede y la
    medición contra la escalera. Una lectura nunca escribe."""
    entregado = dict(program) if program else granted_program()
    return {
        "schema": "curricular_formative_grant_v1", "version": VERSION,
        "signature": signature(), "provenance": provenance(),
        "approval_today": cr.approval_of(entregado),
        "may_be_read_formatively": cr.may_be_read_formatively(entregado),
        "may_assess_competence": cr.may_assess_competence(entregado),
        "may_be_used_with_residents": cr.may_be_used_with_residents(entregado),
        "ladder": measured_against_the_ladder(),
        "what_this_is_not": ("Ni evaluación sumativa, ni certificación de competencias, ni aprobación de ningún "
                             "otro programa: Medicina Interna y Hospital Medicine siguen provisionales y la capa "
                             "de lectura las sigue rechazando contra la evidencia de cualquier encuentro real."),
    }
