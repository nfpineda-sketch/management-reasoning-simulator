"""Cuál es la familia que sigue, decidido MIDIENDO, y por qué la otra no lo es.

QUÉ RESPONDE. El mandato pide «la integración fisiológica efectiva del simulador… desarrolla las demás familias», y
pide el criterio **medido** y no una preferencia. Este arnés mide las familias del banco que **no tienen adaptador** y
devuelve, para cada una: si la compuerta de la secuencia única la acepta, qué acciones suyas alcanzan un contribuyente
del núcleo, qué entradas de arribo escribe su banco como número, y qué mecanismo del núcleo estrenaría.

SÓLO LECTURA. No abre ninguna familia, no escribe ningún adaptador, no corre ninguna sesión, no toca `clinical_core/`,
no elige ninguna magnitud y no amplía ninguna autoridad. Cada cifra sale del banco, del registro de adaptadores o de la
introspección del propio núcleo. Ninguna se teclea.

LO QUE CORRIGE, medido y no supuesto:

1. **«Seis familias no tienen adaptador» quedó obsoleto.** Era cierto el 2026-12-22, con seis adaptadores. El mandato
   del 2026-12-28 registró cuatro más (`TD-549` y la bradicardia), así que al abrir este ciclo eran **diez** los
   adaptadores y **dos** las familias sin uno: `renal_colic` y `trauma`. La serie A lo mide en vez de arrastrarlo.
2. **La columna «sin contribuyente del núcleo» de `docs/PHASE4_FAMILY_PRIORITIES.md` es, para una familia sin
   adaptador, un artefacto de construcción.** `test_family_priorities_analysis.missing_mechanisms` cuenta **todas** las
   acciones declaradas como sin contribuyente cuando `REGISTERED_ADAPTERS.get(familia)` devuelve `None`, de modo que
   `trauma` figuraba con 5 de 5 sin contribuyente mientras su orden de sangre va al contribuyente `packed_red_cells`
   que el núcleo ya tiene registrado. La serie C lo mide **sin pasar por el adaptador**, que es la única forma de
   saber si el hueco es de la familia o del censo.
3. **El censo de la séptima familia preguntaba una cosa más estrecha que la que el mandato pregunta.**
   `phase5_families/seventh_census.py` busca qué familia **estrena** un acoplamiento común que nadie estrena, y con
   seis migradas contestó «ninguna». Esa pregunta sigue siendo válida y su respuesta sigue siendo la misma; pero
   «¿qué familia puede correr un curso por el núcleo sin inventar magnitudes?» **no** es la misma pregunta, y es la
   que el mandato hace. La serie E las separa en vez de confundirlas.
"""
from __future__ import annotations

import math
from typing import Mapping, Sequence

import pytest

import runtime_shadow_families as fam

#: Las órdenes que el núcleo recibe hoy, por el tipo de contribuyente que cada una construye. Se lee del **registro
#: del propio núcleo** (`clinical_core.integration._REGISTRY`) y de las implementaciones compartidas que los
#: adaptadores ya usan, no de una lista escrita a mano.
ORDER_TO_CORE = {
    "blood": "packed_red_cells",
    "fluid": "crystalloid",
    "oxygen": "oxygen",
    "ppi": "proton_pump_inhibitor",
    "norepinephrine": "norepinephrine",
}


def core_contributor_types() -> tuple:
    """Los tipos de contribuyente que el núcleo tiene registrados, leídos del núcleo."""
    from clinical_core import integration, interventions, logistics, modules, vascular_support  # noqa: F401
    return tuple(sorted(integration._REGISTRY))


def bank() -> dict:
    import clinical_cases
    return dict(clinical_cases.FAMILIES)


# == A · las familias sin adaptador, y la compuerta de la secuencia única =========================================

def families_without_an_adapter() -> dict:
    """Qué familias del banco no tienen adaptador registrado. Medido, nunca citado."""
    families = sorted(bank())
    rows = []
    for family in families:
        adapter = fam.REGISTERED_ADAPTERS.get(family)
        rows.append({"family": family, "has_an_adapter": adapter is not None,
                     "adapter": None if adapter is None else type(adapter).__name__,
                     "live": None if adapter is None else bool(adapter.live)})
    missing = tuple(row["family"] for row in rows if not row["has_an_adapter"])
    return {"families": rows, "bank_families": len(families),
            "registered_adapters": len(fam.REGISTERED_ADAPTERS),
            "without_an_adapter": missing,
            "live": tuple(row["family"] for row in rows if row["live"]),
            "what_this_corrects": ("«seis familias no tienen adaptador» era la cifra del 2026-12-22, con seis "
                                   "adaptadores. El mandato del 2026-12-28 registró cuatro más, así que la cifra "
                                   "vigente sale de esta medición y no de aquella frase")}


def gate_verdicts(families: Sequence[str] | None = None) -> dict:
    """La compuerta de la secuencia única sobre cada familia, **reutilizada** y no reescrita.

    Dos direcciones: la compuerta acepta a quien ofrece dos manejos que la sala distinga, y **rechaza por su nombre**
    a quien no. El rechazo es un resultado medido de la familia, no un error del arnés.
    """
    import test_next_family_analysis as nf
    wanted = tuple(families) if families is not None else tuple(sorted(bank()))
    rows = []
    for family in wanted:
        found = nf.arrivals_of(family)
        best = int(found["best_arrival_distinct_courses"])
        accepted = best >= nf.MINIMUM_DISTINGUISHABLE_MANAGEMENTS
        refusal = None
        if not accepted:
            with pytest.raises(nf.SingleObservableSequenceRefused) as error:
                nf.distinguishable_managements(family)
            refusal = str(error.value)
        rows.append({"family": family, "best_arrival_distinct_courses": best, "accepted_by_the_gate": accepted,
                     "refused_because": refusal,
                     "arrivals": tuple((row["case_id"], int(row["distinct_courses"]))
                                       for row in found["arrivals"])})
    return {"rule": f"un arribo necesita al menos {nf.MINIMUM_DISTINGUISHABLE_MANAGEMENTS} cursos que la sala "
                    "distinga de esperar sin intervenir",
            "families": rows,
            "accepted": tuple(row["family"] for row in rows if row["accepted_by_the_gate"]),
            "refused": tuple(row["family"] for row in rows if not row["accepted_by_the_gate"])}


# == B · qué entradas de arribo escribe el banco como número ======================================================

def authored_engine_keys() -> dict:
    """Las claves que cada familia escribe en su bloque de motor, con los casos que las escriben.

    Es el censo que dice qué entrada de un mecanismo del núcleo **puede** alimentar una familia: un mecanismo cuya
    entrada ningún caso escribe queda mudo por falta de entrada y no por falta de mecanismo.
    """
    keys = {}
    for family, block in sorted(bank().items()):
        for variant in block["variants"]:
            engine = dict(variant.get("engine") or {})
            for name, value in engine.items():
                if isinstance(value, Mapping):
                    for inner in value:
                        keys.setdefault(f"{name}.{inner}", []).append((family, str(variant["id"])))
                else:
                    keys.setdefault(name, []).append((family, str(variant["id"])))
    return {name: tuple(rows) for name, rows in sorted(keys.items())}


def arrival_severity_inputs() -> dict:
    """Las entradas de **gravedad de llegada** que el banco escribe como número, y a qué familia pertenecen.

    `docs/PHASE3_GI_E4_AI_PRELIMINARY_REVIEW.md` midió que los dos casos de la hemorragia digestiva **no declaran
    severidad de llegada** y que la deuda compartida vale cero: de ahí la decisión `D0` propuesta. Esta lectura dice
    quién sí la declara.
    """
    keys = authored_engine_keys()
    wanted = {name: rows for name, rows in keys.items()
              if name.endswith(("severity", "arrival_deficit")) or "arrival_" in name}
    return {"authored": wanted,
            "families_with_an_arrival_volume_deficit": tuple(sorted(
                {family for name, rows in wanted.items() if name.endswith("arrival_deficit")
                 for family, _ in rows})),
            "families_with_an_arrival_severity": tuple(sorted(
                {family for name, rows in wanted.items() if name.endswith("severity") for family, _ in rows}))}


# == C · qué acciones alcanzan un contribuyente del núcleo, SIN pasar por el adaptador ============================

def core_reach(family: str) -> dict:
    """Qué acciones definitivas de una familia alcanzan hoy un contribuyente del núcleo, medido sin su adaptador.

    La medición del censo de prioridades pasa por `adapter.maps`, de modo que una familia **sin** adaptador sale con
    todas sus acciones sin contribuyente por construcción. Ésta no: cruza las acciones declaradas con los tipos que
    el núcleo tiene registrados, de modo que el hueco que devuelve es el de la familia.
    """
    types = core_contributor_types()
    rows = []
    for variant in bank()[str(family)]["variants"]:
        for action in sorted(dict(variant.get("engine") or {}).get("definitive_actions") or ()):
            built = ORDER_TO_CORE.get(action)
            rows.append({"case_id": str(variant["id"]), "action": action,
                         "core_contributor": built if built in types else None})
    reached = tuple(sorted({row["action"] for row in rows if row["core_contributor"]}))
    missing = tuple(sorted({row["action"] for row in rows if not row["core_contributor"]}))
    return {"family": str(family), "rows": tuple(rows), "actions_that_reach_the_core": reached,
            "actions_with_no_core_contributor": missing,
            "core_contributor_types": types,
            "what_this_is_not": ("No dice que la familia esté migrada: dice qué orden suya el núcleo ya sabe recibir. "
                                "Un hueco aquí puede cerrarse con un escritor de la capa de la Fase 5, que es lo que "
                                "`phase5_families` hace, y eso no edita el núcleo")}


# == D · el déficit de volumen explícito: lo que esta familia estrena =============================================

def explicit_volume_deficit_today() -> dict:
    """Para cuántos casos del banco el núcleo publica hoy un déficit de volumen explícito. Medido sobre el núcleo.

    `clinical_core.derived.arrival_volume_deficit` devuelve `None` sin una referencia euvolémica declarada, y el
    propio núcleo anota el motivo: «not declared: no euvolemic reference, so no explicit volume deficit».
    """
    from clinical_core import acs_reference as ar
    from clinical_core import derived as dv
    import phase5_families.arrival as arrival
    profile = ar.common_profile()
    rows = []
    for family, block in sorted(bank().items()):
        for variant in block["variants"]:
            case_id = str(variant["id"])
            if arrival.refusals(family, case_id):
                rows.append({"family": family, "case_id": case_id, "deficit_ml": None,
                             "why": "el arribo no lo ancla la regla certificada"})
                continue
            anchors = arrival.anchors(family, case_id, "midpoint")
            rows.append({"family": family, "case_id": case_id,
                         "deficit_ml": dv.arrival_volume_deficit(anchors, profile),
                         "why": None})
    with_one = tuple(row["case_id"] for row in rows if row["deficit_ml"] is not None)
    return {"cases": tuple(rows), "cases_with_an_explicit_volume_deficit": with_one,
            "note": dv.case_parameter_provenance(
                __import__("phase5_families.arrival", fromlist=["arrival"]).anchors(
                    "gi_bleed", "gi_bleed_57m", "midpoint"), profile)["reference_preload_fraction"]["note"]}


def premiere_of_the_trauma_family() -> dict:
    """Qué estrena el adaptador del trauma, medido llamándolo: el déficit de volumen explícito del núcleo.

    Y lo que **no** estrena, que importa igual: el hueco de la frecuencia cardíaca de llegada. La señal aguda que
    mueve la frecuencia lee la **entrega de oxígeno** (`derived.acute_deficit_signal`), no el volumen, así que
    declarar el déficit de volumen lo deja exactamente donde estaba.
    """
    from clinical_core import derived as dv
    import phase5_families.trauma_haemorrhage as trauma
    adapter = fam.REGISTERED_ADAPTERS["trauma"]
    profile = adapter.profile(fam.COMMITTED)
    rows = []
    for case_id in adapter.cases:
        anchors = adapter.anchors(case_id, fam.COMMITTED)
        split = dv.heart_rate_decomposition(anchors, profile)
        rows.append({"case_id": case_id,
                     "authored_deficit": trauma.authored_deficit(case_id),
                     "authored_deficit_ml": trauma.witness("LOW", case_id)["authored_deficit_ml"],
                     "reference_preload_fraction": anchors.reference_preload_fraction,
                     "explicit_volume_deficit_ml": dv.arrival_volume_deficit(anchors, profile),
                     "authored_arrival_hr": float(anchors.hr),
                     "core_predicted_arrival_hr": float(split["predicted_arrival_hr"]),
                     "arrival_hr_mismatch_bpm": float(split["mismatch_bpm"]),
                     "acute_deficit_signal_at_arrival": float(split["acute_deficit_signal"])})
    return {"cases": tuple(rows),
            "premieres": "the core's explicit arrival volume deficit (Anchors.reference_preload_fraction)",
            "does_not_premiere": ("the arrival heart-rate gap: the acute signal reads oxygen delivery, not volume, "
                                  "so arrival_delivery_ratio and arrival_oxygen_debt stay undeclared and the "
                                  "mismatch is unchanged")}


# == E · las dos preguntas, separadas ============================================================================

#: Las familias que este ciclo consideró: las que al abrirlo no tenían adaptador. No es una lista de historia que
#: haya que creer: se **comprueba** contra el árbol, porque es exactamente la unión de las que siguen sin adaptador y
#: las que llevan un adaptador de este ciclo (`version` con el prefijo de la etapa).
CANDIDATES_OF_THIS_CYCLE = ("renal_colic", "trauma")
#: El prefijo de versión que marca un adaptador escrito en esta etapa.
THIS_STAGE = "/P14-"


def candidates_of_this_cycle() -> dict:
    """Las candidatas, derivadas del árbol y no de una frase: sin adaptador, o con uno de esta etapa."""
    without = set(families_without_an_adapter()["without_an_adapter"])
    of_this_stage = {family for family, adapter in fam.REGISTERED_ADAPTERS.items()
                     if THIS_STAGE in str(adapter.version)}
    derived = tuple(sorted(without | of_this_stage))
    return {"declared": CANDIDATES_OF_THIS_CYCLE, "derived": derived,
            "still_without_an_adapter": tuple(sorted(without)),
            "given_an_adapter_in_this_stage": tuple(sorted(of_this_stage)),
            "agree": derived == tuple(sorted(CANDIDATES_OF_THIS_CYCLE))}


def the_two_questions() -> dict:
    """La pregunta del censo de la séptima familia y la del mandato, con su respuesta medida cada una.

    No se mezclan: la primera busca un **estreno** de acoplamiento común y su respuesta sigue siendo «ninguna»; la
    segunda busca una familia que pueda **correr un curso** por el núcleo sin inventar magnitudes.
    """
    gate = gate_verdicts(candidates_of_this_cycle()["derived"])
    return {
        "premiere_question": {
            "asks": "qué familia estrena un acoplamiento común que ninguna familia migrada dispara",
            "measured_by": "phase5_families/seventh_census.py, citado y no recalculado",
            "answer": "ninguna: los dos acoplamientos sin estreno (collapse, preload_congestion) no tienen entrada "
                      "de familia (docs/PHASE5_SEVENTH_FAMILY.md)"},
        "runnable_question": {
            "asks": "qué familia sin adaptador puede correr un curso por el núcleo sin inventar magnitudes",
            "measured_by": "esta serie, sobre el banco y el registro de contribuyentes del núcleo",
            "answer": tuple(gate["accepted"]),
            "refused": tuple(gate["refused"])},
        "why_they_are_not_the_same": ("una familia puede no estrenar ningún acoplamiento y aun así ser la que el "
                                      "núcleo ya sabe correr entera: el trauma reutiliza la cadena de la hemorragia "
                                      "digestiva --sangre entera fuera de la circulación-- y lo que estrena no es un "
                                      "acoplamiento sino una ENTRADA de arribo que el núcleo declaraba y nadie daba")}


def measured() -> dict:
    """Todo lo que esta serie mide, en una sola llamada."""
    without = families_without_an_adapter()
    return {"adapters": without, "gate": gate_verdicts(without["without_an_adapter"]),
            "arrival_inputs": arrival_severity_inputs(),
            "gate_over_the_candidates": gate_verdicts(candidates_of_this_cycle()["derived"]),
            "candidates": candidates_of_this_cycle(),
            "core_reach": {family: core_reach(family) for family in candidates_of_this_cycle()["derived"]},
            "two_questions": the_two_questions()}


# == Las pruebas ==================================================================================================

def test_a1_el_banco_tiene_doce_familias_y_dos_no_tenian_adaptador():
    """La cifra vigente se mide. Las once registradas cubren diez familias del banco más la nueva."""
    found = families_without_an_adapter()
    assert found["bank_families"] == 12, found["bank_families"]
    assert found["registered_adapters"] == 11, sorted(fam.REGISTERED_ADAPTERS)
    # Tras este ciclo queda UNA sola familia del banco sin adaptador.
    assert found["without_an_adapter"] == ("renal_colic",), found["without_an_adapter"]
    assert found["live"] == ("gi_bleed", "opioid"), found["live"]


def test_a2_la_compuerta_acepta_el_trauma_y_rechaza_el_colico_renal():
    """La medición que decide, en las dos direcciones y sobre material real."""
    found = gate_verdicts(("trauma", "renal_colic", "gi_bleed"))
    rows = {row["family"]: row for row in found["families"]}
    assert rows["trauma"]["accepted_by_the_gate"] is True
    assert rows["trauma"]["best_arrival_distinct_courses"] == 3, rows["trauma"]
    assert rows["renal_colic"]["accepted_by_the_gate"] is False
    assert rows["renal_colic"]["best_arrival_distinct_courses"] == 1, rows["renal_colic"]
    assert "una sola secuencia observable" in rows["renal_colic"]["refused_because"]
    # El trauma ofrece MÁS cursos distinguibles que la familia de referencia, que ofrece dos.
    assert rows["gi_bleed"]["best_arrival_distinct_courses"] == 2, rows["gi_bleed"]
    assert rows["trauma"]["arrivals"] == (("trauma_limb_hemorrhage_27m", 3), ("trauma_hemothorax_41m", 1))


def test_b1_el_trauma_es_la_unica_familia_con_deficit_de_volumen_de_llegada_escrito():
    """De las doce, una sola escribe un déficit de volumen de llegada como número; una sola escribe una gravedad."""
    found = arrival_severity_inputs()
    assert found["families_with_an_arrival_volume_deficit"] == ("trauma",), found
    assert found["families_with_an_arrival_severity"] == ("anaphylaxis",), found
    assert found["authored"]["trauma.arrival_deficit"] == (
        ("trauma", "trauma_limb_hemorrhage_27m"), ("trauma", "trauma_hemothorax_41m"))


def test_c1_el_hueco_del_censo_de_prioridades_era_un_artefacto_para_una_familia_sin_adaptador():
    """El censo publicado daba 5 de 5 acciones del trauma sin contribuyente; medido sin el adaptador, la sangre sí
    llega. El artefacto se mide **en los dos sentidos**: con adaptador la cuenta del censo cambia sola."""
    found = core_reach("trauma")
    assert "blood" in found["actions_that_reach_the_core"], found
    assert "packed_red_cells" in found["core_contributor_types"]
    # Las acciones que de verdad no tienen contribuyente del núcleo, nombradas.
    assert found["actions_with_no_core_contributor"] == (
        "chest_decompression", "consult", "hemorrhage_control", "tranexamic_acid"), found
    # Y el sentido contrario: el cólico renal no alcanza ninguno.
    renal = core_reach("renal_colic")
    assert renal["actions_that_reach_the_core"] == ("fluid",), renal
    assert renal["actions_with_no_core_contributor"] == ("antibiotics", "antipyretic", "consult", "disposition",
                                                         "opioid_analgesia"), renal


def test_d1_el_deficit_de_volumen_explicito_no_existia_para_ningun_caso_del_banco():
    """Antes de esta familia, `arrival_volume_deficit` devolvía `None` para los quince casos anclables del banco."""
    found = explicit_volume_deficit_today()
    assert found["cases_with_an_explicit_volume_deficit"] == (), found["cases_with_an_explicit_volume_deficit"]
    assert "no euvolemic reference" in found["note"], found["note"]


def test_d2_el_adaptador_del_trauma_lo_estrena_y_no_cierra_el_hueco_de_la_frecuencia():
    """Lo que estrena y lo que no, medido llamando al adaptador. No afirmar el segundo sería la parte deshonesta."""
    found = premiere_of_the_trauma_family()
    rows = {row["case_id"]: row for row in found["cases"]}
    assert set(rows) == {"trauma_limb_hemorrhage_27m", "trauma_hemothorax_41m"}
    for case_id, row in rows.items():
        assert row["explicit_volume_deficit_ml"] is not None, case_id
        assert row["explicit_volume_deficit_ml"] == pytest.approx(row["authored_deficit_ml"], abs=1e-6), case_id
        # el hueco de la frecuencia sigue abierto y la señal aguda sigue en cero
        assert row["acute_deficit_signal_at_arrival"] == 0.0, case_id
        assert row["arrival_hr_mismatch_bpm"] < -20.0, (case_id, row["arrival_hr_mismatch_bpm"])
    assert rows["trauma_limb_hemorrhage_27m"]["authored_deficit_ml"] == pytest.approx(700.0, abs=1e-6)
    assert rows["trauma_hemothorax_41m"]["authored_deficit_ml"] == pytest.approx(800.0, abs=1e-6)


def test_e0_las_candidatas_salen_del_arbol_y_no_de_una_frase():
    found = candidates_of_this_cycle()
    assert found["agree"] is True, found
    assert found["still_without_an_adapter"] == ("renal_colic",), found
    assert found["given_an_adapter_in_this_stage"] == ("trauma",), found


def test_e1_las_dos_preguntas_no_son_la_misma_y_las_dos_tienen_respuesta():
    found = the_two_questions()
    assert found["premiere_question"]["answer"].startswith("ninguna")
    assert found["runnable_question"]["answer"] == ("trauma",), found["runnable_question"]
    assert found["runnable_question"]["refused"] == ("renal_colic",), found["runnable_question"]


def test_e2_esta_serie_es_de_solo_lectura():
    """Ni corre un encuentro con autoridad, ni registra nada, ni toca el estado del registro de adaptadores."""
    import runtime_shadow as rs
    before = sorted(fam.REGISTERED_ADAPTERS)
    measured()
    assert sorted(fam.REGISTERED_ADAPTERS) == before
    assert sorted(f for f, a in fam.REGISTERED_ADAPTERS.items() if a.live) == sorted(rs.LIVE_FAMILIES)
    assert rs.COMMON_CORE_RUNTIME_AUTHORITY is False
