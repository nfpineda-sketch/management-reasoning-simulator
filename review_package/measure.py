"""P13-RP · La MEDICIÓN del paquete: qué grupos esperan revisión, qué trae cada trayectoria y qué decisión informa.

Sólo lectura, sólo biblioteca estándar y los dos módulos puros de ``trajectory_package`` que ya miden esto (``census`` y
``groups``). No importa ``clinical_core``, ni el motor, ni ningún módulo de autoridad, de tono o de sombra, ni ninguna
pantalla: todo sale de los registros **sellados** de ``docs/revision/``.
"""
from __future__ import annotations

import json
from typing import Any, Mapping, Sequence

from trajectory_package import census, groups, index as tp_index

ROOT_DIR = census.ROOT

from . import (BRIDGE_EXTRA, BRIDGE_ORDER_EXTRA, BRIDGE_SCOPE, FEATURES_EXTRA, SOURCE_CONTROL_ACTIONS,
               SOURCE_CONTROL_DENIALS, order_of)

VERSION = "P13-RP-MEASURE"


def _steps(item: Mapping) -> list:
    """Los pasos del plan tal como el ítem los trae. Un ítem sin cronología no revienta: devuelve la lista vacía."""
    timeline = item.get("timeline")
    return [step for step in timeline if isinstance(step, Mapping)] if isinstance(timeline, list) else []


def _declared_text(item: Mapping) -> str:
    """Todo el texto que el ítem declara de sí mismo, para leer una negación donde esté escrita y no sólo donde se buscaba."""
    parts = [item.get("purpose"), item.get("title"), item.get("boundary"), item.get("note"), item.get("banner"),
             item.get("baseline_facts"), item.get("short")]
    return " ".join(json.dumps(part, ensure_ascii=False, default=str) if isinstance(part, (list, dict)) else str(part)
                    for part in parts if part is not None).lower()


def source_control_of(item: Mapping) -> dict:
    """Si ESTA trayectoria muestra el control definitivo de la fuente, medido con un signo estructural y con la negación leída.

    El rasgo homónimo de ``trajectory_package.groups`` se mide por texto sobre tres campos y, en las veinte trayectorias de
    la etapa 3B, sale presente al revés: la frontera contiene la frase mientras ``baseline_facts`` la niega. Aquí se exige
    un paso **ejecutado** que nombre la hemostasia, y la negación se busca en todo el texto declarado. `TD-860`.
    """
    text = _declared_text(item)
    denied = sorted(phrase for phrase in SOURCE_CONTROL_DENIALS if phrase in text)
    carried = sorted({step.get("action") for step in _steps(item)
                      if step.get("executed") and isinstance(step.get("action"), str)
                      and any(word in step["action"].lower() for word in SOURCE_CONTROL_ACTIONS)})
    return {"present": bool(carried) and not denied, "denied_by": denied, "carried_actions": carried,
            "text_heuristic_of_the_reused_layer": "DEFINITIVE_SOURCE_CONTROL" in groups.features_of(item, {})["present"]}


def features_extra_of(item: Mapping, observables: Mapping) -> dict:
    """Los cinco rasgos que esta capa añade, medidos sobre el ítem almacenado. Nada declarado."""
    series = item.get("series") if isinstance(item.get("series"), Mapping) else {}
    moved = set(observables.get("moved") or ())
    steps = _steps(item)

    def carried(words: Sequence[str]) -> list:
        return sorted({step.get("action") for step in steps
                       if step.get("executed") and isinstance(step.get("action"), str)
                       and any(word in step["action"].lower() for word in words)})

    transfusion = carried(("packed red cell", "red cells", "transfus", "glóbulos", "globulos"))
    vasopressor = carried(("norepinephrine", "noradrenaline", "norepinefrina"))
    room = item.get("room") if isinstance(item.get("room"), list) else []
    crt_apart = []
    for point in room:
        if not isinstance(point, Mapping):
            continue
        core = point.get("core") if isinstance(point.get("core"), Mapping) else {}
        legacy = point.get("room") if isinstance(point.get("room"), Mapping) else {}
        try:
            if core.get("crt_s") is not None and legacy.get("crt_s") is not None \
                    and abs(float(core["crt_s"]) - float(legacy["crt_s"])) > 1e-9:
                crt_apart.append(point.get("minute"))
        except (TypeError, ValueError):                                # pragma: no cover - no ocurre hoy
            pass
    present = {
        "HAEMOGLOBIN_MOVES": "hb" in moved and bool(series.get("hb")),
        "A_TRANSFUSION_IS_CARRIED_OUT": bool(transfusion),
        "A_VASOPRESSOR_ORDER_IS_CARRIED_OUT": bool(vasopressor),
        "TWO_ENGINE_READINGS_OF_CAPILLARY_REFILL_THAT_DIFFER": bool(crt_apart),
        "LACTATE_MOVES": "lactate" in moved and bool(series.get("lactate")),
        "A_RESPIRATORY_RATE_THAT_DOES_NOT_RESPOND": bool(series.get("respiratory_rate")) and "respiratory_rate" not in moved,
    }
    return {"present": sorted(name for name, yes in present.items() if yes),
            "absent": sorted(name for name, yes in present.items() if not yes),
            "transfusion_actions": transfusion, "vasopressor_actions": vasopressor,
            "crt_minutes_that_differ": [minute for minute in crt_apart if minute is not None]}


def _response(item: Mapping, observables: Mapping) -> dict:
    """La RESPUESTA medida: de dónde a dónde va cada variable, cuáles no se mueven y dónde las dos consciencias difieren."""
    series = item.get("series") if isinstance(item.get("series"), Mapping) else {}
    courses = {}
    for name in sorted(series):
        points = [point for point in series[name] if isinstance(point, Mapping)] if isinstance(series[name], list) else []
        values = [point.get("value") for point in points if point.get("value") is not None]
        minutes = [point.get("minute") for point in points if point.get("minute") is not None]
        if not values:
            continue
        courses[name] = {"from": values[0], "to": values[-1], "first_minute": minutes[0] if minutes else None,
                         "last_minute": minutes[-1] if minutes else None,
                         "distinct_values": len({json.dumps(value, default=str) for value in values})}
    consciousness = item.get("consciousness") if isinstance(item.get("consciousness"), list) else []
    differ = [{"minute": point.get("minute"), "room": point.get("room"), "shared_mechanism": point.get("shared_mechanism")}
              for point in consciousness if isinstance(point, Mapping) and point.get("room") != point.get("shared_mechanism")]
    return {"courses": courses, "never_moves": list(observables.get("never_moves") or ()),
            "consciousness_that_differs": differ, "consciousness_points": len(consciousness)}


def trajectories_of(entry: Mapping) -> list:
    """Cada trayectoria de un conjunto sellado, con todo lo medido que las ocho piezas necesitan."""
    record = json.loads((census.REVISION / entry["file"]).read_text(encoding="utf-8"))
    items = record.get("items")
    if isinstance(items, Mapping):
        sequence = [items[key] for key in sorted(items)]
    elif isinstance(items, list):
        sequence = [item for item in items if isinstance(item, Mapping)]
    else:                                                              # pragma: no cover - no ocurre hoy
        sequence = []
    observables = entry["observables"] if isinstance(entry["observables"], Mapping) else {}
    out = []
    for item in sequence:
        # El identificador es el que distingue a la trayectoria DENTRO de su conjunto: en la región conjunta el
        # `scenario_id` se repite en los tres conjuntos y el que separa es `item_id`.
        trajectory_id = str(item.get("item_id") or item.get("scenario_id") or item.get("path_id") or item.get("title"))
        measured = observables.get(trajectory_id) if isinstance(observables.get(trajectory_id), Mapping) else {}
        base = groups.features_of(item, measured)
        extra = features_extra_of(item, measured)
        control = source_control_of(item)
        present = sorted(set(base["present"]) - {"DEFINITIVE_SOURCE_CONTROL"} | set(extra["present"])
                         | ({"DEFINITIVE_SOURCE_CONTROL"} if control["present"] else set()))
        steps = _steps(item)
        out.append({
            "trajectory_id": trajectory_id,
            "case_id": item.get("case_id") or (entry.get("audit") or {}).get("cases"),
            "title": item.get("title"), "short": item.get("short"), "purpose": item.get("purpose"),
            "context": item.get("context"), "banner": item.get("banner"), "note": item.get("note"),
            "baseline_facts": list(item.get("baseline_facts") or ()),
            "arrival": dict(item.get("arrival") or {}),
            "interventions": [{"minute": step.get("minute"), "action": step.get("action"),
                               "expected": step.get("expected"), "executed": bool(step.get("executed")),
                               "result": step.get("result")}
                              for step in steps if step.get("intervention")],
            "chronology": [{"n": step.get("n"), "minute": step.get("minute"), "advance": step.get("advance"),
                            "executed": bool(step.get("executed")), "result": step.get("result"),
                            "intervention": bool(step.get("intervention"))} for step in steps],
            "markers": list(item.get("markers") or ()),
            "boundary": dict(item.get("boundary") or {}) if isinstance(item.get("boundary"), Mapping) else item.get("boundary"),
            "response": _response(item, measured),
            "observables": dict(measured),
            "features": {"present": present, "base": base, "extra": extra, "source_control": control},
            "not_reached": list(item.get("not_reached") or ()),
            "same_course_as": item.get("same_course_as"),
            "route": bool((entry.get("route") or {}).get("has_a_route")) or route_through_a_package(entry["file"])["has_a_route"],
            "candidate": (entry.get("candidate") or {}).get("candidate"),
            "candidate_certification_at_lineage": (entry.get("candidate") or {}).get("certification_at_lineage"),
            "ran_against_a_noncertified_core": bool((entry.get("preview") or {}).get("ran_against_a_noncertified_core")),
        })
    return out


def _orders_not_reached(trajectory: Mapping) -> list:
    """Las órdenes que el plan pedía y el encuentro no dio, legibles. Medido sobre el ítem; el hecho es el del censo."""
    out = [str(part.get("order")) if isinstance(part, Mapping) else str(part) for part in trajectory["not_reached"]]
    return out or [str(part) for part in (trajectory["observables"].get("not_reached") or ())]


def _cannot_conclude(trajectory: Mapping) -> list:
    """Lo que una revisión de esta trayectoria NO podría concluir, con la función de P10-TP reutilizada sin tocarla."""
    shaped = {
        "ran_against_a_noncertified_core": trajectory["ran_against_a_noncertified_core"],
        "candidate": trajectory["candidate"],
        "candidate_certification_at_lineage": trajectory["candidate_certification_at_lineage"],
        # ``not_reached`` se le entrega a la función reutilizada como la ORDEN que el plan pedía, no como la
        # representación cruda del diccionario: el censo de P10-TP lo estringa entero y esa cadena acaba dentro del texto
        # que esa función compone. El hecho medido es el mismo; lo que cambia es que se lee.
        "observables": dict(trajectory["observables"], not_reached=_orders_not_reached(trajectory),
                            same_course_as=(trajectory["observables"].get("same_course_as")
                                            if trajectory["observables"] else trajectory["same_course_as"])),
        "route": trajectory["route"],
    }
    return tp_index.cannot_conclude(shaped)


def bridge() -> dict:
    """El puente completo: el de P10-TP más el que esta capa añade. Una decisión declarada dos veces sería un problema."""
    merged = dict(groups.BRIDGE)
    merged.update(BRIDGE_EXTRA)
    return merged


def bridge_order() -> tuple:
    """El orden de recorrido de las decisiones: primero las que esta capa añade, después las de P10-TP."""
    return tuple(BRIDGE_ORDER_EXTRA) + tuple(name for name in groups.GROUP_ORDER if name not in BRIDGE_ORDER_EXTRA)


def decisions_informed_by(trajectories: Sequence[Mapping], *, file_name: str) -> list:
    """Qué decisiones informaría una revisión de ESTE grupo, medido trayectoria por trayectoria y nunca declarado.

    Una decisión entra si al menos una trayectoria del grupo trae TODOS los rasgos que su fila pide, y si el alcance
    declarado de esa decisión alcanza a este conjunto. Las que no entran se nombran también, con la razón por la que
    quedan fuera: decirlo vale más que callarlo.
    """
    declared = bridge()
    out = []
    for name in bridge_order():
        entry = declared[name]
        asked = tuple(entry.get("asks_for") or ())
        scope = BRIDGE_SCOPE.get(name)
        in_scope = file_name in scope["files"] if scope else True
        carrying = [trajectory["trajectory_id"] for trajectory in trajectories
                    if all(feature in trajectory["features"]["present"] for feature in asked)]
        if not in_scope:
            why_not = (scope or {}).get("why")
        elif asked:
            why_not = None if carrying else "ninguna trayectoria de este grupo trae los rasgos que la fila pide"
        else:
            why_not = None
        out.append({"decision": name, "asks_for": list(asked), "link": entry["link"],
                    "quoted": entry["quoted"], "what_a_review_decides": entry["what_a_review_decides"],
                    "scope": (scope or {}).get("files"), "in_scope": in_scope,
                    "trajectories": sorted(carrying) if in_scope else [],
                    "carried_by": len(carrying) if in_scope else 0,
                    "why_it_does_not_inform": why_not,
                    "informs": bool(in_scope and (carrying if asked else trajectories))})
    return out


#: Las formas en que el árbol abre un archivo. Un literal que llegue a una de ellas es un archivo que se **carga**.
_READERS = ("Path", "open", "read_text", "read_bytes", "load", "loads")


def _builds_a_path_to(source: str, record_name: str, *, where: str = "<source>") -> bool:
    """Si este código construye una ruta al archivo `record_name`, en vez de limitarse a nombrarlo.

    `TD-2409`. Se mide por AST, así que un comentario y un docstring quedan fuera por construcción, y una constante
    suelta --`ANTECESOR = "…json"`-- también: nombrar el antecesor declarado es justo lo contrario de cargarlo.
    """
    import ast

    def names_it(node) -> bool:
        #: El literal tiene que ser **el archivo**, no un nombre que lo contenga: medir por subcadena del tronco es lo
        #: que hacía que `X` contara por `X_SUCCESSOR`, que es la otra mitad de `TD-2409`.
        return (isinstance(node, ast.Constant) and isinstance(node.value, str)
                and (node.value == record_name or node.value.endswith("/" + record_name)))

    try:
        tree = ast.parse(source, filename=where)
    except SyntaxError:                                                # pragma: no cover - no ocurre hoy
        return False
    for node in ast.walk(tree):
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div) and names_it(node.right):
            return True                                                # `… / "NOMBRE.json"`: una ruta al archivo
        if isinstance(node, ast.Call) and any(names_it(argument) for argument in node.args):
            if str(ast.unparse(node.func)).split(".")[-1] in _READERS:
                return True                                            # `Path("…")`, `open("…")`, `read_text("…")`
    return False


def route_through_a_package(file_name: str) -> dict:
    """Si alguna PÁGINA alcanzable desde ``app.py`` dibuja las trayectorias de este conjunto, aunque el conjunto no las
    tenga por su cuenta.

    POR QUÉ ESTA MEDICIÓN EXISTE. El censo de P10-TP mide la ruta sobre los **módulos raíz**: quién fija el archivo como
    su conjunto (``SET_PATH``) y si ``app.py`` entrega su página. Eso deja fuera una ruta real: un **paquete de
    directorio** puede dibujar trayectorias que **deriva por medición** sin nombrar el archivo en ninguna línea. Es
    exactamente lo que pasa con las 18 del opioide, que `trajectory_package` admite midiendo y dibuja detrás de
    ``MRS_TRAJECTORY_PACKAGE``. Decir que hoy nadie puede abrirlas sería falso, y mandaría a cablear algo ya cableado.

    Se mide en tres pasos, ninguno declarado: (1) qué registro sellado lista trayectorias cuyo identificador empieza por
    ``<archivo>::``; (2) qué paquete de directorio **carga** ese registro en su código; (3) si ``app.py`` nombra ese
    paquete.

    *[`TD-2409`, 2027-01-01]* El paso (2) medía «el nombre del registro aparece en el texto del paquete», que **no**
    distingue nombrar un registro de cargarlo. `trajectory_package/index.py` nombra el registro V1 porque es su
    `ANTECESOR` declarado --y lo nombra justo para decir que ya **no** lo dibuja--, así que la representación superada
    del opioide seguía midiendo «tiene ruta». Ahora se mide por AST y se exige que el paquete **construya una ruta** al
    archivo: el literal tiene que ser el operando derecho de un ``/`` de ruta, o el argumento de ``Path``, ``open``,
    ``read_text`` o ``json.load``. Una constante suelta, un comentario o un docstring nombran; no cargan.
    """
    out = {"packages": [], "records": [], "has_a_route": False, "flag": None}
    app = (ROOT_DIR / "app.py").read_text(encoding="utf-8")
    prefix = f"{file_name}::"
    for path in sorted(census.REVISION.glob("*.json")):
        try:
            record = json.loads(path.read_text(encoding="utf-8"))
        except Exception:                                              # pragma: no cover - no ocurre hoy
            continue
        listed = record.get("trajectories")
        if not isinstance(listed, list):
            continue
        if not any(isinstance(part, Mapping) and str(part.get("trajectory_id") or "").startswith(prefix)
                   for part in listed):
            continue
        for package in sorted(child for child in ROOT_DIR.iterdir() if child.is_dir() and (child / "__init__.py").exists()):
            pins = any(_builds_a_path_to(module.read_text(encoding="utf-8"), path.name, where=module.name)
                       for module in sorted(package.glob("*.py")))
            if pins and package.name in app:
                out["packages"].append(package.name)
                out["records"].append(path.name)
                flag = [line.split('"')[1] for line in (package / "__init__.py").read_text(encoding="utf-8").splitlines()
                        if line.startswith("FLAG = ")]
                out["flag"] = flag[0] if flag else None
    out["packages"] = sorted(set(out["packages"]))
    out["records"] = sorted(set(out["records"]))
    out["has_a_route"] = bool(out["packages"])
    return out


def _limitations_of(file_name: str) -> list:
    """Las limitaciones del registro con su TEXTO. El censo sólo guarda sus identificadores, y el identificador no explica."""
    record = json.loads((census.REVISION / file_name).read_text(encoding="utf-8"))
    out = []
    for part in record.get("limitations") or ():
        if isinstance(part, Mapping):
            out.append({"id": part.get("id"), "text": part.get("text")})
        else:                                                          # pragma: no cover - no ocurre hoy
            out.append({"id": str(part), "text": None})
    return out


def groups_awaiting_review() -> list:
    """Los grupos VIVOS que esperan una revisión humana: sin veredicto sellado y no superados por un sucesor.

    El censo de P10-TP mide qué conjunto está superado y cuál ya lleva un registro humano; esta capa no lo vuelve a decidir.
    """
    superseded = set(census.superseded_files())
    out = []
    for entry in census.sets():
        if entry["file"] in superseded or entry["human_review"]:
            continue
        trajectories = trajectories_of(entry)
        decisions = decisions_informed_by(trajectories, file_name=entry["file"])
        informing = [decision for decision in decisions if decision["informs"]]
        candidate = entry.get("candidate") or {}
        through = route_through_a_package(entry["file"])
        route = bool((entry.get("route") or {}).get("has_a_route")) or through["has_a_route"]
        declares_candidate = candidate.get("how") not in (None, "NOT_DECLARED", "SEVERAL_NAMED")
        blockers = []
        if not route:
            blockers.append("A_ROUTE_EXISTS_FOR_THE_SET")
        if not entry["provenance_declared"]:
            blockers.append("THE_SET_DECLARES_ITS_PROVENANCE")
        if not declares_candidate:
            blockers.append("THE_SET_DECLARES_ITS_CORE_CANDIDATE")
        out.append({
            "file": entry["file"],
            "set_id": entry["set_id"] or entry["version"] or entry["file"].replace(".json", ""),
            "record_type": entry["record_type"], "state": entry["state"],
            "statement": entry.get("statement") if isinstance(entry.get("statement"), str) else None,
            "trayectorias_sin_veredicto": len(trajectories),
            "decisiones_que_informaria": len(informing),
            "compuertas_aguas_abajo": len(blockers) + (1 if any(d["decision"] == "C-L1" and d["informs"] for d in decisions) else 0),
            "revisable_hoy": not blockers,
            "blockers": blockers,
            "candidate": candidate, "route": entry.get("route"), "route_through_a_package": through,
            "preview": entry.get("preview"),
            "limitations": _limitations_of(entry["file"]),
            "decisions": decisions,
            "trajectories": trajectories,
        })
    return order_of(out)


def already_judged() -> list:
    """Los grupos que YA llevan un veredicto humano, con lo que de ese veredicto está reportado y NO verificado.

    Este matiz se conserva y no se borra: un veredicto reportado contra un almacén que nadie comprobó no es un veredicto
    verificado, y el paquete lo dice donde se lee.
    """
    reviews = {review["record"]: review for review in census.human_reviews()}
    out = []
    superseded = set(census.superseded_files())
    for entry in census.sets():
        if entry["file"] in superseded or not entry["human_review"]:
            continue
        for name in entry["human_review"]:
            key = name if isinstance(name, str) else name.get("record")
            review = reviews.get(key, {})
            out.append({"file": entry["file"], "set_id": entry["set_id"] or entry["version"],
                        "trajectories": entry["trajectories"], "record": key,
                        "counts": review.get("overall_counts"),
                        "not_verified": list(review.get("not_verified") or ()),
                        "scenarios": list(review.get("scenarios") or ())})
    return sorted(out, key=lambda row: (str(row["record"]), str(row["file"])))


def summary() -> dict:
    """El resumen del paquete, todo medido."""
    awaiting = groups_awaiting_review()
    judged = already_judged()
    return {
        "groups_awaiting_review": len(awaiting),
        "trajectories_awaiting_review": sum(group["trayectorias_sin_veredicto"] for group in awaiting),
        "groups_reviewable_today": sum(1 for group in awaiting if group["revisable_hoy"]),
        "trajectories_reviewable_today": sum(group["trayectorias_sin_veredicto"] for group in awaiting if group["revisable_hoy"]),
        "groups_with_a_human_verdict": len({row["file"] for row in judged}),
        "human_records_whose_content_was_not_verified": sorted(row["record"] for row in judged if row["not_verified"]),
        "census": census.summary(),
    }


def foundation_of(entry: Mapping) -> dict:
    """El FUNDAMENTO FISIOLÓGICO de un grupo, leído del registro y medido: nunca escrito aquí.

    Tres fuentes, y ninguna es una afirmación de esta capa: lo que el propio registro declara de sí mismo, de qué candidato
    del núcleo salió y con qué digesto, y qué variable viene de qué motor, medido sobre los observables de cada trayectoria.
    Lo que el registro trae de auditoría de coherencia se cita como está.
    """
    record = json.loads((census.REVISION / entry["file"]).read_text(encoding="utf-8"))
    audit = record.get("audit") if isinstance(record.get("audit"), Mapping) else {}
    coherence = audit.get("coherence_summary") if isinstance(audit.get("coherence_summary"), Mapping) else {}
    observables = entry["observables"] if isinstance(entry["observables"], Mapping) else {}
    from_core, from_legacy, never = set(), set(), set()
    for measured in observables.values():
        if not isinstance(measured, Mapping):
            continue
        from_core |= set(measured.get("shown_from_the_common_core") or ())
        from_legacy |= set(measured.get("shown_from_the_legacy_engine") or ())
        never |= set(measured.get("never_moves") or ())
    return {
        "what_the_record_says_it_is": record.get("what_it_is"),
        "statement": record.get("statement"),
        "candidate": (entry.get("candidate") or {}).get("candidate"),
        "core_digest": (entry.get("candidate") or {}).get("core_digest"),
        "how_the_candidate_was_resolved": (entry.get("candidate") or {}).get("how"),
        "certification_at_lineage": (entry.get("candidate") or {}).get("certification_at_lineage"),
        "ran_against_a_noncertified_core": bool((entry.get("preview") or {}).get("ran_against_a_noncertified_core")),
        "lineage_refusals": list((entry.get("preview") or {}).get("lineage_refusals") or ()),
        "shown_from_the_common_core": sorted(from_core),
        "shown_from_the_legacy_engine": sorted(from_legacy),
        "observables_that_never_move_anywhere": sorted(never),
        "coherence": {"trajectories": coherence.get("trajectories"),
                      "variables": [dict(part) for part in (coherence.get("variables") or ()) if isinstance(part, Mapping)],
                      "violations": coherence.get("violations"),
                      "checks_that_could_not_run": coherence.get("checks_that_could_not_run"),
                      "inert_common_variables": [dict(part) for part in (coherence.get("inert_common_variables") or ())
                                                 if isinstance(part, Mapping)],
                      "mechanism_divergences": [{"check": part.get("check"),
                                                 "examples": len(part.get("examples") or ()),
                                                 "first_example": (part.get("examples") or [{}])[0]}
                                                for part in (coherence.get("mechanism_divergences") or ())
                                                if isinstance(part, Mapping)]},
        "generating_code": sorted((record.get("provenance") or {}).get("generating_code", {})) if isinstance(record.get("provenance"), Mapping) else [],
    }


def uncertainty_of(group: Mapping) -> dict:
    """La INCERTIDUMBRE de un grupo: sus limitaciones declaradas y lo que ninguna revisión suya podría concluir."""
    reasons: dict = {}
    for trajectory in group["trajectories"]:
        for part in _cannot_conclude(trajectory):
            reasons.setdefault(part["id"], {"id": part["id"], "text": part["text"], "trajectories": []})
            reasons[part["id"]]["trajectories"].append(trajectory["trajectory_id"])
    return {"limitations": list(group.get("limitations") or ()),
            "cannot_conclude": [dict(reason, trajectories=sorted(reason["trajectories"]))
                                for reason in sorted(reasons.values(), key=lambda reason: reason["id"])]}


def dossiers() -> list:
    """Los expedientes del paquete, en el orden de desbloqueo, con las ocho piezas que el mandato enumera."""
    out = []
    superseded = set(census.superseded_files())
    by_file = {entry["file"]: entry for entry in census.sets() if entry["file"] not in superseded}
    for group in groups_awaiting_review():
        entry = by_file[group["file"]]
        out.append(dict(group, foundation=foundation_of(entry), uncertainty=uncertainty_of(group),
                        cannot_conclude_by_trajectory={trajectory["trajectory_id"]: _cannot_conclude(trajectory)
                                                       for trajectory in group["trajectories"]}))
    return out
