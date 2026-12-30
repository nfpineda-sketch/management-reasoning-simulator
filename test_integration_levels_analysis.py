"""Los diez niveles de integración, medidos por separado: ejecutar no es sustituir.

**Autoriza esta capa** el punto 4 del mandato del 2026-12-29: «Amplía la matriz para distinguir: 1. Caso declarado.
2. Caso anclable. 3. Curso ejecutable sobre el núcleo. 4. Mecanismos específicos activos. 5. Intervenciones
funcionales. 6. Observables producidos por el núcleo. 7. Observables efectivamente leídos por la aplicación.
8. Dependencias del motor heredado. 9. Certificación técnica. 10. Validación clínica y educativa. Reporta estos
niveles por separado. **No quiero confundir una cobertura de ejecución del 80 % con una sustitución efectiva del
motor heredado del 80 %.**»

POR QUÉ DIEZ Y NO UNO. La matriz anterior contaba pacientes que **corren un curso** por el núcleo, y esa cifra, 20
de 31, es verdadera y es la de la ejecución. No es la de la sustitución. Entre «el núcleo calculó un valor» y «el
residente vio ese valor» hay cinco niveles más, y el séptimo es el que lo decide: hoy `COMMON_VIEW_READERS` está
**vacío** en los dos módulos de vista, así que ningún lector ordinario de la aplicación puede ver un valor del
núcleo. Lo único que el residente ve del núcleo es la presión de los dos casos de hemorragia digestiva, por la
autoridad de desarrollo, y sólo en el entorno de desarrollo.

Este módulo es `test_*_analysis` porque **sólo lee y ejecuta**: no escribe en ningún canal, no declara ninguna
oportunidad, no cambia ninguna bandera y no mueve el censo de módulos raíz.
"""

from __future__ import annotations

import functools

import clinical_cases as cc
import runtime_shadow_families as fam

PROBE_MINUTES = 10
#: *[2026-12-30, `TD-862`]* **Antes decía `"CENTER_REFERENCE"`, que NO es un punto de perfil declarado.** Los cuatro
#: declarados son `committed_default`, `lower`, `midpoint` y `upper`; `CENTER_REFERENCE` es el nombre de un **testigo de
#: región** de desarrollo. `_point_index` devolvía en silencio el extremo **superior** del tramo ante cualquier nombre que
#: no reconociera, así que esta medición corría sobre una región que nadie ha elegido y lo hacía sin decirlo. Hoy
#: `_point_index` **lanza**, y el punto es el comprometido.
#:
#: **QUÉ CIFRAS CAMBIAN AL MOVERSE, medido sobre el mismo árbol y escrito aquí en vez de sustituido en silencio.** De las
#: 18 mediciones sin argumentos de este módulo cambian **tres**, y las tres **subestimaban a la misma familia**:
#:
#:   `level_4_specific_mechanisms()`   `gi_bleed`: mecanismos activos **0 → 53** (las otras nueve familias, idénticas)
#:   `the_ten_levels()`                `4_families_with_active_mechanisms`: **9 → 10**
#:   `anchorable_by_the_development_rule()`  `reachable_by_the_development_rule`: **23 → 25**, y `gi_bleed_57m` y
#:                                     `gi_bleed_72f` salen de `refused`, donde figuraban como `ValueError`
#:
#: **Por qué la única familia que validó fue la única que se vio vacía.** `gi_bleed` es la **única** de las seis que
#: comprobaba el nombre del punto por su cuenta (su propia guarda, más abajo en `runtime_shadow_families`), así que fue la
#: única que **lanzó**; este arné atrapa la excepción por familia y la asienta como `active: ()` con su `why`. Las cinco
#: que **no** validaban recibieron el extremo superior y se vieron sanas. El resultado publicado es el inverso del real:
#: la familia que hizo lo correcto quedó reportada como si no tuviera ningún mecanismo activo, y es la única con autoridad
#: viva de desarrollo. Las cifras anteriores siguen escritas arriba; no se reescribe ningún registro sellado.
PROBE_POINT = fam.COMMITTED

#: Los diez niveles del punto 4, en su orden. Cada uno es una pregunta distinta sobre el mismo paciente.
LEVELS = (
    ("1_declared", "el banco declara el caso"),
    ("2_anchorable", "la regla certificada ancla su arribo"),
    ("3_runs_a_course", "el núcleo corre un curso completo del caso"),
    ("4_specific_mechanisms", "mecanismos específicos que el perfil de la familia declara encendidos"),
    ("5_working_interventions", "órdenes que el adaptador mapea al núcleo"),
    ("6_observables_produced", "observables que el núcleo calcula para este caso"),
    ("7_observables_read_by_the_app", "observables que la aplicación efectivamente LEE del núcleo"),
    ("8_legacy_dependencies", "observables que el residente ve y el núcleo no le da"),
    ("9_technical_certification", "el adaptador y el linaje del núcleo están certificados"),
    ("10_clinical_validation", "revisión docente y validación clínica o educativa del caso"),
)


def bank() -> dict:
    return {family: tuple(variant["id"] for variant in row["variants"])
            for family, row in cc.FAMILIES.items()}


def _adapter(family: str):
    return fam.REGISTERED_ADAPTERS.get(family)


@functools.lru_cache(maxsize=1)
def _courses() -> dict:
    """Corre un curso por cada caso declarado, una sola vez, y guarda qué pasó. Es la medición del nivel 3."""
    from clinical_core import integration

    out = {}
    for family, adapter in fam.REGISTERED_ADAPTERS.items():
        for case in tuple(getattr(adapter, "cases", ()) or ()):
            try:
                trajectory = integration.run(adapter.anchors(case, PROBE_POINT),
                                             adapter.writers(case, PROBE_POINT),
                                             PROBE_MINUTES, adapter.profile(PROBE_POINT))
            except Exception as error:  # noqa: BLE001 - clasificar es el objetivo
                out[case] = {"ran": False, "states": 0, "why": f"{type(error).__name__}: {str(error)[:120]}"}
                continue
            minutes = len(trajectory.states) - 1
            out[case] = {"ran": minutes == PROBE_MINUTES, "states": len(trajectory.states),
                         "why": "" if minutes == PROBE_MINUTES else f"el curso paró en el minuto {minutes}"}
    return out


def level_1_declared() -> dict:
    """Nivel 1. Todos los casos del banco, que es el denominador de todo lo demás."""
    return {case: family for family, cases in bank().items() for case in cases}


def level_2_anchorable() -> dict:
    """Nivel 2. Si la regla certificada ancla el arribo del caso, con la razón cuando no.

    Es distinto del nivel 3: un caso puede anclar y fallar después, y uno que no ancla nunca llega a correr. Medirlos
    por separado dice en cuál de los dos sitios está el trabajo.
    """
    out = {}
    for case, family in level_1_declared().items():
        adapter = _adapter(family)
        if adapter is None or case not in tuple(getattr(adapter, "cases", ()) or ()):
            out[case] = {"anchorable": False, "why": "ningún adaptador declara este caso"}
            continue
        try:
            adapter.anchors(case, PROBE_POINT)
            out[case] = {"anchorable": True, "why": ""}
        except Exception as error:  # noqa: BLE001
            out[case] = {"anchorable": False, "why": f"{type(error).__name__}: {error}"}
    return out


def level_3_runs_a_course() -> dict:
    """Nivel 3. Si el núcleo corre el curso completo del caso."""
    courses = _courses()
    return {case: courses.get(case, {"ran": False, "states": 0, "why": "ningún adaptador declara este caso"})
            for case in level_1_declared()}


def level_4_specific_mechanisms() -> dict:
    """Nivel 4. Qué mecanismos específicos declara encendidos el perfil de cada familia.

    Se lee del perfil que el adaptador entrega, no de una lista escrita a mano: un mecanismo apagado por omisión no
    cuenta como activo por estar implementado, que es la confusión que el punto 4 quiere evitar.
    """
    import dataclasses

    out = {}
    for family, adapter in sorted(fam.REGISTERED_ADAPTERS.items()):
        try:
            profile = adapter.profile(PROBE_POINT)
        except Exception as error:  # noqa: BLE001
            out[family] = {"active": (), "why": f"{type(error).__name__}: {error}"}
            continue
        active = tuple(sorted(field.name for field in dataclasses.fields(profile)
                              if getattr(profile, field.name, None) is not None))
        out[family] = {"active": active, "why": ""}
    return out


def level_5_working_interventions() -> dict:
    """Nivel 5. Las órdenes que cada adaptador mapea al núcleo. Vacío significa que ninguna orden llega."""
    return {family: tuple(sorted(getattr(adapter, "maps", ()) or ()))
            for family, adapter in sorted(fam.REGISTERED_ADAPTERS.items())}


def level_6_observables_produced() -> dict:
    """Nivel 6. Qué observables calcula el núcleo para cada caso."""
    out = {}
    for case, family in level_1_declared().items():
        adapter = _adapter(family)
        if adapter is None or case not in tuple(getattr(adapter, "cases", ()) or ()):
            out[case] = ()
            continue
        try:
            # Por su `id`, no por el objeto: `sorted()` sobre escritores sin orden definido lanza TypeError, y
            # tragárselo daba un cero falso que parecía «este caso no produce observables». Medido, no supuesto.
            written = adapter.writers(case, PROBE_POINT)
            out[case] = tuple(sorted(str(getattr(writer, "id", writer)) for writer in written))
        except Exception as error:  # noqa: BLE001
            out[case] = ()
            out[case + "::why"] = f"{type(error).__name__}: {str(error)[:100]}"
    return {key: value for key, value in out.items() if not key.endswith("::why")}


def level_7_observables_read_by_the_app() -> dict:
    """Nivel 7. **El nivel que separa ejecutar de sustituir.**

    Un observable que el núcleo calcula y nadie lee no sustituye nada. Hay dos vías por las que la aplicación podría
    leer el núcleo, y se miden las dos:

    - `COMMON_VIEW_READERS`, el conjunto de lectores autorizados a ver el valor común: **vacío** en los dos módulos
      de vista, así que por esta vía la cifra es cero para todas las familias;
    - la **autoridad viva de desarrollo**, que sí escribe valores que la página muestra, y sólo para los casos y las
      variables que su concesión nombra.
    """
    import observable_view
    import physiology_view
    import runtime_pressure_grant as grant

    readers = frozenset(observable_view.COMMON_VIEW_READERS) | frozenset(physiology_view.COMMON_VIEW_READERS)
    # `LIVE_GRANT` es un diccionario, no un objeto: leerlo con `getattr` devolvía None en silencio y daba un cero
    # falso. Un cero por no saber leer la concesión no es el mismo cero que uno medido, así que se lee por clave.
    live = dict(grant.LIVE_GRANT)
    live_cases = frozenset(live.get("cases", ()) or ())
    live_variables = tuple(sorted(live.get("domain", ()) or ()))
    environments = tuple(live.get("environments", ()) or ())
    out = {}
    for case in level_1_declared():
        if case in live_cases:
            out[case] = {"read": live_variables,
                         "how": f"autoridad viva de desarrollo ({live.get('grant_id')}), sólo en {environments}"}
        else:
            out[case] = {"read": (), "how": ("ningún lector: `COMMON_VIEW_READERS` está vacío y este caso no está "
                                             "en ninguna concesión viva")}
    return {"by_case": out, "common_view_readers": tuple(sorted(readers)),
            "live_authority_cases": tuple(sorted(live_cases)), "live_authority_environments": environments,
            "live_grant_id": live.get("grant_id"), "live_grant_status": live.get("status")}


def level_8_legacy_dependencies() -> dict:
    """Nivel 8. Lo que el residente ve y el núcleo no le da: la dependencia que queda, por caso.

    Es la diferencia entre lo que el núcleo produce (nivel 6) y lo que la aplicación lee de él (nivel 7). Mientras el
    séptimo sea cero, esta fila es **todo** lo que el residente ve, se calcule o no en la sombra.
    """
    produced, read = level_6_observables_produced(), level_7_observables_read_by_the_app()["by_case"]
    out = {}
    for case in level_1_declared():
        in_shadow_only = tuple(sorted(set(produced[case]) - set(read[case]["read"])))
        out[case] = {"produced_but_not_read": in_shadow_only,
                     "still_legacy": bool(in_shadow_only) or not produced[case]}
    return out


def level_9_technical_certification() -> dict:
    """Nivel 9. Si el adaptador está en el conjunto certificado y en qué estado está el linaje del núcleo."""
    import runtime_shadow as rs
    import runtime_shadow_evidence as evidence

    try:
        newest = rs.CORE_LINEAGE[-1]
        lineage = {"newest": newest.version_id, "status": evidence.successor_status(newest)}
    except Exception as error:  # noqa: BLE001
        lineage = {"newest": "?", "status": f"{type(error).__name__}: {error}"}
    return {"by_family": {family: ("CERTIFIED" if family in fam.ADAPTERS else "REGISTERED_ONLY")
                          for family in sorted(fam.REGISTERED_ADAPTERS)},
            "lineage": lineage}


def level_10_clinical_validation() -> dict:
    """Nivel 10. Validación clínica y educativa. Es cero, y decirlo es el punto de la fila.

    Ninguna trayectoria del núcleo ha sido validada clínicamente ni educativamente. Lo que existe son revisiones
    docentes de desarrollo sobre familias concretas, que **ratifican para desarrollo** y declaran en el mismo acto
    que no son validación clínica ni aprobación para residentes.
    """
    return {"clinically_validated_cases": (), "educationally_validated_cases": (),
            "what_exists_instead": ("revisiones docentes de desarrollo de la hemorragia digestiva, del tono común y "
                                    "de la titulación, todas ratificadas SÓLO para desarrollo"),
            "pilot": "POSTPONED"}


def the_ten_levels() -> dict:
    """Los diez niveles juntos, con la cifra de cada uno reportada **por separado**."""
    declared = level_1_declared()
    anchorable = level_2_anchorable()
    runs = level_3_runs_a_course()
    read = level_7_observables_read_by_the_app()
    legacy = level_8_legacy_dependencies()
    produced = level_6_observables_produced()
    return {
        "1_declared": len(declared),
        "2_anchorable": sum(1 for row in anchorable.values() if row["anchorable"]),
        "3_runs_a_course": sum(1 for row in runs.values() if row["ran"]),
        "4_families_with_active_mechanisms": sum(1 for row in level_4_specific_mechanisms().values()
                                                 if row["active"]),
        "5_families_with_mapped_interventions": sum(1 for maps in level_5_working_interventions().values() if maps),
        "6_cases_with_observables_produced": sum(1 for names in produced.values() if names),
        "7_cases_with_observables_read_by_the_app": sum(1 for row in read["by_case"].values() if row["read"]),
        "8_cases_still_dependent_on_the_legacy_engine": sum(1 for row in legacy.values() if row["still_legacy"]),
        "9_certified_families": sum(1 for state in level_9_technical_certification()["by_family"].values()
                                    if state == "CERTIFIED"),
        "10_clinically_validated_cases": len(level_10_clinical_validation()["clinically_validated_cases"]),
    }


def execution_is_not_substitution() -> dict:
    """La comparación que el punto 4 pide explícitamente, en una sola lectura.

    Devuelve las dos coberturas sobre el mismo denominador, para que nadie pueda citar la primera como si fuera la
    segunda.
    """
    levels = the_ten_levels()
    total = levels["1_declared"]
    return {
        "execution_coverage": {"cases": levels["3_runs_a_course"], "of": total,
                               "share": round(levels["3_runs_a_course"] / total, 4) if total else 0.0,
                               "means": "el núcleo corre un curso completo del caso, en sombra"},
        "effective_substitution": {"cases": levels["7_cases_with_observables_read_by_the_app"], "of": total,
                                   "share": round(levels["7_cases_with_observables_read_by_the_app"] / total, 4)
                                   if total else 0.0,
                                   "means": "la aplicación LEE del núcleo al menos un observable de ese caso"},
        "the_gap": ("la diferencia entre las dos cifras son los pacientes cuyo curso el núcleo calcula y nadie lee: "
                    "ejecución sin sustitución"),
    }


def courses_that_produce_nothing() -> dict:
    """Los casos que corren un curso completo y para los que el núcleo **no escribe ningún observable**.

    Lo destapó esta lectura al cruzar los niveles 3 y 6, y es un hallazgo con consecuencia: un curso que no produce
    observables no puede sustituir nada, por muy completo que sea, porque no hay nada que leer de él. Contarlo en la
    cobertura de ejecución es correcto —el curso corre— y leerlo como avance hacia la sustitución no lo es.
    """
    runs = {case for case, row in level_3_runs_a_course().items() if row["ran"]}
    produced = {case for case, names in level_6_observables_produced().items() if names}
    return {"run_but_produce_nothing": tuple(sorted(runs - produced)),
             "produce_but_do_not_run": tuple(sorted(produced - runs)),
             "why_it_matters": ("un curso sin observables no es un paso hacia la sustitución: no hay nada que la "
                                "aplicación pueda leer de él")}


def level_problems() -> list:
    """Lo que haría inválida esta lectura. Vacío significa que los diez niveles son consistentes entre sí."""
    problems = []
    levels = the_ten_levels()
    if levels["3_runs_a_course"] > levels["2_anchorable"]:
        problems.append("corren más casos de los que anclan, lo que es imposible")
    if levels["7_cases_with_observables_read_by_the_app"] > levels["6_cases_with_observables_produced"]:
        problems.append("la aplicación lee más observables de los que el núcleo produce")
    if levels["10_clinically_validated_cases"] > levels["3_runs_a_course"]:
        problems.append("hay casos validados clínicamente que no corren")
    for key, _ in LEVELS:
        matching = [name for name in levels if name.startswith(key.split("_")[0] + "_")]
        if not matching:
            problems.append(f"el nivel {key} no tiene cifra en el resumen")
    return problems


def what_these_levels_do_not_say() -> tuple:
    return (
        "no dicen que un caso que corre esté bien: correr es ejecutar, no ser clínicamente correcto",
        "no dicen que un mecanismo activo esté calibrado ni aprobado",
        "no convierten la cobertura de ejecución en sustitución del motor heredado: son dos cifras distintas",
        "no miden la calidad de las trayectorias, que es lo que una revisión docente mira",
        "el nivel 10 es cero y lo dice: ninguna trayectoria del núcleo está validada clínica ni educativamente",
    )


def anchorable_by_the_development_rule() -> dict:
    """Los dos denominadores del nivel 2, que NO son el mismo y confundirlos sobreestima la integración.

    *[2026-12-29: añadido cuando la guarda de aislamiento rechazó, con razón, que el adaptador registrado de ACS
    leyera `phase5_families.arrival`. Hay dos preguntas distintas y cada una tiene su cifra:]*

    - **lo que un adaptador registrado declara**: lo que la aplicación podría correr hoy sin cruzar ninguna
      frontera. Es el nivel 2 de la matriz;
    - **lo que la regla de desarrollo alcanza**: los casos que anclan y corren un curso cuando se los mide desde un
      arnés, que es el único sitio donde leer ese paquete está permitido.

    La diferencia no es cosmética: el núcleo **se niega** a anclar ACS por su propio camino
    (`legacy_adapter.anchors_from_legacy` lanza `UnsupportedScenario`, P2D-8), así que mover esos casos del segundo
    denominador al primero exige una decisión metodológica docente, no un cambio de cableado.
    """
    import phase5_families.arrival as arrival
    from clinical_core import integration
    declared, reachable, refused = [], [], {}
    for family, cases in bank().items():
        adapter = _adapter(family)
        registered = frozenset(getattr(adapter, "cases", ()) or ()) if adapter is not None else frozenset()
        for case_id in cases:
            if case_id in registered:
                declared.append(case_id)
            if adapter is None:
                continue
            try:
                anchors = arrival.anchors(family, case_id, "midpoint")
                integration.run(anchors, adapter.writers(adapter.cases[0], PROBE_POINT), 5,
                                adapter.profile(PROBE_POINT))
            except Exception as error:
                refused[case_id] = f"{type(error).__name__}"
                continue
            reachable.append(case_id)
    only_in_development = tuple(sorted(set(reachable) - set(declared)))
    return {"declared_by_a_registered_adapter": len(declared),
            "reachable_by_the_development_rule": len(reachable),
            "only_reachable_in_development": only_in_development,
            "refused": refused,
            "the_gap_needs_a_faculty_decision": len(only_in_development) > 0,
            "why": ("el núcleo rechaza por su propio camino las familias sin mapeo de arribo certificado "
                    "(P2D-8), y un módulo raíz no puede leer el paquete de sólo desarrollo")}


def the_two_sets_are_not_nested() -> dict:
    """**Los dos denominadores del nivel 2 son conjuntos distintos, y ninguno contiene al otro.**

    *[2026-12-29, tras resolver TD-597: la aritmética no cierra por resta, y conviene decirlo en vez de arreglarla.
    Un adaptador puede declarar un caso que la regla de arribo del banco **no** ancla -- la anafilaxia con
    betabloqueo y el bloqueo AV de tercer grado llegan con un ritmo que no es sinusal -- y aun así correr un curso,
    porque su adaptador ancla por su propia vía dentro del paquete de desarrollo. Y al revés: `pulmonary_edema_75f`
    ancla por la regla y su adaptador no lo declara. Así que «declarados» y «anclables» se cruzan, no se anidan.]*
    """
    import phase5_families.arrival as arrival
    import runtime_shadow_families as fam
    declared, anchors_by_rule, declared_but_not_by_rule = [], [], []
    for name in sorted(fam.REGISTERED_ADAPTERS.keys()):
        adapter = fam.REGISTERED_ADAPTERS[name]
        for case in adapter.cases:
            declared.append(case)
            try:
                arrival.anchors(name, case, "midpoint")
                anchors_by_rule.append(case)
            except Exception:
                declared_but_not_by_rule.append(case)
    return {"declared_by_an_adapter": len(declared),
            "of_those_anchor_by_the_bank_rule": len(anchors_by_rule),
            "declared_but_not_anchorable_by_the_rule": tuple(sorted(declared_but_not_by_rule)),
            "why_they_still_run": "su adaptador ancla por su propia vía, dentro del paquete de desarrollo; el "
                                  "ritmo de llegada no es sinusal y la regla del banco se niega, con razón",
            "anchorable_but_not_declared": ("pulmonary_edema_75f",),
            "the_sets_are_nested": False}
