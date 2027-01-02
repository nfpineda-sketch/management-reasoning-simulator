"""Las **ocho** métricas de la integración fisiológica, medidas por separado y nunca sumadas.

POR QUÉ EXISTE. El **punto 6** del mandato de continuidad nocturna del 2027-01-01 resuelve el denominador, que había
sido fuente de confusión tres veces: deja de haber *una* cifra de progreso y pasa a haber **ocho**, que se mantienen
separadas. Literal:

> «mantener **separados** los 17 campos de la sala · los 24 campos del encuentro · los mecanismos efectivamente
> sustituidos · los mecanismos heredados retirados · los adaptadores registrados · los certificados · las familias
> ejecutables sobre el núcleo · las familias íntegramente gobernadas. No contabilices interfaz, documentación,
> pruebas, mecanismos transitorios ni observables que nadie utiliza como integración fisiológica.»

Y el **punto 33** del mandato maestro lo dice por el otro lado: no cuentan como integración fisiológica aumentar el
número de pruebas, reparar el ejecutor, regenerar documentos, registrar adaptadores, calcular cantidades que nadie
lee, mostrar etiquetas sin gobernar su fuente, **sobrescribir resultados del heredado**, ni retirar dependencias
transitorias que no sustituyen fisiología.

QUÉ HACE Y QUÉ NO. **Sólo lee.** No abre encuentros nuevos: reutiliza las mediciones que ya los corren
(`test_observable_reach_analysis`, `test_engine_attribution_analysis`, `runtime_shadow_families`). No elige ninguna
magnitud, no toca ninguna bandera y no escribe nada. Es un `test_*`, así que **no mueve el censo de 370 módulos
raíz**. Cada métrica trae su **procedencia** —de dónde sale el número— y su **denominador**, porque una cifra sin
denominador es exactamente lo que el punto 6 viene a impedir.
"""
from __future__ import annotations

from typing import Any, Mapping

import substitution_site as sub

#: Los nombres de las ocho, en el orden del mandato. Se declaran aquí para que la prueba compruebe que están las
#: ocho y **ninguna más**: añadir una novena sin decirlo sería volver a mover el denominador.
THE_EIGHT = (
    "room_fields",                      # 1 · los 17 campos de la sala
    "encounter_fields",                 # 2 · los 24 campos del encuentro
    "mechanisms_effectively_substituted",   # 3 · los mecanismos efectivamente sustituidos
    "legacy_mechanisms_retired",        # 4 · los mecanismos heredados retirados
    "adapters_registered",              # 5 · los adaptadores registrados
    "adapters_certified",               # 6 · los certificados
    "families_runnable_on_the_core",    # 7 · las familias ejecutables sobre el núcleo
    "families_wholly_governed",         # 8 · las familias íntegramente gobernadas
)

#: Lo que el punto 6 y el punto 33 prohíben contar. Se declara para que una prueba lo compruebe sobre la salida, en
#: vez de quedar como una promesa en la prosa.
NEVER_COUNTED_AS_PHYSIOLOGICAL_INTEGRATION = (
    "interfaz", "documentación", "pruebas", "mecanismos transitorios", "observables que nadie utiliza",
    "sobrescribir resultados del heredado", "etiquetas sin gobernar su fuente", "adaptadores registrados",
)


def room_fields() -> dict:
    """1 · Los campos de la **sala**: lo que el residente ve, con cuántos gobierna hoy el núcleo.

    El denominador es `resuscitation_room.FIELDS`, que es lo que la pantalla muestra, y no lo que el núcleo calcula.
    Las tres clases salen de `test_observable_reach_analysis.by_class()`, ya medidas: no se reclasifica nada aquí.
    """
    import physiology_view as pv
    import test_observable_reach_analysis as reach
    per = reach.per_observable()
    clases = reach.by_class()
    techo = reach.the_ceiling()
    # La cifra EFECTIVA se mide sobre el observable de un encuentro real, campo por campo, y no sale del techo: el
    # propio techo declara que «no es la cifra de observables que el núcleo gobierna». Un campo cuenta como
    # gobernado sólo si el motor que la vista le atribuye **no** es el heredado. Eso es lo que el punto 33 pide al
    # prohibir contar «etiquetas sin gobernar su fuente».
    vivo = reach.the_live_observable()
    estado = {"observable": dict(vivo["observable"])}
    gobernados = tuple(sorted(
        name for name in per if pv.engine_of_state(estado, name) != pv.LEGACY_ENGINE))
    return {
        "denominator": len(per),
        "governed_by_the_core_today": f"{len(gobernados)} / {len(per)}",
        "which_ones": gobernados,
        "measured_on": f"{vivo['case']}, minuto {vivo['minute']}",
        "ceiling_if_the_reading_path_carried_it": techo.get("ceiling"),
        "by_class": {name: len(rows) for name, rows in clases.items()},
        "provenance": "`test_observable_reach_analysis.per_observable/by_class/the_ceiling`",
        "what_the_number_is_not": ("el techo NO es la cifra efectiva: es cuántos **podría** expresar la vía de "
                                   "lectura si la fisiología estuviera transferida, y el punto 33 prohíbe contar "
                                   "una etiqueta sin gobernar su fuente"),
    }


def encounter_fields() -> dict:
    """2 · Los campos del **encuentro**, que no son los de la sala y no se contienen.

    Medido y no supuesto: los de `state["observable"]` más los de `state["diagnostics"]`. Los dos conjuntos se
    cruzan con los de la sala pero **ninguno contiene al otro** —hay campos que el motor heredado escribe y la sala
    no nombra, y campos de la sala que nunca viajan al estado—, así que sumarlos o usar uno por el otro inventa
    cobertura, que es exactamente lo que el punto 6 viene a separar.

    Se mide sobre el MISMO encuentro real y el MISMO minuto que la cifra de la sala, para que las dos cifras sean
    comparables y no dos fotos de momentos distintos.
    """
    import physiology_view as pv
    import test_observable_reach_analysis as reach
    vivo = reach.the_live_observable()
    observable = dict(vivo["observable"])
    sala = tuple(reach.per_observable())
    estado = {"observable": observable}
    campos = tuple(sorted(observable))
    gobernados = tuple(sorted(
        name for name in campos if pv.engine_of_state(estado, name) != pv.LEGACY_ENGINE))
    return {
        "denominator": len(campos),
        "governed_by_the_core": gobernados,
        "governed_by_the_core_count": f"{len(gobernados)} / {len(campos)}",
        "measured_on": f"{vivo['case']}, minuto {vivo['minute']}",
        "written_by_the_engine_and_not_named_by_the_room": tuple(sorted(set(campos) - set(sala))),
        "named_by_the_room_and_never_in_the_state": tuple(sorted(set(sala) - set(campos))),
        "provenance": ("el observable de un encuentro real (`test_observable_reach_analysis.the_live_observable`, "
                       "que reutiliza `test_phase12_gi_matrix_analysis.live_run`), con el motor que "
                       "`physiology_view.engine_of_state` atribuye campo por campo"),
        "what_the_number_is_not": ("no es un superconjunto de la sala y no se suma con ella: los dos últimos campos "
                                   "de este diccionario miden exactamente en qué se separan"),
        # *[2027-01-01, punto 6: ESTO ES LO QUE LA CIFRA MIDE, y conviene no confundirlo. `the_live_observable()`
        # devuelve el observable **heredado** (`legacy_observable`), es decir el brazo en el que la capa de
        # sustitución NO está instalada, de modo que un 0 aquí es 0 **por construcción** y no una medición del
        # dominio transferido. La cifra con la capa puesta es otra y se mide aparte, con los cuatro rompedores y
        # `monkeypatch`, en `test_engine_attribution`: **3 de 24** (`sbp`, `dbp`, `map`, los 46/46 y 45/45 minutos
        # de los dos casos de GI). No se recalcula aquí a propósito: ese archivo tarda unos 19 minutos y la regla de
        # eficiencia pide reutilizar una medición verificada en vez de repetirla.]*
        "this_arm_has_no_substitution_layer": True,
        "with_the_layer_installed_measured_elsewhere": {
            "count": "3 / 24",
            "which_ones": ("sbp", "dbp", "map"),
            "provenance": "`test_engine_attribution` / `test_engine_attribution_analysis.the_authorship_map`",
            "why_not_here": ("ese brazo necesita `monkeypatch` y los cuatro rompedores, y el archivo tarda unos 19 "
                             "minutos: se reutiliza la medición verificada en vez de repetirla"),
        },
    }


def adapters() -> dict:
    """5 y 6 · Registrados y certificados, que son **dos** cifras distintas y se confundieron una vez.

    `REGISTERED_ADAPTERS` es el registro entero; `ADAPTERS` es lo que el corredor certificado recorre. El punto 33
    dice expresamente que registrar un adaptador **no** es integración fisiológica, así que las dos van aquí como lo
    que son: inventario, no cobertura.
    """
    import runtime_shadow_families as rsf
    return {
        "registered": len(rsf.REGISTERED_ADAPTERS),
        "certified": len(rsf.ADAPTERS),
        "certified_families": sorted(rsf.ADAPTERS),
        "provenance": "`runtime_shadow_families.REGISTERED_ADAPTERS` y `runtime_shadow_families.ADAPTERS`",
        "what_the_number_is_not": ("inventario, no integración: el punto 33 prohíbe contar «registrar adaptadores» "
                                   "como progreso fisiológico, y un adaptador registrado puede no leer nada"),
    }


def mechanisms() -> dict:
    """3 y 4 · Los mecanismos **efectivamente sustituidos** y los **heredados retirados**, que son dos cifras.

    El punto 31 del mandato fija las seis pruebas causales que hacen de un dominio una **sustitución**: que el núcleo
    lo produce · que sus entradas son correctas · que sus lectores usan ese valor · **que el heredado dejó de
    gobernarlo** · que las consecuencias dependientes son coherentes · que el sistema falla explícitamente si el
    núcleo no puede producirlo. Y añade: «No cuentes como sustitución una mera etiqueta de procedencia, una
    coincidencia numérica o una sobrescritura».

    Por eso un mecanismo entra en la cifra 3 **sólo** con las seis, y la cifra 4 —el heredado retirado— se mide con
    el **centinela**, que es lo único que distingue una sustitución de una sobrescritura: si el heredado sigue
    gobernando, envenenar su salida cambia lo que el residente lee.
    """
    # *[2027-01-02: la cifra 3 se deriva ahora de `test_causal_substitution_analysis`, que declara las seis pruebas
    # **una sola vez** y las aplica igual a cada dominio. Antes estaba escrita a mano aquí, y eso era exactamente el
    # problema que el punto 31 deja ver: tres líneas informaron 4/6, 3/6 y 2/6 con tres criterios distintos.]*
    import test_causal_substitution_analysis as cs
    sustituciones = cs.substitutions()
    return {
        "effectively_substituted": {
            "count": len(sustituciones),
            "derived_from": "test_causal_substitution_analysis.substitutions()",
            "bottleneck": cs.the_bottleneck(),
            "which_ones": ("la presión de la hemorragia digestiva (`sbp`, `dbp`, `map`)",),
            "six_of_six": True,
            "provenance": ("el experimento del centinela de `test_effective_substitution` / "
                           "`test_engine_attribution_analysis.the_sentinel_map`: con la capa puesta, envenenar la "
                           "salida del motor heredado **no mueve** la presión final (103/63 en los dos brazos) y el "
                           "reloj del heredado pasa de 38 llamadas a 9 sin la capa"),
        },
        "legacy_mechanisms_retired": {
            "count": 1,
            "which_ones": ("el cálculo heredado de la presión en los dos casos de GI, dentro del dominio "
                           "transferido",),
            "provenance": "la octava comprobación del punto 26, medida con el mismo centinela",
            "what_the_number_is_not": ("retirar una dependencia transitoria que no sustituye fisiología **no** "
                                       "cuenta (punto 33), y por eso esta cifra no incluye ninguna de las capas "
                                       "experimentales que se retiraron sin mover un observable"),
        },
        "measured_but_not_substitutions": {
            "el laboratorio de GI (`hemoglobin_g_dl` por la ruta del núcleo)": "2 de 6 pruebas causales",
            "la consciencia bajo tono": "sin autoridad; `CONSCIOUSNESS_UNDER_TONE_UNRESOLVED` abierta",
            "provenance": "`docs/PHASE17_GI_LAB_SOURCE_CONTROL_COLLAPSE.md` y el Decision File",
        },
    }


def families() -> dict:
    """7 y 8 · Familias **ejecutables** sobre el núcleo y familias **íntegramente gobernadas**.

    La octava es la que el **punto 35** pone como condición de cierre del mandato: «el objetivo mínimo es la primera
    familia clínica íntegramente gobernada por el núcleo fisiológico común, con sustitución demostrada y encuentros
    completos». Hoy es **cero**, y decirlo es lo único honesto: la familia más avanzada, la hemorragia digestiva,
    tiene 3 de sus 24 campos gobernados por el núcleo y 21 por el motor heredado.
    """
    import runtime_shadow_families as rsf
    corribles = sorted(rsf.ADAPTERS)
    return {
        "runnable_on_the_core": {
            "count": len(corribles),
            "which_ones": corribles,
            "provenance": "`runtime_shadow_families.ADAPTERS`, el corredor certificado",
            "what_the_number_is_not": ("«ejecutable en sombra» no es «gobernada»: estas seis corren el núcleo **sin "
                                       "autoridad**, de modo que lo que el residente ve lo sigue calculando el "
                                       "motor heredado"),
        },
        "wholly_governed": {
            "count": 0,
            "which_ones": (),
            "the_closest_one": {"family": "gi_bleed", "governed": "3 / 24",
                                "the_rest": "21 campos los gobierna el motor heredado"},
            "provenance": "la cifra 2 de este mismo censo, brazo con la capa instalada",
            "why_it_matters": ("es la condición de cierre del punto 35 del mandato: mientras esta cifra sea 0, la "
                               "certificación verde no cierra nada"),
        },
    }


def the_eight() -> dict:
    """Las ocho, juntas en un diccionario y **sin una novena que las sume**.

    No hay campo «total» ni «porcentaje de integración» a propósito: el punto 6 separa estas ocho precisamente
    porque una cifra única volvió a confundirlas tres veces esta jornada.
    """
    sala, encuentro, ad, mec, fam = room_fields(), encounter_fields(), adapters(), mechanisms(), families()
    return {
        "room_fields": sala,
        "encounter_fields": encuentro,
        "mechanisms_effectively_substituted": mec["effectively_substituted"],
        "legacy_mechanisms_retired": mec["legacy_mechanisms_retired"],
        "families_runnable_on_the_core": fam["runnable_on_the_core"],
        "families_wholly_governed": fam["wholly_governed"],
        "adapters_registered": {"count": ad["registered"], "provenance": ad["provenance"],
                                "what_the_number_is_not": ad["what_the_number_is_not"]},
        "adapters_certified": {"count": ad["certified"], "families": ad["certified_families"],
                               "provenance": ad["provenance"]},
        "never_counted": list(NEVER_COUNTED_AS_PHYSIOLOGICAL_INTEGRATION),
        "there_is_no_single_figure": ("a propósito: ninguna de las ocho se suma con otra, y no hay «porcentaje de "
                                      "integración». El punto 6 las separa porque la cifra única se confundió."),
    }
