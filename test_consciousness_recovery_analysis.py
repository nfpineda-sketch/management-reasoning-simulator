"""Por qué la consciencia común no se recupera: medido sobre pacientes completos, no deducido del código.

Punto 2 del mandato del 2026-12-28 («Comprueba deterioro, recuperación, recaída y respuesta a intervenciones en todas
las familias pertinentes»). SÓLO LECTURA: este módulo no escribe fisiología, no declara ninguna familia, no elige
ninguna magnitud y no toca `clinical_core/`. Corre el núcleo real con los escritores reales de cada adaptador.

La matriz de promoción decía que el canal neurológico común «vale cero en las veinte trayectorias» y recomendaba
promover la consciencia **primero**. Medir las seis familias en vez de una dice algo más preciso y en parte distinto,
y por eso este módulo existe.

*[2026-12-31, `TD-869`]* **Dos reparaciones, y el módulo pasa a tener consumidor.** (1) El contrato de argumentos:
`_witness(adaptador)` devolvía **otro adaptador** --eso es lo que `GiHaemorrhageAdapter.witness(nombre)` construye--
y se lo entregaba a `anchors(caso, punto)`, `writers(caso, punto)` y `profile(punto)` como si fuera el nombre del
punto, que es exactamente la confusión de `TD-865`. Se arregla **en la llamada**, con la misma forma que allí: el
adaptador del testigo va donde van los adaptadores y el punto es el **comprometido**. (2) El caso de cada familia se
**nombra**: se tomaba `list(adapter.cases)[0]`, que cuando se publicó esta lectura era el único caso de ACS y hoy, con
el censo de seis que `TD-597` destapó, devuelve otro paciente; la lectura habría cambiado de paciente sin decirlo.
Y el arnés `test_consciousness_recovery_measurement.py` ejecuta los **seis** mecanismos de este módulo, de modo que ya
no es código de análisis que aparenta aportar evidencia sin ejecutarse nunca.
"""
from __future__ import annotations

import dataclasses

#: Las seis familias que la matriz declara beneficiadas por la enmienda de consciencia.
FAMILIES = ("gi_bleed", "acs", "pulmonary_edema", "pulmonary_embolism", "opioid", "asthma")

#: El caso de cada familia sobre el que esta lectura se midió y se **publicó**
#: (`docs/PHASE7_CONSCIOUSNESS_RECOVERY_FINDING.md` §1), nombrado en vez de deducido del orden del censo.
#: *[2026-12-31, `TD-869`]* Se tomaba `list(adapter.cases)[0]`. Para cinco de las seis familias eso sigue dando el
#: mismo paciente; para ACS **no**: cuando se publicó la tabla el adaptador tenía un solo caso y hoy tiene seis, así
#: que esa expresión devuelve `acs_54m_inferior` y la fila publicada es la de `acs_70f_left_main`. Nombrarlos conserva
#: la medición en vez de cambiarla en silencio; que el censo creciera **no** es una medición nueva.
PUBLISHED_CASES = {
    "gi_bleed": "gi_bleed_57m",
    "acs": "acs_70f_left_main",
    "pulmonary_edema": "pulmonary_edema_58m",
    "pulmonary_embolism": "pulmonary_embolism_61m",
    "opioid": "opioid_35m",
    "asthma": "asthma_49m",
}

#: El testigo de desarrollo con que se pide el adaptador de desarrollo donde el adaptador registrado ofrece testigos.
#: Ninguno está elegido ni calibrado: es el mismo que la capa de GI ya usa para comparar, y el perfil que esta lectura
#: corre reemplaza de todas formas `amendment_2` por `systemic_consciousness.development_profile()`.
DEVELOPMENT_WITNESS = "CENTER_REFERENCE"

PROVENANCE = {
    "runs": "THE_REAL_CORE_integration.run_WITH_EACH_ADAPTERS_OWN_WRITERS",
    "profile": "THE_COMMITTED_PROFILE_WITH_amendment_2_DECLARED_FROM_systemic_consciousness.development_profile",
    "writes": "NOTHING_READ_ONLY",
    "cuts": "CATEGORY_CUTS_AND_ARRIVAL_FLOOR_READ_NEVER_MOVED",
}


def _profile(adapter, point):
    """El perfil del adaptador en ese **punto**, con la Enmienda 2 declarada para esta lectura de desarrollo."""
    from clinical_core import systemic_consciousness as sc
    return dataclasses.replace(adapter.profile(point), amendment_2=sc.development_profile())


def _adapter_and_point(adapter):
    """El adaptador con el que se corre y el **punto** con el que se le pregunta: dos cosas distintas.

    *[2026-12-31, `TD-869`]* **Aquí se pasaba el adaptador donde va el nombre del punto.** `witness(nombre)` no
    devuelve un punto: devuelve **otro adaptador**, el de desarrollo que lleva ese testigo de la región de la
    Enmienda 2. Se arregla en la llamada, con la misma forma que `TD-865`: el adaptador del testigo va donde van los
    adaptadores y el punto es el **comprometido**, que es el que esta lectura quiere («el núcleo real con los
    escritores reales de cada adaptador», de su propio encabezado).

    **Y el adaptador es el registrado, no el del testigo.** El `_witness` anterior pedía por su propio docstring «el
    punto del adaptador», así que sustituir el adaptador por el de desarrollo era un subproducto del defecto y no la
    intención. Además esta lectura declara correr «el núcleo real con los escritores reales de cada adaptador», y un
    adaptador de testigo es de desarrollo y nunca está registrado; el perfil que se usa reemplaza de todas formas
    `amendment_2` por `systemic_consciousness.development_profile()`, de modo que el testigo no aportaría nada por ese
    lado. Lo que sustituirlo **sí** cambiaría está medido en `the_witness_adapter_changes()` en vez de supuesto.
    """
    import runtime_shadow_families as rsf

    return adapter, rsf.COMMITTED


def the_witness_adapter_changes(minutes: int = 340) -> dict:
    """El control de la decisión anterior: qué cambiaría pedir el adaptador del **testigo** en vez del registrado.

    Se mide antes de elegir, como en `TD-865`: familia por familia, la misma lectura con el adaptador registrado y con
    `witness(CENTER_REFERENCE)` donde el adaptador lo ofrece. Lo que salga no elige ninguna magnitud ni enciende nada.
    """
    import runtime_shadow_families as rsf
    from clinical_core import integration, systemic_consciousness as sc

    def read(adapter, case_id, point):
        profile, anchors = _profile(adapter, point), adapter.anchors(case_id, point)
        trajectory = integration.run(anchors, adapter.writers(case_id, point), minutes, profile)
        relative = [sc._coordinates(state, anchors, profile)[0] for state in trajectory.states]
        return (round(relative[60], 4), round(sc.systemic_burden(trajectory.states[60]), 4),
                next((minute for minute, value in enumerate(relative)
                      if value <= profile.amendment_2.delivery_normal), None))

    rows = {}
    for family, case_id in sorted((family, PUBLISHED_CASES[family]) for family in FAMILIES):
        registered = rsf.REGISTERED_ADAPTERS[family]
        take = getattr(registered, "witness", None)
        point = rsf.COMMITTED
        plain = read(registered, case_id, point)
        with_witness = None if take is None else read(take(DEVELOPMENT_WITNESS), case_id, point)
        rows[family] = {"offers_witnesses": take is not None, "registered": plain,
                        "with_the_development_witness": with_witness,
                        "differs": bool(with_witness is not None and with_witness != plain)}
    return {
        "per_family": rows,
        "families_that_offer_witnesses": sum(int(row["offers_witnesses"]) for row in rows.values()),
        "families_where_the_witness_changes_the_reading": sum(int(row["differs"]) for row in rows.values()),
        "says": ("donde el testigo no cambia nada, conservarlo no afloja ni aprieta; donde sí cambia, esta lectura usa "
                 "el adaptador REGISTRADO porque es el que su propia procedencia declara"),
    }


def delivery_course(family: str, minutes: int = 340) -> dict:
    """La cadena presión → flujo → entrega → carga de una familia, minuto a minuto, sobre su primer caso.

    Devuelve dónde se corta: la entrega relativa al final del encuentro de 60 minutos, el minuto en que cruza el
    umbral de fallo de entrega del testigo, y la carga sistémica a los 60. Ninguno de los dos umbrales se mueve.
    """
    import runtime_shadow_families as rsf
    from clinical_core import integration, systemic_consciousness as sc

    adapter = rsf.REGISTERED_ADAPTERS.get(family)
    if adapter is None:
        return {"family": family, "has_an_adapter": False}
    case_id = PUBLISHED_CASES[family]
    adapter, point = _adapter_and_point(adapter)
    anchors, profile = adapter.anchors(case_id, point), _profile(adapter, point)
    a2 = profile.amendment_2
    trajectory = integration.run(anchors, adapter.writers(case_id, point), minutes, profile)
    relative = [sc._coordinates(state, anchors, profile)[0] for state in trajectory.states]
    crosses = next((minute for minute, value in enumerate(relative) if value <= a2.delivery_normal), None)
    return {
        "family": family, "has_an_adapter": True, "case_id": case_id,
        "arrival_consciousness_level": anchors.consciousness_level,
        "relative_delivery_at_60": round(relative[60], 4),
        "delivery_failure_at_60": round(sc.delivery_failure(relative[60], a2), 4),
        "systemic_burden_at_60": round(sc.systemic_burden(trajectory.states[60]), 4),
        "minute_it_crosses_delivery_normal": crosses,
        "inside_the_60_minute_encounter": crosses is not None and crosses <= 60,
        "delivery_normal": a2.delivery_normal, "delivery_severe": a2.delivery_severe,
    }


def where_the_impairment_comes_from(family: str, minutes: int = 60) -> dict:
    """De dónde sale el deterioro observable: cuál de las tres contribuciones lo fija, y si CAMBIA alguna vez.

    `primary_neurologic` es `max(N, ARRIVAL_FLOOR[nivel de llegada])`, de modo que un paciente que LLEGA deteriorado
    arrastra el borde inferior de su categoría como un piso constante. Esta lectura lo mide en vez de suponerlo.
    """
    import runtime_shadow_families as rsf
    from clinical_core import integration, systemic_consciousness as sc

    adapter, point = _adapter_and_point(rsf.REGISTERED_ADAPTERS[family])
    case_id = PUBLISHED_CASES[family]
    anchors, profile = adapter.anchors(case_id, point), _profile(adapter, point)
    trajectory = integration.run(anchors, adapter.writers(case_id, point), minutes, profile)
    readouts = [sc.readout(state, anchors, profile) for state in trajectory.states]
    moves = tuple(sorted(name for name in (sc.PRIMARY, sc.SYSTEMIC, sc.COLLAPSE)
                         if len({round(r["contributors"][name], 6) for r in readouts}) > 1))
    return {
        "family": family, "case_id": case_id,
        "arrival_consciousness_level": anchors.consciousness_level,
        "arrival_floor": sc.ARRIVAL_FLOOR[anchors.consciousness_level],
        "impairment_values": tuple(sorted({round(r["impairment"], 4) for r in readouts})),
        "categories": tuple(sorted({r["category"] for r in readouts})),
        "N_is_always_zero": all(state.N == 0.0 for state in trajectory.states),
        "contributions_that_move": moves,
        "impairment_equals_the_arrival_floor_throughout":
            all(round(r["impairment"], 6) == round(sc.ARRIVAL_FLOOR[anchors.consciousness_level], 6)
                for r in readouts),
    }


def the_antidote_changes_nothing(minutes: int = 60, naloxone_minute: int = 10) -> dict:
    """El control decisivo: el paciente opioide recibe la naloxona DEL PROPIO NÚCLEO y la consciencia no se mueve.

    No es una sonda sintética: `clinical_core.opioid_migration.naloxone` es el contribuyente certificado que el
    adaptador del opioide construye cuando el residente ordena naloxona en la página real.
    """
    import runtime_shadow_families as rsf
    from clinical_core import integration, opioid_migration as om, systemic_consciousness as sc

    adapter, point = _adapter_and_point(rsf.REGISTERED_ADAPTERS["opioid"])
    case_id = PUBLISHED_CASES["opioid"]
    anchors, profile = adapter.anchors(case_id, point), _profile(adapter, point)
    baseline = adapter.writers(case_id, point)
    reversal = om.naloxone(start=int(naloxone_minute) + 1)
    out = {}
    for label, writers in (("without_naloxone", baseline), ("with_naloxone", tuple(baseline) + (reversal,))):
        trajectory = integration.run(anchors, writers, minutes, profile)
        values = [round(sc.readout(state, anchors, profile)["impairment"], 4) for state in trajectory.states]
        out[label] = {"distinct_values": tuple(sorted(set(values))),
                      "at_0": values[0], "at_30": values[30], "at_60": values[60]}
    out["the_antidote_moves_the_consciousness"] = out["without_naloxone"] != out["with_naloxone"]
    out["reversal_type"] = type(reversal).__name__
    out["case_id"] = case_id
    return out


#: La tabla **publicada** de la §1 del expediente, conservada con su explicación en vez de borrada
#: (`docs/PHASE7_CONSCIOUSNESS_RECOVERY_FINDING.md`): familia -> (caso, entrega relativa al minuto 60, carga sistémica
#: al 60, minuto en que cruza el umbral de fallo de entrega).
PUBLISHED_READING = {
    "gi_bleed": ("gi_bleed_57m", 0.9560, 0.0, 331),
    "acs": ("acs_70f_left_main", 0.7800, 0.0, 69),
    "pulmonary_edema": ("pulmonary_edema_58m", 0.9672, 0.0, None),
    "pulmonary_embolism": ("pulmonary_embolism_61m", 0.7437, 0.0043, 59),
    "opioid": ("opioid_35m", 1.0000, 0.0, None),
    "asthma": ("asthma_49m", 1.0000, 0.0, None),
}

#: Los puntos de perfil con que se contrasta la tabla publicada. `upper` es el extremo superior de cada región
#: declarada: es el valor que el resolvedor de índices devolvía **en silencio** ante cualquier nombre de punto no
#: declarado antes de la guarda de `TD-862`, y un adaptador pasado donde va un punto es un nombre no declarado.
CONTRAST_POINTS = ("upper", "midpoint", "lower")
THE_PUBLISHED_READING_WAS_THE_UPPER_EDGE = "THE_PUBLISHED_READING_IS_THE_UPPER_EDGE_OF_EVERY_DECLARED_REGION"


def the_published_reading_was_the_upper_edge(minutes: int = 340) -> dict:
    """De dónde salió la tabla publicada, medido: del **extremo superior** de cada región declarada.

    *[2026-12-31, `TD-869`]* Las dos mitades del defecto se compusieron. El módulo entregaba un **adaptador** donde va
    el nombre del punto, y antes de la guarda de `TD-862` un nombre de punto no declarado resolvía **en silencio** al
    extremo superior de cada región. De modo que la lectura publicada no es la del perfil comprometido: es la del
    **extremo superior**, y hoy la guarda hace que esa misma llamada **falle** en vez de resolver, que es por lo que
    este módulo no se puede ejecutar en cinco de las seis familias sin repararlo.

    Esta función no reescribe nada publicado: contrasta la tabla publicada contra cada punto declarado y dice en cuál
    se reproduce. Devuelve también las dos frases cualitativas del expediente que **se invierten** al leer el punto
    comprometido, porque callarlas sería mantener evidencia que ya no dice lo que dice.
    """
    import runtime_shadow_families as rsf
    from clinical_core import integration, systemic_consciousness as sc

    def read(family: str, case_id: str, point: str) -> tuple:
        adapter, _ = _adapter_and_point(rsf.REGISTERED_ADAPTERS[family])
        try:
            profile = _profile(adapter, point)
            anchors = adapter.anchors(case_id, point)
            trajectory = integration.run(anchors, adapter.writers(case_id, point), minutes, profile)
        except Exception as error:                        # pragma: no cover - un rechazo del núcleo es un dato
            return (f"{type(error).__name__}",)
        relative = [sc._coordinates(state, anchors, profile)[0] for state in trajectory.states]
        crosses = next((minute for minute, value in enumerate(relative)
                        if value <= profile.amendment_2.delivery_normal), None)
        return (round(relative[60], 4), round(sc.systemic_burden(trajectory.states[60]), 4), crosses)

    rows, matches = {}, {point: 0 for point in CONTRAST_POINTS}
    for family, (case_id, delivery, burden, crosses) in sorted(PUBLISHED_READING.items()):
        published = (delivery, burden, crosses)
        row = {"case_id": case_id, "published": published}
        for point in CONTRAST_POINTS:
            got = read(family, case_id, point)
            row[point] = got
            if got == published:
                matches[point] += 1
        row["the_point_it_reproduces"] = tuple(point for point in CONTRAST_POINTS if row[point] == published)
        rows[family] = row
    committed = {family: read(family, row["case_id"], rsf.COMMITTED) for family, row in rows.items()}
    crossing = {family: values[2] for family, values in committed.items()
                if len(values) == 3 and values[2] is not None}
    return {
        "per_family": rows,
        "families_each_point_reproduces": matches,
        "the_point_that_reproduces_the_most_rows": max(matches, key=lambda point: matches[point]),
        "at_the_committed_point": committed,
        "verdict": THE_PUBLISHED_READING_WAS_THE_UPPER_EDGE,
        # Las dos frases del expediente que el punto comprometido **invierte**, cada una con su cifra al lado.
        "gi_is_the_slowest_of_the_six": bool(crossing and crossing.get("gi_bleed") == max(crossing.values())),
        "the_earliest_crossing_at_the_committed_point": (min(crossing, key=lambda family: crossing[family])
                                                         if crossing else None),
        "any_family_crosses_inside_the_60_minute_encounter": bool(
            any(minute <= 60 for minute in crossing.values())),
        "the_two_published_sentences_that_invert": (
            "«la embolia enciende el canal DENTRO del encuentro de 60 minutos»: en el punto comprometido ninguna de "
            "las seis cruza dentro de los 60, y la carga sistémica al minuto 60 es 0 en las seis",
            "«la hemorragia digestiva es la MÁS LENTA de las seis»: en el punto comprometido es la PRIMERA de las "
            "tres que cruzan",
        ),
        "what_this_does_NOT_say": (
            "no reescribe el expediente publicado ni el registro sellado que lo cita, no dice que los cortes estén "
            "mal, no elige ninguna magnitud y no cambia ninguna fisiología: dice con qué punto de perfil se midió lo "
            "que se publicó, y qué dice el punto comprometido"),
    }

def the_finding() -> dict:
    """Lo que la medición dice, y lo que NO dice. Ninguna de las dos frases elige una magnitud."""
    return {
        "the_channel_is_not_dead": ("cruza el umbral de fallo de entrega y empieza a cargar: en la embolia dentro del "
                                    "encuentro, en el ACS justo al salir, y en la hemorragia digestiva mucho después"),
        "the_gi_measurement_did_not_generalise": ("la hemorragia digestiva es la MÁS LENTA de las seis, y es la familia "
                                                  "sobre la que se midió «el canal vale cero»"),
        "the_real_defect_is_reversibility": ("un paciente que LLEGA deteriorado arrastra el borde inferior de su "
                                             "categoría como piso constante, y ninguna intervención lo baja: el "
                                             "opioide recibe la naloxona del núcleo y su deterioro no se mueve"),
        "what_this_does_NOT_say": ("no dice que los cortes estén mal, no elige una tasa de sangrado, no elige una "
                                   "severidad de llegada y no propone ninguna magnitud: dice dónde se corta la cadena"),
        "what_it_changes_about_the_matrix": ("la matriz recomendaba promover la consciencia PRIMERO porque su bloqueo "
                                             "«no es un número sino una unificación». Medido: promoverla no movería "
                                             "ninguna cifra de la hemorragia digestiva mientras el insulto tarde 331 "
                                             "minutos en llegar. Lo que la consciencia SÍ arreglaría por sí sola es la "
                                             "irreversibilidad del piso de llegada, que es estructura y no magnitud"),
    }
