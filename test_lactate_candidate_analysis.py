"""Candidato de lactato: las ocho cantidades, separadas y con su procedencia (`TD-548`).

**Dónde vive.** En la capa de prueba, con el prefijo `test_`, como los demás arneses de análisis de sólo lectura
del proyecto (FD-FAM2, FD-MECH2): así queda **fuera del censo de módulos raíz de la aplicación**, que sigue en 369,
y la garantía de que la aplicación no alcanza ningún módulo `test_*` ni el núcleo (`TD-505`) no se toca. No es un
archivo de pruebas: no define ninguna, y `test_lactate_candidate.py` es quien lo ejercita.

**Qué es.** Una capa de **desarrollo**, fuera de `clinical_core/`, que **sólo lee** lo que el núcleo común ya calcula y
lo presenta como las ocho cantidades que el mandato del 2026-12-28 pide distinguir. No introduce ninguna regla del
tipo «transfusión → el lactato baja», no elige ninguna magnitud, no escribe ningún canal, no tiene autoridad y no está
cableada a ninguna pantalla.

**Por qué no hace falta física nueva.** El núcleo ya resuelve la evolución del lactato **como consecuencia del
estado**, con dos constantes que ya existen y ninguna añadida:

- la producción lee la **deuda acumulada** `D`, no el déficit del minuto (`derived.lactate_after_minute`, `KD-S1`);
- la deuda acumula mientras hay déficit y **se salda de primer orden** sólo en un minuto sin déficit
  (`integration._oxygen_debt`, `P2I-2AC`/`P2I-2AD`);
- el aclaramiento del lactato es de primer orden sobre el exceso visible.

De esas tres reglas, ya certificadas, **se sigue** lo que el mandato quiere: el pico de lactato llega **después** de
la recuperación hemodinámica, el desacople entre una y otra es medible, un volumen sin contenido no recupera, y un
lactato casi normal puede convivir con un paciente que no se recuperó. Nada de eso se programó aquí: se **mide**.

**Las ocho cantidades y de dónde sale cada una.**

| # | cantidad | de dónde | común o del paciente |
|---|---|---|---|
| 1 | concentración basal | `derived.lactate_baseline(anchors)` | **común**: una convención del modelo, igual para todos |
| 2 | exceso al inicio del encuentro | `aux.lactate_excess_mmol_l` del estado de llegada | **del paciente**: lo declara el caso |
| 3 | producción durante el encuentro | `debt_to_lactate_gain × D` | ganancia **común**; `D` es del curso |
| 4 | aclaramiento | `exceso / lactate_clearance_tau_min` | constante **común** |
| 5 | déficit actual de entrega | `derived.oxygen_balance(...).effective_deficit` | mecanismo **común** |
| 6 | deuda acumulada | `state.D` | mecanismo **común**, valor del curso |
| 7 | recuperación tras las intervenciones | **derivada aquí**: el primer minuto desde el cual el déficit ya no vuelve | mecanismo **común** |
| 8 | desacople hemodinámico ↔ metabólico | **derivada aquí**: minutos entre (7) y el primer minuto desde el cual la producción ya no supera al aclaramiento | mecanismo **común** |

Las dos últimas son las que **no tenían nombre**: no son física nueva, son lecturas del mismo estado.

**Lo que este módulo NO hace.** No elige el exceso de llegada de ningún caso, no cambia ninguna constante, no propone
que las constantes difieran por familia —hoy difieren, `TD-545`, y eso es una decisión docente abierta—, no toca el
motor heredado, no calibra el núcleo contra él y no afirma que el lactato mida el éxito del tratamiento.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

from clinical_core import derived as dv

#: La procedencia de cada cantidad: mecanismo común del núcleo, o declaración del caso.
COMUN = "MECANISMO_COMUN"
DEL_PACIENTE = "DECLARADO_POR_EL_CASO"

PROCEDENCIA = {
    "basal": COMUN,
    "exceso_de_llegada": DEL_PACIENTE,
    "produccion": COMUN,
    "aclaramiento": COMUN,
    "deficit_de_entrega": COMUN,
    "deuda": COMUN,
    "recuperacion_hemodinamica": COMUN,
    "desacople": COMUN,
}


@dataclass(frozen=True)
class Minuto:
    """Las seis cantidades que existen minuto a minuto. Las dos restantes son del curso entero."""

    minuto: int
    basal: float
    exceso: float
    produccion: float
    aclaramiento: float
    deficit_de_entrega: float
    deuda: float
    balance: str

    @property
    def concentracion(self) -> float:
        """Lo que se mediría: la basal más el exceso. El núcleo guarda el exceso, no la concentración."""
        return self.basal + self.exceso

    @property
    def sube(self) -> bool:
        return self.produccion > self.aclaramiento


@dataclass(frozen=True)
class Curso:
    """Un curso completo y las dos cantidades que sólo existen mirándolo entero."""

    minutos: tuple[Minuto, ...]
    recuperacion_hemodinamica: int | None
    recuperacion_metabolica: int | None

    @property
    def desacople(self) -> int | None:
        """Minutos entre la recuperación hemodinámica y la metabólica. `None` si alguna no ocurre."""
        if self.recuperacion_hemodinamica is None or self.recuperacion_metabolica is None:
            return None
        return self.recuperacion_metabolica - self.recuperacion_hemodinamica

    @property
    def pico(self) -> Minuto:
        return max(self.minutos, key=lambda m: m.exceso)

    @property
    def se_recupero(self) -> bool:
        return self.recuperacion_hemodinamica is not None


def minuto_de(state, anchors, profile) -> Minuto:
    """Las seis cantidades de un minuto, **leídas** del núcleo: ninguna se recalcula aquí."""
    derivado = dv.derive(state, anchors, profile)
    balance = dv.oxygen_balance(dv.effective_delivery(derivado.delivery_rel, anchors),
                                anchors.metabolic_demand_baseline, profile.oxygen_extraction_reserve)
    exceso = dv.lactate_excess(state)
    return Minuto(
        minuto=state.minute,
        basal=dv.lactate_baseline(anchors),
        exceso=exceso,
        produccion=profile.debt_to_lactate_gain * state.D,
        aclaramiento=exceso / profile.lactate_clearance_tau_min,
        deficit_de_entrega=balance.effective_deficit,
        deuda=state.D,
        balance=balance.state,
    )


def curso_de(states: Sequence, anchors, profile) -> Curso:
    """El curso entero, con las dos recuperaciones derivadas.

    **Recuperación hemodinámica**: el primer minuto desde el cual el déficit de entrega ya **no vuelve**. No basta con
    que el déficit toque cero una vez —un cristaloide lo consigue y lo pierde—: tiene que quedarse.

    **Recuperación metabólica**: el primer minuto desde el cual la producción ya **no supera** al aclaramiento, es
    decir desde el cual el lactato sólo puede bajar. Se mide sobre la misma condición que el núcleo usa para moverlo,
    no sobre un umbral de concentración elegido.
    """
    minutos = tuple(minuto_de(s, anchors, profile) for s in states)
    hemo = next((m.minuto for i, m in enumerate(minutos)
                 if all(x.deficit_de_entrega == 0.0 for x in minutos[i:])), None)
    meta = next((m.minuto for i, m in enumerate(minutos)
                 if all(not x.sube for x in minutos[i:] if x.minuto > 0)), None)
    return Curso(minutos=minutos, recuperacion_hemodinamica=hemo, recuperacion_metabolica=meta)


def lo_que_no_demuestra(curso: Curso) -> dict:
    """Las razones, medidas sobre este curso, por las que el lactato **no** es una medida de éxito terapéutico.

    Devuelve hechos, nunca un juicio: cada clave es una conducta que el curso exhibe o no.
    """
    sin_cero = [m for m in curso.minutos if m.minuto > 0]
    return {
        # El lactato sigue subiendo después de que la hemodinamia se recuperó: tratar bien y ver empeorar el número.
        "sube_despues_de_recuperarse": bool(
            curso.recuperacion_hemodinamica is not None
            and any(m.sube for m in sin_cero if m.minuto > curso.recuperacion_hemodinamica)),
        # El pico llega después de la recuperación hemodinámica.
        "el_pico_llega_despues": bool(
            curso.recuperacion_hemodinamica is not None and curso.pico.minuto > curso.recuperacion_hemodinamica),
        # Un exceso bajo con el paciente sin recuperar: el número tranquiliza y el estado no lo justifica.
        "exceso_bajo_sin_recuperacion": bool(
            not curso.se_recupero and max(m.exceso for m in curso.minutos) < 0.5),
        # Y al revés: el exceso más alto del curso no coincide con el peor déficit.
        "el_peor_deficit_no_es_el_peor_lactato": bool(
            curso.pico.minuto != max(sin_cero, key=lambda m: m.deficit_de_entrega).minuto) if sin_cero else False,
    }


# == La fracción aclarable del lactato de llegada ================================================================
#
# `anchors.arrival_lactate_excess` es, literalmente, la cantidad 2 del mandato: «exceso de lactato al inicio del
# encuentro». Ya existe como campo **por paciente**, el núcleo exige declarar su fuente, y en los **dos** casos de
# hemorragia digestiva vale **0,0**. Con 0,0 la basal a la que tiende el aclaramiento es la propia cifra de llegada,
# de modo que el lactato del núcleo **sólo puede subir**: un paciente completamente reanimado conserva 4,40 para
# siempre. Esa es la limitación, y **no está en el mecanismo**: está en la declaración del caso.
#
# Barrido medido sobre los dos casos (`test_lactate_candidate.py`, sección G), con y sin transfusión precoz:
#
# | exceso declarado | sin tratar | transfundido al minuto 10 |
# |---|---|---|
# | 0,0 (hoy) | sube | **no baja nunca** |
# | 0,4 – 1,6 | **sube** | **baja** |
# | ≥ 2,0 | **baja sin tratamiento** | baja |
#
# La frontera cae entre 1,6 y 2,0 **en los dos casos por igual**, aunque sus cifras de llegada difieran (4,40 y
# 3,40): la determina el mecanismo común, no el paciente. Eso es lo que hace defendible la región sin elegir un
# punto dentro de ella.
#
#: Región candidata, **medida y no elegida**: el intervalo del exceso de llegada en el que las dos conductas son
#: correctas a la vez. Ningún punto está elegido, calibrado ni aprobado; es material para decisión docente.
REGION_FRACCION_ACLARABLE = (0.4, 1.6)

#: Los tres testigos de prueba de esa región, con la convención del proyecto. **Ninguno elegido.**
TESTIGOS = {"LOW": 0.4, "CENTER_REFERENCE": 1.0, "HIGH": 1.6}

#: Lo que hoy declaran los dos casos de hemorragia digestiva.
DECLARADO_HOY = 0.0

ESTADO_DE_LA_REGION = "CANDIDATE_MEASURED_NOT_CHOSEN_PENDING_FACULTY_DECISION"


def con_exceso_declarado(anchors, exceso: float):
    """Las mismas anclas con otro exceso de llegada, declarado como **sonda sintética**.

    Sólo para experimentos de desarrollo: el núcleo rechaza una magnitud que no nombre su fuente, y aquí la fuente
    es explícitamente `synthetic_probe`. No elige nada ni toca el caso publicado.
    """
    import dataclasses

    from clinical_core.state import FrozenRecord

    declarado = dict(anchors.declared.items())
    if exceso != DECLARADO_HOY:
        declarado["arrival_lactate_excess"] = "synthetic_probe"
    return dataclasses.replace(anchors, arrival_lactate_excess=float(exceso),
                               declared=FrozenRecord(declarado))
