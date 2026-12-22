"""Los identificadores de las dos fuentes de verdad, leídos de verdad: el Decision File y el registro de deuda.

Cada ciclo abre filas `FD-*` y entradas `TD-*` en ramas paralelas, y cada merge es una ocasión de colisión. Hasta hoy
eso se comprobaba a mano, con una expresión regular escrita en el momento. El 2026-12-22 esa comprobación resultó
**ciega a 127 filas**: las que llevan el identificador en negrita (`| **FD-ADAPT-01** |`), porque el patrón sólo
toleraba acentos graves. El veredicto —«no hay duplicados»— era correcto, pero la cifra que lo acompañaba (692 filas)
cubría apenas cuatro quintos del archivo, y una comprobación que no ve lo que dice ver no protege nada.

Esta capa **sólo lee**. No escribe, no corre fisiología, no llama a ninguna IA y ningún módulo de la aplicación la
importa. Su nombre empieza por `test_` a propósito: un módulo raíz sin ese prefijo movería el conteo que un registro
sellado fija.
"""
from __future__ import annotations

import collections
import re
from pathlib import Path

AQUI = Path(__file__).resolve().parent
COLA = AQUI / "docs" / "COLA_DECISIONES_AI_ADVISOR.md"
DEUDA = AQUI / "docs" / "REGISTRO_DEUDA_TECNICA.md"

#: Una fila del Decision File: el identificador en la primera columna, con o sin negrita, con o sin acentos graves.
#: Los adornos van en una clase de caracteres y no en una alternativa, para que ningún orden entre `**` y `` ` `` se
#: quede fuera.
FILA = re.compile(r"^\|\s*[`*\s]*(FD-[A-Z0-9]+(?:-[A-Z]+)*-\d+[a-z]?)[`*\s]*\|", re.M)

#: Una entrada del registro de deuda: `## TD-123 ·` o `### TD-123 ·`. El registro usa los dos niveles —70 entradas
#: con `##` y 27 con `###` al 2026-12-22— y esta capa lo **informa** sin unificarlo: el nivel es forma, y reescribir
#: decenas de entradas selladas por ciclos anteriores sólo por la forma no es trabajo de una comprobación.
ENTRADA = re.compile(r"^(#{2,3})\s*(TD-\d+)\s*·", re.M)


def _texto(ruta: Path) -> str:
    return ruta.read_text(encoding="utf-8")


def filas_del_decision_file() -> list:
    return FILA.findall(_texto(COLA))


def entradas_de_la_deuda() -> list:
    return [(nivel, ident) for nivel, ident in ENTRADA.findall(_texto(DEUDA))]


def _repetidos(items) -> list:
    return sorted(k for k, v in collections.Counter(items).items() if v > 1)


def informe() -> dict:
    """Las dos fuentes, con sus cifras y sus repetidos. Es lo que se mira después de cada merge."""
    filas = filas_del_decision_file()
    entradas = entradas_de_la_deuda()
    identificadores = [i for _n, i in entradas]
    niveles = collections.Counter(n for n, _i in entradas)
    prefijos = collections.Counter(re.match(r"FD-([A-Z0-9]+(?:-[A-Z]+)*)-\d+", f).group(1) for f in filas)
    return {
        "decision_file": {"filas": len(filas), "distintas": len(set(filas)), "repetidas": _repetidos(filas),
                          "prefijos": len(prefijos), "los_cinco_mayores": prefijos.most_common(5)},
        "registro_de_deuda": {"entradas": len(entradas), "distintas": len(set(identificadores)),
                              "repetidas": _repetidos(identificadores),
                              "niveles_de_encabezado": dict(sorted(niveles.items())),
                              "mayor": max((int(i.split("-")[1]) for i in identificadores), default=None)},
        "significa": ("un identificador repetido en cualquiera de las dos fuentes significa que dos ciclos tomaron "
                      "el mismo número y que una decisión o una deuda quedó tapada por otra. La mezcla de niveles de "
                      "encabezado del registro se INFORMA y no se corrige: es forma, no identidad"),
    }
