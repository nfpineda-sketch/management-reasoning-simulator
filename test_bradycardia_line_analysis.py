"""La línea experimental de bradicardia: qué hay y qué falta, medido. Capa de análisis, **sólo lectura**.

Abre el punto 4 del mandato del 2026-12-28 —«la línea experimental de bradicardia, incluyendo el canal del potasio,
la conducción, los estados del ritmo y la reserva cronotrópica bajo efectos farmacológicos»— midiendo el punto de
partida antes de proponer nada. No escribe fisiología, no declara ninguna familia y no toca `clinical_core/`.
Prefijo `test_` para quedar fuera del censo de módulos raíz.

LAS CUATRO PIEZAS QUE PIDE EL MANDATO
-------------------------------------
| pieza                      | ¿existe en el núcleo? | estado medido                                          |
|----------------------------|-----------------------|--------------------------------------------------------|
| estados del ritmo          | **sí, el vocabulario**| 11 códigos, `COMPLETE_AV_BLOCK` y `PACED` entre ellos;   |
|                            |                       | **nada los conduce**: las seis familias migradas llegan  |
|                            |                       | en `SINUS` y el único escritor de ritmo es el colapso    |
| canal del potasio          | **no, sólo el dato**  | `anchors.k` se transporta a las capas de llegada, al     |
|                            |                       | estado y a la tabla de comparación, y **ningún           |
|                            |                       | mecanismo lo lee**: medido de 2,0 a 9,0 mmol/L, la       |
|                            |                       | trayectoria es idéntica                                  |
| conducción                 | **no existe**         | cero apariciones en `clinical_core/`                     |
| reserva cronotrópica       | **sí, Enmienda 4**    | `chronotropic_reserve_bpm`, `None` por omisión           |

De ahí la lectura: la bradicardia **no necesita un motor propio**. Necesita que dos mecanismos comunes que hoy no
existen —la conducción y el potasio como canal, no como cifra— entren al núcleo, y que el vocabulario de ritmo que ya
está escrito tenga por fin quién lo conduzca. Es exactamente lo que el mandato pide: «Si una familia necesita una
capacidad ausente, incorpórala como mecanismo común candidato».

**Nada de esto se implementa aquí.** Este módulo mide el punto de partida; incorporar la conducción o el canal del
potasio al núcleo abre una Enmienda, que es decisión clínica y de gobernanza.
"""
from __future__ import annotations

import dataclasses

RITMO = "estados_del_ritmo"
POTASIO = "canal_del_potasio"
CONDUCCION = "conduccion"
CRONOTROPICA = "reserva_cronotropica"

#: Qué hay, medido. `vocabulario` significa que los nombres existen pero nada los conduce.
PUNTO_DE_PARTIDA = {
    RITMO: {"existe": "vocabulario", "lo_conduce": "solo_el_colapso", "exige_enmienda": False},
    POTASIO: {"existe": "solo_el_dato", "lo_conduce": None, "exige_enmienda": True},
    CONDUCCION: {"existe": False, "lo_conduce": None, "exige_enmienda": True},
    CRONOTROPICA: {"existe": "enmienda_4", "lo_conduce": "chronotropic_reserve_bpm", "exige_enmienda": False},
}

#: El barrido de potasio con el que se mide que no hay canal: de hipokalemia grave a hiperkalemia letal.
BARRIDO_DE_POTASIO = (2.0, 4.0, 6.5, 7.5, 9.0)

#: Estado de la línea. Abierta y medida; sin fisiología propuesta ni familia declarada.
ESTADO = "LINE_OPENED_STARTING_POINT_MEASURED_NO_MECHANISM_PROPOSED"


def codigos_de_ritmo():
    """Los códigos que el núcleo ya tiene, y cuáles de ellos son de bradicardia."""
    from clinical_core.state import RhythmCode
    todos = tuple(c.value for c in RhythmCode)
    return {"todos": todos, "de_bradicardia": tuple(c for c in todos if c in ("complete_av_block", "paced"))}


def ritmo_de_llegada_de_las_familias():
    """Con qué ritmo llega cada caso de las familias cuya fisiología está dentro del núcleo."""
    import test_physiology_decisions_analysis as pd
    import test_mechanism_matrix_analysis as mm
    return {case: mm._open(fam, case).anchors.rhythm.code.value for fam, case in pd._runs()}


def reserva_cronotropica_de_las_familias():
    """En cuántos casos migrados está declarada la reserva de la Enmienda 4."""
    import test_physiology_decisions_analysis as pd
    import test_mechanism_matrix_analysis as mm
    return {case: getattr(mm._open(fam, case).anchors, "chronotropic_reserve_bpm", None)
            for fam, case in pd._runs()}


def _huella(runner, k: float, minutos: int = 120):
    """La trayectoria con un potasio declarado, reducida a sus canales y su ritmo."""
    from clinical_core import integration as ig
    anchors = dataclasses.replace(runner.anchors, k=k)
    t = ig.run(anchors, runner.contributors(), minutos, runner.profile)
    return tuple((round(s.V, 9), round(s.T, 9), round(s.P, 9), round(s.D, 9),
                  s.R.rate_bpm, s.R.code.value, s.R.output_factor) for s in t.states)


def el_potasio_mueve_algo(runner, minutos: int = 120):
    """Mide si cambiar el potasio cambia la trayectoria. Devuelve, por valor, si coincide con el de referencia.

    Es la prueba de que el potasio no es un canal: no se concluye de un `grep`, se concluye de que la fisiología no
    se entera. Si algún día se entera, esta función lo dirá sola.
    """
    base = _huella(runner, 4.0, minutos)
    return {k: _huella(runner, k, minutos) == base for k in BARRIDO_DE_POTASIO}


def el_codigo_de_ritmo_cambia_alguna_vez(runner, minutos: int = 240):
    """Mide si el **código** del ritmo cambia durante la corrida, no si se construye un `RhythmState`.

    Varios módulos del núcleo construyen uno cada minuto para llevar la frecuencia adelante; eso no es conducir el
    ritmo. Lo que importa es si el código llega a ser otro, y en las familias migradas no lo es: el único camino que
    lo cambia es el terminal del colapso, que está apagado.
    """
    from clinical_core import integration as ig
    from clinical_core.state import UnresolvedBoundary
    for h in (minutos, 120):
        try:
            t = ig.run(runner.anchors, runner.contributors(), h, runner.profile)
            break
        except UnresolvedBoundary:
            continue
    else:
        return None
    codigos = {s.R.code.value for s in t.states}
    return {"codigos_vistos": tuple(sorted(codigos)), "cambia": len(codigos) > 1}


def conduccion_en_el_nucleo():
    """Cuántas veces aparece la conducción en el núcleo. Es cero, y por eso la bradicardia no tiene dónde entrar."""
    import pathlib
    total = 0
    for f in sorted(pathlib.Path("clinical_core").glob("*.py")):
        total += f.read_text(encoding="utf-8").lower().count("conduction")
    return total
