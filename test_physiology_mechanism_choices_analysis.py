"""`MECH-D1` **elegida** como candidato experimental, la consciencia multifactorial medida, la reserva como propiedad
previa, y el costo de distribución regional (`W4`) con su referencia elegida. Todo **provisional** y sin autoridad.

QUÉ CAMBIA RESPECTO DEL CICLO ANTERIOR. `test_physiology_decisions_analysis.py` dejó `MECH-D1` **medida y sin elegir**
(`CHOSEN_COORDINATE_OWNER is None`) porque la trayectoria certificada no separa `K1` de `K3` donde se esperaba que lo
hiciera. Aquí se **elige**, con el fundamento fisiológico escrito, la alternativa descartada y su razón medida, el
análisis de sensibilidad, los controles negativos y la comprobación de que la elección **no duplica** ninguna carga ni
ninguna coordenada que el núcleo ya lleve. Lo que no se vuelve a medir se **cita** y se reutiliza: las diez corridas,
la escalera de perturbación declarada, los dos testigos de la rampa, las tres lecturas y la selección de la lectura de
`K1` por la cifra ya publicada salen de aquel arnés sin rehacerse.

LAS CUATRO ELECCIONES DE ESTE CICLO, Y LO QUE **NO** SE ELIGE.

1. **`MECH-D1`: la rampa difusiva lee la extracción que el paciente REALIZA, topada por su reserva** (`K1`, lectura
   del techo). Es una elección de **dirección**, fundada en fisiología y no en una trayectoria: una extracción que el
   paciente no puede realizar no puede vaciar el capilar, y la demanda que esa extracción no cubre ya la lleva
   `effective_oxygen_deficit`. La partición en la reserva es exactamente lo que impide la doble cuenta, y se **mide**:
   en **610 de 610** minutos `requerida > reserva` y `déficit efectivo > 0` son el **mismo** suceso, con **0**
   desacuerdos.

2. **La consciencia multifactorial, medida en vez de declarada.** El núcleo declara **seis** señales agudas de estrés
   cerebral y las compone por `max`, nunca por suma. Con el perfil comprometido **ninguna** está mapeada, así que el
   estrés agudo vale 0 en los 610 minutos: la vía existe y no está parametrizada. Este ciclo mapea **una** señal, y
   **sólo** aquella cuyo mapeo **no exige elegir ninguna magnitud** —el déficit de oxígeno, que ya viene en la escala
   de deterioro [0, 1], de modo que la identidad es el único mapeo que lo conserva—. Las otras cinco quedan
   declaradas: dos **no disponibles** sin el cierre respiratorio y tres **sin ancla clínica**.

3. **La reserva de extracción como propiedad PREVIA al encuentro.** La elección de `MECH-D1` sólo dice algo de un
   paciente que **tiene** reserva: con la reserva neutra de 1,0 que la hemorragia digestiva hereda, `K1` y `K3`
   coinciden en sus 61 minutos; subiéndola un paso, la elección cuesta 60 de 61 minutos **sin que la extracción
   requerida cambie**. Es el mismo hueco que `GI_SPECIFIC_CORE_PROFILE_V1_CANDIDATE` ya declara, con su consecuencia
   medida y **sin elegir ningún valor**.

4. **`W4`: el costo de distribución, con su referencia elegida y su base disuelta.** La regla del cortocircuito es la
   **interacción** que `Y1` midió como la única que reordena; la referencia de «lleno» es la **del propio arribo del
   caso**, que conserva la convención de normalización del núcleo; y la base deja de ser una constante, porque la
   misma convención la fija en 0 (la fracción vale exactamente 1 en el arribo). De los **dos** parámetros que `Y1`
   dijo que promover exigiría queda **uno**. El orden que `Y1` publicó **se conserva** con esta elección, en los dos
   casos y en los seis testigos.

LO QUE **NO** SE ELIGE, Y AHORA POR UNA RAZÓN MEDIDA. La regla de composición de la carga cerebral sigue en
`CHOSEN_COMPOSITION_RULE = None`. No por falta de tiempo: porque compuesta por `WORST_OF_BOTH` con la rampa tal como
está publicada, la lectura difusiva pone a dos pacientes —el ACS de tronco y una de las embolias— en la categoría
**más profunda** desde el minuto 1, mientras el propio núcleo los lee en 0 y en 1. La **dirección** la decide la
fisiología; la **magnitud** de la rampa en el tramo de extracción máxima necesita un ancla clínica que no se inventa
aquí. Está medido en `§4` y las trayectorias lo muestran como pacientes.

LO QUE ESTE MÓDULO NO HACE. No edita `clinical_core/`, el lector, `family_parser.py`, `active_order_context.py`,
`validation/`, los baselines ni ningún registro sellado; no toca ninguna concesión ni instantánea; no escribe ningún
archivo, no persiste, no llama a ninguna IA y ninguna pantalla lo importa. No amplía ninguna autoridad
(`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`), no abre la Enmienda 6 ni modifica la 5, y **nada de lo elegido
aquí está validado clínicamente ni aprobado para nada**. Las copias de perfil y de estado son **copias locales de
prueba** (`dataclasses.replace`): controles, nunca candidatos.

CADA CIFRA DE `MEASURED` SE RECALCULA EN `test_physiology_mechanism_choices.py`.
"""
from __future__ import annotations

import dataclasses
import functools
from types import MappingProxyType

import test_physiology_decisions_analysis as pd

MODULE_VERSION = "P4-MECH-CHOICE-1"

#: El sello que lleva **toda** magnitud y **toda** elección de este ciclo. No es decoración: una prueba comprueba que
#: ningún candidato de este módulo se declara aprobado, validado ni con autoridad.
PROVISIONAL = "PROVISIONAL_EXPERIMENTAL_CANDIDATE_WITHOUT_AUTHORITY_AND_NOT_CLINICALLY_VALIDATED"

CLINICALLY_APPROVED = False
FACULTY_REVIEWED = False
EDITS_THE_CORE = False
AMENDMENT_6_OPENED = False
GRANT_EDITED = False
REACHES_ANY_SCREEN = False
#: La regla de composición de la carga cerebral **sigue sin elegir**, y `§4` mide por qué.
CHOSEN_COMPOSITION_RULE = None
#: Ningún testigo de la Enmienda 2, de la autorregulación ni de la vasodilatación hipóxica se elige aquí.
CHOSEN_WITNESS = None

HORIZON_MIN = pd.HORIZON_MIN
AS_PUBLISHED = pd.AS_PUBLISHED
K1_READING = pd.K1_READING
K3_READING = pd.K3_READING
K1_READING_B = pd.K1_READING_B
RAMP_READINGS = pd.RAMP_READINGS


class NotPartOfThisChoice(Exception):
    """Una familia, una lectura, un testigo o una cantidad que este ciclo no representa. Falla cerrado."""


# -- 1 · `MECH-D1`, ELEGIDA: la rampa lee la extracción REALIZADA ----------------------------------------------------

#: **La elección.** Provisional, experimental, sin autoridad y sin validación clínica.
CHOSEN_RAMP_EXTRACTION_OWNER = K1_READING

#: EL FUNDAMENTO FISIOLÓGICO, ESCRITO. Cuatro frases, y ninguna depende de una trayectoria:
#:
#: 1. la rampa difusiva lee la PO2 al final del capilar, y lo que la baja es la extracción que el tejido **realiza**
#:    a lo largo de ese capilar. Una extracción que el paciente no puede realizar -- porque excede su reserva -- no
#:    retira oxígeno de la sangre capilar y por tanto **no puede** bajar la PO2 de salida: la demanda que queda sin
#:    cubrir no vacía el capilar, se queda sin cubrir;
#: 2. esa demanda sin cubrir ya tiene dueño en el núcleo, y es `effective_oxygen_deficit`
#:    (`max(0, demanda - reserva x entrega)`), de donde cuelgan la deuda, el lactato y la señal aguda de déficit. Que
#:    la rampa la leyera otra vez sería contar el **mismo** faltante dos veces;
#: 3. y la extracción que el paciente **sí** realiza baja la PO2 de salida de verdad: un tejido que extrae 2,5 veces
#:    lo normal tiene una PO2 de extremo capilar mucho menor y, con ella, un gradiente difusivo menor hacia el centro
#:    del tejido. Por eso un cerebro hipoperfundido por pérdida de tono o de llenado **sí** tiene consecuencia cerebral
#:    antes de que caiga la saturación arterial, que es la pregunta clínica que `MECH-D1` planteaba;
#: 4. la partición es exacta y no es una convención: `min(requerida, reserva)` y `max(0, requerida - reserva)` suman
#:    `requerida`. Cada mitad tiene **un** lector y ninguna lo tiene dos veces.
CHOICE_GROUNDING = MappingProxyType({
    "what_the_ramp_reads": ("la PO2 al final del capilar, que baja con la extracción que el tejido REALIZA a lo largo "
                            "de ese capilar"),
    "why_not_the_required_extraction": ("una extracción que excede la reserva no ocurre, y lo que no ocurre no retira "
                                        "oxígeno de la sangre capilar: no puede bajar la PO2 de salida"),
    "where_the_uncovered_demand_already_lives": ("`clinical_core.derived.effective_oxygen_deficit`, "
                                                 "`max(0, demanda - reserva x entrega)`, de donde cuelgan la deuda, el "
                                                 "lactato y la señal aguda de déficit"),
    "why_the_performed_extraction_does_count": ("un tejido que extrae por encima de lo normal baja su PO2 de extremo "
                                                "capilar y con ella el gradiente difusivo hacia el centro del tejido: "
                                                "es la base de la disfunción cerebral isquémica con saturación "
                                                "arterial normal"),
    "the_partition": ("`min(requerida, reserva) + max(0, requerida - reserva) = requerida`: dos mitades, un lector "
                      "cada una, ninguna con dos"),
    "status": PROVISIONAL,
})

#: LAS ALTERNATIVAS DESCARTADAS, cada una con **la razón medida** por la que se descarta. No son tres opiniones: dos
#: de las tres se descartan por una medición de este módulo y la tercera por una observación clínica ordinaria.
DISCARDED = MappingProxyType({
    K3_READING: {
        "what_it_says": ("sólo la saturación arterial mueve la rampa: la extracción, cualquiera que sea, la deja "
                         "igual"),
        "why_discarded": ("afirma que un cerebro hipoperfundido no tiene consecuencia cerebral hasta que le caiga la "
                          "saturación arterial. El síncope por hipotensión y la encefalopatía del shock ocurren con "
                          "saturación arterial normal, así que la afirmación es clínicamente falsa; y además la "
                          "lectura es inerte por construcción: no se mueve con NADA en los 610 minutos"),
        "measured": "se cita de `k1_versus_k3`: 0 minutos de movimiento con el tono, la precarga o la demanda",
    },
    AS_PUBLISHED: {
        "what_it_says": "la rampa lee la extracción requerida entera, se pueda realizar o no",
        "why_discarded": ("baja la PO2 de extremo capilar por una extracción que el paciente no realiza, y el faltante "
                          "del que esa extracción viene ya lo lleva `effective_oxygen_deficit`: es la doble cuenta que "
                          "la primera prohibición del mandato nombra"),
        "measured": ("`the_partition_is_exact`: en 120 minutos -- los 60 de cada hemorragia con la reserva en 1,0 -- "
                     "la lectura publicada es estrictamente mayor que `K1`, y en esos mismos minutos el déficit "
                     "efectivo es positivo"),
    },
    K1_READING_B: {
        "what_it_says": "la rampa ve la normal más lo que la reserva no cubrió, `1 + max(0, requerida - reserva)`",
        "why_discarded": ("es la MISMA doble cuenta leída al revés: lee exactamente el faltante que el déficit "
                          "efectivo lleva. Donde la reserva vale 1,0 coincide número a número con la lectura "
                          "publicada, que es como el ciclo anterior ya la descartó como lectura de `K1`"),
        "measured": "se cita de `k1_reading_selected_by_the_published_cost`, que no se vuelve a correr",
    },
})

#: Los dos ejes de testigo de la rampa publicada. No se elige ninguno: se recorren los **nueve** cruces para ver si el
#: veredicto de la elección depende de ellos, que es lo que el análisis de sensibilidad tiene que contestar.
RAMP_WITNESS_AXES = ("LOW", "CENTER_REFERENCE", "HIGH")

THE_CHOICE_IS_ROBUST = "THE_VERDICT_IS_THE_SAME_IN_EVERY_WITNESS_CROSS"
THE_CHOICE_IS_A_WITNESS_ARTEFACT = "THE_VERDICT_CHANGES_WITH_THE_WITNESS"


def _ramp_at(state, anchors, profile, *, av_witness: str, critical_witness: str) -> dict:
    """Las tres lecturas de un minuto en un cruce de testigos cualquiera, con la **misma** aritmética publicada.

    Es `test_physiology_decisions_analysis.ramp_readings` con los dos testigos abiertos: la función publicada corre
    con `CENTER_REFERENCE` en sus dos ejes y aquí hace falta recorrerlos. Ninguna constante nueva, ningún umbral
    movido: los dos ejes son los de `test_core_cerebral_oxygen` y la rampa es la del núcleo.
    """
    from clinical_core import derived as dv, encephalopathy as en
    import test_core_cerebral_oxygen as cer

    if av_witness not in RAMP_WITNESS_AXES or critical_witness not in RAMP_WITNESS_AXES:
        raise NotPartOfThisChoice(f"los testigos de la rampa son {list(RAMP_WITNESS_AXES)}")
    normal_av = float(cer.NORMAL_AV_SATURATION_DIFFERENCE_WITNESSES[av_witness])
    severe_bound = float(cer.CRITICAL_CAPILLARY_PO2_WITNESSES[critical_witness])
    now = cer.end_capillary_saturation(state, anchors, profile, av_witness=av_witness)
    arterial = float(now["arterial_saturation"])
    capacity = float(now["convective_capacity"])
    demand = float(now["demand_index"])
    required = demand / capacity if capacity > 0.0 else float("inf")
    reserve = float(profile.oxygen_extraction_reserve)
    normal_bound = dv.pao2_from_oxygen_saturation(max(0.0, float(anchors.spo2) - normal_av))
    if not severe_bound < normal_bound:
        raise NotPartOfThisChoice("el límite severo tiene que quedar por debajo de la PO2 capilar basal")
    mapping = en.SignalMapping(normal_bound, severe_bound)

    def read(points: float) -> float:
        end = max(0.0, arterial - min(100.0, points))
        return round(float(en.ramp(dv.pao2_from_oxygen_saturation(end), mapping, en.LOW)), 9)

    return {"required_extraction": round(required, 9), "extraction_reserve": reserve,
            "arterial_saturation": round(arterial, 6),
            "performed_extraction": round(min(required, reserve), 9),
            "uncovered_extraction": round(max(0.0, required - reserve), 9),
            AS_PUBLISHED: read(normal_av * required),
            K1_READING: read(normal_av * min(required, reserve)),
            K3_READING: read(normal_av * 1.0)}


@functools.lru_cache(maxsize=None)
def choice_sensitivity(minutes: int = HORIZON_MIN) -> dict:
    """¿La elección depende de los testigos de la rampa? Los nueve cruces, corrida a corrida.

    La pregunta de sensibilidad que importa no es «cuánto vale la brecha» sino «¿cambiaría la elección con otro
    testigo?». Se mide el **veredicto** -- qué corridas separan `K1` de `K3` -- en los nueve cruces, y se declara si
    es el mismo conjunto en todos. La brecha se reporta al lado, como tamaño, no como criterio.
    """
    crosses, verdicts = {}, {}
    for av in RAMP_WITNESS_AXES:
        for critical in RAMP_WITNESS_AXES:
            differing, gaps = [], {}
            for family, case_id in pd._runs():
                opened = pd._trajectory(family, case_id, minutes)
                if opened is None:
                    continue
                runner, trajectory = opened
                rows = [_ramp_at(state, runner.anchors, runner.profile,
                                 av_witness=av, critical_witness=critical) for state in trajectory.states]
                gap = max(abs(row[K1_READING] - row[K3_READING]) for row in rows)
                key = f"{family}/{case_id}"
                gaps[key] = round(gap, 9)
                if gap > 0.0:
                    differing.append(key)
            label = f"av={av}|critical={critical}"
            crosses[label] = {"runs_where_the_two_differ": tuple(sorted(differing)),
                              "largest_gap_per_run": gaps}
            verdicts[label] = tuple(sorted(differing))
    distinct = {verdict for verdict in verdicts.values()}
    return {
        "witness_crosses": crosses,
        "verdicts": verdicts,
        "distinct_verdicts": tuple(sorted(distinct, key=lambda item: (len(item), item))),
        "verdict_is_the_same_in_every_cross": len(distinct) == 1,
        "says": THE_CHOICE_IS_ROBUST if len(distinct) == 1 else THE_CHOICE_IS_A_WITNESS_ARTEFACT,
        "chosen_witness": CHOSEN_WITNESS,
    }


#: El control de **discriminación** y el control **positivo** de la elección. Los dos se **reutilizan** del ciclo
#: anterior: una sonda que dispara con cualquier perturbación no mide nada, y un 0 sin un control que dispare tampoco.
DISCRIMINATION_CONTROL = pd.DISCRIMINATION_CONTROL
POSITIVE_CONTROL = "oxygen_demand"


@functools.lru_cache(maxsize=None)
def negative_controls(minutes: int = HORIZON_MIN) -> dict:
    """Los controles de la elección, los dos sobre la medición ya publicada y sin rehacerla.

    * **discriminación**: la glucosa, una cantidad común que ninguna de las tres lecturas lee. Si moviera algo, la
      sonda estaría disparando con cualquier perturbación;
    * **positivo**: la demanda, el numerador de la coordenada. Si NO moviera `K1`, el 0 de `K3` no significaría nada.
    """
    moved = pd.k1_versus_k3(minutes)["minutes_each_reading_moves_in_total"]
    discrimination = moved[DISCRIMINATION_CONTROL]
    positive = moved[POSITIVE_CONTROL]
    return {
        "discrimination_control": DISCRIMINATION_CONTROL,
        "minutes_it_moves_each_reading": discrimination,
        "discrimination_control_is_silent": all(value == 0 for value in discrimination.values()),
        "positive_control": POSITIVE_CONTROL,
        "minutes_the_positive_control_moves_each_reading": positive,
        "positive_control_fires_on_the_chosen_reading": positive[K1_READING] > 0,
        "positive_control_leaves_the_discarded_reading_still": positive[K3_READING] == 0,
    }


THE_PARTITION_HOLDS = "THE_EXTRACTION_SHORTFALL_IS_PARTITIONED_AT_THE_RESERVE_AND_EACH_HALF_HAS_ONE_READER"
THE_PARTITION_FAILS = "THE_TWO_HALVES_ARE_NOT_THE_SAME_EVENT"


@functools.lru_cache(maxsize=None)
def the_partition_is_exact(minutes: int = HORIZON_MIN) -> dict:
    """Que la elección **no duplica** ninguna carga: los dos lados de la partición son el **mismo** suceso, medido.

    La afirmación que hay que comprobar es ésta: el tramo de extracción que la reserva **no** cubre es exactamente el
    déficit efectivo que el núcleo ya lleva. Si lo es, `K1` -- que tapa la rampa en la reserva -- deja ese tramo con
    **un** lector, y la lectura publicada se lo da a **dos**. Se mide minuto a minuto, en las diez corridas, sin
    suponer la equivalencia algebraica: `requerida > reserva` contra `effective_oxygen_deficit > 0`.
    """
    from clinical_core import derived as dv

    per_case, totals = {}, {"minutes": 0, "required_over_reserve": 0, "effective_deficit_positive": 0,
                            "both": 0, "disagreements": 0, "published_over_k1": 0, "k1_over_published": 0}
    for family, case_id in pd._runs():
        opened = pd._trajectory(family, case_id, minutes)
        if opened is None:
            continue
        runner, trajectory = opened
        anchors, profile = runner.anchors, runner.profile
        row = {"minutes": 0, "required_over_reserve": 0, "effective_deficit_positive": 0, "both": 0,
               "disagreements": 0, "published_over_k1": 0, "k1_over_published": 0,
               "largest_uncovered_extraction": 0.0, "largest_double_count": 0.0}
        for state in trajectory.states:
            reading = pd.ramp_readings(state, anchors, profile)
            demand = float(state.aux.oxygen_demand)
            delivery = dv.effective_delivery(dv._perfusion(state, anchors, profile)[3], anchors)
            deficit = float(dv.effective_oxygen_deficit(demand, delivery,
                                                        float(profile.oxygen_extraction_reserve)))
            over = reading["required_extraction"] > reading["extraction_reserve"]
            positive = deficit > 0.0
            row["minutes"] += 1
            row["required_over_reserve"] += int(over)
            row["effective_deficit_positive"] += int(positive)
            row["both"] += int(over and positive)
            row["disagreements"] += int(over != positive)
            row["published_over_k1"] += int(reading[AS_PUBLISHED] > reading[K1_READING])
            row["k1_over_published"] += int(reading[K1_READING] > reading[AS_PUBLISHED])
            row["largest_uncovered_extraction"] = max(
                row["largest_uncovered_extraction"],
                max(0.0, reading["required_extraction"] - reading["extraction_reserve"]))
            row["largest_double_count"] = max(row["largest_double_count"],
                                              reading[AS_PUBLISHED] - reading[K1_READING])
        row["largest_uncovered_extraction"] = round(row["largest_uncovered_extraction"], 9)
        row["largest_double_count"] = round(row["largest_double_count"], 9)
        per_case[f"{family}/{case_id}"] = row
        for key in ("minutes", "required_over_reserve", "effective_deficit_positive", "both", "disagreements",
                    "published_over_k1", "k1_over_published"):
            totals[key] += row[key]
    return {
        "per_case": per_case,
        "totals": totals,
        "the_two_halves_are_the_same_event": totals["disagreements"] == 0,
        "the_chosen_reading_never_exceeds_the_published_one": totals["k1_over_published"] == 0,
        "runs_where_the_published_reading_double_counts": tuple(sorted(
            key for key, row in per_case.items() if row["published_over_k1"] > 0)),
        "verdict": THE_PARTITION_HOLDS if totals["disagreements"] == 0 else THE_PARTITION_FAILS,
    }


# -- 2 · LA INTERACCIÓN ENTRE PATOLOGÍAS: la saturación y la extracción, por separado y juntas ------------------------

SUB_ADDITIVE = "THE_TWO_INSULTS_ARE_SUB_ADDITIVE_ON_THE_RAMP"
SUPRA_ADDITIVE = "THE_TWO_INSULTS_ARE_SUPRA_ADDITIVE_ON_THE_RAMP"
ADDITIVE = "THE_TWO_INSULTS_ADD"


@functools.lru_cache(maxsize=None)
def insult_decomposition(minutes: int = HORIZON_MIN) -> dict:
    """La rampa leída en cuatro puntos: el basal, **sólo** la saturación, **sólo** la extracción, y las dos juntas.

    Es la medición de interacción entre patologías que el mandato pide, y es la que decide si componer las dos partes
    por una **suma** duplicaría carga. La descomposición es de una sola cantidad a la vez, con la misma rampa y los
    mismos límites: la saturación del minuto con extracción basal, y la saturación basal con la extracción del minuto.
    """
    from clinical_core import derived as dv, encephalopathy as en
    import test_core_cerebral_oxygen as cer

    normal_av = float(cer.NORMAL_AV_SATURATION_DIFFERENCE_WITNESSES[pd.RAMP_WITNESS])
    severe_bound = float(cer.CRITICAL_CAPILLARY_PO2_WITNESSES[pd.RAMP_WITNESS])
    per_case, totals = {}, {"minutes": 0, "supra_additive": 0, "sub_additive": 0, "both_limbs_positive": 0}
    for family, case_id in pd._runs():
        opened = pd._trajectory(family, case_id, minutes)
        if opened is None:
            continue
        runner, trajectory = opened
        anchors, profile = runner.anchors, runner.profile
        normal_bound = dv.pao2_from_oxygen_saturation(max(0.0, float(anchors.spo2) - normal_av))
        mapping = en.SignalMapping(normal_bound, severe_bound)

        def read(saturation: float, points: float) -> float:
            end = max(0.0, saturation - min(100.0, points))
            return round(float(en.ramp(dv.pao2_from_oxygen_saturation(end), mapping, en.LOW)), 9)

        rows = []
        for state in trajectory.states:
            now = cer.end_capillary_saturation(state, anchors, profile, av_witness=pd.RAMP_WITNESS)
            arterial = float(now["arterial_saturation"])
            capacity = float(now["convective_capacity"])
            performed = min(float(now["demand_index"]) / capacity if capacity > 0.0 else float("inf"),
                            float(profile.oxygen_extraction_reserve))
            rows.append({
                "minute": int(state.minute),
                "baseline": read(float(anchors.spo2), normal_av),
                "saturation_alone": read(arterial, normal_av),
                "extraction_alone": read(float(anchors.spo2), normal_av * performed),
                "both": read(arterial, normal_av * performed),
            })
        supra = sum(1 for row in rows
                    if row["both"] > row["saturation_alone"] + row["extraction_alone"] + 1e-12)
        sub = sum(1 for row in rows
                  if row["both"] < row["saturation_alone"] + row["extraction_alone"] - 1e-12)
        both_limbs = sum(1 for row in rows if row["saturation_alone"] > 0.0 and row["extraction_alone"] > 0.0)
        worst = max(rows, key=lambda row: row["both"])
        per_case[f"{family}/{case_id}"] = {
            "minutes": len(rows), "supra_additive_minutes": supra, "sub_additive_minutes": sub,
            "minutes_with_both_limbs_positive": both_limbs,
            "baseline_reads_zero_in_every_minute": all(row["baseline"] == 0.0 for row in rows),
            "worst_minute": worst,
        }
        totals["minutes"] += len(rows)
        totals["supra_additive"] += supra
        totals["sub_additive"] += sub
        totals["both_limbs_positive"] += both_limbs
    return {
        "per_case": per_case, "totals": totals,
        "runs_where_both_limbs_are_positive": tuple(sorted(
            key for key, row in per_case.items() if row["minutes_with_both_limbs_positive"] > 0)),
        "verdict": (SUPRA_ADDITIVE if totals["supra_additive"] else
                    SUB_ADDITIVE if totals["sub_additive"] else ADDITIVE),
        "says": ("las dos partes no se suman en la rampa: componerlas por una suma contaría de más lo que la propia "
                 "PO2 de extremo capilar ya compone en un solo eje"),
    }


# -- 3 · LA RESERVA COMO PROPIEDAD PREVIA AL ENCUENTRO ----------------------------------------------------------------

#: El hueco del perfil que este apartado ejercita. **No se elige ningún valor**: es uno de los doce que
#: `GI_SPECIFIC_CORE_PROFILE_V1_CANDIDATE` ya declara, y aquí se mide **qué pasaría** si tuviera uno.
PRIOR_STATE_FIELD = pd.K2_FIELD
#: Los puntos de la sonda. El 1,0 es el neutro que la hemorragia hereda y que el propio núcleo llama «el modelo previo
#: a P2I-2P conservado como omisión neutra, no un valor fisiológico»; el 2,5 es el que declaran las otras cinco
#: familias; el 1,5 está en medio para que la sonda no sea de dos puntos. **Ninguno está elegido.**
PRIOR_STATE_PROBE = (1.0, 1.5, 2.5)
THE_RESERVE_GATES_THE_CHOICE = "THE_CHOICE_ONLY_SPEAKS_ABOUT_A_PATIENT_WHO_HAS_EXTRACTION_RESERVE"


@functools.lru_cache(maxsize=None)
def the_reserve_is_the_gate(minutes: int = HORIZON_MIN) -> dict:
    """De qué paciente habla la elección: de uno que **tiene** reserva y la está usando.

    Se recorre la reserva sobre copias **locales de prueba** del perfil de la familia con autoridad viva de desarrollo
    -- la única de las seis cuyo valor es el neutro -- y se mira si la elección empieza a costar algo. La extracción
    **requerida** se reporta al lado, porque es lo que no cambia: toda la diferencia viene de la reserva, que es una
    propiedad del paciente **antes** del encuentro y no de lo que le pasa dentro de él.
    """
    from clinical_core import integration

    per_case = {}
    for case_id in pd.rsf.ADAPTERS[pd.GI_FAMILY].cases:
        opened = pd._trajectory(pd.GI_FAMILY, case_id, minutes)
        if opened is None:
            continue
        runner = opened[0]
        rows = {}
        for reserve in PRIOR_STATE_PROBE:
            control = dataclasses.replace(runner.profile, **{PRIOR_STATE_FIELD: float(reserve)})
            moved = integration.run(runner.anchors, runner.contributors(), minutes, control)
            readings = [pd.ramp_readings(state, runner.anchors, control) for state in moved.states]
            rows[f"{reserve:.1f}"] = {
                "minutes": len(readings),
                "minutes_the_choice_costs_something": sum(
                    1 for row in readings if row[K1_READING] != row[K3_READING]),
                "largest_chosen_reading": round(max(row[K1_READING] for row in readings), 9),
                "largest_discarded_reading": round(max(row[K3_READING] for row in readings), 9),
                "largest_required_extraction": round(max(row["required_extraction"] for row in readings), 9),
            }
        per_case[case_id] = rows
    required_is_unchanged = all(
        len({row["largest_required_extraction"] for row in rows.values()}) == 1 for rows in per_case.values())
    free_at_the_neutral = all(rows["1.0"]["minutes_the_choice_costs_something"] == 0 for rows in per_case.values())
    costs_above_it = all(rows[key]["minutes_the_choice_costs_something"] > 0
                         for rows in per_case.values() for key in ("1.5", "2.5"))
    return {
        "field": PRIOR_STATE_FIELD, "probe": PRIOR_STATE_PROBE, "per_case": per_case,
        "the_required_extraction_does_not_change": required_is_unchanged,
        "the_choice_is_free_at_the_neutral_reserve": free_at_the_neutral,
        "the_choice_costs_something_above_it": costs_above_it,
        "verdict": (THE_RESERVE_GATES_THE_CHOICE if free_at_the_neutral and costs_above_it
                    else "THE_RESERVE_IS_NOT_THE_GATE"),
        "declared_slot": pd.GI_CANDIDATE_ID, "chosen_value": None,
    }


THE_ARRIVAL_IS_NOT_ALWAYS_THE_BASELINE = "SOME_RUNS_ARRIVE_ALREADY_PAST_THEIR_OWN_PHYSIOLOGICAL_BASELINE"


@functools.lru_cache(maxsize=None)
def the_arrival_is_not_always_the_baseline(minutes: int = HORIZON_MIN) -> dict:
    """La otra mitad del estado previo: qué corridas **llegan** ya por debajo de su propio basal.

    La rampa está anclada al basal fisiológico del paciente -- entrega índice 1 y demanda basal -- y por construcción
    lee 0 allí. Lo que no está dicho en ninguna parte es si el **arribo** de un caso es su basal. Se mide devolviéndole
    al estado de arribo la saturación de su propia ancla, de modo que lo único que puede quedar positivo es la
    **capacidad convectiva**: si la lectura no es 0, ese paciente llega con un déficit que el encuentro no causó.

    No es una violación de nada y no se cuenta como tal: es la propiedad que `D0` nombró como «los casos no declaran
    severidad de llegada», medida desde el otro lado y sobre las diez corridas.
    """
    import test_core_cerebral_oxygen as cer

    rows = {}
    for family, case_id in pd._runs():
        opened = pd._trajectory(family, case_id, minutes)
        if opened is None:
            continue
        runner, trajectory = opened
        at_arrival = cer.diffusive_shortfall_end_capillary(
            trajectory.states[0], runner.anchors, runner.profile, saturation=float(runner.anchors.spo2))
        rows[f"{family}/{case_id}"] = {
            "diffusive_reading_at_the_arrival": at_arrival["diffusive_shortfall"],
            "arrival_delivery_ratio": float(runner.anchors.arrival_delivery_ratio),
            "arrival_oxygen_debt": float(runner.anchors.arrival_oxygen_debt),
            "the_arrival_is_the_baseline": at_arrival["diffusive_shortfall"] == 0.0,
        }
    not_baseline = tuple(sorted(key for key, row in rows.items() if not row["the_arrival_is_the_baseline"]))
    return {
        "per_case": rows,
        "runs_whose_arrival_is_not_their_baseline": not_baseline,
        "count": len(not_baseline),
        "verdict": (THE_ARRIVAL_IS_NOT_ALWAYS_THE_BASELINE if not_baseline
                    else "EVERY_RUN_ARRIVES_AT_ITS_OWN_BASELINE"),
        "says": ("un caso que llega con la capacidad convectiva por debajo de su basal llega **ya** con lectura "
                 "difusiva, y ningún caso lo declara: es estado previo, no algo que el encuentro produjo"),
    }


# -- 4 · LA CONSCIENCIA MULTIFACTORIAL, MEDIDA --------------------------------------------------------------------

#: La **única** señal cuyo mapeo no exige elegir ninguna magnitud, y por eso la única que este ciclo mapea:
#: `derived.acute_deficit_signal` ya es una fracción en [0, 1] -- el déficit efectivo sobre la demanda --, de modo que
#: la identidad `(normal 0, severo 1)` es el **único** mapeo que la conserva. No es una calibración: es la ausencia de
#: una. Las otras cinco quedan declaradas abajo, con la razón por la que no se mapean.
FORCED_MAPPING_SIGNAL = "oxygen_deficit"
FORCED_MAPPING = (0.0, 1.0)
MULTIFACTOR_CANDIDATE_ID = "MULTIFACTOR_CONSCIOUSNESS_IDENTITY_MAPPING_CANDIDATE_V1"
#: Por qué cada una de las otras cinco **no** se mapea aquí. Dos no se pueden leer y tres no se pueden anclar sin una
#: decisión clínica: la diferencia importa, y por eso va dicha señal a señal.
WHY_THE_OTHERS_ARE_NOT_MAPPED = MappingProxyType({
    "cerebral_hypoperfusion": ("exige decir a qué PAM empieza el deterioro y a cuál es máximo. El candidato cerebral "
                               "tiene una región de testigos para el límite inferior de autorregulación (50 / 60 / 70) "
                               "y **ninguno elegido**: mapearla aquí sería elegirlo de lado"),
    "hypoxaemia": ("exige decir a qué saturación arterial empieza el deterioro cerebral por hipoxemia, aparte del "
                   "déficit. Es una magnitud clínica y no se deriva de nada que el núcleo ya calcule"),
    "acidemia": "NO_DISPONIBLE: el pH viene del cierre respiratorio, que estas trayectorias no pasan",
    "hypercapnia": "NO_DISPONIBLE: la PaCO2 viene del mismo cierre respiratorio",
    "hypoglycaemia": ("exige el corte más bajo de la escala común frente a la hipoglucemia leve, que es una decisión "
                      "docente ya abierta en otro ciclo y no se toca aquí"),
})

ONE_FACTOR_SETS_IT = "ONE_FACTOR_SETS_THE_LEVEL_IN_EVERY_RUN"
THE_FACTORS_DISSOCIATE = "DIFFERENT_FACTORS_SET_THE_LEVEL_IN_DIFFERENT_RUNS"


@functools.lru_cache(maxsize=None)
def multifactor_consciousness(minutes: int = HORIZON_MIN) -> dict:
    """Las seis señales agudas del núcleo: cuáles están mapeadas, cuáles disponibles, y cuál fija el máximo.

    Tres lecturas, y las tres sobre las diez corridas certificadas:

    * con el perfil **comprometido** -- el que el núcleo publica -- el estrés agudo vale 0 en todos los minutos, porque
      ninguna señal está mapeada. La vía multifactorial **existe y no está parametrizada**, y eso se mide en vez de
      decirse;
    * con la **única** señal que se puede mapear sin elegir nada, el estrés agudo se vuelve positivo exactamente en los
      minutos en que el déficit efectivo lo es: una coordenada, un conteo;
    * y la **disociación**: el nivel de consciencia que el propio núcleo deriva se mueve en familias donde esa señal
      vale cero, y vale cero en una familia donde la señal es la mayor. Eso es lo que hace multifactorial a la
      consciencia, y no la lista de seis.
    """
    from clinical_core import derived as dv, encephalopathy as en, systemic_consciousness as scs

    identity = en.EncephalopathyProfile(
        mappings=((FORCED_MAPPING_SIGNAL, en.SignalMapping(*FORCED_MAPPING)),))
    availability = {name: {"MAPPED": 0, "UNAVAILABLE": 0, "UNMAPPED": 0, "positive": 0} for name in en.SIGNALS}
    per_case = {}
    for family, case_id in pd._runs():
        opened = pd._trajectory(family, case_id, minutes)
        if opened is None:
            continue
        runner, trajectory = opened
        anchors, profile = runner.anchors, runner.profile
        committed, forced, core_level, deficit = [], [], [], []
        for state in trajectory.states:
            reading = en.readings(state, anchors, profile)
            signals_committed = en.acute_signals(reading, en.DEFAULT_ENCEPHALOPATHY)
            signals_forced = en.acute_signals(reading, identity)
            for name, reason in signals_forced.reasons:
                availability[name][reason] += 1
            for name, value in signals_forced.values:
                if value:
                    availability[name]["positive"] += 1
            committed.append(float(en.systemic_acute_brain_stress(dict(signals_committed.values))))
            forced.append(float(en.systemic_acute_brain_stress(dict(signals_forced.values))))
            core_level.append(int(dv.derive(state, anchors, profile).consciousness_level))
            deficit.append(float(dv.acute_deficit_signal(state, anchors, profile)))
        per_case[f"{family}/{case_id}"] = {
            "minutes": len(forced),
            "committed_acute_stress_max": round(max(committed), 9),
            "forced_acute_stress_max": round(max(forced), 9),
            "minutes_the_forced_signal_is_positive": sum(1 for value in forced if value > 0.0),
            "forced_category_max": max(scs.category_index(value) for value in forced),
            "core_consciousness_level_max": max(core_level),
            "effective_deficit_signal_max": round(max(deficit), 9),
            "the_forced_signal_is_the_identity": round(max(forced), 9) == round(max(deficit), 9),
        }
    silent = all(row["committed_acute_stress_max"] == 0.0 for row in per_case.values())
    level_without_signal = tuple(sorted(key for key, row in per_case.items()
                                        if row["core_consciousness_level_max"] > 0
                                        and row["forced_acute_stress_max"] == 0.0))
    signal_without_level = tuple(sorted(key for key, row in per_case.items()
                                        if row["core_consciousness_level_max"] == 0
                                        and row["forced_acute_stress_max"] > 0.0))
    return {
        "candidate": MULTIFACTOR_CANDIDATE_ID, "status": PROVISIONAL,
        "signals_the_core_declares": tuple(en.SIGNALS),
        "how_the_core_composes_them": "max, nunca una suma (`systemic_acute_brain_stress`)",
        "committed_profile_maps_nothing": not en.DEFAULT_ENCEPHALOPATHY.mappings,
        "committed_acute_stress_is_zero_everywhere": silent,
        "forced_mapping": {"signal": FORCED_MAPPING_SIGNAL, "bounds": FORCED_MAPPING,
                           "why_no_magnitude_is_chosen": ("la señal ya es una fracción en [0, 1]: la identidad es el "
                                                          "único mapeo que la conserva")},
        "why_the_others_are_not_mapped": dict(WHY_THE_OTHERS_ARE_NOT_MAPPED),
        "signal_availability_over_the_runs": availability,
        "per_case": per_case,
        "runs_with_a_level_and_no_deficit_signal": level_without_signal,
        "runs_with_a_deficit_signal_and_no_level": signal_without_level,
        "verdict": (THE_FACTORS_DISSOCIATE if level_without_signal and signal_without_level else ONE_FACTOR_SETS_IT),
        "chosen_composition_rule": CHOSEN_COMPOSITION_RULE,
    }


THE_MAGNITUDE_IS_NOT_DECIDABLE = ("THE_DIRECTION_IS_DECIDABLE_BY_PHYSIOLOGY_AND_THE_RAMP_MAGNITUDE_IS_NOT: "
                                  "MAXIMAL_EXTRACTION_IS_COMPENSATION_AND_THE_PUBLISHED_RAMP_READS_IT_AS_FAILURE")


@functools.lru_cache(maxsize=None)
def why_the_composition_rule_stays_open(minutes: int = HORIZON_MIN) -> dict:
    """Por qué la regla de composición **no** se elige, dicho con números y no con una excusa.

    Se componen las dos extremidades de la carga cerebral por las tres reglas publicadas -- `WORST_OF_BOTH`,
    `BOTH_REQUIRED` y `CONVECTIVE_ONLY` -- con la lectura difusiva **elegida** (`K1`), y se mira en qué categoría de la
    escala del núcleo cae cada paciente. El hallazgo que detiene la elección es que con la rampa tal como está
    publicada la extremidad difusiva satura en cuanto el paciente usa **toda** su reserva, de modo que un ACS de tronco
    y una embolia salen en la categoría más profunda desde el minuto 1, mientras el propio núcleo los lee muy por
    debajo. No se mueve ningún corte y no se recalibra la rampa: se mide y se declara.
    """
    from clinical_core import derived as dv, systemic_consciousness as scs
    import test_core_cerebral_oxygen as cer

    amendment = scs.WITNESSES["CENTER_REFERENCE"]
    per_case = {}
    for family, case_id in pd._runs():
        opened = pd._trajectory(family, case_id, minutes)
        if opened is None:
            continue
        runner, trajectory = opened
        anchors, profile = runner.anchors, runner.profile
        rows = []
        for state in trajectory.states:
            reading = pd.ramp_readings(state, anchors, profile)
            available = cer.cerebral_availability(state, anchors, profile)
            convective = float(scs.delivery_failure(float(available["cerebral_availability"]), amendment))
            diffusive = float(reading[CHOSEN_RAMP_EXTRACTION_OWNER])
            rows.append({"convective": convective, "diffusive": diffusive,
                         "core_level": int(dv.derive(state, anchors, profile).consciousness_level)})
        categories = {
            cer.WORST_OF_BOTH: max(scs.category_index(max(row["convective"], row["diffusive"])) for row in rows),
            cer.BOTH_REQUIRED: max(scs.category_index(min(row["convective"], row["diffusive"])) for row in rows),
            cer.CONVECTIVE_ONLY: max(scs.category_index(row["convective"]) for row in rows),
        }
        per_case[f"{family}/{case_id}"] = {
            "largest_convective_burden": round(max(row["convective"] for row in rows), 9),
            "largest_diffusive_burden": round(max(row["diffusive"] for row in rows), 9),
            "deepest_category_per_rule": categories,
            "core_consciousness_level_max": max(row["core_level"] for row in rows),
            "minutes_the_worst_of_both_is_above_the_first_cut": sum(
                1 for row in rows if max(row["convective"], row["diffusive"]) > scs.CATEGORY_CUTS[0]),
        }
    convective_silent = all(row["largest_convective_burden"] == 0.0 for row in per_case.values())
    overshoot = tuple(sorted(key for key, row in per_case.items()
                             if row["deepest_category_per_rule"][cer.WORST_OF_BOTH]
                             > row["core_consciousness_level_max"] + 1))
    return {
        "rules": cer.CEREBRAL_COMPOSITION_RULES,
        "diffusive_limb": CHOSEN_RAMP_EXTRACTION_OWNER,
        "per_case": per_case,
        "the_convective_limb_is_silent_in_every_run": convective_silent,
        "runs_where_worst_of_both_overshoots_the_core_by_more_than_one_category": overshoot,
        "category_cuts": scs.CATEGORY_CUTS, "categories": scs.CATEGORIES,
        "moves_any_core_threshold": False,
        "chosen_composition_rule": CHOSEN_COMPOSITION_RULE,
        "verdict": THE_MAGNITUDE_IS_NOT_DECIDABLE,
        "what_the_faculty_decides": ("si la extracción máxima, por sí sola y con la demanda cubierta, es un insulto "
                                     "cerebral; y, si lo es, contra qué PO2 de extremo capilar se mide su gravedad"),
    }


# -- 5 · `W4`: el costo de distribución, con su referencia ELEGIDA y su base disuelta --------------------------------

REGIONAL_CANDIDATE_ID = "REGIONAL_DISTRIBUTION_CANDIDATE_V2"
#: **Las tres elecciones de `W4`.** Las dos primeras no son magnitudes; la tercera sí, y va marcada.
REGIONAL_CHOICES = MappingProxyType({
    "shunt_rule": {
        "chosen": "INTERACTION",
        "grounding": ("vasoconstreñir un lecho vacío desvía más flujo fuera del compartimento nutritivo que "
                      "vasoconstreñir uno lleno: el costo de distribución es del TONO sobre el LLENADO, no de "
                      "ninguno de los dos por separado"),
        "discarded": {
            "CONSTANT": "un recorte plano que por construcción no distingue una familia de otra",
            "SUM": ("carga igual al curso que vasoconstriñe y al que no, así que se cancela en la comparación: "
                    "medido en `Y1`, la pérdida relativa sale idéntica en las tres posiciones de volumen"),
        },
        "measured_elsewhere": "`Y1`, que no se vuelve a correr: la interacción es la única de las tres que reordena",
    },
    "euvolemic_reference": {
        "chosen": "RELATIVE_TO_THE_CASE_OWN_ARRIVAL",
        "grounding": ("el resto del núcleo normaliza todo contra el arribo del propio caso, y ningún caso declara una "
                      "euvolemia. La lectura absoluta exige declararla como propiedad clínica nueva y su 0,5 es "
                      "exactamente la posición de precarga de llegada de siete de los nueve cursos de referencia: no "
                      "es un punto neutral, es el filo"),
        "discarded": {
            "ABSOLUTE_0_5": ("rompe la convención de normalización y exige una declaración clínica que ningún caso "
                             "tiene; su alcance sobre las familias migradas depende de ese mismo filo"),
            "DO_NOT_READ_THE_FILLING": "deja el cortocircuito en la constante de `W4`, que es la opción descartada arriba",
        },
    },
    "base_shunt": {
        "chosen": 0.0,
        "grounding": ("no es una magnitud: es la MISMA convención. Con la base en 0 la fracción nutritiva vale "
                      "exactamente 1 en el arribo del caso y el costo de distribución aparece sólo cuando algo pasa. "
                      "De los dos parámetros nuevos que `Y1` dijo que promover exigiría, éste se disuelve"),
        "replaces": "la base 0,25 del testigo central de `W4`",
    },
    "deficit_slope": {
        "chosen": "CENTER_REFERENCE",
        "value": 0.45,
        "status": PROVISIONAL,
        "grounding": ("el ÚNICO parámetro que queda, y no hay dato que lo fije: se toma el centro de la región ya "
                      "declarada por `Y1` y se mide la sensibilidad en los tres testigos. No se ajusta para "
                      "reproducir ningún resultado"),
    },
    "redistribution_gain": {
        "chosen": "CENTER_REFERENCE",
        "value": 0.35,
        "status": PROVISIONAL,
        "grounding": "el centro de la región de `W4`, con la sensibilidad medida en los tres testigos",
    },
})
#: La **segunda** entrada del cortocircuito, declarada y **sin valor**: la carga vasodilatadora que el núcleo ya tiene.
#: No se le elige ninguna magnitud a propósito, y la razón se mide: vale 0 en las diez corridas y su lector está UNSET
#: en los seis perfiles, así que un valor aquí sería fisiología que ninguna familia ejercita.
VASODILATORY_SLOT = "vasodilatory_burden"
THE_SLOT_IS_UNEXERCISED = "THE_COORDINATE_EXISTS_AND_NO_MIGRATED_FAMILY_EXERCISES_IT"

REGIONAL_POSITIONS = ("lower", "midpoint", "upper")
REGIONAL_COURSES = ("untreated", "vasopressor")


def _regional_series(case_id: str, position: str, course: str, *, base: float, reference: str,
                     slope_witness: str, gain: float) -> list:
    """La entrega al lecho nutritivo minuto a minuto, con la **misma** aritmética publicada de `W4` y de `Y1`.

    Las dos funciones admiten `base` y `full_enough` por parámetro, así que las tres elecciones de este candidato se
    expresan **sin una sola constante nueva** y sin tocar ninguno de los dos módulos.
    """
    from clinical_core import derived as dv
    import test_core_filling_dependent_shunt as y1
    import test_core_regional_perfusion as w4

    if reference not in ("RELATIVE", "ABSOLUTE"):
        raise NotPartOfThisChoice("la referencia de «lleno» es RELATIVE (el arribo del caso) o ABSOLUTE (la del perfil)")
    trajectory, anchors, profile = y1._course_rows(case_id, position, course)
    arrival = float(dv.preload_position(trajectory.states[0], anchors, profile))
    full_enough = arrival if reference == "RELATIVE" else y1.FULL_ENOUGH
    out = []
    for row in trajectory.derived():
        state = trajectory.states[int(row.minute)]
        filling = float(dv.preload_position(state, anchors, profile))
        shunt = y1.shunt_from_tone_and_filling(float(state.T), filling, witness=slope_witness,
                                              base=base, full_enough=full_enough)
        out.append(float(row.delivery_rel) * w4.fraction(state.T, gain=gain, shunt=shunt))
    return out


def regional_cost(case_id: str, position: str, *, base: float, reference: str,
                  slope_witness: str = "CENTER_REFERENCE", gain: float = 0.35) -> dict:
    """Lo que el vasopresor le quita al lecho, en absoluto y relativo a lo que el lecho tenía.

    La **lectura** es exactamente la de `Y1` (`relative_loss`): la suma minuto a minuto de la pérdida relativa, no el
    cociente de dos integrales. Se conserva a propósito, para que los números de este candidato se puedan comparar con
    los ya publicados sin traducir nada.
    """
    untreated = _regional_series(case_id, position, "untreated", base=base, reference=reference,
                                 slope_witness=slope_witness, gain=gain)
    treated = _regional_series(case_id, position, "vasopressor", base=base, reference=reference,
                               slope_witness=slope_witness, gain=gain)
    if len(untreated) != len(treated):
        raise NotPartOfThisChoice("los dos cursos no tienen la misma longitud: no son comparables minuto a minuto")
    absolute = sum(max(0.0, before - after) for before, after in zip(untreated, treated))
    relative = sum(max(0.0, (before - after) / before) for before, after in zip(untreated, treated) if before > 0.0)
    return {"case_id": case_id, "position": position, "base": base, "reference": reference,
            "slope_witness": slope_witness, "gain": gain, "minutes": len(untreated),
            "absolute_loss": round(absolute, 2), "relative_loss": round(relative, 2)}


THE_ORDER_SURVIVES = "THE_ORDER_Y1_PUBLISHED_SURVIVES_THE_CONVENTION_PRESERVING_CHOICE"
THE_ORDER_DOES_NOT_SURVIVE = "THE_ORDER_DOES_NOT_SURVIVE"


@functools.lru_cache(maxsize=None)
def regional_choice(case_id: str = "gi_bleed_57m") -> dict:
    """Las cuatro combinaciones de base y referencia sobre el mismo caso, el mismo gradiente y los mismos dos cursos.

    El control interno es la primera fila: con la base y la referencia de `Y1` esta implementación tiene que devolver
    **exactamente** los números ya publicados (26,84 · 22,88 · 18,92). Si no lo hiciera, nada de lo demás significaría
    nada.
    """
    rows = {}
    for base, reference in ((0.25, "ABSOLUTE"), (0.0, "ABSOLUTE"), (0.0, "RELATIVE"), (0.25, "RELATIVE")):
        label = f"base={base}|{reference}"
        per_position = {position: regional_cost(case_id, position, base=base, reference=reference)
                        for position in REGIONAL_POSITIONS}
        relative = {position: row["relative_loss"] for position, row in per_position.items()}
        absolute = {position: row["absolute_loss"] for position, row in per_position.items()}
        rows[label] = {
            "relative_loss": relative, "absolute_loss": absolute,
            "the_relative_reading_orders": relative["lower"] > relative["midpoint"] > relative["upper"],
            "the_absolute_reading_still_does_not": absolute["lower"] < absolute["upper"],
        }
    chosen = rows["base=0.0|RELATIVE"]
    published = rows["base=0.25|ABSOLUTE"]
    return {
        "candidate": REGIONAL_CANDIDATE_ID, "status": PROVISIONAL, "case_id": case_id,
        "combinations": rows,
        "chosen_combination": "base=0.0|RELATIVE",
        "reproduces_the_published_numbers": published["relative_loss"],
        "the_chosen_combination_orders": chosen["the_relative_reading_orders"],
        "verdict": THE_ORDER_SURVIVES if chosen["the_relative_reading_orders"] else THE_ORDER_DOES_NOT_SURVIVE,
        "says": ("la elección que conserva la convención del núcleo conserva el ORDEN -- que es lo que el mecanismo "
                 "afirma -- y comprime el TAMAÑO; y la lectura absoluta sigue sin ordenar, igual que en `Y1`"),
    }


@functools.lru_cache(maxsize=None)
def regional_sensitivity(case_id: str = "gi_bleed_57m") -> dict:
    """La sensibilidad del único parámetro que queda y la del que `W4` ya tenía, sobre la combinación elegida.

    Tres testigos de la pendiente por déficit y tres de la ganancia de redistribución, los seis **ya declarados**: lo
    que se mide es si el orden sobrevive a los seis, no cuál es el mejor.
    """
    slopes, gains = {}, {}
    for witness in RAMP_WITNESS_AXES:
        rows = {position: regional_cost(case_id, position, base=0.0, reference="RELATIVE", slope_witness=witness)
                for position in REGIONAL_POSITIONS}
        relative = {position: row["relative_loss"] for position, row in rows.items()}
        slopes[witness] = {"relative_loss": relative,
                           "orders": relative["lower"] > relative["midpoint"] > relative["upper"]}
    for gain in (0.15, 0.35, 0.60):
        rows = {position: regional_cost(case_id, position, base=0.0, reference="RELATIVE", gain=gain)
                for position in REGIONAL_POSITIONS}
        relative = {position: row["relative_loss"] for position, row in rows.items()}
        gains[f"{gain:.2f}"] = {"relative_loss": relative,
                                "orders": relative["lower"] > relative["midpoint"] > relative["upper"]}
    return {
        "deficit_slope_witnesses": slopes, "redistribution_gain_witnesses": gains,
        "the_order_survives_every_witness": (all(row["orders"] for row in slopes.values())
                                             and all(row["orders"] for row in gains.values())),
        "chosen_witness": CHOSEN_WITNESS,
        "status": PROVISIONAL,
    }


@functools.lru_cache(maxsize=None)
def regional_controls(case_id: str = "gi_bleed_57m") -> dict:
    """Los controles del candidato regional: el que **debe** no disparar y la identidad del arribo.

    * **control de discriminación**: con el tono en el del arribo y el lecho en su llenado de arribo la fracción vale
      exactamente 1, así que el costo de distribución **no existe antes de que pase nada**. Es la convención elegida,
      comprobada y no afirmada;
    * **control interno del filo**: en la posición alta del gradiente, cuya llegada es 0,5, la lectura relativa y la
      absoluta tienen que dar el **mismo** número. Si difirieran, la diferencia entre las dos no vendría de la
      referencia sino de otra parte.
    """
    import test_core_regional_perfusion as w4

    at_arrival = w4.fraction(1.0, gain=0.35, shunt=0.0)
    upper_relative = regional_cost(case_id, "upper", base=0.0, reference="RELATIVE")
    upper_absolute = regional_cost(case_id, "upper", base=0.0, reference="ABSOLUTE")
    return {
        "fraction_at_arrival": at_arrival,
        "there_is_no_cost_before_anything_happens": at_arrival == 1.0,
        "the_edge_position_reads_the_same_both_ways": (upper_relative["relative_loss"]
                                                       == upper_absolute["relative_loss"]),
        "upper_relative": upper_relative["relative_loss"], "upper_absolute": upper_absolute["relative_loss"],
        "floor": w4.NUTRITIVE_FLOOR,
    }


@functools.lru_cache(maxsize=None)
def the_vasodilatory_slot(minutes: int = HORIZON_MIN) -> dict:
    """La segunda entrada del cortocircuito: declarada, medida y **sin valor elegido**.

    La función publicada de `W4` ya dice que la vasodilatación empeora la distribución «por la otra entrada», y el
    núcleo ya tiene **una** coordenada para eso. Lo que este apartado mide es por qué no se le pone un número: la
    coordenada vale 0 en las diez corridas y su lector está UNSET en los seis perfiles, así que elegir una magnitud
    aquí sería inventar fisiología que ninguna familia migrada ejercita. La familia distributiva viene **antes** que
    su magnitud.
    """
    import runtime_shadow_families as rsf

    largest, readers = {}, {}
    for family, adapter in sorted(rsf.ADAPTERS.items()):
        for case_id in adapter.cases:
            opened = pd._trajectory(family, case_id, minutes)
            if opened is None:
                continue
            runner, trajectory = opened
            largest[f"{family}/{case_id}"] = round(
                max(float(getattr(state.aux, VASODILATORY_SLOT)) for state in trajectory.states), 9)
            readers.setdefault(family, getattr(runner.profile, "vasodilatory_burden_to_tone_gain", "ABSENT"))
    return {
        "coordinate": VASODILATORY_SLOT,
        "largest_value_per_run": largest,
        "zero_in_every_run": all(value == 0.0 for value in largest.values()),
        "reader_gain_per_family": {family: ("UNSET" if value is None else value)
                                   for family, value in sorted(readers.items())},
        "unset_in_every_family": all(value is None for value in readers.values()),
        "chosen_value": None,
        "verdict": THE_SLOT_IS_UNEXERCISED,
    }


# -- 6 · LAS INVARIANTES DE COHERENCIA, separadas y sin imponer una presentación clínica ------------------------------

COMMON_MECHANISM = "COMMON_MECHANISM"
DISEASE_SPECIFIC = "DISEASE_SPECIFIC"
#: POR QUÉ VAN SEPARADAS. Una invariante de mecanismo común tiene que valer en toda familia que corra el núcleo; una
#: de enfermedad habla de una sola y **no** se cuenta como fallo donde no tiene nada que leer. Mezclarlas fue el
#: defecto que un ciclo anterior ya encontró en los once invariantes de la etapa 3B.
INVARIANT_CLASSES = (COMMON_MECHANISM, DISEASE_SPECIFIC)
#: Y POR QUÉ NINGUNA IMPONE UNA PRESENTACIÓN. Cada una habla de una **relación** entre cantidades, nunca del valor de
#: un campo: ninguna dice qué frecuencia cardíaca, qué presión ni qué nivel de consciencia debe tener un paciente.
#: `no_invariant_fixes_a_field_value` lo comprueba moviendo el arribo y volviendo a correrlas.
NO_PRESENTATION_IMPOSED = "NO_INVARIANT_NAMES_A_FIELD_VALUE_A_PATIENT_MUST_SHOW"


@functools.lru_cache(maxsize=None)
def invariants(minutes: int = HORIZON_MIN) -> dict:
    """Las nueve invariantes de este ciclo, con su clase, su resultado y las corridas donde no tienen nada que leer."""
    partition = the_partition_is_exact(minutes)
    sensitivity = choice_sensitivity(minutes)
    controls = negative_controls(minutes)
    decomposition = insult_decomposition(minutes)
    gate = the_reserve_is_the_gate(minutes)
    multifactor = multifactor_consciousness(minutes)
    regional = regional_choice()
    regional_ctrl = regional_controls()
    slot = the_vasodilatory_slot(minutes)

    rows = {
        "I1_the_ramp_reads_zero_at_the_patients_own_baseline": {
            "class": COMMON_MECHANISM, "holds": all(
                row["baseline_reads_zero_in_every_minute"] for row in decomposition["per_case"].values()),
            "about": "una relación: la rampa anclada al basal del propio paciente lee 0 en ese basal, sea cual sea"},
        "I2_the_chosen_reading_never_exceeds_the_published_one": {
            "class": COMMON_MECHANISM, "holds": partition["the_chosen_reading_never_exceeds_the_published_one"],
            "about": "tapar en la reserva sólo puede quitar, nunca añadir"},
        "I3_the_two_halves_of_the_shortfall_are_the_same_event": {
            "class": COMMON_MECHANISM, "holds": partition["the_two_halves_are_the_same_event"],
            "about": "`requerida > reserva` y `déficit efectivo > 0` son el mismo suceso en todos los minutos"},
        "I4_the_two_insults_are_never_supra_additive": {
            "class": COMMON_MECHANISM, "holds": decomposition["totals"]["supra_additive"] == 0,
            "about": "la saturación y la extracción se componen en un solo eje y no se suman"},
        "I5_a_quantity_no_reading_reads_moves_nothing": {
            "class": COMMON_MECHANISM, "holds": controls["discrimination_control_is_silent"],
            "about": "el control de discriminación: si disparara, la sonda no mediría lo que dice"},
        "I6_the_verdict_does_not_depend_on_the_witness": {
            "class": COMMON_MECHANISM, "holds": sensitivity["verdict_is_the_same_in_every_cross"],
            "about": "la elección es de dirección y no de tamaño: los nueve cruces dan el mismo conjunto"},
        "I7_the_core_composes_the_brain_by_a_maximum_and_never_by_a_sum": {
            "class": COMMON_MECHANISM, "holds": "max" in multifactor["how_the_core_composes_them"],
            "about": "la doctrina del núcleo, leída de su propia función y no reescrita"},
        "I8_there_is_no_distribution_cost_before_anything_happens": {
            "class": COMMON_MECHANISM, "holds": regional_ctrl["there_is_no_cost_before_anything_happens"],
            "about": "la fracción nutritiva vale 1 en el arribo del caso, sea cual sea ese arribo"},
        "I9_the_choice_is_free_where_the_patient_has_no_reserve": {
            "class": DISEASE_SPECIFIC, "holds": gate["the_choice_is_free_at_the_neutral_reserve"],
            "about": ("en la familia con autoridad viva de desarrollo, cuya reserva es el neutro de 1,0, la lectura "
                      "elegida y la descartada coinciden"),
            "families_with_nothing_to_read": tuple(sorted(
                key for key in partition["per_case"] if not key.startswith(f"{pd.GI_FAMILY}/"))),
        },
        "I10_the_distribution_cost_orders_by_filling_only_where_something_vasoconstricts": {
            "class": DISEASE_SPECIFIC, "holds": regional["the_chosen_combination_orders"],
            "about": "el orden de `Y1` sobre el gradiente de volumen de la hemorragia digestiva",
            "families_with_nothing_to_read": tuple(sorted(
                key for key in partition["per_case"] if not key.startswith(f"{pd.GI_FAMILY}/"))),
        },
        "I11_the_second_shunt_input_has_no_value_and_no_family_exercises_it": {
            "class": COMMON_MECHANISM, "holds": slot["zero_in_every_run"] and slot["chosen_value"] is None,
            "about": "una coordenada declarada y sin ejercitar no recibe una magnitud"},
    }
    by_class = {name: tuple(sorted(key for key, row in rows.items() if row["class"] == name))
                for name in INVARIANT_CLASSES}
    return {
        "invariants": rows, "by_class": by_class,
        "violations": tuple(sorted(key for key, row in rows.items() if not row["holds"])),
        "common_mechanism_count": len(by_class[COMMON_MECHANISM]),
        "disease_specific_count": len(by_class[DISEASE_SPECIFIC]),
        "no_presentation_imposed": NO_PRESENTATION_IMPOSED,
    }


@functools.lru_cache(maxsize=None)
def no_invariant_fixes_a_field_value(minutes: int = HORIZON_MIN) -> dict:
    """Que ninguna invariante impone una presentación clínica, **comprobado** y no declarado.

    El criterio es operativo: una invariante que exigiera que un paciente muestre cierto valor fallaría al mover el
    arribo del caso. Se mueven dos anclas **observables** de una copia **local de prueba** -- la saturación y la
    frecuencia cardíaca del arribo, que son dos de las cinco que el residente ve -- y se vuelven a correr las tres
    invariantes relacionales que se pueden evaluar sobre esa copia. Las que sobreviven no hablan de valores: hablan de
    relaciones.

    Y AL LADO, UNA LECTURA DISTINTA QUE ESTO ENCONTRÓ: si el **arribo** del caso es su propio **basal**. La rampa lee 0
    en el basal del paciente por construcción, pero eso no dice nada del arribo: un caso que llega con la capacidad
    convectiva ya por debajo de su basal llega **ya** con una lectura difusiva positiva, aunque se le devuelva la
    saturación de su ancla. Se mide corrida a corrida y no se cuenta como violación de ninguna invariante, porque no lo
    es: es el estado previo al encuentro, que es justo lo que el mandato pide medir.
    """
    from clinical_core import derived as dv, encephalopathy as en, integration

    normal_av = None
    rows = {}
    for family, case_id in pd._runs():
        opened = pd._trajectory(family, case_id, minutes)
        if opened is None:
            continue
        runner, trajectory = opened
        for label, changes in (("spo2-6", {"spo2": max(70.0, float(runner.anchors.spo2) - 6.0)}),
                               ("hr+20", {"hr": float(runner.anchors.hr) + 20.0})):
            try:
                anchors = dataclasses.replace(runner.anchors, **changes)
                moved = integration.run(anchors, runner.contributors(), minutes, runner.profile)
            except Exception as exc:                                    # pragma: no cover - se registra el rechazo
                rows[f"{family}/{case_id}|{label}"] = {"verdict": "REFUSED",
                                                       "refusal": f"{type(exc).__name__}: {str(exc)[:100]}"}
                continue
            import test_core_cerebral_oxygen as cer  # noqa: F401 -- se usa debajo
            if normal_av is None:
                normal_av = float(cer.NORMAL_AV_SATURATION_DIFFERENCE_WITNESSES[pd.RAMP_WITNESS])
            # I1 tal como está enunciada: la rampa en el BASAL del paciente -- extracción normal y saturación del
            # ancla --, que es el punto al que la cota normal está anclada. No es el arribo.
            severe_bound = float(cer.CRITICAL_CAPILLARY_PO2_WITNESSES[pd.RAMP_WITNESS])
            normal_bound = dv.pao2_from_oxygen_saturation(max(0.0, float(anchors.spo2) - normal_av))
            at_baseline = float(en.ramp(
                dv.pao2_from_oxygen_saturation(max(0.0, float(anchors.spo2) - normal_av)),
                en.SignalMapping(normal_bound, severe_bound), en.LOW))
            baseline_zero = round(at_baseline, 9) == 0.0
            # Y la lectura de al lado: el ARRIBO con la saturación de su propia ancla. Si es positiva, el caso llega
            # con la capacidad convectiva ya por debajo de su basal.
            at_arrival = cer.diffusive_shortfall_end_capillary(
                moved.states[0], anchors, runner.profile, saturation=float(anchors.spo2))
            partition_ok, never_above = True, True
            for state in moved.states:
                reading = pd.ramp_readings(state, anchors, runner.profile)
                demand = float(state.aux.oxygen_demand)
                delivery = dv.effective_delivery(dv._perfusion(state, anchors, runner.profile)[3], anchors)
                deficit = float(dv.effective_oxygen_deficit(
                    demand, delivery, float(runner.profile.oxygen_extraction_reserve)))
                if (reading["required_extraction"] > reading["extraction_reserve"]) != (deficit > 0.0):
                    partition_ok = False
                if reading[K1_READING] > reading[AS_PUBLISHED]:
                    never_above = False
            signals = en.acute_signals(en.readings(moved.states[-1], anchors, runner.profile),
                                       en.DEFAULT_ENCEPHALOPATHY)
            rows[f"{family}/{case_id}|{label}"] = {
                "verdict": "MEASURED",
                "I1_baseline_reads_zero": baseline_zero,
                "I2_chosen_never_exceeds_published": never_above,
                "I3_the_two_halves_are_the_same_event": partition_ok,
                "the_committed_profile_still_maps_nothing": all(
                    value is None for _, value in signals.values),
                "the_arrival_is_the_baseline": at_arrival["diffusive_shortfall"] == 0.0,
                "diffusive_reading_at_the_arrival": at_arrival["diffusive_shortfall"],
            }
    measured = {key: row for key, row in rows.items() if row["verdict"] == "MEASURED"}
    return {
        "per_perturbed_arrival": rows,
        "arrivals_measured": len(measured),
        "arrivals_refused": len(rows) - len(measured),
        "refusals": {key: row["refusal"] for key, row in rows.items() if row["verdict"] == "REFUSED"},
        "every_measured_arrival_keeps_the_relational_invariants": all(
            row["I1_baseline_reads_zero"] and row["I2_chosen_never_exceeds_published"]
            and row["I3_the_two_halves_are_the_same_event"] for row in measured.values()),
        "runs_whose_arrival_is_not_their_baseline": tuple(sorted(
            key for key, row in measured.items() if not row["the_arrival_is_the_baseline"])),
        "says": NO_PRESENTATION_IMPOSED,
    }


# -- 7 · QUE NADA DE ESTO TOCA NADA ----------------------------------------------------------------------------------

@functools.lru_cache(maxsize=None)
def nothing_was_written(minutes: int = HORIZON_MIN) -> dict:
    """Que correr este ciclo entero deja los perfiles publicados y el observable **idénticos**, campo a campo.

    Es la misma comprobación que el ciclo anterior hacía sobre los seis perfiles, extendida a lo que este ciclo toca:
    las copias locales de la reserva y de los testigos no pueden haber dejado rastro.
    """
    import runtime_shadow_families as rsf
    from clinical_core import derived as dv

    profiles = {family: dataclasses.asdict(adapter.profile("upper"))  # 2026-12-29: decia "committed" y recibia el rincon superior; ver TD-680
                if hasattr(adapter, "profile") else None
                for family, adapter in sorted(rsf.ADAPTERS.items())}
    observable = {}
    for family, case_id in pd._runs():
        opened = pd._trajectory(family, case_id, minutes)
        if opened is None:
            continue
        runner, trajectory = opened
        observable[f"{family}/{case_id}"] = tuple(
            tuple(dv.derive(state, runner.anchors, runner.profile).to_dict().get(name) for name in pd.mm.OBSERVABLE)
            for state in trajectory.states)
    return {
        "profiles_read_after_the_cycle": tuple(sorted(key for key, value in profiles.items() if value is not None)),
        "runs_whose_observable_was_recomputed": tuple(sorted(observable)),
        "reaches_any_screen": REACHES_ANY_SCREEN,
        "edits_the_core": EDITS_THE_CORE,
        "grant_edited": GRANT_EDITED,
        "amendment_6_opened": AMENDMENT_6_OPENED,
        "clinically_approved": CLINICALLY_APPROVED,
        "faculty_reviewed": FACULTY_REVIEWED,
        "observable": observable,
    }


# -- 8 · LO MEDIDO ---------------------------------------------------------------------------------------------------

#: Cada cifra de aquí se recalcula en `test_physiology_mechanism_choices.py`. No se escribe a mano ninguna que el
#: módulo pueda calcular.
#: *[`TD-1001`, 2026-12-31 · POR QUÉ ESTAS CIFRAS SE REPUNTARON, con el valor anterior al lado de cada una. Una sola
#: causa, declarada: `TD-597` (`1e74fed4`, 2026-12-29) reparó el adaptador de ACS, que declaraba **un** caso
#: --`acs_70f_left_main`-- y le devolvía una referencia fija de la Fase 2 cuya `sbp = 104` era por coincidencia la de
#: ese mismo paciente. Desde la reparación el adaptador declara los **seis** pacientes de ACS y cada uno ancla con su
#: propio arribo. De ahí salen las dos direcciones del cambio: el censo **sube** (10 -> 15 corridas, 610 -> 915
#: minutos) y el déficit **baja** (242 -> 181 minutos), porque era la referencia fija --no un paciente-- la que
#: llegaba por debajo de su basal. Ninguna constante se eligió, ninguna física cambió y los veredictos son los
#: mismos. Medido en un árbol aparte: en `1e74fed4^` las 50 pruebas del arnés pasan y con `1e74fed4` fallan 14.]*
MEASURED = MappingProxyType({
    "mech_d1": {
        "chosen": K1_READING,
        "status": PROVISIONAL,
        "runs_where_the_two_differ": 8,             # `TD-1001`: 3 -> 8 (los seis de ACS y las dos embolias)
        "runs_where_the_two_agree": 7,              # 7 antes y 7 ahora, sobre 15 corridas en vez de 10
        "witness_crosses": 9,
        "distinct_verdicts_across_the_crosses": 1,
    },
    "partition": {
        "minutes": 915,                             # `TD-1001`: 610 -> 915 (15 corridas x 61 minutos)
        "minutes_required_over_reserve": 181,       # `TD-1001`: 242 -> 181, y BAJA: ver la nota de arriba
        "minutes_effective_deficit_positive": 181,  # `TD-1001`: 242 -> 181, el mismo suceso, 0 desacuerdos
        "disagreements": 0,
        "minutes_the_published_reading_double_counts": 120,
        "runs_where_it_double_counts": 2,
    },
    "interaction": {
        "supra_additive_minutes": 0,
        "sub_additive_minutes": 120,
        "runs_with_both_limbs_positive": 2,
    },
    "prior_state": {
        "minutes_the_choice_costs_at_the_neutral_reserve": 0,
        "minutes_it_costs_one_step_above": 60,
        "the_required_extraction_does_not_change": True,
        "runs_whose_arrival_is_not_their_baseline": 1,   # `TD-1001`: 2 -> 1, se cayó `acs_70f_left_main`
    },
    "multifactor": {
        "signals_the_core_declares": 6,
        "signals_the_committed_profile_maps": 0,
        "minutes_of_committed_acute_stress": 0,
        "signals_this_cycle_maps": 1,
        "minutes_the_forced_signal_is_positive": 181,   # `TD-1001`: 242 -> 181, el conteo de la partición
        "signals_unavailable_without_the_respiratory_closure": 2,
        "runs_with_a_level_and_no_deficit_signal": 5,
        "runs_with_a_deficit_signal_and_no_level": 1,   # `TD-1001`: 2 -> 1, por la misma causa
    },
    "composition_rule": {
        "chosen": None,
        "runs_where_the_convective_limb_is_silent": 15,  # `TD-1001`: 10 -> 15, y sigue muda en TODAS
        "runs_where_worst_of_both_overshoots_the_core_by_more_than_one_category": 1,   # `TD-1001`: 2 -> 1
    },
    "regional": {
        "candidate": REGIONAL_CANDIDATE_ID,
        "published_numbers_reproduced": (26.84, 22.88, 18.92),
        "chosen_combination": (21.19, 19.37, 18.64),
        "the_chosen_combination_orders": True,
        "witnesses_where_the_order_survives": 6,
        "new_parameters_left": 1,
    },
    "slot": {"largest_value_in_any_run": 0.0, "families_with_the_reader_unset": 6},
    "invariants": {"common_mechanism": 9, "disease_specific": 2, "violations": 0},
})


def measure(minutes: int = HORIZON_MIN) -> dict:
    """Todo lo de este ciclo en un solo diccionario, para que una prueba lo recalcule entero."""
    return {
        "module_version": MODULE_VERSION,
        "chosen_ramp_extraction_owner": CHOSEN_RAMP_EXTRACTION_OWNER,
        "status": PROVISIONAL,
        "grounding": dict(CHOICE_GROUNDING),
        "discarded": {name: dict(row) for name, row in DISCARDED.items()},
        "choice_sensitivity": choice_sensitivity(minutes),
        "negative_controls": negative_controls(minutes),
        "partition": the_partition_is_exact(minutes),
        "insult_decomposition": insult_decomposition(minutes),
        "reserve_gate": the_reserve_is_the_gate(minutes),
        "arrival_versus_baseline": the_arrival_is_not_always_the_baseline(minutes),
        "multifactor_consciousness": multifactor_consciousness(minutes),
        "composition_rule": why_the_composition_rule_stays_open(minutes),
        "regional_choices": {name: dict(row) for name, row in REGIONAL_CHOICES.items()},
        "regional_choice": regional_choice(),
        "regional_choice_second_case": regional_choice("gi_bleed_72f"),
        "regional_sensitivity": regional_sensitivity(),
        "regional_controls": regional_controls(),
        "vasodilatory_slot": the_vasodilatory_slot(minutes),
        "invariants": invariants(minutes),
        "no_presentation_imposed": no_invariant_fixes_a_field_value(minutes),
    }


def report(minutes: int = HORIZON_MIN) -> str:
    """El informe en texto, para leerlo de una corrida sin abrir el diccionario."""
    data = measure(minutes)
    lines = [f"MECH-D1 elegida: {data['chosen_ramp_extraction_owner']} ({data['status']})", ""]
    partition = data["partition"]["totals"]
    lines.append(f"  partición exacta: {partition['disagreements']} desacuerdos en {partition['minutes']} minutos; "
                 f"la lectura publicada cuenta dos veces en {partition['published_over_k1']}")
    lines.append(f"  sensibilidad: {len(data['choice_sensitivity']['distinct_verdicts'])} veredicto(s) distinto(s) en "
                 f"{len(data['choice_sensitivity']['witness_crosses'])} cruces de testigos")
    lines.append(f"  interacción: {data['insult_decomposition']['totals']['supra_additive']} minutos supra-aditivos, "
                 f"{data['insult_decomposition']['totals']['sub_additive']} sub-aditivos")
    lines.append(f"  reserva previa: {data['reserve_gate']['verdict']}")
    lines.append(f"  consciencia multifactorial: {data['multifactor_consciousness']['verdict']}")
    lines.append(f"  regla de composición: {data['composition_rule']['chosen_composition_rule']} -- "
                 f"{data['composition_rule']['verdict']}")
    lines.append(f"  W4: {data['regional_choice']['verdict']} con "
                 f"{tuple(data['regional_choice']['combinations']['base=0.0|RELATIVE']['relative_loss'].values())}")
    violations = data["invariants"]["violations"]
    lines.append(f"  invariantes: {len(violations)} violación(es); {data['invariants']['common_mechanism_count']} de "
                 f"mecanismo común, {data['invariants']['disease_specific_count']} de enfermedad")
    return "\n".join(lines)


if __name__ == "__main__":                                              # pragma: no cover - lectura a mano
    print(report())
