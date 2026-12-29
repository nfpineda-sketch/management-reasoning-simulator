"""Fase 8 · la arquitectura cronotrópica: ocho cantidades separadas, **sin ninguna magnitud nueva**.

QUÉ ES ESTE PAQUETE. El punto 3 del mandato del 2026-12-29 pide separar «el estado fisiológico previo al encuentro,
la frecuencia intrínseca, la frecuencia observada, la compensación simpática, la reserva cronotrópica, el ritmo, la
conducción y la frecuencia de escape», reutilizando los mecanismos comunes existentes, sin inventar valores basales
porque el caso sólo declare una frecuencia observada, y con variantes experimentales, pruebas de invariancia,
análisis de sensibilidad e itinerario de integración.

SEIS DE LAS OCHO YA TIENEN SITIO, así que esta etapa **cierra lo que falta y conecta las entradas**; no construye
una segunda arquitectura al lado de la que existe. La observada, la intrínseca (con su banda candidata de
incertidumbre, 60 / 80 / 100, «never identified»), la compensación simpática (`aux.sympathetic_drive`, que llega a
la frecuencia y **varía entre pacientes**), la reserva cronotrópica (el campo de la Enmienda 4, que ningún caso
declara), el ritmo y el escape (`RhythmState`, `collapse_architecture.AVB`) están todos en el núcleo. La corrección
del 2026-12-29 por la noche (FD-RATE3-02, `docs/PHASE7_ARRIVAL_RATE_DISCREPANCY.md` §2) es explícita: **el canal
simpático sí existe y lo que falta es su entrada**.

EL DEFECTO QUE ESTA CAPA NOMBRA, entonces, no es un canal ausente: es que **tres cantidades distintas se presentan
como una**.

1. **la parte informada** (`heart_rate_decomposition['arrival_sympathetic_bpm']`) es una **resta** contra el basal
   con respaldo: cuando el basal se lee de la observada vale `0.0`, y eso no es una medición de la fisiología sino
   la consecuencia aritmética del respaldo. De una hemorragia digestiva con 124 /min el modelo no dice «no sé cuánta
   de esta taquicardia es compensación»: dice «la compensación simpática de llegada es cero»;
2. **el impulso fisiológico** (`aux.sympathetic_drive`) sale de las entradas del estado, y en el asma vale `0.0000`
   mientras la parte informada vale 52 /min;
3. **el incremento que llega a la frecuencia** (`sympathetic_increment`, topado por la reserva) es la única de las
   tres que mueve el pulso.

Medido sobre pacientes: (1) y (3) discrepan en **52,0 /min** en el asma y en **36,4 /min** en la embolia, y el
propio núcleo informa esa diferencia como `mismatch_bpm` sin absorberla, que es lo correcto. Y lo que mantiene el
impulso del asma en cero son **las entradas**: `distress_to_sympathetic_gain` está UNSET y el distress de llegada
vale 0 en los diez pacientes medidos.

EL CONTRATO, que es la mitad del valor y es el mismo que el de `phase6_mechanisms`:

* **no edita `clinical_core/`.** Ni un archivo, ni una constante, ni un corte: la Enmienda 8 del linaje **no se
  abre** aquí. Lo que necesita del núcleo lo **importa** y lo **compone** desde esta capa, que es el veredicto de
  gobernanza A que ya se aplicó a `runtime_tone_support`. La inserción candidata que **sí** haría falta para
  llevarlo al núcleo está declarada, con su ida y vuelta probada byte a byte, en `insertion.py`, y **no aplicada**;
* **apagada por omisión.** `baseline_rule` entra `None`: sin regla no hay lector, y lo que el núcleo produce es
  exactamente lo que producía, comprobado por una prueba de invariancia sobre los dos pacientes de la familia
  migrada, 61 derivadas y 61 estados, fila por fila;
* **ningún valor basal inventado.** Un caso que sólo declara la observada **sigue corriendo**, con el mismo número
  que hoy, pero bajo un respaldo de ejecución **con nombre** (`OBSERVED_READ_AS_BASELINE_EXECUTION_FALLBACK`) y con
  su estado de declaración en **desconocido**. Lo que cambia no es la cifra: es lo que el modelo **afirma** de ella;
* **ninguna magnitud nueva.** Una prueba de AST lo comprueba sobre la fuente: los únicos literales numéricos que
  estos módulos declaran son `0.0` y `1.0`. Los tres testigos del análisis de sensibilidad se **leen** de
  `clinical_core.gi_reference.RESTING_HR`, que la propia familia ya declaraba, y **ninguno está elegido**;
* **no amplía ninguna autoridad.** `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`, ninguna concesión se tocó,
  ninguna instantánea se tocó, ninguna pantalla lee nada de aquí y el piloto sigue pospuesto;
* **no es una validación.** Ninguna persona docente ha revisado ninguna trayectoria de este paquete. La elección de
  un basal, de una ruta de compensación y de una reserva son decisiones docentes, y están registradas como tales.

POR QUÉ UN PAQUETE Y NO MÓDULOS EN LA RAÍZ. El censo sellado de módulos raíz cuenta los `*.py` de la raíz que no
empiezan por `test_`; un paquete no entra en ese censo y por tanto no mueve una cifra sellada. Mismo motivo que
`phase5_families/` y `phase6_mechanisms/`.
"""
from __future__ import annotations

#: La identidad de esta capa, para que un registro diga con qué se midió.
LAYER_ID = "PHASE8_CHRONOTROPIC_ARCHITECTURE"
LAYER_VERSION = "P8-CHRONO-1"

#: El estado de todo lo que vive aquí. No hay otro.
STATUS = "EXPERIMENTAL_CANDIDATE_OFF_BY_DEFAULT_NOT_CLINICALLY_VALIDATED"

#: Las ocho cantidades del punto 3, en el orden en que el mandato las nombra. Es el índice de la arquitectura: cada
#: una tiene su sitio declarado en `architecture.WHERE_EACH_QUANTITY_LIVES` y su estado por paciente en la lectura.
QUANTITIES = ("pre_encounter_state", "intrinsic_rate", "observed_rate", "sympathetic_compensation",
              "chronotropic_reserve", "rhythm", "conduction", "escape_rate")
