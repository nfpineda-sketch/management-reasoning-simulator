"""Fase 6 · mecanismos candidatos **ejecutables**, sobre el mismo núcleo común y apagados por omisión.

QUÉ ES ESTE PAQUETE. El mandato del 2026-12-28 pide pasar de medir limitaciones a **implementar** mecanismos
candidatos de conducción, potasio, consciencia, colapso y lactato, «con mecanismos desactivados por omisión cuando
corresponda» y conservando «el núcleo certificado y los registros históricos». Este paquete es ese carril: código que
**corre**, no un arnés que describe.

EL CONTRATO, que es la mitad del valor:

* **no edita `clinical_core/`.** Ni un archivo, ni una constante, ni un corte. Lo que necesita del núcleo lo
  **importa**, y cuando necesita extender una primitiva la **compone** o la subclasifica desde esta capa, como ya hizo
  `runtime_tone_support` con el escritor de norepinefrina (veredicto de gobernanza A, sin enmienda nueva);
* **apagado por omisión.** Cada mecanismo tiene su propio interruptor y su valor neutro es «como hoy»: con todo
  apagado, lo que el núcleo produce es **byte por byte** lo que producía, comprobado por prueba de invariancia;
* **ninguna magnitud elegida.** Las constantes que un mecanismo necesita para poder medirse son **comunes** y
  **provisionales**, con su fundamento escrito y su sensibilidad en tres testigos. Ninguna es verdad clínica y ninguna
  se ajusta por familia para obtener el resultado esperado;
* **el motor heredado no es la referencia fisiológica.** Donde los dos motores difieren, se mide dónde está la
  limitación de cada uno; no se calibra el núcleo para reproducir la sala;
* **no amplía ninguna autoridad.** `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`, ninguna concesión se tocó,
  ninguna pantalla lee nada de aquí y el piloto sigue pospuesto;
* **no es una validación.** Ninguna persona docente ha revisado ninguna trayectoria de este paquete, y la
  calibración, la selección y la validación clínica son decisiones agrupadas aparte.

POR QUÉ UN PAQUETE Y NO MÓDULOS EN LA RAÍZ. El censo sellado de módulos raíz cuenta los `*.py` de la raíz que no
empiezan por `test_`; un paquete no entra en ese censo y por tanto no mueve una cifra sellada. Mismo motivo que
`phase5_families/`.
"""
from __future__ import annotations

#: La identidad de esta capa, para que un registro diga con qué se midió.
LAYER_ID = "PHASE6_CANDIDATE_MECHANISMS"
LAYER_VERSION = "P6-MECH-1"

#: El estado de todo lo que vive aquí. No hay otro.
STATUS = "EXPERIMENTAL_CANDIDATE_OFF_BY_DEFAULT_NOT_CLINICALLY_VALIDATED"

#: Los interruptores. Todos apagados; encenderlos es cosa de un experimento, nunca de la aplicación.
SWITCHES = ("lactate_arrival_excess", "consciousness_pharmacological", "consciousness_substrate",
            "collapse_alternative", "potassium_channel", "conduction", "rhythm_transition",
            "haemorrhage_declared_deficit")
