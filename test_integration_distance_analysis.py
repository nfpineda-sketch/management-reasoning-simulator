"""Cuánta distancia queda entre el núcleo fisiológico experimental y el simulador que usarán los residentes.

POR QUÉ EXISTE. El encargo del 2026-12-22 pide «continuar reduciendo la distancia» e integrar ocho cosas —la
fisiología certificada, las intervenciones disponibles, los mecanismos de captura del razonamiento, la evolución
del paciente, el Management Trace, la retroalimentación formativa, los objetivos curriculares y la generación de
casos— respetando las compuertas existentes y manteniendo cada integración experimental «claramente diferenciada de
una capacidad validada para uso educativo». Reducir una distancia exige medirla primero, y nadie la había medido.

QUÉ HACE. Para cada una de las ocho, responde tres preguntas con evidencia del árbol, por AST y no por impresión:
¿**llega** a una pantalla real que un residente o una persona docente abre? ¿detrás de **qué compuerta**? ¿y qué
exige esa compuerta para abrirse? Sólo lee: no importa ninguna pantalla, no enciende nada y no escribe.

QUÉ NO HACE. No llama a nada «integrado» ni «validado». Que una pieza llegue a una pantalla no dice que esté
validada para uso educativo —son dos cosas distintas y el encargo pide que sigan distinguiéndose—, y que no llegue
no dice que esté mal: dice dónde está.
"""
from __future__ import annotations

import ast
import json
from pathlib import Path

AQUI = Path(__file__).resolve().parent

#: Las pantallas: los módulos raíz que la aplicación presenta de verdad. `app.py` es la entrada; los portales y las
#: páginas son lo que se abre desde ella. Se derivan por NOMBRE porque así se llaman en este repositorio, y una
#: prueba comprueba que el conjunto no está vacío y que `app.py` está dentro.
def pantallas() -> list:
    nombres = [p.name for p in sorted(AQUI.glob("*.py"))
               if not p.name.startswith("test_")
               and (p.name == "app.py" or p.name.endswith(("_portal.py", "_ui.py", "_pages.py")))]
    return nombres


#: Las ocho piezas del encargo, cada una con los módulos que LA implementan. La lista de módulos es explícita: una
#: pieza que no se sepa de qué módulos consta no se puede medir.
PIEZAS: dict = {
    "fisiologia_certificada": ("clinical_core", "runtime_shadow.py", "runtime_shadow_evidence.py"),
    "intervenciones_disponibles": ("order_pipeline.py", "active_order_context.py", "family_engine.py"),
    "captura_del_razonamiento": ("encounter_framing.py", "clinical_scene.py", "order_ledger.py"),
    "evolucion_del_paciente": ("family_engine.py", "clinical_scene.py"),
    "management_trace": ("clinical_trace.py", "clinical_trace_view.py", "clinical_trace_store.py"),
    "retroalimentacion_formativa": ("curricular_view.py", "curricular_behaviors.py"),
    "objetivos_curriculares": ("curricular_registry.py", "curricular_program.py", "curricular_sources.py"),
    "generacion_de_casos": ("case_specification.py",),
}

#: Las compuertas que hoy existen, con lo que cada una exige. Los nombres son los del repositorio, no inventados.
COMPUERTAS: dict = {
    "COMMON_CORE_RUNTIME_AUTHORITY": "una decisión docente que hoy no está dada; la bandera vive en `runtime_shadow.py` y está en False",
    "core_lineage_ok": "que el núcleo activo sea un miembro CERTIFICADO del linaje; hoy la Enmienda 5 es CANDIDATE",
    "may_read_evidence": "que el documento oficial del programa esté verificado y firmado; Interna/Hospital Medicine no lo está",
    "may_be_read_formatively": "la primera de las dos aprobaciones del marco; ninguna concedida",
    "may_assess_competence": "la segunda, que NO se sigue de la primera; ninguna concedida",
    "MRS_PHASE3_GI_PILOT": "la configuración del piloto, apagada por omisión; el piloto sigue pospuesto",
}


def _importa(ruta: Path) -> set:
    """Qué módulos importa un archivo, por AST: import, from-import e import dinámico con literal."""
    try:
        arbol = ast.parse(ruta.read_text(encoding="utf-8"))
    except (OSError, SyntaxError):
        return set()
    salida = set()
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.Import):
            salida.update(alias.name.split(".")[0] for alias in nodo.names)
        elif isinstance(nodo, ast.ImportFrom) and nodo.module:
            salida.add(nodo.module.split(".")[0])
        elif (isinstance(nodo, ast.Call) and isinstance(nodo.func, ast.Attribute)
              and nodo.func.attr in ("import_module", "find_spec") and nodo.args
              and isinstance(nodo.args[0], ast.Constant) and isinstance(nodo.args[0].value, str)):
            salida.add(nodo.args[0].value.split(".")[0])
    return salida


def _grafo() -> dict:
    """El grafo de imports entre módulos raíz, una sola vez. Se memoriza: recorrerlo por camino era exponencial y
    la primera versión de esta medida no terminaba (medido el 2026-12-22, muerta a los 115 s)."""
    if not hasattr(_grafo, "cache"):
        _grafo.cache = {p.name: _importa(p) for p in sorted(AQUI.glob("*.py")) if not p.name.startswith("test_")}
    return _grafo.cache


def _cierre(pantalla: str) -> set:
    """Todo lo que una pantalla alcanza, transitivamente, con una lista de trabajo y un conjunto de visitados: cada
    módulo se abre UNA vez, no una por camino."""
    grafo = _grafo()
    vistos, cola = set(), [pantalla]
    while cola:
        actual = cola.pop()
        if actual in vistos:
            continue
        vistos.add(actual)
        for nombre in grafo.get(actual, set()):
            vistos.add(nombre)
            if f"{nombre}.py" in grafo and f"{nombre}.py" not in vistos:
                cola.append(f"{nombre}.py")
    return vistos


def _alcance(modulos: tuple) -> dict:
    """Desde qué pantallas se alcanza esta pieza, siguiendo los imports de raíz en raíz."""
    objetivo = {m[:-3] if m.endswith(".py") else m for m in modulos}
    return {pantalla: bool(_cierre(pantalla) & objetivo) for pantalla in pantallas()}


def _compuertas_de(modulos: tuple) -> list:
    """Qué compuertas nombran los módulos de esta pieza, buscadas en su texto por el nombre de la compuerta."""
    nombradas = []
    for modulo in modulos:
        ruta = AQUI / modulo if modulo.endswith(".py") else AQUI / modulo
        textos = []
        if ruta.is_dir():
            textos = [p.read_text(encoding="utf-8", errors="ignore") for p in sorted(ruta.glob("*.py"))]
        elif ruta.exists():
            textos = [ruta.read_text(encoding="utf-8", errors="ignore")]
        for compuerta in COMPUERTAS:
            if any(compuerta in texto for texto in textos) and compuerta not in nombradas:
                nombradas.append(compuerta)
    return nombradas


def distancia() -> dict:
    """Las ocho piezas, con desde qué pantallas se alcanzan y detrás de qué compuertas."""
    salida = {}
    for nombre, modulos in PIEZAS.items():
        alcance = _alcance(modulos)
        desde = sorted(p for p, llega in alcance.items() if llega)
        salida[nombre] = {
            "modulos": list(modulos),
            "llega_a_una_pantalla": bool(desde),
            "desde_cuantas_pantallas": len(desde),
            "pantallas": desde[:12],
            "compuertas_que_nombra": _compuertas_de(modulos),
        }
    return {
        "pantallas_consideradas": pantallas(),
        "piezas": salida,
        "cuantas_llegan": sum(1 for d in salida.values() if d["llega_a_una_pantalla"]),
        "cuantas_son": len(salida),
        "compuertas": COMPUERTAS,
        "significa": ("llegar a una pantalla NO es estar validado para uso educativo, y no llegar no es un defecto: "
                      "esta medición dice dónde está cada pieza y qué compuerta la separa de la siguiente etapa, no "
                      "si debe cruzarla"),
    }


if __name__ == "__main__":
    print(json.dumps(distancia(), indent=1, ensure_ascii=False))
