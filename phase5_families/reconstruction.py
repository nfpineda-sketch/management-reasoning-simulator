"""La reconstrucción y la serialización de las familias de la Fase 5, **por el punto de extensión del núcleo**.

Punto 5 del mandato del 2026-12-28: «Investiga cómo completar su reconstrucción y serialización sin duplicar
mecanismos ni introducir una arquitectura paralela permanente.»

QUÉ FALTABA, Y POR QUÉ NO HACÍA FALTA ARQUITECTURA NUEVA
---------------------------------------------------------
`TD-549` dejó el defecto medido: `clinical_core.integration.from_spec` levantaba
`ProvenanceError: no contributor type 'p5_anaphylactic_reaction'`, así que un encuentro de las tres familias se podía
**correr** pero no **reconstruir**. Parecía exigir un deserializador propio de la capa, es decir justo la arquitectura
paralela que el mandato prohíbe.

No lo exigía. El núcleo **ya publica** su punto de extensión —`integration.register`, un decorador que inscribe una
clase por su `type_name`— y la capa de la Fase 3 **ya lo usa**: `runtime_tone_support.NorepinephrineRateHistory` vive
fuera de `clinical_core/` y está en el registro del núcleo desde el 2026-11-18. El patrón estaba sancionado y probado;
lo único que pasaba es que las nueve clases de la Fase 5 declaraban su `type_name` y **no llamaban al decorador**.

Por eso la reparación es de **una línea por clase** y no de un módulo: ocho tipos inscritos, cero mecanismos
duplicados, cero deserializadores nuevos, `clinical_core/` sin editar.

QUÉ AÑADE ESTE MÓDULO, Y QUÉ NO
--------------------------------
Lo que queda por resolver es de **importación**, no de diseño: `from_spec` importa los módulos del propio núcleo para
garantizar que sus tipos estén inscritos, y no puede importar los de la Fase 5 sin que el núcleo dependa de una capa
que está por encima de él —lo que sí sería una inversión indebida—. Así que este módulo es **un solo punto de
entrada** que importa las familias y **delega** en `from_spec`. No reimplementa nada: si el núcleo cambia su formato,
esto lo sigue sin enterarse.

No es una arquitectura permanente, y se nota en que **se puede borrar**: el día que una familia de la Fase 5 se
promueva al núcleo, sus tipos se inscriben allí y este módulo deja de tener contenido propio.
"""
from __future__ import annotations

LAYER_ID = "PHASE5_FAMILY_RECONSTRUCTION"

#: Los módulos cuyas clases hay que importar para que su inscripción ocurra. No es un registro paralelo: es la lista
#: de importaciones, y el registro sigue siendo el del núcleo.
#: 2026-12-28: `phase5_families.bradycardia` se añadió el mismo día con dos contribuyentes de potasio y NO quedó
#: declarada aquí, así que `reconstruction_report()` devolvía ocho tipos cuando corría sola y dos «inesperados» cuando
#: otro arnés la había importado antes: un fallo que dependía del orden de los archivos. Se declara.
FAMILY_MODULES = ("phase5_families.distributive", "phase5_families.hypoglycaemia",
                  "phase5_families.febrile_infection", "phase5_families.edema_support",
                  "phase5_families.bradycardia", "phase5_families.trauma_haemorrhage")

#: Los tipos que estos módulos inscriben, declarados para que una prueba pueda comprobar que están todos y sólo ellos.
#: 2026-12-31 (`TD-1100`): los tres del trauma se declaran **en el mismo cambio** que los inscribe, que es
#: exactamente lo que la bradicardia no hizo y por lo que el informe dependía del orden de los archivos.
DECLARED_TYPES = ("p5_adrenaline_vasoconstrictor_support", "p5_anaphylactic_reaction", "p5_antipyretic",
                  "p5_declared_potassium", "p5_dextrose_bolus", "p5_febrile_infection", "p5_glycaemic_fall",
                  "p5_haemorrhage_control", "p5_intramuscular_adrenaline", "p5_non_invasive_ventilation",
                  "p5_potassium_correction", "p5_tranexamic_acid", "p5_trauma_haemorrhage")

PROVENANCE = {
    "mechanism": "THE_CORES_OWN_PUBLIC_register_DECORATOR_NO_PARALLEL_DESERIALIZER",
    "precedent": "runtime_tone_support.NorepinephrineRateHistory_HAS_DONE_THIS_SINCE_2026-11-18",
    "core_edited": "NO",
    "removable": "WHEN_A_FAMILY_IS_PROMOTED_ITS_TYPES_REGISTER_IN_THE_CORE_AND_THIS_MODULE_LOSES_ITS_CONTENT",
}


def ensure_registered() -> tuple:
    """Importa las familias para que sus tipos queden inscritos en el registro **del núcleo**. Idempotente."""
    import importlib
    for nombre in FAMILY_MODULES:
        importlib.import_module(nombre)
    from clinical_core.integration import _REGISTRY
    return tuple(sorted(t for t in _REGISTRY if t.startswith("p5_")))


def from_spec(spec):
    """Reconstruye un contribuyente de la Fase 5 **delegando** en el núcleo. No reimplementa el formato."""
    ensure_registered()
    from clinical_core.integration import from_spec as core_from_spec
    return core_from_spec(spec)


def round_trip(contributor):
    """`to_spec` del núcleo y vuelta por el mismo camino: la serialización ya existía en el núcleo y se usa tal cual."""
    return from_spec(contributor.to_spec())


def reconstruction_report() -> dict:
    """Qué tipos se inscriben, cuáles se declaran y si alguno falta o sobra. Sin elegir ni ocultar nada."""
    inscritos = ensure_registered()
    return {
        "layer": LAYER_ID,
        "declared": DECLARED_TYPES,
        "registered": inscritos,
        "missing": tuple(t for t in DECLARED_TYPES if t not in inscritos),
        "unexpected": tuple(t for t in inscritos if t not in DECLARED_TYPES),
        "provenance": dict(PROVENANCE),
    }
