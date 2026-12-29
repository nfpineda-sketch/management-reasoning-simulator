"""Condición 4 del punto 5: **mostrar la procedencia de los observables**, campo por campo.

EL DENOMINADOR ES LO QUE EL RESIDENTE VE. Los mismos **17 campos** que `docs/PHASE9_GI_DOMAIN_SEQUENCE.md` §3
contó —once del panel de constantes, uno del examen y cinco del laboratorio—, no las cantidades que el núcleo
calcula: contar sobre el núcleo daría un porcentaje más alto y mediría otra cosa.

TRES CLASES DE PROCEDENCIA, Y LA TERCERA ES LA HONESTA:

  * `COMMON_CORE_SHADOW` -- el núcleo produce **esta misma cantidad**; el puente de nombres viaja declarado.
  * `CORE_PRODUCES_ANOTHER_QUANTITY` -- el núcleo produce algo **emparentado pero distinto** de lo que el
    residente lee. Hoy hay exactamente uno: el estado de consciencia, que el núcleo publica como un **nivel entero**
    (`consciousness_level`, 0 a 3) y que la sala muestra como una **palabra** (`mental_status`). El laboratorio
    enseña el nivel y **no inventa la palabra**: qué palabra corresponde a qué nivel es la decisión docente `C-D4`,
    que sigue abierta, y el repositorio no la declara.
  * `NOT_PRODUCED_BY_THE_CORE` -- el núcleo no produce nada para este campo. **No se rellena en silencio con el
    valor heredado**: la celda dice que el núcleo no lo produce, que es la información que le falta a quien revisa.

POR QUÉ NO SON LOS MISMOS OCHO DEL TECHO PUBLICADO. El techo de la **transferencia** es 8 de 17 (presión,
frecuencia cardíaca, relleno con sus dos etiquetas, perfusión del examen y consciencia) porque una autoridad sólo
sabe escribir en `state["observable"]` y el laboratorio del laboratorio no está ahí. El laboratorio **no escribe
nada**: lee el valor del núcleo y lo muestra. Por eso entran el **lactato** y la **frecuencia respiratoria**, que
la transferencia no puede llevar, y salen las **dos etiquetas** del relleno, la **perfusión del examen** y la
**palabra** de la consciencia, que el núcleo no deriva. Las dos cuentas dan ocho y **no son el mismo ocho**.

EL REDONDEO ES COPIADO Y SE DICE. Entero para presión, frecuencia cardíaca y frecuencia respiratoria; un decimal
para el relleno, el lactato y la hemoglobina; dos para el pH. Viene del motor heredado y de su laboratorio
(`family_engine::_surface`, `family_engine::_diagnostic`), igual que lo copió `docs/PHASE9_GI_DOMAIN_SEQUENCE.md`.
No es una magnitud del núcleo, no se eligió aquí y no está validada clínicamente. Se copia para una sola cosa:
poder preguntar por el número que el residente vería, en lugar del número interno, que es la pregunta equivocada.
"""
from __future__ import annotations

from typing import Any, Mapping

#: El nombre del motor que las vistas publicadas ya usan para el núcleo común en sombra. **No se escribe aquí**: se
#: lee de las dos vistas, para que un cambio de nombre en ellas no deje a este paquete afirmando otra cosa. Las dos
#: declaran el mismo nombre, y una prueba lo exige.
def _engine_name() -> str:
    import perfusion_view
    import physiology_view
    if physiology_view.COMMON_CORE_SHADOW != perfusion_view.COMMON_CORE_SHADOW:
        raise RuntimeError("the two published views disagree about the common core's engine name")
    return str(physiology_view.COMMON_CORE_SHADOW)

#: Las tres clases de procedencia de una celda.
FROM_THE_CORE = "COMMON_CORE_SHADOW"
ANOTHER_QUANTITY = "CORE_PRODUCES_ANOTHER_QUANTITY"
NOT_PRODUCED = "NOT_PRODUCED_BY_THE_CORE"

#: El redondeo, copiado. `None` = no se redondea (una palabra, una etiqueta).
ROUNDING = {"sbp": 0, "dbp": 0, "map": 0, "hr": 0, "respiratory_rate": 0, "spo2": 0,
            "crt": 1, "lactate_mmol_l": 1, "hemoglobin_g_dl": 1, "ph": 2,
            "pco2_mm_hg": 0, "bicarbonate_mmol_l": 1}
ROUNDING_PROVENANCE = ("family_engine::_surface and family_engine::_diagnostic: the legacy engine's own rounding, "
                       "copied so the question is about the number a resident would read. Not a core magnitude, "
                       "not chosen here, not clinically validated.")


class Field:
    """Un campo que el residente ve: dónde vive en la sala, qué publica el núcleo para él, y de qué grupo es."""

    __slots__ = ("key", "label", "units", "group", "core", "provenance", "why")

    def __init__(self, key: str, label: str, units: str, group: str, core: str | None, provenance: str, why: str):
        self.key, self.label, self.units, self.group = key, label, units, group
        self.core, self.provenance, self.why = core, provenance, why

    def to_dict(self) -> dict:
        return {"key": self.key, "label": self.label, "units": self.units, "group": self.group,
                "core_key": self.core, "provenance": self.provenance, "why": self.why}


PANEL, EXAM, LAB = "vitals_panel", "examination", "laboratory"

#: Los 17 campos. El orden es el de la cuenta publicada: panel, examen, laboratorio.
FIELDS = (
    Field("sbp", "Systolic pressure", "mmHg", PANEL, "sbp", FROM_THE_CORE,
          "arterial pressure from the pump's output and the vascular tone"),
    Field("dbp", "Diastolic pressure", "mmHg", PANEL, "dbp", FROM_THE_CORE,
          "arterial pressure from the pump's output and the vascular tone"),
    Field("map", "Mean arterial pressure", "mmHg", PANEL, "map", FROM_THE_CORE,
          "derived from the systolic and the diastolic"),
    Field("hr", "Heart rate", "/min", PANEL, "monitor_rate_bpm", FROM_THE_CORE,
          "the rhythm's rate with the sympathetic composition"),
    Field("spo2", "Oxygen saturation", "%", PANEL, "spo2", FROM_THE_CORE,
          "gas exchange from the lung water, with the inspired fraction"),
    Field("respiratory_support", "Respiratory support", "label", PANEL, None, NOT_PRODUCED,
          "no domain of the nine claims it: the core publishes no support label"),
    Field("respiratory_rate", "Respiratory rate", "/min", PANEL, "respiratory_rate", FROM_THE_CORE,
          "the composed respiratory drive times the central availability"),
    Field("work_of_breathing", "Work of breathing", "label", PANEL, None, NOT_PRODUCED,
          "the core publishes no work-of-breathing label for this family"),
    Field("crt", "Capillary refill", "s", PANEL, "crt_s", FROM_THE_CORE,
          "the arrival refill plus the output deficit: a perfusion mechanism, never a pressure threshold"),
    Field("extremities", "Extremities", "label", PANEL, None, NOT_PRODUCED,
          "a label the legacy engine DERIVES from its own refill; the core publishes the number, not the label"),
    Field("mental_status", "Mental status", "word", PANEL, "consciousness_level", ANOTHER_QUANTITY,
          "the core publishes an integer level 0-3; which word belongs to which level is the open faculty "
          "decision C-D4 and this lab does not invent it"),
    Field("peripheral_perfusion", "Peripheral perfusion", "label", EXAM, None, NOT_PRODUCED,
          "the same: a label the legacy engine derives from its own refill"),
    Field("hemoglobin_g_dl", "Haemoglobin", "g/dL", LAB, None, NOT_PRODUCED,
          "the core computes it as a STATE channel (state.hb), which the declared crossing does not publish per "
          "minute: the lab reads the core's derived observables, and the haemoglobin is not one of them"),
    Field("lactate_mmol_l", "Lactate", "mmol/L", LAB, "lactate", FROM_THE_CORE,
          "the oxygen debt and its clearance"),
    Field("ph", "pH", "", LAB, None, NOT_PRODUCED,
          "the core REFUSES the acid-base physiology of this family (the profile declares acid_base_active False) "
          "and the legacy engine returns the gas the case declares, unchanged: GI-D3, open"),
    Field("pco2_mm_hg", "PaCO2", "mmHg", LAB, None, NOT_PRODUCED, "the same refusal: GI-D3, open"),
    Field("bicarbonate_mmol_l", "Bicarbonate", "mmol/L", LAB, None, NOT_PRODUCED, "the same refusal: GI-D3, open"),
)
FIELD_KEYS = tuple(field.key for field in FIELDS)
BY_KEY = {field.key: field for field in FIELDS}
#: Lo que el laboratorio sostiene con el núcleo, como la MISMA cantidad.
SUSTAINED = tuple(field.key for field in FIELDS if field.provenance == FROM_THE_CORE)


def _round(key: str, value: Any) -> Any:
    digits = ROUNDING.get(key)
    if digits is None or value is None or isinstance(value, bool) or not isinstance(value, (int, float)):
        return value
    return int(round(value)) if digits == 0 else round(float(value), digits)


def _carry(key: str, value: Any, reader: str) -> Any:
    """El valor con su motor DENTRO, por los portadores que ya existen. Lo que no es un número se devuelve tal cual.

    Se usa `perfusion_view.carry` para el relleno capilar y `physiology_view.carry` para todo lo demás: son los dos
    portadores publicados de este repositorio y ninguno de los dos importa nada del núcleo ni de la capa.
    """
    if value is None or isinstance(value, bool) or not isinstance(value, (int, float)):
        return value
    if key == "crt":
        import perfusion_view
        return perfusion_view.carry(value, engine=perfusion_view.COMMON_CORE_SHADOW, field=key, reader=reader)
    import physiology_view
    return physiology_view.carry(value, engine=physiology_view.COMMON_CORE_SHADOW, field=key, reader=reader)


def panel(derived: Mapping | None, *, reader: str = "candidate_lab::bedside") -> dict:
    """Los 17 campos para un minuto del núcleo, cada uno con su procedencia. Nunca lanza.

    `derived` es el diccionario que el núcleo publicó para ese minuto (`ShadowMinute.derived`). Un campo que el
    núcleo no produce sale con `value = None` y su clase de procedencia: **nunca** con el valor heredado.
    """
    values = dict(derived or {})
    engine = _engine_name()
    cells = []
    for field in FIELDS:
        raw = None if field.core is None else values.get(field.core)
        shown = _round(field.key, raw)
        cells.append({
            "key": field.key, "label": field.label, "units": field.units, "group": field.group,
            "provenance": field.provenance, "core_key": field.core, "why": field.why,
            "value": _carry(field.key, shown, reader) if field.provenance == FROM_THE_CORE else shown,
            "raw": raw,
            "engine": engine if field.provenance == FROM_THE_CORE else None,
        })
    return {"record_type": "CANDIDATE_PHYSIOLOGY_LAB_BEDSIDE", "reader": reader,
            "minute": values.get("minute"), "cells": cells,
            "rounding": dict(ROUNDING), "rounding_provenance": ROUNDING_PROVENANCE,
            "sustained_by_the_core": list(SUSTAINED), "fields": len(FIELDS),
            "fraction": f"{len(SUSTAINED)} / {len(FIELDS)}"}


def coverage() -> dict:
    """La cuenta, sin optimizarla: cuántos de los 17 campos sostiene el núcleo y cuáles **no**, uno por uno."""
    by_class: dict = {}
    for field in FIELDS:
        by_class.setdefault(field.provenance, []).append(field.key)
    return {
        "record_type": "CANDIDATE_PHYSIOLOGY_LAB_COVERAGE",
        "fields": len(FIELDS),
        "sustained": len(SUSTAINED),
        "fraction": f"{len(SUSTAINED)} / {len(FIELDS)}",
        "by_class": {name: sorted(keys) for name, keys in by_class.items()},
        "not_the_same_eight": ("the transfer order's ceiling is also 8 of 17 and it is NOT the same eight: it "
                               "carries the two refill labels, the examination's perfusion and the consciousness "
                               "word, which need a write site; the lab carries the lactate and the respiratory "
                               "rate, which have none. See docs/PHASE9_GI_DOMAIN_SEQUENCE.md section 3."),
    }


def presentation_problems(cells: Any) -> list:
    """Por qué este panel no se puede enseñar. Vacío = se puede. Cada motivo basta por sí solo.

    Es la compuerta del lado de la PRESENTACIÓN: impide que una celda enseñe un número sin decir de qué motor
    viene, y que una celda que el núcleo no produce se rellene con el valor heredado.
    """
    problems: list = []
    if not isinstance(cells, (list, tuple)):
        return ["the panel is not a list of cells"]
    keys = [str((cell or {}).get("key")) for cell in cells]
    if keys != list(FIELD_KEYS):
        problems.append(f"the panel does not draw the 17 declared fields in order: {keys}")
    for cell in cells:
        if not isinstance(cell, dict):
            problems.append("a cell is not a record")
            continue
        key, provenance, value = str(cell.get("key")), str(cell.get("provenance")), cell.get("value")
        if provenance == FROM_THE_CORE and isinstance(value, (int, float)) and not isinstance(value, bool):
            engine = getattr(value, "engine", None)
            if engine != _engine_name():
                problems.append(f"{key}: a value the core produced is shown without the core inside it")
        if provenance == NOT_PRODUCED and value is not None:
            problems.append(f"{key}: the core produces nothing for this field and the cell carries a value")
        if provenance == ANOTHER_QUANTITY and cell.get("core_key") is None:
            problems.append(f"{key}: the related quantity the core produces is not named")
    return problems
