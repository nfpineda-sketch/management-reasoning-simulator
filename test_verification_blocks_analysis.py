"""Los bloques obligatorios de verificación, y cuándo cada uno se ve afectado. Capa de proceso, **sólo lectura**.

Punto 7 del mandato del 2026-12-28: «Autorizo incorporar la guarda de `TD-544` al proceso obligatorio de verificación
cuando un cambio afecte el censo de módulos o el grafo de integración. No es necesario ejecutar una guarda costosa en
cada edición si puedes determinar de manera fiable cuándo resulta afectada. Sí debe ejecutarse antes de publicar un
cambio que pueda invalidarla. Incorpora también un bloque obligatorio de verificación curricular y Management Trace,
complementario al nivel 2 fisiológico.»

LA REGLA, Y POR QUÉ FALLA CERRADO
---------------------------------
El selector contesta **qué bloques hay que correr** dado un conjunto de rutas cambiadas. La parte difícil no es
decidir cuándo correr: es decidir cuándo **no** correr sin equivocarse. Por eso:

* la pregunta es «¿puedo demostrar que este cambio NO afecta la guarda?», no «¿creo que la afecta?»;
* una ruta que el selector no sabe clasificar exige **todos** los bloques, no ninguno;
* antes de **publicar** se corre lo que el selector pida, siempre. La economía está en las ediciones intermedias,
  no en el commit.

Esta capa existe porque la lección es cara y ya se pagó dos veces en una sola jornada: el documento del coste de
integración se comparó byte a byte con su generador y estuvo **rojo doce commits** (`TD-544`), y el documento de
prioridades de familias estuvo rojo tres commits por un anexo escrito a mano (`TD-549`). En ambos casos la guarda
existía y nadie la corrió, porque nada decía cuándo había que correrla.
"""
from __future__ import annotations

import test_derived_documents_analysis as dd

#: El bloque del censo y el grafo: lo que `TD-544` dejó como lección. Caro (~80 s), así que se decide cuándo.
BLOQUE_CENSO = "censo_y_grafo"
#: El bloque curricular y de Management Trace que el mandato pide, complementario al nivel 2 fisiológico.
BLOQUE_CURRICULAR = "curricular_y_trace"
#: Las regresiones activas: baratas y siempre obligatorias antes de publicar.
BLOQUE_REGRESIONES = "regresiones"
#: CUARTO bloque (FD-A7-02, autorizado por el punto 5 del mandato del 2026-12-29, «cuando corresponda al impacto del
#: cambio»): las guardas de aislamiento, que protegen que la aplicación no alcance el núcleo común ni un paquete de
#: sólo desarrollo. `TD-575` nació de que una de ellas estuvo roja un día entero sin que nada obligatorio la pidiera.
#: No es obligatorio en todo cambio: lo pide el selector cuando el diff toca el núcleo, un paquete de sólo desarrollo
#: o un módulo raíz de la aplicación -- que es, medido, donde esa propiedad se puede romper.
BLOQUE_AISLAMIENTO = "aislamiento"
#: QUINTO bloque (mandato de cierre del 2026-12-31, `TD-866` y `TD-867`): las guardas byte a byte de los documentos
#: generados que **no** viven en ningún otro bloque. Nació de una contradicción medida: el bloque del censo contiene
#: sólo `test_integration_cost.py`, así que la guarda de `docs/PHASE4_FAMILY_PRIORITIES.md` —el documento cuya
#: desincronización abrió `TD-866`— **no estaba en ningún bloque obligatorio**, aunque el selector dijera que tocar
#: un documento generado pedía «el bloque caro». Lo pide el selector cuando el diff toca un documento generado, su
#: generador, un adaptador, un registro que un generador lee o una matriz de integración.
BLOQUE_DOCUMENTOS = "documentos_generados"
#: SEXTO bloque (`TD-850` y `TD-864`, autorizado por el mandato del 2026-12-31: «ejecuta automáticamente el censo de
#: lectores cuando una modificación pueda afectarlo»): las siete comprobaciones de un lector o escritor **dentro de
#: una sesión real** --existencia, disponibilidad del dato, procedencia, paso por la sesión, escritura, lectura en
#: pantalla y persistencia de la autoridad-- y el censo de lectores que las acompaña. Nació de que un lector nuevo
#: podía pasar su arnés aislado y no llegar a ninguna pantalla, que es la forma exacta de `TD-446`. Lo pide el
#: selector cuando el diff toca una ruta donde vive un lector o un escritor del laboratorio, medido en las dos
#: direcciones por `test_verification_blocks.py`.
BLOQUE_LECTORES = "lectores_en_sesion_real"

BLOQUES = (BLOQUE_CENSO, BLOQUE_CURRICULAR, BLOQUE_AISLAMIENTO, BLOQUE_DOCUMENTOS, BLOQUE_LECTORES,
           BLOQUE_REGRESIONES)

#: Qué corre cada bloque. Son archivos reales del árbol, comprobado por prueba.
CONTENIDO = {
    BLOQUE_CENSO: ("test_integration_cost.py",),
    BLOQUE_CURRICULAR: ("test_clinical_trace.py", "test_clinical_trace_store.py", "test_clinical_trace_screens.py",
                        "test_curricular_registry.py", "test_curricular_behaviors.py", "test_curricular_program.py",
                        "test_curricular_sources.py",
                        # FD-CURR10 (punto 8 del mandato del 2026-12-29): la aprobación de lectura formativa con su
                        # firma y procedencia, el momento educativo, las siete oportunidades contextuales y la
                        # casilla de no-intervención. Todas viven en la cadena curricular, así que su guarda va en
                        # este bloque y no en el caro.
                        "test_curricular_formative_reading.py", "test_contextual_opportunities.py",
                        # FD-CURR11 (apartado 27 del mandato del 2026-12-31): la lectura formativa **en ejercicio**
                        # sobre encuentros reales, la prohibición del guion sobre la lectura ofrecida y el caso
                        # sintético, y la guarda de la fecha de verificación, que vive en las dos puertas de
                        # `curricular_program` y `curricular_sources`. Todo en la cadena curricular, así que su
                        # guarda va en este bloque y no en el caro.
                        "test_curricular_formative_exercise.py",
                        # FD-CURR10 (punto 9): la reconciliación del registro único, cuya guarda compara el
                        # documento generado byte a byte con su generador. Por eso `GUARDA_DE` lo manda aquí.
                        "test_decision_reconciliation.py",
                        # Apartado 1 del mandato del 2026-12-30: la reconciliación **sucesora**, que cubre también
                        # las deudas técnicas que el mandato nombra. Su guarda compara su documento generado byte a
                        # byte con su generador y reconstruye el documento del antecesor, así que va en el mismo
                        # bloque que la del antecesor.
                        "test_decision_reconciliation_successor.py"),
    # *[2027-01-02: se anade `test_laboratory_write_site.py`, que es una guarda de **esta misma clase** --ningun
    # lector de la aplicacion lee la region del laboratorio-- y faltaba. Lo hallo un fallo real: el paquete nuevo
    # `laboratory_route` la rompio, el selector SI pidio este bloque para ese diff, y el bloque no corria el archivo
    # que la guarda vive, asi que el merge `03a59f80` se publico con `test_d4` en rojo. Es exactamente el defecto
    # que `TD-866` midio en el bloque del censo --pedir el bloque no hacia correr la guarda-- repetido aqui.]*
    BLOQUE_AISLAMIENTO: ("test_shadow_core_isolation.py", "test_phase3_site_isolation.py",
                         "test_laboratory_write_site.py"),
    #: Las trece guardas byte a byte que no estaban en ningún bloque. Se derivan del censo de documentos derivados,
    #: no se escriben a mano: así, un documento generado nuevo entra solo y no queda fuera en silencio.
    BLOQUE_DOCUMENTOS: tuple(sorted({dato["guarda"].split("::")[0] for dato in dd.GENERADOS.values()
                                     if dato["bloque"] == BLOQUE_DOCUMENTOS})),
    #: Las siete comprobaciones sobre una sesión real, y el arnés por caso del que se generalizaron.
    BLOQUE_LECTORES: ("test_real_session_integration.py", "test_candidate_lab_witness_reach.py"),
    BLOQUE_REGRESIONES: ("run_regressions.py",),
}

# `TD-1951`: la guarda de un documento **sin generador**, cuya cifra vive en una aserción. No se descubre por AST
# --no hay ninguna comparación con un `render()`-- y por eso no estaba en ningún bloque: su rojo decía «una aserción
# falló» y nadie sabía que había un documento detrás. Encarece el bloque (ese archivo tarda ~160 s), y ése es
# exactamente el precio de que la guarda esté en un bloque: es lo que `TD-866` pedía.
CONTENIDO[BLOQUE_DOCUMENTOS] = tuple(dict.fromkeys(
    CONTENIDO[BLOQUE_DOCUMENTOS]
    + tuple(sorted({dato["fijada_en"].split("::")[0] for dato in dd.MEDIDOS_EN_UNA_PRUEBA.values()}))))

# Las dos guardas curriculares que el censo de documentos derivados sitúa en el bloque curricular y que no estaban
# en su contenido: la lista de verificación de documentos y el puente de captura del Management Trace.
CONTENIDO[BLOQUE_CURRICULAR] = tuple(dict.fromkeys(
    CONTENIDO[BLOQUE_CURRICULAR]
    + tuple(sorted({dato["guarda"].split("::")[0] for dato in dd.GENERADOS.values()
                    if dato["bloque"] == BLOQUE_CURRICULAR}))))

#: Los prefijos de los paquetes de sólo desarrollo cuyo aislamiento vigilan esas guardas. Medidos sobre el árbol, no
#: supuestos: son los paquetes que la aplicación NO debe alcanzar y cuyo cruce con el núcleo está declarado.
#:
#: 2026-12-31, `TD-916`: faltaba `candidate_lab/`, que es el **tercero**. Medido: antes de nombrarlo, una ruta suya
#: caía en `RAZON_DESCONOCIDA` y pedía los cinco bloques por fallar cerrado, de modo que el selector no lo conocía
#: --lo trataba como a cualquier ruta que no sabe clasificar--. Nombrarlo **no reduce** lo que pide: la caída por
#: desconocimiento se conserva a propósito, porque clasificarlo del todo exigiría demostrar cuál de los cinco
#: bloques puede dejar de correr, y eso no se ha medido. Lo que cambia es que ahora pide el bloque de aislamiento
#: **por su razón** --es un paquete de sólo desarrollo que la aplicación alcanza por una sola puerta declarada-- y
#: el bloque de lectores, que es el que comprueba esa puerta dentro de una sesión real.
PAQUETES_DE_SOLO_DESARROLLO = ("clinical_core/", "phase6_mechanisms/", "candidate_lab/")

#: Las rutas que **demostradamente** no afectan ninguna guarda. Nada entra aquí sin medirlo, y el mandato de cierre
#: del 2026-12-31 mandó **retirar** las que se demostró que sí la afectan. Hoy está **vacía**: las dos que tenía
#: movían una guarda, medido tocándolas una por una, y no quedó ninguna ruta que se haya demostrado inocua.
#:
#: Que esté vacía no significa que todo pida todo: el selector sigue teniendo clases de ruta que **no** piden el
#: bloque caro (un arnés `test_` nuevo, un documento de `docs/` que no es generado), pero lo hacen por una regla
#: medida y con su razón escrita, no por una lista de excepciones por nombre.
INOCUAS: tuple = ()

#: Lo que se retiró de `INOCUAS`, con la guarda que cada una mueve y cómo se midió. Es la evidencia de `TD-867`, y
#: se conserva para que nadie la devuelva a la lista sin volver a medir.
RETIRADAS_DE_INOCUAS = {
    "docs/REGISTRO_DEUDA_TECNICA.md": {
        "guarda_que_mueve": ("test_decision_reconciliation_successor.py::"
                             "test_g1_el_documento_publicado_es_el_que_produce_el_generador"),
        "por_que": ("`test_decision_reconciliation_successor_analysis.render_sucesor()` cuenta sus encabezados de "
                    "deuda y los publica, y el documento se compara byte a byte con el generador"),
        "como_se_midio": ("se le anadio un encabezado de deuda, se regenero el documento y la guarda quedo roja; "
                          "al restaurar el archivo volvio a verde"),
    },
    "docs/REGISTRO_UNICO_DECISIONES_PENDIENTES.md": {
        "guarda_que_mueve": ("test_decision_reconciliation_successor.py::"
                             "test_g1_el_documento_publicado_es_el_que_produce_el_generador"),
        "por_que": "el mismo generador publica su numero de entradas",
        "como_se_midio": "se le anadio una fila, se regenero el documento y la guarda quedo rota; se restauro",
    },
}

#: Los documentos que un generador produce: tocarlos a mano rompe su guarda. **Medido**, no supuesto, y leído de
#: `test_derived_documents_analysis`, que lo descubre por AST sobre el árbol entero: eran cuatro declarados aquí y
#: son **dieciocho** en el árbol. No se duplica el censo; se lee.
GENERADOS = {documento: dato["genera"] for documento, dato in dd.GENERADOS.items()}

#: Dónde vive la guarda byte a byte de cada documento generado. Es una **adición**: un documento generado pide el
#: bloque que contiene su propia guarda, y además `BLOQUE_CENSO` **sólo si** es un indicador dinámico que mide el
#: árbol —medido con la sonda de crecimiento, no supuesto—. Antes se pedía `BLOQUE_CENSO` para todos y ése era el
#: engaño: ese bloque corre un solo archivo, así que para quince de los dieciocho no corría nada.
GUARDA_DE = {documento: dato["bloque"] for documento, dato in dd.GENERADOS.items()}

#: Los documentos que el crecimiento del árbol mueve, medido: por eso **éstos** sí piden el bloque del censo.
MUEVE_EL_CENSO = tuple(sorted(dd.CRECIMIENTO_MEDIDO["un_modulo_raiz_nuevo_mueve"]))

#: Los documentos que una FIJACIÓN DE TEXTO mueve, medido con la sonda honesta de `TD-1952` y no supuesto: son los
#: dos cuyos generadores leen las fijaciones. Se leen del censo, no se escriben aquí.
DOCUMENTOS_QUE_MUEVE_UNA_FIJACION = tuple(sorted(dd.FIJACION_MEDIDA["un_arnes_que_fija_un_literal_mueve"]))

RAZON_MODULO_RAIZ = "anade o quita un modulo raiz: mueve el censo de 369"
RAZON_GENERADO = "es un documento generado: se compara byte a byte con su generador"
RAZON_GUARDA_PROPIA = "su guarda byte a byte vive en este bloque, no en el caro"
RAZON_NUCLEO = "toca el nucleo o el lector: mueve el grafo y el linaje"
#: FD-A7-02: el cambio puede romper el aislamiento entre la aplicación y un paquete de sólo desarrollo.
RAZON_AISLAMIENTO = "puede mover el aislamiento entre la aplicacion y un paquete de solo desarrollo"
RAZON_APP = "toca la aplicacion: puede mover el grafo de integracion"
RAZON_DESCONOCIDA = "no se pudo clasificar: falla cerrado y se corre todo"
#: Las cinco clases que el mandato de cierre del 2026-12-31 nombra por su nombre: «adaptadores · registro de deuda
#: técnica · registro único de decisiones · generadores de documentos · matrices de integración». Cada una tiene su
#: razón, porque la razón es lo que permite afinar el mapa más tarde sin adivinar.
RAZON_ADAPTADOR = "toca un adaptador: mueve un documento generado que lo lee"
RAZON_GENERADOR = "es el generador de un documento publicado: su documento queda desincronizado"
RAZON_REGISTRO_LEIDO = "un generador lee este registro y publica su conteo"
RAZON_MATRIZ = "es una matriz de integracion generada: se compara byte a byte con su generador"
RAZON_MUEVE_EL_CENSO = "mide el arbol entero: crece con cualquier modulo raiz nuevo, de la linea que sea"
#: `TD-1952`: la razón que faltaba. Un arnés que nombra el archivo de un módulo de la aplicación y comprueba un
#: literal de ocho caracteres o más de dentro de él crea una FIJACIÓN DE TEXTO sobre la función donde ese literal
#: aparece. Antes, cualquier ruta `test_*` salía del selector por `continue` sin pedir nada, porque la sonda de
#: crecimiento había medido que «un módulo `test_*` nuevo no mueve ningún documento»: cierto para la sonda, que no
#: abre nada ni comprueba nada, y falso para los arneses que de verdad se escriben.
RAZON_FIJACION = "fija el texto de un modulo de la aplicacion: mueve un documento generado que cuenta fijaciones"
#: `TD-1951`: un documento de `docs/` que **no** es generado también salía por `continue`. Si su cifra se rederiva en
#: una prueba, tocarlo exige correr esa prueba, porque nada más compara las dos.
RAZON_CIFRA_EN_UNA_PRUEBA = "publica una cifra que una prueba rederiva, y no tiene generador que lo sincronice"
#: `TD-850` y `TD-864`: la razón del sexto bloque.
RAZON_LECTOR = "declara o consume un lector del laboratorio: hay que comprobarlo dentro de una sesion real"
RAZON_PANTALLA_DEL_REGISTRO = "dibuja o almacena el registro determinista: su lectura en pantalla se mide aparte"

#: Dónde vive un lector o un escritor que el sexto bloque comprueba. **Medido**, no supuesto: son las rutas que el
#: censo de lectores recorre (`test_real_session_integration_analysis.CONSUMERS`), las que publican lo que ese censo
#: pide por nombre, y las dos pantallas donde el valor tiene que aparecer. Cada una está en la lista porque tocarla
#: puede mover uno de los siete eslabones, y eso se comprueba en las dos direcciones.
RUTAS_DE_LECTORES = (
    "candidate_lab/",                 # el consumidor: pide los lectores por nombre a la sombra
    "runtime_shadow.py",              # el publicador: ahi viven los testigos que el consumidor pide
    "runtime_shadow_families.py",     # la frontera del punto del adaptador, y el efecto del control de la fuente
    "runtime_tone_support.py",        # el escritor de norepinefrina y el soporte vasoconstrictor comun
    "runtime_authority_pair.py",      # la autoridad por minuto: la septima comprobacion
    "runtime_pressure_snapshot.py",   # la instantanea que esa autoridad ejecuta
)
#: Y las rutas del registro determinista, cuya **lectura en pantalla** y cuya **escritura** son dos de las siete.
RUTAS_DEL_REGISTRO = ("clinical_trace.py", "clinical_trace_view.py", "clinical_trace_store.py")


def _es_ruta_de_lector(ruta: str) -> bool:
    """Si tocar `ruta` puede mover uno de los siete eslabones de un lector o escritor del laboratorio."""
    return any(ruta == entrada or (entrada.endswith("/") and ruta.startswith(entrada))
               for entrada in RUTAS_DE_LECTORES)


def _es_modulo_raiz(ruta: str) -> bool:
    return ruta.endswith(".py") and "/" not in ruta and not ruta.startswith("test_")


def _es_adaptador(ruta: str) -> bool:
    """Si la ruta es el registro de adaptadores o declara uno. Medido sobre el árbol por `RUTAS_DE_ADAPTADORES`."""
    return ruta in dd.RUTAS_DE_ADAPTADORES or any(ruta.startswith(prefijo) for prefijo in dd.RUTAS_DE_ADAPTADORES
                                                  if prefijo.endswith("/"))


def clase_del_mandato(ruta: str) -> tuple:
    """A cuál de las cinco clases del mandato pertenece `ruta`. Puede ser a varias: una matriz de integración es
    además un documento generado, y eso se dice en vez de elegirse."""
    clases = []
    if _es_adaptador(ruta):
        clases.append(dd.CLASE_ADAPTADORES)
    if ruta == "docs/REGISTRO_DEUDA_TECNICA.md":
        clases.append(dd.CLASE_DEUDA)
    if ruta == "docs/REGISTRO_UNICO_DECISIONES_PENDIENTES.md":
        clases.append(dd.CLASE_DECISIONES)
    if dd.generador_de(ruta):
        clases.append(dd.CLASE_GENERADORES)
    if ruta in dd.RUTAS_DE_MATRICES:
        clases.append(dd.CLASE_MATRICES)
    return tuple(clases)


def bloques_para(rutas, nuevas=()) -> dict:
    """Qué bloques exige un conjunto de rutas cambiadas, con la razón de cada uno.

    `nuevas` son las rutas que el cambio **añade** o **borra**: sólo ésas pueden mover el censo. Una edición de un
    módulo raíz que ya existía no lo mueve, y por eso no obliga al bloque caro por sí sola.
    """
    exige = {}
    nuevas = set(nuevas)

    def pedir(bloque, razon):
        exige.setdefault(bloque, []).append(razon)

    for ruta in rutas:
        if ruta in INOCUAS:
            continue
        if ruta in GENERADOS:
            pedir(GUARDA_DE[ruta], f"{ruta}: {RAZON_GENERADO}")
            if ruta in MUEVE_EL_CENSO:
                pedir(BLOQUE_CENSO, f"{ruta}: {RAZON_MUEVE_EL_CENSO}")
            if ruta in dd.RUTAS_DE_MATRICES:
                pedir(GUARDA_DE[ruta], f"{ruta}: {RAZON_MATRIZ}")
            continue
        if ruta in nuevas and _es_modulo_raiz(ruta):
            pedir(BLOQUE_CENSO, f"{ruta}: {RAZON_MODULO_RAIZ}")
            continue
        if ruta.startswith("clinical_core/") or ruta in ("family_parser.py", "active_order_context.py"):
            pedir(BLOQUE_CENSO, f"{ruta}: {RAZON_NUCLEO}")
            pedir(BLOQUE_AISLAMIENTO, f"{ruta}: {RAZON_AISLAMIENTO}")
            continue
        if ruta.endswith(".py") and "/" not in ruta:
            if ruta.startswith("test_"):
                continue
            pedir(BLOQUE_CENSO, f"{ruta}: {RAZON_APP}")
            continue
        if ruta.startswith("docs/") or ruta.startswith("faculty_review_kit/"):
            continue
        pedir(BLOQUE_CENSO, f"{ruta}: {RAZON_DESCONOCIDA}")
        pedir(BLOQUE_CURRICULAR, f"{ruta}: {RAZON_DESCONOCIDA}")
        pedir(BLOQUE_AISLAMIENTO, f"{ruta}: {RAZON_DESCONOCIDA}")
        pedir(BLOQUE_DOCUMENTOS, f"{ruta}: {RAZON_DESCONOCIDA}")
        pedir(BLOQUE_LECTORES, f"{ruta}: {RAZON_DESCONOCIDA}")

    # Las cinco clases del mandato de cierre: cada una pide la guarda de **los documentos que alimenta**, medidos
    # por el cierre de importaciones del generador o por la lectura declarada. Son adiciones, nunca restas, y por
    # eso van fuera de la cadena de `continue`: un archivo puede ser a la vez módulo raíz y generador.
    for ruta in rutas:
        if ruta in INOCUAS:
            continue
        razon = None
        if _es_adaptador(ruta):
            razon = RAZON_ADAPTADOR
        elif ruta in dd.LEIDOS_POR:
            razon = RAZON_REGISTRO_LEIDO
        elif dd.generador_de(ruta):
            razon = RAZON_GENERADOR
        if razon is None:
            continue
        for documento in dd.documentos_que_alimenta(ruta):
            pedir(GUARDA_DE[documento], f"{ruta} -> {documento}: {razon}")
            if documento in MUEVE_EL_CENSO:
                pedir(BLOQUE_CENSO, f"{ruta} -> {documento}: {RAZON_MUEVE_EL_CENSO}")

    # `TD-1952`: un arnés que fija el texto de un módulo de la aplicación. Es una ADICION y va fuera de la cadena de
    # `continue`, porque la cadena deja salir a cualquier `test_*` sin pedir nada. Los documentos que una fijación
    # mueve están MEDIDOS con una sonda que sí fija (`dd.fijacion_de_un_arnes_nuevo`), no supuestos.
    for ruta in rutas:
        if ruta in INOCUAS or not dd.fija_literales(ruta)["fija"]:
            continue
        for documento in DOCUMENTOS_QUE_MUEVE_UNA_FIJACION:
            pedir(GUARDA_DE[documento], f"{ruta} -> {documento}: {RAZON_FIJACION}")
            if documento in MUEVE_EL_CENSO:
                pedir(BLOQUE_CENSO, f"{ruta} -> {documento}: {RAZON_MUEVE_EL_CENSO}")

    # `TD-1951`: un documento publicado cuya cifra vive en una aserción, y el archivo donde esa cifra está escrita.
    for ruta in rutas:
        if ruta in INOCUAS:
            continue
        if (ruta not in dd.MEDIDOS_EN_UNA_PRUEBA
                and ruta not in {d["fijada_en"].split("::")[0] for d in dd.MEDIDOS_EN_UNA_PRUEBA.values()}):
            continue
        pedir(BLOQUE_DOCUMENTOS, f"{ruta}: {RAZON_CIFRA_EN_UNA_PRUEBA}")

    # El sexto bloque: el censo de lectores y las siete comprobaciones en una sesion real. Es una ADICION, como
    # las cinco clases del mandato de cierre, y por eso va fuera de la cadena de `continue`.
    for ruta in rutas:
        if ruta in INOCUAS:
            continue
        if _es_ruta_de_lector(ruta):
            pedir(BLOQUE_LECTORES, f"{ruta}: {RAZON_LECTOR}")
        elif ruta in RUTAS_DEL_REGISTRO:
            pedir(BLOQUE_LECTORES, f"{ruta}: {RAZON_PANTALLA_DEL_REGISTRO}")

    for ruta in rutas:
        if ruta.startswith(PAQUETES_DE_SOLO_DESARROLLO) or (ruta.endswith(".py") and "/" not in ruta
                                                            and not ruta.startswith("test_")):
            pedir(BLOQUE_AISLAMIENTO, f"{ruta}: {RAZON_AISLAMIENTO}")

    for ruta in rutas:
        if (ruta.startswith("curricular_") or ruta.startswith("clinical_trace")
                or ruta in ("curriculum_runtime.py", "curricular_view.py", "curricular_sources.py")):
            pedir(BLOQUE_CURRICULAR, f"{ruta}: toca la cadena curricular o el Management Trace")

    # Las regresiones son baratas y siempre obligatorias antes de publicar: no se negocian.
    pedir(BLOQUE_REGRESIONES, "siempre antes de publicar")
    return {b: tuple(exige[b]) for b in BLOQUES if b in exige}


def documentos_afectados(rutas, nuevas=()) -> tuple:
    """Los documentos derivados que estas rutas pueden desincronizar. Es lo que hay que **regenerar** después.

    `TD-867` pedía automatizar la regeneración: lo primero que hacía falta para eso era que algo supiera **qué** hay
    que regenerar. Una medición sellada nunca entra: regenerarla sería reescribir un registro.
    """
    salida = set()
    for ruta in rutas:
        for documento in ((ruta,) if ruta in GENERADOS else dd.documentos_que_alimenta(ruta)):
            if dd.GENERADOS[documento]["clase"] != dd.MEDICION_SELLADA:
                salida.add(documento)
    if any(_es_modulo_raiz(ruta) and ruta in set(nuevas) for ruta in rutas):
        # Un módulo raíz nuevo mueve los indicadores dinámicos que miden el árbol, de la línea que sea: medido con
        # la sonda de crecimiento, no supuesto.
        salida |= set(MUEVE_EL_CENSO)
    return tuple(sorted(salida))


def ordenes(rutas, nuevas=()) -> tuple:
    """Los comandos concretos que hay que correr, en orden, para los bloques que el selector pide.

    Si el cambio puede desincronizar un documento derivado, la **regeneración** va primero: comprobar antes de
    regenerar sólo sirve para ver roja una guarda que ya se sabe que hay que poner verde.
    """
    pedidos = bloques_para(rutas, nuevas)
    salida = []
    if documentos_afectados(rutas, nuevas):
        salida.append(dd.REGENERACION)
    for bloque in BLOQUES:
        if bloque not in pedidos:
            continue
        archivos = CONTENIDO[bloque]
        if bloque == BLOQUE_REGRESIONES:
            salida.append("python3.11 run_regressions.py")
        else:
            salida.append("python3.11 -m pytest -q -p no:cacheprovider " + " ".join(archivos))
    return tuple(salida)


#: Los casos reales de esta jornada con los que se comprueba que el selector no se equivoca. Material medido, no
#: inventado: cada entrada es un cambio que ocurrió y se sabe si rompió una guarda o no.
CASOS_REALES = (
    # 2027-01-02: el caso que destapo el hueco del bloque de aislamiento. El paquete `laboratory_route` lee la
    # region del laboratorio a proposito; el selector pedia el bloque de aislamiento y el bloque no corria la
    # guarda que ese paquete rompe, de modo que la guarda se publico en rojo. No pide el censo: el paquete es de
    # solo desarrollo y no mueve el censo de modulos raiz, medido.
    {"nombre": "2027-01-02: un paquete nuevo que lee la region del laboratorio",
     "rutas": ("laboratory_route/__init__.py", "test_gi_laboratory_route.py"),
     "nuevas": ("laboratory_route/__init__.py",), "rompio_la_guarda": True,
     "guarda_que_rompio": "test_laboratory_write_site.py", "pide_el_censo": False,
     "pide_aislamiento": True},
    {"nombre": "TD-548: se anade un modulo raiz nuevo", "rutas": ("lactate_candidate.py",),
     "nuevas": ("lactate_candidate.py",), "rompio_la_guarda": True,
     "guarda_que_rompio": "test_integration_cost.py"},
    # `pide_el_censo: False`: medido con la sonda de crecimiento, este documento NO se mueve con el arbol, asi que
    # pedir el bloque caro por el era gastar 80 s sin correr su guarda. Lo que hay que correr es su guarda.
    {"nombre": "TD-549: se anexa texto a mano a un documento generado",
     "rutas": ("docs/PHASE4_FAMILY_PRIORITIES.md",), "nuevas": (), "rompio_la_guarda": True,
     "guarda_que_rompio": "test_phase4_family_priorities.py", "pide_el_censo": False},
    {"nombre": "TD-549: se cambia el registro de adaptadores", "rutas": ("runtime_shadow_families.py",),
     "nuevas": (), "rompio_la_guarda": True,
     "guarda_que_rompio": "test_phase4_family_priorities.py"},
    {"nombre": "TD-550: solo se repunta un censo en dos pruebas",
     "rutas": ("test_coord_d1.py", "test_single_source_rules_analysis.py"), "nuevas": (),
     "rompio_la_guarda": False, "guarda_que_rompio": None},
    # 2026-12-31, `TD-867`: este caso estaba etiquetado `rompio_la_guarda: False` y la etiqueta era FALSA. Medido
    # —añadiendo un encabezado al registro de deuda y regenerando el documento sucesor—, tocar
    # `docs/REGISTRO_DEUDA_TECNICA.md` SÍ rompe una guarda. La etiqueta venía de que la ruta estaba en `INOCUAS`, de
    # modo que el caso real confirmaba al selector en vez de medirlo: ése es exactamente el defecto que `TD-867`
    # describe. El caso se queda, con su verdad medida, porque es la evidencia de que pasó.
    {"nombre": "TD-551/TD-867: arneses test_ y la deuda, que SI rompe una guarda",
     "rutas": ("test_consciousness_channels.py", "test_consciousness_channels_analysis.py",
               "docs/REGISTRO_DEUDA_TECNICA.md"),
     "nuevas": ("test_consciousness_channels.py", "test_consciousness_channels_analysis.py"),
     "rompio_la_guarda": True, "guarda_que_rompio": "test_decision_reconciliation_successor.py",
     "pide_el_censo": False},
    # FD-A7-02: los dos casos con los que se mide el cuarto bloque. Material real: `TD-574` fue una capa de sólo
    # desarrollo que leía el núcleo sin declararse, y la halló `test_shadow_core_isolation.py`, que ningún bloque
    # obligatorio pedía; la apertura de la séptima enmienda toca el núcleo y sí debe pedirlo.
    {"nombre": "TD-574: una capa de solo desarrollo leia el nucleo", "rutas": ("phase6_mechanisms/consciousness.py",),
     "nuevas": (), "rompio_la_guarda": True, "pide_aislamiento": True,
     "guarda_que_rompio": "test_shadow_core_isolation.py"},
    {"nombre": "FD-A7-01: la apertura de la septima enmienda toca el nucleo",
     "rutas": ("clinical_core/amendment_7.py", "clinical_core/derived.py", "runtime_shadow.py"),
     "nuevas": ("clinical_core/amendment_7.py",), "rompio_la_guarda": True, "pide_aislamiento": True,
     "guarda_que_rompio": "test_shadow_core_isolation.py"},
    # 2026-12-31, `TD-866`: el caso que el mandato de cierre nombra, medido esta jornada. Tocar el generador de un
    # documento publicado desincroniza su documento, y la guarda no estaba en ningun bloque obligatorio.
    {"nombre": "TD-866/cierre: se cambia el generador de un documento publicado",
     "rutas": ("test_family_priorities_analysis.py",), "nuevas": (), "rompio_la_guarda": True,
     "guarda_que_rompio": "test_phase4_family_priorities.py", "pide_el_censo": False},
)


def isolation_block_problems() -> list:
    """Qué está mal en el cuarto bloque, medido: sus archivos, cuándo se pide y cuándo NO.

    Devuelve una lista vacía cuando el bloque está bien declarado. La comprobación de «cuándo NO» importa tanto como
    la de «cuándo sí»: un bloque que se pidiera siempre no distinguiría nada y haría más caro cada cambio documental.
    """
    import pathlib

    problemas = []
    raiz = pathlib.Path(__file__).resolve().parent
    for archivo in CONTENIDO[BLOQUE_AISLAMIENTO]:
        if not (raiz / archivo).exists():
            problemas.append(f"{archivo}: el bloque de aislamiento nombra un archivo que no existe")

    for caso in CASOS_REALES:
        if "pide_aislamiento" not in caso:
            continue
        pedido = BLOQUE_AISLAMIENTO in bloques_para(tuple(caso["rutas"]), tuple(caso["nuevas"]))
        if pedido is not caso["pide_aislamiento"]:
            problemas.append(f"{caso['nombre']}: el selector {'no ' if caso['pide_aislamiento'] else ''}pide el "
                             f"bloque de aislamiento y debería ser lo contrario")

    for rutas, nuevas in ((("docs/X.md",), ()), (("test_a.py", "test_a_analysis.py"), ("test_a.py",))):
        if BLOQUE_AISLAMIENTO in bloques_para(rutas, nuevas):
            problemas.append(f"{rutas}: el aislamiento se pide donde no puede romperse")
    return problemas


# == el selector ANTERIOR, congelado, para medir las dos direcciones ==============================================
#: Lo que el selector pedía **antes** del mandato de cierre del 2026-12-31, copiado tal cual de la cabeza
#: `df689769`. No se usa para decidir nada: existe para que los controles positivos puedan medir **las dos**
#: direcciones —que el selector de hoy pide la guarda y que el de ayer no la pedía— en vez de declararlo.
#:
#: Su `INOCUAS` y su `GENERADOS` son los de entonces, escritos aquí, porque los de arriba ya cambiaron.
INOCUAS_ANTERIOR = ("docs/REGISTRO_DEUDA_TECNICA.md", "docs/REGISTRO_UNICO_DECISIONES_PENDIENTES.md")
GENERADOS_ANTERIOR = ("docs/PHASE3_INTEGRATION_COST.md", "docs/PHASE4_FAMILY_PRIORITIES.md",
                      "docs/PHASE10_RECONCILIACION_REGISTRO_UNICO.md",
                      "docs/PHASE12_RECONCILIACION_SUCESORA.md")
GUARDA_DE_ANTERIOR = {"docs/PHASE10_RECONCILIACION_REGISTRO_UNICO.md": BLOQUE_CURRICULAR,
                      "docs/PHASE12_RECONCILIACION_SUCESORA.md": BLOQUE_CURRICULAR}
BLOQUES_ANTERIOR = (BLOQUE_CENSO, BLOQUE_CURRICULAR, BLOQUE_AISLAMIENTO, BLOQUE_REGRESIONES)


def bloques_para_anterior(rutas, nuevas=()) -> dict:
    """El selector de la cabeza `df689769`, congelado. **No** se usa para decidir: sólo para medir el contraste."""
    exige: dict = {}
    nuevas = set(nuevas)

    def pedir(bloque, razon):
        exige.setdefault(bloque, []).append(razon)

    for ruta in rutas:
        if ruta in INOCUAS_ANTERIOR:
            continue
        if ruta in GENERADOS_ANTERIOR:
            pedir(BLOQUE_CENSO, f"{ruta}: {RAZON_GENERADO}")
            if ruta in GUARDA_DE_ANTERIOR:
                pedir(GUARDA_DE_ANTERIOR[ruta], f"{ruta}: {RAZON_GUARDA_PROPIA}")
            continue
        if ruta in nuevas and _es_modulo_raiz(ruta):
            pedir(BLOQUE_CENSO, f"{ruta}: {RAZON_MODULO_RAIZ}")
            continue
        if ruta.startswith("clinical_core/") or ruta in ("family_parser.py", "active_order_context.py"):
            pedir(BLOQUE_CENSO, f"{ruta}: {RAZON_NUCLEO}")
            pedir(BLOQUE_AISLAMIENTO, f"{ruta}: {RAZON_AISLAMIENTO}")
            continue
        if ruta.endswith(".py") and "/" not in ruta:
            if ruta.startswith("test_"):
                continue
            pedir(BLOQUE_CENSO, f"{ruta}: {RAZON_APP}")
            continue
        if ruta.startswith("docs/") or ruta.startswith("faculty_review_kit/"):
            continue
        pedir(BLOQUE_CENSO, f"{ruta}: {RAZON_DESCONOCIDA}")
        pedir(BLOQUE_CURRICULAR, f"{ruta}: {RAZON_DESCONOCIDA}")
        pedir(BLOQUE_AISLAMIENTO, f"{ruta}: {RAZON_DESCONOCIDA}")

    # El sexto bloque: el censo de lectores y las siete comprobaciones en una sesion real. Es una ADICION, como
    # las cinco clases del mandato de cierre, y por eso va fuera de la cadena de `continue`.
    for ruta in rutas:
        if ruta in INOCUAS:
            continue
        if _es_ruta_de_lector(ruta):
            pedir(BLOQUE_LECTORES, f"{ruta}: {RAZON_LECTOR}")
        elif ruta in RUTAS_DEL_REGISTRO:
            pedir(BLOQUE_LECTORES, f"{ruta}: {RAZON_PANTALLA_DEL_REGISTRO}")

    for ruta in rutas:
        if ruta.startswith(PAQUETES_DE_SOLO_DESARROLLO) or (ruta.endswith(".py") and "/" not in ruta
                                                            and not ruta.startswith("test_")):
            pedir(BLOQUE_AISLAMIENTO, f"{ruta}: {RAZON_AISLAMIENTO}")

    for ruta in rutas:
        if (ruta.startswith("curricular_") or ruta.startswith("clinical_trace")
                or ruta in ("curriculum_runtime.py", "curricular_view.py", "curricular_sources.py")):
            pedir(BLOQUE_CURRICULAR, f"{ruta}: toca la cadena curricular o el Management Trace")

    pedir(BLOQUE_REGRESIONES, "siempre antes de publicar")
    return {b: tuple(exige[b]) for b in BLOQUES_ANTERIOR if b in exige}


# == los cinco controles positivos: una ruta por clase, con la guarda que hoy se pide y ayer no ====================
#: Un control por cada una de las cinco clases que el mandato nombra. Cada entrada dice la ruta, la guarda que el
#: selector de hoy pide por ella y **el archivo** donde esa guarda vive, para que el arnés lo compruebe sobre el
#: árbol y no sobre una etiqueta. `ayer_no_la_pedia` se **mide**, no se declara: el arnés corre el selector
#: congelado y comprueba que ese archivo no estaba en lo que pedía.
CONTROLES_POSITIVOS = (
    {"clase": dd.CLASE_ADAPTADORES, "ruta": "runtime_shadow_families.py",
     "guarda": "test_phase4_family_priorities.py",
     "por_que": ("`TD-549` y `TD-866`: registrar un adaptador mueve `docs/PHASE4_FAMILY_PRIORITIES.md`, y nada "
                 "pedia su guarda")},
    {"clase": dd.CLASE_DEUDA, "ruta": "docs/REGISTRO_DEUDA_TECNICA.md",
     "guarda": "test_decision_reconciliation_successor.py",
     "por_que": "`TD-867`: anadir una entrada de deuda rompe la guarda del documento sucesor"},
    {"clase": dd.CLASE_DECISIONES, "ruta": "docs/REGISTRO_UNICO_DECISIONES_PENDIENTES.md",
     "guarda": "test_decision_reconciliation_successor.py",
     "por_que": "`TD-867`: el mismo generador publica su numero de entradas"},
    {"clase": dd.CLASE_GENERADORES, "ruta": "test_family_priorities_analysis.py",
     "guarda": "test_phase4_family_priorities.py",
     "por_que": "cambiar el generador desincroniza su documento, y su guarda no estaba en ningun bloque"},
    {"clase": dd.CLASE_MATRICES, "ruta": "docs/PHASE12_GI_EFFECTIVE_MATRIX.md",
     "guarda": "test_phase12_gi_matrix.py",
     "por_que": "una matriz de integracion generada: tocarla a mano rompe su comparacion byte a byte"},
)


def archivos_que_pide(rutas, nuevas=(), *, selector=None) -> set:
    """Los **archivos** que un selector haría correr por estas rutas. Es lo que un control positivo compara."""
    pedido = (selector or bloques_para)(rutas, nuevas)
    return {archivo for bloque in pedido for archivo in CONTENIDO.get(bloque, ())}


def muerde(control) -> dict:
    """Mide las dos direcciones de un control positivo: hoy pide la guarda, el selector congelado no la pedía."""
    rutas = (control["ruta"],)
    return {"clase": control["clase"], "ruta": control["ruta"], "guarda": control["guarda"],
            "hoy_la_pide": control["guarda"] in archivos_que_pide(rutas),
            "ayer_la_pedia": control["guarda"] in archivos_que_pide(rutas, selector=bloques_para_anterior)}
