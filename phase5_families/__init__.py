"""Fase 5 · las familias clínicas nuevas, sobre el MISMO núcleo común y apagadas por omisión.

QUÉ ES ESTE PAQUETE. La regla que gobierna la expansión de familias (encargo docente del 2026-12-22) es una sola:
*«cada familia debe utilizar el mismo núcleo fisiológico; no construyas motores independientes por enfermedad»*. Este
paquete es el carril donde se cumple: cada familia nueva entra como un **adaptador de desarrollo** que compone
**piezas certificadas del núcleo común** —sus escritores, sus interfaces de provenance, sus lectores de perfil— y
declara como **hueco** todo lo que el núcleo no sabe leer, en vez de rellenarlo con una segunda fisiología.

QUÉ NO ES, y es la mitad del contrato:

* **ningún adaptador de aquí está registrado.** `runtime_shadow_families.ADAPTERS` no se tocó y
  `runtime_shadow.LIVE_FAMILIES` sigue siendo `("gi_bleed", "opioid")`. Un adaptador de este paquete corre **fuera de
  línea**, por el mismo corredor de sombra que la capa de desarrollo ya usa, y ninguna sesión viva lo abre;
* **ninguna magnitud de aquí está elegida, calibrada ni aprobada.** Las que hacen falta para que un mecanismo se
  pueda medir son **provisionales**, con su fundamento escrito, sus alternativas y su sensibilidad en tres testigos,
  y ninguna es verdad clínica;
* **no edita `clinical_core/`.** Ni un archivo, ni una constante, ni un corte. Lo que necesita del núcleo lo
  **importa**;
* **no amplía ninguna autoridad.** `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`, ninguna concesión se tocó y
  ninguna pantalla lee nada de aquí;
* **no es una revisión.** Ninguna persona docente ha revisado ninguna trayectoria de este paquete.

POR QUÉ UN PAQUETE Y NO MÓDULOS EN LA RAÍZ. El censo sellado de módulos raíz de la aplicación cuenta los `*.py` de la
raíz que no empiezan por `test_`; un paquete no entra en ese censo y por tanto no mueve una cifra sellada.
"""
from __future__ import annotations

#: La identidad de esta capa, para que un registro diga con qué se midió.
LAYER_ID = "PHASE5_FAMILY_EXPANSION"
LAYER_VERSION = "P5-FAM-1"
DECISION_REFERENCE = ("encargo docente del 2026-12-22: «el desarrollo experimental de nuevas familias sin tener que "
                      "solicitar permiso por cada una», con la regla «cada familia debe utilizar el mismo núcleo "
                      "fisiológico; no construyas motores independientes por enfermedad»")

#: Lo que este paquete NO concede, por nombre. Un lector no tiene que inferirlo.
NOT_GRANTED = ("runtime authority", "a registered adapter", "a live shadow family", "resident visibility",
               "scoring", "the first pilot", "clinical validation", "an approved magnitude",
               "a faculty review of any trajectory")
EDITS_THE_CORE = False
REGISTERS_ANY_ADAPTER = False
WRITES_ANY_SCREEN = False
CHOSEN_MAGNITUDE = None
CLINICALLY_APPROVED = False

#: Las familias que esta etapa abre **para investigación y desarrollo**, con el estado de cada una. Abrir una familia
#: para desarrollo NO es integrar su autoridad fisiológica, que el encargo distingue explícitamente.
OPENED_FOR_DEVELOPMENT = {
    "opioid": "ya estaba en la sombra viva: esta etapa sólo le mide el control prolongado y la resedación",
    "hypoglycemia": "abierta para desarrollo: primer adaptador, sobre el sustrato cerebral de la Enmienda 5",
    "pulmonary_edema": "ya tenía adaptador registrado: esta etapa le da blanco en el núcleo a la VNI y a la "
                       "descongestión, en una copia de desarrollo",
    "anaphylaxis": "abierta para desarrollo: la familia distributiva, elegida con la medición al lado",
    "pneumonia": "abierta para desarrollo: la SEXTA familia, elegida midiendo qué mecanismo común estrena "
                 "(`sixth_census.the_sixth()`); estrena tres acoplamientos comunes que ninguna familia disparaba",
}


def statement() -> dict:
    """Lo que esta capa es y lo que no concede, como datos."""
    return {"layer": LAYER_ID, "version": LAYER_VERSION, "decision": DECISION_REFERENCE,
            "edits_the_core": EDITS_THE_CORE, "registers_any_adapter": REGISTERS_ANY_ADAPTER,
            "writes_any_screen": WRITES_ANY_SCREEN, "chosen_magnitude": CHOSEN_MAGNITUDE,
            "clinically_approved": CLINICALLY_APPROVED, "not_granted": list(NOT_GRANTED),
            "opened_for_development": dict(OPENED_FOR_DEVELOPMENT)}


def fingerprint(payload) -> str:
    """La huella de una medición: su contenido canónico, para que un documento no repita una cifra a mano.

    Dos corridas de la misma medición dan la misma huella; una cifra que cambie la cambia. No es un registro sellado
    ni se indexa: es el control de que lo publicado y lo medido son lo mismo.
    """
    import hashlib
    import json
    body = json.dumps(payload, sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(body.encode("utf-8")).hexdigest()
