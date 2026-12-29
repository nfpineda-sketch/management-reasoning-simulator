"""La PaCO2 publicada, las intervenciones respiratorias y los pacientes respiratorios completos.

*[2026-12-29, punto 4 del mandato nocturno (`TD-605` y `TD-606`).]* Esta capa **sólo lee**.
"""

from __future__ import annotations

import functools
import types

MINUTES = 60
SAMPLES = (0, 15, 30, 45, 60)

#: Las familias cuyo deterioro es respiratorio, y la razón por la que cada una está aquí.
RESPIRATORY_FAMILIES = (("asthma", "obstrucción: la mecánica cae y el CO2 sube"),
                        ("pulmonary_embolism", "espacio muerto: ventilación sin perfusión"),
                        ("pulmonary_edema", "agua pulmonar: difusión y trabajo"),
                        ("opioid", "impulso: hipoventilación central"))


@functools.lru_cache(maxsize=1)
def measured() -> dict:
    """El curso respiratorio de cada caso de cada familia respiratoria."""
    import clinical_core.derived as dv
    import clinical_core.integration as integration
    import runtime_respiratory_view as rv
    import runtime_shadow_families as fam
    rows = {}
    for family, why in RESPIRATORY_FAMILIES:
        adapter = fam.ADAPTERS.get(family) or fam.REGISTERED_ADAPTERS.get(family)
        if adapter is None:
            rows[family] = {"error": "sin adaptador", "why": why}
            continue
        per_family = {"why": why, "cases": {}}
        for case in adapter.cases:
            anchors = adapter.anchors(case, "midpoint")
            writers = list(adapter.writers(case, "midpoint"))
            profile = adapter.profile("midpoint")
            states = integration.run(anchors, writers, MINUTES, profile).states
            respirations = {m: dv.respiration(states[m], anchors, profile) for m in SAMPLES}
            course = rv.gas_exchange_course(respirations)
            per_family["cases"][case] = {"course": course, "exhaustion": rv.exhaustion(course)}
        rows[family] = per_family
    return rows


@functools.lru_cache(maxsize=1)
def oxygen_response() -> dict:
    """Qué hace el oxígeno suplementario sobre la PaCO2 y la SpO2, por la ruta que el adaptador sí mapea."""
    import clinical_core.derived as dv
    import clinical_core.integration as integration
    import runtime_respiratory_view as rv
    import runtime_shadow_families as fam
    rows = {}
    for family, _ in RESPIRATORY_FAMILIES:
        adapter = fam.ADAPTERS.get(family) or fam.REGISTERED_ADAPTERS.get(family)
        if adapter is None:
            continue
        for case in adapter.cases:
            anchors = adapter.anchors(case, "midpoint")
            base = list(adapter.writers(case, "midpoint"))
            profile = adapter.profile("midpoint")
            event = types.SimpleNamespace(kind="oxygen", minute=5, order_id="o-oxy", action={}, receipt=None,
                                          fio2_after=0.4)
            try:
                built, gaps = adapter.interventions([event], state=None)
            except Exception as error:  # el adaptador no construye oxígeno
                rows[f"{family}:{case}"] = {"error": f"{type(error).__name__}: {str(error)[:60]}"}
                continue
            without = integration.run(anchors, base, MINUTES, profile).states[-1]
            withed = integration.run(anchors, list(built) + base, MINUTES, profile).states[-1]
            a_view = rv.respiratory_view(dv.respiration(without, anchors, profile))
            b_view = rv.respiratory_view(dv.respiration(withed, anchors, profile))
            a_d = dv.derive(without, anchors, profile).to_dict()
            b_d = dv.derive(withed, anchors, profile).to_dict()
            rows[f"{family}:{case}"] = {
                "contributors_built": len(built), "gaps": len(gaps),
                "paco2": (None if a_view["paco2"] is None else round(float(a_view["paco2"]), 2),
                          None if b_view["paco2"] is None else round(float(b_view["paco2"]), 2)),
                "spo2": (round(float(a_d["spo2"]), 1), round(float(b_d["spo2"]), 1)),
                "paco2_moved": (a_view["paco2"] is not None and b_view["paco2"] is not None
                                and abs(float(a_view["paco2"]) - float(b_view["paco2"])) > 0.01),
                "spo2_moved": abs(float(a_d["spo2"]) - float(b_d["spo2"])) > 0.01}
    return rows


def the_hypercapnic_finding() -> dict:
    """**El deterioro del asma es hipercápnico, no hipoxémico:** la PaCO2 se mueve y la SpO2 no."""
    import clinical_core.derived as dv
    import clinical_core.integration as integration
    import runtime_shadow_families as fam
    adapter = fam.ADAPTERS["asthma"]
    rows = {}
    for case in adapter.cases:
        anchors = adapter.anchors(case, "midpoint")
        profile = adapter.profile("midpoint")
        states = integration.run(anchors, list(adapter.writers(case, "midpoint")), MINUTES, profile).states
        spo2 = [round(float(dv.derive(states[m], anchors, profile).to_dict()["spo2"]), 1) for m in SAMPLES]
        course = measured()["asthma"]["cases"][case]["course"]
        rows[case] = {"spo2_samples": spo2, "spo2_moved_at_all": len(set(spo2)) > 1,
                      "paco2_span": (course[0]["paco2"], course[-1]["paco2"]),
                      "ph_span": (course[0]["ph"], course[-1]["ph"])}
    return {"per_case": rows,
            "the_app_shows_the_one_thing_that_does_not_move": all(not r["spo2_moved_at_all"] for r in rows.values()),
            "why_it_matters": ("es la causa de fondo del 0 de 11 del asma en el puente curricular: su deterioro "
                               "existe, es grande y no llega a ningún observable publicado")}


def bronchodilator_gap() -> dict:
    """El hueco respiratorio real: el adaptador del asma **sólo** mapea oxígeno."""
    import runtime_shadow_families as fam
    adapter = fam.ADAPTERS["asthma"]
    return {"mapped": tuple(sorted(getattr(adapter, "maps", ()) or ())),
            "the_bronchodilator_is_not_mapped": "bronchodilator" not in (getattr(adapter, "maps", ()) or ()),
            "why_it_matters": ("la intervención que de verdad trata un asma no tiene contribuyente en el núcleo, "
                               "así que la familia puede deteriorarse y no puede responder a su tratamiento"),
            "what_it_would_need": ("un contribuyente que devuelva eficiencia mecánica, lo que exige una magnitud y "
                                   "por tanto una decisión docente: no se inventa aquí")}


def publication_problems() -> list:
    problems = []
    rows = measured()
    for family, _ in RESPIRATORY_FAMILIES:
        if family not in rows:
            problems.append(f"falta la familia {family}")
            continue
        if "error" in rows[family]:
            continue
        if not rows[family]["cases"]:
            problems.append(f"{family}: sin casos medidos")
    import runtime_respiratory_view as rv
    if set(rv.THE_TWO_THAT_WERE_MISSING) - set(rv.PUBLISHED):
        problems.append("las dos cantidades que faltaban no están entre las publicadas")
    return problems


def what_this_does_not_do() -> tuple:
    return ("no edita `clinical_core/` ni abre ninguna enmienda",
            "no mapea el broncodilatador: exigiría una magnitud y es decisión docente",
            "no declara ninguna ganancia del distress (`TD-606`)",
            "no cablea la PaCO2 a ninguna pantalla ni concede autoridad",
            "no cambia lo que ve el residente ni la puntuación")
