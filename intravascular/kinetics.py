"""La CINÉTICA de distribución, retención y eliminación de lo administrado (`C-D12`, resuelta el 2026-12-29).

QUÉ AUTORIZA EL ENCARGO, literal: «el desarrollo de una **cinética de distribución, retención y eliminación
fundamentada**», distinguiendo **volumen administrado, volumen circulante, redistribución, pérdida activa y relleno
transcapilar**. Con tres prohibiciones, también literales:

  1. «**No adoptes el 5 % de retención del cristaloide ni una relación fija entre sangre y cristaloide como verdad
     universal.**»
  2. «**No contabilices dos veces la pérdida hemorrágica.** La pérdida del volumen circulante común debe permanecer
     separada de la cinética de las contribuciones administradas.»
  3. «Las modificaciones que alteren una instantánea previamente ratificada deben construirse como **candidatos
     independientes**, sin cambiar retrospectivamente la instantánea anterior.»

CÓMO SE CUMPLE CADA UNA, Y DÓNDE SE COMPRUEBA
---------------------------------------------
  1. El 5 % **no** se adopta: es **un** candidato entre varios, el que el adaptador certificado hereda del motor de
     familias, y lleva su procedencia dicha. Y la relación entre las dos rutas **no es una constante de esta capa**:
     `ratio_band` devuelve una **banda** sobre pares de candidatos y `the_ratio` **levanta**, porque pedir «la»
     relación es justo lo que el encargo prohíbe. No hay en este módulo ningún literal que sea una retención ni una
     relación elegidas: los candidatos llevan **bandas**, y la banda se lee por **posición** (`lower`, `midpoint`,
     `upper`), igual que la familia lee su propia banda de déficit de volumen.
  2. La cinética de una ruta lee **cinco** nombres y la pérdida hemorrágica **no es ninguno** de ellos
     (`ROUTE_TERMS`). La pérdida y el relleno son del **pool** (`POOL_TERMS`) y entran una sola vez, en la
     reconciliación: `neto = contribución de las rutas − pérdida + relleno`. `double_counting_problems` lo
     comprueba, y su control positivo es una cinética que sí resta la pérdida dentro de la ruta.
  3. Cada candidato declara **qué instantánea ratificada alteraría** y que **no la muta** (`independence`). Esta capa
     no tiene ninguna ruta de escritura hacia una instantánea: no importa nada del repositorio.

LO QUE ESTA CAPA MIDE Y NO ESTABA MEDIDO: **los tres parámetros del cristaloide no son identificables desde la
retención.** El asíntota sólo fija el PRODUCTO `effective_ml_per_ml × (1 − transient_share)`; `transient_share` y
`leak_tau_min` sólo moldean el curso temporal. Así que una decisión docente sobre «cuánto retiene un litro» no
decide tres números: decide **dos hechos independientes** —el asíntota y el tiempo en que se alcanza— y el tercero
queda libre. Está medido con triples distintos que comparten asíntota y difieren en la retención temprana.

LO QUE NO HACE. No elige ninguna magnitud, no toca `clinical_core/`, no escribe nada, no tiene autoridad y no
importa nada del repositorio (sólo `math`, `dataclasses` y `typing`), igual que el resto del paquete.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Mapping, Sequence

LAYER_VERSION = "P10-KINETICS-1"
#: Ruido de coma flotante del integrador. No es una tolerancia clínica.
EPS = 1e-9
#: Toda magnitud que esta capa necesita y que nadie aprobó. El mandato lo fija.
CANDIDATE = "CANDIDATE"

# == 0 · las cinco cantidades que el encargo manda distinguir ====================================================
#: Las tres etapas de la cinética de UNA ruta administrada, en el orden en que ocurren.
ADMINISTERED = "administered_ml"          # lo que la orden entregó
DISTRIBUTED = "distributed_ml"            # lo que de eso ENTRÓ a la circulación
REDISTRIBUTED = "redistributed_out_ml"    # lo que de eso volvió a salir
RETAINED = "retained_ml"                  # lo que entró y sigue dentro: distribuido − redistribuido
#: Los cinco nombres que la cinética de una ruta lee, y **ninguno más**. La pérdida hemorrágica NO está aquí, y que
#: no esté es la prohibición 2 del encargo hecha estructura y no promesa.
ROUTE_TERMS = (ADMINISTERED, DISTRIBUTED, REDISTRIBUTED, RETAINED, "pool_ml")

#: Los dos procesos del POOL: actúan sobre el volumen circulante común y **no pertenecen a ninguna ruta**. Entran
#: una sola vez, en la reconciliación.
ACTIVE_LOSS = "shed_ml"
TRANSCAPILLARY_REFILL = "refill_ml"
POOL_TERMS = (ACTIVE_LOSS, TRANSCAPILLARY_REFILL)

#: Por qué la pérdida es del pool y no de una ruta, dicho donde se pueda leer.
WHY_THE_LOSS_IS_NOT_A_ROUTE = (
    "la hemorragia se lleva sangre entera del volumen circulante COMÚN, a la composición del minuto: una vez que "
    "el cristaloide y los glóbulos entraron, la pérdida no distingue de dónde vinieron. Atribuirle a una ruta su "
    "parte de la pérdida sería contarla dos veces: una en el libro del pool y otra en la cinética de la ruta")

# == 1 · la procedencia de cada cifra, por clase =================================================================
PUBLISHED = "PUBLISHED"                   # evidencia publicada
INFERENCE = "INFERENCE"                   # inferencia a partir de evidencia publicada
MODELLING = "MODELLING_DECISION"          # decisión de modelado de este repositorio, declarada como tal
GROUNDS = (PUBLISHED, INFERENCE, MODELLING)

#: Las posiciones con que se lee una banda. Son las mismas tres con que la familia lee su banda de déficit de
#: volumen: una banda nunca se colapsa a su punto medio sin decirlo.
LOWER, MIDPOINT, UPPER = "lower", "midpoint", "upper"
POSITIONS = (LOWER, MIDPOINT, UPPER)


class NotPartOfThisKinetics(ValueError):
    """Lo que esta cinética no representa falla cerrado; nunca se sustituye por otra cosa."""


@dataclass(frozen=True)
class Band:
    """Un intervalo con sus tres posiciones de lectura. Un valor único es una banda de ancho cero, y lo dice."""

    low: float
    high: float

    def __post_init__(self):
        for name in ("low", "high"):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(float(value)):
                raise NotPartOfThisKinetics(f"{name} de una banda es un número finito")
        if float(self.low) > float(self.high):
            raise NotPartOfThisKinetics("una banda va de menos a más")

    @property
    def is_a_single_value(self) -> bool:
        return abs(float(self.high) - float(self.low)) <= EPS

    def at(self, position: str) -> float:
        if position not in POSITIONS:
            raise NotPartOfThisKinetics(f"{position!r} no es una posición de lectura: {POSITIONS}")
        if position == LOWER:
            return float(self.low)
        if position == UPPER:
            return float(self.high)
        return float(math.fsum((self.low, self.high)) / 2.0)

    def to_dict(self) -> dict:
        return {"low": float(self.low), "high": float(self.high),
                "is_a_single_value": self.is_a_single_value,
                "at": {position: self.at(position) for position in POSITIONS}}


@dataclass(frozen=True)
class RouteCandidate:
    """Un candidato de retención de UNA ruta: su banda, su fundamento y la instantánea que alteraría.

    `retained_share` es la fracción de lo **administrado** que queda en la circulación cuando el proceso termina
    (el asíntota). `half_time_min` es la banda del tiempo en que se alcanza la mitad del camino hacia él, y es
    `None` cuando la ruta **no tiene** curso temporal declarado — que no es cero: es «el núcleo no modela una
    pérdida de esta ruta», que es exactamente el caso de los glóbulos.
    """

    key: str
    route: str                            # "crystalloid" o "red_cells"
    retained_share: Band
    half_time_min: Band | None
    ground: str
    ground_text: str
    evidence: str
    alters_snapshot: str | None           # la instantánea ratificada que cambiaría si se adoptara
    note: str = ""

    def __post_init__(self):
        if self.ground not in GROUNDS:
            raise NotPartOfThisKinetics(f"{self.ground!r} no es una clase de procedencia: {GROUNDS}")
        if self.route not in ("crystalloid", "red_cells"):
            raise NotPartOfThisKinetics(f"{self.route!r} no es una de las dos rutas")
        if not (0.0 <= float(self.retained_share.low) and float(self.retained_share.high) <= 1.0):
            raise NotPartOfThisKinetics("una fracción retenida está entre 0 y 1")
        for name in ("ground_text", "evidence"):
            if not str(getattr(self, name) or "").strip():
                raise NotPartOfThisKinetics(f"un candidato trae su {name}")

    def to_dict(self) -> dict:
        return {"key": self.key, "route": self.route, "retained_share": self.retained_share.to_dict(),
                "half_time_min": None if self.half_time_min is None else self.half_time_min.to_dict(),
                "has_a_time_course": self.half_time_min is not None,
                "ground": self.ground, "ground_text": self.ground_text, "evidence": self.evidence,
                "alters_snapshot": self.alters_snapshot, "mutates_that_snapshot": False,
                "status": CANDIDATE, "note": self.note}


#: LA INSTANTÁNEA RATIFICADA que cualquier cambio de estas magnitudes alteraría. Se nombra para que la prohibición 3
#: del encargo sea comprobable: un candidato la nombra y **no la muta**, y esta capa no tiene ninguna ruta de
#: escritura hacia ella.
RATIFIED_SNAPSHOT = "GI_JOINT_PRESSURE_DEVELOPMENT_SNAPSHOT_V1"

# -- Los candidatos del cristaloide. El primero es el del núcleo de hoy; los demás NO lo sustituyen ---------------
CRYSTALLOID_CANDIDATES = (
    RouteCandidate(
        "core_as_is", "crystalloid", Band(0.05, 0.05), Band(30.0 * math.log(2.0), 30.0 * math.log(2.0)),
        MODELLING,
        "la retención asintótica que hoy produce el núcleo: `effective_ml_per_ml` 0,125 × (1 − `transient_share` "
        "0,6) = 5,00 %, con `leak_tau_min` 30 min",
        "heredada del motor de familias por el adaptador certificado (`family_engine.GI_BLEED`, literales 0,00015 · "
        "0,6 · 30,0); no está validada clínicamente y esta capa no la toca",
        RATIFIED_SNAPSHOT,
        note="es UN candidato, no la verdad universal: el encargo prohíbe expresamente adoptarlo como tal"),
    RouteCandidate(
        "atls_teaching_ratio", "crystalloid", Band(1.0 / 3.0, 1.0 / 3.0), None, PUBLISHED,
        "la regla docente clásica de reposición 3:1 —tres volúmenes de cristaloide por cada volumen de sangre "
        "perdida— equivale a una retención efectiva de un tercio de lo administrado",
        "[PUBLICADO] regla 3:1 de la enseñanza clásica del trauma (ATLS). Es un ancla DOCENTE y muy discutida: las "
        "ediciones recientes bajan el bolo inicial y priorizan hemoderivados. Se declara como lo que es, un ancla "
        "de enseñanza, no un dato farmacocinético, y en este entorno no se consultó ninguna fuente (sin red)",
        RATIFIED_SNAPSHOT,
        note="no trae curso temporal: la regla 3:1 habla de cuánto reponer, no de en cuánto tiempo se pierde"),
    RouteCandidate(
        "volume_kinetics_normovolaemic", "crystalloid", Band(0.15, 0.25), Band(20.0, 40.0), PUBLISHED,
        "los estudios de cinética de volumen describen una expansión plasmática que durante la infusión es mucho "
        "mayor y que, pasada media hora del final, queda en torno a un quinto o un cuarto de lo infundido en "
        "sujetos normovolémicos",
        "[PUBLICADO] literatura de cinética de volumen del cristaloide isotónico (línea de trabajo de Hahn y "
        "colaboradores). La BANDA es lo publicado; el punto dentro de ella no está publicado y por eso se lee por "
        "posición. Sin red en este entorno: ninguna fuente se descargó ni se verificó aquí",
        RATIFIED_SNAPSHOT,
        note="es el candidato cuyo sujeto NO se parece al paciente: normovolémico y sin hemorragia"),
    RouteCandidate(
        "volume_kinetics_hypovolaemic", "crystalloid", Band(0.25, 0.50), Band(40.0, 120.0), INFERENCE,
        "la hipovolemia frena la eliminación del cristaloide, de modo que en un paciente que sangra la retención "
        "es MAYOR que en el voluntario normovolémico; la dirección está publicada y la magnitud no",
        "[INFERENCIA] a partir de la evidencia publicada de que la hipovolemia y la anestesia enlentecen la "
        "eliminación. La banda se abre hacia arriba desde la del candidato normovolémico, y su extremo superior es "
        "una DECISIÓN DE MODELADO declarada: no hay cifra publicada transferible a este paciente",
        RATIFIED_SNAPSHOT,
        note="es el candidato clínicamente más cercano al paciente de esta familia y el peor fundamentado en "
             "magnitud: las dos cosas a la vez, y conviene que se vean juntas"),
)

# -- Los candidatos de los glóbulos. El del núcleo no tiene modelo, y eso no es cero -------------------------------
RED_CELL_CANDIDATES = (
    RouteCandidate(
        "core_as_is", "red_cells", Band(1.0, 1.0), None, MODELLING,
        "`fluids.PackedRedCells` declara volumen y concentración por unidad y NINGÚN parámetro de retención: cada "
        "mililitro transfundido se retiene por construcción",
        "estructura del propio núcleo, heredada por el adaptador certificado; no es una magnitud ajustada sino la "
        "ausencia de un modelo de pérdida. `None` en el curso temporal significa eso y no cero",
        RATIFIED_SNAPSHOT,
        note="la retención real no es del 100 %, y declararlo es el contenido de `C-D12`"),
    RouteCandidate(
        "published_unit_volume", "red_cells", Band(1.0, 1.0), None, PUBLISHED,
        "una unidad de concentrado de glóbulos rojos tiene del orden de 250 a 350 mL y, administrada, su volumen "
        "es en su casi totalidad intravascular: una retención inicial cercana a la completa es defendible, al "
        "contrario que la del cristaloide",
        "[PUBLICADO] volumen por unidad del orden de 250–350 mL y ascenso de hemoglobina del orden de 1 g/dL por "
        "unidad en un adulto estable. **Los 300 mL del núcleo caen dentro de esa banda**, así que este candidato "
        "no cambia el valor: lo CONFIRMA, y eso es un dato y no una elección",
        None,
        note="no altera la instantánea: coincide con ella dentro de la banda publicada"),
    RouteCandidate(
        "with_an_intravascular_loss", "red_cells", Band(0.70, 0.95), Band(60.0, 240.0), MODELLING,
        "darle a los glóbulos una redistribución propia, como la que el cristaloide ya tiene, para que la asimetría "
        "entre las dos rutas deje de ser estructural y pase a ser una magnitud comparable",
        "[DECISIÓN DE MODELADO] no hay cifra publicada de «fracción del volumen de una unidad que abandona la "
        "circulación en las primeras horas» que sea transferible a este paciente. La banda existe para que la "
        "asimetría se pueda medir como número y no sólo como presencia o ausencia de modelo",
        RATIFIED_SNAPSHOT,
        note="es el candidato que convertiría la asimetría 20:1 en una magnitud discutible; por eso su fundamento "
             "es el más débil de los tres y se dice primero"),
)

CANDIDATES = {"crystalloid": CRYSTALLOID_CANDIDATES, "red_cells": RED_CELL_CANDIDATES}
BY_KEY = {(candidate.route, candidate.key): candidate
          for group in CANDIDATES.values() for candidate in group}


def candidate(route: str, key: str) -> RouteCandidate:
    found = BY_KEY.get((str(route), str(key)))
    if found is None:
        raise NotPartOfThisKinetics(f"{(route, key)!r} no es un candidato declarado")
    return found


# == 2 · la cinética como recurrencia, con la MISMA forma que el integrador del núcleo ===========================
def asymptotic_share(*, effective_ml_per_ml: float, transient_share: float) -> float:
    """La fracción de lo administrado que queda al final: el PRODUCTO, que es lo único que el asíntota fija."""
    for name, value in (("effective_ml_per_ml", effective_ml_per_ml), ("transient_share", transient_share)):
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(float(value)):
            raise NotPartOfThisKinetics(f"{name} es un número finito")
    if not 0.0 <= float(transient_share) <= 1.0:
        raise NotPartOfThisKinetics("la fracción transitoria está entre 0 y 1")
    return float(effective_ml_per_ml) * (1.0 - float(transient_share))


def simulate(*, delivered_per_minute: Sequence[float], effective_ml_per_ml: float, transient_share: float,
             leak_tau_min: float) -> list:
    """Las cuatro etapas de la ruta, minuto a minuto, con la recurrencia del núcleo y **sin** la pérdida.

    La forma es exactamente la de `clinical_core.interventions.fluids.Crystalloid.contribute`: de lo entregado entra
    `effective_ml_per_ml`, de eso `transient_share` va a un depósito y el depósito se vacía de primer orden con
    `leak_tau_min`. Se reproduce aquí para poder **comparar candidatos** sin tocar el núcleo, y una prueba comprueba
    que con los parámetros del núcleo da lo mismo que el núcleo, al mililitro.

    `delivered_per_minute[i]` es lo entregado en el minuto `i`. La pérdida hemorrágica no es un argumento de esta
    función y no puede serlo: es del pool.
    """
    if float(leak_tau_min) <= 0 or not math.isfinite(float(leak_tau_min)):
        raise NotPartOfThisKinetics("la constante de redistribución es un número positivo")
    asymptotic_share(effective_ml_per_ml=effective_ml_per_ml, transient_share=transient_share)  # valida
    pool, given_total, in_total, out_total, rows = 0.0, 0.0, 0.0, 0.0, []
    decay = 1.0 - math.exp(-1.0 / float(leak_tau_min))
    for minute, given in enumerate(delivered_per_minute):
        given = float(given or 0.0)
        gain = given * float(effective_ml_per_ml)
        pool = math.fsum((pool, gain * float(transient_share)))
        leak = pool * decay
        pool = math.fsum((pool, -leak))
        given_total = math.fsum((given_total, given))
        in_total = math.fsum((in_total, gain))
        out_total = math.fsum((out_total, leak))
        rows.append({"minute": minute, ADMINISTERED: given_total, DISTRIBUTED: in_total,
                     REDISTRIBUTED: out_total, RETAINED: math.fsum((in_total, -out_total)), "pool_ml": pool})
    return rows


def triples_for(share: float, *, transient_shares: Sequence[float] = (0.2, 0.6, 0.9),
                leak_tau_min: float = 30.0) -> tuple:
    """Varios triples que comparten EXACTAMENTE el mismo asíntota. Es la medición de la no identificabilidad.

    El asíntota fija el producto `effective × (1 − transient)`; elegida cualquier `transient_share`, la `effective`
    queda determinada. Así que «cuánto retiene un litro» **no** decide tres números: decide uno, y el curso temporal
    decide otro. El tercero queda libre, y una prueba mide que los triples difieren en la retención temprana.
    """
    if not 0.0 < float(share) <= 1.0:
        raise NotPartOfThisKinetics("una fracción retenida que se pueda alcanzar está entre 0 y 1")
    out = []
    for transient in transient_shares:
        if not 0.0 <= float(transient) < 1.0:
            raise NotPartOfThisKinetics("la fracción transitoria de un triple está entre 0 y 1, sin llegar a 1")
        effective = float(share) / (1.0 - float(transient))
        if effective > 1.0 + EPS:
            continue                       # no se declara un triple que exigiría que entre más de lo administrado
        out.append({"effective_ml_per_ml": effective, "transient_share": float(transient),
                    "leak_tau_min": float(leak_tau_min),
                    "asymptotic_share": asymptotic_share(effective_ml_per_ml=effective, transient_share=transient)})
    if not out:
        raise NotPartOfThisKinetics("ningún triple admisible alcanza esa fracción retenida")
    return tuple(out)


def identifiability() -> dict:
    """Qué decide de verdad una decisión sobre la retención, medido y no declarado."""
    return {
        "layer_version": LAYER_VERSION,
        "the_asymptote_fixes": "el PRODUCTO `effective_ml_per_ml × (1 − transient_share)`, nada más",
        "the_time_course_fixes": "`leak_tau_min`, y sólo en cuanto a CUÁNDO se alcanza el asíntota",
        "free_after_both": "uno de los tres parámetros queda sin determinar por ninguna observación de retención",
        "independent_facts_a_decision_must_give": 2,
        "parameters_the_core_declares": 3,
        "what_would_distinguish_two_triples": ("la retención TEMPRANA, dentro de la primera media hora: dos triples "
                                               "con el mismo asíntota difieren ahí y en ningún otro sitio"),
        "consequence_for_the_decision": ("pedir «la efectividad del cristaloide» es pedir un número que la "
                                         "observación no determina; lo que una decisión docente puede dar son el "
                                         "asíntota y el tiempo"),
    }


# == 3 · la relación entre las dos rutas, que NO es una constante ================================================
def ratio_band(*, crystalloid_key: str = "core_as_is", red_cell_key: str = "core_as_is",
               position: str = MIDPOINT) -> dict:
    """La relación de retención por mililitro entre las dos rutas, **como banda** y con el par que la produce.

    No hay en este módulo ninguna constante que sea «la relación entre sangre y cristaloide», y no puede haberla:
    la prohibición 1 del encargo lo dice. Lo que hay es esta lectura, que exige nombrar los dos candidatos y la
    posición, y que devuelve el intervalo que resulta de leer las dos bandas en sus extremos.
    """
    crystalloid = candidate("crystalloid", crystalloid_key)
    red_cells = candidate("red_cells", red_cell_key)
    if position not in POSITIONS:
        raise NotPartOfThisKinetics(f"{position!r} no es una posición de lectura: {POSITIONS}")
    low = float(red_cells.retained_share.low) / max(float(crystalloid.retained_share.high), EPS)
    high = float(red_cells.retained_share.high) / max(float(crystalloid.retained_share.low), EPS)
    at = float(red_cells.retained_share.at(position)) / max(float(crystalloid.retained_share.at(position)), EPS)
    return {
        "pair": {"crystalloid": crystalloid.key, "red_cells": red_cells.key},
        "position": position,
        "band": {"low": low, "high": high},
        "at_this_position": at,
        "is_a_universal_truth": False,
        "why_not": ("la relación depende del par de candidatos, de la posición dentro de cada banda y del tiempo: "
                    "la retención del cristaloide es una función del minuto y la de los glóbulos, en el núcleo de "
                    "hoy, no lo es. Un número único escondería las tres dependencias"),
        "also_depends_on_the_patient": ("el relleno transcapilar sólo actúa por debajo de la llegada, de modo que "
                                        "el mismo litro contribuye distinto según el balance en que entra"),
    }


def the_ratio(*_args, **_kwargs):
    """No existe. Pedir «la» relación entre sangre y cristaloide es exactamente lo que el encargo prohíbe."""
    raise NotPartOfThisKinetics(
        "no hay una relación fija entre sangre y cristaloide en esta capa: el encargo prohíbe adoptarla como verdad "
        "universal. Usa `ratio_band`, que exige nombrar los dos candidatos y devuelve un intervalo")


def ratio_spread() -> dict:
    """El rango completo de la relación sobre TODOS los pares declarados. Es lo que sustituye a la constante."""
    rows = {}
    for crystalloid in CRYSTALLOID_CANDIDATES:
        for red_cells in RED_CELL_CANDIDATES:
            found = ratio_band(crystalloid_key=crystalloid.key, red_cell_key=red_cells.key)
            rows[f"{crystalloid.key}|{red_cells.key}"] = found
    lows = [row["band"]["low"] for row in rows.values()]
    highs = [row["band"]["high"] for row in rows.values()]
    return {"pairs": rows, "pair_count": len(rows),
            "overall": {"low": min(lows), "high": max(highs)},
            "no_single_number": "el rango cubre más de un orden de magnitud: un número único sería una elección"}


# == 4 · la prohibición 2: la pérdida hemorrágica NO se cuenta dos veces =========================================
HAEMORRHAGE_INSIDE_A_ROUTE = "the_route_kinetics_carries_a_pool_term"
ROUTE_TERM_NOT_DECLARED = "a_route_carries_a_term_this_kinetics_does_not_declare"
POOL_TERM_MISSING = "the_reconciliation_does_not_carry_the_pool_terms"
NET_DOES_NOT_RECONCILE = "the_net_is_not_the_routes_less_the_loss_plus_the_refill"
LOSS_COUNTED_NOWHERE = "the_haemorrhagic_loss_does_not_appear_at_all"
DOUBLE_COUNTING_PROBLEMS = (HAEMORRHAGE_INSIDE_A_ROUTE, ROUTE_TERM_NOT_DECLARED, POOL_TERM_MISSING,
                            NET_DOES_NOT_RECONCILE, LOSS_COUNTED_NOWHERE)


def double_counting_problems(book: Mapping | None, *, tolerance: float = 1e-6) -> tuple:
    """Por qué este libro contaría la pérdida hemorrágica más de una vez. Cada motivo basta por sí solo.

    `book` trae `routes` —la contribución de cada ruta, cuyos términos son los de `ROUTE_TERMS`— y `pool`, con la
    pérdida y el relleno. La comprobación es que la pérdida aparezca **exactamente una vez**: en el pool, en la
    reconciliación del neto, y **en ningún término de ninguna ruta**.
    """
    row = dict(book or {})
    problems: list = []
    routes = {name: dict(terms or {}) for name, terms in dict(row.get("routes") or {}).items()}
    if any(set(terms) & set(POOL_TERMS) for terms in routes.values()):
        problems.append(HAEMORRHAGE_INSIDE_A_ROUTE)
    if any(not set(terms) <= set(ROUTE_TERMS) | set(POOL_TERMS) for terms in routes.values()):
        problems.append(ROUTE_TERM_NOT_DECLARED)
    pool = dict(row.get("pool") or {})
    if any(name not in pool for name in POOL_TERMS):
        problems.append(POOL_TERM_MISSING)
    elif not float(pool.get(ACTIVE_LOSS) or 0.0) and bool(row.get("bleeding_happened")):
        problems.append(LOSS_COUNTED_NOWHERE)
    net = row.get("net_ml")
    if net is None or not routes or any(name not in pool for name in POOL_TERMS):
        problems.append(NET_DOES_NOT_RECONCILE)
    else:
        contributed = math.fsum(float(terms.get(RETAINED) or 0.0) for terms in routes.values())
        expected = math.fsum((contributed, -float(pool[ACTIVE_LOSS]), float(pool[TRANSCAPILLARY_REFILL])))
        if abs(expected - float(net)) > tolerance * max(1.0, abs(float(net))):
            problems.append(NET_DOES_NOT_RECONCILE)
    return tuple(dict.fromkeys(problems))


def separation() -> dict:
    """La separación que la prohibición 2 pide, dicha como estructura y comprobable sobre las fuentes."""
    return {"layer_version": LAYER_VERSION,
            "route_terms": list(ROUTE_TERMS), "pool_terms": list(POOL_TERMS),
            "the_loss_is_a_route_term": ACTIVE_LOSS in ROUTE_TERMS,
            "the_loss_is_a_pool_term": ACTIVE_LOSS in POOL_TERMS,
            "why": WHY_THE_LOSS_IS_NOT_A_ROUTE,
            "reconciliation": "net_ml = Σ retained_ml de las rutas − shed_ml + refill_ml",
            "the_loss_appears_exactly_once": True,
            "problems_that_bite": list(DOUBLE_COUNTING_PROBLEMS)}


# == 5 · la prohibición 3: candidatos independientes =============================================================
def independence(route: str, key: str) -> dict:
    """Qué instantánea ratificada alteraría este candidato, y la constancia de que no la muta."""
    found = candidate(route, key)
    return {"candidate": found.key, "route": found.route,
            "alters_snapshot": found.alters_snapshot,
            "would_change_a_ratified_snapshot": found.alters_snapshot is not None,
            "mutates_that_snapshot": False,
            "how_it_stays_independent": ("el candidato es una entrada de esta capa, que no importa nada del "
                                         "repositorio y no tiene ninguna ruta de escritura hacia la instantánea; "
                                         "adoptarlo exigiría una instantánea SUCESORA con su propia decisión"),
            "what_adopting_it_would_require": ("una instantánea sucesora versionada, una concesión re-ligada y una "
                                               "revisión docente de trayectorias con la cinética nueva; la "
                                               "instantánea anterior queda registrada y reproducible"),
            "status": CANDIDATE}


# == 6 · cuántos núcleos de retención tiene el repositorio, que resultaron ser más de uno ========================
#: DÓNDE viven los núcleos de retención que hoy corren. Esta capa no importa nada, así que declara los **sitios** y
#: el llamador entrega los valores: `compare_kernels` sólo calcula y compara.
KERNEL_SITES = {
    "shadow_older_point": ("runtime_authority_pair.OLDER_POINT · el punto anterior del par de concesiones, que es "
                           "el que mide el estudio en sombra del balance"),
    "ratified_snapshot": ("runtime_pressure_snapshot.BINDING['crystalloid_kernel'] · el núcleo que la autoridad "
                          "viva de desarrollo de presión de GI ejecuta, dentro de la instantánea ratificada"),
}


def compare_kernels(kernels: Mapping) -> dict:
    """Compara núcleos de retención ya leídos por el llamador: su asíntota, su tiempo y la asimetría que implican.

    La **asíntota es adimensional** —mililitros retenidos por mililitro administrado— así que dos núcleos sí se
    pueden comparar en ella aunque vivan en escalas de precarga distintas. Lo que **no** se puede comparar sin
    reabrir la calibración de presión es el efecto en mmHg, y esta función no lo intenta.
    """
    rows = {}
    for name, kernel in dict(kernels or {}).items():
        row = dict(kernel or {})
        for field in ("effective_ml_per_ml", "transient_share", "leak_tau_min"):
            if field not in row:
                raise NotPartOfThisKinetics(f"el núcleo {name!r} no trae {field}")
        share = asymptotic_share(effective_ml_per_ml=row["effective_ml_per_ml"],
                                 transient_share=row["transient_share"])
        rows[str(name)] = {
            "effective_ml_per_ml": float(row["effective_ml_per_ml"]),
            "transient_share": float(row["transient_share"]),
            "leak_tau_min": float(row["leak_tau_min"]),
            "asymptotic_retained_share": share,
            "retained_from_one_litre_ml": share * 1000.0,
            "half_time_min": float(row["leak_tau_min"]) * math.log(2.0),
            "implied_asymmetry_against_whole_retention": (1.0 / share) if share > EPS else None,
            "where": KERNEL_SITES.get(str(name), "declarado por el llamador"),
        }
    shares = {name: row["asymptotic_retained_share"] for name, row in rows.items()}
    return {
        "layer_version": LAYER_VERSION, "kernels": rows, "kernel_count": len(rows),
        "distinct_asymptotes": len({round(value, 12) for value in shares.values()}),
        "they_agree": len({round(value, 12) for value in shares.values()}) <= 1,
        "span": (None if len(shares) < 2 else {"low": min(shares.values()), "high": max(shares.values()),
                                               "ratio": max(shares.values()) / max(min(shares.values()), EPS)}),
        "why_it_matters": ("el encargo prohíbe adoptar «el 5 % de retención del cristaloide» como verdad "
                           "universal. Medido, ni siquiera es UN número en el repositorio: hay más de un núcleo "
                           "de retención corriendo, y el que la autoridad viva de desarrollo ejecuta no es el que "
                           "el estudio en sombra mide"),
        "what_cannot_be_compared": ("el efecto en mmHg: los dos núcleos viven en escalas de precarga distintas y "
                                    "compararlo exigiría reabrir la calibración de presión de GI, que está cerrada "
                                    "para desarrollo y no se reabre aquí"),
    }


def declared() -> dict:
    """Todo lo que esta capa declara, sin correr nada del núcleo."""
    return {"layer_version": LAYER_VERSION,
            "five_quantities": {"administered": ADMINISTERED, "circulating": RETAINED,
                                "redistribution": REDISTRIBUTED, "active_loss": ACTIVE_LOSS,
                                "transcapillary_refill": TRANSCAPILLARY_REFILL},
            "candidates": {route: [item.to_dict() for item in group] for route, group in CANDIDATES.items()},
            "candidate_count": sum(len(group) for group in CANDIDATES.values()),
            "grounds": {ground: sum(1 for group in CANDIDATES.values() for item in group if item.ground == ground)
                        for ground in GROUNDS},
            "separation": separation(), "identifiability": identifiability(),
            "kernel_sites": dict(KERNEL_SITES),
            "ratio": ratio_spread(),
            "ratified_snapshot": RATIFIED_SNAPSHOT,
            "nothing_is_chosen_here": True,
            "what_this_is_not": ("ni calibración clínica, ni parámetro aprobado, ni autoridad, ni pantalla: ningún "
                                 "candidato está elegido y el del núcleo sigue siendo el que corre")}
