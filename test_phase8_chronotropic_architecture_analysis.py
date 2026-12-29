"""Las ocho cantidades cronotrópicas, separadas, medidas y con su análisis de sensibilidad.

*[2026-12-29, punto 3 del mandato: «Separa el estado fisiológico previo al encuentro, la frecuencia intrínseca, la
frecuencia observada, la compensación simpática, la reserva cronotrópica, el ritmo, la conducción y la frecuencia de
escape. Reutiliza los mecanismos comunes existentes. **No inventes valores basales simplemente porque el caso sólo
declara una frecuencia observada.** Desarrolla variantes experimentales, pruebas de invariancia, análisis de
sensibilidad y el itinerario de integración. **No alteres el candidato que se está certificando.**»]*

DE DÓNDE PARTE. De `docs/PHASE7_ARRIVAL_HEART_RATE.md` y de `test_arrival_heart_rate_decomposition_analysis.py`, que
ya midieron que en seis de siete pacientes el **ritmo de las anclas** lleva la frecuencia observada y que la
compensación simpática es la única de las cantidades sin campo propio. Nada de eso se vuelve a medir aquí: los siete
pacientes se **reutilizan** importando la lista de ese arnés.

LA CORRECCIÓN DE LA PREMISA, que esta etapa acata (2026-12-29 noche, FD-RATE3-02,
`docs/PHASE7_ARRIVAL_RATE_DISCREPANCY.md` §2). Aquel primer documento dijo que la compensación simpática «no tiene
campo»: **es falso**. El canal existe, está conectado y varía entre pacientes. De las ocho cantidades del punto 3,
**seis ya tienen sitio en el núcleo**, así que esta etapa **cierra lo que falta y conecta las entradas**, y no
construye una arquitectura paralela: todo lo que lee lo lee del núcleo. Lo medido de ese canal se **reutiliza** de
`test_arrival_rate_discrepancy_analysis.sympathetic_channel()` y no se vuelve a medir.

LO QUE ESTA ETAPA AÑADE: separar **tres** cantidades que hoy se presentan como una.

1. **la parte informada**, `heart_rate_decomposition['arrival_sympathetic_bpm']`, que es una **resta** contra el
   basal con respaldo: cuando el basal se lee de la observada vale `0.0`, y eso no es una medición de la fisiología
   sino la consecuencia aritmética del respaldo;
2. **el impulso fisiológico**, `aux.sympathetic_drive`, que sale de las entradas del estado;
3. **el incremento que llega a la frecuencia**, `sympathetic_increment`, topado por la reserva: la única de las tres
   que mueve el pulso.

Medido: (1) y (3) discrepan **52,0 /min** en `asthma_49m` y **36,4 /min** en `pulmonary_embolism_61m`, y el núcleo
informa la diferencia como `mismatch_bpm` sin absorberla. Y de las ocho entradas declaradas del impulso común, las
dos que el asma necesitaría —`distress_to_sympathetic_gain` y `systemic_stress_to_sympathetic_gain`— están **UNSET**
en los perfiles medidos, con el estímulo de llegada en **0**: falta la **entrada**, no el canal.

LO QUE SE MIDIÓ (las cifras exactas las fija `test_phase8_chronotropic_architecture.py`):

* **la procedencia del basal** (lo mismo que la discrepancia midió por su lado, aquí con el estado de declaración
  explícito): de los siete pacientes, **ninguno** declara su intrínseca como caso. Cinco llevan un
  valor, y los cinco con procedencia `synthetic_probe`; en dos de esos cinco el valor **es** la frecuencia observada,
  porque la banda de la propia familia topa en `min(medio, hr)` y en una llegada bradicárdica el tope muerde siempre;
* **la invariancia**: los dos pacientes de la familia migrada corren 61 minutos con el lector de esta capa puesto en
  lugar del del núcleo y dan **61 derivadas, 61 estados y el mismo digesto**, fila por fila. A diferencia de las
  Enmiendas 6 y 7, el digesto **no** se mueve, y es correcto que no se mueva: el perfil no ganó ningún campo porque
  esta etapa **no edita el núcleo**;
* **la sensibilidad**: con el basal puesto en los tres testigos que la familia ya declaraba (60 / 80 / 100 /min,
  leídos de `gi_reference.RESTING_HR`, **ninguno elegido**), la frecuencia de llegada que el núcleo deriva se mueve
  entre 60 y 100 /min contra los 124 observados; conducida como impulso de llegada a la respuesta cronotrópica ya
  ADOPTADA, vuelve a 118,1 / 121,1 / 123,2 y el residuo que queda es **la saturación de la tanh existente**;
* **el hallazgo clínico**: conducida y dejada decaer con la constante de tiempo que el núcleo **ya declara**
  (`sympathetic_decay_tau_min = 15`), la taquicardia de una hemorragia **no tratada** se resuelve sola antes del
  minuto 60. O sea que la compensación no se puede inyectar en la llegada: necesita una causa que la sostenga, y en
  esta familia esa causa —la severidad de llegada— no está declarada y el impulso de llegada vale 0.

Esta capa **sólo lee** y **no elige ninguna constante**.
"""
from __future__ import annotations

import functools

import phase8_chronotropic as p8
from phase8_chronotropic import architecture as arq
from phase8_chronotropic import insertion as ins
from phase8_chronotropic import itinerary as itin
from phase8_chronotropic import variants as var
from phase8_chronotropic import witnesses as wit

#: Los siete pacientes, **reutilizados** del arnés del punto 5: mismos mecanismos, misma lista, sin copiarla.
import test_arrival_heart_rate_decomposition_analysis as phase7           # noqa: E402

PATIENTS = phase7.PATIENTS
#: Los dos pacientes de la familia migrada, que son sobre los que se mide la invariancia y la sensibilidad, como
#: hicieron las Enmiendas 6 y 7.
MIGRATED = ("gi_bleed_57m", "gi_bleed_72f")
MIGRATED_FAMILY = "gi_bleed"
POINT = "CENTER_REFERENCE"
#: La familia de la conducción, con sus cuatro causas distintas de bradicardia: estructural, farmacológica (dos) y
#: electrolítica. Es el contraste que separa el ritmo y el escape del basal sinusal.
CONDUCTION_FAMILY = "bradycardia"


def _adapter(family: str):
    """El adaptador registrado de la familia, por el mismo camino que el arnés del punto 5."""
    return phase7._adapter(family)


def _migrated_adapter():
    adapter = _adapter(MIGRATED_FAMILY)
    return adapter.witness(POINT) if hasattr(adapter, "witness") else adapter


@functools.lru_cache(maxsize=1)
def quantities_over_the_patients() -> dict:
    """Las ocho cantidades de cada paciente, con el estado de declaración de cada una. No corre ningún curso."""
    rows = {}
    for family, case, mechanism in PATIENTS:
        adapter = _adapter(family)
        if adapter is None:
            rows[case] = {"error": "sin adaptador"}
            continue
        try:
            anchors, profile = adapter.anchors(case, "midpoint"), adapter.profile("midpoint")
        except Exception as exc:                                           # noqa: BLE001
            rows[case] = {"error": f"{type(exc).__name__}: {exc}"}
            continue
        reading = arq.reading(anchors, profile, rule=arq.DECLARED_BASELINE_OR_CONDUCTION)
        unset = arq.reading(anchors, profile)
        rows[case] = {
            "family": family, "mechanism": mechanism,
            "observed_bpm": reading["observed_rate"]["rate_bpm"],
            "baseline_bpm": reading["intrinsic_rate"]["rate_bpm"],
            "baseline_state": reading["intrinsic_rate"]["state"],
            "baseline_source": reading["intrinsic_rate"]["source"],
            "baseline_equals_the_observed": reading["intrinsic_rate"]["equals_the_observed_rate"],
            "what_the_core_reads_as_the_baseline": reading["intrinsic_rate"]["what_the_core_reads_as_the_baseline"],
            "compensation_bpm": reading["sympathetic_compensation"]["bpm"],
            "compensation_state": reading["sympathetic_compensation"]["state"],
            "compensation_from_a_case_declaration": reading["sympathetic_compensation"].get(
                "from_a_case_declaration", False),
            "the_core_reports_compensation_bpm": reading["sympathetic_compensation"][
                "what_the_core_reports_today_bpm"],
            "reserve_bpm": reading["chronotropic_reserve"]["reserve_bpm"],
            "reserve_state": reading["chronotropic_reserve"]["state"],
            "rhythm_code": reading["rhythm"]["code"],
            "conduction_block_declared": reading["conduction"]["structural_block_declared"],
            "conduction_rule": reading["conduction"]["rule"],
            "conduction_rule_consulted": reading["conduction"]["rule_consulted"],
            "escape_bpm": reading["escape_rate"]["rate_bpm"],
            "pre_encounter_declared": reading["pre_encounter_state"]["declared_by_the_case"],
            "executable_baseline_bpm": reading["executable_baseline"]["rate_bpm"],
            "executable_is_a_baseline_claim": reading["executable_baseline"]["is_a_baseline_claim"],
            # Con la regla apagada esta capa no afirma NADA, que es lo que la hace inerte.
            "with_the_rule_unset_the_layer_asserts": unset["sympathetic_compensation"]["bpm"],
        }
    return rows


def the_false_zero() -> dict:
    """**El defecto que esta etapa nombra, contado:** dónde el núcleo afirma que la compensación es cero."""
    rows = {case: row for case, row in quantities_over_the_patients().items() if "error" not in row}
    zero = sorted(case for case, row in rows.items() if row["the_core_reports_compensation_bpm"] == 0.0)
    unknown = sorted(case for case, row in rows.items() if row["compensation_bpm"] is None)
    resting_upper = wit.WITNESSES["HIGH"]
    tachycardic = sorted(case for case in zero if rows[case]["observed_bpm"] > resting_upper)
    return {
        "patients_measured": len(rows),
        "the_core_reports_zero_compensation": tuple(zero),
        "how_many": len(zero),
        "and_of_those_arrive_above_the_resting_upper_bound": tuple(tachycardic),
        "the_resting_upper_bound_read_from": "gi_reference.RESTING_HR (el alto del rango de reposo)",
        "this_layer_reports_unknown_instead": tuple(unknown),
        "no_case_declares_its_baseline": tuple(
            sorted(case for case, row in rows.items() if row["baseline_state"] == arq.DECLARED)) == (),
        "how_many_carry_a_synthetic_probe": sum(
            1 for row in rows.values() if row["baseline_state"] == arq.SYNTHETIC_PROBE),
        "and_of_those_the_probe_equals_the_observed": sorted(
            case for case, row in rows.items()
            if row["baseline_state"] == arq.SYNTHETIC_PROBE and row["baseline_equals_the_observed"]),
        "why_the_probe_can_equal_the_observed": ("la banda de la familia topa el basal en `min(medio, hr)`, así que "
                                                 "en una llegada bradicárdica el tope muerde y el basal colapsa "
                                                 "sobre la observada"),
        "what_it_means": ("un valor por omisión se volvió una afirmación: el modelo no dice «no sé», dice «no hay "
                          "compensación», y lo dice de pacientes que llegan taquicárdicos"),
        "and_it_is_not_the_channel": ("el canal existe y varía entre pacientes "
                                      "(`docs/PHASE7_ARRIVAL_RATE_DISCREPANCY.md` §2): este cero es el de la RESTA, "
                                      "no el del impulso, y los dos ceros se parecen y no son el mismo"),
    }


@functools.lru_cache(maxsize=1)
def invariance() -> dict:
    """**La invariancia, medida sobre pacientes:** 61 derivadas y 61 estados, con el lector de esta capa puesto.

    El lector de esta capa (`architecture.core_reader_substitute`) sustituye a `derived.intrinsic_sinus_rate` durante
    la corrida y se restaura siempre. Con la regla apagada y con `DECLARED_BASELINE_ONLY` —los dos casos en que no
    hay basal declarado— el curso tiene que ser **idéntico fila por fila**, y el digesto también, porque esta etapa
    no edita el núcleo y el perfil no gana ningún campo.
    """
    adapter, rows = _migrated_adapter(), {}
    for case in MIGRATED:
        committed = var.committed(adapter, case, POINT)
        unset = var.with_the_named_fallback(adapter, case, POINT, rule=None)
        declared_only = var.with_the_named_fallback(adapter, case, POINT, rule=arq.DECLARED_BASELINE_ONLY)
        moved = var.variant(adapter, case, POINT, witness="CENTER_REFERENCE",
                            route=arq.REPORTED_NOT_CONDUCTED)
        rows[case] = {
            "rows": len(committed["derived"]),
            "states": len(committed["states"]),
            "identical_with_the_rule_unset": (committed["derived"] == unset["derived"]
                                              and committed["states"] == unset["states"]),
            "identical_with_the_named_fallback": (committed["derived"] == declared_only["derived"]
                                                  and committed["states"] == declared_only["states"]),
            "the_digest_does_not_move": committed["digest"] == declared_only["digest"],
            "why_the_digest_does_not_move": ("el digesto cubre el perfil, y el perfil no ganó ningún campo porque "
                                             "esta etapa no edita `clinical_core/`; en las Enmiendas 6 y 7 sí se "
                                             "movía, y por eso aquellas lo exigían"),
            # Y la prueba de que la comparación mide algo: con un basal puesto, el curso SÍ cambia.
            "a_declared_baseline_does_move_the_course": committed["derived"] != moved["derived"],
            "committed_arrival_hr": committed["hr"][0],
            "moved_arrival_hr": moved["hr"][0],
        }
    return rows


@functools.lru_cache(maxsize=1)
def sensitivity() -> dict:
    """**El análisis de sensibilidad:** tres testigos x tres rutas x los dos pacientes de la familia migrada.

    Ninguno de los tres testigos está elegido ni calibrado, y los tres se leen de `gi_reference.RESTING_HR`.
    """
    adapter, rows = _migrated_adapter(), {}
    for case in MIGRATED:
        for witness in wit.WITNESS_NAMES:
            for route in arq.COMPENSATION_ROUTES:
                run = var.variant(adapter, case, POINT, witness=witness, route=route)
                series = run["hr"]
                rows[(case, witness, route)] = {
                    "observed_arrival_hr": run["observed_arrival_hr"],
                    "probe_bpm": run["probe"]["probe_bpm"],
                    "the_band_cap_bit": run["probe"]["the_band_cap_bit"],
                    "compensation_bpm": run["observed_arrival_hr"] - run["probe"]["probe_bpm"],
                    "arrival_drive": run["arrival_drive"],
                    "reserve_bpm": run["reserve_bpm"],
                    "unconstrained_bpm": run["unconstrained_bpm"],
                    "saturated_bpm": run["saturated_bpm"],
                    "decay_tau_min": run["decay_tau_min"],
                    "hr_at_0": series[0], "hr_at_15": series[15], "hr_at_30": series[30], "hr_at_60": series[-1],
                    "residual_at_0": series[0] - run["observed_arrival_hr"],
                    "residual_at_60": series[-1] - run["observed_arrival_hr"],
                    "pressure_moved": run["sbp"][0] != run["sbp"][-1] or run["map"][0] != run["map"][-1],
                }
    return rows


def what_the_drive_reaches() -> dict:
    """**A dónde llega el impulso simpático, y a dónde no**: lo dice el propio núcleo, no esta capa.

    `pressure_tone.FORBIDDEN` nombra `sympathetic_drive`, `rate_bpm` e `intrinsic_sinus_rate` entre lo que el dominio
    de la presión **no puede leer**. Así que conducir la compensación por el impulso común toca la frecuencia y no la
    presión, y eso es estructural y declarado, no un cero de este perfil.
    """
    from clinical_core import pressure_tone as pt
    rows = sensitivity()
    conducted = [row for key, row in rows.items() if key[-1] != arq.REPORTED_NOT_CONDUCTED]
    return {
        "the_pressure_domain_may_not_read": tuple(name for name in pt.FORBIDDEN
                                                  if name in ("sympathetic_drive", "rate_bpm",
                                                              "intrinsic_sinus_rate")),
        "measured_pressure_moved_in_any_conducted_run": any(row["pressure_moved"] for row in conducted),
        "what_it_means": ("la compensación conducida mueve la frecuencia y nada más: el dominio de la presión tiene "
                          "prohibido leer el impulso, y la medición lo confirma"),
    }


def the_clinical_finding() -> dict:
    """**El hallazgo que decide el itinerario:** la compensación no se puede inyectar en la llegada."""
    rows = sensitivity()
    decaying = {case: rows[(case, "CENTER_REFERENCE", arq.CONDUCTED_AND_DECAYING)] for case in MIGRATED}
    return {
        "with_the_core_own_tau": {case: {"tau_min": row["decay_tau_min"], "hr_at_0": row["hr_at_0"],
                                         "hr_at_60": row["hr_at_60"], "observed": row["observed_arrival_hr"]}
                                  for case, row in decaying.items()},
        "the_patient_is_not_treated": "las corridas no llevan ninguna intervención: `integration.run(..., (), 60, ...)`",
        "what_it_means": ("con la constante de tiempo que el núcleo ya declara, la taquicardia de una hemorragia no "
                          "tratada se resuelve sola antes del minuto 60, que es clínicamente falso; así que la "
                          "compensación necesita una causa que la sostenga, no una inyección en la llegada"),
        "what_would_sustain_it": ("la severidad de llegada, que en esta familia no está declarada: el impulso de "
                                  "llegada vale 0 y la ganancia del déficit agudo de este perfil vale 0, así que el "
                                  "único canal vivo es la deuda, y la deuda vale 0"),
        "already_measured_elsewhere": ("`test_gi_arrival_severity_survey.py` midió las 42 combinaciones admisibles de "
                                       "severidad de llegada: 1 cumple la regla de +-5 /min y ninguna reproduce los "
                                       "124 /min, así que la frecuencia no es promovible por declaración"),
    }


def the_channel_exists() -> dict:
    """**El canal simpático, reutilizado y no vuelto a medir:** existe, varía entre pacientes y en el asma vale 0.

    Se lee de `test_arrival_rate_discrepancy_analysis.sympathetic_channel()`, que lo midió la misma noche sobre diez
    pacientes. Esta etapa no lo remide: lo cita y lo usa como premisa.
    """
    import test_arrival_rate_discrepancy_analysis as discrepancy
    medido = discrepancy.sympathetic_channel()
    return {"measured_by": "test_arrival_rate_discrepancy_analysis.sympathetic_channel",
            "the_drive_varies_between_patients": medido["the_drive_varies_between_patients"],
            "asthma_drive_is_zero": medido["asthma_drive_is_zero"],
            "no_case_declares_a_chronotropic_reserve": medido["no_case_declares_a_chronotropic_reserve"],
            "no_case_declares_a_respiratory_distress": medido["no_case_declares_a_respiratory_distress"],
            "per_case": medido["per_case"],
            "so_this_stage_does_not": "construir un segundo canal: el del núcleo se lee tal cual"}


@functools.lru_cache(maxsize=1)
def drive_input_inventory() -> dict:
    """**Las entradas del impulso, no el canal:** en qué estado está cada una, por paciente y por perfil real."""
    rows = {}
    for family, case, _mechanism in PATIENTS:
        adapter = _adapter(family)
        if adapter is None:
            continue
        try:
            anchors, profile = adapter.anchors(case, "midpoint"), adapter.profile("midpoint")
        except Exception:                                                  # noqa: BLE001
            continue
        inventory = arq.drive_inputs(anchors, profile)
        rows[case] = {"gains_live": inventory["gains_live"], "gains_unset": inventory["gains_unset"],
                      "arrival_stimuli_all_zero": inventory["arrival_stimuli_all_zero"]}
    unset_everywhere = sorted(set.intersection(*(set(row["gains_unset"]) for row in rows.values()))) if rows else []
    return {"per_case": rows, "unset_in_every_patient": tuple(unset_everywhere),
            "how_many_patients": len(rows),
            "what_it_means": ("los dos lectores que la taquicardia del asma necesitaría están UNSET en todos los "
                              "perfiles medidos, y el estímulo de llegada que los alimentaría vale 0: lo que falta "
                              "es un dato del paciente, no una constante del modelo"),
            "and_the_literature_forbids": ("derivar la ganancia del distress de la obstrucción "
                                           "(`ASTHMA_HEART_RATE_DOES_NOT_TRACK_OBSTRUCTION`, "
                                           "`docs/PHASE7_DISTRESS_GAIN.md` §4): esta etapa no elige ninguna "
                                           "ganancia ni ningún testigo")}


@functools.lru_cache(maxsize=1)
def the_three_compensations() -> dict:
    """**Las tres cantidades que hoy se presentan como una**, medidas y comparadas paciente por paciente."""
    rows = {}
    for family, case, _mechanism in PATIENTS:
        adapter = _adapter(family)
        if adapter is None:
            continue
        try:
            anchors, profile = adapter.anchors(case, "midpoint"), adapter.profile("midpoint")
        except Exception:                                                  # noqa: BLE001
            continue
        rows[case] = arq.the_three_compensations(anchors, profile)
    disagree = sorted(case for case, row in rows.items() if not row["they_agree"])
    return {"per_case": rows, "they_disagree_in": tuple(disagree),
            "largest_disagreement_bpm": max((abs(row["mismatch_bpm"]) for row in rows.values()), default=0.0),
            "what_it_means": ("la parte informada no es el incremento que llega a la frecuencia, y presentarlas como "
                              "«la compensación» es lo que esta etapa separa; el núcleo ya informa la diferencia y "
                              "no la absorbe con un residuo, que es lo correcto")}


def what_opening_amendment_8_requires() -> dict:
    """Lo que costaría llevar esto al núcleo, **leído** de las concesiones vivas."""
    return {**ins.what_opening_it_would_require(), "insertion_proofs": ins.proofs(),
            "new_files_exist": ins.new_files_exist(), "status": ins.STATUS}


def integration_itinerary() -> dict:
    """El itinerario del punto 8, con la etapa de cada mecanismo."""
    return {"stages": itin.STAGES, "mechanisms": {name: row["stage"] for name, row in itin.ITINERARY.items()},
            "never_granted": itin.NEVER_GRANTED_BY_THIS_ITINERARY, "problems": itin.problems()}


def problems() -> list:
    """Todo lo que esta capa comprueba de sí misma. Vacío es lo que se espera."""
    found = list(itin.problems())
    rows = quantities_over_the_patients()
    for case, row in rows.items():
        if "error" in row:
            found.append(f"{case}: {row['error']}")
            continue
        if row["observed_bpm"] is None:
            found.append(f"{case}: sin frecuencia observada")
        if row["with_the_rule_unset_the_layer_asserts"] is not None:
            found.append(f"{case}: con la regla apagada esta capa afirma algo")
        if row["baseline_state"] == arq.SYNTHETIC_PROBE and row["compensation_from_a_case_declaration"]:
            found.append(f"{case}: una sonda sintética se ascendió a declaración del caso")
    for case, row in invariance().items():
        if not (row["rows"] == row["states"] == 61):
            found.append(f"{case}: la corrida no tiene 61 filas")
        if not row["identical_with_the_rule_unset"]:
            found.append(f"{case}: con la regla apagada el curso cambió")
        if not row["identical_with_the_named_fallback"]:
            found.append(f"{case}: con el respaldo nombrado el curso cambió")
        if not row["the_digest_does_not_move"]:
            found.append(f"{case}: el digesto se movió sin que el núcleo cambiara")
        if not row["a_declared_baseline_does_move_the_course"]:
            found.append(f"{case}: un basal declarado no movió nada, así que la comparación no mide")
    for name, proof in ins.proofs().items():
        if not proof.get("round_trips_byte_for_byte"):
            found.append(f"{name}: la inserción no vuelve byte a byte")
        if proof.get("is_applied_on_disk"):
            found.append(f"{name}: la inserción está aplicada, y esta etapa no abre la enmienda")
        if not proof.get("measured_against_matches"):
            found.append(f"{name}: el archivo vivo no es el que se midió")
    canal = the_channel_exists()
    if not canal["the_drive_varies_between_patients"]:
        found.append("el canal simpático no varía entre pacientes: la premisa corregida no se sostiene")
    tres = the_three_compensations()
    if not tres["they_disagree_in"]:
        found.append("las tres cantidades coinciden en todos los pacientes: la separación no se está ejercitando")
    if "respiratory_distress" not in drive_input_inventory()["unset_in_every_patient"]:
        found.append("el lector del distress ya no está UNSET en todos: la medición de las entradas caducó")
    if len(p8.QUANTITIES) != 8:
        found.append("las ocho cantidades del punto 3")
    if wit.CHOSEN is not None or arq.CHOSEN_ROUTE is not None:
        found.append("algo quedó elegido, y esta etapa no elige nada")
    return found


def what_this_does_not_do() -> tuple:
    return arq.what_this_layer_does_not_do()
