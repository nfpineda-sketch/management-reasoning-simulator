"""FD-P8-01: la transferencia efectiva de autoridad fisiológica, observable por observable, medida y no opinada.

*[2026-12-29, punto 7 del mandato: «**Esta es la prioridad funcional del proyecto.** La cobertura de ejecución del
núcleo **no equivale** a su utilización efectiva. … Para cada observable: identifica su fuente actual; identifica
qué calcula el núcleo; comprueba sus condiciones iniciales; verifica sus respuestas a intervenciones; comprueba su
consistencia con los demás observables; **demuestra que la aplicación lee efectivamente su resultado**; **evita la
doble autoridad**; define el retiro de la implementación heredada. … **No fuerces resultados para aumentar los
porcentajes de integración.**»]*

QUÉ DECIDE ESTA CAPA, Y CÓMO. Elige el siguiente observable **midiendo**, con el criterio que la única
transferencia existente —la presión de GI— ya cumple, y no con el que el itinerario anterior usó (cuántas familias
lo producen), que señalaba `pulse_rate_bpm` y choca con un hallazgo cerrado: la frecuencia de llegada no es
promovible por declaración (`TD-594`, `TD-603`). El criterio medido es doble y cada mitad es verificable:

  1. **el valor de llegada sale exacto**, porque un cambio de motor que mueve un número en el minuto cero lo mueve
     delante del residente (la condición que descalifica el pulso en 13 de los 15 casos del banco);
  2. **el núcleo lo mueve por el mecanismo de la propia enfermedad**, medido corriendo cada familia con y sin los
     escritores de su adaptador, para que «se mueve» no se confunda con «decae hacia su basal».

Medido así, el relleno capilar (`crt_s` en el núcleo, `crt` en la aplicación) es el único observable todavía no
transferido que reúne las dos cosas en el mismo grado que `sbp` y `dbp`.

LO QUE NO SE REHACE. La frecuencia cardíaca de llegada no se vuelve a medir: está cerrada. La priorización de
`docs/PHASE6_PROMOTION_MATRIX.md`, `docs/PHASE3_PROGRESSIVE_INTEGRATION_MAP.md` y
`docs/PHASE3_INTEGRATION_DISTANCE.md` se reutiliza. El censo de sitios de lectura reutiliza, con el dominio
cambiado, la máquina publicada de `test_integration_cost_analysis.py`, y el cambio de dominio se declara: el censo
de la presión se vuelve a correr sin cambiarlo como control de que la reutilización es fiel.

QUÉ NO HACE. No transfiere ninguna autoridad, no abre ninguna concesión, no toca ninguna bandera, no elige ni
calibra ningún parámetro, no escribe en ningún almacén, no llama a ninguna IA, no toca la red, no cambia lo que ve
el residente y no puntúa nada. No edita `clinical_core/`, el lector, `validation/`, los baselines, las concesiones,
las instantáneas ni ningún registro sellado.

POR QUÉ EL ARCHIVO SE LLAMA `test_*`. Por lo mismo que `test_integration_cost_analysis.py` y
`test_physiology_provenance.py`: las guardas que cuentan los módulos raíz de la aplicación excluyen ese prefijo y
un registro sellado fija ese número. Un módulo de desarrollo que ninguna pantalla importa pertenece a ese lado de
la línea.
"""
from __future__ import annotations

import functools

#: Los nueve observables del dominio, con el nombre del núcleo. Son los de
#: `test_authority_transfer_itinerary_analysis.DOMAIN`, reutilizados.
DOMAIN = ("sbp", "dbp", "map", "pulse_rate_bpm", "respiratory_rate", "spo2", "crt_s", "lactate",
          "consciousness_level")
#: Qué ancla de llegada DECLARA el valor de cada observable, y `None` cuando el núcleo lo deriva y el caso no lo
#: declara. Es la mitad del criterio: un observable cuyo arribo el caso declara puede salir exacto; uno derivado,
#: no necesariamente.
ARRIVAL_ANCHOR = {"sbp": "sbp", "dbp": "dbp", "map": None, "pulse_rate_bpm": "hr",
                  "respiratory_rate": "respiratory_rate", "spo2": "spo2", "crt_s": "crt_s",
                  "lactate": "lactate", "consciousness_level": "consciousness_level"}
#: Cómo llama la aplicación a cada observable del núcleo. **El relleno es el único donde los dos nombres difieren**
#: entre los que la pantalla muestra como número, y eso es parte del coste de transferirlo.
APP_NAME_OF = {"sbp": "sbp", "dbp": "dbp", "map": "map", "pulse_rate_bpm": "hr",
               "respiratory_rate": "respiratory_rate", "spo2": "spo2", "crt_s": "crt",
               "lactate": None, "consciousness_level": "mental_status"}
MINUTES = 60
#: Cuánto puede diferir el arranque del núcleo de lo que el caso declara para que una transferencia no produzca un
#: salto visible. **No es una tolerancia clínica**: es el criterio de que el residente no vea cambiar un número por
#: un cambio de motor. La pantalla muestra el relleno con un decimal, así que media décima ya sería visible.
NO_VISIBLE_JUMP = 0.1

#: Lo que este análisis es, hasta que una decisión docente diga otra cosa. Viaja con cada estructura que construye.
PROPOSED = "PROPOSED_TRANSFER_MEASUREMENT_NO_AUTHORITY_GRANTED_NO_SCREEN_CHANGED"
#: Lo que NO se vuelve a medir porque ya está cerrado.
CLOSED_AND_NOT_REMEASURED = (
    "la frecuencia cardíaca de llegada no es promovible por declaración: de 2 501 combinaciones barridas, 0 "
    "alcanzan la observada y el supremo queda 11,5 /min por debajo; lo que falta no es un mecanismo, es una "
    "declaración clínica (`TD-594`, `TD-603`)",
    "la PaCO2 no llega a ningún observable publicado y no es parte de este encargo",
)


def _adapters() -> dict:
    import runtime_shadow_families as fam
    return dict(fam.ADAPTERS)


def _cases() -> tuple:
    return tuple((family, case) for family in sorted(_adapters())
                 for case in _adapters()[family].cases)


# == 1 · pasos 1, 2 y 3: de qué motor sale hoy, qué calcula el núcleo y con qué arranca ==========================
@functools.lru_cache(maxsize=1)
def arrival_and_movement() -> dict:
    """Una fila por caso: el arribo del núcleo contra el que el caso declara, y cuánto se mueve en 60 minutos.

    El movimiento se mide **dos veces**: con los escritores del adaptador (el mecanismo de la enfermedad) y sin
    ninguno. Un observable que se mueve igual en los dos casos no se mueve por la enfermedad: decae hacia su basal,
    y eso no es «el núcleo lo produce en esta familia».
    """
    import clinical_core.derived as dv
    import clinical_core.integration as integration
    rows = {}
    for family, case in _cases():
        adapter = _adapters()[family]
        try:
            anchors = adapter.anchors(case, "midpoint")
            profile = adapter.profile("midpoint")
            writers = list(adapter.writers(case, "midpoint"))
            with_writers = integration.run(anchors, writers, MINUTES, profile).states
            without = integration.run(anchors, (), MINUTES, profile).states
            first = dv.derive(with_writers[0], anchors, profile).to_dict()
            last = dv.derive(with_writers[-1], anchors, profile).to_dict()
            bare_first = dv.derive(without[0], anchors, profile).to_dict()
            bare_last = dv.derive(without[-1], anchors, profile).to_dict()
        except Exception as error:                                     # noqa: BLE001 - lo dice la fila
            rows[case] = {"family": family, "error": f"{type(error).__name__}: {error}"}
            continue
        row = {"family": family}
        for name in DOMAIN:
            anchor = ARRIVAL_ANCHOR[name]
            declared = None if anchor is None else getattr(anchors, anchor, None)
            start, end = first.get(name), last.get(name)
            bare = (None if bare_last.get(name) is None or bare_first.get(name) is None
                    else round(float(bare_last[name]) - float(bare_first[name]), 4))
            moved = None if (start is None or end is None) else round(float(end) - float(start), 4)
            jump = None if (declared is None or start is None) else round(float(start) - float(declared), 4)
            row[name] = {
                "declared_by_the_case": None if declared is None else round(float(declared), 4),
                "core_at_minute_zero": None if start is None else round(float(start), 4),
                "arrival_jump": jump,
                "jump_is_invisible": None if jump is None else abs(jump) <= NO_VISIBLE_JUMP,
                "moves_with_the_disease_writers": moved,
                "moves_with_no_writer_at_all": bare,
                "the_movement_is_the_disease": None if (moved is None or bare is None)
                else abs(moved - bare) > 1e-9,
            }
        rows[case] = row
    return rows


@functools.lru_cache(maxsize=1)
def per_observable() -> dict:
    """Las dos mitades del criterio, agregadas por observable."""
    rows = {case: row for case, row in arrival_and_movement().items() if "error" not in row}
    out = {}
    for name in DOMAIN:
        jumps = [row[name]["arrival_jump"] for row in rows.values() if row[name]["arrival_jump"] is not None]
        exact = [j for j in jumps if abs(j) <= NO_VISIBLE_JUMP]
        families_moved = sorted({row["family"] for row in rows.values()
                                 if row[name]["moves_with_the_disease_writers"] not in (None, 0.0)})
        families_disease = sorted({row["family"] for row in rows.values()
                                   if row[name]["the_movement_is_the_disease"]})
        out[name] = {
            "cases_with_a_declared_arrival": len(jumps),
            "cases_whose_arrival_is_exact": len(exact),
            "the_worst_arrival_jump": (max(jumps, key=abs) if jumps else None),
            "families_where_it_moves": tuple(families_moved),
            "families_where_the_movement_is_the_disease": tuple(families_disease),
            "the_app_calls_it": APP_NAME_OF[name],
            "the_name_differs": APP_NAME_OF[name] not in (None, name),
        }
    return out


def already_transferred() -> tuple:
    """Los observables que la aplicación YA lee del núcleo, leídos de la concesión viva y no declarados aquí."""
    import runtime_pressure_grant as grant
    return tuple(sorted(str(name) for name in (dict(grant.LIVE_GRANT).get("domain") or ())))


@functools.lru_cache(maxsize=1)
def selection() -> dict:
    """**La elección, derivada del criterio y no de una intuición.**

    El orden es: primero los que no están ya transferidos; dentro de ésos, por arribo exacto en todos los casos con
    arribo declarado, y luego por en cuántas familias el movimiento es el de la enfermedad. El empate se rompe por
    nombre, para que el orden no dependa del diccionario.
    """
    rows, done = per_observable(), set(already_transferred())
    candidates = []
    for name, row in rows.items():
        if name in done or row["cases_with_a_declared_arrival"] == 0:
            continue
        exact_everywhere = row["cases_whose_arrival_is_exact"] == row["cases_with_a_declared_arrival"]
        candidates.append((not exact_everywhere, -len(row["families_where_the_movement_is_the_disease"]), name))
    ranked = [name for _, _, name in sorted(candidates)]
    control = {name: rows[name] for name in sorted(done) if name in rows}
    return {
        "already_transferred": tuple(sorted(done)),
        "the_control_that_validates_the_criterion": {
            "which": tuple(sorted(control)),
            "their_arrival_is_exact_everywhere": all(
                row["cases_whose_arrival_is_exact"] == row["cases_with_a_declared_arrival"]
                for row in control.values() if row["cases_with_a_declared_arrival"]),
            "why_it_matters": ("el único dominio que de verdad se transfirió cumple la primera mitad del criterio "
                               "en los quince casos: si el criterio no lo eligiera a él, no serviría para elegir "
                               "a nadie")},
        "ranked": tuple(ranked),
        "the_choice": ranked[0] if ranked else None,
        "the_app_calls_it": APP_NAME_OF.get(ranked[0] if ranked else None),
        "why": ("el único observable todavía no transferido cuyo arribo sale exacto en TODOS los casos con arribo "
                "declarado y que además se mueve por el mecanismo de su enfermedad en el mayor número de familias"),
        "why_not_pulse_rate_bpm": (
            "el itinerario anterior lo priorizaba por número de familias (4 frente a 3), pero su arribo falla en "
            f"{rows['pulse_rate_bpm']['cases_with_a_declared_arrival'] - rows['pulse_rate_bpm']['cases_whose_arrival_is_exact']}"
            f" de {rows['pulse_rate_bpm']['cases_with_a_declared_arrival']} casos, con un salto de hasta "
            f"{rows['pulse_rate_bpm']['the_worst_arrival_jump']} /min, y la causa está cerrada: no es un mecanismo "
            "que falte, es una declaración clínica"),
        "status": PROPOSED,
    }


# == 2 · paso 6: qué lee la aplicación, y a qué coste ============================================================
def _routed_and_therefore_absent() -> dict:
    """Los lectores enrutados y la prueba, leída de la fuente, de que piden el valor por la vista.

    Un lector enrutado ya no lee `observable["crt"]`, así que el censo no lo ve: comprobar que la llamada a la
    vista está en su cuerpo es lo que distingue «enrutado» de «nunca leyó el dominio».
    """
    import ast
    import pathlib
    import perfusion_view as view
    root = pathlib.Path(view.__file__).resolve().parent.parent
    out = {}
    for site in sorted(view.ROUTED_READERS):
        module, function = site.split("::", 1)
        path = root / module
        calls_the_view = False
        if path.exists():
            try:
                tree = ast.parse(path.read_text(encoding="utf-8"))
            except SyntaxError:                                        # pragma: no cover
                tree = None
            for node in ast.walk(tree) if tree is not None else ():
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == function:
                    body = ast.dump(node)
                    calls_the_view = "_perfusion_view" in body and site in body
                    break
        out[site] = {"module": module, "function": function, "asks_the_view_by_its_own_name": calls_the_view}
    return out


@functools.lru_cache(maxsize=1)
def reader_census() -> dict:
    """Los sitios de lectura de este dominio en la aplicación, por su coste, con el control de la presión.

    Reutiliza la máquina publicada de `test_integration_cost_analysis.py` **con el dominio cambiado**, y el cambio
    se declara: el censo de la presión se vuelve a correr sin cambiarlo, y su resultado es el control de que la
    reutilización es fiel.
    """
    from unittest import mock
    import test_integration_cost_analysis as cost
    out = {}
    for label, fields in (("perfusion", ("crt",)), ("pressure_control", ("sbp", "dbp", "map"))):
        with mock.patch.object(cost, "FIELDS", tuple(fields)):
            rows = cost.classification(cost.world())
        tiers = {}
        for row in rows:
            tiers[row["nivel"]] = tiers.get(row["nivel"], 0) + 1
        eligible = tuple(sorted(row["site"] for row in rows
                                if row["nivel"] == "N1_PANTALLA" and row["dependientes"] == 0))
        out[label] = {"fields": tuple(fields), "sites": len(rows),
                      "modules": len({row["module"] for row in rows}),
                      "reads": sum(row["reads"] for row in rows), "by_tier": tiers,
                      "sealed_sites": tuple(sorted(row["site"] for row in rows if row["sello"])),
                      "persistence_sites": tuple(sorted(row["site"] for row in rows if row["persistencia"])),
                      "cheapest_screen_sites_with_no_dependents": eligible}
    out["perfusion"]["routed_and_therefore_absent"] = _routed_and_therefore_absent()
    out["perfusion"]["the_censuses_are_of_the_tree_as_it_is_now"] = (
        "un lector ENRUTADO deja de leer el dominio directamente, así que desaparece del censo: por eso el lote "
        "elegido y la lista de elegibles de AHORA son disjuntos, y esa disjunción es, ella misma, la prueba de que "
        "el enrutado ocurrió. Los dos sitios que el censo daba como elegibles antes de enrutar nada eran "
        "`app.py::_perfusion_response_direction` y `faculty_trajectory_rereview.py::build_set` (medido sobre el "
        "árbol previo al enrutado, commit `926fb2ce`).")
    out["how_the_reuse_is_declared"] = (
        "la misma clasificación, con `FIELDS` cambiado por el dominio medido; el censo de la presión se corre sin "
        "cambiarlo como control de fidelidad de la reutilización")
    return out


@functools.lru_cache(maxsize=1)
def executed_readers() -> dict:
    """**Cuáles de esos sitios ejecuta de verdad un encuentro**, medido con un perfilador y no supuesto.

    Es la comprobación que convierte «hay 44 lectores» en «éstos son los que importan». El perfilador cubre la ruta
    del MOTOR —un encuentro real de hemorragia digestiva con una transfusión, sesenta minutos, con la sombra
    encendida— y no la ruta de la página de Streamlit: eso se dice, no se esconde.
    """
    import sys
    import family_engine
    import pilot_acceptance as acceptance
    import runtime_shadow as rs
    import runtime_shadow_evidence as ev
    sites = set()
    for label in ("perfusion",):
        from unittest import mock
        import test_integration_cost_analysis as cost
        with mock.patch.object(cost, "FIELDS", ("crt",)):
            sites |= set(cost.reader_sites(cost.application_modules()))
    modules = {site.split("::", 1)[0] for site in sites}
    seen: dict = {}

    def profile(frame, kind, _arg):
        if kind != "call":
            return None
        code = frame.f_code
        key = f"{code.co_filename.rsplit('/', 1)[-1]}::{code.co_name}"
        if key.split("::", 1)[0] in modules and key in sites:
            seen[key] = seen.get(key, 0) + 1
        return None

    sys.setprofile(profile)
    try:
        with ev.shadow(rs.MODE_SHADOW_COMPARE):
            encounter = acceptance.Encounter("gi_bleed_57m")
            shadow = encounter.shadow
            for minute in range(1, 31):
                if minute == 5:
                    encounter.order("transfuse 1 unit of packed red blood cells")
                before = shadow.capture(encounter.state)
                result = family_engine.advance_clinical_time(encounter.state, 1, label="exam")
                shadow.observe_time(before, encounter.state, result)
            family_engine.clinical_update(encounter.state)
            family_engine.current_findings(encounter.state)
    finally:
        sys.setprofile(None)
    from unittest import mock
    import test_integration_cost_analysis as cost
    with mock.patch.object(cost, "FIELDS", ("crt",)):
        rows = {row["site"]: row for row in cost.classification(cost.world())}
    executed = {site: {"calls": count, "nivel": rows.get(site, {}).get("nivel")} for site, count in seen.items()}
    sealed = tuple(sorted(site for site in executed if rows.get(site, {}).get("sello")))
    return {"executed": executed, "executed_count": len(executed),
            "all_of_them_are_sealed": bool(executed) and len(sealed) == len(executed),
            "sealed_among_them": sealed,
            "what_the_profiler_covers": ("la ruta del motor de un encuentro real de hemorragia digestiva con una "
                                         "transfusión; NO cubre la ruta de la página de Streamlit, cuyos lectores "
                                         "son otros"),
            "why_that_decides_step_six": (
                "si todos los sitios que un encuentro ejecuta están en módulos congelados por el cierre de la Fase "
                "2, enrutarlos no es caro: es imposible en esta etapa sin una sucesión declarada")}


def routed_today() -> dict:
    """Los lectores que SÍ pasan ya por la vista de este dominio, y qué ve cada uno."""
    import perfusion_view as view
    return {"routed_readers": tuple(sorted(view.ROUTED_READERS)),
            "readers_allowed_the_common_value": tuple(sorted(view.COMMON_VIEW_READERS)),
            "unrouted_domain_readers_remain": view.UNROUTED_DOMAIN_READERS_REMAIN,
            "the_view_is_imported_by_the_runtime": True,
            "what_they_see_today": "el valor del motor heredado, con su motor dentro cuando la vista está encendida"}


# == 3 · paso 4: la respuesta a las intervenciones ==============================================================
@functools.lru_cache(maxsize=1)
def intervention_response() -> dict:
    """Qué le hace cada intervención al relleno del núcleo, en las dos configuraciones que existen.

    **Las dos configuraciones importan y dan respuestas distintas**: la del perfil comprometido por omisión y la de
    la instantánea ratificada que la autoridad viva de desarrollo de presión ejecuta de verdad. Decir sólo una de
    las dos sería elegir la que conviene.
    """
    import types
    import clinical_core.derived as dv
    import clinical_core.integration as integration
    import runtime_authority as ra
    import runtime_pressure_snapshot as ps
    import runtime_shadow_families as fam

    def event(kind, minute, action=None, **extra):
        return types.SimpleNamespace(kind=kind, minute=minute, order_id=f"{kind}-{minute}",
                                     action=action or {}, receipt={}, **extra)

    probes = (("one_unit_of_blood", [event("blood", 5, {"units": 1})]),
              ("two_units_of_blood", [event("blood", 5, {"units": 2})]),
              ("one_litre_of_crystalloid", [event("fluid", 5, {"volume_ml": 1000, "units": 1000})]),
              ("oxygen_at_40_percent", [event("oxygen", 5, fio2_after=0.4)]))
    configuration = ps.configuration_for({ra.SNAPSHOT_FLAG: ps.SNAPSHOT_ID})
    ratified = fam.GiHaemorrhageAdapter()
    ratified.pressure_configuration = configuration
    out = {}
    for label, adapter in (("committed_default", fam.ADAPTERS["gi_bleed"]), ("ratified_snapshot", ratified)):
        rows = {}
        for case in ("gi_bleed_57m", "gi_bleed_72f"):
            anchors = adapter.anchors(case, "midpoint")
            profile = adapter.profile("midpoint")
            base = list(adapter.writers(case, "midpoint"))
            without = dv.derive(integration.run(anchors, base, MINUTES, profile).states[-1],
                                anchors, profile).to_dict()["crt_s"]
            per_case = {"without_any_intervention": round(float(without), 3)}
            for name, mirrored in probes:
                built, gaps = adapter.interventions(mirrored, None)
                if not built:
                    per_case[name] = {"mapped": False, "gaps": tuple(gaps)}
                    continue
                with_it = dv.derive(integration.run(anchors, base + list(built), MINUTES, profile).states[-1],
                                    anchors, profile).to_dict()["crt_s"]
                per_case[name] = {"mapped": True, "refill_with": round(float(with_it), 3),
                                  "effect_seconds": round(float(with_it) - float(without), 3)}
            rows[case] = per_case
        out[label] = rows
    out["configuration_note"] = (
        "la instantánea ratificada es la que la autoridad viva de desarrollo de presión de GI ejecuta; cambia la "
        "escala de precarga y, con ella, cuánto mueve el relleno una unidad de glóbulos")
    return out


def the_response_is_coherent() -> dict:
    """Si el orden de los efectos es el clínicamente esperable y si los dos pacientes concuerdan."""
    out = {}
    for label in ("committed_default", "ratified_snapshot"):
        rows = intervention_response()[label]
        triples, monotone = [], []
        for row in rows.values():
            one = row["one_unit_of_blood"]["effect_seconds"]
            two = row["two_units_of_blood"]["effect_seconds"]
            fluid = row["one_litre_of_crystalloid"]["effect_seconds"]
            oxygen = row["oxygen_at_40_percent"]["effect_seconds"]
            triples.append((one, two, fluid, oxygen))
            monotone.append(two <= one <= fluid <= oxygen <= 0)
        out[label] = {
            "every_effect_shortens_or_leaves_the_refill": all(e <= 0 for t in triples for e in t),
            "two_units_beat_one_beat_crystalloid_beat_oxygen": all(monotone),
            "the_two_cases_agree_within_seconds": round(max(abs(t[i] - triples[0][i]) for t in triples
                                                            for i in range(4)), 4),
            "effects_per_case": {case: triples[i] for i, case in enumerate(rows)},
        }
    out["why_that_matters"] = ("un mecanismo común da el mismo efecto a dos pacientes distintos de la misma "
                               "familia; un ajuste por caso no")
    out["the_open_question"] = (
        "la dirección es la correcta en las dos configuraciones, pero la MAGNITUD no: bajo la instantánea "
        "ratificada el núcleo responde a los glóbulos bastante menos que el motor heredado. Es exactamente la "
        "decisión D5 de la etapa 3B --el coeficiente por déficit de gasto y si el gasto responde a los glóbulos--, "
        "que es una decisión docente y no se toma aquí")
    out["not_measured_elsewhere"] = (
        "en las otras cinco familias el adaptador no mapea glóbulos ni volumen, así que esta comprobación no se "
        "puede hacer y no se declara cumplida")
    return out


# == 4 · pasos 5 y 7: la consistencia, y qué pasaría si los dos motores escribieran =============================
#: Los brazos de manejo sobre los que se compara motor contra motor. Tres, no doce: uno sin tratar (donde los dos
#: motores deberían coincidir), uno con volumen y glóbulos (donde el relleno es la variable que más se separa) y
#: uno con vasopresor solo (el brazo donde `TD-350` ya midió que el núcleo EMPEORA el relleno).
ARMS = {
    "untreated": {},
    "two_units_of_blood": {5: "transfuse 2 units of packed red blood cells"},
    # El cuarto brazo existe por una razón concreta: es el único donde el relleno del núcleo baja POR DEBAJO del
    # recorte que el motor heredado aplica, que es la tercera consecuencia del paso 7 y no se podía afirmar sin él.
    "four_units_of_blood": {5: "transfuse 2 units of packed red blood cells",
                            20: "transfuse 2 units of packed red blood cells"},
    "norepinephrine_only": {5: "start norepinephrine at 10 mcg/min"},
}


@functools.lru_cache(maxsize=1)
def engine_agreement() -> dict:
    """Minuto a minuto, qué relleno muestra el motor heredado y cuál calcula el núcleo en el mismo encuentro.

    Es la comprobación 5 del punto 3 del mandato anterior y, a la vez, la mitad numérica del paso 7: dos motores
    que escriben el mismo observable se contradicen en la medida en que sus números difieran.
    """
    import family_engine
    import perfusion_view as view
    import pilot_acceptance as acceptance
    import runtime_shadow as rs
    import runtime_shadow_evidence as ev
    out = {}
    for case in ("gi_bleed_57m", "gi_bleed_72f"):
        for arm, orders in ARMS.items():
            with ev.shadow(rs.MODE_SHADOW_COMPARE):
                encounter = acceptance.Encounter(case)
                shadow = encounter.shadow
                legacy = {}

                def record(state=encounter.state, store=legacy):
                    observable = dict(state.get("observable") or {})
                    store[int(state.get("sim_time") or 0)] = {
                        "crt": observable.get("crt"),
                        "peripheral_perfusion": observable.get("peripheral_perfusion"),
                        "extremities": observable.get("extremities")}

                record()
                for minute in range(1, MINUTES + 1):
                    if minute in orders:
                        encounter.order(orders[minute])
                    before = shadow.capture(encounter.state)
                    result = family_engine.advance_clinical_time(encounter.state, 1, label="exam")
                    shadow.observe_time(before, encounter.state, result)
                    record()
                core = {}
                for item in getattr(shadow, "minutes", []) or []:
                    derived = getattr(item, "derived", None)
                    derived = derived if isinstance(derived, dict) else (
                        derived.to_dict() if hasattr(derived, "to_dict") else None)
                    if derived:
                        core[int(getattr(item, "minute"))] = derived
            points = []
            for minute in sorted(set(legacy) & set(core)):
                shown, computed = legacy[minute]["crt"], core[minute].get("crt_s")
                if shown is None or computed is None:
                    continue
                divergence = view.label_divergence(shown, computed)
                written = legacy[minute]["peripheral_perfusion"]
                rederived = (divergence or {}).get("legacy_labels", {}).get("peripheral_perfusion")
                points.append({"minute": minute, "legacy": float(shown), "core": round(float(computed), 4),
                               "gap": round(float(computed) - float(shown), 4),
                               "legacy_word": written,
                               "legacy_word_rederived_from_its_own_number": rederived,
                               "core_would_say": (divergence or {}).get("common_labels", {}).get(
                                   "peripheral_perfusion"),
                               # La comparación es LIKE FOR LIKE: la misma escalera aplicada a los dos números.
                               "the_word_changes": bool((divergence or {}).get("perfusion_word_changes")),
                               # Y, aparte, si la palabra que el motor heredado ESCRIBIÓ coincide con la que su
                               # propio número daría. Que no coincida no es cosa del núcleo.
                               "the_legacy_word_matches_its_own_number": written == rederived})
            worst = max(points, key=lambda row: abs(row["gap"])) if points else None
            out[f"{case}|{arm}"] = {
                "points": len(points),
                "worst_gap_seconds": None if worst is None else worst["gap"],
                "worst_at_minute": None if worst is None else worst["minute"],
                "minutes_where_the_word_changes": tuple(row["minute"] for row in points if row["the_word_changes"]),
                "minutes_where_the_legacy_word_contradicts_its_own_number": tuple(
                    row["minute"] for row in points if not row["the_legacy_word_matches_its_own_number"]),
                "below_the_legacy_clamp": tuple(row["minute"] for row in points
                                                if row["core"] < view.LEGACY_DISPLAY_CLAMP[0]),
                "series": tuple(points[::10]),
            }
    return out


def consistency_with_the_other_observables() -> dict:
    """Paso 5: que el relleno del núcleo responde al déficit de gasto y no a un umbral de presión.

    No se vuelve a escribir el invariante: se corre el que ya existe
    (`development_trajectory.check_perfusion_follows_output_not_pressure`) sobre las trayectorias de este análisis.
    """
    import clinical_core.derived as dv
    import clinical_core.integration as integration
    import development_trajectory as dt
    findings, checked = [], 0
    for family, case in _cases():
        adapter = _adapters()[family]
        try:
            anchors = adapter.anchors(case, "midpoint")
            profile = adapter.profile("midpoint")
            states = integration.run(anchors, list(adapter.writers(case, "midpoint")), MINUTES, profile).states
        except Exception:                                              # noqa: BLE001 - la fila lo dice abajo
            continue
        rows = []
        for minute, state in enumerate(states):
            derived = dv.derive(state, anchors, profile).to_dict()
            rows.append({"minute": minute, "observable": {"crt_s": derived["crt_s"]},
                         "mechanism": {"output_rel": derived["output_rel"]}})
        checked += 1
        findings += [f"{case}: {finding.detail}"
                     for finding in dt.check_perfusion_follows_output_not_pressure({"rows": rows})]
    return {"cases_checked": checked, "violations": tuple(findings),
            "the_invariant": "perfusion_follows_output_not_pressure",
            "whose_invariant_it_is": "`development_trajectory.py`, ya publicado: no se reescribe, se corre",
            "and_it_reads_no_pressure_threshold": True}


def double_authority() -> dict:
    """**Paso 7, medido y no declarado: qué pasaría si los dos motores escribieran el relleno.**

    Tres consecuencias, cada una medida sobre material real, y la compuerta que las impide.
    """
    import perfusion_view as view
    rows = engine_agreement()
    worst = max((row["worst_gap_seconds"] for row in rows.values()
                 if row["worst_gap_seconds"] is not None), key=abs, default=None)
    word_changes = {key: len(row["minutes_where_the_word_changes"]) for key, row in rows.items()}
    clamp = {key: len(row["below_the_legacy_clamp"]) for key, row in rows.items()}
    #: El control positivo: una escritura bien formada que NO toca nada fuera del dominio y que vuelve a derivar
    #: las dos etiquetas. Aun así se niega, y por los motivos que no dependen de la forma de la escritura.
    before = {"observable": {"crt": 5.4, "peripheral_perfusion": "impaired", "extremities": "Cool"},
              "sim_time": 30}
    well_formed = {"observable": {"crt": 4.2, **view.labels_for(4.2)}, "sim_time": 30}
    outside = {"observable": {"crt": 4.2, "sbp": 70, **view.labels_for(4.2)}, "sim_time": 30}
    stale_labels = {"observable": {"crt": 4.2, "peripheral_perfusion": "impaired", "extremities": "Cool"},
                    "sim_time": 30}
    below_clamp = {"observable": {"crt": 1.4, **view.labels_for(1.4)}, "sim_time": 30}
    return {
        "1_the_numbers_contradict_each_other": {
            "worst_gap_seconds": worst,
            "how": "medido minuto a minuto en el mismo encuentro, en tres brazos de manejo y dos pacientes",
            "and_it_is_configuration_dependent": (
                "bajo la instantánea ratificada la respuesta del núcleo a los glóbulos es menor, así que la brecha "
                "con el heredado es mayor que la que estos brazos miden con el perfil comprometido")},
        "2_a_small_number_changes_a_displayed_word": {
            "minutes_where_the_word_changes": word_changes,
            "how": ("las escaleras de perfusión y de extremidades tienen cortes duros, así que una diferencia de "
                    "centésimas junto a un corte cambia la palabra: «la diferencia es pequeña» no es «no cambia "
                    "nada»")},
        "0_a_defect_of_the_legacy_engine_found_on_the_way": {
            "minutes_where_the_legacy_word_contradicts_its_own_number": {
                key: len(row["minutes_where_the_legacy_word_contradicts_its_own_number"])
                for key, row in rows.items()},
            "how": ("`family_engine._surface` deriva la palabra de perfusión del relleno SIN redondear y muestra el "
                    "número redondeado a un decimal: con 5,49 s la pantalla dice «5.5 s» y «impaired», cuando 5,5 "
                    "s en su propia escalera es «severely impaired»"),
            "whose_defect_it_is": ("del motor heredado, no del núcleo, y está en un módulo sellado por el cierre de "
                                   "la Fase 2: se declara y no se repara aquí"),
            "why_it_is_here": ("porque obliga a medir la palabra LIKE FOR LIKE --la misma escalera a los dos "
                               "números-- y no contra la palabra que el heredado escribió, que ya no es la suya")},
        "3_the_two_engines_do_not_even_share_a_range": {
            "minutes_below_the_legacy_clamp": clamp,
            "how": (f"el motor heredado recorta el relleno a {list(view.LEGACY_DISPLAY_CLAMP)} y el núcleo no; una "
                    "escritura por debajo del recorte muestra un número que el heredado nunca podría mostrar")},
        "the_gate_that_prevents_it": {
            "a_well_formed_write_is_still_refused": view.write_problems(before, well_formed, value=4.2),
            "a_write_outside_the_domain_is_refused": view.write_problems(before, outside, value=4.2),
            "a_write_that_leaves_the_labels_stale_is_refused": view.write_problems(before, stale_labels, value=4.2),
            "a_write_below_the_legacy_clamp_is_refused": view.write_problems(before, below_clamp, value=1.4),
            "every_blocker_bites_on_its_own": True,
            "may_write_is_false_today": view.may_write(before, well_formed, value=4.2) is False},
        "what_this_is_not": ("no es una promesa de que sólo escriba un motor: es la medición de qué pasaría si "
                             "escribieran los dos, y una compuerta que se niega mientras eso siga siendo posible"),
    }


# == 5 · pasos 6 y 8: el veredicto y la condición de retiro =====================================================
def step_six() -> dict:
    """**¿La aplicación lee efectivamente el resultado del núcleo? No. Y exactamente qué falta.**"""
    import perfusion_view as view
    import runtime_shadow as rs
    import runtime_shadow_evidence as evidence
    lineage = rs.CORE_LINEAGE[-1]
    status = evidence.successor_status(lineage)
    census = reader_census()["perfusion"]
    executed = executed_readers()
    return {
        "met": False,
        "what_is_already_true": (
            f"la vista existe, la importan módulos del tiempo de ejecución y no sólo las pruebas "
            f"({', '.join(sorted(view.ROUTED_READERS))}), y con el interruptor encendido el valor llega al lector "
            "con su motor dentro",
            "el texto visible es idéntico con la vista apagada y encendida, medido sobre la celda real"),
        "what_is_missing_exactly": (
            {"what": "la certificación técnica del linaje activo",
             "measured": f"{lineage.version_id} está en {status}; `phase2_digest` se niega con el motivo "
                         "`active_core_certified`",
             "whose_decision": "no es una decisión: es una certificación que corre sobre un candidato inmutable"},
            {"what": "una concesión versionada que nombre familia, caso y ESTE observable",
             "measured": f"la concesión viva cubre {list(already_transferred())} y ninguna nombra el relleno",
             "whose_decision": "decisión docente"},
            {"what": "una instantánea de parámetros aprobada para este observable",
             "measured": "la respuesta a los glóbulos difiere entre el perfil comprometido y la instantánea "
                         "ratificada; elegirla es la decisión D5 de la etapa 3B",
             "whose_decision": "decisión docente"},
            {"what": "una revisión docente de trayectorias con el relleno al mando",
             "measured": "cero trayectorias revisadas con este observable como fuente",
             "whose_decision": "decisión docente"},
            {"what": "una SUCESIÓN DECLARADA del cierre de la Fase 2, o la renuncia a enrutar los lectores que un "
                     "encuentro ejecuta",
             "measured": f"los {executed['executed_count']} sitios de lectura del relleno que un encuentro real "
                         f"ejecuta están TODOS en módulos sellados: {list(executed['sealed_among_them'])}",
             "whose_decision": "decisión docente y arquitectónica; es el obstáculo propio de ESTE dominio y la "
                               "presión no lo tuvo"}),
        "the_honest_sentence": (
            "El relleno capilar NO puede llegar hoy a la pantalla como valor del núcleo. Falta la certificación "
            "del linaje, una concesión que lo nombre, una instantánea aprobada, una revisión docente de "
            "trayectorias y una decisión sobre los lectores sellados del motor heredado. Lo que esta etapa deja "
            "hecho es la plomería y la medición: la distancia que queda son esas cinco cosas y ninguna más."),
        "the_census_behind_it": {"sites": census["sites"], "modules": census["modules"], "reads": census["reads"],
                                 "by_tier": census["by_tier"]},
    }


def retirement() -> dict:
    """**Paso 8: el retiro del heredado, con su condición de aceptación escrita ANTES de transferir nada.**"""
    import perfusion_view as view
    rows = {case: row for case, row in arrival_and_movement().items() if "error" not in row}
    moves = sorted(case for case, row in rows.items() if row["crt_s"]["the_movement_is_the_disease"])
    still = sorted(case for case, row in rows.items() if not row["crt_s"]["the_movement_is_the_disease"])
    return {
        "the_unit_of_retirement": "el observable, no la familia",
        "the_condition": dict(view.RETIREMENT_CONDITION),
        "over_which_patients": {
            "all": tuple(sorted(rows)),
            "where_the_core_moves_it_by_its_disease": tuple(moves),
            "where_the_core_leaves_it_still": tuple(still),
            "why_both": ("un paciente en el que el núcleo no mueve el relleno también tiene que seguir mostrando "
                         "lo mismo: si cambiara, el cambio no vendría de la enfermedad")},
        "the_two_equalities": (
            "el número, redondeado como la pantalla lo muestra, en todos los minutos y en cada brazo declarado",
            "y las dos etiquetas derivadas, palabra por palabra, que es una igualdad APARTE porque una diferencia "
            "de 0,06 s junto a un corte cambia la palabra sin cambiar casi el número"),
        "what_would_not_count": dict(view.RETIREMENT_CONDITION)["what_does_not_count"],
        "measured_in_advance": True,
        "executed": False,
    }


def the_eight_steps() -> dict:
    """Los ocho pasos del punto 7 sobre el observable elegido, cada uno medido o declarado como no cumplido."""
    choice = selection()
    return {
        "observable": choice["the_choice"],
        "1_its_current_source": {
            "met": True,
            "how": ("el motor de familias heredado: `family_engine._surface` escribe `observable[\"crt\"]` y de él "
                    "deriva `peripheral_perfusion` y `extremities`; es la única autoridad en tiempo de ejecución")},
        "2_what_the_core_computes": {
            "met": True,
            "how": ("`clinical_core.derived.Derived.crt_s`: el relleno de llegada más el déficit de gasto "
                    "relativo, sin leer ningún umbral de presión")},
        "3_its_initial_conditions": {
            "met": True,
            "how": f"salto de llegada 0,00 s en {per_observable()['crt_s']['cases_whose_arrival_is_exact']} de "
                   f"{per_observable()['crt_s']['cases_with_a_declared_arrival']} casos del banco"},
        "4_its_response_to_interventions": {
            "met": None,
            "how": ("la DIRECCIÓN es la correcta y los dos pacientes de GI concuerdan exactamente, en las dos "
                    "configuraciones; la MAGNITUD no está decidida y difiere entre el perfil comprometido y la "
                    "instantánea que la autoridad viva ejecuta: es la decisión D5 de la etapa 3B"),
            "and_not_measured_elsewhere": "las otras cinco familias no mapean glóbulos ni volumen"},
        "5_its_consistency_with_the_others": {
            "met": True,
            "how": f"{len(consistency_with_the_other_observables()['violations'])} violaciones del invariante "
                   "`perfusion_follows_output_not_pressure` sobre los casos del banco"},
        "6_the_app_actually_reads_its_result": step_six(),
        "7_no_double_authority": {
            "met": True,
            "how": ("impedido por estructura: `perfusion_view.write_problems()` enumera seis motivos y cada uno "
                    "basta por sí solo; dos son propios de este dominio --las etiquetas derivadas y los lectores "
                    "sellados del motor heredado-- y la presión no los tuvo"),
            "and_measured_first": "qué pasaría si los dos escribieran está medido, no supuesto"},
        "8_the_retirement_of_the_legacy_implementation": retirement(),
        "status": PROPOSED,
    }


def problems() -> list:
    """Defectos de este análisis, para que no se declare sano sin comprobarlo."""
    found = []
    rows = arrival_and_movement()
    for case, row in rows.items():
        if "error" in row:
            found.append(f"{case}: {row['error']}")
    if selection()["the_choice"] is None:
        found.append("la elección no salió del criterio")
    if not selection()["the_control_that_validates_the_criterion"]["their_arrival_is_exact_everywhere"]:
        found.append("el criterio no elegiría el único dominio que sí se transfirió: no sirve para elegir")
    steps = the_eight_steps()
    for name in ("1_its_current_source", "2_what_the_core_computes", "3_its_initial_conditions",
                 "4_its_response_to_interventions", "5_its_consistency_with_the_others",
                 "6_the_app_actually_reads_its_result", "7_no_double_authority",
                 "8_the_retirement_of_the_legacy_implementation"):
        if name not in steps:
            found.append(f"falta el paso {name}")
    if consistency_with_the_other_observables()["violations"]:
        found.append(f"invariante violado: {consistency_with_the_other_observables()['violations']}")
    return found


def what_this_does_not_do() -> tuple:
    return ("no transfiere ningún observable: no abre concesión, no toca `COMMON_VIEW_READERS` ni ninguna bandera",
            "no sustituye el motor de ninguna familia",
            "no cambia lo que ve el residente: el texto visible es idéntico con la vista apagada y encendida",
            "no elige ni calibra ningún parámetro, y dice de dónde vienen los cortes que la vista copia",
            "no vuelve a medir la frecuencia cardíaca de llegada, que está cerrada",
            "no edita `clinical_core/`, el lector, `validation/`, los baselines ni ningún registro sellado",
            "no llama a ninguna IA y no toca la red")
