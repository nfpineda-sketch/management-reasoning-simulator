"""P13-RP · El TEXTO del paquete único de revisión clínica humana, y su escritor.

``render_all()`` sólo devuelve el texto; ``write()`` lo escribe. El documento **no se edita a mano**: cualquier corrección va
en este módulo y se regenera.

EL IDIOMA. La estructura, el fundamento, la incertidumbre y la decisión van en español. Las frases clínicas de cada
trayectoria van **tal como están selladas**, en el idioma en que su registro las sella, porque un registro sellado no se
reescribe y traducirlas aquí pondría palabras que nadie aprobó donde va la evidencia.
"""
from __future__ import annotations

import json
from typing import Any, Mapping, Sequence

from . import (ANTECESOR, ANTECESOR_ID, ANTECESOR_WHY, DOCUMENTO, GATES, GENERATED_ON, MEASURED_TONIGHT, ORDER_IS_NOT,
               ORDER_RULE, PACKAGE_ID, RECORD_PATH, STATEMENT, VERSION, FEATURES_EXTRA, BRIDGE_SCOPE)
from .measure import bridge, dossiers, already_judged, summary
from trajectory_package import groups as tp_groups

LETTERS = ("A", "B", "C", "D", "E", "F", "G", "H")

#: Las ocho piezas que el apartado 13 enumera, en su orden y con lo que cada una contesta.
PIEZAS = (
    ("Contexto", "quién es el paciente y qué conjunto lo trae"),
    ("Arribo", "el estado fisiológico con el que llega, como el registro lo declara"),
    ("Intervenciones", "qué se hizo, y qué de lo planeado no llegó a hacerse"),
    ("Cronología", "en qué minuto ocurrió cada paso y cuánto avanzó el reloj"),
    ("Respuesta", "de dónde a dónde fue cada variable, y cuál no se movió"),
    ("Fundamento fisiológico", "qué mecanismo produce lo que se ve, y qué motor lo produce"),
    ("Incertidumbre", "qué no se sabe, y qué una revisión de esto no podría concluir"),
    ("Decisión concreta", "qué se te pide decidir, con las palabras de su fila del registro"),
)


def _n(value: Any) -> str:
    """Un número como el documento lo escribe: coma decimal y sin ceros de más. Un no-número va tal cual."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return str(value)
    if float(value) == int(value):
        return str(int(value))
    return f"{value:.2f}".rstrip("0").rstrip(".").replace(".", ",")


def _vitals(arrival: Mapping) -> str:
    return " · ".join(f"{name} {_n(value)}" for name, value in sorted(arrival.items()))


def _cabecera() -> list:
    out = [
        "# Paquete único de revisión clínica humana",
        "",
        "**Generado.** Este archivo lo produce `review_package.render.render_all()` y se compara byte a byte con su",
        "generador: **no se edita a mano**. Apartado 13 del mandato de ejecución nocturna del 2026-12-30.",
        "",
        f"**Qué es.** {STATEMENT}",
        "",
        "Es **un solo texto** con las trayectorias que esperan una revisión clínica humana, ordenadas por cuánta",
        "integración desbloquea revisarlas, y con las ocho piezas que el mandato enumera para cada una. Está escrito para",
        "leerse de corrido y decidir sin abrir diez expedientes: lo que cada expediente necesita está dentro del",
        "expediente, y los enlaces son para comprobar, no para entender.",
        "",
        "**Qué no es.** No corre fisiología, no genera ni regenera ninguna trayectoria, no recalcula ningún digesto",
        "histórico, no toca `clinical_core/`, el lector, las concesiones ni las instantáneas, no cablea ninguna pantalla,",
        "no concede ninguna autoridad —`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`— y **no registra ninguna revisión**",
        "**humana**. Empaquetar no es certificar, y certificar no es validar clínicamente.",
        "",
        "**La regla dura.** Ninguna persona docente ha revisado ninguna de estas trayectorias. Ninguna firma, ningún",
        "veredicto y ninguna fecha de revisión aparecen aquí, porque no existen. Si alguna vez aparecen, será porque una",
        "persona las puso, no porque este documento las supusiera.",
        "",
        "**Qué NO se te pide.** No se te pide una magnitud suelta. Cada decisión de este paquete se pregunta sobre una",
        "trayectoria completa y con su consecuencia clínica al lado; lo que el mandato prohíbe —pedir números aislados—",
        "no se hace aquí.",
        "",
    ]
    return out


def _como_se_lee(resumen: Mapping) -> list:
    out = [
        "## 1. Cómo se lee esto, y qué se decide",
        "",
        "Cada expediente trae las ocho piezas en este orden, y siempre el mismo:",
        "",
        "| Pieza | Qué contesta |",
        "|---|---|",
    ]
    out += [f"| **{nombre}** | {que} |" for nombre, que in PIEZAS]
    out += [
        "",
        "Lo que un grupo entero comparte —el paciente, el arribo, el mecanismo, las limitaciones— va **una vez**, al",
        "principio del expediente. Debajo, cada trayectoria trae sólo lo que la distingue. Así, leer un expediente es",
        "leer un paciente y después diez o veinte maneras de manejarlo, no veinte veces el mismo preámbulo.",
        "",
        "**El idioma de la evidencia.** Las frases clínicas de cada trayectoria van **tal como están selladas** en su",
        "registro —en inglés donde el registro las selló en inglés—, porque un registro sellado no se reescribe y una",
        "traducción hecha aquí pondría palabras que nadie aprobó donde va la evidencia. La estructura, el fundamento, la",
        "incertidumbre y la decisión son de este documento, y van en español.",
        "",
        "**Dónde se asienta lo que decidas.** Aquí no. Este documento no tiene formulario, no guarda nada y no cambia de",
        "estado al leerlo. Lo que decidas se asienta donde el proyecto asienta las decisiones: el Decision File",
        "(`docs/COLA_DECISIONES_AI_ADVISOR.md`) y, si deja de estar pendiente, la fila correspondiente del registro único",
        "(`docs/REGISTRO_UNICO_DECISIONES_PENDIENTES.md`). Para los grupos que **sí** tienen pantalla, la revisión",
        "interactiva —con su primera impresión ciega y su bloqueo irreversible— sigue siendo la *Faculty Trajectory",
        "Review* que ya existe; este texto no la reemplaza y no la simula.",
        "",
        "### El inventario, medido",
        "",
        "| | |",
        "|---|---:|",
        f"| trayectorias vivas en los registros sellados | **{resumen['census']['trajectories_live']}** |",
        f"| de ellas, con un veredicto humano sellado | {resumen['census']['with_a_human_verdict']} |",
        f"| **de ellas, esperando revisión humana** | **{resumen['census']['without_a_human_verdict']}** |",
        f"| grupos que esperan revisión | **{resumen['groups_awaiting_review']}** |",
        f"| de esos grupos, abribles hoy por una persona docente | {resumen['groups_reviewable_today']} |",
        f"| trayectorias abribles hoy | **{resumen['trajectories_reviewable_today']}** |",
        f"| digestos de registro que no recomputan | {len(resumen['census']['digests_that_do_not_recompute'])} |",
        "",
        "Las cifras salen del censo de `trajectory_package.census`, que lee `docs/revision/` y no declara ningún número a",
        "mano. Este paquete lo **reutiliza**: no vuelve a contar lo que ya estaba contado.",
        "",
    ]
    return out


def _orden(expedientes: Sequence[Mapping]) -> list:
    out = [
        "## 2. El orden de desbloqueo, y por qué es ése",
        "",
        "El mandato pide priorizar «las que desbloquean mayor integración». El orden sale de una **regla lexicográfica**",
        "**declarada** sobre cantidades **medidas**, aplicada en este orden:",
        "",
        "| # | Cantidad | Sentido | Por qué |",
        "|---:|---|---|---|",
    ]
    for position, (name, direction, why) in enumerate(ORDER_RULE, start=1):
        sentido = "de mayor a menor" if direction == "desc" else "alfabético"
        out.append(f"| {position} | `{name}` | {sentido} | {why} |")
    out += ["", "**Lo que este orden no es.**", ""]
    out += [f"* {frase}" for frase in ORDER_IS_NOT]
    out += [
        "",
        "Aplicada, da esto, y las cinco cantidades van a la vista para que puedas rehacerlo con otro criterio:",
        "",
        "| Orden | Expediente | ¿Abrible hoy? | Decisiones que informaría | Compuertas aguas abajo | Trayectorias sin veredicto |",
        "|---:|---|---|---:|---:|---:|",
    ]
    for position, group in enumerate(expedientes):
        out.append(
            f"| {LETTERS[position]} | `{group['set_id']}` | "
            f"{'**sí**' if group['revisable_hoy'] else 'no'} | {group['decisiones_que_informaria']} | "
            f"{group['compuertas_aguas_abajo']} | {group['trayectorias_sin_veredicto']} |")
    out += [
        "",
        "**La cadena que de verdad desbloquea, medida.** Hoy la hemorragia digestiva es el primero no porque sea la",
        "familia favorita, sino porque se puede abrir y es el grupo que más decisiones informa:",
        f"**{expedientes[0]['decisiones_que_informaria']}** a la vez, frente a "
        + " y ".join(f"**{group['decisiones_que_informaria']}** de `{group['set_id']}`" for group in expedientes[1:])
        + ". Detrás de él, la cadena medida es: certificar el",
        "núcleo activo → declarar el lector del tono común en el adaptador de la familia → autoridad sobre más",
        "observables (`TD-843`, dos puertas **en serie**). Las trayectorias con una orden de norepinefrina son las que",
        "alimentan esa cadena, y están todas en el expediente A.",
        "",
    ]
    return out


def _piezas_de_grupo(letter: str, number: int, group: Mapping) -> list:
    foundation = group["foundation"]
    uncertainty = group["uncertainty"]
    trajectories = group["trajectories"]
    primera = trajectories[0] if trajectories else {}
    out = [
        f"## {number}. Expediente {letter} — `{group['set_id']}`",
        "",
        f"**{group['trayectorias_sin_veredicto']} trayectorias · {'abrible hoy' if group['revisable_hoy'] else 'HOY NADIE PUEDE ABRIRLO'} · "
        f"{group['decisiones_que_informaria']} decisiones del registro único**",
        "",
        f"* **Registro sellado:** `docs/revision/{group['file']}`",
        f"* **Tipo de registro:** `{group['record_type']}`",
    ]
    if group["state"]:
        out.append(f"* **Estado que el registro declara de sí mismo:** `{group['state']}`")
    if group["blockers"]:
        out.append("* **Bloqueos para poder revisarlo:** " + ", ".join(f"`{name}`" for name in group["blockers"]))
    direct = (group.get("route") or {}).get("owned_by") or []
    through = group.get("route_through_a_package") or {}
    if direct:
        out.append("* **Cómo se abre:** la pantalla de " + ", ".join(f"`{name}`" for name in direct)
                   + ", que `app.py` ya entrega al lanzador docente")
    elif through.get("has_a_route"):
        out.append("* **Cómo se abre:** la página de " + ", ".join(f"`{name}`" for name in through["packages"])
                   + (f", detrás de `{through['flag']}`" if through.get("flag") else "")
                   + " —apagada por omisión y con su propia puerta de once condiciones—, que dibuja estas trayectorias "
                   + "porque las **deriva por medición**: ningún módulo nombra el archivo, y por eso el censo de "
                   + "módulos raíz no ve esta ruta (" + ", ".join(f"`{name}`" for name in through["records"]) + ")")
    else:
        out.append("* **Cómo se abre:** **de ninguna manera hoy**; los bloqueos de arriba dicen qué falta")
    out += ["", f"### {number}.1 Contexto", ""]
    if primera.get("context"):
        out += [f"> {primera['context']}", ""]
    if foundation.get("what_the_record_says_it_is"):
        out += ["Lo que el propio registro dice que es:", "",
                f"> {foundation['what_the_record_says_it_is']}", ""]
    if primera.get("baseline_facts"):
        out += ["Los hechos de base que el registro declara para todas sus trayectorias:", ""]
        out += [f"* {fact}" for fact in primera["baseline_facts"]]
        out.append("")
    if primera.get("banner"):
        out += [f"**Rótulo del propio registro:** {primera['banner']}", ""]

    out += [f"### {number}.2 Arribo", ""]
    # Los arribos se AGRUPAN por su valor y se nombran por las trayectorias que los traen: el identificador del caso no
    # está en todos los registros, y suponerlo sería declarar lo que no se midió.
    arrivals: dict = {}
    for trajectory in trajectories:
        key = json.dumps(trajectory["arrival"], sort_keys=True)
        slot = arrivals.setdefault(key, {"arrival": trajectory["arrival"], "trajectories": [], "case": set()})
        slot["trajectories"].append(trajectory["trajectory_id"])
        if trajectory.get("case_id") and isinstance(trajectory["case_id"], str):
            slot["case"].add(trajectory["case_id"])
        elif isinstance(trajectory.get("short"), str) and "·" in trajectory["short"]:
            # Donde el ítem no trae identificador de caso, a quién describe está en su propio rótulo corto, antes del
            # separador. Es lo que el registro dice de sí mismo, no una correspondencia supuesta.
            slot["case"].add(trajectory["short"].split("·")[0].strip())
    out += [("Las trayectorias de este grupo son manejos distintos de **un solo arribo**." if len(arrivals) == 1
             else f"Este grupo recorre **{len(arrivals)}** arribos distintos; cada uno con varios manejos."), "",
            "| Arribo, como el registro lo declara | Quién, según el propio registro | Trayectorias que llegan así |",
            "|---|---|---:|"]
    for slot in sorted(arrivals.values(), key=lambda part: sorted(part["trajectories"])[0]):
        caso = ", ".join(f"`{name}`" for name in sorted(slot["case"])) or "*el ítem no lo nombra*"
        out.append(f"| {_vitals(slot['arrival']) if slot['arrival'] else '*el registro no declara un arribo*'} | {caso} | "
                   f"{len(slot['trajectories'])} |")
    out += ["", f"Arribos distintos medidos en el grupo: **{len(arrivals)}**. Cuáles trayectorias llegan con cuál está en "
            f"{number}.9.", ""]

    out += [f"### {number}.3 Intervenciones", "",
            f"Lo que se hizo, por trayectoria, va en {number}.9. Aquí, lo que el grupo tiene en común:", ""]
    carried = sorted({intervention["action"] for trajectory in trajectories
                      for intervention in trajectory["interventions"] if intervention.get("action")})
    if carried:
        out += ["| Intervención ejecutada en alguna trayectoria del grupo |", "|---|"]
        out += [f"| {action} |" for action in carried]
    else:
        out.append("*Ninguna trayectoria de este grupo trae un paso marcado como intervención en su registro sellado.*")
    out.append("")
    never: dict = {}
    for trajectory in trajectories:
        for part in trajectory["not_reached"]:
            if isinstance(part, Mapping):
                never.setdefault(str(part.get("order")), {"order": part.get("order"), "why": part.get("why"),
                                                          "trajectories": []})["trajectories"].append(trajectory["trajectory_id"])
            else:                                                      # pragma: no cover - no ocurre hoy
                never.setdefault(str(part), {"order": str(part), "why": None, "trajectories": []})["trajectories"].append(
                    trajectory["trajectory_id"])
    if never:
        out += ["**Pasos del plan que el encuentro no dio.** El registro los declara, y por eso un título puede prometer un",
                "manejo que su curso no contiene:", "",
                "| Orden que el plan pedía | Por qué no ocurrió | Trayectorias |", "|---|---|---|"]
        for slot in sorted(never.values(), key=lambda part: str(part["order"])):
            out.append(f"| {slot['order']} | {slot['why'] or '—'} | "
                       + ", ".join(f"`{name}`" for name in sorted(slot["trajectories"])) + " |")
        out.append("")

    out += [f"### {number}.4 Cronología", ""]
    advances = sorted({step["advance"] for trajectory in trajectories for step in trajectory["chronology"]
                       if step.get("advance") is not None})
    lasts = sorted({trajectory["response"]["courses"][name]["last_minute"]
                    for trajectory in trajectories for name in trajectory["response"]["courses"]
                    if trajectory["response"]["courses"][name]["last_minute"] is not None})
    steps = sorted({len(trajectory["chronology"]) for trajectory in trajectories})
    out += ["| | |", "|---|---|",
            f"| pasos por trayectoria | {', '.join(str(part) for part in steps) or '—'} |",
            f"| avance del reloj por paso (min) | {', '.join(str(part) for part in advances) or '—'} |",
            f"| último minuto con lectura | {', '.join(str(part) for part in lasts) or '—'} |"]
    boundary = primera.get("boundary")
    if isinstance(boundary, Mapping) and boundary.get("message"):
        out += ["", "**La frontera del modelo de desarrollo, con las palabras del registro:**", "",
                f"> {boundary['message']}", ""]
    else:
        out.append("")

    out += [f"### {number}.5 Respuesta", "",
            "De dónde a dónde va cada variable en el grupo, medido sobre las series selladas. Un rango por variable, con",
            "el número de trayectorias en que esa variable **no se mueve**:", "",
            "| Variable | Primer valor (rango del grupo) → último valor (rango del grupo) | No se mueve en |",
            "|---|---|---:|"]
    variables: dict = {}
    for trajectory in trajectories:
        for name, course in trajectory["response"]["courses"].items():
            slot = variables.setdefault(name, {"from": [], "to": [], "still": 0, "n": 0})
            slot["from"].append(course["from"])
            slot["to"].append(course["to"])
            slot["n"] += 1
            if course["distinct_values"] <= 1:
                slot["still"] += 1
    for name in sorted(variables):
        slot = variables[name]
        try:
            desde = f"{_n(min(slot['from']))} – {_n(max(slot['from']))}"
            hasta = f"{_n(min(slot['to']))} – {_n(max(slot['to']))}"
        except TypeError:                                              # pragma: no cover - no ocurre hoy
            desde = hasta = "—"
        out.append(f"| `{name}` | {desde} → {hasta} | {slot['still']} de {slot['n']} |")
    out.append("")
    if not variables:
        out += ["*El registro de este grupo no trae series por minuto: lo que guarda es la vista que la revisión mostró,",
                "no una trayectoria medida variable por variable. Es parte de por qué hoy nadie lo puede revisar.*", ""]

    out += [f"### {number}.6 Fundamento fisiológico", "",
            "**Esto no lo afirma este documento.** Sale de tres sitios, y los tres se citan: lo que el registro declara de",
            "sí mismo, de qué candidato del núcleo salió, y qué motor produce cada variable, medido trayectoria por",
            "trayectoria.", "",
            "| | |", "|---|---|",
            "| candidato del núcleo del que salieron | "
            + (f"`{foundation['candidate']}` |" if foundation["candidate"] else "**no declarado** |"),
            f"| cómo se resolvió ese candidato | `{foundation['how_the_candidate_was_resolved']}` |",
            f"| estado de ese candidato en el linaje **hoy** | `{foundation['certification_at_lineage'] or '—'}` |",
            f"| ¿la sesión se abrió con el linaje rechazando el núcleo activo? | {'**sí**' if foundation['ran_against_a_noncertified_core'] else 'no'} |",
            f"| variables que se muestran desde el núcleo común | {', '.join('`%s`' % name for name in foundation['shown_from_the_common_core']) or '—'} |",
            f"| variables que se muestran desde el motor heredado | {', '.join('`%s`' % name for name in foundation['shown_from_the_legacy_engine']) or '—'} |",
            ""]
    coherence = foundation["coherence"]
    if coherence.get("trajectories") is not None:
        out += ["**La auditoría de coherencia que el registro trae**, citada y no recalculada:", "",
                "| | |", "|---|---:|",
                f"| trayectorias auditadas | {coherence['trajectories']} |",
                f"| variables con una diferencia medida entre los dos motores | {len(coherence['variables'] or ())} |",
                f"| **violaciones** | **{coherence['violations']}** |",
                f"| comprobaciones que no pudieron correr | {len(coherence['checks_that_could_not_run'] or ())} |",
                "",
                "Cero violaciones **no** significa que la presentación clínica sea la correcta: significa que los",
                "mecanismos comunes no se contradicen entre sí. Las dos cosas son distintas, y es la segunda la que está",
                "medida.", ""]
        if coherence.get("variables"):
            out += ["**Dónde difieren los dos motores**, variable por variable, con el primer ejemplo que el registro trae.",
                    "Una diferencia no es un error de ninguno de los dos: ninguno es patrón de referencia.", "",
                    "| Variable | Minutos con diferencia | Primer ejemplo, citado |", "|---|---:|---|"]
            for part in coherence["variables"]:
                if not isinstance(part, Mapping):
                    continue                                           # pragma: no cover - no ocurre hoy
                example = (part.get("examples") or [{}])[0]
                out.append(f"| `{part.get('variable')}` | {part.get('minutes')} | {example.get('detail')} "
                           f"(minuto {example.get('minute')}, `{example.get('case_id')}` camino {example.get('path_id')}) |")
            out.append("")
        if coherence.get("inert_common_variables"):
            out += ["**Variables comunes inertes**, es decir, las que mantienen un solo valor:", "",
                    "| Variable | En cuántas trayectorias |", "|---|---:|"]
            for part in coherence["inert_common_variables"]:
                out.append(f"| `{part.get('variable')}` | {part.get('trajectories')} de {part.get('of')} |")
            out.append("")
        for part in coherence.get("mechanism_divergences") or ():
            example = part.get("first_example") or {}
            out += [f"**Divergencia de mecanismo medida — `{part.get('check')}`** ({part.get('examples')} ejemplos). El primero,",
                    "citado:", "",
                    f"> minuto {example.get('minute')}, `{example.get('case_id')}` camino {example.get('path_id')}: "
                    f"{example.get('detail')}", ""]
    # Las mediciones de esta jornada hablan de la hemorragia digestiva: se muestran en el expediente de esa familia y en
    # ninguno más, porque en otro no dirían nada de sus trayectorias.
    tonight = MEASURED_TONIGHT if "GI_" in group["set_id"] else ()
    if tonight:
        out += ["**Dos mediciones de esta misma jornada que cambian qué se te pregunta.** Las hizo **otra línea de**",
                "**trabajo** de esta noche y **esta capa no las volvió a medir**: van citadas con su fuente, no como",
                "resultado propio.", ""]
        for part in tonight:
            out += [f"* **`{part['id']}`** — {part['what']}",
                    f"  *Qué cambia:* {part['what_it_changes']}",
                    f"  *Fuente:* {part['source']} · verificado por esta capa: "
                    f"{'sí' if part['verified_by_this_layer'] else '**no**'}"]
        out.append("")
    if foundation.get("lineage_refusals"):
        out += ["**Rechazos del linaje que el registro declara:**", ""]
        out += [f"* {refusal}" for refusal in foundation["lineage_refusals"]]
        out.append("")

    out += [f"### {number}.7 Incertidumbre", ""]
    if uncertainty["limitations"]:
        out += ["Las limitaciones que el propio registro sella, citadas:", ""]
        for limitation in uncertainty["limitations"]:
            if isinstance(limitation, Mapping):
                out += [f"* **`{limitation.get('id')}`** — {limitation.get('text')}"]
            else:
                out.append(f"* {limitation}")
        out.append("")
    if uncertainty["cannot_conclude"]:
        out += ["Y lo que una revisión de estas trayectorias **no podría concluir**, medido trayectoria por trayectoria y",
                "no declarado por conjunto:", "",
                "| Razón | En cuántas trayectorias | Qué dice |", "|---|---:|---|"]
        for reason in uncertainty["cannot_conclude"]:
            out.append(f"| `{reason['id']}` | {len(reason['trajectories'])} | {reason['text']} |")
        out.append("")

    out += [f"### {number}.8 Decisión concreta", "",
            "Esto es lo que se te pide. Cada fila es una decisión del registro único, con **las palabras de su propia**",
            "**fila** y con las trayectorias de este expediente que traen aquello sobre lo que pregunta.", ""]
    informing = [decision for decision in group["decisions"] if decision["informs"]]
    if informing:
        for decision in informing:
            out += [f"#### `{decision['decision']}`",
                    "",
                    f"* **Lo que su fila dice:** {decision['quoted']}",
                    f"* **Qué decide una revisión:** {decision['what_a_review_decides']}",
                    f"* **Estado del enlace entre esta decisión y estas trayectorias:** `{decision['link']}`"
                    + ("" if decision["link"] != "PROPOSED_NOT_DECIDED"
                       else " — propuesto por esta capa y **no** confirmado por nadie"),
                    f"* **Rasgo que pide:** " + (", ".join(f"`{feature}`" for feature in decision["asks_for"]) or "*ninguno: su fila nombra ella misma las trayectorias*"),
                    f"* **Trayectorias de este expediente que lo traen ({decision['carried_by']}):** "
                    + ", ".join(f"`{name}`" for name in decision["trajectories"]),
                    ""]
            premise = (bridge().get(decision["decision"]) or {}).get("superseded_premise")
            if premise:
                out += [f"  **Premisa superada.** {premise}", ""]
    else:
        out += ["**Ninguna.** Con lo que hoy traen estas trayectorias, revisarlas no informaría ninguna decisión del",
                "registro único. No es que la revisión sobre o que las trayectorias no valgan: es que lo que falta está",
                "aguas arriba, y está en los bloqueos de la cabecera de este expediente.", ""]
    no_informing = [decision for decision in group["decisions"] if not decision["informs"]]
    if no_informing:
        out += ["**Y lo que este expediente NO decide**, dicho en vez de callado. Una revisión de estas trayectorias no",
                "informa estas decisiones, cada una con su razón medida:", "",
                "| Decisión | Por qué no |", "|---|---|"]
        for decision in no_informing:
            razon = decision["why_it_does_not_inform"] or (
                "la fila pide " + ", ".join(f"`{feature}`" for feature in decision["asks_for"])
                + " y ninguna trayectoria de este grupo lo trae")
            out.append(f"| `{decision['decision']}` | {razon} |")
        out.append("")
    return out


def _trayectorias(number: int, group: Mapping) -> list:
    out = [f"### {number}.9 Trayectoria por trayectoria", "",
           "Lo común ya está arriba. De cada trayectoria va sólo lo que la distingue, en el mismo orden de las ocho",
           "piezas.", ""]
    for trajectory in group["trajectories"]:
        reasons = group["cannot_conclude_by_trajectory"].get(trajectory["trajectory_id"]) or []
        decisions = [decision["decision"] for decision in group["decisions"]
                     if trajectory["trajectory_id"] in decision["trajectories"]]
        out += [f"#### `{trajectory['trajectory_id']}` — {trajectory.get('short') or trajectory.get('title')}", ""]
        if trajectory.get("title") and trajectory.get("short"):
            out += [f"*{trajectory['title']}*", ""]
        if trajectory.get("purpose"):
            out += [f"* **Contexto · qué pregunta este camino:** {trajectory['purpose']}"]
        out.append(f"* **Arribo:** {_vitals(trajectory['arrival']) if trajectory['arrival'] else '*el registro no lo declara por trayectoria*'}")
        if trajectory["interventions"]:
            out.append("* **Intervenciones:** " + "; ".join(
                f"min {step['minute']} · {step['action']}" for step in trajectory["interventions"]))
        else:
            out.append("* **Intervenciones:** *ninguna marcada como tal en el registro*")
        chronology = trajectory["chronology"]
        if chronology:
            minutes = [str(step["minute"]) for step in chronology if step.get("minute") is not None]
            out.append(f"* **Cronología:** {len(chronology)} pasos, en los minutos {', '.join(minutes)}")
        if trajectory["not_reached"]:
            out.append("* **Lo que el plan pedía y no ocurrió:** " + "; ".join(
                str(part.get("order")) if isinstance(part, Mapping) else str(part) for part in trajectory["not_reached"]))
        if trajectory.get("same_course_as"):
            out.append(f"* **Esta pantalla repite el curso de** `{trajectory['same_course_as']}`")
        courses = trajectory["response"]["courses"]
        if courses:
            out.append("* **Respuesta:** " + "; ".join(
                f"`{name}` {_n(course['from'])} → {_n(course['to'])}"
                + ("" if course["distinct_values"] > 1 else " (**no se mueve**)")
                for name, course in sorted(courses.items())))
        differ = trajectory["response"]["consciousness_that_differs"]
        if differ:
            out.append(f"* **Las dos consciencias difieren en {len(differ)} de "
                       f"{trajectory['response']['consciousness_points']} lecturas**, la primera en el minuto "
                       f"{differ[0]['minute']}: la sala dice «{differ[0]['room']}» y el mecanismo compartido "
                       f"«{differ[0]['shared_mechanism']}»")
        extra = trajectory["features"]["extra"]
        if extra["crt_minutes_that_differ"]:
            out.append(f"* **Fundamento · el relleno capilar de los dos motores difiere** en "
                       f"{len(extra['crt_minutes_that_differ'])} minutos")
        # El control definitivo de la fuente va a nivel de grupo —la frontera lo dice con las mismas palabras en todas—;
        # por trayectoria sólo se dice cuando ALGO pasa: un paso de hemostasia ejecutado, o el falso positivo de la
        # heurística reutilizada, que es lo que `TD-860` declara.
        control = trajectory["features"]["source_control"]
        if control["carried_actions"]:
            out.append("* **Fundamento · control definitivo de la fuente:** un paso ejecutado lo nombra: "
                       + "; ".join(control["carried_actions"]))
        elif control["text_heuristic_of_the_reused_layer"] and not control["present"]:
            out.append("* **Fundamento · control definitivo de la fuente:** el registro lo **niega** y la heurística de "
                       "texto reutilizada lo daba por presente (`TD-860`); aquí cuenta como **ausente**")
        if reasons:
            out.append("* **Incertidumbre:** " + ", ".join(f"`{reason['id']}`" for reason in reasons))
        out.append("* **Decisión concreta que informa:** " + (", ".join(f"`{name}`" for name in decisions)
                                                              or "*ninguna de las que hoy están en el puente*"))
        out.append("")
    return out


def _veredictos_existentes(judged: Sequence[Mapping], number: int) -> list:
    out = [
        f"## {number}. Los veredictos que ya existen, y qué de ellos **no** está verificado",
        "",
        "Este matiz se conserva y no se borra. Hay grupos que **sí** llevan un veredicto humano sellado; en varios de",
        "ellos, el propio registro declara que el veredicto fue **reportado** y **no verificado contra el almacén**",
        "**persistido**. Un veredicto reportado no es un veredicto comprobado, y leerlo como si lo fuera es exactamente",
        "el error que este paquete evita.",
        "",
        "| Registro humano | Conteos que reporta | Escenarios | ¿Qué de él no se verificó? |",
        "|---|---|---:|---:|",
    ]
    for row in judged:
        counts = row["counts"] or {}
        rendered = " · ".join(f"{name} {value}" for name, value in sorted(counts.items())) if counts else "—"
        out.append(f"| `{row['record']}` | {rendered} | {len(row['scenarios'])} | "
                   f"{len(row['not_verified']) if row['not_verified'] else '**nada: verificado**'} |")
    out.append("")
    for row in judged:
        if not row["not_verified"]:
            continue
        out += [f"**`{row['record']}`** — lo que su propio registro declara como no verificado:", ""]
        out += [f"* {part}" for part in row["not_verified"]]
        out.append("")
    out += [
        "Qué hacer con esto es **una decisión tuya, y no es técnica**: si la trazabilidad de una ratificación exige el",
        "contenido persistido, estos cuatro registros piden una re-verificación o una limitación declarada. Nada de lo",
        "que hoy está certificado depende de resolverla, y por eso no bloquea ninguna línea.",
        "",
    ]
    return out


def _fuera(resumen: Mapping, number: int) -> list:
    return [
        f"## {number}. Lo que este paquete deja fuera, y por qué",
        "",
        "| Qué | Por qué no entra |",
        "|---|---|",
        "| Las trayectorias comparativas de los candidatos de fisiología (`docs/PHASE4_PHYSIOLOGY_CANDIDATE_TRAJECTORIES.md`) "
        "| **no están selladas como un conjunto de revisión**: viven en un documento y no en `docs/revision/`, así que el "
        "censo no las ve y no tienen digesto que las ate a una evidencia. Nadie las ha revisado, y sellarlas es el paso "
        "previo a poder revisarlas. |",
        "| Las 20 trayectorias de la etapa 3B en sus dos representaciones anteriores | están **superadas** por el segundo "
        "sucesor, que es el que este paquete trae. Las dos anteriores siguen donde están, byte por byte. |",
        "| Las trayectorias que ya llevan un veredicto humano | no esperan revisión: lo que de ellas queda abierto está en "
        "el apartado 3, y es otra pregunta. |",
        "| Cualquier magnitud suelta | el mandato prohíbe pedir magnitudes aisladas, y este paquete no pide ninguna: cada "
        "decisión va con la trayectoria completa que la informa. |",
        "",
        f"Sumado: de las **{resumen['census']['trajectories_live']}** trayectorias vivas, "
        f"**{resumen['census']['with_a_human_verdict']}** ya llevan veredicto y "
        f"**{resumen['census']['without_a_human_verdict']}** lo esperan. Este paquete trae esas "
        f"{resumen['census']['without_a_human_verdict']}, y de ellas "
        f"**{resumen['trajectories_reviewable_today']}** se pueden abrir hoy.",
        "",
    ]


def _compuertas(number: int) -> list:
    out = [
        f"## {number}. Las compuertas aguas abajo, y dónde se lee su estado",
        "",
        "Este paquete **no copia** el valor de ninguna compuerta. Un valor copiado se desfasa, y la certificación del",
        "núcleo activo se está trabajando en otra línea de esta misma jornada: si se cierra, dos de estas compuertas",
        "cambian de estado sin que nadie toque este documento. Por eso aquí va **dónde** se lee, no cuánto vale.",
        "",
        "| Compuerta | Qué exige | Dónde se lee su estado | Fuente |",
        "|---|---|---|---|",
    ]
    for gate in GATES:
        out.append(f"| `{gate['id']}` | {gate['what']} | `{gate['where']}` | {gate['source']} |")
    out += [
        "",
        "Para leerlas todas de una vez, sin abrir nada ni encender nada:",
        "",
        "```",
        "python3.11 -c \"import review_package, json; print(json.dumps(review_package.gates(), ensure_ascii=False, indent=1))\"",
        "```",
        "",
        "**Un dato medido que importa para el expediente A, y su límite.** Con el lector del tono cableado y 8 mcg/min de",
        "norepinefrina desde el minuto 20, la sistólica sube de 88,0 a 103,2 en `gi_bleed_57m` (+15,2 mmHg a los 40",
        "minutos, +14,6 ya a los 5) y de 98,0 a 114,9 en `gi_bleed_72f` (+16,9 y +16,3), sin mover el minuto de la orden",
        "(`TD-843`, `test_tone_wiring_gates_analysis.py`). **Esa medición se hizo bajo la vista previa de certificación,**",
        "**que NO es evidencia de que el linaje real acepte el núcleo.** Lo que afirma es la *forma* del efecto —no mueve",
        "el minuto de la orden, sube después, y el efecto temprano es menor que el tardío—, nunca que una magnitud esté",
        "aprobada. Cablear el lector sigue siendo una decisión clínica, y es la que el expediente A alimenta.",
        "",
    ]
    return out


def _verificacion(resumen: Mapping, expedientes: Sequence[Mapping], number: int) -> list:
    declared = bridge()
    out = [
        f"## {number}. Procedencia y verificación",
        "",
        "| | |",
        "|---|---|",
        f"| versión de esta capa | `{VERSION}` |",
        f"| generado el | {GENERATED_ON} |",
        f"| registro sellado de este paquete | `docs/revision/{RECORD_PATH.name}` (`{PACKAGE_ID}`) |",
        f"| registro **antecesor**, que no se reescribe | `docs/revision/{ANTECESOR}` (`{ANTECESOR_ID}`) |",
        "| escritor | `review_package.render.write()`; `render_all()` sólo devuelve el texto |",
        f"| grupos que recorre | {len(expedientes)} |",
        f"| trayectorias que recorre | {resumen['trajectories_awaiting_review']} |",
        f"| decisiones declaradas en el puente | {len(declared)} ({len(tp_groups.BRIDGE)} reutilizadas de P10-TP, "
        f"{len(declared) - len(tp_groups.BRIDGE)} nuevas) |",
        f"| rasgos medibles | {len(tp_groups.FEATURES) + len(FEATURES_EXTRA)} "
        f"({len(tp_groups.FEATURES)} reutilizados, {len(FEATURES_EXTRA)} nuevos) |",
        "",
        f"**Por qué hay un sucesor.** {ANTECESOR_WHY} El antecesor sigue donde está, byte por byte, y este registro lo",
        "nombra con su digesto: un registro generado es inmutable y una representación nueva es un **sucesor**, nunca una",
        "corrección en el sitio.",
        "",
        "**Lo reutilizado, y no vuelto a escribir.** El censo de `docs/revision/`, la medición de rasgos por trayectoria,",
        "la resolución del candidato del núcleo y la lista de lo que una revisión no podría concluir vienen de",
        "`trajectory_package` (P10-TP) **sin tocarlo**: este paquete lo lee y no lo modifica. La clasificación de las",
        "decisiones viene de la reconciliación sucesora (`docs/PHASE12_RECONCILIACION_SUCESORA.md`), que es la que las",
        "parte en siete clases.",
        "",
        "**Un defecto de medición hallado al reutilizar, declarado y no propagado.** El rasgo `DEFINITIVE_SOURCE_CONTROL`",
        "de `trajectory_package.groups.features_of` se mide buscando «definitive control» en el propósito, el título y la",
        "frontera. En el conjunto del opioide acierta. En las **veinte** trayectorias de la etapa 3B sale **presente al**",
        "**revés**: la frontera dice «definitive control of the bleeding source is outside this development model», que",
        "contiene la frase y no contiene la negación que esa heurística busca, mientras la propia trayectoria declara en",
        "`baseline_facts` que «No definitive control of the bleeding occurs in any of these trajectories». Esta capa no",
        "propaga el falso positivo: exige un paso **ejecutado** que nombre la hemostasia y lee la negación en todo el",
        "texto declarado del ítem. El módulo ajeno **no se tocó** y el defecto queda declarado en `TD-860`.",
        "",
        "**Una segunda medición de la ruta, y por qué hizo falta.** El censo de P10-TP mide la ruta sobre los **módulos**",
        "**raíz**: quién fija el archivo como su conjunto y si `app.py` entrega su página. Eso deja fuera una ruta real,",
        "porque un **paquete de directorio** puede dibujar trayectorias que **deriva por medición** sin nombrar el archivo",
        "en ninguna línea. Es el caso de las 18 del opioide: `trajectory_package` las admite midiendo y las dibuja detrás",
        "de `MRS_TRAJECTORY_PACKAGE`. Leído sólo con el censo, este paquete habría dicho que **hoy nadie puede abrirlas**,",
        "que es falso y habría mandado a cablear algo ya cableado. La segunda medición es de tres pasos y ninguno",
        "declarado: qué registro sellado lista trayectorias con el prefijo del archivo, qué paquete de directorio fija ese",
        "registro, y si `app.py` nombra ese paquete.",
        "",
        "**Aislamiento.** Este paquete es un **directorio**, no un módulo raíz: el censo de módulos raíz no se mueve.",
        "Ninguna pantalla lo importa, `app.py` no lo nombra, y no importa `clinical_core`, el motor, el lector ni ningún",
        "módulo de autoridad, de tono o de sombra: todo lo que lee son JSON sellados y dos módulos puros de",
        "`trajectory_package`.",
        "",
        "**Lo que este documento no demuestra.** Que una trayectoria esté aquí no dice que sea correcta, ni que su",
        "fisiología esté validada, ni que su candidato esté certificado. Lo único que este documento demuestra es que",
        "están **medidas, selladas y listas para que alguien las juzgue**. Nada de esto está validado clínicamente, y no",
        "lo estará hasta que una persona docente lo revise de verdad.",
        "",
    ]
    return out


def render_all() -> str:
    """El documento entero. Sólo devuelve texto: no escribe nada."""
    resumen = summary()
    expedientes = dossiers()
    lines: list = []
    lines += _cabecera()
    lines += _como_se_lee(resumen)
    lines += _orden(expedientes)
    lines += ["---", ""]
    for position, group in enumerate(expedientes):
        number = 3 + position
        lines += _piezas_de_grupo(LETTERS[position], number, group)
        lines += _trayectorias(number, group)
        lines += ["---", ""]
    siguiente = 3 + len(expedientes)
    lines += _veredictos_existentes(already_judged(), siguiente)
    lines += _fuera(resumen, siguiente + 1)
    lines += _compuertas(siguiente + 2)
    lines += _verificacion(resumen, expedientes, siguiente + 3)
    return "\n".join(lines).rstrip("\n") + "\n"


def write() -> str:
    """Escribe el documento. Herramienta: ninguna prueba la llama."""
    text = render_all()
    DOCUMENTO.write_text(text, encoding="utf-8")
    return text


if __name__ == "__main__":                             # pragma: no cover - el punto de entrada de la herramienta
    print(f"{DOCUMENTO}: {len(write().splitlines())} líneas")
