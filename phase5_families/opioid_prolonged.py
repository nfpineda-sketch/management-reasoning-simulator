"""El control prolongado sin tratamiento y la **resedación** de la intoxicación por opioides, sobre el mismo núcleo.

QUÉ HUECO CIERRA. `TD-302` dice que el curso sin tratar de esta familia termina en el minuto 20, de modo que los
minutos 25 a 60 **no tienen con qué compararse** y «el desvanecimiento de la reversión no es medible». El encargo
docente del 2026-12-22 pide exactamente eso: *«el control prolongado sin tratamiento y la resedación»*.

LA DISTINCIÓN QUE ESTE MÓDULO HACE, y sin la cual la medición mentiría. El minuto 20 es un límite **de la sala**, no
del mecanismo: el motor heredado deja de avanzar porque el paciente sin tratar llega a un estado **terminal** y
entonces ninguna orden es ejecutable (`TERMINAL_NOT_EXECUTABLE`, con la limitación `resuscitation_not_modelled`). El
núcleo común **no tiene semántica terminal**: corre el mecanismo los minutos que se le pidan. Así que:

* el **control prolongado existe en el núcleo** y se mide hasta el minuto 120, que es el curso largo que el propio
  núcleo ya declara (`opioid_migration.LONG_COURSE_MINUTES`);
* el **control prolongado sigue sin existir en la sala**, y alargarlo exigiría semántica terminal, que es una
  decisión docente;
* una trayectoria del núcleo más allá del minuto 20 **nunca significa que el paciente sobrevivió**. Es el mecanismo
  corriendo sin frontera, y este módulo lo declara en cada lectura.

NINGUNA MAGNITUD NUEVA, y es el punto central. La resedación no necesita inventar nada: el núcleo ya declara
`NALOXONE = {"recovery_per_min": 0.10, "from_minute": 10}` y
`RECURRENCE = {"naloxone_from": 10, "naloxone_to": 40, "deepening_per_min": 0.02, "deepening_from": 40}`, las dos
`SYNTHETIC_ONLY`. La resedación es el **mismo escritor certificado** (`OpioidCentralDepression`) declarado dos veces
con ventanas distintas, más el antagonista con su `stop`. Este módulo no elige ni cambia una sola constante.

LO QUE NO HACE. No edita `clinical_core/`. No alarga el curso sin tratar de la sala. No registra ninguna familia. No
toca la puntuación, ninguna pantalla ni ninguna autoridad.
"""
from __future__ import annotations

from clinical_core import opioid_migration as om
from clinical_core import opioid_reference as orf
from clinical_core.modules.opioid import OpioidCentralDepression

import runtime_shadow_families as fam

#: El curso largo que el propio núcleo declara. No es una elección de este módulo.
PROLONGED_MINUTES = om.LONG_COURSE_MINUTES
#: El alcance que la sala alcanza con el paciente sin tratar, MEDIDO (no declarado aquí):
#: `test_next_family_analysis.waiting_ends_because` lo responde y la prueba lo comprueba.
ROOM_SCOPE_EXPECTED = 20
#: Lo que una trayectoria del núcleo más allá de ese minuto NO significa. Va con cada lectura.
BEYOND_THE_ROOM = ("the common core has no terminal semantics: a trajectory past the minute the room stops NEVER "
                   "means the patient survived, was resuscitated or is safe. It is the mechanism running without a "
                   "boundary, and the boundary is a faculty decision this reading does not take")
#: Los tres brazos. Cada uno es una composición de escritores CERTIFICADOS del núcleo con sus propias constantes.
ARMS = ("untreated", "sustained_reversal", "resedation")
ARM_MEANING = {
    "untreated": "the control: the certified deepening writer alone, at the core's committed rate, for the whole "
                 "prolonged course",
    "sustained_reversal": "the reversal begun at the core's own committed minute and never stopped",
    "resedation": "the reversal begun and STOPPED at the core's own declared recurrence window, with the deepening "
                  "resuming at the declared recurrence rate: the same certified writer, declared twice",
}
#: De dónde sale cada constante de cada brazo. Ninguna es de este módulo.
ARM_PROVENANCE = {
    "untreated": (f"clinical_core.opioid_migration.DEEPENING_PER_MIN = {om.DEEPENING_PER_MIN} (SYNTHETIC_ONLY)",),
    "sustained_reversal": (f"clinical_core.opioid_migration.NALOXONE = {dict(om.NALOXONE)} (SYNTHETIC_ONLY)",),
    "resedation": (f"clinical_core.opioid_migration.RECURRENCE = {dict(om.RECURRENCE)} (SYNTHETIC_ONLY, authored for "
                   "the 67f variant)",),
}


class ArmRefused(ValueError):
    """Un brazo que el núcleo no acepta, con el motivo del núcleo."""


def writers(arm: str) -> tuple:
    """Los contribuyentes certificados del brazo. Dos escritores de la misma clase llevan ids distintos: el núcleo
    rechaza dos contribuyentes que compartan fuente, y esa negativa es la que obliga a nombrar la resedación."""
    if arm not in ARMS:
        raise ArmRefused(f"los brazos son {list(ARMS)}, no {arm!r}")
    if arm == "untreated":
        return (om.depression(),)
    if arm == "sustained_reversal":
        return (om.depression(), om.naloxone(start=om.NALOXONE["from_minute"]))
    r = om.RECURRENCE
    return (om.depression(stop=r["naloxone_to"]),
            om.naloxone(start=r["naloxone_from"], stop=r["naloxone_to"]),
            OpioidCentralDepression("p5-opioid-resedation", r["deepening_per_min"], r["deepening_from"], None))


def profile(witness: str | None = None):
    """El perfil comprometido de la familia, o ese mismo perfil con UN testigo del enlace de transmisión declarado.

    El testigo no es una elección: es el mismo testigo que el adaptador registrado ya corre como conjunto
    (`runtime_shadow_families.TRANSMISSION_WITNESSES`), y sin él la saturación no se mueve porque el enlace P2T-5
    está `UNSET` en el perfil comprometido. Se nombra en cada lectura.
    """
    committed = om.profile()
    if witness is None:
        return committed
    if witness not in fam.TRANSMISSION_WITNESSES:
        raise ArmRefused(f"los testigos del enlace son {sorted(fam.TRANSMISSION_WITNESSES)}, no {witness!r}")
    import dataclasses
    return dataclasses.replace(committed, respiratory_quotient=fam.TRANSMISSION_DECLARED_R,
                               **{fam.TRANSMISSION_FIELD: fam.TRANSMISSION_WITNESSES[witness]})


#: Lo que cada fila lleva. La disponibilidad central es la coordenada que los tres brazos mueven; el resto baja de ella.
READING = ("availability", "rr", "paco2", "spo2", "delivery", "consciousness", "hr")


def course(case_id: str, arm: str, *, witness: str | None = None, minutes: int = PROLONGED_MINUTES) -> dict:
    """Un brazo entero, minuto a minuto, por el runner del propio núcleo (`opioid_migration.course`)."""
    anchors = orf.anchors(case_id, "midpoint")
    prof = profile(witness)
    states, _ = om.course(writers(arm), anchors, prof, minutes=minutes)
    rows = [{name: float(om._row(state, anchors, prof)[name]) for name in READING} for state in states]
    for index, row in enumerate(rows):
        row["minute"] = index
    return {"case_id": case_id, "arm": arm, "witness": witness, "minutes": minutes,
            "meaning": ARM_MEANING[arm], "provenance": list(ARM_PROVENANCE[arm]),
            "beyond_the_room": BEYOND_THE_ROOM, "rows": rows}


def _first_difference(left: list, right: list, field: str, *, eps: float = 1e-9) -> int | None:
    for index, (a, b) in enumerate(zip(left, right)):
        if abs(float(a[field]) - float(b[field])) > eps:
            return index
    return None


def fade(case_id: str, *, witness: str | None = None, minutes: int = PROLONGED_MINUTES,
         tolerance: float = 0.01) -> dict:
    """El desvanecimiento de la reversión, MEDIDO CONTRA UN CONTROL, que es lo que `TD-302` decía que no se podía.

    Tres cosas, y cada una necesita los dos brazos de comparación:

    * **contra la reversión sostenida**: en qué minuto el brazo con resedación deja de parecerse a uno cuya reversión
      no se detuvo (debe ser el minuto en que el antagonista se detiene, y si no lo fuera habría que decirlo);
    * **contra el control sin tratar**: en qué minuto la disponibilidad del brazo con resedación vuelve a estar
      dentro de ``tolerance`` de la de un paciente al que nunca se trató, y si en algún minuto queda **por debajo**;
    * **el alcance**: hasta dónde llega cada brazo, y que ninguno de los tres se detiene por sí solo.
    """
    runs = {arm: course(case_id, arm, witness=witness, minutes=minutes)["rows"] for arm in ARMS}
    untreated, sustained, resedated = runs["untreated"], runs["sustained_reversal"], runs["resedation"]
    rejoins = next((index for index in range(om.RECURRENCE["deepening_from"], len(resedated))
                    if abs(resedated[index]["availability"] - untreated[index]["availability"]) <= tolerance), None)
    below = [index for index in range(len(resedated))
             if resedated[index]["availability"] < untreated[index]["availability"] - 1e-9]
    return {
        "case_id": case_id, "witness": witness, "minutes": minutes, "tolerance": tolerance,
        "separates_from_the_sustained_reversal_at": _first_difference(resedated, sustained, "availability"),
        "the_antagonist_stops_at": int(om.RECURRENCE["naloxone_to"]),
        "rejoins_the_untreated_control_within_tolerance_at": rejoins,
        "minutes_below_the_untreated_control": len(below),
        "first_minute_below_the_untreated_control": below[0] if below else None,
        "peak_availability_of_the_resedation_arm": max(row["availability"] for row in resedated),
        "final": {arm: rows[-1]["availability"] for arm, rows in runs.items()},
        "every_arm_reached_the_asked_minute": all(len(rows) == minutes + 1 for rows in runs.values()),
        "the_control_exists_in_the_core": len(untreated) == minutes + 1,
        "beyond_the_room": BEYOND_THE_ROOM,
    }


#: Las clases de orden con las que un residente podría pedir lo que la resedación necesita.
REVERSAL_ORDER_KINDS = ("naloxone", "naloxone_infusion")


def reachable_from_an_order() -> dict:
    """Si la resedación es **alcanzable desde una orden**, leído del adaptador registrado y no afirmado.

    La resedación necesita que la reversión **se detenga**. El mapeo certificado no lee la dosis ni la vía
    (`OpioidAdapter.NOT_READ`), construye **una** reversión con **una** tasa comprometida y declara la segunda dosis y
    la infusión como huecos. Así que el mecanismo es representable y **ninguna orden lo alcanza**: es un hueco de
    mapeo, no de fisiología, y la diferencia importa para lo que se decida después.
    """
    adapter = fam.ADAPTERS["opioid"]
    return {
        "adapter": adapter.version,
        "mapped": sorted(adapter.maps),
        "reversal_order_kinds": list(REVERSAL_ORDER_KINDS),
        "not_read_by_the_mapping": {kind: list(fields) for kind, fields in adapter.NOT_READ.items()},
        "declared_gaps": {kind: adapter.gaps_declared[kind] for kind in sorted(adapter.gaps_declared)},
        "an_order_that_stops_the_reversal": None,
        "says": ("the resedation is representable with certified core writers and NO order reaches it: the mapping "
                 "builds one reversal with one committed rate, does not read the dose or the route, and declares a "
                 "repeat dose and an infusion as gaps. It is a MAPPING gap, not a physiology gap"),
    }
