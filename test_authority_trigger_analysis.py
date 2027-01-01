"""`TD-2408`: el disparador de `NO_AUTHORITY_OWNS_THESE_VALUES` mira la RUTA de revisión, no la autoridad.

*[2027-01-01]* `trajectory_package/index.cannot_conclude` emite esa limitación con

    if not trajectory.get("route"): …

y `route` es `census.sets()[…]["route"]["page_in_app"]`: qué página alcanzable desde `app.py` dibuja el conjunto. Que
alguien pueda **revisar** una trayectoria no dice nada de si una autoridad **posee** sus variables. Son dos preguntas
distintas con dos fuentes distintas, y hoy se contestan con una.

Esta capa es **sólo lectura** y no cambia el disparador. Cambiarlo es cambiar el contenido de un registro sellado
(`PHASE10_TRAJECTORY_REVIEW_PACKAGE_V1/V2.json` guardan la salida de esa función), y el contrato pide un **sucesor**
que nombre al anterior, no una regeneración en el sitio; la propia deuda deja la decisión a la línea dueña del
paquete. Lo que se entrega aquí es el candidato, medido al lado del disparador vigente, con el tamaño exacto de la
diferencia, para que promoverlo sea un paso y no una investigación.

Las dos constantes de la autoridad se leen por AST de la fuente, sin importar el módulo: `runtime_authority.py` es de
otra línea y esta capa no lo ejecuta.
"""
from __future__ import annotations

import ast
import pathlib

#: El identificador que el disparador vigente emite, y el que un disparador que mirase la autoridad necesitaría para
#: no decir de más: en la familia con autoridad viva de desarrollo, **parte** de las variables sí tiene dueño.
TODAY = "NO_AUTHORITY_OWNS_THESE_VALUES"
CANDIDATE_PARTIAL = "ONLY_A_DEVELOPMENT_AUTHORITY_OWNS_PART_OF_THESE_VALUES"

ROOT = pathlib.Path(__file__).resolve().parent


def declared_authority() -> dict:
    """La familia, los casos y el dominio que la autoridad viva de desarrollo declara, leídos por AST de su fuente."""
    tree = ast.parse((ROOT / "runtime_authority.py").read_text(encoding="utf-8"), filename="runtime_authority.py")
    wanted = {"AUTHORITY_FAMILY": None, "AUTHORITY_CASES": None, "AUTHORITY_DOMAIN": None}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name) \
                and node.targets[0].id in wanted and wanted[node.targets[0].id] is None:
            wanted[node.targets[0].id] = ast.literal_eval(node.value)
    missing = [name for name, value in wanted.items() if value is None]
    if missing:                                                    # pragma: no cover - no ocurre hoy
        raise AssertionError(f"la fuente de la autoridad ya no declara {missing} como literales de módulo")
    return {"family": wanted["AUTHORITY_FAMILY"],
            "cases": tuple(wanted["AUTHORITY_CASES"]),
            "domain": tuple(wanted["AUTHORITY_DOMAIN"]),
            "runtime_authority_constant": _common_core_runtime_authority()}


def _common_core_runtime_authority() -> bool:
    """`COMMON_CORE_RUNTIME_AUTHORITY`, leída por AST de `runtime_shadow.py`. No se importa nada."""
    tree = ast.parse((ROOT / "runtime_shadow.py").read_text(encoding="utf-8"), filename="runtime_shadow.py")
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name) \
                and node.targets[0].id == "COMMON_CORE_RUNTIME_AUTHORITY":
            return bool(ast.literal_eval(node.value))
    raise AssertionError("`COMMON_CORE_RUNTIME_AUTHORITY` ya no es un literal de módulo")  # pragma: no cover


def what_the_authority_owns(case_id: str | None) -> dict:
    """Qué posee una autoridad de las variables de ESTE caso. La única fuente es la concesión publicada."""
    authority = declared_authority()
    owns = bool(case_id) and case_id in authority["cases"]
    return {"case_id": case_id,
            "an_authority_owns_some_of_its_values": owns,
            "the_domain_it_owns": authority["domain"] if owns else (),
            "it_is_a_development_authority_not_production": True,
            "the_production_authority_constant_is": authority["runtime_authority_constant"]}


def candidate_limitation(case_id: str | None) -> str | None:
    """El identificador que emitiría un disparador que mirase la autoridad. `None` es «no emite nada»."""
    owned = what_the_authority_owns(case_id)
    if not owned["an_authority_owns_some_of_its_values"]:
        return TODAY
    return CANDIDATE_PARTIAL


def _live_trajectories() -> list:
    from trajectory_package import index
    return index.trajectories()


def the_trigger_answers_from_the_route() -> dict:
    """Que el disparador vigente lee `route` y no ninguna fuente de autoridad, medido por AST sobre su fuente.

    Se mide la condición del `if` que emite el identificador, no el texto del módulo: un comentario que hablara de la
    autoridad no contaría, y mover la condición a otra variable tampoco la escondería.
    """
    source = (ROOT / "trajectory_package" / "index.py").read_text(encoding="utf-8")
    tree = ast.parse(source, filename="index.py")
    found = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.If):
            continue
        emitted = [constant.value for constant in ast.walk(node)
                   if isinstance(constant, ast.Constant) and constant.value == TODAY]
        if emitted:
            found.append(ast.unparse(node.test))
    names = sorted({name.id if isinstance(name, ast.Name) else name
                    for test in found for name in ast.walk(ast.parse(test, mode="eval"))
                    if isinstance(name, ast.Name)})
    literals = sorted({constant.value for test in found
                       for constant in ast.walk(ast.parse(test, mode="eval"))
                       if isinstance(constant, ast.Constant) and isinstance(constant.value, str)})
    return {"conditions": found, "names_in_the_condition": names, "string_keys_in_the_condition": literals,
            "it_reads_the_route": any("route" in key for key in literals) or "route" in names,
            "it_reads_any_authority_source": any(
                token in " ".join(found).lower() for token in ("authority", "grant", "autoridad", "concesion"))}


def where_the_two_triggers_disagree() -> dict:
    """Trayectoria por trayectoria: qué emite el disparador vigente y qué emitiría el candidato.

    Corre sobre las trayectorias **vivas**, que es donde la diferencia se vería si el disparador cambiara. No se
    regenera ni se reescribe ningún registro.
    """
    rows, disagree = {}, {"the_route_silences_a_true_statement": [], "the_route_states_it_too_broadly": [],
                          "they_agree": []}
    for trajectory in _live_trajectories():
        if trajectory.get("superseded_representation"):
            continue
        case_id = trajectory.get("case_id")
        today = TODAY if not trajectory.get("route") else None
        candidate = candidate_limitation(case_id)
        row = {"case_id": case_id, "route": list(trajectory.get("route") or []),
               "today_emits": today, "the_candidate_would_emit": candidate,
               "set_file": trajectory["set_file"]}
        rows[trajectory["trajectory_id"]] = row
        if today == candidate:
            disagree["they_agree"].append(trajectory["trajectory_id"])
        elif today is None:
            disagree["the_route_silences_a_true_statement"].append(trajectory["trajectory_id"])
        else:
            disagree["the_route_states_it_too_broadly"].append(trajectory["trajectory_id"])
    for key in disagree:
        disagree[key] = tuple(sorted(disagree[key]))
    return {"trajectories": rows, "by_kind": disagree,
            "how_many": {key: len(value) for key, value in disagree.items()},
            "nothing_was_regenerated": True}


def cases_a_trigger_would_need() -> dict:
    """Por qué el disparador vigente **no se puede** sustituir hoy, que es más que decir que mira la ruta.

    La autoridad se concede **por caso** (`AUTHORITY_CASES`), así que un disparador que la mire necesita saber de qué
    caso es cada trayectoria. Medido sobre las trayectorias vivas: la mayoría no lo trae. Y donde el caso existe, no
    está en un solo sitio legible:

    * por ítem, en `case_id` --el opioide--;
    * en el identificador del escenario, antes de un `:` --el primer conjunto docente--, que es lo único que
      `index._case_of` sabe leer;
    * en `audit.cases`, en plural, con el caso codificado en el identificador del escenario como `M` o `F`
      --la etapa 3B de GI--: una convención que ningún campo declara y que esta capa **no** inventa;
    * en `audit.case_id`, en singular --la traza de manejo--;
    * en ninguna parte --los otros cuatro conjuntos vivos--.

    Mientras el caso no esté declarado donde la trayectoria lo lee, cambiar el disparador cambiaría una frase
    silenciada por otra **falsa** en las veinte trayectorias de GI, que es justo donde la autoridad sí posee algo.
    """
    import json
    from trajectory_package import census
    rows, shapes = {}, {}
    for trajectory in _live_trajectories():
        if trajectory.get("superseded_representation"):
            continue
        file_name = trajectory["set_file"]
        if file_name not in shapes:
            record = json.loads((census.REVISION / file_name).read_text(encoding="utf-8"))
            audit = record.get("audit") or {}
            shapes[file_name] = {
                "declares_audit_cases": sorted(audit.get("cases") or ()),
                "declares_audit_case_id": audit.get("case_id"),
                "declares_family": record.get("family") or audit.get("family"),
            }
        rows[trajectory["trajectory_id"]] = {
            "set_file": file_name,
            "case_id_the_trajectory_carries": trajectory.get("case_id"),
            "the_set_declares": shapes[file_name],
        }
    with_case = tuple(sorted(key for key, row in rows.items() if row["case_id_the_trajectory_carries"]))
    without = tuple(sorted(key for key, row in rows.items() if not row["case_id_the_trajectory_carries"]))
    recoverable = tuple(sorted(
        key for key in without
        if rows[key]["the_set_declares"]["declares_audit_cases"] or rows[key]["the_set_declares"]["declares_audit_case_id"]))
    return {
        "live_trajectories": len(rows),
        "carry_a_case": len(with_case),
        "carry_no_case": len(without),
        "of_those_the_set_declares_a_case_somewhere": len(recoverable),
        "of_those_nothing_declares_a_case": len(without) - len(recoverable),
        "sets_by_shape": shapes,
        "the_trigger_cannot_be_replaced_until_the_case_is_declared": len(without) > 0,
        "what_is_not_invented_here": ("la etapa 3B codifica el caso como `M` o `F` en el identificador del escenario "
                                      "y ningún campo declara esa convención: esta capa no la adivina"),
    }


def problems() -> list:
    """Lo que esta capa considera un problema de sí misma. No dice que el disparador vigente sea correcto."""
    out = []
    reading = the_trigger_answers_from_the_route()
    if not reading["conditions"]:
        out.append("el identificador ya no se emite desde ningún `if`: la medición no está midiendo")
    if declared_authority()["runtime_authority_constant"] is not False:
        out.append("`COMMON_CORE_RUNTIME_AUTHORITY` dejó de ser False: esta lectura ya no vale")
    return out


if __name__ == "__main__":                          # pragma: no cover - el punto de entrada de la herramienta
    import json
    print(json.dumps({"authority": declared_authority(),
                      "trigger": the_trigger_answers_from_the_route(),
                      "disagreement": where_the_two_triggers_disagree()["by_kind"],
                      "how_many": where_the_two_triggers_disagree()["how_many"],
                      "problems": problems()}, indent=1, ensure_ascii=False))
