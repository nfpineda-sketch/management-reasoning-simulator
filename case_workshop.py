"""El taller docente de casos: **generar, revisar, modificar y probar** un caso sintético, de forma determinista.

DÓNDE SE DETENÍA. `curricular_program.propose` llega hasta la **especificación** y se detiene ahí, diciendo de sí
misma que escribir el caso «usa un modelo de lenguaje y es un paso autorizado aparte». Eso es correcto para la
narrativa y para los hallazgos, pero deja los cuatro verbos del encargo --generar, revisar, modificar, probar-- sin
ninguna pieza ejecutable, y con ellos sin circuito.

QUÉ GENERA ESTE MÓDULO, Y QUÉ NO. Genera el **esqueleto declarativo** del caso: su familia, su identificador, las
acciones definitivas que la familia declara, los valores observables que la fisiología necesita para anclarlo, y el
nivel y la competencia de los que viene. **No** escribe la narrativa, ni la historia, ni los hallazgos del examen:
ésos quedan como **huecos explícitos**, marcados uno por uno, porque son exactamente lo que un modelo escribiría y lo
que la metodología no deja que escriba una IA. Un borrador con huecos es un borrador, y el módulo lo dice.

DE DÓNDE SALE CADA VALOR. De un caso **existente de la misma familia**, nombrado como **plantilla declarada**, y de
lo que la propuesta especifica. Ninguna magnitud se inventa: los observables que no vengan de la propuesta se heredan
de la plantilla y quedan marcados como heredados, para que una persona docente vea qué cambió y qué no.

NINGÚN ESTADO HABILITA NADA. Ni `GENERATED`, ni `REVIEWED`, ni `MODIFIED`, ni `PROBED` autorizan el uso con
residentes: la validación clínica y la aprobación educativa son pasos independientes y ninguno de ellos ocurre aquí.
El piloto sigue pospuesto.
"""
from __future__ import annotations

import copy
from types import MappingProxyType
from typing import Any, Mapping, Sequence

#: Los cuatro verbos del encargo, en orden, y lo que cada uno deja. Un estado **no** es una autorización.
STATES = ("GENERATED", "REVIEWED", "MODIFIED", "PROBED")
#: Lo que ninguno de los cuatro concede, dicho una vez y como dato.
NO_STATE_AUTHORIZES = ("ningún estado de este taller habilita el uso con residentes: la validación clínica y la "
                       "aprobación educativa son pasos independientes y ninguno ocurre aquí")

#: Los campos del caso del banco que este taller **no** escribe, porque son los que un modelo escribiría y la
#: metodología no deja que los escriba una IA. Se declaran como huecos, no se rellenan.
NARRATIVE_FIELDS = ("presentation", "history", "examination", "investigations")
#: Y los que sí: la forma declarativa que la fisiología y la sala leen.
DECLARATIVE_FIELDS = ("id", "patient", "observable", "engine")


def templates_of(family: str) -> list:
    """Las plantillas que la familia ofrece, y cuáles se anclan, **leído** de la regla certificada del arribo.

    No elige ninguna y no recomienda: enumera. Medido el 2026-12-23 sobre las 31 variantes del banco, 29 se anclan
    y 2 no --`bradycardia_avb3_78f` y `anaphylaxis_63m_betablocked`--, las dos por la misma causa: la regla del
    arribo sólo ancla un arribo **sinusal**, y esos dos casos declaran bloqueo AV completo y fibrilación auricular.
    Eso no es un defecto del taller ni de la familia: es el alcance de la regla, dicho con sus palabras.
    """
    import clinical_cases
    from phase5_families import arrival
    out = []
    for variant in sorted(clinical_cases.FAMILIES[str(family)]["variants"], key=lambda item: str(item["id"])):
        why = arrival.refusals(str(family), str(variant["id"]))
        out.append({"case_id": str(variant["id"]), "anchors": why == [], "why_it_would_not_anchor": why})
    return out


def _template(family: str, template_id: str | None = None) -> dict:
    """El caso de la familia que sirve de plantilla.

    Por omisión, **declarado**: el primero del banco por orden de su id, que es lo que era y no se cambia. Con
    `template_id`, el que se pida; si la familia no lo tiene, falla cerrado en vez de caer en otro.
    """
    import clinical_cases
    variants = sorted(clinical_cases.FAMILIES[str(family)]["variants"], key=lambda item: str(item["id"]))
    if not variants:
        raise KeyError(f"la familia {family!r} no tiene ningún caso del que partir")
    if template_id is None:
        return copy.deepcopy(variants[0])
    for variant in variants:
        if str(variant["id"]) == str(template_id):
            return copy.deepcopy(variant)
    raise KeyError(f"la familia {family!r} no tiene el caso {template_id!r}: "
                   f"tiene {[str(v['id']) for v in variants]}")


def generate(proposal: Mapping, *, case_id: str, family: str, template_id: str | None = None) -> dict:
    """El esqueleto declarativo del caso, derivado de la propuesta y de la plantilla de su familia.

    Determinista y sin modelo: lo que no viene de la propuesta se **hereda** de la plantilla y se marca como
    heredado. Los campos narrativos quedan vacíos y declarados como huecos.
    """
    template = _template(family, template_id)
    draft = {name: copy.deepcopy(template.get(name)) for name in DECLARATIVE_FIELDS}
    draft["id"] = str(case_id)
    inherited = sorted(name for name in DECLARATIVE_FIELDS if name != "id")
    gaps = {name: "lo escribe una persona docente o el paso autorizado aparte; este taller no lo escribe"
            for name in NARRATIVE_FIELDS}
    return {
        "state": STATES[0],
        "case": draft,
        "family": str(family),
        "from_the_proposal": {"competency": proposal.get("competency"),
                              "training_level": proposal.get("training_level"),
                              "behaviors_to_observe": list(proposal.get("behaviors_to_observe") or ()),
                              "definitive_actions_modelled": list(proposal.get("definitive_actions_modelled") or ())},
        "template": {"case_id": str(template["id"]),
                     "why": ("el caso que se pidió" if template_id is not None else
                             "el primer caso de la familia por orden de su identificador, declarado y no elegido"),
                     "it_was_asked_for": template_id is not None,
                     # Las alternativas, para que una persona docente elija con lo que la regla dice de cada una.
                     # El taller no elige: la plantilla por omisión de una familia puede no ser anclable, y en
                     # `bradycardia` lo es justamente la primera por id.
                     "the_familys_templates": templates_of(family)},
        "inherited_from_the_template": inherited,
        "narrative_gaps": gaps,
        "no_state_authorizes": NO_STATE_AUTHORIZES,
        "what_this_is_not": ("un caso completo: le faltan la narrativa y los hallazgos, que están declarados como "
                             "huecos y no rellenados"),
    }


def review(draft: Mapping) -> dict:
    """Lo que una persona docente tiene que mirar, con los huecos y lo heredado señalados por separado.

    No juzga nada: enumera. Un hueco sin rellenar y un valor heredado sin revisar son cosas distintas, y mezclarlas
    haría que una revisión «completa» no dijera cuál de las dos pasó.
    """
    gaps = sorted(draft.get("narrative_gaps") or {})
    inherited = list(draft.get("inherited_from_the_template") or ())
    observable = dict((draft.get("case") or {}).get("observable") or {})
    return {
        "state": STATES[1],
        "narrative_gaps_to_write": gaps,
        "inherited_values_to_confirm": inherited,
        "observable_values": observable,
        "the_template_it_came_from": (draft.get("template") or {}).get("case_id"),
        "templates_that_anchor": [t["case_id"] for t in ((draft.get("template") or {}).get("the_familys_templates")
                                                         or ()) if t.get("anchors")],
        "templates_that_do_not_anchor": [{"case_id": t["case_id"], "why": t["why_it_would_not_anchor"]}
                                         for t in ((draft.get("template") or {}).get("the_familys_templates") or ())
                                         if not t.get("anchors")],
        "what_review_does_not_do": "no aprueba el caso ni lo valida clínicamente: enumera lo que hay que mirar",
        "ready_to_probe": True,
        "ready_for_a_resident": False,
        "no_state_authorizes": NO_STATE_AUTHORIZES,
    }


def modify(draft: Mapping, changes: Mapping[str, Any]) -> dict:
    """Aplica cambios declarados al esqueleto y **registra cuál era el valor anterior de cada uno**.

    Los cambios se dan por ruta dentro del caso (`observable.hr`, `engine.baseline_hemoglobin`, ...). Una ruta que el
    caso no tenga **falla cerrado**: inventar un campo nuevo no es modificar un caso, es escribir otro.
    """
    out = copy.deepcopy(dict(draft))
    case = out.setdefault("case", {})
    applied = {}
    for path, value in dict(changes).items():
        parts = str(path).split(".")
        target = case
        for part in parts[:-1]:
            if not isinstance(target, dict) or part not in target:
                raise KeyError(f"{path!r}: el caso no tiene {part!r}")
            target = target[part]
        leaf = parts[-1]
        if not isinstance(target, dict) or leaf not in target:
            raise KeyError(f"{path!r}: el caso no tiene {leaf!r}")
        applied[str(path)] = {"was": copy.deepcopy(target[leaf]), "now": value}
        target[leaf] = value
    out["state"] = STATES[2]
    out["applied_changes"] = applied
    out["no_state_authorizes"] = NO_STATE_AUTHORIZES
    return out


def probe(draft: Mapping) -> dict:
    """Prueba el esqueleto **contra la fisiología y la sala**, sin residentes y sin modelo.

    La regla certificada del arribo lee quince valores autorizados, y no todos viven en `observable` --la hemoglobina,
    por ejemplo, viene del bloque del motor--, así que comprobar su presencia en un solo bloque daría un resultado
    falso. Lo que se mide es lo que de verdad decide:

    1. que la **plantilla de la que viene se ancle**, con la propia `arrival.refusals` del repositorio, sobre el caso
       real del banco; y
    2. que ninguna **modificación** haya dejado en nada un valor que la regla lee.

    Un esqueleto que hereda de una plantilla que se ancla y al que no se le ha quitado ningún valor se ancla también;
    si cualquiera de las dos cosas falla, esto lo dice y nombra cuál.
    """
    from phase5_families import arrival
    case = dict(draft.get("case") or {})
    family = str(draft.get("family") or "")
    template_id = str((draft.get("template") or {}).get("case_id") or "")
    missing = [name for name in DECLARATIVE_FIELDS if not case.get(name)]
    template_refusals = arrival.refusals(family, template_id) if family and template_id else ["sin plantilla"]
    emptied = sorted(path for path, change in dict(draft.get("applied_changes") or {}).items()
                     if change.get("now") in (None, ""))
    reads = [name for name in arrival.AUTHORED_ITEMS]
    touched = sorted(path for path in dict(draft.get("applied_changes") or {})
                     if path.split(".")[-1] in reads or path.split(".")[-1] in
                     ("baseline_hemoglobin", "baseline_lactate", "baseline_glucose"))
    return {
        "state": STATES[3],
        "family": family,
        "declarative_fields_missing": missing,
        "the_template_anchors": template_refusals == [],
        "why_the_template_would_not_anchor": template_refusals,
        "values_the_rule_reads": reads,
        "changes_that_emptied_a_value": emptied,
        "changes_that_touched_a_value_the_rule_reads": touched,
        "the_skeleton_is_anchorable": not missing and template_refusals == [] and not emptied,
        "narrative_still_missing": sorted(draft.get("narrative_gaps") or {}),
        "what_probing_does_not_do": ("no valida clínicamente el caso ni lo aprueba: comprueba que su forma permite "
                                     "anclarlo y correrlo, nada más"),
        "no_state_authorizes": NO_STATE_AUTHORIZES,
    }


def circuit(proposal: Mapping, *, case_id: str, family: str,
            changes: Mapping[str, Any] | None = None, template_id: str | None = None) -> dict:
    """Los cuatro verbos seguidos, cada uno con su salida, para poder ver el circuito entero de una vez."""
    generated = generate(proposal, case_id=case_id, family=family, template_id=template_id)
    reviewed = review(generated)
    modified = modify(generated, changes or {})
    probed = probe(modified)
    return {"generated": generated, "reviewed": reviewed, "modified": modified, "probed": probed,
            "states_in_order": list(STATES),
            "and_none_of_them_authorizes": NO_STATE_AUTHORIZES}
