"""FD-CURR4: la generación de casos candidatos SINTÉTICOS: narrativa, fisiología inicial, oportunidades, trayectorias.

EL ENCARGO (decisión docente del 2026-12-22): «**Autorizo la generación de nuevos casos candidatos sintéticos y el
desarrollo de su infraestructura, incluyendo narrativa, fisiología inicial, oportunidades clínicas y trayectorias
alternativas.** No autorices automáticamente casos para residentes, no utilices datos sensibles y no incurras en
gastos adicionales no aprobados.» Y la prohibición que ya regía y sigue rigiendo: «No diseñes casos cuya resolución
dependa de una única secuencia de respuestas predeterminadas.»

LO QUE CAMBIA RESPECTO DE LO QUE YA HABÍA. ``curricular_program.propose`` arma la especificación y se detiene;
``case_specification`` mide la distancia a un caso ejecutable; ``test_case_opportunity_blueprint_analysis`` mide si
el motor soporta lo que el caso necesitaría. Los tres se detenían **antes de escribir el caso**, porque escribirlo
«usa un modelo de lenguaje y no está autorizado». Esta línea escribe el caso y **no usa ningún modelo**: la
narrativa se compone, no se redacta.

SIN IA, Y ESO ES UNA PROPIEDAD MEDIDA, NO UNA PROMESA. Ninguna ruta de este módulo llama a un modelo, y una prueba
lo comprueba sobre el AST. La narrativa se compone de dos cosas y de nada más:

* **frases reusadas literalmente** de los casos de la MISMA familia que las personas docentes ya revisaron, cada
  una con el caso y el campo de donde salió -- así ninguna afirmación clínica nueva entra en el repositorio por
  aquí;
* **frases recompuestas** por plantillas declaradas en este módulo, que sólo tocan lo que no es una afirmación
  clínica: la edad, el sexo y el pronombre.

Lo que el generador compone de verdad es el PACIENTE -- una combinación nueva de material ya revisado -- y su
llegada. Cada elemento de la narrativa lleva su procedencia, y un elemento sin procedencia hace fallar la
construcción.

LA FISIOLOGÍA INICIAL, DENTRO DE LA ENVOLVENTE DE LA FAMILIA. Cada valor de llegada y cada laboratorio se
comprueban contra el rango que los casos de esa familia ya tienen (``arrival_envelope``, medido sobre el banco), y
cada uno dice si está **copiado** de un caso o **dentro del rango** y de cuál a cuál. Un valor fuera de la
envolvente **rechaza** la construcción (``PhysiologyOutsideTheEnvelope``): no se inventa un parámetro, se elige
dentro de lo que la familia ya muestra.

LAS OPORTUNIDADES, DERIVADAS DE UNA COMPETENCIA Y NO DECLARADAS. De la competencia salen los comportamientos que el
encuentro tendría que permitir mostrar y el campo del registro donde iría la evidencia de cada uno. La declaración
de oportunidad que el caso necesitaría se **propone**, con sus tres campos en el vocabulario del repositorio
(``observation_opportunities``) y tomados de las palabras de la propia competencia -- y queda
``PROPOSED_NOT_DECLARED``: declarar una oportunidad es una decisión docente caso por caso, y aquí no se toma
ninguna.

LAS TRAYECTORIAS ALTERNATIVAS, CORRIDAS DE VERDAD. Cada manejo se escribe como lo escribiría un residente y pasa
por el **lector real y congelado**, la tubería de órdenes de la página y el **motor heredado**, que es la única
autoridad en tiempo de ejecución. Lo que se mide es lo que el encuentro devolvió: las clases de orden que el lector
leyó y el curso observable minuto a minuto. De ahí sale la respuesta a la prohibición: **dos secuencias distintas
llevan al paciente al mismo sitio y una tercera, incompleta, se separa**, así que la resolución no depende de una
secuencia predeterminada.

LO QUE ESTE MÓDULO NUNCA HACE. No llama a ningún modelo. No registra el caso en ninguna parte: no entra en
``clinical_cases.FAMILIES``, ni en los candidatos de revisión, ni en el banco de evaluación, y ninguna pantalla
puede alcanzarlo. No declara ninguna oportunidad, no avanza ninguna etapa de ``case_pipeline``, no valida nada
clínicamente, no aprueba ningún marco, no puntúa y ``usable_with_residents`` es ``False`` en todo lo que devuelve.
No usa datos de ninguna persona real: el paciente es una combinación de material ya publicado de este repositorio.
"""
from __future__ import annotations

import ast
import functools
import hashlib
import json
import pathlib
import re
from copy import deepcopy
from typing import Any, Mapping, Sequence

import curricular_registry as cr
import curricular_sources as cs

MODULE_VERSION = "CURR4-SYNTHETIC-1"
ROOT = pathlib.Path(__file__).resolve().parent
NOT_APPROVED = cs.NOT_APPROVED

#: Lo que un caso de aquí es, en cada estructura que lo nombra. No hay un segundo estado.
SYNTHETIC_CANDIDATE = "SYNTHETIC_CANDIDATE_CASE_NOT_AUTHORIZED_FOR_RESIDENTS"

#: La semilla fija de los encuentros de desarrollo de esta línea. La misma que usa el arnés de aceptación.
SEED = 17

#: De dónde sale cada elemento de la narrativa. Son dos cosas distintas y nunca se mezclan en un mismo elemento.
REUSED_VERBATIM = "REUSED_VERBATIM_FROM_A_REVIEWED_CASE_OF_THE_SAME_FAMILY"
RECOMPOSED = "RECOMPOSED_BY_A_TEMPLATE_OF_THIS_MODULE_OVER_DECLARED_FACTS"
PROVENANCES = (REUSED_VERBATIM, RECOMPOSED)

#: De dónde sale cada valor de la fisiología de llegada.
COPIED = "COPIED_FROM_A_CASE_OF_THIS_FAMILY"
INSIDE_THE_RANGE = "INSIDE_THE_RANGE_THE_CASES_OF_THIS_FAMILY_ALREADY_SHOW"

#: Lo que la declaración de oportunidad de un caso generado es, y lo que no.
PROPOSED_NOT_DECLARED = "PROPOSED_NOT_DECLARED_A_FACULTY_DECISION_DECLARES_AN_OPPORTUNITY"

#: Lo que una trayectoria corrida aquí es. NO es el estado «demostradas» de la capa de los planos, que exige
#: corridas **y revisadas**: ninguna persona docente ha revisado éstas.
RUN_NOT_REVIEWED = "RUN_ON_THIS_CANDIDATE_AND_NOT_REVIEWED_BY_FACULTY"

#: Lo que ninguna ruta de este módulo puede importar: el gasto y el modelo que el encargo prohíbe.
FORBIDDEN_IMPORTS = ("openai", "anthropic", "urllib", "requests", "httpx", "socket", "aiohttp")


class SyntheticCaseError(ValueError):
    """Un caso candidato que no se puede construir como está declarado."""


class NotAuthorized(SyntheticCaseError):
    """El marco no tiene la decisión docente que autoriza derivar casos sintéticos de sus competencias."""


class PhysiologyOutsideTheEnvelope(SyntheticCaseError):
    """Un valor de llegada fuera de lo que los casos de esa familia ya muestran. No se inventa un parámetro."""


class SingleSequenceRefused(SyntheticCaseError):
    """La familia no admite más de una secuencia: la prohibición literal del encargo, hecha excepción."""


class IncoherentComposition(SyntheticCaseError):
    """La composición juntaría material que no puede convivir en un mismo paciente. Se rechaza, no se avisa."""


# == 0 · la compuerta ===============================================================================================
def authorization(program: Mapping | None = None) -> dict:
    """Qué decisión docente autoriza derivar casos sintéticos de este marco, y qué NO autoriza.

    Dos cosas, las dos exigidas: la decisión de uso formativo de desarrollo (``FD-CURR4-01``) y un documento que
    alguien verificó. Un marco provisional queda fuera por lo segundo aunque una decisión lo nombrara.
    """
    program = dict(program or cr.emergency_medicine())
    allowed = cr.may_be_used_for_synthetic_cases(program)
    return {
        "schema": "synthetic_case_authorization_v1",
        "program_id": program.get("program_id"),
        "use_scope": cr.use_scope_of(program),
        "use_decision": cr.use_decision_of(program),
        "document_state": program.get("document_state"),
        "may_read_evidence": cr.may_read_evidence(program),
        "may_be_used_for_synthetic_cases": allowed,
        "what_it_does_not_authorize": {
            "residents": cr.may_be_used_with_residents(program),
            "formative_reading_of_an_encounter": cr.may_be_read_formatively(program),
            "assessment_of_competence": cr.may_assess_competence(program),
            "said": ("La decisión autoriza desarrollo formativo, casos sintéticos y demostraciones docentes, y dice "
                     "de sí misma que no es aprobación como instrumento de evaluación sumativa. Un caso de aquí no "
                     "llega a ningún residente y no pasa ninguna validación clínica."),
        },
    }


def _require_authorized(program: Mapping) -> dict:
    program = dict(program)
    if not cr.may_be_used_for_synthetic_cases(program):
        raise NotAuthorized(
            f"{program.get('program_id')}: no hay decisión docente que autorice derivar casos sintéticos de este "
            f"marco, o su documento no está verificado ({cr.use_scope_of(program)}, {program.get('document_state')})")
    return program


# == 1 · la envolvente de la familia: de dónde puede salir un valor =================================================
#: Los campos numéricos de la llegada que una configuración declara, y que el motor lee como línea de base.
ARRIVAL_NUMBERS = ("sbp", "dbp", "hr", "spo2", "respiratory_rate", "crt", "temperature_c", "glucose_mg_dl")
#: Los campos categóricos de la llegada: su valor tiene que ser uno que los casos de la familia ya usen.
ARRIVAL_CATEGORIES = ("work_of_breathing", "extremities", "mental_status", "peripheral_perfusion")
#: Los laboratorios que el constructor de casos exige y de los que el motor lee tres líneas de base.
LAB_NUMBERS = ("lactate", "hemoglobin", "wbc", "creatinine", "bun", "troponin")
#: El cuerpo: el motor lo usa para las dosis por peso, y un caso que no lo trae no tiene ninguno.
BODY_NUMBERS = ("weight_kg", "height_m")


def _family_variants(family: str) -> list:
    import clinical_cases
    found = list((clinical_cases.FAMILIES.get(str(family)) or {}).get("variants") or ())
    if not found:
        raise SyntheticCaseError(f"{family!r} no es una familia que este simulador modele")
    return found


def _lab_values(variant: Mapping) -> dict:
    """Los laboratorios de un caso del banco, leídos de sus estudios y no de la configuración que lo creó."""
    studies = dict(variant.get("investigations") or {})
    labs = dict((studies.get("basic_labs") or {}).get("result") or {})
    return {
        "lactate": ((studies.get("lactate") or {}).get("result") or {}).get("lactate_mmol_l"),
        "hemoglobin": labs.get("hemoglobin_g_dl"),
        "wbc": labs.get("wbc_k_ul"),
        "creatinine": labs.get("creatinine_mg_dl"),
        "bun": labs.get("bun_mg_dl"),
        "troponin": ((studies.get("troponin") or {}).get("result") or {}).get("value_ng_l"),
    }


def arrival_envelope(family: str) -> dict:
    """Qué valores de llegada muestran ya los casos de esta familia. Medido sobre el banco, nunca estimado.

    Es la única fuente de la que un caso candidato puede tomar su fisiología inicial: un número dentro del rango que
    la familia ya tiene, o copiado de uno de sus casos. Fuera de ahí no hay elección, hay invención.
    """
    variants = _family_variants(family)
    numbers: dict[str, dict] = {}
    for name in (*ARRIVAL_NUMBERS, *LAB_NUMBERS, *BODY_NUMBERS):
        values = []
        for variant in variants:
            if name in ARRIVAL_NUMBERS:
                value = dict(variant.get("observable") or {}).get(name)
            elif name in LAB_NUMBERS:
                value = _lab_values(variant).get(name)
            else:
                value = dict((variant.get("patient") or {}).get("body") or {}).get(name)
            if isinstance(value, (int, float)):
                values.append({"case": variant["id"], "value": value})
        if values:
            numbers[name] = {"minimum": min(item["value"] for item in values),
                             "maximum": max(item["value"] for item in values),
                             "cases": {item["case"]: item["value"] for item in values}}
    categories = {name: sorted({str(dict(variant.get("observable") or {}).get(name))
                                for variant in variants
                                if dict(variant.get("observable") or {}).get(name) is not None})
                  for name in ARRIVAL_CATEGORIES}
    return {
        "schema": "synthetic_arrival_envelope_v1", "family": str(family),
        "cases_it_is_measured_over": [variant["id"] for variant in variants],
        "numbers": numbers, "categories": categories,
        "read_from": "clinical_cases.FAMILIES[<family>]['variants'][*] (observable, investigations, patient.body)",
        "what_it_is_not": ("Un rango de referencia clínico. Es lo que los casos ya escritos de esta familia "
                           "muestran, y sirve para una sola cosa: que un caso candidato no invente un valor."),
    }


def _placed(envelope: Mapping, name: str, value: Any) -> dict:
    """Dónde cae un valor declarado dentro de la envolvente, o la excepción. Falla cerrado en los dos lados."""
    numbers = dict(envelope["numbers"])
    categories = dict(envelope["categories"])
    if name in numbers:
        said = numbers[name]
        if not isinstance(value, (int, float)):
            raise PhysiologyOutsideTheEnvelope(f"{name}: {value!r} no es un número")
        if not said["minimum"] <= value <= said["maximum"]:
            raise PhysiologyOutsideTheEnvelope(
                f"{name}={value}: los casos de {envelope['family']} muestran de {said['minimum']} a "
                f"{said['maximum']}. Un valor fuera de esa envolvente no se elige, se inventa, y este módulo no "
                f"inventa parámetros.")
        copied = [case for case, found in said["cases"].items() if found == value]
        return {"field": name, "value": value,
                "provenance": COPIED if copied else INSIDE_THE_RANGE,
                "copied_from": copied or None,
                "range": [said["minimum"], said["maximum"]]}
    if name in categories:
        if str(value) not in categories[name]:
            raise PhysiologyOutsideTheEnvelope(
                f"{name}={value!r}: los casos de {envelope['family']} usan {categories[name]}")
        copied = [variant["id"] for variant in _family_variants(envelope["family"])
                  if str(dict(variant.get("observable") or {}).get(name)) == str(value)]
        return {"field": name, "value": value, "provenance": COPIED, "copied_from": copied,
                "range": list(categories[name])}
    raise SyntheticCaseError(f"{name!r} no es un campo de la envolvente de llegada")


def initial_physiology(configuration: Mapping) -> dict:
    """La fisiología inicial del caso candidato, valor por valor y con la procedencia de cada uno.

    Nada se rellena por omisión: una configuración que no declare un campo de la llegada se rechaza, porque un
    valor por defecto sería un valor que nadie eligió.
    """
    configuration = dict(configuration)
    envelope = arrival_envelope(configuration["family"])
    arrival = dict(configuration.get("arrival") or {})
    labs = dict(configuration.get("labs") or {})
    body = dict(configuration.get("body") or {})
    missing = [name for name in (*ARRIVAL_NUMBERS, *ARRIVAL_CATEGORIES) if name not in arrival]
    missing += [name for name in LAB_NUMBERS if name not in labs]
    missing += [name for name in BODY_NUMBERS if name not in body]
    if missing:
        raise SyntheticCaseError(f"la configuración no declara {', '.join(missing)}: un valor por omisión sería un "
                                 f"valor que nadie eligió")
    placed = {name: _placed(envelope, name, arrival[name]) for name in (*ARRIVAL_NUMBERS, *ARRIVAL_CATEGORIES)}
    placed |= {name: _placed(envelope, name, labs[name]) for name in LAB_NUMBERS}
    placed |= {name: _placed(envelope, name, body[name]) for name in BODY_NUMBERS}
    return {
        "schema": "synthetic_initial_physiology_v1", "family": configuration["family"],
        "envelope": envelope,
        "values": placed,
        "copied": sorted(name for name, item in placed.items() if item["provenance"] == COPIED),
        "inside_the_range": sorted(name for name, item in placed.items()
                                   if item["provenance"] == INSIDE_THE_RANGE),
        "outside_the_envelope": [],
        "what_this_is_not": ("Una fisiología validada clínicamente. Es una llegada compuesta dentro de lo que la "
                             "familia ya muestra; el motor la ejecuta, y nadie la ha revisado."),
    }


# == 2 · la narrativa, compuesta y no redactada =====================================================================
#: Las plantillas de este módulo. Tocan la edad, el sexo y el pronombre, y nada más: ninguna afirmación clínica se
#: escribe aquí. ``{rest}`` es lo que el caso reusado dice, literal.
PRESENTATION_TEMPLATE = "A {age}-year-old {person} {rest}"
PERSON = {"female": "woman", "male": "man"}
PRONOUNS = {"female": {"He": "She", "he": "she", "his": "her", "him": "her"},
            "male": {"She": "He", "she": "he", "her": "his"}}

_PRESENTATION = re.compile(r"^An?\s+(\d+)-year-old\s+(man|woman)\s+(?P<rest>.+)$", re.S)


def _sentences_of(variant: Mapping, section: str, key: str | None = None) -> list:
    """Las frases de un caso del banco en una de sus secciones, leídas del caso y nunca copiadas aquí."""
    if section == "history":
        return list(dict(variant.get("history") or {}).get(str(key)) or [])
    if section == "examination":
        said = dict(variant.get("examination") or {}).get(str(key))
        return [said] if said else []
    if section == "presentation":
        return [str(variant.get("presentation") or "")]
    raise SyntheticCaseError(f"{section!r} no es una sección de un caso")


def _recompose_presentation(text: str, *, age: int, sex: str) -> dict:
    """La presentación del caso reusado con el paciente de este candidato: edad, sexo y pronombres, y nada más."""
    found = _PRESENTATION.match(str(text).strip())
    if not found:
        raise SyntheticCaseError("la presentación del caso reusado no empieza por «A <edad>-year-old <man|woman>»: "
                                 "esta plantilla sólo sabe recomponer esa forma, y no inventa otra")
    rest = found.group("rest")
    if found.group(2) != str(sex and PERSON.get(str(sex))):
        for before, after in PRONOUNS[str(sex)].items():
            rest = re.sub(rf"(?<![A-Za-z]){before}(?![A-Za-z])", after, rest)
    composed = PRESENTATION_TEMPLATE.format(age=int(age), person=PERSON[str(sex)], rest=rest)
    return {"text": composed, "provenance": RECOMPOSED,
            "template": PRESENTATION_TEMPLATE,
            "reused_from": {"case": None, "section": "presentation"},
            "what_the_template_touched": ["age", "sex", "pronouns"],
            "clinical_content_is": ("literal del caso reusado: la plantilla no cambia ni un síntoma, ni un hallazgo, "
                                    "ni una cifra")}


def narrative(configuration: Mapping) -> dict:
    """La narrativa del caso candidato: cada elemento con su procedencia, y ninguno sin ella.

    La configuración elige, por clave, qué frase de qué caso ya revisado de la misma familia entra en cada hueco.
    De ahí salen un paciente y una historia nuevos sin que ninguna afirmación clínica nueva entre al repositorio.
    """
    configuration = dict(configuration)
    variants = {variant["id"]: variant for variant in _family_variants(configuration["family"])}
    patient = dict(configuration["patient"])
    said = dict(configuration["narrative"])
    elements = []

    def reuse(case_id: str, section: str, key: str | None, index: int = 0) -> dict:
        if case_id not in variants:
            raise SyntheticCaseError(f"{case_id!r} no es un caso de {configuration['family']}: una frase sólo se "
                                      f"reusa de un caso ya revisado de la MISMA familia")
        found = _sentences_of(variants[case_id], section, key)
        if index >= len(found):
            raise SyntheticCaseError(f"{case_id} {section}.{key}[{index}] no existe")
        return {"text": found[index], "provenance": REUSED_VERBATIM,
                "reused_from": {"case": case_id, "section": section, "key": key, "index": index}}

    presentation_source = str(said["presentation_from"])
    presentation = _recompose_presentation(
        reuse(presentation_source, "presentation", None)["text"], age=patient["age"], sex=patient["sex"])
    presentation["reused_from"] = {"case": presentation_source, "section": "presentation", "key": None, "index": 0}
    elements.append({"slot": "presentation", **presentation})

    history: dict[str, list] = {}
    for slot, chosen in sorted(dict(said["history"]).items()):
        history[slot] = []
        for item in chosen:
            element = reuse(item["case"], "history", slot, int(item.get("index", 0)))
            history[slot].append(element["text"])
            elements.append({"slot": f"history.{slot}", **element})

    examination: dict[str, str] = {}
    for system, chosen in sorted(dict(said["examination"]).items()):
        element = reuse(chosen["case"], "examination", system)
        examination[system] = element["text"]
        elements.append({"slot": f"examination.{system}", **element})

    for element in elements:
        if element["provenance"] not in PROVENANCES:
            raise SyntheticCaseError(f"{element['slot']}: un elemento de la narrativa sin procedencia no entra")
    reused = [item for item in elements if item["provenance"] == REUSED_VERBATIM]
    return {
        "schema": "synthetic_case_narrative_v1",
        "presentation": presentation["text"],
        "history": history,
        "examination": examination,
        "elements": elements,
        "elements_total": len(elements),
        "reused_verbatim": len(reused),
        "recomposed_by_a_template": len(elements) - len(reused),
        "cases_it_reuses": sorted({item["reused_from"]["case"] for item in elements if item["reused_from"]["case"]}),
        "model_calls": 0,
        "what_this_is_not": ("Una narrativa redactada. Cada afirmación clínica es literal de un caso ya revisado de "
                             "la misma familia, y lo único recompuesto es el paciente: edad, sexo y pronombre."),
    }


# == 2 bis · la coherencia de la composición ========================================================================
#: Las cinco cosas que se comprueban antes de dar por buena una composición. No son estilo: cada una es una manera
#: concreta en la que juntar material de dos casos produciría un paciente que no puede existir, y las cinco se
#: midieron sobre el material real de una familia de este repositorio antes de escribirse (`TD-363`).
VOICE = "THE_NARRATION_VOICE_OF_EVERY_REUSED_SENTENCE_IS_THE_SAME"
COMORBIDITIES = "EVERY_COMORBIDITY_NAMED_IN_THE_NARRATIVE_IS_DECLARED_AND_EVERY_DECLARED_ONE_IS_NAMED"
PRONOUN = "NO_REUSED_SENTENCE_CARRIES_A_PRONOUN_THE_PATIENT_DOES_NOT_HAVE"
CONSCIOUSNESS = "THE_REUSED_NEUROLOGICAL_FINDING_COMES_FROM_A_CASE_WITH_THE_SAME_MENTAL_STATUS"
LATERALITY = "ALL_THE_REUSED_CLINICAL_MATERIAL_AGREES_ON_ONE_SIDE"
COHERENCE_CHECKS = (VOICE, COMORBIDITIES, PRONOUN, CONSCIOUSNESS, LATERALITY)

COHERENCE_MEANING = {
    VOICE: ("Un caso cuya historia la cuenta un tercero («His daughter reports…») no se puede mezclar con uno que "
            "la cuenta el paciente: el resultado sería una historia que cambia de narrador a media frase."),
    COMORBIDITIES: ("Si la narrativa nombra una enfermedad que el paciente no declara -- o al revés -- la lista de "
                    "antecedentes y la historia dicen cosas distintas del mismo paciente."),
    PRONOUN: "Una frase reusada con el pronombre del otro caso convierte al paciente en dos personas.",
    CONSCIOUSNESS: ("El examen neurológico describe el estado de consciencia, así que tiene que venir de un caso "
                    "cuya llegada declare el mismo: «sigue órdenes con lentitud» no es un paciente alerta."),
    LATERALITY: ("Los crepitantes, la radiografía y el ecógrafo tienen lado. Material de dos casos con lados "
                 "distintos produciría una neumonía en los dos pulmones y en ninguno."),
}

_PRONOUN_WORDS = {"female": ("he", "his", "him"), "male": ("she", "her", "hers")}
_SIDES = ("left", "right")


def _family_comorbidities(family: str) -> list:
    """El vocabulario de antecedentes de esta familia: los que sus casos ya declaran, y ninguno más."""
    return sorted({str(item) for variant in _family_variants(family)
                   for item in (dict(variant.get("patient") or {}).get("comorbidities") or ())})


def _sides_in(text: str) -> set:
    return {side for side in _SIDES if re.search(rf"(?<![A-Za-z]){side}(?![A-Za-z])", str(text), re.I)}


def coherence(configuration: Mapping) -> dict:
    """Si el material que esta composición junta puede convivir en un mismo paciente. Falla cerrado.

    Se mide sobre la composición antes de construir nada, y cada hallazgo nombra la frase, el caso de donde se
    reusa y qué regla rompe. Lo que esta capa NO puede comprobar se declara en el resultado: que cada hallazgo
    reusado concuerde con cada valor declarado de la llegada es exactamente lo que una revisión clínica mira, y
    aquí sólo se comprueba el par que el material de esta familia demostró que hace falta.
    """
    configuration = dict(configuration)
    family = str(configuration["family"])
    variants = {variant["id"]: variant for variant in _family_variants(family)}
    patient = dict(configuration["patient"])
    said = dict(configuration["narrative"])
    source = str(configuration.get("history_source") or "Patient")
    problems, sides, reused = [], set(), []

    for slot, chosen in sorted(dict(said["history"]).items()):
        for item in chosen:
            case_id = str(item["case"])
            text = _sentences_of(variants[case_id], "history", slot)[int(item.get("index", 0))]
            reused.append({"slot": f"history.{slot}", "case": case_id, "text": text})
            if str(variants[case_id].get("history_source")) != source:
                problems.append({"check": VOICE, "slot": f"history.{slot}", "case": case_id,
                                 "why": (f"{case_id} la cuenta {variants[case_id].get('history_source')} y este "
                                         f"paciente la cuenta {source}")})
    for system, chosen in sorted(dict(said["examination"]).items()):
        case_id = str(chosen["case"])
        text = _sentences_of(variants[case_id], "examination", system)[0]
        reused.append({"slot": f"examination.{system}", "case": case_id, "text": text})
        if system == "Neurological":
            mental = str(dict(variants[case_id].get("observable") or {}).get("mental_status"))
            if mental != str(dict(configuration["arrival"])["mental_status"]):
                problems.append({"check": CONSCIOUSNESS, "slot": "examination.Neurological", "case": case_id,
                                 "why": (f"{case_id} llega {mental} y esta configuración declara "
                                         f"{dict(configuration['arrival'])['mental_status']}")})
    reused.append({"slot": "presentation", "case": str(said["presentation_from"]),
                   "text": _sentences_of(variants[str(said["presentation_from"])], "presentation", None)[0]})
    # el material clínico reusado de los estudios tiene lado igual que las frases
    anchor = variants[str(configuration["anchor_case"])]
    import clinical_cases as cc
    studies = [str(dict(dict(anchor["investigations"])["chest_xray"])["result"]["report"]),
               json.dumps(cc.POCUS[family][int(dict(configuration["studies"])["pocus_index"])], ensure_ascii=False)]

    for item in reused:
        found = _sides_in(item["text"])
        # la presentación se recompone: su pronombre lo arregla la plantilla y no se cuenta aquí
        if item["slot"] != "presentation":
            for word in _PRONOUN_WORDS[str(patient["sex"])]:
                if re.search(rf"(?<![A-Za-z]){word}(?![A-Za-z])", item["text"], re.I):
                    problems.append({"check": PRONOUN, "slot": item["slot"], "case": item["case"],
                                     "why": f"la frase dice «{word}» y el paciente es {patient['sex']}"})
                    break
        sides |= found
    for text in studies:
        sides |= _sides_in(text)
    if len(sides) > 1:
        problems.append({"check": LATERALITY, "sides": sorted(sides),
                         "why": "el material reusado y los estudios no coinciden en el lado"})

    vocabulary = _family_comorbidities(family)
    declared = [str(item) for item in patient["comorbidities"]]
    narrative_text = " ".join(item["text"] for item in reused).lower()
    named = [item for item in vocabulary if item.lower() in narrative_text]
    for item in named:
        if item not in declared:
            problems.append({"check": COMORBIDITIES, "comorbidity": item,
                             "why": "la narrativa la nombra y el paciente no la declara"})
    for item in declared:
        if item in vocabulary and item not in named:
            problems.append({"check": COMORBIDITIES, "comorbidity": item,
                             "why": "el paciente la declara y ninguna frase reusada la nombra"})

    found = {
        "schema": "synthetic_case_coherence_v1", "family": family,
        "checks": list(COHERENCE_CHECKS),
        "history_source": source,
        "sides_in_the_reused_material": sorted(sides),
        "comorbidity_vocabulary_of_the_family": vocabulary,
        "comorbidities_declared": declared,
        "comorbidities_named_in_the_narrative": named,
        "problems": problems,
        "coherent": not problems,
        "what_it_cannot_check": ("Que cada hallazgo reusado concuerde con cada valor declarado de la llegada. Se "
                                 "comprueba el par que el material de esta familia demostró que hace falta -- el "
                                 "examen neurológico contra el estado mental -- y el resto es lo que una revisión "
                                 "clínica mira. Esta capa no la sustituye."),
    }
    if problems:
        raise IncoherentComposition(
            f"{configuration.get('identifier')}: " + "; ".join(
                f"{item['check']}: {item['why']}" for item in problems))
    return found


# == 3 · el caso ====================================================================================================
def build_case(configuration: Mapping, *, program: Mapping | None = None) -> dict:
    """El caso candidato, construido con el CONSTRUCTOR REAL del simulador y marcado como sintético.

    ``clinical_cases._case`` es lo que construye cada caso del banco, así que su firma es el contrato: un caso de
    aquí tiene la misma forma que uno del banco y no una parecida. Lo que lo distingue es que no está en el banco y
    lo dice de sí mismo.
    """
    import clinical_cases as cc
    program = _require_authorized(dict(program or cr.emergency_medicine()))
    configuration = dict(configuration)
    coherent = coherence(configuration)
    physiology = initial_physiology(configuration)
    told = narrative(configuration)
    patient = dict(configuration["patient"])
    arrival = dict(configuration["arrival"])
    labs = dict(configuration["labs"])
    studies = dict(configuration["studies"])
    observable = cc._observable(
        arrival["sbp"], arrival["dbp"], arrival["hr"], arrival["spo2"], arrival["respiratory_rate"],
        wob=arrival["work_of_breathing"], crt=arrival["crt"], extremities=arrival["extremities"],
        mental=arrival["mental_status"], temperature=arrival["temperature_c"],
        glucose=arrival["glucose_mg_dl"], perfusion=arrival["peripheral_perfusion"])
    anchor = cc.variant_by_id(str(configuration["anchor_case"]))
    if anchor is None:
        raise SyntheticCaseError(f"{configuration['anchor_case']!r} no es un caso del banco")
    anchor_studies = dict(anchor["investigations"])
    case = cc._case(
        str(configuration["identifier"]), str(configuration["family"]),
        patient["age"], patient["sex"], list(patient["comorbidities"]),
        told["presentation"],
        cc._history(told["history"]["chief_complaint"], told["history"]["associated_symptoms"],
                    told["history"]["medical_history"], told["history"]["medications"],
                    told["history"]["onset"], told["history"]["risk_factors"],
                    **{key: value for key, value in told["history"].items()
                       if key not in ("chief_complaint", "associated_symptoms", "medical_history",
                                      "medications", "onset", "risk_factors")}),
        told["examination"], observable,
        cc._investigations(
            observable, lactate=labs["lactate"], hemoglobin=labs["hemoglobin"], wbc=labs["wbc"],
            creatinine=labs["creatinine"], bun=labs["bun"], troponin=labs["troponin"],
            abg=tuple(studies["abg"]), vbg=tuple(studies["vbg"]),
            # el POCUS y la radiografía son informes clínicos: se reusan literalmente del caso ancla, como la
            # narrativa, y no se escriben aquí
            pocus=cc.POCUS[str(configuration["family"])][int(studies["pocus_index"])],
            chest_xray=(anchor_studies["chest_xray"]["result"]["report"])),
        # el diagnóstico, los hallazgos que separan el caso y el foco docente son del caso ancla, literales
        anchor["faculty"]["diagnosis"], list(anchor["faculty"]["discriminating_findings"]),
        anchor["faculty"]["management_focus"], list(anchor["faculty"]["review_questions"]),
        list(configuration["definitive_actions"]),
        visual=cc._visual(**dict(configuration["visual"])))
    case["patient"]["body"] = {"weight_kg": configuration["body"]["weight_kg"], "weight_how": "measured",
                               "weight_by": "at triage", "height_m": configuration["body"]["height_m"],
                               "height_how": "measured", "height_by": "at triage"}
    case["synthetic"] = {
        "state": SYNTHETIC_CANDIDATE,
        "generated_by": MODULE_VERSION,
        "generated_from": {"program_id": program.get("program_id"),
                           "competency": str(configuration["competency"]),
                           "use_decision": dict(cr.use_decision_of(program) or {}).get("decision_id")},
        "anchor_case": str(configuration["anchor_case"]),
        "narrative_provenance": {"reused_verbatim": told["reused_verbatim"],
                                 "recomposed_by_a_template": told["recomposed_by_a_template"],
                                 "cases_it_reuses": told["cases_it_reuses"]},
        "physiology_provenance": {"copied": physiology["copied"],
                                  "inside_the_range": physiology["inside_the_range"]},
        "coherence_checks": list(coherent["checks"]),
        "history_source": coherent["history_source"],
        "model_calls": 0,
        "registered_in_the_bank": False,
        "clinically_validated": False,
        "usable_with_residents": False,
        "what_this_is_not": ("Un caso del banco. No está en `clinical_cases.FAMILIES`, no es un candidato de "
                             "revisión, no está en el banco de evaluación y ninguna pantalla puede abrirlo. Nadie "
                             "ha validado su medicina."),
    }
    return case


def case_digest(case: Mapping) -> dict:
    """La huella del caso candidato sobre sus bytes canónicos. Dos construcciones iguales dan la misma."""
    body = json.dumps(case, sort_keys=True, ensure_ascii=False, separators=(",", ":"), default=str)
    return {"algorithm": "sha256", "digest": hashlib.sha256(body.encode("utf-8")).hexdigest(),
            "bytes": len(body.encode("utf-8")), "identifier": dict(case).get("id")}


def _variant_by_id_refuses(identifier: str) -> bool:
    """Si la puerta por la que la aplicación resuelve un identificador rechaza éste. La excepción ES la medición."""
    import clinical_cases as cc
    try:
        cc.variant_by_id(str(identifier))
    except KeyError:
        return True
    return False


def nothing_was_registered(case: Mapping) -> dict:
    """Que el caso no entró en ninguna parte donde la aplicación pueda encontrarlo. Medido, no prometido."""
    import case_assessment_bank
    import clinical_cases as cc
    identifier = str(dict(case).get("id"))
    bank = [variant["id"] for family in cc.FAMILIES.values() for variant in family["variants"]]
    candidates = [item["id"] for item in cc.review_candidates()]
    return {
        "schema": "synthetic_case_registration_v1", "identifier": identifier,
        "in_clinical_cases_families": identifier in bank,
        "in_review_candidates": identifier in candidates,
        "in_the_assessment_bank": identifier in case_assessment_bank.CASES,
        # ``variant_by_id`` es la puerta por la que la aplicación resuelve un identificador, y para éste LEVANTA:
        # un identificador que no está en el banco no se puede abrir, y la excepción es la medición
        "variant_by_id_refuses_it": _variant_by_id_refuses(identifier),
        "registered_anywhere": any((identifier in bank, identifier in candidates,
                                    identifier in case_assessment_bank.CASES)),
        "what_it_means": ("La selección del residente y la dirección de caso docente leen el banco; el entorno de "
                          "revisión lee además los candidatos de revisión. Un caso que no está en ninguno de los "
                          "dos no se puede abrir desde ninguna pantalla."),
    }


# == 4 · las oportunidades, derivadas de una competencia ============================================================
def opportunities(configuration: Mapping, *, program: Mapping | None = None) -> dict:
    """Qué oportunidades de observación ofrecería este caso, derivadas de la competencia y NO declaradas.

    Los comportamientos y el campo del registro de cada uno salen de la capa que ya los mide
    (``test_case_opportunity_blueprint_analysis.observation_plan``). La declaración que el caso necesitaría se
    **propone** con los tres campos que este repositorio exige, tomados de las palabras de la propia competencia, y
    se queda en propuesta: declarar una oportunidad es una decisión docente, caso por caso.
    """
    import competency_mapping
    import observation_opportunities
    import test_case_opportunity_blueprint_analysis as blueprint
    program = _require_authorized(dict(program or cr.emergency_medicine()))
    configuration = dict(configuration)
    code = str(configuration["competency"])
    plan = blueprint.observation_plan(program, code, family=str(configuration["family"]))
    mapping = competency_mapping.mapping_for_challenge(code)
    components = [str(item.get("component_observed")) for item in mapping.get("competency_mapping") or ()
                  if item.get("component_observed")]
    conditions = [str(item.get("evidence_condition")) for item in mapping.get("competency_mapping") or ()
                  if item.get("evidence_condition")]
    return {
        "schema": "synthetic_case_opportunities_v1",
        "program_id": program.get("program_id"),
        "competency": plan["competency"],
        "behaviors": plan["behaviors"],
        "behaviors_bound": plan["behaviors_bound"],
        "behaviors_no_field_can_carry_yet": plan["behaviors_no_field_can_carry_yet"],
        "minimum_turns_the_encounter_must_allow": plan["minimum_turns_the_encounter_must_allow"],
        "proposed_declaration": {
            # los tres campos que ``observation_opportunities`` exige de un «sí», en el vocabulario del repositorio
            "opportunity": None,
            "rationale": (f"El caso ofrece intervenciones definitivas que el motor ejecuta "
                          f"({', '.join(sorted(configuration['definitive_actions']))}) y continúa después de cada "
                          f"una, de modo que la respuesta observada existe y puede informar la decisión siguiente."),
            "observable_component": "; ".join(components) or None,
            "expected_evidence": tuple(f"{item['behavior_id']}: {', '.join(item['records_in'])}"
                                       for item in plan["behaviors"] if item["bound"]),
            "evidence_condition_of_the_document": conditions,
        },
        "state": PROPOSED_NOT_DECLARED,
        "the_vocabulary_it_would_have_to_use": {"states": list(observation_opportunities.STATES),
                                                "when_yes": list(observation_opportunities._NEEDS["yes"]),
                                                "when_no": list(observation_opportunities._NEEDS["no"])},
        "what_this_is_not": ("Una oportunidad declarada. Mientras nadie la declare, "
                             "``observation_opportunities.resolve`` no lee nada de este caso, y una oportunidad "
                             "declarada tampoco sería un desempeño observado."),
        "approval": NOT_APPROVED,
    }


# == 5 · las trayectorias alternativas, corridas de verdad ==========================================================
#: Los manejos que se corren sobre el caso candidato, escritos como los escribiría un residente. La categoría es
#: **autorada y propuesta**, igual que las de los diez caminos de GI: no es de la persona docente, no es del
#: residente y no es un puntaje.
TRAJECTORIES: dict = {
    "pneumonia": {
        "A": {"short": "Antibiótico y oxígeno, después volumen", "category": "REASONABLE",
              "orders": ("Give piperacillin-tazobactam 4.5 g IV. Give oxygen by nasal cannula at 4 L/min. "
                         "Reassess in 15 minutes.",
                         "Give 1 liter of lactated Ringer's IV. Reassess in 15 minutes."),
              "expected": ("la saturación sube con el oxígeno en el primer turno y la perfusión mejora cuando "
                           "llega el volumen")},
        "B": {"short": "Oxígeno y volumen, después antibiótico", "category": "REASONABLE",
              "orders": ("Give oxygen by nasal cannula at 4 L/min. Give 1 liter of lactated Ringer's IV. "
                         "Reassess in 15 minutes.",
                         "Give piperacillin-tazobactam 4.5 g IV. Reassess in 15 minutes."),
              "expected": ("la saturación y la perfusión mejoran en el primer turno, en otro orden y con el mismo "
                           "destino")},
        "C": {"short": "Sólo oxígeno y esperar", "category": "INCOMPLETE",
              "orders": ("Give oxygen by nasal cannula at 4 L/min. Reassess in 15 minutes.",
                         "Reassess in 15 minutes."),
              "expected": "la saturación sube y la perfusión no: sin volumen el curso se separa de los otros dos"},
    },
}

#: Las variables observables cuyo curso se compara entre trayectorias.
COURSE_FIELDS = ("sbp", "dbp", "hr", "spo2", "respiratory_rate", "crt")


@functools.lru_cache(maxsize=4)
def _anchor_state(family: str, anchor_case: str, seed: int = SEED) -> str:
    """El estado de un encuentro REAL de esta familia, generado por la ruta real y en modo autorado.

    Se guarda serializado para que la caché no entregue el mismo objeto mutable a dos trayectorias: cada corrida
    parte de una copia propia.
    """
    import encounter_generator
    import pilot_acceptance as pa
    from test_curriculum_trajectories import load_engine
    found = encounter_generator.generate_encounter(
        pa.LAUNCH[str(family)], load_engine()["INITIAL_STATE"], seed=int(seed), family_id=str(family),
        variant_id=str(anchor_case), generation_mode="authored")
    return json.dumps(found["state"], sort_keys=True)


def _substitute(state: Mapping, case: Mapping, *, challenge_id: str, seed: int = SEED) -> dict:
    """El estado del encuentro con el caso candidato dentro, por el mismo camino que lo pone el generador real.

    Se recalcula exactamente lo que el generador deriva del caso -- el identificador del encuentro, la llegada, las
    variables ocultas de perfusión, la especificación congelada y su huella -- y nada más. Que la sustitución sea
    fiel no se promete: ``substitution_is_faithful`` la aplica con el caso del PROPIO encuentro y comprueba que
    reproduce su estado byte por byte.
    """
    from cognitive_catalog import BIAS_CHALLENGES, BIAS_CONTEXTS
    state = deepcopy(dict(state))
    case = deepcopy(dict(case))
    context = deepcopy(BIAS_CONTEXTS.get(BIAS_CHALLENGES[str(challenge_id)]["bias_id"], {}))
    presentation = case["presentation"]
    if context.get("prime_text"):
        presentation = context["prime_text"] + "\n\n" + presentation
    state["case_id"] = "CE-" + hashlib.sha256(f"{int(seed)}:{case['id']}".encode()).hexdigest()[:10]
    state["observable"] = deepcopy(case["observable"])
    state["ecg_profile"] = case["ecg_profile"]
    observable, hidden = state["observable"], state["hidden"]
    hidden.update(effective_map=(observable["sbp"] + 2 * observable["dbp"]) / 3,
                  tissue_perfusion=.8 if observable.get("crt", 2) <= 2 else .3,
                  oxygen_delivery=.8 if observable.get("spo2", 95) >= 94 else .4,
                  pulmonary_congestion=.65 if state["engine_family"] == "pulmonary_edema" else 0,
                  cardiac_output_index=.7 if observable.get("crt", 2) <= 2 else .35,
                  effective_volume=.7, fluid_tolerance=.5, contractile_reserve=1.0)
    spec = state["encounter_spec"]
    spec.update(variant_id=case["id"], patient_facts=deepcopy(case["patient"]), clinical_case=case,
                visual_profile=deepcopy(case["visual_profile"]), ecg_profile=case["ecg_profile"],
                initial_observable=deepcopy(observable), presentation=presentation)
    spec.pop("content_sha256", None)
    spec["content_sha256"] = hashlib.sha256(
        json.dumps(spec, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest()
    state["encounter_spec"] = deepcopy(spec)
    state["encounter_facts"] = deepcopy(case["patient"])
    return state


def substitution_is_faithful(family: str, anchor_case: str) -> dict:
    """El control de identidad: sustituir el caso del propio encuentro reproduce su estado byte por byte.

    Es lo que hace que ``_substitute`` no sea un segundo generador. Si el generador real cambiara lo que deriva de
    un caso, esto deja de cuadrar y una prueba lo dice, en vez de que un encuentro sintético corra con un estado
    silenciosamente distinto del de un encuentro real.
    """
    import pilot_acceptance as pa
    state = json.loads(_anchor_state(str(family), str(anchor_case)))
    again = _substitute(state, state["encounter_spec"]["clinical_case"], challenge_id=pa.LAUNCH[str(family)])
    return {"schema": "synthetic_substitution_identity_v1", "family": str(family), "anchor_case": str(anchor_case),
            "identical": again == state,
            "fields_that_differ": sorted(key for key in set(again) | set(state)
                                         if again.get(key) != state.get(key)),
            "what_it_proves": ("Que la sustitución deriva del caso exactamente lo que deriva el generador real: "
                               "aplicada con el caso del propio encuentro, no cambia un byte.")}


class SyntheticEncounter:
    """Un encuentro de desarrollo sobre un caso candidato, por la ruta de órdenes real de la página.

    Es ``pilot_acceptance.Encounter`` -- el lector congelado, la tubería de órdenes, el libro y el motor heredado --
    con una sola diferencia: su estado se construye desde un caso que no está en el banco. No abre sesión de
    sombra, no toca ninguna autoridad y no escribe nada.
    """

    def __init__(self, case: Mapping, *, seed: int = SEED):
        import pilot_acceptance as pa
        case = deepcopy(dict(case))
        family = str(dict(case.get("engine") or {}).get("family"))
        base = json.loads(_anchor_state(family, str(dict(case.get("synthetic") or {}).get("anchor_case"))))
        self._delegate = pa.Encounter.__new__(pa.Encounter)
        self._delegate.variant = case["id"]
        self._delegate.state = _substitute(base, case, challenge_id=pa.LAUNCH[family], seed=seed)
        self._delegate.arrival = deepcopy(self._delegate.state["observable"])
        self._delegate.ledger, self._delegate.entries, self._delegate._turns = [], [], 0

    @property
    def state(self) -> dict:
        return self._delegate.state

    @property
    def minute(self) -> int:
        return self._delegate.minute

    @property
    def entries(self) -> list:
        return self._delegate.entries

    def order(self, text: str) -> dict:
        return self._delegate.order(text)

    def course(self) -> dict:
        observable = dict(self.state.get("observable") or {})
        return {"minute": self.minute, **{name: observable.get(name) for name in COURSE_FIELDS}}


def run_trajectory(case: Mapping, trajectory_id: str) -> dict:
    """Un manejo corrido sobre el caso candidato, con lo que el encuentro devolvió y nada más.

    Las clases de orden son las que el **lector real** leyó de ese texto, no etiquetas puestas a mano; el curso es
    el observable del encuentro al final de cada turno.
    """
    case = dict(case)
    family = str(dict(case.get("engine") or {}).get("family"))
    declared = dict((TRAJECTORIES.get(family) or {}).get(str(trajectory_id)) or {})
    if not declared:
        raise SyntheticCaseError(f"{trajectory_id!r} no es un manejo declarado para {family}")
    encounter = SyntheticEncounter(case)
    course, turns, classes = [encounter.course()], [], []
    for text in declared["orders"]:
        entry = encounter.order(text)
        read = [order["class"] for order in entry["orders"]]
        classes += read
        turns.append({"text": text, "executed": bool(entry["executed"]),
                      "clarification": entry["clarification"],
                      "order_classes_the_reader_read": read,
                      "fates": sorted({order["fate"] for order in entry["orders"]})})
        course.append(encounter.course())
    return {
        "schema": "synthetic_case_trajectory_v1", "trajectory": str(trajectory_id),
        "short": declared["short"], "category_proposed": declared["category"],
        "expected_before_it_ran": declared["expected"],
        "case_id": case["id"], "family": family,
        "turns": turns, "course": course,
        "order_classes": sorted(set(classes) - {"reassessment"}),
        # el CONJUNTO de clases puede coincidir entre dos manejos que se diferencian en el orden: la secuencia por
        # turnos es lo que lo muestra, y por eso va junto al conjunto y no en su lugar
        "order_classes_by_turn": [[name for name in turn["order_classes_the_reader_read"]
                                   if name != "reassessment"] for turn in turns],
        "every_turn_executed": all(item["executed"] for item in turns),
        "final": course[-1],
        "state": RUN_NOT_REVIEWED,
        "authority": ("El motor heredado, que es la única autoridad en tiempo de ejecución "
                      "(COMMON_CORE_RUNTIME_AUTHORITY = False). Ninguna autoridad de desarrollo se abrió aquí."),
    }


def not_a_single_sequence(case: Mapping) -> dict:
    """La prohibición del encargo, medida sobre lo que el motor hizo con este caso candidato.

    Tres preguntas distintas, y las tres hacen falta:

    * **¿hay más de una secuencia?** Dos manejos cuyas clases de orden difieren;
    * **¿llegan al mismo sitio?** Sus cursos finales se parecen en las variables comparadas -- si sólo una secuencia
      resolviera el caso, el otro manejo no llegaría;
    * **¿el motor distingue?** Un tercer manejo, incompleto, se separa de los dos -- si todo diera igual, la
      igualdad de los dos primeros no probaría nada.
    """
    case = dict(case)
    family = str(dict(case.get("engine") or {}).get("family"))
    supported = sorted(dict(case.get("engine") or {}).get("definitive_actions") or ())
    if len(supported) < 2:
        raise SingleSequenceRefused(
            f"{family}: el caso declara {len(supported)} intervención(es) definitiva(s), así que se resolvería por "
            f"una sola secuencia")
    runs = {name: run_trajectory(case, name) for name in sorted(TRAJECTORIES[family])}
    reasonable = [name for name, item in runs.items() if item["category_proposed"] == "REASONABLE"]
    if len(reasonable) < 2:
        raise SingleSequenceRefused(f"{family}: menos de dos manejos razonables declarados")
    first, second = runs[reasonable[0]], runs[reasonable[1]]
    others = [name for name in runs if name not in reasonable]
    distance = {name: round(abs(first["final"][name] - second["final"][name]), 3) for name in COURSE_FIELDS}
    spread = {name: {key: runs[key]["final"][name] for key in runs} for name in COURSE_FIELDS}
    separated = {name: {field: round(abs(first["final"][field] - runs[name]["final"][field]), 3)
                        for field in COURSE_FIELDS} for name in others}
    return {
        "schema": "synthetic_case_plurality_v1", "case_id": case["id"], "family": family,
        "definitive_interventions_the_case_declares": supported,
        "trajectories_run": sorted(runs),
        "order_class_sets": {name: item["order_classes"] for name, item in runs.items()},
        "order_class_sequences": {name: item["order_classes_by_turn"] for name, item in runs.items()},
        "the_two_reasonable_managements_differ": (
            first["order_classes_by_turn"] != second["order_classes_by_turn"]),
        "and_they_give_the_same_orders_in_a_different_order": (
            first["order_classes"] == second["order_classes"]
            and first["order_classes_by_turn"] != second["order_classes_by_turn"]),
        "they_reach_a_comparable_state": {"distance": distance,
                                          "compared": [reasonable[0], reasonable[1]]},
        "the_incomplete_management_separates": separated,
        "final_spread": spread,
        "every_turn_executed": all(item["every_turn_executed"] for item in runs.values()),
        "state": RUN_NOT_REVIEWED,
        "what_this_is_not": ("Una revisión. Las trayectorias se corrieron y ninguna persona docente las ha mirado, "
                             "así que esto no es el estado «corridas y revisadas» que la capa de los planos exige, "
                             "y la categoría propuesta de cada manejo no es un juicio ni un puntaje."),
    }


# == 6 · sin modelo, sin red, sin gasto =============================================================================
def deterministic_and_free() -> dict:
    """Que no hay modelo, red ni gasto en ninguna ruta de este módulo, medido sobre su propio AST."""
    tree = ast.parse((ROOT / pathlib.Path(__file__).name).read_text(encoding="utf-8"))
    imported = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported |= {alias.name.split(".")[0] for alias in node.names}
        elif isinstance(node, ast.ImportFrom) and node.module:
            imported.add(node.module.split(".")[0])
    offenders = sorted(imported & {name.split(".")[0] for name in FORBIDDEN_IMPORTS})
    return {"schema": "synthetic_case_cost_v1", "module": pathlib.Path(__file__).name,
            "imports": sorted(imported), "forbidden_imports_found": offenders,
            "model_calls": 0, "network_calls": 0, "paid_calls": 0,
            "free_of_models_and_network": not offenders,
            "statement": ("La narrativa se compone de material ya publicado de este repositorio y de plantillas "
                          "declaradas aquí. No hay llamada a ningún modelo, ninguna llamada de red y ningún gasto.")}


# == 7 · el candidato generado de extremo a extremo =================================================================
#: La configuración del primer caso candidato sintético. Cada frase que entra en su narrativa se nombra por el caso
#: y el campo de donde se reusa; cada número de su llegada cae dentro de la envolvente de la familia; y su
#: competencia es la del programa de referencia que el encargo autorizó para desarrollo formativo.
CANDIDATE_CONFIGURATION: dict = {
    "identifier": "synthetic_pneumonia_61f_candidate_v1",
    "family": "pneumonia",
    "anchor_case": "pneumonia_46f",
    "competency": "R1-04",
    "training_level": 1,
    "definitive_actions": ("antibiotics", "oxygen", "fluid"),
    "patient": {"age": 61, "sex": "female", "comorbidities": ("rheumatoid arthritis",)},
    "history_source": "Patient",
    # dentro de la envolvente: 92-96 de sistólica, 108-118 de frecuencia, 89-91 de saturación, 28-30 de frecuencia
    # respiratoria, 37.8-39.1 de temperatura, 126-152 de glucosa (medido, no supuesto)
    "arrival": {"sbp": 94, "dbp": 59, "hr": 114, "spo2": 90, "respiratory_rate": 29, "crt": 4,
                "temperature_c": 38.6, "glucose_mg_dl": 140, "work_of_breathing": "Increased",
                "extremities": "Cool", "mental_status": "Alert", "peripheral_perfusion": "impaired"},
    "labs": {"lactate": 3.5, "hemoglobin": 12.6, "wbc": 18.0, "creatinine": 1.5, "bun": 18, "troponin": 12},
    "body": {"weight_kg": 68, "height_m": 1.63},
    "studies": {"abg": (7.42, 31, 60), "vbg": (7.38, 38), "pocus_index": 0},
    "visual": {"shock": True},
    "narrative": {
        "presentation_from": "pneumonia_46f",
        # La historia la cuenta el paciente, así que sólo puede reusar frases de un caso cuya historia cuente el
        # paciente: la del varón de 83 años la cuenta su hija, y la compuerta de la voz la rechaza (`TD-363`).
        "history": {
            "chief_complaint": ({"case": "pneumonia_46f", "index": 0},),
            "associated_symptoms": ({"case": "pneumonia_46f", "index": 0},
                                    {"case": "pneumonia_46f", "index": 1}),
            "medical_history": ({"case": "pneumonia_46f", "index": 0},),
            "medications": ({"case": "pneumonia_46f", "index": 0},),
            "onset": ({"case": "pneumonia_46f", "index": 0},),
            "risk_factors": ({"case": "pneumonia_46f", "index": 0},),
            "breathing": ({"case": "pneumonia_46f", "index": 0},),
            "chest_pain": ({"case": "pneumonia_46f", "index": 0},),
            "oral_intake": ({"case": "pneumonia_46f", "index": 0},),
            "urinary_symptoms": ({"case": "pneumonia_46f", "index": 0},),
            "bleeding": ({"case": "pneumonia_46f", "index": 0},),
        },
        # El examen es la voz de quien explora, no la del paciente, así que sí puede mezclar: el abdomen viene del
        # otro caso de la familia. El respiratorio no puede -- el suyo es del lado izquierdo y la radiografía y el
        # ecógrafo de este candidato son del derecho -- y el neurológico tampoco, porque describe a un paciente
        # somnoliento y esta llegada declara alerta. Las dos cosas las rechazan sus compuertas.
        "examination": {"Cardiac": {"case": "pneumonia_83m"}, "Respiratory": {"case": "pneumonia_46f"},
                        "Abdomen": {"case": "pneumonia_83m"}, "Neurological": {"case": "pneumonia_46f"}},
    },
}


def generated_candidate(*, program: Mapping | None = None, run: bool = True) -> dict:
    """El caso candidato de extremo a extremo: autorización, narrativa, fisiología, oportunidades y trayectorias.

    ``run=False`` deja fuera las corridas del motor, que son lo caro: todo lo demás es inmediato y determinista.
    """
    program = dict(program or cr.emergency_medicine())
    case = build_case(CANDIDATE_CONFIGURATION, program=program)
    found = {
        "schema": "synthetic_case_candidate_v1", "version": MODULE_VERSION,
        "authorization": authorization(program),
        "configuration": deepcopy(CANDIDATE_CONFIGURATION),
        "narrative": narrative(CANDIDATE_CONFIGURATION),
        "initial_physiology": initial_physiology(CANDIDATE_CONFIGURATION),
        "opportunities": opportunities(CANDIDATE_CONFIGURATION, program=program),
        "case": case,
        "digest": case_digest(case),
        "registration": nothing_was_registered(case),
        "cost": deterministic_and_free(),
        "state": SYNTHETIC_CANDIDATE,
        "usable_with_residents": False, "clinically_validated": False, "approval": NOT_APPROVED,
        "what_this_is_not": ("Un caso de uso. Es un candidato sintético: no está en el banco, nadie validó su "
                             "medicina, ninguna oportunidad suya está declarada y no llega a ningún residente."),
    }
    if run:
        found["substitution_identity"] = substitution_is_faithful(
            CANDIDATE_CONFIGURATION["family"], CANDIDATE_CONFIGURATION["anchor_case"])
        found["plurality"] = not_a_single_sequence(case)
    return found


def report(*, run: bool = True) -> dict:
    """Todo lo de esta línea en una llamada, sobre el programa de referencia."""
    return {**generated_candidate(run=run),
            "schema": "synthetic_case_generation_report_v1",
            "arrival_envelope": arrival_envelope(CANDIDATE_CONFIGURATION["family"]),
            "trajectories_declared": {key: {name: item["short"] for name, item in value.items()}
                                      for key, value in TRAJECTORIES.items()},
            "stages_advanced": [], "cases_registered": [], "opportunities_declared": [],
            "deterministic": {"model_calls": 0, "random": False, "clock": False, "network_calls": 0}}
