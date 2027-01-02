"""Las **seis pruebas causales** del punto 31, declaradas una vez y aplicadas con la misma definición a cada dominio.

POR QUÉ EXISTE. El punto 31 del mandato de continuidad nocturna fija seis pruebas que convierten un dominio en una
**sustitución**, y añade: «No cuentes como sustitución una mera etiqueta de procedencia, una coincidencia numérica o
una sobrescritura.» Tres líneas de esta jornada informaron «4 de 6», «3 de 6» y «2 de 6» para tres dominios
distintos, **cada una con su propio criterio**, de modo que las tres cifras no eran comparables: no existía en el
árbol ninguna enumeración de las seis. Ésta es esa enumeración.

QUÉ ES Y QUÉ NO ES. Es un **registro de veredictos ya medidos**, no una medición nueva. Cada celda nombra la
medición que la produjo, porque repetir aquí los experimentos caros --el centinela tarda unos 19 minutos-- violaría
la regla de eficiencia sin añadir una sola certeza. Lo que esta capa aporta es que las seis se definan **igual para
todos los dominios** y que un veredicto sin procedencia no se pueda registrar.

**No concede nada.** Que un dominio pase las seis no lo valida clínicamente, no le da autoridad y no cambia lo que
el residente ve.
"""
from __future__ import annotations

from typing import Mapping

#: Las seis, con el texto del punto 31. El orden es el del mandato y se conserva porque la cuarta --que el heredado
#: dejó de gobernarlo-- es la que distingue una sustitución de una sobrescritura, y moverla de sitio invita a
#: contarla como una más.
THE_SIX = (
    ("CORE_PRODUCES_IT", "que el núcleo lo produce"),
    ("ITS_INPUTS_ARE_CORRECT", "que sus entradas son correctas"),
    ("ITS_READERS_USE_THAT_VALUE", "que sus lectores usan ese valor"),
    ("THE_LEGACY_STOPPED_GOVERNING_IT", "que el heredado dejó de gobernarlo"),
    ("DEPENDENT_CONSEQUENCES_ARE_COHERENT", "que las consecuencias dependientes son coherentes"),
    ("THE_SYSTEM_FAILS_EXPLICITLY", "que el sistema falla explícitamente si el núcleo no puede producirlo"),
)

#: Lo que el punto 31 prohíbe contar como sustitución, literal.
NEVER_A_SUBSTITUTION = ("una mera etiqueta de procedencia", "una coincidencia numérica", "una sobrescritura")

#: Los veredictos, dominio por dominio, **como las líneas los midieron**. Cada celda es (pasa, procedencia).
#: Una celda sin procedencia no se acepta: lo comprueba `problems()`.
VERDICTS: dict = {
    "gi_pressure": {
        "what": "la presión de la hemorragia digestiva (`sbp`, `dbp`, `map`)",
        "CORE_PRODUCES_IT": (True, "la autoridad viva de desarrollo ejecuta `GI_JOINT_PRESSURE_DEVELOPMENT_"
                                   "SNAPSHOT_V1` por `runtime_pressure_snapshot.py`"),
        "ITS_INPUTS_ARE_CORRECT": (True, "la compuerta de diez condiciones y el linaje certificado activo"),
        "ITS_READERS_USE_THAT_VALUE": (True, "`physiology_view.engine_of_state` atribuye el valor a la autoridad en "
                                             "los 46/46 y 45/45 minutos de los dos casos"),
        "THE_LEGACY_STOPPED_GOVERNING_IT": (True, "el centinela: envenenar la salida del motor heredado no mueve la "
                                                  "presión final (103/63 en los dos brazos) y el reloj del heredado "
                                                  "pasa de 38 llamadas a 9"),
        "DEPENDENT_CONSEQUENCES_ARE_COHERENT": (True, "once invariantes de coherencia, 0 violaciones"),
        "THE_SYSTEM_FAILS_EXPLICITLY": (True, "el turno controlado por la autoridad y la parada efectiva: tras el "
                                              "primer compromiso real un turno que la autoridad rechaza no ocurre"),
    },
    "gi_laboratory": {
        "what": "la hemoglobina de GI por la ruta del núcleo (`hemoglobin_g_dl`)",
        "CORE_PRODUCES_IT": (True, "la ruta publica 7,3 / 7,1 g/dL al minuto 20, disponible al 25"),
        "ITS_INPUTS_ARE_CORRECT": (False, "se lee 0,151 / 0,154 g/dL desactualizada: la muestra congela la verdad de "
                                          "su minuto pero la ruta no entrega ese minuto"),
        "ITS_READERS_USE_THAT_VALUE": (False, "ningún lector de la aplicación pide el valor por la ruta"),
        "THE_LEGACY_STOPPED_GOVERNING_IT": (False, "el centinela cambia lo que el residente lee: 6,5 → 99,9 g/dL, "
                                                   "porque `family_engine::_diagnostic` recalcula el laboratorio"),
        "DEPENDENT_CONSEQUENCES_ARE_COHERENT": (True, "la cuenta de los cuatro mecanismos cierra exacto"),
        "THE_SYSTEM_FAILS_EXPLICITLY": (False, "la capa falla cerrado; el **encuentro** no"),
    },
    "gi_intravascular_volume": {
        "what": "la cuenta de volumen intravascular y hemoglobina de GI",
        "CORE_PRODUCES_IT": (True, "el núcleo las produce y la identidad de conservación se cumple"),
        "ITS_INPUTS_ARE_CORRECT": (True, "medido con la base entera del punto, no sólo su tasa"),
        "ITS_READERS_USE_THAT_VALUE": (False, "necesita una concesión docente que no existe"),
        "THE_LEGACY_STOPPED_GOVERNING_IT": (False, "el centinela confirma que el heredado sigue gobernando "
                                                   "(`hemoglobin_g_dl` → 99,9 g/dL) con sus 5 sitios presentes"),
        "DEPENDENT_CONSEQUENCES_ARE_COHERENT": (True, "la respuesta por unidad emerge del estado: 0,8122 a 1,1419 "
                                                      "g/dL, contra el 0,85 fijo del heredado"),
        "THE_SYSTEM_FAILS_EXPLICITLY": (True, "`UnresolvedBoundary` y `CoreInvariantError`"),
    },
    "gi_acid_base": {
        "what": "la vía ácido-base y la gasometría de GI",
        "CORE_PRODUCES_IT": (True, "once identidades contra los valores del propio núcleo, 0 problemas"),
        "ITS_INPUTS_ARE_CORRECT": (True, "las ocho cantidades reconstruidas de sus propios términos"),
        "ITS_READERS_USE_THAT_VALUE": (False, "ningún adaptador registrado declara la vía; las tres ganancias están "
                                              "en `None` y el núcleo rehúsa el gas con `CoreInvariantError`"),
        "THE_LEGACY_STOPPED_GOVERNING_IT": (False, "`family_engine::_diagnostic` copia el dato de llegada de la "
                                                   "investigación y no evoluciona"),
        "DEPENDENT_CONSEQUENCES_ARE_COHERENT": (True, "los cuatro controles negativos, los cuatro vivos"),
        "THE_SYSTEM_FAILS_EXPLICITLY": (False, "falla cerrado ante unidades y órdenes que el mapeo no lee, pero es "
                                                "la **capa** la que falla: el encuentro sigue, igual que en el "
                                                "laboratorio"),
    },
}

#: *[2027-01-02, hallazgo al unificar: **la sexta prueba es ambigua, y ésa es la razón de que las tres cifras no
#: coincidieran**. «Que el sistema falla explícitamente si el núcleo no puede producirlo» admite dos lecturas: que
#: falle la **capa** experimental, o que falle el **encuentro** que el residente tiene delante. Las dos líneas de GI
#: la contaron distinto sobre la misma conducta: la de ácido-base la contó NO porque el encuentro sigue; la de
#: volumen la contó SÍ porque `UnresolvedBoundary` y `CoreInvariantError` existen. Aquí se adopta la lectura
#: estricta --que falle el encuentro-- porque es la única que distingue un dominio transferido de una capa que se
#: apaga sola, que es lo que el punto 31 persigue; con esa lectura `gi_acid_base` pasa de 4/6 a **3/6**, que es lo
#: que su propia línea informó. La celda de `gi_intravascular_volume` se conserva **como su línea la midió**, sin
#: reinterpretarla, y la discrepancia queda declarada abajo en vez de resuelta en silencio.]*
THE_SIXTH_IS_AMBIGUOUS = {
    "the_two_readings": ("que falle la capa experimental", "que falle el encuentro que el residente tiene delante"),
    "adopted": "que falle el encuentro que el residente tiene delante",
    "why": ("es la única lectura que distingue un dominio transferido de una capa que se apaga sola; con la otra, "
            "cualquier capa que levante una excepción pasaría la sexta sin que el encuentro lo note"),
    "cells_still_measured_by_their_own_line": ("gi_intravascular_volume",),
    "what_this_costs": ("la cifra de `gi_intravascular_volume` puede estar una unidad alta bajo la lectura "
                        "adoptada; no se reinterpreta aquí porque quien la midió corrió el experimento y esta capa "
                        "sólo registra"),
}


def score(domain: str) -> dict:
    """Cuántas de las seis pasa un dominio, con la cuarta señalada aparte.

    La cuarta va aparte a propósito: es la que el punto 31 usa para separar una sustitución de una sobrescritura, y
    un dominio que pasa cinco **sin** ella no está a una prueba de ser una sustitución: es otra cosa.
    """
    fila = VERDICTS[domain]
    pasa = [clave for clave, _ in THE_SIX if fila[clave][0]]
    return {
        "domain": domain,
        "what": fila["what"],
        "passes": f"{len(pasa)} / {len(THE_SIX)}",
        "which": tuple(pasa),
        "missing": tuple(clave for clave, _ in THE_SIX if not fila[clave][0]),
        "the_legacy_stopped_governing_it": fila["THE_LEGACY_STOPPED_GOVERNING_IT"][0],
        "is_a_substitution": len(pasa) == len(THE_SIX),
    }


def all_scores() -> dict:
    return {nombre: score(nombre) for nombre in VERDICTS}


def substitutions() -> tuple:
    """Los dominios que pasan las seis. Es la cifra 3 de las ocho métricas del punto 6, con la misma definición."""
    return tuple(sorted(n for n, fila in all_scores().items() if fila["is_a_substitution"]))


def problems() -> list:
    """Lo que hace comprobable el registro: ninguna celda sin veredicto y ninguna sin procedencia."""
    malas = []
    for nombre, fila in VERDICTS.items():
        if not str(fila.get("what", "")).strip():
            malas.append(f"{nombre}: sin descripción de qué dominio es")
        for clave, _ in THE_SIX:
            celda = fila.get(clave)
            if not (isinstance(celda, tuple) and len(celda) == 2):
                malas.append(f"{nombre}.{clave}: no es (pasa, procedencia)")
                continue
            if not isinstance(celda[0], bool):
                malas.append(f"{nombre}.{clave}: el veredicto no es booleano")
            if not str(celda[1]).strip():
                malas.append(f"{nombre}.{clave}: veredicto sin procedencia")
    return malas


def the_bottleneck() -> dict:
    """**El hallazgo de unificar**: a los dominios que no son sustitución les faltan siempre las MISMAS pruebas.

    No es una impresión: se deriva de `VERDICTS`. Si el cuello de botella estuviera repartido, cada dominio fallaría
    por su lado y habría que resolver tantos problemas como celdas en rojo. Medido, no lo está, y eso cambia qué hay
    que hacer: no son dieciocho problemas, son **dos**, y las dos son la misma cosa vista desde dos lados --que el
    núcleo tenga lectores reales y que el heredado deje de escribir ese dominio--, que es justo lo que una concesión
    concede.
    """
    fallidos = {n: f for n, f in all_scores().items() if not f["is_a_substitution"]}
    if not fallidos:
        return {"domains_that_are_not_substitutions": 0, "common_to_all": (), "celdas_en_rojo": 0}
    comun = set.intersection(*(set(f["missing"]) for f in fallidos.values()))
    rojas = sum(len(f["missing"]) for f in fallidos.values())
    return {
        "domains_that_are_not_substitutions": len(fallidos),
        "common_to_all": tuple(clave for clave, _ in THE_SIX if clave in comun),
        "common_to_all_in_spanish": tuple(texto for clave, texto in THE_SIX if clave in comun),
        "celdas_en_rojo": rojas,
        "how_many_distinct_problems": len(comun),
        "the_rest": {n: tuple(c for c in f["missing"] if c not in comun) for n, f in fallidos.items()},
        "what_it_means": ("las dos que faltan en todos son las dos caras de una concesión: sin ella el núcleo no "
                          "tiene lectores y el heredado no deja de escribir. Las demás celdas en rojo son propias "
                          "de su dominio y ninguna bloquea a las otras"),
        "what_it_does_not_mean": ("que conceder baste: una concesión resuelve dos de las seis, no las seis, y "
                                  "conceder no valida la fisiología ni la aprueba para residentes"),
    }
