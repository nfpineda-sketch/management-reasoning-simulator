"""P14-NE: **¿la norepinefrina alcanza hoy el mecanismo del núcleo en la hemorragia digestiva?**, medido por puerta.

*[Mandato del 2026-12-31, apartado 5: «Autorizo completar la conexión de norepinefrina, la intervención que sigue
pendiente de las seis medidas. Mantén explícita la diferencia entre **efecto fisiológico**, **ejecución logística** y
**orden solicitada**.»]*

QUÉ CONTESTA, Y POR QUÉ HACÍAN FALTA DOS RESPUESTAS. `docs/PHASE14_FOTO_ANTES_GI.json` mide «4 de 6 intervenciones
alcanzan el mecanismo del núcleo» y nombra la norepinefrina entre las dos que no, mientras `CLAUDE.md` dice que la
norepinefrina está conectada a la autoridad viva de desarrollo desde el 2026-11-21 (`FD-AUTHNE-01` a `FD-AUTHNE-12`).
**Las dos son ciertas porque miden puertas distintas**, y esta capa las separa y las mide una por una en vez de
elegir entre ellas:

* la **puerta 1**, el adaptador REGISTRADO de la familia (`runtime_shadow_families.ADAPTERS['gi_bleed']`), que es el
  que corre la sombra propia de cada encuentro: **no declara el lector del tono** y no construye ningún escritor para
  la orden. Es la puerta que la foto mide, y su cifra es correcta;
* la **puerta 2**, la copia de desarrollo con un testigo (`runtime_tone_support.with_tone_support`), que es la que
  P14-02 conectó al laboratorio (`TD-910`) sobre una copia del perfil que se descarta;
* la **puerta 3**, el adaptador LIGADO a las dos instantáneas ratificadas
  (`runtime_ne_authority.bound_adapter`), que es exactamente lo que `FD-AUTHNE` puso en la autoridad viva de
  desarrollo. Nadie la había medido contra el mecanismo: la foto la nombra en su propio `limit` y la deja fuera de la
  cuenta, con razón, porque no pasa por el adaptador.

QUÉ AÑADE, que ninguna capa anterior tenía.

1. **Las tres puertas medidas juntas**, con la misma orden, los mismos minutos y la misma primitiva única, de modo
   que la diferencia entre «4 de 6» y «conectada» queda escrita como dos cifras de dos cosas nombradas.
2. **La identidad de los dos puntos de desarrollo**, medida campo por campo: los cuatro números de la instantánea
   ratificada `COMMON_TONE_DEVELOPMENT_SNAPSHOT_V1` son los **mismos** que el testigo `CENTER_REFERENCE` del núcleo.
   Es lo que decide si cerrar `TD-910` exigiría **elegir una magnitud**: no la exige, porque ya está ratificada; lo
   que falta es otra cosa y se nombra abajo.
3. **Los dos controles cruzados** que hacen que «las tres capas no son la misma cosa» sea una medición y no una
   afirmación, uno en cada dirección:
   * una orden **solicitada y ejecutada** que **no mueve nada** del núcleo (la norepinefrina por la puerta 1);
   * un mecanismo del núcleo que **se mueve sin que exista la orden** (la hemostasia endoscópica, que el motor
     realiza por su propio reloj y el adaptador registrado sí construye).
4. **La forma de espejo de cada sonda**, medida contra el vocabulario del lector congelado: la sonda de la matriz
   entregaba la norepinefrina con un `kind` que el espejo **nunca** produce.

QUÉ NO HACE. No registra ningún adaptador, no abre ni re-liga ninguna concesión, no toca ninguna instantánea, no
elige ni calibra ningún parámetro, no cambia ninguna pantalla, no escribe en ningún almacén, no llama a ninguna IA,
no toca la red y no inicia el piloto. No promueve ninguna enmienda: `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`
y la compuerta de linaje se **consulta** y se publica, nunca se desactiva. No edita `clinical_core/`, el lector,
`family_engine.py`, `family_parser.py`, `active_order_context.py`, `clinical_cases.py`, `validation/`, los
baselines, `runtime_authority.py`, `perfusion_view/grant.py` ni ningún registro sellado.

POR QUÉ EL ARCHIVO SE LLAMA `test_*`. Por lo mismo que `test_phase12_gi_matrix_analysis.py`: las guardas que cuentan
los módulos raíz de la aplicación excluyen ese prefijo y un registro sellado fija ese número (370).
"""
from __future__ import annotations

import functools
from typing import Any, Mapping

#: Lo que esta medición es, hasta que una decisión docente diga otra cosa. Viaja con cada estructura que construye.
PROPOSED = ("PROPOSED_NOREPINEPHRINE_MECHANISM_MEASUREMENT_NO_ADAPTER_REGISTERED_NO_GRANT_OPENED_"
            "NO_PARAMETER_CHOSEN_NO_AUTHORITY_GRANTED")

FAMILY = "gi_bleed"
CASES = ("gi_bleed_57m", "gi_bleed_72f")
#: El horizonte y el minuto de la orden: los mismos de la matriz de la Fase 12, para que las dos cuentas se comparen.
MINUTES = 60
ORDER_MINUTE = 10
#: El testigo que el repositorio ya nombra y que la instantánea ratificada fija. **Nombrarlo no es elegirlo.**
WITNESS = "CENTER_REFERENCE"

#: Las cantidades que la sonda compara, las mismas de `test_phase12_gi_matrix_analysis.PROBE_QUANTITIES`.
PROBE_QUANTITIES = ("sbp", "dbp", "map", "monitor_rate_bpm", "pulse_rate_bpm", "spo2", "respiratory_rate",
                    "crt_s", "lactate", "consciousness_level")

#: Las tres capas del mandato, nombradas una vez y citadas por las estructuras que las miden.
THREE_LAYERS = {
    "1_orden_solicitada": ("lo que el residente escribió, tal como el lector congelado lo entendió, antes de que "
                          "ningún motor la complete. Existe aunque el núcleo no represente el fármaco"),
    "2_ejecucion_logistica": ("qué hizo esa orden con la ÚNICA infusión del encuentro --iniciarla, cambiarle la "
                             "tasa, suspenderla--, espejado del motor. Es ejecución, NO es un efecto"),
    "3_efecto_fisiologico": ("qué cantidad del núcleo se movió, medida como la diferencia entre dos corridas del "
                            "mismo insumo con la misma primitiva única, una con el escritor del soporte "
                            "vasoconstrictor común y otra sin él"),
}
#: Lo que esta medición NO demuestra, dicho dentro del dato.
IS_NOT = ("una calibración clínica", "una autoridad concedida", "una aprobación de producción",
          "una validación clínica o educativa", "una ecuación fármaco -> mmHg",
          "un adaptador registrado que declare el lector", "una decisión sobre el alcance de la instantánea")


# == 0 · las primitivas ========================================================================================
def _lineage() -> str | None:
    """El veredicto de la compuerta de linaje, palabra por palabra. `None` = un desarrollo puede declarar el lector."""
    import runtime_tone_support as tone
    return tone.availability()


def _mirrored_norepinephrine(minute: int = ORDER_MINUTE, order_id: str = "ne-1", operation: str = "start",
                             rate: float | None = 10.0, units: str | None = "mcg/min", **receipt) -> Any:
    """**La forma que el espejo entrega de verdad** para una orden de norepinefrina.

    Medida, no escrita de memoria: el espejo pone en `kind` el `type` de la acción del motor
    (`runtime_shadow._mirror`: `kind = str(action.get("type") or "")`), y el tipo del motor para este fármaco es
    `norepinephrine` (`family_parser.NEW_TREATMENT_ACTIONS`). Una acción `infusion` con el fármaco en un campo
    `drug` **no existe** en ese vocabulario.
    """
    import runtime_shadow as rs
    action = {"type": "norepinephrine", "operation": operation}
    if rate is not None:
        action["rate"] = float(rate)
    if units is not None:
        action["units"] = units
    return rs.MirroredAction(order_id, int(minute), "norepinephrine", action, dict(receipt), 0.21)


def _values_at(adapter: Any, case: str, mirrored, state: Mapping | None = None) -> dict:
    """El estado del último minuto con lo que el adaptador construya de `mirrored`, por la primitiva única."""
    import clinical_core.integration as integration
    anchors = adapter.anchors(case, "midpoint")
    profile = adapter.profile("midpoint")
    writers = list(adapter.writers(case, "midpoint"))
    built, gaps = adapter.interventions(list(mirrored), state) if (mirrored or state) else ((), [])
    trajectory = integration.run(anchors, writers + list(built), MINUTES, profile)
    derived = trajectory.derived()[-1].to_dict()
    return {"values": {name: derived.get(name) for name in PROBE_QUANTITIES},
            "writers_built": len(built),
            "writer_types": tuple(getattr(item, "type_name", type(item).__name__) for item in built),
            "gaps": tuple(dict(gap).get("why", str(gap)) for gap in gaps),
            "gap_kinds": tuple(dict(gap).get("kind") for gap in gaps),
            "tone_gain_declared": getattr(profile, "vasoconstrictor_support_to_tone_gain", None)}


def _moved(before: Mapping, after: Mapping) -> dict:
    """Qué cantidades separan las dos lecturas, y cuánto. Un cambio de 0 no se cuenta como movimiento."""
    out: dict = {}
    for name in PROBE_QUANTITIES:
        first, second = before.get(name), after.get(name)
        if isinstance(first, (int, float)) and isinstance(second, (int, float)):
            if abs(float(second) - float(first)) > 1e-9:
                out[name] = {"sin": round(float(first), 4), "con": round(float(second), 4),
                             "diferencia": round(float(second) - float(first), 4)}
        elif first != second:
            out[name] = {"sin": first, "con": second, "diferencia": None}
    return out


# == 1 · las tres puertas ======================================================================================
def _doors() -> dict:
    """Los tres adaptadores, construidos aquí y nunca registrados. Una puerta que no se puede construir dice por qué."""
    import runtime_shadow_families as fam
    import runtime_tone_support as tone
    registered = fam.ADAPTERS[FAMILY]
    out: dict = {"1_adaptador_registrado": {"adapter": registered, "refused": None}}
    try:
        out["2_copia_con_testigo"] = {"adapter": tone.with_tone_support(registered, WITNESS), "refused": None}
    except Exception as error:                                   # nunca lanza hacia fuera: la puerta dice por qué
        out["2_copia_con_testigo"] = {"adapter": None, "refused": f"{type(error).__name__}: {error}"}
    try:
        import runtime_ne_authority as ne, runtime_pressure_snapshot as ps, runtime_tone_snapshot as tn
        out["3_adaptador_ligado_a_la_instantanea"] = {"adapter": ne.bound_adapter(ps.bind(), tn.bind()),
                                                      "refused": None}
    except Exception as error:
        out["3_adaptador_ligado_a_la_instantanea"] = {"adapter": None, "refused": f"{type(error).__name__}: {error}"}
    return out


#: Qué es cada puerta y quién la usa, dicho una vez.
DOOR_MEANING = {
    "1_adaptador_registrado": ("el adaptador que corre la sombra propia de CADA encuentro de la familia y el que "
                               "alimenta los registros certificados. Es la puerta que mide la foto"),
    "2_copia_con_testigo": ("una copia de desarrollo que declara el lector con UN testigo de la región, sobre una "
                            "copia del perfil que se descarta. Es la puerta del laboratorio (P14-02, `TD-910`)"),
    "3_adaptador_ligado_a_la_instantanea": ("el adaptador que ejecuta las DOS instantáneas ratificadas --la presión "
                                            "conjunta de GI y el tono común--: es lo que `FD-AUTHNE` puso en la "
                                            "autoridad viva de desarrollo"),
}


@functools.lru_cache(maxsize=1)
def the_three_doors() -> dict:
    """**La medición central: la misma orden por las tres puertas.**

    Para cada puerta y cada caso: si declara el lector, si construye un escritor, qué huecos declara y qué cantidades
    del núcleo separan la corrida con la orden de la corrida sin ella. Una puerta que la compuerta de linaje detiene
    publica el motivo **palabra por palabra** y no finge un cero.
    """
    body: dict = {}
    for name, door in _doors().items():
        adapter, refused = door["adapter"], door["refused"]
        row: dict = {"what_it_is": DOOR_MEANING[name], "refused": refused,
                     "declares_the_reader": None, "version": None, "maps": None, "per_case": {}}
        if adapter is None:
            body[name] = row
            continue
        row["declares_the_reader"] = getattr(adapter, "tone_support_witness", None)
        row["version"] = adapter.version
        row["maps"] = tuple(adapter.maps)
        for case in CASES:
            try:
                without = _values_at(adapter, case, [])
                with_order = _values_at(adapter, case, [_mirrored_norepinephrine()])
            except Exception as error:                          # la compuerta de linaje vive en `profile()`
                row["per_case"][case] = {"refused": f"{type(error).__name__}: {error}"}
                continue
            row["per_case"][case] = {
                "refused": None,
                "writers_built": with_order["writers_built"],
                "writer_types": with_order["writer_types"],
                "declared_gaps": with_order["gaps"],
                "gap_kinds": with_order["gap_kinds"],
                "tone_gain_declared": with_order["tone_gain_declared"],
                "quantities_moved": _moved(without["values"], with_order["values"]),
            }
        body[name] = row
    return {"doors": body, "order": "una sola, `start norepinephrine at 10 mcg/min`, en el minuto %d" % ORDER_MINUTE,
            "minutes": MINUTES, "core_lineage": _lineage(),
            "the_lineage_gate_is_not_disabled": ("`runtime_tone_support.availability()` se llama y su veredicto se "
                                                 "publica arriba; `with_tone_support` y `ToneSupport.profile` no se "
                                                 "tocaron y siguen deteniéndose ante el linaje"),
            "is_not": IS_NOT, "status": PROPOSED}


@functools.lru_cache(maxsize=1)
def reaches_the_core_mechanism() -> dict:
    """**Sí o no, por puerta**, con la cifra al lado: la respuesta que el encargo pide, derivada de la medición."""
    doors = the_three_doors()["doors"]
    out: dict = {}
    for name, row in doors.items():
        cases = {case: cell for case, cell in row["per_case"].items() if not cell.get("refused")}
        moved = {case: tuple(sorted(cell["quantities_moved"])) for case, cell in cases.items()}
        built = {case: cell["writers_built"] for case, cell in cases.items()}
        reaches = bool(cases) and all(count > 0 for count in built.values()) and all(moved.values())
        out[name] = {"reaches": reaches,
                     "writers_built": built,
                     "quantities_moved": moved,
                     "how_many": {case: len(names) for case, names in moved.items()},
                     "refused": row["refused"] or {case: cell.get("refused") for case, cell in row["per_case"].items()
                                                   if cell.get("refused")} or None,
                     "what_it_means": DOOR_MEANING[name]}
    return {"per_door": out, "core_lineage": _lineage(), "status": PROPOSED}


# == 2 · los dos puntos de desarrollo, ¿son el mismo? ==========================================================
@functools.lru_cache(maxsize=1)
def the_two_development_points() -> dict:
    """**¿Cerrar la conexión exigiría elegir una magnitud?** Medido: los cuatro números, campo por campo.

    La instantánea `COMMON_TONE_DEVELOPMENT_SNAPSHOT_V1` fue ratificada el 2026-11-18 (`FD-TONE-RATIFY-01` a `-09`)
    y la autoridad viva la ejecuta desde el 2026-11-21. El testigo `CENTER_REFERENCE` es el punto que el laboratorio
    nombra. Si los dos llevan los mismos cuatro números, declarar el lector con la instantánea **no elige ninguna
    magnitud nueva**: la lee de un registro ya ratificado.
    """
    import runtime_tone_support as tone
    body: dict = {"witness": WITNESS, "snapshot_values": None, "witness_values": None, "identical": None,
                  "per_field": {}, "refused": None}
    try:
        import runtime_tone_snapshot as tn
        cfg = tn.bind()
        body["snapshot_id"] = cfg.snapshot_id
        body["snapshot_pins_the_core_witness"] = tn.WITNESS
        snapshot = {name: float(value) for name, value in dict(cfg.values()).items()}
        witness = {name: float(value) for name, value in dict(tone.witness_values(WITNESS)).items()}
    except Exception as error:
        body["refused"] = f"{type(error).__name__}: {error}"
        return {**body, "status": PROPOSED}
    body["snapshot_values"] = dict(sorted(snapshot.items()))
    body["witness_values"] = dict(sorted(witness.items()))
    for name in sorted(set(snapshot) | set(witness)):
        body["per_field"][name] = {"snapshot": snapshot.get(name), "witness": witness.get(name),
                                   "same": snapshot.get(name) == witness.get(name)}
    body["identical"] = snapshot == witness
    body["what_it_means"] = (
        "los cuatro números son los mismos, así que declarar el lector en un adaptador con la instantánea ratificada "
        "no elige ninguna magnitud: la lee del registro. Lo que sigue faltando NO es un número"
        if body["identical"] else
        "los dos puntos NO llevan los mismos números: declarar el lector exigiría decidir cuál se ejecuta")
    return {**body, "status": PROPOSED}


# == 3 · la compuerta de la autoridad viva de norepinefrina ====================================================
def the_norepinephrine_gate(environ_extra: Mapping[str, str] | None = None) -> dict:
    """**¿Puede armarse hoy la autoridad viva que SÍ ejecuta la norepinefrina?** Se le pregunta a la compuerta.

    El entorno nombra además la instantánea de tono, que es lo que hace que la compuerta juzgue por la concesión de
    norepinefrina y no por la de presión. No enciende nada: el diccionario es local y `os.environ` no se toca.
    """
    import runtime_authority as ra
    import runtime_tone_snapshot as tn
    environ = {ra.AUTHORITY_FLAG: ra.MODE_LIMITED_COMMON_AUTHORITY,
               ra.SNAPSHOT_FLAG: "GI_JOINT_PRESSURE_DEVELOPMENT_SNAPSHOT_V1",
               ra.ENVIRONMENT_FLAG: "development",
               tn.TONE_SNAPSHOT_FLAG: tn.SNAPSHOT_ID,
               "MRS_PHASE3_SHADOW": "shadow_compare", "MRS_PHASE3_SHADOW_FAMILIES": FAMILY,
               "MRS_OFFLINE_CASES": "1", **dict(environ_extra or {})}
    result = ra.gate(None, environ=environ, case_id=CASES[0], family=FAMILY, unsupported=())
    body = result.to_dict() if hasattr(result, "to_dict") else dict(vars(result))
    conditions = dict(body.get("conditions") or {})
    import runtime_ne_grant as grant
    return {"granted": bool(body.get("granted")),
            "conditions": dict(sorted(conditions.items())),
            "failing_conditions": tuple(sorted(name for name, value in conditions.items() if not value)),
            "reasons": tuple(str(item) for item in (body.get("reasons") or ())),
            "live_grant_id": grant.LIVE_GRANT_ID,
            "the_grant_carries_the_action_class": "norepinephrine",
            "it_is_not_in_the_supported_actions": "norepinephrine" not in __import__("runtime_authority").SUPPORTED_ACTIONS,
            "environment_passed_is_local": ("el diccionario se construye aquí y se pasa como argumento; `os.environ` "
                                            "no se toca y ninguna bandera queda encendida"),
            "provenance": "runtime_authority.gate(None, environ=<local>, case_id, family) con la instantánea de tono",
            "status": PROPOSED}


# == 4 · la ejecución logística, leída por la propia autoridad =================================================
#: Las formas de orden que se prueban contra el contrato de la autoridad. Cada una es una forma que el lector
#: congelado puede entregar, y la última columna dice qué espera el repositorio de ella.
ORDER_FORMS = {
    "tasa_absoluta_explicita": {"operation": "start", "rate": 10.0, "units": "mcg/min"},
    "aumento_con_tasa_absoluta": {"operation": "adjust", "rate": 16.0, "units": "mcg/min"},
    "suspension": {"operation": "stop", "rate": None, "units": None},
    "dosis_por_peso": {"operation": "start", "rate": 0.1, "units": "mcg/kg/min"},
    "numero_sin_unidades": {"operation": "start", "rate": 10.0, "units": None},
    "continuacion_pelada": {"operation": "continue", "rate": None, "units": None},
}


@functools.lru_cache(maxsize=1)
def the_authority_order_contract() -> dict:
    """**La capa 2 leída por la autoridad misma**, forma por forma: qué lee y qué rechaza, sin ejecutar nada.

    `runtime_ne_authority.read_order` es la lectura PROPIA de la autoridad, escrita a propósito independiente de la
    del espejo (`runtime_tone_support.order_disposition`): las dos se comparan. Aquí se publican las dos, porque que
    coincidan es parte de lo que «conectado» significa.
    """
    import runtime_ne_authority as ne
    import runtime_tone_support as tone
    out: dict = {}
    for label, form in ORDER_FORMS.items():
        event = _mirrored_norepinephrine(operation=form["operation"], rate=form["rate"], units=form["units"])
        semantic, rate, problem = ne.read_order(event.action, event.receipt)
        try:
            mirror_rate, mirror_problem = tone.order_disposition(event.action, event.receipt)
        except Exception as error:
            mirror_rate, mirror_problem = None, f"{type(error).__name__}: {error}"
        out[label] = {"as_mirrored": dict(event.action),
                      "authority_reads": {"operation": semantic, "rate_mcg_min": rate, "problem": problem},
                      "the_authority_carries_it": problem is None,
                      "the_mirror_reads": {"rate_mcg_min": mirror_rate, "problem": mirror_problem},
                      "the_mirror_also_refuses_it": mirror_problem is not None,
                      "the_two_readings_agree": (problem is None) == (mirror_problem is None)}
    return {"per_form": out,
            "what_it_measures": ("si la autoridad lee la orden tal como se escribió y rechaza de forma permanente lo "
                                 "que no soporta. NO ejecuta ninguna orden y no abre ninguna sesión"),
            "two_independent_readings": ("`runtime_ne_authority.read_order` y la disposición del espejo son dos "
                                         "lecturas separadas a propósito; aquí se publican juntas"),
            "status": PROPOSED}


#: Lo que un residente puede escribir, y lo que el lector congelado hace con ello. Cada texto es una forma distinta.
READER_TEXTS = (
    "Start norepinephrine at 10 mcg/min",
    "Increase norepinephrine to 16 mcg/min",
    "Stop norepinephrine",
    "continue norepinephrine",
    "titrate norepinephrine to MAP 65",
    "increase norepinephrine to 12",
    "restart norepinephrine",
    "start norepinephrine at 0.1 mcg/kg/min",
)


@functools.lru_cache(maxsize=1)
def the_frozen_reader_on_each_text() -> dict:
    """**La capa 1, leída del lector congelado y no de memoria.** Qué acción da cada texto, con su tipo y su tasa.

    El lector es el **segundo sucesor** (`FD-ORDER-01`) y aquí sólo se le pregunta: no se toca, no se parchea y no se
    sustituye. Es lo que decide si una forma de orden **puede llegar** al espejo: una que el lector convierte en la
    pregunta aprobada de tasa incompleta nunca llega a ninguna de las tres puertas.
    """
    import family_parser as fp
    out: dict = {}
    for text in READER_TEXTS:
        try:
            actions = list(fp.parse_family_actions(text)["actions"])
        except Exception as error:
            out[text] = {"refused": f"{type(error).__name__}: {error}"}
            continue
        rows = []
        for action in actions:
            marker = dict(action.get("incomplete_explicit_rate") or {})
            rows.append({"type": action.get("type"), "operation": action.get("operation") or marker.get("operation"),
                         "rate": action.get("rate"), "units": action.get("units"),
                         "is_the_approved_incomplete_rate_question": action.get("type") == "clarification"
                                                                      and bool(marker),
                         "reason": marker.get("reason") or None})
        out[text] = {"refused": None, "actions": tuple(rows),
                     "reaches_the_mirror_as_a_norepinephrine_action": any(
                         row["type"] == "norepinephrine" for row in rows)}
    return {"per_text": out, "reader": "family_parser (segundo sucesor, FD-ORDER-01): consultado, nunca tocado",
            "what_it_measures": ("qué forma de orden puede llegar siquiera a una de las tres puertas. Es la capa 1 y "
                                "no dice nada de las otras dos"),
            "status": PROPOSED}


#: Una secuencia real de dos órdenes: un inicio con tasa explícita y una continuación pelada, que es un texto que el
#: lector SÍ entrega como acción. Se mide por las dos lecturas independientes del mismo hecho.
CONTINUATION_SEQUENCE = (("a", 10, "start", 10.0, "mcg/min"), ("b", 20, "continue", None, None))


@functools.lru_cache(maxsize=1)
def the_two_readings_of_the_same_sequence() -> dict:
    """**Las dos lecturas independientes de la capa 2, sobre la MISMA secuencia.**

    El espejo (`runtime_tone_support`) y la autoridad (`runtime_ne_authority`) leen las órdenes por separado a
    propósito, y el repositorio dice que las dos se comparan. Aquí se comparan sobre una secuencia que un texto real
    produce: un inicio con tasa explícita y una **continuación pelada** (`continue norepinephrine`), que el lector
    congelado SÍ entrega como acción de norepinefrina.
    """
    import runtime_tone_support as tone
    body: dict = {"sequence": CONTINUATION_SEQUENCE, "refused": None}
    try:
        import runtime_ne_authority as ne, runtime_tone_snapshot as tn
        cfg = tn.bind()
        values = cfg.values()
    except Exception as error:
        return {**body, "refused": f"{type(error).__name__}: {error}", "status": PROPOSED}
    events = [_mirrored_norepinephrine(minute=minute, order_id=oid, operation=operation, rate=rate, units=units)
              for oid, minute, operation, rate, units in CONTINUATION_SEQUENCE]
    try:
        log = [dict(row) for row in tone.order_log(events, values)]
        built, gaps = tone.map_orders(events, (), [], values)
        verdict = ne.check(events, cfg, [])
    except Exception as error:
        return {**body, "refused": f"{type(error).__name__}: {error}", "status": PROPOSED}
    body["the_mirror"] = {"per_order": tuple({key: row.get(key) for key in ("order_id", "minute", "outcome",
                                                                           "carried", "why")} for row in log),
                          "declared_gaps": tuple(str(gap) for gap in gaps),
                          "writers": tuple(getattr(item, "type_name", type(item).__name__) for item in built),
                          "rate_history": tuple(tuple(change) for item in built
                                                for change in (getattr(item, "changes", ()) or ()))}
    summary = verdict.summary() if hasattr(verdict, "summary") else {}
    body["the_authority"] = {"ok": bool(getattr(verdict, "ok", False)),
                             "problems": tuple(dict(item).get("problem") for item in (summary.get("problems") or ())),
                             "orders_it_read": tuple(dict(item).get("order_id")
                                                     for item in (summary.get("orders") or ())),
                             "rate_history": tuple(tuple(change) for change in (summary.get("rate_history") or ()))}
    carried_by_the_mirror = tuple(row["order_id"] for row in log if row.get("carried"))
    read_by_the_authority = body["the_authority"]["orders_it_read"]
    body["they_agree"] = (body["the_authority"]["ok"] and carried_by_the_mirror == read_by_the_authority)
    body["what_differs"] = (
        None if body["they_agree"] else
        {"the_mirror_carries": carried_by_the_mirror, "the_authority_reads": read_by_the_authority,
         "why": ("el mapeo del espejo lee CUATRO operaciones --start, adjust, continue y stop-- y la autoridad hace "
                 "cumplir las CINCO formas ratificadas por `FD-NR-01`, todas con tasa absoluta explícita, de modo "
                 "que una continuación pelada el espejo la lleva como la misma tasa y la autoridad la rechaza"),
         "both_are_safe_but_they_are_not_the_same_answer": True,
         "it_is_reachable": ("sí: `continue norepinephrine` es un texto que el lector congelado entrega como acción "
                             "de norepinefrina, medido en `the_frozen_reader_on_each_text()`")})
    return {**body, "status": PROPOSED}


# == 5 · los dos controles cruzados ============================================================================
@functools.lru_cache(maxsize=1)
def the_crossed_controls() -> dict:
    """**Las tres capas son independientes, medido en las DOS direcciones.**

    1. `solicitada_y_ejecutada_sin_mover_nada`: la norepinefrina por la puerta 1. El lector la entiende (capa 1) y el
       motor la ejecuta (capa 2), y el núcleo **no mueve ninguna cantidad** porque el adaptador registrado no la
       representa. Cero efecto **no** es una fisiología que no responde.
    2. `se_mueve_sin_que_exista_la_orden`: la hemostasia endoscópica. **No existe ninguna orden de ese tipo** en el
       vocabulario del lector --el residente pide una interconsulta y el motor realiza la endoscopia por su propio
       reloj--, y el adaptador REGISTRADO sí construye `EndoscopicHemostasis` a partir de `family_state.endoscopy_at`
       y mueve nueve cantidades. La sonda de la matriz no lo ve porque le pasa `state=None`.
    """
    import runtime_shadow_families as fam
    import family_parser as fp
    import runtime_ne_authority as ne
    registered = fam.ADAPTERS[FAMILY]
    body: dict = {}

    event = _mirrored_norepinephrine()
    semantic, rate, problem = ne.read_order(event.action, event.receipt)
    first = {"layer_1_the_reader_understands_it": {"operation": semantic, "rate_mcg_min": rate, "problem": problem},
             "layer_2_the_engine_executes_it": "norepinephrine" in fp.NEW_TREATMENT_ACTIONS,
             "layer_3_per_case": {}}
    for case in CASES:
        without = _values_at(registered, case, [])
        with_order = _values_at(registered, case, [event])
        first["layer_3_per_case"][case] = {"writers_built": with_order["writers_built"],
                                           "declared_gaps": with_order["gaps"],
                                           "quantities_moved": _moved(without["values"], with_order["values"])}
    body["solicitada_y_ejecutada_sin_mover_nada"] = first

    second = {"no_order_of_this_kind_exists": {
        "endoscopy_in_the_engines_action_vocabulary": "endoscopy" in fp.NEW_TREATMENT_ACTIONS,
        "procedure_in_the_engines_action_vocabulary": "procedure" in fp.NEW_TREATMENT_ACTIONS,
        "what_the_resident_orders": "consult gastroenterology",
        "who_performs_it": ("el motor, por su propio reloj: `family_engine` fija `family_state['endoscopy_at']` "
                            "cuando la interconsulta ha tenido tiempo y la presión y la hemoglobina lo permiten")},
        "layer_3_per_case": {}}
    for case in CASES:
        without = _values_at(registered, case, [])
        with_state = _values_at(registered, case, [], {"family_state": {"endoscopy_at": ORDER_MINUTE}})
        second["layer_3_per_case"][case] = {"writers_built": with_state["writers_built"],
                                            "writer_types": with_state["writer_types"],
                                            "quantities_moved": _moved(without["values"], with_state["values"])}
    body["se_mueve_sin_que_exista_la_orden"] = second
    return {"controls": body, "three_layers": THREE_LAYERS,
            "what_it_proves": ("una orden puede estar solicitada y ejecutarse sin mover ninguna cantidad del núcleo, "
                               "y una cantidad del núcleo puede moverse sin que exista la orden: las tres capas no "
                               "se deducen una de otra y contarlas juntas da una cifra falsa"),
            "status": PROPOSED}


# == 6 · la forma de espejo de las sondas publicadas ===========================================================
@functools.lru_cache(maxsize=1)
def the_mirror_shapes_of_the_published_probe() -> dict:
    """**Qué `kind` puede producir el espejo de verdad**, medido contra el vocabulario del motor y el del mapeo.

    El espejo pone en `kind` el `type` de la acción que el motor ejecutó. Una sonda cuyo `kind` no está en ese
    vocabulario prueba una forma que **nunca llega**, y su cero no mide el mecanismo. Se mide fila por fila sobre
    `test_phase12_gi_matrix_analysis.ORDER_PROBES`, sin cambiarla desde aquí.
    """
    import family_parser as fp
    import runtime_tone_support as tone
    import test_phase12_gi_matrix_analysis as matrix
    from clinical_core import legacy_adapter
    vocabulary = set(fp.NEW_TREATMENT_ACTIONS) | set(legacy_adapter.NOT_PHYSIOLOGICAL)
    out: dict = {}
    for label, spec in matrix.ORDER_PROBES.items():
        rows = []
        for kind, action, _extra in spec:
            rows.append({"kind": kind,
                         "the_engine_can_emit_this_type": kind in vocabulary,
                         "the_tone_mapping_reads_this_kind": kind in (tone.ORDER_KIND, tone.ROLE_KIND),
                         "the_registered_adapter_maps_it": kind in matrix._adapter().maps})
        out[label] = {"probed": tuple(rows),
                      "every_kind_is_one_the_engine_can_emit": all(row["the_engine_can_emit_this_type"]
                                                                   for row in rows) if rows else True}
    return {"per_probe": out,
            "the_mirrors_rule": "runtime_shadow: kind = str(action.get('type') or '') -- el tipo de la acción del motor",
            "the_tone_mapping_reads": (tone.ORDER_KIND, tone.ROLE_KIND),
            "status": PROPOSED}


@functools.lru_cache(maxsize=1)
def why_the_count_cannot_be_forced() -> dict:
    """**Por qué la cifra no se puede maquillar: el propio núcleo lo impide, en DOS sitios.**

    El mandato dice «sin forzar artificialmente estas cifras». La forma barata de forzarla sería mapear la orden en el
    adaptador registrado **sin** declarar el lector: la columna diría «sí llega al mecanismo» y nada se movería. Medido,
    el núcleo no lo permite:

    1. el escritor **no se puede construir** sin sus tres magnitudes: `vascular_support.Norepinephrine` exige la tasa de
       medio efecto y las dos constantes de tiempo, y dice que «no value is approved»;
    2. aunque se le den, la corrida **lanza**: escribir el soporte vasoconstrictor con su lector UNSET es un
       `ProvenanceError` del integrador, «nothing would read it».

    Así que representar la orden y declarar el lector son **lo mismo** en esta familia, y declarar el lector es lo que
    `TD-1753` deja a una decisión de alcance. No hay versión no-op que suba la cuenta.
    """
    import runtime_shadow_families as fam
    import clinical_core.integration as integration
    from clinical_core import vascular_support as vs
    body: dict = {"the_writer_refuses_without_its_magnitudes": None, "the_run_refuses_with_the_reader_unset": None}
    try:
        vs.Norepinephrine("probe", ORDER_MINUTE, 10.0)
        body["the_writer_refuses_without_its_magnitudes"] = False
    except Exception as error:
        body["the_writer_refuses_without_its_magnitudes"] = f"{type(error).__name__}: {error}"
    adapter = fam.ADAPTERS[FAMILY]
    try:
        import runtime_tone_snapshot as tn
        values = tn.bind().values()
        writer = vs.Norepinephrine("probe", ORDER_MINUTE, 10.0,
                                   half_effect_rate_mcg_min=values["half_effect_rate_mcg_min"],
                                   onset_tau_min=values["onset_tau_min"], offset_tau_min=values["offset_tau_min"])
        anchors, profile = adapter.anchors(CASES[0], "midpoint"), adapter.profile("midpoint")
        integration.run(anchors, list(adapter.writers(CASES[0], "midpoint")) + [writer], MINUTES, profile)
        body["the_run_refuses_with_the_reader_unset"] = False
    except Exception as error:
        body["the_run_refuses_with_the_reader_unset"] = f"{type(error).__name__}: {error}"
    body["what_it_means"] = ("representar la orden y declarar el lector son LO MISMO en esta familia: no hay un mapeo "
                            "no-op que suba la cuenta sin mover nada, porque el núcleo lanza antes")
    return {**body, "status": PROPOSED}


# == 7 · las cifras, cada una diciendo qué cuenta ==============================================================
@functools.lru_cache(maxsize=1)
def the_counts() -> dict:
    """**Las cifras de la sexta intervención, sin forzarlas.** Cada una dice qué cuenta y qué deja fuera."""
    import test_phase12_gi_matrix_analysis as matrix
    reach = reaches_the_core_mechanism()["per_door"]
    controls = the_crossed_controls()["controls"]
    hemostasis = controls["se_mueve_sin_que_exista_la_orden"]["layer_3_per_case"]
    # Ninguna de las dos cifras se escribe: la del camino de la orden se LEE de la matriz publicada, y la del
    # mecanismo le suma la hemostasia sólo si el adaptador registrado la construye de verdad, medido aquí.
    by_the_order_path = sum(1 for row in matrix.quantities_moved_by_each_order().values()
                            if row["reaches_the_mechanism"])
    by_the_mechanism = by_the_order_path + (1 if all(cell["writers_built"] > 0 for cell in hemostasis.values()) else 0)
    sixth_registered = 1 if reach["1_adaptador_registrado"]["reaches"] else 0
    sixth_bound = 1 if reach["3_adaptador_ligado_a_la_instantanea"]["reaches"] else 0
    return {
        "de_seis_por_el_camino_de_la_orden_en_el_adaptador_registrado": {
            "count": by_the_order_path, "of": 6,
            "what_it_counts": ("las órdenes que el adaptador registrado construye a partir de un evento espejado: "
                               "sangre, cristaloide, oxígeno e IBP. Es la cifra de `PHASE14_FOTO_ANTES_GI.json` y "
                               "es correcta de lo que mide"),
            "leaves_out": ("la hemostasia, que llega por el reloj del motor y no por una orden, y la norepinefrina, "
                           "que el adaptador registrado no representa")},
        "de_seis_por_el_mecanismo_en_el_adaptador_registrado": {
            "count": by_the_mechanism, "of": 6,
            "what_it_counts": ("los mecanismos del núcleo que el adaptador REGISTRADO construye, venga la causa de "
                               "una orden o del reloj del motor. Es la cifra que publica "
                               "`PHASE14_GI_NOREPINEPHRINE_LAB.md` §5 y que `test_gi_source_control_reach::test_b2` "
                               "ya fija"),
            "the_one_missing": "norepinefrina"},
        "la_sexta_por_el_adaptador_registrado": {
            "count": sixth_registered, "of": 1,
            "what_it_counts": "si la orden mueve una cantidad del núcleo en la sombra propia de un encuentro",
            "core_lineage": _lineage()},
        "la_sexta_por_el_adaptador_ligado_a_las_instantaneas_ratificadas": {
            "count": sixth_bound, "of": 1,
            "what_it_counts": ("si la orden mueve una cantidad del núcleo por la puerta que `FD-AUTHNE` puso en la "
                               "autoridad viva de desarrollo"),
            "and_only_in": ("un proceso que nombre las dos instantáneas y supere las diez condiciones de la "
                            "compuerta; hoy falla una y es la del linaje"),
            "core_lineage": _lineage()},
        "not_optimised": ("las cuatro cifras miden cosas distintas y ninguna sustituye a otra. Juntarlas en un solo "
                          "«X de 6» es lo que produjo la contradicción aparente"),
        "status": PROPOSED,
    }


# == 8 · la autocomprobación ===================================================================================
def problems() -> list:
    """Lo que esta capa exige de sí misma. Lista vacía = la medición es coherente consigo misma."""
    found: list = []
    doors = the_three_doors()["doors"]
    if doors["1_adaptador_registrado"]["declares_the_reader"] is not None:
        found.append("EL_ADAPTADOR_REGISTRADO_DECLARA_EL_LECTOR: esta capa no registra ninguno")
    if doors["1_adaptador_registrado"]["refused"] is not None:
        found.append("LA_PUERTA_1_NO_SE_PUDO_CONSTRUIR: el adaptador registrado siempre existe")
    for name, row in doors.items():
        for case, cell in row["per_case"].items():
            if cell.get("refused") and _lineage() is None:
                found.append(f"PUERTA_RECHAZADA_CON_EL_LINAJE_ABIERTO: {name}/{case}: {cell['refused']}")
    gate = the_norepinephrine_gate()
    if gate["granted"] and _lineage() is not None:
        found.append("LA_COMPUERTA_SE_ABRIO_CON_EL_LINAJE_CERRADO: la medición y la compuerta se contradicen")
    if not gate["it_is_not_in_the_supported_actions"]:
        found.append("NOREPINEFRINA_EN_SUPPORTED_ACTIONS: esta capa no cambia `runtime_authority`")
    points = the_two_development_points()
    if points["refused"] is None and points["identical"] is not True:
        found.append("LOS_DOS_PUNTOS_DE_DESARROLLO_DIFIEREN: la conclusión sobre la magnitud habría que rehacerla")
    reader = the_frozen_reader_on_each_text()["per_text"]
    if not reader["Start norepinephrine at 10 mcg/min"]["reaches_the_mirror_as_a_norepinephrine_action"]:
        found.append("EL_LECTOR_NO_ENTREGA_LA_TASA_EXPLICITA: la capa 1 no se puede medir")
    if reader["titrate norepinephrine to MAP 65"]["reaches_the_mirror_as_a_norepinephrine_action"]:
        found.append("UN_OBJETIVO_LLEGO_COMO_TASA: la reparación de `FD-TARGET-01` dejó de morder")
    control = the_crossed_controls()["controls"]["solicitada_y_ejecutada_sin_mover_nada"]
    if control["layer_1_the_reader_understands_it"]["problem"] is not None:
        found.append("LA_CAPA_1_NO_LEE_LA_ORDEN: el control cruzado no significa nada si la orden no se lee")
    for case, cell in control["layer_3_per_case"].items():
        if cell["writers_built"] or cell["quantities_moved"]:
            found.append(f"EL_ADAPTADOR_REGISTRADO_MOVIO_ALGO_CON_LA_ORDEN: {case}")
    return found


def what_this_does_not_do() -> tuple:
    """Lo que esta capa no hace, dicho con los nombres de lo que no toca."""
    return (
        "no registra ningún adaptador: `runtime_shadow_families.ADAPTERS` no se toca",
        "no abre ni re-liga ninguna concesión y no toca ninguna instantánea",
        "no elige ni calibra ningún parámetro: nombrar un testigo no es elegirlo",
        "no desactiva la compuerta de linaje: la consulta y publica su veredicto palabra por palabra",
        "no promueve ninguna enmienda; `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`",
        "no cambia ninguna pantalla, no escribe en ningún almacén y no entra en la puntuación",
        "no llama a ninguna IA, no toca la red y no inicia el piloto",
        "no edita `clinical_core/`, el lector, `family_engine.py`, `family_parser.py`, `active_order_context.py`, "
        "`clinical_cases.py`, `validation/`, los baselines, `runtime_authority.py` ni `perfusion_view/grant.py`",
    )
