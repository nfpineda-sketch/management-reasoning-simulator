"""C-D4: la unificación EXPERIMENTAL de la lectura de consciencia — una sola lectura, y las otras dos como registro.

Herramienta, no archivo de pruebas: alcanza el núcleo común y el motor heredado. Sus aserciones viven en
``test_phase5_gi_consciousness_unification.py``.

EL DEFECTO, medido y ya publicado: conviven **tres** lecturas del mismo estado y se contradicen. La sala
(`mental_status` del motor heredado) es la que el residente ve y nunca pasa de «Somnoliento», de modo que no puede
representar obnubilación; la escalera del núcleo lee la presión y la saturación, que no es un mecanismo; y la
superposición de la Enmienda 2 deriva el nivel del estado neurológico compartido. En las veinte trayectorias de la
etapa 3B divergen 25 de los 160 puntos de decisión, y en cuatro de ellos la sala dice «Alerta» donde el mecanismo
dice «Arreactivo».

QUÉ HACE ESTO, y qué no. **No** elige la lectura del simulador: eso es una decisión docente. Lo que hace es
construir la unificación como un **experimento ejecutable** y medir sus consecuencias exactas, que es lo que el
mandato autorizó: una sola lectura declarada, con **procedencia explícita en cada minuto**, y las otras dos
conservadas al lado como registro. Nada se borra: la regla del repositorio es que el registro preserva lo
expresado y lo ejecutado, de modo que unificar la **lectura del encuentro** no puede significar perder las otras.

EL HALLAZGO, Y REFUTA LA HIPÓTESIS CON LA QUE SE EMPEZÓ. Se escribió este módulo esperando que, con la Enmienda 2
declarada, la escalera quedara **absorbida** —que el nivel saliera del estado neurológico compartido y la escalera
dejara de aportar—, de modo que la unificación fuera elegir entre dos. **Medido, es falso.** En el varón de 57 años
sin tratar las dos lecturas del núcleo difieren en **90 de 121 minutos**, y la escalera llega **más profundo** que el
mecanismo (rango 0–2 contra 0–1). Las tres lecturas son tres de verdad, y la unificación es una elección entre tres.

Y hay un segundo hallazgo que **cambia el signo** de lo que midió la revisión de E4. Allí la sala decía «Alerta»
donde el mecanismo decía «Arreactivo»: la sala se quedaba corta. Bajo la configuración conjunta de este ciclo —con
la llegada declarada y la Enmienda 2 encendida— el reparto se invierte: de los 117 minutos en que la lectura
unificada y la sala difieren, **108 son del mecanismo quedándose corto** y sólo **9 son del mecanismo yendo más
profundo**, y esos nueve están todos en el curso con vasopresor solo. Resolver C-D0 no acercó las dos lecturas: las
separó en la otra dirección, y eso es exactamente lo que una decisión docente tiene que saber antes de elegir.

LO QUE NO CAMBIA. Lo que el residente ve **no cambia**: ninguna pantalla importa este módulo, la lectura unificada
no se escribe en ningún `mental_status` vivo y la limitación `CONSCIOUSNESS_UNDER_TONE_UNRESOLVED` sigue abierta.
Sin autoridad de consciencia, sin semántica terminal y sin validación clínica.
"""
from __future__ import annotations

from types import MappingProxyType
from typing import Any, Mapping, Sequence

import test_gi_arrival_severity_survey as survey
import test_gi_consciousness_response as joint
import test_gi_integral_regeneration as regen

STUDY_ID = "GI_CONSCIOUSNESS_READING_UNIFICATION_V1"
LAYER_VERSION = "C-D4-UNIFIED-READING-1"
CLINICALLY_APPROVED = False
READ_BY_ANY_REGISTERED_ADAPTER = False
CHANGES_WHAT_THE_RESIDENT_SEES = False
DECISION_REFERENCE = "mandato del 2026-12-22, unificación experimental de la lectura de consciencia (C-D4-a / E6)"

CASES = ("gi_bleed_57m", "gi_bleed_72f")
COURSES = ("untreated", "crystalloid", "transfusion", "vasopressor", "combined")
HORIZON_MIN = survey.HORIZON_MIN

#: Las palabras y su nivel, tal como el propio núcleo las mapea. No se inventa ninguna categoría nueva.
LEVEL_OF = MappingProxyType({"Alert": 0, "Drowsy": 1, "Obtunded": 2, "Unresponsive": 3})
WORD_OF = MappingProxyType({level: word for word, level in LEVEL_OF.items()})

#: Las tres lecturas, cada una con su fuente, su impulsor y lo que puede y no puede representar.
ROOM, LADDER, MECHANISM = "THE_ROOM", "THE_PRESSURE_LADDER", "THE_COMMON_MECHANISM"
READINGS: Mapping[str, Mapping[str, str]] = MappingProxyType({
    ROOM: MappingProxyType({
        "source": "family_engine, observable mental_status: lo que el residente ve hoy",
        "driver": "la regla de la familia heredada",
        "cannot_represent": "no pasa de «Somnoliento» en ninguna de las veinte trayectorias de la etapa 3B"}),
    LADDER: MappingProxyType({
        "source": "clinical_core, consciousness_level por omisión",
        "driver": "una escalera leída de la presión y la saturación",
        "cannot_represent": "no es un mecanismo: el nivel puede cambiar sin que cambie ningún estado compartido"}),
    MECHANISM: MappingProxyType({
        "source": "clinical_core, PHASE2_AMENDMENT_2: el nivel observable compuesto",
        "driver": "el estado neurológico compartido F, con su propia dinámica",
        "cannot_represent": "bajo soporte vasoconstrictor nadie ha decidido qué debe pasar "
                            "(CONSCIOUSNESS_UNDER_TONE_UNRESOLVED, abierta)"}),
})
#: La lectura que el EXPERIMENTO declara como la del encuentro. Es un experimento, no una elección del simulador:
#: `CHOSEN_BY_FACULTY` es None y sigue siendo None hasta que una decisión docente lo cambie.
UNIFIED = MECHANISM
CHOSEN_BY_FACULTY = None
#: Las que se conservan al lado. Unificar la lectura del encuentro nunca es borrar un registro.
KEPT_AS_RECORD = (ROOM, LADDER)


class NotPartOfThisStudy(Exception):
    """Un caso, un curso o una lectura que este estudio no corre. Falla cerrado."""


def _check(case_id: str, course_name: str) -> None:
    if case_id not in CASES:
        raise NotPartOfThisStudy(f"{case_id!r} is not one of the two haemorrhage cases of this study")
    if course_name not in COURSES:
        raise NotPartOfThisStudy(f"{course_name!r} is not one of the courses this study runs")


def _levels(case_id: str, course_name: str, *, consciousness: bool) -> dict:
    """El nivel que el núcleo da por minuto, con la Enmienda 2 declarada o sin ella (la escalera)."""
    core, _, _, _ = survey._core()
    trajectory = core.run(joint.anchors_for(case_id), regen.course(case_id, course_name), HORIZON_MIN,
                          joint.profile(consciousness=consciousness))
    return {int(row.minute): int(row.consciousness_level) for row in trajectory.derived()}


_ROOM_CACHE: dict = {}


def room_levels(case_id: str, course_name: str) -> dict:
    """Lo que la SALA muestra por minuto, leído del propio motor heredado. No se modifica nada suyo."""
    key = (case_id, course_name)
    if key not in _ROOM_CACHE:
        _, _, _, legacy_adapter = survey._core()
        run = legacy_adapter.run_legacy(case_id, dict(regen.CLASSES[course_name]), HORIZON_MIN)
        out = {}
        for item in run.snapshots:
            word = item.get("mental_status")
            if word is not None:
                out[int(item["minute"])] = LEVEL_OF.get(str(word))
        _ROOM_CACHE[key] = out
    return _ROOM_CACHE[key]


def unified_series(case_id: str, course_name: str) -> list:
    """La lectura unificada del encuentro, minuto a minuto, **con su procedencia** y las otras dos al lado.

    Cada minuto lleva: el nivel único, la palabra, de qué lectura salió, y lo que las otras dos decían. Un lector
    nunca tiene que adivinar qué motor escribió el valor que está viendo: esa es la mitad del defecto.
    """
    _check(case_id, course_name)
    mechanism = _levels(case_id, course_name, consciousness=True)
    ladder = _levels(case_id, course_name, consciousness=False)
    room = room_levels(case_id, course_name)
    out = []
    for minute in sorted(mechanism):
        level = mechanism[minute] if UNIFIED == MECHANISM else ladder[minute]
        out.append({
            "minute": minute,
            "level": level, "word": WORD_OF.get(level), "provenance": UNIFIED,
            "kept_as_record": {ROOM: room.get(minute), LADDER: ladder.get(minute)},
            "room_word": WORD_OF.get(room.get(minute)) if room.get(minute) is not None else None,
            "agrees_with_the_room": room.get(minute) == level if room.get(minute) is not None else None,
        })
    return out


def the_three_readings_are_three(case_id: str) -> dict:
    """¿Queda algo de la escalera con la Enmienda 2 declarada? Medido: sí, y llega más profundo que el mecanismo.

    Si el nivel con el mecanismo declarado y el nivel sin él coincidieran en todos los minutos de todos los cursos,
    la escalera no estaría aportando nada y la unificación sería elegir entre dos. Difieren, así que son tres. La
    función conserva el nombre de lo que mide, no el de la hipótesis con la que se escribió.
    """
    rows = {}
    for course_name in COURSES:
        mechanism = _levels(case_id, course_name, consciousness=True)
        ladder = _levels(case_id, course_name, consciousness=False)
        differ = [minute for minute in sorted(mechanism) if mechanism[minute] != ladder.get(minute)]
        rows[course_name] = {
            "minutes_that_differ": len(differ), "first_difference_at": differ[0] if differ else None,
            "mechanism_range": [min(mechanism.values()), max(mechanism.values())],
            "ladder_range": [min(ladder.values()), max(ladder.values())]}
    return {"case_id": case_id, "per_course": rows,
            "the_two_core_readings_differ": any(row["minutes_that_differ"] for row in rows.values()),
            "the_ladder_goes_deeper_than_the_mechanism": any(row["ladder_range"][1] > row["mechanism_range"][1]
                                                             for row in rows.values()),
            "says": ("declaring the amendment does NOT absorb the ladder: the two core readings differ and the "
                     "ladder reaches deeper, so the unification is a choice between three readings, not two")}


def divergence_against_the_room(case_id: str) -> dict:
    """Cuánto se separa la lectura unificada de la que el residente ve hoy, y en qué dirección.

    Es la cifra que la decisión docente necesita: cuántos minutos cambiarían de palabra si el encuentro leyera el
    mecanismo, y si el cambio es hacia **más** o hacia **menos** profundidad. Un cambio hacia menos profundidad
    sería grave y hay que verlo si ocurre.
    """
    rows, deeper, shallower = {}, 0, 0
    for course_name in COURSES:
        series = unified_series(case_id, course_name)
        compared = [row for row in series if row["kept_as_record"][ROOM] is not None]
        differ = [row for row in compared if not row["agrees_with_the_room"]]
        rows[course_name] = {
            "minutes_compared": len(compared), "minutes_that_differ": len(differ),
            "worst_room_level": max((row["kept_as_record"][ROOM] for row in compared), default=None),
            "worst_unified_level": max((row["level"] for row in compared), default=None),
            "examples": [{"minute": row["minute"], "room": row["room_word"], "unified": row["word"]}
                         for row in differ[:3]]}
        deeper += sum(1 for row in differ if row["level"] > row["kept_as_record"][ROOM])
        shallower += sum(1 for row in differ if row["level"] < row["kept_as_record"][ROOM])
    return {"case_id": case_id, "per_course": rows,
            "minutes_deeper_than_the_room": deeper, "minutes_shallower_than_the_room": shallower,
            "the_room_never_passes_drowsy": all((row["worst_room_level"] or 0) <= LEVEL_OF["Drowsy"]
                                                for row in rows.values())}


def nothing_is_lost(case_id: str) -> dict:
    """La garantía que la unificación tiene que cumplir: las otras dos lecturas siguen estando, minuto a minuto.

    La regla del repositorio es explícita: el registro preserva lo expresado y lo ejecutado, y limpiar la pantalla
    no elimina evidencia. Unificar la lectura del encuentro no puede significar perder las otras dos.
    """
    rows = {}
    for course_name in COURSES:
        series = unified_series(case_id, course_name)
        rows[course_name] = {
            "minutes": len(series),
            "every_minute_declares_its_provenance": all(row["provenance"] == UNIFIED for row in series),
            "every_minute_keeps_the_other_two": all(set(row["kept_as_record"]) == set(KEPT_AS_RECORD)
                                                    for row in series),
            "room_minutes_present": sum(1 for row in series if row["kept_as_record"][ROOM] is not None)}
    return {"case_id": case_id, "per_course": rows, "kept_as_record": list(KEPT_AS_RECORD),
            "chosen_by_faculty": CHOSEN_BY_FACULTY,
            "changes_what_the_resident_sees": CHANGES_WHAT_THE_RESIDENT_SEES}


def under_vasopressor(case_id: str) -> dict:
    """La limitación abierta, medida en vez de sólo nombrada: qué hace la lectura unificada bajo vasopresor solo.

    `CONSCIOUSNESS_UNDER_TONE_UNRESOLVED` sigue **abierta**: nadie ha decidido qué debe pasar con la consciencia
    bajo soporte vasoconstrictor. Lo que este estudio puede decir es qué pasa hoy, que es la entrada de esa
    decisión y no su respuesta.
    """
    pressor = unified_series(case_id, "vasopressor")
    nothing = unified_series(case_id, "untreated")
    return {"case_id": case_id,
            "vasopressor_worst_level": max(row["level"] for row in pressor),
            "untreated_worst_level": max(row["level"] for row in nothing),
            "vasopressor_is_worse_than_nothing": max(row["level"] for row in pressor) > max(row["level"] for row in nothing),
            "limitation": "CONSCIOUSNESS_UNDER_TONE_UNRESOLVED",
            "limitation_state": "OPEN: this study measures the input of that decision, it does not take it"}


def findings() -> dict:
    return {
        "study": STUDY_ID, "layer_version": LAYER_VERSION, "clinically_approved": CLINICALLY_APPROVED,
        "decision_reference": DECISION_REFERENCE, "unified_reading": UNIFIED,
        "chosen_by_faculty": CHOSEN_BY_FACULTY, "kept_as_record": list(KEPT_AS_RECORD),
        "readings": {name: dict(row) for name, row in READINGS.items()},
        "series": {case: {course: unified_series(case, course) for course in COURSES} for case in CASES},
        "the_three_readings_are_three": {case: the_three_readings_are_three(case) for case in CASES},
        "divergence_against_the_room": {case: divergence_against_the_room(case) for case in CASES},
        "nothing_is_lost": {case: nothing_is_lost(case) for case in CASES},
        "under_vasopressor": {case: under_vasopressor(case) for case in CASES},
        "not_claimed": ("no clinical calibration, no consciousness authority, no terminal semantics, no change to "
                        "what the resident sees and no faculty choice of the encounter's reading"),
    }


def main(argv=None) -> int:                                             # pragma: no cover - the tool's entry point
    import json
    print(json.dumps(findings(), indent=1, sort_keys=True, default=str))
    return 0


if __name__ == "__main__":                                              # pragma: no cover
    raise SystemExit(main())
