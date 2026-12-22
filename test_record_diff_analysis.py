"""Qué hoja exactamente difiere entre un registro congelado y su recálculo vivo, con su clase y su distancia en ULP.

POR QUÉ EXISTE. El informe de pytest trunca el diff de dos estructuras grandes —«Omitting 15 identical items, use
-vv to show»— y el artefacto con los XML vive en un host que la red de esta sesión no permite. Así que para saber
QUÉ campo difiere en una máquina que no es el entorno de referencia hace falta preguntarlo directamente, y eso es
este módulo: calcula el registro vivo, lo compara hoja por hoja con el almacenado y nombra las diferencias.

QUÉ NO HACE. No compara con ningún límite, no aprueba nada y no escribe: el registro almacenado se lee y no se
toca. Que una diferencia sea de un ULP no la vuelve aceptable; sólo la vuelve *descrita*. La distancia en ULP está
porque es el dato que distingue «la biblioteca matemática redondeó distinto» de «la física cambió», y esa
distinción la hace una persona docente con el dato delante, no este módulo.
"""
from __future__ import annotations

import ast
import importlib
import json
import math
import struct
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
if str(AQUI) not in sys.path:
    sys.path.insert(0, str(AQUI))

#: Los montajes que este módulo sabe comparar. Cada uno nombra su módulo, su registro y el ÁRBOL en el que su
#: recálculo es válido: `run()` a secas falla, porque una etapa sólo se recalcula con su propia vista instalada
#: —medido: «clinical_core/decision_pack.py is not the P2T-3 file plus P2T-5's declared insertions»—. La lista es
#: explícita a propósito: una comparación que no sepa qué árbol mira no dice nada.
MONTAJES: tuple = ("oxygenation_link", "asthma_distress_migration")


def _con_el_arbol_de_p2t5(hacer):
    """El mismo encadenado que instala la fixture de módulo de `test_clinical_core_oxygenation_link.py`."""
    import pytest
    from clinical_core import (tone_domain as x1, closure_guard as cg, distributive_tone as dt,
                               systemic_stress as ss, opioid_migration as un)
    import reader_succession as succession
    from test_core_stage import NEWEST as newest
    with pytest.MonkeyPatch.context() as patch:
        x1.chain(patch)
        cg.chain(patch)
        newest.chain(patch)
        succession.install(patch)
        dt.tree(patch)
        ss.tree(patch)
        un.tree(patch)
        return hacer()


def _vivo(nombre_modulo: str):
    """El recálculo vivo de cada montaje, en el árbol que le corresponde."""
    from clinical_core import oxygenation_link as om, asthma_distress_migration as tm
    if nombre_modulo == "oxygenation_link":
        return _con_el_arbol_de_p2t5(om.run)
    if nombre_modulo == "asthma_distress_migration":
        # Es el que `om.non_regression()` compara: el registro de P2T-3 reproducido en SU árbol, que es lo que
        # falla en la máquina que no es la referencia y lo que arrastra a los demás archivos.
        return _con_el_arbol_de_p2t5(lambda: _en_la_vista_de_p2t3(tm.run))
    raise KeyError(nombre_modulo)


def _en_la_vista_de_p2t3(hacer):
    from clinical_core import oxygenation_link as om
    with om.p2t3_view():
        return hacer()


def _ulps(uno: float, otro: float) -> int | None:
    """Cuántos flotantes representables hay entre dos valores. `None` si alguno no es finito o no son comparables."""
    if not (isinstance(uno, float) and isinstance(otro, float)):
        return None
    if not (math.isfinite(uno) and math.isfinite(otro)):
        return None
    if uno == otro:                                   # 0.0 y -0.0 son el MISMO valor y distan cero
        return 0

    def como_entero(valor: float) -> int:
        """El mapeo monótono de signo-magnitud a entero, para que restar dé la distancia en flotantes
        representables. La primera versión usaba `-(bits & 0x7FFF...) - 1` y daba 1 entre `0.0` y `-0.0`: lo
        encontró `test_a4`, que cruza el cero a propósito."""
        bits = struct.unpack("<q", struct.pack("<d", valor))[0]
        return bits if bits >= 0 else (-0x8000000000000000) - bits
    return abs(como_entero(uno) - como_entero(otro))


def _hojas(dato, prefijo: str = "", clave: str = "") -> dict:
    if isinstance(dato, dict):
        salida = {}
        for k, v in dato.items():
            salida.update(_hojas(v, f"{prefijo}.{k}" if prefijo else str(k), str(k)))
        return salida
    if isinstance(dato, (list, tuple)):
        salida = {}
        for i, v in enumerate(dato):
            salida.update(_hojas(v, f"{prefijo}[{i}]", clave))
        return salida
    return {prefijo: (clave, dato)}


def diferencias(nombre_modulo: str) -> dict:
    """Las hojas en que el recálculo vivo difiere del registro almacenado, con su clase y su distancia."""
    modulo = importlib.import_module(f"clinical_core.{nombre_modulo}")
    almacenado = json.loads(Path(modulo.RECORD).read_text(encoding="utf-8"))
    vivo = json.loads(json.dumps(_vivo(nombre_modulo), sort_keys=True, default=str))
    izquierda, derecha = _hojas(almacenado), _hojas(vivo)

    import test_numeric_equivalence_analysis as taxonomia
    distintas, solo_almacenado, solo_vivo = [], sorted(set(izquierda) - set(derecha)), sorted(set(derecha) - set(izquierda))
    for ruta in sorted(set(izquierda) & set(derecha)):
        clave, valor_a = izquierda[ruta]
        _, valor_v = derecha[ruta]
        if valor_a == valor_v:
            continue
        distintas.append({
            "ruta": ruta, "clase": taxonomia.clase_de(clave, valor_a),
            "almacenado": valor_a, "vivo": valor_v,
            "almacenado_hex": float(valor_a).hex() if isinstance(valor_a, float) else None,
            "vivo_hex": float(valor_v).hex() if isinstance(valor_v, float) else None,
            "ulps": _ulps(valor_a if isinstance(valor_a, float) else float("nan"),
                          valor_v if isinstance(valor_v, float) else float("nan")),
        })
    exigen_exactitud = [d for d in distintas if d["clase"] in taxonomia.EXIGEN_EXACTITUD]
    ulps = [d["ulps"] for d in distintas if d["ulps"] is not None]
    # Por TIPO de magnitud, que es la unidad en la que un límite tendría que justificarse. No propone ninguno: dice
    # cuál haría falta para aceptar lo observado, que es otra cosa y es la que sirve para decidir. Se publica el
    # reparto ENTERO, no una muestra, porque un límite por tipo no se puede justificar sobre las primeras veinte.
    por_tipo: dict = {}
    for d in distintas:
        if d["clase"] in taxonomia.EXIGEN_EXACTITUD:
            continue
        clave = d["ruta"].rsplit(".", 1)[-1].split("[")[0]
        grupo = por_tipo.setdefault(clave, {"cuantas": 0, "ulp_maximo": 0, "relativa_maxima": 0.0,
                                            "ejemplo": {"ruta": d["ruta"], "almacenado": d["almacenado"],
                                                        "vivo": d["vivo"]}})
        grupo["cuantas"] += 1
        if d["ulps"] is not None:
            grupo["ulp_maximo"] = max(grupo["ulp_maximo"], d["ulps"])
        try:
            escala = max(abs(float(d["almacenado"])), abs(float(d["vivo"])))
            if escala:
                grupo["relativa_maxima"] = max(grupo["relativa_maxima"],
                                               abs(float(d["almacenado"]) - float(d["vivo"])) / escala)
        except (TypeError, ValueError):
            pass
    return {
        "registro": Path(modulo.RECORD).name, "modulo": nombre_modulo,
        "hojas_comparadas": len(set(izquierda) & set(derecha)),
        "cuantas_difieren": len(distintas),
        "solo_en_el_almacenado": solo_almacenado[:20], "solo_en_el_vivo": solo_vivo[:20],
        "cuantas_solo_en_uno": len(solo_almacenado) + len(solo_vivo),
        "difieren_en_clases_que_exigen_exactitud": len(exigen_exactitud),
        "cuales_exigen_exactitud": exigen_exactitud[:20],
        "primeras_diferencias": distintas[:20],
        "ulp_maximo": max(ulps) if ulps else None,
        "ulp_minimo": min(ulps) if ulps else None,
        "cuantas_a_un_solo_ulp": sum(1 for u in ulps if u == 1),
        "por_tipo_de_magnitud": dict(sorted(por_tipo.items(), key=lambda par: -par[1]["cuantas"])),
        "cuantos_tipos_difieren": len(por_tipo),
        "significa": ("una diferencia en una clase que exige exactitud NO es aceptable por pequeña que sea; una "
                      "diferencia de magnitud continua queda DESCRITA y no aprobada, y lo que se haga con ella es "
                      "una decisión docente por tipo de magnitud"),
    }


def informe() -> dict:
    salida = {}
    for nombre in MONTAJES:
        try:
            salida[nombre] = diferencias(nombre)
        except Exception as error:                       # que falle uno no debe callar a los demás
            salida[nombre] = {"error": f"{type(error).__name__}: {error}"}
    return salida


if __name__ == "__main__":
    print(json.dumps(informe(), indent=1, ensure_ascii=False, default=str))


# == La cadena de `y`: de una función de biblioteca a cinco campos categóricos ===================================
# Medido el 2026-12-22 sobre el reparto por tipo de magnitud de GitHub Actions (corrida `50952108562`): de los 18
# tipos que difieren, `y` es el único fuera del redondeo de la última cifra (32 ULP, 6,74e-15, 30 de las 88 hojas).
# Y hay una asimetría que el agregado no dejaba ver: `x` y `y` se calculan en la MISMA función, desde las MISMAS
# constantes del perfil y en las mismas dos plataformas. `x` NO difiere. `y` sí.

#: Funciones de `math` cuyo resultado no depende de la biblioteca de la plataforma, cada una con su razón. La lista
#: es el complemento: lo que no esté aquí se considera dependiente de la plataforma.
EXACTAS = {
    "floor", "ceil", "trunc", "fabs", "copysign", "ldexp", "frexp", "modf", "ulp", "nextafter",   # bits y exponente
    "isnan", "isinf", "isfinite", "isclose",                                                      # predicados
    "fsum", "prod",                                                                               # exactas en CPython
    "gcd", "lcm", "factorial", "comb", "perm", "isqrt",                                           # enteras
}

#: Cada eslabón: la función que escribe, el campo que escribe y el campo que lee del eslabón anterior. No es una
#: narración: cada uno se comprueba contra la fuente real por AST, así que si el núcleo cambia, la cadena falla.
CADENA_DE_Y = (
    {"modulo": "asthma_distress_migration", "funcion": "target_needed", "escribe": "y", "lee": None},
    {"modulo": "asthma_distress_migration", "funcion": "rows_at", "escribe": "y", "lee": None},
    {"modulo": "asthma_distress_migration", "funcion": "rho_bounds", "escribe": "rho", "lee": "y"},
    {"modulo": "asthma_distress_migration", "funcion": "order", "escribe": "floors", "lee": "rho"},
)

#: El control de la asimetría: dos funciones hermanas del mismo módulo, una con la función cubierta por la huella
#: numérica y otra con la que no lo estaba.
HERMANAS = {"drive_needed": "x", "target_needed": "y"}


def _definicion(modulo: str, funcion: str):
    """El nodo AST de una función del núcleo, buscada por nombre en su módulo."""
    ruta = AQUI / "clinical_core" / f"{modulo}.py"
    arbol = ast.parse(ruta.read_text(encoding="utf-8"))
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.FunctionDef) and nodo.name == funcion:
            return nodo
    raise AssertionError(f"{modulo}.{funcion} no existe: la cadena está desfasada del núcleo")


def math_que_llama(modulo: str, funcion: str) -> set:
    """Las funciones de `math` que esa función llama, por AST y no por lectura."""
    return {n.func.attr for n in ast.walk(_definicion(modulo, funcion))
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
            and isinstance(n.func.value, ast.Name) and n.func.value.id == "math"}


def campos_que_lee(modulo: str, funcion: str) -> set:
    """Con qué campo del eslabón anterior trabaja: las claves literales que indexa Y los nombres de sus parámetros.

    Las dos cosas, porque un eslabón puede recibir el campo anterior indexando un diccionario (`r["y"]`) o
    recibiéndolo como argumento (`order(rows, rho)`). Mirar sólo lo primero daba `lee_ese_campo` falso en `order`,
    que es justamente el eslabón que recibe `rho` por parámetro."""
    nodo = _definicion(modulo, funcion)
    indexados = {n.slice.value for n in ast.walk(nodo)
                 if isinstance(n, ast.Subscript) and isinstance(n.slice, ast.Constant)
                 and isinstance(n.slice.value, str)}
    parametros = {a.arg for a in list(nodo.args.args) + list(nodo.args.kwonlyargs)}
    return indexados | parametros


def cadena() -> dict:
    """La cadena entera, comprobada contra la fuente: qué `math` entra en cada eslabón y qué campo lee del anterior."""
    eslabones = []
    for paso in CADENA_DE_Y:
        llamadas = math_que_llama(paso["modulo"], paso["funcion"])
        eslabones.append({**paso, "math": sorted(llamadas),
                          "dependen_de_la_plataforma": sorted(llamadas - EXACTAS),
                          "lee_ese_campo": paso["lee"] is None or paso["lee"] in campos_que_lee(
                              paso["modulo"], paso["funcion"])})
    no_exactas = sorted({f for e in eslabones for f in e["dependen_de_la_plataforma"]})
    return {
        "eslabones": eslabones,
        "funciones_de_biblioteca_en_la_cadena": no_exactas,
        "asimetria": {nombre: {"math": sorted(math_que_llama("asthma_distress_migration", nombre)),
                               "dependen_de_la_plataforma": sorted(
                                   math_que_llama("asthma_distress_migration", nombre) - EXACTAS),
                               "campo": campo}
                      for nombre, campo in sorted(HERMANAS.items())},
        "significa": ("la cadena se comprueba contra la fuente, no se narra. Lo que esto establece es ESTRUCTURAL: "
                      "qué funciones de biblioteca pueden mover cada eslabón. Que `atanh` las mueva DE HECHO entre "
                      "dos plataformas es una medición aparte, la de la huella numérica, y hasta que esa medición "
                      "exista para `atanh` la causa no está establecida"),
    }
