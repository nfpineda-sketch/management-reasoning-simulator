"""Cuál es la SEXTA familia, decidido midiendo: el censo del banco contra los mecanismos comunes que nadie estrena.

POR QUÉ UN CENSO Y NO UNA ELECCIÓN CLÍNICA. El mandato pone la prioridad de las cinco primeras por nombre y deja la
sexta como «las siguientes según dependencias». Una dependencia no se intuye: se mide. Este módulo mide tres cosas por
familia candidata y las cruza:

1. **qué tiene el banco** -- si la familia existe, cuántos casos autoriza, qué acciones definitivas declara y si su
   arribo lo ancla la regla certificada (`phase5_families.arrival`), que es lo primero que falla cuando no se mide;
2. **qué distingue la sala** -- los cursos que un arribo ofrece frente a esperar sin intervenir, con la compuerta de
   la secuencia única ya publicada, **reutilizada** de `test_next_family_analysis` y no reescrita;
3. **qué mecanismo común ESTRENA** -- de los acoplamientos que el núcleo declara y que, medido, no dispara en ninguna
   de las familias migradas, cuáles tienen una entrada candidata que el banco **ya escribe como número** para esa
   familia. Ésa es la medida que decide, porque es la única que dice qué gana el núcleo común con la familia nueva.

LO QUE ESTE MÓDULO NO HACE. No abre ninguna familia, no escribe ningún adaptador, no toca `clinical_core/` y no elige
ninguna magnitud. Devuelve el censo con sus cifras y el orden que sale de ellas; el adaptador de la familia que gana
vive en otro módulo.

DE DÓNDE SALE CADA CIFRA, que es lo que la separa de una opinión:

* las familias, sus casos y sus acciones definitivas, de `clinical_cases.FAMILIES`;
* los acoplamientos declarados, por introspección del núcleo (`test_mechanism_matrix_analysis.declared_mechanisms`);
* los que no disparan en ninguna familia, de la matriz ya publicada, **citados** con su ruta;
* las entradas candidatas de cada mecanismo sin escritor, del **propio núcleo**: sus `UNSET_MAGNITUDES`, sus
  `CANDIDATE_REGIONS` y la docstring de su interfaz de escritura;
* los valores autorizados de cada caso, de `clinical_cases` por las rutas que `phase5_families.arrival` ya usa.
"""
from __future__ import annotations

from typing import Mapping

#: Las cinco familias que los ciclos anteriores ya consolidaron sobre el núcleo común, en el orden del mandato.
MIGRATED = ("gi_bleed", "opioid", "hypoglycemia", "pulmonary_edema", "anaphylaxis")
#: El motivo por el que cada una ya está hecha, para que el censo no las vuelva a proponer.
MIGRATED_BECAUSE = {
    "gi_bleed": "prioridad 1 del mandato; la única familia con autoridad viva de desarrollo de presión",
    "opioid": "prioridad 2; dieciocho trayectorias selladas e indexadas",
    "hypoglycemia": "prioridad 3; el sustrato cerebral de la Enmienda 5",
    "pulmonary_edema": "prioridad 4; blanco en el núcleo para la VNI y la descongestión",
    "anaphylaxis": "prioridad 5, la distributiva, elegida midiendo",
}

#: Los seis acoplamientos comunes que, medido sobre las diez corridas certificadas, no dispara ninguna familia.
#: **Citado**, con su ruta, y no recalculado: recalcularlo es la matriz entera.
NEVER_FIRED_SOURCE = ("test_mechanism_matrix_analysis.MEASURED['couplings_that_never_fire_in_any_family'] "
                      "(docs/PHASE3_MECHANISM_MATRIX.md §2)")
#: De esos seis, el que el ciclo anterior estrenó con la familia distributiva. Medido allí, no supuesto aquí.
PREMIERED_BY_THE_FIFTH = "vasodilatory_burden"


def never_fired(cited: tuple | None = None) -> dict:
    """Los acoplamientos comunes sin estreno HOY: los seis de la matriz menos el que la quinta familia estrenó.

    Se comprueba contra la introspección del núcleo: un nombre de la lista citada que el núcleo ya no declare sería
    una lista obsoleta, y eso se dice en vez de arrastrarse. ``cited`` existe **sólo** para poder medir ese control
    en el sentido positivo: una prueba le pasa un nombre inventado y comprueba que lo denuncia.
    """
    import test_mechanism_matrix_analysis as mm
    declared = mm.declared_mechanisms()
    cited = tuple(mm.MEASURED["couplings_that_never_fire_in_any_family"]) if cited is None else tuple(cited)
    unknown = tuple(name for name in cited if name not in declared["coupling"])
    return {"cited": cited, "cited_from": NEVER_FIRED_SOURCE,
            "declared_by_the_core": tuple(sorted(declared["coupling"])),
            "cited_names_the_core_no_longer_declares": unknown,
            "premiered_by_the_fifth_family": PREMIERED_BY_THE_FIFTH,
            "without_a_premiere_today": tuple(name for name in cited if name != PREMIERED_BY_THE_FIFTH),
            "reversible_coordinates_without_a_source": declared["reversible_coordinate"]}


# -- Las entradas candidatas, leídas del núcleo ---------------------------------------------------------------------

#: Qué valor autorizado del banco corresponde a cada entrada candidata que el núcleo nombra. El **nombre** de la
#: entrada lo pone el núcleo; esta tabla sólo dice por qué ruta del caso se lee ese número, y nada más.
AUTHORED_PATH_OF = {
    "glucose_to_stress": ("observable", "glucose_mg_dl"),
    "temperature_to_stress": ("observable", "temperature_c"),
    "pain_to_stress": None,
}


def stress_candidate_inputs() -> dict:
    """Las entradas candidatas del estrés sistémico común, leídas de `systemic_stress.UNSET_MAGNITUDES`.

    El núcleo las nombra por sí mismo (`glucose_to_stress`, `temperature_to_stress`, `pain_to_stress`) y dice de las
    tres que están «UNSET and not approved». Lo que este censo añade es **si el banco escribe un número** para cada
    una, que es la diferencia entre una entrada que una familia puede alimentar y una que no.
    """
    from clinical_core import systemic_stress as ss
    named = {name: text for name, text in ss.UNSET_MAGNITUDES.items() if name.endswith("_to_stress")}
    rows = {}
    for name, text in sorted(named.items()):
        path = AUTHORED_PATH_OF.get(name)
        rows[name] = {"the_core_says": text, "authored_path": path,
                      "the_bank_authors_a_number": path is not None}
    return {"coupling": "systemic_stress", "reader": ss.NEW_PROFILE_FIELD, "arrival_anchor": ss.NEW_ANCHOR,
            "writer_interface": "clinical_core.provenance.SystemicStressChange", "inputs": rows,
            "no_family_writer": ss.UNSET_MAGNITUDES["writer_rates"]}


def distress_candidate_input() -> dict:
    """La entrada candidata del distrés respiratorio común, leída de `respiratory_distress`.

    El núcleo publica la **región ordinal** del trabajo respiratorio autorizado y dice de ella que es evidencia de
    orden y nada más (`WOB_NUMERIC_MAPPING_UNSET`). Es la única entrada candidata de los seis acoplamientos sin
    estreno para la que el núcleo **ya publica una región**: una familia que la use no elige ninguna magnitud nueva.
    """
    from clinical_core import respiratory_distress as rd
    return {"coupling": "respiratory_distress", "readers": tuple(rd.NEW_PROFILE_FIELDS),
            "arrival_anchor": rd.NEW_ANCHOR_KEY,
            "writer_interface": "clinical_core.provenance.DistressChange",
            "authored_path": ("observable", "work_of_breathing"),
            "the_bank_authors_a_number": False,
            "the_core_publishes_a_region": dict(rd.CANDIDATE_REGIONS),
            "ordering_families": tuple(rd.ORDERING_FAMILIES),
            "status": rd.wob_ordering()["status"]}


def demand_candidate_input() -> dict:
    """La entrada candidata de la demanda de oxígeno común, leída de la docstring de su propia interfaz.

    `provenance.DemandModifier` dice de sí misma: *«The factors themselves (sepsis, fever, seizure) are TBD»*. La
    fiebre no es una analogía de este censo: es el ejemplo que el núcleo escribe donde declara el hueco.
    """
    from clinical_core.provenance import DEMAND_KINDS, DemandModifier
    text = (DemandModifier.__doc__ or "")
    return {"coupling": "oxygen_demand", "writer_interface": "clinical_core.provenance.DemandModifier",
            "kinds": tuple(DEMAND_KINDS), "authored_path": ("observable", "temperature_c"),
            "the_bank_authors_a_number": True,
            "the_core_names_the_factor_tbd": "are TBD" in text,
            "the_core_names_fever_among_them": "fever" in text,
            "quoted": "The factors themselves (sepsis, fever, seizure) are TBD" if "fever" in text else None}


def candidate_inputs() -> dict:
    """Las entradas candidatas de los acoplamientos sin estreno, reunidas, y cuáles no tienen ninguna.

    Un acoplamiento sin entrada candidata **no es una familia pendiente**: es una consecuencia del núcleo o una
    decisión de perfil, y decirlo evita proponer una familia para algo que ninguna familia puede alimentar.
    """
    rows = {"systemic_stress": stress_candidate_inputs(),
            "respiratory_distress": distress_candidate_input(),
            "oxygen_demand": demand_candidate_input()}
    without = {
        "collapse": "no es una entrada: es la consecuencia terminal de un gasto críticamente bajo sostenido (P2E-3). "
                    "Ninguna familia lo escribe porque nada lo escribe; lo produce el propio núcleo cuando llega a "
                    "su umbral, y hacerlo disparar es llevar a un paciente del banco hasta ahí, no migrar una familia",
        "preload_congestion": "su entrada no es un valor autorizado del caso sino el cruce de un volumen administrado "
                              "con una bomba sin reserva (KD-S4): lo decide el perfil de la bomba y la orden de "
                              "volumen, y la familia que más cerca está de ejercerlo -- el edema -- ya está migrada",
    }
    return {"with_a_candidate_input": rows, "without_a_candidate_input": without,
            "says": "de los cinco acoplamientos sin estreno, tres tienen entrada candidata que una familia puede "
                    "alimentar y dos no la tienen: proponer una familia por `collapse` o por `preload_congestion` "
                    "sería proponerla por algo que ninguna familia escribe"}


# -- El censo del banco ----------------------------------------------------------------------------------------------

#: Lo que se considera fiebre. **No es una magnitud nueva de este censo**: es el umbral con el que la propia sala
#: decide si un antipirético tiene algo que bajar (`antipyretics.NO_FEVER_BELOW_C`, decisión docente del 2026-09-21).
def fever_threshold_c() -> float:
    import antipyretics as ap
    return float(ap.NO_FEVER_BELOW_C)


def bank_row(family: str) -> dict:
    """Lo que el banco tiene de una familia, por las rutas que el repositorio ya publica."""
    import clinical_cases
    from . import arrival
    variants = clinical_cases.FAMILIES[str(family)]["variants"]
    actions = sorted({action for variant in variants
                      for action in (variant.get("engine") or {}).get("definitive_actions", ())})
    threshold = fever_threshold_c()
    cases = {}
    for variant in variants:
        case_id = str(variant["id"])
        observable = variant.get("observable") or {}
        temperature = observable.get("temperature_c")
        cases[case_id] = {
            "arrival_refusals": arrival.refusals(family, case_id),
            "temperature_c": temperature,
            "fever_excess_c": None if temperature is None else round(max(0.0, float(temperature) - threshold), 4),
            "work_of_breathing": observable.get("work_of_breathing"),
        }
    febrile = sorted(case_id for case_id, row in cases.items() if (row["fever_excess_c"] or 0.0) > 0.0)
    return {"family": str(family), "cases": len(variants), "definitive_actions": actions,
            "per_case": cases, "febrile_cases": febrile, "febrile": len(febrile),
            "anchorable_cases": sorted(case_id for case_id, row in cases.items() if not row["arrival_refusals"]),
            "fever_threshold_c": threshold}


def gate_row(family: str) -> dict:
    """La compuerta de la secuencia única, **reutilizada** y no reescrita."""
    import test_next_family_analysis as nfa
    found = nfa.arrivals_of(family)
    best = int(found["best_arrival_distinct_courses"])
    return {"distinct_courses": best,
            "minimum": int(nfa.MINIMUM_DISTINGUISHABLE_MANAGEMENTS),
            "passes": best >= int(nfa.MINIMUM_DISTINGUISHABLE_MANAGEMENTS),
            "distinguished_per_arrival": {row["case_id"]: list(row["managements_the_room_distinguishes_from_waiting"])
                                          for row in found["arrivals"]}}


def premieres(family: str, row: Mapping | None = None) -> dict:
    """Qué acoplamiento sin estreno puede alimentar esta familia, con la cifra del banco al lado.

    La regla, escrita una vez: una familia alimenta una entrada candidata cuando **algún caso suyo escribe el valor
    autorizado que esa entrada lee** y ese valor no es el neutro. Nada de interés clínico entra aquí.
    """
    row = bank_row(family) if row is None else row
    found = {}
    if row["febrile"]:
        found["systemic_stress"] = {
            "input": "temperature_to_stress", "authored": {case: row["per_case"][case]["temperature_c"]
                                                           for case in row["febrile_cases"]},
            "excess_c": {case: row["per_case"][case]["fever_excess_c"] for case in row["febrile_cases"]},
            "causal": True}
        found["oxygen_demand"] = {
            "input": "a declared demand factor the core leaves TBD and whose archetype it names 'fever'",
            "authored": {case: row["per_case"][case]["temperature_c"] for case in row["febrile_cases"]},
            "causal": True}
    labels = distress_candidate_input()["the_core_publishes_a_region"]
    from clinical_core import respiratory_distress as rd
    wob = {case: rd.WOB_LABELS.get(value["work_of_breathing"]) for case, value in row["per_case"].items()}
    raised = {case: label for case, label in wob.items() if label is not None and labels[label] != (0.0, 0.0)}
    if raised:
        found["respiratory_distress"] = {
            "input": "the authored work of breathing, through the core's OWN published candidate region",
            "authored": raised,
            "regions": {case: labels[label] for case, label in raised.items()},
            "bounded_region": all(labels[label][1] is not None for label in raised.values()),
            "causal": False}
    return {"family": row["family"], "premieres": found, "count": len(found)}


def census() -> dict:
    """Las doce familias del banco con las tres medidas al lado, y nada decidido todavía."""
    import clinical_cases
    rows = {}
    for family in sorted(clinical_cases.FAMILIES):
        bank = bank_row(family)
        rows[family] = {**bank, "gate": gate_row(family),
                        "premieres": premieres(family, bank)["premieres"],
                        "already_migrated": family in MIGRATED,
                        "migrated_because": MIGRATED_BECAUSE.get(family)}
        rows[family].pop("per_case")
    return {"families": rows, "never_fired": never_fired(), "candidate_inputs": candidate_inputs(),
            "migrated": MIGRATED}


# -- La elección, que sale del censo y no de una preferencia ----------------------------------------------------------

#: La familia que el censo deja primera. **Se comprueba** contra `the_sixth()`: si la medición cambiara de ganador y
#: esta constante no, una prueba lo dice en vez de dejar el documento mintiendo.
CHOSEN = "pneumonia"

#: La regla del orden, escrita **una sola vez** y como dato, no en una docstring que `-OO` borraría.
RULE = (
    "1. la familia NO está ya migrada",
    "2. su arribo lo ancla la regla certificada en al menos un caso: sin eso no hay nada que correr",
    "3. PASA la compuerta de la secuencia única: un arribo con menos de dos cursos que la sala distinga de esperar se "
    "resuelve por una sola secuencia, que es la prohibición literal del encargo",
    "4. estrena el mayor número de acoplamientos comunes sin estreno",
    "5. a igualdad, el mayor exceso de fiebre autorizado del banco, porque es la entrada medible de dos de los tres",
)


def the_sixth() -> dict:
    """El cruce, con la regla (`RULE`) aplicada en ese orden y el descarte de cada familia con su cifra."""
    found = census()
    rows = found["families"]
    candidates, rejected = [], {}
    for family, row in rows.items():
        if row["already_migrated"]:
            rejected[family] = {"why": "YA_MIGRADA", "detail": row["migrated_because"]}
            continue
        if not row["anchorable_cases"]:
            rejected[family] = {"why": "NINGUN_ARRIBO_SE_ANCLA", "detail": "la regla certificada no ancla ningún "
                                                                          "caso de esta familia"}
            continue
        if not row["gate"]["passes"]:
            rejected[family] = {"why": "LA_COMPUERTA_DE_LA_SECUENCIA_UNICA_LA_RECHAZA",
                                "detail": f"su mejor arribo ofrece {row['gate']['distinct_courses']} curso(s) que la "
                                          f"sala distingue de esperar, y el mínimo es {row['gate']['minimum']}"}
            continue
        if not row["premieres"]:
            rejected[family] = {"why": "NO_ESTRENA_NINGUN_MECANISMO_COMUN",
                                "detail": "ninguno de los acoplamientos sin estreno tiene una entrada candidata que "
                                          "esta familia escriba"}
            continue
        candidates.append(family)
    # El desempate por fiebre se mide caso por caso: el censo publicado no lleva `per_case`, así que se relee.
    excess = {}
    for name in candidates:
        per_case = bank_row(name)["per_case"]
        excess[name] = max((row["fever_excess_c"] or 0.0) for row in per_case.values())
    order = sorted(candidates, key=lambda name: (-len(rows[name]["premieres"]), -excess[name], name))
    chosen = order[0] if order else None
    return {"rule": list(RULE),
            "candidates_in_order": order,
            "premieres_per_candidate": {name: sorted(rows[name]["premieres"]) for name in order},
            "fever_excess_per_candidate": excess,
            "chosen": chosen, "declared": CHOSEN,
            "the_declaration_matches_the_measurement": chosen == CHOSEN,
            "rejected": rejected,
            "and_only_one_is_opened": "el mandato pide la siguiente, y se abre una"}
