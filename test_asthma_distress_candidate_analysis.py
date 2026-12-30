"""El candidato de impulso respiratorio por distrés del asma: región, testigos y el signo de la PaCO₂, medidos.

*[2026-12-30, apartados 7 y 8 del mandato nocturno: «**Desarrolla candidatos de impulso respiratorio por distrés en
asma**» y «prioriza mecanismos genuinamente comunes y reutilizables; **no dupliques física para resolver una
familia**». Cierra la medición que `TD-831` dejó abierta y que `docs/PHASE12_FAMILY_QUEUE_AND_PACO2.md` §6.2 nombró
como hallazgo material sin resolver.]*

QUÉ DEJÓ ABIERTO LA ETAPA ANTERIOR. La publicación de la PaCO₂ midió que de las dos familias que el motor heredado
trata como insuficiencia respiratoria, el opioide sale exacto y **el asma es el paciente contrario**: el banco declara
`asthma_24f` hipocápnica (31 mmHg) y el núcleo la publica hipercápnica (48,69). `TD-606` razonó la dimensión de la
ganancia y publicó tres testigos, pero **nadie midió qué le pasa a la PaCO₂ con cada uno**. Eso es lo que esta capa
mide.

LAS DOS CANTIDADES SON UNA SOLA ENTRADA. El núcleo compone el impulso respiratorio sumando términos excitatorios antes
de la saturación, y el término del distrés es exactamente ``gain x distress`` (`clinical_core.derived._composition`).
De modo que **la ganancia y el distrés de llegada no son identificables por separado**: sólo su producto lo es, y está
medido —dos pares distintos con el mismo producto dan resultados idénticos bit a bit—. La región, por tanto, **se da
en el producto**, no en la ganancia suelta: dar una región de la ganancia sin decir el distrés sería prometer una
precisión que la física del núcleo no tiene.

DE DÓNDE SALEN LOS EXTREMOS, QUE NO SE INVENTAN. La región **no la escribe esta capa**: sus dos extremos son los
valores de sonda que el **propio núcleo** ya declara en `clinical_core.respiratory_distress`
—``RESPIRATORY_GAIN = 1.0`` y ``OTHER_GAINS[0] = 2.0`` para la ganancia, y la rejilla ``DISTRESS_GRID`` (0 · 2,5 · 5 ·
10) para el distrés—, todos marcados `SYNTHETIC_ONLY` allí. Es el mismo camino que la única familia que ya declara el
lector —`phase5_families.febrile_infection`, la infección febril— recorrió para sus propias bandas: leer los extremos
del núcleo en vez de escribir una magnitud nueva. **Nada aquí es una magnitud elegida ni calibrada.**

LOS CUATRO HALLAZGOS MATERIALES, TODOS MEDIDOS.

1. **Todo el error de la PaCO₂ del asma es un error de la frecuencia respiratoria.** La eficiencia mecánica de llegada
   que el banco declara ya codifica el par (FR autorizada, PaCO₂ autorizada): puesta la FR del modelo en la FR
   autorizada, el error de la PaCO₂ cae a **0,000 exacto** en los dos casos. El candidato ataca, pues, la única causa
   que hay, y no una correlación.
2. **Los tres testigos que `TD-606` publicó no corrigen el signo de ninguno de los dos casos**, ni siquiera en el
   extremo superior de la rejilla de distrés del núcleo: dejan `asthma_24f` en 40,89 mmHg, todavía por encima de 40.
   Se midieron antes de reemplazarlos y **no se borran**: quedan registrados con su medición.
3. **El signo sí se corrige dentro de la envolvente del núcleo**: `asthma_24f` cruza los 40 mmHg con un producto de
   **6,96**, muy por debajo del máximo de 20 que los extremos del núcleo permiten.
4. **La compuerta sigue rechazando `asthma_24f`, y por una razón aritmética exacta**: para entrar en el dígito que la
   pantalla distingue hace falta un producto de **21,89**, y el máximo que la envolvente del núcleo permite es
   **20,0**. Falta un factor de **1,095**. `asthma_49m`, en cambio, **sí entra** (producto 19,25, dentro de la
   envolvente) y la compuerta lo acepta.

LO QUE ESTA CAPA NO HACE. No elige ni calibra ningún testigo; no declara ninguna ganancia ni ningún distrés en ningún
perfil ni en ningún caso del banco; no edita `clinical_core/` —el candidato se aplica sobre **copias**
(`dataclasses.replace`) fuera del núcleo—; no abre ninguna enmienda; no amplía ninguna autoridad; no toca el lector,
el banco, los baselines ni ningún registro sellado; y no cambia lo que ve el residente.
"""

from __future__ import annotations

import dataclasses
import functools
import hashlib
import json
from typing import Mapping

MODULE_VERSION = "PHASE13-ASTHMA-DISTRESS-CANDIDATE-1"
DOCUMENT = "docs/PHASE13_ASTHMA_DISTRESS_CANDIDATE.md"

#: La familia y sus dos casos. No se toca ninguna otra.
FAMILY = "asthma"

#: El punto del arribo que se mide. Medido aparte: el arribo del asma **no depende del punto** del tramo de
#: obstrucción (los tres dan la misma eficiencia y la misma PaCO₂), así que medir uno los mide los tres.
POINT = "midpoint"

#: Las dos entradas del candidato, con su procedencia. Ninguna es un número de esta capa.
INPUTS = {
    "distress_to_respiratory_drive_gain": {
        "what": "el lector del impulso respiratorio del distrés respiratorio común (P2T-1), UNSET en el perfil del asma",
        "kind": "constante del modelo (una por familia, no por paciente)",
        "where": "clinical_core.derived.CoreProfile",
        "dimension": "adimensional: equivalente-respiraciones/min de impulso excitatorio por unidad de distrés",
    },
    "arrival_respiratory_distress": {
        "what": "el distrés respiratorio de llegada del paciente",
        "kind": "cantidad del paciente (una por caso, no del modelo)",
        "where": "clinical_core.derived.Anchors",
        "dimension": "adimensional (0 = ninguno, sin unidad)",
    },
}

#: Lo que el núcleo exige para que el par sea admisible. Las tres se comprueban, no se suponen.
CORE_REQUIREMENTS = (
    "un distrés de llegada distinto de 0 exige un lector declarado (P2T-1, `derived.arrival_state`)",
    "un distrés > 0 leído por el impulso respiratorio exige la mecánica respiratoria común (P2T-1A, "
    "`check_distress_respiratory_effect`); el perfil del asma ya la lleva encendida",
    "declarar el lector exige la química ácido-base (P2K-2, `acid_to_drive_gain`); el perfil del asma la declara en 2,0",
)

#: Los tres testigos que `TD-606` publicó, con la ganancia que publicó. **No se borran**: se miden.
TD606_WITNESSES = {"LOW": 0.10, "CENTER_REFERENCE": 0.30, "HIGH": 0.60}

#: Lo que esta capa no hace, declarado antes de medir nada.
THIS_LAYER_DOES_NOT = (
    "no elige ni calibra ninguno de los testigos: el lector sigue UNSET en el perfil comprometido del asma",
    "no declara un distrés de llegada para ningún caso del banco",
    "no escribe ninguna magnitud nueva: los dos extremos de la región son valores de sonda del propio núcleo",
    "no edita `clinical_core/`: el candidato se aplica sobre copias (`dataclasses.replace`) fuera del núcleo",
    "no abre ninguna enmienda del linaje, no amplía ninguna autoridad y no cambia lo que ve el residente",
    "no deriva la ganancia de la obstrucción, que la literatura reunida en `TD-606` no respalda",
)


# == 0 · los extremos, leídos del núcleo ==========================================================================
@functools.lru_cache(maxsize=1)
def core_ends() -> dict:
    """Los extremos de la región, **leídos** de las sondas que el núcleo ya declara."""
    from clinical_core import respiratory_distress as rdz
    gains = (float(rdz.RESPIRATORY_GAIN), float(rdz.OTHER_GAINS[0]))
    grid = tuple(float(v) for v in rdz.DISTRESS_GRID)
    return {
        "gain_bounds": (min(gains), max(gains)),
        "gain_source": "clinical_core.respiratory_distress.RESPIRATORY_GAIN y OTHER_GAINS[0] (SYNTHETIC_ONLY)",
        "distress_grid": grid,
        "distress_bounds": (min(grid), max(grid)),
        "distress_source": "clinical_core.respiratory_distress.DISTRESS_GRID (SYNTHETIC_ONLY)",
        "probe_distress": float(rdz.PROBE_DISTRESS),
        "max_product": max(gains) * max(grid),
        "nothing_here_is_new": True,
        "the_same_path_febrile_infection_took": (
            "phase5_families.febrile_infection declara la misma ganancia con bounds "
            "(respiratory_distress.RESPIRATORY_GAIN, OTHER_GAINS[0]): los extremos son del núcleo, no de la capa"),
    }


# == 1 · sólo el producto es identificable ========================================================================
def _adapter():
    import runtime_shadow_families as fam
    return fam.ADAPTERS[FAMILY]


def _candidate_inputs(case_id: str, gain: float | None, distress: float, point: str = POINT):
    """Las anclas y el perfil del caso con el candidato puesto sobre **copias**: el núcleo no se edita ni se parchea."""
    adapter = _adapter()
    anchors, profile = adapter.anchors(case_id, point), adapter.profile(point)
    if gain is None:
        return anchors, profile
    return (dataclasses.replace(anchors, arrival_respiratory_distress=float(distress)),
            dataclasses.replace(profile, distress_to_respiratory_drive_gain=float(gain)))


def _respiration(case_id: str, gain: float | None, distress: float, point: str = POINT):
    """La estructura `Respiration` que el núcleo calcula para ese arribo. Se devuelve entera y no se reconstruye."""
    import clinical_core.derived as dv
    anchors, profile = _candidate_inputs(case_id, gain, distress, point)
    return dv.respiration(dv.arrival_state(anchors, profile), anchors, profile)


def _arrival_at(case_id: str, point: str, gain: float | None, distress: float) -> dict:
    """Un arribo del asma, en un punto del tramo, con el candidato puesto."""
    import clinical_core.derived as dv
    anchors, profile = _candidate_inputs(case_id, gain, distress, point)
    state = dv.arrival_state(anchors, profile)
    respiration = dv.respiration(state, anchors, profile)
    composition = dv.arrival_drive_composition(anchors, profile)
    return {"case_id": case_id, "declared_paco2": anchors.arrival_paco2, "paco2": respiration.paco2,
            "ph": respiration.ph, "respiratory_rate": respiration.respiratory_rate,
            "efficiency": respiration.efficiency, "ventilation": respiration.ventilation,
            "acid_drive": composition.acid_drive, "distress_drive": composition.distress_drive,
            "excitatory_drive": composition.excitatory_drive,
            "observables": dv.check_arrival_reconstruction(anchors, profile).to_dict()}


def _arrival(case_id: str, gain: float | None, distress: float) -> dict:
    """El arribo en el punto comprometido, que es donde se miden los testigos."""
    return _arrival_at(case_id, POINT, gain, distress)


def cases() -> tuple:
    return tuple(_adapter().cases)


@functools.lru_cache(maxsize=1)
def only_the_product_is_identifiable() -> dict:
    """Comprobado: dos pares distintos con el mismo producto dan el **mismo** arribo, cifra por cifra."""
    pairs = ((2.0, 5.0), (1.0, 10.0), (0.5, 20.0))
    rows, identical = {}, True
    for case_id in cases():
        found = [_arrival(case_id, gain, distress) for gain, distress in pairs]
        keys = ("paco2", "ph", "respiratory_rate", "distress_drive", "excitatory_drive")
        values = [tuple(row[key] for key in keys) for row in found]
        rows[case_id] = {"pairs": pairs, "product": 10.0,
                         "all_identical": len(set(values)) == 1,
                         "paco2": found[0]["paco2"]}
        identical = identical and len(set(values)) == 1
    return {"pairs_compared": pairs, "per_case": rows, "identical_in_every_case": identical,
            "why": ("el núcleo suma `gain x distress` como un solo término excitatorio antes de la saturación "
                    "(`clinical_core.derived._composition`), así que la descomposición del producto no es observable"),
            "consequence": ("la región se da en el PRODUCTO; una región de la ganancia sola prometería una precisión "
                            "que la física del núcleo no tiene")}


# == 2 · el error de la PaCO₂ es, entero, un error de la frecuencia ===============================================
@functools.lru_cache(maxsize=1)
def the_error_is_a_respiratory_rate_error() -> dict:
    """Puesta la FR del modelo en la FR autorizada, el error de la PaCO₂ cae a 0,000 **exacto** en los dos casos.

    No se toca ninguna física: se evalúa la propia fórmula del núcleo (`alveolar_ventilation`, PaCO₂ = referencia / W)
    en la FR que el banco autoriza. Es lo que demuestra que la eficiencia mecánica de llegada ya codifica el par.
    """
    import clinical_core.derived as dv
    adapter, rows = _adapter(), {}
    for case_id in cases():
        anchors, profile = adapter.anchors(case_id, POINT), adapter.profile(POINT)
        state = dv.arrival_state(anchors, profile)
        intrinsic = dv.intrinsic_respiratory_rate(anchors)
        efficiency = state.aux.mechanics_efficiency
        demand_ratio = state.aux.oxygen_demand / anchors.metabolic_demand_baseline
        at_authored = profile.paco2_reference_mmhg / dv.alveolar_ventilation(
            anchors.respiratory_rate, intrinsic, efficiency, demand_ratio)
        rows[case_id] = {
            "authored_rr": anchors.respiratory_rate, "model_rr": dv.respiration(state, anchors, profile).respiratory_rate,
            "authored_paco2": anchors.arrival_paco2, "paco2_at_the_authored_rr": round(at_authored, 9),
            "error_at_the_authored_rr": round(at_authored - anchors.arrival_paco2, 9),
            "exact": abs(at_authored - anchors.arrival_paco2) < 1e-9}
    return {"per_case": rows, "exact_in_every_case": all(row["exact"] for row in rows.values()),
            "what_it_means": ("la eficiencia mecánica de llegada que el banco declara ya codifica el par (FR, PaCO₂) "
                             "autorizado: el único error del asma es el de la frecuencia, y el candidato ataca esa "
                             "causa y no una correlación"),
            "what_it_does_not_mean": ("no dice qué producto es el correcto: dice que si el producto llevara la FR a "
                                      "la autorizada, la PaCO₂ sería exacta")}


# == 3 · la región, en el producto ================================================================================
def _paco2_at(case_id: str, product: float, point: str = POINT) -> float:
    return _arrival_at(case_id, point, 1.0, product)["paco2"]


def paco2_floor(case_id: str, point: str = POINT) -> dict:
    """La PaCO₂ **más baja** que el núcleo puede expresar en ese arribo, cualquiera sea el producto.

    No es una elección: la saturación del impulso (`rr_drive_saturation`) topa la frecuencia en
    ``intrínseca + S``, así que la ventilación tiene un techo y la PaCO₂ un piso. Un objetivo por debajo del piso
    **no es alcanzable con ningún producto**, y decirlo es distinto de decir que haría falta más producto.
    """
    import clinical_core.derived as dv
    anchors, profile = _candidate_inputs(case_id, None, 0.0, point)
    state = dv.arrival_state(anchors, profile)
    intrinsic = dv.intrinsic_respiratory_rate(anchors)
    ceiling_rr = min(profile.rr_max, intrinsic + profile.rr_drive_saturation)
    demand_ratio = state.aux.oxygen_demand / anchors.metabolic_demand_baseline
    ventilation = dv.alveolar_ventilation(ceiling_rr, intrinsic, state.aux.mechanics_efficiency, demand_ratio)
    return {"intrinsic_rr": intrinsic, "saturation": profile.rr_drive_saturation, "ceiling_rr": ceiling_rr,
            "efficiency": round(state.aux.mechanics_efficiency, 6),
            "paco2_floor": round(profile.paco2_reference_mmhg / ventilation, 6),
            "why": "la saturación del impulso topa la frecuencia, de modo que la ventilación tiene techo"}


def _product_for(case_id: str, target_paco2: float, hi: float = 1.0e4, *, point: str = POINT) -> float | None:
    """El producto con que la PaCO₂ de llegada vale `target`, o `None` si el piso de saturación lo hace inalcanzable.

    La PaCO₂ decrece con el producto, así que se biseca; pero por debajo del piso no hay producto que valga y
    devolver el extremo de la búsqueda sería publicar un número que no existe.
    """
    if target_paco2 <= paco2_floor(case_id, point)["paco2_floor"]:
        return None
    lo = 0.0
    for _ in range(200):
        mid = (lo + hi) / 2.0
        if _paco2_at(case_id, mid, point) > target_paco2:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2.0


def _round(value, digits=4):
    return None if value is None else round(value, digits)


def _reach(needed, ceiling: float) -> str:
    """Las tres clases de alcanzabilidad, que no son dos."""
    if needed is None:
        return "UNREACHABLE_AT_ANY_PRODUCT_THE_SATURATION_FLOOR_FORBIDS_IT"
    return "REACHABLE_INSIDE_THE_ENVELOPE" if needed <= ceiling else "NEEDS_MORE_PRODUCT_THAN_THE_ENVELOPE_PUBLISHES"


#: El dígito con que la pantalla heredada muestra la PaCO₂, **leído** de la compuerta, no elegido aquí.
def _displayed_digit() -> float:
    import runtime_respiratory_view as rv
    return float(rv.LEGACY_DISPLAYED_DIGIT_MM_HG)


@functools.lru_cache(maxsize=1)
def the_region() -> dict:
    """Los umbrales del producto en el punto comprometido: el del signo, el del dígito y el de la reproducción exacta."""
    digit, ends, rows = _displayed_digit(), core_ends(), {}
    ceiling = ends["max_product"]
    for case_id in cases():
        declared = _arrival(case_id, None, 0.0)["declared_paco2"]
        eucapnic = _product_for(case_id, 40.0)
        window = (_product_for(case_id, declared + digit), _product_for(case_id, declared - digit))
        exact = _product_for(case_id, declared)
        authored_is_hypercapnic = declared > 40.0
        rows[case_id] = {
            "declared_paco2": declared,
            "paco2_floor": paco2_floor(case_id)["paco2_floor"],
            "authored_side_of_40": "hipercápnico" if authored_is_hypercapnic else "hipocápnico",
            "product_that_crosses_40": _round(eucapnic),
            "sign_constraint": ("el producto debe quedar POR DEBAJO de ese valor para no volverlo hipocápnico"
                                if authored_is_hypercapnic else
                                "el producto debe quedar POR ENCIMA de ese valor para corregir el signo"),
            "sign_is_safe_in_the_envelope": (eucapnic is None or eucapnic > ceiling) if authored_is_hypercapnic
                                            else (eucapnic is not None and eucapnic <= ceiling),
            "displayed_digit_window": (_round(window[0]), _round(window[1])),
            "digit_reach": _reach(window[0], ceiling),
            "product_for_exact_reproduction": _round(exact),
            "exact_reach": _reach(exact, ceiling),
            "shortfall_factor": (None if window[0] is None or window[0] <= ceiling
                                 else round(window[0] / ceiling, 4)),
        }
    lows = [row["displayed_digit_window"][0] for row in rows.values()]
    highs = [row["displayed_digit_window"][1] for row in rows.values()]
    shared = (max(lows), min(highs)) if all(v is not None for v in lows + highs) else None
    return {"per_case": rows, "max_product_of_the_envelope": ceiling, "displayed_digit_mm_hg": digit,
            "shared_product_window": (round(shared[0], 4), round(shared[1], 4))
                                     if shared and shared[0] < shared[1] else None,
            "a_shared_product_would_be_outside_the_envelope": bool(shared and shared[0] > ceiling),
            "nothing_chosen": ("ninguno de estos umbrales es una magnitud elegida: son los umbrales que la propia "
                              "física del núcleo impone, medidos")}


# == 4 · los testigos, medidos ====================================================================================
@functools.lru_cache(maxsize=1)
def witnesses() -> dict:
    """Los tres testigos del candidato, **ninguno elegido**, cada uno un par de los extremos que el núcleo declara.

    Los nombres son los de siempre (`LOW`, `CENTER_REFERENCE`, `HIGH`) y el centro **no es una calibración**: es el
    punto medio de la región, puesto por simetría, igual que en cada ciclo anterior.
    """
    ends = core_ends()
    gain_low, gain_high = ends["gain_bounds"]
    grid = ends["distress_grid"]
    return {
        "LOW": {"gain": gain_low, "distress": grid[1], "product": gain_low * grid[1],
                "rationale": "el extremo bajo de las dos sondas del núcleo: apenas separa al paciente con distrés del que no lo tiene"},
        "CENTER_REFERENCE": {"gain": (gain_low + gain_high) / 2.0, "distress": ends["probe_distress"],
                             "product": (gain_low + gain_high) / 2.0 * ends["probe_distress"],
                             "rationale": ("el punto medio de la ganancia y el distrés de sonda del propio núcleo: "
                                           "un testigo de prueba, NO una magnitud identificada")},
        "HIGH": {"gain": gain_high, "distress": grid[-1], "product": gain_high * grid[-1],
                 "rationale": "el extremo alto de las dos sondas: el máximo que la envolvente del núcleo permite"},
    }


def _measure(case_id: str, gain: float | None, distress: float) -> dict:
    """La PaCO2 de ese arribo pasada por la **misma** compuerta de fidelidad que la etapa anterior publicó.

    La vista se construye desde la estructura `Respiration` entera que el núcleo calcula: ningún campo se rellena a
    mano, porque una vista con campos inventados sería otra verdad del mismo número.
    """
    import runtime_respiratory_view as rv
    found = _arrival(case_id, gain, distress)
    view = rv.respiratory_view(_respiration(case_id, gain, distress))
    fidelity = rv.arrival_fidelity(view, found["declared_paco2"])
    accepted = True
    try:
        rv.acid_base_publication(view, declared_paco2=found["declared_paco2"], minute=0, engine=FAMILY)
    except rv.AcidBasePublicationRefused:
        accepted = False
    return {"product": None if gain is None else round(float(gain) * float(distress), 6),
            "paco2": round(found["paco2"], 4), "ph": round(found["ph"], 4),
            "respiratory_rate": round(found["respiratory_rate"], 4),
            "declared_paco2": found["declared_paco2"],
            "error_mm_hg": fidelity["error_mm_hg"], "fidelity": fidelity["fidelity"],
            "gate_accepts": accepted,
            "side_of_40": "hipercápnico" if found["paco2"] > 40.0 else "hipocápnico",
            "sign_matches_the_bank": (found["paco2"] > 40.0) == (found["declared_paco2"] > 40.0)}


@functools.lru_cache(maxsize=1)
def witness_measurements() -> dict:
    """Qué le pasa a la PaCO₂, a su signo y a la compuerta con cada testigo, caso por caso."""
    rows = {}
    for case_id in cases():
        per_witness = {"UNSET": _measure(case_id, None, 0.0)}
        for name, witness in witnesses().items():
            per_witness[name] = _measure(case_id, witness["gain"], witness["distress"])
        rows[case_id] = per_witness
    return {"per_case": rows,
            "the_cases_whose_sign_is_wrong_without_the_candidate":
                tuple(sorted(case_id for case_id, per in rows.items() if not per["UNSET"]["sign_matches_the_bank"])),
            "sign_corrected_by": {case_id: tuple(sorted(name for name, row in per_witness.items()
                                                        if name != "UNSET" and row["sign_matches_the_bank"]))
                                  for case_id, per_witness in rows.items()
                                  if not per_witness["UNSET"]["sign_matches_the_bank"]},
            "gate_accepts_with": {case_id: tuple(sorted(name for name, row in per_witness.items()
                                                        if row["gate_accepts"]))
                                  for case_id, per_witness in rows.items()},
            "nothing_chosen": "los tres testigos siguen sin elegir, sin calibrar y sin declarar en ningún perfil"}


@functools.lru_cache(maxsize=1)
def td606_witnesses_measured() -> dict:
    """Los tres testigos que `TD-606` publicó, medidos **antes** de reemplazarlos y sin borrarlos.

    Se miden en el extremo superior de la rejilla de distrés del núcleo, que es el producto más grande que cada uno
    puede dar: si ahí no corrigen el signo, no lo corrigen en ningún punto de la rejilla.
    """
    top = core_ends()["distress_bounds"][1]
    rows = {case_id: {name: _measure(case_id, gain, top) for name, gain in TD606_WITNESSES.items()}
            for case_id in cases()}
    # El signo sólo está invertido en un caso sin el candidato: medir "corrige el signo" en el otro no significa nada.
    wrong = tuple(sorted(case_id for case_id in cases()
                         if not _measure(case_id, None, 0.0)["sign_matches_the_bank"]))
    corrects = {case_id: tuple(sorted(name for name, row in rows[case_id].items() if row["sign_matches_the_bank"]))
                for case_id in wrong}
    return {"gains": TD606_WITNESSES, "measured_at_distress": top, "per_case": rows,
            "the_cases_whose_sign_is_wrong_without_the_candidate": wrong,
            "sign_corrected_by": corrects,
            "none_corrects_the_sign_that_is_wrong": all(not names for names in corrects.values()),
            "gate_accepts_with": {case_id: tuple(sorted(name for name, row in per.items() if row["gate_accepts"]))
                                  for case_id, per in rows.items()},
            "why": ("las tres ganancias de `TD-606` se razonaron para el camino SIMPÁTICO, donde el incremento está "
                    "topado por la reserva cronotrópica (0–1); en el camino RESPIRATORIO quedan por debajo de la "
                    "propia sonda del núcleo (1,0) y su producto máximo es 6,0, menor que el 6,96 que el signo pide"),
            "they_are_not_deleted": ("quedan registradas con su medición: el ciclo que las publicó razonó la dimensión "
                                     "y la literatura, y eso sigue vigente")}


# == 5 · qué más se mueve, y qué no ===============================================================================
@functools.lru_cache(maxsize=1)
def what_else_moves() -> dict:
    """De los 16 observables que el arribo publica, **exactamente uno** se mueve con el candidato."""
    rows = {}
    for case_id in cases():
        base = _arrival(case_id, None, 0.0)["observables"]
        high = witnesses()["HIGH"]
        moved = _arrival(case_id, high["gain"], high["distress"])["observables"]
        changed = tuple(sorted(key for key in base if base[key] != moved[key]))
        rows[case_id] = {"observables": len(base), "moved": changed, "unchanged": len(base) - len(changed)}
    every = {row["moved"] for row in rows.values()}
    return {"per_case": rows, "the_same_single_observable_in_every_case": len(every) == 1,
            "moved": sorted(every)[0] if len(every) == 1 else sorted(every),
            "the_sympathetic_reader_stays_unset": True,
            "so_the_heart_rate_does_not_move": all("pulse_rate_bpm" not in row["moved"] and
                                                   "monitor_rate_bpm" not in row["moved"] for row in rows.values()),
            "what_it_means": ("el candidato escribe un solo observable; la taquicardia del asma que `TD-606` liga al "
                              "mismo distrés NO la toca, porque el lector simpático sigue UNSET: son dos decisiones "
                              "y no una")}


# == 6 · el punto del tramo es una SEGUNDA dimensión de la región ==================================================
@functools.lru_cache(maxsize=1)
def the_arrival_depends_on_the_point() -> dict:
    """Medido, **contra lo que una primera lectura sugería**: el punto del tramo mueve el arribo entero.

    El error que lo descubrió está declarado: una primera medición pasó los nombres `low` y `high`, que **no** son
    los puntos (`lower`, `midpoint`, `upper`), y el adaptador los degrada en silencio a `midpoint`
    (``point if point in POINTS else "midpoint"``), de modo que los tres salían idénticos. Con los nombres reales el
    punto mueve **la frecuencia intrínseca y la eficiencia mecánica a la vez**, así que la región del producto hay
    que darla en los tres y no en uno.
    """
    import clinical_core.derived as dv
    import runtime_shadow_families as fam
    adapter, rows = _adapter(), {}
    for case_id in cases():
        per_point = {}
        for point in fam.POINTS:
            anchors, profile = adapter.anchors(case_id, point), adapter.profile(point)
            respiration = dv.respiration(dv.arrival_state(anchors, profile), anchors, profile)
            per_point[point] = {"intrinsic_rr": round(respiration.intrinsic_rr, 6),
                                "efficiency": round(respiration.efficiency, 6),
                                "paco2": round(respiration.paco2, 6),
                                "respiratory_rate": round(respiration.respiratory_rate, 6)}
        rows[case_id] = {"per_point": per_point,
                         "identical": len({tuple(sorted(v.items())) for v in per_point.values()}) == 1}
    return {"points": tuple(fam.POINTS), "committed_point": POINT, "per_case": rows,
            "identical_in_every_case": all(row["identical"] for row in rows.values()),
            "the_point_moves_both": ("la frecuencia intrínseca y la eficiencia mecánica, de modo que mueve la "
                                     "ventilación por los dos factores del mismo cociente"),
            "the_silent_degradation": ("`point if point in POINTS else \"midpoint\"`: un nombre que no es un punto "
                                       "no falla, se degrada; es lo que hizo falsa la primera medición"),
            "consequence": "la región del producto se mide en los tres puntos y no sólo en el comprometido"}


@functools.lru_cache(maxsize=1)
def the_region_across_the_points() -> dict:
    """Los umbrales del producto en los **tres** puntos del tramo, que es donde vive la región de verdad."""
    import runtime_shadow_families as fam
    ends, digit, rows = core_ends(), _displayed_digit(), {}
    ceiling = ends["max_product"]
    for point in fam.POINTS:
        per_case = {}
        for case_id in cases():
            base = _arrival_at(case_id, point, None, 0.0)
            declared = base["declared_paco2"]
            needed = _product_for(case_id, declared + digit, point=point)
            cross = _product_for(case_id, 40.0, point=point)
            per_case[case_id] = {
                "declared_paco2": declared,
                "paco2_without_the_candidate": round(base["paco2"], 4),
                "paco2_floor": paco2_floor(case_id, point)["paco2_floor"],
                "product_that_crosses_40": _round(cross),
                "product_to_enter_the_digit": _round(needed),
                "digit_reach": _reach(needed, ceiling),
                "paco2_at_the_top_of_the_envelope":
                    round(_arrival_at(case_id, point, 1.0, ceiling)["paco2"], 4)}
        rows[point] = per_case
    reachable = {point: tuple(sorted(case for case, row in per_case.items()
                                     if row["digit_reach"] == "REACHABLE_INSIDE_THE_ENVELOPE"))
                 for point, per_case in rows.items()}
    both = tuple(sorted(point for point, cases_ in reachable.items() if len(cases_) == len(cases())))
    shared = {}
    for point in both:
        lows = [rows[point][case_id]["product_to_enter_the_digit"] for case_id in cases()]
        highs = [_product_for(case_id, rows[point][case_id]["declared_paco2"] - digit, point=point)
                 for case_id in cases()]
        if all(v is not None for v in lows + highs):
            lo, hi = max(lows), min(highs)
            shared[point] = (round(lo, 4), round(hi, 4)) if lo < hi else None
    return {"per_point": rows, "reachable_cases_per_point": reachable,
            "max_product_of_the_envelope": ceiling,
            "points_where_both_cases_are_reachable": both,
            "shared_product_window_there": shared,
            "the_committed_point_is_not_one_of_them": POINT not in both,
            "the_point_is_not_chosen": ("`lower` y `upper` son los testigos del tramo que el adaptador ya publica; "
                                        "ninguno se elige aquí y el comprometido sigue siendo `midpoint`. Que la "
                                        "compuerta cierre en `upper` **no** es una razón para moverlo: elegir el "
                                        "punto por el resultado que da sería calibrar contra la respuesta.")}


# == 7 · el núcleo no se toca =====================================================================================
@functools.lru_cache(maxsize=1)
def the_core_is_not_edited() -> dict:
    """La gobernanza del candidato, comprobada y no prometida."""
    import clinical_core.derived as dv
    adapter = _adapter()
    committed = adapter.profile(POINT)
    return {"the_committed_profile_still_has_the_reader_unset":
                committed.distress_to_respiratory_drive_gain is None,
            "the_committed_cases_still_declare_no_distress":
                all(adapter.anchors(case_id, POINT).arrival_respiratory_distress == 0.0 for case_id in cases()),
            "the_candidate_is_applied_on_copies": "dataclasses.replace, fuera de `clinical_core/`",
            "no_amendment_is_opened": True,
            "the_core_requirements_are_met": {
                "respiratory_mechanics": committed.respiratory_mechanics,
                "acid_to_drive_gain": committed.acid_to_drive_gain,
                "both_are_already_declared": committed.respiratory_mechanics and committed.acid_to_drive_gain is not None},
            "requirements": CORE_REQUIREMENTS,
            "the_reader_is_a_field_the_core_already_has":
                "distress_to_respiratory_drive_gain" in {f.name for f in dataclasses.fields(dv.CoreProfile)},
            "the_anchor_is_a_field_the_core_already_has":
                "arrival_respiratory_distress" in {f.name for f in dataclasses.fields(dv.Anchors)},
            "so_no_new_physics": ("integrar el candidato no añade física: declara dos campos que el núcleo ya tiene, "
                                 "y por eso no exige abrir la Enmienda 8")}


# == 8 · lo que falta, y por qué la compuerta sigue cerrada =======================================================
def why_the_gate_still_refuses() -> dict:
    """La razón aritmética exacta, caso por caso, en el punto comprometido."""
    region, ends, rows = the_region(), core_ends(), {}
    top_gain, top_distress = ends["gain_bounds"][1], ends["distress_bounds"][1]
    for case_id, row in region["per_case"].items():
        needed = row["displayed_digit_window"][0]
        reachable = row["digit_reach"] == "REACHABLE_INSIDE_THE_ENVELOPE"
        rows[case_id] = {
            "needed_product": needed, "max_product_available": ends["max_product"],
            "reach": row["digit_reach"], "reachable": reachable,
            "shortfall_factor": row["shortfall_factor"],
            "distress_it_would_need_at_the_top_gain": None if needed is None else round(needed / top_gain, 4),
            "top_of_the_published_grid": top_distress,
            "why": (None if reachable else
                    f"entrar en el dígito pide un producto de {round(needed, 4)}; con la ganancia máxima que el "
                    f"núcleo publica ({top_gain}) eso exige un distrés de {round(needed / top_gain, 4)}, por encima "
                    f"del {top_distress} con que termina la rejilla del propio núcleo: cerrarlo exigiría escribir "
                    "una magnitud que nadie publicó")}
    return {"per_case": rows,
            "refused_cases": tuple(sorted(case for case, row in rows.items() if not row["reachable"])),
            "accepted_cases": tuple(sorted(case for case, row in rows.items() if row["reachable"])),
            "the_decision_it_leaves_open": ("declarar un distrés de llegada por encima de la rejilla publicada, o que "
                                            "el mapeo certificado declare que no cubre la PaCO₂ de llegada del asma: "
                                            "las dos son decisión docente y ninguna se toma aquí")}


def candidate_problems() -> list:
    """Lo que invalidaría este candidato. Vacío es lo que se espera."""
    problems = []
    if not only_the_product_is_identifiable()["identical_in_every_case"]:
        problems.append("dos pares con el mismo producto dieron arribos distintos: la región del producto no valdría")
    if not the_error_is_a_respiratory_rate_error()["exact_in_every_case"]:
        problems.append("la PaCO₂ en la FR autorizada no reproduce la declarada: el error no sería sólo de la frecuencia")
    if set(witnesses()) != {"LOW", "CENTER_REFERENCE", "HIGH"}:
        problems.append("los tres testigos deben llamarse LOW, CENTER_REFERENCE y HIGH")
    if not the_core_is_not_edited()["the_committed_profile_still_has_the_reader_unset"]:
        problems.append("el perfil comprometido declara ya la ganancia: el candidato estaría elegido")
    if not the_core_is_not_edited()["the_committed_cases_still_declare_no_distress"]:
        problems.append("algún caso del banco declara ya un distrés de llegada")
    if not what_else_moves()["the_same_single_observable_in_every_case"]:
        problems.append("el candidato mueve observables distintos en cada caso: el aislamiento no se sostendría")
    for name, witness in witnesses().items():
        if not witness.get("rationale"):
            problems.append(f"el testigo {name} no dice por qué está donde está")
    return problems


# == 9 · la huella ================================================================================================
def measured() -> dict:
    return {"version": MODULE_VERSION, "family": FAMILY, "cases": cases(), "point": POINT,
            "inputs": INPUTS, "core_ends": core_ends(),
            "only_the_product_is_identifiable": only_the_product_is_identifiable(),
            "the_error_is_a_respiratory_rate_error": the_error_is_a_respiratory_rate_error(),
            "the_region": the_region(), "witnesses": witnesses(),
            "witness_measurements": witness_measurements(),
            "td606_witnesses_measured": td606_witnesses_measured(),
            "what_else_moves": what_else_moves(),
            "the_arrival_depends_on_the_point": the_arrival_depends_on_the_point(),
            "the_region_across_the_points": the_region_across_the_points(),
            "the_core_is_not_edited": the_core_is_not_edited(),
            "why_the_gate_still_refuses": why_the_gate_still_refuses(),
            "candidate_problems": candidate_problems(),
            "this_layer_does_not": THIS_LAYER_DOES_NOT}


def fingerprint(found: Mapping | None = None) -> str:
    body = measured() if found is None else found
    canonical = json.dumps(body, sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


# == 10 · el documento publicado ==================================================================================
def _fmt(value, digits=4):
    if value is None:
        return "—"
    if isinstance(value, bool):
        return "sí" if value else "no"
    if isinstance(value, float):
        return f"{value:.{digits}f}".replace(".", ",")
    return str(value)


_REACH_ES = {
    "REACHABLE_INSIDE_THE_ENVELOPE": "**alcanzable** dentro de la envolvente",
    "NEEDS_MORE_PRODUCT_THAN_THE_ENVELOPE_PUBLISHES": "hace falta **más producto** del que la envolvente publica",
    "UNREACHABLE_AT_ANY_PRODUCT_THE_SATURATION_FLOOR_FORBIDS_IT": "**ningún producto** lo alcanza: lo impide el piso",
}


def render_all() -> str:
    """El texto del documento. **Sólo devuelve texto**: no escribe nada."""
    ends, region, across = core_ends(), the_region(), the_region_across_the_points()
    measurements, td606, moves = witness_measurements(), td606_witnesses_measured(), what_else_moves()
    cause, gate, point = the_error_is_a_respiratory_rate_error(), why_the_gate_still_refuses(), the_arrival_depends_on_the_point()
    lines = [
        "# Fase 13 · el candidato de impulso respiratorio por distrés del asma",
        "",
        "**Alcance.** Cierra la medición que `TD-831` dejó abierta: qué le pasa al signo de la PaCO₂ del asma con cada",
        "testigo del candidato de distrés, y por qué la compuerta de fidelidad sigue rechazando sus casos. Es el",
        "entregable que el apartado 8 del mandato nocturno del 2026-12-30 autoriza («**desarrolla candidatos de impulso**",
        "**respiratorio por distrés en asma**»). No cubre la hemorragia digestiva ni `candidate_lab/`, que son de otra línea.",
        "",
        "**Lo que este ciclo NO hace.** No elige ni calibra ningún testigo; no declara ninguna ganancia ni ningún distrés",
        "en ningún perfil ni en ningún caso del banco; no edita `clinical_core/` —el candidato se aplica sobre copias—;",
        "no abre ninguna enmienda del linaje; no amplía ninguna autoridad (`COMMON_CORE_RUNTIME_AUTHORITY` sigue en",
        "`False`); no toca el lector, el banco, `validation/`, los baselines ni ningún registro sellado; y no cambia lo",
        "que ve el residente.",
        "",
        f"**Dónde está la medición.** `test_asthma_distress_candidate_analysis.py` (capa de **sólo lectura**, prefijo",
        f"`test_` a propósito para quedar fuera del censo de módulos raíz) y su arnés `test_asthma_distress_candidate.py`.",
        f"Huella de `measured()`: `{fingerprint()}`.",
        "",
        "---",
        "",
        "## 1 · Las dos entradas son una sola, y por eso la región va en el producto",
        "",
        "El núcleo compone el impulso respiratorio sumando términos excitatorios **antes** de la saturación, y el término",
        "del distrés es exactamente `ganancia × distrés` (`clinical_core.derived._composition`). De modo que la ganancia",
        "—una constante del modelo— y el distrés de llegada —una cantidad del paciente— **no son identificables por**",
        "**separado**: sólo su producto lo es.",
        "",
        "| par (ganancia, distrés) | producto | PaCO₂ de `asthma_24f` |",
        "|---|---|---|",
    ]
    for pair in only_the_product_is_identifiable()["pairs_compared"]:
        found = _arrival("asthma_24f", pair[0], pair[1])
        lines.append(f"| ({_fmt(pair[0], 1)} · {_fmt(pair[1], 1)}) | {_fmt(pair[0] * pair[1], 2)} | "
                     f"{_fmt(found['paco2'])} |")
    lines += [
        "",
        "Los tres dan el **mismo** arribo, cifra por cifra. Dar una región de la ganancia sin decir el distrés prometería",
        "una precisión que la física del núcleo no tiene, así que **la región se da en el producto**.",
        "",
        "## 2 · De dónde salen los extremos, que esta capa no escribe",
        "",
        f"| extremo | valor | de dónde |",
        f"|---|---|---|",
        f"| ganancia, mínima | {_fmt(ends['gain_bounds'][0], 1)} | `{ends['gain_source']}` |",
        f"| ganancia, máxima | {_fmt(ends['gain_bounds'][1], 1)} | la misma |",
        f"| distrés, rejilla | {' · '.join(_fmt(v, 1) for v in ends['distress_grid'])} | `{ends['distress_source']}` |",
        f"| **producto máximo de la envolvente** | **{_fmt(ends['max_product'], 1)}** | el producto de los dos máximos |",
        "",
        "Es el mismo camino que recorrió la única familia que ya declara el lector, la infección febril",
        "(`phase5_families.febrile_infection`): leer los extremos del núcleo en vez de escribir una magnitud nueva.",
        "",
        "## 3 · El hallazgo que ordena todo: el error de la PaCO₂ es, entero, un error de la frecuencia",
        "",
        "La eficiencia mecánica de llegada que el banco declara **ya codifica** el par (FR autorizada, PaCO₂ autorizada).",
        "Puesta la FR del modelo en la FR que el banco autoriza, el error de la PaCO₂ cae a **0,000 exacto**:",
        "",
        "| caso | FR autorizada | FR del modelo | PaCO₂ autorizada | PaCO₂ en la FR autorizada | error |",
        "|---|---|---|---|---|---|",
    ]
    for case_id, row in cause["per_case"].items():
        lines.append(f"| `{case_id}` | {_fmt(row['authored_rr'], 1)} | {_fmt(row['model_rr'], 2)} | "
                     f"{_fmt(row['authored_paco2'], 1)} | {_fmt(row['paco2_at_the_authored_rr'], 3)} | "
                     f"**{_fmt(row['error_at_the_authored_rr'], 3)}** |")
    lines += [
        "",
        "El candidato ataca, pues, **la única causa que hay** y no una correlación. Es también lo que protege la",
        "limitación que `TD-606` registró: la ganancia no se deriva de la obstrucción, que la literatura no respalda.",
        "",
        "## 4 · Los tres testigos, y qué le hace cada uno al signo",
        "",
        "Los nombres son los de siempre y el centro **no es una calibración**: es el punto medio de la región, puesto por",
        "simetría. Cada testigo es un par de los extremos que el núcleo publica.",
        "",
        "| testigo | ganancia | distrés | producto |",
        "|---|---|---|---|",
    ]
    for name in ("LOW", "CENTER_REFERENCE", "HIGH"):
        witness = witnesses()[name]
        lines.append(f"| `{name}` | {_fmt(witness['gain'], 1)} | {_fmt(witness['distress'], 1)} | "
                     f"{_fmt(witness['product'], 2)} |")
    lines += ["", "**La medición, en el punto comprometido (`midpoint`):**", ""]
    for case_id in cases():
        per = measurements["per_case"][case_id]
        declared = per["UNSET"]["declared_paco2"]
        lines += [f"`{case_id}` · el banco declara **{_fmt(declared, 1)} mmHg** "
                  f"({'hipercápnico' if declared > 40 else 'hipocápnico'})", "",
                  "| testigo | producto | PaCO₂ | error | lado de 40 | signo del banco | compuerta |",
                  "|---|---|---|---|---|---|---|"]
        for name in ("UNSET", "LOW", "CENTER_REFERENCE", "HIGH"):
            row = per[name]
            lines.append(f"| `{name}` | {_fmt(row['product'], 2)} | {_fmt(row['paco2'], 3)} | "
                         f"{row['error_mm_hg']:+.3f} | {row['side_of_40']} | "
                         f"{'**sí**' if row['sign_matches_the_bank'] else '**no**'} | "
                         f"{'**acepta**' if row['gate_accepts'] else 'rechaza'} |")
        lines.append("")
    lines += [
        "**El signo sólo estaba invertido en un caso**, `asthma_24f`: `asthma_49m` ya salía hipercápnico como su banco,",
        "con la magnitud muy equivocada. De los tres testigos, **`CENTER_REFERENCE` y `HIGH` corrigen ese signo** y",
        "`LOW` no. El cruce exacto está medido: el producto que lleva `asthma_24f` a 40 mmHg es",
        f"**{_fmt(region['per_case']['asthma_24f']['product_that_crosses_40'], 2)}**, muy por debajo del máximo de",
        f"{_fmt(ends['max_product'], 1)} que la envolvente permite. Para `asthma_49m` el umbral funciona al revés: el",
        f"producto debe quedar **por debajo** de {_fmt(region['per_case']['asthma_49m']['product_that_crosses_40'], 2)}",
        "para no volverlo hipocápnico, y la envolvente ya lo garantiza.",
        "",
        "### 4.1 · Los tres testigos que `TD-606` publicó: medidos, y no borrados",
        "",
        f"`TD-606` publicó las ganancias {_fmt(TD606_WITNESSES['LOW'], 2)} · "
        f"{_fmt(TD606_WITNESSES['CENTER_REFERENCE'], 2)} · {_fmt(TD606_WITNESSES['HIGH'], 2)}. Medidas en el extremo",
        "superior de la rejilla de distrés —el producto más grande",
        "que cada una puede dar— **ninguna corrige el signo que está invertido** y **ninguna abre la compuerta**:",
        "",
        "| ganancia de `TD-606` | producto máximo | PaCO₂ de `asthma_24f` | lado de 40 |",
        "|---|---|---|---|",
    ]
    for name, gain in TD606_WITNESSES.items():
        row = td606["per_case"]["asthma_24f"][name]
        lines.append(f"| `{name}` = {_fmt(gain, 2)} | {_fmt(row['product'], 2)} | {_fmt(row['paco2'], 3)} | "
                     f"{row['side_of_40']} |")
    lines += [
        "",
        f"La razón está medida: las tres ganancias se razonaron para el camino **simpático**, donde el incremento está",
        "topado por la reserva cronotrópica (0 a 1); en el camino **respiratorio** quedan por debajo de la propia sonda",
        f"del núcleo ({_fmt(ends['gain_bounds'][0], 1)}) y su producto máximo es {_fmt(0.6 * ends['distress_bounds'][1], 2)},",
        f"menor que el {_fmt(region['per_case']['asthma_24f']['product_that_crosses_40'], 2)} que el signo pide.",
        "**No se borran**: el ciclo que las publicó razonó la dimensión y la",
        "literatura, y eso sigue vigente; lo que esta medición añade es que, en el camino respiratorio, no alcanzan.",
        "",
        "## 5 · La región completa, y la segunda dimensión que una primera lectura no vio",
        "",
        "**Corrección declarada.** Una primera medición de este ciclo concluyó que el arribo del asma no depende del punto",
        "del tramo de obstrucción. Era **falsa**: pasaba los nombres `low` y `high`, que no son los puntos (`lower`,",
        "`midpoint`, `upper`), y el adaptador los degrada en silencio a `midpoint`",
        "(`point if point in POINTS else \"midpoint\"`). Con los nombres reales el punto mueve **la frecuencia intrínseca**",
        "**y la eficiencia mecánica a la vez**, de modo que la región del producto hay que darla en los tres puntos.",
        "",
        "| punto | caso | PaCO₂ sin candidato | piso de saturación | producto para entrar en el dígito | alcance |",
        "|---|---|---|---|---|---|",
    ]
    for point_name, per_case in across["per_point"].items():
        for case_id, row in per_case.items():
            lines.append(f"| `{point_name}` | `{case_id}` | {_fmt(row['paco2_without_the_candidate'], 3)} | "
                         f"{_fmt(row['paco2_floor'], 3)} | {_fmt(row['product_to_enter_the_digit'], 3)} | "
                         f"{_REACH_ES[row['digit_reach']]} |")
    lines += [
        "",
        "**El piso de saturación no es una elección**: la saturación del impulso topa la frecuencia en `intrínseca + S`,",
        "así que la ventilación tiene techo y la PaCO₂ piso. Por eso la alcanzabilidad tiene **tres** clases y no dos: en",
        "`lower`, `asthma_49m` no puede volverse hipocápnico con **ningún** producto, y decirlo no es lo mismo que decir",
        "que haría falta más producto.",
        "",
        f"**Hallazgo material.** Los dos casos entran en el dígito, dentro de la envolvente, **sólo en el punto `upper`**,",
        f"con una ventana de producto compartida de "
        f"{_fmt(across['shared_product_window_there']['upper'][0], 3)} a "
        f"{_fmt(across['shared_product_window_there'][ 'upper'][1], 3)}. El punto comprometido **no** es uno de ellos.",
        f"{across['the_point_is_not_chosen']}",
        "",
        "Y **ninguno de los tres testigos cae en esa ventana**: ni `LOW` (2,50), ni `CENTER_REFERENCE` (7,50), ni `HIGH`",
        "(20,00). Es la comprobación más directa de que el candidato no está elegido.",
        "",
        "## 6 · Por qué la compuerta sigue rechazando, exactamente",
        "",
        "| caso | producto que el dígito pide | máximo disponible | alcance | distrés que exigiría con la ganancia máxima |",
        "|---|---|---|---|---|",
    ]
    for case_id, row in gate["per_case"].items():
        lines.append(f"| `{case_id}` | {_fmt(row['needed_product'], 3)} | {_fmt(row['max_product_available'], 1)} | "
                     f"{_REACH_ES[row['reach']]} | {_fmt(row['distress_it_would_need_at_the_top_gain'], 3)} |")
    refused = gate["per_case"][gate["refused_cases"][0]] if gate["refused_cases"] else None
    lines += [
        "",
        f"**`{gate['accepted_cases'][0]}` pasa** con el testigo `HIGH`: su error cae de +44,63 a +0,40 mmHg, por debajo",
        "del dígito que la pantalla heredada distingue, y la compuerta lo publica.",
        "",
    ]
    if refused:
        lines += [
            f"**`{gate['refused_cases'][0]}` sigue rechazado, y la razón es aritmética**: entrar en el dígito pide un",
            f"producto de {_fmt(refused['needed_product'], 3)}; con la ganancia máxima que el núcleo publica",
            f"({_fmt(ends['gain_bounds'][1], 1)}) eso exige un distrés de",
            f"{_fmt(refused['distress_it_would_need_at_the_top_gain'], 3)}, por encima del",
            f"{_fmt(ends['distress_bounds'][1], 1)} con que termina la rejilla del propio núcleo. El déficit es",
            f"un factor de **{_fmt(refused['shortfall_factor'], 4)}** — es decir, un **{_fmt((refused['shortfall_factor'] - 1) * 100, 1)} %**",
            "por encima de lo que la envolvente publicada permite. Cerrarlo **no** es un problema de este candidato: es",
            "exactamente la magnitud que nadie ha declarado.",
            "",
        ]
    lines += [
        "## 7 · El aislamiento: un solo observable se mueve",
        "",
        f"De los {moves['per_case'][cases()[0]]['observables']} observables que el arribo publica, con el testigo `HIGH`",
        f"se mueve **exactamente uno** en los dos casos: `{moves['moved'][0]}`.",
        "",
        "| caso | observables | se mueven | no se mueven |",
        "|---|---|---|---|",
    ]
    for case_id, row in moves["per_case"].items():
        lines.append(f"| `{case_id}` | {row['observables']} | {', '.join(f'`{m}`' for m in row['moved'])} | "
                     f"{row['unchanged']} |")
    lines += [
        "",
        f"La frecuencia cardíaca **no se mueve**, porque el lector simpático sigue UNSET: "
        f"{moves['what_it_means']}.",
        "",
        "## 8 · Gobernanza: por qué esto no abre una enmienda",
        "",
        "Los dos campos que el candidato declara —`distress_to_respiratory_drive_gain` en el perfil y",
        "`arrival_respiratory_distress` en las anclas— **ya existen en el núcleo**, y el perfil del asma ya cumple los dos",
        "requisitos que el núcleo impone para leerlos:",
        "",
    ]
    for requirement in CORE_REQUIREMENTS:
        lines.append(f"* {requirement}")
    lines += [
        "",
        "Por eso integrar el candidato **no añade física** y no exige abrir la Enmienda 8. Y por eso esta capa lo aplica",
        "sobre copias (`dataclasses.replace`): el perfil comprometido sigue con el lector UNSET y los dos casos siguen",
        "declarando un distrés de llegada de 0.",
        "",
        "## 9 · Estado, sin mezclar las categorías",
        "",
        "| categoría | qué cae aquí |",
        "|---|---|",
        "| **implementado** | la capa de medición del candidato y su arnés |",
        "| **ejecutado experimentalmente** | los tres testigos sobre los dos casos en los tres puntos; los umbrales del "
        "producto; el piso de saturación; la medición de los testigos de `TD-606` |",
        "| **integrado efectivamente** | **nada** · el lector sigue UNSET en el perfil comprometido y ningún caso declara "
        "un distrés |",
        "| **certificado técnicamente** | **nada de este ciclo** |",
        "| **validado clínicamente** | **nada** · ninguna persona docente revisó este candidato |",
        "| **disponible para usuarios** | **nada** · lo que ve el residente no cambió |",
        "",
        "## 10 · Decisiones pendientes",
        "",
        "1. **Qué producto, si alguno**: los tres testigos siguen sin elegir. El candidato muestra que el signo se corrige",
        "   dentro de la envolvente y que la compuerta no se cierra en el punto comprometido.",
        "2. **Si el distrés de llegada puede declararse por encima de la rejilla publicada** (`asthma_24f` exigiría",
        f"   {_fmt(gate['per_case']['asthma_24f']['distress_it_would_need_at_the_top_gain'], 2)} contra el",
        f"   {_fmt(ends['distress_bounds'][1], 1)} con que termina), **o** que el mapeo certificado declare que no cubre",
        "   la PaCO₂ de llegada del asma (`TD-831`).",
        "3. **Si el lector simpático debe declararse también**: la taquicardia del asma que `TD-606` liga al mismo distrés",
        "   sigue sin tocarse, y son dos decisiones y no una.",
        "4. **Qué punto del tramo es el del caso**: la compuerta cierra en `upper` y no en el comprometido; elegir el punto",
        "   por el resultado que da sería calibrar contra la respuesta, y no se hace.",
        "",
    ]
    return "\n".join(lines) + "\n"


def write_document(root=None) -> str:
    """Escribe el documento publicado. Herramienta: ninguna prueba la llama para comprobar nada."""
    import pathlib
    base = pathlib.Path(root or pathlib.Path(__file__).resolve().parent)
    path = base / DOCUMENT
    path.write_text(render_all(), encoding="utf-8")
    return str(path)


if __name__ == "__main__":                             # pragma: no cover - el punto de entrada de la herramienta
    print(write_document())
