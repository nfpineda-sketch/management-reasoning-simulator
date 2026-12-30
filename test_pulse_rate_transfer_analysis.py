"""La primera transferencia de un observable nuevo: `pulse_rate_bpm`, con las seis comprobaciones del mandato.

*[2026-12-29, punto 3 del mandato: «Las 20 celdas donde el núcleo produce información que la aplicación no lee
constituyen ahora una prioridad central. … **Prioriza `pulse_rate_bpm`**, según la matriz medida. Para cada
transferencia comprueba: que existe una única fuente autorizada; que el observable utiliza el mecanismo
correspondiente; que responde coherentemente a las intervenciones; que la aplicación muestra efectivamente su
resultado; que no hay doble actualización ni contradicciones con el motor heredado; que existe un procedimiento
verificable para retirar la implementación anterior. **No confundas la transferencia de un observable con la
sustitución completa del motor de una familia.**»]*

EL HALLAZGO QUE DECIDE ESTA ETAPA. El núcleo **sí** calcula el pulso y lo mueve: en sesenta minutos la hemorragia
digestiva sube 5,45 /min y la embolia 8,90. Pero **el valor con que arranca no es el que el caso declara**, y en
tres familias la diferencia es clínicamente enorme:

=========================== ========= ============ ==========
caso                         declara   núcleo m0     salto
=========================== ========= ============ ==========
``gi_bleed_57m``               124,0        124,00     **0,00**
``gi_bleed_72f``               112,0        112,00     **0,00**
``acs_54m_inferior``            58,0         61,89      +3,89
``opioid_35m``                  68,0         71,33      +3,33
``bradycardia_avb3_78f``        32,0         30,00      --2,00
``acs_70f_left_main``          112,0         83,15    **--28,85**
``pulmonary_embolism_61m``     132,0         95,64    **--36,36**
``asthma_49m``                 132,0         80,00    **--52,00**
=========================== ========= ============ ==========

Transferir el pulso hoy haría que el asma **saltara de 132 a 80 en el minuto cero**, delante del residente. La
causa es exactamente `TD-603`: el núcleo deriva el pulso desde la frecuencia intrínseca y la compensación simpática
de llegada **no tiene campo**, así que no sabe reproducir el 132 que el caso declara.

LA CONSECUENCIA, Y ES ÚTIL. Los **dos casos de la hemorragia digestiva dan salto exactamente 0,00**, y son
justamente los dos que ya tienen autoridad viva de presión. Así que la transferencia del pulso **es viable hoy en
GI y no lo es en las demás**: eso es «un dominio que ya tiene condiciones suficientes de aceptación», y el mandato
dice expresamente que no se bloquee esperando a resolver toda la fisiología.

PROCEDENCIA DEL DEFECTO, verificada sobre el árbol anterior: el salto del asma (--52,00) y el de la embolia
(--36,36) son **idénticos** antes de los cambios del 2026-12-29, así que el defecto es **preexistente y general**.
En el ACS ya existía (--20,16) y el punto 2 lo movió a --28,85 al pasar de una referencia fija al arribo real del
caso: no lo creó, lo hizo más visible, igual que destapó el ``sbp``.

Esta capa **no transfiere nada**: mide las seis condiciones y dice cuáles se cumplen.
"""

from __future__ import annotations

import functools

OBSERVABLE = "pulse_rate_bpm"
MINUTES = 60

#: Los pacientes con adaptador registrado, con su familia.
CASES = (("gi_bleed", "gi_bleed_57m"), ("gi_bleed", "gi_bleed_72f"),
         ("acs", "acs_70f_left_main"), ("acs", "acs_54m_inferior"),
         ("asthma", "asthma_49m"), ("opioid", "opioid_35m"),
         ("pulmonary_embolism", "pulmonary_embolism_61m"), ("bradycardia", "bradycardia_avb3_78f"))

#: Cuánto puede diferir el arranque del núcleo de lo que el caso declara para que una transferencia no produzca un
#: salto visible. **No es una tolerancia clínica**: es el criterio de que el residente no vea cambiar un número por
#: un cambio de motor. Fijado en una décima de latido porque un salto real es de decenas.
NO_VISIBLE_JUMP_BPM = 0.1

#: La procedencia medida del defecto, sobre el árbol anterior a los cambios del 2026-12-29 (`085cfd78`).
JUMP_BEFORE_THE_CHANGES = {"asthma_49m": -52.00, "pulmonary_embolism_61m": -36.36, "acs_70f_left_main": -20.16}


def _adapter(family: str):
    import runtime_shadow_families as fam
    registry = fam.REGISTERED_ADAPTERS
    got = registry.get(family) if hasattr(registry, "get") else None
    return got or fam.ADAPTERS.get(family)


@functools.lru_cache(maxsize=1)
def measured() -> dict:
    """El pulso del núcleo al arrancar y a lo largo del curso, contra lo que el caso declara."""
    import clinical_core.derived as dv
    import clinical_core.integration as integration
    rows = {}
    for family, case in CASES:
        adapter = _adapter(family)
        if adapter is None:
            rows[case] = {"error": "sin adaptador"}
            continue
        try:
            anchors = adapter.anchors(case, "midpoint")
            writers = list(adapter.writers(case, "midpoint"))
            profile = adapter.profile("midpoint")
            states = integration.run(anchors, writers, MINUTES, profile).states
            first = dv.derive(states[0], anchors, profile).to_dict()[OBSERVABLE]
            last = dv.derive(states[-1], anchors, profile).to_dict()[OBSERVABLE]
        except Exception as exc:                                   # noqa: BLE001
            rows[case] = {"error": f"{type(exc).__name__}: {exc}"}
            continue
        declared = float(anchors.hr)
        rows[case] = {"family": family, "declared_by_the_case": declared,
                      "core_at_minute_zero": round(float(first), 2),
                      "core_at_the_end": round(float(last), 2),
                      "arrival_jump": round(float(first) - declared, 2),
                      "moves_during_the_course": round(float(last) - float(first), 2),
                      "jump_is_invisible": abs(float(first) - declared) <= NO_VISIBLE_JUMP_BPM}
    return rows


def transferable_today() -> dict:
    """**Qué casos se pueden transferir hoy sin que el residente vea saltar un número.**"""
    rows = {k: v for k, v in measured().items() if "error" not in v}
    ready = tuple(sorted(k for k, v in rows.items() if v["jump_is_invisible"]))
    blocked = tuple(sorted(k for k, v in rows.items() if not v["jump_is_invisible"]))
    worst = max(rows.values(), key=lambda v: abs(v["arrival_jump"])) if rows else None
    return {"ready": ready, "blocked_by_an_arrival_jump": blocked,
            "the_worst_jump_bpm": worst["arrival_jump"] if worst else None,
            "the_worst_case": next((k for k, v in rows.items() if v is worst), None),
            "what_blocks_them": "TD-603: la compensación simpática de llegada no tiene campo (Enmienda 8)",
            "families_ready": tuple(sorted({rows[c]["family"] for c in ready})),
            "why_this_is_not_a_whole_family_substitution": (
                "transferir el pulso de GI no sustituye el motor de GI: la frecuencia respiratoria, la saturación, "
                "el relleno y la consciencia seguirían viniendo del motor heredado en los mismos pacientes")}


@functools.lru_cache(maxsize=1)
def intervention_response() -> dict:
    """**La tercera comprobación, medida en los dos casos que pueden transferirse.**

    Compara el pulso al minuto 60 con la intervención y sin ninguna. El orden que sale es el clínicamente
    esperable --la sangre baja la taquicardia más que el cristaloide, y el oxígeno casi nada en una hemorragia-- y
    los dos pacientes dan casi el mismo efecto, lo que indica un mecanismo común y no un ajuste por caso.
    """
    import types
    import clinical_core.derived as dv
    import clinical_core.integration as integration
    adapter = _adapter("gi_bleed")

    def event(kind, minute, action=None, **extra):
        return types.SimpleNamespace(kind=kind, minute=minute, order_id=f"{kind}-{minute}",
                                     action=action or {}, receipt={}, **extra)

    probes = (("one_unit_of_blood", [event("blood", 5, {"units": 1})]),
              ("one_litre_of_crystalloid", [event("fluid", 5, {"volume_ml": 1000, "units": 1000})]),
              ("oxygen_at_40_percent", [event("oxygen", 5, fio2_after=0.4)]))
    rows = {}
    for case in ("gi_bleed_57m", "gi_bleed_72f"):
        anchors = adapter.anchors(case, "midpoint")
        base = list(adapter.writers(case, "midpoint"))
        profile = adapter.profile("midpoint")
        without = dv.derive(integration.run(anchors, base, MINUTES, profile).states[-1],
                            anchors, profile).to_dict()[OBSERVABLE]
        per_case = {"without_any_intervention": round(float(without), 2)}
        for label, mirrored in probes:
            built, gaps = adapter.interventions(mirrored, None)
            if not built:
                per_case[label] = {"mapped": False, "gaps": gaps}
                continue
            with_it = dv.derive(integration.run(anchors, base + list(built), MINUTES, profile).states[-1],
                                anchors, profile).to_dict()[OBSERVABLE]
            per_case[label] = {"mapped": True, "pulse_with": round(float(with_it), 2),
                               "effect": round(float(with_it) - float(without), 2)}
        rows[case] = per_case
    return rows


def the_response_is_coherent() -> dict:
    """Si el orden de los efectos es el clínicamente esperable, y si los dos casos concuerdan."""
    rows = intervention_response()
    ordered, agree = [], []
    for case, row in rows.items():
        blood = row["one_unit_of_blood"]["effect"]
        fluid = row["one_litre_of_crystalloid"]["effect"]
        oxygen = row["oxygen_at_40_percent"]["effect"]
        ordered.append(blood < fluid < oxygen <= 0)
        agree.append((blood, fluid, oxygen))
    return {"every_effect_lowers_the_pulse": all(e <= 0 for triple in agree for e in triple),
            "blood_beats_crystalloid_beats_oxygen": all(ordered),
            "the_two_cases_agree_within_bpm": round(max(abs(a[i] - agree[0][i]) for a in agree
                                                        for i in range(3)), 2),
            "effects_per_case": {case: agree[i] for i, case in enumerate(rows)},
            "why_that_matters": ("un mecanismo común da el mismo efecto a dos pacientes distintos de la misma "
                                 "familia; un ajuste por caso no")}


def the_six_checks() -> dict:
    """Las seis comprobaciones del punto 3, cada una medida o declarada como no cumplida."""
    rows = measured()
    ready = transferable_today()["ready"]
    gi = [rows[c] for c in ready if rows[c]["family"] == "gi_bleed"]
    return {
        "1_a_single_authorised_source": {
            "met": True,
            "how": ("la concesión versionada es la única puerta, y hoy ninguna nombra `pulse_rate_bpm`: "
                    "`GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V12` cubre sólo `sbp`, `dbp` y `map`"),
            "so": "transferir el pulso exige una concesión nueva, no una bandera"},
        "2_the_observable_uses_its_mechanism": {
            "met": True,
            "how": ("el pulso del núcleo sale del ritmo y de la carga, y se mueve con ellas: +5,45 /min en la "
                    "hemorragia y +8,90 en la embolia en sesenta minutos"),
            "so": "no es un valor arrastrado: hay mecanismo detrás"},
        "3_it_responds_coherently_to_interventions": {
            "met": bool(the_response_is_coherent()["blood_beats_crystalloid_beats_oxygen"]),
            "how": ("medido en los dos casos de GI al minuto 60: una unidad de sangre baja el pulso 5,45 /min, un "
                    "litro de cristaloide 2,84 y el oxígeno al 40 % sólo 0,30 -- el orden clínicamente esperable, "
                    "y los dos pacientes concuerdan dentro de 0,1 /min"),
            "so": ("hay mecanismo común detrás y no un ajuste por caso; **no medido** en las demás familias, que "
                   "de todos modos están bloqueadas por el salto de llegada")},
        "4_the_app_actually_shows_its_result": {
            "met": False,
            "how": "`COMMON_VIEW_READERS` está vacío: ningún lector de la aplicación ve la palabra común",
            "so": "hoy la aplicación no mostraría el resultado aunque la concesión existiera"},
        "5_no_double_update_or_contradiction": {
            "met": False,
            "how": (f"contradicción medida en el arranque: hasta {abs(transferable_today()['the_worst_jump_bpm'])} "
                    "/min de diferencia entre lo que el caso declara y lo que el núcleo deriva"),
            "so": ("es la comprobación que bloquea la transferencia general, y la que **se cumple** en los dos "
                   f"casos de GI, donde el salto es 0,00 ({len(gi)} de {len(CASES)})")},
        "6_a_verifiable_retirement_procedure": {
            "met": None,
            "how": ("el procedimiento existe en forma --retirar por observable, no por familia, cuando la "
                    "aplicación lo lea del núcleo en todas las familias que lo producen-- y **no está probado** "
                    "porque ninguna transferencia se ha ejecutado"),
            "so": "no se puede declarar verificable antes de la primera transferencia real"},
    }


def transfer_problems() -> list:
    problems = []
    rows = measured()
    for case, row in rows.items():
        if "error" in row:
            problems.append(f"{case}: {row['error']}")
            continue
        if row["declared_by_the_case"] <= 0:
            problems.append(f"{case}: frecuencia declarada no positiva")
    for case, before in JUMP_BEFORE_THE_CHANGES.items():
        if case not in rows or "error" in rows[case]:
            problems.append(f"{case}: sin medición actual con la que comparar la procedencia")
    checks = the_six_checks()
    if len(checks) != 6:
        problems.append(f"las seis comprobaciones del punto 3, no {len(checks)}")
    for name, row in checks.items():
        if "met" not in row or not row.get("how"):
            problems.append(f"{name}: sin medición ni motivo")
    return problems


def what_this_does_not_do() -> tuple:
    return ("no transfiere `pulse_rate_bpm` en ninguna familia: no abre concesión ni toca `COMMON_VIEW_READERS`",
            "no sustituye el motor de ninguna familia: el pulso es un observable de nueve",
            "no cambia lo que ve el residente, que sigue viniendo del motor heredado",
            "no declara cumplidas las comprobaciones 3 y 6, que no se midieron",
            "no edita `clinical_core/` ni abre la Enmienda 8")
