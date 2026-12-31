"""Los **siete** mecanismos fisiológicos comunes, separados de verdad, y `F-1` y `F-2` resueltos como UN problema.

QUÉ PEDÍA EL ENCARGO (2026-12-22), y es lo que manda aquí: *«Resuelve F-1 y F-2 como un problema conjunto. Distingue
explícitamente: demanda metabólica, entrega de oxígeno, extracción utilizada, reserva de extracción disponible,
agotamiento de la compensación, déficit funcional efectivo y carga reversible acumulada. **Evita que utilizar una
reserva compensatoria se traduzca automáticamente en deterioro neurológico.** Compara las alternativas sobre hemorragia
digestiva, síndrome coronario agudo, embolia pulmonar, intoxicación por opioides e hipoglucemia. Puedes seleccionar
mecanismos y magnitudes provisionales para seguir desarrollando. No declares ninguna alternativa como calibración
clínica definitiva sin la revisión correspondiente. Continúa también con W4 y la maldistribución regional, protegiendo
la separación entre presión, flujo sistémico, perfusión regional y entrega de oxígeno.»*

LO QUE ESTE CICLO APORTA, EN CINCO FRASES.

1. **Las siete cantidades se separan y se CUENTAN**, con su unidad, su dueño en el núcleo y su reserva. De las siete,
   **seis** tienen dueño y **una** -- el agotamiento de la compensación -- no lo tiene en ninguna parte: se construye
   aquí y se declara **una escala nueva sobre un suceso viejo**, no una coordenada nueva, y la matriz de sucesos lo
   comprueba (`extracción utilizada` y `agotamiento` son el **mismo** suceso en los 488 minutos en que el agotamiento
   está definido, con **0** desacuerdos). Por eso **nunca se suman**.

2. **`F-1` queda resuelta en su DIRECCIÓN y con la frase del encargo convertida en una invariante medida.** La lectura
   publicada de la rampa difusiva pone carga cerebral en **120** minutos en que el paciente tiene la demanda cubierta y
   reserva de sobra -- el edema y la embolia de 33 años, 60 minutos cada uno --, que es exactamente *«utilizar una
   reserva compensatoria se traduce automáticamente en deterioro neurológico»*. La elección de este ciclo, `H2`, la
   deja en **0** sin inventar ninguna magnitud: **la extremidad difusiva agrava y nunca inicia**. Y el número publicado
   no se tira: se **re-enruta** al margen difusivo gastado, que es consecuencia del canal y no del cerebro.

3. **`F-2` no es «declarar la reserva o dejarla neutra»: las dos alternativas son EXCLUYENTES, y eso se mide.** Con la
   reserva neutra de 1,0 el canal de extracción no tiene capacidad y el agotamiento **no está definido**, pero el
   déficit, la deuda y la señal aguda están vivos y el canal del tono **puede** mover la presión (+3,64 mmHg de PAM al
   minuto 60 con la ganancia de las otras cinco familias). Con cualquier reserva por encima de **1,216754** el déficit,
   la deuda y la señal caen a **cero en los 61 minutos** y con ellos el canal del tono queda muerto. En esta familia
   **no hay ninguna reserva que deje los dos canales vivos**: la palanca no es la reserva, es la entrega de llegada
   (`D0`).

4. **La regla de composición sigue sin elegir, y ahora por una dependencia medida y no por falta de material.** La
   extremidad convectiva habla en **29** de **2700** puntos de sonda declarados, **todos** en una sola corrida y
   **sólo** bajo una de las tres reglas de reserva vasodilatadora -- la única monótona en shock --, y en **28** de esos
   29 la que manda sigue siendo la difusiva. `CHOSEN_COMPOSITION_RULE` no se puede elegir **antes** que
   `CHOSEN_RESERVE_RULE`.

5. **`W4` avanza protegiendo la separación, y el número que la protege es incómodo.** Las cuatro cantidades -- presión,
   gasto sistémico, perfusión regional y entrega de oxígeno -- siguen separadas, pero en el material certificado el
   tono sólo pasa del de llegada en **2** de las 10 corridas y la fracción nutritiva no baja de **0,9850**: el término
   regional **no añade un solo minuto de déficit** que la lectura global no tenga ya. Y los cursos con los que `W4` se
   publicó **no se pueden recalcular en este árbol** mientras la Enmienda 5 esté `CANDIDATE`, lo que se declara en vez
   de disimularse.

LO QUE ESTE MÓDULO NO HACE. No edita `clinical_core/`, el lector, `family_parser.py`, `active_order_context.py`,
`validation/`, los baselines ni ningún registro sellado; no toca ninguna concesión ni instantánea; no escribe ningún
archivo, no persiste, no llama a ninguna IA y ninguna pantalla lo importa. No amplía ninguna autoridad
(`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`), no abre la Enmienda 6 ni modifica la 5, y **nada de lo elegido aquí
está validado clínicamente ni aprobado para nada**. Las copias de perfil y de estado son **copias locales de prueba**
(`dataclasses.replace`): controles, nunca candidatos.

CADA CIFRA DE `MEASURED` SE RECALCULA EN `test_physiology_common_mechanisms.py`.
"""
from __future__ import annotations

import dataclasses
import functools
import itertools
from types import MappingProxyType

import test_physiology_decisions_analysis as pd
import test_physiology_mechanism_choices_analysis as mc

MODULE_VERSION = "P5-MECH-COMMON-1"

#: El sello que lleva **toda** magnitud y **toda** elección de este ciclo.
PROVISIONAL = mc.PROVISIONAL

CLINICALLY_APPROVED = False
FACULTY_REVIEWED = False
EDITS_THE_CORE = False
AMENDMENT_6_OPENED = False
GRANT_EDITED = False
REACHES_ANY_SCREEN = False
#: Sigue sin elegir, y `§4` mide la **dependencia** que lo impide.
CHOSEN_COMPOSITION_RULE = None
#: Ningún testigo se elige en este ciclo, ni de la rampa, ni de la Enmienda 2, ni de la redistribución.
CHOSEN_WITNESS = None
#: Y la regla de reserva vasodilatadora tampoco: es la que `§4` muestra que viene **antes**.
CHOSEN_RESERVE_RULE = None

HORIZON_MIN = pd.HORIZON_MIN


class NotPartOfThisConsolidation(Exception):
    """Una familia, una cantidad, un candidato o un testigo que este ciclo no representa. Falla cerrado."""


# == 1 · LAS SIETE CANTIDADES =======================================================================================

DEMAND = "metabolic_demand"
DELIVERY = "oxygen_delivery"
USED = "extraction_used"
AVAILABLE = "extraction_reserve_available"
EXHAUSTION = "compensation_exhaustion"
DEFICIT = "effective_functional_deficit"
REVERSIBLE_LOAD = "reversible_accumulated_load"
#: Las siete del encargo, en su orden: cada una es un eslabón del mismo recorrido y **ninguna** es otra re-leída.
SEVEN = (DEMAND, DELIVERY, USED, AVAILABLE, EXHAUSTION, DEFICIT, REVERSIBLE_LOAD)

NO_CORE_OWNER = "NO_CORE_OWNER"

#: QUÉ ES CADA UNA, EN QUÉ UNIDAD, Y QUIÉN LA LLEVA HOY EN EL NÚCLEO. La columna `owner` es lo que decide si este
#: ciclo **construye** algo o sólo lo **lee**: seis de las siete ya tienen dueño y se leen tal cual; la séptima no
#: tiene ninguno y se construye aquí, declarada como una **escala** sobre un suceso que ya existe.
SEVEN_QUANTITIES = MappingProxyType({
    DEMAND: {
        "es": "demanda metabólica",
        "unit": "índice de VO2 sobre el consumo normal de reposo",
        "owner": "clinical_core.state.AuxiliaryState.oxygen_demand, por `derived.oxygen_demand`",
        "reference": "la demanda basal del propio caso (`anchors.metabolic_demand_baseline`)",
        "means": ("cuánto oxígeno PIDE el tejido este minuto. No es entrega ni extracción: es el numerador de todo "
                  "lo demás"),
    },
    DELIVERY: {
        "es": "entrega de oxígeno",
        "unit": "índice de DO2 sobre la DO2 normal de reposo",
        "owner": "clinical_core.derived.effective_delivery sobre `_perfusion(...)[3]`",
        "reference": "la entrega de llegada del caso (índice 1 en el arribo)",
        "means": ("cuánto oxígeno LLEGA. Gasto por contenido: lo que la presión no es, porque la presión es el "
                  "gasto por el tono y el tono la empeora por la poscarga"),
    },
    USED: {
        "es": "extracción utilizada",
        "unit": "índice de extracción (1 = la normal del tejido)",
        "owner": "clinical_core.derived.oxygen_balance.required_extraction, topada en la reserva",
        "reference": "la extracción normal, índice 1",
        "means": ("la extracción que el paciente REALIZA: `min(requerida, reserva)`. Es **compensación**, no fallo, "
                  "y es la frase del encargo: utilizarla no puede traducirse en deterioro por sí sola"),
    },
    AVAILABLE: {
        "es": "reserva de extracción disponible",
        "unit": "índice de extracción que todavía queda por reclutar",
        "owner": "NO_CORE_OWNER como campo; se deriva de `profile.oxygen_extraction_reserve` menos la utilizada",
        "reference": "la capacidad del canal, `reserva - 1`",
        "means": ("el margen que le queda. Lo que un paciente pierde al compensar NO es función: es **margen**, y "
                  "perder margen es perder la capacidad de absorber el insulto siguiente"),
    },
    EXHAUSTION: {
        "es": "agotamiento de la compensación",
        "unit": "fracción adimensional [0, 1] de la capacidad del canal ya gastada",
        "owner": NO_CORE_OWNER,
        "reference": "la capacidad del canal; **no está definida** cuando la capacidad es 0",
        "means": ("cuánta de su capacidad lleva gastada: `(utilizada - 1) / (reserva - 1)`. Es la ÚNICA de las siete "
                  "sin dueño, y **no es una coordenada nueva**: es una escala sobre la extracción utilizada, con la "
                  "que comparte suceso exactamente. Por eso nunca se le suma"),
    },
    DEFICIT: {
        "es": "déficit funcional efectivo",
        "unit": "índice de VO2 que queda sin cubrir",
        "owner": "clinical_core.derived.effective_oxygen_deficit, `max(0, demanda - reserva x entrega)`",
        "reference": "cero: por debajo del cual no hay crédito",
        "means": ("la demanda que la compensación NO cubrió. Es el fallo, y es lo único de las siete que el núcleo "
                  "ya enruta al cerebro, por `acute_deficit_signal`"),
    },
    REVERSIBLE_LOAD: {
        "es": "carga reversible acumulada",
        "unit": "déficit integrado en el tiempo (la D del núcleo)",
        "owner": "clinical_core.state.CoreState.D, con su aclaramiento `debt_clearance_tau_min`",
        "reference": "la deuda de arribo del caso (`anchors.arrival_oxygen_debt`)",
        "means": ("lo que el déficit DEJÓ y todavía se puede pagar. Es reversible por construcción: el núcleo la "
                  "aclara, y por eso no es el déficit re-leído sino su integral con memoria"),
    },
})


def seven_quantities(state, anchors, profile) -> dict:
    """Las siete de un minuto, cada una en su unidad y **sin mezclarlas**. Sólo lectura, sin ninguna constante nueva."""
    from clinical_core import derived as dv

    demand = float(state.aux.oxygen_demand)
    baseline = float(anchors.metabolic_demand_baseline)
    reserve = float(profile.oxygen_extraction_reserve)
    delivery = float(dv.effective_delivery(dv._perfusion(state, anchors, profile)[3], anchors))
    required = demand / max(delivery, 1e-12)
    used = min(required, reserve)
    capacity = max(0.0, reserve - 1.0)
    available = max(0.0, reserve - max(1.0, used))
    exhaustion = (max(0.0, used - 1.0) / capacity) if capacity > 0.0 else None
    deficit = float(dv.effective_oxygen_deficit(demand, delivery, reserve))
    return {
        DEMAND: round(demand, 9),
        DELIVERY: round(delivery, 9),
        USED: round(used, 9),
        AVAILABLE: round(available, 9),
        EXHAUSTION: None if exhaustion is None else round(exhaustion, 9),
        DEFICIT: round(deficit, 9),
        REVERSIBLE_LOAD: round(float(state.D), 9),
        # El contexto que hace legibles a las siete, y que **no** es una octava cantidad: son las referencias.
        "demand_baseline": round(baseline, 9),
        "extraction_reserve": reserve,
        "extraction_capacity": round(capacity, 9),
        "required_extraction": round(required, 9),
        "arrival_debt": round(float(anchors.arrival_oxygen_debt), 9),
        # El estado del canal, con las palabras del ciclo anterior y **sin** una banda nueva.
        "compensating_with_margin": deficit == 0.0 and available > 0.0,
    }


#: Cómo se decide que una cantidad «se movió» y que «es positiva». Se declaran porque la matriz de sucesos depende de
#: ellas: `movida` es «difiere de su propia referencia» y `positiva` es «por encima de su referencia». Una cantidad
#: que nunca es positiva en ninguna corrida hace que cualquier pareja suya coincida **por vacío**, y eso NO es un
#: hallazgo de coincidencia: es un «no hay nada que leer», que se cuenta aparte.
MOVED_TOLERANCE = 1e-12
SAME_EVENT = "THE_TWO_ARE_THE_SAME_EVENT_IN_EVERY_MINUTE_WITH_SOMETHING_TO_READ"
DIFFERENT_EVENTS = "THE_TWO_ARE_DIFFERENT_EVENTS"
NOTHING_TO_READ = "NEITHER_IS_EVER_POSITIVE_SO_THE_AGREEMENT_IS_VACUOUS"


def _positive_flags(row: dict) -> dict:
    """Qué cantidades están por encima de su referencia este minuto; `None` donde la cantidad no está definida."""
    out = {}
    for name in SEVEN:
        value = row[name]
        if value is None:
            out[name] = None
            continue
        if name == DEMAND:
            out[name] = value - row["demand_baseline"] > MOVED_TOLERANCE
        elif name == DELIVERY:
            out[name] = value - 1.0 > MOVED_TOLERANCE
        elif name == USED:
            out[name] = value - 1.0 > MOVED_TOLERANCE
        elif name == AVAILABLE:
            out[name] = value - row["extraction_capacity"] > MOVED_TOLERANCE
        elif name == REVERSIBLE_LOAD:
            out[name] = value - row["arrival_debt"] > MOVED_TOLERANCE
        else:
            out[name] = value > MOVED_TOLERANCE
    return out


def _moved_flags(row: dict) -> dict:
    """Qué cantidades difieren de su propia referencia este minuto, en cualquier sentido."""
    out = {}
    for name in SEVEN:
        value = row[name]
        if value is None:
            out[name] = None
            continue
        if name == DEMAND:
            out[name] = abs(value - row["demand_baseline"]) > MOVED_TOLERANCE
        elif name in (DELIVERY, USED):
            out[name] = abs(value - 1.0) > MOVED_TOLERANCE
        elif name == AVAILABLE:
            out[name] = abs(value - row["extraction_capacity"]) > MOVED_TOLERANCE
        elif name == REVERSIBLE_LOAD:
            out[name] = abs(value - row["arrival_debt"]) > MOVED_TOLERANCE
        else:
            out[name] = abs(value) > MOVED_TOLERANCE
    return out


@functools.lru_cache(maxsize=None)
def the_seven_are_seven(minutes: int = HORIZON_MIN) -> dict:
    """Las siete, contadas en las diez corridas certificadas, con la matriz de sucesos que impide duplicarlas.

    Dos preguntas, y la segunda es la que el mandato exige: **¿cuáles se mueven siquiera?** y **¿hay dos que sean el
    mismo suceso?**. Una pareja con 0 desacuerdos es la misma cosa contada dos veces y no puede tener dos lectores;
    una pareja en la que ninguna de las dos es nunca positiva coincide **por vacío** y se declara aparte, porque
    contarla como coincidencia sería exactamente el defecto de «invariante sin nada que leer» que un ciclo anterior
    encontró.
    """
    moved = {name: 0 for name in SEVEN}
    positive = {name: 0 for name in SEVEN}
    undefined = {name: 0 for name in SEVEN}
    pairs = {pair: {"agree": 0, "disagree": 0, "either_positive": 0}
             for pair in itertools.combinations(SEVEN, 2)}
    per_run, total = {}, 0
    for family, case_id in pd._runs():
        opened = pd._trajectory(family, case_id, minutes)
        if opened is None:
            continue
        runner, trajectory = opened
        anchors, profile = runner.anchors, runner.profile
        run_moved = {name: 0 for name in SEVEN}
        run_undefined = {name: 0 for name in SEVEN}
        run_compensating = 0
        for state in trajectory.states:
            row = seven_quantities(state, anchors, profile)
            flags, moves = _positive_flags(row), _moved_flags(row)
            total += 1
            run_compensating += int(row["compensating_with_margin"])
            for name in SEVEN:
                if flags[name] is None:
                    undefined[name] += 1
                    run_undefined[name] += 1
                    continue
                if moves[name]:
                    moved[name] += 1
                    run_moved[name] += 1
                if flags[name]:
                    positive[name] += 1
            for first, second in pairs:
                if flags[first] is None or flags[second] is None:
                    continue
                cell = pairs[(first, second)]
                cell["either_positive"] += int(flags[first] or flags[second])
                if flags[first] == flags[second]:
                    cell["agree"] += 1
                else:
                    cell["disagree"] += 1
        per_run[f"{family}/{case_id}"] = {
            "moved": dict(run_moved), "undefined": dict(run_undefined),
            "quantities_exercised": sum(1 for name in SEVEN if run_moved[name] > 0),
            "compensating_with_margin": run_compensating,
            "extraction_reserve": float(profile.oxygen_extraction_reserve),
            "deficit_to_tone_gain": float(profile.deficit_to_tone_gain),
        }
    verdicts = {}
    for pair, cell in pairs.items():
        if cell["either_positive"] == 0:
            verdicts[pair] = NOTHING_TO_READ
        elif cell["disagree"] == 0:
            verdicts[pair] = SAME_EVENT
        else:
            verdicts[pair] = DIFFERENT_EVENTS
    return {
        "minutes": total,
        "moved": moved,
        "positive": positive,
        "undefined": undefined,
        "pairs": {f"{a}|{b}": dict(cell) for (a, b), cell in pairs.items()},
        "pair_verdicts": {f"{a}|{b}": verdict for (a, b), verdict in verdicts.items()},
        "same_event_pairs": tuple(sorted(f"{a}|{b}" for (a, b), v in verdicts.items() if v == SAME_EVENT)),
        "vacuous_pairs": tuple(sorted(f"{a}|{b}" for (a, b), v in verdicts.items() if v == NOTHING_TO_READ)),
        "quantities_that_never_move": tuple(sorted(name for name in SEVEN if moved[name] == 0)),
        "quantities_without_a_core_owner": tuple(sorted(
            name for name in SEVEN if SEVEN_QUANTITIES[name]["owner"] == NO_CORE_OWNER)),
        "per_run": per_run,
        "compensating_with_margin": sum(row["compensating_with_margin"] for row in per_run.values()),
    }


# == 2 · UNA COORDENADA CON DOS LECTORES, MEDIDA ====================================================================

TWO_READERS = "THE_SAME_COORDINATE_IS_READ_TWICE_WITH_TWO_DIFFERENT_NUMBERS"
ONE_READER = "THE_COORDINATE_HAS_ONE_READER"


@functools.lru_cache(maxsize=None)
def the_required_extraction_has_two_readers(minutes: int = HORIZON_MIN) -> dict:
    """La «extracción requerida» del balance del núcleo y la de la rampa **no son el mismo número**, y se mide.

    No es un defecto escondido: la rampa divide la saturación FUERA de la capacidad convectiva para volver a ponerla
    en el eje arterial, mientras que el balance de oxígeno la deja dentro de la entrega. Las dos cosas son
    defendibles; lo que no es defendible es que **se llamen igual**. Se mide cuántos minutos difieren, en qué
    dirección, cuánto, y -- lo que de verdad importa -- si alguna vez discrepan al cruzar la reserva, que es el
    umbral del que cuelga la partición del ciclo anterior.
    """
    from clinical_core import derived as dv
    import test_core_cerebral_oxygen as cer

    per_case = {}
    totals = {"minutes": 0, "differ": 0, "ramp_over_core": 0, "core_over_ramp": 0, "threshold_disagreements": 0}
    worst = 0.0
    for family, case_id in pd._runs():
        opened = pd._trajectory(family, case_id, minutes)
        if opened is None:
            continue
        runner, trajectory = opened
        anchors, profile = runner.anchors, runner.profile
        reserve = float(profile.oxygen_extraction_reserve)
        row = {"minutes": 0, "differ": 0, "largest_gap": 0.0, "threshold_disagreements": 0}
        for state in trajectory.states:
            demand = float(state.aux.oxygen_demand)
            delivery = float(dv.effective_delivery(dv._perfusion(state, anchors, profile)[3], anchors))
            core_required = demand / max(delivery, 1e-12)
            now = cer.end_capillary_saturation(state, anchors, profile, av_witness="CENTER_REFERENCE")
            capacity = float(now["convective_capacity"])
            ramp_required = demand / capacity if capacity > 0.0 else float("inf")
            gap = ramp_required - core_required
            row["minutes"] += 1
            totals["minutes"] += 1
            if abs(gap) > MOVED_TOLERANCE:
                row["differ"] += 1
                totals["differ"] += 1
                totals["ramp_over_core" if gap > 0 else "core_over_ramp"] += 1
            row["largest_gap"] = max(row["largest_gap"], abs(gap))
            if (ramp_required > reserve) != (core_required > reserve):
                row["threshold_disagreements"] += 1
                totals["threshold_disagreements"] += 1
        row["largest_gap"] = round(row["largest_gap"], 9)
        worst = max(worst, row["largest_gap"])
        per_case[f"{family}/{case_id}"] = row
    return {
        "per_case": per_case,
        "totals": totals,
        "largest_gap": round(worst, 9),
        "why_they_differ": ("la rampa divide la saturación fuera de la capacidad convectiva para volver a ponerla en "
                           "el eje arterial; el balance de oxígeno la deja dentro de la entrega"),
        "the_partition_verdict_survives": totals["threshold_disagreements"] == 0,
        "verdict": TWO_READERS if totals["differ"] > 0 else ONE_READER,
    }


# == 3 · `F-1`: QUE COMPENSAR NO SEA DETERIORARSE ===================================================================

#: LOS CUATRO CANDIDATOS DE `F-1`, como transformaciones de la MISMA aritmética publicada. Ninguno añade una
#: constante; `H1` mueve la cota normal de la rampa y `H2` la condiciona, que es lo único que los distingue.
H0_AS_CHOSEN = "H0_THE_RAMP_READS_THE_PERFORMED_EXTRACTION_AGAINST_THE_PATIENT_BASELINE"
H1_COMPENSATED_FLOOR = "H1_THE_NORMAL_BOUND_MOVES_TO_THE_FLOOR_FULL_COMPENSATION_WOULD_REACH"
H2_AGGRAVATES_NEVER_INITIATES = "H2_THE_DIFFUSIVE_LIMB_AGGRAVATES_AND_NEVER_INITIATES"
H3_EXHAUSTION_IS_THE_BURDEN = "H3_SPENDING_THE_MARGIN_IS_ITSELF_THE_BURDEN"
F1_CANDIDATES = (H0_AS_CHOSEN, H1_COMPENSATED_FLOOR, H2_AGGRAVATES_NEVER_INITIATES, H3_EXHAUSTION_IS_THE_BURDEN)

#: **LA ELECCIÓN DE `F-1`.** Provisional, experimental, sin autoridad y sin validación clínica.
CHOSEN_F1_ROUTING = H2_AGGRAVATES_NEVER_INITIATES
#: Y la mitad que la hace barata: el número publicado **no se tira**, cambia de destino.
CHOSEN_MARGIN_ROUTING = "THE_PUBLISHED_RAMP_READING_BECOMES_THE_SPENT_DIFFUSIVE_MARGIN_AND_NEVER_REACHES_THE_BRAIN"

#: El candidato que existe para **fallar** la invariante: sin él, un 0 no significaría nada.
F1_NEGATIVE_CONTROL = H3_EXHAUSTION_IS_THE_BURDEN

F1_GROUNDING = MappingProxyType({
    "status": PROVISIONAL,
    "the_sentence_of_the_commission": ("utilizar una reserva compensatoria no puede traducirse automáticamente en "
                                       "deterioro neurológico: extraer al límite es compensación, no fallo"),
    "what_the_ramp_truly_reads": ("la PO2 al final del capilar, que baja de verdad con la extracción que el tejido "
                                  "realiza. Eso no se discute y no se cambia"),
    "why_that_is_not_a_cerebral_burden": ("si el consumo está cubierto -- y «cubierto» es exactamente "
                                          "`effective_oxygen_deficit == 0`, por la definición del propio núcleo -- "
                                          "entonces ese gradiente SÍ abasteció al tejido. Lo que cayó no es la "
                                          "función: es el MARGEN"),
    "where_the_margin_goes_instead": ("al margen difusivo gastado, que es consecuencia del canal de extracción y "
                                      "predice fragilidad ante el insulto siguiente, no deterioro de ahora"),
    "what_the_diffusive_limb_keeps": ("agravar: una vez que el consumo NO está cubierto, el gradiente de extremo "
                                      "capilar dice cuánto peor es ese mismo déficit, y eso es información que el "
                                      "déficit solo no lleva"),
    "why_it_is_not_circular": ("el déficit se calcula de cantidades CONVECTIVAS (demanda contra reserva por entrega) "
                               "y la rampa de una PO2; el déficit entra como condición y nunca como magnitud, de "
                               "modo que las dos nunca se suman ni se multiplican"),
    "what_it_does_not_decide": ("la MAGNITUD de la rampa en el tramo de extracción máxima sigue sin ancla clínica: "
                               "`H2` no la inventa, sólo deja de aplicarla a quien compensa"),
})

F1_DISCARDED = MappingProxyType({
    H0_AS_CHOSEN: {
        "what_it_says": "cualquier extracción por encima de la normal cierra el gradiente difusivo",
        "why_discarded": ("pone carga cerebral sobre un paciente con la demanda cubierta y reserva de sobra, que es "
                          "literalmente lo que el encargo manda evitar"),
        "measured": "120 de los 366 minutos de compensación con margen, en el edema y en la embolia de 33 años",
    },
    H1_COMPENSATED_FLOOR: {
        "what_it_says": ("la cota normal es la PO2 que el paciente tendría usando TODA su reserva: compensar sale "
                          "gratis y sólo cuenta lo que queda por debajo"),
        "why_discarded": ("no es representable: con una reserva de 2,5 y una diferencia AV de 25 puntos el suelo "
                          "cae por debajo del límite severo publicado en cuanto la saturación de llegada baja de "
                          "~96, y la propia función del núcleo falla cerrado. Salvarla exigiría mover el límite "
                          "severo, que es elegir una magnitud"),
        "measured": "no representable en 488 de los 610 minutos: 8 de las 10 corridas, enteras",
    },
    H3_EXHAUSTION_IS_THE_BURDEN: {
        "what_it_says": "gastar el margen ES la carga cerebral: la fracción de reserva gastada entra directa",
        "why_discarded": ("es el **control negativo**: existe para que la invariante tenga algo que fallar. "
                          "Afirmaría que un paciente que compensa bien está deteriorado por compensar bien"),
        "measured": "burda exactamente los mismos 120 minutos de compensación con margen que la lectura publicada",
    },
})

THE_INVARIANT = "USING_A_COMPENSATORY_RESERVE_IS_NOT_A_NEUROLOGICAL_INSULT"
THE_INVARIANT_FAILS = "A_COMPENSATING_PATIENT_WITH_MARGIN_LEFT_CARRIES_CEREBRAL_BURDEN"


def f1_readings(state, anchors, profile, *, av_witness: str = "CENTER_REFERENCE",
                critical_witness: str = "CENTER_REFERENCE") -> dict:
    """Los cuatro candidatos en un minuto, con la **misma** aritmética de la rampa publicada.

    `H0` reproduce exactamente la lectura elegida del ciclo anterior (`K1`), y una prueba lo comprueba contra ella:
    sin ese control interno, ninguna de las otras tres significaría nada.
    """
    from clinical_core import derived as dv, encephalopathy as en
    import test_core_cerebral_oxygen as cer

    if av_witness not in mc.RAMP_WITNESS_AXES or critical_witness not in mc.RAMP_WITNESS_AXES:
        raise NotPartOfThisConsolidation(f"los testigos de la rampa son {list(mc.RAMP_WITNESS_AXES)}")
    normal_av = float(cer.NORMAL_AV_SATURATION_DIFFERENCE_WITNESSES[av_witness])
    severe = float(cer.CRITICAL_CAPILLARY_PO2_WITNESSES[critical_witness])
    now = cer.end_capillary_saturation(state, anchors, profile, av_witness=av_witness)
    arterial = float(now["arterial_saturation"])
    capacity = float(now["convective_capacity"])
    demand = float(now["demand_index"])
    ramp_required = demand / capacity if capacity > 0.0 else float("inf")
    reserve = float(profile.oxygen_extraction_reserve)
    ramp_used = min(ramp_required, reserve)
    baseline_bound = dv.pao2_from_oxygen_saturation(max(0.0, float(anchors.spo2) - normal_av))
    floor_saturation = max(0.0, float(anchors.spo2) - normal_av * reserve)
    floor_bound = dv.pao2_from_oxygen_saturation(floor_saturation)

    def read(points: float, normal_bound: float):
        if not severe < normal_bound:
            return None
        end = max(0.0, arterial - min(100.0, points))
        return round(float(en.ramp(dv.pao2_from_oxygen_saturation(end),
                                   en.SignalMapping(normal_bound, severe), en.LOW)), 9)

    channel = seven_quantities(state, anchors, profile)
    published = read(normal_av * ramp_used, baseline_bound)
    return {
        H0_AS_CHOSEN: published,
        H1_COMPENSATED_FLOOR: read(normal_av * ramp_used, floor_bound),
        H2_AGGRAVATES_NEVER_INITIATES: (None if published is None
                                        else (published if channel[DEFICIT] > 0.0 else 0.0)),
        H3_EXHAUSTION_IS_THE_BURDEN: channel[EXHAUSTION],
        "spent_diffusive_margin": published,
        "h1_representable": severe < floor_bound,
        "compensating_with_margin": channel["compensating_with_margin"],
        "effective_functional_deficit": channel[DEFICIT],
        "extraction_reserve_available": channel[AVAILABLE],
        "ramp_required_extraction": round(ramp_required, 9),
        "ramp_performed_extraction": round(ramp_used, 9),
    }


@functools.lru_cache(maxsize=None)
def compensation_is_not_deterioration(minutes: int = HORIZON_MIN) -> dict:
    """El censo que convierte la frase del encargo en un número, candidato a candidato.

    Un minuto cuenta como **compensación con margen** cuando el déficit funcional efectivo es 0 y queda reserva por
    reclutar: el paciente está cubriendo su demanda y todavía puede más. Que un candidato ponga carga cerebral en uno
    de esos minutos es la violación, y se cuenta.
    """
    per_case = {}
    totals = {"minutes": 0, "compensating_with_margin": 0, "h1_unrepresentable": 0}
    burdened = {name: 0 for name in F1_CANDIDATES}
    largest = {name: 0.0 for name in F1_CANDIDATES}
    for family, case_id in pd._runs():
        opened = pd._trajectory(family, case_id, minutes)
        if opened is None:
            continue
        runner, trajectory = opened
        anchors, profile = runner.anchors, runner.profile
        row = {"minutes": 0, "compensating_with_margin": 0, "h1_unrepresentable": 0,
               "burdened_while_compensating": {name: 0 for name in F1_CANDIDATES},
               "largest": {name: 0.0 for name in F1_CANDIDATES}}
        for state in trajectory.states:
            reading = f1_readings(state, anchors, profile)
            row["minutes"] += 1
            totals["minutes"] += 1
            if not reading["h1_representable"]:
                row["h1_unrepresentable"] += 1
                totals["h1_unrepresentable"] += 1
            for name in F1_CANDIDATES:
                value = reading[name]
                if value is None:
                    continue
                row["largest"][name] = max(row["largest"][name], value)
                largest[name] = max(largest[name], value)
            if reading["compensating_with_margin"]:
                row["compensating_with_margin"] += 1
                totals["compensating_with_margin"] += 1
                for name in F1_CANDIDATES:
                    value = reading[name]
                    if value is not None and value > 0.0:
                        row["burdened_while_compensating"][name] += 1
                        burdened[name] += 1
        row["largest"] = {name: round(value, 9) for name, value in row["largest"].items()}
        per_case[f"{family}/{case_id}"] = row
    return {
        "per_case": per_case,
        "totals": totals,
        "burdened_while_compensating": burdened,
        "largest_reading": {name: round(value, 9) for name, value in largest.items()},
        "candidates_that_hold_the_invariant": tuple(sorted(name for name in F1_CANDIDATES if burdened[name] == 0)),
        "candidates_that_break_it": tuple(sorted(name for name in F1_CANDIDATES if burdened[name] > 0)),
        "chosen": CHOSEN_F1_ROUTING,
        "chosen_holds": burdened[CHOSEN_F1_ROUTING] == 0,
        "negative_control_breaks_it": burdened[F1_NEGATIVE_CONTROL] > 0,
        "verdict": THE_INVARIANT if burdened[CHOSEN_F1_ROUTING] == 0 else THE_INVARIANT_FAILS,
    }


@functools.lru_cache(maxsize=None)
def f1_sensitivity(minutes: int = HORIZON_MIN) -> dict:
    """¿La elección de `F-1` depende del testigo? Los nueve cruces de la rampa, con el veredicto en cada uno.

    La pregunta no es cuánta carga pone cada candidato, sino **cuáles sostienen la invariante**. Si el conjunto es el
    mismo en los nueve cruces, la elección no es un artefacto del testigo.
    """
    verdicts, crosses = {}, {}
    for av in mc.RAMP_WITNESS_AXES:
        for critical in mc.RAMP_WITNESS_AXES:
            burdened = {name: 0 for name in F1_CANDIDATES}
            unrepresentable = 0
            for family, case_id in pd._runs():
                opened = pd._trajectory(family, case_id, minutes)
                if opened is None:
                    continue
                runner, trajectory = opened
                for state in trajectory.states:
                    reading = f1_readings(state, runner.anchors, runner.profile,
                                          av_witness=av, critical_witness=critical)
                    unrepresentable += int(not reading["h1_representable"])
                    if not reading["compensating_with_margin"]:
                        continue
                    for name in F1_CANDIDATES:
                        value = reading[name]
                        if value is not None and value > 0.0:
                            burdened[name] += 1
            label = f"av={av}|critical={critical}"
            holding = tuple(sorted(name for name in F1_CANDIDATES if burdened[name] == 0))
            crosses[label] = {"burdened_while_compensating": dict(burdened),
                              "h1_unrepresentable": unrepresentable, "holding": holding}
            verdicts[label] = holding
    distinct = {verdict for verdict in verdicts.values()}
    return {
        "witness_crosses": crosses,
        "verdicts": verdicts,
        "distinct_verdicts": tuple(sorted(distinct, key=lambda item: (len(item), item))),
        "verdict_is_the_same_in_every_cross": len(distinct) == 1,
        "says": mc.THE_CHOICE_IS_ROBUST if len(distinct) == 1 else mc.THE_CHOICE_IS_A_WITNESS_ARTEFACT,
        "chosen_witness": CHOSEN_WITNESS,
    }


#: El control de **discriminación** de `F-1`: una cantidad común que ninguno de los cuatro candidatos lee. Si la
#: moviera, el censo no estaría midiendo lo que dice.
F1_DISCRIMINATION_CONTROL = "glucose"


@functools.lru_cache(maxsize=None)
def f1_discrimination(minutes: int = HORIZON_MIN) -> dict:
    """Mover la glucemia sobre **copias locales de prueba** no puede mover ninguno de los cuatro candidatos."""
    moved = {name: 0 for name in F1_CANDIDATES}
    probed = 0
    for family, case_id in pd._runs():
        opened = pd._trajectory(family, case_id, minutes)
        if opened is None:
            continue
        runner, trajectory = opened
        anchors, profile = runner.anchors, runner.profile
        for state in trajectory.states:
            base = f1_readings(state, anchors, profile)
            probe = f1_readings(dataclasses.replace(state, glucose=float(state.glucose) - 40.0), anchors, profile)
            probed += 1
            for name in F1_CANDIDATES:
                if base[name] != probe[name]:
                    moved[name] += 1
    return {"probe": F1_DISCRIMINATION_CONTROL, "minutes_probed": probed, "moved": moved,
            "nothing_moves": all(value == 0 for value in moved.values())}


# == 4 · LA REGLA DE COMPOSICIÓN: la dependencia que la bloquea, medida ==============================================

THE_COMPOSITION_DEPENDS = ("THE_COMPOSITION_RULE_CANNOT_BE_CHOSEN_BEFORE_THE_VASODILATORY_RESERVE_RULE: "
                           "la extremidad convectiva sólo habla bajo una de las tres reglas de reserva")
THE_CONVECTIVE_LIMB_IS_MUTE = "THE_CONVECTIVE_LIMB_IS_MUTE_IN_EVERY_PROBE_POINT"

#: Los estados sobre los que se sondea, declarados de antemano: el arribo, el punto medio y el último minuto de cada
#: corrida. No se eligen por su resultado.
PROBE_STATES = ("arrival", "midpoint", "last")


@functools.lru_cache(maxsize=None)
def when_the_convective_limb_speaks(minutes: int = HORIZON_MIN) -> dict:
    """¿Puede hablar la extremidad convectiva? Las tres reglas de reserva x los tres testigos de la Enmienda 2.

    `TD-340` dejó dicho que la extremidad convectiva está muda en las diez corridas y que por eso las tres reglas de
    composición no se pueden comparar. Aquí se pregunta si la mudez es del **material** o de la **regla**, y se
    responde recorriendo la sonda de desaturación ya publicada en tres estados de cada corrida.
    """
    from clinical_core import systemic_consciousness as sc
    import test_core_cerebral_oxygen as cer

    points, positives = 0, []
    lowest, lowest_at = 9.0, None
    for rule in cer.VASODILATORY_RESERVE_RULES:
        for amendment_witness in ("LOW", "CENTER_REFERENCE", "HIGH"):
            amendment = sc.WITNESSES[amendment_witness]
            for family, case_id in pd._runs():
                opened = pd._trajectory(family, case_id, minutes)
                if opened is None:
                    continue
                runner, trajectory = opened
                anchors, profile = runner.anchors, runner.profile
                states = (trajectory.states[0], trajectory.states[len(trajectory.states) // 2],
                          trajectory.states[-1])
                for label, state in zip(PROBE_STATES, states):
                    channel = seven_quantities(state, anchors, profile)
                    for saturation in cer.DESATURATION_PROBE:
                        availability = float(cer.cerebral_availability_at_saturation(
                            state, anchors, profile, saturation, reserve_rule=rule))
                        convective = float(sc.delivery_failure(availability, amendment))
                        points += 1
                        if availability < lowest:
                            lowest, lowest_at = availability, (rule, amendment_witness, f"{family}/{case_id}",
                                                               label, saturation)
                        if convective <= 0.0:
                            continue
                        diffusive = float(cer.diffusive_shortfall_end_capillary(
                            state, anchors, profile, saturation=saturation)["diffusive_shortfall"])
                        chosen = diffusive if channel[DEFICIT] > 0.0 else 0.0
                        positives.append({
                            "reserve_rule": rule, "amendment_witness": amendment_witness,
                            "run": f"{family}/{case_id}", "state": label, "saturation": saturation,
                            "cerebral_availability": round(availability, 6),
                            "convective": round(convective, 6), "diffusive_as_published": round(diffusive, 6),
                            "diffusive_under_the_chosen_routing": round(chosen, 6),
                            "effective_functional_deficit": channel[DEFICIT],
                        })
    set_by_diffusive = sum(1 for row in positives if row["diffusive_under_the_chosen_routing"] > row["convective"])
    set_by_convective = sum(1 for row in positives
                            if row["convective"] > row["diffusive_under_the_chosen_routing"])
    ties = len(positives) - set_by_diffusive - set_by_convective
    return {
        "probe_points": points,
        "convective_positive": len(positives),
        "positives": tuple(positives),
        "runs_where_it_speaks": tuple(sorted({row["run"] for row in positives})),
        "reserve_rules_where_it_speaks": tuple(sorted({row["reserve_rule"] for row in positives})),
        "lowest_cerebral_availability": round(lowest, 6),
        "lowest_at": lowest_at,
        "worst_of_both_set_by_diffusive": set_by_diffusive,
        "worst_of_both_set_by_convective": set_by_convective,
        "worst_of_both_ties": ties,
        "both_required_positive": sum(1 for row in positives
                                      if min(row["convective"], row["diffusive_under_the_chosen_routing"]) > 0.0),
        "chosen_composition_rule": CHOSEN_COMPOSITION_RULE,
        "chosen_reserve_rule": CHOSEN_RESERVE_RULE,
        "verdict": THE_COMPOSITION_DEPENDS if positives else THE_CONVECTIVE_LIMB_IS_MUTE,
    }


# == 5 · `F-2`: la reserva de GI y la ganancia del tono, como UN solo par ============================================

GI_FAMILY = "gi_bleed"
#: La escalera de reserva, declarada de antemano: el neutro de hoy, el punto justo por encima de la extracción
#: requerida máxima, y la de las otras cinco familias. No se elige ninguna.
GI_RESERVE_PROBE = (1.0, 1.25, 1.5, 2.5)
#: Las dos ganancias de tono: la de la familia de GI (0,0) y la de las otras cinco (0,5). Tampoco se elige ninguna.
GI_TONE_GAIN_PROBE = (0.0, 0.5)

THE_TWO_CHANNELS_ARE_EXCLUSIVE = ("THE_EXTRACTION_RESERVE_AND_THE_TONE_CHANNEL_CANNOT_BOTH_BE_LIVE_IN_THIS_FAMILY: "
                                  "cualquier reserva que dé margen de extracción apaga la señal que mueve el tono")
THE_TWO_CHANNELS_CAN_COEXIST = "A_RESERVE_EXISTS_THAT_LEAVES_BOTH_CHANNELS_LIVE"

#: La elección **provisional** de `F-2`, que es una elección de orden y no de valor: hasta que la severidad de llegada
#: (`D0`) esté decidida, la reserva de GI **no se declara**, porque declararla apaga tres lectores.
CHOSEN_GI_RESERVE = None
CHOSEN_GI_TONE_GAIN = None
F2_ORDER = ("THE_ARRIVAL_SEVERITY_COMES_BEFORE_THE_EXTRACTION_RESERVE: declarar la reserva sin tocar la entrega de "
            "llegada no reparte la compensación, la APAGA")


@functools.lru_cache(maxsize=None)
def the_gi_reserve_and_the_tone_gain(minutes: int = HORIZON_MIN) -> dict:
    """`F-2`, medida como el par que es: la reserva de extracción **y** la ganancia de tono, sobre copias de prueba.

    Las copias son `dataclasses.replace` sobre el perfil de la familia, y una prueba comprueba después que los seis
    perfiles publicados siguen idénticos campo a campo. Lo que se mide en cada celda: si el canal de extracción tiene
    capacidad, si el agotamiento está siquiera definido, si queda déficit, si el tono se mueve y qué le pasa a la PAM.
    """
    from clinical_core import derived as dv, integration
    import test_mechanism_matrix_analysis as mm

    grid, cases = {}, {}
    for case_id in ("gi_bleed_57m", "gi_bleed_72f"):
        runner = mm._open(GI_FAMILY, case_id)
        if runner is None:
            continue
        anchors = runner.anchors
        rows = {}
        for reserve in GI_RESERVE_PROBE:
            for gain in GI_TONE_GAIN_PROBE:
                profile = dataclasses.replace(runner.profile, oxygen_extraction_reserve=reserve,
                                              deficit_to_tone_gain=gain)
                trajectory = integration.run(anchors, runner.contributors(), minutes, profile)
                last = trajectory.states[-1]
                channel = seven_quantities(last, anchors, profile)
                reading = dv.derive(last, anchors, profile)
                deficit_minutes = 0
                tone_minutes = 0
                exhaustion_defined = 0
                for state in trajectory.states:
                    row = seven_quantities(state, anchors, profile)
                    deficit_minutes += int(row[DEFICIT] > 0.0)
                    tone_minutes += int(float(state.T) > 1.0)
                    exhaustion_defined += int(row[EXHAUSTION] is not None)
                rows[f"reserve={reserve}|gain={gain}"] = {
                    "extraction_capacity": channel["extraction_capacity"],
                    "exhaustion_defined_minutes": exhaustion_defined,
                    "exhaustion_at_the_last_minute": channel[EXHAUSTION],
                    "deficit_minutes": deficit_minutes,
                    "deficit_at_the_last_minute": channel[DEFICIT],
                    "reversible_load_at_the_last_minute": channel[REVERSIBLE_LOAD],
                    "tone_minutes_above_arrival": tone_minutes,
                    "tone_at_the_last_minute": round(float(last.T), 9),
                    "map_at_the_last_minute": round(float(reading.map), 4),
                    "extraction_channel_live": channel["extraction_capacity"] > 0.0,
                    "tone_channel_live": tone_minutes > 0,
                }
        cases[case_id] = rows
        grid[case_id] = {
            "published_reserve": float(runner.profile.oxygen_extraction_reserve),
            "published_tone_gain": float(runner.profile.deficit_to_tone_gain),
            "required_extraction_ceiling": max(
                seven_quantities(state, anchors, runner.profile)["required_extraction"]
                for state in integration.run(anchors, runner.contributors(), minutes, runner.profile).states),
        }
    both_live = tuple(sorted(
        f"{case_id}|{cell}" for case_id, rows in cases.items() for cell, row in rows.items()
        if row["extraction_channel_live"] and row["tone_channel_live"]))
    return {
        "per_case": grid,
        "grid": cases,
        "cells_where_both_channels_are_live": both_live,
        "chosen_reserve": CHOSEN_GI_RESERVE,
        "chosen_tone_gain": CHOSEN_GI_TONE_GAIN,
        "order": F2_ORDER,
        "verdict": THE_TWO_CHANNELS_ARE_EXCLUSIVE if not both_live else THE_TWO_CHANNELS_CAN_COEXIST,
    }


#: **LA SELECCIÓN PROVISIONAL DE DESARROLLO QUE EL ENCARGO AUTORIZA**, y lo que no es. El encargo permite
#: «seleccionar mecanismos y magnitudes provisionales para seguir desarrollando»; la rejilla de arriba dice que
#: **ninguna reserva** deja vivos los dos canales, así que elegir una reserva sería elegir qué lector apagar. Lo que
#: **sí** se puede seleccionar sin apagar nada y **sin inventar un número** es la otra mitad del par: dejar la reserva
#: donde está y darle a esta familia la ganancia de déficit a tono que **las otras cinco ya llevan**. No resuelve
#: `F-2` -- el canal de extracción sigue muerto y el agotamiento sigue indefinido -- y tiene un costo medido.
#: No es un cambio de perfil, nada ejecutable lo lee y no está aprobado para nada.
GI_TONE_PAIRING = "GI_TONE_CHANNEL_DEVELOPMENT_PAIRING_V1_CANDIDATE"
GI_TONE_PAIRING_RESERVE = 1.0
GI_TONE_PAIRING_GAIN = 0.5
GI_TONE_PAIRING_GROUNDING = MappingProxyType({
    "status": PROVISIONAL,
    "what_it_is": ("dejar la reserva de extracción donde está (el neutro de 1,0) y darle a esta familia la ganancia "
                   "de déficit a tono de las otras cinco (0,5)"),
    "why_no_new_number": ("0,5 es el valor que los otros cinco perfiles publicados ya llevan: no se elige una "
                          "magnitud, se deja de ser la excepción"),
    "what_it_turns_on": ("el canal del tono, que hoy está muerto por la ganancia y no por la señal: con la reserva "
                         "neutra la señal aguda SÍ es positiva, así que el tono tiene de qué tirar"),
    "what_it_does_not_resolve": ("`F-2`. El canal de extracción sigue sin capacidad y el agotamiento de la "
                                 "compensación sigue sin estar definido en los 61 minutos"),
    "what_it_costs": ("el déficit y la deuda empeoran -- es la poscarga llevándose salida -- y el relleno capilar "
                      "también. Son consecuencias del mecanismo, no efectos secundarios de la elección"),
    "what_nothing_reads_it": "no es un cambio de perfil; vive en copias locales de prueba y ninguna capa lo lee",
})
#: Los minutos en que se informa la consecuencia, declarados de antemano.
GI_PAIRING_MINUTES = (0, 30, 60)


@functools.lru_cache(maxsize=None)
def the_tone_pairing_consequence(minutes: int = HORIZON_MIN) -> dict:
    """La consecuencia completa del par provisional, en los dos casos y sobre el paciente entero.

    No se informa sólo la presión: proponer un par sin decir qué le hace a la frecuencia, al relleno, al lactato y a
    la deuda sería pedir una magnitud aislada, que es lo que el encargo prohíbe.
    """
    from clinical_core import derived as dv, integration
    import test_mechanism_matrix_analysis as mm

    out = {}
    for case_id in ("gi_bleed_57m", "gi_bleed_72f"):
        runner = mm._open(GI_FAMILY, case_id)
        if runner is None:
            continue
        anchors = runner.anchors
        courses = {}
        for label, gain in (("published", GI_TONE_PAIRING_RESERVE and float(runner.profile.deficit_to_tone_gain)),
                            ("pairing", GI_TONE_PAIRING_GAIN)):
            profile = dataclasses.replace(runner.profile, oxygen_extraction_reserve=GI_TONE_PAIRING_RESERVE,
                                          deficit_to_tone_gain=gain)
            trajectory = integration.run(anchors, runner.contributors(), minutes, profile)
            derived = {int(row.minute): row for row in trajectory.derived()}
            rows = {}
            for minute in GI_PAIRING_MINUTES:
                reading, state = derived[minute], trajectory.states[minute]
                quantities = seven_quantities(state, anchors, profile)
                rows[minute] = {
                    "sbp": int(round(float(reading.sbp))), "dbp": int(round(float(reading.dbp))),
                    "map": round(float(reading.map), 4),
                    "heart_rate": round(float(reading.pulse_rate_bpm), 4),
                    "respiratory_rate": round(float(reading.respiratory_rate), 4),
                    "spo2": round(float(reading.spo2), 4), "crt_s": round(float(reading.crt_s), 4),
                    "lactate": round(float(reading.lactate), 4),
                    "consciousness_level": int(reading.consciousness_level),
                    "tone": round(float(state.T), 9),
                    "effective_functional_deficit": quantities[DEFICIT],
                    "reversible_accumulated_load": quantities[REVERSIBLE_LOAD],
                    "compensation_exhaustion": quantities[EXHAUSTION],
                }
            courses[label] = {"deficit_to_tone_gain": float(gain), "minutes": rows}
        last = GI_PAIRING_MINUTES[-1]
        published, pairing = courses["published"]["minutes"][last], courses["pairing"]["minutes"][last]
        out[case_id] = {
            "courses": courses,
            "map_gain_mmhg": round(pairing["map"] - published["map"], 4),
            "heart_rate_change_bpm": round(pairing["heart_rate"] - published["heart_rate"], 4),
            "crt_change_s": round(pairing["crt_s"] - published["crt_s"], 4),
            "lactate_change": round(pairing["lactate"] - published["lactate"], 4),
            "deficit_change": round(pairing["effective_functional_deficit"]
                                    - published["effective_functional_deficit"], 9),
            "reversible_load_change": round(pairing["reversible_accumulated_load"]
                                            - published["reversible_accumulated_load"], 9),
            "consciousness_level_changes": pairing["consciousness_level"] != published["consciousness_level"],
            "exhaustion_still_undefined": pairing["compensation_exhaustion"] is None,
        }
    return {
        "pairing": GI_TONE_PAIRING,
        "status": PROVISIONAL,
        "grounding": GI_TONE_PAIRING_GROUNDING,
        "per_case": out,
        "the_pressure_improves_in_both": all(row["map_gain_mmhg"] > 0.0 for row in out.values()),
        "the_deficit_worsens_in_both": all(row["deficit_change"] > 0.0 for row in out.values()),
        "the_heart_rate_falls_in_both": all(row["heart_rate_change_bpm"] < 0.0 for row in out.values()),
        "the_extraction_channel_stays_dead": all(row["exhaustion_still_undefined"] for row in out.values()),
        "no_new_number": GI_TONE_PAIRING_GAIN == 0.5,
        "nothing_reads_it": True,
    }


@functools.lru_cache(maxsize=None)
def what_the_arrival_delivery_would_have_to_be(minutes: int = HORIZON_MIN) -> dict:
    """La palanca que `F-2` señala y no es la reserva: con una reserva `r`, el déficit exige una entrega bajo `1 / r`.

    No se elige ninguna entrega de llegada: se **calcula** cuál haría falta para que la familia con autoridad viva
    pudiera a la vez compensar con margen y conservar un déficit residual, que es el cuadro que las otras cinco
    familias sí tienen. Es la frontera con `D0`, dicha en números.
    """
    from clinical_core import integration
    import test_mechanism_matrix_analysis as mm

    out = {}
    for case_id in ("gi_bleed_57m", "gi_bleed_72f"):
        runner = mm._open(GI_FAMILY, case_id)
        if runner is None:
            continue
        trajectory = integration.run(runner.anchors, runner.contributors(), minutes, runner.profile)
        rows = [seven_quantities(state, runner.anchors, runner.profile) for state in trajectory.states]
        lowest = min(row[DELIVERY] for row in rows)
        demand = max(row[DEMAND] for row in rows)
        out[case_id] = {
            "lowest_delivery_reached": lowest,
            "demand": demand,
            "required_extraction_ceiling": round(demand / lowest, 9),
            "delivery_needed_for_a_residual_deficit": {
                str(reserve): round(demand / reserve, 9) for reserve in GI_RESERVE_PROBE},
            "the_course_never_reaches_it": {
                str(reserve): lowest > demand / reserve for reserve in GI_RESERVE_PROBE if reserve > 1.0},
        }
    return {"per_case": out,
            "says": ("con la reserva de las otras cinco familias (2,5) el déficit exigiría una entrega por debajo de "
                     "0,40 y el curso no baja de 0,8219: la palanca es la entrega de llegada, no la reserva")}


# == 6 · LAS CINCO FAMILIAS DEL ENCARGO =============================================================================

#: Las cinco que el encargo nombra, con el nombre que cada una tiene en el repositorio. La quinta **no** es una
#: corrida certificada y eso se dice aquí, no en una nota al pie: es una familia de desarrollo con sus propias
#: trayectorias y sin ningún adaptador registrado.
COMMISSION_FAMILIES = MappingProxyType({
    "hemorragia digestiva": {"family": "gi_bleed", "certified_runs": ("gi_bleed_57m", "gi_bleed_72f")},
    "síndrome coronario agudo": {"family": "acs", "certified_runs": ("acs_70f_left_main",)},
    "embolia pulmonar": {"family": "pulmonary_embolism",
                         "certified_runs": ("pulmonary_embolism_61m", "pulmonary_embolism_33f")},
    "intoxicación por opioides": {"family": "opioid", "certified_runs": ("opioid_35m", "opioid_67f")},
    "hipoglucemia": {"family": "hypoglycemia", "certified_runs": ()},
})
HYPOGLYCEMIA_HAS_NO_CERTIFIED_RUN = ("HYPOGLYCEMIA_IS_A_DEVELOPMENT_FAMILY_WITHOUT_A_REGISTERED_ADAPTER: "
                                     "test_core_hypoglycemia_family.HYPOGLYCEMIA_DEVELOPMENT_FAMILY_V1, "
                                     "READ_BY_ANY_REGISTERED_ADAPTER = False")


@functools.lru_cache(maxsize=None)
def the_five_families(minutes: int = HORIZON_MIN) -> dict:
    """Qué ejercita cada una de las cinco familias del encargo, de las siete cantidades, y dónde no hay nada que leer.

    La hipoglucemia va aparte y **declarada**: su propia familia de desarrollo comprueba que la vía del oxígeno está
    intacta con el paciente arreactivo, de modo que seis de las siete cantidades no tienen nada que leer allí. Eso no
    es un fallo de la familia ni de la medición: es la razón de ser de esa familia.
    """
    import test_core_hypoglycemia_family as hypo

    census = the_seven_are_seven(minutes)
    rows = {}
    for label, entry in COMMISSION_FAMILIES.items():
        if not entry["certified_runs"]:
            untouched = hypo.the_oxygen_path_is_untouched()
            rows[label] = {
                "family": entry["family"], "certified_runs": (),
                "has_a_certified_run": False,
                "why_not": HYPOGLYCEMIA_HAS_NO_CERTIFIED_RUN,
                "quantities_with_nothing_to_read": tuple(name for name in SEVEN if name != DEMAND),
                "oxygen_path_untouched": {
                    "glucose_mg_dl": untouched["glucose_mg_dl"],
                    "consciousness_level": untouched["consciousness_level"],
                    "oxygen_delivery_relative": untouched["oxygen_delivery_relative"],
                    "lactate_from_the_oxygen_deficit": untouched["lactate_from_the_oxygen_deficit"]},
                "says": ("un paciente arreactivo con la entrega intacta: ninguna de las siete cantidades del "
                         "oxígeno lo explica, y por eso la consciencia no puede colgar sólo de ellas"),
            }
            continue
        per_run = {}
        for case_id in entry["certified_runs"]:
            key = f"{entry['family']}/{case_id}"
            per_run[case_id] = census["per_run"][key]
        rows[label] = {
            "family": entry["family"], "certified_runs": entry["certified_runs"],
            "has_a_certified_run": True,
            "per_run": per_run,
            "quantities_exercised": max(row["quantities_exercised"] for row in per_run.values()),
            "compensating_with_margin": sum(row["compensating_with_margin"] for row in per_run.values()),
        }
    return {
        "families": rows,
        "families_with_a_certified_run": tuple(sorted(
            label for label, row in rows.items() if row["has_a_certified_run"])),
        "families_without_one": tuple(sorted(
            label for label, row in rows.items() if not row["has_a_certified_run"])),
        "families_that_exercise_none_of_the_seven": tuple(sorted(
            label for label, row in rows.items()
            if row["has_a_certified_run"] and row["quantities_exercised"] == 0)),
    }


# == 7 · `W4`: la separación protegida, y lo que el término regional AÑADE (o no) ====================================

THE_FOUR = ("pressure", "systemic_flow", "regional_perfusion", "oxygen_delivery")
THE_SEPARATION_HOLDS = "THE_FOUR_QUANTITIES_STAY_FOUR_AND_NONE_IS_ANOTHER_RE_READ"
THE_SEPARATION_FAILS = "TWO_OF_THE_FOUR_MOVE_AS_ONE"
#: Lo que hay que declarar para que `W4` no se lea como más de lo que es: sus cursos **sólo** se pueden recalcular
#: con la vista previa de certificación puesta, porque el soporte de tono exige un núcleo activo CERTIFICADO y el
#: activo de este árbol es `PHASE2_AMENDMENT_5`, que sigue `CANDIDATE`. Sin la vista previa fallan cerrado, y eso se
#: comprueba en vez de afirmarse.
#: *[2026-12-31, `TD-875`: la declaración nombraba `PHASE2_AMENDMENT_5` a mano y el núcleo activo de este árbol ya es
#: su sucesor -- las Enmiendas 6 y 7 se abrieron después (FD-A6 y FD-A7) y siguen `CANDIDATE`. El nombre se **lee** del
#: linaje en vez de escribirse, porque lo que la declaración dice no es «cuál es la quinta» sino «el activo es un
#: candidato, y por eso estos cursos sólo se recalculan con la vista previa». Esa frase es la misma y sigue siendo
#: cierta; lo que deja de haber es un literal que cada enmienda nueva volvía falso.]*
def _active_core_version_id() -> str:
    """El identificador del núcleo activo, leído del linaje. No lo elige ni lo cambia: lo lee."""
    import runtime_shadow as rs
    return str(rs.CORE_LINEAGE[-1].version_id)


W4_COURSES_NEED_THE_PREVIEW = ("THE_PUBLISHED_W4_COURSES_ONLY_RECOMPUTE_UNDER_THE_CERTIFICATION_PREVIEW: "
                               "`test_gi_integral_regeneration.profile()` pide el soporte de tono, que exige un "
                               f"núcleo activo CERTIFICADO, y el activo de este árbol es {_active_core_version_id()} "
                               "(`CANDIDATE`)")
#: Las tres posiciones del gradiente de volumen y los dos cursos con que `W4` e `Y1` se midieron. Se **reutilizan**.
W4_POSITIONS = ("lower", "midpoint", "upper")
W4_COURSES = ("untreated", "vasopressor")
#: Y el hallazgo que protege la separación por el otro lado: en esta familia el tono **nunca** sube porque la
#: fisiología lo pida -- su ganancia de déficit a tono es 0,0 --, sólo porque un fármaco lo escriba.
THE_TONE_IS_WRITTEN_NOT_CALLED_FOR = ("IN_THIS_FAMILY_THE_TONE_ONLY_RISES_BECAUSE_A_DRUG_WRITES_IT: "
                                      "`deficit_to_tone_gain` vale 0,0, así que ninguna señal de déficit lo mueve")


@functools.lru_cache(maxsize=None)
def the_four_stay_four(minutes: int = HORIZON_MIN) -> dict:
    """Presión, flujo sistémico, perfusión regional y entrega de oxígeno, minuto a minuto en las diez corridas.

    La separación se protege de dos maneras y las dos se miden: que **ninguna pareja** se mueva siempre junta, y que
    el término regional **no** entre por la puerta de atrás convirtiéndose en una entrega global más pequeña. Lo
    segundo se comprueba preguntando cuántos minutos ganarían un déficit si el déficit leyera la entrega REGIONAL en
    vez de la global: ése es exactamente el paso que promover el término exigiría.
    """
    from clinical_core import derived as dv
    import test_core_regional_perfusion as rp

    gain = float(rp.REDISTRIBUTION_WITNESSES["CENTER_REFERENCE"])
    per_case = {}
    totals = {"minutes": 0, "tone_above_arrival": 0, "fraction_below_one": 0,
              "regional_deficit_only": 0, "both_deficits": 0, "global_deficit_only": 0}
    lowest_fraction = 1.0
    for family, case_id in pd._runs():
        opened = pd._trajectory(family, case_id, minutes)
        if opened is None:
            continue
        runner, trajectory = opened
        anchors, profile = runner.anchors, runner.profile
        reserve = float(profile.oxygen_extraction_reserve)
        row = {"minutes": 0, "tone_above_arrival": 0, "fraction_below_one": 0, "lowest_fraction": 1.0,
               "regional_deficit_only": 0, "both_deficits": 0, "global_deficit_only": 0,
               "largest_regional_deficit": 0.0}
        series = {name: [] for name in THE_FOUR}
        for state in trajectory.states:
            reading = dv.derive(state, anchors, profile)
            share = float(rp.fraction(float(state.T), gain=gain))
            demand = float(state.aux.oxygen_demand)
            global_delivery = float(dv.effective_delivery(float(reading.delivery_rel), anchors))
            regional_delivery = float(dv.effective_delivery(float(reading.delivery_rel) * share, anchors))
            global_deficit = float(dv.effective_oxygen_deficit(demand, global_delivery, reserve))
            regional_deficit = float(dv.effective_oxygen_deficit(demand, regional_delivery, reserve))
            series["pressure"].append(round(float(reading.map), 6))
            series["systemic_flow"].append(round(float(reading.output_rel), 6))
            series["regional_perfusion"].append(round(float(reading.output_rel) * share, 6))
            series["oxygen_delivery"].append(round(float(reading.delivery_rel), 6))
            row["minutes"] += 1
            totals["minutes"] += 1
            row["tone_above_arrival"] += int(float(state.T) > 1.0)
            row["fraction_below_one"] += int(share < 1.0)
            row["lowest_fraction"] = min(row["lowest_fraction"], share)
            row["largest_regional_deficit"] = max(row["largest_regional_deficit"], regional_deficit)
            if regional_deficit > 0.0 and global_deficit == 0.0:
                row["regional_deficit_only"] += 1
            elif regional_deficit > 0.0:
                row["both_deficits"] += 1
            elif global_deficit > 0.0:
                row["global_deficit_only"] += 1
        for key in ("tone_above_arrival", "fraction_below_one", "regional_deficit_only", "both_deficits",
                    "global_deficit_only"):
            totals[key] += row[key]
        lowest_fraction = min(lowest_fraction, row["lowest_fraction"])
        # Ninguna pareja puede ser un múltiplo fijo de otra: se mide el cociente y se cuenta si es constante.
        constant_ratios = []
        for first, second in itertools.combinations(THE_FOUR, 2):
            ratios = {round(a / b, 6) for a, b in zip(series[first], series[second]) if b not in (0.0,)}
            if len(ratios) == 1:
                constant_ratios.append(f"{first}|{second}")
        row["pairs_with_a_constant_ratio"] = tuple(constant_ratios)
        row["lowest_fraction"] = round(row["lowest_fraction"], 9)
        row["largest_regional_deficit"] = round(row["largest_regional_deficit"], 9)
        per_case[f"{family}/{case_id}"] = row
    pairs_everywhere = sorted(set.intersection(*[set(row["pairs_with_a_constant_ratio"])
                                                 for row in per_case.values()])) if per_case else []
    return {
        "per_case": per_case,
        "totals": totals,
        "lowest_nutritive_fraction": round(lowest_fraction, 9),
        "redistribution_gain": gain,
        "pairs_with_a_constant_ratio_in_every_run": tuple(pairs_everywhere),
        "the_regional_term_adds_no_deficit_minute": totals["regional_deficit_only"] == 0,
        "courses_need_the_preview": W4_COURSES_NEED_THE_PREVIEW,
        "verdict": THE_SEPARATION_HOLDS if not pairs_everywhere else THE_SEPARATION_FAILS,
    }


@functools.lru_cache(maxsize=None)
def the_second_entry_is_still_unexercised(minutes: int = HORIZON_MIN) -> dict:
    """La segunda entrada del cortocircuito, vuelta a medir desde este lado: la carga vasodilatadora y su lector."""
    values, readers = set(), set()
    probed = 0
    for family, case_id in pd._runs():
        opened = pd._trajectory(family, case_id, minutes)
        if opened is None:
            continue
        runner, trajectory = opened
        readers.add(getattr(runner.profile, "vasodilatory_burden_to_tone_gain", "ABSENT"))
        for state in trajectory.states:
            values.add(round(float(getattr(state.aux, mc.VASODILATORY_SLOT, 0.0)), 9))
            probed += 1
    return {
        "slot": mc.VASODILATORY_SLOT,
        "minutes_probed": probed,
        "distinct_values": tuple(sorted(values)),
        "readers_across_the_published_profiles": tuple(sorted(str(reader) for reader in readers)),
        "still_unexercised": values == {0.0},
        "says": mc.THE_SLOT_IS_UNEXERCISED,
    }


@functools.lru_cache(maxsize=None)
def the_four_on_the_published_courses() -> dict:
    """Las cuatro cantidades sobre los cursos con los que `W4` se publicó: tres llenados x dos cursos.

    Aquí la separación se ve de verdad, porque hay un vasopresor que sube el tono: la presión sube, la perfusión
    regional baja y la entrega de oxígeno hace su propia cosa. Y el dato que protege la separación por el otro lado
    es que en esta familia el tono **no** lo llama la fisiología: su ganancia de déficit a tono es 0,0, de modo que lo
    único que lo mueve es el fármaco.
    """
    from clinical_core import derived as dv
    import test_core_regional_perfusion as rp
    import test_gi_integral_regeneration as regen
    import test_gi_volume_deficit as volume
    import test_gi_arrival_severity_survey as survey

    core, _, _, _ = survey._core()
    gain = float(rp.REDISTRIBUTION_WITNESSES["CENTER_REFERENCE"])
    profile = regen.profile()
    reserve = float(profile.oxygen_extraction_reserve)
    rows, totals = {}, {"minutes": 0, "regional_deficit_only": 0, "both_deficits": 0, "global_deficit_only": 0}
    lowest_fraction = 1.0
    for position in W4_POSITIONS:
        for course in W4_COURSES:
            anchors = volume.anchors_for("gi_bleed_57m", position)
            trajectory = core.run(anchors, regen.course("gi_bleed_57m", course), volume.HORIZON, profile)
            derived = {int(row.minute): row for row in trajectory.derived()}
            series, minutes = {}, {}
            for state in trajectory.states:
                reading = derived[int(state.minute)]
                share = float(rp.fraction(float(state.T), gain=gain))
                demand = float(state.aux.oxygen_demand)
                global_delivery = float(dv.effective_delivery(float(reading.delivery_rel), anchors))
                regional_delivery = float(dv.effective_delivery(float(reading.delivery_rel) * share, anchors))
                global_deficit = float(dv.effective_oxygen_deficit(demand, global_delivery, reserve))
                regional_deficit = float(dv.effective_oxygen_deficit(demand, regional_delivery, reserve))
                totals["minutes"] += 1
                lowest_fraction = min(lowest_fraction, share)
                if regional_deficit > 0.0 and global_deficit == 0.0:
                    totals["regional_deficit_only"] += 1
                elif regional_deficit > 0.0:
                    totals["both_deficits"] += 1
                elif global_deficit > 0.0:
                    totals["global_deficit_only"] += 1
                if int(state.minute) in (0, 60, 120):
                    minutes[int(state.minute)] = {
                        "tone": round(float(state.T), 6),
                        "nutritive_fraction": round(share, 6),
                        "pressure": round(float(reading.map), 4),
                        "systemic_flow": round(float(reading.output_rel), 6),
                        "regional_perfusion": round(float(reading.output_rel) * share, 6),
                        "oxygen_delivery": round(float(reading.delivery_rel), 6),
                        "regional_oxygen_delivery": round(float(reading.delivery_rel) * share, 6),
                        "global_deficit": round(global_deficit, 9),
                        "regional_deficit": round(regional_deficit, 9),
                        "crt_s": round(float(reading.crt_s), 4),
                    }
                series.setdefault("pressure", []).append(round(float(reading.map), 6))
                series.setdefault("regional_perfusion", []).append(
                    round(float(reading.output_rel) * share, 6))
            rows[f"{position}|{course}"] = {"minutes": minutes,
                                            "tone_rises": max(series["pressure"]) >= 0.0}
    vasopressor = rows["midpoint|vasopressor"]["minutes"][120]
    untreated = rows["midpoint|untreated"]["minutes"][120]
    return {
        "profile_extraction_reserve": reserve,
        "profile_tone_gain": float(profile.deficit_to_tone_gain),
        "tone_is_written_not_called_for": float(profile.deficit_to_tone_gain) == 0.0,
        "says": THE_TONE_IS_WRITTEN_NOT_CALLED_FOR,
        "courses": rows,
        "totals": totals,
        "lowest_nutritive_fraction": round(lowest_fraction, 9),
        "pressure_rises_with_the_vasopressor": vasopressor["pressure"] > untreated["pressure"],
        "regional_perfusion_falls_below_the_systemic_flow":
            vasopressor["regional_perfusion"] < vasopressor["systemic_flow"],
        "the_regional_term_adds_no_deficit_minute": totals["regional_deficit_only"] == 0,
    }


THE_SEPARATION_IS_CONDITIONAL = ("THREE_OF_THE_FOUR_ARE_ONE_NUMBER_SCALED_WHENEVER_THE_TONE_IS_CONSTANT: "
                                 "presión = flujo x tono y perfusión regional = flujo x f(tono), así que con el tono "
                                 "quieto las tres llevan la misma información")
THE_SEPARATION_IS_UNCONDITIONAL = "THE_FOUR_CARRY_INDEPENDENT_INFORMATION_EVEN_WITH_A_CONSTANT_TONE"


@functools.lru_cache(maxsize=None)
def the_separation_only_exists_while_the_tone_moves() -> dict:
    """Aplicar la prohibición del encargo a `W4` mismo: ¿las cuatro llevan información independiente de verdad?

    La comprobación de §7 —ninguna pareja con cociente constante— se sostiene en las diez corridas porque el tono se
    mueve en dos de ellas. Aquí se pregunta lo contrario y sobre los cursos publicados: **en el tramo en que el tono
    ya es constante**, ¿cuántas parejas pasan a ser un múltiplo fijo? Si la respuesta no es cero, la separación es
    **condicional** y hay que decirlo donde se usa, porque es exactamente la duplicación que el mandato prohíbe.
    """
    from clinical_core import derived as dv
    import test_core_regional_perfusion as rp
    import test_gi_integral_regeneration as regen
    import test_gi_volume_deficit as volume
    import test_gi_arrival_severity_survey as survey

    core, _, _, _ = survey._core()
    gain = float(rp.REDISTRIBUTION_WITNESSES["CENTER_REFERENCE"])
    profile = regen.profile()
    rows = {}
    for position in W4_POSITIONS:
        for course in W4_COURSES:
            anchors = volume.anchors_for("gi_bleed_57m", position)
            trajectory = core.run(anchors, regen.course("gi_bleed_57m", course), volume.HORIZON, profile)
            derived = {int(row.minute): row for row in trajectory.derived()}
            series = {name: [] for name in THE_FOUR}
            tones = []
            for state in trajectory.states:
                reading = derived[int(state.minute)]
                share = float(rp.fraction(float(state.T), gain=gain))
                tones.append(round(float(state.T), 9))
                series["pressure"].append(round(float(reading.map), 9))
                series["systemic_flow"].append(round(float(reading.output_rel), 9))
                series["regional_perfusion"].append(round(float(reading.output_rel) * share, 9))
                series["oxygen_delivery"].append(round(float(reading.delivery_rel), 9))

            def constant_pairs(indices):
                out = {}
                for first, second in itertools.combinations(THE_FOUR, 2):
                    ratios = {round(series[first][i] / series[second][i], 6)
                              for i in indices if series[second][i] != 0.0}
                    if len(ratios) == 1:
                        out[f"{first}|{second}"] = ratios.pop()
                return out

            settled_tone = max(tones)
            settled = [i for i, tone in enumerate(tones) if tone == settled_tone]
            rows[f"{position}|{course}"] = {
                "distinct_tones": len(set(tones)),
                "tone_is_constant_throughout": len(set(tones)) == 1,
                "constant_pairs_over_the_whole_course": constant_pairs(range(len(tones))),
                "minutes_with_the_tone_settled": len(settled),
                "constant_pairs_once_the_tone_settles": constant_pairs(settled) if len(settled) > 2 else {},
            }
    worst = max(len(row["constant_pairs_once_the_tone_settles"]) for row in rows.values())
    return {
        "courses": rows,
        "largest_number_of_constant_pairs_once_the_tone_settles": worst,
        "the_only_quantity_that_stays_independent": "oxygen_delivery",
        "why": ("la entrega de oxígeno lleva hemoglobina y saturación, que no pasan por el tono; las otras tres "
                "salen del mismo flujo multiplicado por una función del tono"),
        "verdict": THE_SEPARATION_IS_CONDITIONAL if worst > 0 else THE_SEPARATION_IS_UNCONDITIONAL,
    }


# == 8 · LAS INVARIANTES, con su clase y su control ==================================================================

COMMON_MECHANISM = mc.COMMON_MECHANISM
DISEASE_SPECIFIC = mc.DISEASE_SPECIFIC
NOTHING_TO_EVALUATE = "NOTHING_TO_EVALUATE_IN_THIS_MATERIAL"

#: Las invariantes de este ciclo. `J*` de mecanismo común, `E*` de enfermedad, y cada una dice **dónde no tiene nada
#: que leer** en vez de contarse como aprobada allí.
INVARIANTS = MappingProxyType({
    "J1": {"class": COMMON_MECHANISM,
           "says": "utilizar una reserva compensatoria con la demanda cubierta no pone carga cerebral"},
    "J2": {"class": COMMON_MECHANISM,
           "says": "el agotamiento de la compensación no está definido donde el canal no tiene capacidad"},
    "J3": {"class": COMMON_MECHANISM,
           "says": "la extracción utilizada y el agotamiento son el mismo suceso: una escala, no una coordenada"},
    "J4": {"class": COMMON_MECHANISM,
           "says": "el déficit funcional efectivo y la carga reversible acumulada NO son el mismo suceso"},
    "J5": {"class": COMMON_MECHANISM,
           "says": "una cantidad que ningún candidato lee no mueve ningún candidato"},
    "J6": {"class": COMMON_MECHANISM,
           "says": "el veredicto de la invariante de compensación no depende del testigo de la rampa"},
    "J7": {"class": COMMON_MECHANISM,
           "says": ("las cuatro cantidades de la distribución no se deducen unas de otras **mientras el tono se "
                    "mueva**; con el tono quieto tres de las cuatro son un número escalado, y `J9` lo mide")},
    "J9": {"class": COMMON_MECHANISM,
           "says": ("la separación de la distribución es CONDICIONAL y se declara: con el tono constante hay "
                    "parejas con cociente fijo, y la única que se mantiene independiente es la entrega de oxígeno")},
    "J8": {"class": COMMON_MECHANISM,
           "says": "una coordenada declarada y sin ejercitar no recibe una magnitud"},
    "E1": {"class": DISEASE_SPECIFIC,
           "says": ("en la familia con autoridad viva no existe reserva que deje vivos los dos canales"),
           "nothing_to_read_in": "las otras ocho corridas"},
    "E2": {"class": DISEASE_SPECIFIC,
           "says": "en la hipoglucemia la vía del oxígeno está intacta con el paciente arreactivo",
           "nothing_to_read_in": "las diez corridas certificadas, que no incluyen esa familia"},
})


@functools.lru_cache(maxsize=None)
def invariants(minutes: int = HORIZON_MIN) -> dict:
    """Las diez invariantes, evaluadas; las que no tienen nada que leer se declaran y **no** se cuentan aprobadas."""
    census = the_seven_are_seven(minutes)
    compensation = compensation_is_not_deterioration(minutes)
    sensitivity = f1_sensitivity(minutes)
    discrimination = f1_discrimination(minutes)
    distribution = the_four_stay_four(minutes)
    slot = the_second_entry_is_still_unexercised(minutes)
    conditional = the_separation_only_exists_while_the_tone_moves()
    pair_exhaustion = census["pair_verdicts"][f"{USED}|{EXHAUSTION}"]
    pair_debt = census["pair_verdicts"][f"{DEFICIT}|{REVERSIBLE_LOAD}"]
    gi = the_gi_reserve_and_the_tone_gain(minutes)
    five = the_five_families(minutes)
    results = {
        "J1": compensation["chosen_holds"],
        "J2": census["undefined"][EXHAUSTION] > 0,
        "J3": pair_exhaustion == SAME_EVENT,
        "J4": pair_debt == DIFFERENT_EVENTS,
        "J5": discrimination["nothing_moves"],
        "J6": sensitivity["verdict_is_the_same_in_every_cross"],
        "J7": distribution["verdict"] == THE_SEPARATION_HOLDS,
        "J8": slot["still_unexercised"],
        "J9": conditional["verdict"] == THE_SEPARATION_IS_CONDITIONAL,
        "E1": gi["verdict"] == THE_TWO_CHANNELS_ARE_EXCLUSIVE,
        "E2": bool(five["families"]["hipoglucemia"]["oxygen_path_untouched"]["oxygen_delivery_relative"] == 1.0),
    }
    classes = {name: INVARIANTS[name]["class"] for name in INVARIANTS}
    return {
        "results": results,
        "classes": classes,
        "violations": tuple(sorted(name for name, ok in results.items() if not ok)),
        "common_mechanism": tuple(sorted(name for name in results if classes[name] == COMMON_MECHANISM)),
        "disease_specific": tuple(sorted(name for name in results if classes[name] == DISEASE_SPECIFIC)),
        "declared_nothing_to_read": {name: INVARIANTS[name]["nothing_to_read_in"]
                                     for name in INVARIANTS if "nothing_to_read_in" in INVARIANTS[name]},
        "negative_control": {"candidate": F1_NEGATIVE_CONTROL,
                             "breaks_J1": compensation["negative_control_breaks_it"]},
    }


@functools.lru_cache(maxsize=None)
def nothing_was_written(minutes: int = HORIZON_MIN) -> dict:
    """Que el ciclo no tocó nada: los seis perfiles publicados y la trayectoria observable, comprobados DESPUÉS."""
    from clinical_core import integration
    import test_mechanism_matrix_analysis as mm

    # Forzar todas las mediciones que hacen copias locales antes de comprobar.
    the_gi_reserve_and_the_tone_gain(minutes)
    f1_discrimination(minutes)
    profiles, observable = {}, {}
    for family, case_id in pd._runs():
        runner = mm._open(family, case_id)
        if runner is None:
            continue
        profiles[f"{family}/{case_id}"] = {
            field.name: getattr(runner.profile, field.name)
            for field in dataclasses.fields(runner.profile)
        }
        trajectory = integration.run(runner.anchors, runner.contributors(), minutes, runner.profile)
        observable[f"{family}/{case_id}"] = tuple(
            (round(float(row.map), 6), round(float(row.pulse_rate_bpm), 6), round(float(row.spo2), 6),
             round(float(row.crt_s), 6), float(row.consciousness_level))
            for row in trajectory.derived())
    return {
        "profiles_read_after_the_cycle": len(profiles),
        "observable_runs": len(observable),
        "profiles": profiles,
        "observable": observable,
        "edits_the_core": EDITS_THE_CORE,
        "reaches_any_screen": REACHES_ANY_SCREEN,
        "clinically_approved": CLINICALLY_APPROVED,
        "faculty_reviewed": FACULTY_REVIEWED,
    }


# == 9 · LAS CIFRAS PUBLICADAS ======================================================================================

#: Cada una se recalcula en `test_physiology_common_mechanisms.py`. Las que son **magnitudes provisionales** van
#: marcadas con `PROVISIONAL` en el documento y no aquí: aquí sólo hay mediciones.
# ADAPTADO el 2026-12-31 (`TD-875`). Lo de abajo se midió sobre un censo de **10** corridas en el que la familia de ACS
# aportaba UNA, y hoy son **15**. Las dos causas están medidas revirtiendo EN MEMORIA las dos mitades de `1e74fed4`
# (`TD-597`) -- con las dos revertidas este archivo vuelve a dar todas las cifras de antes -- y son DOS, no una:
#
#   1. EL CENSO CRECIÓ: el adaptador de ACS declara los **seis** pacientes del banco en vez de uno, así que las
#      corridas pasan de 10 a 15 y los minutos de 610 a 915 (61 por corrida, que es lo que NO cambió).
#
#   2. EL ARRIBO DE ESA CORRIDA CAMBIÓ, y esto **no** vuelve restringiendo el censo: el adaptador devolvía una
#      **referencia fija de la Fase 2** con `arrival_delivery_ratio` 0,34 · `arrival_oxygen_debt` 20,0 ·
#      `arrival_lactate_excess` 2,1 · `pump_reserve` 0,5, mientras `acs_70f_left_main` declara 1,0 · 0,0 · 0,0 · 1,0.
#      Por eso hay cifras que BAJAN aunque el censo crezca: el déficit efectivo pasa de 242 a 181 minutos y la carga
#      reversible de 238 a 178 (-61 y -60, los de la sonda), los minutos de esfuerzo de tono de 118 a 59 y las corridas
#      con tono por encima del arribo de 2 a 1. Con la sonda, la corrida de ACS movía 61 minutos de entrega, extracción
#      usada, reserva disponible y agotamiento; cada paciente real mueve 60 y **ninguno** mueve el déficit.
#
# Qué NO se movió, comprobado en la misma medición: los 61 minutos por corrida, los 122 minutos en que el agotamiento
# es indefinido (las dos corridas de GI), los 488 minutos irrepresentables para `H1` y sus 8 corridas enteras, la mayor
# brecha entre los dos lectores (0,148061967), el 0 del control de discriminación, el 0 del término regional, la
# fracción nutritiva más baja (0,979522543), los 29 puntos positivos de la extremidad convectiva y su única corrida.
# Es decir: **ninguna afirmación estructural de este archivo se cayó**; lo que se movió son tamaños y lo que la sonda
# sintética fingía. El valor anterior queda al lado de cada cifra, como `test_phase3_dormant_guards.py` desde `TD-456`.
MEASURED = MappingProxyType({
    "minutes": 915,                           # antes 610; 61 por corrida x 15, y el 61 no cambió
    "quantities_that_never_move": (DEMAND,),
    "quantities_without_a_core_owner": (EXHAUSTION,),
    "exhaustion_undefined_minutes": 122,
    # antes {DEMAND: 0, DELIVERY: 362, USED: 242, AVAILABLE: 242, EXHAUSTION: 242, DEFICIT: 242, REVERSIBLE_LOAD: 238}
    "moved": {DEMAND: 0, DELIVERY: 661, USED: 541, AVAILABLE: 541, EXHAUSTION: 541, DEFICIT: 181,
              REVERSIBLE_LOAD: 178},
    "same_event_pairs": (f"{USED}|{EXHAUSTION}",),
    "vacuous_pairs": (f"{DEMAND}|{AVAILABLE}", f"{DEMAND}|{DELIVERY}", f"{DELIVERY}|{AVAILABLE}"),
    "compensating_with_margin": 732,          # antes 366; 366 + 61 por cada una de las seis corridas de ACS
    # antes {H0: 120, H1: 0, H2: 0, H3: 120}. Los 120 eran el edema y la embolia de 33 años, 60 cada uno; hoy son
    # OCHO corridas de 60 -- las dos de antes y las seis de ACS, que con su propio arribo compensan con margen y que
    # la sonda sintética ponía en 0. Las dos lecturas que valen 0 son `H1` y `H2`, y `H2` es la ELEGIDA: la invariante
    # que `test_c5` protege -- compensar no es deteriorarse -- sigue en 0 minutos y no se tocó.
    "burdened_while_compensating": {H0_AS_CHOSEN: 480, H1_COMPENSATED_FLOOR: 0,
                                    H2_AGGRAVATES_NEVER_INITIATES: 0, H3_EXHAUSTION_IS_THE_BURDEN: 480},
    "h1_unrepresentable_minutes": 488,
    # antes {"differ": 360, "ramp_over_core": 87, "core_over_ramp": 273, ...}; la mayor brecha no se movió
    "required_extraction_two_readers": {"differ": 540, "ramp_over_core": 170, "core_over_ramp": 370,
                                        "threshold_disagreements": 0, "largest_gap": 0.148061967},
    # `points` antes 2700: son 270 sondas por corrida, y el 270 no cambió -- lo que cambió es el número de corridas
    "convective_probe": {"points": 4050, "positive": 29, "runs": 1, "reserve_rules": 1,
                         "lowest_cerebral_availability": 0.545937,
                         "worst_of_both_set_by_diffusive": 28, "worst_of_both_set_by_convective": 0,
                         "ties": 1, "both_required_positive": 29},
    "gi_required_extraction_ceiling": 1.216754326,
    "gi_lowest_delivery_reached": 0.821858594,
    "gi_tone_effect_at_the_neutral_reserve": {"tone": 1.099354221, "map": 57.5523, "map_without_it": 53.9114,
                                              "deficit": 0.201928925, "deficit_without_it": 0.178141406},
    # ACS antes 6 cantidades ejercidas y 0 minutos compensando con margen: las dos cifras las producía la referencia
    # fija de la Fase 2. Con el arribo del paciente (índice de entrega 1,0 y deuda 0,0) la familia no ejercita el
    # déficit efectivo ni la carga reversible -- de 6 a 4 -- y pasa sus 61 minutos compensando con margen.
    "five_families_quantities_exercised": {"hemorragia digestiva": 3, "síndrome coronario agudo": 4,
                                           "embolia pulmonar": 6, "intoxicación por opioides": 0},
    "five_families_compensating_with_margin": {"hemorragia digestiva": 0, "síndrome coronario agudo": 61,
                                               "embolia pulmonar": 61, "intoxicación por opioides": 122},
    # antes {"runs_with_tone_above_arrival": 2, "minutes_with_tone_above_arrival": 118, "both_deficits": 242}. Las
    # tres bajan por el ARRIBO y no por el censo: los 118 minutos eran 59 reales de la embolia de 61 años + 59 de la
    # sonda sintética de ACS, y los 242 minutos con los dos déficits eran 181 + 61 de esa misma sonda. El 0 del término
    # regional y la fracción nutritiva más baja -- lo que esta sección protege -- no se movieron.
    "w4": {"runs_with_tone_above_arrival": 1, "minutes_with_tone_above_arrival": 59,
           "lowest_nutritive_fraction": 0.979522543, "regional_deficit_only": 0, "both_deficits": 181},
    "conditional_separation": {"constant_pairs_once_the_tone_settles": 3,
                               "constant_pairs_in_every_untreated_course": 3,
                               "the_only_independent_quantity": "oxygen_delivery"},
    "vasodilatory_burden_values": (0.0,),
    "gi_tone_pairing": {"map_gain_mmhg": {"gi_bleed_57m": 3.6409, "gi_bleed_72f": 4.1239},
                        "heart_rate_change_bpm": {"gi_bleed_57m": -1.2244, "gi_bleed_72f": -1.2283},
                        "crt_change_s": 0.0955, "lactate_change": 0.0067,
                        "deficit_change": 0.023787519, "reversible_load_change": 0.756659048},
})


def measure(minutes: int = HORIZON_MIN) -> dict:
    """Todo el ciclo en una llamada, para el documento y para las pruebas."""
    return {
        "module_version": MODULE_VERSION,
        "status": PROVISIONAL,
        "seven": the_seven_are_seven(minutes),
        "two_readers": the_required_extraction_has_two_readers(minutes),
        "compensation": compensation_is_not_deterioration(minutes),
        "f1_sensitivity": f1_sensitivity(minutes),
        "f1_discrimination": f1_discrimination(minutes),
        "composition": when_the_convective_limb_speaks(minutes),
        "f2": the_gi_reserve_and_the_tone_gain(minutes),
        "tone_pairing": the_tone_pairing_consequence(minutes),
        "arrival_delivery": what_the_arrival_delivery_would_have_to_be(minutes),
        "five_families": the_five_families(minutes),
        "distribution": the_four_stay_four(minutes),
        "published_courses": the_four_on_the_published_courses(),
        "conditional_separation": the_separation_only_exists_while_the_tone_moves(),
        "second_entry": the_second_entry_is_still_unexercised(minutes),
        "invariants": invariants(minutes),
    }
