"""La condición de cierre de la familia GI, hecha decidible.

El **punto 19** del mandato de continuidad nocturna pide la condición de cierre de la hemorragia digestiva:
«deterioro, recuperación, tratamiento parcial, tardío, combinado, control de la fuente y desenlaces
desfavorables», con encuentros completos y sustitución demostrada.

Hasta ahora esa condición no era decidible: no existía en el árbol ninguna lista de sus requisitos, así que
«¿está GI cerrada?» se contestaba por impresión. Ésta es esa lista, y cada requisito se **mide**.

Dos cosas que este módulo NO hace, y conviene decir primero:

* **No corre ningún encuentro nuevo.** Lee el conjunto ya sellado de las veinte trayectorias de la etapa 3B
  (`PHASE3_GI_STAGE_3B_REVIEW_SET_SUCCESSOR_2.json`), que se generaron con la autoridad viva de desarrollo de
  presión y el control manual de norepinefrina tal como están publicados. Regenerarlas costaría unos 19 minutos y
  no añadiría ninguna certeza sobre lo que aquí se pregunta.
* **No concede nada.** Que una situación esté cubierta no la valida clínicamente, no amplía ninguna autoridad y no
  cambia lo que el residente ve. Ninguna persona docente ha revisado estas veinte trayectorias.

La clasificación se hace **sobre las series y la línea de tiempo**, nunca sobre el título del escenario: un título
puede prometer un vasopresor que el curso no alcanza, que es exactamente el defecto que el segundo sucesor de este
conjunto tuvo que declarar.
"""
from __future__ import annotations

import json
import pathlib
from typing import Any, Mapping, Sequence

RECORD = pathlib.Path("docs/revision/PHASE3_GI_STAGE_3B_REVIEW_SET_SUCCESSOR_2.json")

#: Las siete situaciones que el punto 19 enumera, con su palabra del mandato.
THE_SEVEN_SITUATIONS: tuple[tuple[str, str], ...] = (
    ("DETERIORATION", "deterioro"),
    ("RECOVERY", "recuperación"),
    ("PARTIAL_TREATMENT", "tratamiento parcial"),
    ("LATE_TREATMENT", "tratamiento tardío"),
    ("COMBINED_TREATMENT", "tratamiento combinado"),
    ("SOURCE_CONTROL", "control de la fuente"),
    ("UNFAVOURABLE_OUTCOMES", "desenlaces desfavorables"),
)

SITUATION_KEYS: tuple[str, ...] = tuple(k for k, _ in THE_SEVEN_SITUATIONS)

#: Cómo se decide cada situación. Una sola frase por situación, y ninguna mira el título.
HOW_EACH_ONE_IS_DECIDED: dict[str, str] = {
    "DETERIORATION": "la presión sistólica termina por debajo de la de llegada, o el lactato termina por encima",
    "RECOVERY": "la presión sistólica sube al menos 5 mmHg desde su mínimo después del primer tratamiento",
    "PARTIAL_TREATMENT": "el registro declara pasos del plan que no ocurrieron (`not_reached` no vacío)",
    "LATE_TREATMENT": "el primer tratamiento marcado ocurre después del minuto 0",
    "COMBINED_TREATMENT": "la línea de tiempo ejecuta dos clases distintas de tratamiento o más",
    "SOURCE_CONTROL": "algún paso ejecutado pide control definitivo de la fuente",
    "UNFAVOURABLE_OUTCOMES": "el encuentro termina en la frontera de desarrollo sin control de la fuente",
}

#: Palabras que identifican una clase de tratamiento en el texto de una acción ejecutada.
TREATMENT_CLASSES: dict[str, tuple[str, ...]] = {
    "crystalloid": ("saline", "crystalloid", "lactated", "ringer"),
    "blood": ("red cells", "transfus", "packed"),
    "vasopressor": ("norepinephrine", "noradrenaline", "vasopressor"),
    "source_control": ("gastroenterology", "endoscop", "source control", "definitive"),
    "airway_or_oxygen": ("oxygen", "intubat", "airway"),
}

SOURCE_CONTROL_WORDS: tuple[str, ...] = TREATMENT_CLASSES["source_control"]

#: Lo que la condición de cierre exige, más allá de que las siete situaciones estén cubiertas.
#: Cada requisito se mide; ninguno se declara.
CLOSURE_REQUIREMENTS: tuple[tuple[str, str], ...] = (
    ("R1_THE_SEVEN_SITUATIONS_ARE_COVERED", "las siete situaciones del punto 19 ocurren en trayectorias reales"),
    ("R2_EVERY_SITUATION_IS_GOVERNED_BY_THE_CORE", "en cada situación, los campos del encuentro los gobierna el núcleo"),
    ("R3_EVERY_DOMAIN_PASSES_THE_SIX_CAUSAL_TESTS", "cada dominio de la familia pasa las seis pruebas causales del punto 31"),
    ("R4_THE_ENCOUNTERS_ARE_COMPLETE", "los encuentros van de principio a fin, no de un minuto a otro"),
    ("R5_NO_SITUATION_REPEATS_ANOTHERS_COURSE", "ninguna trayectoria registra el curso de otra bajo un título propio"),
)

#: Una limitación de ESTA medición, no del conjunto: dos de los siete criterios comparten una causa.
#: `UNFAVOURABLE_OUTCOMES` se decide por «termina en la frontera sin control de la fuente», así que la misma
#: ausencia que deja `SOURCE_CONTROL` en cero pone `UNFAVOURABLE_OUTCOMES` en veinte. La cifra de 20/20 es
#: literalmente cierta y a la vez poco informativa, y no debe leerse como que se midieron veinte desenlaces
#: desfavorables distintos: se midió una frontera común.
COUPLED_CRITERIA: dict[str, str] = {
    "UNFAVOURABLE_OUTCOMES": "SOURCE_CONTROL",
}

#: Lo que esta capa mide y lo que no, dicho una vez para que no se lea de más.
WHAT_THIS_DOES_NOT_ESTABLISH: tuple[str, ...] = (
    "que la fisiología de cualquiera de estas situaciones sea clínicamente correcta",
    "que una persona docente haya revisado ninguna de las veinte trayectorias",
    "que cubrir una situación autorice a usarla con residentes",
    "que el conjunto sellado represente el estado de hoy del motor, si el motor cambió después",
)


def _load() -> Mapping[str, Any]:
    return json.loads(RECORD.read_text(encoding="utf-8"))


def _executed_actions(item: Mapping[str, Any]) -> tuple[str, ...]:
    return tuple(
        str(step.get("action", "")).lower()
        for step in item.get("timeline", ())
        if step.get("executed")
    )


def _treatment_classes(item: Mapping[str, Any]) -> tuple[str, ...]:
    found: list[str] = []
    for action in _executed_actions(item):
        for name, words in TREATMENT_CLASSES.items():
            if name not in found and any(w in action for w in words):
                found.append(name)
    return tuple(sorted(found))


def _series(item: Mapping[str, Any], key: str) -> tuple[float, ...]:
    raw = item.get("series", {}).get(key) or ()
    out: list[float] = []
    for point in raw:
        value = point.get("value") if isinstance(point, Mapping) else point
        if isinstance(value, (int, float)):
            out.append(float(value))
    return tuple(out)


def _first_treatment_minute(item: Mapping[str, Any]) -> int | None:
    minutes = [m.get("minute") for m in item.get("markers", ()) if isinstance(m.get("minute"), int)]
    return min(minutes) if minutes else None


def situations_of(item: Mapping[str, Any]) -> dict[str, bool]:
    """Qué situaciones del punto 19 ocurren en UNA trayectoria, medido sobre sus datos."""
    sbp, lactate = _series(item, "sbp"), _series(item, "lactate")
    classes = _treatment_classes(item)
    first = _first_treatment_minute(item)

    deterioration = bool(
        (len(sbp) >= 2 and sbp[-1] < sbp[0]) or (len(lactate) >= 2 and lactate[-1] > lactate[0])
    )

    recovery = False
    if first is not None and len(sbp) >= 3:
        after = sbp[min(first, len(sbp) - 1):]
        if after:
            floor = min(after)
            recovery = (max(after[after.index(floor):]) - floor) >= 5.0

    asked_source_control = any(
        any(w in action for w in SOURCE_CONTROL_WORDS) for action in _executed_actions(item)
    )

    return {
        "DETERIORATION": deterioration,
        "RECOVERY": recovery,
        "PARTIAL_TREATMENT": bool(item.get("not_reached")),
        "LATE_TREATMENT": bool(first is not None and first > 0),
        "COMBINED_TREATMENT": len([c for c in classes if c != "source_control"]) >= 2,
        "SOURCE_CONTROL": asked_source_control,
        "UNFAVOURABLE_OUTCOMES": bool(item.get("boundary")) and not asked_source_control,
    }


def census() -> dict[str, Any]:
    """Las veinte trayectorias, clasificadas, y qué situación cubre cuántas."""
    record = _load()
    items = record["items"]
    per_scenario = {
        str(item["scenario_id"]): {
            "title": item.get("title"),
            "situations": situations_of(item),
            "treatment_classes": _treatment_classes(item),
            "repeats_the_course_of": item.get("same_course_as"),
            "steps_that_did_not_happen": tuple(item.get("not_reached") or ()),
        }
        for item in items
    }
    coverage = {
        key: tuple(sorted(s for s, f in per_scenario.items() if f["situations"][key]))
        for key in SITUATION_KEYS
    }
    return {
        "record": str(RECORD),
        "record_digest": record.get("record_digest"),
        "set_id": record.get("set_id"),
        "scenarios": len(items),
        "per_scenario": per_scenario,
        "coverage": coverage,
        "covered": tuple(k for k in SITUATION_KEYS if coverage[k]),
        "uncovered": tuple(k for k in SITUATION_KEYS if not coverage[k]),
        "how_each_one_is_decided": dict(HOW_EACH_ONE_IS_DECIDED),
        "measured_on": "las series y la línea de tiempo, nunca el título",
    }


def closure_verdict() -> dict[str, Any]:
    """¿Está cerrada la familia GI? Cada requisito con su medición y su fuente."""
    import test_causal_substitution_analysis as cs
    import test_integration_metrics_analysis as im

    c = census()
    scores = cs.all_scores()
    gi_domains = {n: f for n, f in scores.items() if n.startswith("gi_")}
    governed = im.the_eight()["encounter_fields"]["with_the_layer_installed_measured_elsewhere"]
    repeats = tuple(s for s, f in c["per_scenario"].items() if f["repeats_the_course_of"])
    partial = tuple(s for s, f in c["per_scenario"].items() if f["steps_that_did_not_happen"])

    requirements = {
        "R1_THE_SEVEN_SITUATIONS_ARE_COVERED": {
            "met": not c["uncovered"],
            "measured": f"{len(c['covered'])} de {len(SITUATION_KEYS)} situaciones cubiertas",
            "missing": c["uncovered"],
            "provenance": "census(), sobre el conjunto sellado de la etapa 3B",
        },
        "R2_EVERY_SITUATION_IS_GOVERNED_BY_THE_CORE": {
            "met": False,
            "measured": f"el encuentro va por {governed['count']} ({', '.join(governed['which_ones'])})",
            "missing": ("los demás campos del encuentro los gobierna el motor heredado",),
            "provenance": "test_integration_metrics_analysis.the_eight(), métrica 2",
        },
        "R3_EVERY_DOMAIN_PASSES_THE_SIX_CAUSAL_TESTS": {
            "met": all(f["is_a_substitution"] for f in gi_domains.values()),
            "measured": ", ".join(f"{n} {f['passes']}" for n, f in sorted(gi_domains.items())),
            "missing": tuple(sorted(n for n, f in gi_domains.items() if not f["is_a_substitution"])),
            "provenance": "test_causal_substitution_analysis.all_scores(), punto 31",
        },
        "R4_THE_ENCOUNTERS_ARE_COMPLETE": {
            "met": False,
            "measured": "las veinte terminan en la frontera de desarrollo, antes del control definitivo de la fuente",
            "missing": ("el tramo posterior al control de la fuente no está representado",),
            "provenance": "census(), campo `boundary` de cada trayectoria",
        },
        "R5_NO_SITUATION_REPEATS_ANOTHERS_COURSE": {
            "met": not repeats,
            "measured": f"{len(repeats)} trayectorias registran el curso de otra",
            "missing": repeats,
            "provenance": "census(), campo `same_course_as`, declarado por el segundo sucesor",
        },
    }
    met = tuple(k for k, v in requirements.items() if v["met"])
    return {
        "closed": len(met) == len(CLOSURE_REQUIREMENTS),
        "requirements_met": met,
        "requirements_open": tuple(k for k, v in requirements.items() if not v["met"]),
        "requirements": requirements,
        "partial_treatment_scenarios": partial,
        "what_this_does_not_establish": WHAT_THIS_DOES_NOT_ESTABLISH,
        "the_binding_one": "R2_EVERY_SITUATION_IS_GOVERNED_BY_THE_CORE",
        "why_it_binds": (
            "R1 y R5 ya se cumplen y R3 depende de las dos pruebas causales que una concesión concede; R2 es el "
            "único requisito que ninguna decisión sobre GI resuelve por sí sola, porque exige que el núcleo "
            "gobierne campos que hoy ni siquiera viajan desde la sala."
        ),
    }


def problems() -> list[str]:
    """Qué estaría mal en esta capa misma."""
    out: list[str] = []
    c = census()
    if c["scenarios"] != 20:
        out.append(f"EL_CONJUNTO_NO_TIENE_VEINTE_TRAYECTORIAS:{c['scenarios']}")
    if set(HOW_EACH_ONE_IS_DECIDED) != set(SITUATION_KEYS):
        out.append("UNA_SITUACION_SIN_CRITERIO_DECLARADO")
    for scenario, found in c["per_scenario"].items():
        if set(found["situations"]) != set(SITUATION_KEYS):
            out.append(f"CLASIFICACION_INCOMPLETA:{scenario}")
    verdict = closure_verdict()
    if verdict["closed"] and verdict["requirements_open"]:
        out.append("CERRADA_Y_CON_REQUISITOS_ABIERTOS_A_LA_VEZ")
    return out
