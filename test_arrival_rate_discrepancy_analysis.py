"""La discrepancia de frecuencia de llegada: no es un defecto de mapeo, es una incertidumbre declarada.

*[2026-12-29, punto 2 del mandato nocturno: «Investiga y resuelve las discrepancias de frecuencia cardíaca de
llegada.»]*

QUÉ SE CREÍA. Que `pulse_rate_bpm` no era transferible en seis casos porque el núcleo «arranca mal»: el asma
declara 132 /min y el núcleo da 80,00 en el minuto 0, un salto de **52**.

QUÉ ES EN REALIDAD, LEÍDO DEL PROPIO NÚCLEO. El campo `intrinsic_sinus_rate` **existe** y vale 80,0 en los casos
taquicárdicos porque es el **punto medio de una banda candidata de incertidumbre**. `clinical_core/arrival_severity.py`
lo dice de sí mismo: «intrinsic HR is patient-specific: 60 / 80 / 100 per case, candidate uncertainty, **never
identified**». Y la banda se **topa con la observada** (`asthma_reference.py`, `acs_reference.py`:
`Band("intrinsic_sinus_rate", rest_low, min(rest_high, t["hr"]), min(rest_mid, t["hr"]), …)`), que es por lo que
un caso bradicárdico como `acs_54m_inferior` tiene intrínseca **58**, igual a su observada, y un taquicárdico
tiene **80**.

EL CANAL SÍ EXISTE, Y AQUÍ ESTÁ LA CORRECCIÓN A UN DIAGNÓSTICO ANTERIOR. `docs/PHASE7_ARRIVAL_HEART_RATE.md`
concluyó que la compensación simpática «no tiene campo». **Es falso, y se corrige aquí.** El núcleo deriva el
pulso así (`clinical_core/derived.py`, línea ~2045):

    # Sinus rate = intrinsic rate + chronotropic response to the common sympathetic drive,
    pulse_rate = rhythm.rate_bpm + sympathetic_increment(sympathetic_drive(state, anchors, profile),
                                                         anchors.chronotropic_reserve_bpm)

El impulso simpático **existe, está conectado y varía entre pacientes**: embolia **0,6315**, bradicardia por
calcioantagonista **0,4000**, ACS inferior **0,1556**… y **asma 0,0000**.

LA CAUSA ÚLTIMA DEL SALTO DEL ASMA, ENTONCES, NO ES LA BANDA: **es que la obstrucción no genera impulso
simpático en el núcleo.** Una crisis asmática grave es taquicárdica por el distress y por los β-agonistas, y el
núcleo no tiene ninguno de los dos conectado al impulso. Y el lector que lo conectaría se llama
`distress_to_sympathetic_gain` — **el segundo lector del distress respiratorio**, el mismo que `TD-606` deja
abierto. De modo que **`TD-606` y la discrepancia de frecuencia del asma son el mismo problema**, y no dos.

LA CONSECUENCIA, QUE ES LA RESPUESTA AL PUNTO 2. El salto **no es un error que reparar en la capa**: es la lectura
honesta de que nadie sabe cuál era la frecuencia de reposo de ese paciente, más una **entrada que ningún caso
declara** (el distress) para un canal que sí existe. Por eso:

* **tapar el salto igualando la intrínseca a la observada sería inventar un basal** —exactamente lo que el punto 5
  del mandato prohíbe— y además **destruiría la banda de incertidumbre** que el núcleo declara a propósito;
* **resolverlo de verdad exige el canal**, que es la arquitectura de la Enmienda 8, y ésa **no se abre sobre este
  linaje** mientras la séptima esté pendiente de promoción.

Esta capa **sólo lee**. No toca ninguna banda, no elige ningún testigo y no declara ninguna compensación.
"""

from __future__ import annotations

import functools

#: Los pacientes medidos, con su familia.
PATIENTS = (("asthma", "asthma_49m"), ("asthma", "asthma_24f"),
            ("pulmonary_embolism", "pulmonary_embolism_61m"), ("pulmonary_embolism", "pulmonary_embolism_33f"),
            ("acs", "acs_54m_inferior"), ("acs", "acs_66f_nonst"),
            ("opioid", "opioid_35m"), ("opioid", "opioid_67f"),
            ("bradycardia", "bradycardia_ccb_68m"), ("bradycardia", "bradycardia_avb3_78f"))

#: La banda que el núcleo declara de sí misma, citada.
DECLARED_BAND = (60.0, 80.0, 100.0)
BAND_SELF_DESCRIPTION = ("intrinsic HR is patient-specific: 60 / 80 / 100 per case, candidate uncertainty, never "
                         "identified")

CAPPED = "CAPPED_BY_THE_OBSERVED_RATE"
MIDPOINT = "THE_BANDS_MIDPOINT_BECAUSE_THE_OBSERVED_IS_HIGHER"
NO_INTRINSIC = "NO_INTRINSIC_AT_ALL_THE_RHYTHM_IS_AN_ESCAPE"


@functools.lru_cache(maxsize=1)
def measured() -> dict:
    import clinical_cases as cc
    import runtime_shadow_families as fam
    rows = {}
    for family, case in PATIENTS:
        adapter = fam.ADAPTERS.get(family) or fam.REGISTERED_ADAPTERS.get(family)
        if adapter is None or case not in adapter.cases:
            continue
        anchors = adapter.anchors(case, "midpoint")
        declared = None
        for item in cc.FAMILIES[family]["variants"]:
            if item["id"] == case:
                declared = item["observable"].get("hr")
        intrinsic = getattr(anchors, "intrinsic_sinus_rate", None)
        rhythm_rate = getattr(getattr(anchors, "rhythm", None), "rate_bpm", None)
        if intrinsic is None:
            kind = NO_INTRINSIC
        elif declared is not None and abs(float(intrinsic) - float(declared)) < 1e-9:
            kind = CAPPED
        else:
            kind = MIDPOINT
        rows[case] = {"family": family, "declared_hr": declared,
                      "intrinsic_sinus_rate": None if intrinsic is None else round(float(intrinsic), 1),
                      "rhythm_rate_bpm": None if rhythm_rate is None else round(float(rhythm_rate), 1),
                      "kind": kind,
                      "unexplained_gap": (None if intrinsic is None or declared is None
                                          else round(float(declared) - float(intrinsic), 1))}
    return rows


def the_diagnosis() -> dict:
    """**La discrepancia no es un defecto de mapeo.**"""
    rows = measured()
    capped = tuple(sorted(c for c, r in rows.items() if r["kind"] == CAPPED))
    midpoint = tuple(sorted(c for c, r in rows.items() if r["kind"] == MIDPOINT))
    escape = tuple(sorted(c for c, r in rows.items() if r["kind"] == NO_INTRINSIC))
    gaps = {c: r["unexplained_gap"] for c, r in rows.items() if r["unexplained_gap"]}
    return {
        "it_is_not_a_mapping_defect": True,
        "the_band_is_declared_uncertainty": DECLARED_BAND,
        "capped_by_the_observed": capped,
        "at_the_bands_midpoint": midpoint,
        "no_intrinsic_at_all": escape,
        "unexplained_gaps_bpm": gaps,
        "the_channel_exists_and_is_connected": True,
        "the_channel": "sympathetic_drive -> sympathetic_increment(drive, chronotropic_reserve_bpm)",
        "what_is_missing_is_its_input": ("el asma no genera impulso simpático (drive 0,0000) porque su distress "
                                         "respiratorio vale 0 y ningún caso lo declara: es `TD-606`"),
        "this_corrects_an_earlier_reading": ("`docs/PHASE7_ARRIVAL_HEART_RATE.md` dijo que la compensación "
                                            "simpática no tiene campo; sí lo tiene, y se corrige aquí"),
        "why_not_just_cap_it_to_the_observed": ("igualar la intrínseca a la observada sería inventar un basal, que "
                                               "el punto 5 del mandato prohíbe, y además destruiría la banda de "
                                               "incertidumbre que el núcleo declara a propósito"),
        "what_resolving_it_really_needs": ("el canal de compensación simpática, que es la arquitectura de la "
                                           "Enmienda 8, y no se abre sobre este linaje mientras la séptima esté "
                                           "pendiente de promoción"),
    }


def transferability_verdict() -> dict:
    """Qué significa esto para la transferencia de `pulse_rate_bpm`."""
    rows = measured()
    blocked = tuple(sorted(c for c, r in rows.items() if r["kind"] in (MIDPOINT, NO_INTRINSIC)))
    ready = tuple(sorted(c for c, r in rows.items() if r["kind"] == CAPPED))
    return {
        "ready_because_the_band_is_capped": ready,
        "blocked_by_declared_uncertainty": blocked,
        "the_block_is_correct": ("no es un defecto que reparar: transferir el pulso en un paciente cuyo basal el "
                                 "caso no declara mostraría al residente un número que nadie identificó"),
        "so_the_sixth_check_is_answered": ("el procedimiento de retiro del motor heredado no puede probarse en "
                                           "estos casos hasta que exista el canal, y decirlo es la respuesta "
                                           "honesta, no un pendiente que se arrastra"),
    }


@functools.lru_cache(maxsize=1)
def sympathetic_channel() -> dict:
    """El impulso simpático medido paciente por paciente: existe, varía, y en el asma vale cero."""
    import clinical_core.derived as dv
    import clinical_core.integration as integration
    import runtime_shadow_families as fam
    rows = {}
    for family, case in PATIENTS:
        adapter = fam.ADAPTERS.get(family) or fam.REGISTERED_ADAPTERS.get(family)
        if adapter is None or case not in adapter.cases:
            continue
        anchors = adapter.anchors(case, "midpoint")
        profile = adapter.profile("midpoint")
        state = integration.run(anchors, list(adapter.writers(case, "midpoint")), 2, profile).states[0]
        rows[case] = {"sympathetic_drive": round(float(dv.sympathetic_drive(state, anchors, profile)), 4),
                      "chronotropic_reserve_bpm": getattr(anchors, "chronotropic_reserve_bpm", None),
                      "respiratory_distress": round(float(state.to_dict()["aux"]["respiratory_distress"]), 4)}
    return {"per_case": rows,
            "the_drive_varies_between_patients": len({r["sympathetic_drive"] for r in rows.values()}) > 1,
            "asthma_drive_is_zero": all(rows[c]["sympathetic_drive"] == 0.0 for c in rows if c.startswith("asthma")),
            "no_case_declares_a_chronotropic_reserve": all(r["chronotropic_reserve_bpm"] is None
                                                           for r in rows.values()),
            "no_case_declares_a_respiratory_distress": all(r["respiratory_distress"] == 0.0 for r in rows.values())}


def discrepancy_problems() -> list:
    problems = []
    rows = measured()
    if len(rows) != len(PATIENTS):
        problems.append(f"se midieron {len(rows)} de {len(PATIENTS)} pacientes")
    diagnosis = the_diagnosis()
    if not diagnosis["capped_by_the_observed"]:
        problems.append("ningún caso con la banda topada: la lectura de la banda no se está ejercitando")
    if not diagnosis["at_the_bands_midpoint"]:
        problems.append("ningún caso en el punto medio: la discrepancia no se está ejercitando")
    channel = sympathetic_channel()
    if not channel["the_drive_varies_between_patients"]:
        problems.append("el impulso simpático no varía entre pacientes: el canal no se está ejercitando")
    return problems


def what_this_does_not_do() -> tuple:
    return ("no toca ninguna banda ni elige ningún testigo",
            "no iguala la intrínseca a la observada: eso sería inventar un basal",
            "no declara ninguna ganancia del distress al impulso simpático (`TD-606`)",
            "no declara ninguna reserva cronotrópica para ningún caso",
            "no abre la Enmienda 8 sobre este linaje",
            "no transfiere ningún observable ni concede autoridad")
