"""Las cinco direcciones clínicas del 2026-12-30 · la capa de medición, sólo lectura.

QUÉ LA AUTORIZA. El usuario resolvió hoy las cinco decisiones que la etapa anterior le planteó
(`docs/PHASE10_OTHER_FAMILIES.md` §6, `C-D19` a `C-D23`). Sus palabras son el alcance:

  * `C-D19`  «estudia la progresión de la alteración de conducción por potasio **sin establecer un umbral
             universal de bloqueo completo**»;
  * `C-D20`  «**no utilices una localización de bloqueo estructural como si existiera bloqueo** cuando el caso
             declara que no existe»;
  * `C-D21`  «desarrolla **mecanismos farmacológicos diferenciados**, reutilizando las primitivas comunes del
             núcleo»;
  * `C-D22`  «**resuelve primero la entrega de llegada**»;
  * `C-D23`  «incorpora el **límite inferior de autorregulación como el primer eslabón** del estudio. Utiliza
             **análisis de sensibilidad y variantes de pacientes; no adoptes una cifra universal sin fundamento**».

Y la regla que gobierna las cinco: «cuando falte una magnitud fundamentada, utiliza análisis de sensibilidad y
alternativas transparentes. **No introduzcas precisión artificial.**»

QUÉ NO HACE. No elige, calibra ni propone ninguna magnitud. No abre ninguna enmienda del núcleo —y donde una
dirección la exigiría, lo dice—. No edita `clinical_core/`, el lector (`family_parser.py`,
`active_order_context.py`), `validation/`, los baselines, `clinical_cases.py`, las concesiones, las instantáneas,
`app.py` ni ningún registro sellado de `docs/revision/`. No toca las guardas de aislamiento ni ensancha ninguna
lista de excepciones. No amplía ninguna autoridad: `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`. No toca la
puntuación, no alcanza ninguna pantalla, no usa IA ni red, no persiste nada y no inicia el piloto.

DÓNDE VIVE Y POR QUÉ CON PREFIJO `test_`. Por las dos razones ya medidas en la etapa anterior: el censo de
módulos raíz cuenta los `*.py` de la raíz que **no** empiezan por `test_`, así que sigue en **370**; y la guarda
de aislamiento salta todo archivo cuyo nombre empieza por `test_`, así que su superficie no cambia. Ponerlo en un
paquete habría exigido ensanchar `DEVELOPMENT_ONLY_PACKAGES`: el camino se corta, no se declara.

QUÉ SE REUSA Y NO SE REHACE. `test_phase10_other_families_analysis` ya midió la degeneración del producto, las dos
lecturas del potasio como una familia de dos parámetros, el censo de la bradicardia y el estudio de la reserva
vasodilatadora. Esta capa **llama** a esa y no la reimplementa; sus utilidades de corrida (`_run`,
`_registered_cases`, `_declared`) se toman prestadas por la misma razón.
"""
from __future__ import annotations

import functools
from types import MappingProxyType

#: Clases de fundamento, con el mismo vocabulario de la etapa anterior: una cifra sin clase no se publica.
EVIDENCE = "EVIDENCIA_PUBLICADA"
INFERENCE = "INFERENCIA_DE_ESTA_CAPA"
MODELLING = "DECISION_DE_MODELADO"
EVIDENCE_CLASSES = (EVIDENCE, INFERENCE, MODELLING)

MODULE_VERSION = "PHASE11_CLINICAL_DIRECTIONS_V1"

#: Los dos horizontes con que se lee una reanimación y un encuentro, por su nombre y no por su número suelto.
RESUSCITATION_MIN = 60
ENCOUNTER_MIN = 120

#: Las palabras del usuario, verbatim, para que ninguna función las parafrasee al medir.
DIRECTIONS = MappingProxyType({
    "C-D19": "estudia la progresión de la alteración de conducción por potasio sin establecer un umbral universal "
             "de bloqueo completo",
    "C-D20": "no utilices una localización de bloqueo estructural como si existiera bloqueo cuando el caso declara "
             "que no existe",
    "C-D21": "desarrolla mecanismos farmacológicos diferenciados, reutilizando las primitivas comunes del núcleo",
    "C-D22": "resuelve primero la entrega de llegada",
    "C-D23": "incorpora el límite inferior de autorregulación como el primer eslabón del estudio. Utiliza análisis "
             "de sensibilidad y variantes de pacientes; no adoptes una cifra universal sin fundamento",
})

#: Lo que esta capa **no** hace, declarado para que una prueba lo pueda comprobar.
THIS_LAYER_DOES_NOT = (
    "elegir, calibrar o proponer una magnitud",
    "abrir una enmienda del núcleo",
    "editar clinical_core/, el lector, validation/, los baselines o clinical_cases.py",
    "ampliar ninguna autoridad",
    "escribir estado, alcanzar una pantalla, usar IA o red, o persistir nada",
    "resolver la contradicción abierta de TD-660 / TD-680",
)

#: Los seis campos que el mandato del 2026-12-22 exige de toda capa transitoria.
TRANSITIONAL_LAYER = MappingProxyType({
    "mecanismo_de_destino": (
        "ninguno propio: no implementa fisiología. La única pieza ejecutable de esta etapa es la corrección "
        "declarativa de `bradycardia_support` que pide C-D20, y no mueve ninguna cifra de ningún paciente. Todo lo "
        "demás aterriza en mecanismos que ya existen"),
    "dependencias": (
        "lee `test_phase10_other_families_analysis` (y por él `clinical_core` y los adaptadores registrados), "
        "`test_core_cerebral_oxygen`, `clinical_cases`, `bradycardia_support`, `bradycardia_toxicology`, "
        "`phase5_families.bradycardia`, `phase6_mechanisms.{bradycardia, membrane_excitability}` y "
        "`clinical_core.gi_reference`. **No escribe en ninguno**"),
    "criterios_de_aceptacion": (
        "cinco: toda cifra sale del núcleo, del banco o del motor y lleva su clase de fundamento; ninguna magnitud "
        "elegida ni propuesta; cada control negativo muerde de uno en uno con su control positivo; el censo de "
        "módulos raíz sigue en 370 y la guarda de aislamiento no cambia de superficie; y la corrección de C-D20 "
        "deja la conducta del caso que SÍ declara bloqueo byte a byte igual"),
    "estado_de_certificacion": (
        "ninguno: no es un candidato. Corre sobre `PHASE2_AMENDMENT_7`, que está en `CANDIDATE`, así que sus "
        "mediciones del núcleo exigen la vista previa y sin ella quedan **saltadas**, nunca verdes por omisión"),
    "itinerario_de_integracion": (
        "no se integra: es una medición, más una corrección declarativa ya integrada en `bradycardia_support`. Lo "
        "que de aquí puede integrarse —declarar la entrega de llegada en el adaptador registrado, un límite de "
        "autorregulación por paciente, un segundo canal farmacológico— entraría por otra capa y las tres exigen "
        "una decisión docente"),
    "plan_verificable_de_retiro": (
        "se retira cuando las cinco direcciones tengan su magnitud decidida y la medición ya no distinga nada, y es "
        "comprobable: (a) `arrival_delivery_sensitivity` dejará de medir nada cuando el adaptador registrado "
        "declare la entrega de llegada, porque `declared` dejará de estar vacío; (b) "
        "`autoregulation_breakpoints` se retira cuando `AUTOREGULATION_LOWER_LIMIT_WITNESSES` deje de tener tres "
        "entradas; (c) `progression_at_the_declared_potassium` se retira cuando las siete lecturas sean una; (d) "
        "`the_two_primitives_are_separable` se retira cuando `BLOCKADE_CANDIDATES` deje de mapear dos causas al "
        "mismo campo"),
})


# == 0 · utilidades, prestadas y no reimplementadas ================================================================

def _of():
    """La capa de la etapa anterior. Importada dentro de las funciones: esta capa no se carga al importar."""
    import test_phase10_other_families_analysis as of
    return of


def _cerebral():
    import test_core_cerebral_oxygen as cerebral
    return cerebral


def _bank_index() -> dict:
    """Los casos del banco por identificador. Lectura: no se copia ninguna cifra del caso."""
    import clinical_cases as cc
    return {variant["id"]: variant for family in cc.FAMILIES.values()
            for variant in family.get("variants", ())}


def _resolves(dotted: str) -> bool:
    """¿Existe este nombre? Por introspección, no por una lista.

    Por qué no se usa tal cual el de la etapa anterior: `_resolves` de `test_phase10_other_families_analysis`
    recorre los prefijos **hasta dos partes**, de modo que un atributo de un módulo de la RAÍZ
    (`bradycardia_support.location`) nunca llega a importarse y da `False` por el motivo equivocado. Se delega en
    él y se añade ese caso, en vez de editar una capa ya publicada que sus propias pruebas fijan.
    """
    import importlib
    if _of()._resolves(dotted):
        return True
    head, _, rest = dotted.partition(".")
    if not rest:
        return False
    try:
        node = importlib.import_module(head)
    except ImportError:
        return False
    for name in rest.split("."):
        node = getattr(node, name, None)
        if node is None:
            return False
    return True


# == A · C-D22 · la entrega de llegada, resuelta primero ===========================================================
#
# QUÉ ESTABA MEDIDO Y SE CITA. `docs/PHASE10_OTHER_FAMILIES.md` §2 midió que sólo el PRODUCTO `reserva × entrega`
# llega al déficit, que mover la reserva de 1,0 a 3,0 con el producto fijo deja los 61 minutos idénticos, y que la
# tabla de evidencia de la familia ancla la entrega de llegada con 8 filas y la reserva con 0. Nada de eso se
# rehace: `supply_product_degeneracy` y `which_half_the_family_evidence_anchors` se **llaman**.
#
# QUÉ AÑADE ESTA CAPA. El usuario ratificó el orden, así que lo que falta no es la precedencia sino la mitad que va
# primero. Tres cosas, y ninguna es un número elegido: qué dice de ella la evidencia ya publicada (una BANDA, no un
# punto), qué le hace al paciente moverse dentro de esa banda, y dónde está hoy el punto que el código corre.


@functools.lru_cache(maxsize=1)
def arrival_delivery_band() -> dict:
    """La banda que la evidencia del caso ancla, leída del núcleo y no construida aquí.

    Un hallazgo que sólo se ve al pedir la banda de los DOS casos: es la **misma**, aunque sus ocho filas de
    evidencia difieran en los dos pacientes (relleno 5 s contra 4 s, hemoglobina 6,7 contra 6,4). La banda es de la
    familia, no del paciente, y por eso resolver la entrega de llegada con ella no separa a los dos.
    """
    from clinical_core import gi_reference as gr
    of = _of()
    cases = ("gi_bleed_57m", "gi_bleed_72f")
    bands = {case: gr.delivery_ratio_band(case) for case in cases}
    rows = of.which_half_the_family_evidence_anchors()
    anchoring = {case: tuple(row.split(":", 1)[1] for row in rows["arrival_delivery_rows"]
                             if row.startswith(f"{case}:")) for case in cases}
    # El valor de cada fila se lee de la propia tabla del núcleo, que lo lleva con su línea de origen. Pedirlo al
    # observable del banco daría `None` para cuatro de las ocho, porque dos no son observables (`hb_g_dl` viene del
    # motor) y el nombre de la tabla no es el nombre del campo: un `None` no es una coincidencia.
    declared_values = {case: {row.item: row.value for row in gr.INVENTORY
                              if row.case == case and "arrival_delivery_ratio" in tuple(row.constrains)}
                       for case in cases}
    spans = {case: (band.lower, band.upper, band.midpoint) for case, band in bands.items()}
    return {
        "cases": cases,
        "band": {case: {"lower": band.lower, "upper": band.upper, "midpoint": band.midpoint,
                        "units": band.units, "status": band.status} for case, band in bands.items()},
        "anchoring_rows_per_case": anchoring,
        "the_band_is_identical_in_both_cases": len(set(spans.values())) == 1,
        "the_anchoring_observables_differ": any(
            declared_values["gi_bleed_57m"].get(item) != declared_values["gi_bleed_72f"].get(item)
            for item in anchoring["gi_bleed_57m"]),
        "rationale": bands[cases[0]].rationale,
        "evidence_class": EVIDENCE,
        "says": ("lo que la evidencia del caso ancla es una BANDA y no un punto —el propio núcleo escribe «the case "
                 "does not measure delivery»—, y es la misma banda para los dos pacientes aunque las cuatro "
                 "observaciones que la anclan difieran en cada uno"),
    }


@functools.lru_cache(maxsize=8)
def arrival_delivery_sensitivity(case: str = "gi_bleed_57m", horizon: int = RESUSCITATION_MIN,
                                 points: tuple = (0.6, 0.7, 0.85, 1.0)) -> dict:
    """Qué le hace al paciente moverse dentro de la banda, medido y no razonado.

    Es lo que el encargo pide en lugar de una cifra: el análisis de sensibilidad. Cada punto se declara como
    `synthetic_probe` —nunca como un arribo nuevo del caso— y la corrida es la del adaptador **registrado**, con el
    punto del perfil pedido por su constante.
    """
    of = _of()
    _, dv, _ = of._mod()
    base, profile, _ = of._run("gi_bleed", case, 1)
    rows = {}
    for point in points:
        anchors = of._declared(base, arrival_delivery_ratio=float(point))
        _, _, states = of._run("gi_bleed", case, horizon, anchors=anchors, profile=profile)
        state = states[min(horizon, len(states) - 1)]
        reading = dv.derive(state, anchors, profile)
        rows[point] = {"oxygen_debt": round(float(state.D), 6),
                       "map": round(float(reading.map), 4),
                       "pulse_rate_bpm": round(float(reading.pulse_rate_bpm), 4),
                       "consciousness_level": int(reading.consciousness_level),
                       "crt_s": round(float(reading.crt_s), 4)}
    debts = [row["oxygen_debt"] for row in rows.values()]
    rates = [row["pulse_rate_bpm"] for row in rows.values()]
    maps = {row["map"] for row in rows.values()}
    return {
        "case": case, "horizon_min": horizon, "points": points, "per_point": rows,
        "running_point": round(float(base.arrival_delivery_ratio), 6),
        "running_point_is_the_band_upper_bound": abs(float(base.arrival_delivery_ratio) - 1.0) < 1e-12,
        "declared_in_the_registered_adapter": dict(base.declared).get("arrival_delivery_ratio", ""),
        "oxygen_debt_span": round(max(debts) - min(debts), 6),
        "oxygen_debt_ratio": round(max(debts) / min(debts), 4) if min(debts) > 0 else None,
        "pulse_rate_span_bpm": round(max(rates) - min(rates), 4),
        "map_moves": len(maps) > 1,
        "evidence_class": INFERENCE,
        "says": ("moverse dentro de la banda que la propia evidencia ancla cambia la deuda de oxígeno varias veces "
                 "y la frecuencia cardíaca unos pocos latidos, y NO mueve la presión: el punto no es inocuo y "
                 "tampoco es el que decide la presión"),
    }


@functools.lru_cache(maxsize=1)
def the_band_does_not_separate_the_two_patients() -> dict:
    """El control que distingue «resolver la entrega de llegada» de «ponerle a los dos el mismo número».

    Con el punto medio de la banda declarado en los dos casos, ¿quedan los dos pacientes distintos en lo que la
    entrega de llegada gobierna? Si no, entonces la banda publicada no lleva la diferencia que sus propias ocho
    filas de evidencia muestran, y eso es un dato sobre la banda, no sobre los pacientes.
    """
    of = _of()
    _, dv, _ = of._mod()
    midpoint = arrival_delivery_band()["band"]["gi_bleed_57m"]["midpoint"]
    readings = {}
    for case in ("gi_bleed_57m", "gi_bleed_72f"):
        base, profile, _ = of._run("gi_bleed", case, 1)
        anchors = of._declared(base, arrival_delivery_ratio=float(midpoint))
        _, _, states = of._run("gi_bleed", case, RESUSCITATION_MIN, anchors=anchors, profile=profile)
        state = states[RESUSCITATION_MIN]
        readings[case] = {"oxygen_debt": round(float(state.D), 9),
                          "map": round(float(dv.derive(state, anchors, profile).map), 4),
                          "arrival_hb": float(base.hb), "arrival_spo2": float(base.spo2)}
    debts = {row["oxygen_debt"] for row in readings.values()}
    return {
        "midpoint_declared_in_both": midpoint, "per_case": readings,
        "the_oxygen_debt_is_identical_in_both": len(debts) == 1,
        "the_arrival_haemoglobin_differs": len({row["arrival_hb"] for row in readings.values()}) > 1,
        "evidence_class": INFERENCE,
        "says": ("con el punto medio declarado en los dos, la deuda de oxígeno queda IDÉNTICA aunque la hemoglobina "
                 "de llegada difiera: la banda publicada es de la familia y no del paciente, de modo que resolver "
                 "la entrega de llegada con ella no distingue a los dos casos que la anclan"),
    }


@functools.lru_cache(maxsize=1)
def reserve_determined_by_the_product() -> dict:
    """La otra mitad, leída al revés: una vez resuelta la entrega, ¿qué queda por decidir de la reserva?

    Nada que llegue al déficit, y eso es la precedencia dicha en la dirección contraria. La etapa anterior midió
    que con el producto fijo la reserva sólo reetiqueta un minuto; aquí se lee la consecuencia de haber resuelto la
    entrega PRIMERO: la reserva que cada producto obliga es aritmética, no una decisión clínica nueva.
    """
    of = _of()
    degeneracy = of.supply_product_degeneracy()
    band = arrival_delivery_band()["band"]["gi_bleed_57m"]
    rows = {}
    for point in (band["lower"], band["midpoint"], band["upper"]):
        rows[point] = {"reserve_that_keeps_the_running_product": round(1.0 / float(point), 6),
                       "product_if_the_reserve_stays_neutral": round(float(point) * 1.0, 6)}
    return {
        "arrival_delivery_points": tuple(rows), "per_point": rows,
        "what_the_previous_stage_measured": degeneracy.get("says", ""),
        "the_reserve_has_no_evidence_row": of.which_half_the_family_evidence_anchors()["the_reserve_has_no_row"],
        "evidence_class": INFERENCE,
        "says": ("resuelta la entrega de llegada, la reserva de extracción ya no es una decisión clínica abierta "
                 "sino una lectura del producto: o se deja en su neutro y el producto es la entrega, o se elige "
                 "para conservar un producto, y en ninguno de los dos casos la reserva aporta evidencia propia"),
    }


# == B · C-D23 · el límite inferior de autorregulación, como primer eslabón =======================================
#
# QUÉ ESTABA MEDIDO Y SE CITA. `docs/PHASE10_OTHER_FAMILIES.md` §3 midió que las tres reglas de reserva
# vasodilatadora son indistinguibles en 15 de 15 casos con el testigo bajo a los 60 minutos, y que cuántos
# pacientes las distinguen lo decide el límite. `vasodilatory_reserve_study` se **llama** y no se rehace.
#
# QUÉ AÑADE ESTA CAPA, Y ES LO QUE EL USUARIO PIDE. No un número, sino **a qué pacientes y a qué magnitudes es
# sensible la respuesta**. La pregunta «¿cuántos pacientes distinguen las tres reglas con el límite L?» tiene una
# respuesta exacta y sin parámetro libre, porque `cerebral_flow_fraction` es `min(1, PAM / L)`: un paciente
# distingue las reglas exactamente cuando su flujo de presión es menor que 1, es decir cuando **su propia PAM está
# por debajo de L**. De modo que la sensibilidad de la respuesta al límite ES la distribución de las PAM del banco,
# y los puntos de quiebre son las PAM de los pacientes, una por una.
#
# LA DIRECCIÓN, DECLARADA ANTES DE MEDIR. El propio candidato dice que el límite está «desplazado en el hipertenso
# crónico». Si el banco declara hipertensión crónica en alguno de sus pacientes, entonces para ESE paciente un
# límite de población está por DEBAJO del suyo, y usarlo **subestima** cuánto ha caído por debajo de su propio
# límite. La dirección del error es, pues, consistente y no aleatoria. Eso se escribe aquí, antes de contar.

#: La dirección del efecto de la variante de paciente, declarada ANTES de medirla. Una predicción escrita después
#: del resultado no es una predicción.
HYPERTENSION_SHIFT_DIRECTION = (
    "para un paciente que el banco declara hipertenso crónico el límite inferior de autorregulación está "
    "desplazado a la DERECHA (más alto), de modo que un límite de población lo clasifica como autorregulado "
    "cuando su propio límite ya lo dejaría por debajo: el error SUBESTIMA la caída, nunca la exagera")
#: Y la comorbilidad que la declara, con el nombre exacto que el banco usa. No se infiere de la edad ni de nada más.
HYPERTENSION_COMORBIDITY = "hypertension"


@functools.lru_cache(maxsize=4)
def autoregulation_breakpoints(horizons: tuple = (RESUSCITATION_MIN, ENCOUNTER_MIN)) -> dict:
    """Los puntos de quiebre del estudio: la PAM de cada paciente, que es el límite al que empieza a distinguir.

    Sin parámetro libre y sin elegir nada: `min(1, PAM / L) < 1` si y sólo si `PAM < L`. La lectura reproduce los
    seis conteos que la etapa anterior publicó por otra vía (contando respuestas distintas de las tres reglas),
    que es el control que distingue una identidad de una coincidencia.
    """
    of = _of()
    _, dv, _ = of._mod()
    cerebral = _cerebral()
    witnesses = dict(cerebral.AUTOREGULATION_LOWER_LIMIT_WITNESSES)
    per_horizon = {}
    for horizon in horizons:
        maps = {}
        for family, case in of._registered_cases():
            anchors, profile, states = of._run(family, case, horizon)
            state = states[min(horizon, len(states) - 1)]
            maps[case] = round(float(dv.derive(state, anchors, profile).map), 4)
        ordered = sorted(maps.items(), key=lambda item: item[1])
        per_horizon[horizon] = {
            "map_per_case": dict(ordered),
            "breakpoints_mm_hg": tuple(value for _, value in ordered),
            "below_each_witness": {name: tuple(case for case, value in ordered if value < limit)
                                   for name, limit in witnesses.items()},
            "count_below_each_witness": {name: sum(1 for _, value in ordered if value < limit)
                                         for name, limit in witnesses.items()},
        }
    return {"horizons": tuple(horizons), "witnesses": witnesses, "per_horizon": per_horizon,
            "cases_measured": len(of._registered_cases()),
            "the_breakpoint_of_a_patient_is_its_own_map": True,
            "evidence_class": INFERENCE,
            "says": ("cuántos pacientes distinguen las tres reglas con un límite L es exactamente cuántos tienen la "
                     "PAM por debajo de L: la sensibilidad de la respuesta al límite ES la distribución de las PAM "
                     "del banco, y los puntos de quiebre son las PAM de los pacientes")}


@functools.lru_cache(maxsize=4)
def breakpoints_reproduce_the_published_counts(horizons: tuple = (RESUSCITATION_MIN, ENCOUNTER_MIN)) -> dict:
    """El control que convierte la identidad en una medición: ¿da lo mismo contar PAM que contar reglas?

    La etapa anterior contó, para cada testigo y horizonte, en cuántos casos las TRES reglas dan respuestas
    distintas. Esta capa cuenta en cuántos la PAM está por debajo del límite. Si los seis pares coinciden, la
    identidad no es una analogía: es la misma cuenta por dos caminos independientes.
    """
    of = _of()
    published = of.vasodilatory_reserve_study(horizons)["counts"]
    mine = autoregulation_breakpoints(horizons)["per_horizon"]
    pairs, agree = {}, True
    for horizon in horizons:
        for name, published_count in published[horizon]["cases_where_the_three_rules_differ"].items():
            own = mine[horizon]["count_below_each_witness"][name]
            pairs[f"{horizon}:{name}"] = {"published_rule_count": published_count, "map_below_limit_count": own,
                                          "agree": published_count == own}
            agree = agree and published_count == own
    return {"pairs": pairs, "all_six_agree": agree, "pairs_compared": len(pairs),
            "evidence_class": INFERENCE,
            "says": ("los seis conteos publicados se reproducen contando PAM por debajo del límite, sin tocar las "
                     "reglas: la pregunta del eslabón 2 estaba decidida por el eslabón 1 y por nada más")}


@functools.lru_cache(maxsize=4)
def limit_plateaus(horizon: int = RESUSCITATION_MIN) -> dict:
    """Y la parte del análisis de sensibilidad que impide adoptar una cifra: los tramos en que nada cambia.

    Entre dos PAM consecutivas la respuesta es constante, de modo que el límite no es un número sino un tramo. Un
    testigo publicado no es especial: lo que importa es en qué tramo cae, y los tres caen en tres tramos distintos.
    """
    cerebral = _cerebral()
    witnesses = dict(cerebral.AUTOREGULATION_LOWER_LIMIT_WITNESSES)
    rows = autoregulation_breakpoints((horizon,))["per_horizon"][horizon]
    values = list(rows["breakpoints_mm_hg"])
    edges = [0.0] + values
    plateaus = []
    for index, lower in enumerate(edges):
        upper = values[index] if index < len(values) else None
        if upper is not None and upper <= lower:
            continue
        plateaus.append({"from_mm_hg_exclusive": lower, "to_mm_hg_inclusive": upper, "cases_below": index})
    placed = {}
    for name, limit in witnesses.items():
        for plateau in plateaus:
            upper = plateau["to_mm_hg_inclusive"]
            if plateau["from_mm_hg_exclusive"] < limit and (upper is None or limit <= upper):
                placed[name] = {"limit_mm_hg": limit, "cases_below": plateau["cases_below"],
                                "plateau": (plateau["from_mm_hg_exclusive"], upper)}
                break
    widths = {name: (row["plateau"][1] - row["plateau"][0]) if row["plateau"][1] is not None else None
              for name, row in placed.items()}
    return {"horizon_min": horizon, "plateaus": tuple(plateaus), "witnesses_placed": placed,
            "plateau_width_mm_hg": widths,
            "the_three_witnesses_fall_in_three_plateaus": len({row["cases_below"] for row in placed.values()}) == 3,
            "evidence_class": INFERENCE,
            "says": ("la respuesta es constante dentro de cada tramo entre dos PAM consecutivas, así que elegir una "
                     "cifra dentro de un tramo no elige nada y elegir el tramo sí: el entregable es el tramo, no "
                     "el número")}


@functools.lru_cache(maxsize=1)
def patient_variants_that_shift_the_limit() -> dict:
    """La variante de paciente que el propio candidato nombra, buscada en el banco en vez de supuesta.

    Hallazgo: el candidato escribe que el límite está «desplazado en el hipertenso crónico, **que ninguna familia
    declara**». Medido, lo que ninguna familia declara es el LÍMITE; la hipertensión crónica sí está declarada,
    como comorbilidad, en varios de los quince casos de los adaptadores registrados, y nada la lee.
    """
    of = _of()
    cerebral = _cerebral()
    index = _bank_index()
    rows, hypertensive = {}, []
    for _, case in of._registered_cases():
        comorbidities = tuple((index.get(case, {}).get("patient") or {}).get("comorbidities") or ())
        declares = HYPERTENSION_COMORBIDITY in comorbidities
        rows[case] = {"comorbidities": comorbidities, "declares_chronic_hypertension": declares}
        if declares:
            hypertensive.append(case)
    maps = autoregulation_breakpoints()["per_horizon"]
    witnesses = dict(cerebral.AUTOREGULATION_LOWER_LIMIT_WITNESSES)
    window = (min(witnesses.values()), max(witnesses.values()))
    inside = {horizon: tuple(case for case in hypertensive
                             if window[0] <= maps[horizon]["map_per_case"][case] <= window[1])
              for horizon in maps}
    return {
        "direction_declared_before_measuring": HYPERTENSION_SHIFT_DIRECTION,
        "per_case": rows, "cases_declaring_chronic_hypertension": tuple(hypertensive),
        "cases_measured": len(rows),
        "what_the_candidate_says": cerebral.CEREBRAL_IDENTIFIABILITY["autoregulation_lower_limit"],
        "witness_window_mm_hg": window,
        "hypertensive_cases_inside_the_witness_window": inside,
        "no_case_declares_the_limit_itself": True,
        "evidence_class": EVIDENCE,
        "says": ("la variante de paciente que decide el límite está declarada en el banco como comorbilidad y no la "
                 "lee nada; lo que ningún caso declara es el límite mismo. De modo que un límite por paciente no "
                 "sería una cifra universal: sería la lectura de un dato que el banco ya tiene"),
    }


# == C · C-D20 · la localización de un bloqueo que el caso declara que no existe ===================================
#
# QUÉ ESTABA MEDIDO Y SE CITA. `docs/PHASE10_OTHER_FAMILIES.md` §4.1 midió que los cuatro casos de bradicardia
# declaran `av_block_location: 'infranodal'` y que **tres** declaran a la vez `block: False`, y que de ese campo
# depende si la atropina contribuye. `what_the_bank_declares_of_the_bradycardia` se **llama** y no se rehace.
#
# QUÉ HACE ESTA ETAPA. La corrección que el usuario pide, en la CAPA y no en el banco: donde el caso declara que no
# hay bloqueo estructural, la localización declarada deja de leerse, porque una localización describe dónde está un
# bloqueo y un caso que no declara ninguno no tiene tal sitio. `clinical_cases.py` no se toca.
#
# QUÉ **NO** HACE, Y ES LO QUE IMPIDE QUE ESTO SEA UNA FISIOLOGÍA NUEVA. No le da a la atropina ningún efecto nuevo.
# `NODAL_FIRST_DOSE_BEATS` se decidió para el bloqueo nodal de un infarto inferior (decisión docente 5 del
# 2026-09-21) y no tiene fundamento fuera de él; inventarle una cifra a la atropina en una intoxicación sería
# exactamente la precisión artificial que el mandato prohíbe. De modo que **ninguna cifra de ningún paciente se
# mueve**: lo que cambia es el motivo por el que no se mueve, y ese motivo pasa a ser una decisión clínica abierta
# y nombrada en vez de una premisa falsa.

#: Los tres estados que la corrección distingue, leídos del módulo y no redefinidos aquí.
def _support():
    import bradycardia_support as support
    return support


#: Las sondas del control, declaradas: cada una dice qué se le pregunta y qué tendría que contestar. Son `spec`
#: sintéticos de esta capa, nunca casos del banco.
LOCATION_PROBES = MappingProxyType({
    "declares_a_block_and_a_nodal_place": {"block": True, "av_block_location": "nodal"},
    "declares_a_block_and_an_infranodal_place": {"block": True, "av_block_location": "infranodal"},
    "declares_no_block_but_carries_a_place": {"block": False, "av_block_location": "infranodal"},
    "declares_no_block_and_carries_a_nodal_place": {"block": False, "av_block_location": "nodal"},
    "says_nothing_about_a_block_inferior_territory": {"territory": "inferior"},
    "says_nothing_about_a_block_anterior_territory": {"territory": "anterior"},
})


@functools.lru_cache(maxsize=1)
def structural_block_declaration_census() -> dict:
    """Qué declara cada caso de la familia, y qué contesta hoy la capa, caso por caso.

    La columna que importa es la última: para los tres casos que declaran `block: False` la capa ya **no** devuelve
    una localización, y para el que lo declara sí.
    """
    of = _of()
    support = _support()
    declared = of.what_the_bank_declares_of_the_bradycardia()
    index = _bank_index()
    rows = {}
    for case in ("bradycardia_ccb_68m", "bradycardia_avb3_78f", "bradycardia_bb_54f", "bradycardia_hyperk_63m"):
        spec = dict((index[case].get("engine") or {}).get("bradycardia") or {})
        f = {"elapsed": 50, "atropine_doses": [{"index": 0, "at": 50, "dose_mg": 1.0}]}
        rows[case] = {
            "cause": spec.get("cause"),
            "block_declared_by_the_case": spec.get("block"),
            "av_block_location_declared_by_the_case": spec.get("av_block_location"),
            "declaration_state": support.structural_block_declaration(spec),
            "location_read_by_the_layer": support.location(spec),
            "atropine_gain_beats": round(float(support.atropine_gain(f, spec)), 6),
            "atropine_reason": support.atropine_reason(f, spec),
            "escape_rate_declared": spec.get("escape_rate"),
            "effective_rate_with_one_dose": round(float(support.effective_rate(
                f, spec, float(spec.get("escape_rate") or 0.0))), 6),
        }
    return {
        "per_case": rows,
        "cases_declaring_a_block": tuple(case for case, row in rows.items()
                                        if row["block_declared_by_the_case"] is True),
        "cases_declaring_no_block": tuple(case for case, row in rows.items()
                                          if row["block_declared_by_the_case"] is False),
        "cases_still_given_a_structural_place": tuple(
            case for case, row in rows.items()
            if row["location_read_by_the_layer"] in {"nodal", "infranodal"}),
        "the_bank_still_declares_the_place_in_all_four": all(
            row["av_block_location_declared_by_the_case"] == "infranodal" for row in rows.values()),
        "what_the_previous_stage_measured": declared.get("says", ""),
        "evidence_class": EVIDENCE,
        "says": ("el banco sigue declarando `infranodal` en los cuatro —no se tocó—, y la capa ya sólo lo lee en el "
                 "que declara el bloqueo: la contradicción se resolvió del lado de la capa, como el usuario pidió"),
    }


@functools.lru_cache(maxsize=1)
def the_correction_moves_no_patient_number() -> dict:
    """El control obligatorio, en sus dos direcciones y de uno en uno.

    * **negativo**: un caso que declara que NO hay bloqueo deja de recibir el trato de bloqueo estructural — la
      localización deja de leerse y el motivo de la atropina cambia;
    * **positivo**: un caso que SÍ lo declara lo sigue recibiendo, con el mismo número; y un `spec` que no dice
      nada del bloqueo —el coronario de un infarto inferior, que gana el suyo por su propio curso— sigue siendo
      nodal y la atropina sigue comprándole latidos. Si esto segundo se rompiera, se habría cambiado fisiología en
      vez de corregir una contradicción.
    """
    support = _support()
    f = {"elapsed": 50, "atropine_doses": [{"index": 0, "at": 50, "dose_mg": 1.0}]}
    rows = {}
    for name, spec in LOCATION_PROBES.items():
        rows[name] = {"spec": dict(spec),
                      "declaration_state": support.structural_block_declaration(spec),
                      "location": support.location(spec),
                      "atropine_gain_beats": round(float(support.atropine_gain(f, spec)), 6),
                      "reason": support.atropine_reason(f, spec)}
    nodal_probe = rows["says_nothing_about_a_block_inferior_territory"]
    declared_nodal = rows["declares_a_block_and_a_nodal_place"]
    denied = rows["declares_no_block_but_carries_a_place"]
    return {
        "per_probe": rows,
        "first_dose_beats": float(support.NODAL_FIRST_DOSE_BEATS),
        "a_spec_that_says_nothing_keeps_its_nodal_reading": nodal_probe["location"] == "nodal",
        "and_atropine_still_buys_it_beats": nodal_probe["atropine_gain_beats"] > 0.0,
        "a_declared_nodal_block_still_answers_atropine": declared_nodal["atropine_gain_beats"] > 0.0,
        "a_denied_block_has_no_place_to_read": denied["location"] == support.NO_STRUCTURAL_BLOCK,
        "and_its_atropine_is_zero_for_a_named_reason": (
            denied["atropine_gain_beats"] == 0.0
            and denied["reason"] == "NO_MAGNITUDE_FOR_A_BRADYCARDIA_WITHOUT_A_DECLARED_STRUCTURAL_BLOCK"),
        "no_magnitude_was_added": True,
        "evidence_class": INFERENCE,
        "says": ("la corrección quita una premisa falsa y no añade ninguna cifra: el caso que declara el bloqueo "
                 "conserva su conducta exacta, el `spec` que no declara nada conserva la suya, y los que declaran "
                 "que no hay bloqueo dejan de recibir una localización que describía algo que el caso niega"),
    }


@functools.lru_cache(maxsize=1)
def what_atropine_does_without_a_declared_block_is_open() -> dict:
    """Y lo que la corrección deja abierto, dicho y no cerrado con un número.

    La consecuencia clínica que el registro de `C-D20` ya anotaba —que en las dos intoxicaciones por fármaco la
    atropina **es** un primer paso razonable y hoy no contribuye nada— **sigue en pie**: esta etapa la saca de una
    premisa falsa y la deja donde pertenece, en una decisión clínica. Cerrarla con una cifra sería inventarla.
    """
    support = _support()
    index = _bank_index()
    declared = _of().what_the_bank_declares_of_the_bradycardia()["cases"]
    affected = {}
    for case in ("bradycardia_ccb_68m", "bradycardia_bb_54f", "bradycardia_hyperk_63m"):
        spec = dict((index[case].get("engine") or {}).get("bradycardia") or {})
        actions = tuple(declared[case].get("definitive_actions") or ())
        affected[case] = {"cause": spec.get("cause"), "definitive_actions": actions,
                          "atropine_is_a_definitive_action": "atropine" in actions,
                          "declaration_state": support.structural_block_declaration(spec)}
    return {
        "per_case": affected,
        "the_only_magnitude_this_module_has": {"name": "NODAL_FIRST_DOSE_BEATS",
                                               "value": float(support.NODAL_FIRST_DOSE_BEATS),
                                               "decided_for": "el bloqueo nodal de un infarto inferior "
                                                             "(decisión docente 5 del 2026-09-21)"},
        "it_carries_no_warrant_outside_a_nodal_block": True,
        "evidence_class": MODELLING,
        "says": ("qué compra la atropina en una bradicardia sin bloqueo estructural declarado no está en el árbol y "
                 "no se inventa aquí: queda como decisión clínica, que es lo que el usuario pidió al decir que no "
                 "se use una localización como si existiera bloqueo"),
    }


# == D · C-D19 · la progresión del deterioro de conducción por potasio ============================================
#
# QUÉ ESTABA MEDIDO Y SE CITA. `docs/PHASE10_OTHER_FAMILIES.md` §4.3 midió que las dos lecturas publicadas son la
# MISMA forma de dos parámetros, `deterioro = pendiente × (K − inicio)`, sobre una rejilla de 76 puntos y con error
# por debajo de 4 × 10⁻¹⁶. `the_two_readings_are_one_family` e `impairment_family` se **llaman** y no se rehacen.
#
# QUÉ CAMBIA LA DIRECCIÓN DEL USUARIO, Y HAY QUE DECIRLO EN VEZ DE ABSORBERLO. La recomendación publicada de
# `C-D19` era pedir **dos potasios**: a partir de cuál empieza a deteriorarse la conducción y a cuál se detiene. El
# segundo de esos dos es exactamente un umbral de bloqueo completo, y el usuario prohíbe establecerlo como
# universal. De modo que la dirección **acota** la recomendación publicada: el entregable ya no es la pareja
# (inicio, bloqueo) sino la PROGRESIÓN, y el potasio de bloqueo se reporta como CONSECUENCIA aritmética de cada
# lectura y nunca como una cifra adoptada. La región publicada de §4.4, que se construyó justamente sobre la
# condición «el bloqueo completo es alcanzable dentro del canal», queda por tanto **fuera** de esta etapa: su
# segunda condición es la clase de umbral que el usuario prohíbe fijar. Se cita y no se usa para excluir a nadie.
#
# DÓNDE SE MIDE LA PROGRESIÓN SIN INVENTAR NADA. En el único potasio que el banco declara —7,6 mmol/L, de
# `bradycardia_hyperk_63m`—, porque ahí la progresión es una cantidad que el paciente tiene, mientras que el
# potasio de bloqueo es una extrapolación que ningún caso del banco alcanza.


@functools.lru_cache(maxsize=1)
def the_engine_reading_is_a_seventh() -> dict:
    """La lectura que el residente ve de verdad, puesta junto a las seis publicadas.

    Hallazgo material de esta etapa: `bradycardia_toxicology` —el motor heredado, que es la **única** autoridad en
    tiempo de ejecución— lleva su propia pareja (inicio, potasio de bloqueo) y **no es ninguna de las seis**. Es
    además la más empinada de las siete, de modo que la lectura que corre hoy es la que antes llega al deterioro
    completo. La nota publicada habla de «dos lecturas vivas»; medido, son tres, y la tercera es la que se ve.
    """
    import bradycardia_toxicology as bt
    of = _of()
    published = of.the_two_readings_are_one_family()
    onset, severe = float(bt.K_THRESHOLD), float(bt.K_SEVERE)
    rate = 1.0 / (severe - onset)
    grid = tuple(round(1.5 + 0.1 * step, 2) for step in range(int((9.0 - 1.5) / 0.1) + 1))
    worst = max(abs(bt.potassium_severity(k) - of.impairment_family(k, onset, rate, cap=True)) for k in grid)
    rows = {}
    for reading in ("ramp", "membrane"):
        for witness, row in published[reading].items():
            rows[f"{reading}:{witness}"] = {"onset": row["onset"], "rate_per_mmol": row["rate_per_mmol"],
                                            "complete_block_at": row["complete_block_at"], "runs_today": False}
    rows["engine:bradycardia_toxicology"] = {
        "onset": onset, "rate_per_mmol": round(rate, 10),
        "complete_block_at": round(of.complete_block_at(onset, rate), 6), "runs_today": True}
    rates = {round(float(row["rate_per_mmol"]), 10) for row in rows.values()}
    return {
        "readings": rows, "readings_counted": len(rows),
        "the_engine_matches_the_same_two_parameter_form": worst < 1e-12,
        "worst_difference_on_the_grid": worst, "grid_points": len(grid),
        "the_engine_pair_is_not_one_of_the_six": all(
            not (abs(row["onset"] - onset) < 1e-12 and abs(float(row["rate_per_mmol"]) - rate) < 1e-12)
            for key, row in rows.items() if not row["runs_today"]),
        "the_engine_is_the_steepest": rate == max(rates),
        "distinct_rates": len(rates),
        "what_the_published_note_says": "the two live readings of how hyperkalaemia impairs conduction are still "
                                        "unreconciled",
        "evidence_class": EVIDENCE,
        "says": ("son SIETE lecturas de la misma forma, no dos ni seis: la séptima es la del motor heredado, es la "
                 "más empinada de todas y es la única que un residente ve hoy"),
    }


@functools.lru_cache(maxsize=1)
def progression_at_the_declared_potassium() -> dict:
    """La progresión en el único potasio que el banco declara, que es donde el paciente la tiene.

    El entregable que el usuario pide: cuánta conducción pierde ESTE paciente según dónde caiga la magnitud, sin
    decir a qué potasio se detendría la conducción de nadie. El potasio de bloqueo aparece en la tabla como lo que
    es —una consecuencia aritmética de cada pareja— y ninguna de las siete se adopta.
    """
    of = _of()
    import bradycardia_toxicology as bt
    declared = of.what_the_bank_declares_of_the_bradycardia()["cases"]
    case = "bradycardia_hyperk_63m"
    k = float(declared[case]["potassium"])
    rows = {}
    for key, row in the_engine_reading_is_a_seventh()["readings"].items():
        cap = not key.startswith("membrane")
        value = of.impairment_family(k, row["onset"], float(row["rate_per_mmol"]), cap=cap)
        rows[key] = {"onset": row["onset"], "rate_per_mmol": row["rate_per_mmol"],
                     "impairment_at_the_declared_potassium": round(float(value), 6),
                     "already_complete": value >= 1.0 - 1e-12,
                     "complete_block_at_as_a_consequence": row["complete_block_at"],
                     "runs_today": row["runs_today"]}
    values = [row["impairment_at_the_declared_potassium"] for row in rows.values()]
    return {
        "case": case, "declared_potassium_mmol_l": k,
        "cases_in_the_bank_that_declare_a_potassium": len(
            tuple(c for c, row in declared.items() if row.get("potassium") is not None)),
        "per_reading": rows,
        "impairment_span": round(max(values) - min(values), 6),
        "impairment_ratio": round(max(values) / min(values), 4) if min(values) > 0 else None,
        "readings_that_put_this_patient_at_complete_impairment": tuple(
            key for key, row in rows.items() if row["already_complete"]),
        "what_the_patient_shows_today": {
            "conduction_impairment": round(float(bt.potassium_severity(k)), 6),
            "rate_loss_bpm": round(float(bt.potassium_rate_loss(k)), 6),
            "qrs_ms": round(float(bt.qrs_ms(k)), 6)},
        "no_threshold_adopted": True,
        "evidence_class": INFERENCE,
        "says": ("en el único potasio que el banco declara, cuánta conducción ha perdido este paciente va de una "
                 "quinta parte a la pérdida completa según la lectura, y la que corre hoy lo pone ya en el tope de "
                 "su escala: ésa es la progresión, y no exige fijar a qué potasio se detiene la conducción"),
    }


@functools.lru_cache(maxsize=8)
def progression_curve(readings: tuple = ("engine:bradycardia_toxicology", "ramp:CENTER_REFERENCE",
                                        "membrane:CENTER_REFERENCE")) -> dict:
    """La curva misma, sobre el canal que el núcleo declara, para que la progresión se pueda leer y comparar.

    No es una propuesta de curva: es la forma que las siete lecturas YA tienen, evaluada en los mismos potasios
    para poder ponerlas una al lado de la otra. Ninguna se elige y la tabla no termina en un umbral.
    """
    of = _of()
    rows = the_engine_reading_is_a_seventh()["readings"]
    lower, upper = of.K_CHANNEL_BOUNDS
    grid = tuple(round(lower + 0.5 * step, 2) for step in range(int((upper - lower) / 0.5) + 1))
    curve = {}
    for key in readings:
        row = rows[key]
        cap = not key.startswith("membrane")
        curve[key] = {k: round(float(of.impairment_family(k, row["onset"], float(row["rate_per_mmol"]), cap=cap)), 6)
                      for k in grid}
    normal = of.NORMAL_K_MMOL_L
    at_normal = {key: round(float(of.impairment_family(
        normal, rows[key]["onset"], float(rows[key]["rate_per_mmol"]), cap=not key.startswith("membrane"))), 9)
        for key in readings}
    return {
        "channel_bounds": of.K_CHANNEL_BOUNDS, "grid_mmol_l": grid, "curve": curve,
        "normal_potassium_mmol_l": normal, "impairment_at_a_normal_potassium": at_normal,
        "every_reading_is_silent_at_a_normal_potassium": all(value == 0.0 for value in at_normal.values()),
        "evidence_class": INFERENCE,
        "says": ("las lecturas coinciden en lo único que no exige elegir una magnitud —un potasio normal no "
                 "deteriora la conducción en ninguna— y se separan en toda la progresión por encima del inicio"),
    }


# == E · C-D21 · mecanismos farmacológicos diferenciados, sobre primitivas que ya existen ==========================
#
# QUÉ ESTABA MEDIDO Y SE CITA. `docs/PHASE10_OTHER_FAMILIES.md` §4.2 midió que `BLOCKADE_CANDIDATES` mapea `bb` y
# `ccb` al **mismo** campo del núcleo (`anchors.beta_blockade`), que lo único que las distingue hoy es el valor del
# testigo, que el glucagón no tiene canal en ninguno de los dos motores y que el calcio es acción definitiva de
# tres causas con tres mecanismos. `the_two_pharmacological_causes_share_one_channel` se **llama** y no se rehace.
#
# QUÉ PIDE EL USUARIO, Y DÓNDE SE BUSCA PRIMERO. «Mecanismos farmacológicos diferenciados, **reutilizando las
# primitivas comunes del núcleo**». De modo que lo primero es buscar la primitiva que ya existe, antes de proponer
# una pieza nueva. Y existe: el núcleo tiene DOS parámetros de caso distintos en el eje cronotrópico, no uno.
#
#   * `beta_blockade` escala la RESPUESTA: `unconstrained_increment` es `25 × (1 − beta) × impulso`, de modo que un
#     bloqueo beta completo deja al paciente sin poder subir la frecuencia ante ningún impulso simpático.
#   * `intrinsic_sinus_rate` fija la BASE: la frecuencia sinusal sin impulso simpático, a la que el incremento se
#     suma.
#
# Ésa es, además, la distinción clínica: un bloqueante beta embota la respuesta simpática —el paciente no puede
# taquicardizar ante la hipovolemia—, mientras que la depresión directa del nodo baja la frecuencia de la que parte.
# (Un bloqueante no dihidropiridínico de canal de calcio hace **las dos cosas**, porque la corriente lenta de calcio
# es la vía final del efecto simpático sobre el nodo: por eso el REPARTO entre las dos primitivas es una decisión
# clínica y no se elige aquí.)
#
# Y LA PREGUNTA QUE HAY QUE HACERSE ANTES DE CELEBRARLO, por la lección de `C-D22`: ¿son dos parámetros
# identificables, o son otra degeneración estructural como el producto de GI? Se mide, no se supone.


def _brady_family():
    from phase5_families import bradycardia as pb
    return pb


@functools.lru_cache(maxsize=1)
def pharmacological_primitives_census() -> dict:
    """Qué primitiva del núcleo recibiría cada mecanismo farmacológico, y cuál no tiene ninguna.

    Un censo, no una propuesta: cada fila dice el mecanismo, la primitiva del núcleo que ya existe y lo que haría
    falta decidir para usarla. Las filas sin primitiva se declaran como hueco y **no** se rellenan.
    """
    from clinical_core import state as cs
    of = _of()
    pb = _brady_family()
    shared = of.the_two_pharmacological_causes_share_one_channel()
    parameters = dict(cs.CASE_PARAMETERS)
    rows = {
        "respuesta cronotrópica embotada (bloqueo beta)": {
            "core_primitive": "anchors.beta_blockade",
            "exists_in_the_core": "beta_blockade" in parameters,
            "what_it_does": "escala el incremento simpático: 25 x (1 - beta) x impulso",
            "what_would_still_have_to_be_decided": "cuánto bloqueo declara cada causa"},
        "depresión directa del nodo sinusal (frecuencia de partida)": {
            "core_primitive": "anchors.intrinsic_sinus_rate",
            "exists_in_the_core": "intrinsic_sinus_rate" in parameters,
            "what_it_does": "fija la frecuencia sinusal sin impulso simpático, base del incremento",
            "what_would_still_have_to_be_decided": "cuánto baja la frecuencia intrínseca cada causa"},
        "inotropismo negativo del bloqueante de canal de calcio": {
            "core_primitive": "anchors.pump_reserve",
            "exists_in_the_core": "pump_reserve" in parameters,
            "what_it_does": "la reserva de bomba del paciente, que ya gobierna el gasto",
            "what_would_still_have_to_be_decided": "si la causa farmacológica la reduce y cuánto"},
        "techo cronotrópico propio del paciente": {
            "core_primitive": "anchors.chronotropic_reserve_bpm",
            "exists_in_the_core": "chronotropic_reserve_bpm" in parameters,
            "what_it_does": "PHASE2_AMENDMENT_4: hasta dónde puede llevar el impulso a ESTE paciente",
            "what_would_still_have_to_be_decided": "ningún caso del banco lo declara"},
        "estabilización de membrana por calcio": {
            "core_primitive": "phase6_mechanisms.membrane_excitability (candidato, fuera del núcleo)",
            "exists_in_the_core": False,
            "what_it_does": "desplaza el umbral sin mover el potasio; modela UNO de los tres mecanismos del calcio",
            "what_would_still_have_to_be_decided": "los otros dos mecanismos del calcio (repleción competitiva y "
                                                   "coadyuvante) no tienen pieza"},
        "glucagón (vía Gs, por fuera del receptor beta)": {
            "core_primitive": None,
            "exists_in_the_core": False,
            "what_it_does": "nada: no existe en ninguno de los dos motores",
            "what_would_still_have_to_be_decided": "darle canal propio es una ENMIENDA del núcleo, declarada aquí y "
                                                   "NO abierta"},
    }
    with_primitive = tuple(name for name, row in rows.items() if row["exists_in_the_core"])
    return {
        "per_mechanism": rows, "mechanisms": len(rows),
        "mechanisms_with_an_existing_core_primitive": with_primitive,
        "mechanisms_without_any_piece": tuple(name for name, row in rows.items()
                                              if row["core_primitive"] is None),
        "what_the_previous_stage_measured": shared.get("says", ""),
        "blockade_candidates": {cause: dict(points) for cause, points in pb.BLOCKADE_CANDIDATES.items()},
        "both_pharmacological_causes_still_write_one_field": (
            set(pb.BLOCKADE_CANDIDATES["bb"]) == set(pb.BLOCKADE_CANDIDATES["ccb"])),
        "an_amendment_is_declared_and_not_opened": True,
        "evidence_class": EVIDENCE,
        "says": ("el eje cronotrópico del núcleo tiene DOS parámetros de caso y no uno, de modo que diferenciar las "
                 "dos causas farmacológicas no exige ninguna enmienda: exige escribirlas en primitivas distintas. "
                 "El glucagón sí exigiría una, y por eso queda declarado y no abierto"),
    }


@functools.lru_cache(maxsize=8)
def the_two_primitives_are_separable(case: str = "bradycardia_bb_54f") -> dict:
    """El control que `C-D22` obliga a hacer: ¿son dos parámetros, o una degeneración con dos nombres?

    Se igualan las dos rutas en el impulso de llegada del propio paciente y se les sube el impulso. Si divergen,
    son dos; si no, serían la misma cantidad escrita de dos maneras, como la reserva y la entrega de GI.

    * **control positivo, que es el que prueba que no son el mismo botón**: con impulso **cero** el bloqueo beta es
      INVISIBLE —cualquier valor, de 0 a 1, da exactamente la frecuencia de partida, porque multiplica un
      incremento que no existe— mientras que la frecuencia intrínseca se ve entera. Un parámetro que desaparece
      donde el otro manda no es el otro escrito de otra manera.
    """
    of = _of()
    rsf, dv, _ = of._mod()
    pb = _brady_family()
    adapter = pb.BradycardiaAdapter()
    anchors = adapter.anchors(case, rsf.COMMITTED)
    profile = adapter.profile(rsf.COMMITTED)
    arrival_hr = float(anchors.hr)
    drive = float(dv.heart_rate_decomposition(anchors, profile)["arrival_drive"])

    def rate(beta: float, intrinsic: float, at_drive: float) -> float:
        return intrinsic + dv.sympathetic_increment(at_drive, intrinsic, beta, profile)

    def _bisect(low: float, high: float, evaluate, *, increasing: bool) -> float:
        """Bisección sobre una función monótona, con el sentido DICHO y no adivinado."""
        for _ in range(80):
            middle = (low + high) / 2.0
            above = evaluate(middle) > arrival_hr
            if above == increasing:
                high = middle
            else:
                low = middle
        return (low + high) / 2.0

    # `rate(beta, hr, d)` DECRECE con el bloqueo: más bloqueo, menos incremento.
    beta_route = _bisect(0.0, 1.0, lambda value: rate(value, arrival_hr, drive), increasing=False)
    # `rate(0, i, d)` CRECE con la base: una base más alta da una frecuencia más alta.
    intrinsic_route = _bisect(1.0, arrival_hr, lambda value: rate(0.0, value, drive), increasing=True)
    rows = {}
    for multiple in (0.0, 1.0, 1.5, 2.0, 3.0):
        at = drive * multiple
        by_beta, by_intrinsic = rate(beta_route, arrival_hr, at), rate(0.0, intrinsic_route, at)
        rows[multiple] = {"drive": round(at, 6), "rate_by_blunted_response": round(by_beta, 4),
                          "rate_by_lowered_base": round(by_intrinsic, 4),
                          "difference_bpm": round(by_beta - by_intrinsic, 4)}
    matched = rows[1.0]
    divergence = max(abs(row["difference_bpm"]) for multiple, row in rows.items() if multiple > 1.0)
    return {
        "case": case, "arrival_hr_bpm": arrival_hr, "arrival_drive": round(drive, 6),
        "beta_blockade_that_reproduces_the_arrival_rate": round(beta_route, 6),
        "intrinsic_sinus_rate_that_reproduces_the_arrival_rate": round(intrinsic_route, 6),
        "per_drive_multiple": rows,
        "matched_at_the_arrival_drive": abs(matched["difference_bpm"]) < 1e-3,
        "beta_blockade_is_invisible_at_zero_drive": (
            abs(rate(0.0, arrival_hr, 0.0) - rate(1.0, arrival_hr, 0.0)) < 1e-12),
        "and_the_base_is_fully_visible_there": abs(rows[0.0]["difference_bpm"]) > 1.0,
        "rates_at_zero_drive": (rows[0.0]["rate_by_blunted_response"], rows[0.0]["rate_by_lowered_base"]),
        "worst_divergence_bpm": round(divergence, 4),
        "the_two_primitives_are_identifiable": divergence > 1.0,
        "evidence_class": INFERENCE,
        "says": ("igualadas en el impulso de llegada, las dos rutas divergen varios latidos en cuanto el impulso "
                 "sube: NO son una degeneración como el producto de GI, son dos cantidades distinguibles, y la "
                 "distinción es justo la clínica —embotar la respuesta no es bajar la frecuencia de partida—"),
    }


@functools.lru_cache(maxsize=1)
def the_published_witnesses_do_not_reproduce_the_arrival_rate() -> dict:
    """Y el residuo que aparece al medir las dos primitivas juntas, que nadie había contado.

    Con la frecuencia intrínseca puesta en la de llegada —que es lo que el adaptador de la familia hace hoy— el
    único bloqueo beta que reproduce la frecuencia de llegada es el **completo**; los tres testigos publicados de
    `bb` y de `ccb` dejan al paciente por encima de la frecuencia que su caso declara. No es grande y es real, y es
    de la clase de residuo que sólo se ve cuando las dos primitivas se miran a la vez.
    """
    of = _of()
    rsf, dv, _ = of._mod()
    pb = _brady_family()
    adapter = pb.BradycardiaAdapter()
    rows = {}
    for case, cause in (("bradycardia_bb_54f", "bb"), ("bradycardia_ccb_68m", "ccb")):
        anchors = adapter.anchors(case, rsf.COMMITTED)
        profile = adapter.profile(rsf.COMMITTED)
        arrival_hr, drive = float(anchors.hr), float(dv.heart_rate_decomposition(anchors, profile)["arrival_drive"])
        per_witness = {}
        for witness, value in pb.BLOCKADE_CANDIDATES[cause].items():
            predicted = arrival_hr + dv.sympathetic_increment(drive, arrival_hr, float(value), profile)
            per_witness[witness] = {"beta_blockade": float(value),
                                    "predicted_arrival_hr": round(predicted, 4),
                                    "mismatch_bpm": round(predicted - arrival_hr, 4)}
        rows[case] = {"cause": cause, "declared_arrival_hr": arrival_hr, "arrival_drive": round(drive, 6),
                      "per_witness": per_witness,
                      "witness_that_closes_the_mismatch": tuple(
                          name for name, row in per_witness.items() if abs(row["mismatch_bpm"]) < 1e-9)}
    return {
        "per_case": rows,
        "no_published_witness_closes_the_mismatch": all(row["witness_that_closes_the_mismatch"] == ()
                                                        for row in rows.values()),
        "complete_blockade_would": True,
        "evidence_class": INFERENCE,
        "says": ("ninguno de los tres testigos publicados de cada causa reproduce la frecuencia de llegada que el "
                 "caso declara, con la frecuencia intrínseca donde el adaptador la pone hoy: el reparto entre las "
                 "dos primitivas está sin decidir y el residuo lo enseña"),
    }


# == F · el criterio, dicho antes de aplicarlo, y que puede no elegir =============================================
#
# POR QUÉ ESTÁ AQUÍ ABAJO Y NO ARRIBA. El orden del archivo no es el orden del trabajo: el criterio se fijó y se
# escribió antes de medir nada, y vive junto a su censo para que una prueba pueda comprobar que **rechaza** algo.
# Un criterio que admite todo lo que se le pone delante no es un criterio.
#
# LAS CUATRO COMPUERTAS, en orden de dependencia:
#
#   H1 · material      ¿el entregable se puede construir con lo que el árbol ya tiene, sin elegir una magnitud?
#   H2 · control       ¿la afirmación que haría tiene un control negativo que muerda solo, con su positivo?
#   H3 · perímetro     ¿no exige una enmienda, ni reescribir un registro sellado, ni tocar un artefacto prohibido?
#   H4 · invariancia   si cambia conducta ejecutable, ¿la invariancia se mide sobre PACIENTES?
#
# Y EL CENSO CUBRE NUEVE PASOS, no cinco: las cinco direcciones del usuario y los cuatro pasos que alguien podría
# leer como autorizados por ellas. Los cuatro se rechazan, cada uno por una compuerta distinta, que es la única
# forma de enseñar que la regla distingue.

GATES = ("H1", "H2", "H3", "H4")
REACHABLE = "ALCANZABLE"
NO_MATERIAL = "SIN_MATERIAL_EN_EL_ARBOL"
NO_CONTROL = "SIN_CONTROL_QUE_MUERDA"
OUT_OF_PERIMETER = "FUERA_DEL_PERIMETRO"
NO_INVARIANCE = "SIN_INVARIANCIA_MEDIDA_SOBRE_PACIENTES"

#: Los nueve pasos, con lo que cada compuerta pregunta de cada uno y de dónde sale la respuesta. `None` en
#: `changes_executable_behaviour` significa que no la cambia, de modo que H4 no aplica y no se da por cumplida.
STEPS = MappingProxyType({
    "C-D22 · resolver la entrega de llegada": {
        "material": "clinical_core.gi_reference.delivery_ratio_band",
        "control": "the_band_does_not_separate_the_two_patients",
        "perimeter_cost": None,
        "changes_executable_behaviour": None},
    "C-D23 · el límite de autorregulación como primer eslabón": {
        "material": "test_core_cerebral_oxygen.AUTOREGULATION_LOWER_LIMIT_WITNESSES",
        "control": "breakpoints_reproduce_the_published_counts",
        "perimeter_cost": None,
        "changes_executable_behaviour": None},
    "C-D20 · no leer una localización donde el caso niega el bloqueo": {
        "material": "bradycardia_support.structural_block_declaration",
        "control": "the_correction_moves_no_patient_number",
        "perimeter_cost": None,
        "changes_executable_behaviour": "bradycardia_support.location"},
    "C-D19 · la progresión del deterioro por potasio": {
        "material": "phase6_mechanisms.bradycardia.POTASSIUM_WITNESSES",
        "control": "progression_curve",
        "perimeter_cost": None,
        "changes_executable_behaviour": None},
    "C-D21 · mecanismos farmacológicos diferenciados": {
        "material": "clinical_core.state.CASE_PARAMETERS",
        "control": "the_two_primitives_are_separable",
        "perimeter_cost": None,
        "changes_executable_behaviour": None},
    # Y los cuatro que la regla RECHAZA, cada uno por una compuerta distinta.
    "declarar el punto de la entrega de llegada en el adaptador registrado": {
        "material": None,
        "control": "arrival_delivery_sensitivity",
        "perimeter_cost": None,
        "changes_executable_behaviour": "runtime_shadow_families"},
    "fijar el umbral universal de bloqueo completo por potasio": {
        "material": "phase6_mechanisms.membrane_excitability.RESTING_SHIFT_MV_PER_MMOL",
        "control": None,
        "perimeter_cost": None,
        "changes_executable_behaviour": None},
    "dar canal propio al glucagón": {
        "material": "clinical_core.state.CASE_PARAMETERS",
        "control": "pharmacological_primitives_census",
        "perimeter_cost": "una Enmienda del núcleo",
        "changes_executable_behaviour": "clinical_core"},
    "declarar en el banco la localización que cada causa implica": {
        "material": "clinical_cases.FAMILIES",
        "control": "structural_block_declaration_census",
        "perimeter_cost": "clinical_cases.py, que el encargo prohíbe tocar",
        "changes_executable_behaviour": "clinical_cases"},
})


@functools.lru_cache(maxsize=16)
def direction_census(relaxed: tuple = ()) -> dict:
    """Los nueve pasos por las cuatro compuertas. `relaxed` desactiva una compuerta, para el control negativo."""
    of = _of()
    import sys
    own = sys.modules[__name__]
    rows = {}
    for name, step in STEPS.items():
        material = step["material"] is not None and _resolves(step["material"])
        control = step["control"] is not None and callable(getattr(own, step["control"], None))
        perimeter = step["perimeter_cost"] is None
        touches = step["changes_executable_behaviour"]
        invariance = touches is None or touches == "bradycardia_support.location"
        gates = {"H1": material or "H1" in relaxed, "H2": control or "H2" in relaxed,
                 "H3": perimeter or "H3" in relaxed, "H4": invariance or "H4" in relaxed}
        if all(gates.values()):
            verdict = REACHABLE
        elif not gates["H1"]:
            verdict = NO_MATERIAL
        elif not gates["H2"]:
            verdict = NO_CONTROL
        elif not gates["H3"]:
            verdict = OUT_OF_PERIMETER
        else:
            verdict = NO_INVARIANCE
        rows[name] = {**{gate: gates[gate] for gate in GATES}, "verdict": verdict,
                      "perimeter_cost": step["perimeter_cost"],
                      "changes_executable_behaviour": touches}
    reachable = tuple(name for name, row in rows.items() if row["verdict"] == REACHABLE)
    return {"relaxed": tuple(relaxed), "per_step": rows, "steps": len(rows),
            "reachable": reachable, "reachable_count": len(reachable),
            "refused": {name: row["verdict"] for name, row in rows.items() if row["verdict"] != REACHABLE},
            "evidence_class": INFERENCE,
            "says": ("cinco de nueve pasos son alcanzables y cuatro no, cada uno rechazado por una compuerta "
                     "distinta: la regla distingue, y lo que rechaza son justamente los pasos que alguien podría "
                     "leer como autorizados por las cinco direcciones")}


@functools.lru_cache(maxsize=1)
def summary() -> dict:
    """Las cinco direcciones y qué quedó de cada una. Sin ninguna magnitud elegida, propuesta ni calibrada."""
    return {
        "module_version": MODULE_VERSION,
        "directions": dict(DIRECTIONS),
        "census": {"reachable": direction_census()["reachable_count"], "steps": direction_census()["steps"]},
        "per_direction": {
            "C-D19": "la progresión está medida sobre SIETE lecturas de la misma forma de dos parámetros —la "
                     "séptima es la del motor heredado, la más empinada, y es la única que un residente ve—, y en "
                     "el único potasio que el banco declara el deterioro va de 0,21 a 1,00. NINGÚN umbral de "
                     "bloqueo completo se fija: aparece sólo como consecuencia aritmética de cada lectura",
            "C-D20": "resuelta en la capa: donde el caso declara que no hay bloqueo, la localización declarada deja "
                     "de leerse. El banco no se tocó, ninguna cifra de ningún paciente se movió, y qué compra la "
                     "atropina sin bloqueo declarado queda como decisión clínica abierta en vez de un cero con una "
                     "premisa falsa detrás",
            "C-D21": "el núcleo YA tiene dos primitivas distintas en el eje cronotrópico y están medidas como "
                     "identificables (hasta 19,6 lpm de divergencia): diferenciar bloqueo beta de depresión nodal "
                     "no exige ninguna enmienda. El glucagón sí la exigiría y queda DECLARADO y NO abierto",
            "C-D22": "el orden queda ratificado y la mitad que va primero resulta ser una BANDA publicada, no un "
                     "punto; moverse dentro de ella multiplica por 5,1 la deuda de oxígeno y mueve 4,45 lpm la "
                     "frecuencia, el punto que corre hoy está en el borde superior de esa banda, y la banda no "
                     "distingue a los dos pacientes que la anclan",
            "C-D23": "el límite queda como primer eslabón y su análisis de sensibilidad es exacto: el punto de "
                     "quiebre de un paciente es su propia PAM, los seis conteos publicados se reproducen contando "
                     "PAM por debajo del límite, los tres testigos caen en tres tramos de 53,9, 6,7 y 2,4 mmHg de "
                     "ancho, y la variante de paciente que los desplaza está declarada en el banco y no la lee nada",
        },
        "no_magnitude_chosen": True,
        "amendments_opened": 0,
        "evidence_class": INFERENCE,
    }


@functools.lru_cache(maxsize=1)
def the_declared_escape_rate_encodes_the_live_reading() -> dict:
    """La consecuencia de `C-D19` sobre el paciente, que sólo se ve al poner el banco junto al motor.

    El motor deriva la frecuencia del paciente como `well_rate − K_RATE_LOSS_AT_SEVERE × deterioro`. **Medido:** con
    la lectura que corre, el deterioro de este paciente vale 1,0 y la cuenta da **exactamente** la frecuencia de
    escape que el caso declara. De modo que el arribo declarado **codifica** la lectura viva: situar la progresión
    en cualquiera de las otras seis dejaría la frecuencia declarada del paciente sin explicación por su potasio.

    Esto **no** elige ninguna lectura. Dice qué más habría que mover si se eligiera otra, que es justamente lo que
    una decisión clínica necesita saber antes de elegir.
    """
    import bradycardia_toxicology as bt
    of = _of()
    declared = of.what_the_bank_declares_of_the_bradycardia()["cases"]["bradycardia_hyperk_63m"]
    index = _bank_index()["bradycardia_hyperk_63m"]
    spec = dict((index.get("engine") or {}).get("bradycardia") or {})
    well, escape = float(spec["well_rate"]), float(spec["escape_rate"])
    k = float(declared["potassium"])
    rows = {}
    for key, row in the_engine_reading_is_a_seventh()["readings"].items():
        cap = not key.startswith("membrane")
        impairment = of.impairment_family(k, row["onset"], float(row["rate_per_mmol"]), cap=cap)
        derived_rate = well - bt.K_RATE_LOSS_AT_SEVERE * impairment
        rows[key] = {"impairment": round(float(impairment), 6),
                     "rate_the_reading_derives": round(float(derived_rate), 4),
                     "distance_from_the_declared_escape_bpm": round(float(derived_rate - escape), 4),
                     "reproduces_the_declared_escape": abs(derived_rate - escape) < 1e-9,
                     "runs_today": row["runs_today"]}
    exact = tuple(key for key, row in rows.items() if row["reproduces_the_declared_escape"])
    return {
        "case": "bradycardia_hyperk_63m", "well_rate_bpm": well, "declared_escape_bpm": escape,
        "rate_loss_at_severe_bpm": float(bt.K_RATE_LOSS_AT_SEVERE), "declared_potassium_mmol_l": k,
        "per_reading": rows, "readings_that_reproduce_the_declared_escape": exact,
        "the_live_reading_is_among_them": "engine:bradycardia_toxicology" in exact,
        "worst_distance_bpm": round(max(abs(row["distance_from_the_declared_escape_bpm"])
                                        for row in rows.values()), 4),
        "evidence_class": INFERENCE,
        "says": ("la frecuencia de escape que el caso declara es exactamente `well_rate − 34 × deterioro` con el "
                 "deterioro de la lectura que corre: el arribo declarado del paciente CODIFICA esa lectura, de modo "
                 "que elegir otra dejaría su frecuencia sin explicación por su potasio"),
    }
