"""La PaCO2 y el pH, publicados entre los observables de la capa — sin tocar el núcleo.

*[2026-12-29, punto 4 del mandato nocturno (`TD-605`): «Autorizo publicar experimentalmente la PaCO₂ entre los
observables derivados del núcleo, resolviendo TD-605. Comprueba su relación con la ventilación, la eficiencia
mecánica, el intercambio gaseoso y las intervenciones respiratorias. (…) **El objetivo es representar pacientes
respiratorios completos, no simplemente modificar su frecuencia respiratoria o saturación.**»]*

DECISIÓN DE ARQUITECTURA, Y POR QUÉ ESTO NO ABRE NINGUNA ENMIENDA. Medido antes de escribir una línea: el núcleo
**ya calcula** la PaCO2 y el pH. `clinical_core.derived.respiration(state, anchors, profile)` devuelve una
estructura `Respiration` con **diez** cantidades (`intrinsic_rr`, `acid_burden`, `bicarbonate`, `drive`,
`respiratory_rate`, `efficiency`, `ventilation`, `resting_paco2`, `paco2`, `ph`). Lo único que pasaba es que la
vista `Derived` —la que una pantalla leería— **no las lleva**.

Así que publicar la PaCO2 no es física nueva ni un parámetro nuevo: es **exponer en la capa lo que el núcleo ya
calcula**. Por eso esta capa vive **fuera** de `clinical_core/`, no edita ni una línea suya, no abre la Enmienda 8
del linaje, **no altera el candidato que está en certificación** y no mueve ningún digesto. Es el mismo veredicto
de gobernanza A con el que se construyó el historial de tasa de norepinefrina en la capa.

LO QUE LA MEDICIÓN ENCONTRÓ, Y ES EL FONDO DEL 0/11 DEL ASMA:

* **el deterioro del asma es hipercápnico, no hipoxémico.** En 60 minutos la PaCO2 de `asthma_49m` sube de 95,62 a
  **105,69** mmHg y el pH cae de 7,026 a **6,983**, mientras la **SpO2 no se mueve ni una décima** (89,0 constante);
  en `asthma_24f`, PaCO2 48,69 → 59,47 y pH 7,253 → 7,192, con la SpO2 clavada en 90,0. Lo único que la aplicación
  muestra es precisamente lo único que no cambia;
* **la compensación ventilatoria existe, y se agota.** En `asthma_24f` la ventilación efectiva arranca **por
  encima** de la eficiencia mecánica (0,8215 contra 0,6072) porque la taquipnea compensa, y esa ventaja se consume
  sola: 0,8215 → 0,6726, con la frecuencia respiratoria **bajando** de 21,65 a 19,59 mientras el pH cae. Es el
  patrón del asma que progresa al fracaso ventilatorio: el paciente se cansa, su frecuencia baja y su CO2 sube;
* **en el caso severo ya no queda compensación**: ventilación y eficiencia son **el mismo número** en los cinco
  minutos medidos, con la frecuencia pegada a la intrínseca (16,00) desde el minuto 0.

Esta capa **sólo lee**. No declara ninguna ganancia, no elige ninguna magnitud y no cambia lo que ve el residente.
"""

from __future__ import annotations

from types import MappingProxyType
from typing import Any, Mapping, Sequence

VERSION = "PHASE7-RESPIRATORY-VIEW-1"

#: Las diez cantidades que el núcleo ya calcula y esta capa publica, en el orden de `Respiration`.
PUBLISHED = ("intrinsic_rr", "acid_burden", "bicarbonate", "drive", "respiratory_rate", "efficiency",
             "ventilation", "resting_paco2", "paco2", "ph")

#: Las dos que `TD-605` nombra y que ninguna vista publicaba.
THE_TWO_THAT_WERE_MISSING = ("paco2", "ph")

#: Esta capa no edita el núcleo: lo lee. Es la razón por la que no abre una enmienda.
GOVERNANCE = ("el núcleo ya calcula la PaCO2 y el pH en `clinical_core.derived.respiration`; esta capa los expone "
              "y no añade física, de modo que no edita `clinical_core/`, no abre la Enmienda 8 del linaje y no "
              "altera el candidato en certificación. Tampoco lo IMPORTA: la guarda de aislamiento rechazó la "
              "primera versión, que sí lo hacía, y la dependencia se invirtió en vez de añadir una excepción")

NOT_AUTHORITY = ("publicar un observable en la capa no es concederle autoridad: ninguna pantalla lo lee todavía y "
                 "`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`")


def respiratory_view(respiration: Any) -> dict:
    """Las diez cantidades respiratorias, como un diccionario publicado.

    **Recibe** la estructura `Respiration` ya calculada; **no importa el núcleo**. La guarda de aislamiento
    (`test_shadow_core_isolation.py`) rechazó la primera versión de este módulo, que sí lo importaba, y la
    respuesta correcta no era añadirlo a una lista de excepciones sino **invertir la dependencia**: quien ya tiene
    permiso para alcanzar el núcleo —la capa de sombra, o el código de prueba— construye la estructura y se la
    pasa. Así la vista es pura y no recalcula nada.
    """
    view = {name: getattr(respiration, name) for name in PUBLISHED}
    view["source"] = "clinical_core.derived.respiration (recibido, no importado)"
    view["version"] = VERSION
    return view


def ventilatory_compensation(view: Mapping) -> dict:
    """La relación entre la ventilación efectiva y la eficiencia mecánica, que es la compensación.

    `ventilation > efficiency` significa que la taquipnea está compensando la mecánica; iguales, que no queda
    compensación que dar. **Ninguna magnitud se elige aquí: la resta sale de lo que el núcleo ya calculó.**
    """
    ventilation = float(view["ventilation"])
    efficiency = float(view["efficiency"])
    margin = ventilation - efficiency
    return {"ventilation": round(ventilation, 4), "efficiency": round(efficiency, 4),
            "compensation_margin": round(margin, 4),
            "is_compensating": margin > 1e-9,
            "meaning": ("la taquipnea compensa la mecánica" if margin > 1e-9 else
                        "no queda compensación ventilatoria: la frecuencia está en la intrínseca")}


def gas_exchange_course(respirations: Mapping) -> tuple:
    """El curso de la PaCO2, el pH y la compensación: recibe `{minuto: Respiration}`, ya calculado."""
    rows = []
    for minute in sorted(respirations):
        view = respiratory_view(respirations[minute])
        compensation = ventilatory_compensation(view)
        rows.append({"minute": minute,
                     "paco2": None if view["paco2"] is None else round(float(view["paco2"]), 2),
                     "ph": None if view["ph"] is None else round(float(view["ph"]), 3),
                     "respiratory_rate": round(float(view["respiratory_rate"]), 2),
                     "efficiency": compensation["efficiency"],
                     "ventilation": compensation["ventilation"],
                     "compensation_margin": compensation["compensation_margin"]})
    return tuple(rows)


def exhaustion(course: Sequence) -> dict:
    """Si el agotamiento progresa: la eficiencia cae y la PaCO2 sube, de forma monótona.

    **No es una constante de tiempo nueva**: es la lectura del curso que el núcleo ya produce.
    """
    if len(course) < 2:
        return {"measured": False, "why": "hacen falta al menos dos minutos"}
    efficiencies = [row["efficiency"] for row in course]
    paco2s = [row["paco2"] for row in course]
    # *[2026-12-29]* Defecto cerrado: esta función pedía `compensation_margin` a las filas, pero `respiratory_view`
    # no publica esa clave —la produce `ventilatory_compensation`—, así que `exhaustion` **reventaba con un
    # `KeyError` la primera vez que se la corría sobre un curso real**: se publicó sin ejercitarse. La reparación va
    # aquí y no en quien llama, porque dejar que el llamador componga convertiría la función en una trampa: su
    # propio docstring promete leer el margen. Una fila que ya lo traiga se respeta tal cual.
    margins = [float(row["compensation_margin"]) if "compensation_margin" in row
               else ventilatory_compensation(row)["compensation_margin"] for row in course]
    falls = all(b <= a for a, b in zip(efficiencies, efficiencies[1:]))
    rises = all(b >= a for a, b in zip(paco2s, paco2s[1:])) if None not in paco2s else None
    return {"measured": True,
            "efficiency_falls_monotonically": falls,
            "paco2_rises_monotonically": rises,
            "efficiency_span": (efficiencies[0], efficiencies[-1]),
            "paco2_span": (paco2s[0], paco2s[-1]),
            "compensation_is_consumed": margins[0] > margins[-1] + 1e-9,
            "compensation_span": (margins[0], margins[-1]),
            "no_new_time_constant": True}


def what_this_does_not_do() -> tuple:
    return ("no edita `clinical_core/`: lee lo que el núcleo ya calcula",
            "no abre ninguna enmienda del linaje ni altera el candidato en certificación",
            "no declara ninguna ganancia ni elige ninguna magnitud",
            "no concede autoridad: ninguna pantalla lee todavía la PaCO2",
            "no cambia lo que ve el residente, ni la puntuación, ni el Management Trace")
