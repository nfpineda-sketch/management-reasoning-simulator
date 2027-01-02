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

import ast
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

#: Una entrada del registro de deuda: `## TD-123 ·` o `### TD-123 —`, con el identificador desnudo, entre acentos
#: graves o en negrita. El registro usa los dos niveles de encabezado, y esta capa lo **informa** sin unificarlo: el
#: nivel es forma, y reescribir decenas de entradas selladas por ciclos anteriores sólo por la forma no es trabajo de
#: una comprobación.
#:
#: *[2026-12-31, `TD-851`]* **El patrón anterior exigía un medio punto justo detrás del número y era ciego a 240 de
#: los 619 encabezados**: 186 escriben una raya (`## TD-900 — ...`), 52 llevan el número entre acentos graves
#: (`### \u0060TD-513\u0060 · ...`) y dos más usan otro adorno. Con esa venda el censo decía «ningún identificador
#: repetido» mientras el archivo tenía **19 colisiones**, y el mayor número declarado salía 911 cuando el registro
#: ya llegaba a 1206. Es el mismo defecto que esta capa vino a cerrar en el lado del Decision File el 2026-12-22,
#: en el otro lado del mismo archivo: una comprobación que no ve lo que dice ver no protege nada.
#:
#: Tres piezas, y cada una existe porque el archivo real la trae:
#:
#: 1. **Los adornos** van en una clase de caracteres alrededor del número, no en una alternativa, para que ningún
#:    orden entre `**` y `` ` `` se quede fuera.
#: 2. **La cadena de sujetos.** Siete encabezados abren **varias** deudas a la vez (`## TD-909 · TD-910 — ...`), y
#:    el patrón anterior sólo veía la primera: `TD-910`, `TD-912` y `TD-913` quedaban sin declaración mientras otra
#:    línea los volvía a tomar. Una cadena cuenta **entera** sólo si termina en raya; si lo que sigue al segundo
#:    número es prosa, el sujeto es el primero y el resto son **menciones** —`### TD-427 · \u0060TD-367\u0060 no
#:    mordió...` cita a `TD-367`, no lo declara—. Sin esa condición el censo inventaba tres colisiones que no
#:    existen.
#: 3. **La CONTINUACIÓN.** Una deuda que se reabre o se cierra ciclos después lleva un segundo encabezado con el
#:    mismo número, y eso **no** es que dos ciclos tomaran el mismo número: es la misma deuda continuada. La marca
#:    se exige **justo detrás** del número, porque un encabezado de apertura que dice «(ver la continuación al final
#:    de este registro)» en su prosa no es una continuación.
NIVEL_Y_SUJETOS = re.compile(
    r"^(#{2,3})\s+([`*\s]*TD-\d+[a-z]?[`*\s]*(?:·[`*\s]*TD-\d+[a-z]?[`*\s]*)*)(.*)$")
#: El número dentro de la cadena de sujetos. El **sufijo de letra forma parte del identificador**: `TD-480b` es una
#: entrada propia y leerla como `TD-480` inventaría una colisión con una deuda que no es la suya.
NUMERO = re.compile(r"TD-\d+[a-z]?")
#: La marca de continuación, exigida inmediatamente detrás de la cadena.
MARCA_DE_CONTINUACION = re.compile(r"·\s*continuación\b")


def numero_de(identificador: str) -> int:
    """El número de un identificador, con o sin sufijo de letra: `TD-480b` ordena con el 480 y no revienta."""
    return int(re.sub(r"[^0-9]", "", identificador.split("-")[1]))


def _texto(ruta: Path) -> str:
    return ruta.read_text(encoding="utf-8")


def filas_del_decision_file() -> list:
    return FILA.findall(_texto(COLA))


def encabezados_de_la_deuda(texto: str | None = None) -> list:
    """Cada encabezado del registro: su nivel, **todos** sus sujetos, si es una continuación, y su título.

    Devuelve una lista de `(nivel, (identificadores,), es_continuacion, titulo)`. Un encabezado con varios sujetos
    aparece **una** vez con todos ellos, y no una vez por número: el encabezado es uno, aunque abra tres deudas.
    """
    cuerpo = _texto(DEUDA) if texto is None else texto
    fuera = []
    for linea in cuerpo.splitlines():
        m = NIVEL_Y_SUJETOS.match(linea)
        if m is None:
            continue
        sujetos = NUMERO.findall(m.group(2))
        resto = m.group(3)
        if len(sujetos) > 1 and not resto.lstrip().startswith("—"):
            sujetos = sujetos[:1]
        continuacion = bool(MARCA_DE_CONTINUACION.match(resto.strip()))
        fuera.append((m.group(1), tuple(sujetos), continuacion, _titulo(resto)))
    return fuera


def _titulo(resto: str) -> str:
    """El comienzo del título, sin adornos y **nunca vacío**.

    *[2026-12-31, `TD-851`]* La lección de `TD-857`, aplicada aquí antes de que muerda: un título que saliera vacío
    haría que una colisión se pudiera declarar con `""`, y `declarado in real` da por buena la cadena vacía siempre.
    Si cortar en el primer acento grave no deja nada, se quitan los acentos en vez de cortar por ellos.
    """
    crudo = resto.lstrip(" ·—").replace("**", "")
    texto = crudo.split("`")[0].strip()
    if not texto:
        texto = crudo.replace("`", "").strip()
    return texto[:60]


def entradas_de_la_deuda() -> list:
    """Compatibilidad con la forma anterior: una tupla por **sujeto**, no por encabezado."""
    return [(nivel, ident, continuacion)
            for nivel, sujetos, continuacion, _t in encabezados_de_la_deuda() for ident in sujetos]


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


# -- El registro de deuda: colisiones reconciliadas y asignación central ---------------------------------------------
#: *[2026-12-31, `TD-851`]* Las colisiones del **registro de deuda**, reconciliadas igual que las del Decision File y
#: por el mismo motivo: **ningún identificador ya publicado se renumera**. Las 19 están publicadas en la cabeza
#: integrada, las 19 tienen consumidores —de 1 a 18 módulos cada una—, cuatro se citan dentro de documentos generados
#: con guarda byte a byte (`TD-680`, `TD-842`, `TD-843`, `TD-860`) y dos dentro de registros sellados de
#: `docs/revision/` (`TD-843`, `TD-862`). Renumerar cualquiera de los dos lados reescribiría la historia de uno de los
#: dos ciclos, que es justo lo que este registro existe para impedir.
#:
#: El mecanismo es el de `TD-496`: una **declaración con nombre propio**. Cada colisión se nombra aquí con los dos
#: títulos reales de sus encabezados, en el orden en que el archivo los trae, y recibe un nombre reconciliado por
#: entrada (`TD-900#1`, `TD-900#2`) para quien necesite citar una sin ambigüedad. Los dos encabezados se quedan donde
#: están, con su texto intacto.
#:
#: Lo que esto **no** afloja: una colisión que NO esté declarada aquí sigue siendo una falla, y una declarada cuyos
#: títulos no coincidan con los del documento también —`colisiones_de_deuda()` los compara contra el archivo, no se
#: los cree—. La única forma de «arreglar» una colisión nueva es mirarla y escribirla.
#:
#: `TD-911`, `TD-912` y `TD-913` comparten su segundo título porque su segunda declaración es **un** encabezado con
#: tres sujetos. Eso no es un error de copia: es lo que el archivo dice.
COLISIONES_DE_DEUDA_RECONCILIADAS = {
    'TD-680': (
        'nueve llamadas pedían el punto comprometido y recibían el ri',
        'nueve llamadas pedían «el perfil comprometido» y recibían el',
    ),
    'TD-842': (
        'la severidad de llegada pendiente es de UN paciente y dos nú',
        'dos capas discrepan sobre el mismo comportamiento: una lo cu',
    ),
    'TD-843': (
        'la norepinefrina sí tiene física: lo que falta son dos puert',
        'attest aceptaba la trampa que la propia recopilación de fuen',
    ),
    'TD-860': (
        'el rasgo de control de la fuente sale PRESENTE al revés en l',
        'a1_text no es parte del contrato de etapa, y cada enmienda n',
    ),
    'TD-861': (
        'dos documentos del repositorio escriben los nombres de pila ',
        'el ejecutor decide a quién le levanta base de datos leyendo ',
    ),
    'TD-862': (
        'El censo de P10-TP mide la ruta sólo sobre los módulos raíz ',
        'un nombre de punto no declarado caía al extremo superior, y ',
    ),
    'TD-900': (
        'La envolvente docente de 120 minutos es inalcanzable por con',
        'El silencio dejó de conservar evidencia, y dos frases escrit',
    ),
    'TD-901': (
        'Una prueba de linaje comparaba',
        'El documento de la cola de familias está escrito a mano con ',
    ),
    'TD-902': (
        'Dos registros sellados llevan el digesto del núcleo vivo en ',
        'Tres claves repetidas en el catálogo de traducción',
    ),
    'TD-903': (
        'La identidad de las separaciones de la cascada tiene dos re-',
        'Una palabra que se escribe igual en los dos idiomas',
    ),
    'TD-904': (
        'Una prueba que exige leer el estado «nunca a través de una v',
        'El registro de adaptadores de dominio, el único mutable de m',
    ),
    'TD-910': (
        'La sexta intervención de GI llega al mecanismo sólo por una ',
        'Dos censos de lectores, declarados por módulo y por fila',
    ),
    'TD-911': (
        'El trabajo respiratorio no es alcanzable, y lo que falta no ',
        'La concesión viva, un registro homónimo y una pantalla aisla',
    ),
    'TD-912': (
        'El laboratorio enseña la fracción de oxígeno donde la sala e',
        'La concesión viva, un registro homónimo y una pantalla aisla',
    ),
    'TD-913': (
        'El efecto del soporte vasoconstrictor llega a la presión un ',
        'La concesión viva, un registro homónimo y una pantalla aisla',
    ),
    'TD-914': (
        'Un campo del panel cuyo nombre lleva el prefijo de etiqueta ',
        'La derivación de censos no veía el ayudante compartido',
    ),
    'TD-915': (
        'Dos pruebas afirman el estado REAL del linaje y la vista pre',
        'El fichero congelado describe el entorno de referencia, no c',
    ),
    'TD-916': (
        'El selector de bloques de verificación no conoce el laborato',
        'La alarma del runbook de la demostración disparó',
    ),
    'TD-917': (
        'Un documento generado se desincroniza con dos nodos nuevos d',
        'El botón de la casilla de encuadre, sin clasificar',
    ),
}

#: *[2026-12-31, `TD-851`]* **La asignación central**, que es la parte del mandato que mira hacia adelante: «reserva
#: rangos o utiliza un mecanismo de asignación central para las nuevas líneas de subagentes».
#:
#: El problema medido no es descuido. Las 19 colisiones salieron de líneas paralelas que se repartieron los tramos
#: **a mano** y sin verse: dos de ellas eligieron el mismo tramo libre del 900 y abrieron `TD-900` a `TD-917` cada
#: una. Pedir cuidado no lo arregla; declarar el tramo al abrir la línea, sí.
#:
#: **El corte.** Desde `CORTE_DE_ASIGNACION`, toda declaración nueva tiene que caer dentro de un tramo reservado a
#: **una sola** línea. Por debajo del corte está la historia, que no se renumera: el mecanismo mira hacia adelante y
#: no reescribe nada publicado. Un tramo `None` está **libre**: existe para que una línea lo reclame escribiendo su
#: nombre, y mientras esté libre **ninguna** declaración puede caer dentro —escribir en un tramo sin reclamarlo es
#: exactamente la colisión que esto previene, y la guarda lo dice—.
CORTE_DE_ASIGNACION = 1400

#: Tramo → la línea que lo reclamó, o `None` si está libre. Los tramos son cerrados por los dos extremos y **no se
#: solapan**: una prueba lo comprueba, porque dos tramos solapados son la misma colisión con otro nombre.
RANGOS_RESERVADOS = {
    (1400, 1499): "phase-14-replacement-proof",
    (1500, 1599): "phase-14-unowned-reds",   # reclamado al integrar: TD-1500 y TD-1501 son suyas
    # `TD-1651`: el tramo del 1600 se partió en dos mitades de cincuenta porque así se repartió la noche del
    # 2026-12-31, y reclamar los cien enteros habría sido reclamar números de otra línea. Partir no afloja nada:
    # `problemas_de_asignacion()` exige lo mismo de cada mitad --que no se solapen, que una mitad libre no contenga
    # ninguna declaración y que la reclamada nombre su línea-- y `TAMANO_DE_TRAMO` sigue siendo el tamaño del tramo
    # que se añade cuando no queda ninguno, no un ancho obligatorio de los que ya existen.
    (1600, 1649): "phase-14-perfusion-relink",   # reclamado al integrar: TD-1600..TD-1604 son suyas
    (1650, 1699): "phase-14-third-reds",
    # `TD-1700`: el tramo del 1700 se parte en dos mitades de cincuenta por la misma razon medida que el del 1600
    # (`TD-1651`): asi se repartio la noche del 2026-12-31, y reclamar los cien enteros seria reclamar numeros de otra
    # linea. Partir no afloja nada, porque `problemas_de_asignacion()` exige lo mismo de cada mitad.
    (1700, 1749): "phase-14-twelfth-family-census",
    (1750, 1799): "phase-14-norepi-mechanism",
    # `TD-1800` y `TD-1850`: el tramo del 1800 se parte en dos mitades de cincuenta por la misma razón medida que el
    # del 1600 (`TD-1651`) y el del 1700: así se repartió la noche del 2026-12-31, y reclamar los cien enteros sería
    # reclamar números de otra línea. Partir no afloja nada, porque `problemas_de_asignacion()` exige lo mismo de cada
    # mitad. Las dos líneas de esta tanda reclamaron **una mitad cada una**, por separado y sin saberlo, y al integrar
    # se conservan las dos: el conflicto era de texto, no de asignación, y cada mitad tiene su dueño real.
    (1800, 1849): "phase-14-respiratory-fields",
    (1850, 1899): "phase-14-transitional-retirement",
    # `TD-1900`: el tramo del 1900 se parte en dos mitades de cincuenta por la misma razón medida que el del 1600
    # (`TD-1651`), el del 1700 y el del 1800: así se repartió la noche del 2026-12-31, y reclamar los cien enteros
    # sería reclamar números de otra línea. Partir no afloja nada, porque `problemas_de_asignacion()` exige lo mismo
    # de cada mitad. Aquí se reclamó la mitad **baja**, que es la que el encargo reservó.
    (1900, 1949): "phase-14-eighth-requirements",   # reclamado al abrir: TD-1900..TD-1903 son suyas
    (1950, 1999): "phase-14-dynamic-docs",   # reclamado al abrir: TD-1950..TD-1953 son suyas
    # `TD-2150`: el tramo de la Línea C — Mecanismos de la jornada del 2026-12-31, reservado por su encargo
    # (`TD-2150` a `TD-2249`) y reclamado en el mismo commit que abre su primera deuda, como el encargo exige. El
    # hueco entre el 2000 y el 2149 queda sin declarar a propósito: es de otras líneas de la misma tanda, y
    # `problemas_de_asignacion()` marca como DECLARACION_FUERA_DE_TODO_TRAMO cualquier número que se escriba ahí sin
    # reclamarlo, que es justo la colisión que esto previene.
    # `TD-2050`: el tramo de la linea principal de la jornada del 2026-12-31, la sustitucion efectiva del motor
    # heredado por el nucleo comun. Son cien numeros enteros y no una mitad, porque el encargo los reserva asi.
    (2050, 2149): "phase-14-effective-substitution",   # reclamado al abrir: TD-2050..TD-2054 son suyas
    (2150, 2249): "phase-14-gi-mechanisms",
    # Reclamar el tramo mas alto deja a `siguiente_tramo_libre()` sin nada que ofrecer --mide el primer tramo LIBRE
    # por encima del mayor declarado, y con TD-2154 declarado el (1950, 1999) queda por debajo--, asi que se anade el
    # tramo libre siguiente, que es exactamente lo que `si_no_queda_ninguno` prescribe. No afloja ninguna guarda:
    # `problemas_de_asignacion()` sigue exigiendo que un tramo libre no contenga ninguna declaracion.
    # `TD-2300`: el tramo del 2250 se parte en dos mitades de cincuenta por la misma razón medida que el del 1600
    # (`TD-1651`), el del 1700, el del 1800 y el del 1900: así se repartió la noche del 2026-12-31, y el encargo de la
    # línea de la severidad de llegada reservó expresamente `TD-2300` a `TD-2349`, no los cien enteros. Partir no
    # afloja nada, porque `problemas_de_asignacion()` exige lo mismo de cada mitad.
    (2300, 2349): "phase-14-arrival-severity",
    # Reclamar el tramo más alto deja a `siguiente_tramo_libre()` sin nada que ofrecer --mide el primer tramo LIBRE por
    # encima del mayor declarado, y con `TD-2306` declarado el (2250, 2299) queda por debajo--, así que se añade el
    # tramo libre siguiente, que es exactamente lo que `si_no_queda_ninguno` prescribe. No afloja ninguna guarda:
    # `problemas_de_asignacion()` sigue exigiendo que un tramo libre no contenga ninguna declaración.
    # `TD-2000`: el tramo del 2000 se parte en dos mitades de cincuenta por la misma razón medida que el del 1600
    # de cada mitad. Aquí se reclamó la mitad **baja**, que es la que el encargo reservó.
    (2000, 2049): "phase-14-clean-run",   # reclamado al abrir: TD-2000..TD-2005 son suyas
    (2250, 2299): "phase-14-successor-records",
    (2350, 2399): "phase-14-curriculum",
    # `TD-2401`: el tramo del 2400 se parte en dos mitades de cincuenta por la misma razón medida que el del 1600,
    # el 1700, el 1800, el 1900 y el 2250. Aquí la partición resuelve además una colisión REAL: a la línea de las
    # once rojas de la certificación se le reservó `(2400, 2499)` entero y a la del opioide `(2450, 2499)`, y las dos
    # reclamaron de buena fe lo que se les dijo. Encaja partido porque los números que cada una abrió caen en su
    # mitad: `TD-2401` a `TD-2410` en la baja, `TD-2450` a `TD-2454` en la alta. Partir no afloja nada:
    # `problemas_de_asignacion()` exige lo mismo de cada mitad.
    (2400, 2449): "phase-14-eleven-reds",   # reclamado al abrir: TD-2401..TD-2410 son suyas
    (2450, 2499): "phase-14-opioid-transmission",   # reclamado al abrir: TD-2450..TD-2454 son suyas
    # `TD-2500`: el tramo del 2500 se parte en dos mitades de cincuenta por la misma razón medida que el del 1600
    # (`TD-1651`), el del 1700, el del 1800, el del 1900, el del 2250 y el del 2400: así se repartió la jornada del
    # 2026-12-31, y el encargo de la línea de las seis rojas reservó expresamente `TD-2500` a `TD-2549`, no los cien
    # enteros. Partir no afloja nada, porque `problemas_de_asignacion()` exige lo mismo de cada mitad, y deja la mitad
    # alta libre para la línea siguiente en vez de reclamar números de otra. No hace falta añadir un tramo nuevo:
    # `(2550, 2599)` sigue libre y por encima del mayor declarado, así que `siguiente_tramo_libre()` tiene qué ofrecer.
    (2500, 2549): "phase-14-six-reds",   # reclamado al abrir: TD-2500..TD-2502 son suyas
    (2550, 2599): None,
    # `TD-2600`: el tramo del 2600 se parte en dos mitades de cincuenta por la misma razón medida que el del 1600
    # (`TD-1651`), el del 1700, el del 1800, el del 1900, el del 2250, el del 2400 y el del 2500: así se reparte la
    # jornada del 2027-01-01, y el encargo de la línea de la sustitución efectiva reservó expresamente `TD-2600` a
    # `TD-2649`, no los cien enteros. Partir no afloja nada, porque `problemas_de_asignacion()` exige lo mismo de
    # cada mitad. La mitad alta queda libre para la línea siguiente en vez de reclamar números de otra.
    (2600, 2649): "phase-15-substitution",   # reclamado al abrir: TD-2600..TD-2604 son suyas
    # Reclamar el tramo más alto deja a `siguiente_tramo_libre()` sin nada que ofrecer --mide el primer tramo LIBRE
    # por encima del mayor declarado, y con `TD-2600` declarado el (2550, 2599) queda por debajo--, así que se añade
    # el tramo libre siguiente, que es exactamente lo que `si_no_queda_ninguno` prescribe. No afloja ninguna guarda:
    # `problemas_de_asignacion()` sigue exigiendo que un tramo libre no contenga ninguna declaración.
    (2650, 2699): None,
    # `TD-2700`: el tramo del 2700 se parte en dos mitades de cincuenta por la misma razón medida que el del 1600
    # (`TD-1651`), el del 1700, el del 1800, el del 1900, el del 2250, el del 2400 y el del 2500: así se repartió la
    # jornada del 2027-01-01, y el encargo de la línea en paralelo —familias, currículo, Management Trace y
    # generación de casos— reservó expresamente `TD-2700` a `TD-2749`, no los cien enteros. Partir no afloja nada,
    # porque `problemas_de_asignacion()` exige lo mismo de cada mitad, y deja la mitad alta libre para la línea
    # siguiente en vez de reclamar números de otra. El hueco entre el 2600 y el 2699 queda sin declarar a propósito:
    # es de otras líneas de la misma tanda, y `problemas_de_asignacion()` marca como DECLARACION_FUERA_DE_TODO_TRAMO
    # cualquier número que se escriba ahí sin reclamarlo.
    (2700, 2749): "phase-15-parallel",   # reclamado al abrir: TD-2700..TD-2702 son suyas
    # Reclamar la mitad baja deja a `siguiente_tramo_libre()` con qué ofrecer —mide el primer tramo LIBRE por encima
    # del mayor declarado, y con `TD-2702` declarado el (2550, 2599) queda por debajo—, así que la mitad alta se
    # declara libre, que es exactamente lo que `si_no_queda_ninguno` prescribe. No afloja ninguna guarda:
    # `problemas_de_asignacion()` sigue exigiendo que un tramo libre no contenga ninguna declaración.
    (2750, 2799): None,
    # `TD-2550`: el tramo que `siguiente_tramo_libre()` ofrecía cuando esta línea abrió su primera deuda, reclamado
    # en el mismo commit que la abre, como el encargo exige. Reclamarlo deja a `siguiente_tramo_libre()` sin nada que
    # ofrecer --mide el primer tramo LIBRE por encima del mayor declarado--, así que se añade el tramo libre
    # siguiente, que es exactamente lo que `si_no_queda_ninguno` prescribe. No afloja ninguna guarda:
    # `problemas_de_asignacion()` sigue exigiendo que un tramo libre no contenga ninguna declaración.
    (2550, 2599): "phase-14-eighth-certified",   # reclamado al abrir: TD-2550..TD-2552 son suyas
    # `TD-2650`: el tramo que el encargo de la línea de las deudas de la jornada del 2027-01-01 reserva
    # expresamente, `(2650, 2699)`. No se reclama `(2550, 2599)` ni `(2600, 2649)` aunque estén libres y por debajo:
    # son de otras líneas de la misma tanda, y escribir un número ahí es exactamente la colisión que esta tabla
    # previene. El hueco `(2600, 2649)` queda sin declarar a propósito, como el del 2000 al 2149, y
    # `problemas_de_asignacion()` marca `DECLARACION_FUERA_DE_TODO_TRAMO` cualquier número que se escriba en él.
    # Reclamar el tramo más alto deja a `siguiente_tramo_libre()` sin nada que ofrecer --mide el primer tramo LIBRE
    # por encima del mayor declarado, y con `TD-2650` declarado el `(2550, 2599)` queda por debajo--, así que se añade
    # el tramo libre siguiente, que es lo que `si_no_queda_ninguno` prescribe. No afloja ninguna guarda:
    # `problemas_de_asignacion()` sigue exigiendo que un tramo libre no contenga ninguna declaración.
    (2650, 2699): "phase-15-debts",   # reclamado al abrir: TD-2650 es suya
    # `TD-2752`: el tramo del 2750 lo reclama la línea del cambio de estado del linaje de la jornada del 2027-01-01
    # --las pruebas que la certificación técnica de la Enmienda 8 dejó afirmando el estado anterior--, en el mismo
    # commit que abre su primera deuda, como el encargo exige. Son cincuenta números y no cien porque así estaba ya
    # partido el tramo cuando esta línea llegó, y reclamar la mitad alta sería reclamar números de otra línea.
    (2750, 2799): "phase-15-state-change",   # reclamado al abrir: TD-2750..TD-2754 son suyas
    # Reclamar el tramo más alto deja a `siguiente_tramo_libre()` sin nada que ofrecer --mide el primer tramo LIBRE
    # por encima del mayor declarado--, así que se añade el tramo libre siguiente, que es exactamente lo que
    # `si_no_queda_ninguno` prescribe. No afloja ninguna guarda: `problemas_de_asignacion()` sigue exigiendo que un
    # tramo libre no contenga ninguna declaración.
    (2800, 2849): None,
    # `TD-2900`: el tramo que el encargo de la línea del Management Trace y el currículo de la jornada del
    # 2027-01-01 reserva expresamente, `(2900, 2949)`, reclamado en el mismo commit que abre su primera deuda, como
    # el encargo exige. No se reclama `(2800, 2849)` aunque esté libre y por debajo, ni se declara `(2850, 2899)`:
    # los dos son de otras líneas de la misma tanda, y escribir un número ahí es exactamente la colisión que esta
    # tabla previene. El hueco `(2850, 2899)` queda sin declarar a propósito, como el del 2000 al 2149, y
    # `problemas_de_asignacion()` marca `DECLARACION_FUERA_DE_TODO_TRAMO` cualquier número que se escriba en él.
    # Reclamar el tramo más alto deja a `siguiente_tramo_libre()` sin nada que ofrecer --mide el primer tramo LIBRE
    # por encima del mayor declarado--, así que se añade el tramo libre siguiente, que es exactamente lo que
    # `si_no_queda_ninguno` prescribe. No afloja ninguna guarda: `problemas_de_asignacion()` sigue exigiendo que un
    # tramo libre no contenga ninguna declaración.
    (2900, 2949): "phase-16-trace-curriculum",   # reclamado al abrir: TD-2900..TD-2905 son suyas
    (2950, 2999): "phase-13-integration",
    # `TD-2800`: el tramo que el encargo de la línea del ALCANCE OBSERVABLE de la jornada del 2027-01-01 reserva
    # expresamente, `(2800, 2849)`. Son cincuenta números y no cien porque así estaba ya partido el tramo cuando
    # esta línea llegó, y reclamar la mitad alta sería reclamar números de otra línea. Reclamar el tramo más alto
    # deja a `siguiente_tramo_libre()` sin nada que ofrecer --mide el primer tramo LIBRE por encima del mayor
    # declarado--, así que se añade el tramo libre siguiente, que es exactamente lo que `si_no_queda_ninguno`
    # prescribe. No afloja ninguna guarda: `problemas_de_asignacion()` sigue exigiendo que un tramo libre no
    # contenga ninguna declaración.
    (2800, 2849): "phase-16-observable-reach",   # reclamado al abrir: TD-2800..TD-2805 son suyas
    (2850, 2899): None,
    # `TD-2850`: el tramo que el encargo de la linea de la atribucion de motor de la jornada del 2027-01-01 reserva
    # expresamente, `(2850, 2899)` --que motor determina cada observable, cada transicion y cada consecuencia,
    # medido con el centinela--. No se reclama `(2800, 2849)` aunque este libre y por debajo: es de otra linea de la
    # misma tanda, y escribir un numero ahi es exactamente la colision que esta tabla previene. Reclamar el tramo
    # mas alto deja a `siguiente_tramo_libre()` sin nada que ofrecer --mide el primer tramo LIBRE por encima del
    # mayor declarado--, asi que se anade el tramo libre siguiente, que es lo que `si_no_queda_ninguno` prescribe.
    # No afloja ninguna guarda: `problemas_de_asignacion()` sigue exigiendo que un tramo libre no contenga ninguna
    # declaracion.
    (2850, 2899): "phase-16-engine-attribution",   # reclamado al abrir: TD-2850..TD-2853 son suyas
    # `TD-3000`: el tramo que el encargo de la línea del MODO DEGRADADO de la jornada del 2027-01-01 reserva
    # expresamente, `(3000, 3049)` --cerrar el silencio de `TD-2851`: los tres estados de la capa de sustitución,
    # declarados en la procedencia del turno--. No se reclama `(2950, 2999)` ni ningún hueco por debajo: son de otras
    # líneas, y escribir un número ahí es exactamente la colisión que esta tabla previene. Reclamar el tramo más alto
    # deja a `siguiente_tramo_libre()` sin nada que ofrecer --mide el primer tramo LIBRE por encima del mayor
    # declarado--, así que se añade el tramo libre siguiente, que es lo que `si_no_queda_ninguno` prescribe. No
    # afloja ninguna guarda: `problemas_de_asignacion()` sigue exigiendo que un tramo libre no contenga ninguna
    # declaración.
    # *[2027-01-01, integración: **las dos líneas llegaron al mismo tramo**. `phase-16-degraded-mode` lo reclamó al
    # abrir y la rama de integración escribió en él su propia `TD-3000` el mismo día. Queda **una** entrada --dos
    # entradas de la misma clave en este diccionario son un tramo duplicado, y la segunda gana en silencio-- y el
    # tramo nombra a las dos. La colisión de identificador se resolvió renumerando: la `TD-3000` de esta línea pasó
    # a `TD-3004`, porque la de la integración ya estaba publicada en `699adf9e`.]*
    (3000, 3049): "phase-16-degraded-mode + phase-13-integration",
    # *[2027-01-01, mandato de continuidad nocturna: los tramos de las cinco líneas de la integración efectiva de GI
    # se declaran **por adelantado y de una vez**, desde la rama de integración, en vez de dejando que cada línea
    # reclame el suyo al abrir. La razón es medida, no estética: hoy dos líneas llegaron al mismo tramo y dos abrieron
    # el mismo identificador, y las dos colisiones se resolvieron a mano al integrar. Declararlos antes cuesta una
    # línea y quita ese trabajo.]*
    (3050, 3099): "phase-17-gi-arrival",          # llegada, severidad, balance intravascular y hemoglobina
    (3100, 3149): "phase-17-gi-acid-lactate",     # lactato, ventilación, gasometría y ácido-base
    (3150, 3199): "phase-17-gi-consciousness",    # consciencia, perfusión, relleno capilar y vasopresores
    (3200, 3249): "phase-17-gi-source-control",   # laboratorio, control de la fuente y colapso
    (3250, 3299): "phase-17-degraded-semantics",  # la semántica del modo degradado que el mandato resuelve
    # *[2027-01-01, `TD-3300`: el tramo del punto 6. Se reclama **en su sitio**, sustituyendo el hueco en vez de
    # insertarse encima: eso es lo que `TD-3250` costó esta misma noche --un bloque puesto encima de un hueco con la
    # misma clave dejó el tramo duplicado y la segunda entrada ganó en silencio--.]*
    (3300, 3349): "phase-17-integration-metrics",  # las ocho metricas separadas del denominador
    # *[2027-01-01, `TD-3250` y `TD-3200`, el mismo hecho desde los dos lados y consolidado al integrar: aquí había
    # una segunda entrada `(3050, 3099): None`, y la puso el commit `bcf5922c`, que existía **para evitar tramos
    # duplicados**. Insertó el bloque de los cinco tramos **encima** de un hueco viejo que ya tenía esa clave, de modo
    # que la segunda ganaba en silencio y el tramo de `phase-17-gi-arrival` volvía a aparecer **libre** en el
    # diccionario evaluado. `problemas_de_asignacion()` devolvía `[]` y no podía verlo, porque sus reglas leen el
    # diccionario **ya evaluado**, donde una clave escrita dos veces es una sola entrada; por eso se dio por bueno. Lo
    # halló la línea de `phase-17-gi-source-control` midiendo la **fuente** por AST, no el verificador, y de ahí sale
    # la quinta regla `_reclamos_perdidos_al_colapsar()`. Medido sobre la fuente: 41 entradas literales y 6 claves
    # repetidas, y sólo en ésta el reclamo iba **antes** del hueco, que es el único orden que pierde información.
    # Retirar la línea **no reclama** el tramo: el valor que rige es el declarado arriba. Quinta vez en la jornada que
    # un tramo se duplica, y la primera por la mano del commit que lo prevenía.]*

    # *[2027-01-01, al reclamar `(3300, 3349)`: el diccionario se quedo **sin un solo hueco**, y eso puso rojas dos
    # pruebas que son correctas -- `test_f3` busca `next(... if linea is None)` y se fue en `StopIteration`, y
    # `test_f5` exige que `siguiente_tramo_libre()` devuelva un tramo--. La reparacion **no** es adaptar esas dos
    # pruebas: es que vuelva a haber huecos, que es para lo que el diccionario los declara por adelantado cuando
    # varias lineas trabajan la misma noche. Se abren cuatro, **al final y debajo de todo**, que es el orden que la
    # nota de arriba midio como unico seguro.]*
    (3350, 3399): "phase-17-verification-blocks",  # TD-3350: el bloque de aislamiento y su guarda
    (3400, 3449): "phase-17-causal-substitution",  # TD-3400: las seis pruebas causales unificadas
    (3450, 3499): "phase-17-gi-closure",  # TD-3450: la condicion de cierre de GI, medida
    (3500, 3549): None,
    (3550, 3599): "phase-17-gi-domains",  # TD-3550: los nueve dominios del mandato y sus tres clases
    (3600, 3649): None,
    (3650, 3699): None,
    (3700, 3749): None,
    (3750, 3799): None,
    # *[2027-01-02, al integrar: aqui seguia `(3300, 3349): None`, el hueco que `phase-17-gi-arrival` declaro cuando
    # ese tramo aun estaba libre en su rama. Al unir los dos lados del conflicto quedo **debajo** del reclamo de
    # `phase-17-integration-metrics`, de modo que el hueco ganaba y el tramo volvia a ofrecerse libre: el MISMO
    # defecto de `bcf5922c`, una vuelta mas arriba. La diferencia es que esta vez lo cazo el verificador, antes de
    # publicar, por la quinta regla `_reclamos_perdidos_al_colapsar()`, que lee la **fuente** por AST y no el
    # diccionario ya evaluado. Retirarla no reclama nada: el valor que rige es el declarado arriba.]*
    # *[2027-01-01, `phase-17-gi-arrival`: la entrada `(3050, 3099): None` que seguia aqui abajo se **retira**, y
    # retirarla no es reclamar el tramo por segunda vez: el tramo ya lo reclama arriba el commit `bcf5922c`, y esta
    # entrada era la **misma clave repetida**, de modo que la segunda ganaba en silencio y
    # `RANGOS_RESERVADOS[(3050, 3099)]` devolvia `None` con el nombre escrito treinta lineas mas arriba. No es una
    # hipotesis: `siguiente_tramo_libre()` ofrecia `(3050, 3099)` como tramo libre a la linea siguiente, que es
    # exactamente la colision que esta tabla existe para prevenir. El tramo libre que `si_no_queda_ninguno` pide lo
    # da `(3300, 3349)`, que queda. Las otras cinco claves repetidas del bloque --2550, 2650, 2750, 2800 y 2850--
    # **no** tienen este defecto y se dejan como estan: en las cinco el nombre esta escrito DESPUES del `None`, asi
    # que el nombre gana; se comprobo una por una.]*
}

#: El tamaño de un tramo. Una línea de una noche abrió como mucho 18 deudas, así que cien números dan margen de
#: sobra sin que los tramos se agoten: seis tramos cubren seis líneas en paralelo, que es más de las cinco que la
#: noche del 2026-12-22 corrió a la vez.
TAMANO_DE_TRAMO = 100


def tramo_de(numero: int):
    """El tramo reservado que contiene ese número, o `None` si ninguno lo contiene."""
    for (desde, hasta) in RANGOS_RESERVADOS:
        if desde <= numero <= hasta:
            return (desde, hasta)
    return None


def siguiente_tramo_libre() -> dict:
    """El tramo que una línea nueva debe reclamar, **derivado del documento** y no de la memoria de nadie.

    Mide el número más alto que el registro ya declara y devuelve el primer tramo libre que empieza por encima de él.
    Si no queda ninguno, lo dice en vez de inventarlo: añadir tramos a `RANGOS_RESERVADOS` es una edición de una
    línea, y hacerla a ciegas es lo que produjo las 19.
    """
    usados = [numero_de(i) for i in _declaraciones_de_la_deuda()]
    mayor = max(usados, default=0)
    libres = sorted(t for t, linea in RANGOS_RESERVADOS.items() if linea is None and t[0] > mayor)
    return {"mayor_declarado": mayor,
            "tramo": libres[0] if libres else None,
            "tramos_libres": tuple(libres),
            "como_se_reclama": ("escribir el nombre de la rama en `RANGOS_RESERVADOS` para ese tramo, en el mismo "
                                "commit que abre la primera deuda de la línea"),
            "si_no_queda_ninguno": ("añadir un tramo nuevo de %d números por encima del mayor declarado; la guarda "
                                    "`problemas_de_asignacion()` rechaza un tramo que se solape con otro"
                                    % TAMANO_DE_TRAMO)}


def problemas_de_asignacion() -> list:
    """Lo que la asignación central exige, en los dos sentidos. Lista vacía = todo en su sitio.

    1. Dos tramos **no** se solapan.
    2. Toda declaración por encima del corte cae dentro de **un** tramo.
    3. Un tramo **libre** no contiene ninguna declaración: escribir en él sin reclamarlo es la colisión que esto
       previene.
    4. Un tramo reclamado nombra su línea con una cadena no vacía.
    5. Ninguna clave repetida de `RANGOS_RESERVADOS` **pierde un reclamo** al colapsar. Las reglas 1 a 4 leen el
       diccionario **ya evaluado**, donde una clave escrita dos veces es una sola entrada: son ciegas por construcción
       a un tramo duplicado. Esta regla lee la **fuente**.
    """
    problemas = list(_reclamos_perdidos_al_colapsar())
    tramos = sorted(RANGOS_RESERVADOS)
    for (desde, hasta) in tramos:
        if desde > hasta:
            problemas.append({"que": "TRAMO_AL_REVES", "tramo": (desde, hasta)})
    for anterior, siguiente in zip(tramos, tramos[1:]):
        if siguiente[0] <= anterior[1]:
            problemas.append({"que": "TRAMOS_SOLAPADOS", "tramos": (anterior, siguiente)})
    for tramo, linea in sorted(RANGOS_RESERVADOS.items()):
        if linea is not None and not str(linea).strip():
            problemas.append({"que": "TRAMO_RECLAMADO_SIN_LINEA", "tramo": tramo})
    for ident in sorted(set(_declaraciones_de_la_deuda()), key=numero_de):
        numero = numero_de(ident)
        if numero < CORTE_DE_ASIGNACION:
            continue
        tramo = tramo_de(numero)
        if tramo is None:
            problemas.append({"que": "DECLARACION_FUERA_DE_TODO_TRAMO", "id": ident})
        elif RANGOS_RESERVADOS[tramo] is None:
            problemas.append({"que": "DECLARACION_EN_UN_TRAMO_LIBRE", "id": ident, "tramo": tramo})
    return problemas


def _reclamos_perdidos_al_colapsar(fuente: str | None = None) -> list:
    """Cada clave de `RANGOS_RESERVADOS` escrita más de una vez **cuyo colapso pierde información**.

    Python se queda con la última aparición de una clave repetida y no avisa. Mientras el reclamo vaya **después** del
    hueco —el orden con el que este archivo ha crecido durante diez ciclos— el colapso no pierde nada y la repetición
    es sólo forma; esta función la **calla**. Pierde información en dos casos, y son los dos que se informan: un
    reclamo que un `None` posterior borra, y dos líneas distintas en la misma clave.

    El 2027-01-01 el primero ocurrió de verdad. Cinco tramos se declararon por adelantado para evitar exactamente un
    tramo duplicado, y el bloque nuevo se insertó encima de un hueco viejo con la misma clave: `phase-17-gi-arrival`
    quedó sin tramo y `problemas_de_asignacion()` devolvió `[]`, porque leía el diccionario evaluado. `TD-3200`.
    """
    if fuente is None:
        fuente = Path(__file__).resolve().read_text(encoding="utf-8")
    arbol = ast.parse(fuente)
    literales = None
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.Assign) and any(getattr(t, "id", "") == "RANGOS_RESERVADOS" for t in nodo.targets):
            literales = [(ast.literal_eval(c), ast.literal_eval(v), c.lineno)
                         for c, v in zip(nodo.value.keys, nodo.value.values)]
    if literales is None:  # pragma: no cover - el diccionario está en este mismo archivo
        return [{"que": "RANGOS_RESERVADOS_NO_SE_ENCONTRO_EN_LA_FUENTE"}]
    por_clave = collections.defaultdict(list)
    for clave, valor, linea in literales:
        por_clave[clave].append((valor, linea))
    perdidos = []
    for clave in sorted(por_clave):
        apariciones = por_clave[clave]
        if len(apariciones) == 1:
            continue
        reclamos = sorted({v for v, _l in apariciones if v is not None})
        ultimo = apariciones[-1][0]
        if reclamos and ultimo is None:
            perdidos.append({"que": "RECLAMO_BORRADO_POR_UNA_CLAVE_DUPLICADA", "tramo": clave,
                             "reclamos": reclamos, "lineas": [l for _v, l in apariciones]})
        elif len(reclamos) > 1:
            perdidos.append({"que": "DOS_LINEAS_EN_LA_MISMA_CLAVE", "tramo": clave, "reclamos": reclamos,
                             "lineas": [l for _v, l in apariciones]})
    return perdidos


def _declaraciones_de_la_deuda() -> list:
    return [ident for _n, sujetos, continuacion, _t in encabezados_de_la_deuda() if not continuacion
            for ident in sujetos]


def colisiones_de_deuda() -> dict:
    """Cada número de deuda declarado dos veces, partido en DECLARADO —con sus títulos comprobados contra el
    documento— y SIN DECLARAR, que sigue siendo una falla."""
    encabezados = encabezados_de_la_deuda()
    titulos = collections.defaultdict(list)
    for _n, sujetos, continuacion, titulo in encabezados:
        if continuacion:
            continue
        for ident in sujetos:
            titulos[ident].append(titulo)
    repetidos = sorted((i for i, t in titulos.items() if len(t) > 1), key=numero_de)
    declaradas, sin_declarar, mal_declaradas = {}, [], []
    for ident in repetidos:
        esperados = COLISIONES_DE_DEUDA_RECONCILIADAS.get(ident)
        reales = titulos[ident]
        if esperados is None:
            sin_declarar.append(ident)
        elif len(esperados) != len(reales) or not all(e in r for e, r in zip(esperados, reales)):
            mal_declaradas.append({"id": ident, "declarado": list(esperados), "en_el_documento": reales})
        else:
            declaradas[ident] = [{"cita": nombre_reconciliado(ident, i), "titulo": r} for i, r in enumerate(reales)]
    return {"reconciliadas": declaradas, "sin_declarar": sin_declarar,
            "declaradas_que_no_coinciden": mal_declaradas, "repetidas_todas": repetidos}


def consumidores_de_las_colisiones() -> dict:
    """*[2026-12-31, `TD-851`]* **Por qué ninguna de las 19 se renumera, medido y no afirmado.**

    El mandato autoriza renombrar «las entradas nuevas **cuando sea seguro**», y «seguro» es una condición que se
    mide, no una impresión. Para cada número colisionado esta función cuenta quién lo cita, en tres clases:

    * `sellados`: archivos de `docs/revision/`, que **sólo crecen** y nunca se reescriben;
    * `generados`: documentos con guarda byte a byte, donde cambiar una letra rompe su prueba;
    * `modulos`: módulos `.py` del árbol, que es lo que habría que reescribir en el mismo commit.

    Una renumeración es segura sólo si las tres clases están vacías para ese número. Lo que la medición dice hoy se
    publica en `verdicto`, y no se decide aquí: si mañana una colisión queda sin consumidores, esta función lo dirá y
    la renumeración pasará a ser posible sin tocar esta capa.
    """
    import test_derived_documents_analysis as derivados
    import test_tree_sources as ts

    generados = tuple(sorted(derivados.GENERADOS))
    sellados = sorted((AQUI / "docs" / "revision").glob("*"))
    # El censo pasa por el enumerador ÚNICO del árbol (`TD-840`, `TD-1651`), que ya excluye el DIRECTORIO `.claude/`
    # por la ruta RELATIVA. La razón no cambia: el propio árbol de trabajo puede vivir dentro de un
    # `.claude/worktrees/…`, y filtrar por la ruta absoluta dejaba el censo en **cero módulos** sin decirlo.
    modulos = list(ts.python_files(AQUI))
    fuera = {}
    for ident in sorted(COLISIONES_DE_DEUDA_RECONCILIADAS, key=numero_de):
        cita = lambda rutas: tuple(r.name for r in rutas
                                   if r.is_file() and ident in r.read_text(encoding="utf-8", errors="replace"))
        en_sellados = cita(sellados)
        en_generados = tuple(d for d in generados if ident in (AQUI / d).read_text(encoding="utf-8"))
        en_modulos = cita(modulos)
        fuera[ident] = {"sellados": en_sellados, "generados": en_generados, "modulos": en_modulos,
                        "renumerable": not (en_sellados or en_generados or en_modulos)}
    renumerables = sorted(i for i, dato in fuera.items() if dato["renumerable"])
    return {"por_identificador": fuera, "renumerables": tuple(renumerables),
            "verdicto": (RENUMERAR_NINGUNA if not renumerables else RENUMERAR_ALGUNA),
            "la_regla": ("una renumeración es segura sólo si el número no se cita en ningún registro sellado, en "
                         "ningún documento generado con guarda byte a byte y en ningún módulo del árbol")}


#: Los dos veredictos de `consumidores_de_las_colisiones()`. No se elige: se mide.
RENUMERAR_NINGUNA = "EVERY_COLLIDING_IDENTIFIER_HAS_CONSUMERS_SO_RECONCILIATION_IS_THE_ONLY_SAFE_ROUTE"
RENUMERAR_ALGUNA = "AT_LEAST_ONE_COLLIDING_IDENTIFIER_HAS_NO_CONSUMER_AND_COULD_BE_RENUMBERED"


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
    encabezados = encabezados_de_la_deuda()
    entradas = entradas_de_la_deuda()
    identificadores = [i for _n, i, _c in entradas]
    declaraciones = [i for _n, i, continuacion in entradas if not continuacion]
    continuaciones = [i for _n, i, continuacion in entradas if continuacion]
    _colisiones_deuda = colisiones_de_deuda()
    niveles = collections.Counter(n for n, _s, _c, _t in encabezados)
    prefijos = collections.Counter(re.match(r"FD-([A-Z0-9]+(?:-[A-Z]+)*)-\d+", f).group(1) for f in filas)
    return {
        "decision_file": {"filas": len(filas), "distintas": len(set(filas)),
                          # `repetidas` es ahora lo que NO está declarado: una colisión reconciliada no es una falla,
                          # y una sin declarar lo sigue siendo.
                          "repetidas": _colisiones["sin_declarar"],
                          "repetidas_todas": _repetidos(filas),
                          "colisiones": _colisiones,
                          "prefijos": len(prefijos), "los_cinco_mayores": prefijos.most_common(5)},
        "registro_de_deuda": {"encabezados": len(encabezados), "entradas": len(entradas),
                              "declaraciones": len(declaraciones),
                              "distintas": len(set(declaraciones)),
                              # Como en el lado del Decision File: `repetidas` es lo que NO está declarado. Una
                              # colisión reconciliada no es una falla; una sin declarar lo sigue siendo.
                              "repetidas": _colisiones_deuda["sin_declarar"],
                              "repetidas_todas": _colisiones_deuda["repetidas_todas"],
                              "colisiones": _colisiones_deuda,
                              "asignacion": {"corte": CORTE_DE_ASIGNACION,
                                             "problemas": problemas_de_asignacion(),
                                             "siguiente_tramo_libre": siguiente_tramo_libre(),
                                             "reclamados": {f"{d}-{h}": linea for (d, h), linea
                                                            in sorted(RANGOS_RESERVADOS.items())}},
                              "continuaciones": len(continuaciones),
                              "continuadas": sorted(set(continuaciones)),
                              "continuaciones_sin_declaracion": sorted(set(continuaciones) - set(declaraciones)),
                              "niveles_de_encabezado": dict(sorted(niveles.items())),
                              "mayor": max((numero_de(i) for i in identificadores), default=None)},
        "significa": ("un identificador repetido en cualquiera de las dos fuentes significa que dos ciclos tomaron "
                      "el mismo número y que una decisión o una deuda quedó tapada por otra. Un segundo encabezado "
                      "marcado `· continuación` es la MISMA deuda continuada y no una colisión; uno sin la marca sí "
                      "lo es. La mezcla de niveles de encabezado del registro se INFORMA y no se corrige: es forma, "
                      "no identidad"),
    }
