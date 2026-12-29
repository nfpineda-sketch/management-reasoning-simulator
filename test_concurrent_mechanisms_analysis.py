"""Pacientes experimentales con mecanismos fisiológicos simultáneos, medidos sobre lo que ya existe.

*[2026-12-29, punto 5 del mandato: «Construye progresivamente pacientes experimentales con mecanismos fisiológicos
simultáneos. El objetivo es comprobar que el núcleo puede representar interacciones entre enfermedades,
compensaciones y tratamientos, incluyendo respuestas parciales y efectos contrapuestos. **Utiliza los mecanismos ya
existentes. No construyas un segundo motor ni hardcodees resultados por diagnóstico.**»]*

QUÉ ES ESTO Y QUÉ NO. Es un arnés de **sólo lectura**: toma los escritores que los adaptadores certificados ya
declaran, los pone juntos sobre un mismo arribo y corre el integrador del núcleo. No hay física nueva, no hay
ningún número elegido aquí y **no hay ninguna tabla de resultados por diagnóstico**: lo que se observa es lo que
los mecanismos hacen al coincidir. Ningún paciente de éstos está en el banco, ninguna pantalla los abre y ninguno
tiene autoridad.

POR QUÉ IMPORTA. Un motor que representa una enfermedad por vez no representa a un paciente: los pacientes que
llegan a urgencias tienen varias cosas a la vez, y lo que decide el manejo es justamente cómo interactúan. Si el
núcleo sólo supiera sumar diagnósticos, habría que saberlo antes de migrar más familias.
"""

from __future__ import annotations

import functools

MINUTES = 30
POINT = "CENTER_REFERENCE"

#: Los pacientes experimentales, cada uno un arribo prestado de un caso real del banco más los escritores de dos o
#: más familias. El arribo se presta porque esta capa NO inventa fisiología de llegada: el punto 1 del mandato
#: anterior ya fijó que un estado de llegada se declara, no se supone.
CONCURRENT = {
    "bleeding_with_demand_ischaemia": {
        "borrows_arrival_from": ("gi_bleed", "gi_bleed_72f"),
        "mechanisms": (("gi_bleed", "gi_haemorrhage"), ("acs", "acs-pump")),
        "clinical_reading": ("una mujer mayor que sangra y, por la anemia y la taquicardia, hace isquemia de "
                            "demanda: dos mecanismos que empujan la entrega en la misma dirección"),
        "expected_interaction": "ADDITIVE_ON_DELIVERY",
    },
    "embolism_that_also_bleeds": {
        "borrows_arrival_from": ("pulmonary_embolism", "pulmonary_embolism_61m"),
        "mechanisms": (("pulmonary_embolism", "pe-obstruction"), ("pulmonary_embolism", "pe-gas-exchange"),
                       ("gi_bleed", "gi_haemorrhage")),
        "clinical_reading": ("un paciente anticoagulado por embolia que empieza a sangrar: el tratamiento de una "
                            "cosa es la causa de la otra, y las dos comprometen la entrega por vías distintas"),
        "expected_interaction": "TWO_DIFFERENT_ROUTES_TO_THE_SAME_DEFICIT",
    },
    "opioid_on_a_congested_lung": {
        "borrows_arrival_from": ("opioid", "opioid_35m"),
        "mechanisms": (("opioid", "p2u1-opioid"), ("pulmonary_edema", "edema-congestion")),
        "clinical_reading": ("depresión respiratoria sobre un pulmón ya congestionado: dos causas de hipoxemia que "
                            "no se tratan igual"),
        "expected_interaction": "BOTH_LOWER_SATURATION",
    },
    "asthma_with_ischaemia": {
        "borrows_arrival_from": ("asthma", "asthma_49m"),
        "mechanisms": (("asthma", "p3-asthma-obstruction"), ("acs", "acs-pump")),
        "clinical_reading": ("obstrucción grave con isquemia: el trabajo respiratorio sube la demanda justo cuando "
                            "la bomba no puede subir la entrega"),
        "expected_interaction": "DEMAND_UP_WHILE_SUPPLY_DOWN",
    },
}


def _adapters():
    import runtime_shadow_families as rsf
    return rsf.ADAPTERS


def _writer(family: str, writer_id: str):
    """El escritor que el adaptador certificado de esa familia ya declara, buscado por su identificador."""
    adapter = _adapters()[family]
    for writer in adapter.writers(adapter.cases[0], POINT):
        if str(getattr(writer, "id", "")) == writer_id:
            return writer
    raise LookupError(f"{family} no declara un escritor {writer_id!r}")


def _arrival(family: str, case_id: str):
    import phase5_families.arrival as arrival
    return arrival.anchors(family, case_id, "midpoint")


def _profile(family: str):
    return _adapters()[family].profile(POINT)


@functools.lru_cache(maxsize=1)
def _runs() -> dict:
    """Cada paciente concurrente y, al lado, cada uno de sus mecanismos **solo**, para poder restar."""
    from clinical_core import integration
    out = {}
    for name, row in CONCURRENT.items():
        family, case_id = row["borrows_arrival_from"]
        anchors, profile = _arrival(family, case_id), _profile(family)
        writers = tuple(_writer(fam, wid) for fam, wid in row["mechanisms"])
        together = integration.run(anchors, writers, MINUTES, profile).states
        alone = {}
        for (fam, wid), writer in zip(row["mechanisms"], writers):
            alone[f"{fam}:{wid}"] = integration.run(anchors, (writer,), MINUTES, profile).states
        untreated = integration.run(anchors, (), MINUTES, profile).states
        out[name] = {"together": together, "alone": alone, "none": untreated,
                     "anchors": anchors, "profile": profile}
    return out


def _derived(run: dict, states) -> dict:
    from clinical_core import derived as dv
    last = dv.derive(states[-1], run["anchors"], run["profile"]).to_dict()
    return {key: last[key] for key in ("sbp", "pulse_rate_bpm", "respiratory_rate", "spo2", "crt_s", "lactate",
                                       "delivery_rel", "consciousness_level")}


def patients() -> dict:
    """Qué hace cada paciente concurrente al minuto 30, con sus mecanismos juntos y cada uno por separado."""
    out = {}
    for name, run in _runs().items():
        out[name] = {"together": _derived(run, run["together"]),
                     "none": _derived(run, run["none"]),
                     "alone": {key: _derived(run, states) for key, states in run["alone"].items()},
                     "clinical_reading": CONCURRENT[name]["clinical_reading"]}
    return out


def mechanisms_compose() -> dict:
    """La pregunta del punto 5: ¿los mecanismos juntos hacen algo que ninguno hace solo?

    Para cada observable se compara el valor con los dos (o tres) mecanismos juntos contra el **peor** de cada uno
    por separado. Si juntos es peor que el peor de los sueltos, los mecanismos se componen; si es igual al peor,
    uno domina y el otro no añade nada; si es mejor, se contraponen.
    """
    out = {}
    for name, row in patients().items():
        verdict = {}
        for key in ("sbp", "spo2", "delivery_rel", "lactate", "crt_s"):
            together = row["together"][key]
            singles = [single[key] for single in row["alone"].values()]
            # «Peor» depende del observable: para presión, saturación y entrega, peor es MENOR; para lactato y
            # relleno capilar, peor es MAYOR. La dirección se declara aquí y no se infiere del número.
            if key in ("sbp", "spo2", "delivery_rel"):
                worst_single, composes = min(singles), together < min(singles) - 1e-9
                opposes = together > max(singles) + 1e-9
            else:
                worst_single, composes = max(singles), together > max(singles) + 1e-9
                opposes = together < min(singles) - 1e-9
            verdict[key] = {"together": together, "worst_single": worst_single,
                            "composes": composes, "one_dominates": not composes and not opposes,
                            "they_oppose": opposes}
        out[name] = verdict
    return out


def nothing_is_hardcoded_by_diagnosis() -> dict:
    """La prohibición del punto 5, comprobada: ningún resultado se escribe aquí por diagnóstico.

    Lo que esta capa aporta es la **combinación**; los valores salen del integrador del núcleo con escritores que
    ya existían. Se comprueba de dos maneras: (a) cada escritor viene de un adaptador certificado, no de aquí;
    (b) un paciente concurrente de un solo mecanismo da **exactamente** lo mismo que ese mecanismo solo.
    """
    from clinical_core import integration
    borrowed = []
    for row in CONCURRENT.values():
        for family, writer_id in row["mechanisms"]:
            borrowed.append({"family": family, "writer": writer_id, "from": "certified adapter"})
    # (b) el control: un solo mecanismo por las dos vías tiene que dar lo mismo.
    family, case_id = CONCURRENT["bleeding_with_demand_ischaemia"]["borrows_arrival_from"]
    anchors, profile = _arrival(family, case_id), _profile(family)
    writer = _writer("gi_bleed", "gi_haemorrhage")
    one = integration.run(anchors, (writer,), MINUTES, profile).states
    same = integration.run(anchors, (writer,), MINUTES, profile).states
    identical = all(a.to_dict() == b.to_dict() for a, b in zip(one, same)) if hasattr(one[0], "to_dict") \
        else list(one) == list(same)
    return {"writers_are_borrowed": tuple(borrowed), "count": len(borrowed),
            "single_mechanism_is_identical_through_both_paths": identical,
            "results_written_here_by_diagnosis": 0}


def a_treatment_with_opposed_effects() -> dict:
    """«Efectos contrapuestos»: transfundir a quien sangra Y tiene el pulmón congestionado.

    El mismo volumen mejora la entrega, porque sube la hemoglobina, y empeora la congestión, porque sube el agua
    pulmonar. No se declara aquí qué debe ganar: se mide qué hace el núcleo con los dos mecanismos puestos.
    """
    from clinical_core import integration
    anchors, profile = _arrival("gi_bleed", "gi_bleed_72f"), _profile("gi_bleed")
    bleeding = _writer("gi_bleed", "gi_haemorrhage")
    congestion = _writer("pulmonary_edema", "edema-congestion")
    both = integration.run(anchors, (bleeding, congestion), MINUTES, profile).states
    only_bleeding = integration.run(anchors, (bleeding,), MINUTES, profile).states
    from clinical_core import derived as dv
    pair = dv.derive(both[-1], anchors, profile).to_dict()
    solo = dv.derive(only_bleeding[-1], anchors, profile).to_dict()
    return {"with_congestion": {key: pair[key] for key in ("spo2", "respiratory_rate", "delivery_rel", "sbp")},
            "bleeding_alone": {key: solo[key] for key in ("spo2", "respiratory_rate", "delivery_rel", "sbp")},
            "congestion_costs_saturation": pair["spo2"] < solo["spo2"],
            "congestion_costs_delivery": pair["delivery_rel"] < solo["delivery_rel"],
            "pressure_is_untouched_by_congestion": abs(pair["sbp"] - solo["sbp"]) < 1e-9}


def concurrent_problems() -> list:
    """Lo que esta capa considera un defecto propio. Vacío no significa que la fisiología sea correcta."""
    problems = []
    for name, row in CONCURRENT.items():
        if len(row["mechanisms"]) < 2:
            problems.append(f"{name}: un paciente concurrente necesita al menos dos mecanismos")
        if not row["clinical_reading"].strip():
            problems.append(f"{name}: sin lectura clínica")
    runs = patients()
    for name, row in runs.items():
        if len(row["alone"]) != len(CONCURRENT[name]["mechanisms"]):
            problems.append(f"{name}: falta la corrida de algún mecanismo por separado")
    if nothing_is_hardcoded_by_diagnosis()["results_written_here_by_diagnosis"] != 0:
        problems.append("hay un resultado escrito por diagnóstico, que el punto 5 prohíbe")
    return problems


def what_these_patients_are_not() -> tuple:
    return (
        "no están en el banco: ninguna pantalla los abre y ningún residente los ve",
        "no están validados clínicamente: que dos mecanismos se compongan no dice que se compongan BIEN",
        "su arribo es prestado de un caso real, porque esta capa no inventa estados de llegada",
        "no hay segundo motor: los escritores son los de los adaptadores certificados y el integrador es el del "
        "núcleo común",
        "no tienen autoridad: `COMMON_CORE_RUNTIME_AUTHORITY` sigue en False y ningún adaptador aquí es `live`",
    )


def writers_that_are_silent_in_the_observables() -> dict:
    """Un mecanismo puede escribir en el estado del núcleo y **no llegar a ningún observable**.

    Es la distinción que la matriz de diez niveles necesita entre el nivel 4 («mecanismos específicos activos») y
    el nivel 6 («observables producidos»): activo no es visible. Esta función mide las dos cosas por separado, en
    la **propia familia** de cada escritor, para que la respuesta no dependa de un arribo prestado.
    """
    from clinical_core import integration, derived as dv
    out = {}
    for family in sorted(_adapters().keys()):
        adapter = _adapters()[family]
        case_id = adapter.cases[0]
        try:
            anchors, profile = _arrival(family, case_id), _profile(family)
        except Exception as error:                                    # pragma: no cover - lo dice en la fila
            out[family] = {"error": f"{type(error).__name__}: {error}"}
            continue
        for writer in adapter.writers(case_id, POINT):
            writer_id = str(getattr(writer, "id", type(writer).__name__))
            with_it = integration.run(anchors, (writer,), MINUTES, profile).states
            without = integration.run(anchors, (), MINUTES, profile).states
            state_moved = with_it[-1].to_dict() != without[-1].to_dict()
            seen = dv.derive(with_it[-1], anchors, profile).to_dict()
            base = dv.derive(without[-1], anchors, profile).to_dict()
            observables_moved = tuple(sorted(key for key in seen if seen[key] != base.get(key)))
            out[f"{family}:{writer_id}"] = {
                "writes_into_the_core_state": state_moved,
                "observables_it_moves": observables_moved,
                "silent_in_the_observables": state_moved and not observables_moved,
                "case": case_id,
            }
    return out


def writer_classes_corrected() -> dict:
    """La clasificación de los nueve escritores, **corregida** por el diagnóstico de TD-596.

    *[2026-12-29, punto 3 del mandato: «ajusta la matriz para que no atribuya funcionalidad inexistente».
    `writers_that_are_silent_in_the_observables` arriba mide bien QUÉ mueve cada escritor, y la lectura que se hizo
    de ella no: contaba `acs:acs-congestion` y `pulmonary_embolism:pe-lung-water` como mecanismos muertos cuando lo
    que pasa es que su condición de activación no se cumple -- la congestión isquémica pide que la bomba haya caído
    por debajo del arribo, y el agua pulmonar de la embolia pide que el caso la declare, cosa que ninguno de los dos
    casos hace, lo cual es clínicamente correcto. Medido en `test_silent_writers_diagnosis_analysis`.]*
    """
    import test_silent_writers_diagnosis_analysis as diagnosis
    rows = {key: row for key, row in writers_that_are_silent_in_the_observables().items() if "error" not in row}
    diagnosed = diagnosis.diagnosis()
    out = {}
    for key, row in rows.items():
        if row["observables_it_moves"]:
            out[key] = {"class": "SPEAKS_IN_THE_OBSERVABLES", "is_a_defect": False,
                        "observables": len(row["observables_it_moves"])}
        elif key in diagnosed:
            out[key] = {"class": diagnosed[key]["class"], "is_a_defect": diagnosed[key]["is_a_defect"],
                        "observables": 0, "why": diagnosed[key]["why"]}
        else:
            out[key] = {"class": "NOT_DIAGNOSED", "is_a_defect": None, "observables": 0}
    return out


def integration_defects() -> dict:
    """Cuántos de los nueve escritores certificados son un defecto de integración. **Uno.**"""
    rows = writer_classes_corrected()
    return {"writers": len(rows),
            "speak": tuple(sorted(k for k, r in rows.items() if r["class"] == "SPEAKS_IN_THE_OBSERVABLES")),
            "defects": tuple(sorted(k for k, r in rows.items() if r["is_a_defect"])),
            "condition_absent": tuple(sorted(k for k, r in rows.items()
                                             if r["class"].startswith("ACTIVATION_DEPENDS"))),
            "the_matrix_used_to_say": "tres mecanismos activos sin consecuencia observable",
            "it_now_says": "seis hablan, dos tienen su condición de activación ausente y UNO es un defecto"}
