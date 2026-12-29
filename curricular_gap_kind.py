"""Un hueco de VOCABULARIO no es un hueco de MECANISMO, y confundirlos cuesta trabajo del tipo equivocado.

EL DEFECTO. El marco de Medicina de Urgencia reporta 8 comportamientos «no ligados» y los llama a todos
**mechanism gap**, con el mismo motivo: «Nothing this simulator records is bound to it yet». Pero no son la misma
cosa:

  * en varios, el simulador **sí registra** dónde estaría esa evidencia y lo que falta es que el léxico reconozca
    las palabras del currículo. Eso es un **hueco de vocabulario**: lo cierra una entrada de diccionario que una
    persona verifica contra el documento;
  * en otros, el simulador **no produce nada de ese tipo** —no hay entrega de turno, no hay contexto de casos
    recientes—. Eso es un **hueco de mecanismo**: lo cierra capacidad nueva del simulador.

Llamar a los primeros «mecanismo» exagera lo que al simulador le falta y esconde lo que al léxico le falta.

QUÉ HACE ESTE MÓDULO. Clasifica, y **no liga nada**. Para un hueco de vocabulario nombra el campo del registro
donde esa evidencia podría estar y deja la entrada como **propuesta que una persona debe verificar**; no la aplica,
porque aplicarla cambiaría los conteos de comportamientos ligados sin que nadie haya leído el documento.

LO QUE NO HACE. No modifica `curricular_behaviors.BEHAVIOR_LEXICON`, no cambia ningún conteo, no aprueba ninguna
competencia como criterio de evaluación y no decide por nadie.
"""
from __future__ import annotations

from types import MappingProxyType
from typing import Any, Mapping

import curricular_behaviors as cb

VOCABULARY = "VOCABULARY_GAP_THE_RECORD_HAS_A_FIELD_FOR_IT"
MECHANISM = "MECHANISM_GAP_THE_SIMULATOR_PRODUCES_NOTHING_OF_THE_KIND"
PROPOSED = cb.PROPOSED

#: 2026-12-28 (`TD-531` resuelta): UNA SOLA FUENTE DE VINCULACIÓN.
#: Este módulo clasificaba releyendo la frase con `cb.match`, mientras `curricular_behaviors` clasificaba el mismo
#: comportamiento por su hueco declarado. Las dos lecturas se contradecían sobre los dos comportamientos de `R1-06`:
#: aquí salían «hueco de vocabulario» —el registro sí tiene campo— y allí `GAP_REFLECTION` —ligarlos a ese campo
#: sería la lectura gruesa que esa capa existe para reemplazar—. No podían ser ciertas las dos.
#:
#: La reconciliación no elige un bando: **quita la segunda derivación**. `curricular_behaviors` es la fuente, y este
#: módulo la LEE. Un hueco declarado allí gobierna aquí, y un candidato de vocabulario sólo se ofrece donde no hay
#: nada declarado. La consecuencia es que la cobertura curricular **no sube**: `R1-06·b1` y `R1-06·b2` siguen sin
#: vincular, y `R1-06·b2` conserva su evidencia de reflexión contada aparte.
GAP_CLASS_OF_THE_SOURCE: dict = {
    cb.GAP_REFLECTION: MECHANISM,
    cb.GAP_AUTHORED_FRAMING: MECHANISM,
    cb.GAP_EVIDENCE_CLASS: MECHANISM,
}

#: Lo que el simulador NO produce. Cada uno con la capacidad que haría falta, no con una palabra que falte.
#: Se compara por frase contenida, igual que el léxico, y se declara antes de mirar ningún conteo.
MISSING_CAPABILITIES: Mapping[str, str] = MappingProxyType({
    "handover": "the simulator produces no handover: there is no prior clinician's interpretation to separate from "
                "the underlying observations",
    "recent-case": "the simulator produces no recent-case context: there is nothing to compare the current "
                   "presentation against",
    "simulated recent": "the simulator produces no recent-case context",
})
#: **Las dos capacidades se cablearon el 2026-12-20** (encargo del ciclo de consolidación, frente 4). Lo de arriba
#: queda como el registro de por qué cada hueco era de MECANISMO y no de vocabulario; ya no describe el estado. Lo
#: que el cableado cambió, y lo que NO cambió, se dice aquí en vez de dejarlo implícito:
CAPABILITY_WIRED_ON = "2026-12-20"
CAPABILITIES_NOW_WIRED: Mapping[str, Mapping[str, Any]] = MappingProxyType({
    "handover": MappingProxyType({
        "capability": "curricular_capabilities.Handover",
        "trace_paths": ("context.handover.interpretation", "context.handover.observations"),
        "closed": "la capacidad existe, el registro la conserva en dos campos que nunca se juntan y un marco puede "
                  "nombrar esos caminos: el comportamiento deja de ser un hueco de mecanismo",
        "still_open": ("ningún caso del banco declara todavía una entrega de turno",
                       "la aprobación curricular del marco que la nombre",
                       "la validación educativa de que leerla mide lo que dice medir"),
    }),
    "recent-case": MappingProxyType({
        "capability": "curricular_capabilities.RecentCaseContext",
        "trace_paths": ("context.recent_cases",),
        "closed": "la capacidad existe, el registro conserva los casos previos como contexto declarado y un marco "
                  "puede nombrar ese camino",
        "still_open": ("ningún caso del banco declara todavía un contexto de casos recientes",
                       "la aprobación curricular del marco que lo nombre",
                       "la validación educativa"),
    }),
})

#: Para un hueco de VOCABULARIO: la palabra del currículo y el campo del registro donde esa evidencia podría estar.
#: **Las seis se aplicaron al léxico el 2026-12-20** (encargo del mandato de desarrollo continuo, línea 3): esta
#: tabla queda como el registro de por qué cada una se aplicó y contra qué se verificaría, no como una propuesta
#: pendiente. Aplicadas, los comportamientos que las llevan dejan de ser huecos, que es lo que se comprueba.
APPLIED_TO_THE_LEXICON_ON = "2026-12-20"
VOCABULARY_CANDIDATES: tuple = (
    (("leaves unresolved", "what it leaves", "unresolved"), ("reasoning.problem_representation",),
     "the record already carries the resident's problem representation; the lexicon knows 'unexplained' and not "
     "'unresolved'"),
    (("alternatives", "consequential alternatives"), ("reasoning.problem_representation",),
     "the lexicon knows 'second explanation'; the curriculum says 'alternatives'"),
    (("integrates several", "rather than the pressure alone", "circulatory observations"),
     ("reasoning.problem_representation",),
     "the record carries the reasoning and, beside it, the circulatory observations the encounter produced"),
    (("remaining abnormalities", "could recur"), ("reassessment.resident", "reassessment.timing"),
     "the lexicon knows 'further observation'; the curriculum says 'remaining abnormalities' and 'could recur'"),
    (("immediate response", "resolution of the patient"), ("reassessment.resident", "observed.changes"),
     "distinguishing an immediate response from resolution is a statement about what was reassessed and when"),
    (("protects immediate patient needs", "working through uncertainty"), ("priority", "action.orders"),
     "protecting immediate needs while uncertain is a priority and the actions taken under it"),
)


class GapClassificationError(ValueError):
    """Un hueco que esta clasificación no puede leer. Falla cerrado; nunca lo clasifica por descarte."""


def _found(text: str, words) -> list:
    said = str(text or "").lower()
    return [word for word in words if word in said]


def classify_binding(binding: Mapping) -> dict:
    """Qué clase de hueco es, LEYENDO la vinculación en vez de volver a derivarla de la frase (`TD-531`).

    Es la entrada preferida y la única que puede ver un hueco declarado. `classify(texto)` sigue existiendo para
    quien sólo tiene la frase, y delega aquí con una vinculación vacía.
    """
    atado = dict(binding or {})
    frase = str(atado.get("behavior") or "")
    declarado = atado.get("declared_gap") or (
        cb.declared_gap(atado.get("behavior_id"), atado) if atado.get("behavior_id") else None)
    if declarado and declarado.get("class") in GAP_CLASS_OF_THE_SOURCE:
        # El hueco declarado GOBIERNA la CLASE: ninguna palabra de diccionario la reclasifica. El detalle que la
        # lectura por la frase sabe calcular --qué capacidad del simulador haría falta, si está cableada y qué
        # queda abierto-- se conserva cuando existe, porque eso no es una segunda clasificación: es el mismo hueco
        # dicho con más precisión. Donde la frase ya no puede clasificarse (tiene campos, de otra clase), no hay
        # nada que conservar y el hueco se responde con su declaración sola.
        detalle: dict = {}
        try:
            detalle = _classify_from_the_sentence(frase)
        except GapClassificationError:
            pass
        clase = GAP_CLASS_OF_THE_SOURCE[declarado["class"]]
        # 2026-12-29, DEFECTO REPARADO (`FD-GREEN-04`). `candidate_fields` significa en este módulo UNA sola cosa:
        # el campo del registro que una ENTRADA DE DICCIONARIO propondría para un hueco de VOCABULARIO, dejada como
        # propuesta que una persona verifica. Un hueco de MECANISMO no tiene ninguna --«si al simulador le falta la
        # capacidad, ninguna entrada de diccionario la suple»-- y por eso las dos ramas que este módulo escribe por
        # sí mismo devuelven `[]`. Esta rama lo rompía, rellenando esa misma clave con dos cosas que no son eso:
        #   · los `corroborating_fields` del hueco DERIVADO, que son campos que el comportamiento **ya tiene
        #     ligados** y que son de otra clase de observación: no son dónde podría estar la evidencia que falta,
        #     son lo que hay y no sirve;
        #   · la lectura de vocabulario que la clase declarada **acaba de descartar**: para `R1-06·b1` salía
        #     `['reassessment.resident', 'observed.changes']`, exactamente la propuesta que `GAP_REFLECTION` dice
        #     que sería «inferir evidencia donde no la hay».
        # Un lector que vea `candidate_fields` en un hueco de mecanismo lee «átalo ahí y se cierra», que es lo
        # contrario de lo que el hueco dice. Se repara sin perder nada: cada pieza viaja con su propio nombre.
        propuesta = list(detalle.get("candidate_fields") or ()) if detalle.get("kind") == VOCABULARY else []
        return {**detalle, "behavior": frase, "kind": clase,
                "matched": detalle.get("matched") or declarado["class"], "why": declarado.get("why"),
                "what_would_close_it": declarado.get("what_would_close_it"),
                "candidate_fields": propuesta if clase == VOCABULARY else [],
                "corroborating_fields": list(declarado.get("corroborating_fields") or ()),
                "vocabulary_reading_the_declared_gap_overrides": (
                    {"fields": propuesta, "matched": detalle.get("matched"), "why": detalle.get("why"),
                     "it_is_not_a_closure": ("La clase la gobierna el hueco declarado. Esta lectura se conserva "
                                             "para que se vea qué se descartó, y NO es una propuesta de cierre.")}
                    if propuesta and clase != VOCABULARY else None),
                "declared_gap_class": declarado["class"], "source_of_the_class": "curricular_behaviors",
                "capability_wired": bool(detalle.get("capability_wired")),
                "capability_wired_on": detalle.get("capability_wired_on"),
                "capability": detalle.get("capability"),
                "trace_paths": list(detalle.get("trace_paths") or ()),
                "still_open": list(detalle.get("still_open")
                                   or [declarado.get("what_would_close_it") or ""]),
                "approval": PROPOSED}
    return _classify_from_the_sentence(frase)


def classify(behavior: str) -> dict:
    """Qué clase de hueco es este comportamiento, desde su frase sola. Prefiere `classify_binding`."""
    return _classify_from_the_sentence(behavior)


def _classify_from_the_sentence(behavior: str) -> dict:
    """La clasificación por la frase, para un comportamiento sin hueco declarado.

    Un hueco de mecanismo gana sobre uno de vocabulario: si al simulador le falta la capacidad, ninguna palabra
    del diccionario la suple.
    """
    if not str(behavior or "").strip():
        raise GapClassificationError("a gap is classified from the behavior's own sentence")
    paths, phrases = cb.match(behavior)
    # 2026-12-28, defecto reparado (`TD-523`): esto leia TODA ruta casada como un vinculo, incluidas las de CONTEXTO.
    # Desde `CT-2` el registro lleva material que el encuentro entrega --el traspaso, el contexto de caso reciente-- y
    # ese material NO es evidencia de conducta: `bindings_of` ya lo separa (`reads` contra `context`, y `bound` mira
    # solo `reads`), y esta funcion no. La consecuencia es que un comportamiento cuya unica coincidencia es una ruta
    # de contexto dejaba de poder clasificarse como hueco, que es justo lo contrario de lo que la separacion dice.
    # Se repara leyendo lo mismo que `bindings_of`: el contexto no liga.
    evidencia = [path for path in paths if not cb._is_context(path)]
    if evidencia:
        raise GapClassificationError(f"this behavior is already bound to {evidencia}: it is not a gap")
    missing = [(key, why) for key, why in MISSING_CAPABILITIES.items() if _found(behavior, (key,))]
    if missing:
        key, why = missing[0]
        wired = dict(CAPABILITIES_NOW_WIRED.get(key) or {})
        return {"behavior": behavior, "kind": MECHANISM, "matched": key, "why": why,
                "what_would_close_it": "new simulator capability, not a dictionary entry",
                "candidate_fields": [],
                # El 2026-12-20 la capacidad se construyó Y se cableó: existe, el registro la conserva y un marco
                # puede nombrar sus caminos. Por eso el hueco sigue siendo de MECANISMO (no lo cierra una palabra de
                # diccionario) y a la vez ya no es «el simulador no produce nada de ese tipo». Lo que falta se dice
                # entero: ningún caso la declara todavía, y la aprobación curricular y la validación educativa son
                # otras dos decisiones, que no se siguen de ésta.
                "capability_wired": bool(wired), "capability_wired_on": CAPABILITY_WIRED_ON if wired else None,
                "capability": wired.get("capability"), "trace_paths": list(wired.get("trace_paths") or ()),
                "still_open": list(wired.get("still_open") or ()),
                "approval": PROPOSED}
    for words, fields, why in VOCABULARY_CANDIDATES:
        hit = _found(behavior, words)
        if hit:
            return {"behavior": behavior, "kind": VOCABULARY, "matched": sorted(hit), "why": why,
                    "what_would_close_it": ("a lexicon entry a person verifies against the official document; it is "
                                            "NOT applied here and no count changes"),
                    "candidate_fields": list(fields), "approval": PROPOSED}
    return {"behavior": behavior, "kind": MECHANISM, "matched": None,
            "why": "no declared missing capability matches it and no vocabulary candidate reads it either",
            "what_would_close_it": "a faculty reading: it is not classified by elimination here",
            "candidate_fields": [], "approval": PROPOSED}


def classify_program(program: Mapping) -> dict:
    """Los huecos de un programa, clasificados. No cambia el programa ni sus conteos."""
    gaps = list(dict(program or {}).get("mechanism_gaps") or ())
    rows = []
    for gap in gaps:
        said = classify_binding(gap)                   # la fuente, no una segunda derivación (`TD-531`)
        rows.append({"behavior_id": gap["behavior_id"], **said})
    return {"program_id": dict(program).get("program_id"), "gaps": len(rows), "classified": rows,
            "vocabulary": len([row for row in rows if row["kind"] == VOCABULARY]),
            "mechanism": len([row for row in rows if row["kind"] == MECHANISM]),
            "nothing_was_bound": True,
            "says": ("a vocabulary gap is closed by a dictionary entry a person verifies; a mechanism gap is closed "
                     "by new simulator capability. This module classifies and binds nothing."),
            "approval": PROPOSED}
