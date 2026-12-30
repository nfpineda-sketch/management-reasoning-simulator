"""Qué dice el registro único de decisiones pendientes, leído como datos en vez de como prosa.

POR QUÉ EXISTE. El apartado 8 del mandato del 2026-12-22 dice, literal: «Revisa
`docs/REGISTRO_UNICO_DECISIONES_PENDIENTES.md` contra el estado actual del repositorio. **Algunas decisiones todavía
describen problemas anteriores a los últimos estudios y candidatos experimentales.** Para cada decisión: identifica
su estado real; determina si ya tiene una solución implementada experimentalmente; distingue implementación pendiente
de aprobación pendiente; **elimina duplicaciones conceptuales mediante referencias al registro correspondiente, sin
alterar la historia**; agrupa decisiones que dependen de un mismo mecanismo.»

Hacer esa revisión a mano una vez no sirve de nada: el registro envejece en cada ciclo, que es justo el defecto que
el apartado describe. Esto la hace **comprobable**. No escribe el registro ni decide nada: lo lee y dice qué de lo
que afirma ya no es cierto.

QUÉ COMPRUEBA Y QUÉ NO. Comprueba lo que se puede comprobar sin juicio clínico: que toda deuda que una fila cita
exista, que ninguna fila se apoye en una deuda **ya cerrada** —que es la forma exacta en que una decisión «describe
un problema anterior»—, que todo documento citado exista, y que cada fila lleve **los seis campos** que el mandato
nombra. No comprueba si una recomendación es buena, ni si una decisión sigue valiendo la pena: eso es juicio y no
es de una prueba.
"""
from __future__ import annotations

import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
REGISTRO = RAIZ / "docs" / "REGISTRO_UNICO_DECISIONES_PENDIENTES.md"
DEUDA = RAIZ / "docs" / "REGISTRO_DEUDA_TECNICA.md"

#: Los seis campos, con el nombre que el mandato les da y en su orden.
CAMPOS: tuple = ("Problema", "Alternativas", "Recomendada", "Efecto", "Sin resolverla", "Requisito")

_FILA_LARGA = re.compile(r"^### ([A-Z]+-[A-Z0-9]+) · ", re.M)
_FILA_TABLA = re.compile(r"^\| `([A-Z]+-[A-Z0-9]+)` ", re.M)
_TD = re.compile(r"`(TD-\d+)`")
_DOCUMENTO = re.compile(r"`(docs/[A-Za-z0-9_/.-]+\.(?:md|json))`")
# *[2026-12-30, `TD-858`]* **El patrón no veía lo que decía ver, que es el defecto que esta capa existe para cerrar.**
# Admitía el identificador a secas (`### TD-510 — ...`) y en negrita, pero **no entre acentos graves**, y desde
# `TD-513` el registro los escribe así: ``### `TD-513` · ...``. Resultado medido: **52** entradas del registro de deuda
# eran invisibles para esta lectura, y con ellas las 19 citas que `test_a1` daba por rotas. Las deudas estaban
# escritas; el lector no las encontraba. Por eso la reparación es del lector y no se inventa ninguna deuda ni se
# corrige ninguna cita.
#
# `_CERRADA` lleva el mismo arreglo, y ahí importa más: una entrada CERRADA invisible hace que `test_a2` —«ninguna
# fila se apoya en una deuda ya cerrada»— **falle abierto**, dando por buena justo la fila que debía señalar.
_ID_EN_ENCABEZADO = r"^#{2,3} [`*]*(TD-\d+)[`*]*"
_CERRADA = re.compile(_ID_EN_ENCABEZADO + r".*?—\s*\*\*CERRADA", re.M)
_ENTRADA_DEUDA = re.compile(_ID_EN_ENCABEZADO, re.M)


def _texto(ruta: Path = REGISTRO) -> str:
    return ruta.read_text(encoding="utf-8")


def filas(texto: str | None = None) -> dict:
    """Cada identificador de fila con dónde aparece: `largas` son los bloques de §1 a §4, `tabla` las de §4b."""
    t = texto if texto is not None else _texto()
    largas = _FILA_LARGA.findall(t)
    tabla = _FILA_TABLA.findall(t)
    return {"largas": largas, "tabla": tabla, "todas": sorted(set(largas) | set(tabla)),
            "repetidas": sorted({x for x in largas + tabla if (largas + tabla).count(x) > 1})}


def bloques_largos(texto: str | None = None) -> dict:
    """Cada bloque de §1 a §4 con los nombres de campo que su tabla de dos columnas declara."""
    t = texto if texto is not None else _texto()
    salida = {}
    posiciones = [(m.group(1), m.start()) for m in _FILA_LARGA.finditer(t)]
    # *[2026-12-30, `TD-859`]* El bloque termina en **el siguiente encabezado, sea del nivel que sea**, y no en la
    # siguiente fila. Antes sólo cortaba en la siguiente `### X-Y · `, así que un bloque seguido de una sección `##`
    # se tragaba esa sección entera: `TR-3` absorbía la tabla de «Reconciliación de las tres filas anteriores», cuya
    # primera columna son `**TR-1**`, `**TR-2**` y `**TR-3**`, y esos tres pasaban por ser sus nombres de campo.
    encabezados = [m.start() for m in re.finditer(r"^#{2,6} ", t, re.M)]
    for nombre, inicio in posiciones:
        siguientes = [x for x in encabezados if x > inicio]
        fin = siguientes[0] if siguientes else len(t)
        trozo = t[inicio:fin]
        salida[nombre] = _campos_del_bloque(trozo)
    return salida


#: Las dos formas en que el registro escribe los seis campos de un bloque. Las dos son legítimas y conviven en el
#: documento: la tabla de dos columnas (`| **Problema** | ... |`) y la lista numerada (`1. **Problema.** ...`).
_CAMPO_EN_TABLA = re.compile(r"^\| \*\*([^*]+)\*\* \|", re.M)
_CAMPO_EN_LISTA = re.compile(r"^\d+\. \*\*([^*]+)\*\*", re.M)


def _campos_del_bloque(trozo: str) -> list:
    """Los nombres de campo de un bloque, en su orden, sea cual sea de las dos formas en que esté escrito.

    *[2026-12-30, `TD-859`]* Antes sólo leía la tabla. Los cinco bloques `TR-1` a `TR-5` escriben los seis campos como
    **lista numerada**, así que se leían como bloques **sin ningún campo** y `test_b1` los daba por incompletos: están
    completos, en su orden y con sus nombres. Tercera lectura de la misma familia de defectos que `TD-858`: el patrón
    no veía lo que decía ver.

    El nombre se normaliza porque la lista lo escribe con el punto dentro de la negrita (`**Problema.**`) y, cuando la
    recomendación nombra la opción elegida, con ella dentro (`**Recomendada: (b).**`). Se recorta por los dos puntos y
    se le quita el punto final; la forma de tabla no cambia, porque no lleva ni lo uno ni lo otro.
    """
    crudos = _CAMPO_EN_TABLA.findall(trozo) or _CAMPO_EN_LISTA.findall(trozo)
    return [bruto.split(":")[0].strip().rstrip(".").strip() for bruto in crudos]


def cabeceras_de_tabla(texto: str | None = None) -> list:
    """Las cabeceras de las tablas de seis campos, para comprobar que son los seis y en su orden."""
    t = texto if texto is not None else _texto()
    salida = []
    for linea in t.split("\n"):
        # §7 lleva una tabla de FUENTES cuya primera columna también se llama «Fila»: no es una tabla de decisiones
        # y no tiene por qué llevar los seis campos. Se distingue por su segunda columna, no por una lista de
        # secciones, para que mover la tabla de sitio no rompa esta lectura.
        if linea.startswith("| Fila |") and "Fuente del detalle" not in linea:
            salida.append([celda.strip() for celda in linea.strip("|").split("|")])
    return salida


def deudas_citadas(texto: str | None = None) -> dict:
    """Cada `TD-` que el registro cita, con cuántas veces."""
    t = texto if texto is not None else _texto()
    cuentas: dict = {}
    for td in _TD.findall(t):
        cuentas[td] = cuentas.get(td, 0) + 1
    return dict(sorted(cuentas.items(), key=lambda par: int(par[0].split("-")[1])))


def deuda_del_repositorio() -> dict:
    """Las entradas del registro de deuda y cuáles están CERRADAS, leídas de él y no de una lista."""
    t = _texto(DEUDA)
    return {"entradas": sorted(set(_ENTRADA_DEUDA.findall(t)), key=lambda x: int(x.split("-")[1])),
            "cerradas": sorted(set(_CERRADA.findall(t)), key=lambda x: int(x.split("-")[1]))}


def documentos_citados(texto: str | None = None) -> list:
    t = texto if texto is not None else _texto()
    return sorted(set(_DOCUMENTO.findall(t)))


def envejecimiento() -> dict:
    """El informe que el apartado 8 pide: qué de lo que el registro afirma ya no es cierto.

    `deudas_que_no_existen` es un error de cita. `deudas_ya_cerradas` es el que importa: una fila que se apoya en una
    deuda cerrada **describe un problema anterior**, que es la frase del mandato. Ninguna de las dos es un juicio
    clínico: las dos se leen del registro de deuda.
    """
    citadas, deuda = deudas_citadas(), deuda_del_repositorio()
    existentes, cerradas = set(deuda["entradas"]), set(deuda["cerradas"])
    faltan = [d for d in documentos_citados() if not (RAIZ / d).exists()]
    return {"deudas_citadas": len(citadas),
            "deudas_que_no_existen": sorted(set(citadas) - existentes),
            "deudas_ya_cerradas": sorted(set(citadas) & cerradas),
            "documentos_citados": len(documentos_citados()),
            "documentos_que_no_existen": faltan,
            "filas": len(filas()["todas"]),
            "filas_repetidas": filas()["repetidas"],
            "significa": ("una deuda citada y ya CERRADA es una fila que describe un problema anterior; una fila "
                          "repetida es una reformulación que tiene que declararse, no una duplicación silenciosa")}
