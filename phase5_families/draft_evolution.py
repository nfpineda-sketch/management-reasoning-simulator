"""La **evolución** de un borrador y sus **alternativas de manejo**, por puntos de extensión reutilizables.

QUÉ FALTABA. `draft_course.course_of_case` corre el arribo propio de un borrador por los mecanismos comunes y
declara, con todas sus letras, lo que **no** corre: «ningún escritor de enfermedad». Eso convierte una corrida
**plana** en el resultado correcto, y por eso prueba que el arribo se ancla y que el núcleo lo integra, pero **no**
prueba el curso de la enfermedad ni distingue un manejo de otro. Un taller que sólo ancla el arribo no sirve para
preparar un caso: dos manejos distintos le salen idénticos.

QUÉ AÑADE ESTE MÓDULO. Los dos puntos que faltaban, y nada más:

1. **La enfermedad**, como un mecanismo nombrado que el borrador declara y este módulo **no inventa**: los `PROBES`
   del propio núcleo, reusados **verbatim**. El núcleo ya declara, por familia, qué escribe cada uno y con qué
   magnitud, y dice de sí mismo que esa magnitud es **sintética** --«a synthetic rate, not a GI or trauma rate»--.
   Reusarlos tal como están es la única forma de correr una evolución sin elegir un número, y cada corrida lo
   arrastra: lo que se prueba es que el caso **responde**, no cuánto.
2. **El manejo**, como una alternativa declarada: qué se hace, cuándo y cuánto. Los escritores son los **comunes**
   del núcleo --cristaloide, glóbulos rojos, oxígeno y el control de la fuente--, y sus **parámetros fisiológicos**
   salen de la tabla declarada del propio núcleo (`blood_anchors.REFERENCE`, provisional y no aprobada). La
   alternativa declara la **decisión clínica**; nunca una constante fisiológica.

LA DIFERENCIA, QUE ES EL RESULTADO. Correr una alternativa sola no dice nada: lo que dice si el caso **sirve para
enseñar** es que dos manejos razonables **se separen**, y que uno incompleto se quede atrás. Por eso la salida
central es la comparación, con la referencia de **no intervenir** al lado, y dos alternativas que dan el mismo curso
son un **hallazgo declarado** y no un éxito.

LO QUE NO HACE. No valida clínicamente nada, no aprueba ninguna magnitud, no registra ningún caso en el banco, no
elige un testigo, no toca `clinical_core/` y no amplía ninguna autoridad. Vive en `phase5_families/`, el paquete de
**sólo desarrollo** que alcanza el núcleo por sus cruces declarados: el taller no importa esto, se lo entrega un
arnés (`workshop_reader`).
"""
from __future__ import annotations

from dataclasses import replace
from typing import Any, Mapping, Sequence

from . import arrival, draft_course

#: Cuántos minutos corre una alternativa por omisión. Sesenta: el horizonte con el que el propio núcleo declara sus
#: sondas de familia (`bands.PROBES` lee 0, 30 y 60 en la hemorrágica), no una elección de este módulo.
ALTERNATIVE_MINUTES = 60

#: LOS PUNTOS DE EXTENSIÓN, declarados una vez y reutilizables por cualquier familia.
#:
#: Cada uno dice **qué lee** del borrador o de la alternativa, **qué construye** del núcleo y **de dónde sale cada
#: magnitud**. Un punto al que le falte lo que lee **no** se rellena: devuelve un hueco con su nombre.
EXTENSION_POINTS = (
    {"point": "arrival", "builds": "los anclajes del arribo",
     "reads": "los quince valores autorizados del caso", "magnitudes_from": "la regla certificada del arribo",
     "module": "phase5_families.arrival"},
    {"point": "disease", "builds": "los escritores de la enfermedad",
     "reads": "el nombre de la sonda de familia que el borrador declara",
     "magnitudes_from": "clinical_core.bands.PROBES, verbatim y declaradas SINTÉTICAS por el propio núcleo",
     "module": "clinical_core.bands"},
    {"point": "management", "builds": "los escritores comunes de la intervención",
     "reads": "qué, cuándo y cuánto declara cada paso de la alternativa",
     "magnitudes_from": ("la decisión clínica, del paso; los parámetros fisiológicos, de "
                         "clinical_core.blood_anchors.REFERENCE (PROVISIONAL, no aprobada)"),
     "module": "clinical_core.interventions"},
    {"point": "source_control", "builds": "el control definitivo de la fuente",
     "reads": "el minuto en que la alternativa lo consigue",
     "magnitudes_from": "ninguna: un procedimiento se completa en un minuto y no lleva constante",
     "module": "clinical_core.logistics"},
)

#: Las cuatro clases de manejo que los escritores **comunes** del núcleo cubren hoy. No es una lista de órdenes del
#: simulador ni un libro de órdenes: es lo que el núcleo certificado sabe escribir sin un escritor de familia.
MANAGEMENT_KINDS = ("crystalloid", "red_cells", "oxygen", "source_control")

#: Lo que cada clase necesita que la alternativa declare. Falta uno y el paso **no se construye**.
MANAGEMENT_NEEDS = {
    "crystalloid": ("at_minute", "volume_ml", "over_min"),
    "red_cells": ("at_minute", "units", "over_min"),
    "oxygen": ("at_minute", "fio2"),
    "source_control": ("at_minute",),
}

#: Lo que se dice, una vez, de las magnitudes que este módulo reusa y no elige.
MAGNITUDES_ARE_NOT_CHOSEN_HERE = ("ninguna magnitud fisiológica se elige aquí: la de la enfermedad es la sonda "
                                  "sintética que el núcleo ya declara, y la de los escritores de manejo es la tabla "
                                  "provisional del propio núcleo. La alternativa declara la decisión clínica.")
#: Y lo que una corrida **no** demuestra, dicho con la misma claridad.
A_RUN_DOES_NOT_VALIDATE = ("correr una alternativa no valida clínicamente el caso, no aprueba ninguna magnitud y no "
                           "lo autoriza con residentes: dice que el borrador responde a un manejo y en qué dirección")


def _reference() -> dict:
    """La tabla declarada del núcleo de la que salen los parámetros fisiológicos de los escritores comunes."""
    from clinical_core import blood_anchors
    return dict(blood_anchors.REFERENCE)


def disease_mechanisms() -> dict:
    """Las sondas de familia del **propio núcleo**, tal como él las declara, por nombre.

    No se filtra ni se reescribe ninguna: lo que el núcleo publica es lo que el taller puede correr. Cada entrada
    arrastra la frase con la que el núcleo describe su magnitud, que es la que dice que es sintética.
    """
    from clinical_core import bands
    salida = {}
    for name, (family, drives, declares, writers, reads) in bands.PROBES.items():
        salida[name] = {"mechanism": name, "family": family, "what_it_drives": drives,
                        "case_declarations": dict(declares), "writers": len(writers),
                        "minutes_the_core_reads": tuple(reads),
                        "magnitudes_from": "clinical_core.bands.PROBES, verbatim",
                        "the_core_calls_its_magnitude": drives}
    return salida


def disease_writers(mechanism: str) -> tuple:
    """Los escritores de un mecanismo, **verbatim** salvo el identificador, que se marca como del taller.

    Cambiar el identificador es lo único que se toca, y hace falta: dos corridas del mismo mecanismo en un informe
    tienen que distinguirse. Ninguna magnitud se replaza.
    """
    from clinical_core import bands
    if mechanism not in bands.PROBES:
        raise KeyError(f"el núcleo no declara ninguna sonda llamada {mechanism!r}")
    writers = bands.PROBES[mechanism][3]
    return tuple(replace(writer, id=f"workshop:{mechanism}:{writer.id}") for writer in writers)


def management_writer(kind: str, step: Mapping) -> dict:
    """Un escritor común de manejo, construido con la decisión del paso y los parámetros declarados del núcleo.

    Devuelve siempre un diccionario con su procedencia: `writer` es el contribuidor, o `None` cuando al paso le
    falta algo que declarar, y entonces `gap` dice **qué** falta. No hay valor por omisión: fallar cerrado es el
    resultado correcto, porque un volumen o un minuto inventados serían una decisión clínica de este módulo.
    """
    if kind not in MANAGEMENT_KINDS:
        return {"kind": kind, "writer": None, "gap": f"clase de manejo que el núcleo común no escribe: {kind!r}",
                "magnitudes_from": None}
    faltan = [name for name in MANAGEMENT_NEEDS[kind] if step.get(name) is None]
    if faltan:
        return {"kind": kind, "writer": None, "magnitudes_from": None,
                "gap": f"el paso no declara {', '.join(faltan)}, y no se rellena"}
    valores = _reference()
    from clinical_core import logistics
    from clinical_core.interventions import fluids, oxygen as ox
    if kind == "crystalloid":
        volumen, minutos = float(step["volume_ml"]), float(step["over_min"])
        writer = fluids.Crystalloid(str(step.get("id") or f"workshop:{kind}"), int(step["at_minute"]), volumen,
                                    minutos, volumen / minutos, valores["crystalloid_effective_ml_per_ml"],
                                    valores["crystalloid_transient_share"], valores["crystalloid_leak_tau_min"])
        fuente = ("crystalloid_effective_ml_per_ml, crystalloid_transient_share y crystalloid_leak_tau_min de "
                  "blood_anchors.REFERENCE (PROVISIONAL)")
    elif kind == "red_cells":
        writer = fluids.PackedRedCells(str(step.get("id") or f"workshop:{kind}"), int(step["at_minute"]),
                                       float(step["units"]), float(step["over_min"]),
                                       float(step["units"]) / float(step["over_min"]),
                                       valores["red_cell_unit_volume_ml"], valores["red_cell_unit_hb_g_dl"])
        fuente = "red_cell_unit_volume_ml y red_cell_unit_hb_g_dl de blood_anchors.REFERENCE (PROVISIONAL)"
    elif kind == "oxygen":
        writer = ox.Oxygen(str(step.get("id") or f"workshop:{kind}"), int(step["at_minute"]), float(step["fio2"]))
        fuente = "la FiO2 la declara el paso: es la orden, no una constante fisiológica"
    else:
        writer = logistics.EndoscopicHemostasis(str(step.get("id") or f"workshop:{kind}"), int(step["at_minute"]))
        fuente = "ninguna: un procedimiento se completa en un minuto y no lleva constante"
    return {"kind": kind, "writer": writer, "gap": None, "magnitudes_from": fuente}


def writers_of(alternative: Mapping) -> dict:
    """Los escritores de una alternativa entera, con sus huecos **separados** de lo que sí se construyó."""
    construidos, huecos, procedencias = [], [], []
    for step in tuple(alternative.get("steps") or ()):
        hecho = management_writer(str(step.get("kind") or ""), step)
        if hecho["writer"] is None:
            huecos.append({"step": dict(step), "gap": hecho["gap"]})
        else:
            construidos.append(hecho["writer"])
            procedencias.append({"kind": hecho["kind"], "magnitudes_from": hecho["magnitudes_from"]})
    return {"name": str(alternative.get("name") or ""), "writers": tuple(construidos),
            "steps_that_did_not_build": huecos, "magnitudes_from": procedencias,
            "every_step_built": not huecos}


def course_under(case: Mapping, *, mechanism: str | None = None, alternative: Mapping | None = None,
                 minutes: int = ALTERNATIVE_MINUTES) -> dict:
    """Corre el caso con su enfermedad y un manejo, y devuelve lo que la sala leería minuto a minuto.

    Un arribo que la regla certificada no ancla **no se corre**: se devuelve por qué, igual que `draft_course`. Un
    paso de manejo que no se pudo construir **no se sustituye**: la corrida sigue con los que sí, y lo dice.
    """
    from clinical_core import derived as dv
    from clinical_core.integration import DEFAULT_PROFILE, run as core_run
    values = dict(case or {})
    truth = arrival.truth_of_case(values)
    refused = arrival.refusals_of_truth(truth)
    hechos = writers_of(alternative or {}) if alternative else {"name": "sin manejo", "writers": (),
                                                                "steps_that_did_not_build": [],
                                                                "magnitudes_from": [], "every_step_built": True}
    out = {
        "minutes": int(minutes),
        "case_id": str(values.get("id") or ""),
        "mechanism": mechanism,
        "alternative": hechos["name"],
        "its_own_refusals": refused,
        "it_ran": not refused,
        "rows": [],
        "disease_writers": 0,
        "management_writers": len(hechos["writers"]),
        "steps_that_did_not_build": hechos["steps_that_did_not_build"],
        "magnitudes_from": hechos["magnitudes_from"],
        "magnitudes_are_not_chosen_here": MAGNITUDES_ARE_NOT_CHOSEN_HERE,
        "a_run_does_not_validate": A_RUN_DOES_NOT_VALIDATE,
    }
    if refused:
        out["why_it_did_not_run"] = refused
        return out
    enfermedad = disease_writers(mechanism) if mechanism else ()
    out["disease_writers"] = len(enfermedad)
    anchors = arrival.anchors_of_truth(str(values.get("id") or ""), truth, "midpoint")
    trajectory = core_run(anchors, enfermedad + tuple(hechos["writers"]), int(minutes), DEFAULT_PROFILE)
    rows = []
    for state in trajectory.states:
        reading = dv.derive(state, anchors, DEFAULT_PROFILE).to_dict()
        rows.append({"minute": int(state.minute),
                     **{name: draft_course._number(reading.get(name)) for name in draft_course.ROOM_READING}})
    out["rows"] = rows
    out["the_arrival_the_core_derives"] = {name: rows[0][name] for name in draft_course.ROOM_READING}
    out["nothing_moved"] = all(row[name] == rows[0][name] for row in rows for name in draft_course.ROOM_READING)
    return out


def _last(course: Mapping) -> dict:
    rows = list(course.get("rows") or ())
    return dict(rows[-1]) if rows else {}


def _separating(course: Mapping, reference: Mapping) -> dict:
    """Qué lecturas separan una corrida de la referencia, **en algún minuto** y **al final**.

    Las dos, y no una: un manejo puede cambiar el curso y acabar en el mismo sitio, y decir sólo lo segundo lo
    borraría; decir sólo lo primero haría pasar por consecuencia duradera lo que fue transitorio.
    """
    filas, base = list(course.get("rows") or ()), list(reference.get("rows") or ())
    por_minuto = {int(row["minute"]): row for row in base}
    alguna, final = set(), _last(reference)
    for row in filas:
        otra = por_minuto.get(int(row["minute"]))
        if otra is None:
            continue
        for name in draft_course.ROOM_READING:
            if row.get(name) is not None and otra.get(name) is not None and float(row[name]) != float(otra[name]):
                alguna.add(name)
    ultimo = _last(course)
    al_final = sorted(name for name in draft_course.ROOM_READING
                      if ultimo.get(name) is not None and final.get(name) is not None
                      and float(ultimo[name]) != float(final[name]))
    return {"at_any_minute": sorted(alguna), "at_the_last_minute": al_final}


def _same_course(one: Mapping, other: Mapping) -> bool:
    """Dos cursos son el mismo cuando coinciden en **todos** sus minutos, no sólo en el último."""
    a, b = list(one.get("rows") or ()), list(other.get("rows") or ())
    return bool(a) and len(a) == len(b) and all(dict(x) == dict(y) for x, y in zip(a, b))


def alternatives_of(case: Mapping, alternatives: Sequence[Mapping], *, mechanism: str | None = None,
                    minutes: int = ALTERNATIVE_MINUTES) -> dict:
    """La comparación: **no intervenir** y cada alternativa, con lo que las separa y lo que no.

    Lo que esta salida dice, y es lo que el encargo pide poder probar:

    * que la **enfermedad evoluciona**: sin manejo, algo se mueve (`the_disease_moves_the_patient`);
    * que **el manejo cambia el curso**: cada alternativa separada de la referencia, lectura por lectura;
    * que las alternativas **se distinguen entre sí**, que es lo que hace enseñable un caso. Dos que coinciden son
      un hallazgo (`alternatives_that_coincide`) y **no** un éxito: significa que la decisión no tiene consecuencia
      en lo que el núcleo escribe hoy.
    """
    referencia = course_under(case, mechanism=mechanism, minutes=minutes)
    corridas = [{"name": str(item.get("name") or ""), "course": course_under(
        case, mechanism=mechanism, alternative=item, minutes=minutes)} for item in alternatives]
    filas = []
    for corrida in corridas:
        separa = _separating(corrida["course"], referencia)
        filas.append({"name": corrida["name"], "it_ran": bool(corrida["course"].get("it_ran")),
                      "readings_that_separate_from_no_management": separa["at_any_minute"],
                      "readings_that_still_separate_at_the_last_minute": separa["at_the_last_minute"],
                      "it_changed_the_course": bool(separa["at_any_minute"]),
                      "and_it_still_shows_at_the_end": bool(separa["at_the_last_minute"]),
                      "steps_that_did_not_build": corrida["course"]["steps_that_did_not_build"],
                      "last_minute": _last(corrida["course"])})
    coinciden, al_final = [], []
    for i, uno in enumerate(corridas):
        for j, otro in enumerate(corridas[i + 1:], start=i + 1):
            if _same_course(uno["course"], otro["course"]):
                coinciden.append({"a": uno["name"], "b": otro["name"],
                                  "what_it_means": ("dos manejos distintos dan el MISMO curso entero: la decisión no "
                                                    "tiene consecuencia en lo que el núcleo escribe hoy")})
            elif filas[i]["last_minute"] and filas[i]["last_minute"] == filas[j]["last_minute"]:
                al_final.append({"a": uno["name"], "b": otro["name"],
                                 "what_it_means": ("dos manejos distintos recorren cursos distintos y dejan al "
                                                   "paciente IGUAL al final: la diferencia es transitoria, y un caso "
                                                   "que sólo se lea al cierre no la mostraría")})
    return {
        "case_id": str(dict(case or {}).get("id") or ""),
        "mechanism": mechanism,
        "minutes": int(minutes),
        "no_management": referencia,
        "alternatives": filas,
        "courses": {corrida["name"]: corrida["course"] for corrida in corridas},
        "the_disease_moves_the_patient": bool(referencia.get("it_ran")) and not referencia.get("nothing_moved", True),
        "every_alternative_changed_the_course": bool(filas) and all(row["it_changed_the_course"] for row in filas),
        "alternatives_that_coincide": coinciden,
        "alternatives_that_only_coincide_at_the_end": al_final,
        "the_alternatives_are_distinguishable": bool(filas) and not coinciden,
        "extension_points": [dict(point) for point in EXTENSION_POINTS],
        "magnitudes_are_not_chosen_here": MAGNITUDES_ARE_NOT_CHOSEN_HERE,
        "a_run_does_not_validate": A_RUN_DOES_NOT_VALIDATE,
    }
