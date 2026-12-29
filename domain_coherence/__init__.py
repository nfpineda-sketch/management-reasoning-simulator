"""FD-P10-04: el INVARIANTE DE COHERENCIA DE LA FRECUENCIA CARDÍACA (`TD-673`), dimensionalmente coherente.

QUÉ PROBLEMA CIERRA. `TD-673`, medido en `docs/PHASE9_GI_DOMAIN_SEQUENCE.md` §1: los once invariantes publicados dan
0 violaciones sobre las veinte trayectorias de la etapa 3B, y la **cobertura** medida dominio por dominio dice que
**dos de los nueve no tienen ninguno**: la frecuencia cardíaca y el equilibrio ácido-base. Importa porque la
frecuencia cardíaca es **el dominio que el orden derivado pone a continuación del relleno**, y se transferiría sin
que ningún invariante midiera su coherencia con los demás observables, que es el paso 5 del itinerario. La
recomendación medida es escribir el invariante **antes** de conceder ese dominio. Esto es ese invariante.

POR QUÉ NO ESTÁ EN `development_trajectory.py`. Porque el digesto de ese módulo fija el conjunto de revisión sellado
de la etapa 3B, y añadirle un invariante reescribiría la procedencia de un registro sellado. Es la misma razón que
`C-D8` ya dio por escrito para `debt_follows_delivery`: «corregirlo en el sitio tocaría `development_trajectory.py`,
cuyo digesto fija el conjunto de revisión de la etapa 3B, e invalidaría la procedencia de un registro sellado», y la
alternativa que el propio contrato prevé es **componer** una capa al lado. Por eso los once se corren **tal como
están** (`development_trajectory.coherence`) y éstos se añaden, con la misma estructura `Check`/`Finding`, igual que
hizo `test_next_family_analysis.ADDED_CHECKS` para la familia del opioide.

LA LECCIÓN DE `C-D8`, APLICADA Y COMPROBADA. `C-D8` (`TD-371`) es el invariante heredado que **compara dos unidades
distintas**: `delivery_rel` está referida a la entrega de llegada y la demanda a la normal en reposo, y de ahí
salieron 10 violaciones que la física no cometió. Para que eso no se repita, cada comparación que estos invariantes
hacen está **declarada** en ``COMPARISONS``, con las dos cantidades y su unidad, y una prueba comprueba que **los dos
lados de cada comparación están en la misma unidad**. Una comparación sin declarar no se hace: la capa no tiene otra.

QUÉ NO HACE. No concede autoridad sobre la frecuencia cardíaca —eso sigue necesitando una concesión que la nombre, y
ninguna lo hace—, no elige ni calibra ningún parámetro, no escribe fisiología, no toca `clinical_core/`,
`development_trajectory.py`, el lector ni ningún registro sellado, y no cambia lo que ve el residente. No importa
nada del repositorio salvo `development_trajectory`, del que reutiliza `Check`, `Finding` y los nombres de las tres
clasificaciones: no los redefine.
"""
from __future__ import annotations

from types import MappingProxyType
from typing import Any, Mapping, Sequence

import development_trajectory as dt

MODULE_VERSION = "P10-04"

#: Se reutilizan, no se redefinen: una segunda definición de «violación» sería una segunda metodología.
VIOLATION, DIVERGENCE, LIMITATION = dt.VIOLATION, dt.DIVERGENCE, dt.LIMITATION
COMMON, DISEASE = dt.COMMON, dt.DISEASE
EPS = dt.EPS

#: Los ritmos en los que la frecuencia que se ve es la del nodo sinusal y por tanto la compone el impulso simpático.
#: Fuera de ellos la frecuencia es la del RITMO —conducción o escape— y el impulso no la gobierna: el invariante
#: dice eso en vez de contar una violación, que es la distinción que el punto D1 del mandato pide separar
#: («frecuencia observada, basal, compensación simpática, reserva cronotrópica, conducción y escape»).
SINUS_RHYTHMS = frozenset({"sinus", "sinus tachycardia", "sinus bradycardia"})

# == las comparaciones, DECLARADAS con su unidad (la lección de `C-D8`) ===========================================
#: Cada comparación que esta capa hace, con las dos cantidades y la unidad de cada lado. Una prueba comprueba que
#: los dos lados comparten unidad. `C-D8` existe porque una comparación no declarada tenía dos unidades.
COMPARISONS: tuple = (
    MappingProxyType({
        "id": "rate_against_rate",
        "left": "la frecuencia mostrada en el minuto k", "left_unit": "bpm",
        "right": "la frecuencia mostrada en el minuto k+1", "right_unit": "bpm",
        "why": "el movimiento de la frecuencia se mide contra la frecuencia, nunca contra un impulso"}),
    MappingProxyType({
        "id": "drive_against_drive",
        "left": "el impulso simpático en el minuto k", "left_unit": "sympathetic_drive",
        "right": "el impulso simpático en el minuto k+1", "right_unit": "sympathetic_drive",
        "why": "el movimiento del impulso se mide contra el impulso, en su propia unidad adimensional"}),
    MappingProxyType({
        "id": "increment_against_reserve",
        "left": "el incremento sobre la frecuencia intrínseca", "left_unit": "bpm",
        "right": "la reserva cronotrópica declarada (techo menos base sinusal)", "right_unit": "bpm",
        "why": "la saturación del incremento se mide en bpm contra una reserva en bpm, y por eso hace falta que "
               "alguien declare la reserva: esta capa no la calcula ni la inventa"}),
)
#: Las unidades que esta capa reconoce. Una comparación con una unidad fuera de aquí no se hace.
UNITS = ("bpm", "sympathetic_drive")

# -- los nombres de lo que falta, para que una laguna se declare y no se cuente como un invariante que pasó -------
RESERVE_NOT_DECLARED = "the_chronotropic_reserve_was_not_declared_so_the_saturation_could_not_be_checked"
INTRINSIC_NOT_DECLARED = "the_intrinsic_sinus_rate_was_not_declared_so_the_increment_could_not_be_computed"
RHYTHM_NOT_SINUS = "the_rate_of_a_non_sinus_rhythm_is_the_rhythms_and_not_the_drives"


def _rows(trajectory: Mapping) -> list:
    return dt._rows(trajectory)


def _rate(row: Mapping) -> float | None:
    value = dt._obs(row, "hr")
    return float(value) if isinstance(value, (int, float)) and not isinstance(value, bool) else None


def _drive(row: Mapping) -> float | None:
    value = ((row.get("state") or {}).get("aux") or {}).get("sympathetic_drive")
    return float(value) if isinstance(value, (int, float)) and not isinstance(value, bool) else None


def _is_sinus(row: Mapping) -> bool:
    rhythm = dt._obs(row, "rhythm")
    return isinstance(rhythm, str) and rhythm.strip().lower() in SINUS_RHYTHMS


def _declared(trajectory: Mapping, name: str) -> float | None:
    """Una cantidad que el LLAMANTE declara, leída de donde el núcleo ya la publica. Nunca se calcula aquí."""
    value = dict(trajectory.get("heart_rate_decomposition") or {}).get(name)
    return float(value) if isinstance(value, (int, float)) and not isinstance(value, bool) else None


# == los invariantes ==============================================================================================
def check_heart_rate_moves_only_with_its_own_drive(trajectory: Mapping) -> list:
    """La frecuencia se mueve cuando y sólo cuando se movió **su propio** impulso, y en su mismo sentido.

    Débil en lo clínico a propósito, como los once heredados: **no** exige que un paciente hipotenso esté taquicárdico
    ni prohíbe una frecuencia normal con una presión baja. Exige dos cosas y nada más:

    * que la frecuencia mostrada no se mueva en un minuto en que el impulso no se movió —una frecuencia que cambia
      sin que su mecanismo cambie viene de otro sitio—;
    * que, cuando el impulso sube, la frecuencia no baje, y al revés.

    Que el impulso se mueva y la frecuencia no es **legítimo**: es la reserva cronotrópica saturando el incremento, y
    eso lo mide el otro invariante. En un ritmo que no es sinusal la frecuencia es la del ritmo y el impulso no la
    gobierna: se declara y no se cuenta como violación.
    """
    found = []
    for before, after in dt._pairs(_rows(trajectory)):
        first, second = _rate(before), _rate(after)
        drive_before, drive_after = _drive(before), _drive(after)
        if None in (first, second, drive_before, drive_after):
            continue
        if not (_is_sinus(before) and _is_sinus(after)):
            found.append(dt.Finding("heart_rate_moves_only_with_its_own_drive", LIMITATION, int(after["minute"]),
                                    f"{RHYTHM_NOT_SINUS}: {dt._obs(before, 'rhythm')!r} -> "
                                    f"{dt._obs(after, 'rhythm')!r}"))
            continue
        rate_moved, drive_moved = abs(second - first) > EPS, abs(drive_after - drive_before) > EPS
        if rate_moved and not drive_moved:
            found.append(dt.Finding("heart_rate_moves_only_with_its_own_drive", VIOLATION, int(after["minute"]),
                                    f"the shown rate moved ({first:.3f} to {second:.3f} bpm) while the sympathetic "
                                    f"drive did not ({drive_before:.6f})"))
        elif rate_moved and drive_moved and (second - first) * (drive_after - drive_before) < 0:
            found.append(dt.Finding("heart_rate_moves_only_with_its_own_drive", VIOLATION, int(after["minute"]),
                                    f"the shown rate and its drive moved in opposite directions: "
                                    f"{first:.3f} to {second:.3f} bpm against {drive_before:.6f} to "
                                    f"{drive_after:.6f}"))
    return found[:1]


def check_heart_rate_increment_stays_within_the_chronotropic_reserve(trajectory: Mapping) -> list:
    """El incremento sobre la frecuencia intrínseca nunca supera la reserva cronotrópica del propio paciente.

    Los dos lados están en **bpm** (``increment_against_reserve``): el incremento es ``frecuencia mostrada −
    frecuencia intrínseca`` y la reserva es ``techo − base sinusal``, las dos del propio núcleo. Esta capa **no
    calcula ninguna de las dos**: las lee de la descomposición que el núcleo publica y que el llamante declara
    (``clinical_core.derived.heart_rate_decomposition``). Si no están declaradas, el invariante **no pasa en
    silencio**: declara la laguna con su nombre, porque un invariante que no pudo leer sus entradas no protegió nada.
    """
    found, rows = [], _rows(trajectory)
    if not rows:
        return found
    intrinsic = _declared(trajectory, "intrinsic_sinus_rate")
    reserve = _declared(trajectory, "chronotropic_reserve_bpm")
    if intrinsic is None:
        found.append(dt.Finding("heart_rate_increment_stays_within_the_chronotropic_reserve", LIMITATION, None,
                                INTRINSIC_NOT_DECLARED))
    if reserve is None:
        found.append(dt.Finding("heart_rate_increment_stays_within_the_chronotropic_reserve", LIMITATION, None,
                                RESERVE_NOT_DECLARED))
    if intrinsic is None or reserve is None:
        return found
    for row in rows:
        rate = _rate(row)
        if rate is None or not _is_sinus(row):
            continue
        increment = rate - intrinsic
        if increment > reserve + EPS:
            found.append(dt.Finding("heart_rate_increment_stays_within_the_chronotropic_reserve", VIOLATION,
                                    int(row["minute"]),
                                    f"the increment over the intrinsic sinus rate is {increment:.3f} bpm and the "
                                    f"declared chronotropic reserve is {reserve:.3f} bpm"))
            break
    return found


ADDED_CHECKS: tuple = (
    dt.Check("heart_rate_moves_only_with_its_own_drive",
             "the shown rate answers its own sympathetic drive, never another minute's reading",
             check_heart_rate_moves_only_with_its_own_drive, COMMON),
    dt.Check("heart_rate_increment_stays_within_the_chronotropic_reserve",
             "the increment over the intrinsic sinus rate, in bpm, never exceeds the reserve, in bpm",
             check_heart_rate_increment_stays_within_the_chronotropic_reserve, COMMON),
)
ADDED_CHECK_NAMES: tuple = tuple(check.name for check in ADDED_CHECKS)


def coherence(trajectory: Mapping) -> dict:
    """Los once heredados **sin tocarlos** más los dos de esta capa, con los suyos nombrados aparte."""
    inherited = dt.coherence(trajectory)
    findings, unreadable = [], []
    for check in ADDED_CHECKS:
        try:
            findings.extend(check.run(trajectory))
        except Exception as error:
            findings.append(dt.Finding(check.name, LIMITATION, None,
                                       f"the check could not run ({type(error).__name__})"))
            unreadable.append(check.name)
    rows = [item.to_dict() for item in findings]
    violations = [item for item in rows if item["kind"] == VIOLATION]
    return {
        "layer_version": MODULE_VERSION,
        "inherited": dict(inherited),
        "added_checks": [{"name": check.name, "protects": check.protects, "mechanism": check.mechanism}
                         for check in ADDED_CHECKS],
        "added_findings": rows,
        "added_violations": len(violations),
        "added_limitations": len([item for item in rows if item["kind"] == LIMITATION]),
        "added_checks_that_could_not_run": list(unreadable),
        "coherent": bool(inherited.get("coherent")) and not violations and not unreadable,
    }


def comparison_problems() -> list:
    """Que cada comparación declarada tiene los dos lados en la MISMA unidad, y que la unidad es una de las dos.

    Es la comprobación que `C-D8` habría hecho fallar: `delivery_rel` contra una demanda en otra referencia.
    """
    problems = []
    for item in COMPARISONS:
        row = dict(item)
        if row["left_unit"] != row["right_unit"]:
            problems.append(f"{row['id']}: {row['left_unit']!r} contra {row['right_unit']!r}")
        if row["left_unit"] not in UNITS:
            problems.append(f"{row['id']}: la unidad {row['left_unit']!r} no está declarada en UNITS")
    return problems


#: La cobertura que esta capa cierra y la que sigue abierta. `TD-673` nombra DOS dominios sin invariante.
COVERAGE: Mapping[str, Any] = MappingProxyType({
    "closed_here": ("frecuencia cardíaca",),
    "still_without_any_invariant": ("respiración y equilibrio ácido-base",),
    "why_the_second_is_not_closed_here": (
        "no hay nada que proteger todavía: `TD-671` midió que el equilibrio ácido-base de esta familia no existe en "
        "ninguno de los dos motores —el heredado devuelve el gas que el caso declara, idéntico en 117 lecturas, y "
        "el núcleo se niega porque el perfil declara `acid_base_active = False`—. Un invariante sobre una cantidad "
        "que nadie calcula daría 0 violaciones por vacuidad y contaría como cobertura."),
})


def what_this_layer_does_not_do() -> tuple:
    return ("no concede autoridad sobre la frecuencia cardíaca: ninguna concesión registrada la nombra",
            "no toca `development_trajectory.py`: los once invariantes se corren tal como están",
            "no calcula la frecuencia intrínseca ni la reserva: las lee declaradas, y si no están lo dice",
            "no elige ni calibra ningún parámetro y no escribe fisiología",
            "no exige una presentación clínica: no lee ningún umbral de presión ni de frecuencia",
            "no cierra la cobertura del ácido-base, y dice por qué no")
