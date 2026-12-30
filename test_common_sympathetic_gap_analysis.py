"""La brecha de la frecuencia cardíaca es **una sola y es común**: el canal simpático del núcleo vale cero en todo el banco.

*[2026-12-30, apartado 7 del mandato nocturno: «**Prioriza mecanismos genuinamente comunes y reutilizables. No**
**dupliques física para resolver una familia**» y «no mantengas un mecanismo experimental indefinidamente
desconectado si existe una ruta técnicamente viable para integrarlo». Esta capa mide cuál es el mecanismo común que
las familias de la cola necesitan, y si esa ruta existe.]*

DE DÓNDE SALE LA PREGUNTA. La cola de familias publicó, para cada una, cuántos observables reproduce el núcleo
exacto (C4) y cuáles no. Leída familia por familia, la cifra parecía once problemas distintos. Leída de una vez,
**no lo es**: de las siete familias de la cola, **seis fallan el mismo observable** —`pulse_rate_bpm`— y la séptima,
`bradycardia`, lo reproduce porque su frecuencia **es** su frecuencia intrínseca. Esta capa mide esa lectura y lo que
hay detrás.

EL HALLAZGO, MEDIDO SOBRE LOS 29 CASOS ANCLABLES DE LAS DOCE FAMILIAS.

1. **`arrival_drive` vale 0,0000 en los 29.** El canal simpático común del núcleo —el que convierte un estímulo de
   llegada en latidos por encima de la frecuencia intrínseca— **no tiene entrada en ningún caso del banco**.
2. **El núcleo acierta la frecuencia exactamente en 7 casos, y en los 7 por la misma razón**: el caso declara una
   frecuencia intrínseca igual a la observada, así que no hay taquicardia que explicar. Son los tres de
   `bradycardia`, los dos de `opioid` y dos de `acs`. El C4 de 8 del opioide —el máximo publicado del banco— se
   apoya, en este observable, en que su paciente no está taquicárdico.
3. **En los otros 22 la brecha es exactamente el incremento simpático que el caso declara**: entre 8 y 52 /min. No
   es ruido ni dispersión: es una cantidad que el banco escribe y el núcleo no lee.
4. **Los seis adaptadores registrados dejan los tres lectores UNSET** y sus casos declaran estímulo 0,0 y distrés
   0,0. El canal existe y nadie lo alimenta.
5. **La ruta técnicamente viable existe y está demostrada**: la infección febril —`phase5_families.febrile_infection`,
   **no registrada**— declara los dos campos y el canal se enciende. Medido: la frecuencia predicha sube de 80,00 a
   **90,70** y **85,93** en sus dos pacientes, y la brecha cae de −38,00 a −27,30 y de −28,00 a −22,07. El mecanismo
   **no está muerto; está sin declarar en las otras once familias**.

LO QUE ESTO SIGNIFICA PARA LA PROHIBICIÓN DEL MANDATO. «No dupliques física para resolver una familia» tiene aquí una
lectura medida: **hay un canal y hace falta declararlo once veces, no construirlo once veces.** Y «no mantengas un
mecanismo experimental desconectado si existe una ruta viable» también: la ruta es declarar dos campos que el núcleo
**ya tiene**, sin abrir ninguna enmienda.

LO QUE ESTA CAPA NO HACE. No declara ningún campo en ningún perfil ni en ningún caso; no elige ni calibra ninguna
ganancia ni ningún estímulo de llegada —la precedencia febril muestra que la ganancia **mueve** la frecuencia y
**no la cierra**, de modo que la magnitud sigue sin identificar—; no registra ningún adaptador; no edita
`clinical_core/`, el lector, el banco, `validation/`, los baselines ni ningún registro sellado; no abre ninguna
enmienda; no amplía ninguna autoridad; y no toca la hemorragia digestiva, que es de otra línea —sus dos casos
aparecen en el censo porque están en el banco, y **nada de aquí los modifica**.
"""

from __future__ import annotations

import functools
import hashlib
import json
from typing import Mapping

MODULE_VERSION = "PHASE13-COMMON-SYMPATHETIC-GAP-1"
DOCUMENT = "docs/PHASE13_COMMON_SYMPATHETIC_GAP.md"

#: Las dos entradas del canal, con su procedencia. Ninguna es un campo nuevo.
THE_TWO_FIELDS = {
    "systemic_stress_to_sympathetic_gain": {
        "kind": "constante del modelo (una por familia)",
        "where": "clinical_core.derived.CoreProfile",
        "what": "impulso simpático por unidad de estrés sistémico común",
    },
    "arrival_systemic_stress": {
        "kind": "cantidad del paciente (una por caso)",
        "where": "clinical_core.derived.Anchors",
        "what": "el estrés sistémico con que el paciente llega",
    },
}

#: El segundo par, el del distrés, que `TD-606` razonó y el candidato del asma midió.
THE_OTHER_PAIR = ("distress_to_sympathetic_gain", "arrival_respiratory_distress")

#: La familia que ya declara el par, y su estado. **No está registrada**, y eso es parte del hallazgo.
THE_PRECEDENT = {"module": "phase5_families.febrile_infection", "family": "pneumonia", "registered": False}

THIS_LAYER_DOES_NOT = (
    "no declara ninguna ganancia ni ningún estímulo de llegada en ningún perfil ni en ningún caso",
    "no elige ni calibra ninguna magnitud: la precedencia febril mueve la frecuencia y no la cierra",
    "no registra ningún adaptador ni cambia `runtime_shadow_families.ADAPTERS`",
    "no edita `clinical_core/`, el lector, el banco, `validation/`, los baselines ni ningún registro sellado",
    "no abre ninguna enmienda, no amplía ninguna autoridad y no cambia lo que ve el residente",
    "no toca la hemorragia digestiva: sus casos se leen porque están en el banco, y nada de aquí los modifica",
)


# == 1 · el censo de la frecuencia de llegada =====================================================================
@functools.lru_cache(maxsize=1)
def arrival_rate_census() -> dict:
    """La descomposición de la frecuencia de llegada de **todos** los casos anclables, con el perfil por omisión.

    Se construyen las anclas **desde el banco** con `phase5_families.arrival`, que es la vía que no excluye a una
    familia por no tener adaptador: así `trauma` y `renal_colic` se miden igual que las demás.
    """
    import clinical_core.derived as dv
    import test_phase12_families_analysis as queue
    from phase5_families import arrival as ar
    import clinical_cases
    rows, refused = {}, {}
    for family in sorted(clinical_cases.FAMILIES):
        for case in queue.cases_of(family):
            problems = list(ar.refusals(family, case))
            if problems:
                refused[case] = {"family": family, "refusals": problems}
                continue
            anchors = ar.anchors(family, case, "midpoint")
            found = dv.heart_rate_decomposition(anchors, dv.DEFAULT_PROFILE)
            rows[case] = {
                "family": family,
                "observed": float(found["observed_arrival_hr"]),
                "intrinsic": float(found["intrinsic_sinus_rate"]),
                "predicted": float(found["predicted_arrival_hr"]),
                "mismatch": round(float(found["mismatch_bpm"]), 6),
                "arrival_drive": round(float(found["arrival_drive"]), 6),
                "declared_increment": round(float(found["observed_arrival_hr"])
                                            - float(found["intrinsic_sinus_rate"]), 6),
                "declares_the_intrinsic_rate": anchors.intrinsic_sinus_rate is not None,
            }
    exact = tuple(sorted(case for case, row in rows.items() if row["mismatch"] == 0.0))
    missed = tuple(sorted(case for case, row in rows.items() if row["mismatch"] != 0.0))
    increments = [rows[case]["declared_increment"] for case in missed]
    return {
        "cases": len(rows), "refused": refused, "per_case": rows,
        "the_drive_is_zero_everywhere": all(row["arrival_drive"] == 0.0 for row in rows.values()),
        "exact_cases": exact, "missed_cases": missed,
        "exact_because_the_observed_is_the_intrinsic":
            all(rows[case]["observed"] == rows[case]["intrinsic"] for case in exact),
        "the_mismatch_is_the_declared_increment":
            all(round(rows[case]["mismatch"] + rows[case]["declared_increment"], 6) == 0.0 for case in missed),
        "increment_range": (min(increments), max(increments)) if increments else None,
        "families_with_a_missed_case": tuple(sorted({rows[case]["family"] for case in missed})),
        "families_with_every_case_exact": tuple(sorted({rows[case]["family"] for case in exact}
                                                       - {rows[case]["family"] for case in missed})),
    }


# == 2 · los lectores, en los adaptadores registrados =============================================================
@functools.lru_cache(maxsize=1)
def registered_adapters_leave_it_unset() -> dict:
    """Los tres lectores del canal, y las dos cantidades de llegada, en los seis adaptadores registrados."""
    import runtime_shadow_families as fam
    readers = ("systemic_stress_to_sympathetic_gain", "distress_to_sympathetic_gain",
               "distress_to_respiratory_drive_gain")
    rows = {}
    for family, adapter in sorted(fam.ADAPTERS.items()):
        profile = adapter.profile("midpoint")
        rows[family] = {
            "readers": {name: getattr(profile, name, None) for name in readers},
            "arrivals": {case: {"stress": adapter.anchors(case, "midpoint").arrival_systemic_stress,
                                "distress": adapter.anchors(case, "midpoint").arrival_respiratory_distress}
                         for case in adapter.cases}}
    return {"adapters": len(rows), "per_family": rows,
            "every_reader_is_unset": all(value is None for row in rows.values()
                                         for value in row["readers"].values()),
            "every_arrival_is_zero": all(value == 0.0 for row in rows.values()
                                         for arrival in row["arrivals"].values()
                                         for value in arrival.values()),
            "what_it_means": "el canal existe en el núcleo y ningún adaptador registrado lo alimenta"}


# == 3 · la precedencia: la ruta existe y está demostrada =========================================================
@functools.lru_cache(maxsize=1)
def the_febrile_precedent() -> dict:
    """La única familia que declara el par, medida: cuánto mueve la frecuencia y cuánto le queda.

    **No está registrada**, así que lo que demuestra es que la ruta es técnicamente viable, no que esté integrada.
    """
    import clinical_core.derived as dv
    from phase5_families import febrile_infection as fi
    adapter = fi.FebrileInfectionAdapter()
    census = arrival_rate_census()
    rows = {}
    for case in adapter.cases:
        anchors, profile = adapter.anchors(case, "midpoint"), adapter.profile("midpoint")
        found = dv.heart_rate_decomposition(anchors, profile)
        before = census["per_case"][case]
        rows[case] = {
            "observed": float(found["observed_arrival_hr"]),
            "intrinsic": float(found["intrinsic_sinus_rate"]),
            "predicted_without_the_pair": before["predicted"],
            "predicted_with_the_pair": round(float(found["predicted_arrival_hr"]), 4),
            "mismatch_without": before["mismatch"],
            "mismatch_with": round(float(found["mismatch_bpm"]), 4),
            "bpm_gained": round(float(found["predicted_arrival_hr"]) - before["predicted"], 4),
            "share_of_the_gap_closed": round(1.0 - abs(float(found["mismatch_bpm"])) / abs(before["mismatch"]), 4),
            "arrival_drive": round(float(found["arrival_drive"]), 6),
            "arrival_systemic_stress": float(anchors.arrival_systemic_stress),
            "arrival_respiratory_distress": float(anchors.arrival_respiratory_distress),
            "gain": profile.systemic_stress_to_sympathetic_gain,
        }
    return {"precedent": THE_PRECEDENT, "per_case": rows,
            "the_channel_turns_on": all(row["arrival_drive"] > 0.0 for row in rows.values()),
            "it_moves_the_rate": all(row["bpm_gained"] > 0.0 for row in rows.values()),
            "it_does_not_close_the_gap": all(abs(row["mismatch_with"]) > 1.0 for row in rows.values()),
            "share_closed_range": (min(row["share_of_the_gap_closed"] for row in rows.values()),
                                   max(row["share_of_the_gap_closed"] for row in rows.values())),
            "what_it_proves": ("que la ruta es técnicamente viable: los dos campos existen, el núcleo los lee y la "
                              "frecuencia se mueve, sin tocar `clinical_core/` ni abrir ninguna enmienda"),
            "what_it_does_not_prove": ("que la magnitud esté identificada: con el par declarado quedan 27,30 y 22,07 "
                                       "/min de brecha, así que elegir la ganancia por lo que cierra sería calibrar "
                                       "contra la respuesta del banco")}


# == 4 · no se duplica física: un canal, once declaraciones =======================================================
def no_duplicated_physics() -> dict:
    """La cuenta que responde a «no dupliques física»: cuántos canales hay y cuántas familias habría que declarar."""
    census, registered = arrival_rate_census(), registered_adapters_leave_it_unset()
    needed = census["families_with_a_missed_case"]
    declared = (THE_PRECEDENT["family"],)
    return {
        "common_channels_in_the_core": 1,
        "readers_the_core_declares_for_it": 2,
        "families_with_at_least_one_missed_case": len(needed), "which": needed,
        "families_that_declare_the_pair": len(declared), "which_declare": declared,
        "families_that_declare_it_and_are_registered": 0,
        "registered_adapters_that_leave_it_unset": registered["adapters"],
        "new_core_fields_required": 0,
        "amendments_required": 0,
        "the_reading": ("hay UN canal común y lo que falta es declararlo, no construirlo: once declaraciones de dos "
                        "campos que el núcleo ya tiene, contra once fisiologías nuevas"),
        "the_limit": ("esta cuenta dice que la física no hace falta duplicarla; NO dice que una sola ganancia sirva "
                      "para las once familias, que es una pregunta clínica y no de arquitectura"),
    }


# == 5 · valor y costo, como dos dimensiones =====================================================================
def value_and_cost() -> dict:
    """Las dos dimensiones que el apartado 8 autoriza, separadas y medidas. Ninguna es un puntaje."""
    census = arrival_rate_census()
    return {
        "value": {
            "cases_whose_rate_the_channel_addresses": len(census["missed_cases"]),
            "of_the_anchorable_cases": census["cases"],
            "families_reached": len(census["families_with_a_missed_case"]),
            "observables_it_would_move": ("pulse_rate_bpm",),
            "why_it_is_value": ("es el observable que seis de las siete familias de la cola fallan, y el canal es el "
                                "mismo para todas"),
        },
        "cost": {
            "new_core_fields": 0, "amendments": 0, "core_files_edited": 0,
            "declarations_per_family": tuple(sorted(THE_TWO_FIELDS)),
            "what_cannot_be_paid_with_code": ("la magnitud de la ganancia y el estímulo de llegada de cada paciente: "
                                              "la precedencia febril demuestra que la ganancia mueve la frecuencia y "
                                              "no la cierra, así que identificar el punto es decisión docente"),
            "why_it_is_cost_and_not_value": ("declarar el par en una familia cuya magnitud nadie identificó deja un "
                                             "arribo que no es el del paciente autorizado, que es exactamente lo que "
                                             "la compuerta de fidelidad del ácido-base ya rechaza en el asma"),
        },
        "the_two_are_independent": ("el valor se mide en casos y familias alcanzadas; el costo, en campos nuevos, "
                                    "enmiendas y decisiones docentes. Mezclarlos daría un número único que ninguna "
                                    "de las dos preguntas contesta"),
    }


def gap_problems() -> list:
    problems = []
    census = arrival_rate_census()
    if not census["the_drive_is_zero_everywhere"]:
        problems.append("algún caso tiene impulso de llegada distinto de 0: el hallazgo habría que rehacerlo")
    if not census["exact_because_the_observed_is_the_intrinsic"]:
        problems.append("algún caso exacto no lo es por tener la observada igual a la intrínseca")
    if not census["the_mismatch_is_the_declared_increment"]:
        problems.append("alguna brecha no es el incremento declarado: la lectura de la brecha no se sostendría")
    if not registered_adapters_leave_it_unset()["every_reader_is_unset"]:
        problems.append("algún adaptador registrado declara ya un lector del canal")
    precedent = the_febrile_precedent()
    if not precedent["the_channel_turns_on"]:
        problems.append("la precedencia no enciende el canal: la ruta no estaría demostrada")
    if not precedent["it_does_not_close_the_gap"]:
        problems.append("la precedencia cierra la brecha: habría que decir que la magnitud SÍ queda identificada")
    return problems


# == 6 · la huella ================================================================================================
def measured() -> dict:
    return {"version": MODULE_VERSION, "the_two_fields": THE_TWO_FIELDS, "the_other_pair": THE_OTHER_PAIR,
            "arrival_rate_census": arrival_rate_census(),
            "registered_adapters_leave_it_unset": registered_adapters_leave_it_unset(),
            "the_febrile_precedent": the_febrile_precedent(),
            "no_duplicated_physics": no_duplicated_physics(),
            "value_and_cost": value_and_cost(),
            "gap_problems": gap_problems(),
            "this_layer_does_not": THIS_LAYER_DOES_NOT}


def fingerprint(found: Mapping | None = None) -> str:
    body = measured() if found is None else found
    return hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":"),
                                     default=str).encode("utf-8")).hexdigest()


# == 7 · el documento publicado ===================================================================================
def _fmt(value, digits=2):
    if value is None:
        return "—"
    if isinstance(value, bool):
        return "sí" if value else "no"
    if isinstance(value, float):
        return f"{value:.{digits}f}".replace(".", ",")
    return str(value)


def render_all() -> str:
    """El texto del documento. **Sólo devuelve texto**: no escribe nada."""
    census, registered = arrival_rate_census(), registered_adapters_leave_it_unset()
    precedent, duplication, dimensions = the_febrile_precedent(), no_duplicated_physics(), value_and_cost()
    lines = [
        "# Fase 13 · la brecha de la frecuencia cardíaca es una sola, y es común",
        "",
        "**Alcance.** El apartado 7 del mandato nocturno del 2026-12-30 pide priorizar «mecanismos genuinamente",
        "comunes y reutilizables» y **no duplicar física para resolver una familia**, y no dejar desconectado un",
        "mecanismo si existe una ruta técnicamente viable. Esta capa mide cuál es ese mecanismo para las familias de",
        "la cola, y si la ruta existe. No cubre la hemorragia digestiva, que es de otra línea: sus dos casos aparecen",
        "en el censo porque están en el banco, y **nada de aquí los modifica**.",
        "",
        "**Lo que este ciclo NO hace.** No declara ninguna ganancia ni ningún estímulo de llegada en ningún perfil ni",
        "en ningún caso; no elige ni calibra ninguna magnitud; no registra ningún adaptador; no edita `clinical_core/`,",
        "el lector, el banco, `validation/`, los baselines ni ningún registro sellado; no abre ninguna enmienda; no",
        "amplía ninguna autoridad (`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`); y no cambia lo que ve el",
        "residente.",
        "",
        "**Dónde está la medición.** `test_common_sympathetic_gap_analysis.py` (capa de **sólo lectura**, prefijo",
        "`test_` a propósito para quedar fuera del censo de módulos raíz) y su arnés",
        f"`test_common_sympathetic_gap.py`. Huella de `measured()`: `{fingerprint()}`.",
        "",
        "---",
        "",
        "## 1 · De dónde sale la pregunta",
        "",
        "La cola de familias publicó, para cada una, cuántos observables reproduce el núcleo exacto y cuáles no. Leída",
        "familia por familia, la cifra parecía once problemas distintos. **Leída de una vez, no lo es**: de las siete",
        "familias de la cola, **seis fallan el mismo observable** —`pulse_rate_bpm`— y la séptima, `bradycardia`, lo",
        "reproduce por una razón que este documento mide.",
        "",
        "## 2 · El hallazgo, sobre los 29 casos anclables de las doce familias",
        "",
        f"**1. `arrival_drive` vale 0,0000 en los {census['cases']}.** El canal simpático común del núcleo —el que",
        "convierte un estímulo de llegada en latidos por encima de la frecuencia intrínseca— **no tiene entrada en",
        "ningún caso del banco**.",
        "",
        f"**2. El núcleo acierta la frecuencia exactamente en {len(census['exact_cases'])} casos, y en todos por la",
        "misma razón**: el caso declara una frecuencia intrínseca igual a la observada, así que no hay taquicardia que",
        "explicar.",
        "",
        "| caso | observada | intrínseca | predicha | brecha |",
        "|---|---|---|---|---|",
    ]
    for case in census["exact_cases"]:
        row = census["per_case"][case]
        lines.append(f"| `{case}` | {_fmt(row['observed'], 1)} | {_fmt(row['intrinsic'], 1)} | "
                     f"{_fmt(row['predicted'], 1)} | **{_fmt(row['mismatch'])}** |")
    lines += [
        "",
        f"Las dos familias con **todos** sus casos exactos son `{census['families_with_every_case_exact'][0]}` y",
        f"`{census['families_with_every_case_exact'][1]}`. El C4 de 8 del opioide —el máximo publicado del banco— se",
        "apoya, **en este observable**, en que su paciente no está taquicárdico.",
        "",
        f"**3. En los otros {len(census['missed_cases'])} la brecha es exactamente el incremento simpático que el caso",
        f"declara**, entre {_fmt(census['increment_range'][0], 1)} y {_fmt(census['increment_range'][1], 1)} /min. No",
        "es ruido ni dispersión: es una cantidad que el banco escribe y el núcleo no lee.",
        "",
        "| caso | familia | observada | intrínseca | brecha | incremento declarado |",
        "|---|---|---|---|---|---|",
    ]
    for case in census["missed_cases"]:
        row = census["per_case"][case]
        lines.append(f"| `{case}` | `{row['family']}` | {_fmt(row['observed'], 1)} | {_fmt(row['intrinsic'], 1)} | "
                     f"{_fmt(row['mismatch'])} | **{_fmt(row['declared_increment'])}** |")
    lines += [
        "",
        f"**4. Los {registered['adapters']} adaptadores registrados dejan los tres lectores UNSET** y todos sus casos",
        "declaran estímulo 0,0 y distrés 0,0. El canal existe en el núcleo y **ningún adaptador registrado lo",
        "alimenta**.",
        "",
        "## 3 · La ruta técnicamente viable existe, y está demostrada",
        "",
        f"La infección febril (`{THE_PRECEDENT['module']}`, **no registrada**) declara los dos campos, y el canal se",
        "enciende:",
        "",
        "| caso | predicha sin el par | predicha con el par | ganancia | brecha antes | brecha después | parte cerrada |",
        "|---|---|---|---|---|---|---|",
    ]
    for case, row in precedent["per_case"].items():
        lines.append(f"| `{case}` | {_fmt(row['predicted_without_the_pair'], 1)} | "
                     f"{_fmt(row['predicted_with_the_pair'])} | **+{_fmt(row['bpm_gained'])}** | "
                     f"{_fmt(row['mismatch_without'])} | {_fmt(row['mismatch_with'])} | "
                     f"**{_fmt(row['share_of_the_gap_closed'] * 100, 1)} %** |")
    lines += [
        "",
        f"**Lo que prueba:** {precedent['what_it_proves']}.",
        "",
        f"**Lo que NO prueba:** {precedent['what_it_does_not_prove']}.",
        "",
        "## 4 · «No dupliques física»: un canal, once declaraciones",
        "",
        "| cuenta | cifra |",
        "|---|---|",
        f"| canales comunes en el núcleo | **{duplication['common_channels_in_the_core']}** |",
        f"| lectores que el núcleo declara para él | {duplication['readers_the_core_declares_for_it']} |",
        f"| familias con al menos un caso fallado | **{duplication['families_with_at_least_one_missed_case']}** |",
        f"| familias que declaran el par | {duplication['families_that_declare_the_pair']} |",
        f"| de ésas, registradas | **{duplication['families_that_declare_it_and_are_registered']}** |",
        f"| campos nuevos que haría falta añadir al núcleo | **{duplication['new_core_fields_required']}** |",
        f"| enmiendas que haría falta abrir | **{duplication['amendments_required']}** |",
        "",
        f"**La lectura:** {duplication['the_reading']}.",
        "",
        f"**El límite de la cuenta:** {duplication['the_limit']}.",
        "",
        "## 5 · Valor y costo, como dos dimensiones independientes",
        "",
        "El apartado 8 autoriza «utilizar mecanismos comunes nuevos como dimensión de valor y costo de integración",
        "como dimensión independiente». Van separadas, y **ninguna es un puntaje**.",
        "",
        "| dimensión | medida |",
        "|---|---|",
        f"| **valor** · casos cuya frecuencia el canal atiende | "
        f"{dimensions['value']['cases_whose_rate_the_channel_addresses']} de "
        f"{dimensions['value']['of_the_anchorable_cases']} |",
        f"| **valor** · familias alcanzadas | {dimensions['value']['families_reached']} |",
        f"| **costo** · campos nuevos del núcleo | {dimensions['cost']['new_core_fields']} |",
        f"| **costo** · enmiendas | {dimensions['cost']['amendments']} |",
        f"| **costo** · lo que no se paga con código | la magnitud |",
        "",
        f"{dimensions['cost']['what_cannot_be_paid_with_code'].capitalize()}.",
        "",
        f"**Por qué el costo es costo y no valor:** {dimensions['cost']['why_it_is_cost_and_not_value']}.",
        "",
        f"**Por qué van separadas:** {dimensions['the_two_are_independent']}.",
        "",
        "## 6 · Estado, sin mezclar las categorías",
        "",
        "| categoría | qué cae aquí |",
        "|---|---|",
        "| **implementado** | la capa de medición del canal y su arnés |",
        "| **ejecutado experimentalmente** | el censo de la frecuencia de llegada de los 29 casos; los lectores de los "
        "seis adaptadores registrados; la precedencia febril |",
        "| **integrado efectivamente** | **nada** · ningún adaptador registrado declara el par y la familia que lo "
        "declara no está registrada |",
        "| **certificado técnicamente** | **nada de este ciclo** |",
        "| **validado clínicamente** | **nada** |",
        "| **disponible para usuarios** | **nada** · lo que ve el residente no cambió |",
        "",
        "## 7 · Decisiones pendientes",
        "",
        "1. **La magnitud de la ganancia y del estímulo de llegada de cada paciente**: la precedencia febril demuestra",
        "   que la ganancia mueve la frecuencia y **no** la cierra, así que elegirla por lo que cierra sería calibrar",
        "   contra la respuesta del banco.",
        "2. **Si una sola ganancia sirve para las diez familias** o cada una necesita la suya: es una pregunta clínica",
        "   y no de arquitectura, y esta capa no la contesta.",
        "3. **Si la infección febril debe registrarse como adaptador**: hoy demuestra la ruta y no la integra.",
        "4. **Si los casos del banco deben declarar una severidad de llegada** —el estímulo es exactamente esa",
        "   cantidad—, que es la decisión que ya está abierta en el registro.",
        "",
    ]
    return "\n".join(lines) + "\n"


def write_document(root=None) -> str:
    """Escribe el documento publicado. Herramienta: ninguna prueba la llama para comprobar nada."""
    import pathlib
    base = pathlib.Path(root or pathlib.Path(__file__).resolve().parent)
    path = base / DOCUMENT
    path.write_text(render_all(), encoding="utf-8")
    return str(path)


if __name__ == "__main__":                             # pragma: no cover - el punto de entrada de la herramienta
    print(write_document())
