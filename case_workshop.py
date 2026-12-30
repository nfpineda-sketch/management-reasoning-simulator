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
#: El bloque que es las dos cosas a la vez, y por el que `investigations` no puede ser un hueco entero: ahí viven
#: SEIS de los quince valores autorizados que la regla certificada del arribo lee --lactato, hemoglobina, potasio y
#: los tres de la gasometría--, junto a los informes que sí escribe una persona. Un esqueleto sin ellos no se ancla.
MIXED_FIELD = "investigations"

#: EL LECTOR DE FISIOLOGÍA, INYECTADO Y AUSENTE POR OMISIÓN (`TD-493`).
#:
#: Este taller se dibuja en una pantalla que la aplicación importa. Leer la regla certificada del arribo, o correr el
#: esqueleto, exige `phase5_families`, que lee `clinical_core`: si este módulo lo importara, la aplicación alcanzaría
#: el núcleo por un camino que **no** es uno de sus dos cruces declarados, y `phase5_families` --paquete de **sólo
#: desarrollo**-- quedaría cableado a producción. Eso es exactamente lo que `test_shadow_core_isolation.py` existe
#: para impedir, y lo midió: tres fallas en el nivel 2 del candidato consolidado.
#:
#: La reparación no esconde el camino ni amplía la lista de cruces: lo **corta**. El taller no importa nada de eso; un
#: arnés de desarrollo --y sólo un arnés-- le entrega el lector. Sin lector, los tres verbos declarativos funcionan
#: igual y lo que necesita el núcleo se **declara ausente** en vez de inventarse.
_PHYSIOLOGY = None
#: Lo que se dice, una vez, cuando el lector no está.
NO_PHYSIOLOGY = ("la fisiología de desarrollo no es alcanzable desde aquí: esta pantalla no importa el núcleo común, "
                 "y la regla certificada del arribo y la corrida viven en el arnés de desarrollo")


def use_physiology(reader) -> None:
    """Entrega el lector de fisiología de desarrollo. Sólo un arnés de desarrollo llama a esto.

    El lector expone dos atributos, `arrival` y `draft_course`, que son los módulos de `phase5_families`. Pasar
    `None` lo retira, que es el estado en el que corre la aplicación.
    """
    global _PHYSIOLOGY
    _PHYSIOLOGY = reader


def physiology():
    """El lector, o `None`. Quien lo lea tiene que estar preparado para que no esté."""
    return _PHYSIOLOGY


def authored_paths_in_the_narrative_blocks() -> dict:
    """Las rutas de valores autorizados que caen DENTRO de un bloque narrativo.

    Las lee el lector de fisiología inyectado (`arrival.authored_paths_under`). Sin lector devuelve **vacío**, que es
    la verdad: desde la aplicación no se alcanza la regla del núcleo. La prosa que `TRUTH_PATHS` también nombra --el
    informe de la radiografía, la presentación, los hallazgos del examen-- **no** entra ahí, porque no es un valor
    autorizado y es justamente lo que escribe una persona.
    """
    reader = physiology()
    if reader is None:
        return {}
    return reader.arrival.authored_paths_under(NARRATIVE_FIELDS)


def templates_of(family: str) -> list:
    """Las plantillas que la familia ofrece, y cuáles se anclan, **leído** de la regla certificada del arribo.

    No elige ninguna y no recomienda: enumera. Medido el 2026-12-23 sobre las 31 variantes del banco, 29 se anclan
    y 2 no --`bradycardia_avb3_78f` y `anaphylaxis_63m_betablocked`--, las dos por la misma causa: la regla del
    arribo sólo ancla un arribo **sinusal**, y esos dos casos declaran bloqueo AV completo y fibrilación auricular.
    Eso no es un defecto del taller ni de la familia: es el alcance de la regla, dicho con sus palabras.

    Sin el lector de fisiología la columna del anclaje queda en `None` --no «sí» ni «no»--, porque la regla que lo
    decide vive en el núcleo y desde aquí no se alcanza. El inventario de plantillas, que es del banco, no cambia.
    """
    import clinical_cases
    import case_workshop_anchoring as sealed
    reader = physiology()
    out = []
    for variant in sorted(clinical_cases.FAMILIES[str(family)]["variants"], key=lambda item: str(item["id"])):
        case_id = str(variant["id"])
        if reader is None:
            # `TD-501`: sin lector vivo, la **lectura sellada**. Es lo que la regla certificada dijo el día de su
            # fecha, con la fecha a la vista, y no una lectura viva: el registro es JSON y leerlo no alcanza el
            # núcleo. Si el registro no está, `anchors` sigue en `None` y se dice por qué, como antes.
            verdict = sealed.verdict_of(family, case_id)
            out.append({"case_id": case_id, "anchors": verdict["anchors"],
                        "why_it_would_not_anchor": verdict["why_it_would_not_anchor"],
                        "source": "SEALED_RECORD", "read_on": verdict["read_on"],
                        "record_id": verdict["record_id"]})
            continue
        why = reader.arrival.refusals(str(family), case_id)
        out.append({"case_id": case_id, "anchors": why == [], "why_it_would_not_anchor": why,
                    "source": "LIVE_READER", "read_on": None, "record_id": None})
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


def _inherit_the_authored_values(draft: dict, template: Mapping) -> tuple:
    """Copia al esqueleto los valores autorizados que viven en un bloque narrativo, desde la plantilla **declarada**.

    Ninguna magnitud se inventa: cada una viene del caso que se nombró como plantilla, por la ruta por la que la regla
    certificada la lee, y queda registrada para que una persona docente vea exactamente cuáles heredó. Con el estudio
    se hereda también su `duration_min`, porque un resultado sin duración existiría sin poder pedirse en la sala.
    """
    authored, durations = {}, {}
    for item, path in sorted(authored_paths_in_the_narrative_blocks().items(), key=lambda pair: pair[1]):
        value = template
        try:
            for key in path:
                value = value[key]
        except (KeyError, TypeError):
            value = None
        if value is None:
            continue
        target = draft
        for key in path[:-1]:
            following = target.get(key)
            if not isinstance(following, dict):
                following = {}
                target[key] = following
            target = following
        target[path[-1]] = copy.deepcopy(value)
        authored[".".join(path)] = item
        study = (template.get(path[0]) or {}).get(path[1]) if len(path) > 1 else None
        if isinstance(study, dict) and "duration_min" in study:
            draft[path[0]][path[1]]["duration_min"] = copy.deepcopy(study["duration_min"])
            durations[f"{path[0]}.{path[1]}.duration_min"] = study["duration_min"]
    return authored, durations


def generate(proposal: Mapping, *, case_id: str, family: str, template_id: str | None = None) -> dict:
    """El esqueleto declarativo del caso, derivado de la propuesta y de la plantilla de su familia.

    Determinista y sin modelo: lo que no viene de la propuesta se **hereda** de la plantilla y se marca como
    heredado. Los campos narrativos quedan vacíos y declarados como huecos.
    """
    template = _template(family, template_id)
    draft = {name: copy.deepcopy(template.get(name)) for name in DECLARATIVE_FIELDS}
    draft["id"] = str(case_id)
    inherited = sorted(name for name in DECLARATIVE_FIELDS if name != "id")
    authored, durations = _inherit_the_authored_values(draft, template)
    gaps = {name: "lo escribe una persona docente o el paso autorizado aparte; este taller no lo escribe"
            for name in NARRATIVE_FIELDS}
    gaps[MIXED_FIELD] = ("de este bloque escribe una persona docente los INFORMES --la radiografía, el ecógrafo, el "
                         "sedimento-- y los estudios que el caso quiera añadir; los valores autorizados que la regla "
                         "del arribo lee se heredaron de la plantilla y están en `inherited_authored_values`")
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
        # Los valores autorizados que no viven en los cuatro bloques declarativos. Sin ellos el esqueleto NO se ancla,
        # y hasta el 2026-12-24 no se heredaban: `investigations` era un hueco entero y con él se iban seis de los
        # quince valores que la regla lee. Ver `TD-491`.
        "inherited_authored_values": authored,
        "inherited_study_durations": durations,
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


def run_of(draft: Mapping, *, minutes: int | None = None) -> dict:
    """Corre el esqueleto por el núcleo común **certificado** y devuelve lo que la sala leería, minuto a minuto.

    Lo corre el lector de fisiología inyectado (`phase5_families.draft_course`), que documenta qué corre --los
    mecanismos comunes, desde el arribo propio del borrador-- y qué **no**: ningún escritor de enfermedad, porque
    están indexados por el caso del banco y un borrador no está en él. Este taller no toca el núcleo: pide el curso y
    recibe números. **Sin lector no corre nada y lo dice**, que es lo que pasa en la aplicación.
    """
    reader = physiology()
    if reader is None:
        return {"it_ran": False, "rows": [], "minutes": 0, "its_own_refusals": [],
                "why_it_did_not_run": [NO_PHYSIOLOGY], "what_ran": "nada", "what_did_not_run": NO_PHYSIOLOGY}
    if minutes is None:
        return reader.draft_course.course_of_case(dict(draft.get("case") or {}))
    return reader.draft_course.course_of_case(dict(draft.get("case") or {}), minutes=int(minutes))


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

    2026-12-24 (`TD-491`). Eso de arriba se medía sobre la **plantilla** y no sobre el borrador, y era una
    tranquilidad falsa: seis de los quince valores que la regla lee viven en `investigations`, que el taller trataba
    como un hueco narrativo entero, de modo que el esqueleto salía **sin** lactato, hemoglobina, potasio ni gasometría
    y esto decía `the_skeleton_is_anchorable: true` igual. Ahora se lee el arribo **propio** del borrador, con la misma
    regla certificada, y además se **corre** (`run_of`): el cuarto verbo dejó de ser una comprobación de forma.
    """
    reader = physiology()
    case = dict(draft.get("case") or {})
    family = str(draft.get("family") or "")
    template_id = str((draft.get("template") or {}).get("case_id") or "")
    missing = [name for name in DECLARATIVE_FIELDS if not case.get(name)]
    template_refusals = ((reader.arrival.refusals(family, template_id) if reader is not None else [NO_PHYSIOLOGY])
                         if family and template_id else ["sin plantilla"])
    emptied = sorted(path for path, change in dict(draft.get("applied_changes") or {}).items()
                     if change.get("now") in (None, ""))
    reads = list(reader.arrival.AUTHORED_ITEMS) if reader is not None else []
    touched = sorted(path for path in dict(draft.get("applied_changes") or {})
                     if path.split(".")[-1] in reads or path.split(".")[-1] in
                     ("baseline_hemoglobin", "baseline_lactate", "baseline_glucose"))
    # Sin lector no se lee la regla del arribo: se declara que no se leyó, en vez de decir que ancla o que no.
    if reader is None:
        own_missing, own_refusals, se_leyo = [], [NO_PHYSIOLOGY], False
    else:
        own_truth = reader.arrival.truth_of_case(case)
        own_missing = [name for name in reader.arrival.AUTHORED_ITEMS if own_truth[name] is None]
        own_refusals = reader.arrival.refusals_of_truth(own_truth)
        se_leyo = True
    run = run_of(draft)
    return {
        "state": STATES[3],
        "family": family,
        "declarative_fields_missing": missing,
        "the_template_anchors": template_refusals == [],
        "why_the_template_would_not_anchor": template_refusals,
        "values_the_rule_reads": reads,
        "changes_that_emptied_a_value": emptied,
        "changes_that_touched_a_value_the_rule_reads": touched,
        # Lo que el borrador dice de SÍ MISMO, que es lo que la regla certificada leería si el caso se usara.
        "values_the_skeleton_itself_does_not_state": own_missing,
        "why_the_skeleton_itself_would_not_anchor": own_refusals,
        "the_arrival_rule_was_read": se_leyo,
        "the_skeleton_itself_anchors": se_leyo and own_refusals == [],
        "the_skeleton_is_anchorable": se_leyo and not missing and own_refusals == [] and not emptied,
        "it_was_run": bool(run.get("it_ran")),
        "run": run,
        "narrative_still_missing": sorted(draft.get("narrative_gaps") or {}),
        "what_probing_does_not_do": ("no valida clínicamente el caso ni lo aprueba, y no corre la enfermedad: ancla el "
                                     "arribo propio del borrador y lo integra por los mecanismos comunes, nada más"),
        "no_state_authorizes": NO_STATE_AUTHORIZES,
    }


#: EL QUINTO VERBO (2026-12-30, punto 11 del mandato): **probar la evolución y sus alternativas**.
#:
#: Lo que `probe` prueba es el arribo: que el borrador se ancle y que el núcleo lo integre. Eso deja una corrida
#: **plana** como resultado correcto --sin escritores de enfermedad nada debe moverse-- y, por lo mismo, no distingue
#: un manejo de otro: dos alternativas razonables le salen idénticas. Un taller que sólo ancla el arribo no alcanza
#: para preparar un caso.
#:
#: `evolve` corre el borrador **con** la enfermedad y **con** cada alternativa de manejo, por los mismos puntos de
#: extensión reutilizables, y devuelve la comparación. No elige ninguna magnitud: la de la enfermedad es la sonda
#: sintética que el núcleo ya declara y la de los escritores comunes es su tabla provisional. Igual que los otros
#: cuatro verbos, **no registra nada en el banco** y no autoriza nada.
NO_EVOLUTION = ("la evolución de desarrollo no es alcanzable desde aquí: esta pantalla no importa el núcleo común, y "
                "los mecanismos de enfermedad y los escritores comunes de manejo viven en el arnés de desarrollo")


def mechanisms_available() -> dict:
    """Los mecanismos de enfermedad que el borrador puede correr, declarados por el **núcleo**. Sin lector, ninguno."""
    reader = physiology()
    evolution = getattr(reader, "evolution", None) if reader is not None else None
    if evolution is None:
        return {"mechanisms": {}, "why_there_are_none": NO_EVOLUTION}
    return {"mechanisms": evolution.disease_mechanisms(), "why_there_are_none": None}


def evolve(draft: Mapping, alternatives: Sequence[Mapping] = (), *, mechanism: str | None = None,
           minutes: int | None = None) -> dict:
    """Corre la **evolución** del borrador y cada **alternativa de manejo**, y devuelve lo que las separa.

    Sin lector no corre nada y lo dice, que es lo que pasa en la aplicación. Un paso de manejo al que le falte qué
    declarar **no se rellena**: queda como hueco y la corrida sigue con los demás.
    """
    reader = physiology()
    evolution = getattr(reader, "evolution", None) if reader is not None else None
    if evolution is None:
        return {"state": STATES[3], "it_ran": False, "alternatives": [], "mechanism": mechanism,
                "why_it_did_not_run": [NO_EVOLUTION], "no_state_authorizes": NO_STATE_AUTHORIZES}
    case = dict(draft.get("case") or {})
    extra = {} if minutes is None else {"minutes": int(minutes)}
    out = evolution.alternatives_of(case, tuple(alternatives), mechanism=mechanism, **extra)
    return {"state": STATES[3], "it_ran": bool(out["no_management"].get("it_ran")),
            "nothing_is_registered_in_the_bank": ("ni el borrador ni ninguna de sus alternativas entra en el banco "
                                                  "oficial: esto corre sobre el esqueleto y no lo inscribe"),
            "no_state_authorizes": NO_STATE_AUTHORIZES, **out}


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
