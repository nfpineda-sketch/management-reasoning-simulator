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

BLOQUES = (BLOQUE_CENSO, BLOQUE_CURRICULAR, BLOQUE_AISLAMIENTO, BLOQUE_REGRESIONES)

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
                        # FD-CURR10 (punto 9): la reconciliación del registro único, cuya guarda compara el
                        # documento generado byte a byte con su generador. Por eso `GUARDA_DE` lo manda aquí.
                        "test_decision_reconciliation.py",
                        # Apartado 1 del mandato del 2026-12-30: la reconciliación **sucesora**, que cubre también
                        # las deudas técnicas que el mandato nombra. Su guarda compara su documento generado byte a
                        # byte con su generador y reconstruye el documento del antecesor, así que va en el mismo
                        # bloque que la del antecesor.
                        "test_decision_reconciliation_successor.py"),
    BLOQUE_AISLAMIENTO: ("test_shadow_core_isolation.py", "test_phase3_site_isolation.py"),
    BLOQUE_REGRESIONES: ("run_regressions.py",),
}

#: Los prefijos de los paquetes de sólo desarrollo cuyo aislamiento vigilan esas guardas. Medidos sobre el árbol, no
#: supuestos: son los paquetes que la aplicación NO debe alcanzar y cuyo cruce con el núcleo está declarado.
PAQUETES_DE_SOLO_DESARROLLO = ("clinical_core/", "phase6_mechanisms/")

#: Las rutas que **demostradamente** no afectan ninguna guarda. Nada más entra aquí sin medirlo.
#: Un documento generado NO está aquí: `docs/PHASE3_INTEGRATION_COST.md` y `docs/PHASE4_FAMILY_PRIORITIES.md` se
#: comparan byte a byte con su generador, así que tocarlos a mano es exactamente lo que rompió las dos guardas.
INOCUAS = ("docs/REGISTRO_DEUDA_TECNICA.md", "docs/REGISTRO_UNICO_DECISIONES_PENDIENTES.md")

#: Los documentos que un generador produce: tocarlos a mano rompe su guarda. Medido, no supuesto.
GENERADOS = {
    "docs/PHASE3_INTEGRATION_COST.md": "test_integration_cost_analysis.render_all",
    "docs/PHASE4_FAMILY_PRIORITIES.md": "test_family_priorities_analysis.render_all",
    "docs/PHASE10_RECONCILIACION_REGISTRO_UNICO.md": "test_decision_reconciliation_analysis.render",
    "docs/PHASE12_RECONCILIACION_SUCESORA.md": "test_decision_reconciliation_successor_analysis.render_sucesor",
}

#: Dónde vive la guarda byte a byte de un documento generado, cuando NO es el bloque caro. Es una adición, nunca una
#: resta: un documento generado sigue pidiendo `BLOQUE_CENSO` —ahí está la guarda de los dos primeros— y además pide
#: el bloque que de verdad contiene la suya. Sin esto, tocar a mano el tercero correría 80 segundos del bloque caro
#: y **no** correría la prueba que lo habría cazado.
GUARDA_DE = {
    "docs/PHASE10_RECONCILIACION_REGISTRO_UNICO.md": BLOQUE_CURRICULAR,
    "docs/PHASE12_RECONCILIACION_SUCESORA.md": BLOQUE_CURRICULAR,
}

RAZON_MODULO_RAIZ = "anade o quita un modulo raiz: mueve el censo de 369"
RAZON_GENERADO = "es un documento generado: se compara byte a byte con su generador"
RAZON_GUARDA_PROPIA = "su guarda byte a byte vive en este bloque, no en el caro"
RAZON_NUCLEO = "toca el nucleo o el lector: mueve el grafo y el linaje"
#: FD-A7-02: el cambio puede romper el aislamiento entre la aplicación y un paquete de sólo desarrollo.
RAZON_AISLAMIENTO = "puede mover el aislamiento entre la aplicacion y un paquete de solo desarrollo"
RAZON_APP = "toca la aplicacion: puede mover el grafo de integracion"
RAZON_DESCONOCIDA = "no se pudo clasificar: falla cerrado y se corre todo"


def _es_modulo_raiz(ruta: str) -> bool:
    return ruta.endswith(".py") and "/" not in ruta and not ruta.startswith("test_")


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
            pedir(BLOQUE_CENSO, f"{ruta}: {RAZON_GENERADO}")
            if ruta in GUARDA_DE:
                pedir(GUARDA_DE[ruta], f"{ruta}: {RAZON_GUARDA_PROPIA}")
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


def ordenes(rutas, nuevas=()) -> tuple:
    """Los comandos concretos que hay que correr, en orden, para los bloques que el selector pide."""
    pedidos = bloques_para(rutas, nuevas)
    salida = []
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
    {"nombre": "TD-548: se anade un modulo raiz nuevo", "rutas": ("lactate_candidate.py",),
     "nuevas": ("lactate_candidate.py",), "rompio_la_guarda": True},
    {"nombre": "TD-549: se anexa texto a mano a un documento generado",
     "rutas": ("docs/PHASE4_FAMILY_PRIORITIES.md",), "nuevas": (), "rompio_la_guarda": True},
    {"nombre": "TD-549: se cambia el registro de adaptadores", "rutas": ("runtime_shadow_families.py",),
     "nuevas": (), "rompio_la_guarda": True},
    {"nombre": "TD-550: solo se repunta un censo en dos pruebas",
     "rutas": ("test_coord_d1.py", "test_single_source_rules_analysis.py"), "nuevas": (),
     "rompio_la_guarda": False},
    {"nombre": "TD-551: solo arneses con prefijo test_ y la deuda",
     "rutas": ("test_consciousness_channels.py", "test_consciousness_channels_analysis.py",
               "docs/REGISTRO_DEUDA_TECNICA.md"),
     "nuevas": ("test_consciousness_channels.py", "test_consciousness_channels_analysis.py"),
     "rompio_la_guarda": False},
    # FD-A7-02: los dos casos con los que se mide el cuarto bloque. Material real: `TD-574` fue una capa de sólo
    # desarrollo que leía el núcleo sin declararse, y la halló `test_shadow_core_isolation.py`, que ningún bloque
    # obligatorio pedía; la apertura de la séptima enmienda toca el núcleo y sí debe pedirlo.
    {"nombre": "TD-574: una capa de solo desarrollo leia el nucleo", "rutas": ("phase6_mechanisms/consciousness.py",),
     "nuevas": (), "rompio_la_guarda": True, "pide_aislamiento": True},
    {"nombre": "FD-A7-01: la apertura de la septima enmienda toca el nucleo",
     "rutas": ("clinical_core/amendment_7.py", "clinical_core/derived.py", "runtime_shadow.py"),
     "nuevas": ("clinical_core/amendment_7.py",), "rompio_la_guarda": True, "pide_aislamiento": True},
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
