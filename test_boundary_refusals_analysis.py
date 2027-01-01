"""`C-D34`: por qué se rechaza cada caso del denominador del nivel 2, y cuál de esas razones es **la enfermedad**.

*[2027-01-01]* `test_integration_levels_analysis.anchorable_by_the_development_rule()` asienta cada rechazo por el
**nombre** de su excepción (`refused[case] = type(error).__name__`), y ese nombre no distingue tres cosas distintas:

1. que el núcleo se niegue a anclar la llegada, porque el caso llega con un ritmo que la regla del banco no ancla
   --un hueco de mapeo de arribo, `ArrivalNotAnchorable`--;
2. que la enfermedad **alcance la frontera** dentro de los cinco minutos sin tratar que corre el sondeo
   --`UnresolvedBoundary`: gasto efectivo cero con pulso--, que no es un defecto del modelo sino lo que el modelo
   dice de ese paciente sin tratar;
3. que el sondeo esté midiendo **otra cosa**.

Lo tercero existe y se mide aquí. El sondeo corre `adapter.writers(adapter.cases[0], …)`, es decir los escritores
del **primer** caso del adaptador, no los del caso cuyo arribo está anclando. Para una familia de un solo caso da
igual; en el trauma no.

Esta capa es **sólo lectura**: llama a la medición publicada y corre cursos. No cambia ninguna cifra publicada, no
declara la regla de colapso --sería elegir el umbral y la permanencia, que el propio mensaje del núcleo marca TBD--,
no toca ningún umbral y **no trata al paciente antes de medir**, que es lo que el apartado 22 del mandato prohíbe:
tratar antes de medir escondería la frontera en vez de decir dónde está.
"""
from __future__ import annotations

import test_integration_levels_analysis as levels

#: El horizonte del sondeo de la regla de desarrollo, **sin tratar y a propósito**. Se nombra para poder leer la cifra
#: con su condición al lado, no para cambiarlo.
PROBE_MINUTES = 5

#: Las tres clases de rechazo. Ninguna es un puntaje y ninguna ordena a las otras.
CORE_DECLINES = "CORE_DECLINES_TO_ANCHOR_THE_ARRIVAL"
THE_DISEASE = "THE_DISEASE_REACHES_THE_BOUNDARY_UNTREATED"
AN_ARTEFACT = "AN_ARTEFACT_OF_THE_PROBE_NOT_OF_THE_PATIENT"


def _run(family: str, case_id: str, writers_of: str):
    """Corre el sondeo tal cual, cambiando **sólo** de quién son los escritores. Devuelve la excepción, o `None`."""
    import phase5_families.arrival as arrival
    from clinical_core import integration
    adapter = levels._adapter(family)
    try:
        integration.run(arrival.anchors(family, case_id, "midpoint"),
                        adapter.writers(writers_of, levels.PROBE_POINT), PROBE_MINUTES,
                        adapter.profile(levels.PROBE_POINT))
    except Exception as error:                      # noqa: BLE001 - la excepción ES la medición
        return error
    return None


def the_boundary_refusals_explained() -> dict:
    """Cada rechazo de la cifra publicada, con su clase y con el mensaje que el propio núcleo da al declinar.

    La pregunta que separa (2) de (3) es una sola y se contesta corriendo el **mismo** sondeo con los escritores del
    caso que se está midiendo: si el rechazo sobrevive, es del paciente; si desaparece, era del sondeo.
    """
    published = levels.anchorable_by_the_development_rule()
    out = {"probe_minutes": PROBE_MINUTES,
           "the_probe_treats_nothing": True,
           "published_reachable": published["reachable_by_the_development_rule"],
           "published_declared": published["declared_by_a_registered_adapter"],
           "refusals": {}}
    for case_id, exception_name in sorted(published["refused"].items()):
        family = next(name for name, cases in levels.bank().items() if case_id in cases)
        first = levels._adapter(family).cases[0]
        as_the_figure_ran_it = _run(family, case_id, first)
        on_its_own = _run(family, case_id, case_id)
        out["refusals"][case_id] = {
            "family": family,
            "exception_as_the_figure_records_it": exception_name,
            "the_probe_used_the_writers_of": first,
            "the_probe_measured_another_case": first != case_id,
            "exception_on_its_own_writers": None if on_its_own is None else type(on_its_own).__name__,
            "survives_on_its_own_writers": on_its_own is not None,
            "message": "" if as_the_figure_ran_it is None else str(as_the_figure_ran_it),
            "classification": (CORE_DECLINES if exception_name == "ArrivalNotAnchorable"
                               else THE_DISEASE if on_its_own is not None else AN_ARTEFACT),
        }
    rows = out["refusals"]
    for key, wanted in (("core_declines_to_anchor", CORE_DECLINES),
                        ("the_disease_reaches_the_boundary", THE_DISEASE),
                        ("artefacts_of_the_probe", AN_ARTEFACT)):
        out[key] = tuple(sorted(case for case, row in rows.items() if row["classification"] == wanted))
    #: El núcleo dice de sí mismo que el umbral y la permanencia están sin elegir. Se lee de su mensaje, no se afirma.
    out["the_core_says_its_own_threshold_is_unset"] = all(
        "threshold and dwell are TBD" in row["message"]
        for row in rows.values() if "effective output reached zero" in row["message"])
    out["what_this_is_not"] = (
        "no declara la regla de colapso, no cambia ningún umbral, no trata al paciente antes de medir y no mueve "
        "ninguna cifra publicada")
    return out


def the_figure_if_each_case_were_probed_on_its_own_writers() -> dict:
    """Qué diría la cifra del nivel 2 si el sondeo midiera **el caso que dice medir**. Medición, no propuesta.

    La cifra publicada **no se toca** aquí ni en ninguna parte de esta línea: vive en un registro sellado
    (`PHASE14_INTEGRATION_LEVEL_FIGURES_SUCCESSOR.json` y la cadena del censo de familias), de modo que corregir el
    sondeo pide un sucesor y una decisión de integración, no una edición. Lo que esta función aporta es el tamaño
    exacto de esa decisión: un caso.
    """
    published = levels.anchorable_by_the_development_rule()
    explained = the_boundary_refusals_explained()
    would_run = explained["artefacts_of_the_probe"]
    return {
        "published": published["reachable_by_the_development_rule"],
        "if_probed_on_its_own_writers": published["reachable_by_the_development_rule"] + len(would_run),
        "the_cases_that_would_move": would_run,
        "the_published_figure_is_unchanged_by_this_module": True,
        "why_it_is_not_edited_here": ("la cifra vive en registros sellados y el contrato exige un sucesor que nombre "
                                      "al anterior, no una regeneración en el sitio"),
        "debt": "TD-2651",
    }


def problems() -> list:
    """Lo que esta capa considera un problema de sí misma. Vacío no significa que la cifra publicada sea correcta."""
    out = []
    explained = the_boundary_refusals_explained()
    if not explained["refusals"]:
        out.append("sin rechazos que explicar: la medición no está midiendo")
    for case, row in explained["refusals"].items():
        if row["classification"] == THE_DISEASE and not row["survives_on_its_own_writers"]:
            out.append(f"{case}: clasificado como enfermedad y no sobrevive a sus propios escritores")
        if row["classification"] == AN_ARTEFACT and row["survives_on_its_own_writers"]:
            out.append(f"{case}: clasificado como artefacto y sobrevive a sus propios escritores")
    return out


if __name__ == "__main__":                          # pragma: no cover - el punto de entrada de la herramienta
    import json
    print(json.dumps({"explained": the_boundary_refusals_explained(),
                      "figure": the_figure_if_each_case_were_probed_on_its_own_writers(),
                      "problems": problems()}, indent=1, ensure_ascii=False))
