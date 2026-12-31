"""La matriz única de integración: cuántos pacientes y trayectorias funcionan de verdad sobre el núcleo común.

Punto 5 del mandato del 2026-12-29: «Construye una matriz única de integración y utiliza sus resultados para
priorizar el desarrollo. **No quiero que el progreso se mida solamente por el número de enmiendas abiertas,
documentos o pruebas aprobadas, sino por la cantidad de pacientes y trayectorias que efectivamente pueden funcionar
sobre el núcleo común.**»

Por eso la cifra de cabecera de este módulo no es cuántas enmiendas hay abiertas: es `patients_on_the_core()`, que
**ejecuta** un curso por familia y por caso y cuenta los que llegan al final. Un caso que un adaptador declara pero
que no corre **no** cuenta, y un caso del banco que ningún adaptador declara tampoco.

Este archivo **sólo lee y ejecuta**: no escribe ningún parámetro, no elige ningún testigo, no toca `clinical_core/`
y no amplía ninguna autoridad.
"""

from __future__ import annotations

import functools

import clinical_cases
import runtime_shadow_families as fam
from clinical_core import integration

#: Minutos del curso de prueba. Diez bastan para separar «corre» de «no corre», que es lo que la matriz mide; no
#: pretende ser una trayectoria clínica ni se usa para juzgar ninguna fisiología.
PROBE_MINUTES = 10
#: *[2026-12-30, `TD-862`]* **Antes decía `"CENTER_REFERENCE"`, que NO es un punto de perfil declarado.** Los cuatro
#: declarados son `committed_default`, `lower`, `midpoint` y `upper`; `CENTER_REFERENCE` es el nombre de un **testigo de
#: región** de desarrollo. `_point_index` devolvía en silencio el extremo **superior** del tramo ante cualquier nombre que
#: no reconociera, así que esta medición corría sobre una región que nadie ha elegido y lo hacía sin decirlo. Hoy
#: `_point_index` **lanza**, y el punto es el comprometido.
#: **Ninguna de las 14 mediciones sin argumentos de este módulo cambia al moverse** (comprobado una por una): lo que la
#: matriz reporta —si un caso corre, si se ancla, cuántas intervenciones mapea— no depende del punto. La cifra de cabecera
#: `patients_on_the_core()` es la misma antes y después.
PROBE_POINT = fam.COMMITTED

RUNS = "RUNS_A_COURSE_ON_THE_COMMON_CORE"
DECLARED_BUT_FAILS = "DECLARED_BY_AN_ADAPTER_BUT_THE_COURSE_FAILS"
NO_ADAPTER = "NO_ADAPTER_DECLARES_THIS_CASE"


def bank() -> dict:
    """Las familias del banco y sus casos, leídos del banco y no transcritos."""
    rows = {}
    for family, entry in clinical_cases.FAMILIES.items():
        rows[family] = tuple(variant["id"] for variant in (entry.get("variants") or ()))
    return rows


def declared_cases() -> dict:
    """Los casos que cada adaptador registrado declara."""
    return {name: tuple(getattr(adapter, "cases", ()) or ())
            for name, adapter in fam.REGISTERED_ADAPTERS.items()}


@functools.lru_cache(maxsize=1)
def course_outcomes() -> tuple:
    """Un curso real por cada caso declarado. Ejecuta: no supone, no lee una lista.

    Devuelve `(case_id, family, status, detail)` por caso, con `detail` el tipo y el mensaje del fallo cuando lo
    hay, para que la matriz pueda decir POR QUÉ un caso no corre y no sólo que no corre.
    """
    rows = []
    for family, adapter in sorted(fam.REGISTERED_ADAPTERS.items()):
        for case in (getattr(adapter, "cases", ()) or ()):
            try:
                trajectory = integration.run(adapter.anchors(case, PROBE_POINT),
                                             adapter.writers(case, PROBE_POINT),
                                             PROBE_MINUTES, adapter.profile(PROBE_POINT))
            except Exception as error:                                    # noqa: BLE001 - se clasifica, no se traga
                rows.append((case, family, DECLARED_BUT_FAILS,
                             f"{type(error).__name__}: {str(error)[:120] or '(sin mensaje)'}"))
                continue
            minutes = len(trajectory.states) - 1
            status = RUNS if minutes == PROBE_MINUTES else DECLARED_BUT_FAILS
            rows.append((case, family, status,
                         "" if status == RUNS else f"el curso paró en el minuto {minutes}"))
    return tuple(rows)


def patients_on_the_core() -> dict:
    """**La cifra de cabecera del punto 5**, medida ejecutando y no declarando."""
    outcomes = {case: status for case, _, status, _ in course_outcomes()}
    rows, counts = {}, {RUNS: 0, DECLARED_BUT_FAILS: 0, NO_ADAPTER: 0}
    for family, cases in bank().items():
        for case in cases:
            status = outcomes.get(case, NO_ADAPTER)
            rows[case] = {"family": family, "status": status}
            counts[status] += 1
    total = len(rows)
    return {"cases_in_the_bank": total, "families_in_the_bank": len(bank()),
            "run_on_the_core": counts[RUNS], "declared_but_fail": counts[DECLARED_BUT_FAILS],
            "no_adapter": counts[NO_ADAPTER],
            "share_on_the_core": counts[RUNS] / total if total else 0.0,
            "by_case": rows}


def families_without_an_adapter() -> tuple:
    return tuple(sorted(set(bank()) - set(fam.REGISTERED_ADAPTERS)))


def cases_the_adapter_leaves_out() -> dict:
    """Casos que el banco tiene y el adaptador de su propia familia NO declara.

    Es distinto de una familia sin adaptador: aquí la familia **sí** está migrada y aun así hay pacientes suyos que
    el núcleo no ve. Mirar sólo la lista de familias migradas esconde exactamente esto.
    """
    declared = declared_cases()
    rows = {}
    for family, cases in bank().items():
        if family not in declared:
            continue
        missing = tuple(case for case in cases if case not in declared[family])
        if missing:
            rows[family] = {"in_the_bank": len(cases), "declared": len(declared[family]), "missing": missing}
    return rows


def why_cases_do_not_run() -> dict:
    """Las razones, agrupadas: lo que hay que reparar para mover la cifra de cabecera."""
    rows = {}
    for case, family, status, detail in course_outcomes():
        if status != RUNS:
            rows.setdefault(detail.split(":")[0], []).append(f"{family}/{case}")
    return {reason: tuple(sorted(cases)) for reason, cases in rows.items()}


def interventions_per_family() -> dict:
    """Qué intervenciones mapea cada familia al núcleo. Vacío significa que ninguna orden llega al núcleo."""
    return {name: tuple(getattr(adapter, "maps", ()) or ())
            for name, adapter in sorted(fam.REGISTERED_ADAPTERS.items())}


def certification_per_family() -> dict:
    """Si el adaptador de cada familia está en el conjunto certificado o sólo registrado."""
    return {name: ("CERTIFIED" if name in fam.ADAPTERS else "REGISTERED_ONLY")
            for name in sorted(fam.REGISTERED_ADAPTERS)}


def authority_per_family() -> dict:
    """Qué familia tiene autoridad viva, sobre qué casos y sobre qué variables. Es lo que de verdad ejecuta.

    Correr un curso en sombra NO es tener autoridad: la sombra calcula y nadie la lee. Separarlas es el punto de
    esta fila, porque confundirlas haría que la matriz dijera que diez familias «funcionan sobre el núcleo».
    """
    import runtime_pressure_grant as grant

    # *[2026-12-31, `TD-1402`]* **La concesión es un MAPEO, no un objeto con atributos.** Esta función la leía con
    # `getattr(live, "cases", ())` y `getattr(live, "variables", ())`, y un `mappingproxy` no tiene esos atributos:
    # las dos devolvían `()` y `grant_id` devolvía `None`. El resultado era que la fila de autoridad --la fila cuyo
    # propósito es justamente separar «corre en sombra» de «tiene autoridad»-- decía que **ninguna** familia tiene
    # autoridad viva y que no hay concesión, mientras el proyecto tiene la autoridad de desarrollo de presión de GI
    # viva sobre sus dos casos. Nadie lo vio porque nadie ejecutaba este módulo: es el mismo defecto de `TD-865` y
    # `TD-869`, dormido por falta de consumidor. Se repara **en la llamada**, como aquéllas, y el nombre de la clave
    # es el que usa el resto del árbol: `cases` y `domain`, nunca `variables`.
    live = dict(grant.LIVE_GRANT)
    cases = tuple(sorted(live.get("cases") or ()))
    variables = tuple(sorted(live.get("domain") or ()))
    rows = {name: {"live_authority": False, "cases": (), "variables": ()} for name in fam.REGISTERED_ADAPTERS}
    for name in rows:
        own = tuple(case for case in cases if case in (getattr(fam.REGISTERED_ADAPTERS[name], "cases", ()) or ()))
        if own:
            rows[name] = {"live_authority": True, "cases": own, "variables": variables}
    return {"grant": live.get("grant_id"), "by_family": rows,
            "runtime_authority_flag": _runtime_authority_flag()}


def _runtime_authority_flag() -> bool:
    import runtime_shadow

    return bool(getattr(runtime_shadow, "COMMON_CORE_RUNTIME_AUTHORITY", False))


def the_matrix() -> dict:
    """Las seis filas que el punto 5 pide, por familia, más la cifra de cabecera."""
    headline = patients_on_the_core()
    certification, interventions = certification_per_family(), interventions_per_family()
    authority, left_out = authority_per_family(), cases_the_adapter_leaves_out()
    outcomes = {}
    for case, family, status, detail in course_outcomes():
        outcomes.setdefault(family, []).append((case, status, detail))

    rows = {}
    for family, cases in sorted(bank().items()):
        has_adapter = family in fam.REGISTERED_ADAPTERS
        running = [case for case, status, _ in outcomes.get(family, ()) if status == RUNS]
        rows[family] = {
            "cases_in_the_bank": len(cases),
            "declared_by_the_adapter": len(declared_cases().get(family, ())) if has_adapter else 0,
            "run_on_the_core": len(running),
            "certification": certification.get(family, "NO_ADAPTER"),
            "interventions_mapped_to_the_core": interventions.get(family, ()),
            "cases_the_adapter_leaves_out": left_out.get(family, {}).get("missing", ()),
            "live_authority": authority["by_family"].get(family, {}).get("live_authority", False),
            "why_not": tuple(detail for _, status, detail in outcomes.get(family, ()) if status != RUNS),
        }
    return {"headline": {k: v for k, v in headline.items() if k != "by_case"},
            "by_family": rows,
            "families_without_an_adapter": families_without_an_adapter(),
            "why_cases_do_not_run": why_cases_do_not_run(),
            "authority": {"grant": authority["grant"],
                          "runtime_authority_flag": authority["runtime_authority_flag"],
                          "families_with_live_authority": tuple(
                              sorted(f for f, row in authority["by_family"].items() if row["live_authority"]))}}


def priorities() -> tuple:
    """Qué mueve la cifra de cabecera, ordenado por cuántos pacientes gana cada reparación.

    No es una opinión: es el conteo de casos que cada causa bloquea. Lo que más pacientes gane va primero.
    """
    rows = []
    for reason, cases in why_cases_do_not_run().items():
        rows.append({"what": reason, "patients_gained": len(cases), "cases": cases, "kind": "DECLARED_BUT_FAILS"})
    for family, entry in cases_the_adapter_leaves_out().items():
        rows.append({"what": f"el adaptador de {family} no declara {len(entry['missing'])} de sus casos",
                     "patients_gained": len(entry["missing"]), "cases": entry["missing"],
                     "kind": "NOT_DECLARED"})
    for family in families_without_an_adapter():
        cases = bank()[family]
        rows.append({"what": f"{family} no tiene adaptador", "patients_gained": len(cases), "cases": cases,
                     "kind": "NO_ADAPTER"})
    return tuple(sorted(rows, key=lambda row: (-row["patients_gained"], row["what"])))


def matrix_problems() -> list:
    """Lo que haría inválida esta matriz. Vacío significa que sus cifras se sostienen sobre lo ejecutado."""
    problems = []
    headline = patients_on_the_core()
    total = headline["cases_in_the_bank"]
    if headline["run_on_the_core"] + headline["declared_but_fail"] + headline["no_adapter"] != total:
        problems.append("las tres categorías no suman el banco: un caso quedó sin clasificar o contado dos veces")
    if headline["run_on_the_core"] > total:
        problems.append("corren más casos de los que el banco tiene")
    declared = declared_cases()
    for family, cases in declared.items():
        unknown = set(cases) - set(sum(bank().values(), ()))
        if unknown:
            problems.append(f"{family} declara casos que no están en el banco: {sorted(unknown)}")
    if _runtime_authority_flag():
        problems.append("COMMON_CORE_RUNTIME_AUTHORITY dejó de estar en False sin una decisión registrada")
    gained = sum(row["patients_gained"] for row in priorities())
    pending = headline["declared_but_fail"] + headline["no_adapter"]
    if gained < pending:
        problems.append(f"las prioridades explican {gained} casos y quedan {pending} sin explicar")
    return problems


def what_this_matrix_does_not_say() -> tuple:
    return (
        "no dice que un caso que corre esté validado clínicamente: correr es que el curso llega al final",
        "no confunde sombra con autoridad: correr un curso no es que alguien lea su resultado",
        "no juzga ninguna fisiología ni compara con el motor heredado",
        "no cuenta enmiendas, documentos ni pruebas: cuenta pacientes",
        "no mide trayectorias clínicas: diez minutos sólo separan «corre» de «no corre»",
        "no declara nada ni enciende nada: `COMMON_CORE_RUNTIME_AUTHORITY` sigue en False",
    )
