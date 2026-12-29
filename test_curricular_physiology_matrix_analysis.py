"""Qué competencias pueden ejercitarse de verdad, según lo que la fisiología produce.

*[2026-12-29, punto 7 del mandato: «La generación de casos debe utilizar la **matriz de capacidades fisiológicas**
para determinar qué competencias pueden ejercitarse realmente. Cuando una competencia exija un mecanismo que
todavía no existe, identifica esa necesidad como **entrada del roadmap fisiológico**.»]*

EL PUENTE. Las once competencias del marco de Urgencia son de **razonamiento clínico**, no de fisiología: «revisar
la primera explicación», «elegir la acción siguiente a partir de la respuesta observada». Ninguna pide un
mecanismo por su nombre. Pero todas necesitan lo mismo para poder ejercitarse: que el paciente **cambie de una
manera que el residente pueda ver**, porque un razonamiento que nada provoca no deja evidencia de haber ocurrido.

Así que la capacidad fisiológica que una competencia exige se expresa como un **observable que debe moverse**, y la
matriz que decide si puede ejercitarse es la que mide qué escritores mueven qué observables — la misma que midió,
en el punto 5, que de nueve escritores certificados seis mueven observables, uno escribe sin mover ninguno y dos no
escriben nada.

QUÉ NO ES. No declara ninguna oportunidad, no genera ningún caso, no aprueba ningún marco y no juzga a nadie: dice
qué podría ejercitarse y qué no, y nombra lo que falta. Es de **sólo lectura**.
"""

from __future__ import annotations

import functools

#: Qué tiene que moverse para que cada competencia pueda ejercitarse, y por qué ese observable y no otro. Las
#: razones son del enunciado de la competencia, no de la fisiología: es el puente, y se declara en vez de inferirse.
NEEDS = {
    "R1-03": {"observables": ("pulse_rate_bpm",),
              "why": "«relacionar la taquicardia con la condición del paciente» necesita una frecuencia que se mueva"},
    "R1-04": {"observables": ("sbp", "spo2", "respiratory_rate"),
              "why": "«anticipar y comprobar el efecto de una intervención» necesita un efecto visible que comprobar"},
    "R1-05": {"observables": ("sbp", "lactate", "crt_s"),
              "why": "«revisar la primera explicación» necesita que algo contradiga la explicación inicial"},
    "R1-06": {"observables": ("lactate", "crt_s", "delivery_rel"),
              "why": "«comprobar si el problema está del todo resuelto» necesita un residuo que siga ahí tras tratar"},
    "R1-07": {"observables": ("sbp", "pulse_rate_bpm", "spo2", "consciousness_level"),
              "why": "«evaluar al paciente más allá del traspaso» necesita algo que el traspaso no diga"},
    "R2-01": {"observables": ("sbp", "delivery_rel", "crt_s"),
              "why": "«distinguir presión, flujo y perfusión» necesita que las tres se puedan separar"},
    "R2-02": {"observables": ("lactate", "spo2", "crt_s"),
              "why": "«buscar evidencia que desafíe la explicación» necesita evidencia que de hecho la desafíe"},
    "R2-03": {"observables": ("sbp", "pulse_rate_bpm", "lactate"),
              "why": "«distinguir a este paciente de los casos recientes» necesita que dos casos difieran"},
    "R2-04": {"observables": ("pulse_rate_bpm", "respiratory_rate", "consciousness_level"),
              "why": "«reconocer la enfermedad fuera del patrón habitual» necesita un patrón del que salirse"},
    "R2-05": {"observables": ("lactate", "delivery_rel"),
              "why": "«explicar lo que queda tras el primer hallazgo» necesita que quede algo medible"},
    "R3-01": {"observables": ("sbp", "crt_s", "delivery_rel"),
              "why": "«elegir la acción siguiente desde la respuesta observada» necesita una respuesta observable"},
}

EXERCISABLE = "EXERCISABLE_TODAY"
BLOCKED = "BLOCKED_BY_A_MECHANISM_THAT_DOES_NOT_REACH_AN_OBSERVABLE"
ROADMAP = "PHYSIOLOGY_ROADMAP_ENTRY"


@functools.lru_cache(maxsize=1)
def _what_moves() -> dict:
    """Qué observable mueve cada escritor certificado, medido por el arnés del punto 5 y no redeclarado aquí."""
    import test_concurrent_mechanisms_analysis as concurrent
    rows = {key: row for key, row in concurrent.writers_that_are_silent_in_the_observables().items()
            if "error" not in row}
    moved = {}
    for key, row in rows.items():
        for observable in row["observables_it_moves"]:
            moved.setdefault(observable, []).append(key)
    return {"by_observable": {name: tuple(sorted(keys)) for name, keys in moved.items()},
            "writers": rows}


def competencies() -> dict:
    """Cada competencia, con los observables que necesita y qué escritor certificado puede moverlos hoy."""
    moved = _what_moves()["by_observable"]
    out = {}
    for code, row in NEEDS.items():
        covered, missing = {}, []
        for observable in row["observables"]:
            writers = moved.get(observable, ())
            if writers:
                covered[observable] = writers
            else:
                missing.append(observable)
        out[code] = {"needs": row["observables"], "why": row["why"],
                     "covered_by": covered, "no_writer_moves": tuple(missing),
                     "state": EXERCISABLE if not missing else BLOCKED,
                     # Una competencia se puede ejercitar si CADA observable que necesita lo mueve alguien: si uno
                     # solo falta, el razonamiento no tiene de qué agarrarse y la evidencia no puede existir.
                     "fully_covered": not missing}
    return out


def roadmap_entries() -> tuple:
    """«Cuando una competencia exija un mecanismo que todavía no existe, identifica esa necesidad.»

    Una entrada por observable que ninguna fisiología certificada mueve, con las competencias que lo esperan. No
    propone un parámetro ni una ecuación: nombra la necesidad, que es lo que el punto 7 pide.
    """
    waiting = {}
    for code, row in competencies().items():
        for observable in row["no_writer_moves"]:
            waiting.setdefault(observable, []).append(code)
    return tuple({"kind": ROADMAP, "observable": observable,
                  "competencies_waiting": tuple(sorted(codes)),
                  "need": f"ningún escritor certificado mueve {observable}, así que lo que una competencia "
                          f"inferiría de su cambio no puede ocurrir",
                  "not_a_parameter": "esto nombra la necesidad; elegir cómo se mueve es una decisión clínica"}
                 for observable, codes in sorted(waiting.items()))


def coverage() -> dict:
    rows = competencies()
    exercisable = tuple(sorted(code for code, row in rows.items() if row["fully_covered"]))
    blocked = tuple(sorted(code for code, row in rows.items() if not row["fully_covered"]))
    return {"declared": len(rows), "exercisable_today": len(exercisable), "blocked": len(blocked),
            "exercisable": exercisable, "blocked_codes": blocked,
            "roadmap_entries": len(roadmap_entries())}


def matrix_problems() -> list:
    problems = []
    for code, row in NEEDS.items():
        if not row["observables"]:
            problems.append(f"{code}: sin observable declarado")
        if not row["why"].strip():
            problems.append(f"{code}: sin la razón del puente")
    rows = competencies()
    if len(rows) != 11:
        problems.append(f"las once competencias de Urgencia, no {len(rows)}")
    for entry in roadmap_entries():
        if not entry["competencies_waiting"]:
            problems.append(f"{entry['observable']}: entrada de roadmap sin competencia que la espere")
    return problems


def what_this_bridge_does_not_do() -> tuple:
    return (
        "no declara ninguna oportunidad ni la registra en el banco",
        "no genera ningún caso",
        "no aprueba ningún marco ni concede ninguna etapa",
        "no juzga a ningún residente: dice qué PODRÍA ejercitarse, no qué alguien hizo",
        "que un observable se mueva no dice que se mueva BIEN: eso es validación clínica, que no existe",
    )


def by_family() -> dict:
    """La medición que de verdad sirve para generar un caso: por **familia**, no agregada.

    Agregar por observable a través de todas las familias contesta «¿existe en el simulador alguna fisiología que
    mueva esto?», y la respuesta es sí para los nueve observables. Pero un residente no atiende «el simulador»:
    atiende un paciente de **una** familia, y la competencia se ejercita o no ahí. Un asma no deja comprobar el
    efecto de una intervención si el escritor del asma no mueve ningún observable, por mucho que la hemorragia
    digestiva mueva once.
    """
    writers = _what_moves()["writers"]
    families = {}
    for key, row in writers.items():
        family = key.split(":", 1)[0]
        families.setdefault(family, set()).update(row["observables_it_moves"])
    out = {}
    for family, moved in sorted(families.items()):
        rows = {}
        for code, need in NEEDS.items():
            missing = tuple(sorted(set(need["observables"]) - moved))
            rows[code] = {"fully_covered": not missing, "no_writer_moves": missing}
        out[family] = {"moves": tuple(sorted(moved)),
                       "exercisable": tuple(sorted(c for c, r in rows.items() if r["fully_covered"])),
                       "blocked": tuple(sorted(c for c, r in rows.items() if not r["fully_covered"]))}
    return out


def roadmap_entries_by_family() -> tuple:
    """Las entradas del roadmap fisiológico, que sólo aparecen al mirar familia por familia."""
    entries = []
    for family, row in by_family().items():
        if not row["blocked"]:
            continue
        missing = set()
        writers = _what_moves()["writers"]
        moved = set()
        for key, writer_row in writers.items():
            if key.split(":", 1)[0] == family:
                moved.update(writer_row["observables_it_moves"])
        for code in row["blocked"]:
            missing.update(set(NEEDS[code]["observables"]) - moved)
        entries.append({"kind": ROADMAP, "family": family,
                        "observables_no_writer_moves": tuple(sorted(missing)),
                        "competencies_blocked": row["blocked"],
                        "need": f"en {family} ninguna fisiología certificada mueve "
                                f"{', '.join(sorted(missing))}, así que estas competencias no se pueden ejercitar "
                                f"en un caso de esta familia",
                        "not_a_parameter": "nombra la necesidad; cómo se mueve es una decisión clínica"})
    return tuple(entries)


def coverage_by_family() -> dict:
    rows = by_family()
    return {"families": len(rows),
            "all_eleven": tuple(sorted(f for f, r in rows.items() if len(r["exercisable"]) == 11)),
            "none_at_all": tuple(sorted(f for f, r in rows.items() if not r["exercisable"])),
            "per_family": {f: len(r["exercisable"]) for f, r in sorted(rows.items())},
            "roadmap_entries": len(roadmap_entries_by_family())}
