"""Los documentos derivados del repositorio: cuáles son, qué los mueve, cuáles se regeneran y cuáles se conservan.

Capa de proceso. **Sólo lectura**, salvo `regenerar` y `regenerar_todos`, que son la herramienta de regeneración y
están declaradas como tales: ninguna prueba las llama para comprobar nada.

POR QUÉ EXISTE
--------------
`TD-867` midió una contradicción: `docs/REGISTRO_DEUDA_TECNICA.md` estaba declarado entre las rutas «que
demostradamente no afectan ninguna guarda» y a la vez un documento generado **cuenta sus encabezados** y se compara
byte a byte con su generador, de modo que **añadir una entrada de deuda rompía una guarda que el mapa de bloques no
pedía**. `TD-868` midió la causa común de las seis fallas de «documento publicado desincronizado de su código»: hay
documentos generados que miden **el árbol entero**, así que envejecen con el crecimiento de cualquier línea.

Las dos tienen el mismo origen: **el repositorio no sabía qué garantías dependen de qué archivos**. El mapa de
bloques (`test_verification_blocks_analysis.py`) tenía **cuatro** documentos generados declarados; esta capa mide que
hay **dieciocho**, y como el selector saltaba en silencio cualquier ruta bajo `docs/`, tocar a mano los catorce
restantes no pedía **nada**.

LAS DOS CLASES QUE EL MANDATO MANDA SEPARAR, Y EL CRITERIO QUE LAS SEPARA
-------------------------------------------------------------------------
El criterio no es editorial: es **qué lee el generador y dónde están fijados los bytes**.

* **Medición sellada** (`MEDICION_SELLADA`): sus bytes están fijados **fuera** del propio documento —un digesto
  declarado en otro módulo, una entrada del índice de registros— y su guarda **acepta** que el generador de hoy
  produzca otra cosa, acotando la diferencia. No se regenera: una representación nueva es un **registro sucesor**
  que la nombra (`docs/PHASE3_HISTORICAL_RECORD_VERSIONING.md`, FD-RECORD-01 a FD-RECORD-04). Se **conserva**.
* **Indicador dinámico** (`INDICADOR_DINAMICO`): su entrada es **el repositorio tal como está hoy** —el censo de
  módulos, el grafo de llamadas, el estado del linaje del núcleo activo—, así que no tiene un valor fijo y **debe
  regenerarse** cuando su fuente cambia.
* **Derivado de entradas declaradas** (`DERIVADO_DE_ENTRADAS_DECLARADAS`): el resto. Su entrada es un conjunto
  declarado —casos, adaptadores, un registro— y no el árbol; se regenera cuando su generador o esas entradas
  cambian, y el selector **sí** puede saber cuándo.

Y las dos primeras se distinguen **midiendo**, no declarando:

* `crecimiento_del_arbol()` hace crecer el árbol en **un** módulo y mide qué documentos se mueven. Medido el
  2026-12-31: un módulo raíz nuevo que no es de prueba mueve **tres** de los dieciocho; un módulo `test_*` nuevo no
  mueve **ninguno**.
* La medición sellada se reconoce porque su digesto está fijado en otro sitio del árbol. Hoy hay **una**:
  `docs/PHASE10_RECONCILIACION_REGISTRO_UNICO.md`, cuyo SHA-256 vive en
  `test_decision_reconciliation_successor_analysis.ANTECESOR_SHA256`, cuya guarda acota la diferencia línea por
  línea (`test_decision_reconciliation_successor.py::test_c1` y `::test_c1b`) y a la que **regenerar sería
  reescribir un registro**.

LO QUE ESTA CAPA NO HACE
-------------------------
No introduce **ninguna tolerancia**: una comparación byte a byte sigue siendo byte a byte y una desincronización se
ve entera. No decide qué documento debe existir, no toca fisiología, autoridad, el lector, `clinical_core/`,
`validation/`, los baselines ni ningún registro sellado, y no usa IA.
"""
from __future__ import annotations

import ast
import functools
import hashlib
import importlib
import io
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tarfile
import tempfile

RAIZ = pathlib.Path(__file__).resolve().parent

# == las tres clases ===============================================================================================
#: Sus bytes están fijados fuera del documento: se CONSERVA, y una corrección es un registro sucesor.
MEDICION_SELLADA = "MEDICION_SELLADA"
#: Su entrada es el repositorio tal como está hoy: se REGENERA cuando su fuente cambia.
INDICADOR_DINAMICO = "INDICADOR_DINAMICO"
#: Su entrada es un conjunto declarado: se regenera cuando su generador o ese conjunto cambian.
DERIVADO_DE_ENTRADAS_DECLARADAS = "DERIVADO_DE_ENTRADAS_DECLARADAS"
CLASES = (MEDICION_SELLADA, INDICADOR_DINAMICO, DERIVADO_DE_ENTRADAS_DECLARADAS)

#: Qué lee un indicador dinámico, dicho con el nombre de lo que lee.
EL_ARBOL = "el arbol de modulos del repositorio, de la linea que sea"
EL_LINAJE = "el estado de certificacion del nucleo comun vivo"

# == el censo de documentos generados ==============================================================================
#: Cada documento publicado que una prueba compara **byte a byte** con un generador. Medido, no supuesto:
#: `guardas_descubiertas()` lo descubre por AST sobre el árbol, y el arnés exige que el descubrimiento y este mapa
#: digan lo mismo, de modo que un documento generado nuevo rompe una prueba en vez de pasar inadvertido.
#:
#: `genera` es `módulo.función`; `raiz` dice si la función recibe la raíz del árbol; `guarda` es el archivo y la
#: prueba donde vive la comparación byte a byte; `bloque` es el bloque obligatorio que la contiene.
GENERADOS = {
    "docs/PHASE3_INTEGRATION_COST.md": {
        "genera": "test_integration_cost_analysis.render_all", "raiz": True,
        "guarda": "test_integration_cost.py::test_k1_el_documento_es_byte_por_byte_lo_que_la_medida_produce",
        "bloque": "censo_y_grafo", "clase": INDICADOR_DINAMICO, "fuente": EL_ARBOL,
        "por_que": "mide el censo de modulos raiz y el grafo de llamadas del arbol entero",
    },
    "docs/PHASE12_GI_EFFECTIVE_MATRIX.md": {
        "genera": "test_phase12_gi_matrix_analysis.render", "raiz": False,
        "guarda": "test_phase12_gi_matrix.py::test_h1_el_documento_publicado_es_exactamente_el_generado",
        "bloque": "documentos_generados", "clase": INDICADOR_DINAMICO, "fuente": EL_ARBOL,
        "por_que": "recorre los modulos raiz del arbol para medir el alcance de la matriz",
    },
    "docs/PHASE3_PHYSIOLOGY_PROVENANCE.md": {
        "genera": "test_physiology_provenance.render_all", "raiz": False,
        "guarda": "test_phase3_physiology_provenance.py::test_e1_the_published_document_is_exactly_what_the_code_generates",
        "bloque": "documentos_generados", "clase": INDICADOR_DINAMICO, "fuente": EL_ARBOL,
        "por_que": "publica `reader_census()`, que cuenta los modulos raiz de la aplicacion",
    },
    "docs/PHASE3_NEXT_FAMILY_OPPORTUNITY.md": {
        "genera": "test_next_family_analysis.render_all", "raiz": False,
        "guarda": "test_next_family_opportunity.py::test_a1_the_published_document_is_exactly_what_the_code_generates",
        "bloque": "documentos_generados", "clase": INDICADOR_DINAMICO, "fuente": EL_LINAJE,
        "por_que": ("publica el fallo que la sombra registra al abrirse, que NOMBRA al miembro activo del linaje y "
                    "dice que es un candidato: promover la Enmienda 7 lo desincroniza"),
    },
    "docs/PHASE5_ROUTING_PRIORITY.md": {
        "genera": "test_routing_priority.render_all", "raiz": False,
        "guarda": "test_phase5_routing_priority.py::test_d1_el_documento_publicado_es_el_que_su_funcion_genera",
        "bloque": "documentos_generados", "clase": DERIVADO_DE_ENTRADAS_DECLARADAS, "fuente": None,
        "por_que": ("su generador SI recorre el arbol, pero lo que mide no entra en el texto publicado: la sonda de "
                    "crecimiento no lo mueve. Clasificarlo de dinamico por el `glob` habria sido suponer"),
    },
    "docs/PHASE4_FAMILY_PRIORITIES.md": {
        "genera": "test_family_priorities_analysis.render_all", "raiz": False,
        "guarda": "test_phase4_family_priorities.py::test_a1_the_published_document_is_the_one_the_measurement_generates",
        "bloque": "documentos_generados", "clase": DERIVADO_DE_ENTRADAS_DECLARADAS, "fuente": None,
        "por_que": ("su entrada es el registro de adaptadores y el banco de casos, no el arbol. Su guarda NO estaba "
                    "en ningun bloque: el bloque del censo solo contiene `test_integration_cost.py`, y esa es "
                    "exactamente la falla que `TD-866` describe y que seguia abierta"),
    },
    "docs/PHASE10_RECONCILIACION_REGISTRO_UNICO.md": {
        "genera": "test_decision_reconciliation_analysis.render", "raiz": False,
        "guarda": "test_decision_reconciliation_successor.py::test_c1_el_antecesor_se_reconstruye_byte_a_byte_y_su_digesto_cuadra",
        "bloque": "curricular_y_trace", "clase": MEDICION_SELLADA, "fuente": None,
        "por_que": ("es el ANTECESOR de la reconciliacion: su SHA-256 esta fijado en "
                    "`test_decision_reconciliation_successor_analysis.ANTECESOR_SHA256`, su guarda acota la "
                    "diferencia con el generador de hoy linea por linea, y regenerarlo seria reescribir un registro"),
    },
    "docs/PHASE12_RECONCILIACION_SUCESORA.md": {
        "genera": "test_decision_reconciliation_successor_analysis.render_sucesor", "raiz": False,
        "guarda": "test_decision_reconciliation_successor.py::test_g1_el_documento_publicado_es_el_que_produce_el_generador",
        "bloque": "curricular_y_trace", "clase": DERIVADO_DE_ENTRADAS_DECLARADAS, "fuente": None,
        "por_que": ("cuenta los encabezados de `docs/REGISTRO_DEUDA_TECNICA.md` y las entradas de "
                    "`docs/REGISTRO_UNICO_DECISIONES_PENDIENTES.md`: por aqui entra `TD-867`"),
    },
    "docs/PHASE3_CASE_TRAJECTORIES.md": {
        "genera": "test_case_trajectories.render_all", "raiz": False,
        "guarda": "test_phase3_case_trajectories.py::test_d1_the_published_document_is_exactly_what_the_code_generates",
        "bloque": "documentos_generados", "clase": DERIVADO_DE_ENTRADAS_DECLARADAS, "fuente": None,
        "por_que": "su entrada son las trayectorias de los casos candidatos, declaradas",
    },
    "docs/PHASE3_FACULTY_CASE_PACKAGE.md": {
        "genera": "test_faculty_case_package.render_all", "raiz": False,
        "guarda": "test_phase3_faculty_case_package.py::test_d1_the_published_document_is_exactly_what_the_code_generates",
        "bloque": "documentos_generados", "clase": DERIVADO_DE_ENTRADAS_DECLARADAS, "fuente": None,
        "por_que": "su entrada es el paquete de casos docente, declarado",
    },
    "docs/PHASE4_EDEMA_R1_04.md": {
        "genera": "test_edema_r1_04_analysis.render_all", "raiz": False,
        "guarda": "test_phase4_edema_r1_04.py::test_a1_the_published_document_is_the_one_the_measurement_generates",
        "bloque": "documentos_generados", "clase": DERIVADO_DE_ENTRADAS_DECLARADAS, "fuente": None,
        "por_que": "su entrada son los adaptadores de la familia del edema",
    },
    "docs/PHASE4_OPIOID_CONSOLIDATION.md": {
        "genera": "test_opioid_review_set.render_all", "raiz": False,
        "guarda": "test_phase4_opioid_consolidation.py::test_f1_the_published_document_is_the_one_the_measurement_generates",
        "bloque": "documentos_generados", "clase": DERIVADO_DE_ENTRADAS_DECLARADAS, "fuente": None,
        "por_que": "su entrada son las dieciocho trayectorias selladas del opioide",
    },
    "docs/PHASE4_R2_01_OPPORTUNITY.md": {
        "genera": "test_r2_01_opportunity_analysis.render_all", "raiz": False,
        "guarda": "test_phase4_r2_01_opportunity.py::test_a3_the_published_document_is_the_one_the_measurement_generates",
        "bloque": "documentos_generados", "clase": DERIVADO_DE_ENTRADAS_DECLARADAS, "fuente": None,
        "por_que": "su entrada son las corridas de la oportunidad `R2-01`",
    },
    "docs/PHASE13_CASE_WORKSHOP_EVOLUTION.md": {
        "genera": "test_phase5_case_workshop_evolution.render_all", "raiz": False,
        "guarda": "test_phase5_case_workshop_evolution.py::test_e5_el_documento_publicado_es_el_que_esta_medicion_escribe",
        "bloque": "documentos_generados", "clase": DERIVADO_DE_ENTRADAS_DECLARADAS, "fuente": None,
        "por_que": "su entrada es el taller de casos, declarado",
    },
    "docs/PHASE6_PROMOTION_MATRIX.md": {
        "genera": "test_phase6_promotion_matrix_analysis.render", "raiz": False,
        "guarda": "test_phase6_promotion_matrix.py::test_h1_el_documento_publicado_es_exactamente_el_generado",
        "bloque": "documentos_generados", "clase": DERIVADO_DE_ENTRADAS_DECLARADAS, "fuente": None,
        "por_que": "su entrada son las familias y los mecanismos declarados de la matriz de promocion",
    },
    #: *[2026-12-31, integración]* Entró con la resolución de `TD-842`, en una línea paralela a la de este censo.
    #: Lo descubrió el censo por AST y el mapa no lo conocía, que es **exactamente** lo que el censo existe para
    #: hacer: una guarda byte a byte nueva pone el censo rojo en vez de pasar inadvertida.
    "docs/PHASE14_CURRICULAR_EVIDENCE_CLASS.md": {
        "genera": "test_curricular_evidence_class_analysis.render_all", "raiz": False,
        "guarda": "test_curricular_evidence_class.py::test_g1_el_documento_publicado_es_el_que_esta_medicion_escribe",
        "bloque": "curricular_y_trace", "clase": DERIVADO_DE_ENTRADAS_DECLARADAS, "fuente": None,
        "por_que": "su entrada es la clase de evidencia exigida por cada comportamiento curricular",
    },
    "docs/PHASE13_CURRICULAR_CAPTURE_BRIDGE.md": {
        "genera": "test_trace_capture_bridge_analysis.render_all", "raiz": False,
        "guarda": "test_trace_capture_bridge_analysis.py::test_a8_el_documento_publicado_es_el_que_esta_medicion_escribe",
        "bloque": "curricular_y_trace", "clase": DERIVADO_DE_ENTRADAS_DECLARADAS, "fuente": None,
        "por_que": "su entrada es el puente de captura del Management Trace",
    },
    "docs/PHASE5_DOCUMENT_VERIFICATION_CHECKLIST.md": {
        "genera": "test_curricular_chain_analysis.render_all", "raiz": False,
        "guarda": "test_curricular_chain.py::test_the_published_checklist_is_the_one_render_all_produces",
        "bloque": "curricular_y_trace", "clase": DERIVADO_DE_ENTRADAS_DECLARADAS, "fuente": None,
        "por_que": "su entrada son los documentos curriculares candidatos y su estado de verificacion",
    },
    "docs/PAQUETE_REVISION_CLINICA_HUMANA.md": {
        "genera": "review_package.render.render_all", "raiz": False,
        "guarda": "test_review_package.py::test_a1_documento_byte_a_byte",
        "bloque": "documentos_generados", "clase": DERIVADO_DE_ENTRADAS_DECLARADAS, "fuente": None,
        "por_que": "su entrada es el paquete de revision clinica humana, declarado",
    },
}

#: Los documentos que NO se regeneran nunca. Regenerarlos seria reescribir un registro.
NO_SE_REGENERAN = tuple(sorted(d for d, dato in GENERADOS.items() if dato["clase"] == MEDICION_SELLADA))


def indicadores_dinamicos() -> tuple:
    return tuple(sorted(d for d, dato in GENERADOS.items() if dato["clase"] == INDICADOR_DINAMICO))


def generadores() -> tuple:
    """Las RUTAS de los módulos generadores: lo que el selector tiene que reconocer cuando un diff los toca.

    Son rutas del árbol, no nombres de importación: `review_package.render` es `review_package/render.py`. Una
    prueba comprueba que todas existen, para que el selector no se apoye en un nombre que ya no está.
    """
    return tuple(sorted({dato["genera"].rsplit(".", 1)[0].replace(".", "/") + ".py" for dato in GENERADOS.values()}))


def generador_de(ruta: str) -> tuple:
    """Los documentos que `ruta` genera, si es un generador. Vacío si no lo es."""
    return tuple(sorted(d for d, dato in GENERADOS.items()
                        if dato["genera"].rsplit(".", 1)[0].replace(".", "/") + ".py" == ruta))


# == 1 · el descubrimiento: qué prueba compara un documento con un generador =======================================
def _es_render(nodo) -> str | None:
    for sub in ast.walk(nodo):
        if isinstance(sub, ast.Call):
            f = sub.func
            nombre = f.attr if isinstance(f, ast.Attribute) else (f.id if isinstance(f, ast.Name) else "")
            if nombre.startswith("render") or nombre.startswith("_render"):
                return nombre
    return None


def _lee_un_archivo(nodo) -> bool:
    return any(isinstance(sub, ast.Call) and isinstance(sub.func, ast.Attribute)
               and sub.func.attr in ("read_text", "read_bytes") for sub in ast.walk(nodo))


def guardas_descubiertas(root: str | pathlib.Path | None = None) -> dict:
    """Las comparaciones byte a byte del árbol, descubiertas por AST: `archivo::prueba` -> el render que compara.

    No se declara: se mide. Una prueba que compare los bytes leídos de un archivo con la salida de una función
    `render*` es la guarda de un documento generado, la escriba quien la escriba y la nombre como la nombre.
    """
    base = pathlib.Path(root or RAIZ)
    halladas = {}
    for ruta in sorted(base.glob("test_*.py")):
        try:
            arbol = ast.parse(ruta.read_text(encoding="utf-8", errors="replace"))
        except SyntaxError:                                     # pragma: no cover - hoy no hay ninguno
            continue
        del_modulo = {t.id for nodo in ast.walk(arbol) if isinstance(nodo, ast.Assign) and _lee_un_archivo(nodo.value)
                      for t in nodo.targets if isinstance(t, ast.Name)}
        for fn in [n for n in ast.walk(arbol) if isinstance(n, ast.FunctionDef)]:
            locales = set(del_modulo)
            for stmt in ast.walk(fn):
                if isinstance(stmt, ast.Assign) and _lee_un_archivo(stmt.value):
                    locales |= {t.id for t in stmt.targets if isinstance(t, ast.Name)}
            for stmt in ast.walk(fn):
                if not isinstance(stmt, ast.Assert):
                    continue
                prueba = stmt.test
                comparaciones = ([c for c in prueba.values if isinstance(c, ast.Compare)]
                                 if isinstance(prueba, ast.BoolOp) else
                                 [prueba] if isinstance(prueba, ast.Compare) else [])
                for cmp_ in comparaciones:
                    if not any(isinstance(o, ast.Eq) for o in cmp_.ops):
                        continue
                    lados = [cmp_.left] + list(cmp_.comparators)
                    render = [lado for lado in lados if _es_render(lado)]
                    otros = [lado for lado in lados if not _es_render(lado)]
                    if not render or not otros:
                        continue
                    otro = otros[0]
                    if _lee_un_archivo(otro) or (isinstance(otro, ast.Name) and otro.id in locales):
                        halladas[f"{ruta.name}::{fn.name}"] = _es_render(render[0])
    return halladas


#: Las comparaciones byte a byte que **no** guardan un documento publicado de `docs/`, con su razón. Declaradas, para
#: que el descubrimiento y el mapa se puedan comparar sin ninguna tolerancia.
DESCUBIERTAS_QUE_NO_SON_DOCUMENTOS = {
    # Bloques generados DENTRO de un registro sellado de `docs/revision/`: su guarda vive en el paquete del núcleo y
    # el registro es inmutable, así que no se regenera desde aquí.
    #: *[2026-12-31, integración]* Una comparación byte a byte **secundaria**: la resolución de `TD-842` comprueba
    #: desde su propio archivo que el documento ANTERIOR (el puente de captura) nombra al nuevo y sigue siendo el que
    #: su generador escribe. El documento ya está declarado arriba con su guarda propia, así que esta segunda lectura
    #: no es un documento más: es la misma comparación hecha desde el otro lado del relevo.
    #: *[2026-12-31, integración]* Igual caso, desde otro lado, y DOS LÍNEAS LLEGARON A ESTA MISMA DECLARACIÓN POR
    #: SEPARADO: la medición de los requisitos de certificación de la octava comprueba que los dos documentos que ella
    #: regeneró --`docs/PHASE5_ROUTING_PRIORITY.md` y `docs/PHASE3_INTEGRATION_COST.md`-- siguen siendo byte a byte los
    #: que sus funciones producen. Los dos ya están declarados arriba con su guarda propia
    #: (`test_phase5_routing_priority::test_d1` y `test_integration_cost::test_k1`), así que esta lectura no añade
    #: ningún documento: es la misma igualdad comprobada por una segunda prueba, y excluirla no deja a ninguno de los
    #: dos sin guarda. `test_a1` estaba **roja en la base** por este hueco, comprobado en un worktree limpio.
    "segunda_comparacion_de_un_documento_ya_declarado": (
        "test_curricular_evidence_class.py::test_g3_el_documento_anterior_dice_que_td_842_quedo_resuelta",
        "test_eighth_certification_requirements.py::"
        "test_k1_los_dos_documentos_generados_son_byte_a_byte_los_que_sus_funciones_producen",
    ),
    "bloque_de_un_registro_sellado": (
        "test_clinical_core_acs_migration.py::test_the_document_is_generated_from_the_record",
        "test_clinical_core_blood_anchors.py::test_the_document_is_generated_from_the_current_code",
        "test_clinical_core_blood_constraints.py::test_the_document_definitions_and_sensitivity_are_generated",
        "test_clinical_core_blood_constraints.py::test_the_document_filter_block_is_generated",
        "test_clinical_core_blood_fluid_calibration.py::test_the_document_blocks_are_generated",
        "test_clinical_core_blood_fluid_readiness.py::test_the_document_blocks_are_generated",
        "test_clinical_core_blood_fluid_tau_closure.py::test_the_document_blocks_are_generated",
        "test_clinical_core_blood_rate_boundary.py::test_the_document_blocks_are_generated",
        "test_clinical_core_collapse_architecture.py::test_the_document_is_generated_from_the_record",
        "test_clinical_core_collapse_audit.py::test_the_document_is_generated_from_the_record",
        "test_clinical_core_consciousness_audit.py::test_the_document_is_generated_from_the_record",
        "test_clinical_core_encephalopathy.py::test_the_document_is_generated_from_the_record",
        "test_clinical_core_faculty_constraints.py::test_the_results_document_is_generated_from_the_current_code",
        "test_clinical_core_faculty_constraints.py::test_the_decision_record_is_generated_from_the_registry",
        "test_clinical_core_gas_exchange_architecture.py::test_the_document_is_generated_from_the_record",
        "test_clinical_core_haemorrhage_probes.py::test_the_probe_document_is_the_historical_record_before_p2i2t",
        "test_clinical_core_hemodynamic_probes.py::test_the_probe_document_is_the_historical_record_before_p2i2t",
        "test_clinical_core_lactate_adequacy.py::test_the_document_blocks_are_generated",
        "test_clinical_core_lactate_closure.py::test_the_document_blocks_are_generated",
        "test_clinical_core_lactate_rebuild.py::test_the_document_blocks_are_generated",
        "test_clinical_core_lactate_slice.py::test_the_faculty_document_is_generated_from_the_current_code",
        "test_clinical_core_oxygen_extraction.py::test_the_probe_document_is_the_historical_record_before_p2i2t",
        "test_clinical_core_respiratory_monotonicity.py::test_the_document_is_generated_from_the_record",
        "test_clinical_core_shared_haemorrhage.py::test_the_probe_document_is_generated_from_the_current_code",
    ),
    # Compara el texto de un Management Trace con su propio render: no hay documento publicado que se desincronice.
    "no_compara_un_documento_publicado": (
        "test_clinical_trace.py::test_e3_the_record_reads_as_text_with_no_model_call_and_keeps_every_absence",
    ),
}


def descubrimiento_vs_mapa(root: str | pathlib.Path | None = None) -> dict:
    """Qué dice el descubrimiento, qué dice el mapa y dónde difieren. `faltan` y `sobran` vacíos es lo bueno.

    Una `MEDICION_SELLADA` **no** aparece en el descubrimiento, y eso no es un hueco: su guarda no es una igualdad
    con el generador de hoy —justamente porque su generador ya no la reproduce— sino el digesto fijado más la
    diferencia acotada. Por eso sale de `sobran` con su clase escrita y no con una excepción por nombre.
    """
    halladas = set(guardas_descubiertas(root))
    declaradas = {dato["guarda"] for documento, dato in GENERADOS.items()
                  if dato["clase"] != MEDICION_SELLADA}
    selladas = {dato["guarda"] for documento, dato in GENERADOS.items() if dato["clase"] == MEDICION_SELLADA}
    excluidas = {g for grupo in DESCUBIERTAS_QUE_NO_SON_DOCUMENTOS.values() for g in grupo}
    return {"descubiertas": len(halladas), "declaradas": len(declaradas), "excluidas": len(excluidas),
            "guardas_de_medicion_sellada": tuple(sorted(selladas)),
            "faltan": tuple(sorted(halladas - declaradas - selladas - excluidas)),
            "sobran": tuple(sorted(declaradas - halladas))}


# == 2 · la sincronía: qué documento difiere hoy de su generador ===================================================
def _generador(dato):
    nombre, funcion = dato["genera"].rsplit(".", 1)
    return getattr(importlib.import_module(nombre), funcion)


def generado(documento: str) -> str:
    """El texto que el generador de `documento` produce hoy."""
    dato = GENERADOS[documento]
    f = _generador(dato)
    return f(RAIZ) if dato["raiz"] else f()


def digesto_generado(documento: str) -> str:
    return hashlib.sha256(generado(documento).encode("utf-8")).hexdigest()


def sincronia(documento: str) -> dict:
    """Si el documento publicado es exactamente lo que su generador produce. Sin ninguna tolerancia."""
    dato = GENERADOS[documento]
    publicado = (RAIZ / documento).read_text(encoding="utf-8")
    try:
        texto = generado(documento)
    except Exception as error:                                  # la guarda real dirá por qué; aquí se nombra
        return {"documento": documento, "clase": dato["clase"], "sincronizado": None,
                "error": f"{type(error).__name__}: {error}"[:200]}
    return {"documento": documento, "clase": dato["clase"], "sincronizado": texto == publicado,
            "bytes_publicados": len(publicado.encode("utf-8")), "bytes_generados": len(texto.encode("utf-8")),
            "se_regenera": dato["clase"] != MEDICION_SELLADA}


def desincronizados(documentos=None) -> tuple:
    """Los documentos que hay que regenerar, y sólo ésos: una medición sellada nunca entra aquí."""
    salida = []
    for documento in sorted(documentos or GENERADOS):
        if GENERADOS[documento]["clase"] == MEDICION_SELLADA:
            continue
        if sincronia(documento).get("sincronizado") is not True:
            salida.append(documento)
    return tuple(salida)



def _copia_por_enlaces_duros(destino: pathlib.Path) -> pathlib.Path:
    """El árbol del repositorio en `destino`, por enlaces duros y sin `.git`. Leer no cuesta y escribir crea archivos
    nuevos: la copia no puede tocar un archivo del repositorio, y borrarla sólo quita enlaces."""
    destino.mkdir(parents=True, exist_ok=True)
    for entrada in RAIZ.iterdir():
        if entrada.name in {".git", "__pycache__", ".pytest_cache"}:
            continue
        objetivo = destino / entrada.name
        if entrada.is_dir():
            shutil.copytree(entrada, objetivo, copy_function=os.link, dirs_exist_ok=True,
                            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        else:
            os.link(entrada, objetivo)
    return destino


#: El guion que corre DENTRO de la copia: mide los digestos, escribe la sonda, vuelve a medir y los imprime.
_GUION_CRECIMIENTO = """
import importlib, json, pathlib, sys
objetivo, nombre, cuerpo = json.loads(sys.argv[1]), sys.argv[2], sys.argv[3]
import test_derived_documents_analysis as dd
antes = {d: dd.digesto_generado(d) for d in objetivo}
sonda = dd.RAIZ / nombre
sonda.write_text(cuerpo, encoding="utf-8")
try:
    for d in objetivo:
        importlib.reload(importlib.import_module(dd.GENERADOS[d]["genera"].rsplit(".", 1)[0]))
    despues = {d: dd.digesto_generado(d) for d in objetivo}
finally:
    sonda.unlink(missing_ok=True)
print(json.dumps({"antes": antes, "despues": despues}))
"""


def _crecimiento_en_una_copia(objetivo, nombre: str, prefijo_de_prueba: bool) -> dict:
    """Los dos digestos de cada documento --sin la sonda y con ella-- medidos en una copia del árbol, en otro proceso."""
    cuerpo = ('"""Sonda temporal de medicion: `crecimiento_del_arbol()` la crea y la borra."""\n\n\n'
              + ("def test_sonda():\n    assert True\n" if prefijo_de_prueba else "def sonda() -> int:\n    return 0\n"))
    with tempfile.TemporaryDirectory(prefix="mrs_crecimiento_") as carpeta:
        copia = _copia_por_enlaces_duros(pathlib.Path(carpeta) / "arbol")
        entorno = dict(os.environ)
        entorno["PYTHONPATH"] = str(copia)
        entorno.pop("MRS_CORE_CERTIFICATION_PREVIEW", None)
        hecho = subprocess.run([sys.executable, "-c", _GUION_CRECIMIENTO, json.dumps(list(objetivo)), nombre, cuerpo],
                               cwd=str(copia), env=entorno, capture_output=True, text=True)
    if hecho.returncode != 0:
        raise RuntimeError(f"la medicion en la copia fallo: {hecho.stderr[-800:]}")
    return json.loads(hecho.stdout.strip().splitlines()[-1])


#: El guion que corre DENTRO de la copia para medir que tocar un archivo desincroniza un documento (`TD-1904`).
_GUION_TOCAR = """
import json, sys
ruta, sufijo, objetivo = sys.argv[1], sys.argv[2], sys.argv[3]
import test_derived_documents_analysis as dd
archivo = dd.RAIZ / ruta
antes_bytes = archivo.read_bytes()
antes = dd.sincronia(objetivo).get("sincronizado")
try:
    archivo.write_bytes(antes_bytes + sufijo.encode("utf-8"))
    roto = dd.sincronia(objetivo).get("sincronizado")
finally:
    archivo.write_bytes(antes_bytes)
despues = dd.sincronia(objetivo).get("sincronizado")
print(json.dumps({"antes": antes, "roto": roto, "despues": despues,
                  "vuelve_byte_a_byte": archivo.read_bytes() == antes_bytes}))
"""


def tocar_en_una_copia(ruta: str, sufijo: str, objetivo: str) -> dict:
    """Si tocar `ruta` desincroniza el documento `objetivo`, medido **en una copia del árbol y en otro proceso**.

    `TD-1904` (P14-09): antes esto se medía tocando el archivo de verdad y restaurándolo en `finally`. Los archivos
    que se tocan son `docs/REGISTRO_DEUDA_TECNICA.md` y `docs/REGISTRO_UNICO_DECISIONES_PENDIENTES.md`, que muchas
    otras pruebas leen; la certificación corre **cuatro archivos a la vez sobre el MISMO checkout**, así que mientras
    la sonda existía otro obrero podía leer un registro con una deuda inventada dentro. Ahora la sonda vive y muere
    en una copia por enlaces duros y el repositorio no se toca en ningún momento. Devuelve el estado de sincronía
    antes, con la sonda puesta y después, más si el archivo de la copia volvió byte a byte.
    """
    with tempfile.TemporaryDirectory(prefix="mrs_tocar_") as carpeta:
        copia = _copia_por_enlaces_duros(pathlib.Path(carpeta) / "arbol")
        # El archivo a tocar deja de ser un enlace duro al del repositorio: escribir en la copia no puede tocarlo.
        objetivo_fisico = copia / ruta
        contenido = objetivo_fisico.read_bytes()
        objetivo_fisico.unlink()
        objetivo_fisico.write_bytes(contenido)
        entorno = dict(os.environ)
        entorno["PYTHONPATH"] = str(copia)
        entorno.pop("MRS_CORE_CERTIFICATION_PREVIEW", None)
        hecho = subprocess.run([sys.executable, "-c", _GUION_TOCAR, ruta, sufijo, objetivo],
                               cwd=str(copia), env=entorno, capture_output=True, text=True)
    if hecho.returncode != 0:
        raise RuntimeError(f"la medicion en la copia fallo: {hecho.stderr[-800:]}")
    return json.loads(hecho.stdout.strip().splitlines()[-1])


# == 3 · la medición de TD-868: qué se mueve cuando el árbol crece en un módulo ====================================
def crecimiento_del_arbol(documentos=None, *, prefijo_de_prueba: bool = False) -> dict:
    """Hace crecer el árbol en **un** módulo y mide qué documentos generados se mueven. No deja nada detrás.

    `prefijo_de_prueba` mide la otra dirección: un módulo `test_*` nuevo. Es la pregunta que decide si una línea que
    sólo añade arneses puede desincronizar el documento de otra línea.

    `TD-1904` (P14-09): **no escribe nada en el árbol del repositorio**. Antes escribía el módulo de la sonda en la
    raíz y lo borraba en `finally`; medido, la certificación corre **cuatro archivos a la vez sobre el MISMO
    checkout**, y mientras esa sonda existía cualquier censo de otro obrero veía un **módulo raíz de más** --ocho
    pruebas del árbol afirman `application_root_modules == 370`--, de modo que un rojo intermitente podía no ser un
    defecto de nada. Ahora la medición ocurre en una **copia por enlaces duros** del árbol y en **otro proceso**: la
    sonda nace y muere dentro de la copia, los dos digestos se comparan dentro de la copia (que es lo único que la
    medición necesita) y el repositorio no se toca. Sigue siendo cara —regenera cada documento dos veces—, así que la
    suite obligatoria la corre sólo sobre los indicadores dinámicos baratos; lo que midió está fijado en
    `CRECIMIENTO_MEDIDO`.
    """
    objetivo = sorted(documentos or indicadores_dinamicos())
    nombre = "test_zz_sonda_de_crecimiento.py" if prefijo_de_prueba else "zz_sonda_de_crecimiento.py"
    medido = _crecimiento_en_una_copia(objetivo, nombre, prefijo_de_prueba)
    antes, despues = medido["antes"], medido["despues"]
    return {"modulo_anadido": nombre, "prefijo_de_prueba": prefijo_de_prueba,
            "medido_en": "una copia por enlaces duros del arbol, en otro proceso",
            "se_mueven": tuple(sorted(d for d in objetivo if antes[d] != despues[d])),
            "no_se_mueven": tuple(sorted(d for d in objetivo if antes[d] == despues[d]))}


#: Lo que `crecimiento_del_arbol()` midió el 2026-12-31 sobre los dieciocho documentos. Fijado porque la medición
#: completa es cara; el arnés la repite sobre el indicador dinámico más barato y comprueba las dos direcciones.
CRECIMIENTO_MEDIDO = {
    "un_modulo_raiz_nuevo_mueve": ("docs/PHASE12_GI_EFFECTIVE_MATRIX.md", "docs/PHASE3_INTEGRATION_COST.md",
                                   "docs/PHASE3_PHYSIOLOGY_PROVENANCE.md"),
    "un_modulo_test_nuevo_mueve": (),
    "medido_el": "2026-12-31",
    "como": ("se anade un modulo a la raiz, se regenera cada documento y se compara su digesto con el de antes; la "
             "sonda se borra y los generadores se recargan"),
    # `TD-1952`: el alcance de la medicion de arriba eran los CUATRO indicadores dinamicos, no los dieciocho. Repetida
    # sobre los dieciocho, el resultado es el mismo y ahora cubre lo que la frase dice.
    "un_modulo_test_nuevo_mueve_de_los_dieciocho": (),
    "alcance": "los dieciocho documentos regenerables, medido el 2026-12-31",
}

#: Lo que mide la sonda HONESTA: un arnés que cumple las dos condiciones de `text_pins` --nombra el archivo de un
#: módulo de la aplicación y comprueba un literal de ocho caracteres o más de dentro de una de sus funciones--.
#: Es la pregunta que la sonda trivial no hacía, y la respuesta es distinta: **dos** de los dieciocho se mueven.
#:
#: Son exactamente los dos cuyos generadores leen las fijaciones: el del coste de integración, que publica cuántos
#: sitios están en el nivel de los bytes fijados, y el del criterio de enrutado, que las cruza en su tabla.
FIJACION_MEDIDA = {
    "un_arnes_que_fija_un_literal_mueve": ("docs/PHASE3_INTEGRATION_COST.md", "docs/PHASE5_ROUTING_PRIORITY.md"),
    "de_cuantos": 18,
    "medido_el": "2026-12-31",
    "como": ("se elige midiendo un sitio del censo que hoy no esta fijado y un literal largo de dentro de su propia "
             "funcion, se escribe un arnes que nombra ese modulo y comprueba ese literal, se regenera cada documento "
             "y se compara su digesto con el de antes; la sonda se borra y los generadores se recargan"),
    "cuidado": ("la medicion compara el texto GENERADO antes y despues, asi que cualquier entrada de un generador que "
                "cambie durante la corrida sale como un falso positivo. La primera corrida dio tres porque esta misma "
                "linea escribio cuatro entradas en el registro de deuda mientras corria, y el generador de la "
                "reconciliacion sucesora cuenta sus encabezados; repetida sobre un arbol quieto, da dos"),
}


# == 4 · la procedencia que el mandato pide de un indicador dinámico ===============================================
#: Por qué el candidato NO se escribe dentro del texto que se compara byte a byte, y dónde se escribe en su lugar.
#: No es una preferencia: un commit dentro del texto que el generador produce cambiaría el documento en **cada**
#: commit, de modo que su propia guarda no podría estar verde nunca. Por eso el candidato, la fecha, el generador y
#: la procedencia viajan en un registro sellado al lado, que sí puede nombrarlos sin moverse solo.
POR_QUE_EL_CANDIDATO_NO_VA_EN_EL_TEXTO = (
    "el texto que la guarda compara byte a byte tiene que ser funcion solo de la medicion: si llevara el commit, "
    "cambiaria en cada commit y la guarda no podria estar verde nunca. El candidato, la fecha, el generador y la "
    "procedencia van en el registro sellado `docs/revision/DERIVED_DOCUMENT_PROVENANCE.json`, que si puede "
    "nombrarlos, y la clase de cada documento se lee de este censo."
)

#: Dónde vive la declaración de procedencia que el mandato exige.
REGISTRO_DE_PROCEDENCIA = "docs/revision/DERIVED_DOCUMENT_PROVENANCE.json"


def candidato(root: str | pathlib.Path | None = None) -> str:
    """El commit del árbol, o `DESCONOCIDO` si no hay git. No revienta: una procedencia sin candidato se declara."""
    try:
        hecho = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(root or RAIZ), capture_output=True, text=True,
                               timeout=10)
        return hecho.stdout.strip() if hecho.returncode == 0 and hecho.stdout.strip() else "DESCONOCIDO"
    except Exception:                                           # pragma: no cover - sin git en el entorno
        return "DESCONOCIDO"


def procedencia(documento: str, *, fecha: str, root: str | pathlib.Path | None = None) -> dict:
    """Los cuatro campos que el mandato exige —candidato, fecha, generador y procedencia— más clase y fuente."""
    dato = GENERADOS[documento]
    base = pathlib.Path(root or RAIZ)
    return {"documento": documento, "clase": dato["clase"], "fuente": dato["fuente"], "por_que": dato["por_que"],
            "candidato": candidato(base), "fecha_de_la_medicion": fecha, "generador": dato["genera"],
            "guarda": dato["guarda"], "bloque": dato["bloque"],
            "file_sha256": hashlib.sha256((base / documento).read_bytes()).hexdigest()}


def procedencia_problems(bloque) -> list:
    """Por qué `bloque` no declara lo que el mandato pide. Vacío es lo bueno. No revienta nunca."""
    try:
        if not isinstance(bloque, dict):
            return ["NO_ES_UN_BLOQUE_DE_PROCEDENCIA"]
        problemas = [f"FALTA: {campo}" for campo in ("documento", "clase", "candidato", "fecha_de_la_medicion",
                                                    "generador", "guarda", "file_sha256")
                     if not str(bloque.get(campo) or "").strip()]
        if bloque.get("clase") not in CLASES:
            problemas.append("CLASE_DESCONOCIDA")
        if bloque.get("clase") == INDICADOR_DINAMICO and not str(bloque.get("fuente") or "").strip():
            problemas.append("UN_INDICADOR_DINAMICO_DECLARA_SU_FUENTE")
        sha = str(bloque.get("file_sha256") or "")
        if len(sha) != 64 or any(c not in "0123456789abcdef" for c in sha):
            problemas.append("FILE_SHA256_NO_ES_UN_DIGESTO")
        return problemas
    except Exception as error:                                  # pragma: no cover
        return [f"NO_ES_UN_BLOQUE_DE_PROCEDENCIA: {type(error).__name__}"]


# == 5 · la regeneración, que es lo que el mandato manda automatizar ==============================================
#: El paso único. Antes de esta capa había que saber de memoria el `python3.11 -c` de cada documento.
REGENERACION = "python3.11 -c \"import test_derived_documents_analysis as d; print(d.regenerar_todos())\""


def regenerar(documento: str) -> dict:
    """Escribe el documento con **su propio generador**, nunca a mano. Una medición sellada se **rechaza**."""
    dato = GENERADOS[documento]
    if dato["clase"] == MEDICION_SELLADA:
        raise ValueError(f"{documento}: es una {MEDICION_SELLADA} y no se regenera; una representacion nueva es un "
                         f"registro sucesor que la nombra ({dato['por_que']})")
    destino = RAIZ / documento
    antes = destino.read_text(encoding="utf-8") if destino.exists() else None
    texto = generado(documento)
    if antes != texto:
        destino.write_text(texto, encoding="utf-8")
    return {"documento": documento, "cambio": antes != texto, "generador": dato["genera"],
            "bytes": len(texto.encode("utf-8"))}


def regenerar_todos(documentos=None) -> dict:
    """Regenera cada documento derivado que esté desincronizado. Es **un** paso, y ése es todo el punto de `TD-867`.

    Devuelve qué cambió, qué ya estaba, qué se conserva por ser una medición sellada y qué no se pudo generar.
    """
    objetivo = sorted(documentos or GENERADOS)
    cambiados, iguales, conservados, fallaron = [], [], [], {}
    for documento in objetivo:
        if GENERADOS[documento]["clase"] == MEDICION_SELLADA:
            conservados.append(documento)
            continue
        try:
            hecho = regenerar(documento)
        except Exception as error:
            fallaron[documento] = f"{type(error).__name__}: {error}"[:200]
            continue
        (cambiados if hecho["cambio"] else iguales).append(documento)
    return {"regenerados": tuple(cambiados), "ya_estaban": tuple(iguales),
            "conservados_por_ser_sellados": tuple(conservados), "no_se_pudieron_generar": fallaron}


# == 6 · lo que hay que hacer al promover la Enmienda 7 ===========================================================
#: El mandato lo pide por su nombre: «Incluye expresamente la actualización de
#: `docs/PHASE3_NEXT_FAMILY_OPPORTUNITY.md` cuando se promueva la Enmienda 7». Está aquí, en código, y el runbook lo
#: nombra: no vive en la memoria de nadie. Cada entrada es un documento y por qué la promoción lo mueve.
AL_PROMOVER_UNA_ENMIENDA = {
    "docs/PHASE3_NEXT_FAMILY_OPPORTUNITY.md": (
        "publica el fallo `CoreLineageNotCertified` que la sombra registra al abrirse, con el NOMBRE del miembro "
        "activo y su estado `CANDIDATE`. Al promover, el fallo desaparece o cambia de texto y el documento queda "
        "desincronizado de su generador: hay que regenerarlo en el mismo cambio que promueve. *[`TD-1305`, "
        "2026-12-31: y medido, no sólo al PROMOVER: **abrir** una etapa nueva lo desincroniza igual, porque lo que "
        "el documento publica es el NOMBRE del miembro activo. Lo hizo la octava enmienda y dejó una línea "
        "desincronizada]*"),
}


def al_promover(documentos=None) -> tuple:
    """Los documentos que una promoción del linaje desincroniza, para el runbook y para el selector."""
    return tuple(sorted(documentos or AL_PROMOVER_UNA_ENMIENDA))


def censo() -> dict:
    """Todo lo medido, en una estructura. Es lo que el arnés y el informe leen."""
    por_clase = {clase: tuple(sorted(d for d, dato in GENERADOS.items() if dato["clase"] == clase))
                 for clase in CLASES}
    return {"documentos_generados": len(GENERADOS), "por_clase": {c: len(v) for c, v in por_clase.items()},
            "clases": por_clase, "indicadores_dinamicos": indicadores_dinamicos(),
            "no_se_regeneran": NO_SE_REGENERAN, "generadores": generadores(),
            "bloques": tuple(sorted({dato["bloque"] for dato in GENERADOS.values()})),
            "crecimiento_medido": CRECIMIENTO_MEDIDO, "regeneracion": REGENERACION,
            "al_promover_una_enmienda": al_promover()}


# == 7 · qué documento alimenta cada ruta: el cierre de importaciones del generador ================================
#: Las cinco clases de ruta que el mandato del cierre nombra: «adaptadores · registro de deuda técnica · registro
#: único de decisiones · generadores de documentos · matrices de integración». Cada una es una **ruta real** del
#: árbol o un prefijo suyo, y una prueba comprueba que existe.
CLASE_ADAPTADORES = "adaptadores"
CLASE_DEUDA = "registro_de_deuda_tecnica"
CLASE_DECISIONES = "registro_unico_de_decisiones"
CLASE_GENERADORES = "generadores_de_documentos"
CLASE_MATRICES = "matrices_de_integracion"
CLASES_DEL_MANDATO = (CLASE_ADAPTADORES, CLASE_DEUDA, CLASE_DECISIONES, CLASE_GENERADORES, CLASE_MATRICES)

#: `runtime_shadow_families.py` es el REGISTRO de adaptadores y `phase5_families/` los declara. Medido: es por ahí
#: por donde `TD-549` y `TD-866` movieron el documento de prioridades de familias.
RUTAS_DE_ADAPTADORES = ("runtime_shadow_families.py", "runtime_authority_pair.py", "phase5_families/")

#: Las matrices de integración publicadas que un generador produce. No es la lista de todo lo que se llame «matriz»:
#: son las que tienen generador y guarda, medidas por el censo de arriba.
RUTAS_DE_MATRICES = ("docs/PHASE3_INTEGRATION_COST.md", "docs/PHASE12_GI_EFFECTIVE_MATRIX.md",
                     "docs/PHASE6_PROMOTION_MATRIX.md")


def _modulo_de(ruta: str) -> str | None:
    if not ruta.endswith(".py"):
        return None
    return ruta[:-3].replace("/", ".")


@functools.lru_cache(maxsize=None)
def _ruta_del_modulo(modulo: str) -> pathlib.Path | None:
    """El archivo del árbol que corresponde a `modulo`, o `None` si no es un módulo del árbol."""
    archivo = RAIZ / (modulo.replace(".", "/") + ".py")
    if archivo.exists():
        return archivo
    paquete = RAIZ / modulo.replace(".", "/") / "__init__.py"
    return paquete if paquete.exists() else None


@functools.lru_cache(maxsize=None)
def _importa(modulo: str) -> tuple:
    """Los nombres que `modulo` importa, por AST y **una sola vez por archivo**.

    La caché por archivo es lo que hace que el cierre se pueda llevar hasta la convergencia: sin ella, los 19
    generadores vuelven a parsear los mismos ~260 módulos cada uno, y la medición costaba 21 s. Con ella, el mismo
    cierre convergido se mide en una fracción de eso, y por tanto no hay ninguna razón para truncarlo.
    """
    ruta = _ruta_del_modulo(modulo)
    if ruta is None:
        return ()
    try:
        arbol = ast.parse(ruta.read_text(encoding="utf-8", errors="replace"))
    except SyntaxError:                                         # pragma: no cover
        return ()
    nombres = []
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.Import):
            nombres += [alias.name for alias in nodo.names]
        elif isinstance(nodo, ast.ImportFrom) and nodo.module and not nodo.level:
            nombres.append(nodo.module)
            nombres += [f"{nodo.module}.{alias.name}" for alias in nodo.names]
    return tuple(nombres)


#: El tope del cierre. Es un seguro contra un ciclo patológico, **no** una poda: el cierre converge muy por debajo
#: (el generador más grande llega a 280 módulos del árbol), y `test_derived_documents.py` lo comprueba subiendo el
#: tope diez veces y exigiendo el mismo resultado. Fue 400 contando **todos** los nombres visitados --los de la
#: biblioteca estándar incluidos-- y por eso truncaba: `documentos_que_alimenta` devolvía de menos para 17 de los 19
#: documentos, de modo que un diff que mueve un documento generado podía no pedir su guarda (`TD-1201`).
TOPE_DEL_CIERRE = 20000


def cierre_de_importaciones(modulo: str, *, limite: int = TOPE_DEL_CIERRE) -> frozenset:
    """Los módulos **del árbol** que `modulo` alcanza al importar, medido por AST y no por ejecución.

    Es una cota superior barata: ve los `import` de módulo y los de dentro de una función por igual, que es lo que
    hace falta para preguntar «¿este documento puede moverse si toco esa ruta?». No ejecuta nada.

    Lo que **no** ve, dicho como límite y no como descuido: los `import` relativos (`from . import x`), porque
    resolverlos pide saber el paquete del módulo. Por eso `candidate_lab.session`, que `app.py` alcanza a través de
    `candidate_lab/ui.py`, no aparece en este cierre; `test_real_session_integration_analysis.reaches` sí los
    resuelve y es un superconjunto de éste, comprobado en las dos direcciones.
    """
    pendientes, vistos = [modulo], set()
    while pendientes and len(vistos) < limite:
        actual = pendientes.pop()
        if actual in vistos:
            continue
        vistos.add(actual)
        pendientes += list(_importa(actual))
    return frozenset(m for m in vistos if _ruta_del_modulo(m) is not None)


@functools.lru_cache(maxsize=None)
def documentos_que_alimenta(ruta: str) -> tuple:
    """Qué documentos generados puede mover tocar `ruta`. Medido: el generador la genera, la importa, o la lee.

    Tres caminos, los tres medidos y ninguno supuesto:
      * `ruta` **es** el documento: su propia guarda cae;
      * `ruta` es el módulo generador, o un módulo que el generador alcanza al importar;
      * `ruta` es un archivo que el generador **lee** —el registro de deuda, el registro único—, declarado en
        `LEIDOS_POR` porque un `read_text` de una ruta construida no se ve en el grafo de importaciones.
    """
    if ruta in GENERADOS:
        return (ruta,)
    propios = generador_de(ruta)
    if propios:
        return propios
    salida = set(LEIDOS_POR.get(ruta, ()))
    modulo = _modulo_de(ruta)
    if modulo or ruta.endswith("/"):
        for documento, dato in GENERADOS.items():
            raiz_del_generador = dato["genera"].rsplit(".", 1)[0]
            alcanza = cierre_de_importaciones(raiz_del_generador)
            if modulo and modulo in alcanza:
                salida.add(documento)
            elif ruta.endswith("/") and any(m.startswith(ruta[:-1].replace("/", ".") + ".") for m in alcanza):
                salida.add(documento)
    return tuple(sorted(salida))


#: Los archivos que un generador **lee** y que el grafo de importaciones no puede ver. Medido tocando el archivo y
#: mirando qué guarda cae (`test_derived_documents.py`, serie D), no supuesto.
LEIDOS_POR = {
    "docs/REGISTRO_DEUDA_TECNICA.md": ("docs/PHASE12_RECONCILIACION_SUCESORA.md",),
    "docs/REGISTRO_UNICO_DECISIONES_PENDIENTES.md": ("docs/PHASE12_RECONCILIACION_SUCESORA.md",),
}


# == 8 · la otra clase de desincronización: una cifra publicada que NO tiene generador ============================
#: `TD-1951`. El censo de arriba descubre por AST las guardas de la forma «el publicado **es** lo que `render()`
#: produce». Esa forma **no es la única** que sincroniza un documento con el árbol, y por eso el censo no las cubría
#: a todas: hay documentos escritos a mano cuya única guarda es que **una prueba vuelve a derivar una cifra** y la
#: compara con un entero escrito en la propia prueba. Si la cifra se mueve, el rojo no dice «el documento está
#: desincronizado»: dice «una aserción falló», y nadie sabe que hay un documento detrás.
#:
#: No se pueden regenerar: **no tienen función de escritura**. Se buscó y no existe. Por eso van en un registro
#: aparte y no en `GENERADOS`: declararlas ahí haría que `regenerar_todos()` prometiera algo que no puede hacer.
#:
#: Cada entrada dice: el documento, la cifra que publica, dónde está escrita esa misma cifra en una prueba, y de qué
#: ÁRBOL sale la medición que la prueba rehace. Ese último campo es el que importa: una medición que dice «sobre el
#: commit X» y lee el árbol de hoy envejece sola.
MEDIDOS_EN_UNA_PRUEBA = {
    "docs/PHASE4_PRESSURE_ROUTING.md": {
        "cifra": "69 sitios en `N1_PANTALLA` del commit base 75c6d06",
        "fijada_en": ("test_phase4_pressure_view.py::"
                      "test_b1_el_lote_es_el_subconjunto_de_menor_riesgo_del_orden_publicado"),
        "generador": None,
        "arbol_de_la_medicion": "el commit base 75c6d06, entero, desde TD-1950",
        "por_que_no_se_regenera": ("no tiene funcion de escritura: se busco en el arbol y no existe. El documento "
                                   "esta escrito a mano y su cifra se vuelve a derivar en la prueba"),
    },
}


# == 9 · de qué árbol sale una medición histórica: la contaminación que midió `TD-1950` ===========================
#: Por qué una medición «sobre el commit base» tiene que salir **entera** de ese commit. No es purismo: `text_pins`
#: y `pinned_literals` abren los `test_*.py` y `regression_*.py` del árbol que se les pasa, así que pasarles el
#: árbol de HOY cruza el censo de un commit con los arneses de otro. Medido: con los arneses del commit base salen
#: 21 sitios del censo con literal fijado y con los de hoy salen 23, y los dos de más los fijan arneses que **no
#: existen en el commit base**.
CONTAMINACION_DEL_ARBOL = (
    "una medicion historica que lee los arneses de hoy no es historica: cualquier linea que anada un test_*.py que "
    "abra un modulo de la aplicacion y compruebe un literal dentro de el mueve esa medicion, sin tocar nada suyo"
)


@functools.lru_cache(maxsize=None)
def base_tree(commit: str, root: str | None = None) -> pathlib.Path:
    """Los `.py` de la RAÍZ de `commit`, materializados en un directorio temporal. Sin red: `git archive`.

    Es lo que hace falta para que una medición «sobre el commit base» salga entera de ese commit: `text_pins` y
    `pinned_literals` necesitan un DIRECTORIO con los arneses, no un diccionario de fuentes.

    Un `git archive` por commit, cacheado. El directorio es de sólo lectura para esta capa: nada escribe en él.
    """
    base = pathlib.Path(root or RAIZ)
    listed = subprocess.run(["git", "ls-tree", "-r", "--name-only", commit], cwd=str(base),
                            capture_output=True, text=True)
    assert listed.returncode == 0, listed.stderr
    names = [name for name in listed.stdout.split() if name.endswith(".py") and "/" not in name]
    assert names, commit
    destino = pathlib.Path(tempfile.mkdtemp(prefix=f"mrs-arbol-{commit[:7]}-"))
    archivo = subprocess.run(["git", "archive", commit, "--"] + names, cwd=str(base), capture_output=True)
    assert archivo.returncode == 0, archivo.stderr[:400]
    with tarfile.open(fileobj=io.BytesIO(archivo.stdout)) as paquete:
        paquete.extractall(destino)
    return destino


def fija_literales(ruta: str, root: str | pathlib.Path | None = None) -> dict:
    """Si tocar `ruta` --un arnés-- crea o quita una FIJACIÓN DE TEXTO, que es el mecanismo medido de `TD-1950`.

    Un arnés fija texto cuando cumple las dos condiciones que `test_integration_cost_analysis.text_pins` exige:
    nombra el archivo de un módulo de la aplicación (`abre`) y comprueba que un literal largo está dentro de algo
    (`comprueba`). Las dos a la vez, porque una sola no fija nada.

    Esto es lo que la sonda de crecimiento **no** veía: su módulo `test_*` de prueba no abre ningún módulo ni
    comprueba ningún literal, así que medía que «un arnés nuevo no mueve ningún documento» y la conclusión era
    cierta sólo para arneses triviales. `test_transitional_retirement_analysis.py` es el contraejemplo real.
    """
    base = pathlib.Path(root or RAIZ)
    archivo = base / ruta
    vacio = {"ruta": ruta, "es_un_arnes": False, "abre": (), "comprueba": 0, "fija": False}
    if not (ruta.endswith(".py") and "/" not in ruta
            and (ruta.startswith("test_") or ruta.startswith("regression_"))):
        return vacio
    if not archivo.exists():
        return dict(vacio, es_un_arnes=True)
    try:
        arbol = ast.parse(archivo.read_text(encoding="utf-8", errors="replace"))
    except SyntaxError:                                         # pragma: no cover - hoy no hay ninguno
        return dict(vacio, es_un_arnes=True)
    constantes = [nodo.value for nodo in ast.walk(arbol)
                  if isinstance(nodo, ast.Constant) and isinstance(nodo.value, str)]
    # El mismo conjunto que `text_pins` llama `sources`: `application_modules` --raíz, sin prefijo de prueba y sin
    # `conftest`--. Se deriva por nombre y no se importa aquel arnés sólo por una lista.
    modulos = {nombre for nombre in constantes
               if nombre.endswith(".py") and "/" not in nombre and not nombre.startswith("test_")
               and nombre != "conftest.py" and (base / nombre).exists()}
    comprueba = [nodo for nodo in ast.walk(arbol)
                 if isinstance(nodo, ast.Compare) and len(nodo.ops) == 1 and isinstance(nodo.ops[0], ast.In)
                 and isinstance(nodo.left, ast.Constant) and isinstance(nodo.left.value, str)
                 and len(nodo.left.value) >= 8]
    return {"ruta": ruta, "es_un_arnes": True, "abre": tuple(sorted(modulos)), "comprueba": len(comprueba),
            "fija": bool(modulos) and bool(comprueba)}


# == 10 · la comprobación automática: UNA llamada que nombra el documento y su generador ==========================
#: Lo que el mandato pide automatizar, en una sola línea. No es una tolerancia ni un pin: compara byte a byte y
#: NOMBRA lo que hay que correr.
COMPROBACION = "python3.11 -c \"import test_derived_documents_analysis as d; print(d.comprobar())\""


def comprobar(root: str | pathlib.Path | None = None, *, documentos=None) -> dict:
    """Qué documentos derivados están desincronizados hoy, con su generador y el paso que los arregla.

    Es la llamada que va **después de cada integración**. Devuelve, sin ninguna tolerancia:

      * `desincronizados`: documento -> generador, clase y el `python3.11 -c` que lo regenera;
      * `conservados_por_ser_sellados`: los que NO se regeneran nunca, con la razón;
      * `medidos_en_una_prueba`: los que no tienen generador y cuya cifra vive en una aserción;
      * `no_se_pudieron_generar`: el generador reventó, con el error.

    `ok` es verdadero sólo si no hay ninguno desincronizado y ninguno que no se pueda generar.
    """
    base = pathlib.Path(root or RAIZ)
    rotos, fallaron = {}, {}
    for documento in sorted(documentos or GENERADOS):
        dato = GENERADOS[documento]
        if dato["clase"] == MEDICION_SELLADA:
            continue
        estado = sincronia(documento)
        if estado.get("error"):
            fallaron[documento] = {"generador": dato["genera"], "error": estado["error"]}
        elif estado["sincronizado"] is not True:
            rotos[documento] = {
                "generador": dato["genera"], "clase": dato["clase"], "guarda": dato["guarda"],
                "bloque": dato["bloque"], "fuente": dato["fuente"],
                "bytes_publicados": estado["bytes_publicados"], "bytes_generados": estado["bytes_generados"],
                "regenerar_con": (f"python3.11 -c \"import test_derived_documents_analysis as d; "
                                  f"print(d.regenerar('{documento}'))\""),
            }
    return {
        "ok": not rotos and not fallaron,
        "revisados": len([d for d in (documentos or GENERADOS) if GENERADOS[d]["clase"] != MEDICION_SELLADA]),
        "desincronizados": rotos,
        "conservados_por_ser_sellados": {d: GENERADOS[d]["por_que"] for d in NO_SE_REGENERAN},
        "medidos_en_una_prueba": {d: dato["fijada_en"] for d, dato in MEDIDOS_EN_UNA_PRUEBA.items()},
        "no_se_pudieron_generar": fallaron,
        "arbol": str(base),
        "como_se_arregla": REGENERACION,
    }


def dos_clases() -> dict:
    """Las dos clases que `TD-868` manda separar, con la cifra de cada una y lo que pasa si se confunden.

    Confundirlas falla en las DOS direcciones y por razones opuestas: tratar un indicador dinámico como una
    medición sellada deja un documento obsoleto que nadie regenera; tratar una medición sellada como un indicador
    dinámico **reescribe un registro**, que es lo que el contrato de versionado prohíbe.
    """
    selladas = {d: GENERADOS[d]["por_que"] for d in NO_SE_REGENERAN}
    dinamicos = {d: GENERADOS[d]["fuente"] for d in indicadores_dinamicos()}
    derivados = tuple(sorted(d for d, dato in GENERADOS.items()
                             if dato["clase"] == DERIVADO_DE_ENTRADAS_DECLARADAS))
    return {
        "total_con_generador": len(GENERADOS),
        "medicion_historica_sellada": {"cuantos": len(selladas), "cuales": selladas,
                                       "se_regeneran": False,
                                       "si_se_confunden": "regenerarlas REESCRIBE un registro sellado"},
        "indicador_dinamico": {"cuantos": len(dinamicos), "cuales": dinamicos, "se_regeneran": True,
                               "si_se_confunden": "no regenerarlos deja un documento obsoleto hasta la "
                                                  "certificacion"},
        "derivado_de_entradas_declaradas": {"cuantos": len(derivados), "cuales": derivados, "se_regeneran": True},
        "sin_generador_y_medidos_en_una_prueba": {"cuantos": len(MEDIDOS_EN_UNA_PRUEBA),
                                                  "cuales": tuple(sorted(MEDIDOS_EN_UNA_PRUEBA)),
                                                  "se_regeneran": False,
                                                  "por_que": "no tienen funcion de escritura"},
    }


# == 11 · la sonda honesta: un arnés que SÍ fija un literal ========================================================
#: El arnés de prueba que `crecimiento_del_arbol(prefijo_de_prueba=True)` escribe no abre ningún módulo ni comprueba
#: ningún literal, así que medía la pregunta equivocada: «¿un archivo `test_*` más mueve algo?» en vez de «¿un arnés
#: como los que de verdad se escriben mueve algo?». La respuesta a la primera es no; la de la segunda la midió la
#: realidad antes que esta capa, y es que sí.
SONDA_DE_FIJACION = "test_zz_sonda_de_fijacion.py"


def _sitio_sin_fijar(root: pathlib.Path) -> tuple:
    """Un sitio del censo que hoy NO está fijado, y un literal largo de dentro de su función. Medido, no elegido.

    Devuelve `(módulo, literal)`. Sirve para escribir una sonda que fija exactamente un sitio más, que es lo que un
    arnés nuevo hace sin querer.
    """
    import test_integration_cost_analysis as cost

    fuentes = cost.application_modules(root)
    fijados = set(cost.text_pins(fuentes, root))
    for sitio in cost.classification(cost.world(root)):
        if sitio["site"] in fijados:
            continue
        fuente = fuentes[sitio["module"]]
        arbol = ast.parse(fuente)
        definiciones = cost._definitions(arbol)
        for nodo in ast.walk(arbol):
            if not (isinstance(nodo, ast.Constant) and isinstance(nodo.value, str) and len(nodo.value) >= 8):
                continue
            if "\n" in nodo.value or '"' in nodo.value or "\\" in nodo.value:
                continue
            indice = fuente.find(nodo.value)
            if indice < 0:
                continue
            linea = fuente.count("\n", 0, indice) + 1
            if f"{sitio['module']}::{cost._owner(definiciones, linea)}" == sitio["site"]:
                return sitio["module"], nodo.value
    raise AssertionError("no se hallo ningun sitio del censo sin fijar con un literal largo propio")


def fijacion_de_un_arnes_nuevo(documentos=None, root: str | pathlib.Path | None = None) -> dict:
    """Escribe un arnés que FIJA un literal de un sitio del censo y mide qué documentos se mueven. No deja nada.

    Es la misma forma que `crecimiento_del_arbol`, con la diferencia que importa: la sonda cumple las dos
    condiciones de `text_pins`, así que mide el mecanismo real y no un archivo vacío.
    """
    base = pathlib.Path(root or RAIZ)
    objetivo = sorted(documentos or GENERADOS)
    modulo, literal = _sitio_sin_fijar(base)
    antes = {d: digesto_generado(d) for d in objetivo if GENERADOS[d]["clase"] != MEDICION_SELLADA}
    cuerpo = ('"""Sonda temporal de medicion: `fijacion_de_un_arnes_nuevo()` la crea y la borra."""\n'
              "import pathlib\n\n\n"
              "def test_sonda():\n"
              f"    fuente = (pathlib.Path(__file__).resolve().parent / {modulo!r}).read_text(encoding='utf-8')\n"
              f"    assert {literal!r} in fuente\n")
    sonda = base / SONDA_DE_FIJACION
    try:
        sonda.write_text(cuerpo, encoding="utf-8")
        despues = {}
        for d in antes:
            importlib.reload(importlib.import_module(GENERADOS[d]["genera"].rsplit(".", 1)[0]))
            despues[d] = digesto_generado(d)
    finally:
        sonda.unlink(missing_ok=True)
        for d in antes:
            importlib.reload(importlib.import_module(GENERADOS[d]["genera"].rsplit(".", 1)[0]))
    return {"sonda": SONDA_DE_FIJACION, "fija": f"{modulo} :: {literal}",
            "se_mueven": tuple(sorted(d for d in antes if antes[d] != despues[d])),
            "no_se_mueven": tuple(sorted(d for d in antes if antes[d] == despues[d]))}


# == 12 · hasta dónde llega el censo, medido y no prometido ========================================================
def cobertura_del_censo(root: str | pathlib.Path | None = None) -> dict:
    """Cuántos documentos de `docs/` cubre cada registro, y cuántos quedan fuera. La cota de `TD-1951`, con cifra.

    No pretende decir cuáles **deberían** estar: dice cuántos hay, cuántos tienen guarda declarada y cuántos un arnés
    nombra **por su ruta** y además lee archivos, que es el conjunto donde una guarda de sincronización puede
    esconderse. El resto queda declarado como **incompleto por construcción**: una cifra en un documento y un entero
    en una prueba se parecen a cualquier otro par de números, y no hay forma mecánica de distinguirlos sin falsos
    positivos.
    """
    base = pathlib.Path(root or RAIZ)
    documentos = sorted(p.name for p in (base / "docs").glob("*.md"))
    nombrados_y_leidos: dict = {}
    for ruta in sorted(base.glob("test_*.py")):
        texto = ruta.read_text(encoding="utf-8", errors="replace")
        try:
            arbol = ast.parse(texto)
        except SyntaxError:                                     # pragma: no cover - hoy no hay ninguno
            continue
        rutas = {n.value for n in ast.walk(arbol) if isinstance(n, ast.Constant) and isinstance(n.value, str)
                 and n.value.startswith("docs/") and n.value.endswith(".md")}
        if not rutas or not _lee_un_archivo(arbol):
            continue
        for nombrada in rutas:
            nombrados_y_leidos.setdefault(nombrada, []).append(ruta.name)
    declarados = set(GENERADOS) | set(MEDIDOS_EN_UNA_PRUEBA)
    fuera = tuple(sorted(d for d in nombrados_y_leidos if d not in declarados and "*" not in d))
    return {
        "documentos_en_docs": len(documentos),
        "con_generador_declarado": len(GENERADOS),
        "en_el_segundo_registro": len(MEDIDOS_EN_UNA_PRUEBA),
        "nombrados_por_ruta_y_leidos": len(nombrados_y_leidos),
        "fuera_de_los_dos_registros": len(fuera),
        "cuales_fuera": fuera,
        "limite": ("no es una lista de huecos: es la COTA donde una guarda de sincronizacion puede esconderse. La "
                   "mayoria de esos arneses leen un documento para comprobar que una frase esta, no para compararlo "
                   "byte a byte, y distinguirlos pide leer cada uno"),
    }
