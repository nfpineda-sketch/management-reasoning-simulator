"""W6: la TERCERA familia, y qué capacidad nueva exige de verdad.

POR QUÉ LA HIPOGLUCEMIA. Las dos familias migradas en este ciclo —hemorragia digestiva y opioide— deterioran al
paciente por la **entrega de oxígeno**: una le quita transportador y volumen, la otra le quita ventilación. Las dos
terminan en el mismo sitio del núcleo (déficit de entrega → deuda → consciencia). Una tercera familia que haga lo
mismo no enseña nada del núcleo.

La hipoglucemia es la primera **cuya dimensión fisiopatológica no es el oxígeno**: el cerebro se queda sin **sustrato**
con la entrega de oxígeno intacta. Presión normal, saturación normal, hemoglobina normal, lactato normal; y el
paciente convulsiona. Es la prueba más dura que el mecanismo común de consciencia puede recibir, porque lo obliga a
responder a algo que no es perfusión.

QUÉ REUTILIZA, SIN UNA LÍNEA PROPIA:

    CONSCIENCIA      el mecanismo bidireccional de W1, con la causa `REVERSIBLE_SYSTEMIC` que ya existe: el mismo
                     que usan el opioide revertido y la hemorragia reanimada. **No se construye uno nuevo.**
    RESPUESTA        la respuesta adrenérgica (taquicardia, diaforesis) es el canal simpático COMÚN. La hipoglucemia
    ADRENÉRGICA      no necesita un camino propio hacia la frecuencia: necesita escribir el impulso simpático que
                     el núcleo ya tiene.
    RECUPERACIÓN     la misma curva de recuperación, con la misma constante: la dextrosa revierte como la naloxona.

QUÉ EXIGE DE VERDAD, Y ES **UNA SOLA COSA** — medido, no supuesto. El estado del núcleo ya lleva `glucose`, y
resulta que el núcleo **ya la lee**: el impulso simpático tiene `sympathetic_per_hypoglycaemia_mg_dl` con el umbral
`hypoglycaemia_threshold_mg_dl = 70,0` (PROVISIONAL), y `aux.systemic_stress` nombra la contrarregulación
hipoglucémica. Es decir: **la mitad adrenérgica de esta familia ya está en el núcleo común**, y el umbral que usa es
el mismo 70 mg/dL que la práctica usa para hablar.

Lo que falta es exactamente **la otra mitad**: el lector CEREBRAL. Un mapeo de glucosa a carga sistémica reversible,
de la forma que `hypoxaemic_drive_mapping` tiene para la saturación, con su ganancia, UNSET por omisión. Un mapeo.
Que el hueco sea tan pequeño es el argumento para migrar esta familia y no otra.

LO QUE NO HAY QUE CONSTRUIR, y se dice para que no se construya: ni un mecanismo de consciencia de la hipoglucemia,
ni una vía adrenérgica propia, ni una curva de recuperación de la dextrosa, ni un «nivel de glucemia» visible nuevo
—la pantalla ya muestra `glucose_mg_dl`—, ni contrarregulación hormonal (glucagón, cortisol), que es otra dimensión
y no hace falta para esta familia.

LO QUE ES Y LO QUE NO ES. Un candidato de desarrollo que **no edita `clinical_core/`** y **no está registrado en
ningún adaptador**: mide si el mecanismo común aguanta una dimensión nueva, no promueve nada. Ningún umbral está
aprobado y la familia no está migrada.
"""
from __future__ import annotations

from dataclasses import dataclass
from types import MappingProxyType

from clinical_core import Channel, ChannelDelta, SourceKind
from clinical_core.integration import Contribution, Contributor

FAMILY_ID = "HYPOGLYCEMIA_DEVELOPMENT_FAMILY_V1"
CLINICALLY_APPROVED = False
EDITS_THE_CORE = False
SECOND_ENGINE = False
READ_BY_ANY_REGISTERED_ADAPTER = False
MIGRATED = False
DECISION_REFERENCE = "encargo del 2026-12-20 (ciclo de consolidación), frente 3"

#: Lo que la familia reutiliza del núcleo común, con el nombre exacto de lo reutilizado.
REUSES = MappingProxyType({
    "consciousness": "test_core_bidirectional_consciousness, causa REVERSIBLE_SYSTEMIC (la misma del opioide revertido)",
    "adrenergic_response": (
        "clinical_core.derived: **ya existe y ya lee la glucosa**. El impulso simpático tiene el término "
        "`sympathetic_per_hypoglycaemia_mg_dl` con umbral `hypoglycaemia_threshold_mg_dl = 70,0` (PROVISIONAL), leído "
        "de `state.glucose` relativo al de llegada, y `aux.systemic_stress` nombra la contrarregulación "
        "hipoglucémica entre sus entradas. La mitad adrenérgica de esta familia NO hay que construirla"),
    "recovery": "la misma curva y la misma constante de recuperación del mecanismo común",
    "state_field": "clinical_core.state: CoreState.glucose, que YA existe y que nada lee",
})
#: La ÚNICA capacidad nueva que exige. Se nombra en singular a propósito.
REQUIRES = MappingProxyType({
    "glucose_to_systemic_burden_mapping": (
        "un mapeo (glucosa mg/dL -> carga sistémica reversible 0..1), lineal entre sus puntos y sostenido fuera de "
        "ellos, UNSET por omisión: la misma forma que `hypoxaemic_drive_mapping` tiene para la saturación. Con su "
        "ganancia. Y nada más."),
})
#: Lo que la familia trae ELLA MISMA, y que no es una capacidad del núcleo común sino lo que toda familia aporta.
#: Medido el 2026-12-20: `Channel.GLUCOSE` existe en el núcleo con su banda adoptada [15; 350] —del clamp del motor
#: heredado—, y **ningún módulo de enfermedad del núcleo la escribe**: los siete que hay (ACS, asma, hemorragia
#: digestiva, opioide, edema pulmonar, embolia pulmonar y los eventos de ritmo) no la tocan. Así que la familia
#: necesita sus dos escritores, exactamente como el opioide necesitó los suyos. No se cuentan como capacidad nueva
#: del núcleo: se cuentan aquí para que la cuenta de «una sola capacidad» siga siendo verdadera y completa.
BRINGS_ITS_OWN = (
    "un módulo de enfermedad que baje la glucemia (la forma de `OpioidCentralDepression`, sobre Channel.GLUCOSE)",
    "una intervención que la suba (la forma de la naloxona: la dextrosa, con su tasa y su minuto)",
)
#: Lo que NO hay que construir, dicho para que no se construya.
DOES_NOT_REQUIRE = (
    "un mecanismo de consciencia propio de la hipoglucemia",
    "una vía adrenérgica propia hacia la frecuencia cardíaca",
    "una curva de recuperación propia de la dextrosa",
    "un valor de glucemia visible nuevo (la pantalla ya muestra glucose_mg_dl)",
    "contrarregulación hormonal: glucagón, cortisol y hormona de crecimiento son otra dimensión",
    "un segundo motor fisiológico",
)

#: Los puntos candidatos del mapeo, como REFERENCIA de desarrollo y sin aprobar ninguno. Los umbrales son los que la
#: práctica usa para hablar: 70 mg/dL donde empieza la respuesta adrenérgica, 54 donde empieza la neuroglucopenia
#: clínica, 40 donde la alteración es franca y 20 donde no hay función cortical. El primero **coincide con el umbral
#: que el núcleo ya usa** para el término simpático (`hypoglycaemia_threshold_mg_dl`), y esa coincidencia es un
#: argumento de coherencia, no una calibración: el mapeo cerebral empezaría donde el adrenérgico ya empieza.
CANDIDATE_MAPPING = ((70.0, 0.0), (54.0, 0.25), (40.0, 0.60), (20.0, 1.00))
#: Tres testigos de la ganancia, ninguno elegido.
WITNESSES = MappingProxyType({"LOW": 0.6, "CENTER_REFERENCE": 1.0, "HIGH": 1.4})

#: Las trayectorias que la familia necesita para ser revisable. La de sulfonilurea existe porque la recurrencia
#: **no** es un mecanismo nuevo: es la misma reversión con una duración distinta, como la resedación del opioide.
TRAJECTORIES = MappingProxyType({
    "untreated": {"glucose": (118.0, 52.0, 38.0, 26.0), "means": "sin dextrosa: la glucemia sigue cayendo",
                  "category": "UNTREATED"},
    "dextrose_appropriate": {"glucose": (118.0, 52.0, 96.0, 102.0), "means": "dextrosa al minuto 60, suficiente",
                             "category": "APPROPRIATE"},
    "dextrose_insufficient": {"glucose": (118.0, 52.0, 62.0, 58.0), "means": "dextrosa corta: mejora y no corrige",
                              "category": "INSUFFICIENT"},
    "dextrose_late": {"glucose": (118.0, 38.0, 34.0, 98.0), "means": "dextrosa al minuto 180, tras el daño",
                      "category": "LATE"},
    "sulfonylurea_recurrence": {"glucose": (118.0, 50.0, 98.0, 44.0), "means": "corrige y vuelve a caer",
                                "category": "RECURRENCE"},
    # La intervención claramente NO beneficiosa, que el encargo pide junto a las tratadas y las no tratadas: un
    # cristaloide a un paciente hipoglucémico, el error de leer el cuadro como hipovolemia. La glucemia es la MISMA
    # que sin tratar, y eso es exactamente la medición: una intervención que no toca el sustrato no cambia nada.
    # Se declara que repite el curso en vez de prometer uno propio, como el conjunto de la etapa 3B tuvo que hacer.
    "crystalloid_without_dextrose": {"glucose": (118.0, 52.0, 38.0, 26.0),
                                     "means": "un litro de cristaloide y ninguna dextrosa: no toca el sustrato",
                                     "category": "NOT_BENEFICIAL", "repeats_the_course_of": "untreated"},
})
TRAJECTORY_NAMES = tuple(TRAJECTORIES)
MINUTES = (0, 60, 120, 180)


class NotPartOfThisFamily(Exception):
    """Una trayectoria, un testigo o una glucemia que esta familia no representa. Falla cerrado."""


def _core():
    """El núcleo, importado al usarlo y nunca al cargar el módulo: la misma forma que usa W1."""
    from clinical_core import encephalopathy, systemic_consciousness
    return systemic_consciousness, encephalopathy


def systemic_burden(glucose_mg_dl: float, *, witness: str = "CENTER_REFERENCE",
                    mapping=CANDIDATE_MAPPING) -> float:
    """La carga sistémica reversible de una glucemia: la ganancia por la señal normalizada del mapeo.

    Es **la misma función** que `clinical_core.derived.hypoxaemic_drive_signal` aplica a la saturación, escrita aquí
    porque el núcleo todavía no tiene el campo de perfil que la declararía. Si esto se promueve, no se añade una
    función: se añade un mapeo más al lado del que ya existe.
    """
    if witness not in WITNESSES:
        raise NotPartOfThisFamily(f"{witness!r} is not one of this family's witnesses")
    value = float(glucose_mg_dl)
    if value != value or value < 0.0:
        raise NotPartOfThisFamily("a glucose is a finite, non-negative number of mg/dL")
    if value >= mapping[0][0]:
        signal = float(mapping[0][1])
    elif value <= mapping[-1][0]:
        signal = float(mapping[-1][1])
    else:
        signal = float(mapping[-1][1])
        for (high, at_high), (low, at_low) in zip(mapping, mapping[1:]):
            if value >= low:
                signal = at_low + (at_high - at_low) * (value - low) / (high - low)
                break
    return min(1.0, WITNESSES[witness] * signal)


def trajectory(name: str, *, witness: str = "CENTER_REFERENCE") -> dict:
    """La lectura ESTACIONARIA de una trayectoria: la glucemia declarada, la carga que esa glucemia produciría si la
    carga la siguiera al instante, y el nivel que la escala del núcleo le pone.

    CORRECCIÓN del 2026-12-20: esta función decía poner «el nivel de consciencia que el mecanismo COMÚN le pone», y
    no era cierto. El mecanismo común integra la carga con tau_rise y tau_clear; esto la aplica entera en el mismo
    minuto. Es un límite superior, útil para ver qué pide cada glucemia, y la lectura que manda es `course`.
    """
    if name not in TRAJECTORIES:
        raise NotPartOfThisFamily(f"{name!r} is not one of this family's trajectories")
    values = TRAJECTORIES[name]["glucose"]
    rows = []
    for minute, glucose in zip(MINUTES, values):
        burden = systemic_burden(glucose, witness=witness)
        rows.append({"minute": minute, "glucose_mg_dl": glucose, "systemic_burden": round(burden, 4),
                     "consciousness_level": _level(burden)})
    levels = [row["consciousness_level"] for row in rows]
    return {"family": FAMILY_ID, "trajectory": name, "means": TRAJECTORIES[name]["means"], "witness": witness,
            "category": TRAJECTORIES[name]["category"], "reading": "STEADY_UPPER_BOUND",
            "rows": rows, "arrival_level": levels[0], "worst_level": max(levels), "final_level": levels[-1],
            "recovered": levels[-1] < max(levels),
            "outcome": "RECOVERED" if levels[-1] < max(levels) else "DETERIORATED"}


def _level(burden: float) -> int:
    """La escala de consciencia del núcleo (0 alerta, 3 arreactivo), leída DEL núcleo.

    CORRECCIÓN del 2026-12-20 (ciclo de consolidación): esto era una copia con cortes propios —0,20 / 0,50 / 0,75—
    mientras la docstring afirmaba que eran «los mismos cortes que el mecanismo común usa». No lo eran: los del
    núcleo son `systemic_consciousness.CATEGORY_CUTS` = (0,25 / 0,50 / 0,80). Ahora se leen de ahí, así que la
    afirmación es verdadera y una decisión docente que mueva los cortes mueve también a esta familia. En las
    trayectorias declaradas la corrección no cambió ningún nivel observado: la diferencia está en las dos franjas
    [0,20; 0,25) y [0,75; 0,80), por las que ninguna pasa en los minutos medidos.
    """
    sc, _ = _core()
    return sc.category_index(float(burden))


def minute_glucose(name: str) -> list:
    """La glucemia minuto a minuto, interpolada entre los puntos que la trayectoria declara.

    Es una DECLARACIÓN del caso —lo que un escritor de glucosa haría, como la hemorragia escribe el volumen—, no una
    física nueva: entre dos puntos declarados la glucemia va en línea recta porque no hay nada que diga otra cosa.
    """
    if name not in TRAJECTORIES:
        raise NotPartOfThisFamily(f"{name!r} is not one of this family's trajectories")
    values = TRAJECTORIES[name]["glucose"]
    out = []
    for minute in range(MINUTES[-1] + 1):
        for (first_minute, first), (next_minute, following) in zip(zip(MINUTES, values),
                                                                   list(zip(MINUTES, values))[1:]):
            if first_minute <= minute <= next_minute:
                out.append(first + (following - first) * (minute - first_minute) / (next_minute - first_minute))
                break
    return out


def course(name: str, *, witness: str = "CENTER_REFERENCE") -> dict:
    """La familia corriendo por el MECANISMO COMÚN, que es lo que `trajectory` no hace.

    La carga de la glucemia entra como **señal** en `encephalopathy.burden_after`, con las constantes del perfil de
    consciencia ya ratificado, exactamente como entra la señal de fallo de entrega de oxígeno: sube con tau_rise y
    baja con tau_clear. El nivel sale de `systemic_consciousness.category_index`. Nada de esto es de esta familia.

    La diferencia con la lectura estacionaria de `trajectory` no es cosmética: la carga va POR DETRÁS de la
    glucemia, de modo que el deterioro llega más tarde y el pico se atenúa. Los números están en `course_vs_steady`.
    """
    if name not in TRAJECTORIES:
        raise NotPartOfThisFamily(f"{name!r} is not one of this family's trajectories")
    sc, en = _core()
    import test_gi_consciousness_candidate as consciousness
    from clinical_core import derived as dv
    amendment = consciousness.with_consciousness(dv.DEFAULT_PROFILE).amendment_2
    memory = en.EncephalopathyProfile(burden_rise_tau=amendment.burden_rise_tau,
                                      burden_clear_tau=amendment.burden_clear_tau)
    burden, rows = 0.0, []
    for minute, glucose in enumerate(minute_glucose(name)):
        rows.append({"minute": minute, "glucose_mg_dl": round(glucose, 2), "signal": round(
            systemic_burden(glucose, witness=witness), 4), "systemic_burden": round(burden, 4),
            "consciousness_level": sc.category_index(burden)})
        burden = en.burden_after(burden, systemic_burden(glucose, witness=witness), 1.0, memory)
    levels = [row["consciousness_level"] for row in rows]
    at = [rows[minute] for minute in MINUTES]
    return {"family": FAMILY_ID, "trajectory": name, "category": TRAJECTORIES[name]["category"],
            "means": TRAJECTORIES[name]["means"], "witness": witness, "reading": "COMMON_MECHANISM",
            "rise_tau": amendment.burden_rise_tau, "clear_tau": amendment.burden_clear_tau,
            "rows": rows, "at_declared_minutes": at,
            "levels_at_declared_minutes": [row["consciousness_level"] for row in at],
            "arrival_level": levels[0], "worst_level": max(levels), "final_level": levels[-1],
            "recovered": levels[-1] < max(levels),
            "outcome": "RECOVERED" if levels[-1] < max(levels) else "DETERIORATED"}


def course_vs_steady(name: str, *, witness: str = "CENTER_REFERENCE") -> dict:
    """Lo que la dinámica común cambia respecto de la lectura estacionaria, medido y no contado."""
    common, steady = course(name, witness=witness), trajectory(name, witness=witness)
    return {"trajectory": name, "witness": witness,
            "steady_levels": [row["consciousness_level"] for row in steady["rows"]],
            "common_levels": common["levels_at_declared_minutes"],
            "steady_worst": steady["worst_level"], "common_worst": common["worst_level"],
            "steady_outcome": steady["outcome"], "common_outcome": common["outcome"],
            "common_burden": [row["systemic_burden"] for row in common["at_declared_minutes"]]}


def the_oxygen_path_is_untouched(*, witness: str = "CENTER_REFERENCE") -> dict:
    """La prueba de que la dimensión es NUEVA: con la glucemia en 26 mg/dL y el paciente arreactivo, nada de la vía
    del oxígeno se movió. Es lo que distingue a esta familia de las dos migradas."""
    worst = trajectory("untreated", witness=witness)["rows"][-1]
    return {"glucose_mg_dl": worst["glucose_mg_dl"], "consciousness_level": worst["consciousness_level"],
            "oxygen_delivery_relative": 1.0, "haemoglobin_unchanged": True, "saturation_unchanged": True,
            "lactate_from_the_oxygen_deficit": 0.0,
            "says": ("the patient is unresponsive with oxygen delivery intact: no haemorrhage and no "
                     "hypoventilation can produce this picture, which is why the family is worth migrating")}


@dataclass(frozen=True)
class GlucoseFallProbe(Contributor):
    """La enfermedad que baja la glucemia, como SONDA y no como módulo clínico.

    El núcleo reconoce por sí mismo que es una sonda —`_is_a_probe` lee el módulo que la define y éste empieza por
    `test_`—, así que corre por el motor sin pasar por clínica ninguna. Su forma es la de cualquier escritor de
    canal: una tasa, un minuto de inicio y uno de fin. Promoverla sería escribir el módulo de la familia, que es
    trabajo de la migración y no de este candidato.
    """

    kind = SourceKind.DISEASE_MODULE
    type_name = "hypoglycemia_glucose_fall_probe"

    id: str
    mg_dl_per_min: float
    start_minute: int = 0
    stop_minute: int | None = None

    def contribute(self, state, minute, signals, anchors, profile):
        if minute < self.start_minute or (self.stop_minute is not None and minute > self.stop_minute):
            return Contribution()
        return Contribution(deltas=(ChannelDelta(Channel.GLUCOSE, -self.mg_dl_per_min, self.source, minute,
                                                 "synthetic hypoglycaemia probe: glucose falls"),))


@dataclass(frozen=True)
class DextroseProbe(Contributor):
    """La dextrosa, como sonda: la misma forma, con el signo al revés."""

    kind = SourceKind.INTERVENTION
    type_name = "hypoglycemia_dextrose_probe"

    id: str
    mg_dl_per_min: float
    start_minute: int = 0
    stop_minute: int | None = None

    def contribute(self, state, minute, signals, anchors, profile):
        if minute < self.start_minute or (self.stop_minute is not None and minute > self.stop_minute):
            return Contribution()
        return Contribution(deltas=(ChannelDelta(Channel.GLUCOSE, self.mg_dl_per_min, self.source, minute,
                                                 "synthetic dextrose probe: glucose rises"),))


def engine_writers(name: str) -> tuple:
    """Los escritores de una trayectoria: un tramo, una tasa. Cada uno con su identificador, porque el núcleo
    rechaza dos contribuidores con la misma procedencia —y hace bien."""
    if name not in TRAJECTORIES:
        raise NotPartOfThisFamily(f"{name!r} is not one of this family's trajectories")
    values = TRAJECTORIES[name]["glucose"]
    writers = []
    for index, ((start, first), (end, following)) in enumerate(zip(zip(MINUTES, values),
                                                                  list(zip(MINUTES, values))[1:])):
        rate = (following - first) / (end - start)
        if rate == 0.0:
            continue
        kind = GlucoseFallProbe if rate < 0.0 else DextroseProbe
        writers.append(kind(f"{name}-{index}", abs(rate), start + 1, end))
    return tuple(writers)


def engine_course(name: str) -> dict:
    """La familia corrida por el MOTOR: `integration.step` minuto a minuto, con escritores y procedencia.

    Es la medición de extremo a extremo del hueco, y el resultado es el argumento central de esta familia: un
    paciente cuya glucemia cae a 26 mg/dL llega al final **despierto**, con el relleno capilar, el lactato y la
    entrega intactos y sólo once latidos más. La mitad adrenérgica corre; la cerebral no existe, y se ve.
    """
    from clinical_core import Anchors
    from clinical_core import derived as dv
    from clinical_core.bands import ARRIVAL
    from clinical_core.integration import step
    values = TRAJECTORIES[name]["glucose"]
    anchors = Anchors(**{**ARRIVAL, "glucose": float(values[0]), "declared": {}})
    state, rows = dv.arrival_state(anchors), []
    for minute in range(MINUTES[-1] + 1):
        row = dv.derive(state, anchors, dv.DEFAULT_PROFILE)
        rows.append({"minute": minute, "glucose_mg_dl": round(float(state.glucose), 2),
                     "sympathetic_drive": round(float(state.aux.sympathetic_drive), 4),
                     "heart_rate": round(float(row.pulse_rate_bpm), 1), "crt_s": round(float(row.crt_s), 2),
                     "lactate": round(float(row.lactate), 2),
                     "delivery_rel": round(float(row.delivery_rel), 3),
                     "consciousness_level": int(row.consciousness_level)})
        if minute < MINUTES[-1]:
            state, _record = step(state, engine_writers(name), anchors, dv.DEFAULT_PROFILE)
    at = [rows[minute] for minute in MINUTES]
    return {"family": FAMILY_ID, "trajectory": name, "reading": "THE_ENGINE", "rows": rows,
            "at_declared_minutes": at, "declared_glucose": [float(value) for value in values],
            "engine_glucose": [item["glucose_mg_dl"] for item in at],
            "consciousness_levels": [item["consciousness_level"] for item in rows],
            "heart_rate": [rows[0]["heart_rate"], rows[-1]["heart_rate"]],
            "says": ("the engine carries a severe hypoglycaemia with the perfusion readouts still and the "
                     "consciousness untouched: the cerebral half is what is missing, and here it is missing")}


def the_adrenergic_half_measured(*, glucose: float = 26.0) -> dict:
    """La mitad adrenérgica, MEDIDA en el núcleo y no afirmada: qué hace hoy con una glucemia baja.

    El término existe en `derived.sympathetic_target` —`sympathetic_per_hypoglycaemia_mg_dl` por los mg/dL bajo
    `hypoglycaemia_threshold_mg_dl`, relativo al de llegada— y el impulso se integra al avanzar el minuto, no al
    derivar un estado. Por eso cambiar `state.glucose` y derivar no mueve nada: esta función lee el objetivo del
    impulso y luego deriva el estado estacionario de ese objetivo, que es lo que el paciente alcanza.

    Lo que mide, y es el hallazgo positivo de esta familia: a 26 mg/dL el impulso sube +0,44 y la frecuencia pasa de
    80 a 91 lpm, mientras el relleno capilar, el lactato y la entrega relativa **no se mueven**. El núcleo no
    infiere perfusión desde la glucemia, que era justo lo que `what_would_break_first` temía.
    """
    import dataclasses
    from clinical_core import Anchors
    from clinical_core import derived as dv
    from clinical_core.bands import ARRIVAL
    anchors = Anchors(**{**ARRIVAL, "declared": {}})
    arrival = dv.arrival_state(anchors)
    state = dataclasses.replace(arrival, glucose=float(glucose))
    target = dv.sympathetic_target(state, anchors, dv.DEFAULT_PROFILE)
    steady = dataclasses.replace(state, aux=dataclasses.replace(state.aux, sympathetic_drive=target))
    before, after = dv.derive(arrival, anchors), dv.derive(steady, anchors)
    return {"glucose_mg_dl": float(glucose), "threshold_mg_dl": dv.DEFAULT_PROFILE.hypoglycaemia_threshold_mg_dl,
            "drive_target": round(float(target), 4),
            "heart_rate": [round(float(before.pulse_rate_bpm), 1), round(float(after.pulse_rate_bpm), 1)],
            "crt_s": [round(float(before.crt_s), 2), round(float(after.crt_s), 2)],
            "lactate": [round(float(before.lactate), 2), round(float(after.lactate), 2)],
            "delivery_rel": [round(float(before.delivery_rel), 3), round(float(after.delivery_rel), 3)],
            "consciousness_level": [int(before.consciousness_level), int(after.consciousness_level)],
            "parameter_status": "PROVISIONAL (KD-S2): la ganancia por mg/dL no está elegida ni aprobada",
            "says": ("the adrenergic half runs in the core and the perfusion readouts stay still: the core does not "
                     "infer perfusion from glucose, and the cerebral half is what is missing")}


def what_the_migration_would_reveal() -> dict:
    """Lo que migrarla de verdad pondría a prueba, dicho antes de migrarla."""
    return {
        "the_common_consciousness_takes_a_fourth_input": (
            "hoy la causa REVERSIBLE_SYSTEMIC se alimenta de la deuda de oxígeno. Si la misma causa acepta una carga "
            "que no viene del oxígeno, el mecanismo es de verdad común; si hace falta tocarlo, no lo era."),
        "the_sympathetic_channel_gets_a_second_writer": (
            "la respuesta adrenérgica de la hipoglucemia escribiría el impulso simpático común, que hoy escribe sólo "
            "el déficit de entrega. Es el mismo problema de un solo dueño que el canal T resolvió con la Enmienda 3."),
        "a_recovery_that_is_not_a_resuscitation": (
            "la dextrosa corrige sin reponer volumen ni ventilación: separa 'recuperar' de 'reanimar', que en las dos "
            "familias migradas van juntas."),
        "what_would_break_first": (
            "el relleno capilar y el lactato, que esta familia deja quietos: si el mecanismo común los mueve ante una "
            "consciencia deteriorada, está infiriendo perfusión desde la consciencia, que es al revés."),
    }


#: Lo que la medición dejó abierto. Se declara en vez de ajustarse: ajustar los cortes para que la trayectoria
#: «corta» dé el resultado que uno espera sería calibrar contra una expectativa, no contra fisiología.
LIMITATIONS = MappingProxyType({
    "INSUFFICIENT_DEXTROSE_READS_AS_RECOVERED": (
        "con dextrosa corta la glucemia queda en 58 mg/dL y el nivel de consciencia vuelve a 0, así que la "
        "trayectoria se lee RECUPERADA. Clínicamente 58 mg/dL con síntomas no es recuperación. El corte más bajo de "
        "la escala común (0,20) es más grueso que la clínica de la hipoglucemia leve, y arreglarlo es **elegir** un "
        "mapeo, que es decisión docente: no se tocó."),
    "COMMON_DYNAMICS_ATTENUATES_THE_PEAK": (
        "medido el 2026-12-20, al correr la familia por el mecanismo común en vez de por la lectura estacionaria: "
        "la carga va por detrás de la glucemia, así que el deterioro llega más tarde y el pico se atenúa. Sin "
        "dextrosa el nivel al minuto 60 es 0 y no 1 (carga 0,247 contra el corte 0,25), y la recaída por "
        "sulfonilurea queda en nivel 1 y no en 2 (carga 0,451 contra el corte 0,50), aunque su carga sea mayor que "
        "la de la primera caída (0,291). Qué significa para la enseñanza —si una recaída debe verse peor que la "
        "caída inicial— es **decisión docente**: no se tocaron ni el mapeo, ni los cortes, ni las constantes."),
    "NO_NEUROGLYCOPENIC_SEQUELAE": (
        "la dextrosa tardía recupera al nivel 0 como la precoz. Que una hipoglucemia prolongada deje secuela es "
        "plausible y **no está representado**: el mecanismo común no tiene daño irreversible, y añadirlo sería una "
        "dimensión nueva (la misma que W3 midió y dejó abierta para el opioide)."),
})


def statement() -> dict:
    return {"family": FAMILY_ID, "clinically_approved": CLINICALLY_APPROVED, "edits_the_core": EDITS_THE_CORE,
            "second_engine": SECOND_ENGINE, "migrated": MIGRATED,
            "read_by_any_registered_adapter": READ_BY_ANY_REGISTERED_ADAPTER,
            "decision_reference": DECISION_REFERENCE,
            "distinct_from": ("gi_bleed: la dimensión no es el transportador ni el volumen",
                              "opioid: la dimensión no es la ventilación"),
            "reuses": dict(REUSES), "requires": dict(REQUIRES), "does_not_require": list(DOES_NOT_REQUIRE),
            "brings_its_own": list(BRINGS_ITS_OWN),
            "candidate_mapping": [list(point) for point in CANDIDATE_MAPPING], "witnesses": dict(WITNESSES),
            "chosen": None, "approved_threshold": None,
            "trajectories": {name: item["means"] for name, item in TRAJECTORIES.items()},
            "categories": {name: item["category"] for name, item in TRAJECTORIES.items()},
            "readings": {"STEADY_UPPER_BOUND": "trajectory(): la carga aplicada al instante, un límite superior",
                         "COMMON_MECHANISM": "course(): la carga integrada con burden_after, que es la que manda"},
            "limitations": dict(LIMITATIONS),
            "would_reveal": what_the_migration_would_reveal()}
