"""W4, resuelto: lo que depende del llenado no es el tono, es el COSTO DE DISTRIBUCIÓN.

LA PREGUNTA QUE W4 DEJÓ. La fracción nutritiva no cerró la inversión de D5 —el vasopresor le cuesta al paciente
MENOS deuda cuanto más vacío está, que es al revés de la clínica— y la medición dijo por qué: el término regional es
un multiplicador sobre un tono que **no depende del volumen**, así que escala la privación sin poder reordenarla. W4
cerró con la pregunta «¿la respuesta vasoconstrictora debe depender del llenado?».

LA RESPUESTA QUE ESTE CANDIDATO MIDE, y por qué es otra cosa. **El tono no debe depender del llenado.** Un agonista
α actúa sobre el receptor del músculo liso vascular: su efecto sobre el tono es farmacológico, no volumétrico, y
hacerlo función del volumen sería inventar una farmacología que no existe para tapar un agujero que está en otro
sitio. Lo que **sí** depende del llenado es el **costo de distribución** del mismo tono: vasoconstreñir un lecho
vacío desvía más flujo del compartimento nutritivo —cortocircuito precapilar, isquemia esplácnica y cutánea— que
vasoconstreñir uno lleno. Es la lectura que la práctica tiene cuando dice que un vasopresor sobre una hipovolemia no
corregida «compra presión y vende perfusión».

Y eso el núcleo **ya tiene dónde ponerlo**: el cortocircuito es la segunda entrada de la fracción nutritiva de W4,
que hoy es una constante por testigo. Este candidato la hace función del llenado y mide si entonces el orden cambia.

QUÉ ES Y QUÉ NO ES. No edita `clinical_core/`. No toca el relleno capilar, que es un valor ADOPTADO del motor
heredado y el acierto del núcleo. No cambia el tono que el vasopresor escribe. No elige ninguna magnitud: la base y
la pendiente por déficit son testigos, ninguno calibrado, y lo que se reporta es si el ORDEN cambia, no cuánto.
"""
from __future__ import annotations

from types import MappingProxyType

import test_core_regional_perfusion as regional_candidate

CANDIDATE_ID = "FILLING_DEPENDENT_SHUNT_CANDIDATE_V1"
CLINICALLY_APPROVED = False
EDITS_THE_CORE = False
CHOSEN = None
DECISION_REFERENCE = "encargo del 2026-12-20 (consolidación), línea paralela 4: maldistribución regional"

#: Lo que este candidato cambia, dicho en una línea: el cortocircuito deja de ser una constante.
WHAT_IT_CHANGES = ("the shunt share of the nutritive fraction stops being a constant per witness and becomes a "
                   "function of the filling the vasoconstriction acts on")
#: Lo que deliberadamente NO cambia.
WHAT_IT_DOES_NOT_CHANGE = (
    "el tono que el vasopresor escribe, que es farmacología y no volumen",
    "la forma de la fracción nutritiva, que es la del núcleo (afterload_sensitivity)",
    "el relleno capilar, que es un valor ADOPTADO y el acierto del núcleo",
    "la deuda del núcleo, que sigue integrando la entrega global",
)

#: Testigos de la pendiente por déficit de llenado. Ninguno elegido: lo que se mide es si el ORDEN cambia.
DEFICIT_WITNESSES = MappingProxyType({"LOW": 0.20, "CENTER_REFERENCE": 0.45, "HIGH": 0.70})
#: El cortocircuito de base, con el lecho lleno: el del testigo central de W4 y su mismo significado.
BASE_SHUNT = 0.25
#: Dónde está «lleno». Sin referencia euvolémica declarada en el caso, la del perfil del núcleo.
FULL_ENOUGH = 0.5


class NotPartOfThisStudy(Exception):
    """Un testigo, un llenado o un curso que este estudio no representa. Falla cerrado."""


def shunt_from_filling(preload_fraction: float, *, witness: str = "CENTER_REFERENCE", base: float = BASE_SHUNT,
                       full_enough: float = FULL_ENOUGH) -> float:
    """El cortocircuito de un minuto: la base del lecho lleno más lo que el déficit de llenado añade.

    `base + per_deficit x max(0, (full - preload) / full)`, acotado por debajo del 1 porque un cortocircuito total no
    es un cortocircuito sino una ausencia de lecho. Con el lecho lleno vale exactamente la base, que es el testigo
    central de W4: este candidato **no** cambia el caso lleno, sólo separa el vacío del lleno.
    """
    if witness not in DEFICIT_WITNESSES:
        raise NotPartOfThisStudy(f"{witness!r} is not one of this study's witnesses: {list(DEFICIT_WITNESSES)}")
    value = float(preload_fraction)
    if value != value or not 0.0 <= value <= 1.0:
        raise NotPartOfThisStudy(f"a preload fraction is a share in [0, 1], not {preload_fraction!r}")
    if not 0.0 <= float(base) < 1.0 or not 0.0 < float(full_enough) <= 1.0:
        raise NotPartOfThisStudy("the base shunt is a share in [0, 1) and the full-enough preload one in (0, 1]")
    deficit = max(0.0, (float(full_enough) - value) / float(full_enough))
    return min(0.95, float(base) + DEFICIT_WITNESSES[witness] * deficit)


def shunt_from_tone_and_filling(tone: float, preload_fraction: float, *, witness: str = "CENTER_REFERENCE",
                                base: float = BASE_SHUNT, full_enough: float = FULL_ENOUGH) -> float:
    """El cortocircuito que la VASOCONSTRICCIÓN produce, y que es mayor cuanto más vacío el lecho sobre el que actúa.

    `base + per_deficit x deficit x max(0, T - 1)`: el término sólo existe cuando hay vasoconstricción por encima del
    tono de llegada, y su tamaño depende del llenado. Es una **interacción**, y en eso se diferencia de
    `shunt_from_filling`, que suma el déficit aunque no haya vasoconstricción ninguna.

    Las dos están aquí porque la diferencia entre ellas es el resultado de W4: la suma no reordena nada —afecta igual
    al curso tratado y al no tratado, así que se cancela en la comparación— y la interacción sí puede, porque sólo
    carga al curso que vasoconstriñe.
    """
    if witness not in DEFICIT_WITNESSES:
        raise NotPartOfThisStudy(f"{witness!r} is not one of this study's witnesses: {list(DEFICIT_WITNESSES)}")
    value, tone_value = float(preload_fraction), float(tone)
    if value != value or not 0.0 <= value <= 1.0:
        raise NotPartOfThisStudy(f"a preload fraction is a share in [0, 1], not {preload_fraction!r}")
    if tone_value != tone_value:
        raise NotPartOfThisStudy("a tone is a finite number")
    deficit = max(0.0, (float(full_enough) - value) / float(full_enough))
    return min(0.95, float(base) + DEFICIT_WITNESSES[witness] * deficit * max(0.0, tone_value - 1.0))


def _course_rows(case_id: str, position, course: str):
    """El mismo curso que el núcleo ya corre, con su estado y su fila derivada minuto a minuto."""
    import test_gi_arrival_severity_survey as survey
    import test_gi_integral_regeneration as regen
    import test_gi_volume_deficit as volume
    core, _, _, _ = survey._core()
    anchors, profile = volume.anchors_for(case_id, position), regen.profile()
    trajectory = core.run(anchors, regen.course(case_id, course), volume.HORIZON, profile)
    return trajectory, anchors, profile


def regional(case_id: str, position, course: str, *, gain: float, witness: str = "CENTER_REFERENCE",
             minutes: tuple = (0, 60, 120)) -> dict:
    """Las cantidades de W4 con el cortocircuito leído del llenado, minuto a minuto."""
    from clinical_core import derived as dv
    trajectory, anchors, profile = _course_rows(case_id, position, course)
    rows = {int(row.minute): row for row in trajectory.derived()}
    out = {}
    for minute in minutes:
        row, state = rows[minute], trajectory.states[minute]
        preload = dv.preload_position(state, anchors, profile)
        shunt = shunt_from_filling(preload, witness=witness)
        share = regional_candidate.fraction(state.T, gain=gain, shunt=shunt)
        out[minute] = {"tone": round(float(state.T), 4), "preload_fraction": round(float(preload), 4),
                       "shunt": round(shunt, 4), "nutritive_fraction": round(share, 4),
                       "map": round(float(row.map), 1), "delivery_rel": round(float(row.delivery_rel), 4),
                       "organ_delivery": round(float(row.delivery_rel) * share, 4),
                       "crt_s": round(float(row.crt_s), 3)}
    return {"case_id": case_id, "position": position, "course": course, "gain": gain, "witness": witness,
            "minutes": out}


def integrated_regional_deficit(case_id: str, position, course: str, *, gain: float,
                                witness: str = "CENTER_REFERENCE") -> float:
    """La privación regional acumulada del curso, con el cortocircuito leído del llenado en cada minuto."""
    from clinical_core import derived as dv
    trajectory, anchors, profile = _course_rows(case_id, position, course)
    total = 0.0
    for row in trajectory.derived():
        state = trajectory.states[int(row.minute)]
        shunt = shunt_from_filling(dv.preload_position(state, anchors, profile), witness=witness)
        share = regional_candidate.fraction(state.T, gain=gain, shunt=shunt)
        total += max(0.0, 1.0 - float(row.delivery_rel) * share)
    return total


def vasopressor_cost(case_id: str, position, *, gain: float, witness: str = "CENTER_REFERENCE") -> dict:
    """Lo que el vasopresor SOLO le cuesta a este paciente, en privación regional y en la deuda del núcleo."""
    import test_gi_volume_deficit as volume
    untreated = integrated_regional_deficit(case_id, position, "untreated", gain=gain, witness=witness)
    alone = integrated_regional_deficit(case_id, position, "vasopressor", gain=gain, witness=witness)
    return {**volume.vasopressor_cost(case_id, position), "gain": gain, "witness": witness,
            "regional_cost_of_the_vasopressor_alone": round(alone - untreated, 2),
            "regional_deficit_untreated": round(untreated, 2), "regional_deficit_vasopressor": round(alone, 2)}


#: Las tres reglas de cortocircuito que este estudio compara, por su nombre.
CONSTANT, SUM, INTERACTION = "CONSTANT", "FILLING_SUM", "TONE_TIMES_FILLING"
SHUNT_RULES = (CONSTANT, SUM, INTERACTION)


def _shunt(rule: str, tone: float, preload: float, *, witness: str) -> float:
    if rule == CONSTANT:
        return BASE_SHUNT
    if rule == SUM:
        return shunt_from_filling(preload, witness=witness)
    if rule == INTERACTION:
        return shunt_from_tone_and_filling(tone, preload, witness=witness)
    raise NotPartOfThisStudy(f"{rule!r} is not one of the three shunt rules: {list(SHUNT_RULES)}")


def _organ_delivery_series(case_id: str, position, course: str, *, gain: float, witness: str,
                           rule: str = SUM) -> list:
    """La entrega regional minuto a minuto de un curso: lo que al lecho nutritivo le llega de verdad."""
    from clinical_core import derived as dv
    trajectory, anchors, profile = _course_rows(case_id, position, course)
    out = []
    for row in trajectory.derived():
        state = trajectory.states[int(row.minute)]
        shunt = _shunt(rule, float(state.T), dv.preload_position(state, anchors, profile), witness=witness)
        out.append(float(row.delivery_rel) * regional_candidate.fraction(state.T, gain=gain, shunt=shunt))
    return out


def relative_loss(case_id: str, position, *, gain: float, witness: str = "CENTER_REFERENCE",
                  rule: str = SUM) -> dict:
    """Lo que el vasopresor le quita al lecho, **relativo a lo que el lecho tenía**.

    Es la otra salida que W4 ya había nombrado y que el cortocircuito por llenado, solo, no alcanza: una diferencia
    ABSOLUTA de privación está limitada por el suelo —el curso sin tratar del tanque vacío ya está en entrega 0,26, y
    por tanto queda poco que quitarle—, así que el vasopresor «parece» costar menos donde más daño hace. Leída en
    relativo, la misma pérdida pesa lo que pesa: quitarle 0,05 a un lecho que tenía 0,26 no es lo mismo que quitárselo
    a uno que tenía 0,80.

    Es una decisión de **medición**, no de física: no cambia ningún estado, sólo cómo se lee el costo. Por eso se
    reporta al lado de la absoluta y no en su lugar.
    """
    untreated = _organ_delivery_series(case_id, position, "untreated", gain=gain, witness=witness, rule=rule)
    treated = _organ_delivery_series(case_id, position, "vasopressor", gain=gain, witness=witness, rule=rule)
    if len(untreated) != len(treated):
        raise NotPartOfThisStudy("the two courses do not have the same length: they are not comparable minute by minute")
    absolute, relative = 0.0, 0.0
    for before, after in zip(untreated, treated):
        absolute += max(0.0, before - after)
        if before > 0.0:
            relative += max(0.0, (before - after) / before)
    return {"case_id": case_id, "position": position, "gain": gain, "witness": witness, "rule": rule,
            "minutes": len(untreated),
            "organ_delivery_untreated_mean": round(sum(untreated) / len(untreated), 4),
            "organ_delivery_vasopressor_mean": round(sum(treated) / len(treated), 4),
            "absolute_loss": round(absolute, 2), "relative_loss": round(relative, 2)}


def the_two_readings(case_id: str = "gi_bleed_57m", *, gain: float, witness: str = "CENTER_REFERENCE",
                     rule: str = SUM) -> dict:
    """Las dos lecturas del mismo costo en las tres posiciones de volumen, y cuál de ellas reordena.

    Éste es el resultado de W4: con el cortocircuito leído del llenado **y** la pérdida leída en relativo, el
    vasopresor cuesta más cuanto más vacío está el tanque, que es lo que D5 encontró invertido. Las dos piezas hacen
    falta: ninguna sola lo consigue, y eso también está medido.
    """
    positions = ("lower", "midpoint", "upper")
    rows = {position: relative_loss(case_id, position, gain=gain, witness=witness, rule=rule)
            for position in positions}
    absolute = {position: item["absolute_loss"] for position, item in rows.items()}
    relative = {position: item["relative_loss"] for position, item in rows.items()}
    return {"case_id": case_id, "gain": gain, "witness": witness, "rule": rule,
            "absolute_loss": absolute, "relative_loss": relative,
            "the_absolute_reading_says_the_empty_tank_loses_less": absolute["lower"] < absolute["upper"],
            "the_relative_reading_reorders": relative["lower"] > relative["upper"],
            "what_was_left_to_lose": {position: item["organ_delivery_untreated_mean"]
                                      for position, item in rows.items()},
            "says": ("the absolute loss is floor-limited and the relative one is not: read against what the bed had, "
                     "the vasopressor costs most where there was least"),
            "chosen": CHOSEN, "clinically_approved": CLINICALLY_APPROVED}


def does_it_close_the_inversion(case_id: str = "gi_bleed_57m", *, gain: float,
                                witness: str = "CENTER_REFERENCE") -> dict:
    """LA MEDICIÓN DE W4, con el cortocircuito leído del llenado: ¿cambia el ORDEN o sólo la escala?

    Se compara contra el término de W4 con cortocircuito constante sobre el mismo caso y el mismo gradiente, para que
    la diferencia sea atribuible a la única cosa que cambia.
    """
    positions = ("lower", "midpoint", "upper")
    ours = {position: vasopressor_cost(case_id, position, gain=gain, witness=witness) for position in positions}
    theirs = {position: regional_candidate.vasopressor_cost_with_regional(case_id, position, gain=gain)
              for position in positions}
    our_cost = {position: item["regional_cost_of_the_vasopressor_alone"] for position, item in ours.items()}
    their_cost = {position: item["regional_cost_of_the_vasopressor_alone"] for position, item in theirs.items()}
    core_cost = {position: item["debt_cost_of_the_vasopressor_alone"] for position, item in ours.items()}
    return {
        "case_id": case_id, "gain": gain, "witness": witness,
        "core_debt_cost": core_cost, "regional_cost_constant_shunt": their_cost,
        "regional_cost_filling_dependent": our_cost,
        "shunt_by_position": {position: ours[position]["regional_deficit_vasopressor"] for position in positions},
        "the_core_debt_is_inverted": core_cost["lower"] < core_cost["upper"],
        "the_constant_shunt_keeps_that_order": their_cost["lower"] < their_cost["upper"],
        "the_filling_dependent_shunt_reorders": our_cost["lower"] > our_cost["upper"],
        "says": ("whether reading the shunt from the filling is enough to make the vasopressor cost MORE on the "
                 "emptier tank, which is what D5 found inverted"),
        "chosen": CHOSEN, "clinically_approved": CLINICALLY_APPROVED}


def statement() -> dict:
    return {"candidate": CANDIDATE_ID, "clinically_approved": CLINICALLY_APPROVED, "edits_the_core": EDITS_THE_CORE,
            "decision_reference": DECISION_REFERENCE, "what_it_changes": WHAT_IT_CHANGES,
            "what_it_does_not_change": list(WHAT_IT_DOES_NOT_CHANGE),
            "witnesses": dict(DEFICIT_WITNESSES), "base_shunt": BASE_SHUNT, "full_enough_preload": FULL_ENOUGH,
            "chosen": CHOSEN,
            "the_question_it_answers": ("W4 asked whether the vasoconstrictor response should depend on the filling. "
                                        "This says no for the TONE -- that is receptor pharmacology -- and yes for "
                                        "the DISTRIBUTION COST of that tone, which is where the core has a hole")}
