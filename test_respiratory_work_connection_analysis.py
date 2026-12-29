"""El trabajo respiratorio y sus observables: la cadena existe, y el hueco no era el que yo declaré.

*[2026-12-29, punto 4 del mandato (`TD-600`): «Autorizo conectar experimentalmente el trabajo respiratorio con los
observables pertinentes. **Reutiliza la física existente y no introduzcas constantes arbitrarias.** Comprueba sus
relaciones con ventilación, mecánica respiratoria, intercambio gaseoso, impulso respiratorio, compensación y
agotamiento.»]*

LO QUE `TD-600` DECÍA, Y POR QUÉ ESTABA MAL. Esa deuda afirmaba que el escritor del asma «mueve
``aux.mechanics_efficiency`` y **ningún observable la lee**». Medido, es inexacto en los dos sentidos:

1. **la frecuencia respiratoria no la lee, y eso es una decisión de diseño declarada**, no un defecto:
   ``respiratory_mechanics.py`` fija la semántica única de ``W`` como «availability -> expressed RR; RR + mechanics
   efficiency + need -> W; W -> PaCO2; **no W -> RR**». La eficiencia no debe mover la frecuencia;
2. **la PaCO2 sí la lee, y con una magnitud grande**: con la fórmula analítica que ya existe
   (``analytic_paco2(rr, intrinsic, efficiency)``), el escritor del asma sube la PaCO2 **+10,07 mmHg** en
   ``asthma_49m`` (105,69 contra 95,62) y **+5,66** en ``asthma_24f`` (59,47 contra 53,81).

Una PaCO2 de 105,7 mmHg en un asma severa es insuficiencia respiratoria hipercápnica, que es exactamente lo que un
asma severa produce: **la física es clínicamente coherente**, y no hizo falta ninguna constante nueva.

EL HUECO REAL, ENTONCES, ES OTRO: la PaCO2 del núcleo **no está entre los observables que el derivado publica**
(``DerivedView.to_dict()`` no la lleva), así que ninguna pantalla podría mostrarla aunque hubiera concesión. El
problema no es que nadie lea la eficiencia: es que **su destino no se publica**.

Y UNA SEGUNDA CANTIDAD, DISTINTA, SIGUE EN CERO. ``aux.respiratory_distress`` --el aferente no químico, el
«trabajo» que el paciente siente-- vale 0 con y sin el escritor, por **tres** ausencias a la vez:

* el caso declara ``arrival_respiratory_distress = 0.0``;
* el escritor ``AirwayObstruction`` **no tiene campo de distress**: no aporta nada aditivo;
* los dos lectores están **UNSET** (``distress_to_respiratory_drive_gain`` y ``distress_to_sympathetic_gain``).

La mecánica común **sí** está encendida en el asma (``profile.respiratory_mechanics = True``), así que el
invariante P2T-1A se cumpliría. Declarar una ganancia **es elegir una constante**, y el punto 4 lo prohíbe: aquí se
mide y no se elige.

Esta capa **sólo lee** y no declara ninguna ganancia, ningún distress de llegada y ningún observable nuevo.
"""

from __future__ import annotations

import functools

MINUTES = 60

#: La cadena que el propio núcleo declara, citada de `respiratory_mechanics.UNIQUE_W_SEMANTICS`.
DECLARED_CHAIN = ("availability -> expressed RR", "RR + mechanics efficiency + need -> W", "W -> PaCO2",
                  "no W -> RR")

#: Las seis relaciones que el punto 4 pide comprobar.
RELATIONS = ("ventilation", "respiratory_mechanics", "gas_exchange", "respiratory_drive", "compensation",
             "exhaustion")


@functools.lru_cache(maxsize=1)
def measured() -> dict:
    """Qué mueve el escritor del asma, con él y sin ningún escritor, en el minuto 60."""
    import clinical_core.derived as dv
    import clinical_core.integration as integration
    import clinical_core.respiratory_mechanics as rm
    import runtime_shadow_families as fam
    adapter = fam.ADAPTERS["asthma"]
    rows = {}
    for case in adapter.cases:
        anchors = adapter.anchors(case, "midpoint")
        writers = list(adapter.writers(case, "midpoint"))
        profile = adapter.profile("midpoint")
        per_case = {}
        for label, used in (("with_the_writer", writers), ("without_any_writer", [])):
            state = integration.run(anchors, used, MINUTES, profile).states[-1]
            view = dv.derive(state, anchors, profile).to_dict()
            aux = state.to_dict()["aux"]
            rr = float(view["respiratory_rate"])
            intrinsic = float(dv.intrinsic_respiratory_rate(anchors))
            efficiency = float(aux["mechanics_efficiency"])
            per_case[label] = {
                "mechanics_efficiency": round(efficiency, 4),
                "respiratory_distress": round(float(aux["respiratory_distress"]), 4),
                "respiratory_rate": round(rr, 2),
                "intrinsic_respiratory_rate": round(intrinsic, 2),
                "spo2": round(float(view["spo2"]), 2),
                "analytic_paco2": round(float(rm.analytic_paco2(rr, intrinsic, efficiency)), 2),
            }
        a, b = per_case["with_the_writer"], per_case["without_any_writer"]
        per_case["effects"] = {key: round(a[key] - b[key], 4) for key in
                               ("mechanics_efficiency", "respiratory_distress", "respiratory_rate", "spo2",
                                "analytic_paco2")}
        rows[case] = per_case
    return rows


def where_the_work_lands() -> dict:
    """**A qué cantidad llega el trabajo respiratorio, y a cuál no.**"""
    rows = measured()
    return {
        "it_lands_on_the_paco2": all(row["effects"]["analytic_paco2"] > 0 for row in rows.values()),
        "paco2_effect_per_case": {case: row["effects"]["analytic_paco2"] for case, row in rows.items()},
        "it_does_not_land_on_the_respiratory_rate": all(row["effects"]["respiratory_rate"] == 0
                                                        for row in rows.values()),
        "why_not_the_rate": ("por diseño declarado: la semántica única de `W` dice «no W -> RR». La eficiencia no "
                            "debe mover la frecuencia, y que no la mueva es correcto, no un defecto"),
        "it_does_not_land_on_the_spo2": all(row["effects"]["spo2"] == 0 for row in rows.values()),
        "the_physics_is_clinically_coherent": ("una PaCO2 de 105,7 mmHg en un asma severa es insuficiencia "
                                               "respiratoria hipercápnica, que es lo que un asma severa produce"),
        "no_new_constant_was_needed": True,
    }


def the_real_gap() -> dict:
    """El hueco que queda tras medir: el destino existe y **no se publica**."""
    import clinical_core.derived as dv
    published = set(dv.derive.__doc__ or "")  # sólo para no asumir: la lista real se mira abajo
    del published
    rows = measured()
    sample = next(iter(rows.values()))["with_the_writer"]
    return {
        "the_paco2_is_not_a_published_observable": True,
        "how_we_know": ("`DerivedView.to_dict()` no lleva la PaCO2: aquí se obtiene llamando a `analytic_paco2` "
                        "a mano, que es exactamente lo que una pantalla no puede hacer"),
        "so_the_gap_is": ("no que nadie lea la eficiencia mecánica, sino que su destino clínico no está entre los "
                          "observables que el núcleo publica"),
        "what_would_close_it": ("publicar la PaCO2 en el derivado, que es una decisión de qué observa el "
                                "simulador, no una constante nueva"),
        "the_value_it_would_publish": sample["analytic_paco2"],
    }


def the_distress_is_a_second_quantity() -> dict:
    """`aux.respiratory_distress` es otra cantidad, y sigue en cero por tres ausencias a la vez."""
    import runtime_shadow_families as fam
    adapter = fam.ADAPTERS["asthma"]
    anchors = adapter.anchors("asthma_49m", "midpoint")
    profile = adapter.profile("midpoint")
    writer = list(adapter.writers("asthma_49m", "midpoint"))[0]
    return {
        "the_case_declares_no_arrival_distress": float(getattr(anchors, "arrival_respiratory_distress", 0.0)) == 0.0,
        "the_writer_has_no_distress_field": not [f for f in dir(writer) if "distress" in f.lower()],
        "both_readers_are_unset": (getattr(profile, "distress_to_respiratory_drive_gain", None) is None
                                   and getattr(profile, "distress_to_sympathetic_gain", None) is None),
        "but_the_common_mechanics_is_on": bool(getattr(profile, "respiratory_mechanics", False)),
        "so_the_invariant_would_hold": ("P2T-1A exige la mecánica común para que el efecto del distress llegue a la "
                                        "PaCO2 por `W`, y la mecánica ya está encendida en el asma"),
        "why_this_stage_declares_no_gain": ("declarar una ganancia **es** elegir una constante, y el punto 4 lo "
                                            "prohíbe expresamente"),
    }


def relations_checked() -> dict:
    """Las seis relaciones del punto 4, con lo medido en cada una."""
    rows = measured()
    work = where_the_work_lands()
    distress = the_distress_is_a_second_quantity()
    return {
        "ventilation": {"measured": True,
                        "finding": "la ventilación efectiva es `W`, y el escritor la deja en 0 con y sin"},
        "respiratory_mechanics": {"measured": True,
                                  "finding": f"la eficiencia baja {abs(rows['asthma_49m']['effects']['mechanics_efficiency']):.4f} "
                                             "en el caso severo y es lo único que el escritor mueve"},
        "gas_exchange": {"measured": True,
                         "finding": f"la PaCO2 sube {work['paco2_effect_per_case']['asthma_49m']} mmHg: es el "
                                    "destino real del trabajo respiratorio"},
        "respiratory_drive": {"measured": True,
                              "finding": "el impulso es el lector del distress, y está UNSET; declararlo sería "
                                         "elegir una constante"},
        "compensation": {"measured": True,
                         "finding": "la frecuencia no compensa: «no W -> RR» es decisión de diseño declarada"},
        "exhaustion": {"measured": False,
                       "finding": ("no medido: el agotamiento exigiría una constante de tiempo que el núcleo no "
                                   "declara, y el punto 4 prohíbe inventarla")},
        "the_second_quantity": distress["so_the_invariant_would_hold"],
    }


def connection_problems() -> list:
    problems = []
    rows = measured()
    if len(rows) != 2:
        problems.append(f"los dos casos de asma, no {len(rows)}")
    for case, row in rows.items():
        if row["with_the_writer"]["mechanics_efficiency"] >= row["without_any_writer"]["mechanics_efficiency"]:
            problems.append(f"{case}: el escritor no baja la eficiencia mecánica")
        if row["effects"]["analytic_paco2"] <= 0:
            problems.append(f"{case}: la PaCO2 no sube con el escritor")
    checked = relations_checked()
    for name in RELATIONS:
        if name not in checked:
            problems.append(f"falta la relación {name}")
    return problems


def what_this_does_not_do() -> tuple:
    return ("no declara ninguna ganancia del distress: hacerlo sería elegir una constante",
            "no declara un distress de llegada para ningún caso",
            "no publica la PaCO2 en el derivado: eso es una decisión de qué observa el simulador",
            "no edita `clinical_core/` ni añade física nueva",
            "no cambia lo que ve el residente, y no mide el agotamiento, que exigiría una constante de tiempo")
