"""Las seis cantidades de la frecuencia cardíaca de llegada, separadas y medidas sobre pacientes distintos.

*[2026-12-29, punto 5 del mandato (`TD-594`): «Resuelve la diferencia entre: frecuencia intrínseca; frecuencia
observada; compensación simpática; reserva cronotrópica; ritmo y conducción; frecuencia de escape. **La frecuencia
observada al ingreso no debe convertirse automáticamente en el estado fisiológico basal.** Busca una solución común
y prueba su comportamiento en pacientes con mecanismos diferentes.»]*

EL DEFECTO, MEDIDO Y NO SUPUESTO. En los seis pacientes de llegada sinusal el ritmo del núcleo lleva
``rate_bpm`` **igual a la frecuencia observada** --124, 112, 58, 68, 132 y 132--, de modo que la observada de
llegada **sí** se convierte en el estado fisiológico basal. El **único** paciente donde las dos cantidades están
separadas es el del bloqueo AV completo, y ahí lo están porque manda el escape: observada 32, escape 30.

Las seis cantidades **ya existen** en el repositorio, repartidas en tres sitios, y ninguna hace falta inventar:

===========================  ====================================================  =================================
cantidad                     dónde vive hoy                                        estado
===========================  ====================================================  =================================
frecuencia observada         el caso la declara (``hr``)                           declarada en los 7
frecuencia intrínseca        ``Anchors.intrinsic_sinus_rate``                      sólo donde la deriva el punto 2
compensación simpática       no tiene campo: es la diferencia, y se infiere        **sin campo propio**
reserva cronotrópica         ``Anchors.chronotropic_reserve_bpm`` (Enmienda 4)      ``None`` en los 7
ritmo y conducción           ``state.RhythmState.code`` y ``output_factor``         funciona; 1 de 7 lo ejercita
frecuencia de escape         ``RhythmState.rate_bpm`` del bloqueo (``AVB`` = 30)    funciona; 1 de 7 lo ejercita
===========================  ====================================================  =================================

Esta capa **sólo lee** y **no elige ninguna constante**: la solución que propone es estructural --que la observada
y el basal sean campos distintos y que el basal se declare o quede sin declarar-- y no numérica.
"""

from __future__ import annotations

import functools

#: Los pacientes con los que se prueba, elegidos por **tener mecanismos distintos**: hemorragia, isquemia con
#: taquicardia, isquemia con bradicardia de origen inferior, depresión farmacológica, obstrucción, embolia y
#: bloqueo de conducción.
PATIENTS = (("gi_bleed", "gi_bleed_57m", "hemorragia"),
            ("acs", "acs_70f_left_main", "isquemia con taquicardia"),
            ("acs", "acs_54m_inferior", "isquemia con bradicardia inferior"),
            ("opioid", "opioid_35m", "depresión farmacológica"),
            ("asthma", "asthma_49m", "obstrucción"),
            ("pulmonary_embolism", "pulmonary_embolism_61m", "embolia"),
            ("bradycardia", "bradycardia_avb3_78f", "bloqueo de conducción"))

QUANTITIES = ("observed_rate", "intrinsic_rate", "sympathetic_compensation", "chronotropic_reserve",
              "rhythm_and_conduction", "escape_rate")

DECLARED = "DECLARED_BY_THE_CASE"
DERIVED = "DERIVED_BY_A_RULE"
UNDECLARED = "NOT_DECLARED_BY_THIS_CASE"
NO_FIELD = "HAS_NO_FIELD_OF_ITS_OWN"
NOT_EXERCISED = "THE_FIELD_WORKS_AND_THIS_CASE_DOES_NOT_EXERCISE_IT"


def _adapter(family: str):
    import runtime_shadow_families as fam
    registry = fam.REGISTERED_ADAPTERS
    got = registry.get(family) if hasattr(registry, "get") else None
    return got or fam.ADAPTERS.get(family)


@functools.lru_cache(maxsize=1)
def measured() -> dict:
    """Las seis cantidades, leídas del ancla de llegada de cada paciente. No corre ningún curso."""
    rows = {}
    for family, case, mechanism in PATIENTS:
        adapter = _adapter(family)
        if adapter is None:
            rows[case] = {"error": "sin adaptador"}
            continue
        try:
            anchors = adapter.anchors(case, "midpoint")
        except Exception as exc:                                   # noqa: BLE001
            rows[case] = {"error": f"{type(exc).__name__}: {exc}"}
            continue
        observed = getattr(anchors, "hr", None)
        intrinsic = getattr(anchors, "intrinsic_sinus_rate", None)
        reserve = getattr(anchors, "chronotropic_reserve_bpm", None)
        rhythm = getattr(anchors, "rhythm", None)
        code = getattr(getattr(rhythm, "code", None), "value", None)
        rate_in_rhythm = getattr(rhythm, "rate_bpm", None)
        is_sinus = code == "sinus"
        rows[case] = {
            "family": family, "mechanism": mechanism,
            "observed_rate": float(observed) if observed is not None else None,
            "intrinsic_rate": float(intrinsic) if intrinsic is not None else None,
            "chronotropic_reserve": reserve,
            "rhythm_code": code,
            "rate_carried_by_the_rhythm": float(rate_in_rhythm) if rate_in_rhythm is not None else None,
            "output_factor": getattr(rhythm, "output_factor", None),
            # **La medición que importa:** ¿el ritmo lleva la observada?
            "the_rhythm_carries_the_observed_rate": (
                observed is not None and rate_in_rhythm is not None
                and abs(float(rate_in_rhythm) - float(observed)) < 1e-9),
            "is_an_escape_rhythm": bool(code and not is_sinus),
        }
    return rows


def the_defect() -> dict:
    """**El defecto que el punto 5 nombra, contado.**"""
    rows = {k: v for k, v in measured().items() if "error" not in v}
    carries = sorted(k for k, v in rows.items() if v["the_rhythm_carries_the_observed_rate"])
    separated = sorted(k for k, v in rows.items() if not v["the_rhythm_carries_the_observed_rate"])
    return {"patients_measured": len(rows),
            "the_rhythm_carries_the_observed_rate": tuple(carries),
            "the_two_are_separated": tuple(separated),
            "how_many_carry_it": len(carries),
            "why_the_exception_is_separated": (
                "en el bloqueo AV completo el ritmo lleva la frecuencia del escape (30) y no la observada (32), "
                "porque ahí el estado basal lo fija la conducción y no la compensación"),
            "what_it_means": (
                "en toda llegada sinusal la frecuencia observada **es** el estado fisiológico basal del núcleo, "
                "que es justo lo que el punto 5 dice que no debe ocurrir")}


def where_each_quantity_lives() -> dict:
    """Las seis, con dónde viven y en qué estado. **Ninguna hace falta inventar.**"""
    rows = measured()
    ok = {k: v for k, v in rows.items() if "error" not in v}
    return {
        "observed_rate": {"lives_in": "el caso la declara (`hr`)", "state": DECLARED,
                          "in_how_many": sum(1 for v in ok.values() if v["observed_rate"] is not None)},
        "intrinsic_rate": {"lives_in": "`Anchors.intrinsic_sinus_rate`", "state": DERIVED,
                           "in_how_many": sum(1 for v in ok.values() if v["intrinsic_rate"] is not None),
                           "note": "sólo donde la deriva la construcción del punto 2; en el resto es None"},
        "sympathetic_compensation": {"lives_in": "ningún campo: es la diferencia y se infiere", "state": NO_FIELD,
                                     "in_how_many": 0,
                                     "note": "es la cantidad que falta, y es la que separa observada de basal"},
        "chronotropic_reserve": {"lives_in": "`Anchors.chronotropic_reserve_bpm` (Enmienda 4)", "state": UNDECLARED,
                                 "in_how_many": sum(1 for v in ok.values()
                                                    if v["chronotropic_reserve"] is not None),
                                 "note": "el campo existe y ningún caso del banco lo declara"},
        "rhythm_and_conduction": {"lives_in": "`RhythmState.code` y `output_factor`", "state": NOT_EXERCISED,
                                  "in_how_many": sum(1 for v in ok.values() if v["is_an_escape_rhythm"]),
                                  "note": "funciona: el bloqueo AV baja el gasto a 0,50"},
        "escape_rate": {"lives_in": "`RhythmState.rate_bpm` del bloqueo (`AVB` = 30)", "state": NOT_EXERCISED,
                        "in_how_many": sum(1 for v in ok.values() if v["is_an_escape_rhythm"]),
                        "note": "funciona, y es el único sitio donde hoy el basal NO es la observada"},
    }


def the_common_solution() -> dict:
    """**La solución común propuesta, estructural y sin ninguna constante nueva.**"""
    return {
        "shape": ("separar el campo del basal del campo de la observada, como ya lo están en el bloqueo AV: el "
                  "ritmo deja de copiar `hr` y lleva el basal, y la observada sigue siendo la del caso"),
        "the_three_sources_of_the_basal_rate": (
            "declarado por el caso, cuando el caso lo declara",
            "la frecuencia del escape, cuando la conducción manda (ya funciona)",
            "**no declarado**, cuando el caso no lo dice: ni normal ni patológico, como el mandato del 2026-12-29 "
            "exige para el potasio"),
        "what_it_does_not_invent": ("ninguna constante de compensación",
                                    "ninguna reserva cronotrópica por omisión",
                                    "ningún basal normal para un caso que no lo declara"),
        "why_it_is_common": ("vale para los siete pacientes y para los siete mecanismos, porque no depende del "
                             "diagnóstico: depende de si el caso declara el basal y de si la conducción manda"),
        "what_blocks_it": ("editar `clinical_core/` para que el ritmo deje de copiar `hr` sería una Enmienda 8, y "
                           "abrirla con la 7 todavía `CANDIDATE` detendría otra vez la autoridad viva de presión "
                           "de GI y obligaría a una sexta re-ligación"),
        "so_this_stage_does": "medir y proponer, no editar el núcleo",
    }


def decomposition_problems() -> list:
    problems = []
    rows = measured()
    for case, row in rows.items():
        if "error" in row:
            problems.append(f"{case}: {row['error']}")
            continue
        if row["observed_rate"] is None:
            problems.append(f"{case}: sin frecuencia observada")
    if len(QUANTITIES) != 6:
        problems.append("las seis cantidades del punto 5")
    for name, row in where_each_quantity_lives().items():
        if not row.get("lives_in"):
            problems.append(f"{name}: sin sitio")
    return problems


def what_this_does_not_do() -> tuple:
    return ("no edita `clinical_core/`: no abre la Enmienda 8 ni re-liga ninguna concesión",
            "no elige ninguna constante de compensación simpática",
            "no declara una reserva cronotrópica para ningún caso",
            "no inventa un basal normal para un caso que no lo declara",
            "no cambia la frecuencia que ve el residente, que sigue viniendo del motor heredado")
