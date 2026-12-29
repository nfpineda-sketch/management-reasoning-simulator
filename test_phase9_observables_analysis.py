"""Los dos observables del punto 7: el lactato (producción y aclaramiento) y la PaCO₂ publicada.

*[2026-12-29, punto 7 del mandato: «Publicación de PaCO₂ y otros observables fundamentados» y «Lactato, producción
y aclaramiento».]*

**Dónde vive, y por qué aquí.** En la capa de prueba, con el prefijo `test_`, como los demás arneses de análisis de
sólo lectura del proyecto (`test_lactate_candidate_analysis.py`, FD-FAM2, FD-MECH2): así queda **fuera del censo de
módulos raíz de la aplicación**, que sigue en **370**, y no añade un paquete de sólo desarrollo, de modo que la
guarda de aislamiento no cambia de superficie. No define ninguna prueba; `test_phase9_observables.py` la ejercita.

**Lo que esta capa es.** Una capa de desarrollo **fuera** de `clinical_core/` que **sólo lee**. No escribe ningún
canal, no declara ninguna ganancia, no elige ninguna magnitud, no tiene autoridad, no está cableada a ninguna
pantalla y no llama a ninguna IA ni a la red.

EL INVENTARIO, QUE ES LO PRIMERO QUE EL ENCARGO PIDE
----------------------------------------------------
**Lactato: los dos términos existen y están separados.** `clinical_core.derived.lactate_after_minute` es

    X' = X + k · D − X / τ_L

con `k = debt_to_lactate_gain` (producción) y `τ_L = lactate_clearance_tau_min` (aclaramiento). No es una sola
cantidad: son dos términos con dos parámetros propios, y desde P2I-2AD la producción **no** escala con ninguna de
las dos constantes de tiempo. Lo que mueve el lactato hoy es la **deuda acumulada** `D`, un stock, mientras que la
carga ácida del mismo agotamiento lee el **déficit del minuto**, un flujo (`TD-372`).

**PaCO₂: existe entera y ya está publicada.** `clinical_core.derived.respiration` devuelve diez cantidades, PaCO₂ y
pH entre ellas, y `runtime_respiratory_view.respiratory_view` las publica desde el 2026-12-29 (`TD-605`). **No hay
nada que construir**, y esta capa no construye nada: mide su **cobertura**, que es lo único que faltaba por medir.

LO QUE OTRA LÍNEA YA MIDIÓ, Y ESTA CAPA NO REHACE
--------------------------------------------------
`docs/PHASE9_GI_DOMAIN_SEQUENCE.md` (rama `phase-9-gi-domain-sequence`) midió el mismo terreno el mismo día. Lo suyo
se da por medido y **no se repite**:

* **el equilibrio ácido-base no existe en ninguno de los dos motores para esta familia** (`GI-D3`): un solo valor
  distinto en 117 lecturas de pH, PaCO₂ y HCO₃, con el pH inmóvil en 7,33 durante dos horas;
* **el lactato del núcleo es invisible a 60 minutos** (`GI-D4`): +0,0455 mmol/L, es decir 4,4 → 4,4, cero minutos de
  cambio visible, contra 5,1 del motor heredado;
* **el lactato no tiene dónde aterrizar** (`GI-D5`): `lactate_mmol_l` no está en `state["observable"]`, el único
  mecanismo de escritura escribe ahí y nada más, y el laboratorio se recalcula a pedido desde el estado oculto. Es
  **arquitectura**, y bloquea el dominio antes que cualquier cifra;
* **la PaCO₂ de llegada del asma no se lee del caso** sino de `paco2_reference_mmhg` / W: declarado y no reparado.

Esta capa **no abre ninguna decisión nueva**: sus mediciones se añaden a `GI-D3` y a `GI-D4`, y a la decisión ya
abierta «qué parte del lactato de llegada es reversible».

LO QUE ESTA CAPA MIDE Y NADIE HABÍA MEDIDO
-------------------------------------------
1. **La señal terapéutica del lactato del núcleo es un solo número**, y es independiente del exceso de llegada: la
   separación entre un paciente transfundido y uno que sigue sangrando. Al minuto 60 —la hora con la que se juzga
   una reanimación— vale **0,0431 mmol/L** en el punto comprometido, y entre **0,0243 y 0,0670** en los tres
   rincones. Un laboratorio informa el lactato con una décima.
2. **La región `(0,4 ; 1,6)` de `TD-548` es la región de 240 minutos, no la del encuentro.** Al horizonte del
   encuentro, 120 minutos, la frontera cae en **0,3490** y los tres testigos quedan **fuera**.
3. **Un paciente que sigue sangrando y no recibe nada tiene el lactato BAJANDO durante la primera hora y media**,
   con el mínimo en el minuto 63 a 100 según el testigo. Dentro del encuentro nunca se le ve subir.
4. **Con lo que los casos declaran hoy el lactato no baja nunca**: en 240 minutos, en los cuatro brazos y en los dos
   pacientes, nunca queda por debajo del valor de llegada.
5. **El signo de la respuesta del lactato lo decide `τ_L`**, una magnitud provisional sin valor elegido: fijado el
   rincón y movida sólo `τ_L` por su propia banda declarada, el signo cambia en 5 de los 6 pares rincón × paciente
   (el sexto, `lower` del caso femenino, llega a −0,06 y no cruza).
6. **La ganancia «que no hay que inventar» de la alternativa está indefinida en 14 de los 15 casos**, porque el
   déficit de llegada vale cero en todos menos uno.
7. **El arribo de la familia de ACS dejó de declarar la fracción reversible de su lactato** el 2026-12-29, de modo
   que las seis trayectorias de ACS tienen hoy el mismo defecto que las dos de la hemorragia digestiva.
8. **La PaCO₂ publicada no es legible en la hemorragia digestiva**, que es la única familia con autoridad viva de
   desarrollo: su perfil comprometido deja los tres parámetros de P2K-2 sin declarar. De los trece casos en que sí
   es legible, **once** reproducen exactamente la PaCO₂ de llegada escrita; los dos del asma no —95,625 y 48,692
   contra **51 y 31** declarados—, porque con la mecánica respiratoria encendida (P2S-2) la PaCO₂ sale de
   `paco2_reference_mmhg` (40,0, `PROVISIONAL`) dividido por W y **no lee la PaCO₂ que el caso declara**. Es
   conducta declarada y **no reparada**, y la midió antes la línea de `docs/PHASE9_GI_DOMAIN_SEQUENCE.md`.

PROCEDENCIA DE CADA CIFRA
--------------------------
El encargo exige separar evidencia publicada, inferencia y decisión de modelado. Cada medición de este módulo lleva
su clase en `PROCEDENCIA_DE_LAS_CIFRAS`, y ninguna cifra de este módulo es una magnitud propuesta.

LO QUE ESTA CAPA **NO** HACE
-----------------------------
No elige ni calibra ninguna magnitud, no cambia el término de producción, no abre ninguna enmienda, no edita
`clinical_core/`, el lector, `validation/`, los baselines, `clinical_cases.py`, las concesiones, las instantáneas,
`app.py` ni ningún registro sellado, no reescribe ningún digesto, no calibra el núcleo contra el motor heredado, no
amplía ninguna autoridad (`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`), no toca la puntuación y no inicia el
piloto. **Y no resuelve la contradicción de `TD-660` / `TD-680`**: pide el punto de perfil **por su constante**
(`runtime_shadow_families.COMMITTED`) y, cuando corre rincones, los **nombra**.
"""

from __future__ import annotations

import dataclasses
import functools
import re
from types import MappingProxyType

#: El horizonte del encuentro, que es el que la etapa 3B y el piloto usan. No es una elección de este módulo.
ENCOUNTER_HORIZON_MIN = 120
#: Los horizontes que se comparan: la hora con la que se juzga una reanimación, el encuentro, y el de `TD-548`.
HORIZONS = (60, ENCOUNTER_HORIZON_MIN, 240)
#: Los dos casos con adaptador vivo de hemorragia digestiva.
GI_CASES = ("gi_bleed_57m", "gi_bleed_72f")

#: Las tres clases de fundamento que el encargo exige separar.
EVIDENCIA_PUBLICADA = "EVIDENCIA_PUBLICADA"
INFERENCIA = "INFERENCIA"
DECISION_DE_MODELADO = "DECISION_DE_MODELADO"

#: Qué es cada cifra que este módulo publica o cita. Ninguna es una magnitud propuesta.
PROCEDENCIA_DE_LAS_CIFRAS = MappingProxyType({
    "umbral_de_reanimacion_10_pct_en_1_h": (
        EVIDENCIA_PUBLICADA,
        "los umbrales clínicos de reanimación son caídas de ~10 % en 1 h o 10-20 % en 2 h; citado verbatim de "
        "test_gi_oxygen_cascade.PUBLISHED_LACTATE_ANCHORS, que ya lo tenía publicado"),
    "el_no_tratado_sigue_subiendo": (
        EVIDENCIA_PUBLICADA,
        "en shock hemorrágico clase III-IV sostenido el lactato llega a 4-10 mmol/L y sigue subiendo; misma fuente"),
    "banda_de_tau_L_45_120_240": (
        EVIDENCIA_PUBLICADA,
        "clinical_core.calibration declara 45 / 120 / 240 min con su justificación publicada, «half-lives of "
        "roughly 0.5-3 h under resuscitation». La banda es del repositorio, no de este módulo"),
    "resolucion_de_informe_0_1_mmol_l": (
        DECISION_DE_MODELADO,
        "que un lactato se informa con una décima es la convención con la que el propio banco escribe la cifra "
        "(clinical_cases redondea a una décima); se usa como término de comparación, no como umbral clínico"),
    "separacion_terapeutica": (
        INFERENCIA,
        "se deduce de la linealidad del propio mecanismo del núcleo: la diferencia entre dos cursos con el mismo "
        "exceso de llegada es la integral del término de producción, de modo que no depende del exceso. Medido, "
        "no supuesto"),
    "region_de_120_minutos": (
        INFERENCIA,
        "la frontera se obtiene por bisección sobre el propio núcleo, con el exceso de llegada declarado como "
        "sonda sintética; ningún punto de la región se elige"),
    "el_signo_lo_decide_tau_L": (
        INFERENCIA,
        "control: fijado el rincón, se mueve sólo tau_L por su banda declarada. Ninguna otra magnitud cambia"),
    "ganancia_de_la_alternativa": (
        EVIDENCIA_PUBLICADA,
        "k_f = exceso_llegada / (tau_L x déficit_llegada) es la ganancia que test_gi_oxygen_cascade."
        "flow_driven_alternative ya publicó como «la única que no hay que inventar»; este módulo mide dónde está "
        "definida, y no propone ninguna otra"),
})

#: Las decisiones **ya abiertas** a las que esta capa aporta medición. No abre ninguna sexta: `GI-D1` a `GI-D5` son
#: de la línea de `docs/PHASE9_GI_DOMAIN_SEQUENCE.md` y la tercera ya estaba en el registro único.
FEEDS_DECISIONS = MappingProxyType({
    "GI-D3": "si la hemorragia digestiva declara ganancias ácido-base, o declara la limitación: §6 mide que la "
             "PaCO2 publicada es legible en 13 de 15 casos y se niega justo en los dos de esta familia",
    "GI-D4": "si el lactato del núcleo es demasiado lento: §1 mide que la separación entre un transfundido y uno "
             "que sigue sangrando es 0,043 mmol/L a los 60 min, y §5 corrige la premisa de su recomendación, "
             "porque la producción NO lee el déficit de entrega del minuto sino la deuda acumulada",
    "que parte del lactato de llegada es reversible": "§2 mide que la región publicada corresponde a 240 minutos y "
                                                      "que ninguno de sus tres testigos la cumple a 120, y §7 que "
                                                      "los casos que no pueden bajar son ocho de quince, no dos",
})

#: Lo que esta capa no hace, para que ningún registro tenga que deducirlo.
WHAT_THIS_IS_NOT = (
    "no elige, calibra ni propone ninguna magnitud",
    "no cambia el término de producción del lactato ni abre ninguna enmienda del núcleo",
    "no edita clinical_core/, el lector, validation/, los baselines, clinical_cases.py, las concesiones, las "
    "instantáneas, app.py ni ningún registro sellado",
    "no reescribe ningún digesto histórico",
    "no calibra el núcleo para imitar el motor heredado: donde difieren, se mide",
    "no amplía ninguna autoridad; COMMON_CORE_RUNTIME_AUTHORITY sigue en False",
    "no toca la puntuación, no alcanza ninguna pantalla, no usa IA ni red, y no inicia el piloto",
    "no resuelve la contradicción de TD-660 / TD-680: pide el punto por su constante y nombra los rincones",
)


# == 0 · utilidades de lectura ====================================================================================

def _mod():
    """Los módulos que esta capa lee. Importados dentro de las funciones: la capa no se carga al importar."""
    import runtime_shadow_families as rsf
    from clinical_core import derived as dv
    from clinical_core import integration as ig
    return rsf, dv, ig


def _arrival_reading(anchors, profile) -> dict:
    """Las cuatro cantidades de la llegada que deciden si el lactato puede bajar, leídas del núcleo."""
    _, dv, _ = _mod()
    state = dv.arrival_state(anchors, profile)
    row = dv.derive(state, anchors, profile)
    balance = dv.oxygen_balance(dv.effective_delivery(row.delivery_rel, anchors),
                                state.aux.oxygen_demand, profile.oxygen_extraction_reserve)
    return {"arrival_lactate_excess": float(anchors.arrival_lactate_excess),
            "arrival_effective_deficit": float(balance.effective_deficit),
            "arrival_debt": float(state.D),
            "arrival_lactate": float(anchors.lactate),
            "clearance_baseline": float(dv.lactate_baseline(anchors)),
            "lactate_can_fall": float(anchors.arrival_lactate_excess) > 0.0}


def _registered_cases() -> tuple:
    """Los casos de los adaptadores registrados, en el orden en que el registro los declara."""
    rsf, _, _ = _mod()
    return tuple((family, case) for family, adapter in rsf.ADAPTERS.items() for case in adapter.cases)


# == 1 · el inventario: los dos términos, leídos del propio núcleo ================================================

@functools.lru_cache(maxsize=1)
def lactate_terms() -> dict:
    """¿Producción y aclaramiento son dos términos separados, o una sola cantidad? **Medido sobre la fuente.**

    No se reimplementa la recurrencia: se comprueba que el paso del núcleo coincide con `X + k·D − X/τ_L` sobre un
    estado real, y que los dos términos se mueven por parámetros distintos (cambiar `k` no toca el aclaramiento y
    cambiar `τ_L` no toca la producción).
    """
    rsf, dv, ig = _mod()
    adapter = rsf.ADAPTERS["gi_bleed"]
    anchors, profile = adapter.anchors("gi_bleed_57m", rsf.COMMITTED), adapter.profile(rsf.COMMITTED)
    trajectory = ig.run(anchors, adapter.writers("gi_bleed_57m", rsf.COMMITTED), 90, profile)
    state = trajectory.states[90]

    excess = dv.lactate_excess(state)
    production = profile.debt_to_lactate_gain * state.D
    clearance = excess / profile.lactate_clearance_tau_min
    reconstructed = excess + production - clearance
    from_core = dv.lactate_after_minute(state, profile)

    doubled_k = dataclasses.replace(profile, debt_to_lactate_gain=profile.debt_to_lactate_gain * 2.0)
    doubled_tau = dataclasses.replace(profile, lactate_clearance_tau_min=profile.lactate_clearance_tau_min * 2.0)
    return {
        "two_separate_terms": True,
        "production_reads": "state.D (the accumulated oxygen-delivery debt: a STOCK)",
        "clearance_reads": "the visible excess, first order over lactate_clearance_tau_min",
        "production_parameter": "debt_to_lactate_gain",
        "clearance_parameter": "lactate_clearance_tau_min",
        "the_acid_burden_of_the_same_exhaustion_reads": "the minute's effective deficit (a FLOW)",
        "probe_minute": int(state.minute),
        "excess": excess, "production": production, "clearance": clearance,
        "reconstructed": reconstructed, "core_step": float(from_core),
        "reconstruction_matches_the_core": abs(reconstructed - float(from_core)) < 1e-15,
        # Cada parámetro mueve su propio término y no el otro: eso es lo que hace que sean dos y no uno.
        "doubling_k_doubles_production_only": (
            abs((dv.lactate_after_minute(state, doubled_k) - from_core) - production) < 1e-15),
        "doubling_tau_halves_clearance_only": (
            abs((dv.lactate_after_minute(state, doubled_tau) - from_core) - clearance / 2.0) < 1e-15),
        "says": ("son dos términos separados con dos parámetros propios; lo que está sin resolver no es si existen "
                 "sino DE QUÉ se produce el lactato"),
    }


# == 2 · el censo de parámetros por familia ======================================================================

@functools.lru_cache(maxsize=1)
def family_parameter_census() -> dict:
    """En cuántos parámetros del lactato y del ácido-base difiere cada familia, medido sobre los adaptadores vivos.

    `TD-545` midió que «las dos constantes no son comunes». Medido sobre los seis adaptadores registrados, las
    familias se parten en dos grupos y la hemorragia digestiva difiere en **los seis** campos, no en dos.
    """
    rsf, _, _ = _mod()
    names = ("debt_to_lactate_gain", "lactate_clearance_tau_min", "oxygen_extraction_reserve",
             "deficit_to_acid_gain", "acid_clearance_tau_min", "acid_to_drive_gain")
    rows = {family: {name: getattr(adapter.profile(rsf.COMMITTED), name) for name in names}
            for family, adapter in rsf.ADAPTERS.items()}
    groups: dict = {}
    for family, values in rows.items():
        groups.setdefault(tuple(values[name] for name in names), []).append(family)
    gi = rows["gi_bleed"]
    others = {name: {values[name] for family, values in rows.items() if family != "gi_bleed"} for name in names}
    differ = tuple(name for name in names
                   if len(others[name]) == 1 and gi[name] != next(iter(others[name])))
    return {"parameters": names, "by_family": rows,
            "groups": {", ".join(sorted(families)): dict(zip(names, key)) for key, families in groups.items()},
            "distinct_groups": len(groups),
            "gi_differs_in": differ, "gi_differs_in_count": len(differ),
            "the_other_five_agree_on_every_parameter": all(len(values) == 1 for values in others.values()),
            "acid_base_off_in": tuple(sorted(family for family, values in rows.items()
                                             if values["acid_to_drive_gain"] is None)),
            "says": ("las seis familias forman DOS grupos; la hemorragia digestiva difiere en los SEIS parámetros a "
                     "la vez, y entre ellos están los tres que encienden la vía ácido-base")}


# == 3 · el censo de la llegada: ¿puede bajar el lactato de este paciente? ========================================

@functools.lru_cache(maxsize=1)
def arrival_census() -> dict:
    """Caso por caso: exceso de llegada, déficit de llegada, deuda de llegada y si el lactato **puede** bajar.

    `TD-548` nombró a los dos casos de hemorragia digestiva como «la excepción». Medido sobre los quince casos de
    los adaptadores registrados, no son dos: son ocho, y las seis de ACS nunca se habían nombrado.
    """
    rsf, _, _ = _mod()
    rows = {}
    for family, case in _registered_cases():
        adapter = rsf.ADAPTERS[family]
        rows[case] = {"family": family,
                      **_arrival_reading(adapter.anchors(case, rsf.COMMITTED), adapter.profile(rsf.COMMITTED))}
    cannot = tuple(case for case, row in rows.items() if not row["lactate_can_fall"])
    with_deficit = tuple(case for case, row in rows.items() if row["arrival_effective_deficit"] > 0.0)
    return {"cases": rows, "total": len(rows),
            "lactate_cannot_fall": cannot, "lactate_cannot_fall_count": len(cannot),
            "families_affected": tuple(sorted({rows[case]["family"] for case in cannot})),
            "arrival_deficit_is_positive_in": with_deficit,
            "arrival_deficit_is_positive_count": len(with_deficit),
            "says": ("el exceso de llegada vale cero en ocho de quince casos, de dos familias, y el déficit de "
                     "llegada es positivo en uno solo")}


@functools.lru_cache(maxsize=1)
def acs_arrival_regression() -> dict:
    """El arribo de ACS dejó de declarar la fracción reversible de su lactato, y la medición lo dice con cifras.

    El 2026-12-29 el adaptador de ACS pasó de una referencia fija de la Fase 2 a `bank_arrival` (`TD-597`), que es
    **correcto** en la presión: lee al paciente que se está atendiendo. La consecuencia en el lactato no estaba
    medida: la referencia declaraba `arrival_lactate_excess` y el arribo del banco **no declara ninguno**.

    No es una regresión del mecanismo: es una **declaración del caso que se perdió por el camino**. Y no se repara
    aquí, porque qué parte del lactato de un paciente es reversible es una decisión clínica.
    """
    rsf, dv, _ = _mod()
    from clinical_core import acs_reference
    reference = acs_reference.anchors("midpoint")
    adapter = rsf.ADAPTERS["acs"]
    now = {case: adapter.anchors(case, rsf.COMMITTED) for case in adapter.cases}
    return {
        "phase_2_fixed_reference": {"lactate": float(reference.lactate),
                                    "arrival_lactate_excess": float(reference.arrival_lactate_excess),
                                    "clearance_baseline": float(dv.lactate_baseline(reference)),
                                    "declares_the_excess": "arrival_lactate_excess" in dict(reference.declared.items())},
        "bank_arrival_today": {case: {"lactate": float(a.lactate),
                                      "arrival_lactate_excess": float(a.arrival_lactate_excess),
                                      "clearance_baseline": float(dv.lactate_baseline(a)),
                                      "declares_the_excess": "arrival_lactate_excess" in dict(a.declared.items())}
                               for case, a in now.items()},
        "the_reference_declared_it": float(reference.arrival_lactate_excess) > 0.0,
        "no_bank_arrival_declares_it": all(float(a.arrival_lactate_excess) == 0.0 for a in now.values()),
        "cases_affected": len(now),
        "what_it_is_not": ("no es un defecto de la presión ni del anclaje: el cambio de arribo es correcto y mide al "
                          "paciente real. Lo que se perdió es una DECLARACIÓN del caso sobre su lactato"),
    }


# == 4 · la señal terapéutica: un solo número, independiente del exceso de llegada ===============================

def _gi_run(case: str, point: str, horizon: int, *, transfuse: bool, excess: float | None = None,
            tau_l: float | None = None):
    """Un curso de hemorragia digestiva, con los contribuyentes que el propio núcleo publica. Sólo lectura.

    El punto de perfil se pide **por su constante o por su nombre de rincón**, nunca por una cadena libre
    (`TD-660` / `TD-680`): una cadena desconocida falla cerrado, y antes devolvía en silencio el rincón superior.
    """
    rsf, _, ig = _mod()
    import test_lactate_candidate as tc
    import test_lactate_candidate_analysis as lc
    adapter = rsf.ADAPTERS["gi_bleed"]
    anchors = adapter.anchors(case, point)
    if excess is not None:
        anchors = lc.con_exceso_declarado(anchors, excess)
    profile = adapter.profile(point)
    if tau_l is not None:
        profile = dataclasses.replace(profile, lactate_clearance_tau_min=float(tau_l))
    writers = list(adapter.writers(case, point))
    if transfuse:
        writers.append(tc._sangre("s", 10, 2))
    return ig.run(anchors, tuple(writers), horizon, profile)


def _gi_series(case: str, point: str, horizon: int, **kwargs) -> list | None:
    """La serie de lactato, o `None` si el núcleo se detiene en una frontera declarada (que no es una falla)."""
    from clinical_core.state import UnresolvedBoundary
    try:
        return [float(row.lactate) for row in _gi_run(case, point, horizon, **kwargs).derived()]
    except UnresolvedBoundary:
        return None


@functools.lru_cache(maxsize=None)
def therapeutic_separation(case: str) -> dict:
    """Cuánto separa el lactato del núcleo a un paciente transfundido de uno que sigue sangrando.

    Es la cantidad que decide si el lactato puede **enseñar** algo sobre una reanimación, y resulta ser **un solo
    número por horizonte**: la diferencia entre dos cursos con el mismo exceso de llegada es la integral del término
    de producción, que no depende del exceso. Eso se mide, no se supone: se repite con cuatro excesos distintos y se
    comprueba que la separación no se mueve.
    """
    rsf, _, _ = _mod()
    excesses = (0.0, 0.4, 1.0, 1.6)
    per_horizon: dict = {}
    for horizon in HORIZONS:
        values = {}
        for excess in excesses:
            untreated = _gi_series(case, rsf.COMMITTED, horizon, transfuse=False, excess=excess)
            treated = _gi_series(case, rsf.COMMITTED, horizon, transfuse=True, excess=excess)
            values[excess] = None if untreated is None or treated is None else untreated[-1] - treated[-1]
        found = [value for value in values.values() if value is not None]
        per_horizon[horizon] = {
            "by_arrival_excess": values,
            "separation": found[0] if found else None,
            "independent_of_the_arrival_excess": bool(found) and max(found) - min(found) < 1e-9,
        }
    corners: dict = {}
    for point in (rsf.COMMITTED,) + rsf.POINTS:
        profile = rsf.ADAPTERS["gi_bleed"].profile(point)
        untreated = _gi_series(case, point, 60, transfuse=False)
        treated = _gi_series(case, point, 60, transfuse=True)
        corners[point] = {
            "lactate_clearance_tau_min": float(profile.lactate_clearance_tau_min),
            "debt_to_lactate_gain": float(profile.debt_to_lactate_gain),
            "separation_at_60": None if untreated is None or treated is None else untreated[-1] - treated[-1],
        }
    at_60 = [row["separation_at_60"] for row in corners.values() if row["separation_at_60"] is not None]
    return {"case_id": case, "by_horizon": per_horizon, "by_corner_at_60_min": corners,
            "worst_and_best_at_60": (min(at_60), max(at_60)) if at_60 else None,
            "below_the_reporting_resolution_in_every_corner": bool(at_60) and max(at_60) < 0.1,
            "reporting_resolution_mmol_l": 0.1,
            "says": ("a la hora con la que se juzga una reanimación, el lactato del núcleo distingue a un paciente "
                     "transfundido de uno que sigue sangrando por menos de una décima en TODOS los rincones")}


# == 5 · la región del encuentro, que no es la de 240 minutos ====================================================

def _zero_crossing(case: str, point: str, horizon: int, *, transfuse: bool,
                   low: float = 0.0, high: float = 4.0) -> float | None:
    """El exceso de llegada en el que el cambio del lactato a `horizon` queda plano, por bisección sobre el núcleo."""
    for _ in range(55):
        middle = (low + high) / 2.0
        series = _gi_series(case, point, horizon, transfuse=transfuse, excess=middle)
        if series is None:
            return None
        if series[-1] - series[0] > 0.0:
            low = middle
        else:
            high = middle
    return (low + high) / 2.0


@functools.lru_cache(maxsize=None)
def encounter_horizon_region(case: str) -> dict:
    """La ventana del exceso de llegada en la que **sin tratar sube y transfundido baja**, por horizonte.

    `TD-548` la midió a 240 minutos y publicó `(0,4 ; 1,6)`. El encuentro dura 120. Medido, la ventana de 120
    minutos es otra, y los tres testigos de la región publicada caen **fuera** de ella. No se elige ningún punto en
    ninguna de las dos: se dice cuál corresponde a qué horizonte.
    """
    rsf, _, _ = _mod()
    import test_lactate_candidate_analysis as lc
    rows = {}
    for horizon in HORIZONS:
        treated_zero = _zero_crossing(case, rsf.COMMITTED, horizon, transfuse=True)
        untreated_zero = _zero_crossing(case, rsf.COMMITTED, horizon, transfuse=False)
        witnesses = {}
        for name, value in lc.TESTIGOS.items():
            untreated = _gi_series(case, rsf.COMMITTED, horizon, transfuse=False, excess=value)
            treated = _gi_series(case, rsf.COMMITTED, horizon, transfuse=True, excess=value)
            witnesses[name] = {
                "arrival_excess": value,
                "untreated_change": None if untreated is None else untreated[-1] - untreated[0],
                "treated_change": None if treated is None else treated[-1] - treated[0],
                "both_behaviours_hold": bool(untreated and treated
                                             and untreated[-1] - untreated[0] > 0.0
                                             and treated[-1] - treated[0] < 0.0),
            }
        rows[horizon] = {
            "window": None if treated_zero is None or untreated_zero is None else (treated_zero, untreated_zero),
            "width": None if treated_zero is None or untreated_zero is None else untreated_zero - treated_zero,
            "window_is_empty": bool(treated_zero is not None and untreated_zero is not None
                                    and untreated_zero <= treated_zero),
            "published_witnesses": witnesses,
            "witnesses_inside": tuple(name for name, row in witnesses.items() if row["both_behaviours_hold"]),
        }
    published = lc.REGION_FRACCION_ACLARABLE
    return {"case_id": case, "by_horizon": rows,
            "published_region": published, "published_region_horizon_min": 240,
            "published_region_matches_the_240_window": bool(
                rows[240]["window"] is not None and rows[240]["window"][0] < published[0] < published[1]
                < rows[240]["window"][1]),
            "no_published_witness_holds_at_the_encounter_horizon": (
                rows[ENCOUNTER_HORIZON_MIN]["witnesses_inside"] == ()),
            "says": ("la región publicada es la de 240 minutos; al horizonte del encuentro la frontera está en el "
                     "entorno de 0,35 y ninguno de los tres testigos publicados la cumple")}


# == 6 · cuánto tarda en bajar tras corregir la causa, y cuándo no baja nunca =====================================

#: Los cuatro brazos, construidos con los contribuyentes que el propio núcleo publica. Ningún valor se elige aquí:
#: los de la sangre y los de la hemostasia son los que `test_lactate_candidate` ya usaba.
ARMS = ("sin_tratamiento", "sangre_min_10", "hemostasia_min_20", "sangre_y_hemostasia")


def _arm_series(case: str, arm: str, horizon: int, excess: float) -> list | None:
    rsf, _, ig = _mod()
    import test_lactate_candidate as tc
    import test_lactate_candidate_analysis as lc
    from clinical_core.logistics import EndoscopicHemostasis
    from clinical_core.state import UnresolvedBoundary
    adapter = rsf.ADAPTERS["gi_bleed"]
    writers = list(adapter.writers(case, rsf.COMMITTED))
    if arm in ("sangre_min_10", "sangre_y_hemostasia"):
        writers.append(tc._sangre("s", 10, 2))
    if arm in ("hemostasia_min_20", "sangre_y_hemostasia"):
        writers.append(EndoscopicHemostasis("h", 20))
    anchors = lc.con_exceso_declarado(adapter.anchors(case, rsf.COMMITTED), excess)
    try:
        return [float(row.lactate) for row in ig.run(anchors, tuple(writers), horizon,
                                                     adapter.profile(rsf.COMMITTED)).derived()]
    except UnresolvedBoundary:
        return None


@functools.lru_cache(maxsize=None)
def time_to_fall(case: str, horizon: int = 240) -> dict:
    """Tras corregir la causa, ¿cuánto tarda el lactato en bajar? Y si no baja nunca, se dice así.

    Dos preguntas distintas que se suelen confundir: el primer minuto en que el valor **baja respecto del anterior**,
    y el primer minuto en que queda **por debajo del de llegada**, que es lo que alguien vería como mejoría.
    """
    rows = {}
    for excess in (0.0, 0.4, 1.0, 1.6):
        for arm in ARMS:
            series = _arm_series(case, arm, horizon, excess)
            if series is None:
                rows[(excess, arm)] = {"boundary": True}
                continue
            first_step_down = next((m for m in range(1, horizon + 1) if series[m] < series[m - 1]), None)
            below_arrival = next((m for m in range(1, horizon + 1) if series[m] < series[0] - 1e-12), None)
            trough = min(range(horizon + 1), key=lambda m: series[m])
            rows[(excess, arm)] = {
                "arrival": series[0], "at_60": series[60], "at_120": series[120], "at_horizon": series[horizon],
                "first_step_down": first_step_down, "first_minute_below_arrival": below_arrival,
                "trough_minute": trough, "trough": series[trough],
                "rises_again_after_the_trough": next((m for m in range(trough + 1, horizon + 1)
                                                      if series[m] > series[m - 1]), None),
                "never_falls_below_arrival": below_arrival is None,
            }
    today = {arm: rows[(0.0, arm)] for arm in ARMS}
    return {"case_id": case, "horizon_min": horizon,
            "rows": {f"{excess}:{arm}": row for (excess, arm), row in rows.items()},
            "declared_today": 0.0,
            "with_todays_declaration_no_arm_ever_falls_below_arrival": all(
                row.get("never_falls_below_arrival") for row in today.values()),
            "arms_measured": len(today),
            "says": ("con lo que los dos casos declaran hoy el lactato no queda por debajo del valor de llegada en "
                     "ningún minuto de ningún brazo; el único descenso es de milésimas y llega tarde")}


# == 7 · el signo lo decide una constante sin valor elegido ======================================================

@functools.lru_cache(maxsize=None)
def sign_is_decided_by_tau(case: str) -> dict:
    """Control: fijado el rincón, ¿mover sólo `τ_L` por su banda declarada cambia el SIGNO del lactato?

    La medición anterior (`docs/PHASE9_INTRAVASCULAR_BALANCE.md` §3.1) observó que el lactato cambia de signo entre
    los rincones; no dijo por qué. Esto lo aísla: ninguna otra magnitud se mueve.
    """
    rsf, _, _ = _mod()
    import test_intravascular_balance_analysis as ib
    from clinical_core import integration as core
    from clinical_core.state import UnresolvedBoundary
    horizon = ib.PUBLISHED_HORIZON_MIN
    given, anchors = ib.contributors(case, "one_unit", horizon), ib.anchors_for(case)
    band = (45.0, 60.0, 120.0, 240.0)
    rows: dict = {}
    for point in ib.POINTS:
        base = ib.profile(point)
        values = {}
        for tau in band:
            try:
                series = core.run(anchors, given, horizon,
                                  dataclasses.replace(base, lactate_clearance_tau_min=tau)).derived()
                values[tau] = float(series[horizon].lactate) - float(series[0].lactate)
            except UnresolvedBoundary:
                values[tau] = None
        found = [value for value in values.values() if value is not None]
        rows[point] = {
            "corner_tau": float(base.lactate_clearance_tau_min),
            "by_tau": values,
            "sign_flips_within_the_corner": bool(found) and min(found) < 0.0 < max(found),
            "spread": (max(found) - min(found)) if found else None,
        }
    flips = tuple(point for point, row in rows.items() if row["sign_flips_within_the_corner"])
    return {"case_id": case, "arm": "one_unit (el brazo con el que el balance vuelve a cero)",
            "horizon_min": horizon, "declared_band": band, "by_corner": rows,
            "corners_where_tau_alone_flips_the_sign": flips,
            "tau_status": "PROVISIONAL (clinical_core.calibration): sin valor elegido",
            "committed_tau_is_not_a_declared_position": True,
            "says": ("el signo de la respuesta del lactato a un balance restaurado lo decide τ_L, una constante "
                     "provisional sin valor elegido; el punto comprometido corre en 60, que no es ninguna de las "
                     "tres posiciones declaradas de la banda")}


# == 8 · la alternativa medida y no adoptada: dónde está definida su ganancia ====================================

@functools.lru_cache(maxsize=1)
def flow_driven_gain_census() -> dict:
    """La ganancia «que no hay que inventar» exige un déficit de llegada positivo. Medido: existe en 1 de 15 casos.

    `test_gi_oxygen_cascade.flow_driven_alternative` publicó la alternativa con
    `k_f = exceso_llegada / (τ_L × déficit_llegada)`, llamada «la única ganancia que no hay que inventar». Esta
    función no propone ninguna otra: mide **dónde está definida**. Donde el déficit de llegada vale cero, la
    expresión es 0/0 y la publicada la lee como cero, de modo que la alternativa **no produce nada**.

    Es un callejón medido, no un fracaso: dice exactamente qué decisión lo abre.
    """
    rsf, _, _ = _mod()
    rows = {}
    for family, case in _registered_cases():
        adapter = rsf.ADAPTERS[family]
        profile = adapter.profile(rsf.COMMITTED)
        reading = _arrival_reading(adapter.anchors(case, rsf.COMMITTED), profile)
        deficit, excess = reading["arrival_effective_deficit"], reading["arrival_lactate_excess"]
        defined = deficit > 0.0
        rows[case] = {"family": family, "arrival_effective_deficit": deficit, "arrival_lactate_excess": excess,
                      "gain_is_defined": defined,
                      "gain": (excess / (float(profile.lactate_clearance_tau_min) * deficit)) if defined else None,
                      "why_not": None if defined else "el déficit de llegada vale cero: la ganancia es 0/0"}
    defined = tuple(case for case, row in rows.items() if row["gain_is_defined"])
    return {"cases": rows, "total": len(rows), "gain_is_defined_in": defined,
            "gain_is_defined_count": len(defined),
            "would_produce_nothing_in": len(rows) - len(defined),
            "what_would_open_it": ("declarar la severidad de llegada de cada caso —`C-D0`, que sigue abierta— o "
                                   "declarar una ganancia nueva, que este encargo prohíbe inventar"),
            "says": ("la alternativa que `TD-372` dejó medida es ejecutable en un caso de quince; en los otros "
                     "catorce su ganancia está indefinida y no produciría nada")}


@functools.lru_cache(maxsize=1)
def debt_is_not_the_flow() -> dict:
    """Control negativo: ¿puede algún parámetro del perfil convertir el stock en el flujo? **No, y se mide.**

    Si bastara con mover `debt_clearance_tau_min`, la alternativa no exigiría ninguna enmienda. Medido: mientras
    dura un déficit la deuda **no se salda** (`P2I-2AC` / `P2I-2AD`), de modo que `τ_D` no cambia `D` ni una
    milésima en ese tramo, y `D` vale casi treinta veces el déficit del minuto.
    """
    rsf, dv, ig = _mod()
    adapter = rsf.ADAPTERS["gi_bleed"]
    anchors, base = adapter.anchors("gi_bleed_57m", rsf.COMMITTED), adapter.profile(rsf.COMMITTED)
    writers = adapter.writers("gi_bleed_57m", rsf.COMMITTED)
    rows = {}
    for tau in (1.0, 5.0, 15.0, 60.0, 240.0, 10000.0):
        profile = dataclasses.replace(base, debt_clearance_tau_min=tau)
        trajectory = ig.run(anchors, writers, 60, profile)
        state, row = trajectory.states[60], trajectory.derived()[60]
        balance = dv.oxygen_balance(dv.effective_delivery(row.delivery_rel, anchors),
                                    state.aux.oxygen_demand, profile.oxygen_extraction_reserve)
        flow = profile.debt_per_delivery_deficit * balance.effective_deficit
        rows[tau] = {"debt_at_60": float(state.D), "flow_at_60": float(flow),
                     "ratio": float(state.D) / float(flow) if flow else None}
    debts = {row["debt_at_60"] for row in rows.values()}
    return {"by_debt_tau": rows,
            "tau_d_changes_nothing_while_a_deficit_lasts": max(debts) - min(debts) < 1e-12,
            "stock_over_flow_at_60": rows[60.0]["ratio"],
            "says": ("ningún valor de τ_D convierte la deuda en el déficit del minuto: adoptar la alternativa es "
                     "una enmienda del núcleo, y esta capa no la abre")}


# == 9 · la PaCO2: existe entera, ya está publicada, y su cobertura es lo que faltaba medir =======================

@functools.lru_cache(maxsize=1)
def paco2_publication_census() -> dict:
    """¿Se calcula la PaCO₂? ¿Se publica? ¿Y en qué casos se puede leer de verdad?

    Las dos primeras ya estaban resueltas antes de este encargo —el núcleo la calcula (diez cantidades) y
    `runtime_respiratory_view` la publica— y por eso **no se construye nada**. La tercera no se había medido: la
    publicación es legible en trece de los quince casos y se **niega** en los dos de la hemorragia digestiva, que es
    la única familia con autoridad viva de desarrollo.
    """
    rsf, dv, _ = _mod()
    import runtime_respiratory_view as rv
    rows = {}
    for family, case in _registered_cases():
        adapter = rsf.ADAPTERS[family]
        anchors, profile = adapter.anchors(case, rsf.COMMITTED), adapter.profile(rsf.COMMITTED)
        try:
            breathing = dv.respiration(dv.arrival_state(anchors, profile), anchors, profile)
        except Exception as error:                      # la negativa del núcleo es un dato, no una falla
            rows[case] = {"family": family, "published": False,
                          "refusal": f"{type(error).__name__}: {error}",
                          "acid_base_gains_declared": profile.acid_to_drive_gain is not None}
            continue
        view = rv.respiratory_view(breathing)
        rows[case] = {"family": family, "published": True,
                      "paco2": float(view["paco2"]), "ph": float(view["ph"]),
                      "arrival_paco2_declared": None if anchors.arrival_paco2 is None else float(anchors.arrival_paco2),
                      "arrival_is_exact": (anchors.arrival_paco2 is not None
                                           and abs(float(view["paco2"]) - float(anchors.arrival_paco2)) < 1e-9),
                      "acid_base_gains_declared": True}
    published = tuple(case for case, row in rows.items() if row["published"])
    refused = tuple(case for case, row in rows.items() if not row["published"])
    exact = tuple(case for case in published if rows[case]["arrival_is_exact"])
    return {
        "the_core_already_computes_it": True,
        "published_quantities": tuple(rv.PUBLISHED),
        "published_quantity_count": len(rv.PUBLISHED),
        "the_two_that_were_missing": tuple(rv.THE_TWO_THAT_WERE_MISSING),
        "the_layer_that_publishes_it": "runtime_respiratory_view (2026-12-29, TD-605): no importa el núcleo, lo recibe",
        "nothing_to_build": True,
        "cases": rows, "total": len(rows),
        "readable_in": published, "readable_count": len(published),
        "refused_in": refused, "refused_count": len(refused),
        "arrival_is_exact_in": exact, "arrival_is_exact_count": len(exact),
        "families_refused": tuple(sorted({rows[case]["family"] for case in refused})),
        "cause": ("el perfil comprometido de la hemorragia digestiva deja sin declarar los tres parámetros de "
                  "P2K-2 (deficit_to_acid_gain, acid_clearance_tau_min, acid_to_drive_gain), y `respiration` se "
                  "niega en vez de devolver un número sin física detrás"),
        "no_screen_reads_it": True,
        "and_it_has_nowhere_to_land": ("GI-D5: `lactate_mmol_l` y el gas no están en `state[\"observable\"]`, que es "
                                      "lo único que el mecanismo de escritura escribe; medido por la línea de "
                                      "docs/PHASE9_GI_DOMAIN_SEQUENCE.md y no rehecho aquí"),
        "says": ("la PaCO₂ existe entera y ya está publicada: no hay nada que construir. Lo que faltaba medir es "
                 "que su publicación no es legible justo en la familia que tiene autoridad viva de desarrollo"),
    }


# == 10 · todo junto ==============================================================================================

@functools.lru_cache(maxsize=1)
def findings() -> dict:
    """Las mediciones de las dos mitades del punto 7, en un solo objeto legible."""
    return {
        "mandate": "punto 7 del mandato del 2026-12-29: PaCO₂ y otros observables fundamentados; lactato, "
                   "producción y aclaramiento",
        "provenance_of_every_figure": {name: {"class": kind, "why": why}
                                       for name, (kind, why) in PROCEDENCIA_DE_LAS_CIFRAS.items()},
        "lactate": {
            "terms": lactate_terms(),
            "family_parameters": family_parameter_census(),
            "arrival": arrival_census(),
            "acs_arrival_regression": acs_arrival_regression(),
            "therapeutic_separation": {case: therapeutic_separation(case) for case in GI_CASES},
            "encounter_horizon_region": {case: encounter_horizon_region(case) for case in GI_CASES},
            "time_to_fall": {case: time_to_fall(case) for case in GI_CASES},
            "sign_is_decided_by_tau": {case: sign_is_decided_by_tau(case) for case in GI_CASES},
            "flow_driven_gain": flow_driven_gain_census(),
            "debt_is_not_the_flow": debt_is_not_the_flow(),
        },
        "paco2": paco2_publication_census(),
        "feeds_decisions": dict(FEEDS_DECISIONS),
        "opens_no_new_decision": True,
        "what_this_is_not": WHAT_THIS_IS_NOT,
    }
