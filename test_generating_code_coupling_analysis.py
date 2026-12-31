"""El acoplamiento entre los módulos y los registros sellados: quién arrastra a quién, medido.

POR QUÉ EXISTE. *[2026-12-31, `TD-2256`]* Tres veces en un mismo día se vio el mismo patrón: alguien toca un módulo
compartido —`runtime_shadow.py`, `runtime_shadow_families.py`— y **de golpe** envejecen todos los registros sellados que
lo declaran como código generador, sin que nada clínico cambie. El rojo sólo aparece al correr la suite entera o en la
certificación, que es donde más caro cuesta. Resolverlos de uno en uno escala mal.

QUÉ HACE, y qué no. Sólo **lee**: los registros de `docs/revision/`, su índice y el texto de las guardas. No sella, no
escribe, no regenera, no toca `clinical_core/`, el lector, ninguna concesión ni ninguna instantánea, no importa ningún
módulo de la aplicación —lee JSON y AST— y no decide nada: no propone qué registro debería ser de qué clase.

LA COMPROBACIÓN BARATA. `what_would_age(...)` responde, en menos de un segundo y sin correr ninguna prueba, a «acabo de
tocar este módulo, ¿qué registros sellados acabo de envejecer?». Se puede llamar desde la línea de órdenes:

    python3.11 test_generating_code_coupling_analysis.py runtime_shadow_families.py
    python3.11 test_generating_code_coupling_analysis.py --diff      # lo que el árbol de trabajo tiene sin commitear

No sustituye la suite: dice **qué mirar** antes de pagarla. Enchufarla a `run_regressions.py` movería el conteo de 56
regresiones que otras líneas fijan, así que eso es decisión de quien integre y aquí no se hace.
"""

from __future__ import annotations

import ast
import collections
import json
import pathlib
import subprocess
import sys
from typing import Any

ROOT = pathlib.Path(__file__).resolve().parent
REV = ROOT / "docs" / "revision"
INDEX_NAME = "HISTORICAL_RECORD_INDEX.json"

#: Las claves de `generating_code` que NO son un archivo del árbol: un digesto del núcleo, un conteo, una declaración.
#: Se separan porque una medición que dice «cuántos módulos había» envejece por una razón distinta —el árbol creció—
#: que una que fija el SHA de un archivo concreto.
NOT_A_FILE = ("clinical_core", "application_module_count", "application_modules", "phase3_layer_digest")


def records() -> dict:
    """Cada registro de `docs/revision/` con el `generating_code` que declara, o `None` si no declara ninguno."""
    found: dict = {}
    for path in sorted(REV.glob("*.json")):
        if path.name == INDEX_NAME:
            continue
        try:
            body = json.loads(path.read_text(encoding="utf-8"))
        except Exception:                                   # un registro ilegible se declara, no se esconde
            found[path.name] = {"unreadable": True}
            continue
        code = (body.get("provenance") or {}).get("generating_code")
        found[path.name] = dict(code) if isinstance(code, dict) else None
    return found


def coupling() -> dict:
    """Cuántos registros declara cada clave, y cuáles. Es la respuesta a «qué cambio envejece qué»."""
    by_key: dict = collections.defaultdict(list)
    with_code = 0
    for name, code in records().items():
        if not code or code.get("unreadable"):
            continue
        with_code += 1
        for key in code:
            by_key[key].append(name)
    ordered = {key: sorted(names) for key, names in sorted(by_key.items(), key=lambda item: (-len(item[1]), item[0]))}
    files = {key: names for key, names in ordered.items() if not key.startswith(NOT_A_FILE)}
    return {"records_in_docs_revision": len([p for p in REV.glob("*.json") if p.name != INDEX_NAME]),
            "records_that_declare_generating_code": with_code,
            "distinct_keys": len(ordered),
            "records_by_key": ordered,
            "how_many_records_each_key_drags": {key: len(names) for key, names in ordered.items()},
            "the_keys_that_drag_the_most": [(key, len(names)) for key, names in list(ordered.items())[:10]],
            "keys_that_are_a_file_of_the_tree": sorted(files),
            "keys_that_are_not_a_file": sorted(key for key in ordered if key.startswith(NOT_A_FILE))}


def what_would_age(*changed: str) -> dict:
    """LA COMPROBACIÓN BARATA: qué registros sellados declaran alguno de estos módulos como su código generador.

    Acepta rutas tal como las imprime `git diff --name-only`. Un cambio de `clinical_core/` cuenta como la clave
    `clinical_core`, porque los registros declaran el digesto del núcleo entero y no sus archivos uno a uno.
    """
    by_key = coupling()["records_by_key"]
    touched = {str(item).strip() for item in changed if str(item).strip()}
    keys: dict = {}
    for item in sorted(touched):
        name = item.split("/")[-1]
        for key, names in by_key.items():
            if key == item or key == name or key.split("::")[0] == name or (
                    key == "clinical_core" and item.startswith("clinical_core/")):
                keys.setdefault(key, set()).update(names)
    aged = sorted({name for names in keys.values() for name in names})
    return {"changed": sorted(touched), "keys_matched": sorted(keys),
            "records_that_would_age": aged, "how_many": len(aged),
            "records_by_key": {key: sorted(names) for key, names in sorted(keys.items())},
            "nothing_matched": not keys,
            "what_this_is_not": ("no dice que el registro esté roto: dice que su guarda va a comparar bajo otro "
                                 "código generador, que es cuando el contrato pide un SUCESOR y no una regeneración")}


def uncommitted_change() -> list:
    """Los archivos que el árbol de trabajo tiene sin commitear, para la llamada `--diff`."""
    out = subprocess.run(["git", "diff", "--name-only", "HEAD"], capture_output=True, text=True, cwd=ROOT)
    return sorted(line for line in out.stdout.splitlines() if line.strip())


# -- la distinción de `TD-868`: medición histórica sellada frente a indicador vivo --------------------------------
#: Lo que separa las dos clases **no es una etiqueta**: es lo que su guarda EXIGE. Se mide por AST sobre las guardas.
REQUIRES_REPRODUCTION = "LIVE_INDICATOR_ITS_GUARD_REQUIRES_REPRODUCTION"
ACCEPTS_AGING = "SEALED_HISTORICAL_MEASUREMENT_ITS_GUARD_ACCEPTS_AGING"


def _calls_same_generating_code(node: ast.AST) -> bool:
    for inner in ast.walk(node):
        if isinstance(inner, ast.Call) and isinstance(inner.func, ast.Attribute):
            if inner.func.attr == "same_generating_code":
                return True
        if isinstance(inner, ast.Call) and isinstance(inner.func, ast.Name):
            if inner.func.id == "same_generating_code":
                return True
    return False


def guard_demands() -> dict:
    """Para cada guarda que llama a `same_generating_code`, qué exige: reproducción o aceptación del envejecimiento.

    El criterio es estructural y no de opinión: si la llamada está dentro de un `if` o de un `assert not`, la guarda
    **admite** que el registro envejezca y lo que protege es otra cosa (el pin del índice, la diferencia acotada). Si
    la llamada está en un `assert` suelto, la guarda **exige** que el registro siga a su generador, de modo que es un
    indicador vivo y cada cambio del generador lo pone rojo hasta que alguien selle un sucesor.
    """
    found: dict = {}
    for path in sorted(ROOT.glob("test_*.py")):
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"))
        except SyntaxError:                                  # un módulo que no compila se declara, no se esconde
            found[path.name] = {"unparsable": True}
            continue
        demands: dict = {}
        for node in ast.walk(tree):
            if not isinstance(node, ast.FunctionDef) or not node.name.startswith("test_"):
                continue
            if not _calls_same_generating_code(node):
                continue
            conditional = any(isinstance(inner, (ast.If, ast.IfExp)) and _calls_same_generating_code(inner)
                              for inner in ast.walk(node))
            negated = any(isinstance(inner, ast.Assert) and isinstance(inner.test, ast.UnaryOp)
                          and isinstance(inner.test.op, ast.Not) and _calls_same_generating_code(inner.test)
                          for inner in ast.walk(node))
            demands[node.name] = ACCEPTS_AGING if (conditional or negated) else REQUIRES_REPRODUCTION
        if demands:
            found[path.name] = demands
    return found


def the_two_classes() -> dict:
    """Las cifras de la distinción, y las dos listas: cuáles exigen reproducción y cuáles admiten envejecer."""
    demands = guard_demands()
    requires = sorted(f"{name}::{test}" for name, tests in demands.items() if isinstance(tests, dict)
                      for test, verdict in tests.items() if verdict == REQUIRES_REPRODUCTION)
    accepts = sorted(f"{name}::{test}" for name, tests in demands.items() if isinstance(tests, dict)
                     for test, verdict in tests.items() if verdict == ACCEPTS_AGING)
    return {"guard_files": len([n for n, t in demands.items() if isinstance(t, dict)]),
            "guards_that_require_reproduction": requires,
            "guards_that_accept_aging": accepts,
            "how_many_require_reproduction": len(requires),
            "how_many_accept_aging": len(accepts),
            "unparsable": sorted(n for n, t in demands.items() if not isinstance(t, dict)),
            "why_it_matters": ("una guarda que EXIGE reproducción convierte su registro en un indicador vivo: cada "
                               "cambio del generador lo pone rojo y pide un sucesor, aunque lo medido no se mueva. "
                               "Una que ADMITE envejecer protege otra cosa —el pin del índice y la diferencia "
                               "acotada— y no obliga a sellar nada. Son dos contratos y hoy se parecen demasiado"),
            "what_this_does_not_do": ("no reclasifica ninguna guarda y no propone cuál debería ser de qué clase: "
                                      "eso toca contratos de registros sellados y es decisión de quien los posee")}


def measured() -> dict:
    """Todo junto, para una sola lectura."""
    return {"coupling": coupling(), "the_two_classes": the_two_classes()}


def _render(data: dict) -> str:
    lines = [f"registros en docs/revision/: {data['coupling']['records_in_docs_revision']}",
             f"de ellos, con código generador declarado: {data['coupling']['records_that_declare_generating_code']}",
             f"claves distintas: {data['coupling']['distinct_keys']}", "", "las que más registros arrastran:"]
    lines += [f"  {count:3d}  {key}" for key, count in data["coupling"]["the_keys_that_drag_the_most"]]
    lines += ["", f"guardas que EXIGEN reproducción (indicador vivo): {data['the_two_classes']['how_many_require_reproduction']}",
              f"guardas que ADMITEN envejecer (medición sellada):  {data['the_two_classes']['how_many_accept_aging']}"]
    return "\n".join(lines)


if __name__ == "__main__":                             # pragma: no cover - el punto de entrada de la herramienta
    argv = sys.argv[1:]
    if not argv:
        print(_render(measured()))
    elif argv == ["--diff"]:
        print(json.dumps(what_would_age(*uncommitted_change()), indent=2, ensure_ascii=False))
    else:
        print(json.dumps(what_would_age(*argv), indent=2, ensure_ascii=False))
