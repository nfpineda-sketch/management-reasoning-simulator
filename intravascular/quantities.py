"""Las OCHO cantidades del balance intravascular efectivo, separadas de verdad (mandato del 2026-12-29, punto 4).

QUÉ APRUEBA EL ENCARGO, literal: «La respuesta del paciente debe depender del **estado fisiológico y del balance
intravascular efectivo**, no simplemente de que se haya registrado una orden. Separa: déficit de volumen previo ·
pérdida activa · volumen administrado · **volumen efectivamente retenido** · relleno transcapilar · capacidad de
transporte de oxígeno · perfusión resultante · control de la fuente.»

QUÉ HACE ESTE MÓDULO, Y QUÉ NO. Declara las ocho y las **lee** de lo que el núcleo común YA calcula. No añade
fisiología, no elige ninguna magnitud y no escribe nada. La regla del mandato es explícita: no se abre una enmienda
para lo que se resuelva integrando cantidades ya representadas, así que lo primero es el **inventario** —qué existe
hoy en el núcleo, qué sólo en el heredado y qué no existe— y sólo se declara faltante lo que de verdad falte.

EL RESULTADO DEL INVENTARIO, MEDIDO (`test_intravascular_balance_analysis.py`): **las ocho existen en el núcleo
común**. Ninguna necesita una enmienda. Lo que no existe es una **lectura que las junte**: el volumen administrado
vive en el registro interno del contribuyente (`delivered_ml`, `delivered_units`) y el retenido en el libro de la
sangre (`BloodState`), y **ningún módulo del repositorio los cruza**. Eso es una integración, no fisiología nueva.

POR QUÉ NO IMPORTA NADA. Igual que `development_trajectory.py` y `perfusion_view/`: el llamador entrega lo que el
núcleo ya calculó y este módulo lo lee. Así no es un cruce nuevo hacia `clinical_core`, no pertenece a la capa
declarada (`runtime_shadow.LAYER_SOURCES`) y ninguna guarda de aislamiento necesita una exención para él.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, Mapping, Sequence

LAYER_VERSION = "P9-BALANCE-1"

# == 0 · dónde vive una cantidad ================================================================================
#: El núcleo común la calcula y la publica.
COMMON_CORE = "COMMON_CORE"
#: Sólo el motor heredado la tiene.
LEGACY_ONLY = "LEGACY_ONLY"
#: No existe en ninguno de los dos.
ABSENT = "ABSENT"
WHERE = (COMMON_CORE, LEGACY_ONLY, ABSENT)

#: De dónde se lee cada cantidad dentro de lo que el llamador entrega. Las cuatro fuentes, y ninguna más.
LEDGER, INTERNAL, DERIVED, ANCHOR = "blood_ledger", "contributor_internal", "derived", "arrival_anchor"
SOURCES = (LEDGER, INTERNAL, DERIVED, ANCHOR)


class NotPartOfThisReading(ValueError):
    """Lo que esta lectura no representa falla cerrado; nunca se sustituye por otra cosa."""


@dataclass(frozen=True)
class Quantity:
    """Una de las ocho, con dónde vive hoy y de dónde se lee exactamente."""

    key: str
    label: str                  # el nombre del mandato, en su propio español
    units: str
    where: str                  # COMMON_CORE / LEGACY_ONLY / ABSENT
    source: str                 # LEDGER / INTERNAL / DERIVED / ANCHOR
    reads: tuple                # los nombres exactos que se leen
    owner: str                  # qué proceso la mueve
    note: str

    def __post_init__(self):
        if self.where not in WHERE:
            raise NotPartOfThisReading(f"{self.where!r} no es un sitio declarado: {WHERE}")
        if self.source not in SOURCES:
            raise NotPartOfThisReading(f"{self.source!r} no es una fuente declarada: {SOURCES}")
        if not self.reads:
            raise NotPartOfThisReading("una cantidad dice de qué campos se lee")

    def to_dict(self) -> dict:
        return {"key": self.key, "label": self.label, "units": self.units, "where": self.where,
                "source": self.source, "reads": list(self.reads), "owner": self.owner, "note": self.note}


#: LAS OCHO, en el orden en que el mandato las nombra. El `where` de cada una está **medido**, no declarado a mano:
#: `test_phase9_intravascular_balance.py` comprueba contra el núcleo que el campo existe y que lo escribe quien
#: aquí se dice.
QUANTITIES = (
    Quantity("prior_deficit", "déficit de volumen previo", "mL-eq", COMMON_CORE, ANCHOR,
             ("preload_fraction", "reference_preload_fraction", "arrival_volume_deficit"),
             "el caso, en sus anclas de llegada",
             "la distancia entre la precarga de llegada y la referencia euvolémica, que es lo único que permite "
             "decir el déficit en mL; sin la referencia el déficit existe y no se puede expresar"),
    Quantity("active_loss", "pérdida activa", "mL/min y mL acumulados", COMMON_CORE, LEDGER,
             ("shed_ml", "disease:blood_loss_ml_per_min", "disease:bleeding_fraction"),
             "el módulo de la enfermedad (WHOLE_BLOOD_LOSS)",
             "sale de la circulación como sangre entera, a la composición del minuto: una sola tasa mueve el "
             "volumen y el contenido, y no hay una deriva de hemoglobina aparte"),
    Quantity("administered", "volumen administrado", "mL", COMMON_CORE, INTERNAL,
             ("delivered_ml", "delivered_units"),
             "la intervención, en su registro interno",
             "lo que el residente ORDENÓ y el motor entregó. NO está en el libro de la sangre: el libro guarda lo "
             "que entró a la circulación, que es otra cosa. Esta es la mitad del principio aprobado que el "
             "repositorio no cruzaba con la otra"),
    Quantity("retained", "volumen efectivamente retenido", "mL-eq", COMMON_CORE, LEDGER,
             ("crystalloid_in_ml", "crystalloid_out_ml", "transfused_ml", "refill_ml", "shed_ml", "volume_ml"),
             "el integrador del núcleo, sumando los cinco procesos",
             "la desviación del volumen circulante respecto de la llegada: lo que entró menos lo que salió. Es EL "
             "corazón del principio aprobado y es lo que gobierna la rama de presión y perfusión"),
    Quantity("transcapillary_refill", "relleno transcapilar", "mL-eq", COMMON_CORE, LEDGER,
             ("refill_ml",),
             "el acoplamiento propio del núcleo (PLASMA_REFILL)",
             "plasma que vuelve del intersticio; no lleva glóbulos, así que diluye. Sólo actúa mientras la "
             "circulación está por debajo de la llegada, de modo que con volumen repuesto vale exactamente cero"),
    Quantity("oxygen_carrying", "capacidad de transporte de oxígeno", "g/dL y contenido relativo", COMMON_CORE,
             LEDGER, ("red_cells", "shed_red_cells", "transfused_red_cells", "hb"),
             "el integrador, desde el contenido y el volumen",
             "la hemoglobina es una CONCENTRACIÓN —contenido sobre volumen—, no un escalón fijo por unidad: "
             "cuánto sube depende de la circulación en la que entra"),
    Quantity("resulting_perfusion", "perfusión resultante", "índice, segundos", COMMON_CORE, DERIVED,
             ("output_rel", "delivery_rel", "crt_s", "map"),
             "la cadena derivada del núcleo",
             "gasto relativo, entrega relativa y relleno capilar. El relleno sale del déficit de gasto y NO de un "
             "umbral de presión, que es lo que protege `perfusion_follows_output_not_pressure`"),
    Quantity("source_control", "control de la fuente", "minuto y fracción residual", COMMON_CORE, INTERNAL,
             ("disease:controlled_at", "disease:bleeding_fraction"),
             "el módulo de la enfermedad, al oír la señal de hemostasia",
             "el minuto en que la fuente quedó controlada y la fracción de la tasa que sigue corriendo. Controlar "
             "la fuente NUNCA significa paciente curado, sangrado detenido ni manejo completo"),
)
KEYS = tuple(q.key for q in QUANTITIES)
BY_KEY = {q.key: q for q in QUANTITIES}
if len(KEYS) != 8:
    raise NotPartOfThisReading("el mandato nombra exactamente ocho cantidades")

#: Lo que el repositorio NO tenía, y que no es una cantidad: el CRUCE entre lo administrado y lo retenido. Se dice
#: aparte para no confundir «falta una cantidad» (que exigiría una enmienda) con «falta una lectura» (que no).
WHAT_WAS_MISSING = ("la lectura que cruza `administered` con `retained`: el volumen administrado vive en el "
                    "registro interno del contribuyente y el retenido en el libro de la sangre, y ningún módulo "
                    "del repositorio los leía juntos. Es una integración, no fisiología nueva")

#: Lo que esta capa NO puede decir, y conviene que esté escrito: la pérdida sale del POOL, no de una ruta. Una vez
#: que el cristaloide y los glóbulos entraron a la circulación, la hemorragia se los lleva a la composición del
#: minuto, sin distinguir de dónde vinieron. Así que «cuánto queda de ESTE litro» no está definido después de la
#: primera pérdida, y esta capa no finge que lo esté.
NOT_ATTRIBUTABLE = ("la pérdida activa sale del volumen circulante COMÚN, no de una ruta: después del primer "
                    "minuto de hemorragia no existe «cuánto queda de este litro». La retención por ruta que esta "
                    "capa reporta es la CONTRIBUCIÓN de la ruta al volumen circulante, y la pérdida se reporta "
                    "aparte, al nivel del pool, que es donde ocurre")


def _number(value: Any) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return float(value) if math.isfinite(float(value)) else None


def _pick(data: Mapping | None, name: str) -> float | None:
    return _number(dict(data or {}).get(name))


def reading(*, ledger: Mapping, derived: Mapping, interventions: Mapping, disease: Mapping,
            arrival_deficit_ml: float | None, hb: float | None) -> dict:
    """Las ocho cantidades de UN minuto, separadas, leídas de lo que el llamador entrega.

    `ledger` es el libro de la sangre (`BloodState.to_dict()` más `volume_ml` y `red_cells`); `derived` son las
    observables derivadas del minuto; `interventions` son los registros internos de las intervenciones, por
    identificador; `disease` el registro interno del módulo de la enfermedad; `arrival_deficit_ml` el déficit de
    llegada en mL y `hb` la hemoglobina del minuto. Nada se calcula de nuevo: todo sale de ahí.
    """
    per_route = _administered(interventions)
    retained = {"crystalloid_ml": _diff(_pick(ledger, "crystalloid_in_ml"), _pick(ledger, "crystalloid_out_ml")),
                "red_cells_ml": _pick(ledger, "transfused_ml"),
                "refill_ml": _pick(ledger, "refill_ml"),
                "net_ml": _pick(ledger, "volume_ml")}
    return {
        "layer_version": LAYER_VERSION,
        "prior_deficit": {"arrival_volume_deficit_ml": _number(arrival_deficit_ml),
                          "expressible_in_ml": arrival_deficit_ml is not None},
        "active_loss": {"shed_ml": _pick(ledger, "shed_ml"),
                        "shed_red_cells": _pick(ledger, "shed_red_cells"),
                        "rate_ml_per_min": _pick(disease, "blood_loss_ml_per_min"),
                        "fraction": _pick(disease, "bleeding_fraction")},
        "administered": per_route,
        "retained": retained,
        "transcapillary_refill": {"refill_ml": _pick(ledger, "refill_ml"),
                                  "active": bool((_pick(ledger, "refill_ml") or 0.0) > 0.0),
                                  "why_zero": ("el relleno sólo actúa con la circulación por debajo de la llegada"
                                               if not (_pick(ledger, "refill_ml") or 0.0) > 0.0 else None)},
        "oxygen_carrying": {"red_cell_content_rel": _pick(ledger, "red_cells"), "hb_g_dl": _number(hb),
                            "transfused_red_cells": _pick(ledger, "transfused_red_cells"),
                            "shed_red_cells": _pick(ledger, "shed_red_cells")},
        "resulting_perfusion": {name: _pick(derived, name) for name in ("output_rel", "delivery_rel", "crt_s",
                                                                        "map", "sbp", "dbp")},
        "source_control": {"controlled_at": dict(disease or {}).get("controlled_at"),
                           "residual_fraction": _pick(disease, "bleeding_fraction"),
                           "what_it_never_means": "paciente curado, sangrado detenido, manejo completo ni alta segura"},
        "not_attributable": NOT_ATTRIBUTABLE,
    }


def _diff(a: float | None, b: float | None) -> float | None:
    return None if a is None else math.fsum((a, -(b or 0.0)))


def _administered(interventions: Mapping) -> dict:
    """Lo ORDENADO y entregado, por ruta, desde el registro interno de cada intervención.

    `delivered_ml` es cristaloide; `delivered_units` son unidades de glóbulos. Las unidades se dejan en unidades: a
    mililitros las pasa `balance.route_retention`, que es donde vive el volumen por unidad, declarado y con su
    procedencia.
    """
    crystalloid_ml, units, seen = 0.0, 0.0, {}
    for name, record in dict(interventions or {}).items():
        row = dict(record or {})
        ml, u = _number(row.get("delivered_ml")), _number(row.get("delivered_units"))
        if ml is not None:
            crystalloid_ml = math.fsum((crystalloid_ml, ml))
        if u is not None:
            units = math.fsum((units, u))
        if ml is not None or u is not None:
            seen[str(name)] = {"delivered_ml": ml, "delivered_units": u}
    return {"crystalloid_ml": crystalloid_ml, "red_cell_units": units, "by_order": seen}


def inventory() -> dict:
    """El inventario que el mandato pide ANTES de declarar nada faltante."""
    return {"layer_version": LAYER_VERSION,
            "quantities": [q.to_dict() for q in QUANTITIES],
            "in_the_common_core": sorted(q.key for q in QUANTITIES if q.where == COMMON_CORE),
            "legacy_only": sorted(q.key for q in QUANTITIES if q.where == LEGACY_ONLY),
            "absent": sorted(q.key for q in QUANTITIES if q.where == ABSENT),
            "what_was_missing": WHAT_WAS_MISSING,
            "not_attributable": NOT_ATTRIBUTABLE,
            "needs_an_amendment": False,
            "why_no_amendment": ("el mandato prohíbe abrir enmiendas para lo que se resuelva integrando cantidades "
                                 "ya representadas, y las ocho lo están")}
