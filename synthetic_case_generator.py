"""El generador de casos candidatos sintéticos, en un módulo de producción (`TD-505`).

POR QUÉ EXISTE. `TD-446` midió que la aplicación alcanzaba `clinical_core` por un camino no declarado: la cadena
curricular construía sus candidatos llamando a **módulos de análisis de prueba**, y uno de ellos lee el núcleo. La
página se descableó, y el registro escribió la condición para devolverla: **sacar el generador a un módulo de
producción e invertir la dependencia**. Esto es esa inversión, en su segunda mitad.

QUÉ ES. Las piezas que la cadena curricular necesita --la configuración del candidato, la envolvente del arribo,
la narrativa con procedencia por elemento, la fisiología inicial, las compuertas de coherencia, el caso, su
digesto, las oportunidades derivadas de una competencia y la comprobación de que nada se registró--. El módulo de
análisis las **importa de aquí** y nada cambia para quien ya las llamaba.

QUÉ NO HACE, y lo dicen sus propias guardas: no usa ningún modelo, no toca la red, no registra el caso en el
banco, en los candidatos de revisión ni en el banco de evaluación, y **ningún estado suyo autoriza el uso con
residentes**. No lee el núcleo común: lo mide una prueba en un intérprete limpio.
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
    (``case_opportunity_blueprint.observation_plan``). La declaración que el caso necesitaría se
    **propone** con los tres campos que este repositorio exige, tomados de las palabras de la propia competencia, y
    se queda en propuesta: declarar una oportunidad es una decisión docente, caso por caso.
    """
    import competency_mapping
    import observation_opportunities
    import case_opportunity_blueprint as blueprint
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
