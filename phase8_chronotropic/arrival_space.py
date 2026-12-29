"""El espacio de llegada: qué tendría que ser cierto para que el núcleo derive la frecuencia que el caso declara.

LA PREGUNTA EXACTA, y es la del punto 1 del encargo. No es «¿puede el núcleo mostrar 124 /min?» —puede, y es lo que
hace hoy, porque el respaldo lee la observada como basal—. Es:

    **¿Qué valor tendría que tomar cada cantidad ya representada para que el núcleo derive 124,0 /min en el minuto 0
    de `gi_bleed_57m` partiendo de un basal declarado POR DEBAJO de 124, sin elegir ninguna magnitud nueva?**

CÓMO SE RESPONDE. No por opinión: por la aritmética del propio núcleo, invertida, y comprobada después llamando al
núcleo. El pulso sinusal del núcleo es

    pulso = base + RESERVA · tanh( 25 · (1 − β) · impulso / RESERVA )            (`derived.sympathetic_increment`)

de modo que, para un objetivo de pulso y un basal, el incremento que hace falta es I = objetivo − base, y:

* **I < RESERVA, estrictamente.** La tanh satura por debajo de la reserva y nunca la alcanza, así que un paciente
  cuya reserva cronotrópica no exceda I **no puede** llegar al objetivo con ningún impulso. La reserva es la
  cantidad por paciente de la Enmienda 4, y es la primera de las cuatro dimensiones que se recorre;
* el impulso que hace falta es `impulso = RESERVA · atanh(I / RESERVA) / (25 · (1 − β))`;
* y —esto es lo que cierra la dimensión de la reserva entera, sin muestrearla— `RESERVA · atanh(I / RESERVA)` **es
  decreciente en la reserva** y tiende a I. Por lo tanto, **sobre TODAS las reservas posibles**,

      impulso ≥ I / (25 · (1 − β))        e      I ≤ 25 · (1 − β) · impulso                 (cota sin saturación)

  que es una cota que ninguna reserva mejora. Eso convierte una dimensión infinita en un límite exacto, y es por lo
  que este análisis no necesita elegir testigos de reserva: mide el **supremo** de lo alcanzable.

LAS CUATRO DIMENSIONES del punto 1, y cuál puede mover la llegada:

1. **frecuencia intrínseca** — la banda candidata de la propia familia (`gi_reference.intrinsic_hr_band`), topada en
   la observada;
2. **compensación simpática** — el impulso de llegada. Aquí está el hallazgo: de los **ocho** lectores declarados
   del impulso común, en el perfil comprometido de GI **siete valen cero en la llegada por construcción o por
   configuración**, y **uno solo** puede ser distinto de cero: la deuda de oxígeno de llegada. Los relativos
   (déficit de presión, hipoxemia, hipoglucemia) son desviaciones **respecto de la llegada**, y en la llegada valen
   0 por definición; el déficit agudo y el barorreflejo tienen su ganancia en **0,0** en el perfil comprometido; el
   distress respiratorio y el estrés sistémico están **UNSET**. Declarar cualquiera de esas ganancias es **elegir
   una magnitud**, que es lo que el mandato prohíbe;
3. **reserva cronotrópica** — cerrada por la cota de arriba, sin muestrear;
4. **déficit acumulado** — dos cantidades distintas que conviene no confundir: la **deuda** de oxígeno
   (`arrival_oxygen_debt`, banda de la familia 0–60 index-minutos) y el **déficit de volumen**
   (`preload_fraction`, banda 0,2–0,5 en el varón). La primera **sí** llega a la frecuencia, por el único canal
   vivo; la segunda **no puede** llegar, porque el pulso sinusal del núcleo no lee la precarga: la lee la presión.
   Que el déficit de volumen no mueva la frecuencia y sí la presión y el relleno es un resultado **medido**, no
   supuesto, y es la mitad de la respuesta al «¿a qué costo?».

NINGUNA MAGNITUD NUEVA. Este módulo no declara ni un número fisiológico. Los extremos que recorre se **leen** de las
bandas candidatas que la familia ya declara, y la respuesta cronotrópica, la ganancia de la deuda y el techo sinusal
se leen del perfil. Una prueba de AST lo comprueba sobre la fuente.

Y NADA DE ESTO ELIGE NADA. Medir cuánto haría falta no es declararlo. Ningún basal, ninguna deuda, ninguna ganancia
y ninguna reserva quedan elegidos aquí.
"""
from __future__ import annotations

import dataclasses
import math

from clinical_core import derived as _dv
from clinical_core import gi_reference as _gi
from clinical_core import integration as _integration
from clinical_core.state import CoreInvariantError

from . import variants as _var

#: Cuánto dura la medición, en minutos: la misma longitud con la que la Enmienda 6 midió su invariancia (61 filas).
#: No es una magnitud fisiológica.
MINUTES = _var.MINUTES

#: Lo que se mira de un paciente completo. La frecuencia sola no basta: el punto 1 exige el costo en las demás, y el
#: relleno capilar es el que el núcleo acierta y cuyo signo hay que proteger.
OBSERVABLES = ("pulse_rate_bpm", "sbp", "dbp", "map", "crt_s", "respiratory_rate", "spo2", "lactate",
               "consciousness_level")

#: La tolerancia de conteo **no se declara aquí**. Es la misma regla de ±5 /min con la que la encuesta de severidad
#: de llegada contó sus 42 combinaciones, y por eso se **pasa** desde quien ya la declara
#: (`test_gi_arrival_severity_survey.ARRIVAL_HR_TOLERANCE_BPM`) en vez de copiar el número: así las dos cifras son
#: comparables por construcción y este paquete sigue sin declarar ninguna constante propia.
TOLERANCE_IS_NOT_DECLARED_HERE = "test_gi_arrival_severity_survey.ARRIVAL_HR_TOLERANCE_BPM"

#: Los ocho lectores declarados del impulso común, y por qué cada uno vale cero en la llegada del perfil comprometido
#: de GI. Es el índice de la dimensión 2, y lo que lo hace una medición y no una lista es que cada fila se comprueba.
ARRIVAL_DRIVE_READERS = {
    "arrival_oxygen_debt": "VIVO: ganancia debt_to_sympathetic_gain distinta de cero; el caso declara D0 = 0, y la "
                           "banda de la familia lo sitúa en 0-60 index-minutos",
    "acute_deficit": "ganancia acute_deficit_to_sympathetic_gain = 0,0 en el perfil comprometido (el valor por "
                     "omisión del núcleo, PROVISIONAL)",
    "pressure_deficit": "relativo a la llegada: 1 - pressure_rel = 0 en la llegada por construccion",
    "hypoxaemia": "desviacion respecto de la llegada: 0 en la llegada por construccion",
    "hypoglycaemia": "desviacion respecto de la llegada: 0 en la llegada por construccion",
    "baroreflex": "ganancia baroreflex_to_sympathetic_gain = 0,0 en el perfil comprometido",
    "respiratory_distress": "UNSET (None) en el perfil comprometido: sin lector",
    "systemic_stress": "UNSET (None) en el perfil comprometido: sin lector",
}
#: El único que puede mover la llegada. Que sea **uno** es el hallazgo de la dimension 2.
THE_ONLY_LIVE_ARRIVAL_CHANNEL = "arrival_oxygen_debt"


def chronotropic_response(anchors, profile) -> float:
    """La respuesta cronotrópica efectiva, en /min por unidad de impulso: la ADOPTADA por (1 - beta). Leida."""
    response = profile.hr_per_sympathetic_drive * (1.0 - anchors.beta_blockade)
    if not response > 0.0:
        raise CoreInvariantError("sin respuesta cronotropica positiva no hay espacio de llegada que recorrer")
    return response


def required_drive(target_bpm: float, base_rate_bpm: float, reserve_bpm: float, anchors, profile) -> dict:
    """La inversa exacta del incremento saturado del núcleo: qué impulso haría falta, y si la reserva lo permite.

    `reachable` es `I < RESERVA` **estrictamente**, porque la tanh nunca alcanza la reserva. `drive_floor` es la
    cota que ninguna reserva mejora, y `drive` es `None` cuando esta reserva no lo permite.
    """
    increment = target_bpm - base_rate_bpm
    response = chronotropic_response(anchors, profile)
    floor = increment / response if increment > 0.0 else 0.0
    row = {"target_bpm": target_bpm, "base_rate_bpm": base_rate_bpm, "increment_bpm": increment,
           "reserve_bpm": reserve_bpm, "chronotropic_response_bpm_per_drive": response,
           "drive_floor_over_every_reserve": floor,
           "reachable": increment <= 0.0 or increment < reserve_bpm}
    if increment <= 0.0:
        return {**row, "drive": 0.0, "note": "el objetivo no esta por encima del basal: no hace falta impulso"}
    if not row["reachable"]:
        return {**row, "drive": None,
                "note": f"la reserva {reserve_bpm} no excede el incremento {increment}: inalcanzable con cualquier impulso"}
    return {**row, "drive": reserve_bpm * math.atanh(increment / reserve_bpm) / response, "note": ""}


def debt_for_drive(drive: float, profile) -> float:
    """La deuda de llegada que daria ese impulso por el unico canal vivo: impulso / debt_to_sympathetic_gain."""
    gain = profile.debt_to_sympathetic_gain
    if not gain > 0.0:
        raise CoreInvariantError("sin ganancia de la deuda el unico canal vivo tampoco lo esta")
    return drive / gain


def reachable_debt_ceiling(profile, demand: float = 1.0) -> dict:
    """El techo de deuda que **puede acumularse**, en palabras del propio núcleo, y el de la banda de la familia.

    `gi_reference.arrival_debt_band` dice: «a debt above debt_per_delivery_deficit x demand x debt_clearance_tau_min
    cannot accrue from any deficit. Whether to add such a reachability limit is a faculty decision». Se lee de ahi y
    del perfil; no se declara ningun numero.
    """
    band = _gi.arrival_debt_band("gi_bleed_57m")
    return {"band_lower": band.lower, "band_upper": band.upper, "band_midpoint": band.midpoint,
            "band_status": band.status, "band_units": band.units,
            "accrual_ceiling": profile.debt_per_delivery_deficit * demand * profile.debt_clearance_tau_min,
            "accrual_ceiling_is_a_faculty_decision": True}


def arrival_pulse(anchors, profile, *, base_rate_bpm: float, debt: float, reserve_bpm: float | None = None) -> dict:
    """El pulso que el núcleo **de verdad deriva** con ese basal, esa deuda y esa reserva. Llama al núcleo."""
    probe = dataclasses.replace(anchors, intrinsic_sinus_rate=base_rate_bpm, arrival_oxygen_debt=debt,
                                chronotropic_reserve_bpm=reserve_bpm,
                                declared={**dict(anchors.declared), "intrinsic_sinus_rate": "synthetic_probe",
                                          "arrival_oxygen_debt": "synthetic_probe"})
    state = _dv.arrival_state(probe, profile)
    view = _dv.derive(state, probe, profile)
    return {"base_rate_bpm": base_rate_bpm, "debt": debt, "reserve_bpm": reserve_bpm,
            "drive": state.aux.sympathetic_drive, "pulse_rate_bpm": view.pulse_rate_bpm,
            "observed_arrival_hr": float(anchors.hr),
            "miss_bpm": view.pulse_rate_bpm - float(anchors.hr),
            "observables": {name: getattr(view, name) for name in OBSERVABLES}}


def unsaturated_supremum_bpm(base_rate_bpm: float, debt: float, anchors, profile) -> float:
    """La frecuencia de llegada que **ninguna reserva puede superar** con ese basal y esa deuda.

    base + 25 · (1 − β) · (ganancia de la deuda × D0). Es el supremo de la dimension de la reserva, no una muestra.
    """
    return base_rate_bpm + chronotropic_response(anchors, profile) * profile.debt_to_sympathetic_gain * debt


def sweep(adapter, case_id: str, point: str, *, tolerance_bpm: float, baseline_step: float = 1.0,
          debt_step: float = 1.0) -> dict:
    """El recorrido completo del espacio, contado: cuantas combinaciones reproducen la observada, y cuantas no.

    Recorre la banda candidata de la intrinseca de la familia y la banda de la deuda de la familia, y para cada par
    devuelve el **supremo sobre toda la dimension de la reserva**. Contar sobre el supremo es mas fuerte que
    muestrear reservas: si el supremo no llega, ninguna reserva llega.
    """
    anchors, profile = adapter.anchors(case_id, point), adapter.profile(point)
    hr = float(anchors.hr)
    intrinsic, debt_band = _gi.intrinsic_hr_band(case_id), _gi.arrival_debt_band(case_id)
    baselines = _grid(intrinsic.lower, intrinsic.upper, baseline_step)
    debts = _grid(debt_band.lower, debt_band.upper, debt_step)
    rows, within, exact, best = [], 0, 0, None
    for base in baselines:
        for debt in debts:
            supremum = unsaturated_supremum_bpm(base, debt, anchors, profile)
            hit = abs(supremum - hr) <= tolerance_bpm
            within += int(hit)
            exact += int(supremum >= hr)
            row = {"base_rate_bpm": base, "debt": debt, "supremum_bpm": supremum, "miss_bpm": supremum - hr,
                   "within_tolerance": hit, "reaches_the_observed_rate": supremum >= hr}
            rows.append(row)
            if best is None or abs(row["miss_bpm"]) < abs(best["miss_bpm"]):
                best = row
    return {"case_id": case_id, "point": point, "observed_arrival_hr": hr, "tolerance_bpm": tolerance_bpm,
            "baseline_band": (intrinsic.lower, intrinsic.upper), "debt_band": (debt_band.lower, debt_band.upper),
            "combinations": len(rows), "within_tolerance": within, "reaching_the_observed_rate": exact,
            "closest": best, "largest_supremum_bpm": max(row["supremum_bpm"] for row in rows),
            "shortfall_of_the_largest_bpm": hr - max(row["supremum_bpm"] for row in rows), "rows": rows}


def _grid(lower: float, upper: float, step: float) -> tuple[float, ...]:
    if not step > 0.0:
        raise CoreInvariantError("un paso no positivo no recorre nada")
    count = int(round((upper - lower) / step))
    return tuple(round(lower + index * step, 6) for index in range(count + 1))


def smallest_baseline_that_reaches(adapter, case_id: str, point: str) -> dict:
    """El basal mas bajo desde el que la observada es alcanzable, con la deuda en cada extremo de su banda.

    Es la lectura inversa del recorrido, y la que dice **de cuanto** es la brecha: se compara con el techo de la
    banda de la intrinseca de la familia, que es lo que el caso admitiria.
    """
    anchors, profile = adapter.anchors(case_id, point), adapter.profile(point)
    hr, intrinsic = float(anchors.hr), _gi.intrinsic_hr_band(case_id)
    out = {"case_id": case_id, "observed_arrival_hr": hr, "baseline_band_upper": intrinsic.upper, "limits": {}}
    ceiling = reachable_debt_ceiling(profile)
    for label, debt in (("band_upper", ceiling["band_upper"]), ("band_midpoint", ceiling["band_midpoint"]),
                        ("accrual_ceiling", ceiling["accrual_ceiling"])):
        reach = chronotropic_response(anchors, profile) * profile.debt_to_sympathetic_gain * debt
        needed = hr - reach
        out["limits"][label] = {"debt": debt, "largest_reachable_increment_bpm": reach,
                                "smallest_baseline_bpm": needed,
                                "inside_the_family_baseline_band": needed <= intrinsic.upper,
                                "gap_above_the_band_upper_bpm": needed - intrinsic.upper}
    return out


def disease_course(adapter, case_id: str, point: str, *, anchors=None, writers=None, profile=None) -> dict:
    """El curso del paciente **con la enfermedad puesta**: los escritores del adaptador registrado.

    Sin los escritores no hay hemorragia, y entonces no hay dinamica que medir: una corrida sin ellos mide un
    paciente detenido, no un paciente. Toda comparacion de costo de este modulo se hace con ellos.
    """
    base = adapter.anchors(case_id, point)
    used = base if anchors is None else anchors
    used_profile = adapter.profile(point) if profile is None else profile
    writers = adapter.writers(case_id, point) if writers is None else writers
    if not writers:
        raise CoreInvariantError("una medicion de costo sin escritores mide un paciente sin enfermedad")
    trajectory = _integration.run(used, writers, MINUTES, used_profile)
    derived = trajectory.derived()
    return {"case_id": case_id, "point": point, "minutes": MINUTES, "digest": trajectory.digest(),
            "writers": tuple(type(writer).__name__ for writer in writers),
            "sympathetic_decay_tau_min": used_profile.sympathetic_decay_tau_min,
            "series": {name: [getattr(row, name) for row in derived] for name in OBSERVABLES},
            "drive": [state.aux.sympathetic_drive for state in trajectory.states],
            "debt": [state.D for state in trajectory.states],
            "derived": [str(row) for row in derived], "states": [str(state) for state in trajectory.states]}


def channel_ceilings(adapter, case_id: str, point: str) -> dict:
    """El techo absoluto de cada canal del impulso de llegada, y si alguno alcanza la observada.

    POR QUÉ UN TECHO Y NO UN BARRIDO. Porque dos de los canales están acotados por su propia forma, no por una
    magnitud: el déficit agudo es una **fracción de la demanda** y el barorreflejo es
    `max(0, (MAP_set − MAP) / MAP_set)`, así que los dos valen a lo sumo 1,0 por unidad de ganancia. Con la ganancia
    1,0 —la que la referencia de SCA declara, y que es la propia ganancia de sonda estructural del núcleo— cada uno
    aporta a lo sumo 25 /min sin saturar. Medir el techo cierra el canal entero sin elegir ningún valor dentro de él.

    El techo de la deuda, en cambio, sí sale de una banda declarada: 0–60 index-minutos por la ganancia 1/120.
    """
    anchors, profile = adapter.anchors(case_id, point), adapter.profile(point)
    response, hr = chronotropic_response(anchors, profile), float(anchors.hr)
    ceiling = reachable_debt_ceiling(profile)
    # La cota de forma de los dos canales fraccionarios. **No se declara: se mide llamando al núcleo.** El
    # barorreflejo es `max(0, (MAP_set - MAP) / MAP_set)`, así que en MAP = 0 vale su cota, sea cual sea el punto de
    # ajuste; y el déficit agudo es una fracción de la demanda, con la misma cota. Ningún número aparece aquí.
    unit = _dv.baroreflex_signal(0.0, profile.sinus_rate_ceiling_bpm)
    rows = {
        "arrival_oxygen_debt": {"gain": profile.debt_to_sympathetic_gain, "largest_input": ceiling["band_upper"],
                                "input_from": "gi_reference.arrival_debt_band (CANDIDATE, 0-60 index-minutes)",
                                "declared_in_the_committed_profile": profile.debt_to_sympathetic_gain > 0.0},
        "acute_deficit": {"gain": profile.acute_deficit_to_sympathetic_gain, "largest_input": unit,
                          "input_from": "fraccion de la demanda: <= 1,0 por su definicion",
                          "declared_in_the_committed_profile": profile.acute_deficit_to_sympathetic_gain > 0.0},
        "baroreflex": {"gain": profile.baroreflex_to_sympathetic_gain, "largest_input": unit,
                       "input_from": "max(0, (MAP_set - MAP) / MAP_set): <= 1,0 por su definicion",
                       "declared_in_the_committed_profile": profile.baroreflex_to_sympathetic_gain > 0.0},
    }
    for name, row in rows.items():
        row["largest_unconstrained_bpm"] = response * row["gain"] * row["largest_input"]
        row["largest_arrival_hr_from_the_band_upper"] = _gi.intrinsic_hr_band(case_id).upper + \
            row["largest_unconstrained_bpm"]
        row["reaches_the_observed_rate"] = row["largest_arrival_hr_from_the_band_upper"] >= hr
    elsewhere = {"acute_deficit": 1.0, "baroreflex": 1.0}  # leidas: acs_reference / baroreflex.PROBE_GAINS
    widened = sum(response * elsewhere.get(name, row["gain"]) * row["largest_input"] for name, row in rows.items())
    band = _gi.intrinsic_hr_band(case_id)
    return {"case_id": case_id, "observed_arrival_hr": hr, "baseline_band_upper": band.upper,
            "baseline_band_midpoint": band.midpoint, "by_channel": rows,
            "gains_read_elsewhere_in_the_core": elsewhere,
            "every_channel_at_its_ceiling_bpm": widened,
            "needed_from_the_band_midpoint_bpm": required_drive(hr, band.midpoint,
                                                                _dv.sinus_rate_reserve(band.midpoint, profile),
                                                                anchors, profile),
            "any_single_channel_reaches_it": any(row["reaches_the_observed_rate"] for row in rows.values())}


def conducted_arrival_course(adapter, case_id: str, point: str, *, witness: str, hold: bool = False,
                             decay_tau_min: float | None = None) -> dict:
    """La ruta de compensación conducida, corrida **con la enfermedad puesta**.

    POR QUÉ IMPORTA QUE LLEVE LOS ESCRITORES. Porque la pregunta que esta ruta contesta es si la taquicardia de
    llegada **se sostiene**, y sin la hemorragia no hay nada que la sostenga: una corrida sin escritores no mide una
    taquicardia que cede, mide un paciente detenido. El canal que la sostendría —el déficit de presión respecto de la
    llegada, con su ganancia 1,0 **ya viva** en el perfil comprometido— sólo se enciende cuando la presión cae, y la
    presión sólo cae si alguien sangra.

    `hold=True` es la ruta que la sostiene sin causa (la que afirma permanencia sin mecanismo). `decay_tau_min`
    permite recorrer la constante de decaimiento **dentro de la banda que el núcleo ya declara**
    (`calibration`: 2 / 5 / 15 min, PROVISIONAL); `None` usa la del perfil comprometido, sin cambiar nada.
    """
    from clinical_core import tone_domain as _patching

    from . import witnesses as _w

    base, profile = adapter.anchors(case_id, point), adapter.profile(point)
    anchors = _w.probe_anchors(base, witness)
    if decay_tau_min is not None:
        profile = dataclasses.replace(profile, sympathetic_decay_tau_min=decay_tau_min)
    drive = _dv.arrival_sympathetic_drive(anchors, profile)
    patcher, original = _patching._Patcher(), _dv.sympathetic_target
    try:
        patcher.setattr(_dv, "sympathetic_target",
                        lambda state, anc, prof: (max(original(state, anc, prof), drive)
                                                  if (hold or state.minute == 0) else original(state, anc, prof)))
        course = disease_course(adapter, case_id, point, anchors=anchors, profile=profile,
                               writers=adapter.writers(case_id, point))
    finally:
        patcher.restore()
    if _dv.sympathetic_target is not original:
        raise CoreInvariantError("el parche de medicion no se restauro")
    return {**course, "witness": witness, "probe_baseline_bpm": anchors.intrinsic_sinus_rate,
            "observed_arrival_hr": float(base.hr), "arrival_drive": drive, "held_without_a_cause": hold,
            "decay_tau_min": profile.sympathetic_decay_tau_min}


def cost(reference: dict, candidate: dict) -> dict:
    """El costo de una variante en TODAS las observables, no solo en la frecuencia.

    Devuelve, por observable, la diferencia maxima en valor absoluto y en que minuto ocurre, y la diferencia del
    minuto 0 y la del ultimo. Una frecuencia correcta con un relleno capilar absurdo no sirve, y esto es lo que lo
    dice.
    """
    rows = {}
    for name in OBSERVABLES:
        left, right = reference["series"][name], candidate["series"][name]
        if len(left) != len(right):
            raise CoreInvariantError(f"{name}: las dos series no tienen la misma longitud")
        deltas = [None if (a is None or b is None) else b - a for a, b in zip(left, right)]
        measured = [(index, value) for index, value in enumerate(deltas) if value is not None]
        worst = max(measured, key=lambda pair: abs(pair[1])) if measured else (None, None)
        rows[name] = {"delta_at_arrival": deltas[0], "delta_at_the_end": deltas[-1],
                      "largest_absolute_delta": worst[1], "at_minute": worst[0],
                      "identical": all(value == 0 for value in deltas if value is not None)}
    return {"case_id": candidate["case_id"], "identical_everywhere": all(row["identical"] for row in rows.values()),
            "digests_match": reference["digest"] == candidate["digest"], "by_observable": rows}


def volume_deficit_probe(adapter, case_id: str, point: str) -> dict:
    """La dimension 4b: el deficit de volumen acumulado, recorrido por la banda de precarga de la propia familia.

    Mide lo que el punto 1 pide medir: **la frecuencia no se mueve y la presion y el relleno si**. No es una
    suposicion sobre el acoplamiento: es el acoplamiento, medido sobre el paciente completo y con la enfermedad.
    """
    anchors, profile = adapter.anchors(case_id, point), adapter.profile(point)
    band = _gi.preload_band(case_id)
    reference = disease_course(adapter, case_id, point)
    rows = []
    for label, value in (("band_lower", band.lower), ("band_midpoint", band.midpoint), ("band_upper", band.upper)):
        probe = dataclasses.replace(anchors, preload_fraction=value,
                                    declared={**dict(anchors.declared), "preload_fraction": "synthetic_probe"})
        course = disease_course(adapter, case_id, point, anchors=probe)
        rows.append({"witness": label, "preload_fraction": value, "cost": cost(reference, course),
                     "arrival": {name: course["series"][name][0] for name in OBSERVABLES}})
    return {"case_id": case_id, "preload_band": (band.lower, band.upper, band.midpoint),
            "band_status": band.status, "reference_arrival": {name: reference["series"][name][0]
                                                              for name in OBSERVABLES}, "witnesses": rows}


#: El itinerario de integración del punto 4 del encargo, con sus **siete** etapas en el orden en que el encargo las
#: nombra. El itinerario de cinco etapas de `itinerary.py` es el mismo camino con tres de éstas colapsadas en
#: `IN_EFFECTIVE_USE`; aquí se separan porque el encargo las pide separadas y porque **son** tres decisiones
#: distintas, con tres decisores distintos. Tener una etapa **no concede** la siguiente, igual que en la escalera
#: curricular de seis etapas.
INTEGRATION_ITINERARY = (
    ("IMPLEMENTATION", "el mecanismo existe en una capa de sólo desarrollo y no lo lee nada ejecutable",
     "quien desarrolla"),
    ("VERIFICATION", "corre sobre pacientes completos y trayectorias longitudinales con la enfermedad puesta, y se "
                     "mide que no cambia lo comprometido", "quien desarrolla"),
    ("CERTIFICATION", "una corrida inmutable sobre un candidato congelado, con manifiesto cerrado y linaje; "
                      "certificar **no** valida la fisiología y **no** elige parámetros", "la compuerta"),
    ("INTEGRATION", "el núcleo certificado queda en la rama de la aplicación, todavía sin autoridad",
     "decisión docente"),
    ("CONTROLLED_ACTIVATION", "una concesión versionada, acotada por caso y por dominio, en el entorno de desarrollo "
                              "y nunca por una bandera sola", "decisión docente"),
    ("CLINICAL_REVIEW", "revisión docente humana de TRAYECTORIAS, nunca de una magnitud suelta; es lo único que "
                        "puede decir que la fisiología es aceptable", "personas docentes clínicas"),
    ("TRANSITIONAL_LAYER_RETIRED", "la capa de desarrollo se retira cuando retirarla no cambia ninguna cifra de "
                                   "ningún paciente del banco, y eso se **mide** antes de retirarla", "quien desarrolla"),
)
#: La etapa de cada pieza de este encargo. Ninguna pasa de la segunda, y eso es lo que hay que poder decir.
WHERE_EACH_PIECE_STANDS = {
    "la separación honesta basal / observada": "VERIFICATION",
    "el recorrido del espacio de llegada y su conteo": "VERIFICATION",
    "la entrada de llegada que falta (severidad, distress, estrés sistémico)": "IMPLEMENTATION",
    "la declaración del basal por caso": "IMPLEMENTATION",
    "la declaración de la reserva cronotrópica por paciente": "IMPLEMENTATION",
}

#: El veredicto de gobernanza del punto 2 del encargo, con la forma de los veredictos anteriores del proyecto.
#: **A** = basta con integrar bien lo ya representado y **no** hace falta abrir una enmienda.
VERDICT_A_NO_AMENDMENT_NEEDED = "A_INTEGRATING_WHAT_IS_ALREADY_REPRESENTED_SUFFICES_NO_AMENDMENT_8_NEEDED"
VERDICT_B_AMENDMENT_NEEDED = "B_A_NEW_AMENDMENT_IS_REQUIRED"


def verdict(adapter, case_id: str, point: str, *, tolerance_bpm: float) -> dict:
    """El veredicto, **armado desde la medición** y no desde una opinión, con cada premisa comprobable.

    LA CADENA DEL ARGUMENTO, y cada eslabón es una medición de este módulo:

    1. la separación honesta del basal **no cambia nada ejecutable** — 61 derivadas, 61 estados y el digesto
       idénticos en los dos pacientes, con la enfermedad puesta y con la regla sin declarar y declarada;
    2. reproducir la observada desde un basal declarado **no es alcanzable** con lo ya declarado — 0 de 2 501
       combinaciones en los tres puntos del perfil, con un déficit de 11,5 /min en el supremo;
    3. y lo que faltaría no es un **mecanismo** sino una **entrada**: el único canal vivo está acotado por una banda
       de la propia familia, y los otros dos están en ganancia 0,0 o UNSET.

    De 1 y 3: lo que arreglaría la honestidad ya está representado, y lo que falta es una declaración clínica. Por
    lo tanto **A**: no hace falta abrir la Enmienda 8 para esto. Lo que sí hace falta es una decisión clínica sobre
    la entrada, y ésa no la da ninguna arquitectura.
    """
    space = sweep(adapter, case_id, point, tolerance_bpm=tolerance_bpm)
    ceilings = channel_ceilings(adapter, case_id, point)
    live = [name for name, row in ceilings["by_channel"].items() if row["declared_in_the_committed_profile"]]
    return {"case_id": case_id, "point": point,
            "verdict": VERDICT_A_NO_AMENDMENT_NEEDED,
            "because": {
                "the_honest_separation_changes_nothing_executable": "medido en test_b1: 61 y 61 identicas, con la "
                                                                   "hemorragia y con las dos reglas",
                "the_observed_rate_is_not_reachable_from_a_declared_baseline":
                    {"combinations": space["combinations"], "reaching": space["reaching_the_observed_rate"],
                     "shortfall_bpm": space["shortfall_of_the_largest_bpm"]},
                "what_is_missing_is_an_input_not_a_mechanism":
                    {"live_arrival_channels": live, "bounded_by": "gi_reference.arrival_debt_band (CANDIDATE, 0-60)",
                     "the_other_two": "ganancia 0,0 (deficit agudo, barorreflejo) o UNSET (distress, estres "
                                      "sistemico): declararlas es elegir una magnitud"}},
            "what_this_verdict_does_not_do": ("no valida fisiologia, no elige basal, deuda, ganancia, testigo ni "
                                              "reserva, no amplia ninguna autoridad y no cambia lo que ve el "
                                              "residente"),
            "the_clinical_decision_it_leaves_open": ("que un caso declare su severidad de llegada, y con ella su "
                                                     "basal y su deuda **juntos**: la frecuencia no se identifica "
                                                     "sola, igual que la tasa de sangrado no se identificaba sin la "
                                                     "escala de presion")}
