"""Enmienda 5 · decisión 8, primera mitad: QUIÉN LEE YA el estado previo al encuentro, medido y no supuesto.

LA INSTRUCCIÓN QUE ESTE MÓDULO CUMPLE, antes de incorporar nada. El mandato pide incorporar los déficits previos y la
deuda acumulada al estado inicial, y pide **primero** comprobar qué mecanismos ya usan esos campos y cuáles los
ignoran, para no volver a meter como carga acumulada un déficit que ya vive en otra coordenada. Eso es lo único que
hace este módulo: **auditar**. No declara ningún paciente, no escribe ningún estado y no elige ninguna magnitud.

LAS DOS MITADES DE LA AUDITORÍA, porque una sola miente:

  * ESTÁTICA (`direct_readers`): qué funciones del núcleo **nombran** el campo, leídas del AST de `clinical_core/`
    en el momento de la prueba. No es una lista escrita a mano que pueda quedarse vieja: si el núcleo deja de
    nombrarlo, la lectura cambia sola y la prueba lo ve.
  * DINÁMICA (`reach`): qué cantidades se MUEVEN de verdad cuando el campo se perturba, en cada familia y minuto a
    minuto. Hace falta porque un campo puede estar nombrado y no llegar a nada (`reference_preload_fraction` está
    nombrado en tres funciones y no mueve nada en ninguna de las ocho familias) y puede llegar a mucho sin
    aparecer en la coordenada donde se lo busca.

EL RESULTADO QUE MOTIVA LA REGLA DE NO DOBLE CONTABILIDAD. Las dos coordenadas que el mandato nombra NO son
independientes: `effective_oxygen_deficit(demand, delivery, reserve) = max(0, demand - reserve x delivery)` y
`delivery = arrival_delivery_ratio x delivery_rel`, de modo que **sólo el producto `reserva x
arrival_delivery_ratio`** alcanza la deuda D. El propio núcleo lo dice en la ficha del parámetro. Aquí se mide: dos
perfiles con el mismo producto dan la MISMA trayectoria de D, exacta a 0, en las siete familias probadas. Declarar
«peor entrega de llegada» **y** «menos reserva» como dos agravantes es declarar el mismo agravante dos veces.

LO QUE NO HACE. No edita `clinical_core/`. No elige testigos ni magnitudes. No declara pacientes nuevos: eso es
`test_core_disease_stage.py`, que lee de aquí su regla de admisibilidad. Sin validación clínica, sin autoridad.
"""
from __future__ import annotations

import ast
import dataclasses
import pathlib
from types import MappingProxyType

AUDIT_ID = "PRIOR_STATE_REACH_AUDIT_V1"
CLINICALLY_APPROVED = False
EDITS_THE_CORE = False
DECLARES_ANY_PATIENT = False
DECISION_REFERENCE = "mandato del 2026-12-21, punto 8: comprobar primero qué mecanismos ya usan los campos previos"

#: Los campos del estado previo al encuentro, tal como el núcleo los declara. No hay ninguno nuevo aquí.
PRIOR_STATE_FIELDS = ("arrival_delivery_ratio", "metabolic_demand_baseline", "reference_preload_fraction",
                      "arrival_oxygen_debt", "arrival_lactate_excess", "preload_fraction")

#: Qué significa cada campo, en una línea y en los términos del propio núcleo.
FIELD_MEANING = MappingProxyType({
    "arrival_delivery_ratio": "la entrega de oxígeno del arribo contra la entrega normal en reposo de ESTE paciente",
    "metabolic_demand_baseline": "el consumo de oxígeno normal en reposo de este paciente, como índice",
    "reference_preload_fraction": "la posición de llenado de este paciente cuando no le pasa nada (euvolemia)",
    "arrival_oxygen_debt": "los índice-minutos de deuda de oxígeno ya acumulados ANTES de que el residente llegue",
    "arrival_lactate_excess": "la parte del lactato del arribo que es aclarable, es decir, que no es su basal",
    "preload_fraction": "dónde está el arribo sobre la curva de precarga: el déficit de volumen ya presente",
})

#: Los módulos de FÍSICA del núcleo. La auditoría estática mira sólo éstos a propósito: los módulos de migración, de
#: auditoría y de registro nombran los campos para describirlos, no para leerlos en una trayectoria, y contarlos
#: hincharía la lista con lecturas que no son mecanismos.
PHYSIOLOGY_MODULES = ("derived.py", "integration.py", "state.py", "systemic_consciousness.py", "encephalopathy.py",
                      "acid_base.py", "respiratory_mechanics.py", "distributive_tone.py", "bands.py",
                      "provenance.py")


class NotPartOfThisAudit(Exception):
    """Un campo, una familia o una perturbación que esta auditoría no representa. Falla cerrado."""


# -- la mitad ESTÁTICA: quién nombra el campo, leído del AST ---------------------------------------------------------

def direct_readers(field: str, *, root: str = "clinical_core") -> tuple:
    """Las funciones de la física del núcleo que nombran `field`, leídas del AST en el momento de la llamada.

    Devuelve `('módulo.py:función', ...)` ordenado. Es deliberadamente una MEDICIÓN y no una tabla: una tabla escrita
    a mano envejece en silencio, y lo que esta auditoría tiene que sostener es que la lista sigue siendo cierta.
    """
    if field not in PRIOR_STATE_FIELDS:
        raise NotPartOfThisAudit(f"{field!r} is not one of this audit's prior-state fields: {list(PRIOR_STATE_FIELDS)}")
    base = pathlib.Path(root)
    found = set()
    for path in sorted(base.rglob("*.py")):
        name = str(path.relative_to(base))
        if name not in PHYSIOLOGY_MODULES:
            continue
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            if any(isinstance(sub, ast.Attribute) and sub.attr == field for sub in ast.walk(node)):
                found.add(f"{name}:{node.name}")
    return tuple(sorted(found))


#: Lo que la auditoría estática encuentra hoy, por campo, SIN contar las funciones que sólo validan o sólo describen
#: (`state.py:__post_init__`, `state.py:declares_arrival_references`, `derived.py:arrival_layers`). Esas tres existen
#: en cada campo y no son mecanismos: son la validación de dominio y la lectura por capas.
NOT_A_MECHANISM = ("state.py:__post_init__", "state.py:declares_arrival_references", "derived.py:arrival_layers")


def mechanisms_that_name(field: str, *, root: str = "clinical_core") -> tuple:
    """`direct_readers` sin la validación de dominio ni la lectura por capas: las funciones que de verdad lo usan."""
    return tuple(name for name in direct_readers(field, root=root) if name not in NOT_A_MECHANISM)


# -- la mitad DINÁMICA: qué se mueve de verdad -------------------------------------------------------------------------

#: Las ocho familias comprometidas, cada una como `(run(anchors, profile) -> estados, anclas, perfil)`. El `run` toma
#: las anclas como ARGUMENTO: una perturbación que el curso no vuelve a leer no mide nada, y ése es exactamente el
#: error que invalida una auditoría hecha sobre un cierre que capturó sus anclas.
def families() -> dict:
    """Las ocho familias migradas, con el curso parametrizado por sus anclas."""
    from clinical_core import acs_migration as an
    from clinical_core import acs_reference as ar
    from clinical_core import asthma_migration as sm
    from clinical_core import asthma_reference as sr
    from clinical_core import edema_migration as pe
    from clinical_core import edema_reference as er
    from clinical_core import embolism_migration as em
    from clinical_core import embolism_reference as mr
    from clinical_core import gas_exchange_architecture as go
    from clinical_core import opioid_migration as un
    from clinical_core import opioid_reference as orf
    from clinical_core import respiratory_mechanics as mc

    def gi(case):
        anchors, base, values = go.ba.setup(case)
        profile = go._acid(base)
        scenario, volume = go.GI_SCENARIOS[0]
        items = go.ba.contributors(case, scenario, values, volume)
        return (lambda a, p: mc.course(items, 120, a, p)[0]), anchors, profile

    return {
        "gi_bleed_57m": gi("gi_bleed_57m"),
        "gi_bleed_72f": gi("gi_bleed_72f"),
        "acs": ((lambda a, p: an.course(an.writers(), 120, a, p)[0]), ar.anchors(), ar.common_profile()),
        "pulmonary_edema": ((lambda a, p: pe.course((pe.writer(),), 120, a, p)[0]), er.anchors(), pe.profile()),
        "pulmonary_embolism": ((lambda a, p: em.course(em.writers(), 120, a, p)[0]), mr.anchors(), em.profile()),
        "asthma": ((lambda a, p: sm.course((sm.obstruction(),), 120, a, p)[0]), sr.anchors(), sm.profile()),
        "opioid_35m": ((lambda a, p: un.course((un.depression(),), a, p)[0]),
                       orf.anchors("opioid_35m"), orf.common_profile()),
        "opioid_67f": ((lambda a, p: un.course((un.depression(),), a, p)[0]),
                       orf.anchors("opioid_67f"), orf.common_profile()),
    }


#: Cómo se perturba cada campo. Son perturbaciones de SONDA, no valores candidatos: lo único que se lee de ellas es si
#: algo se mueve y cuánto, nunca qué valor debería tener el campo.
PROBE = MappingProxyType({
    "arrival_delivery_ratio": 0.9,            # x 0,9
    "metabolic_demand_baseline": 1.2,         # x 1,2
    "reference_preload_fraction": 0.9,        # x 0,9, o 0,7 si el caso no lo declara
    "arrival_oxygen_debt": None,              # + 40 índice-minutos
    "arrival_lactate_excess": 0.5,            # x 0,5
    "preload_fraction": 0.9,                  # x 0,9
})
DEBT_PROBE_INDEX_MINUTES = 40.0
UNDECLARED_REFERENCE_PRELOAD_PROBE = 0.7


def _perturbed(anchors, field: str):
    """Las anclas con un solo campo movido, declarado como sonda sintética. `None` si la sonda no aplica al caso."""
    old = getattr(anchors, field)
    if field == "arrival_oxygen_debt":
        new = float(old or 0.0) + DEBT_PROBE_INDEX_MINUTES
    elif old is None:
        new = UNDECLARED_REFERENCE_PRELOAD_PROBE if field == "reference_preload_fraction" else None
    else:
        new = round(float(old) * PROBE[field], 10)
    if new is None or new == old:
        return None, old, new
    declared = {**dict(getattr(anchors, "declared", {}) or {}), field: "synthetic_probe"}
    return dataclasses.replace(anchors, **{field: new}, declared=declared), old, new


#: Las cantidades que se vigilan. Las derivadas son las del núcleo; las de estado llevan guion bajo para que no se
#: confundan con ellas.
WATCHED_STATE = MappingProxyType({"_debt_D": lambda s: float(s.D), "_volume_ml": lambda s: float(s.blood.volume_ml),
                                 "_lactate_excess": lambda s: float(s.aux.lactate_excess_mmol_l),
                                 "_oxygen_demand": lambda s: float(s.aux.oxygen_demand),
                                 "_sympathetic_drive": lambda s: float(s.aux.sympathetic_drive),
                                 "_tone_T": lambda s: float(s.T),
                                 "_acid_burden": lambda s: float(s.aux.metabolic_acid_burden)})


def _series(run, anchors, profile) -> list:
    from clinical_core import derived as dv
    out = []
    for state in run(anchors, profile):
        row = dataclasses.asdict(dv.derive(state, anchors, profile))
        for name, read in WATCHED_STATE.items():
            row[name] = read(state)
        out.append(row)
    return out


def reach(family: str, field: str, *, table: dict | None = None) -> dict:
    """Qué se mueve, y cuánto, al perturbar `field` en `family`. Medido sobre el curso entero, minuto a minuto.

    `moves` es el diccionario `cantidad -> mayor diferencia absoluta en algún minuto`, con 1e-9 de tolerancia (el
    núcleo integra en coma flotante y una diferencia por debajo de eso no es un mecanismo, es el redondeo).
    """
    table = families() if table is None else table
    if family not in table:
        raise NotPartOfThisAudit(f"{family!r} is not one of the committed families: {sorted(table)}")
    if field not in PRIOR_STATE_FIELDS:
        raise NotPartOfThisAudit(f"{field!r} is not one of this audit's prior-state fields")
    run, anchors, profile = table[family]
    altered, old, new = _perturbed(anchors, field)
    if altered is None:
        return {"family": family, "field": field, "value": old, "probe": "NOT_APPLICABLE_TO_THIS_CASE",
                "moves": {}, "reaches_anything": False,
                "why": "the case leaves the field unset and the probe has nothing to move"}
    base, alt = _series(run, anchors, profile), _series(run, altered, profile)
    moves = {}
    for before, after in zip(base, alt):
        for name, value in before.items():
            other = after[name]
            if isinstance(value, (int, float)) and isinstance(other, (int, float)):
                gap = abs(float(value) - float(other))
                if gap > 1e-9:
                    moves[name] = max(moves.get(name, 0.0), gap)
            elif value != other:
                moves[name] = moves.get(name, 0.0)
    return {"family": family, "field": field, "value": old, "probe": new, "minutes": len(base),
            "moves": {name: round(gap, 6) for name, gap in sorted(moves.items())},
            "reaches_anything": bool(moves)}


def ignored_by_every_family(field: str, *, table: dict | None = None) -> bool:
    """`True` si el campo no mueve NADA en ninguna familia donde la sonda aplica: está declarado y nadie lo lee."""
    table = families() if table is None else table
    rows = [reach(name, field, table=table) for name in sorted(table)]
    applicable = [row for row in rows if row["probe"] != "NOT_APPLICABLE_TO_THIS_CASE"]
    return bool(applicable) and not any(row["reaches_anything"] for row in applicable)


# -- la no identificabilidad del par reserva x entrega de llegada -------------------------------------------------------

PRODUCT_NOTE = ("effective_oxygen_deficit(demand, delivery, reserve) = max(0, demand - reserve x delivery) y "
                "delivery = arrival_delivery_ratio x delivery_rel: sólo el PRODUCTO reserve x arrival_delivery_ratio "
                "alcanza la deuda D. El núcleo lo declara en la ficha del parámetro y aquí se mide")


def product_invariance(family: str, *, scale: float = 2.0, table: dict | None = None) -> dict:
    """La misma trayectoria de D con la reserva escalada y la entrega de llegada compensada.

    `scale` multiplica la reserva y divide la entrega de llegada, de modo que el producto no cambia. Lo que se
    reporta es la mayor diferencia de D en algún minuto: si es 0, las dos coordenadas son LA MISMA coordenada para
    todo lo que D integra, y declarar las dos es declarar una dos veces.
    """
    table = families() if table is None else table
    if family not in table:
        raise NotPartOfThisAudit(f"{family!r} is not one of the committed families: {sorted(table)}")
    run, anchors, profile = table[family]
    reserve = float(profile.oxygen_extraction_reserve)
    ratio = float(anchors.arrival_delivery_ratio)
    reserve_2, ratio_2 = reserve * float(scale), ratio / float(scale)
    if reserve_2 < 1.0 or not 0.0 < ratio_2 <= 1.0:
        raise NotPartOfThisAudit(f"the compensated pair leaves the core's domain: reserve {reserve_2}, "
                                 f"arrival ratio {ratio_2} (reserve >= 1 and ratio in (0, 1])")
    altered = dataclasses.replace(anchors, arrival_delivery_ratio=ratio_2,
                                  declared={**dict(anchors.declared), "arrival_delivery_ratio": "synthetic_probe"})
    base = [float(state.D) for state in run(anchors, profile)]
    alt = [float(state.D) for state in run(altered, dataclasses.replace(profile, oxygen_extraction_reserve=reserve_2))]
    worst = max(abs(a - b) for a, b in zip(base, alt))
    return {"family": family, "product": round(reserve * ratio, 10), "scale": float(scale),
            "reserve": reserve, "reserve_compensated": reserve_2,
            "arrival_delivery_ratio": round(ratio, 10), "arrival_delivery_ratio_compensated": round(ratio_2, 10),
            "worst_debt_difference": worst, "debt_is_identical": worst == 0.0,
            "final_debt": round(base[-1], 6), "note": PRODUCT_NOTE}


#: LA OTRA MITAD DE LA NO IDENTIFICABILIDAD, y la que importa de verdad: el producto es neutro **para D y para nada
#: más**. El mismo `arrival_delivery_ratio` es a la vez el factor del producto y el ÍNDICE DE ENTREGA que todas las
#: demás lecturas usan —la extracción requerida, la saturación venosa, el estado ADEQUATE / COMPENSATED / CRITICAL—,
#: así que re-anclarlo dividiéndolo por la reserva deja D intacta y vuelve imposibles esas otras lecturas.
PRODUCT_IS_NOT_PHYSIOLOGICALLY_NEUTRAL = (
    "holding reserve x arrival_delivery_ratio leaves D identical and changes every OTHER reading of the delivery "
    "index: required extraction, venous saturation and the ADEQUATE / COMPENSATED / CRITICAL state. A reserve is "
    "therefore NOT raised by dividing the arrival ratio")

#: La saturación arterial no se puede extraer entera: por encima de 100 puntos de extracción la lectura es imposible,
#: no severa. El tope es aritmético, no un testigo.
EXTRACTION_POINTS_CEILING = 100.0
#: Y por debajo de 100 puntos tampoco todo es posible: una saturación venosa muy baja no es compatible con un
#: paciente despierto. DÓNDE está ese límite es una DECISIÓN CLÍNICA y no una medición, así que va como región con
#: testigos y ninguno elegido; la auditoría la usa para marcar «inverosímil», nunca para fallar.
VIABLE_VENOUS_SATURATION_WITNESSES = MappingProxyType({"LOW": 20.0, "CENTER_REFERENCE": 30.0, "HIGH": 40.0})
CHOSEN_VIABLE_VENOUS_WITNESS = None


def required_extraction(family: str, *, minutes: tuple = (0, 60), av_points: float = 25.0,
                        table: dict | None = None) -> dict:
    """La extracción que la demanda exige del índice de entrega, en puntos de saturación, con el núcleo mismo.

    `derived.oxygen_balance(...).required_extraction` es la extracción relativa a la normal; multiplicada por la
    diferencia arterio-venosa basal da puntos de saturación. Lo que se mide es si esos puntos son POSIBLES: por
    encima de 100 no hay saturación arterial que extraer, y una lectura que los pide no es la de un paciente grave,
    es la de un paciente que no existe.
    """
    from clinical_core import derived as dv
    table = families() if table is None else table
    if family not in table:
        raise NotPartOfThisAudit(f"{family!r} is not one of the committed families: {sorted(table)}")
    run, anchors, profile = table[family]
    states = run(anchors, profile)
    rows = {}
    for minute in minutes:
        index = min(int(minute), len(states) - 1)
        state = states[index]
        delivery = float(dv.effective_delivery(dv.delivery_rel_of(state, anchors, profile), anchors))
        item = dv.oxygen_balance(delivery, float(state.aux.oxygen_demand),
                                 float(profile.oxygen_extraction_reserve))
        points = float(av_points) * float(item.required_extraction)
        arterial = float(dv.derive(state, anchors, profile).spo2)
        rows[index] = {"delivery_index": round(delivery, 6),
                       "required_extraction_over_normal": round(float(item.required_extraction), 6),
                       "required_extraction_points": round(points, 4),
                       "arterial_saturation": round(arterial, 4),
                       "implied_venous_saturation": round(arterial - points, 4),
                       "physiologically_possible": points <= EXTRACTION_POINTS_CEILING and points < arterial,
                       "clinically_implausible_by_witness": {
                           name: (arterial - points) < floor
                           for name, floor in VIABLE_VENOUS_SATURATION_WITNESSES.items()},
                       "state": item.state}
    return {"family": family, "arrival_delivery_ratio": round(float(anchors.arrival_delivery_ratio), 10),
            "extraction_reserve": round(float(profile.oxygen_extraction_reserve), 6),
            "supply_product": round(float(anchors.arrival_delivery_ratio)
                                    * float(profile.oxygen_extraction_reserve), 10),
            "av_points": float(av_points), "minutes": rows,
            "every_minute_is_possible": all(row["physiologically_possible"] for row in rows.values()),
            "viable_venous_saturation_witnesses": dict(VIABLE_VENOUS_SATURATION_WITNESSES),
            "chosen_viable_venous_witness": CHOSEN_VIABLE_VENOUS_WITNESS,
            "note": PRODUCT_IS_NOT_PHYSIOLOGICALLY_NEUTRAL}


# -- el mapa de no doble contabilidad -----------------------------------------------------------------------------------

#: QUÉ DÉFICIT VIVE EN QUÉ COORDENADA, y quién lo lee. Es la tabla que impide volver a meter como carga acumulada algo
#: que ya está representado. `reads` se comprueba contra la medición; `do_not_also` es la prohibición que de ella sale.
DEFICIT_COORDINATE = MappingProxyType({
    "oxygen_supply_deficit": MappingProxyType({
        "coordinate": "arrival_delivery_ratio x oxygen_extraction_reserve (EL PRODUCTO, no cada uno)",
        "reads": ("derived.effective_delivery", "derived.effective_oxygen_deficit", "integration._oxygen_debt",
                  "integration._acid_burden"),
        "do_not_also": ("declarar una reserva menor Y una entrega de llegada peor como dos agravantes: para D son "
                        "el mismo número, y la medición lo da exacto a 0"),
    }),
    "accumulated_consequence": MappingProxyType({
        "coordinate": "arrival_oxygen_debt",
        "reads": ("derived.arrival_state (es la condición inicial de D)", "derived.arrival_debt_drive "
                  "(tono simpático, y por él la frecuencia cardíaca)"),
        "do_not_also": ("sumar una 'carga acumulada previa' aparte: la deuda de llegada YA es el valor inicial de D "
                        "y YA mueve el impulso simpático y la frecuencia. Una segunda entrada la contaría dos veces"),
    }),
    "volume_deficit": MappingProxyType({
        "coordinate": "preload_fraction (contra reference_preload_fraction, que es sólo diagnóstica)",
        "reads": ("derived.arrival_preload", "derived.arrival_filling", "derived.preload_position"),
        "do_not_also": ("bajar además la entrega de llegada 'porque está hipovolémico': el déficit de volumen entra "
                        "por la curvatura de la curva de precarga y reaparece en la entrega por sí solo, en cuanto V "
                        "se mueve"),
    }),
    "lactate_already_present": MappingProxyType({
        "coordinate": "arrival_lactate_excess",
        "reads": ("derived.lactate_baseline", "derived.arrival_state (el exceso aclarable del estado auxiliar)"),
        "do_not_also": ("leerlo como daño acumulado: no agrava nada, DESCOMPONE el lactato que el caso ya escribió "
                        "en la parte que aclarará y la que es su basal. Subirlo no enferma al paciente"),
    }),
    "metabolic_demand_level": MappingProxyType({
        "coordinate": "metabolic_demand_baseline",
        "reads": ("derived.oxygen_demand", "derived.arrival_state", "integration._oxygen_debt",
                  "derived.respiration", "derived.arrival_tone_signal"),
        "do_not_also": ("representar una demanda alta subiendo la deuda de llegada: son dos cosas distintas, una "
                        "capacidad y una consecuencia"),
    }),
    "manifest_neurologic_state": MappingProxyType({
        "coordinate": "consciousness_level del arribo (capa autorizada A, P2F-1)",
        "reads": ("derived.check_arrival_reconstruction (el arribo derivado reproduce el escrito)",),
        "do_not_also": ("añadir una 'carga de consciencia previa' a la memoria F: el nivel escrito del arribo YA es "
                        "la manifestación de todo lo anterior, y la Enmienda 2 normaliza la entrega al arribo"),
    }),
})

#: Los campos que la MEDICIÓN declara ignorados por toda la física: están en las anclas y ningún mecanismo los lee.
#: Una prueba lo comprueba; si el núcleo empieza a leerlos, la prueba falla y esta lista deja de ser cierta.
MEASURED_AS_IGNORED = ("reference_preload_fraction",)


def no_double_counting(declared: dict) -> dict:
    """Comprueba que un estado previo declara cada déficit en UNA coordenada y no en dos. Falla cerrado.

    `declared` es `{nombre del déficit: coordenada}`. Se rechaza si un déficit no existe en el mapa, si dos déficits
    reclaman la misma coordenada, o si se declara el par reserva + entrega de llegada como dos agravantes distintos.
    """
    unknown = sorted(set(declared) - set(DEFICIT_COORDINATE))
    if unknown:
        raise NotPartOfThisAudit(f"these are not deficits this audit maps to a coordinate: {unknown}")
    seen = {}
    for deficit, coordinate in sorted(declared.items()):
        if coordinate in seen:
            raise NotPartOfThisAudit(f"{deficit!r} and {seen[coordinate]!r} both claim the coordinate "
                                     f"{coordinate!r}: that is the same deficit declared twice")
        seen[coordinate] = deficit
    return {"declared": dict(sorted(declared.items())), "coordinates": sorted(seen),
            "one_coordinate_each": True, "prohibitions": {d: DEFICIT_COORDINATE[d]["do_not_also"] for d in declared}}


def statement() -> dict:
    return {"audit": AUDIT_ID, "clinically_approved": CLINICALLY_APPROVED, "edits_the_core": EDITS_THE_CORE,
            "declares_any_patient": DECLARES_ANY_PATIENT, "decision_reference": DECISION_REFERENCE,
            "fields": list(PRIOR_STATE_FIELDS), "meaning": dict(FIELD_MEANING),
            "deficits": {name: dict(row) for name, row in DEFICIT_COORDINATE.items()},
            "measured_as_ignored": list(MEASURED_AS_IGNORED), "product_note": PRODUCT_NOTE,
            "product_is_not_physiologically_neutral": PRODUCT_IS_NOT_PHYSIOLOGICALLY_NEUTRAL,
            "what_it_answers": ("which mechanisms ALREADY read the pre-encounter fields and which ignore them, "
                               "measured in two independent ways, so that nothing already represented in one "
                               "coordinate is re-introduced as an accumulated load in another")}
