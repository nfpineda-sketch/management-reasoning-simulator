"""La taxonomía de lo que un registro congelado contiene, y qué puede y qué NO puede compararse con un límite.

POR QUÉ EXISTE. El encargo del 2026-12-22 pide investigar «un mecanismo separado de equivalencia numérica
multiplataforma, con límites justificados para cada tipo de magnitud» y, a la vez, «exigir igualdad exacta en
estados categóricos, decisiones, eventos, transiciones y resultados de invariantes», sin tolerancias globales. Las
dos cosas juntas exigen un paso previo que no estaba hecho: saber **de qué está hecho** un registro, hoja por hoja.
Sin eso, cualquier límite sería global por omisión.

QUÉ HACE Y QUÉ NO. Recorre un registro ya almacenado y clasifica cada hoja. No compara nada, no declara ningún
límite, no toca ningún archivo y no afloja ninguna prueba: la clasificación es la materia prima de una decisión
docente, no la decisión. El que una hoja sea un flotante la hace **candidata** a que alguien se plantee un límite
para su tipo de magnitud; no se lo concede.

LA REGLA QUE SÍ SE FIJA AQUÍ. Las cinco clases que el encargo nombra —estado categórico, decisión, evento,
transición y resultado de invariante— exigen igualdad **exacta**, y eso no es negociable por ninguna vía: ni por el
tipo de la hoja ni por su nombre ni por lo pequeña que sea una diferencia. Sólo la sexta clase, la magnitud
continua, queda abierta, y abierta no quiere decir concedida.
"""
from __future__ import annotations

import json
import math
import re
from pathlib import Path

#: Nombres de clave que fuerzan «exacto» sea cual sea el tipo de la hoja. Un veredicto que viniera como número
#: sigue siendo un veredicto. La lista es por SUFIJO o palabra completa, nunca por subcadena suelta: prohibir por
#: subcadena ya marcó cosas legítimas dos veces en este ciclo.
EXACTO_POR_NOMBRE: tuple = (
    "verdict", "verdicts", "blocker", "pass", "passes", "status", "state", "decision", "decisions",
    "event", "events", "transition", "transitions", "order", "orders", "invariant", "invariants",
    "digest", "sha", "fingerprint", "id", "version", "rule", "reason", "reasons", "provenance",
    "untouched", "reproduced", "proven", "proofs", "ready", "readiness", "grant", "snapshot",
)
#: Y los sufijos que delatan lo mismo aunque la palabra venga compuesta.
EXACTO_POR_SUFIJO: tuple = ("_digest", "_sha", "_id", "_verdict", "_state", "_status", "_pass", "_rule",
                            "_untouched", "_reproduced", "_proven", "_ready", "_count", "_counts")

CLASES: tuple = ("estado_categorico", "decision", "evento", "transicion", "invariante", "magnitud_continua",
                 "ausencia")
#: Las cinco primeras más la ausencia exigen igualdad exacta. La sexta es la única abierta, y abierta no es
#: concedida: qué límite tendría cada tipo de magnitud es una decisión docente que esta medición no toma.
EXIGEN_EXACTITUD: frozenset = frozenset(CLASES) - {"magnitud_continua"}


def _palabras(clave: str) -> set:
    return set(re.split(r"[^a-z0-9]+", str(clave).lower())) - {""}


def clase_de(clave: str, valor) -> str:
    """La clase de una hoja: primero por su NOMBRE, después por su tipo. El nombre manda porque un veredicto que
    llegara como número seguiría siendo un veredicto."""
    nombre = str(clave).lower()
    if valor is None:
        return "ausencia"
    palabras = _palabras(nombre)
    if palabras & set(EXACTO_POR_NOMBRE) or nombre.endswith(EXACTO_POR_SUFIJO):
        if palabras & {"event", "events"}:
            return "evento"
        if palabras & {"transition", "transitions"}:
            return "transicion"
        if palabras & {"decision", "decisions", "order", "orders"}:
            return "decision"
        if palabras & {"invariant", "invariants", "proofs", "proven", "reproduced", "untouched", "pass", "passes"}:
            return "invariante"
        return "estado_categorico"
    if isinstance(valor, bool):
        return "invariante"
    if isinstance(valor, str):
        return "estado_categorico"
    if isinstance(valor, int):
        return "estado_categorico"
    if isinstance(valor, float):
        return "magnitud_continua"
    return "estado_categorico"


def hojas(dato, prefijo: str = "", clave: str = "") -> list:
    """Cada hoja del registro con su ruta, su valor y su clase. Un contenedor no es una hoja."""
    if isinstance(dato, dict):
        salida = []
        for k, v in dato.items():
            salida.extend(hojas(v, f"{prefijo}.{k}" if prefijo else str(k), str(k)))
        return salida
    if isinstance(dato, (list, tuple)):
        salida = []
        for i, v in enumerate(dato):
            salida.extend(hojas(v, f"{prefijo}[{i}]", clave))
        return salida
    return [{"ruta": prefijo, "clave": clave, "valor": dato, "clase": clase_de(clave, dato)}]


def taxonomia(ruta_registro: Path) -> dict:
    """De qué está hecho un registro congelado, por clase, y qué proporción de él exige igualdad exacta."""
    dato = json.loads(Path(ruta_registro).read_text(encoding="utf-8"))
    todas = hojas(dato)
    cuentas = {clase: 0 for clase in CLASES}
    for hoja in todas:
        cuentas[hoja["clase"]] += 1
    exactas = sum(n for clase, n in cuentas.items() if clase in EXIGEN_EXACTITUD)
    magnitudes = [h for h in todas if h["clase"] == "magnitud_continua"]
    enteros_exactos = [h for h in magnitudes if isinstance(h["valor"], float) and h["valor"].is_integer()]
    return {"registro": Path(ruta_registro).name, "hojas": len(todas), "por_clase": cuentas,
            "exigen_exactitud": exactas,
            "proporcion_que_exige_exactitud": round(exactas / len(todas), 4) if todas else 0.0,
            "magnitudes_continuas": len(magnitudes),
            "magnitudes_que_son_enteras": len(enteros_exactos),
            "ejemplos_de_magnitud": [{"ruta": h["ruta"], "valor": h["valor"]} for h in magnitudes[:8]],
            "significa": ("las clases que exigen exactitud no admiten ningún límite, por pequeño que sea; la "
                          "magnitud continua queda ABIERTA, que no es concedida: su límite, si alguna vez lo "
                          "tiene, lo decide una persona docente por TIPO de magnitud y no por su tamaño")}


def tipos_de_magnitud(ruta_registro: Path) -> dict:
    """Las magnitudes continuas agrupadas por el NOMBRE de su hoja: es el reparto sobre el que un límite por tipo
    tendría que justificarse, y la razón de que no pueda haber uno global. No propone ninguno."""
    dato = json.loads(Path(ruta_registro).read_text(encoding="utf-8"))
    grupos: dict = {}
    for hoja in hojas(dato):
        if hoja["clase"] != "magnitud_continua":
            continue
        grupo = grupos.setdefault(hoja["clave"], {"cuantas": 0, "minimo": math.inf, "maximo": -math.inf})
        grupo["cuantas"] += 1
        grupo["minimo"] = min(grupo["minimo"], float(hoja["valor"]))
        grupo["maximo"] = max(grupo["maximo"], float(hoja["valor"]))
    for grupo in grupos.values():
        grupo["minimo"] = None if grupo["minimo"] == math.inf else grupo["minimo"]
        grupo["maximo"] = None if grupo["maximo"] == -math.inf else grupo["maximo"]
    return {"registro": Path(ruta_registro).name, "tipos": len(grupos),
            "por_nombre": dict(sorted(grupos.items(), key=lambda par: -par[1]["cuantas"])),
            "significa": ("cada nombre es un TIPO de magnitud distinto, con su propio rango y su propia unidad; un "
                          "límite único para todos sería una tolerancia global, que está expresamente prohibida")}
