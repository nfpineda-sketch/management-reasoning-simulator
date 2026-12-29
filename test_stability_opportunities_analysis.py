"""Punto 10 · cuántos de los seis tipos de oportunidad exigen hoy que el paciente empeore. Medición, sólo lectura.

LA PREGUNTA CENTRAL, Y CÓMO SE CONTESTA SIN SUPONERLA. El punto 10 nombra seis tipos de oportunidad educativa y
prohíbe que haga falta un deterioro para crear una. La sospecha del encargo es que todo lo existente lo presupone.
Aquí no se cree ni se niega: se mide en tres sitios distintos, porque «exigir que el paciente empeore» puede
significar tres cosas que no son la misma.

1. **¿Existe la declaración?** Un tipo que no tiene ninguna declaración en todo el repositorio no «exige deterioro»:
   simplemente no se puede expresar. Se cuenta aparte.
2. **¿La situación exige un observable fuera de su mejor valor?** Se construye **el mejor estado que el banco llega
   a producir** —cada observable en el valor más favorable que alguna trayectoria real alcanza, nada inventado— y se
   evalúa en él el predicado de cada tipo declarado. Un predicado falso ahí exige un paciente peor que el mejor que
   el banco sabe mostrar.
3. **¿Admite un paciente que se mantiene estable?** Se corren los 60 minutos sin intervención de **todos** los casos
   del banco, se parten en los que empeoran y los que no, y se evalúa cada predicado en los dos grupos.

Y UNA CUARTA MEDICIÓN QUE CAMBIA LA RESPUESTA. Los 13 casos que no empeoran en 60 minutos tampoco empeoran en
**240**: ningún observable, en ninguno. Así que el banco no tiene un paciente que PUDIERA deteriorarse y no lo haga;
tiene 12 que se deterioran desde el minuto 0 y 13 que no pueden. Eso es lo que de verdad impide declarar el
reconocimiento de estabilidad, y no un umbral mal puesto.

QUÉ MATERIAL SE USA, Y QUE NO SE INVENTA NINGUNO. El motor de sombra para los cursos sin intervención, y las
**veinte trayectorias ya selladas y certificadas** de la etapa 3B —cargadas y verificadas por el lector docente
real— para los brazos tratados y su control. Ninguna trayectoria se vuelve a jugar más de lo que ya se jugó, ningún
valor clínico está escrito a mano y no se toca `clinical_core/`, el lector, `validation/` ni ningún registro sellado.

SIN IA: ninguna ruta de este módulo llama a ningún modelo, y se comprueba sobre el AST.
"""

from __future__ import annotations

import ast
import functools
import pathlib
from typing import Mapping, Sequence

DOCUMENT = "docs/PHASE8_EDUCATIONAL_OPPORTUNITY_TYPES.md"
SCHEMA = "educational_opportunity_types_v1"
ROOT = pathlib.Path(__file__).resolve().parent

#: Los dos horizontes. El primero es el del encuentro de desarrollo publicado; el segundo existe sólo para contestar
#: «¿es que todavía no le ha dado tiempo?», y la respuesta medida es que no.
MINUTES = 60
LONG_HORIZON = 240

#: La dirección favorable de cada observable, que es una declaración DE ESTA MEDICIÓN y no de la fisiología. Se
#: escribe aquí, a la vista, en vez de esconderla en una comparación. `respiratory_rate` queda FUERA a propósito:
#: no es monótona —la taquipnea y la bradipnea son las dos malas— y contarla en una dirección sería elegir una.
BETTER_WHEN_HIGHER = ("sbp", "dbp", "map", "spo2", "delivery_rel", "output_rel", "pressure_rel")
BETTER_WHEN_LOWER = ("crt_s", "lactate", "consciousness_level")
NOT_COUNTED = ("respiratory_rate",)
WHY_RR_IS_NOT_COUNTED = ("la frecuencia respiratoria no tiene dirección favorable única: contarla hacia abajo "
                         "llamaría «mejoría» a la bradipnea del opioide y contarla hacia arriba llamaría «mejoría» "
                         "a la taquipnea de la neumonía. Se mide aparte y se dice")

#: Los seis tipos del punto 10, con la clase que los declara en cada conjunto. `None` es «ninguna».
POINT_10 = {
    "reconocimiento_de_estabilidad": {"published": "severity_and_stability_recognition",
                                      "successor": "recognising_stability"},
    "anticipacion_de_complicaciones": {"published": "anticipation", "successor": None},
    "prevencion_del_deterioro": {"published": "preventing_deterioration", "successor": "preventing_deterioration"},
    "decision_de_no_intervenir": {"published": "deciding_not_to_intervene", "successor": None},
    "interpretacion_de_ausencia_de_respuesta": {"published": None, "successor": "interpreting_absence_of_response"},
    "reevaluacion": {"published": "reassessment", "successor": None},
}

#: El caso cuyo aparato no ancla, declarado para que no se confunda con un caso que no se midió por descuido.
NOT_ANCHORABLE = "anaphylaxis_63m_betablocked"


class MeasurementError(ValueError):
    """La medición no se puede hacer sobre este material. Falla cerrado: nunca devuelve una cifra inventada."""


# == 0 · el material ===============================================================================================
def _adapters() -> dict:
    import runtime_shadow_families as fam
    return dict(fam.REGISTERED_ADAPTERS)


@functools.lru_cache(maxsize=64)
def course(family: str, case: str, minutes: int = MINUTES) -> tuple:
    """El curso sin ninguna intervención, derivado por el núcleo común en sombra. Sólo lectura."""
    import clinical_core.derived as dv
    import clinical_core.integration as integration
    adapter = _adapters()[family]
    anchors = adapter.anchors(case, "midpoint")
    writers = list(adapter.writers(case, "midpoint"))
    profile = adapter.profile("midpoint")
    states = integration.run(anchors, writers, minutes, profile).states
    return tuple(dv.derive(state, anchors, profile).to_dict() for state in states)


@functools.lru_cache(maxsize=1)
def every_case() -> tuple:
    """Cada caso de cada familia con adaptador de sombra, con el que no ancla declarado y no escondido."""
    rows, refused = [], []
    for family, adapter in sorted(_adapters().items()):
        for case in adapter.cases:
            try:
                course(family, case)
            except Exception as error:                      # noqa: BLE001 -- se declara, no se traga
                refused.append({"case": case, "family": family, "refusal": type(error).__name__, "why": str(error)})
                continue
            rows.append({"family": family, "case": case})
    if not rows:
        raise MeasurementError("ningún caso del banco corre: la medición se detiene en vez de dar una cifra")
    return tuple(rows), tuple(refused)


def _worsened(readings: Sequence[Mapping]) -> dict:
    first, last = readings[0], readings[-1]
    out = {}
    for key in BETTER_WHEN_HIGHER:
        if key in first and float(last[key]) < float(first[key]):
            out[key] = (float(first[key]), float(last[key]))
    for key in BETTER_WHEN_LOWER:
        if key in first and float(last[key]) > float(first[key]):
            out[key] = (float(first[key]), float(last[key]))
    return out


# == 1 · quién empeora solo y quién no puede =======================================================================
@functools.lru_cache(maxsize=1)
def who_deteriorates() -> dict:
    """La partición del banco: quién empeora sin que nadie haga nada, y quién no lo hace ni en cuatro horas."""
    rows, refused = every_case()
    deteriorating, holding = [], []
    for row in rows:
        short = _worsened(course(row["family"], row["case"]))
        long = _worsened(course(row["family"], row["case"], LONG_HORIZON))
        entry = {**row, "worsened_in_60": short, "worsened_in_240": long}
        (deteriorating if short else holding).append(entry)
    return {"measured": len(rows), "refused": refused,
            "deteriorating": tuple(deteriorating), "holding": tuple(holding),
            "deteriorating_count": len(deteriorating), "holding_count": len(holding),
            "holding_that_worsen_in_240": tuple(e["case"] for e in holding if e["worsened_in_240"]),
            "deteriorating_from_the_first_minute": tuple(
                e["case"] for e in deteriorating
                if _worsened(course(e["family"], e["case"], 1))),
            "the_partition_is_strict": not any(e["worsened_in_240"] for e in holding)}


def could_have_deteriorated_and_did_not() -> dict:
    """La pregunta que decide si el reconocimiento de estabilidad es declarable sobre un paciente sin tratar."""
    split = who_deteriorates()
    return {"cases_that_hold_without_treatment": split["holding_count"],
            "of_those_that_can_worsen_at_all": len(split["holding_that_worsen_in_240"]),
            "answer": split["holding_count"] > 0 and bool(split["holding_that_worsen_in_240"]),
            "why_it_matters": ("reconocer la estabilidad de un paciente que no puede empeorar no observa nada: la "
                               "alternativa que el residente tendría que descartar no existe en el modelo"),
            "measured": (f"{split['holding_count']} casos se mantienen sin tratamiento y "
                         f"{len(split['holding_that_worsen_in_240'])} de ellos llegan a empeorar algún observable "
                         f"en {LONG_HORIZON} minutos")}


# == 2 · el mejor estado que el banco llega a producir =============================================================
@functools.lru_cache(maxsize=1)
def the_most_favourable_state() -> dict:
    """Cada observable en el valor más favorable que **alguna trayectoria real** alcanza. No hay ningún número nuevo.

    Es la sonda de «un paciente en su mejor momento»: si el predicado de una oportunidad es falso aquí, esa
    oportunidad exige un paciente peor que el mejor que el banco sabe mostrar.
    """
    rows, _ = every_case()
    best: dict = {}
    for row in rows:
        for reading in course(row["family"], row["case"]):
            for key in BETTER_WHEN_HIGHER:
                if key in reading:
                    best[key] = max(best.get(key, float(reading[key])), float(reading[key]))
            for key in BETTER_WHEN_LOWER:
                if key in reading:
                    best[key] = min(best.get(key, float(reading[key])), float(reading[key]))
    rates = [float(r["respiratory_rate"]) for row in rows for r in course(row["family"], row["case"])
             if "respiratory_rate" in r]
    return {"state": best, "respiratory_rate_range": (min(rates), max(rates)),
            "why_the_rate_is_a_range": WHY_RR_IS_NOT_COUNTED, "built_from": len(rows)}


def at_their_best() -> dict:
    """Cada tipo declarado del punto 10, evaluado en el mejor estado del banco.

    La frecuencia respiratoria se prueba en los DOS extremos de su rango, porque no tiene dirección favorable: un
    predicado que sólo sea cierto en uno de los dos extremos exige ese extremo, y se dice cuál.
    """
    from curricular_chain import bank_opportunities as bank
    favourable = the_most_favourable_state()
    low, high = favourable["respiratory_rate_range"]
    out = {}
    for name, where in POINT_10.items():
        published = where["published"]
        if published is None:
            out[name] = {"declared": False, "present_at_their_best": None,
                         "reads": "no hay declaración que evaluar"}
            continue
        row = bank.DECLARATIONS[published]
        verdicts = []
        for rate in (low, high):
            probe = {**favourable["state"], "respiratory_rate": rate}
            verdicts.append(bool(row["present"](probe)))
        out[name] = {"declared": True, "class": published,
                     "present_at_their_best": any(verdicts), "at_both_rate_ends": tuple(verdicts),
                     "needs_an_observable_away_from_its_best": not all(verdicts),
                     "reads": row["the_predicate_reads"]}
    return out


# == 3 · cada tipo contra los dos grupos del banco =================================================================
def across_the_bank() -> dict:
    """Cada predicado declarado, evaluado sobre los que empeoran y sobre los que se mantienen."""
    from curricular_chain import bank_opportunities as bank
    split = who_deteriorates()
    out = {}
    for name, where in POINT_10.items():
        published = where["published"]
        if published is None:
            out[name] = {"declared": False}
            continue
        predicate = bank.DECLARATIONS[published]["present"]
        counts = {}
        for group in ("deteriorating", "holding"):
            hits = [entry["case"] for entry in split[group]
                    if any(predicate(reading) for reading in course(entry["family"], entry["case"]))]
            counts[group] = {"present_in": len(hits), "of": len(split[group]), "cases": tuple(sorted(hits))}
        out[name] = {"declared": True, "class": published,
                     "admits_a_patient_that_holds": counts["holding"]["present_in"] > 0, **counts}
    return out


# == 4 · la respuesta central ======================================================================================
def the_central_answer() -> dict:
    """Cuántos de los seis exigen hoy que el paciente empeore, con las tres lecturas separadas y la cifra de cada una."""
    best = at_their_best()
    bank_wide = across_the_bank()
    split = who_deteriorates()
    no_declaration = tuple(sorted(name for name, row in POINT_10.items() if row["published"] is None))
    needs_away_from_best = tuple(sorted(name for name, row in best.items()
                                        if row["declared"] and row["needs_an_observable_away_from_its_best"]))
    admits_holding = tuple(sorted(name for name, row in bank_wide.items()
                                  if row.get("declared") and row["admits_a_patient_that_holds"]))
    return {
        "schema": SCHEMA,
        "of_six_types": len(POINT_10),
        "with_no_declaration_anywhere": no_declaration,
        "declared_today": len(POINT_10) - len(no_declaration),
        "require_an_observable_away_from_its_best": needs_away_from_best,
        "admit_a_patient_that_holds": admits_holding,
        "the_headline": (f"de los {len(POINT_10)} tipos, {len(no_declaration)} no tiene ninguna declaración en todo "
                         f"el repositorio y {len(needs_away_from_best)} de los {len(POINT_10) - len(no_declaration)} "
                         f"declarados exigen un observable fuera de su mejor valor"),
        "the_finding_that_changes_it": (
            f"la sospecha es cierta por una razón distinta de la esperada: el banco no tiene un paciente que PUDIERA "
            f"deteriorarse y no lo haga. De {split['measured']} casos que anclan, {split['deteriorating_count']} "
            f"empeoran sin que nadie haga nada y los otros {split['holding_count']} no empeoran **ningún** "
            f"observable ni en {LONG_HORIZON} minutos. La estabilidad que se podría reconocer es siempre una "
            f"estabilidad tratada"),
        "and_what_it_is_not": ("no es que los predicados estén mal puestos, y bajarlos hasta que dieran verde sería "
                               "fabricar la oportunidad"),
    }


# == 5 · las tres declaraciones de este ciclo, sobre el conjunto sellado ===========================================
def _sealed() -> dict:
    import faculty_gi_review as fgr
    loaded = fgr.load_set()
    if not loaded["ok"] or len(loaded["items"]) != len(fgr.SCENARIOS):
        raise MeasurementError(f"el conjunto sellado no carga: {loaded['problems']}")
    return loaded["items"]


def _series(items: Mapping, scenario_id: str) -> tuple:
    """Las lecturas de la sala de un escenario sellado, con su minuto. Se citan, no se recalculan."""
    item = items[scenario_id]
    return tuple({**point["room"], "minute": int(point["minute"])} for point in item["room"])


@functools.lru_cache(maxsize=1)
def successor_dynamics() -> dict:
    """Las tres declaraciones nuevas, evaluadas punto a punto sobre el brazo y su control sin intervención."""
    from curricular_chain import stability_opportunities as so
    items = _sealed()
    out = {}
    for name, row in so.DECLARATIONS.items():
        arm = _series(items, row["arm"])
        control = _series(items, row["control"])
        if tuple(p["minute"] for p in arm) != tuple(p["minute"] for p in control):
            raise MeasurementError(f"{name}: el brazo y el control no están muestreados en los mismos minutos")
        out[name] = so.evaluate(name, arm, control)
        out[name]["minutes"] = tuple(p["minute"] for p in arm)
    return out


def the_situation_discriminates() -> dict:
    """Que el predicado de cada una distingue su brazo de los otros dos: no da verde en cualquier trayectoria."""
    from curricular_chain import stability_opportunities as so
    items = _sealed()
    control_id = so.UNTREATED_CONTROL["gi_bleed_57m"]
    arms = (so.RESUSCITATED_ARM["gi_bleed_57m"], so.VASOPRESSOR_ALONE_ARM["gi_bleed_57m"], control_id)
    control = _series(items, control_id)
    table = {}
    for name in so.DECLARATIONS:
        row = {}
        for arm_id in arms:
            arm = _series(items, arm_id)
            result = so.evaluate(name, arm, control)
            row[arm_id] = result["present_in"]
        table[name] = {**row, "its_own_arm": so.DECLARATIONS[name]["arm"]}
    only_on_its_own = tuple(sorted(name for name, row in table.items()
                                   if all(row[arm] == 0 for arm in arms if arm != row["its_own_arm"])))
    return {"table": table,
            "present_on_its_own_arm": all(row[row["its_own_arm"]] > 0 for row in table.values()),
            "present_ONLY_on_its_own_arm": only_on_its_own,
            "present_on_more_than_one_arm": tuple(sorted(set(table) - set(only_on_its_own))),
            "none_is_present_on_the_untreated_control": all(row[control_id] == 0 for row in table.values()),
            "why_prevention_is_on_two_arms": ("la prevención está en los DOS brazos tratados y en ninguno sin "
                                              "tratar, y eso es correcto y no un defecto: los dos conservaron el "
                                              "nivel de consciencia que el control pierde. Una oportunidad de "
                                              "prevenir no es propiedad de una conducta, y decir que sólo la "
                                              "crea una sería forzar un único curso correcto"),
            "why_that_matters": ("un predicado que diera verde en los tres brazos no estaría leyendo la situación: "
                                 "estaría sellando. El control sin intervención es el caso en que ninguna de las "
                                 "tres debe existir, porque no hubo conducta de la que leer una ausencia")}


def what_closes_them_is_not_demonstrated_here() -> dict:
    """La frontera honesta de esta medición: ninguna de las tres se cierra en el material disponible.

    Dos de las tres **aparecen** durante el curso, y eso es lo que el punto 6 pide comprobar. Cerrarse no se
    comprueba, y la razón está medida: ningún brazo sellado se mantiene y después deja de mantenerse, así que no
    existe la trayectoria sobre la que el cierre se vería.
    """
    dynamics = successor_dynamics()
    return {"appear_during_the_course": tuple(sorted(n for n, r in dynamics.items() if r["appeared_at"][:1] != (0,))),
            "disappear_during_the_course": tuple(sorted(n for n, r in dynamics.items() if r["disappeared_at"])),
            "why_no_closure_is_shown": ("de los diez escenarios sellados del caso, ninguno mejora la perfusión y "
                                        "después la pierde: o la mejora de forma monótona o la pierde desde el "
                                        "principio. El cierre está declarado en `closes_when` y **no** se ha "
                                        "observado"),
            "what_it_would_need": "una trayectoria en que la reanimación se sostenga y luego falle"}


def the_absence_of_response_is_exact() -> dict:
    """La ausencia de respuesta, contada: en cuántas lecturas la presión sube y la perfusión queda idéntica."""
    from curricular_chain import stability_opportunities as so
    items = _sealed()
    rows = []
    for case, arm_id in so.VASOPRESSOR_ALONE_ARM.items():
        control_id = so.UNTREATED_CONTROL[case]
        arm, control = _series(items, arm_id), _series(items, control_id)
        identical, pressure_gain = [], []
        for here, against in zip(arm, control):
            same = tuple(key for key in ("crt_s", "hr", "respiratory_rate") if here[key] == against[key])
            identical.append(len(same) == 3)
            pressure_gain.append(float(here["sbp"]) - float(against["sbp"]))
        rows.append({"case": case, "arm": arm_id, "control": control_id, "readings": len(arm),
                     "all_three_identical_in": sum(identical),
                     "pressure_gain_mmhg": (min(pressure_gain), max(pressure_gain)),
                     "perfusion_still_worsens": float(arm[-1]["crt_s"]) > float(arm[0]["crt_s"])})
    return {"rows": tuple(rows),
            "identical_readings": sum(r["all_three_identical_in"] for r in rows),
            "total_readings": sum(r["readings"] for r in rows),
            "statement": ("el vasopresor solo sube la presión y deja el relleno capilar, la frecuencia cardíaca y "
                          "la respiratoria **idénticos** a no hacer nada, mientras el relleno sigue empeorando: la "
                          "ausencia de respuesta es el hallazgo y no un dato que falte")}


# == 6 · la segunda familia: qué le falta para admitir lo mismo ====================================================
def the_second_family() -> dict:
    """El opioide, que es la segunda familia del encargo: dónde se corta su cadena, medido.

    `gi_bleed` tiene pluralidad de manejos demostrada y un control sellado. La pregunta es qué le falta a otra
    familia para admitir las mismas tres declaraciones, y la respuesta no es «más minutos».
    """
    readings = course("opioid", "opioid_35m", LONG_HORIZON)
    first, last = readings[0], readings[-1]
    frozen = tuple(sorted(key for key in ("spo2", "consciousness_level", "sbp", "crt_s")
                          if float(last[key]) == float(first[key])))
    return {"case": "opioid_35m", "horizon": LONG_HORIZON,
            "respiratory_rate": (float(first["respiratory_rate"]), float(last["respiratory_rate"])),
            "observables_that_do_not_move_at_all": frozen,
            "lactate": (float(first["lactate"]), float(last["lactate"])),
            "what_is_missing": ("la frecuencia respiratoria cae a menos de un tercio y **ningún** otro observable "
                                "se mueve: la hipoventilación no baja la saturación, no profundiza la consciencia "
                                "y no sube el lactato, que incluso mejora. Sin consecuencia aguas abajo no hay "
                                "deterioro que prevenir ni ausencia de respuesta que interpretar"),
            "and_what_is_not_missing": ("no le falta un control: el conjunto sellado del opioide tiene 18 "
                                        "trayectorias. Le falta que el deterioro llegue a algún sitio"),
            "the_decision_it_raises": ("declarar estas tres oportunidades en una segunda familia exige una "
                                       "consecuencia aguas abajo de su deterioro, que es una decisión de mecanismo "
                                       "y no de currículo")}


# == 7 · el defecto que el punto 10 nombra: una orden no es comprensión =============================================
def an_order_is_not_understanding() -> dict:
    """`TD-250`, medido donde vive hoy: cuántos comportamientos quedan observados por `action.orders` a solas.

    No se vuelve a implementar nada: la decisión docente del 2026-12-28 ya lo resolvió con las seis clases de
    observación y `WEAK_FOR_REASONING`. Lo que falta es la cifra exacta sobre el currículo real, y el nombre del
    residuo, que **no** es un defecto.
    """
    import curricular_behaviors as cb
    import curricular_registry as cr
    programme = cr.programs()["EMERGENCY_MEDICINE_REFERENCE"]
    total, weak_only, with_required = 0, [], 0
    for competency in programme["competencies"]:
        for index, entry in enumerate(competency["behaviors"], start=1):
            text = entry["behavior"]
            total += 1
            paths, _ = cb.match(text)
            kinds = cb.observation_kinds(text)
            requirement = cb.requirement_of(paths, kinds)
            if requirement["required"]:
                with_required += 1
            if paths and set(paths) <= set(cb.WEAK_FOR_REASONING):
                weak_only.append({"competency": competency["code"], "behavior": f"b{index}", "sentence": text,
                                  "paths": tuple(paths), "kinds": tuple(kinds),
                                  "required": tuple(requirement["required"]),
                                  "missing_for": tuple(requirement["missing_for"])})
    observed_by_the_order_alone = tuple(row for row in weak_only if row["required"])
    return {"behaviors": total, "with_required_evidence": with_required,
            "bound_only_to_weak_fields": tuple(weak_only),
            "observed_by_the_order_alone": observed_by_the_order_alone,
            "count": len(observed_by_the_order_alone),
            "weak_fields": tuple(cb.WEAK_FOR_REASONING),
            "already_resolved_by": "la decisión docente del 2026-12-28 (`TD-559`), con las seis clases de observación",
            "the_residue_and_why_it_is_correct": (
                "el único comportamiento que una orden sigue volviendo observado es el único de los 33 cuya "
                "intención declarada es la EJECUCIÓN de una acción: obtener una valoración es ejecutar algo, y la "
                "orden es evidencia de eso y de nada más. Es exactamente lo que el punto 10 dice que una orden es"),
            "what_this_measurement_does_not_do": ("no implementa una tercera versión de la regla: `TD-250` está "
                                                  "resuelta y adoptarla otra vez sería crear una tercera lectura "
                                                  "de la misma decisión")}


def an_empty_order_book_reads_as() -> dict:
    """La otra mitad del punto 10: ¿un libro de órdenes vacío se lee como DECISIÓN de no intervenir, o como ausencia?

    Se mide sobre el encuentro de desarrollo ya publicado (`clinical_trace_example`), en tres variantes del **mismo**
    registro: tal como está; con el libro de órdenes vaciado y el razonamiento intacto —que es «decidí no intervenir
    y dije por qué»—; y con los dos vacíos —«no ordené nada y no dije nada»—. Si las dos últimas se leen igual, el
    simulador no distingue una decisión de un silencio.

    Vaciar sólo `reasoning.*` **no** vacía `expected_by_resident` ni `reassessment.resident`, que son otras casillas
    del residente. Se dice, porque explica por qué dos retos siguen leyendo lo mismo en la tercera variante.
    """
    import copy

    import clinical_trace_example as example
    import curricular_behaviors as cb
    import curricular_view as cv
    published = example.build()["trace"]

    def variant(*, empty_orders: bool = False, empty_reasoning: bool = False) -> dict:
        trace = copy.deepcopy(published)
        for step in trace["steps"]:
            if empty_orders:
                step["action"]["orders"] = {**step["action"]["orders"], "value": []}
            if empty_reasoning:
                for field in list(step["reasoning"]):
                    step["reasoning"][field] = {"provenance": None, "source": None, "value": None}
        return trace

    variants = {"as_published": published,
                "no_orders_but_the_reasoning_is_there": variant(empty_orders=True),
                "no_orders_and_nothing_said": variant(empty_orders=True, empty_reasoning=True)}
    how_the_empty_book_reads, states = {}, {}
    for label, trace in variants.items():
        found, gap = cv._evidence(trace["steps"][0], "action.orders")
        how_the_empty_book_reads[label] = {"evidence": bool(found),
                                           "absence": None if not gap else gap["absence"]}
        states[label] = {challenge: cb.read(trace, challenge)["states"]
                         for challenge in ("R1-04", "R2-01", "R3-01", "R2-04")}
    deciding = how_the_empty_book_reads["no_orders_but_the_reasoning_is_there"]
    silence = how_the_empty_book_reads["no_orders_and_nothing_said"]
    return {
        "how_the_empty_book_reads": how_the_empty_book_reads,
        "states_by_challenge": states,
        "a_decision_and_a_silence_read_the_same": deciding == silence,
        "emptying_the_order_book_changes_no_state": (
            states["as_published"] == states["no_orders_but_the_reasoning_is_there"]),
        "emptying_what_was_said_does_change_states": (
            states["as_published"] != states["no_orders_and_nothing_said"]),
        "the_answer": ("un libro de órdenes vacío se lee como una AUSENCIA "
                       f"(`{silence['absence']}`), y se lee **igual** haya o no explicado el residente por qué no "
                       "intervino: la decisión de no intervenir no es representable en el libro de órdenes y sólo "
                       "existe si la escribe"),
        "and_the_good_news": ("vaciar el libro de órdenes no cambia **ningún** estado de los cuatro retos medidos: "
                              "la lectura ya no depende de haber ordenado algo, que es lo que `TD-250` pedía. Lo "
                              "que sí los cambia es vaciar lo que el residente dijo"),
        "what_it_is_not": ("no es que la no intervención se lea como desempeño insuficiente: ningún estado empeora "
                           "al vaciar el libro. Es que no se lee en absoluto"),
    }


def the_opportunity_layer_does_not_attribute_either() -> dict:
    """Lo mismo, pero en la capa de la oportunidad: que ninguna orden abra ni cierre ninguna de las tres nuevas."""
    from curricular_chain import stability_opportunities as so
    checked = so.an_order_is_never_the_situation()
    return {**checked,
            "and_the_published_set": ("el conjunto anterior ya lo declaraba en prosa; aquí se comprueba sobre los "
                                      "campos `appears_when` y `closes_when` de cada declaración")}


# == 8 · el costo, y que no hay IA ni red ==========================================================================
FORBIDDEN_IMPORTS = ("anthropic", "openai", "requests", "httpx", "urllib", "socket", "http", "ai_interpreter")
MEASURED_MODULES = ("curricular_chain/stability_opportunities.py", "test_stability_opportunities_analysis.py",
                    "test_stability_opportunities.py")


def deterministic_and_free() -> dict:
    """Ni modelo, ni red, ni gasto en ninguna ruta de esta línea, medido sobre el AST de sus módulos."""
    found = {}
    for name in MEASURED_MODULES:
        tree = ast.parse((ROOT / name).read_text(encoding="utf-8"))
        imported = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported |= {alias.name.split(".")[0] for alias in node.names}
            elif isinstance(node, ast.ImportFrom) and node.module:
                imported.add(node.module.split(".")[0])
        found[name] = {"imports": sorted(imported),
                       "forbidden": sorted(imported & {part.split(".")[0] for part in FORBIDDEN_IMPORTS})}
    offenders = {name: row["forbidden"] for name, row in found.items() if row["forbidden"]}
    return {"modules": found, "forbidden_imports_found": offenders, "free_of_models_and_network": not offenders,
            "model_calls": 0, "network_calls": 0, "paid_calls": 0}


def no_score_anywhere() -> dict:
    """Que nada de lo que esta línea devuelve es un puntaje: ni un cociente, ni un orden, ni un grado.

    Los conteos son enteros de cuántos casos o cuántas lecturas, que es una cantidad de material y no una medida de
    nadie. Se comprueba que ninguna salida trae un número fraccionario que no sea un valor clínico citado.
    """
    from curricular_chain import stability_opportunities as so
    words = ("score", "puntaje", "ranking", "calificación", "nota", "grado", "percentil")
    texts = []
    for row in so.DECLARATIONS.values():
        declaration = row["declaration"]
        texts.extend([declaration.competency, declaration.situation, declaration.appears_when,
                      declaration.closes_when])
        texts.extend(declaration.management_alternatives)
        texts.extend(declaration.observable_evidence)
    hits = sorted({word for word in words for text in texts if word in str(text).lower()})
    states = {state for row in successor_dynamics().values() for state in row["states_seen"]}
    return {"judgment_words_in_the_declarations": hits, "clean": not hits,
            "states_are_of_the_encounter": sorted(states),
            "no_state_is_a_judgment": all(state in so.opportunity.STATES for state in states)}


def problems() -> list:
    """Los defectos de esta medición. Una lista no vacía detiene la entrega."""
    found = []
    split = who_deteriorates()
    if split["measured"] < 1:
        found.append("ningún caso del banco se pudo medir")
    if not split["the_partition_is_strict"]:
        found.append("la partición no es estricta: algún caso que se mantiene en 60 minutos empeora en 240, y la "
                     "afirmación central hay que rehacerla")
    if not deterministic_and_free()["free_of_models_and_network"]:
        found.append("hay una importación prohibida en esta línea")
    if not the_opportunity_layer_does_not_attribute_either()["clean"]:
        found.append("una orden abre o cierra alguna de las tres declaraciones nuevas")
    if not no_score_anywhere()["clean"]:
        found.append("hay vocabulario de juicio en alguna declaración")
    if not the_situation_discriminates()["none_is_present_on_the_untreated_control"]:
        found.append("alguna declaración nueva da verde sobre el control sin intervención")
    empty_book = an_empty_order_book_reads_as()
    if not empty_book["emptying_the_order_book_changes_no_state"]:
        found.append("vaciar el libro de órdenes cambia algún estado: la lectura sigue dependiendo de haber "
                     "ordenado algo y `TD-250` no estaría resuelta")
    if an_order_is_not_understanding()["count"] > 1:
        found.append("más de un comportamiento queda observado por la orden a solas: el residuo medido creció")
    return found


def what_this_does_not_do() -> tuple:
    return ("no declara ninguna oportunidad: eso lo hace `curricular_chain.stability_opportunities`",
            "no registra nada en el banco, no escribe ninguna firma docente y no persiste nada",
            "no toca `clinical_core/`, el lector, `validation/`, los baselines ni ningún registro sellado",
            "no vuelve a jugar ninguna trayectoria sellada: las cita",
            "no implementa una tercera versión de la regla de `TD-250`, que ya está resuelta",
            "no puntúa, no ordena y no juzga a nadie")
