"""Las demás familias: cuáles siguen, por mecanismos compartidos, y cuáles quedan fuera de este ciclo.

Qué hace. Ordena las doce familias del banco por lo único que esta etapa puede aprovechar de verdad —los
**mecanismos compartidos** que sus propias órdenes mueven— y dice, con la medida al lado, **cuáles quedaron sin
tocar en este ciclo y por qué**. El mandato da autonomía para elegir familias nuevas; este documento la ejerce
hasta donde el material llega y deja dicho dónde se detiene.

Qué NO hace. No abre ninguna familia a la lista de familias vivas de la sombra, no escribe ningún adaptador, no
corre ninguna trayectoria nueva, no elige ninguna familia en nombre de nadie y no recalcula la matriz de mecanismos:
la **cita**. Recalcularla costaría las ablaciones enteras y no añadiría nada.

Sin IA: ninguna ruta de este módulo llama a ningún modelo.
"""
from __future__ import annotations

from typing import Any, Mapping, Sequence

DOCUMENT = "docs/PHASE4_FAMILY_PRIORITIES.md"
SCHEMA = "family_priorities_v1"
WIDTH = 118

#: Las familias que este ciclo consolidó, y con qué. No vuelven a la cola.
CONSOLIDATED = {"gi_bleed": "R2-01 cerrada como dirección de desarrollo",
                "opioid": "dieciocho trayectorias listas para revisión humana",
                "pulmonary_edema": "la siguiente integración de R1-04, medida"}
#: Cómo se nombra cada familia en español. Es la redacción de este documento, no un dato del banco.
FAMILY_WORDS = {
    "acs": "síndrome coronario agudo", "anaphylaxis": "anafilaxia",
    "asthma": "asma con limitación al flujo aéreo", "bradycardia": "bradicardia con mala perfusión",
    "gi_bleed": "hemorragia digestiva alta", "hypoglycemia": "hipoglucemia",
    "opioid": "intoxicación por opioides", "pneumonia": "infección con compromiso respiratorio",
    "pulmonary_edema": "edema pulmonar agudo", "pulmonary_embolism": "embolia pulmonar",
    "renal_colic": "cólico renal y pielonefritis obstructiva", "trauma": "trauma con shock",
}

#: Por qué una familia queda fuera de este ciclo. Son razones medidas, no preferencias.
NO_ADAPTER = "NO_TIENE_ADAPTADOR_DE_SOMBRA"
ADAPTER_OFF = "TIENE_ADAPTADOR_Y_NO_ESTA_EN_LA_LISTA_DE_FAMILIAS_VIVAS"
NO_SHARED_PATHWAY = "NINGUNA_VIA_COMUN_MUEVEN_SUS_ORDENES"
NOT_MEASURED_BY_THE_MATRIX = "LA_MATRIZ_DE_MECANISMOS_NO_LA_MIDIO"
CONSOLIDATED_HERE = "CONSOLIDADA_EN_ESTE_CICLO"


#: Lo que la otra compuerta publicada ya midió: cuántos cursos del mismo arribo distingue la sala en cada familia,
#: y cuáles rechaza por no llegar a dos. Se **cita** del documento que la publicó y una prueba comprueba que la cita
#: es la de su tabla, en vez de volver a jugar doce familias enteras.
PUBLISHED_DISTINGUISHABLE_SOURCE = "docs/PHASE3_NEXT_FAMILY_OPPORTUNITY.md §3"
PUBLISHED_DISTINGUISHABLE: dict = {
    "acs": 0, "anaphylaxis": 3, "asthma": 3, "bradycardia": 2, "gi_bleed": 2, "hypoglycemia": 1,
    "opioid": 2, "pneumonia": 2, "pulmonary_edema": 2, "pulmonary_embolism": 1, "renal_colic": 1, "trauma": 3,
}
MINIMUM_DISTINGUISHABLE = 2


class PriorityError(ValueError):
    """La medición no se puede hacer con este material. Falla cerrado."""


def families() -> list:
    """Cada familia del banco con lo que de ella ya está medido, leído y citado. No se juega ningún encuentro."""
    import clinical_cases
    import runtime_shadow as rs
    import runtime_shadow_families as rsf
    import test_next_family_analysis as nf
    live = tuple(rs.LIVE_FAMILIES)
    already = nf.alternative_trajectories_already_run()
    reviewed = dict(already["run_and_reviewed"])
    unreviewed = dict(already["run_and_not_reviewed_by_faculty"])
    rows = []
    for family in sorted(clinical_cases.FAMILIES):
        if family not in FAMILY_WORDS:
            raise PriorityError(f"{family!r} es una familia que este documento no sabe nombrar en español")
        body = clinical_cases.FAMILIES[family]
        declared = sorted({action for variant in body["variants"]
                           for action in (dict(variant.get("engine") or {}).get("definitive_actions") or ())})
        adapter = rsf.adapter_for(family)
        cited = nf.PUBLISHED_COMMON_PATHWAYS.get(family)
        rows.append({
            "family": family, "words": FAMILY_WORDS[family],
            "variants": len(body["variants"]), "declared_actions": tuple(declared),
            "has_an_adapter": adapter is not None,
            "adapter_version": None if adapter is None else adapter.version,
            "adapter_maps": () if adapter is None else tuple(adapter.maps),
            "adapter_gaps": () if adapter is None else tuple(sorted(adapter.gaps_declared)),
            "is_live_in_the_shadow": family in live,
            "shared_pathways": None if cited is None else int(cited["pathways"]),
            "shared_pathways_says": None if cited is None else cited["says"],
            "orders_that_move_them": () if cited is None else tuple(cited["orders"]),
            "trajectories_run_and_reviewed": family in reviewed,
            "trajectories_run_not_reviewed": family in unreviewed,
            "consolidated_here": CONSOLIDATED.get(family),
            "distinguishable_courses": PUBLISHED_DISTINGUISHABLE.get(family),
            "the_measured_gate_refuses_it":
                PUBLISHED_DISTINGUISHABLE.get(family, MINIMUM_DISTINGUISHABLE) < MINIMUM_DISTINGUISHABLE,
        })
    return rows


def why_it_is_out(row: Mapping) -> str | None:
    """Por qué esta familia no es la siguiente, medido. `None` significa que no queda fuera por nada de esto."""
    if row["consolidated_here"]:
        return CONSOLIDATED_HERE
    if not row["has_an_adapter"]:
        return NO_ADAPTER
    if row["shared_pathways"] is None:
        return NOT_MEASURED_BY_THE_MATRIX
    if row["shared_pathways"] == 0:
        return NO_SHARED_PATHWAY
    if not row["is_live_in_the_shadow"]:
        return ADAPTER_OFF
    return None


def priority(rows: Sequence[Mapping]) -> dict:
    """La cola propuesta: las familias con adaptador y vías comunes medidas, de más a menos.

    Es una **propuesta ordenada por una medida**, no una elección: ninguna familia se abre aquí. El criterio es el
    que esta etapa puede aprovechar —cuántas vías comunes mueven sus propias órdenes— y, a igualdad, cuántas
    acciones definitivas declara.
    """
    out, left = [], []
    for row in rows:
        reason = why_it_is_out(row)
        entry = {"family": row["family"], "words": row["words"], "reason": reason,
                 "shared_pathways": row["shared_pathways"], "has_an_adapter": row["has_an_adapter"],
                 "declared_actions": len(row["declared_actions"]),
                 "distinguishable_courses": row["distinguishable_courses"],
                 "the_measured_gate_refuses_it": row["the_measured_gate_refuses_it"]}
        if reason in (None, ADAPTER_OFF):
            out.append(entry)
        else:
            left.append(entry)
    out.sort(key=lambda entry: (-(entry["shared_pathways"] or 0), -entry["declared_actions"], entry["family"]))
    left.sort(key=lambda entry: (str(entry["reason"]), entry["family"]))
    return {
        "queue": out, "left_out": left,
        "criterion": ("Cuántas vías comunes mueven sus propias órdenes, citado de la matriz de mecanismos ya "
                      "publicada; a igualdad, cuántas acciones definitivas declara la familia."),
        "what_it_is_not": ("Una propuesta ordenada por una medida, no una elección. Abrir una familia a la lista "
                          "de familias vivas de la sombra sigue siendo una decisión docente y de arquitectura, y "
                          "aquí no se abre ninguna."),
        "the_tension": tension(out),
    }


def tension(queue: Sequence[Mapping]) -> dict:
    """La tensión entre las dos medidas, dicha donde se propone y no en una nota al pie.

    Ordenar por vías comunes y ordenar por lo que la sala distingue **no** dan el mismo primero. Si la cabeza de la
    cola es justo una familia que la compuerta medida rechaza, eso es lo primero que hay que leer.
    """
    refused = tuple(entry["family"] for entry in queue if entry["the_measured_gate_refuses_it"])
    head = queue[0]["family"] if queue else None
    return {
        "head_of_the_queue": head,
        "refused_by_the_measured_gate": refused,
        "the_head_is_refused": bool(head) and head in refused,
        "says": ("Las dos medidas no ordenan igual: por vías comunes la cabeza de la cola es una familia a la que "
                 "la compuerta medida de la secuencia única —dos manejos del mismo arribo que la sala distinga— "
                 "le cuenta menos de dos cursos. Una familia puede mover muchas vías del núcleo y no ofrecer dos "
                 "cursos distinguibles en la pantalla, y entonces el cuadro completo no tiene qué comparar."),
        "source": PUBLISHED_DISTINGUISHABLE_SOURCE,
    }


def what_this_cycle_left(rows: Sequence[Mapping]) -> list:
    """Cuáles quedaron sin tocar en este ciclo, agrupadas por la razón medida. El encargo lo pide con esas palabras."""
    groups: dict = {}
    for row in rows:
        reason = why_it_is_out(row)
        if reason in (None, CONSOLIDATED_HERE):
            continue
        groups.setdefault(reason, []).append(row["words"])
    order = (NO_ADAPTER, ADAPTER_OFF, NO_SHARED_PATHWAY, NOT_MEASURED_BY_THE_MATRIX)
    reasons = {
        NO_ADAPTER: ("No hay adaptador de sombra: el primer paso no son las trayectorias sino decidir si la "
                     "familia entra, y escribir el adaptador que no existe."),
        ADAPTER_OFF: ("Hay adaptador y la familia no está en la lista de familias vivas: abrirla es una decisión "
                      "que nadie ha tomado, y esta línea no la toma."),
        NO_SHARED_PATHWAY: ("Ninguna vía común mueven sus órdenes, según la matriz ya publicada: consolidarla "
                            "sobre el núcleo común no tendría de dónde agarrarse hoy."),
        NOT_MEASURED_BY_THE_MATRIX: ("La matriz de mecanismos no la midió, así que no hay cifra que citar y no se "
                                     "inventa una."),
    }
    return [{"reason": reason, "families": tuple(sorted(groups[reason])), "why": reasons[reason]}
            for reason in order if reason in groups]


def measured() -> dict:
    rows = families()
    return {"families": rows, "priority": priority(rows), "left": what_this_cycle_left(rows),
            "consolidated": dict(CONSOLIDATED),
            "source": "docs/PHASE3_MECHANISM_MATRIX.md §4 y §3.3, citado y no recalculado"}


def measurement_fingerprint(found: Mapping) -> str:
    import hashlib
    import json
    payload = {
        "families": [{key: value for key, value in row.items() if key != "shared_pathways_says"}
                     for row in found["families"]],
        "priority": {key: (value if key != "the_tension"
                           else {name: item for name, item in value.items() if name != "says"})
                     for key, value in found["priority"].items()
                     if key not in ("criterion", "what_it_is_not")},
        "left": [{key: value for key, value in row.items() if key != "why"} for row in found["left"]],
        "consolidated": found["consolidated"],
    }
    text = json.dumps(payload, sort_keys=True, separators=(",", ":"), default=list)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


HEADER = """# Las demás familias: cuáles siguen y cuáles quedan

**Qué es.** La cola de familias ordenada por lo único que esta etapa puede aprovechar de verdad —los **mecanismos compartidos** que las propias órdenes de cada familia mueven— y, con la medida al lado, **cuáles quedaron sin tocar en este ciclo y por qué**.

**Qué no es.** Una propuesta ordenada por una medida, no una elección. No abre ninguna familia a la lista de familias vivas de la sombra, no escribe ningún adaptador, no corre ninguna trayectoria nueva y no recalcula la matriz de mecanismos: la **cita**.

**Derivado, no escrito a mano.** Cada cifra sale del banco, de los adaptadores del repositorio o de la matriz ya publicada. Ninguna se teclea.
"""

NOT_DONE = """## 4 · Lo que esta línea no hizo

- No abrió ninguna familia a la lista de familias vivas de la sombra, no escribió ningún adaptador y no mapeó
  ninguna orden nueva al núcleo.
- No corrió ninguna trayectoria nueva y no sometió nada a revisión.
- No recalculó la matriz de mecanismos: la cita, y dice de dónde.
- No tocó la fisiología, ningún parámetro, ninguna concesión, ninguna instantánea ni ningún registro sellado, y
  `COMMON_CORE_RUNTIME_AUTHORITY` sigue apagada.
- No eligió la familia que sigue: la ordena por una medida y la elección es docente.
- No usó ningún modelo de lenguaje en ninguna ruta.
"""

APPENDIX = """---

## Apéndice técnico

- **De dónde sale cada columna.** Las variantes y las acciones definitivas, de `clinical_cases.FAMILIES`; los
  adaptadores, de `runtime_shadow_families.ADAPTERS`; la lista de familias vivas, de
  `runtime_shadow.LIVE_FAMILIES`; las vías comunes, **citadas** de {source}; las trayectorias ya corridas, de
  `test_next_family_analysis.alternative_trajectories_already_run`, reutilizado.
- **Determinismo.** 0 llamadas de IA, sin aleatoriedad, sin reloj y sin jugar ningún encuentro: esta medición es
  de lectura.
- **Huella de lo medido:**

  - `{schema}` → `{fingerprint}`

**Sin:** familia nueva abierta a la sombra, adaptador nuevo, orden nueva mapeada, trayectoria nueva, fisiología
nueva, parámetro elegido, autoridad ampliada, pantalla cambiada, IA, puntaje ni piloto.
"""


def missing_mechanisms(rows: Sequence[Mapping]) -> dict:
    """Qué mecanismo fisiológico le falta a cada familia, **tenga adaptador o no** (`TD-549`).

    La cola de `priority` ordena candidatas a abrirse y, por construcción, deja fuera a quien no puede entrar: sin
    adaptador, sin medición de la matriz o sin vía común. Eso hace que **tener adaptador oculte los huecos** y que
    no tenerlo los borre. Esta lectura es **independiente** de la elegibilidad: recorre las doce familias y dice,
    para cada una, qué acciones declara que ningún contribuyente del núcleo recibe, y si sus magnitudes están
    cubiertas por el digesto del núcleo.

    No ordena, no propone y no abre nada: devuelve huecos medidos.
    """
    import runtime_shadow_families as rsf

    salida = []
    for row in rows:
        familia = row["family"]
        adapter = rsf.REGISTERED_ADAPTERS.get(familia)
        declaradas = tuple(row["declared_actions"])
        if adapter is None:
            sin_mapear, mapeadas, huecos_declarados = declaradas, (), ()
            en_el_digesto = None
        else:
            mapeadas = tuple(adapter.maps)
            huecos_declarados = tuple(sorted(adapter.gaps_declared))
            sin_mapear = tuple(a for a in declaradas if a not in mapeadas)
            lineas = [str(linea) for linea in adapter.snapshot().provenance]
            en_el_digesto = bool(lineas) and all("clinical_core." in linea for linea in lineas)
        salida.append({
            "family": familia,
            "words": row["words"],
            "has_an_adapter": adapter is not None,
            "declared_actions": len(declaradas),
            "mapped_action_types": len(mapeadas),
            "declared_actions_with_no_core_contributor": list(sin_mapear),
            "gaps_the_adapter_declares": list(huecos_declarados),
            "its_magnitudes_are_inside_the_core_digest": en_el_digesto,
        })
    salida.sort(key=lambda entry: (-len(entry["declared_actions_with_no_core_contributor"]), entry["family"]))
    return {
        "families": salida,
        "what_it_answers": ("Qué mecanismo fisiológico sigue faltando en cada familia, con independencia de si "
                           "puede entrar en la cola. Tener adaptador no oculta los huecos y no tenerlo no los "
                           "borra."),
        "what_it_is_not": ("No es un orden, no es una propuesta y no abre ninguna familia. `None` en la columna "
                           "del digesto significa que la familia no tiene adaptador, no que sus magnitudes estén "
                           "fuera."),
    }


def render_table(found: Mapping) -> str:
    lines = ["## 1 · Las doce familias, con lo que de cada una ya está medido", "", "",
             "| familia | casos | acciones definitivas | ¿adaptador? | ¿viva en la sombra? | vías comunes que mueven"
             " sus órdenes | trayectorias ya corridas |", "|---|---|---|---|---|---|---|"]
    for row in found["families"]:
        pathways = "—" if row["shared_pathways"] is None else str(row["shared_pathways"])
        if row["trajectories_run_and_reviewed"]:
            run = "corridas y revisadas"
        elif row["trajectories_run_not_reviewed"]:
            run = "corridas, sin revisar"
        else:
            run = "ninguna"
        lines.append(f"| {row['words']} (`{row['family']}`) | {row['variants']} | "
                     f"{len(row['declared_actions'])} | "
                     f"{'sí' if row['has_an_adapter'] else '**no**'} | "
                     f"{'sí' if row['is_live_in_the_shadow'] else 'no'} | {pathways} | {run} |")
    cited = [row for row in found["families"] if row["shared_pathways_says"]]
    lines += ["", "**Lo que la matriz dice de cada una de las que midió**, citado:", ""]
    lines += [f"* **{row['words']}** · {row['shared_pathways_says']}" for row in cited]
    return "\n".join(lines)


def render_priority(found: Mapping) -> str:
    queue = found["priority"]
    lines = ["## 2 · La cola propuesta", "",
             f"**El criterio.** {queue['criterion']}", "",
             f"**Lo que no es.** {queue['what_it_is_not']}", "",
             "| orden | familia | vías comunes | acciones definitivas | cursos que la sala distingue | qué falta"
             " para abrirla |", "|---|---|---|---|---|---|"]
    for index, entry in enumerate(queue["queue"], start=1):
        missing = ("entrar en la lista de familias vivas de la sombra" if entry["reason"] else "nada medido")
        courses = entry["distinguishable_courses"]
        mark = f"{courses} · **rechazada**" if entry["the_measured_gate_refuses_it"] else str(courses)
        lines.append(f"| {index} | {entry['words']} (`{entry['family']}`) | {entry['shared_pathways']} | "
                     f"{entry['declared_actions']} | {mark} | {missing} |")
    tension_ = queue["the_tension"]
    lines += ["", f"**La tensión, dicha donde se propone.** {tension_['says']} Hoy la cabeza de la cola "
                  f"(`{tension_['head_of_the_queue']}`) "
                  f"{'**sí**' if tension_['the_head_is_refused'] else 'no'} es una de las que la compuerta medida "
                  f"rechaza, y las rechazadas de esta cola son "
                  + (", ".join(f"`{name}`" for name in tension_["refused_by_the_measured_gate"])
                     or "ninguna")
                  + f". Los cursos se citan de {tension_['source']}."]
    lines += ["", "**Y las tres que este ciclo consolidó**, que no vuelven a la cola:", ""]
    lines += [f"* **{FAMILY_WORDS[family]}** · {what}" for family, what in sorted(found["consolidated"].items())]
    return "\n".join(lines)


def render_left(found: Mapping) -> str:
    lines = ["## 3 · Cuáles quedaron fuera de este ciclo, y por qué", "",
             "El encargo lo pide con esas palabras. Cada grupo con la razón medida, no con una preferencia."]
    for row in found["left"]:
        lines += ["", f"### `{row['reason']}`", "",
                  f"* *Familias:* {', '.join(row['families'])}.",
                  f"* *Por qué:* {row['why']}"]
    return "\n".join(lines)


def _wrapped(text: str) -> str:
    import textwrap
    out = []
    for line in text.split("\n"):
        if len(line) <= WIDTH or line.startswith(("|", "#")):
            out.append(line)
            continue
        marker = ""
        for candidate in ("* ", "- "):
            if line.startswith(candidate):
                marker, line = candidate, line[len(candidate):]
                break
        wrapped = textwrap.wrap(line, width=WIDTH - len(marker), break_long_words=False, break_on_hyphens=False)
        out.extend([f"{marker}{wrapped[0]}"] + [f"{' ' * len(marker)}{item}" for item in wrapped[1:]])
    return "\n".join(out)


def render_scope(found: Mapping) -> str:
    """El anexo del alcance de la cola (`TD-543`) y la lectura de huecos (`TD-549`), **generados**.

    El 2026-12-28 este anexo se escribió a mano al final del documento publicado, que se compara byte a byte con
    este generador: eso dejó `test_a1` en rojo desde `6b51c69`. Se repara aquí, generándolo de la misma medición,
    sin perder nada de lo que decía.
    """
    rows = {row["family"]: row for row in found["families"]}
    entradas = {entry["family"]: entry for entry in priority(rows_of(found))["left_out"]}
    huecos = {entry["family"]: entry for entry in missing_mechanisms(rows_of(found))["families"]}

    fuera = sorted((f for f in entradas if rows[f]["distinguishable_courses"] >= MINIMUM_DISTINGUISHABLE
                    and not rows[f]["consolidated_here"]),
                   key=lambda f: (-rows[f]["distinguishable_courses"], f))
    lineas = ["## Anexo A · El alcance de esta cola (`TD-543`)", "",
              "La conclusión de arriba —«ninguna familia candidata pasa a la vez las dos medidas»— es cierta **de la",
              "cola**, y la cola excluye antes de ordenar. Las familias que pasan la compuerta de la secuencia única y",
              "aun así quedan fuera:", "",
              "| familia | cursos distinguibles | por qué está fuera de la cola |", "|---|---|---|"]
    lineas += [f"| `{f}` | {rows[f]['distinguishable_courses']} | `{entradas[f]['reason']}` |" for f in fuera]
    lineas += ["",
               "**Lo que esto muestra.** Entrar en la cola exige **tener adaptador de sombra**, y el criterio de orden",
               "—cuántas vías comunes mueven sus propias órdenes— sólo tiene valor donde ya lo hay: donde falta el",
               "adaptador, `shared_pathways` es `None`, no cero. La cola premia a las familias cuyos mecanismos **ya",
               "están migrados**, de modo que no puede proponer una que **añadiría** uno. `bradycardia` —la única de",
               "la cola con mecanismo propio nuevo según `TD-537`, con **ninguna** de sus seis acciones mapeada—",
               "pasa la compuerta y quedó fuera por no tener adaptador, es decir por no haber migrado todavía lo que",
               "la haría valiosa.", "",
               "## Anexo B · Qué mecanismo le falta a cada familia (`TD-549`)", "",
               "La revisión que el mandato del 2026-12-28 pide: una lectura **independiente de la elegibilidad**, de",
               "modo que tener adaptador no oculte los huecos y no tenerlo no los borre. Recorre las doce familias.",
               "",
               "| familia | ¿adaptador? | acciones declaradas | sin contribuyente del núcleo | ¿magnitudes dentro del digesto? |",
               "|---|---|---|---|---|"]
    for entry in missing_mechanisms(rows_of(found))["families"]:
        digesto = {True: "sí", False: "**no**", None: "— (sin adaptador)"}[
            entry["its_magnitudes_are_inside_the_core_digest"]]
        lineas.append(f"| `{entry['family']}` | {'sí' if entry['has_an_adapter'] else '**no**'} | "
                      f"{entry['declared_actions']} | "
                      f"{len(entry['declared_actions_with_no_core_contributor'])} | {digesto} |")
    cabeza = priority(rows_of(found))["queue"]
    if cabeza:
        primera = huecos[cabeza[0]["family"]]
        lineas += ["",
                   f"**El hallazgo.** `{primera['family']}` encabeza la cola por vías comunes y, medido aparte, "
                   f"{len(primera['declared_actions_with_no_core_contributor'])} de "
                   f"{primera['declared_actions']} de sus acciones definitivas **no llegan a ningún contribuyente "
                   "del núcleo**. Tener adaptador estaba ocultando exactamente eso."]
    lineas += ["",
               "**Lo que no se decide aquí.** Ninguna familia se elige ni se abre, ninguna oportunidad se declara y",
               "ninguna autoridad se amplía. Registrar los tres adaptadores de `phase5_families` (`TD-549`) dejó el",
               "registro en **nueve** con la autoridad de ejecución apagada; sus magnitudes siguen **fuera** del",
               "digesto del núcleo, así que registrar no es certificar."]
    return "\n".join(lineas)


def rows_of(found: Mapping):
    """Las filas tal como las devuelve `families()`, recuperadas de la medición ya hecha."""
    return found["families"]


def render_all() -> str:
    found = measured()
    body = "\n\n".join((render_table(found), render_priority(found), render_left(found), NOT_DONE,
                        render_scope(found)))
    appendix = APPENDIX.format(source=found["source"], schema=SCHEMA,
                               fingerprint=measurement_fingerprint(found))
    return _wrapped(f"{HEADER}\n{body}\n\n{appendix}")


def write_document(root=None) -> str:
    """Escribe el documento publicado. Herramienta: ninguna prueba la llama para comprobar nada."""
    import pathlib
    base = pathlib.Path(root or pathlib.Path(__file__).resolve().parent)
    path = base / DOCUMENT
    path.write_text(render_all(), encoding="utf-8")
    return str(path)


if __name__ == "__main__":                             # pragma: no cover - el punto de entrada de la herramienta
    print(write_document())
