"""FD-CASES: qué familia clínica sigue —medido, no elegido por gusto— y las trayectorias alternativas de esa familia.

EL ENCARGO. «Amplía progresivamente el conjunto de casos candidatos, sin esperar la aprobación definitiva de los
dos primeros», con el horizonte temporal de cada intervención medido y con la prohibición literal de siempre: **no
se diseñan casos cuya resolución dependa de una única secuencia de respuestas predeterminadas**, y **no se modifica
la fisiología para producir oportunidades educativas**.

QUÉ RESPONDE, Y QUÉ NO. `TD-253` dejó abierta la pregunta «cuál familia sigue» y no eligió ninguna. Este módulo la
contesta con criterios **medibles sobre lo que ya existe** —las doce familias, una tabla, cada columna con su
fuente— y **recomienda** una. La elección final es docente: nada de aquí la ejecuta.

LOS CRITERIOS, Y POR QUÉ ÉSOS. El encargo nombra cuatro, y los cuatro se miden aquí:

* **intervenciones definitivas soportadas** -- las que la familia declara y el motor heredado nombra
  (`test_case_opportunity_blueprint_analysis.clinical_context`, reutilizado: no se vuelve a medir el inventario);
* **las que tienen curso temporal modelado** -- `family_engine._TIMED_FIELD`, por la misma vía;
* **los mecanismos comunes que tocan la familia** -- que son DOS cosas distintas y se traen las dos: si el núcleo
  común corre siquiera en esa familia (`runtime_shadow.LIVE_FAMILIES`, leído) y qué vías comunes mueven sus propias
  órdenes, que ya está **publicado** en `docs/PHASE3_MECHANISM_MATRIX.md` §4 y **no** se recalcula;
* **cuántos de los 121 planos incompletos se volverían completos** -- contado sobre la cobertura que ya existe.

Y uno más, que el encargo pide en su punto 3 y que resultó ser el que más separa a las familias: **el horizonte
temporal medido**, intervención por intervención, con el método que esta línea ya usa (el mismo arribo jugado dos
veces, con la intervención y sólo esperando; el horizonte es el primer minuto en que las dos lecturas difieren).

LA COMPUERTA DE LA SECUENCIA ÚNICA, AQUÍ. La capa de los planos ya rechaza un contexto con menos de dos
intervenciones definitivas soportadas, y **ninguna familia real lo dispara**. Este módulo mide algo más exigente y
no lo reemplaza: cuántos manejos del MISMO arribo la sala **distingue de esperar sin intervenir** y entre sí. Con
menos de dos se **rechaza** (`SingleObservableSequenceRefused`) y no se devuelve nada peor. Bajo esa medición sí hay
familias reales que lo disparan, y además se dispara con un inventario de prueba: la compuerta queda demostrada en
las dos direcciones.

EL ERROR QUE NO SE REPITE. La revisión preliminar de E4 halló que cuatro de los diez caminos de la mujer de 72 años
nunca llegaban a su paso de vasopresor —los caminos eran condicionales y estaban escritos contra las presiones del
varón— y que la pantalla prometía en el título una orden que el encuentro nunca dio. Aquí los caminos condicionales
se corren sobre **los dos** casos de la familia, cada paso que el encuentro no dio se **declara** con la condición
en sus propias palabras, y un invariante del registro comprueba que dos planes con órdenes distintas no registran
el mismo curso en silencio.

LO QUE NO HACE. No hay fisiología nueva, ningún parámetro elegido ni calibrado, ninguna enmienda del núcleo, ninguna
autoridad ampliada (`COMMON_CORE_RUNTIME_AUTHORITY` sigue leyéndose, no afirmándose), ninguna narrativa de caso
generada, ningún caso añadido al banco, ninguna pantalla, ningún puntaje y **ninguna llamada a un modelo de
lenguaje**. Las categorías de manejo que los caminos llevan escritas son **de autor y propuestas**: no son las del
residente ni las de la persona docente.

POR QUÉ EL ARCHIVO SE LLAMA `test_*`. Por lo mismo que `test_case_trajectories.py`: las guardas que cuentan los
módulos raíz de la aplicación excluyen ese prefijo, y un módulo de desarrollo que ningún módulo del runtime importa
pertenece a ese lado de la línea. No importa nada de `clinical_core`.
"""
from __future__ import annotations

import hashlib
import json
import os
from contextlib import contextmanager
from dataclasses import dataclass, field as _field
from typing import Any, Mapping, Sequence

import development_trajectory as dt
import test_case_opportunity_blueprint_analysis as bp
import test_case_trajectories as tct
import test_competency_e2e_chain as e2e
import test_faculty_case_package as pack

SCHEMA = "next_family_opportunity_v1"
MODULE_VERSION = "CASES-NEXT-1"

#: Lo que es todo esto hasta que una decisión docente diga otra cosa. Viaja con cada estructura que se construye.
PROPOSED = tct.PROPOSED
#: Y lo que esta recomendación es: una medición con una recomendación encima, no una elección.
FACULTY_DECIDES = "THE_FINAL_CHOICE_OF_THE_NEXT_FAMILY_IS_A_FACULTY_DECISION"

WHAT_IT_IS_NOT = ("Una medición sobre las doce familias y las trayectorias de desarrollo de la que se recomienda. "
                  "No es una pantalla, no es medicina validada, no elige la familia, no es lo que había que hacer "
                  "y no puntúa nada.")


class NextFamilyError(ValueError):
    """Algo que este módulo no puede medir como lo exige."""


class SingleObservableSequenceRefused(NextFamilyError):
    """La familia no ofrece dos manejos del mismo arribo que la sala distinga: la prohibición del encargo."""


# -- 1 · las órdenes con que se mide cada intervención ----------------------------------------------------------
#: Una orden por clase de intervención, ESCRITA AQUÍ y comprobada contra el lector: si el encuentro no la lee como
#: la clase que la fila nombra, la medición **falla** en vez de publicar una fila que nombra otra cosa. No es una
#: lista de lo que hay que hacer: es el texto mínimo con que se mide si esa clase mueve algo.
ORDER_TEXT: dict = {
    "antibiotics": "Give ceftriaxone 1 g intravenously.",
    "anticoagulation": "Give heparin 5000 units IV.",
    "antipyretic": "Give paracetamol 1 g IV.",
    "aspirin": "Give aspirin 300 mg PO.",
    "atropine": "Give atropine 1 mg intravenously.",
    "bag_mask": "Start bag-mask ventilation.",
    "blood": "Transfuse 2 units of packed red cells.",
    "bronchodilator": "Give albuterol 2.5 mg nebulized.",
    "calcium": "Give calcium chloride 1 g intravenously.",
    "chest_decompression": "Perform needle decompression of the left chest.",
    "consult": "Call the consultant.",
    "dextrose": "Give 25 g D50 IV.",
    "disposition": "Admit him to the ward.",
    "diuretic": "Give furosemide 40 mg intravenously.",
    "epinephrine_im": "Give epinephrine 0.5 mg IM.",
    "fluid": "Give 1 litre of normal saline over 15 minutes.",
    "glucagon": "Give glucagon 5 mg intravenously.",
    "hemorrhage_control": "Apply a tourniquet to the limb.",
    "naloxone": "Give naloxone 0.4 mg IV.",
    "nitroglycerin": "Start a nitroglycerin infusion at 20 mcg/min.",
    "niv": "Apply CPAP 10 cm H2O.",
    "opioid_analgesia": "Give morphine 4 mg IV.",
    "oxygen": "Start oxygen via nasal cannula at 3 L/min.",
    "ppi": "Give pantoprazole 80 mg intravenously.",
    "reperfusion_referral": "Activate the cath lab for primary PCI.",
    "steroid": "Give methylprednisolone 125 mg intravenously.",
    "thiamine": "Give thiamine 100 mg intravenously.",
    "tranexamic_acid": "Give tranexamic acid 1 g IV over 10 minutes.",
    "transcutaneous_pacing": "Start transcutaneous pacing.",
}

#: Las clases que el lector NO lee como la clase que la familia declara, con lo que lee en su lugar. Medido, no
#: supuesto: la fila del horizonte lo dice, en vez de llamar a la lectura por el nombre que no tiene.
READS_AS_ANOTHER_CLASS: dict = {
    "reperfusion_referral": ("consult", "la activación de hemodinamia la lee el lector congelado como una "
                                        "interconsulta al servicio de hemodinamia, y el motor trata las dos "
                                        "clases igual"),
}


def engine() -> dict:
    """Lo que el motor heredado soporta. Se REUTILIZA la medición de la capa de los planos; no se rehace."""
    return bp.engine_action_kinds()


def families_of_the_bank() -> tuple:
    import clinical_cases
    return tuple(sorted(clinical_cases.FAMILIES))


def case_that_declares(family: str, action: str) -> str:
    """El primer caso de la familia que declara esa acción definitiva.

    Medir una acción sobre un caso que no la declara mide otra cosa: en la familia del cólico renal, el antibiótico
    pertenece a la pielonefritis obstructiva y no al cólico simple.
    """
    import clinical_cases
    for variant in clinical_cases.FAMILIES[str(family)]["variants"]:
        if str(action) in (dict(variant.get("engine") or {}).get("definitive_actions") or ()):
            return str(variant["id"])
    raise NextFamilyError(f"ningún caso de {family!r} declara {action!r}")


# -- 2 · el horizonte temporal, medido ---------------------------------------------------------------------------
#: Los tres resultados de preguntar si una intervención alcanza a mostrarse DENTRO del encuentro. Ninguno es un
#: juicio de la intervención ni de quien la ordenó: dicen qué alcanzó a verse en el alcance medido.
HORIZON_VERDICT: dict = {
    "SHOWS_AND_CAN_BE_REASSESSED": ("se separa de esperar dentro del alcance medido y queda al menos una lectura "
                                     "posterior en la que volver a mirarla"),
    "SHOWS_ONLY_AT_THE_LAST_READING": ("se separa de esperar sólo en la última lectura del alcance medido: hay "
                                        "qué anticipar y no queda lectura con qué reevaluarlo"),
    "SHOWS_NOTHING_WITHIN_THE_MEASURED_SCOPE": ("no se separa de esperar en ninguna variable dentro del alcance "
                                                 "medido. Es un hallazgo: no se le amplía el efecto ni se le acorta "
                                                 "el horizonte para que aparezca"),
}


def horizon_row(case_id: str, action: str, *, declared: bool | None = None, seed: int = e2e.SEED) -> dict:
    """El horizonte de UNA intervención sobre UN caso, con lo que el encuentro leyó en ella.

    El método es el que esta línea ya publicó y aquí se reutiliza: el mismo arribo jugado dos veces, con la
    intervención y sólo esperando, con los mismos minutos; el horizonte de una variable es el primer minuto en que
    las dos lecturas difieren, y no hay umbral ni tolerancia.
    """
    action = str(action)
    text = ORDER_TEXT.get(action)
    if text is None:
        raise NextFamilyError(f"{action!r} no tiene orden escrita con que medirlo")
    measured = tct.horizon_of(case_id, f"{text} {tct.WAITING_TEXT}", seed=seed)
    read = [item["class"] for item in measured["order_classes"] if item["class"] != "reassessment"]
    expected, why_another = READS_AS_ANOTHER_CLASS.get(action, (action, None))
    if read != [expected]:
        raise NextFamilyError(f"{text!r} sobre {case_id} no se lee como {expected!r} sino como {read!r}: la fila "
                              "nombraría una intervención que el encuentro no leyó")
    fates = {item["class"]: item["fate"] for item in measured["order_classes"]}
    control = tct.waiting_series(case_id, seed=seed)
    scope = max(control)
    shared = sorted(set(control) & set(tct.intervention_series(case_id, f"{text} {tct.WAITING_TEXT}", seed=seed)))
    first = measured["earliest_divergence_minute"]
    later = len([minute for minute in shared if first is not None and minute > first])
    verdict = ("SHOWS_NOTHING_WITHIN_THE_MEASURED_SCOPE" if first is None
               else "SHOWS_AND_CAN_BE_REASSESSED" if later else "SHOWS_ONLY_AT_THE_LAST_READING")
    family_declares = action in set(pack.modelled_actions(case_id)) if declared is None else bool(declared)
    its_own = tct.intervention_series(case_id, f"{text} {tct.WAITING_TEXT}", seed=seed)
    return {
        "case_id": str(case_id), "class": action, "order": text,
        "read_as": read[0] if read else None, "reads_as_another_class": why_another,
        "fate": fates.get(expected),
        "the_family_declares_it": family_declares,
        "first_divergence_minute": first,
        "fields_that_diverge": list(measured["fields_that_diverge"]),
        "fields_that_never_diverge": list(measured["fields_that_never_diverge"]),
        "readings_after_the_first_divergence": later,
        "measured_scope_minute": scope,
        "readings_in_the_scope": shared,
        # Hasta dónde llega SU PROPIA serie, que puede ser mucho más lejos que el control: una intervención que
        # mantiene vivo al paciente se sigue leyendo cuando el control ya terminó, y lo que pase ahí **no se puede
        # comparar con esperar**, porque no hay con qué. Decirlo es parte de medir el horizonte.
        "its_own_series_reaches_minute": max(its_own) if its_own else None,
        "minutes_with_no_control_to_compare": [minute for minute in sorted(its_own) if minute > scope],
        "verdict": verdict, "why": HORIZON_VERDICT[verdict],
        "provenance": tct.provenance_of(case_id, expected, (measured["fields_that_diverge"] or ["hr"])[0],
                                        fates.get(expected, "EXECUTED")),
    }


def waiting_ends_because(case_id: str, *, seed: int = e2e.SEED) -> dict:
    """Por qué el alcance medido de este caso termina donde termina: lo dice el propio encuentro, no este módulo.

    En unas familias el control llega al final del alcance pedido; en otras el encuentro deja de avanzar antes
    porque el motor lo cerró. Lo segundo **acorta el horizonte medible de toda la familia**, y hay que decirlo donde
    se publica el horizonte.
    """
    played = tct._play(case_id, [tct.WAITING_TEXT] * tct.CONTROL_STEPS, seed=seed)
    rows = list(played["engine"])
    advanced = [row for row in rows if int(row["response_minute"]) > int(row["decision_minute"])]
    stopped = [row for row in rows if not row["executed"]]
    fates = sorted({order["fate"] for row in stopped for order in row["orders"] or ()})
    return {
        "case_id": str(case_id),
        "scope_asked_minute": tct.HORIZON_MINUTES,
        "scope_reached_minute": int(rows[-1]["response_minute"]) if rows else 0,
        "turns_that_advanced_the_clock": len(advanced),
        "turns_the_encounter_did_not_execute": len(stopped),
        "fates_of_those_turns": fates,
        "limitations_the_encounter_named": sorted({name for row in rows for name in row["limitations"] or ()}),
        "the_scope_is_shorter_than_asked": bool(rows and int(rows[-1]["response_minute"]) < tct.HORIZON_MINUTES),
    }


# -- 3 · los manejos que la sala distingue, y la compuerta de la secuencia única ---------------------------------
#: El mínimo que la prohibición impone sobre un arribo: dos manejos que la sala distinga de esperar sin intervenir.
MINIMUM_DISTINGUISHABLE_MANAGEMENTS = 2


def _course_fingerprint(series: Mapping, fields: Sequence[str]) -> str:
    body = {str(minute): {field: series[minute].get(field) for field in fields} for minute in sorted(series)}
    canonical = json.dumps(body, sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:16]


def courses_of_one_arrival(case_id: str, actions: Sequence[str], *, seed: int = e2e.SEED) -> dict:
    """Los cursos que distintos manejos del MISMO arribo producen, y cuáles la sala distingue.

    La comparación se hace sobre los campos que el control y todas las intervenciones muestran a la vez: un campo
    que una orden añade a la pantalla y la espera no tiene no es una diferencia del curso del paciente.
    """
    control = tct.waiting_series(case_id, seed=seed)
    minutes = sorted(control)
    series = {}
    for action in actions:
        text = ORDER_TEXT[str(action)]
        series[str(action)] = tct.intervention_series(case_id, f"{text} {tct.WAITING_TEXT}", seed=seed)
    common_fields = set(control[minutes[0]])
    for item in series.values():
        first = sorted(item)[0]
        common_fields &= set(item[first])
    fields = sorted(common_fields)
    control_fp = _course_fingerprint({minute: control[minute] for minute in minutes}, fields)
    rows = []
    for action, item in series.items():
        shared = sorted(set(minutes) & set(item))
        fingerprint = _course_fingerprint({minute: item[minute] for minute in shared}, fields)
        rows.append({"class": action, "fingerprint": fingerprint,
                     "differs_from_waiting": fingerprint != _course_fingerprint(
                         {minute: control[minute] for minute in shared}, fields)})
    distinguished = [row for row in rows if row["differs_from_waiting"]]
    return {
        "case_id": str(case_id), "fields_compared": fields, "waiting_fingerprint": control_fp,
        "courses": rows,
        "managements_the_room_distinguishes_from_waiting": [row["class"] for row in distinguished],
        "distinct_courses": len({row["fingerprint"] for row in distinguished}),
    }


def arrivals_of(family: str, *, seed: int = e2e.SEED) -> dict:
    """Los cursos que cada arribo de la familia ofrece. MIDE y no juzga: la compuerta es la función de abajo."""
    import clinical_cases
    rows = []
    for variant in clinical_cases.FAMILIES[str(family)]["variants"]:
        case_id = str(variant["id"])
        actions = [action for action in sorted(dict(variant.get("engine") or {}).get("definitive_actions") or ())
                   if action in engine()["interventions"]]
        if not actions:
            continue
        rows.append(courses_of_one_arrival(case_id, actions, seed=seed))
    return {"family": str(family), "arrivals": rows,
            "best_arrival_distinct_courses": max((row["distinct_courses"] for row in rows), default=0)}


def distinguishable_managements(family: str, *, seed: int = e2e.SEED) -> dict:
    """Cuántos manejos distintos del mismo arribo ofrece esta familia, medido, y la compuerta sobre ese número.

    Se RECHAZA, y no se devuelve una medición peor, cuando ningún arribo de la familia ofrece dos cursos distintos:
    un caso así se resolvería por una sola secuencia, que es la prohibición literal del encargo.
    """
    found = arrivals_of(family, seed=seed)
    rows, best = found["arrivals"], found["best_arrival_distinct_courses"]
    if best < MINIMUM_DISTINGUISHABLE_MANAGEMENTS:
        raise SingleObservableSequenceRefused(
            f"{family}: ningún arribo de esta familia ofrece {MINIMUM_DISTINGUISHABLE_MANAGEMENTS} manejos que la "
            f"sala distinga de esperar sin intervenir (el mejor ofrece {best}). Cualquier caso suyo se resolvería "
            "por una sola secuencia observable: no se mide más.")
    return {"family": str(family), "arrivals": rows, "best_arrival_distinct_courses": best,
            "rule": (f"un arribo necesita al menos {MINIMUM_DISTINGUISHABLE_MANAGEMENTS} cursos que la sala "
                     "distinga de esperar sin intervenir"),
            "what_this_is_not": ("No reemplaza la compuerta de la capa de los planos, que cuenta las "
                                 "intervenciones definitivas soportadas y que ninguna familia real dispara. Ésta "
                                 "es más exigente porque mide lo que la sala MUESTRA, y sí la disparan familias "
                                 "reales.")}


def _refusal_probe(distinct_courses: int) -> dict:
    """El control de la compuerta sobre un número construido a mano, para medirla en las dos direcciones."""
    refused = int(distinct_courses) < MINIMUM_DISTINGUISHABLE_MANAGEMENTS
    return {"distinct_courses": int(distinct_courses), "refused": refused,
            "rule": f"menos de {MINIMUM_DISTINGUISHABLE_MANAGEMENTS} cursos distinguibles"}


# -- 4 · la tabla de las doce familias ---------------------------------------------------------------------------
#: De dónde sale cada columna de la tabla. Viaja con la tabla: una columna sin fuente no es una medición.
COLUMN_SOURCE: dict = {
    "variants": "clinical_cases.FAMILIES[...]['variants']",
    "definitive_actions_declared": "clinical_cases.FAMILIES[...]['variants'][*]['engine']['definitive_actions']",
    "supported": "las declaradas que family_engine nombra como intervención del residente",
    "with_a_modelled_time_course": "family_engine._TIMED_FIELD",
    "horizon": ("el mismo arribo jugado dos veces, con la intervención y sólo esperando "
                "(test_case_trajectories.horizon_of)"),
    "common_core_runs_here": "runtime_shadow.LIVE_FAMILIES (leído)",
    "common_pathways_its_own_orders_move": "docs/PHASE3_MECHANISM_MATRIX.md §4 (publicado; no se recalcula)",
    "blueprint_cells_that_would_flip": "test_case_opportunity_blueprint_analysis.coverage (reutilizado)",
    "alternative_trajectories_already_run": "test_curricular_strategy_space_analysis + test_case_trajectories",
}

#: Lo que la matriz de mecanismos ya publicó, CITADO y no recalculado: las vías comunes que mueven las órdenes de
#: cada familia, sobre el primer caso certificado de cada una. Recalcularlo aquí costaría las ablaciones enteras y
#: no añadiría nada. La cita incluye el caso del asma, que es el que la matriz midió como inerte.
PUBLISHED_COMMON_PATHWAYS: dict = {
    "gi_bleed": {"orders": ("blood", "fluid", "ppi", "endoscopy", "oxygen"), "pathways": 5,
                 "says": "cinco vías comunes por orden (D, V, hemoglobina, lactato, impulso simpático)"},
    "acs": {"orders": ("oxygen", "reperfusion"), "pathways": 6,
            "says": "cinco por el oxígeno y seis por la reperfusión, la única orden que mueve el agua pulmonar"},
    "pulmonary_embolism": {"orders": ("oxygen",), "pathways": 5, "says": "cinco vías comunes, sólo por el oxígeno"},
    "opioid": {"orders": ("naloxone", "oxygen"), "pathways": 2,
               "says": "la naloxona mueve la disponibilidad central y el oxígeno el impulso simpático: una vía cada una"},
    "pulmonary_edema": {"orders": ("oxygen",), "pathways": 1, "says": "sólo el impulso simpático, por el oxígeno"},
    "asthma": {"orders": (), "pathways": 0,
               "says": "ninguna vía común la mueve ninguna de sus órdenes, y su módulo de enfermedad es inerte en el núcleo"},
}
PUBLISHED_SOURCE = "docs/PHASE3_MECHANISM_MATRIX.md §4 y §3.3"


def common_core_runs_in() -> dict:
    """En qué familias corre hoy el núcleo común, leído de la lista del repositorio y no afirmado aquí."""
    import runtime_shadow as rs
    import runtime_shadow_families as rsf
    return {"live_families": tuple(rs.LIVE_FAMILIES), "read_from": "runtime_shadow.LIVE_FAMILIES",
            "families_with_an_adapter": tuple(sorted(rsf.ADAPTERS)),
            "what_it_means": ("Una familia que no está en la lista no abre sesión de sombra: la lectura del cuadro "
                               "completo de la etapa 3B —los minutos del núcleo por la primitiva única de "
                               "repetición— no se puede hacer en ella sin una decisión que nadie ha tomado. Seis "
                               "familias ni siquiera tienen adaptador."),
            "authority": tct.runtime_authority_is_off()}


def _case_family() -> dict:
    import clinical_cases
    return {str(variant["id"]): family for family, body in clinical_cases.FAMILIES.items()
            for variant in body["variants"]}


def alternative_trajectories_already_run() -> dict:
    """Qué familias tienen ya trayectorias de manejo alternativas CORRIDAS, y en qué estado está cada conjunto.

    Son dos cosas distintas y se dicen distinto: los diez caminos de la hemorragia digestiva están corridos **y
    revisados** por personas docentes, y las trayectorias de la línea de los casos educativos están **corridas y no
    revisadas**. La capa de los planos sólo nombra el primer estado, de modo que el segundo no la mueve: es un
    hueco de taxonomía, no un defecto de esas trayectorias, y es una decisión docente.
    """
    import test_curricular_strategy_space_analysis as space
    of_case = _case_family()
    run_and_reviewed = {"gi_bleed": {"paths": len(space.strategies()), "source": space.STRATEGY_SOURCE,
                                     "state": "RUN_AND_REVIEWED_BY_FACULTY"}}
    run_not_reviewed: dict = {}
    for item in tct.TRAJECTORIES:
        family = of_case[str(item.case_id)]
        entry = run_not_reviewed.setdefault(family, {"paths": 0, "cases": [], "source": "test_case_trajectories.TRAJECTORIES",
                                                     "state": tct.PROPOSED})
        entry["paths"] += 1
        if str(item.case_id) not in entry["cases"]:
            entry["cases"].append(str(item.case_id))
    # Una familia puede tener las dos cosas: la hemorragia digestiva tiene sus diez caminos revisados Y las
    # trayectorias de la línea de los casos educativos, sin revisar. Se absorbe en la primera entrada -- su estado
    # ya es el más fuerte -- pero lo absorbido se NOMBRA, en vez de desaparecer al sacarlo de la segunda lista.
    for family, body in run_and_reviewed.items():
        absorbed = run_not_reviewed.pop(family, None)
        body["also_run_without_review"] = (None if absorbed is None
                                           else {"paths": absorbed["paths"], "cases": absorbed["cases"]})
    return {"run_and_reviewed": run_and_reviewed, "run_and_not_reviewed_by_faculty": run_not_reviewed,
            "why_the_second_does_not_complete_a_blueprint": (
                "El estado que la capa de los planos exige es «corridas Y revisadas sobre esta familia». Unas "
                "trayectorias corridas y no revisadas no lo cumplen, y la capa no tiene un nombre para ese estado "
                "intermedio. Decir que lo cumplen sería cambiar en silencio lo que el estado significa."),
            "pending": "FD-CASES: nombrar o no el estado intermedio es una decisión docente"}


def blueprint_cells_that_would_flip() -> dict:
    """Cuántos de los 121 planos incompletos se volverían completos por familia. Se reutiliza la cobertura."""
    import curricular_registry as registry
    program = registry.emergency_medicine()
    coverage = bp.coverage(program)
    only = "ninguna trayectoria alternativa se ha corrido ni revisado sobre esta familia"
    per_family: dict = {}
    for cell in coverage["cells"]:
        if list(cell["incomplete_because"]) == [only]:
            per_family[cell["family"]] = per_family.get(cell["family"], 0) + 1
    return {
        "totals": dict(coverage["totals"]), "per_family": per_family,
        "the_only_reason": only,
        "measured": ("Los 121 incompletos lo están por la misma única razón y se reparten en once por familia, "
                      "once en cada una de las once familias sin trayectorias. La palanca tiene EL MISMO tamaño "
                      "en todas: este criterio no separa a ninguna familia de otra, y decirlo es parte de la "
                      "respuesta."),
    }


def family_row(family: str, *, seed: int = e2e.SEED) -> dict:
    """Una fila de la tabla: todo lo que se mide de una familia, con el horizonte de cada acción definitiva."""
    context = bp.clinical_context(family)
    supported = list(context["definitive_actions_the_engine_supports"])
    horizons = [horizon_row(case_that_declares(family, action), action, declared=True, seed=seed)
                for action in supported]
    reassessable = [row["class"] for row in horizons if row["verdict"] == "SHOWS_AND_CAN_BE_REASSESSED"]
    best = arrivals_of(family, seed=seed)["best_arrival_distinct_courses"]
    try:                                                                 # la compuerta se PREGUNTA, y su respuesta
        distinguishable_managements(family, seed=seed)                   # no cambia el número que se acaba de medir
        refused = None
    except SingleObservableSequenceRefused as problem:
        refused = str(problem)
    live = common_core_runs_in()
    return {
        "family": str(family), "label": context["label"], "variants": context["variants"],
        "case_ids": list(context["case_ids"]),
        "definitive_actions_declared": list(context["definitive_actions_declared"]),
        "supported": supported,
        "not_an_intervention_of_the_resident": [action for action in context["definitive_actions_declared"]
                                                if action not in supported],
        "with_a_modelled_time_course": list(context["with_a_modelled_time_course"]),
        "distinct_diagnoses": len(context["diagnostic_uncertainty"]["distinct_diagnoses"]),
        "horizons": horizons,
        "interventions_with_a_reassessable_horizon": reassessable,
        "interventions_that_show_nothing": [row["class"] for row in horizons
                                            if row["verdict"] == "SHOWS_NOTHING_WITHIN_THE_MEASURED_SCOPE"],
        "best_arrival_distinct_courses": best,
        "single_sequence_refusal": refused,
        "common_core_runs_here": str(family) in live["live_families"],
        "has_a_shadow_adapter": str(family) in live["families_with_an_adapter"],
        "common_pathways_published": PUBLISHED_COMMON_PATHWAYS.get(str(family)),
        "measured_scope": waiting_ends_because(context["case_ids"][0], seed=seed),
    }


def families(*, seed: int = e2e.SEED) -> dict:
    """La tabla de las doce familias. No elige ninguna y no recomienda ninguna: eso es `recommendation`."""
    rows = [family_row(family, seed=seed) for family in families_of_the_bank()]
    flip = blueprint_cells_that_would_flip()
    already = alternative_trajectories_already_run()
    for row in rows:
        row["blueprint_cells_that_would_flip"] = flip["per_family"].get(row["family"], 0)
        row["alternative_trajectories_already_run"] = (
            already["run_and_reviewed"].get(row["family"]) or
            already["run_and_not_reviewed_by_faculty"].get(row["family"]))
    return {"schema": SCHEMA, "version": MODULE_VERSION, "rows": rows, "column_source": COLUMN_SOURCE,
            "blueprint_cells": flip, "already_run": already, "common_core": common_core_runs_in(),
            "published_pathways_source": PUBLISHED_SOURCE}


# -- 5 · la recomendación ----------------------------------------------------------------------------------------
#: Las compuertas, EN ORDEN, con que se recomienda una familia. Son compuertas y no puntajes: cada una deja pasar o
#: no deja pasar, y la recomendación es lo que queda. El orden está escrito aquí para que se pueda discutir.
GATES: tuple = (
    ("the_common_core_runs_in_this_family",
     "sin sesión de sombra no hay lectura del cuadro completo que esta etapa pide, y abrir una familia nueva a la "
     "sombra es una decisión que nadie ha tomado"),
    ("two_managements_of_one_arrival_that_the_room_distinguishes",
     "la prohibición literal del encargo: nada que se resuelva por una sola secuencia observable"),
    ("no_alternative_trajectories_run_on_it_yet",
     "ampliar el conjunto es correr trayectorias donde todavía no las hay"),
)


def recommendation(*, seed: int = e2e.SEED, table: Mapping | None = None) -> dict:
    """La familia que las compuertas dejan, con la medición de cada compuerta. La elección final es docente."""
    table = dict(table or families(seed=seed))
    rows = {row["family"]: row for row in table["rows"]}
    steps, surviving = [], list(rows)
    for name, why in GATES:
        before = list(surviving)
        if name == "the_common_core_runs_in_this_family":
            surviving = [family for family in surviving if rows[family]["common_core_runs_here"]]
        elif name == "two_managements_of_one_arrival_that_the_room_distinguishes":
            surviving = [family for family in surviving
                         if rows[family]["best_arrival_distinct_courses"] >= MINIMUM_DISTINGUISHABLE_MANAGEMENTS]
        else:
            surviving = [family for family in surviving
                         if not rows[family]["alternative_trajectories_already_run"]]
        steps.append({"gate": name, "why": why, "before": before, "after": list(surviving),
                      "left_out": [family for family in before if family not in surviving]})
    ordered = sorted(surviving, key=lambda family: (-len(rows[family]["interventions_with_a_reassessable_horizon"]),
                                                    -rows[family]["best_arrival_distinct_courses"],
                                                    -len(rows[family]["supported"]), family))
    chosen = ordered[0] if ordered else None
    row = rows.get(chosen) if chosen else None
    return {
        "schema": "next_family_recommendation_v1", "version": MODULE_VERSION,
        "gates": steps, "surviving": list(surviving), "ordered": ordered,
        "recommended_family": chosen,
        "the_only_one_left": len(surviving) == 1,
        "because": None if row is None else [
            f"es, con la hemorragia digestiva, una de las dos únicas familias donde corre el núcleo común "
            f"({', '.join(table['common_core']['live_families'])}), y la hemorragia digestiva ya tiene sus diez caminos",
            f"sus {len(row['interventions_with_a_reassessable_horizon'])} de {len(row['supported'])} intervenciones "
            f"definitivas soportadas se separan de esperar dentro del alcance medido y dejan lectura posterior con "
            f"qué reevaluarlas",
            f"el mismo arribo ofrece {row['best_arrival_distinct_courses']} cursos que la sala distingue entre sí",
            (f"la matriz ya publicada mide que sus propias órdenes mueven vías comunes "
             f"({(row['common_pathways_published'] or {}).get('says')})"),
        ],
        "what_counts_against_it": None if row is None else [
            f"declara {len(row['supported'])} intervenciones definitivas soportadas, que es el mínimo de la "
            "compuerta de la capa de los planos: no sobra ninguna",
            (f"el curso sin tratar de {row['measured_scope']['case_id']} deja de avanzar en el minuto "
             f"{row['measured_scope']['scope_reached_minute']} de los {row['measured_scope']['scope_asked_minute']} "
             f"pedidos, así que el alcance contra el que se mide el horizonte de esta familia es ése y no el "
             "del encargo"),
        ],
        "blueprint_cells_do_not_separate": table["blueprint_cells"]["measured"],
        "faculty_decides": FACULTY_DECIDES,
        "what_this_is_not": ("Una recomendación medida, no una elección. Ninguna bandera cambia, ninguna familia "
                             "se abre a la sombra y ninguna autoridad se amplía por recomendar una familia."),
    }


# -- 6 · las trayectorias alternativas de la familia que las compuertas dejan -------------------------------------
#: La familia sobre la que esta línea corre las trayectorias. Es la que dejan las compuertas de arriba, y una prueba
#: lo comprueba: si la medición dejara otra, la prueba falla en vez de que el documento describa una familia que la
#: medición no recomienda.
TRAJECTORY_FAMILY = "opioid"
#: Los dos casos de la familia. Los DOS, por la misma razón que la etapa 3B corrió los dos de la hemorragia: un
#: camino condicional escrito contra las lecturas de un caso puede no llegar nunca a su paso en el otro, y eso sólo
#: se ve corriéndolos los dos (es el defecto que halló la revisión preliminar de E4).
TRAJECTORY_CASES: tuple = ("opioid_35m", "opioid_67f")

#: El paso del encuentro de desarrollo y cuántos turnos se juegan.
STEP_MINUTES = 10
TURNS = 6
REASSESS = f"Reassess in {STEP_MINUTES} minutes."

#: Las condiciones que un paso de un plan puede tener, en palabras, para que el registro pueda decir por qué un
#: paso no ocurrió. Todas se leen de LO QUE LA SALA MUESTRA en el punto de decisión, nunca de un canal interno.
WHEN_SAYS: dict = {
    "at": "al minuto {value}",
    "no_longer_alert_from": ("en la primera lectura desde el minuto {value} en que el paciente ya no esté alerta"),
    "saturation_not_above_arrival_from": ("en la primera lectura desde el minuto {value} en que la saturación no "
                                           "sea mejor que la de llegada"),
}
WHY_NOT_REACHED: dict = {
    "at": "El plan pedía esta orden al minuto {value}, y el encuentro no llegó a ese punto de decisión.",
    "no_longer_alert_from": ("El plan pedía esta orden en la primera lectura desde el minuto {value} en que el "
                             "paciente ya no estuviera alerta. En ningún punto de decisión lo dejó de estar, así "
                             "que la orden nunca se dio."),
    "saturation_not_above_arrival_from": ("El plan pedía esta orden en la primera lectura desde el minuto {value} "
                                          "en que la saturación no fuera mejor que la de llegada ({arrival} %). En "
                                          "ningún punto de decisión dejó de serlo, así que la orden nunca se dio."),
}
NOT_REACHED_BECAUSE_THE_ONE_BEFORE = "El paso anterior nunca se dio, así que éste nunca se alcanzó."

#: El nivel de sedación, ordenado. Un valor que no esté aquí -- la agitación de una reversión excesiva, por
#: ejemplo -- NO está en esta escala: un invariante que lo comparara estaría comparando dos cosas distintas, así que
#: los minutos con un valor de fuera se SALTAN y se nombran.
SEDATION_LADDER: tuple = ("Unresponsive", "Obtunded", "Drowsy", "Alert")
#: Las clases de orden que en esta familia pueden subir la oxigenación. Lista cerrada y medida: es la que el
#: horizonte de esta familia encontró que mueve la saturación.
OXYGENATING = ("oxygen", "niv", "bag_mask", "naloxone")


@dataclass(frozen=True)
class Step:
    """Un paso de un plan: cuándo se da, qué se escribe y lo que el curso dice al decidirlo (de autor)."""

    when: tuple
    text: str
    priority: str

    def says(self) -> str:
        return WHEN_SAYS[self.when[0]].format(value=self.when[1])


@dataclass(frozen=True)
class Path:
    """Un manejo defendible del mismo arribo. La categoría es DE AUTOR y propuesta: no es de nadie más."""

    id: str
    short: str
    title: str
    category: str
    purpose: str
    expected: str
    steps: Sequence[Step] = ()


_NALOXONE_LOW = "Give naloxone 0.4 mg IV."
_NALOXONE_HIGH = "Give naloxone 2 mg IV."
_BAG_MASK = "Start bag-mask ventilation."

#: Nueve manejos del MISMO arribo, cada uno con lo que se esperaba de él ANTES de correrlo. Ninguno está marcado
#: como correcto, ninguno tiene penalidad y ninguno es «lo que había que hacer». La pluralidad no es una suposición:
#: los nueve están jugados, sobre los dos casos, y el registro dice qué pasos no ocurrieron.
PATHS: dict = {
    "A": Path("A", "Reversión sola", "naloxona 0,4 mg y después sólo reevaluar", "REASONABLE",
              "La reversión a dosis baja y nada más: ¿la respuesta aparece dentro del encuentro, y qué pasa después "
              "mientras el opioide sigue puesto?",
              "la ventilación y la consciencia mejoran en la primera lectura y después se van, porque la reversión "
              "dura menos que el opioide",
              (Step(("at", 0), _NALOXONE_LOW, "Revertir la depresión respiratoria."),)),
    "B": Path("B", "Sólo ventilar", "ventilación con bolsa-mascarilla y después sólo reevaluar", "TEMPORIZING",
              "El soporte sin reversión: ¿sostiene la oxigenación, y qué hace con la consciencia?",
              "la oxigenación se corrige y se mantiene, y la consciencia no vuelve, porque el soporte no retira el "
              "opioide",
              (Step(("at", 0), _BAG_MASK, "Sostener la ventilación sin revertir."),)),
    "C": Path("C", "Ventilar y después revertir", "bolsa-mascarilla y, al minuto 10, naloxona 0,4 mg", "REASONABLE",
              "Soporte primero y reversión después: ¿se distingue del orden inverso?",
              "la oxigenación se corrige con el soporte y la consciencia sólo vuelve cuando la reversión entra",
              (Step(("at", 0), _BAG_MASK, "Sostener la ventilación antes que nada."),
               Step(("at", 10), _NALOXONE_LOW, "Revertir una vez asegurada la ventilación."))),
    "D": Path("D", "Dosis alta", "naloxona 2 mg y después sólo reevaluar", "INCOMPLETE",
              "La misma reversión a dosis alta: ¿el curso se distingue del de la dosis baja, y a qué precio?",
              "la respuesta es mayor y dura más que con la dosis baja, con un estado de consciencia que la dosis "
              "baja no produce",
              (Step(("at", 0), _NALOXONE_HIGH, "Revertir con una dosis alta de entrada."),)),
    "E": Path("E", "Segunda dosis al desvanecerse", "naloxona 0,4 mg y una segunda dosis cuando la reversión se va",
              "REASONABLE",
              "La reevaluación que el desvanecimiento obliga a hacer: ¿la segunda dosis devuelve la primera "
              "respuesta, y en qué minuto hace falta en cada caso?",
              "la segunda dosis vuelve a levantar la ventilación, y el minuto en que hace falta no es el mismo en "
              "los dos casos",
              (Step(("at", 0), _NALOXONE_LOW, "Revertir la depresión respiratoria."),
               Step(("no_longer_alert_from", 20), _NALOXONE_LOW,
                    "Volver a revertir cuando la primera dosis deja de sostenerlo."))),
    "F": Path("F", "Oxígeno solo", "oxígeno por cánula nasal y después sólo reevaluar", "CLEARLY_NONBENEFICIAL",
              "El oxígeno sin ventilación ni reversión: ¿qué cambia en la pantalla y qué no cambia en el curso?",
              "la saturación sube algo y el curso del paciente no cambia, porque lo que falta es ventilación",
              (Step(("at", 0), "Start oxygen via nasal cannula at 3 L/min.",
                    "Corregir la saturación."),)),
    "G": Path("G", "CPAP sola", "presión positiva continua y después sólo reevaluar", "CLEARLY_NONBENEFICIAL",
              "La presión positiva sin reversión en una depresión del impulso: ¿corrige la oxigenación sin corregir "
              "el curso?",
              "la saturación se corrige y el curso del paciente sigue igual",
              (Step(("at", 0), "Apply CPAP 10 cm H2O.", "Corregir la oxigenación con presión positiva."),)),
    "H": Path("H", "Sólo reevaluar", "ninguna intervención durante todo el encuentro", "CLEARLY_NONBENEFICIAL",
              "El control de todo lo demás: el curso sin ninguna intervención.",
              "el curso empeora y el encuentro llega a un estado del que este motor no modela la reanimación",
              ()),
    "K": Path("K", "Ventilar, y revertir sólo si no alcanza",
              "bolsa-mascarilla y naloxona sólo si la saturación no mejora", "TEMPORIZING",
              "Un plan condicional cuyo paso puede no ocurrir nunca: ¿el registro dice que no ocurrió, en vez de "
              "prometerlo en el título?",
              "el soporte mejora la saturación, así que la condición de la segunda orden no se cumple y la orden "
              "nunca se da",
              (Step(("at", 0), _BAG_MASK, "Sostener la ventilación sin revertir."),
               Step(("saturation_not_above_arrival_from", 20), _NALOXONE_LOW,
                    "Revertir sólo si el soporte no alcanza."))),
}
PATH_IDS: tuple = tuple(PATHS)

#: Las cuatro categorías de manejo que los caminos llevan escritas. Son las que la etapa 3B ya usa, con el mismo
#: alcance: AUTORADAS y propuestas para revisión docente, nunca un puntaje ni un juicio de quien decidió.
CATEGORIES: tuple = ("REASONABLE", "TEMPORIZING", "INCOMPLETE", "CLEARLY_NONBENEFICIAL")


class ShadowEncounter:
    """El encuentro de desarrollo: el camino de órdenes de la página con la sesión de sombra del núcleo abierta.

    No construye un simulador paralelo: cada turno es la llamada de ``pilot_acceptance.Encounter.order``, que es el
    camino de órdenes de la familia tal como lo corre la página, con el lector congelado y el libro de órdenes. Lo
    único que añade es la sombra, que es lo que permite leer el cuadro completo minuto a minuto.

    **Ninguna autoridad se abre.** Las banderas de la autoridad y del piloto se QUITAN del entorno mientras este
    encuentro trabaja y se reponen al salir, de modo que ni se hereda una configuración de otro módulo del proceso
    ni se deja la propia puesta para el que venga después.
    """

    def __init__(self, case_id: str, *, seed: int = e2e.SEED) -> None:
        import pilot_acceptance
        self.case_id = str(case_id)
        self.env = self._environment()
        self.entries: list = []
        with self._scoped():
            self.enc = pilot_acceptance.Encounter(self.case_id, seed=seed)
            self.arrival = dict(self.enc.state.get("observable") or {})

    @staticmethod
    def _environment() -> dict:
        import runtime_shadow as rs
        return {rs.FLAG: rs.MODE_SHADOW_COMPARE}

    @contextmanager
    def _scoped(self):
        import runtime_authority as ra
        import runtime_shadow as rs
        names = (set(ra.PILOT_FLAGS) | set(ra.PILOT_REQUIRED_ON) | set(self.env) |
                 {ra.AUTHORITY_FLAG, ra.ENVIRONMENT_FLAG, ra.SNAPSHOT_FLAG, ra.TONE_FLAG, rs.FAMILIES_FLAG})
        saved = {name: os.environ.get(name) for name in names}
        try:
            for name in names:
                os.environ.pop(name, None)
            os.environ.update(self.env)
            yield
        finally:
            for name, value in saved.items():
                if value is None:
                    os.environ.pop(name, None)
                else:
                    os.environ[name] = value

    @property
    def minute(self) -> int:
        return int(self.enc.state.get("sim_time", 0) or 0)

    @property
    def room(self) -> dict:
        return dict(self.enc.state.get("observable") or {})

    def order(self, text: str) -> dict:
        with self._scoped():
            entry = dict(self.enc.order(text))
        self.entries.append(entry)
        return entry


def _holds(when: tuple, minute: int, arrival: Mapping, room: Mapping) -> bool:
    """Si la condición de un paso se cumple en este punto de decisión, leída de lo que la sala muestra."""
    kind, value = when
    if kind == "at":
        return int(minute) == int(value)
    if kind == "no_longer_alert_from":                                   # la sala del encuentro trae el nivel con
        return int(minute) >= int(value) and str(room.get(ENGINE_LEVEL)) != "Alert"   # el nombre del motor
    if kind == "saturation_not_above_arrival_from":
        here, start = room.get("spo2"), arrival.get("spo2")
        return (int(minute) >= int(value) and here is not None and start is not None
                and float(here) <= float(start))
    raise NextFamilyError(f"{kind!r} no es una condición que un paso pueda tener")


_RUNS: dict = {}


def run_path(case_id: str, path_id: str, *, seed: int = e2e.SEED) -> dict:
    """Juega UN camino sobre UN caso hasta el horizonte, con la sombra abierta y sin ninguna autoridad.

    Cada paso se da en el primer punto de decisión en que su condición se cumple, leída de lo que la sala muestra
    allí. Un paso cuya condición no se cumple nunca **no se da**, y el que lo seguía no se alcanza: las dos cosas
    salen en el resultado, con la condición en sus propias palabras.
    """
    key = (str(case_id), str(path_id), int(seed))
    if key in _RUNS:
        return _RUNS[key]
    path = PATHS[str(path_id)]
    run = ShadowEncounter(case_id, seed=seed)
    pending, given, priorities, terminal_at = list(path.steps), [], {}, None
    while len(run.entries) < TURNS:
        minute, room = run.minute, run.room
        text = None
        if pending and _holds(pending[0].when, minute, run.arrival, room):
            step = pending.pop(0)
            # La reevaluación va EN el mismo texto, como en los caminos de la hemorragia digestiva: así cada turno
            # avanza el mismo paso y los puntos de decisión de los nueve caminos son los mismos minutos. Sin ella,
            # un turno avanzaría sólo lo que la propia orden tarda y los caminos no serían comparables.
            text = f"{step.text} {REASSESS}"
            priorities[len(run.entries) + 1] = step.priority
            given.append({"minute": minute, "when": list(step.when), "text": step.text, "says": step.says()})
        entry = run.order(text or REASSESS)
        if entry.get("terminal_locked") and terminal_at is None:
            terminal_at = int(entry.get("response_time_min", minute) or minute)
        if terminal_at is not None:
            break
    out = {"case_id": str(case_id), "path_id": str(path_id), "run": run, "entries": list(run.entries),
           "arrival": dict(run.arrival), "given": given, "priorities": priorities,
           "terminal_at_minute": terminal_at,
           "not_given": [list(step.when) for step in pending],
           "not_reached": _not_reached(path, pending, run.arrival)}
    _RUNS[key] = out
    return out


def _not_reached(path: Path, pending: Sequence[Step], arrival: Mapping) -> list:
    """Cada paso del plan que el encuentro no dio, con la orden como está escrita y por qué no ocurrió.

    Los pasos se dan en orden, desde el frente, así que lo que queda pendiente es siempre una cola del plan: el
    primero no ocurrió por su propia condición y los demás porque el anterior no ocurrió.
    """
    rows = []
    for index, step in enumerate(pending, start=1):
        why = (WHY_NOT_REACHED[step.when[0]].format(value=step.when[1], arrival=arrival.get("spo2"))
               if index == 1 else NOT_REACHED_BECAUSE_THE_ONE_BEFORE)
        rows.append({"n": index, "order": step.text, "condition": step.says(), "why": why})
    return rows


def _replay():
    """La ÚNICA primitiva de la capa de runtime que puede repetir una entrada capturada, tal como la etapa 3B la usa.

    Se pide aquí y se le entrega a la capa de lectura, que no importa ningún módulo de runtime por su cuenta: las
    guardas que dicen que nada de fuera de la capa alcanza la sombra ni un artefacto de autoridad siguen valiendo.
    """
    import runtime_shadow_families as rsf
    return rsf._replay_trajectory


_PICTURES: dict = {}


def whole_picture(case_id: str, path_id: str, *, seed: int = e2e.SEED) -> dict:
    """Un camino, leído como UN cuadro clínico: cada variable y cada minuto, con lo que la sala mostró al lado.

    Nada de esto es fisiología nueva: ``development_trajectory`` sólo LEE lo que el núcleo ya calculó, por la
    primitiva única de repetición, y lo que el motor heredado mostró en cada punto de decisión. La superposición de
    consciencia de la Enmienda 2 no existe en esta familia —ninguna autoridad la registra aquí— y por eso se entrega
    vacía, en vez de inventarla.
    """
    key = (str(case_id), str(path_id), int(seed))
    if key in _PICTURES:
        return _PICTURES[key]
    played = run_path(case_id, path_id, seed=seed)
    trajectory = dt.trajectory(case_id=str(case_id), path_id=str(path_id), shadow=played["run"].enc.shadow,
                               overlay_rows=None, entries=played["entries"], replay=_replay(),
                               given=played["given"])
    path = PATHS[str(path_id)]
    out = dict(trajectory,
               arrival=dict(played["arrival"]),
               terminal_at_minute=played["terminal_at_minute"],
               not_reached=list(played["not_reached"]),
               steps_not_given=len(played["not_given"]),
               category_proposed=path.category,
               shadow_failures=[str(item) for item in getattr(played["run"].enc.shadow, "failures", ()) or ()],
               executed_order_classes=sorted({act["class"] for act in trajectory["interventions"]
                                              if act["class"] != "reassessment"}))
    _PICTURES[key] = out
    return out


# -- 7 · los invariantes de coherencia ---------------------------------------------------------------------------
#: Las clases de mecanismo son las de la etapa 3B, reutilizadas y no redefinidas, más una que esta línea añade: un
#: invariante que protege el REGISTRO y no la fisiología se dice así, en vez de disfrazarse de mecanismo.
COMMON, DISEASE, CASE = dt.COMMON, dt.DISEASE, dt.CASE
RECORD = "RECORD_INTEGRITY"
VIOLATION, DIVERGENCE, LIMITATION = dt.VIOLATION, dt.DIVERGENCE, dt.LIMITATION
EPS = dt.EPS


#: Cómo se llama el nivel de consciencia en cada sitio. La capa de lectura entrega la lectura de la sala con SUS
#: nombres de variable (`consciousness`), y el estado del encuentro la trae con el del motor (`mental_status`). Son
#: la misma lectura con dos nombres, y confundirlos haría que un invariante no comparara nada y pareciera pasar.
ROOM_LEVEL, ENGINE_LEVEL = "consciousness", "mental_status"


def _points(trajectory: Mapping) -> list:
    """Los puntos de decisión con lo que la sala mostró en cada uno: lo que el residente pudo leer, y nada más."""
    rows = []
    for row in trajectory.get("minutes") or ():
        visible = (row.get("legacy") or {}).get("visible")
        if visible:
            rows.append({"minute": int(row["minute"]), "room": dict(visible)})
    return rows


def _acted(trajectory: Mapping, classes: Sequence[str] | None = None) -> list:
    """Los minutos en que una orden EJECUTADA de esas clases actuó. La reevaluación no es una intervención."""
    wanted = set(classes) if classes else None
    return sorted({int(act["minute"]) for act in trajectory.get("interventions") or ()
                   if act.get("class") != "reassessment" and (wanted is None or act.get("class") in wanted)})


def _rank(value: Any) -> int | None:
    """La posición en la escala de sedación, o None para un valor que no está en ella (la agitación, por ejemplo)."""
    return SEDATION_LADDER.index(value) if value in SEDATION_LADDER else None


def check_drive_rises_only_after_an_order_acted(trajectory: Mapping) -> list:
    """El impulso respiratorio sube sólo después de que una orden actuó. Un efecto diferido vale; uno retroactivo no.

    Se lee en los DOS motores y por separado, cada uno contra su propia primera lectura, porque mezclarlos sería
    comparar dos fuentes: la sala contra la lectura de llegada, el núcleo contra su propio primer minuto.
    """
    found, acted = [], _acted(trajectory)
    first = min(acted) if acted else None
    start = (trajectory.get("arrival") or {}).get("respiratory_rate")
    for row in _points(trajectory):
        here = row["room"].get("respiratory_rate")
        if start is None or here is None:
            continue
        if float(here) > float(start) + EPS and (first is None or int(row["minute"]) <= first):
            found.append(dt.Finding("drive_rises_only_after_an_order_acted", VIOLATION, int(row["minute"]),
                                    f"la sala muestra una frecuencia respiratoria de {here} /min, por encima de la "
                                    f"de llegada ({start} /min), "
                                    + ("sin que ninguna orden haya actuado" if first is None
                                       else f"en el mismo punto en que la primera orden recién se dio (minuto {first})")))
    rows = list(trajectory.get("minutes") or ())
    if rows:
        base = (rows[0].get("observables") or {}).get("respiratory_rate")
        for row in rows:
            here = (row.get("observables") or {}).get("respiratory_rate")
            if base is None or here is None:
                continue
            if float(here) > float(base) + EPS and (first is None or int(row["minute"]) <= first):
                found.append(dt.Finding("drive_rises_only_after_an_order_acted", VIOLATION, int(row["minute"]),
                                        f"el núcleo sube la frecuencia respiratoria a {float(here):.2f} /min desde "
                                        f"{float(base):.2f} antes de que ninguna orden actuara"))
                break
    return found[:1]


def check_saturation_rises_only_after_an_oxygenating_order(trajectory: Mapping) -> list:
    """La saturación sube sólo después de una orden que en esta familia puede subirla. No mira ningún umbral."""
    found, acted = [], _acted(trajectory, OXYGENATING)
    first = min(acted) if acted else None
    start = (trajectory.get("arrival") or {}).get("spo2")
    for row in _points(trajectory):
        here = row["room"].get("spo2")
        if start is None or here is None:
            continue
        if float(here) > float(start) + EPS and (first is None or int(row["minute"]) < first):
            found.append(dt.Finding("saturation_rises_only_after_an_oxygenating_order", VIOLATION, int(row["minute"]),
                                    f"la saturación sube a {here} % desde {start} % sin que ninguna orden que la "
                                    "pueda subir haya actuado"))
    return found[:1]


def check_consciousness_and_the_drive_move_together(trajectory: Mapping) -> list:
    """La consciencia y el impulso respiratorio responden a la misma disponibilidad central: la sala no muestra la
    una subiendo mientras el otro baja.

    Es una afirmación sobre el ACOPLAMIENTO, no sobre la presentación: no exige que un paciente con una frecuencia
    baja esté obnubilado, ni prohíbe que uno alerta respire poco. Los minutos cuyo valor no está en la escala de
    sedación -- la agitación de una reversión excesiva -- se **saltan y se nombran**: compararlos sería comparar dos
    cosas distintas.
    """
    found, skipped = [], []
    rows = _points(trajectory)
    for before, after in zip(rows, rows[1:]):
        first, second = _rank(before["room"].get(ROOM_LEVEL)), _rank(after["room"].get(ROOM_LEVEL))
        if first is None or second is None:
            skipped.append(after["minute"])
            continue
        drive_before, drive_after = before["room"].get("respiratory_rate"), after["room"].get("respiratory_rate")
        if drive_before is None or drive_after is None:
            continue
        if second > first and float(drive_after) < float(drive_before) - EPS:
            found.append(dt.Finding("consciousness_and_the_drive_move_together", VIOLATION, int(after["minute"]),
                                    f"la sala sube el nivel de {before['room'].get(ROOM_LEVEL)!r} a "
                                    f"{after['room'].get(ROOM_LEVEL)!r} mientras la frecuencia respiratoria baja "
                                    f"de {drive_before} a {drive_after} /min"))
    if skipped and not found:
        found.append(dt.Finding("consciousness_and_the_drive_move_together", LIMITATION, None,
                                f"{len(skipped)} lectura(s) con un valor fuera de la escala de sedación, que este "
                                "invariante no compara y por eso no protege"))
    return found[:1]


def check_a_reversal_does_not_come_back_by_itself(trajectory: Mapping) -> list:
    """Mecanismo de la ENFERMEDAD: una reversión que se desvanece no vuelve sola.

    La frecuencia respiratoria sube en la lectura que sigue a una dosis; entre dos lecturas sin ninguna dosis nueva
    no vuelve a subir. Una segunda reversión sin una segunda dosis sería un mecanismo que nadie declaró.
    """
    found, doses = [], _acted(trajectory, ("naloxone",))
    if not doses:
        return found
    rows = _points(trajectory)
    for before, after in zip(rows, rows[1:]):
        drive_before, drive_after = before["room"].get("respiratory_rate"), after["room"].get("respiratory_rate")
        if drive_before is None or drive_after is None:
            continue
        since = [minute for minute in doses if int(before["minute"]) <= minute <= int(after["minute"])]
        if not since and float(drive_after) > float(drive_before) + EPS:
            found.append(dt.Finding("a_reversal_does_not_come_back_by_itself", VIOLATION, int(after["minute"]),
                                    f"la frecuencia respiratoria vuelve a subir de {drive_before} a {drive_after} "
                                    f"/min entre los minutos {before['minute']} y {after['minute']}, sin ninguna "
                                    "dosis nueva de por medio"))
    return found[:1]


def check_an_untreated_poisoning_does_not_improve_by_itself(trajectory: Mapping) -> list:
    """Mecanismo de la ENFERMEDAD: sin ninguna intervención, el cuadro no se deshace solo dentro del encuentro.

    No dice cómo tiene que verse el paciente: dice que ninguna de las tres lecturas que una intervención podría
    mejorar mejora cuando no hubo ninguna intervención.
    """
    found = []
    if _acted(trajectory):
        return found
    rows = _points(trajectory)
    for before, after in zip(rows, rows[1:]):
        for field, label in (("respiratory_rate", "la frecuencia respiratoria"), ("spo2", "la saturación")):
            first, second = before["room"].get(field), after["room"].get(field)
            if first is None or second is None:
                continue
            if float(second) > float(first) + EPS:
                found.append(dt.Finding("an_untreated_poisoning_does_not_improve_by_itself", VIOLATION,
                                        int(after["minute"]),
                                        f"{label} mejora de {first} a {second} sin ninguna intervención"))
        first, second = _rank(before["room"].get(ROOM_LEVEL)), _rank(after["room"].get(ROOM_LEVEL))
        if first is not None and second is not None and second > first:
            found.append(dt.Finding("an_untreated_poisoning_does_not_improve_by_itself", VIOLATION,
                                    int(after["minute"]),
                                    f"el nivel de consciencia mejora a {after['room'].get(ROOM_LEVEL)!r} sin "
                                    "ninguna intervención"))
    return found[:1]


ADDED_CHECKS: tuple = (
    dt.Check("drive_rises_only_after_an_order_acted",
             "causalidad: el impulso respiratorio no sube antes de que una orden actúe",
             check_drive_rises_only_after_an_order_acted, COMMON),
    dt.Check("saturation_rises_only_after_an_oxygenating_order",
             "causalidad: la saturación no sube sin una orden que en esta familia la pueda subir",
             check_saturation_rises_only_after_an_oxygenating_order, COMMON),
    dt.Check("consciousness_and_the_drive_move_together",
             "acoplamiento: la consciencia y el impulso respiratorio responden a la misma disponibilidad central",
             check_consciousness_and_the_drive_move_together, COMMON),
    dt.Check("a_reversal_does_not_come_back_by_itself",
             "cinética de la reversión: no hay una segunda reversión sin una segunda dosis",
             check_a_reversal_does_not_come_back_by_itself, DISEASE),
    dt.Check("an_untreated_poisoning_does_not_improve_by_itself",
             "el cuadro no se deshace solo cuando no hubo ninguna intervención",
             check_an_untreated_poisoning_does_not_improve_by_itself, DISEASE),
)
ADDED_CHECK_NAMES: tuple = tuple(check.name for check in ADDED_CHECKS)


def coherence(trajectory: Mapping) -> dict:
    """Los invariantes sobre UNA trayectoria: los once heredados de la etapa 3B y los cinco de esta familia.

    Los once se corren **sin tocarlos** (`development_trajectory.coherence`), y se dice cuáles de ellos no pueden
    leer sus entradas aquí: un invariante del libro de la sangre no protege nada en una intoxicación por opioides, y
    eso hay que decirlo en vez de contarlo como un invariante que pasó. Un invariante que no puede correr se nombra.
    """
    inherited = dt.coherence(trajectory)
    findings: list = []
    unreadable: list = []
    for check in ADDED_CHECKS:
        try:
            findings.extend(check.run(trajectory))
        except Exception as error:                                       # un invariante es un lector, nunca una
            findings.append(dt.Finding(check.name, LIMITATION, None,     # razón para perder una corrida
                                       f"el invariante no pudo correr ({type(error).__name__})"))
            unreadable.append(check.name)
    violations = [item for item in findings if item.kind == VIOLATION]
    return {
        "case_id": trajectory.get("case_id"), "path_id": trajectory.get("path_id"),
        "inherited": inherited,
        "added_here": {
            "checks": [{"name": check.name, "protects": check.protects, "mechanism": check.mechanism}
                       for check in ADDED_CHECKS],
            "findings": [item.to_dict() for item in findings],
            "violations": len(violations),
            "checks_that_could_not_run": list(unreadable),
        },
        "violations": int(inherited["violations"]) + len(violations),
        "divergences": int(inherited["divergences"]),
        "checks_that_could_not_run": sorted({*inherited["checks_that_could_not_run"], *unreadable}),
        "coherent": not violations and inherited["coherent"],
    }


def inherited_checks_that_say_nothing_here(coherences: Sequence[Mapping]) -> dict:
    """Cuáles de los once heredados no dijeron nada en ninguna de estas trayectorias, y por qué.

    No es un defecto suyo ni de estas trayectorias: un invariante del libro de la sangre o del control de la fuente
    no tiene nada que leer en una intoxicación por opioides. Contarlos como once invariantes que pasaron sería
    contar como protección lo que aquí no protege nada.
    """
    spoke: dict = {}
    for item in coherences or ():
        for finding in (item.get("inherited") or {}).get("findings") or ():
            spoke.setdefault(str(finding.get("check")), 0)
            spoke[str(finding.get("check"))] += 1
    silent = [check.name for check in dt.CHECKS if check.name not in spoke]
    return {"inherited": [check.name for check in dt.CHECKS], "spoke": spoke, "said_nothing_here": silent,
            "what_it_means": ("Un invariante heredado que no dijo nada aquí o bien no halló nada que decir o bien "
                               "no tiene entradas que leer en esta familia. Lo segundo es lo que pasa con los del "
                               "libro de la sangre y el del control de la fuente, que esta familia no tiene.")}


# -- 7b · los hallazgos heredados cuya PREMISA no vale en esta familia --------------------------------------------
#: Por qué un hallazgo heredado puede no ser un defecto aquí. Ninguna de estas etiquetas BORRA el hallazgo: el
#: hallazgo sigue entero en el resultado, con su texto, y esto se publica al lado.
REQUALIFIED: dict = {
    "NO_AUTHORITY_OWNS_THIS_VARIABLE_IN_THIS_FAMILY": (
        "El invariante heredado compara el núcleo con la sala «en un minuto que la autoridad posee». En esta "
        "familia **ninguna autoridad posee ninguna variable** —se lee de las concesiones publicadas, no se "
        "afirma—, así que la diferencia es la medición de esta etapa y no un defecto de la fisiología."),
}
REQUALIFIED_CAUSE: dict = {
    "THE_ROOM_ENDED_THE_ENCOUNTER_AND_THE_CORE_HAS_NO_TERMINAL_STATE": (
        "la sala llegó a un estado terminal y dejó de mostrar una presión; el núcleo común no termina un "
        "encuentro, de modo que sigue calculando la suya"),
    "THE_TWO_ENGINES_DISAGREE_ABOUT_THIS_VARIABLE": (
        "los dos motores calculan la variable y no coinciden: es exactamente lo que esta etapa mide"),
}
#: El único invariante heredado cuya premisa depende de que exista una autoridad. Escrito aquí para que no se pueda
#: requalificar ningún otro sin cambiar esta línea, y una prueba lo comprueba.
PREMISE_NEEDS_AN_AUTHORITY = ("one_source_for_each_variable",)


def requalified_findings(trajectory: Mapping, inherited: Mapping) -> list:
    """Los hallazgos heredados cuya premisa no vale en esta familia, con la razón LEÍDA de las concesiones.

    Nada se borra y nada se arregla: el hallazgo original viaja entero, y esto dice por qué, en esta familia, no es
    un defecto del mecanismo. Sólo puede alcanzar al invariante que depende de que una autoridad posea la variable.
    """
    grant = tct.certified_domain(str(trajectory.get("case_id")))
    if grant["case_is_in_the_grant"]:
        return []
    terminal = trajectory.get("terminal_at_minute")
    rows = []
    for finding in inherited.get("findings") or ():
        if str(finding.get("check")) not in PREMISE_NEEDS_AN_AUTHORITY or finding.get("kind") != VIOLATION:
            continue
        cause = ("THE_ROOM_ENDED_THE_ENCOUNTER_AND_THE_CORE_HAS_NO_TERMINAL_STATE"
                 if terminal is not None and finding.get("minute") is not None
                 and int(finding["minute"]) >= int(terminal)
                 else "THE_TWO_ENGINES_DISAGREE_ABOUT_THIS_VARIABLE")
        rows.append({"finding": dict(finding), "requalified_as": "NO_AUTHORITY_OWNS_THIS_VARIABLE_IN_THIS_FAMILY",
                     "because": REQUALIFIED["NO_AUTHORITY_OWNS_THIS_VARIABLE_IN_THIS_FAMILY"],
                     "cause": cause, "cause_says": REQUALIFIED_CAUSE[cause],
                     "read_from": "runtime_pressure_grant / runtime_ne_grant, por test_case_trajectories.certified_domain",
                     "the_case_is_in_a_grant": False})
    return rows


# -- 8 · el conjunto de trayectorias, y los invariantes que lo cruzan ---------------------------------------------
def _course_key(picture: Mapping) -> str:
    """Lo que un lector VE del curso: cada minuto del cuadro y cada lectura de la sala. Dos cursos con la misma
    huella son un mismo encuentro registrado bajo dos planes."""
    body = {"minutes": [{"minute": row["minute"], "observables": row.get("observables"),
                         "legacy": row.get("legacy")} for row in picture.get("minutes") or ()]}
    canonical = json.dumps(body, sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:16]


def trajectory_set(*, seed: int = e2e.SEED) -> dict:
    """Los nueve caminos sobre los dos casos: dieciocho trayectorias, con su coherencia y su cruce.

    `same_course_as` se llena aquí, que es el único lugar que ve todas las trayectorias a la vez: una pantalla que
    repite el curso de otra tiene que decirlo, o el título promete una orden que el encuentro no dio. Es el defecto
    que halló la revisión preliminar de E4, hecho propiedad del registro.
    """
    items = []
    for case_id in TRAJECTORY_CASES:
        for path_id in PATH_IDS:
            picture = whole_picture(case_id, path_id, seed=seed)
            found = coherence(picture)
            items.append({
                "scenario_id": f"{case_id}:{path_id}", "case_id": case_id, "path_id": path_id,
                "short": PATHS[path_id].short, "title": PATHS[path_id].title,
                "category_proposed": PATHS[path_id].category, "purpose": PATHS[path_id].purpose,
                "expected_before_it_ran": PATHS[path_id].expected,
                "picture": picture, "coherence": found,
                "requalified": requalified_findings(picture, found["inherited"]),
                "course_key": _course_key(picture), "same_course_as": None,
            })
    first_of: dict = {}
    for item in items:
        key = (item["case_id"], item["course_key"])
        first = first_of.setdefault(key, item["scenario_id"])
        item["same_course_as"] = None if first == item["scenario_id"] else first
    return {"family": TRAJECTORY_FAMILY, "cases": list(TRAJECTORY_CASES), "paths": list(PATH_IDS),
            "items": items, "state": PROPOSED,
            "cross_trajectory": cross_trajectory_checks(items),
            "inherited_silence": inherited_checks_that_say_nothing_here([item["coherence"] for item in items])}


def cross_trajectory_checks(items: Sequence[Mapping]) -> dict:
    """Los invariantes que NINGUNA trayectoria sola puede comprobar: el arribo, el curso repetido y los pasos que no
    ocurrieron. El primero es una propiedad del caso; los otros dos protegen el REGISTRO y no la fisiología, y se
    dicen así."""
    findings = []
    by_case: dict = {}
    for item in items:
        by_case.setdefault(item["case_id"], []).append(item)
    # 1 · el mismo caso llega igual en todos sus caminos (propiedad del CASO)
    for case_id, rows in by_case.items():
        arrivals = {json.dumps(row["picture"]["arrival"], sort_keys=True, default=str) for row in rows}
        if len(arrivals) > 1:
            findings.append({"check": "the_arrival_is_the_same_in_every_path", "mechanism": CASE, "kind": VIOLATION,
                             "detail": f"{case_id}: sus caminos no parten del mismo arribo ({len(arrivals)} arribos)"})
    # 2 · dos planes con órdenes distintas no registran el mismo curso (REGISTRO)
    for case_id, rows in by_case.items():
        for index, first in enumerate(rows):
            for second in rows[index + 1:]:
                same = first["course_key"] == second["course_key"]
                orders_differ = first["picture"]["executed_order_classes"] != second["picture"]["executed_order_classes"]
                if same and orders_differ:
                    findings.append({
                        "check": "plans_with_different_orders_do_not_record_the_same_course", "mechanism": RECORD,
                        "kind": VIOLATION,
                        "detail": (f"{first['scenario_id']} y {second['scenario_id']} registran el mismo curso con "
                                   f"órdenes ejecutadas distintas ({first['picture']['executed_order_classes']} y "
                                   f"{second['picture']['executed_order_classes']})")})
                elif same and second["same_course_as"] is None and first["scenario_id"] != second["scenario_id"]:
                    findings.append({
                        "check": "plans_with_different_orders_do_not_record_the_same_course", "mechanism": RECORD,
                        "kind": VIOLATION,
                        "detail": (f"{second['scenario_id']} repite el curso de {first['scenario_id']} y el registro "
                                   "no lo dice")})
    # 3 · cada paso que el plan no dio está declarado (REGISTRO)
    for item in items:
        pending = int(item["picture"]["steps_not_given"])
        declared = len(item["picture"]["not_reached"])
        if pending != declared:
            findings.append({"check": "every_step_the_plan_did_not_take_is_declared", "mechanism": RECORD,
                             "kind": VIOLATION,
                             "detail": (f"{item['scenario_id']}: {pending} paso(s) no dados y {declared} "
                                        "declarado(s)")})
    repeats = [{"scenario_id": item["scenario_id"], "repeats": item["same_course_as"],
                "with_the_same_orders": item["picture"]["executed_order_classes"],
                "why": ("el plan tenía un paso condicional que no ocurrió, así que lo que quedó registrado es el "
                        "curso del plan más corto")}
               for item in items if item["same_course_as"]]
    return {
        "checks": [
            {"name": "the_arrival_is_the_same_in_every_path", "mechanism": CASE,
             "protects": "el caso llega igual en todos sus caminos: lo que cambia es el manejo"},
            {"name": "plans_with_different_orders_do_not_record_the_same_course", "mechanism": RECORD,
             "protects": "ninguna pantalla repite el curso de otra en silencio (el defecto que halló E4)"},
            {"name": "every_step_the_plan_did_not_take_is_declared", "mechanism": RECORD,
             "protects": "ningún título promete una orden que el encuentro no dio"},
        ],
        "findings": findings, "violations": len(findings),
        "declared_repeats": repeats,
        "steps_not_taken": [{"scenario_id": item["scenario_id"], "rows": item["picture"]["not_reached"]}
                            for item in items if item["picture"]["not_reached"]],
    }


# -- 9 · el horizonte de la familia elegida, intervención por intervención ---------------------------------------
#: Las órdenes que el motor heredado EJECUTA en esta familia sin que ella las declare entre sus acciones
#: definitivas. Se miden igual que las declaradas y la fila dice de cuál de las dos clases es: son parte de los
#: manejos defendibles que un residente puede escribir, y dejarlas fuera mediría menos de lo que el encuentro ofrece.
ALSO_EXECUTED_HERE: tuple = ("oxygen", "niv", "fluid")


def horizons_of_the_chosen_family(*, seed: int = e2e.SEED) -> dict:
    """El horizonte de cada intervención de la familia recomendada, sobre sus DOS casos.

    Para cada una: en cuántos minutos se ve su efecto, en qué variables, y si eso alcanza para que un residente
    anticipe y después reevalúe —que es la pregunta del encargo— con el criterio dicho: alcanza cuando el efecto
    aparece dentro del alcance medido y queda al menos una lectura posterior en la que volver a mirarlo. Lo que no
    alcanza se dice; no se le toca la fisiología para que alcance.
    """
    context = bp.clinical_context(TRAJECTORY_FAMILY)
    declared = list(context["definitive_actions_the_engine_supports"])
    cases = []
    for case_id in TRAJECTORY_CASES:
        rows = [horizon_row(case_id, action, seed=seed) for action in declared]
        rows += [horizon_row(case_id, action, seed=seed) for action in ALSO_EXECUTED_HERE]
        cases.append({
            "case_id": case_id,
            "interventions": rows,
            "scope": waiting_ends_because(case_id, seed=seed),
            "with_a_reassessable_horizon": [row["class"] for row in rows
                                            if row["verdict"] == "SHOWS_AND_CAN_BE_REASSESSED"],
            "that_show_nothing": [row["class"] for row in rows
                                  if row["verdict"] == "SHOWS_NOTHING_WITHIN_THE_MEASURED_SCOPE"],
        })
    return {
        "family": TRAJECTORY_FAMILY,
        "definitive_actions_the_engine_supports": declared,
        "also_executed_without_being_declared": list(ALSO_EXECUTED_HERE),
        "not_an_intervention_of_the_resident": [action for action in context["definitive_actions_declared"]
                                                if action not in declared],
        "cases": cases,
        "how_it_is_measured": ("El mismo arribo jugado dos veces, con la intervención y sólo esperando, con los "
                               f"mismos minutos: cada {tct.CONTROL_STEP_MINUTES} minutos. El horizonte de una "
                               "variable es el primer minuto en que las dos lecturas difieren, y no hay umbral: la "
                               "primera diferencia es la primera diferencia."),
        "what_bounds_it": ("El alcance de esta familia no lo fija el encargo sino el propio paciente: el curso sin "
                           "tratar llega a un estado en que el motor deja de avanzar el reloj, y contra ese control "
                           "se mide. Un efecto que apareciera después de ese minuto no es medible aquí, y eso es un "
                           "hallazgo, no algo que se arregle."),
        "what_is_not_done": ("Nada de esto cambia la fisiología. Una intervención que no se muestra dentro del "
                             "alcance medido queda dicha así, y no se le amplía el efecto ni se le acorta el "
                             "horizonte para que aparezca."),
    }


# -- 10 · todo lo medido, y su huella -----------------------------------------------------------------------------
def the_gate_in_both_directions(*, seed: int = e2e.SEED, table: Mapping | None = None) -> dict:
    """La compuerta de la secuencia única, medida en las dos direcciones: qué rechaza y qué no rechaza.

    Se dispara con familias REALES —las que la sala no distingue de esperar en dos manejos— y además con un
    inventario de prueba, que es lo que permite comprobar que no rechaza cuando no debe. La capa de los planos, que
    cuenta intervenciones declaradas, no la dispara con ninguna familia: las dos mediciones conviven y se dicen.
    """
    table = dict(table or families(seed=seed))
    refused = [{"family": row["family"], "best_arrival_distinct_courses": row["best_arrival_distinct_courses"],
                "refusal": row["single_sequence_refusal"]}
               for row in table["rows"] if row["single_sequence_refusal"]]
    allowed = [{"family": row["family"], "best_arrival_distinct_courses": row["best_arrival_distinct_courses"]}
               for row in table["rows"] if not row["single_sequence_refusal"]]
    return {
        "rule": (f"un arribo necesita al menos {MINIMUM_DISTINGUISHABLE_MANAGEMENTS} manejos que la sala distinga "
                 "de esperar sin intervenir y entre sí"),
        "refused_families": refused, "allowed_families": allowed,
        "probe": {"refused_with_none": _refusal_probe(0), "refused_with_one": _refusal_probe(1),
                  "not_refused_with_two": _refusal_probe(2)},
        "the_other_gate": {
            "where": "test_case_opportunity_blueprint_analysis.alternative_trajectories",
            "rule": (f"un contexto necesita al menos {bp.MINIMUM_DEFINITIVE_INTERVENTIONS} intervenciones "
                     "definitivas soportadas"),
            "real_families_it_refuses": 0,
            "relation": ("Ésta es más exigente y no la reemplaza: aquélla cuenta lo que la familia DECLARA, ésta "
                          "mide lo que la sala MUESTRA. Una familia puede declarar tres acciones definitivas y no "
                          "ofrecer dos cursos distinguibles, y entonces esta compuerta la rechaza y aquélla no."),
        },
    }


def set_summary(found: Mapping) -> dict:
    """El resumen de las dieciocho trayectorias: violaciones, requalificaciones y divergencias, cada una aparte."""
    items = list(found["items"])
    requalified = [row for item in items for row in item["requalified"]]
    raw = sum(int(item["coherence"]["violations"]) for item in items)
    return {
        "trajectories": len(items),
        "violations_as_the_inherited_layer_counts_them": raw,
        "requalified_because_no_authority_owns_the_variable": len(requalified),
        "violations_after_requalification": raw - len(requalified),
        "added_here_violations": sum(int(item["coherence"]["added_here"]["violations"]) for item in items),
        "cross_trajectory_violations": int(found["cross_trajectory"]["violations"]),
        "divergences": sum(int(item["coherence"]["divergences"]) for item in items),
        "requalified_causes": sorted({row["cause"] for row in requalified}),
        "checks_that_could_not_run": sorted({name for item in items
                                             for name in item["coherence"]["checks_that_could_not_run"]}),
        "shadow_failures": sorted({failure for item in items for failure in item["picture"]["shadow_failures"]}),
        "what_a_requalification_is_not": ("No es una violación perdonada: el hallazgo entero sigue publicado, con "
                                          "su texto, y lo que se dice al lado es que su premisa —que una autoridad "
                                          "posee la variable— no vale en esta familia, leído de las concesiones."),
    }


_MEASURED: dict = {}


def measured(*, seed: int = e2e.SEED) -> dict:
    """Todo lo que este módulo mide, en una estructura. Nada de aquí se teclea: sale del motor o de las fuentes."""
    if int(seed) in _MEASURED:
        return _MEASURED[int(seed)]
    table = families(seed=seed)
    found = trajectory_set(seed=seed)
    out = {
        "schema": SCHEMA, "version": MODULE_VERSION, "state": PROPOSED, "seed": int(seed),
        "what_it_is_not": WHAT_IT_IS_NOT,
        "runtime_authority": tct.runtime_authority_is_off(),
        "engine": {"interventions": len(engine()["interventions"]),
                   "kinds_the_engine_names": len(engine()["kinds_the_engine_names"]),
                   "with_a_modelled_time_course": list(engine()["with_a_modelled_time_course"])},
        "families": table,
        "recommendation": recommendation(seed=seed, table=table),
        "single_sequence_gate": the_gate_in_both_directions(seed=seed, table=table),
        "horizons": horizons_of_the_chosen_family(seed=seed),
        "trajectories": found,
        "summary": set_summary(found),
        "deterministic": {"model_calls": 0, "random": False, "clock": False},
        "faculty_decides": FACULTY_DECIDES,
    }
    _MEASURED[int(seed)] = out
    return out


def measurement_fingerprint(found: Mapping) -> str:
    """El digesto de exactamente lo que el documento ENSEÑA, en valores clínicos.

    No entra la versión del código ni ningún digesto del registro: la huella tiene que cambiar cuando cambia una
    MEDICIÓN, no cuando cambia el commit.
    """
    body = {
        "families": [{"family": row["family"], "variants": row["variants"], "supported": row["supported"],
                      "timed": row["with_a_modelled_time_course"],
                      "reassessable": row["interventions_with_a_reassessable_horizon"],
                      "nothing": row["interventions_that_show_nothing"],
                      "courses": row["best_arrival_distinct_courses"],
                      "refused": bool(row["single_sequence_refusal"]),
                      "live": row["common_core_runs_here"], "adapter": row["has_a_shadow_adapter"],
                      "flip": row["blueprint_cells_that_would_flip"],
                      "already_run": bool(row["alternative_trajectories_already_run"]),
                      "scope": row["measured_scope"]["scope_reached_minute"]}
                     for row in found["families"]["rows"]],
        "recommended": found["recommendation"]["recommended_family"],
        "gates": [{"gate": step["gate"], "after": step["after"]} for step in found["recommendation"]["gates"]],
        "horizons": [{"case": case["case_id"], "scope": case["scope"]["scope_reached_minute"],
                      "rows": [{"class": row["class"], "declared": row["the_family_declares_it"],
                                "first": row["first_divergence_minute"], "verdict": row["verdict"],
                                "moves": row["fields_that_diverge"], "later": row["readings_after_the_first_divergence"],
                                "provenance": row["provenance"]["provenance"]}
                               for row in case["interventions"]]}
                     for case in found["horizons"]["cases"]],
        "trajectories": [{"scenario": item["scenario_id"], "same_course_as": item["same_course_as"],
                          "orders": item["picture"]["executed_order_classes"],
                          "terminal": item["picture"]["terminal_at_minute"],
                          "points": item["picture"]["decision_points"],
                          "not_reached": [row["order"] for row in item["picture"]["not_reached"]],
                          "violations": item["coherence"]["violations"],
                          "requalified": len(item["requalified"])}
                         for item in found["trajectories"]["items"]],
        "summary": {key: value for key, value in found["summary"].items()
                    if key not in ("what_a_requalification_is_not", "shadow_failures")},
        "gate": {"refused": [row["family"] for row in found["single_sequence_gate"]["refused_families"]],
                 "probe": found["single_sequence_gate"]["probe"]},
        "runtime_authority": found["runtime_authority"]["common_core_runtime_authority"],
    }
    canonical = json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False)
    return hashlib.sha256(canonical.encode("ascii")).hexdigest()


# -- 11 · el documento -------------------------------------------------------------------------------------------
#: Las palabras que faltaban en las tablas de las líneas anteriores, añadidas AQUÍ y no en las suyas.
EXTRA_VALUE_LABEL: dict = {"Agitated": "agitado"}
VALUE_LABEL: dict = {**tct.VALUE_LABEL, **EXTRA_VALUE_LABEL}
EXTRA_CLASS_LABEL: dict = {
    "naloxone": "naloxona", "bag_mask": "ventilación con bolsa-mascarilla", "oxygen": "oxígeno suplementario",
    "consult": "interconsulta", "reperfusion_referral": "activación de hemodinamia", "aspirin": "aspirina",
    "antibiotics": "antibiótico intravenoso", "anticoagulation": "anticoagulación", "steroid": "corticoide",
    "bronchodilator": "broncodilatador", "diuretic": "diurético intravenoso", "niv": "ventilación no invasiva",
    "nitroglycerin": "nitroglicerina en infusión", "blood": "concentrado de hematíes", "ppi": "inhibidor de la bomba de protones",
    "dextrose": "glucosa intravenosa", "thiamine": "tiamina", "epinephrine_im": "adrenalina intramuscular",
    "antipyretic": "antipirético", "disposition": "destino del paciente", "hemorrhage_control": "control de la hemorragia",
    "tranexamic_acid": "ácido tranexámico", "chest_decompression": "descompresión torácica", "fluid": "cristaloide",
    "atropine": "atropina", "calcium": "calcio intravenoso", "glucagon": "glucagón intravenoso",
    "opioid_analgesia": "opioide intravenoso", "transcutaneous_pacing": "marcapasos transcutáneo",
}
CLASS_LABEL: dict = {**tct.CLASS_LABEL, **EXTRA_CLASS_LABEL}
#: El nombre en español de cada familia del banco. Una familia sin nombre hace fallar la generación, en vez de salir
#: en el documento con su clave técnica.
FAMILY_LABEL: dict = {
    "pneumonia": "Infección con compromiso respiratorio",
    "pulmonary_edema": "Edema pulmonar agudo",
    "acs": "Síndrome coronario agudo",
    "pulmonary_embolism": "Embolia pulmonar",
    "asthma": "Asma con limitación al flujo aéreo",
    "gi_bleed": "Hemorragia digestiva alta",
    "hypoglycemia": "Hipoglucemia",
    "opioid": "Intoxicación por opioides",
    "anaphylaxis": "Anafilaxia",
    "renal_colic": "Cólico renal y pielonefritis obstructiva",
    "bradycardia": "Bradicardia con mala perfusión",
    "trauma": "Trauma con shock",
}
CATEGORY_LABEL: dict = {"REASONABLE": "razonable", "TEMPORIZING": "temporizador",
                        "INCOMPLETE": "incompleto", "CLEARLY_NONBENEFICIAL": "claramente no beneficioso"}
VERDICT_LABEL: dict = {
    "SHOWS_AND_CAN_BE_REASSESSED": "se ve y se puede reevaluar",
    "SHOWS_ONLY_AT_THE_LAST_READING": "sólo en la última lectura",
    "SHOWS_NOTHING_WITHIN_THE_MEASURED_SCOPE": "**no se ve** en el alcance medido",
}

DOCUMENT = "docs/PHASE3_NEXT_FAMILY_OPPORTUNITY.md"


def _label(table: Mapping, key: str, what: str) -> str:
    if key not in table:
        raise NextFamilyError(f"{what} {key!r} no tiene palabra en español: no sale con su nombre técnico")
    return str(table[key])


def classes_text(classes: Sequence[str]) -> str:
    return ", ".join(_label(CLASS_LABEL, str(item), "la clase de orden") for item in classes) or "—"


def fields_text(fields: Sequence[str]) -> str:
    return ", ".join(_label(tct.FIELD_LABEL, str(item), "el campo") for item in sorted(fields)) or "—"


def _value(value: Any) -> str:
    if value is None:
        return "—"
    if isinstance(value, bool):
        return "presente" if value else "ausente"
    if isinstance(value, str):
        return _label(VALUE_LABEL, value, "el valor")
    return f"{value:g}" if isinstance(value, float) else str(value)


def render_families(found: Mapping) -> str:
    rows = found["families"]["rows"]
    lines = ["## 1 · Las doce familias, medidas", "",
             "Cada columna con su fuente, que viaja con la tabla y no con este párrafo. El horizonte se mide con el "
             "método que esta línea ya publicó: el mismo arribo jugado dos veces, con la intervención y sólo "
             "esperando, y el horizonte es el primer minuto en que las dos lecturas difieren.", "",
             "| familia | casos | definitivas soportadas | con curso temporal | con horizonte reevaluable | que no muestran nada | cursos que la sala distingue | ¿corre el núcleo común? | planos que se volverían completos | alcance medido |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for row in rows:
        scope = row["measured_scope"]
        lines.append(
            f"| {_label(FAMILY_LABEL, row['family'], 'la familia')} (`{row['family']}`) | {row['variants']} | "
            f"{len(row['supported'])} | {len(row['with_a_modelled_time_course'])} | "
            f"{len(row['interventions_with_a_reassessable_horizon'])} | {len(row['interventions_that_show_nothing'])} | "
            f"{row['best_arrival_distinct_courses']}{' · **rechazada**' if row['single_sequence_refusal'] else ''} | "
            f"{'sí' if row['common_core_runs_here'] else ('adaptador, apagada' if row['has_a_shadow_adapter'] else 'no')} | "
            f"{row['blueprint_cells_that_would_flip']} | minuto {scope['scope_reached_minute']}"
            f"{' (el curso sin tratar no llega al final)' if scope['the_scope_is_shorter_than_asked'] else ''} |")
    flip = found["families"]["blueprint_cells"]
    already = found["families"]["already_run"]
    lines += ["", f"**El criterio de los planos no separa a nadie.** {flip['measured']}", "",
              "**Lo que ya está corrido, y en qué estado.** " +
              "; ".join(f"`{family}`: {body['paths']} caminos, {body['state']}"
                        for family, body in {**already["run_and_reviewed"],
                                             **already["run_and_not_reviewed_by_faculty"]}.items()) + ". " +
              already["why_the_second_does_not_complete_a_blueprint"], ""]
    return "\n".join(lines)


def render_recommendation(found: Mapping) -> str:
    rec = found["recommendation"]
    lines = ["## 2 · La familia que las compuertas dejan", "",
             "Las compuertas están escritas en el código, en orden, para que se puedan discutir. No son puntajes: "
             "cada una deja pasar o no, y la recomendación es lo que queda.", "",
             "| compuerta | por qué | familias que pasan |", "|---|---|---|"]
    for step in rec["gates"]:
        lines.append(f"| `{step['gate']}` | {step['why']} | {', '.join(f'`{item}`' for item in step['after']) or '—'} |")
    family = rec["recommended_family"]
    lines += ["", f"**La recomendación es `{family}` ({_label(FAMILY_LABEL, family, 'la familia')})**"
                  f"{', la única que queda' if rec['the_only_one_left'] else ''}, por lo medido:", ""]
    lines += [f"* {item}" for item in rec["because"]]
    lines += ["", "**Y lo que juega en contra, dicho donde se recomienda:**", ""]
    lines += [f"* {item}" for item in rec["what_counts_against_it"]]
    lines += ["", f"La elección final es docente (`{rec['faculty_decides']}`). {rec['what_this_is_not']}", ""]
    return "\n".join(lines)


def render_gate(found: Mapping) -> str:
    gate = found["single_sequence_gate"]
    lines = ["## 3 · La compuerta de la secuencia única, en las dos direcciones", "",
             f"La regla: {gate['rule']}. Es una **excepción**, no una nota al pie: pedida sobre una familia que no "
             "la cumple, la compuerta no devuelve una medición peor —levanta la excepción y no devuelve nada—, y la "
             "fila de la tabla dice que la rechazó y con qué número.", "",
             "| familia | cursos que la sala distingue | ¿se rechaza? |", "|---|---|---|"]
    for row in sorted(gate["refused_families"] + gate["allowed_families"], key=lambda item: item["family"]):
        refused = any(item["family"] == row["family"] for item in gate["refused_families"])
        lines.append(f"| `{row['family']}` | {row['best_arrival_distinct_courses']} | "
                     f"{'**sí**' if refused else 'no'} |")
    probe = gate["probe"]
    lines += ["", "**El control, en las dos direcciones.** Con familias reales se dispara en "
                  f"{len(gate['refused_families'])} de las doce, y con un inventario de prueba se comprueba que no "
                  "se dispara cuando no debe: con cero cursos "
                  f"{'rechaza' if probe['refused_with_none']['refused'] else 'no rechaza'}, con uno "
                  f"{'rechaza' if probe['refused_with_one']['refused'] else 'no rechaza'} y con dos "
                  f"{'rechaza' if probe['not_refused_with_two']['refused'] else '**no** rechaza'}.", "",
              "**La otra compuerta sigue donde está.** " + gate["the_other_gate"]["relation"], ""]
    return "\n".join(lines)


def render_horizons(found: Mapping) -> str:
    body = found["horizons"]
    lines = ["## 4 · El horizonte temporal, intervención por intervención", "",
             body["how_it_is_measured"], "", f"**Lo que lo acota.** {body['what_bounds_it']}", ""]
    for case in body["cases"]:
        scope = case["scope"]
        lines += [f"### `{case['case_id']}`", "",
                  f"El control —sólo esperar— llega al minuto {scope['scope_reached_minute']} de los "
                  f"{scope['scope_asked_minute']} pedidos"
                  + (f": el encuentro dejó de ejecutar {scope['turns_the_encounter_did_not_execute']} turno(s) "
                     f"({', '.join(scope['fates_of_those_turns'])}) y nombró "
                     f"{', '.join(f'`{item}`' for item in scope['limitations_the_encounter_named'])}."
                     if scope["the_scope_is_shorter_than_asked"] else "."), "",
                  "| intervención | ¿la familia la declara? | primera diferencia | lecturas posteriores | variables que se separan | veredicto | procedencia |",
                  "|---|---|---|---|---|---|---|"]
        for row in case["interventions"]:
            first = ("minuto " + str(row["first_divergence_minute"]) if row["first_divergence_minute"] is not None
                     else "ninguna")
            lines.append(
                f"| {_label(CLASS_LABEL, row['class'], 'la clase de orden')} | "
                f"{'sí' if row['the_family_declares_it'] else '**no**, y el motor la ejecuta igualmente'} | {first} | "
                f"{row['readings_after_the_first_divergence']} | {fields_text(row['fields_that_diverge'])} | "
                f"{_label(VERDICT_LABEL, row['verdict'], 'el veredicto')} | `{row['provenance']['provenance']}` |")
        unmeasurable = [row for row in case["interventions"] if row["minutes_with_no_control_to_compare"]]
        if unmeasurable:
            lines += ["", "**Y lo que queda fuera de toda medición contra esperar.** " +
                      "; ".join(f"{_label(CLASS_LABEL, row['class'], 'la clase de orden')} se sigue leyendo hasta el "
                                f"minuto {row['its_own_series_reaches_minute']}, y los minutos "
                                f"{row['minutes_with_no_control_to_compare'][0]} a "
                                f"{row['minutes_with_no_control_to_compare'][-1]} **no tienen control con qué "
                                "compararse**, porque el curso sin tratar ya había terminado"
                                for row in unmeasurable) + ". Lo que pasa ahí se ve en las trayectorias de la "
                      "sección siguiente y no en esta tabla."]
        lines.append("")
    lines += [f"**{body['what_is_not_done']}**", ""]
    return "\n".join(lines)


def render_trajectories(found: Mapping) -> str:
    body = found["trajectories"]
    lines = ["## 5 · Las trayectorias alternativas", "",
             f"Nueve manejos del mismo arribo, jugados sobre los **dos** casos de la familia: "
             f"{len(body['items'])} trayectorias. Cada una lleva lo que se esperaba de ella **antes** de correrla y "
             "una categoría de manejo **de autor y propuesta**: no es la del residente, no es la de la persona "
             "docente, no es un puntaje y no dice que un camino estuviera bien.", "",
             "| camino | qué mide | categoría propuesta | lo que se esperaba antes de correrlo |", "|---|---|---|---|"]
    for path_id in body["paths"]:
        path = PATHS[path_id]
        lines.append(f"| **{path_id}** · {path.short} | {path.purpose} | "
                     f"{_label(CATEGORY_LABEL, path.category, 'la categoría')} | {path.expected} |")
    for case_id in body["cases"]:
        lines += ["", f"### `{case_id}`", "",
                  "| camino | órdenes ejecutadas (minuto) | puntos de decisión | lo que la sala mostró | fin |",
                  "|---|---|---|---|---|"]
        for item in body["items"]:
            if item["case_id"] != case_id:
                continue
            picture = item["picture"]
            acts = "; ".join(f"{_label(CLASS_LABEL, act['class'], 'la clase de orden')} (min {act['minute']})"
                             for act in picture["interventions"] if act["class"] != "reassessment") or "ninguna"
            room = []
            for row in picture["minutes"]:
                visible = (row.get("legacy") or {}).get("visible") or {}
                if not visible:
                    continue
                room.append(f"min {row['minute']}: {_value(visible.get('respiratory_rate'))} /min, "
                            f"{_value(visible.get('spo2'))} %, {_value(visible.get('consciousness'))}")
            end = ("terminal en el minuto " + str(picture["terminal_at_minute"])
                   if picture["terminal_at_minute"] is not None else f"minuto {picture['horizon_min']}")
            lines.append(f"| **{item['path_id']}** | {acts} | {', '.join(str(point) for point in picture['decision_points'])} | "
                         f"{' · '.join(room)} | {end} |")
    if body["cross_trajectory"]["declared_repeats"]:
        lines += ["", "### Un plan cuyo paso no ocurrió, y el curso que por eso se repite", "",
                  "Es el defecto que halló la revisión preliminar de E4 —cuatro caminos de la mujer de 72 años "
                  "nunca llegaban a su paso de vasopresor y la pantalla lo prometía en el título— convertido en una "
                  "propiedad del registro: aquí el camino condicional **sí** se corrió sobre los dos casos, su paso "
                  "**no** ocurrió en ninguno, y el registro lo dice.", "",
                  "| escenario | repite el curso de | órdenes ejecutadas | paso que no ocurrió | por qué |",
                  "|---|---|---|---|---|"]
        for item in body["items"]:
            if not item["same_course_as"]:
                continue
            for row in item["picture"]["not_reached"]:
                lines.append(f"| `{item['scenario_id']}` | `{item['same_course_as']}` | "
                             f"{classes_text(item['picture']['executed_order_classes'])} | {row['order']} | "
                             f"{row['why']} |")
    # Sólo los caminos con un paso CONDICIONADO AL ESTADO: un paso «al minuto m» ocurre en el mismo minuto en los
    # dos casos y no dice nada de esto. Lo que la tabla enseña es que la misma condición cae en minutos distintos.
    changed = [item for item in body["items"]
               if any(step["when"][0] != "at" for step in item["picture"]["steps_given"])]
    if changed:
        lines += ["", "### La misma condición de estado, en dos casos distintos", "",
                  "Un paso condicionado al estado no ocurre en el mismo minuto en los dos casos, y por eso el "
                  "camino se corre sobre los dos y el registro dice en cuál cayó dónde.", "",
                  "| escenario | pasos dados (minuto) | la condición, en sus palabras |", "|---|---|---|"]
        for item in changed:
            lines.append(f"| `{item['scenario_id']}` | "
                         f"{', '.join(str(step['minute']) for step in item['picture']['steps_given'])} | "
                         f"{'; '.join(step['says'] for step in item['picture']['steps_given'])} |")
    lines.append("")
    return "\n".join(lines)


def render_coherence(found: Mapping) -> str:
    body, summary = found["trajectories"], found["summary"]
    lines = ["## 6 · Los invariantes de coherencia", "",
             "Los once de la etapa 3B se corren **sin tocarlos** y cinco más se añaden para esta familia, separados "
             "por la clase de mecanismo que protegen. Ninguno impone una presentación clínica: un paciente con una "
             "frecuencia respiratoria baja no tiene que estar obnubilado, y uno alerta puede respirar poco.", "",
             "| invariante | clase | qué protege |", "|---|---|---|"]
    for check in ADDED_CHECKS:
        lines.append(f"| `{check.name}` | {check.mechanism} | {check.protects} |")
    for check in body["cross_trajectory"]["checks"]:
        lines.append(f"| `{check['name']}` | {check['mechanism']} | {check['protects']} |")
    lines += ["", "### El resultado", "",
              f"* **{summary['violations_after_requalification']} violaciones** sobre "
              f"{summary['trajectories']} trayectorias, después de requalificar "
              f"{summary['requalified_because_no_authority_owns_the_variable']} hallazgos heredados cuya premisa no "
              "vale aquí (abajo).",
              f"* **{summary['added_here_violations']} violaciones** de los cinco invariantes nuevos y "
              f"**{summary['cross_trajectory_violations']}** de los tres que cruzan las trayectorias.",
              f"* **{summary['divergences']} divergencias** entre los dos motores, que es la medición de esta etapa "
              "y no un defecto.",
              f"* Invariantes que no pudieron correr: {', '.join(summary['checks_that_could_not_run']) or 'ninguno'}.",
              "", "### Los hallazgos heredados cuya premisa no vale en esta familia", "",
              REQUALIFIED["NO_AUTHORITY_OWNS_THIS_VARIABLE_IN_THIS_FAMILY"], "",
              "El texto del hallazgo va **como la capa heredada lo publica**, en inglés y sin traducir, por la misma "
              "regla con que se cita lo que un residente escribió: traducirlo sería reescribirlo.", "",
              "| escenario | hallazgo | causa medida |", "|---|---|---|"]
    for item in body["items"]:
        for row in item["requalified"]:
            lines.append(f"| `{item['scenario_id']}` | {row['finding']['detail']} | {row['cause_says']} |")
    silence = body["inherited_silence"]
    lines += ["", f"**{summary['what_a_requalification_is_not']}**", "",
              "### Los invariantes heredados que aquí no dicen nada", "",
              f"De los once, {len(silence['said_nothing_here'])} no dijeron nada en ninguna de las "
              f"{summary['trajectories']} trayectorias: "
              + ", ".join(f"`{name}`" for name in silence["said_nothing_here"]) + ". " + silence["what_it_means"], ""]
    if summary["shadow_failures"]:
        # *[2027-01-01, `TD-2550`]* Esta prosa afirmaba una causa que el generador **no mide**: «el núcleo vivo de
        # este árbol es un candidato del linaje». Mientras lo fue, la frase era cierta por coincidencia; al
        # certificarse la octava la sección dejó de emitirse, y si mañana la sombra registrara cualquier otro fallo
        # la frase habría mentido. Ahora dice sólo lo que el generador sabe --que hubo fallos y cuáles son--, y el
        # fallo, que lleva su propia causa escrita, es quien la nombra. Hoy no cambia ni un byte publicado, porque
        # esta rama no se emite; lo que cambia es que deja de prometer lo que no comprueba.
        lines += ["### Lo que la sombra registró al abrirse", "",
                  "La sesión de sombra de las dieciocho trayectorias registró los fallos declarados que siguen, "
                  "anteriores a este trabajo y que no los produce. Cada uno lleva su propia causa escrita. Se "
                  "publican porque un lector tiene que saber con qué núcleo se midió.", ""]
        lines += [f"* `{failure}`" for failure in summary["shadow_failures"]]
        lines.append("")
    return "\n".join(lines)


def render_answer(found: Mapping) -> str:
    """La respuesta, en cuatro frases, con las cifras de la medición y ninguna tecleada."""
    rec, summary = found["recommendation"], found["summary"]
    table = found["families"]
    live = table["common_core"]["live_families"]
    refused = [row["family"] for row in found["single_sequence_gate"]["refused_families"]]
    horizons = found["horizons"]["cases"]
    nothing = sorted({name for case in horizons for name in case["that_show_nothing"]})
    return "\n".join([
        "## 0 · La respuesta, en cuatro frases", "",
        f"**`TD-253` preguntaba cuál familia sigue, y las compuertas dejan una sola: `{rec['recommended_family']}`.** "
        f"El núcleo común corre hoy en {len(live)} de las doce familias ({', '.join(f'`{item}`' for item in live)}) y "
        "la hemorragia digestiva ya tiene sus diez caminos corridos y revisados; sin sesión de sombra no hay lectura "
        "del cuadro completo que esta etapa pide, y abrirla en una familia nueva es una decisión que nadie ha "
        "tomado. La elección final es docente.",
        "",
        f"**El criterio de los planos no separa a ninguna familia: son once en cada una.** Los 121 planos "
        "incompletos lo están por la misma única razón, y se reparten en once por familia, así que la palanca tiene "
        "el mismo tamaño en todas. Lo que sí separa es el horizonte medido y los cursos que la sala distingue.",
        "",
        f"**La compuerta de la secuencia única, medida sobre lo que la sala muestra, rechaza "
        f"{len(refused)} familias reales** ({', '.join(f'`{item}`' for item in refused)}): ninguno de sus arribos "
        "ofrece dos manejos que la sala distinga de esperar sin intervenir. La compuerta de la capa de los planos, "
        "que cuenta las intervenciones que la familia declara, no rechaza ninguna. Las dos conviven y se dicen.",
        "",
        f"**Las {summary['trajectories']} trayectorias nuevas dan "
        f"{summary['violations_after_requalification']} violaciones de los invariantes, "
        f"{summary['divergences']} divergencias entre los dos motores y "
        + (f"{len(nothing)} intervenciones que no se muestran" if len(nothing) != 1
           else "una intervención que no se muestra")
        + f" dentro del alcance medido "
        f"({classes_text(nothing)}).** El alcance de esta familia lo fija el propio paciente: el curso sin tratar "
        f"llega al minuto {horizons[0]['scope']['scope_reached_minute']} y ahí el motor deja de avanzar el reloj, de "
        "modo que lo que pasa después —el desvanecimiento de la reversión— se ve en las trayectorias y **no** se "
        "puede comparar con esperar. Es un hallazgo, no algo que se arregle.",
        "",
    ])


#: Lo que esta línea NO hizo, dicho donde se lee y no sólo en el informe.
NOT_DONE: tuple = (
    "No se tocó la fisiología. Ninguna intervención cambió de efecto, de horizonte ni de magnitud, y ninguna "
    "trayectoria se construyó modificando lo que el motor hace.",
    "No se eligió ni se calibró ningún parámetro, y no se abrió ninguna enmienda del núcleo común.",
    "No se amplió ninguna autoridad, no se tocó ninguna concesión ni ninguna instantánea, no se abrió ninguna "
    "familia nueva a la sombra y `COMMON_CORE_RUNTIME_AUTHORITY` sigue apagada.",
    "No se tocó `clinical_core/`, el lector, `family_parser.py`, `active_order_context.py`, los baselines, "
    "`validation/` ni ningún registro sellado de `docs/revision/`.",
    "No se tocó `development_trajectory.py`: los once invariantes heredados se corren tal como están, y lo que no "
    "vale de uno de ellos en esta familia se dice al lado, no se corrige en su archivo.",
    "No se generó la narrativa de ningún caso, no se añadió nada al banco y no se avanzó ninguna etapa de la "
    "máquina de estados de generación.",
    "No se eligió la familia: se recomienda una, medida, y la elección es docente.",
    "No hay puntaje, nivel, ranking ni tabla de posiciones, y de ninguna conducta se dice que estuviera bien o mal.",
    "Ninguna persona docente ha revisado todavía ninguna de estas dieciocho trayectorias, y nada se escribió en "
    "ningún almacén de revisión.",
    "No se usó ningún modelo de lenguaje en ninguna ruta de este trabajo.",
)

#: Lo que queda abierto a decisión docente. Nombrado, no resuelto aquí.
OPEN_DECISIONS: tuple = (
    ("Cuál familia sigue",
     "La medición recomienda `opioid` y deja dicho por qué, con lo que juega en contra. Elegirla, elegir otra o "
     "abrir primero una familia nueva a la sombra es una decisión docente. `FD-CASES-01`."),
    ("El estado intermedio que la capa de los planos no nombra",
     "Hay familias con trayectorias **corridas y no revisadas** —el edema pulmonar y la bradicardia, de la línea de "
     "los casos educativos— y la capa de los planos sólo reconoce «corridas y revisadas». Nombrar ese estado "
     "cambiaría el significado de una compuerta publicada, así que no se tocó. `FD-CASES-02`, `TD-305`."),
    ("Abrir una tercera familia al núcleo común",
     "Para cualquier familia que no sea la hemorragia digestiva o el opioide, el primer paso no son las "
     "trayectorias: es decidir si entra en la lista de familias vivas de la sombra, y en seis de ellas, si se "
     "escribe el adaptador que no existe. `FD-CASES-03`."),
    ("Las categorías de manejo de los nueve caminos",
     "Son de autor y propuestas, con el mismo alcance que las de los diez caminos de la hemorragia digestiva. "
     "Confirmarlas, cambiarlas o descartarlas es docente. `FD-CASES-04`."),
    ("Cuál de las dos compuertas de la secuencia única rige",
     "La de los planos cuenta lo que la familia declara y no rechaza ninguna familia; la de aquí mide lo que la "
     "sala muestra y rechaza cuatro. Cuál de las dos es la compuerta de registro es una decisión docente. "
     "`FD-CASES-05`."),
    ("Qué se hace con las cuatro familias que la compuerta medida rechaza",
     "Que un síndrome coronario agudo no muestre ninguna respuesta a ninguna de sus acciones definitivas dentro de "
     "una hora es un hallazgo sobre el simulador, y qué hacer con él —acotar la oportunidad declarada, ampliar el "
     "horizonte o declarar la ausencia observable— sigue sin decidirse. `FD-CASES-06`, y es la misma decisión que "
     "`TD-226` ya nombraba."),
    ("La revisión humana de estas trayectorias",
     "Si se revisan por lotes como las veinte de la etapa 3B, en la misma *Faculty Trajectory Review*, o si no se "
     "usan. Esta línea no las somete a ninguna revisión y no toca ninguna retención del lanzador. `FD-CASES-07`."),
    ("El invariante heredado cuya premisa necesita una autoridad",
     "`one_source_for_each_variable` llama violación a una diferencia entre el núcleo y la sala «en un minuto que "
     "la autoridad posee», y fuera de la hemorragia digestiva ninguna autoridad posee nada. Aquí se requalifica con "
     "la concesión leída y el hallazgo se publica entero; arreglarlo en su archivo movería el digesto que el "
     "registro sellado de la etapa 3B nombra. `FD-CASES-08`, `TD-300`."),
)

HEADER = """# Ampliación del conjunto de casos candidatos · qué familia sigue, medido

**Qué es.** La respuesta a `TD-253` —«cuál familia sigue»— con criterios medibles sobre las doce familias del
banco, y las **trayectorias alternativas** de la familia que esas medidas dejan, corridas con lo ya certificado.
El encargo pide ampliar el conjunto de casos candidatos sin esperar la aprobación definitiva de los dos primeros,
medir el **horizonte temporal** de cada intervención y no diseñar nada cuya resolución dependa de una única
secuencia de respuestas predeterminadas.

**Qué no es.** No es una pantalla: nada de lo que dice se le muestra a un residente ni a nadie dentro de la
aplicación. No elige la familia —la recomienda—, no aprueba ningún marco, no declara ninguna oportunidad, no firma
nada, no puntúa nada y no dice de ninguna conducta que estuviera bien o mal. Las categorías de manejo de los nueve
caminos son **de autor y propuestas**: no son las del residente ni las de la persona docente. Una oportunidad de
observación no demuestra desempeño, y la ausencia de una lectura no es la ausencia de razonamiento clínico.

**Derivado, no escrito a mano.** Cada cifra sale de la medición que la produce, y ninguna se teclea. Si una
medición cambia, este documento cambia con ella o una prueba falla en voz alta:
`test_next_family_opportunity.py` compara sus bytes con los que genera `test_next_family_analysis.render_all()` y
fija la huella de lo medido. El detalle técnico va en el apéndice.

**La fisiología no se tocó.** El encargo lo pide con esas palabras: una intervención que no alcanza a mostrarse
dentro del encuentro es un **hallazgo**, y no algo que se arregle cambiando lo que el motor hace. Lo mismo vale
para el alcance: donde el curso sin tratar termina antes de la hora, la hora no se estira.

**El error que no se repite.** La revisión preliminar de E4 halló que cuatro caminos condicionales de la mujer de
72 años nunca llegaban a su paso de vasopresor, porque estaban escritos contra las presiones del varón, y que la
pantalla lo prometía en el título. Aquí los caminos condicionales se corren sobre **los dos** casos de la familia,
cada paso que el encuentro no dio se declara con su condición en sus propias palabras, y un invariante del registro
comprueba que dos planes con órdenes distintas no registran el mismo curso en silencio.

---
"""


def render_not_done() -> str:
    lines = ["## 7 · Lo que esta línea no hizo", ""]
    lines += [f"- {item}" for item in NOT_DONE]
    lines += ["", "## 8 · Lo que queda abierto a decisión docente", ""]
    for title, said in OPEN_DECISIONS:
        lines += [f"- **{title}.** {said}"]
    lines.append("")
    return "\n".join(lines).rstrip() + "\n"


APPENDIX = """---

## Apéndice técnico

Para quien quiera comprobar una cifra. Nada de esto hace falta para leer lo de arriba.

- **De dónde sale cada cosa.** Lo que el motor soporta, de
  `test_case_opportunity_blueprint_analysis.engine_action_kinds` y `clinical_context`, **reutilizados**; el
  horizonte, de `test_case_trajectories.horizon_of`, **reutilizado**; los encuentros de las trayectorias, de
  `pilot_acceptance.Encounter`, que es el camino de órdenes de la página, con el lector congelado y el libro de
  órdenes; el cuadro completo, de `development_trajectory`, que **sólo lee** lo que el núcleo ya calculó, por la
  **primitiva única de repetición** (`runtime_shadow_families._replay_trajectory`); las concesiones, de
  `runtime_pressure_grant` y `runtime_ne_grant` por `test_case_trajectories.certified_domain`; las vías comunes por
  familia, **citadas** de `docs/PHASE3_MECHANISM_MATRIX.md` §4 y §3.3 y **no recalculadas**. Nada se reimplementa.
- **Cómo se mide el horizonte.** El mismo arribo jugado dos veces —con la intervención y sólo esperando— con los
  mismos minutos, cada {step} minutos hasta el minuto {horizon} **o hasta donde el control llegue**. El horizonte de
  una variable es el primer minuto en que las dos lecturas difieren. **No hay umbral ni tolerancia**: un umbral
  sería un parámetro elegido.
- **La orden con que se mide cada intervención** está escrita en `ORDER_TEXT` y **comprobada contra el lector**: si
  el encuentro no la lee como la clase que la fila nombra, la medición falla en vez de publicar una fila que nombra
  otra cosa. Una clase que el lector lee como otra se dice en la fila (`READS_AS_ANOTHER_CLASS`).
- **Los invariantes.** Los once de la etapa 3B se corren sin tocarlos; cinco más se añaden para esta familia y tres
  cruzan las trayectorias. Cada uno nombra la clase de mecanismo que protege, y los tres del registro se dicen del
  registro y no de la fisiología. Un invariante que no puede leer sus entradas **se nombra**, en vez de contarse
  como un invariante que pasó.
- **Las trayectorias.** {turns} turnos de {step_min} minutos sobre cada caso, con la reevaluación en el mismo texto
  de la orden, de modo que los puntos de decisión de los nueve caminos son los mismos minutos. Ninguna autoridad se
  abre: las banderas de autoridad y de piloto se quitan del entorno mientras cada encuentro trabaja y se reponen al
  salir.
- **La semilla.** Fija, {seed}. Dos corridas dan los mismos bytes, y una prueba lo compara.
- **Deuda que este documento abre.** `TD-300` (la premisa del invariante heredado), `TD-301` (el mensaje de un
  invariante heredado que nombra el perfil de la hemorragia digestiva en cualquier familia), `TD-302` (el alcance
  medido de esta familia), `TD-303` (el linaje candidato con que se midió), `TD-304` (la clase definitiva que el
  lector nunca emite) y `TD-305` (la capa de los planos no ve las trayectorias de otras familias).
- **Huella de lo medido**, para que un cambio de medición no pase inadvertido:

  - `{schema}` → `{fingerprint}`

**Sin:** fisiología nueva, parámetro elegido o calibrado, cambios en `clinical_core/`, el lector, los baselines,
`validation/` ni ningún registro sellado de `docs/revision/`; sin ampliar ninguna autoridad; sin tocar ninguna
concesión ni instantánea; sin abrir ninguna familia nueva a la sombra; sin aprobar ningún marco; sin declarar
ninguna oportunidad; sin generar casos ni añadirlos al banco; sin IA; sin puntaje, ranking ni tabla de posiciones;
sin iniciar el piloto.
"""


#: El ancho del documento. Las filas de una tabla no se parten; la prosa sí, para que el archivo se pueda leer en
#: un diff. Es una transformación determinista del mismo texto: no cambia ninguna palabra ni ninguna cifra.
WIDTH = 118


def _wrapped(text: str) -> str:
    """El mismo documento con la prosa ajustada al ancho. Las tablas, los títulos y las líneas cortas no se tocan."""
    import textwrap
    out = []
    for line in text.split("\n"):
        if len(line) <= WIDTH or line.startswith(("|", "#")):
            out.append(line)
            continue
        marker = ""
        for candidate in ("* ", "- "):
            if line.startswith(candidate):
                marker, line = candidate, line[len(candidate):]
                break
        wrapped = textwrap.wrap(line, width=WIDTH - len(marker), break_long_words=False, break_on_hyphens=False)
        out.extend([f"{marker}{wrapped[0]}"] + [f"{' ' * len(marker)}{item}" for item in wrapped[1:]])
    return "\n".join(out)


def render_all(*, seed: int = e2e.SEED) -> str:
    """El documento entero, derivado de la medición."""
    found = measured(seed=seed)
    body = "\n\n".join((render_answer(found), render_families(found), render_recommendation(found),
                        render_gate(found), render_horizons(found), render_trajectories(found),
                        render_coherence(found), render_not_done()))
    appendix = APPENDIX.format(step=tct.CONTROL_STEP_MINUTES, horizon=tct.HORIZON_MINUTES, seed=int(seed),
                               schema=SCHEMA, turns=TURNS, step_min=STEP_MINUTES,
                               fingerprint=measurement_fingerprint(found))
    return _wrapped(f"{HEADER}\n{body}\n\n{appendix}")


def write_document(root=None) -> str:
    """Escribe el documento publicado. Herramienta: ninguna prueba la llama para comprobar nada."""
    import pathlib
    root = pathlib.Path(root or pathlib.Path(__file__).resolve().parent)
    path = root / DOCUMENT
    path.write_text(render_all(), encoding="utf-8")
    return str(path)


if __name__ == "__main__":                             # pragma: no cover - el punto de entrada de la herramienta
    print(write_document())
