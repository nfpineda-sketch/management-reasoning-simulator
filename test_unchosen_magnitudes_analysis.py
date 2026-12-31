"""El inventario de lo que nadie ha elegido, y qué bloquea cada cosa.

Puntos 2 y 8 del mandato nocturno del 2026-12-29: «Identifica qué condiciones faltan para reemplazar
progresivamente el motor heredado» y «Cada mecanismo debe tener un itinerario […] y retiro de su implementación
transitoria. No mantengas dos implementaciones activas del mismo mecanismo».

Esta capa **sólo lee** los perfiles que los adaptadores ya declaran. No elige ninguna magnitud, no declara ninguna
regla, no toca `clinical_core/` y no amplía ninguna autoridad.

**Por qué este inventario y no otro.** Toda la noche ha aparecido el mismo patrón: cada vez que se intenta mover
un observable al núcleo, lo que falta no es un adaptador ni un mecanismo —esos existen— sino **una magnitud que
nadie ha elegido**. La discrepancia de frecuencia de llegada (`TD-606`), la respiración de la hemorragia digestiva
(`TD-613` y las tres ganancias P2K-2) y la reserva cronotrópica son el mismo problema tres veces. Este módulo lo
cuenta de una vez, para que la decisión clínica se tome sobre una lista y no sobre un hallazgo suelto.

**Las tres clases, que no son lo mismo:**

1. **`MAGNITUDE`** — un número que hay que elegir (una ganancia, una constante de tiempo, un umbral). Elegirlo es
   decisión **clínica** y exige fundamento; copiarlo de otra familia **no** es elegirlo.
2. **`RULE`** — qué caso o familia **declara** algo (una procedencia, un bloqueo). No hay número que elegir: hay
   que decidir a quién se le aplica. Decisión **docente**.
3. **`MAPPING`** — una estructura que dice qué entra en qué. No es un número ni una asignación: es diseño.
"""

from __future__ import annotations

import dataclasses

import runtime_shadow_families as fam

POINT = "committed_default"

#: La clase de cada campo que puede quedar en `None`. Lo que no está aquí se informa como `UNCLASSIFIED`, que es
#: honesto: significa que esta capa no sabe qué clase es, no que no tenga ninguna.
CLASSES = {
    # Reglas de etapa: deciden a quién se le aplica algo, sin ningún número que elegir.
    "amendment_2": "RULE", "conduction_block_rule": "RULE",
    "arrival_impairment_provenance_rule": "RULE", "reversible_load_rule": "RULE",
    # *[`TD-1300`, 2026-12-31: la OCTAVA enmienda anadio su regla de etapa, y aqui se clasifica leyendo lo que la
    #   propia etapa declara de ella, sin elegir nada: `clinical_core/amendment_8.py` dice que la regla «is BINARY and
    #   reads a predicate the certified core already computes», que `lactate_clearance_tau_min` «is READ and
    #   unchanged» y que una depuracion PARCIAL «would need a number nobody has identified». Es decir: no hay numero
    #   que elegir y si hay que decidir a quien se le aplica, que es exactamente la definicion de `RULE` de arriba.]*
    "lactate_clearance_adequacy_rule": "RULE",
    # Mapeos: estructura, no número.
    "cerebral_glucose_mapping": "MAPPING", "hypoxaemic_drive_mapping": "MAPPING",
    # Magnitudes: un número que hay que elegir con fundamento.
    "cerebral_glucose_gain": "MAGNITUDE", "collapse_burden_limit": "MAGNITUDE",
    "collapse_output_threshold": "MAGNITUDE", "collapse_repayment_tau_min": "MAGNITUDE",
    "distress_to_respiratory_drive_gain": "MAGNITUDE", "distress_to_sympathetic_gain": "MAGNITUDE",
    "hypoventilation_oxygenation_transmission_fraction": "MAGNITUDE",
    "hypoxaemic_to_drive_gain": "MAGNITUDE", "respiratory_quotient": "MAGNITUDE",
    "systemic_stress_to_sympathetic_gain": "MAGNITUDE",
    "vasoconstrictor_support_to_tone_gain": "MAGNITUDE", "vasodilatory_burden_to_tone_gain": "MAGNITUDE",
    "deficit_to_acid_gain": "MAGNITUDE", "acid_clearance_tau_min": "MAGNITUDE",
    "acid_to_drive_gain": "MAGNITUDE", "baroreflex_map_set_mmhg": "MAGNITUDE",
}

#: Qué deuda o decisión ya abierta nombra a cada campo. Sin inventar: sólo las que esta jornada registró.
ALREADY_NAMED = {
    "distress_to_sympathetic_gain": "TD-606 (la ganancia del distress) y la discrepancia de FC de llegada",
    "systemic_stress_to_sympathetic_gain": "TD-606: el segundo lector del canal simpático",
    "deficit_to_acid_gain": "TD-613 / FD-CONC-07: una de las tres ganancias P2K-2 que GI deja en None",
    "acid_clearance_tau_min": "TD-613 / FD-CONC-07: una de las tres ganancias P2K-2",
    "acid_to_drive_gain": "TD-613 / FD-CONC-07: una de las tres ganancias P2K-2",
    "conduction_block_rule": "Enmienda 6 (TD-574 a TD-577): la regla está definida y no elegida",
    "arrival_impairment_provenance_rule": "Enmienda 7 (TD-582 a TD-584): UNSET, qué caso declara qué",
    "lactate_clearance_adequacy_rule": "Enmienda 8 (TD-1300): UNSET, qué perfil declara `ADEQUACY_GATES_CLEARANCE`",
    "cerebral_glucose_gain": "Enmienda 5",
    "cerebral_glucose_mapping": "Enmienda 5",
    "reversible_load_rule": "Enmienda 5",
    "amendment_2": "Enmienda 2: apagada por omisión, sólo en los testigos de la sombra GI",
}


def _profile_fields(family: str):
    profile = fam.ADAPTERS[family].profile(POINT)
    return profile, {f.name: getattr(profile, f.name) for f in dataclasses.fields(profile)}


def unset_per_family() -> dict:
    """Qué deja en `None` el perfil de cada familia, y cuántos campos tiene en total."""
    out = {}
    for family in sorted(fam.ADAPTERS):
        _, values = _profile_fields(family)
        unset = tuple(sorted(name for name, value in values.items() if value is None))
        out[family] = {"unset": unset, "total_fields": len(values), "how_many_unset": len(unset)}
    return out


def unset_in_every_family() -> tuple:
    """Los campos que **ninguna** familia declara. Son los que no bloquean a una familia: bloquean al núcleo."""
    per = unset_per_family()
    sets = [set(row["unset"]) for row in per.values()]
    return tuple(sorted(set.intersection(*sets))) if sets else ()


def by_class() -> dict:
    """Lo apagado en todas, repartido en las tres clases. Separarlas es lo que hace la lista accionable: una
    magnitud pide fundamento clínico, una regla pide una decisión docente y un mapeo pide diseño."""
    out = {"MAGNITUDE": [], "RULE": [], "MAPPING": [], "UNCLASSIFIED": []}
    for name in unset_in_every_family():
        out[CLASSES.get(name, "UNCLASSIFIED")].append(name)
    return {key: tuple(sorted(value)) for key, value in out.items()}


def the_amendments_nobody_uses() -> dict:
    """**Hallazgo.** Las reglas y ganancias de las Enmiendas 5, 6, 7 y 8 están `None` en **las seis** familias.

    El punto 8 pide no mantener dos implementaciones activas del mismo mecanismo. Aquí pasa lo contrario y
    conviene decirlo con esa claridad: hay mecanismos abiertos, probados y certificados o candidatos que **ninguna
    familia declara**, así que su número de implementaciones activas es **cero**. Un mecanismo que nadie usa no
    tiene itinerario de retiro: tiene un itinerario de **estreno** que no ha empezado.
    """
    stages = {
        "amendment_2": ("amendment_2",),
        "amendment_5": ("cerebral_glucose_mapping", "cerebral_glucose_gain", "reversible_load_rule"),
        "amendment_6": ("conduction_block_rule",),
        "amendment_7": ("arrival_impairment_provenance_rule",),
        "amendment_8": ("lactate_clearance_adequacy_rule",),
    }
    everywhere = set(unset_in_every_family())
    out = {}
    for stage, fields in stages.items():
        out[stage] = {"fields": fields,
                      "unset_in_every_family": tuple(sorted(f for f in fields if f in everywhere)),
                      "families_that_declare_any": tuple(
                          sorted(family for family, row in unset_per_family().items()
                                 if any(f not in row["unset"] for f in fields))),
                      "active_implementations": 0 if all(f in everywhere for f in fields) else "SOME"}
    return out


def what_blocks_the_legacy_retirement() -> dict:
    """La condición que el punto 2 pide identificar, dicha en una línea por clase."""
    classes = by_class()
    return {
        "magnitudes_nobody_chose": len(classes["MAGNITUDE"]),
        "rules_nobody_decided": len(classes["RULE"]),
        "mappings_nobody_designed": len(classes["MAPPING"]),
        "the_condition": ("ninguna familia puede sostenerse íntegramente en el núcleo mientras los mecanismos que "
                          "el núcleo ya tiene no estén declarados en su perfil; y declararlos exige elegir "
                          "magnitudes, decidir reglas y diseñar mapeos, que es trabajo clínico y docente, no "
                          "trabajo de adaptador"),
        "what_is_NOT_the_blocker": ("no faltan adaptadores ni mecanismos: los seis adaptadores existen y los "
                                    "mecanismos están implementados y probados"),
    }


def what_this_does_not_do() -> tuple:
    return ("no elige ninguna magnitud, no decide ninguna regla y no diseña ningún mapeo",
            "no declara nada en ningún perfil: sólo lee lo que los adaptadores ya declaran",
            "no edita `clinical_core/`, el lector, los baselines ni ningún registro sellado",
            "no amplía ninguna autoridad y no cambia lo que ve el residente",
            "no afirma que un campo apagado sea un defecto: apagado por omisión es una decisión declarada")


def render() -> str:
    per, classes = unset_per_family(), by_class()
    lines = ["# Lo que nadie ha elegido, y qué bloquea cada cosa", "",
             "| familia | campos del perfil | apagados |", "|---|---:|---:|"]
    for family, row in per.items():
        lines.append(f"| `{family}` | {row['total_fields']} | **{row['how_many_unset']}** |")
    lines += ["", f"**Apagados en las seis familias: {len(unset_in_every_family())}.**", "",
              "| clase | cuántos | cuáles |", "|---|---:|---|"]
    for key in ("MAGNITUDE", "RULE", "MAPPING", "UNCLASSIFIED"):
        names = ", ".join(f"`{n}`" for n in classes[key]) or "—"
        lines.append(f"| **{key}** | {len(classes[key])} | {names} |")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    print(render())
