"""Las tres afirmaciones del mandato del 2026-12-30 sobre la cobertura curricular, MEDIDAS una por una.

EL ENCARGO, LITERAL
-------------------
«Reconcilia `TD-250`, `TD-531` y sus sucesores: las órdenes demuestran ejecución pero no comprensión causal; la
priorización no equivale a razonamiento; la reevaluación no equivale a comprensión. **No infles la cobertura
curricular para reducir el número de huecos.** La oportunidad educativa **no debe depender exclusivamente de que un
observable cambie**.»

Son **cuatro** enunciados y el repositorio los trata como si fueran uno. `TD-559` declaró `TD-250` resuelta y
`TD-560` declaró `TD-531` resuelta, con su código en el árbol:
`curricular_behaviors.WEAK_FOR_REASONING == ("priority", "action.orders")` y
`curricular_gap_kind.classify_binding`. Esta capa **no cree esa declaración ni la niega**: la mide enunciado por
enunciado, sobre los 33 comportamientos, y dice cuál de los cuatro está implementado y cuál no.

QUÉ ES UNA AFIRMACIÓN AQUÍ, Y POR QUÉ SE DERIVA
-----------------------------------------------
Cada afirmación del mandato nombra una **clase de campo** y dice que esa clase no basta para una **clase de
observación** que exige razonamiento. El repositorio ya tiene las dos cosas declaradas
(`curricular_behaviors.EVIDENCE_OF_THE_KIND` y `REQUIRES_REASONING`), así que cada afirmación se contesta
**derivando** si los campos que nombra están en `WEAK_FOR_REASONING`. No hay tabla escrita a mano: si alguien
cambia el conjunto débil, la respuesta de esta capa cambia sola.

LO QUE ESTA CAPA NO HACE, Y NO PUEDE HACER
-------------------------------------------
* **No adopta nada.** Ni la regla conjuntiva de `TD-250`, ni la extensión del conjunto débil que la tercera
  afirmación pediría. Las dos se **miden**: `coverage_under(...)` devuelve los conteos que resultarían y declara
  `adopted: False`. Ninguna pantalla, ningún módulo de producción y ninguna otra prueba leen esta capa.
* **No escribe ningún número en ningún lado.** No persiste, no aprueba ningún marco, no concede ninguna etapa y no
  produce ni un puntaje: `score_problems` recorre la salida entera y pide cero.
* **No infla la cobertura.** La única dirección en la que esta medición puede mover el conteo es hacia **abajo**, y
  eso se comprueba: `coverage_under` nunca devuelve más vinculados que la lectura publicada.
* **No usa IA.** Aquí no se importa ningún proveedor ni se llama a ningún modelo.

EL PREFIJO `test_` ES LA BARRERA. Esta capa lee `curricular_behaviors`, que es producción, y nunca al revés; que la
aplicación no la alcance lo fija `test_the_application_reaches_no_analysis_harness.py`, no un comentario.
"""
from __future__ import annotations

from typing import Any, Mapping, Sequence

import competency_mapping as cm
import curricular_behaviors as cb
import curricular_gap_kind as gk

VERSION = "CR-1"
NOT_APPROVED = cb.PROPOSED

# == 1 · las cuatro afirmaciones del mandato =======================================================================
ORDERS_ARE_NOT_UNDERSTANDING = "ORDERS_SHOW_EXECUTION_NOT_CAUSAL_UNDERSTANDING"
PRIORITY_IS_NOT_REASONING = "PRIORITIZATION_IS_NOT_REASONING"
REASSESSMENT_IS_NOT_UNDERSTANDING = "REASSESSMENT_IS_NOT_UNDERSTANDING"
OPPORTUNITY_IS_NOT_A_CHANGED_OBSERVABLE = "AN_EDUCATIONAL_OPPORTUNITY_DOES_NOT_DEPEND_ONLY_ON_A_CHANGED_OBSERVABLE"

CLAIMS: tuple = (ORDERS_ARE_NOT_UNDERSTANDING, PRIORITY_IS_NOT_REASONING, REASSESSMENT_IS_NOT_UNDERSTANDING,
                 OPPORTUNITY_IS_NOT_A_CHANGED_OBSERVABLE)

#: Qué campos del registro nombra cada afirmación. Los nombres de campo NO se inventan: son los que
#: `curricular_behaviors.EVIDENCE_OF_THE_KIND` ya asigna a la clase de observación de la que habla la afirmación, y
#: una prueba lo comprueba clase por clase en vez de confiar en esta tabla.
KIND_OF_THE_CLAIM: dict = {
    ORDERS_ARE_NOT_UNDERSTANDING: cb.EXECUTION,
    PRIORITY_IS_NOT_REASONING: cb.PRIORITIZATION,
    REASSESSMENT_IS_NOT_UNDERSTANDING: cb.REASSESSMENT,
}

#: La cuarta no habla de un campo: habla de **cuándo se ofrece una ocasión**. Se mide aparte, en §5.
CLAIM_IS_ABOUT_AN_OCCASION = (OPPORTUNITY_IS_NOT_A_CHANGED_OBSERVABLE,)

IMPLEMENTED = "IMPLEMENTED_THE_FIELDS_IT_NAMES_ARE_WEAK_FOR_REASONING"
NOT_IMPLEMENTED = "NOT_IMPLEMENTED_THE_FIELDS_IT_NAMES_STILL_SATISFY_A_REASONING_BEHAVIOR"
MEASURED_ELSEWHERE = "MEASURED_ELSEWHERE_IT_IS_NOT_ABOUT_A_FIELD"


def fields_of_the_claim(claim: str) -> tuple:
    """Los campos del registro de los que habla una afirmación, **leídos** del mapa del repositorio."""
    kind = KIND_OF_THE_CLAIM.get(str(claim))
    if kind is None:
        return ()
    return tuple(cb.EVIDENCE_OF_THE_KIND.get(kind) or ())


def claims() -> dict:
    """Cada afirmación del mandato, con los campos que nombra y si el código la implementa hoy.

    `IMPLEMENTED` no significa «correcta»: significa que los campos que la afirmación nombra están en
    `WEAK_FOR_REASONING`, de modo que un comportamiento que pretende razonamiento no puede quedar observado sólo
    por ellos. Lo contrario tampoco es un fallo del código: es un enunciado del mandato que el código todavía no
    aplica, y decirlo es el encargo.
    """
    weak = set(cb.WEAK_FOR_REASONING)
    rows = []
    for claim in CLAIMS:
        if claim in CLAIM_IS_ABOUT_AN_OCCASION:
            rows.append({"claim": claim, "about": "AN_OCCASION_NOT_A_FIELD", "fields": (),
                         "state": MEASURED_ELSEWHERE, "measured_by": "occasions_do_not_depend_on_a_change()"})
            continue
        fields = fields_of_the_claim(claim)
        covered = tuple(f for f in fields if f in weak)
        rows.append({"claim": claim, "about": KIND_OF_THE_CLAIM[claim], "fields": fields,
                     "fields_already_weak": covered,
                     "fields_still_strong": tuple(f for f in fields if f not in weak),
                     "state": IMPLEMENTED if fields and len(covered) == len(fields) else NOT_IMPLEMENTED})
    return {
        "version": VERSION, "weak_for_reasoning_today": tuple(cb.WEAK_FOR_REASONING),
        "requires_reasoning": tuple(cb.REQUIRES_REASONING), "claims": rows,
        "implemented": tuple(row["claim"] for row in rows if row["state"] == IMPLEMENTED),
        "not_implemented": tuple(row["claim"] for row in rows if row["state"] == NOT_IMPLEMENTED),
        "what_this_is_not": ("Una aprobación ni un rechazo de ninguna afirmación. Es la medición de cuáles de ellas "
                             "el código de hoy aplica, hecha sobre las propias declaraciones del repositorio."),
        "approval": NOT_APPROVED,
    }


# == 2 · la lectura de hoy, y la misma lectura bajo otro conjunto débil =============================================
def challenge_ids() -> tuple:
    """Los desafíos que declaran comportamientos observables, en el orden en que el mapeo los trae."""
    return tuple(key for key, value in cm.CHALLENGE_MAPPINGS.items() if value.get("observable_behaviors"))


def bindings() -> list:
    """Los 33 comportamientos del currículo, tal como `curricular_behaviors` los vincula. No se recalcula ninguno."""
    found = []
    for challenge in challenge_ids():
        found += list(cb.bindings_of(challenge))
    return found


def _split_under(paths: Sequence[str], kinds: Sequence[str], weak: Sequence[str]) -> dict:
    """La MISMA regla de `curricular_behaviors.requirement_of`, con el conjunto débil como parámetro.

    No es una segunda regla: con `weak = cb.WEAK_FOR_REASONING` tiene que dar exactamente lo que da la de
    producción, y una prueba lo comprueba comportamiento por comportamiento. Parametrizarla es lo único que
    permite medir una alternativa sin adoptarla.
    """
    rutas = [str(p) for p in paths or ()]
    clases = tuple(kinds or ())
    flojos = set(str(w) for w in weak or ())
    de_razonamiento = [c for c in clases if c in cb.REQUIRES_REASONING]
    if not de_razonamiento:
        return {"required": tuple(rutas), "corroborating": (), "missing_for": (), "would_carry_it": ()}
    exigidos = tuple(r for r in rutas if r not in flojos)
    corroborantes = tuple(r for r in rutas if r in flojos)
    if exigidos:
        return {"required": exigidos, "corroborating": corroborantes, "missing_for": (), "would_carry_it": ()}
    faltan = tuple(de_razonamiento)
    return {"required": (), "corroborating": corroborantes, "missing_for": faltan,
            "would_carry_it": tuple(sorted({r for c in faltan for r in cb.EVIDENCE_OF_THE_KIND[c] if r}))}


def coverage_under(weak: Sequence[str] | None = None) -> dict:
    """La cobertura curricular con este conjunto de campos débiles para razonamiento. `None` = el publicado.

    Devuelve los conteos y, comportamiento por comportamiento, si cambia y por qué. **No adopta nada**: ningún
    módulo de producción lee esta función y ningún conteo publicado se mueve por llamarla.
    """
    flojos = tuple(cb.WEAK_FOR_REASONING if weak is None else weak)
    rows = []
    for item in bindings():
        hoy = bool(item["bound"])
        split = _split_under(item["reads"], item["observation_kinds"], flojos)
        atado = bool(split["required"]) if item["observation_kinds"] else bool(item["reads"])
        rows.append({
            "behavior_id": item["behavior_id"], "behavior": item["behavior"],
            "observation_kinds": list(item["observation_kinds"]), "reads": list(item["reads"]),
            "bound_as_published": hoy, "bound_under_this_weak_set": atado,
            "required_under_this_weak_set": list(split["required"]),
            "corroborating_under_this_weak_set": list(split["corroborating"]),
            "missing_evidence_for": list(split["missing_for"]),
            "would_carry_it": list(split["would_carry_it"]),
            "changes": hoy != atado,
        })
    bound = [row for row in rows if row["bound_under_this_weak_set"]]
    gaps = [row for row in rows if not row["bound_under_this_weak_set"]]
    return {
        "version": VERSION, "weak_for_reasoning": flojos, "is_the_published_set": flojos == tuple(cb.WEAK_FOR_REASONING),
        "behaviors": len(rows), "bound": len(bound), "gaps": len(gaps),
        "bound_as_published": len([row for row in rows if row["bound_as_published"]]),
        "gaps_as_published": len([row for row in rows if not row["bound_as_published"]]),
        "behaviors_that_change": [row["behavior_id"] for row in rows if row["changes"]],
        "rows": rows, "adopted": False,
        "what_this_is_not": ("Una propuesta de cambiar los conteos publicados. Es lo que esos conteos serían si el "
                             "conjunto débil fuese éste, medido sobre los mismos 33 comportamientos."),
        "approval": NOT_APPROVED,
    }


#: El conjunto débil que el repositorio publicaba ANTES de la decisión del 2026-12-30, escrito aquí para que el
#: ANTES se pueda **volver a medir** y no sólo citar: `coverage_under` toma el conjunto como parámetro, así que con
#: éste devuelve la cobertura publicada entonces, con el código de hoy. No es una expectativa ni una alternativa
#: viva: ningún módulo lo lee y nada lo puede seleccionar.
WEAK_BEFORE_THE_2026_12_30_DECISION: tuple = ("priority", "action.orders")


def the_third_claim() -> dict:
    """La tercera afirmación del mandato, **ya aplicada**, con su antes y su después medidos sobre los mismos 33.

    «Registrar una decisión o una reevaluación no demuestra que el residente comprende sus consecuencias.» Hasta el
    2026-12-30 el código aplicaba dos de las tres: `WEAK_FOR_REASONING` era una lista escrita a mano con `priority` y
    `action.orders`, y los dos campos de la reevaluación seguían **fuertes**, de modo que un comportamiento que
    pretendía razonamiento causal podía quedar observado sólo por la casilla de la reevaluación (`TD-836`).

    Hoy el conjunto se **deriva**: es débil todo campo declarado para una clase que no exige razonamiento. Esta
    función mide las dos lecturas —la de antes y la de ahora— con el **mismo** código y los **mismos** 33
    comportamientos, para que la consecuencia se vea y no haya que creerla: **los huecos suben**.
    """
    antes = coverage_under(WEAK_BEFORE_THE_2026_12_30_DECISION)
    hoy = coverage_under(None)
    movidos = [row for row in hoy["rows"]
               if row["behavior_id"] in {item["behavior_id"] for item in antes["rows"]
                                         if item["bound_under_this_weak_set"]}
               and not row["bound_under_this_weak_set"]]
    return {
        "version": VERSION, "claim": REASSESSMENT_IS_NOT_UNDERSTANDING,
        "weak_for_reasoning_before": WEAK_BEFORE_THE_2026_12_30_DECISION,
        "weak_for_reasoning_today": tuple(cb.WEAK_FOR_REASONING),
        "it_is_now_derived_not_listed": tuple(cb.WEAK_FOR_REASONING) == tuple(
            path for kind, paths in cb.EVIDENCE_OF_THE_KIND.items()
            if kind not in cb.REQUIRES_REASONING for path in paths),
        "bound_before": antes["bound"], "gaps_before": antes["gaps"],
        "bound_today": hoy["bound"], "gaps_today": hoy["gaps"],
        "behaviors_that_changed": [row["behavior_id"] for row in movidos],
        "why_each_changed": [
            {"behavior_id": row["behavior_id"], "behavior": row["behavior"],
             "observation_kinds": row["observation_kinds"], "reads": row["reads"],
             "its_only_required_fields_before": [p for p in row["reads"]
                                                 if p not in WEAK_BEFORE_THE_2026_12_30_DECISION],
             "missing_evidence_for": row["missing_evidence_for"],
             "would_carry_it": row["would_carry_it"]}
            for row in movidos],
        "the_coverage_moves_down_only": hoy["bound"] <= antes["bound"],
        "adopted": True,
        "and_the_gaps_rose": hoy["gaps"] > antes["gaps"],
        "what_it_does_not_do": ("No retira la evidencia de un comportamiento que pretende SÓLO reevaluación: la "
                               "casilla de la reevaluación sigue siendo la evidencia de su clase. Lo que ya no "
                               "hace es volver observado el razonamiento causal de un comportamiento que no lleva "
                               "ninguna palabra del residente sobre el problema."),
        "approval": NOT_APPROVED,
    }


# == 3 · la degeneración que `TD-250` midió, vuelta a medir hoy ======================================================
OBSERVED_FROM_A_WEAK_FIELD_ALONE = "A_REASONING_BEHAVIOR_WHOSE_ONLY_REQUIRED_FIELD_IS_A_WEAK_ONE"
#: Las dos reglas, y la diferencia entre ellas es exactamente lo que `TD-250` resolvió.
RULE_OF_REQUIRED_FIELDS = "THE_DECISION_IS_TAKEN_ON_THE_REQUIRED_FIELDS"
RULE_ANY_BOUND_FIELD = "ANY_BOUND_FIELD_SATISFIES_IT_WHICH_IS_THE_READING_BEFORE_TD_250"


def degeneration_today(*, rule: str = RULE_OF_REQUIRED_FIELDS) -> dict:
    """Comportamientos que pretenden razonamiento y a los que un campo débil, solo, les bastaría.

    Es la degeneración de `TD-250` --«tres comportamientos quedan `OBSERVED` por `action.orders` con nada
    expresado»-- medida sobre el árbol de hoy. El conteo se **deriva**, de modo que vuelve a abrirse solo si vuelve
    a haber uno.

    Con `rule=RULE_ANY_BOUND_FIELD` se mide la lectura ANTERIOR a `TD-250`, donde la evidencia en cualquiera de los
    campos vinculados bastaba: ése es el control positivo, y es material real, no un caso inventado.
    """
    flojos = set(cb.WEAK_FOR_REASONING)
    rows = []
    for item in bindings():
        kinds = set(item["observation_kinds"])
        de_razonamiento = sorted(kinds & set(cb.REQUIRES_REASONING))
        if not de_razonamiento:
            continue
        if rule == RULE_ANY_BOUND_FIELD:
            # cualquiera de los campos vinculados bastaba, asi que basta que uno sea debil
            debiles = sorted(set(item["reads"]) & flojos)
            if debiles:
                rows.append({"behavior_id": item["behavior_id"], "behavior": item["behavior"],
                             "observation_kinds": de_razonamiento, "a_weak_field_would_suffice": debiles,
                             "kind": OBSERVED_FROM_A_WEAK_FIELD_ALONE})
            continue
        required = set(item["reads_required"])
        if required and required <= flojos:
            rows.append({"behavior_id": item["behavior_id"], "behavior": item["behavior"],
                         "observation_kinds": de_razonamiento, "a_weak_field_would_suffice": sorted(required),
                         "kind": OBSERVED_FROM_A_WEAK_FIELD_ALONE})
    return {"version": VERSION, "rule": rule, "weak_for_reasoning": tuple(sorted(flojos)),
            "count": len(rows), "rows": rows, "closed": not rows,
            "what_closed_it": ("Decisión docente del 2026-12-28 sobre `TD-250`, aplicada por `observation_kinds` y "
                               "`requirement_of`: la decisión se toma sobre los campos EXIGIDOS."),
            "approval": NOT_APPROVED}


def degeneration_positive_control() -> dict:
    """EL CONTROL POSITIVO: la MISMA medición bajo la regla anterior a `TD-250`, sobre los mismos 33.

    Un detector que nunca dispara no demuestra nada. Aquí dispara sobre material real: los comportamientos a los
    que, antes de la decisión del 2026-12-28, una orden o una prioridad les bastaban.
    """
    return degeneration_today(rule=RULE_ANY_BOUND_FIELD)


# == 4 · la regla conjuntiva de `TD-250`, medida y no adoptada =======================================================
def the_conjunctive_rule() -> dict:
    """Qué comportamientos exigirían evidencia en VARIOS campos a la vez si la regla fuese conjuntiva.

    La regla, tal como `docs/PHASE3_CURRICULUM_NOT_A_CHECKLIST.md` §7 la define: «evidencia en **todos** los campos
    vinculados». Aquí se mide su **alcance estructural** —a cuántos comportamientos afectaría y a cuáles— sin
    ninguna lectura de encuentro, porque el alcance no depende de qué escribió nadie: depende de cuántos campos
    nombra cada vínculo. `test_curricular_strategy_space_analysis.strict_reading` ya mide su efecto sobre una
    lectura concreta y **no se rehace**.
    """
    rows = []
    for item in bindings():
        required = list(item["reads_required"])
        if len(required) > 1:
            rows.append({"behavior_id": item["behavior_id"], "behavior": item["behavior"],
                         "required": required, "fields_that_would_all_be_needed": len(required)})
    return {
        "version": VERSION, "rule": "EVIDENCE_IN_EVERY_BOUND_FIELD",
        "source": "docs/PHASE3_CURRICULUM_NOT_A_CHECKLIST.md §7 (`TD-250`)",
        "behaviors_with_more_than_one_required_field": len(rows), "rows": rows,
        "behaviors": len(bindings()),
        "effect_on_a_concrete_reading": ("test_curricular_strategy_space_analysis.strict_reading, que ya existe y "
                                         "no se rehace aquí."),
        "adopted": False,
        "why_not_adopted": ("Es decisión docente: cambiarla mueve los conteos publicados de comportamientos "
                            "vinculados y de huecos. El encargo lo dice con todas las letras."),
        "approval": NOT_APPROVED,
    }


# == 5 · la cuarta afirmación: la ocasión no depende de que un observable cambie =====================================
#: Los prefijos del registro que llevan un valor que el ENCUENTRO movió. No son de esta capa: se **filtran** de
#: `curricular_behaviors.CONTEXT_PREFIXES`, que es la separación real, quedándose con los que son un observable del
#: paciente y no material que el encuentro entregó o información que estaba a la vista.
OBSERVABLE_PREFIXES: tuple = tuple(prefix for prefix in cb.CONTEXT_PREFIXES
                                   if prefix.startswith("observed.") or prefix.startswith("state_"))


def occasions_do_not_depend_on_a_change() -> dict:
    """Si la observabilidad de un comportamiento, o la ocasión de una casilla, dependen de que algo cambie.

    Dos mediciones distintas, porque son dos mecanismos distintos:

    * **los 33 comportamientos**: ninguno puede exigir evidencia en un camino de `observed.*`, porque esos caminos
      son CONTEXTO (`cb.CONTEXT_PREFIXES`) y `bindings_of` los separa antes de decidir. Se mide en vez de
      suponerse;
    * **las casillas de captura con compuerta**: su ocasión se mide sobre el reloj y el libro de órdenes, nunca
      sobre un valor que se mueva. Se comprueba sobre el código de cada una, leyendo su propia regla.
    """
    rows = []
    for item in bindings():
        tocados = [p for p in item["reads_required"] if any(p.startswith(prefix) for prefix in OBSERVABLE_PREFIXES)]
        if tocados:
            rows.append({"behavior_id": item["behavior_id"], "required_paths_that_are_an_observable": tocados})
    return {
        "version": VERSION, "claim": OPPORTUNITY_IS_NOT_A_CHANGED_OBSERVABLE,
        "behaviors": len(bindings()),
        "behaviors_whose_required_evidence_is_an_observable": len(rows), "rows": rows,
        "observable_prefixes": OBSERVABLE_PREFIXES,
        "why_zero_is_structural": ("`curricular_behaviors.CONTEXT_PREFIXES` incluye `observed.` y `state_`, y "
                                   "`bindings_of` manda todo camino con esos prefijos a `context`, que nunca "
                                   "vuelve observado un comportamiento. No es una lista: es la separación."),
        "the_opportunity_itself": ("`observation_opportunities.resolve` lee la declaración congelada CON el "
                                   "encuentro (DF-1, 2026-09-27) y la firma docente que la revisó. No mira ningún "
                                   "valor del paciente, ni antes ni después."),
        "approval": NOT_APPROVED,
    }


def occasions_positive_control() -> dict:
    """EL CONTROL POSITIVO: un vínculo escrito a mano que SÍ exige un observable.

    No se inyecta en `curricular_behaviors`: se construye aquí un vínculo con la misma forma y se pasa por la misma
    medición, para que se vea que el detector dispara cuando hay algo que detectar.
    """
    fake = {"behavior_id": "CONTROL·b1", "behavior": "Compares the observed response with the explanation.",
            "observation_kinds": [cb.CAUSAL_REASONING], "reads": ["observed.changes"],
            "reads_required": ["observed.changes"], "reads_corroborating": []}
    tocados = [p for p in fake["reads_required"] if any(p.startswith(x) for x in OBSERVABLE_PREFIXES)]
    return {"version": VERSION, "is_a_control": True, "row": fake,
            "required_paths_that_are_an_observable": tocados,
            "the_detector_fires": bool(tocados),
            "what_it_is_not": "Un vínculo del currículo. No existe en `competency_mapping` y nadie lo lee."}


# == 6 · la contradicción que esta capa no resuelve ==================================================================
#: Dos fuentes dicen cosas distintas y elegir en silencio no corresponde (CLAUDE.md). Se declara con las dos citas y
#: con lo que cada una implicaría, medido.
#: 2026-12-30: la contradicción que `TD-836` dejó declarada queda **resuelta**, y se conserva entera en vez de
#: borrarse: lo que una medición dejó abierto se cierra diciendo quién lo cerró y cómo, no quitando la fila.
RESOLVED_CONTRADICTION: dict = {
    "what_the_mandate_says": ("Mandato docente del 2026-12-30: «registrar una decisión o una reevaluación no "
                              "demuestra que el residente comprende sus consecuencias», en la misma frase y con la "
                              "misma forma que «las órdenes demuestran ejecución pero no comprensión causal» y «la "
                              "priorización no equivale a razonamiento»."),
    "what_the_code_said": ("`curricular_behaviors.WEAK_FOR_REASONING = (\"priority\", \"action.orders\")`, escrito a "
                           "mano, con el comentario «los dos únicos campos que no bastan» y «todo lo demás que el "
                           "registro lleva son palabras del residente sobre el problema, su expectativa o su "
                           "reevaluación, y ésas sí evidencian lo suyo». La reevaluación quedaba declarada FUERTE, "
                           "por su nombre."),
    "how_it_was_resolved": ("Sin dar la razón a ninguna de las dos redacciones y sin crear una tercera: el conjunto "
                            "débil pasa a **derivarse** de las propias declaraciones del repositorio —es débil todo "
                            "campo de una clase que no exige razonamiento (`EVIDENCE_OF_THE_KIND`, "
                            "`REQUIRES_REASONING`)—, que es la regla que `requirement_of` ya decía en su docstring y "
                            "que la lista escrita a mano no cumplía. El comentario del código no era falso: la "
                            "casilla de la reevaluación **sí** evidencia la reevaluación, y un comportamiento que "
                            "pretende sólo esa clase conserva su evidencia entera. Lo que no evidencia es la "
                            "comprensión de las consecuencias."),
    "what_it_cost": ("La cobertura publicada de Medicina de Urgencia baja de 30 a 29 vinculados y los huecos suben "
                     "de 3 a 4. Se dice así: el mandato prohíbe inflar la cobertura, y ésta es la única dirección "
                     "en la que esta regla puede mover el conteo."),
    "what_each_one_implies": "the_third_claim(): los conteos de las dos lecturas y el comportamiento que cambió.",
    "approval": NOT_APPROVED,
}

#: El nombre anterior, conservado para que ninguna lectura que lo nombre se rompa en silencio. Apunta a la misma
#: fila, que ya no está abierta.
OPEN_CONTRADICTION: dict = RESOLVED_CONTRADICTION


# == 7 · las guardas de que esto no es un puntaje ====================================================================
_SCORE_WORDS = ("score", "puntaje", "ranking", "grade", "calificaci", "level", "nivel", "pass", "fail",
                "aprobado", "reprobado", "percent", "porcentaje")
#: Las claves cuyo valor entero es un CONTEO declarado del propio análisis, no una medida de nadie. Cualquier otra
#: clave con un número es un problema.
_COUNT_KEYS = ("behaviors", "bound", "gaps", "count", "bound_as_published", "gaps_as_published",
               "bound_today", "gaps_today", "bound_under_the_claim", "gaps_under_the_claim",
               # 2026-12-30: los dos conteos del ANTES de la decisión sobre la reevaluación. Son los mismos conteos
               # de siempre --vinculados y huecos sobre los mismos 33-- leídos con el conjunto débil anterior.
               "bound_before", "gaps_before",
               "behaviors_with_more_than_one_required_field", "fields_that_would_all_be_needed",
               "behaviors_whose_required_evidence_is_an_observable")


def _walk(value: Any, path: str = ""):
    if isinstance(value, Mapping):
        for key, item in value.items():
            yield from _walk(item, f"{path}.{key}" if path else str(key))
    elif isinstance(value, (list, tuple)):
        for index, item in enumerate(value):
            yield from _walk(item, f"{path}[{index}]")
    else:
        yield path, value


def score_problems(value: Any) -> list:
    """Cada señal de que esta salida lleva un puntaje. Se pide **vacía** sobre todo lo que esta capa devuelve."""
    found = []
    for path, item in _walk(value):
        key = path.rsplit(".", 1)[-1].split("[")[0]
        if isinstance(item, bool):
            continue
        if isinstance(item, (int, float)) and key not in _COUNT_KEYS:
            found.append({"path": path, "value": item, "problem": "A_NUMBER_THAT_IS_NOT_A_DECLARED_COUNT"})
        if isinstance(item, str) and key in ("state", "kind", "claim", "verdict"):
            said = item.lower()
            if any(word in said for word in _SCORE_WORDS):
                found.append({"path": path, "value": item, "problem": "A_VERDICT_THAT_READS_AS_A_SCORE"})
    return found


def a_scored_reading() -> dict:
    """EL CONTROL POSITIVO de `score_problems`: la misma cobertura convertida a mano en lo que el mandato prohíbe."""
    hoy = coverage_under(None)
    return {"version": VERSION, "is_a_control": True,
            "coverage_ratio": round(hoy["bound"] / max(1, hoy["behaviors"]), 3),
            "state": "PASSING_LEVEL_2_OF_3",
            "what_it_is_not": "Una lectura del repositorio. Existe sólo para que el detector no sea vacuo."}


# == 8 · el informe =================================================================================================
def report() -> dict:
    """Todo lo medido, de una vez. Sin adoptar nada y sin escribir nada."""
    return {
        "version": VERSION, "schema": "curricular_coverage_reconciliation_v1",
        "claims": claims(),
        "coverage_today": coverage_under(None),
        "the_third_claim": the_third_claim(),
        "degeneration_today": degeneration_today(),
        "the_conjunctive_rule": the_conjunctive_rule(),
        "occasions": occasions_do_not_depend_on_a_change(),
        "open_contradiction": dict(OPEN_CONTRADICTION),
        "gap_classes": {gap["behavior_id"]: gk.classify_binding(gap)["kind"]
                        for gap in bindings() if not gap["bound"]},
        "adopted": False,
        "what_this_is_not": ("Ni una aprobación de marco, ni una concesión de etapa, ni un puntaje, ni una lectura "
                             "de competencia. Las seis etapas siguen `NOT_GRANTED` y la sexta explícitamente no "
                             "concedida."),
        "approval": NOT_APPROVED,
    }
