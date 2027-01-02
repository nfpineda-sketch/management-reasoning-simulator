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


#: El conjunto de revisión de 3B no es el único material de GI del árbol. El estudio del control de la fuente
#: produce cinco desenlaces por paciente —diez trayectorias— con su calendario por minuto, y sobre ellas ya
#: corren los once invariantes de coherencia. Tienen **otra forma**: no llevan línea de tiempo ni marcadores,
#: sino el minuto en que la hemostasia se logra, se pierde y se recupera. Leerlas exige su propio clasificador,
#: y por eso se declaran aparte en vez de mezclarlas en el mismo lector.
SOURCE_CONTROL_STUDY = "test_gi_source_control_closure"


def situations_of_an_outcome(minutes: Sequence[Mapping]) -> dict[str, bool]:
    """Qué situaciones ocurren en UN desenlace del control de la fuente, sobre su calendario por minuto."""
    controlled = next((m["controlled_at"] for m in minutes if m.get("controlled_at")), None)
    rebleeding = next((m["rebleeding_from_minute"] for m in minutes if m.get("rebleeding_from_minute")), None)
    repeat = next((m["repeat_haemostasis_at_minute"] for m in minutes if m.get("repeat_haemostasis_at_minute")), None)
    maps = tuple(float(m["map"]) for m in minutes if isinstance(m.get("map"), (int, float)))
    lactate = tuple(float(m["lactate"]) for m in minutes if isinstance(m.get("lactate"), (int, float)))

    recovery = False
    if controlled and len(maps) >= 3:
        after = maps[min(int(controlled), len(maps) - 1):]
        if after:
            floor = min(after)
            recovery = (max(after[after.index(floor):]) - floor) >= 5.0

    return {
        "DETERIORATION": bool((len(maps) >= 2 and maps[-1] < maps[0]) or (len(lactate) >= 2 and lactate[-1] > lactate[0])),
        "RECOVERY": recovery,
        # Una hemostasia parcial, o una que se pierde, es tratamiento parcial en el sentido del punto 19:
        # la medida se aplicó y no resolvió el problema.
        "PARTIAL_TREATMENT": bool(rebleeding) or bool(repeat),
        "LATE_TREATMENT": bool(controlled and int(controlled) > 0),
        # Estos desenlaces no llevan reanimación: su única intervención es el control de la fuente.
        "COMBINED_TREATMENT": bool(controlled and repeat),
        "SOURCE_CONTROL": bool(controlled),
        "UNFAVOURABLE_OUTCOMES": bool(rebleeding and not repeat),
    }


def source_control_census() -> dict[str, Any]:
    """Los cinco desenlaces por paciente, clasificados con las mismas siete situaciones.

    Cuesta unos seis segundos en total, medido: no hay razón de eficiencia para no mirarlos.
    """
    import test_gi_source_control_closure as source

    per_outcome: dict[str, Any] = {}
    for case_id in ("gi_bleed_57m", "gi_bleed_72f"):
        for name in source.OUTCOME_NAMES:
            minutes = source.series(case_id, name)["minutes"]
            per_outcome[f"{case_id}:{name}"] = {
                "situations": situations_of_an_outcome(minutes),
                "controlled_at": next((m["controlled_at"] for m in minutes if m.get("controlled_at")), None),
                "rebleeding_from_minute": next(
                    (m["rebleeding_from_minute"] for m in minutes if m.get("rebleeding_from_minute")), None),
            }
    coverage = {
        key: tuple(sorted(k for k, v in per_outcome.items() if v["situations"][key]))
        for key in SITUATION_KEYS
    }
    return {
        "study": SOURCE_CONTROL_STUDY,
        "trajectories": len(per_outcome),
        "per_outcome": per_outcome,
        "coverage": coverage,
        "in_the_faculty_review_set": False,
        "why_it_matters": (
            "Estas diez trayectorias existen, están comprobadas con los once invariantes y cubren justamente las "
            "dos situaciones que al conjunto de revisión le faltan. No es que el simulador no tenga control de la "
            "fuente: es que el paquete que las personas docentes verían no lo incluye."
        ),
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


def what_passes_the_boundary() -> dict[str, Any]:
    """Qué material de GI llega más allá de la frontera de desarrollo, y si eso es un encuentro.

    Hallazgo: las dos cosas no coinciden. El conjunto de revisión son **encuentros** —con sus pasos, lo que el
    residente pidió y lo que el motor ejecutó— y ninguno pasa la frontera. Los diez desenlaces del control de la
    fuente **sí** la pasan —llegan al minuto 240, con la hemostasia al 35, el resangrado al 80 y el sangrado de
    vuelta en su fracción completa— pero no son encuentros: no llevan intervenciones, pasos dados ni puntos de
    decisión. Son calendarios fisiológicos sin residente.

    Por eso R4 sigue abierto, y no por lo que se escribió primero —que nada pasara la frontera—, sino por una
    disyunción limpia: **lo que la pasa no es un encuentro, y lo que es un encuentro no la pasa.**
    """
    import test_gi_full_regeneration as gen
    import test_gi_source_control_closure as source

    rows: dict[str, Any] = {}
    for name in source.OUTCOME_NAMES:
        t = gen.source_control_trajectory("gi_bleed_57m", name)
        rows[name] = {
            "horizon_min": t["horizon_min"],
            "interventions": len(t["interventions"]),
            "steps_given": len(t["steps_given"]),
            "decision_points": len(t["decision_points"]),
            "is_an_encounter": bool(t["interventions"] or t["steps_given"] or t["decision_points"]),
        }
    return {
        "the_review_set": {"are_encounters": True, "pass_the_boundary": False,
                           "why": "todas declaran la frontera de desarrollo y terminan en ella"},
        "the_source_control_outcomes": {"are_encounters": any(r["is_an_encounter"] for r in rows.values()),
                                        "pass_the_boundary": True, "per_outcome": rows},
        "the_disjunction": (
            "lo que pasa la frontera no es un encuentro, y lo que es un encuentro no la pasa"
        ),
        "what_would_close_r4": (
            "un encuentro, con las decisiones del residente registradas, que siga después del control definitivo "
            "de la fuente. Hoy el control de la fuente es alcanzable en la página viva por la interconsulta de "
            "gastroenterología, y el piloto lo acota a propósito: la primera solicitud termina el encuentro en la "
            "frontera. Levantar esa barrera es una decisión docente, no de implementación."
        ),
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
    sc = source_control_census()
    todavia_sin_cubrir = tuple(k for k in c["uncovered"] if not sc["coverage"][k])
    partial = tuple(s for s, f in c["per_scenario"].items() if f["steps_that_did_not_happen"])

    requirements = {
        "R1_THE_SEVEN_SITUATIONS_ARE_COVERED": {
            "met": not todavia_sin_cubrir,
            "measured": (
                f"{len(SITUATION_KEYS) - len(todavia_sin_cubrir)} de {len(SITUATION_KEYS)} situaciones ocurren en "
                f"trayectorias reales: {len(c['covered'])} en el conjunto de revisión de 3B y las dos que le "
                f"faltaban, en los diez desenlaces del control de la fuente"
            ),
            "missing": todavia_sin_cubrir,
            "provenance": "census() y source_control_census(), dos formas de registro con su propio lector",
            "measured_over": ("el conjunto de revisión de 3B", SOURCE_CONTROL_STUDY),
        },
        "R2_EVERY_SITUATION_IS_GOVERNED_BY_THE_CORE": {
            "met": False,
            "measured": f"el encuentro va por {governed['count']} ({', '.join(governed['which_ones'])})",
            "missing": ("los demás campos del encuentro los gobierna el motor heredado",),
            "provenance": "test_integration_metrics_analysis.the_eight(), métrica 2",
            "measured_over": ("las ocho métricas del denominador",),
        },
        "R3_EVERY_DOMAIN_PASSES_THE_SIX_CAUSAL_TESTS": {
            "met": all(f["is_a_substitution"] for f in gi_domains.values()),
            "measured": ", ".join(f"{n} {f['passes']}" for n, f in sorted(gi_domains.items())),
            "missing": tuple(sorted(n for n, f in gi_domains.items() if not f["is_a_substitution"])),
            "provenance": "test_causal_substitution_analysis.all_scores(), punto 31",
            "measured_over": ("los dominios de la familia, no sus trayectorias",),
        },
        "R4_THE_ENCOUNTERS_ARE_COMPLETE": {
            "met": False,
            "measured": (
                "las veinte del conjunto son encuentros y terminan en la frontera de desarrollo; los diez "
                "desenlaces sí pasan la frontera —240 minutos, control al 35, resangrado al 80— pero no son "
                "encuentros: no llevan intervenciones, pasos ni puntos de decisión"
            ),
            "missing": ("un encuentro, con decisiones del residente, que pase la frontera",),
            "provenance": "census() y what_passes_the_boundary(), las dos fuentes",
            "measured_over": ("el conjunto de revisión de 3B", SOURCE_CONTROL_STUDY),
        },
        "R5_NO_SITUATION_REPEATS_ANOTHERS_COURSE": {
            "met": not repeats,
            "measured": f"{len(repeats)} trayectorias registran el curso de otra",
            "missing": repeats,
            "provenance": "census(), campo `same_course_as`, declarado por el segundo sucesor",
            "measured_over": ("el conjunto de revisión de 3B",),
        },
    }
    met = tuple(k for k, v in requirements.items() if v["met"])
    return {
        "closed": len(met) == len(CLOSURE_REQUIREMENTS),
        "requirements_met": met,
        "requirements_open": tuple(k for k, v in requirements.items() if not v["met"]),
        "requirements": requirements,
        "partial_treatment_scenarios": partial,
        "situations_missing_from_the_faculty_review_set": {
            "which_ones": c["uncovered"],
            "count": f"{len(c['covered'])} de {len(SITUATION_KEYS)} en el paquete que las personas docentes verían",
            "where_they_do_occur": SOURCE_CONTROL_STUDY,
            "why_this_is_not_the_same_as_R1": (
                "Que una situación ocurra en el árbol y que esté en el paquete de revisión son dos cosas. R1 "
                "pregunta lo primero y se cumple; esto mide lo segundo y no se cumple. Una revisión docente sobre "
                "el conjunto de 3B no podría pronunciarse sobre el control de la fuente ni sobre la consecuencia "
                "del retraso, aunque ambas estén representadas y comprobadas en otra parte del árbol."
            ),
        },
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
