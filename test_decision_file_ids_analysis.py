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
#:
#: El tercer grupo es la CONTINUACIÓN. Una deuda que se reabre o se cierra ciclos después lleva un segundo
#: encabezado con el mismo número, y eso **no** es que dos ciclos tomaran el mismo número: es la misma deuda
#: continuada. La diferencia no se puede adivinar del texto, así que se declara: el número se toma **una vez**, y
#: todo encabezado posterior con ese número dice `· continuación`. Un segundo encabezado SIN esa marca sigue siendo
#: una colisión, y una continuación de un número que nadie declaró es un problema aparte que también se informa.
ENTRADA = re.compile(r"^(#{2,3})\s*(TD-\d+)\s*·\s*(continuación\b)?", re.M)


def _texto(ruta: Path) -> str:
    return ruta.read_text(encoding="utf-8")


def filas_del_decision_file() -> list:
    return FILA.findall(_texto(COLA))


def entradas_de_la_deuda() -> list:
    """Cada encabezado del registro: su nivel, su número y si se declara como continuación del mismo número."""
    return [(nivel, ident, bool(marca)) for nivel, ident, marca in ENTRADA.findall(_texto(DEUDA))]


def _repetidos(items) -> list:
    return sorted(k for k, v in collections.Counter(items).items() if v > 1)



#: `TD-496`: las colisiones que la consolidación destapó, RECONCILIADAS SIN REESCRIBIR NINGUNA DE LAS DOS.
#:
#: Al unir `clinical-encounter-v0.13` con la línea phase-5, nueve identificadores quedaron tomados **dos veces**: dos
#: ciclos paralelos, cada uno con su decisión, cada uno sin saber del otro. Renumerar a ciegas reescribiría la
#: historia de uno de los dos, que es justamente lo que este registro existe para impedir.
#:
#: El mecanismo es una **declaración con nombre propio**: cada colisión se nombra aquí con los dos títulos reales de
#: sus filas, en el orden en que aparecen en el Decision File, y recibe un **nombre reconciliado** por línea para
#: quien necesite citar una sin ambigüedad. Las dos filas se quedan donde están, con su texto intacto.
#:
#: Lo que esto **no** afloja: una colisión que NO esté declarada aquí sigue siendo una falla, y una declarada cuyos
#: títulos no coincidan con los del documento también —`informe()` los compara contra el archivo, no se los cree—.
#: Así, la única forma de «arreglar» una colisión nueva es mirarla y escribirla.
COLISIONES_RECONCILIADAS = {
    'FD-A4-06': (
        'El defecto de reconstrucción del linaje, localizado y repara',
        'El límite de las vistas compuestas, cerrado. Bajo la vista d',
    ),
    'FD-A4-07': (
        'La Enmienda 4 añade un módulo al núcleo EJECUTABLE, y lo dec',
        'La cadena de reconstrucción histórica, cerrada.',
    ),
    # *[2026-12-30, `TD-857`]* Ocho colisiones más de la misma consolidación, y **tres de ellas tomadas TRES veces**
    # (`FD-CONC-01` a `FD-CONC-04`). Se declaran igual que las anteriores: las filas se quedan donde están, con su
    # texto intacto, y cada línea se cita por su orden en el documento (`FD-CONC-01#1`, `#2`, `#3`). Comprobado contra
    # el archivo, no copiado de un informe.
    'FD-CONC-01': (
        'Cuatro pacientes experimentales con dos o tres mecanismos a ',
        'La separación ya existía y funciona; el informe anterior se ',
        'Sin los escritores del adaptador no hay experimento. Corrido',
    ),
    'FD-CONC-02': (
        'No hay segundo motor ni resultado escrito por diagnóstico: n',
        'Dos barreras, cada una protege sola: el grupo lleva el SHA d',
        'Corrección de',
    ),
    'FD-CONC-03': (
        'El núcleo SÍ representa la interacción en dos de los cuatro:',
        'Lo que la separación no cubre, declarado: una certificación ',
        'Lo que se mantiene tras la corrección: el patrón clásico sig',
    ),
    'FD-CONC-04': (
        'Hallazgo material: los nueve escritores certificados caen en',
        'Defecto corregido en la ligadura del informe: el consolidado',
        'La obstrucción concurrente mueve siete observables, incluido',
    ),
    'FD-CONC-05': (
        'Por eso dos pacientes no componen nada: componer lo que no l',
        'TD-613: dos de los tres mecanismos son inertes en este pacie',
    ),
    'FD-CONC-06': (
        'Una sobredosis de opioide mueve un observable: la frecuencia',
        'Defecto del clasificador, reparado: devolvía',
    ),
    'FD-CURR-01': (
        'El camino de un caso, cerrado de punta a punta. Entre la esp',
        'Tres rutas más por las que un currículo no verificado leía e',
    ),
    'FD-CURR-02': (
        'El estado del documento viaja dentro de la especificación. S',
        'El programa provisional producía una especificación',
    ),
    'FD-CURR-03': (
        'Lo que la línea curricular sigue esperando. Obtener y verifi',
        'Dos defectos de integridad de la máquina de estados de casos',
    ),
    'FD-CURR-04': (
        'Un hueco de vocabulario no es un hueco de mecanismo (2026-12',
        'El camino determinista a un caso, medido en las 132 combinac',
    ),
    'FD-CURR-05': (
        'Línea 3 · los seis huecos de vocabulario resueltos y las dos',
        'Hallazgo material: los dos vocabularios de oportunidad no se',
    ),
    'FD-CURR-06': (
        'El cableado funcional de las dos capacidades (2026-12-20). H',
        'Lo que esta línea decidió NO tocar, y por qué, medido.',
    ),
    'FD-CURR-07': (
        'Lo que el cableado cambió, medido, y lo que no.',
        'Seis candidatos —no casos— orientados a las competencias de ',
    ),
    'FD-CURR-08': (
        'El ejemplo sellado ganó su CUARTA representación. El bloque',
        'El flujo cierra, medido eslabón por eslabón con los módulos ',
    ),
    'FD-P3-320': (
        'P3-565 · Certificación externa operativa, Enmienda 4 sin lím',
        'P3-565 · Especificación completa, cierre medido de los hueco',
    ),
    'FD-VERIF-01': (
        'Política de verificación escalonada (decisión docente del 20',
        'El hallazgo de la rama',
    ),
    'FD-VERIF-02': (
        'La auditoría que la motiva, medida.',
        'Qué queda en pie: la conclusión —la compensación necesita ca',
    ),
}
#: El nombre con el que se cita cada una sin ambigüedad. No se escribe en el documento: se deriva.
def nombre_reconciliado(identificador: str, cual: int) -> str:
    """`FD-CURR-01` ocupado dos veces se cita como `FD-CURR-01#1` y `FD-CURR-01#2`, por el ORDEN en que el documento
    las trae, que es el único orden que no depende de quién lo cuente."""
    return f"{identificador}#{cual + 1}"


def titulos_de(identificador: str, texto: str | None = None) -> list:
    """El comienzo de cada fila de ese identificador, leído del documento y sin suponer su forma.

    Se corta en el primer acento grave y a 60 caracteres, y se le quitan los asteriscos: lo que se compara es por
    dónde EMPIEZA cada fila, que basta para distinguir una decisión de la otra sin copiar media tabla aquí ni
    arrastrar nombres de módulo: `test_d2` prohíbe en este archivo el nombre del paquete del núcleo, y con razón.
    """
    cuerpo = _texto(COLA) if texto is None else texto
    fuera = []
    # El identificador aparece a veces en negrita (`| **FD-X** |`), que es como lo escribió una de las dos líneas.
    patron = r"^\| \**" + re.escape(identificador) + r"\** \| (.*)$"
    for m in re.finditer(patron, cuerpo, re.M):
        crudo = m.group(1).replace("**", "")
        texto = crudo.split("`")[0].strip()
        # *[2026-12-30, `TD-857`]* **Un título NUNCA puede salir vacío.** Una fila que empieza por un fragmento de
        # código —`| FD-X | **`TD-613`: ...**  |`— se cortaba en el primer acento grave y daba la cadena vacía, y una
        # colisión se podía declarar entonces con `""`, que la comprobación `declarado in real` da por buena siempre.
        # Es decir: el guardián se podía satisfacer sin mirar la fila. Si el corte no deja nada, se quitan los acentos
        # graves en vez de cortar por ellos, que conserva el texto sin arrastrar un fragmento de código entero.
        if not texto:
            texto = crudo.replace("`", "").strip()
        fuera.append(texto[:60])
    return fuera


def colisiones(filas) -> dict:
    """Cada identificador repetido, partido en DECLARADO (con sus dos títulos comprobados contra el documento) y
    NO DECLARADO, que sigue siendo una falla."""
    repetidos = _repetidos(filas)
    declaradas, sin_declarar, mal_declaradas = {}, [], []
    for ident in repetidos:
        esperados = COLISIONES_RECONCILIADAS.get(ident)
        if esperados is None:
            sin_declarar.append(ident)
            continue
        reales = titulos_de(ident)
        if len(reales) != len(esperados) or not all(e in r for e, r in zip(esperados, reales)):
            mal_declaradas.append({"id": ident, "declarado": list(esperados), "en_el_documento": reales})
            continue
        declaradas[ident] = [{"cita": nombre_reconciliado(ident, i), "titulo": r} for i, r in enumerate(reales)]
    return {"reconciliadas": declaradas, "sin_declarar": sorted(sin_declarar),
            "declaradas_que_no_coinciden": mal_declaradas}


def informe() -> dict:
    """Las dos fuentes, con sus cifras y sus repetidos. Es lo que se mira después de cada merge."""
    filas = filas_del_decision_file()
    _colisiones = colisiones(filas)
    entradas = entradas_de_la_deuda()
    identificadores = [i for _n, i, _c in entradas]
    declaraciones = [i for _n, i, continuacion in entradas if not continuacion]
    continuaciones = [i for _n, i, continuacion in entradas if continuacion]
    niveles = collections.Counter(n for n, _i, _c in entradas)
    prefijos = collections.Counter(re.match(r"FD-([A-Z0-9]+(?:-[A-Z]+)*)-\d+", f).group(1) for f in filas)
    return {
        "decision_file": {"filas": len(filas), "distintas": len(set(filas)),
                          # `repetidas` es ahora lo que NO está declarado: una colisión reconciliada no es una falla,
                          # y una sin declarar lo sigue siendo.
                          "repetidas": _colisiones["sin_declarar"],
                          "repetidas_todas": _repetidos(filas),
                          "colisiones": _colisiones,
                          "prefijos": len(prefijos), "los_cinco_mayores": prefijos.most_common(5)},
        "registro_de_deuda": {"entradas": len(entradas), "declaraciones": len(declaraciones),
                              "distintas": len(set(declaraciones)),
                              "repetidas": _repetidos(declaraciones),
                              "continuaciones": len(continuaciones),
                              "continuadas": sorted(set(continuaciones)),
                              "continuaciones_sin_declaracion": sorted(set(continuaciones) - set(declaraciones)),
                              "niveles_de_encabezado": dict(sorted(niveles.items())),
                              "mayor": max((int(i.split("-")[1]) for i in identificadores), default=None)},
        "significa": ("un identificador repetido en cualquiera de las dos fuentes significa que dos ciclos tomaron "
                      "el mismo número y que una decisión o una deuda quedó tapada por otra. Un segundo encabezado "
                      "marcado `· continuación` es la MISMA deuda continuada y no una colisión; uno sin la marca sí "
                      "lo es. La mezcla de niveles de encabezado del registro se INFORMA y no se corrige: es forma, "
                      "no identidad"),
    }
