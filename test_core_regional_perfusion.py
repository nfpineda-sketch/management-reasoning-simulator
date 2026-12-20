"""W4: la maldistribución regional de la perfusión, como candidato de desarrollo medido.

POR QUÉ, CON UN NÚMERO DELANTE. D5 dejó un hallazgo que la fisiología contradice: el vasopresor **solo** le cuesta
MENOS al paciente cuanto más hipovolémico está (11,31 de deuda en la posición baja de volumen contra 16,35 en la
alta). La clínica dice lo contrario —el vasopresor sobre un tanque vacío es más dañino, no menos— y el diagnóstico de
D5 nombró la causa: **no hay maldistribución regional**.

**LO QUE LA MEDICIÓN DICE, Y NO ES LO QUE ESPERABA EL DIAGNÓSTICO.** Construido el término y medido, la inversión
**no se cierra**: el tono que el vasopresor escribe es **1,2 en las tres posiciones de volumen**, así que la fracción
nutritiva es la misma (0,9346) en las tres y la privación regional sólo **escala** la global sin reordenarla (6,68 /
9,69 con el término apagado; 11,05 / 16,03 en el testigo central). La causa de la inversión está **aguas arriba de
cualquier término de distribución**: la respuesta vasoconstrictora es un incremento fijo, no una respuesta al llenado
sobre el que actúa. Y la mitad que el modelo ya hace bien es que ese mismo tono **compra menos presión** cuanto más
vacío el tanque (+1,7 mmHg abajo contra +4,9 arriba). Además, el núcleo **ya** tiene un costo periférico de la
vasoconstricción, por la poscarga: el relleno capilar empeora con el vasopresor (6,954 s contra 6,649 s). Lo que no
tiene es un costo de **distribución**, independiente del gasto. Eso es lo único que este término añade, y se reporta
como tal.

QUÉ AÑADE, EN FISIOLOGÍA GENERAL Y NO EN UN MECANISMO DE FAMILIA. Un solo término: la **fracción nutritiva**, la parte
del gasto cardíaco que llega a los lechos capilares que de verdad intercambian. Tiene dos entradas, las dos generales:

    REDISTRIBUCIÓN    el tono por encima del de llegada desvía flujo del lecho periférico hacia los lechos de
                      autorregulación alta. Sube la presión y, a la vez, deja al lecho periférico con menos flujo.
    CORTOCIRCUITO     una carga distributiva declarada deja pasar flujo POR DELANTE de los lechos nutritivos. El
                      gasto y la presión pueden verse bien mientras la entrega al tejido cae.

La primera es la que D5 necesita; la segunda es la que una familia distributiva (anafilaxia) necesitaría, y está aquí
porque es el **mismo** término, no otro mecanismo: una sola fracción con dos causas.

LAS CUATRO COSAS SIGUEN SIENDO CUATRO, y ahora por construcción y no por declaración:

    PRESIÓN                  `pressure_rel` del núcleo: la fracción NO la toca.
    GASTO CARDÍACO           `output_rel` del núcleo: la fracción NO lo toca.
    PERFUSIÓN PERIFÉRICA     gasto x fracción nutritiva. Es lo que el relleno capilar debería leer.
    ENTREGA A LOS ÓRGANOS    entrega x fracción nutritiva.

Antes, las dos últimas eran funciones monótonas de las dos primeras y por eso no podían separarse de ellas.

LO QUE ES Y LO QUE NO ES. Un **candidato de desarrollo** que lee lo que el núcleo ya calcula y **no edita
`clinical_core/`**: la deuda D sigue integrando la entrega GLOBAL, así que este término todavía no cambia ninguna
deuda, ningún lactato y ninguna consciencia. Lo que mide es qué pasaría, y `what_promoting_it_would_require` dice
exactamente qué haría falta para que pasara. Ninguna ganancia está elegida, ninguna está calibrada y ninguna
magnitud está aprobada.
"""
from __future__ import annotations

from types import MappingProxyType

CANDIDATE_ID = "REGIONAL_PERFUSION_CANDIDATE_V1"
CLINICALLY_APPROVED = False
EDITS_THE_CORE = False
CHOSEN = None
DECISION_REFERENCE = "encargo del 2026-12-20 (desarrollo del núcleo común), punto 4; D5 de docs/REGISTRO_DEFECTOS_D0_D7.md"

#: Lo que la fracción nutritiva separa, con el nombre que cada cosa tiene en el núcleo.
SEPARATES = MappingProxyType({
    "pressure": "clinical_core.derived: pressure_rel (output_rel x T). La fracción no lo toca.",
    "cardiac_output": "clinical_core.derived: output_rel (bomba x ritmo x precarga x poscarga). La fracción no lo toca.",
    "peripheral_perfusion": "output_rel x fracción nutritiva. Lo que el relleno capilar debería leer.",
    "organ_delivery": "delivery_rel x fracción nutritiva.",
})

#: Las ganancias de redistribución que este estudio recorre, como TESTIGOS: cuánta fracción nutritiva pierde el
#: lecho periférico por cada unidad de tono por encima del de llegada. Ninguna está elegida ni calibrada.
REDISTRIBUTION_WITNESSES = MappingProxyType({"LOW": 0.15, "CENTER_REFERENCE": 0.35, "HIGH": 0.60})
#: La carga de cortocircuito, para una familia distributiva. 0 en las dos familias migradas: ninguna la declara.
SHUNT_WITNESSES = MappingProxyType({"NONE": 0.0, "LOW": 0.10, "CENTER_REFERENCE": 0.25, "HIGH": 0.45})
#: El suelo: por mucha vasoconstricción que haya, una parte del gasto sigue llegando a algún lecho nutritivo.
NUTRITIVE_FLOOR = 0.20


class NotPartOfThisStudy(Exception):
    """Una ganancia, un testigo o un curso que este candidato no recorre. Falla cerrado."""


def fraction(tone: float, *, gain: float, shunt: float = 0.0) -> float:
    """La fracción nutritiva de un minuto: 1 en el tono de llegada y sin cortocircuito, y nunca bajo el suelo.

    `1 / (1 + gain x max(0, T - 1))` por `(1 - shunt)`. La forma es la misma que el núcleo ya usa para la poscarga
    (`afterload_sensitivity`), a propósito: no se introduce una curva nueva donde el núcleo ya tiene una. Un tono POR
    DEBAJO del de llegada no devuelve más del 100 %: la vasodilatación no mejora la distribución, la empeora por la
    otra entrada (el cortocircuito), que es como la clínica lo lee.
    """
    if not (isinstance(gain, (int, float)) and gain >= 0.0) or isinstance(gain, bool):
        raise NotPartOfThisStudy("the redistribution gain is a non-negative number")
    if not (isinstance(shunt, (int, float)) and 0.0 <= shunt < 1.0) or isinstance(shunt, bool):
        raise NotPartOfThisStudy("the shunt burden is a share in [0, 1)")
    redistributed = 1.0 / (1.0 + gain * max(0.0, float(tone) - 1.0))
    return max(NUTRITIVE_FLOOR, redistributed * (1.0 - shunt))


def regional(case_id: str, position, course: str, *, gain: float, shunt: float = 0.0,
             minutes: tuple = (0, 60, 120)) -> dict:
    """Las cuatro cantidades, minuto a minuto, sobre el MISMO curso que el núcleo ya corre."""
    import test_gi_volume_deficit as volume
    import test_gi_arrival_severity_survey as survey
    import test_gi_integral_regeneration as regen
    core, _, _, _ = survey._core()
    trajectory = core.run(volume.anchors_for(case_id, position), regen.course(case_id, course),
                          volume.HORIZON, regen.profile())
    rows = {int(row.minute): row for row in trajectory.derived()}
    out = {}
    for minute in minutes:
        row, state = rows[minute], trajectory.states[minute]
        share = fraction(state.T, gain=gain, shunt=shunt)
        out[minute] = {"tone": round(float(state.T), 4), "nutritive_fraction": round(share, 4),
                       "map": round(float(row.map), 1), "output_rel": round(float(row.output_rel), 4),
                       "delivery_rel": round(float(row.delivery_rel), 4),
                       "peripheral_perfusion": round(float(row.output_rel) * share, 4),
                       "organ_delivery": round(float(row.delivery_rel) * share, 4),
                       "crt_s": round(float(row.crt_s), 3)}
    return {"case_id": case_id, "position": position, "course": course, "gain": gain, "shunt": shunt, "minutes": out}


def _integrated_regional_deficit(case_id: str, position, course: str, *, gain: float, shunt: float = 0.0) -> float:
    """La privación REGIONAL acumulada del curso: la suma, minuto a minuto, de lo que al lecho periférico le falta.

    Es la cantidad candidata, y se dice por qué no es la deuda del núcleo: D integra la entrega GLOBAL y este término
    no la toca (no se edita `clinical_core/`). Promoverlo sería hacer que D leyera la entrega regional.
    """
    import test_gi_volume_deficit as volume
    import test_gi_arrival_severity_survey as survey
    import test_gi_integral_regeneration as regen
    core, _, _, _ = survey._core()
    trajectory = core.run(volume.anchors_for(case_id, position), regen.course(case_id, course),
                          volume.HORIZON, regen.profile())
    total = 0.0
    for row in trajectory.derived():
        state = trajectory.states[int(row.minute)]
        share = fraction(state.T, gain=gain, shunt=shunt)
        total += max(0.0, 1.0 - float(row.delivery_rel) * share)
    return total


def vasopressor_cost_with_regional(case_id: str, position, *, gain: float) -> dict:
    """D5, otra vez, con la privación regional al lado de la deuda que el núcleo integra hoy."""
    import test_gi_volume_deficit as volume
    core_cost = volume.vasopressor_cost(case_id, position)
    untreated = _integrated_regional_deficit(case_id, position, "untreated", gain=gain)
    alone = _integrated_regional_deficit(case_id, position, "vasopressor", gain=gain)
    return {**core_cost, "gain": gain,
            "regional_cost_of_the_vasopressor_alone": round(alone - untreated, 2),
            "regional_deficit_untreated": round(untreated, 2), "regional_deficit_vasopressor": round(alone, 2)}


def what_the_regional_term_does_to_the_inversion(case_id: str = "gi_bleed_57m", *, gain: float) -> dict:
    """La pregunta de W4, medida -- **y la respuesta no es la que esperaba la hipótesis**.

    La hipótesis era: con maldistribución, el vasopresor solo costaría MÁS cuanto más hipovolémico está el paciente,
    y la inversión que D5 midió se cerraría. **Es falsa, y la medición dice por qué**: el término regional es un
    MULTIPLICADOR sobre un tono que no depende del volumen, así que escala la privación sin poder cambiar su ORDEN.
    Se reporta así, con los dos números al lado, en vez de presentar el escalado como una corrección.
    """
    low = vasopressor_cost_with_regional(case_id, "lower", gain=gain)
    high = vasopressor_cost_with_regional(case_id, "upper", gain=gain)
    core_low, core_high = low["debt_cost_of_the_vasopressor_alone"], high["debt_cost_of_the_vasopressor_alone"]
    reg_low, reg_high = low["regional_cost_of_the_vasopressor_alone"], high["regional_cost_of_the_vasopressor_alone"]
    return {"case_id": case_id, "gain": gain,
            "core_debt_cost": {"lower": core_low, "upper": core_high},
            "regional_cost": {"lower": reg_low, "upper": reg_high},
            "the_core_debt_is_inverted": core_low < core_high,
            "the_regional_cost_keeps_the_same_order": (reg_low < reg_high) == (core_low < core_high),
            "the_regional_cost_only_scales": reg_low > 0.0 and reg_high > 0.0,
            "map_gain": {"lower": low["map_gain_of_the_vasopressor_alone"],
                         "upper": high["map_gain_of_the_vasopressor_alone"]},
            "says": ("the regional term scales the deprivation and cannot reorder it: the tone the vasopressor writes "
                     "is the same in every volume position, so the nutritive fraction is the same too")}


def why_the_term_cannot_fix_it(case_id: str = "gi_bleed_57m", *, gain: float, minute: int = 120) -> dict:
    """La causa, medida en vez de razonada: el tono que el vasopresor escribe NO depende del llenado.

    Ésta es la observación material de W4, y vale más que el término que la encontró. Mientras el vasopresor escriba
    el mismo tono sobre un tanque vacío y sobre uno lleno, ninguna función de ese tono puede distinguir los dos
    casos: no hay maldistribución que arregle una entrada que no varía.
    """
    rows = {position: regional(case_id, position, "vasopressor", gain=gain, minutes=(minute,))["minutes"][minute]
            for position in ("lower", "midpoint", "upper")}
    tones = {position: row["tone"] for position, row in rows.items()}
    fractions = {position: row["nutritive_fraction"] for position, row in rows.items()}
    return {"case_id": case_id, "gain": gain, "minute": minute, "tone": tones, "nutritive_fraction": fractions,
            "map": {position: row["map"] for position, row in rows.items()},
            "the_tone_is_the_same_everywhere": len(set(tones.values())) == 1,
            "so_the_fraction_is_too": len(set(fractions.values())) == 1,
            "and_the_pressure_it_buys_is_not": len({row["map"] for row in rows.values()}) == len(rows),
            "what_this_means": ("the model already gets HALF of it right -- the same tone buys less pressure on an "
                               "emptier tank -- and the other half is missing upstream of any distribution term: the "
                               "vasoconstrictor response is a fixed increment, not a response to the filling it acts on"),
            "what_would_change_the_order": ("either the tone the vasopressor writes becomes a function of the filling, "
                                            "or the deprivation is read RELATIVE to what the bed had (an absolute debt "
                                            "difference is floor-limited: the untreated low-volume course is already at "
                                            "delivery 0.26, so there is little left for the vasopressor to take)")}


def the_four_stay_distinct(case_id: str = "gi_bleed_57m", *, gain: float, minute: int = 120) -> dict:
    """Que las cuatro cantidades no se puedan deducir unas de otras, comprobado sobre un curso con vasopresor."""
    with_pressor = regional(case_id, "midpoint", "vasopressor", gain=gain, minutes=(0, minute))[  # noqa: E501
        "minutes"][minute]
    without = regional(case_id, "midpoint", "untreated", gain=gain, minutes=(0, minute))["minutes"][minute]
    return {"with_vasopressor": with_pressor, "untreated": without,
            "pressure_rises": with_pressor["map"] > without["map"],
            "peripheral_perfusion_falls": with_pressor["peripheral_perfusion"] < without["peripheral_perfusion"],
            "organ_delivery_and_pressure_move_apart":
                (with_pressor["map"] > without["map"]) != (with_pressor["organ_delivery"] > without["organ_delivery"]),
            # CORRECCIÓN de lo que esta sonda suponía: el núcleo **ya** tiene un costo periférico de la
            # vasoconstricción, por la poscarga -> gasto -> relleno capilar (6,954 s contra 6,649 s al minuto 120).
            # Lo que no tiene es un costo de DISTRIBUCIÓN, independiente del gasto: eso es lo que añade la fracción.
            "the_core_already_has_a_peripheral_cost_through_afterload": with_pressor["crt_s"] > without["crt_s"],
            "the_distribution_cost_is_on_top_of_it":
                with_pressor["peripheral_perfusion"] < with_pressor["output_rel"]}


def what_promoting_it_would_require() -> dict:
    """Qué haría falta para que esto dejara de ser una medición y pasara a ser fisiología, dicho sin adornos."""
    return {
        "a_core_amendment": ("`clinical_core/` tendría que ganar la fracción nutritiva y la integración de D tendría "
                             "que leer la entrega REGIONAL y no la global. Es una enmienda del núcleo común, con su "
                             "reversión declarada, su digesto y su certificación: no un parámetro."),
        "two_parameters_with_a_status": ("la ganancia de redistribución y la carga de cortocircuito nacerían "
                                         "PROVISIONAL / UNSET, como todo lo demás, y elegir una es decisión docente."),
        "the_capillary_refill_would_have_to_read_it": ("hoy `crt_per_output_deficit_s` lee el déficit de GASTO. Si la "
                                                       "perfusión periférica es gasto x fracción, el relleno tiene que "
                                                       "leer esa perfusión, y ese cambio toca un valor ADOPTADO del "
                                                       "motor heredado."),
        "a_distributive_family_would_test_the_other_input": ("la anafilaxia es la familia que ejercita el "
                                                            "cortocircuito; sin ella la segunda entrada queda medida "
                                                            "y no ejercitada."),
        "what_is_not_required": ("ningún mecanismo específico de familia: una sola fracción con dos causas cubre la "
                                 "vasoconstricción de la hemorragia y el cortocircuito distributivo."),
        "still_future_research_debt": ("heterogeneidad de extracción, lactato distributivo y fuga de plasma siguen "
                                       "fuera (FD-P2X-6). Esto NO los cierra."),
    }


def statement() -> dict:
    return {"candidate": CANDIDATE_ID, "clinically_approved": CLINICALLY_APPROVED, "edits_the_core": EDITS_THE_CORE,
            "chosen": CHOSEN, "decision_reference": DECISION_REFERENCE,
            "separates": dict(SEPARATES), "witnesses": {"redistribution": dict(REDISTRIBUTION_WITNESSES),
                                                        "shunt": dict(SHUNT_WITNESSES)},
            "nutritive_floor": NUTRITIVE_FLOOR,
            "what_it_does_not_change": ["la deuda D, que sigue integrando la entrega global",
                                        "el lactato y la consciencia, que leen esa deuda",
                                        "el relleno capilar, que sigue leyendo el déficit de gasto",
                                        "cualquier cosa que vea el residente"],
            "promotion": what_promoting_it_would_require()}
