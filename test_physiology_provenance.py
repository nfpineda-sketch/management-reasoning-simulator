"""FD-PROV-01: la PROCEDENCIA FISIOLÓGICA de cada valor que sale a una lectura, y la mezcla que falla cerrado.

QUÉ ES. `TD-227` dice que una misma orden de vasopresor tiene hoy **dos** proveedores y que sólo uno está
certificado; `TD-242` midió que la frontera entre los dos es más ancha que una orden, porque las concesiones
publicadas declaran su dominio por **canal**. El mandato docente pide resolver eso con una frase: «no presentes
respuestas del motor heredado como respuestas certificadas del núcleo común». Este módulo es el mecanismo de esa
frase, en cuatro piezas medidas:

* un **eje de procedencia nuevo y uno solo**: el *motor de registro* de cada valor (`ENGINES`). No es una tercera
  versión de nada: las etiquetas de la lectura heredada se **reutilizan literalmente** de
  `test_case_trajectories.PROVENANCE`, y el eje de cómo se obtuvo un valor (`OBSERVED`, `AUTHORED`,
  `MODEL_DERIVED`, …) sigue siendo el de `clinical_trace.py`, que este módulo no toca ni duplica;
* una **lectura que no se puede escribir a mano**: `reading()` deriva si un valor es certificado en vez de
  aceptarlo como argumento, y una lectura certificada exige el testigo de la autoridad —concesión publicada, caso
  del dominio, minuto comprometido y entorno de desarrollo—. Sin testigo no hay valor certificado;
* una **compuerta que falla cerrado**: `present()` rechaza una presentación que junta valores de dos motores sin
  declararlo, y **nombra el campo**. Sus controles positivos están en `controls()` y una prueba los ejerce;
* el **inventario medido** de los dos casos de hemorragia digestiva, campo por campo y intervención por
  intervención, jugado sobre el encuentro real; la **secuencia que el mandato pide verificar** (presión que sube
  sin mejoría concordante de flujo y perfusión) medida sobre las veinte trayectorias **ya certificadas y
  almacenadas** que el lector docente carga y verifica; y la separación real entre presión, flujo y perfusión en
  ese mismo material.

QUÉ NO ES. No es una pantalla: nada de lo que este módulo produce se le muestra a un residente ni a nadie dentro de
la aplicación, y **ninguna lectura de la aplicación pasa hoy por esta compuerta** —enchufarla es una decisión
docente y arquitectónica que este módulo deja medida y nombrada, no tomada—. No hay aquí fisiología nueva, ningún
parámetro elegido ni calibrado, ninguna autoridad ampliada, ninguna concesión ni instantánea tocada, ninguna
oportunidad declarada, ninguna firma, ningún caso generado, ninguna llamada de IA y **ningún puntaje, nivel,
ranking ni juicio de ninguna conducta**. Medir la compuerta de la autoridad no la abre y no pone ninguna bandera
en el proceso.

POR QUÉ EL ARCHIVO SE LLAMA `test_*`. Por lo mismo que `test_case_trajectories.py` y `test_faculty_case_package.py`:
las guardas que cuentan los módulos raíz de la aplicación excluyen ese prefijo, y un módulo de desarrollo que
ningún módulo del runtime importa pertenece a ese lado de la línea. No importa nada de `clinical_core`.
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import re
import statistics
from dataclasses import dataclass
from typing import Any, Mapping, Sequence

import test_case_trajectories as tr
import test_competency_e2e_chain as e2e
import test_faculty_case_package as pack

SCHEMA = "physiology_provenance_v1"

#: Lo que es todo esto, hasta que una decisión docente diga otra cosa. Viaja con cada estructura que se construye.
PROPOSED = "PROPOSED_PROVENANCE_LAYER_NOT_WIRED_TO_ANY_READING_OF_THE_APPLICATION"

WHAT_IT_IS_NOT = ("Una capa de procedencia y su medición. No es una pantalla, no cambia lo que ve el residente, no "
                  "amplía ninguna autoridad, no elige ningún parámetro y no puntúa nada.")

ROOT = pathlib.Path(__file__).resolve().parent


class ProvenanceError(ValueError):
    """Una lectura que no puede salir: o no dice de qué motor viene, o dice uno que no le corresponde."""


# == 1 · el eje nuevo: el MOTOR DE REGISTRO de un valor =========================================================
#: El motor de familias heredado. Hoy, la única autoridad en tiempo de ejecución del simulador.
LEGACY_ENGINE = tr.LEGACY                      # "LEGACY_FAMILY_ENGINE", la misma constante de TD-227
#: El núcleo común corriendo en sombra: calcula, no gobierna y no llega al residente.
COMMON_CORE_SHADOW = "COMMON_CORE_SHADOW_WITHOUT_AUTHORITY"
#: La autoridad viva de desarrollo de presión de GI: lo único que puede producir un valor certificado, y sólo con
#: su testigo (concesión publicada, caso del dominio, minuto comprometido, entorno de desarrollo).
CERTIFIED_AUTHORITY = "CERTIFIED_DEVELOPMENT_PRESSURE_AUTHORITY"
#: El encuentro registró la orden y no modeló ningún efecto de ella.
NOT_MODELLED = "NO_ENGINE_THE_ORDER_WAS_RECORDED_AND_NOT_MODELLED"

ENGINES: dict = {
    LEGACY_ENGINE: ("el motor de familias heredado, que es y ha sido la única autoridad en tiempo de ejecución "
                    "(`COMMON_CORE_RUNTIME_AUTHORITY = False`)"),
    COMMON_CORE_SHADOW: ("el núcleo común corriendo en sombra: calcula el valor, no gobierna nada, no lo ve el "
                         "residente y no entra en la puntuación"),
    CERTIFIED_AUTHORITY: ("la autoridad viva de desarrollo de presión de GI, con su concesión publicada y su "
                          "instantánea ratificada, en un minuto que comprometió"),
    NOT_MODELLED: "ningún motor: el encuentro registró la orden y no modeló ningún efecto de ella",
}
#: El único motor cuyo valor puede llamarse certificado, y sólo con testigo.
CERTIFIED_ENGINES = (CERTIFIED_AUTHORITY,)

#: Las procedencias de la lectura heredada se REUTILIZAN literalmente de `TD-227`; este módulo añade dos, una por
#: cada motor que aquella no nombraba. No se reescribe ninguna.
PROVENANCE: dict = {
    **tr.PROVENANCE,
    "COMMON_CORE_SHADOW_NO_AUTHORITY": (
        "la calculó el núcleo común en sombra: no tiene autoridad en tiempo de ejecución, no la ve el residente y "
        "no entra en ninguna puntuación"),
    "CERTIFIED_DEVELOPMENT_AUTHORITY_COMMITTED_MINUTE": (
        "la escribió la autoridad viva de desarrollo de presión en un minuto que comprometió, bajo la concesión "
        "que su testigo nombra"),
}
#: La procedencia por motor cuando no es la heredada (la heredada la deriva `TD-227` de la orden y del canal).
PROVENANCE_OF_ENGINE: dict = {
    COMMON_CORE_SHADOW: "COMMON_CORE_SHADOW_NO_AUTHORITY",
    CERTIFIED_AUTHORITY: "CERTIFIED_DEVELOPMENT_AUTHORITY_COMMITTED_MINUTE",
    NOT_MODELLED: "RECORDED_AND_NOT_MODELLED",
}

#: Lo que el testigo de un valor certificado tiene que traer. Nada de esto se inventa aquí: la concesión y los
#: casos se LEEN del repositorio, y el minuto comprometido lo pone quien ejecutó la autoridad.
WITNESS_FIELDS = ("grant_id", "committed_minute", "environment")
WITNESS_ENVIRONMENT = "development"


def published_grants() -> dict:
    """Las concesiones **vigentes** y su dominio, resueltas por la indirección del repositorio.

    No se nombra ninguna constante de versión: `test_grant_version.live(module)` resuelve cuál es la viva y
    comprueba sus cinco vínculos, incluido el re-ligado al linaje del núcleo. Escribir aquí `GRANT_ID_V3` sería
    decir «la vigente» con una constante que envejece sin fallar, que es lo que `TD-185` prohíbe —y lo que
    `TD-295` registra haber encontrado ya envejecido—.
    """
    import test_grant_version as gv
    import runtime_ne_grant as neg
    import runtime_pressure_grant as pg
    found = {}
    for module, orders in ((pg, ()), (neg, ("norepinephrine",))):
        resolved = gv.live(module)
        body = dict(resolved.grant)
        found[resolved.id] = {"domain": tuple(body["domain"]), "cases": tuple(body["cases"]),
                              "environments": tuple(body["environments"]), "orders": orders,
                              "version": body.get("grant_version"), "module": resolved.module,
                              "superseded": tuple(resolved.superseded)}
    return found


def superseded_grants() -> dict:
    """Las versiones que una concesión viva declara sustituidas. Una lectura no se certifica con una de ellas."""
    out = {}
    for live_id, block in published_grants().items():
        for name in block["superseded"]:
            out[name] = live_id
    return out


def runtime_authority_is_off() -> dict:
    """Que la autoridad del núcleo común sigue apagada. Se LEE, no se afirma. (La misma lectura de `TD-227`.)"""
    return tr.runtime_authority_is_off()


# == 2 · una lectura que no se puede escribir a mano ============================================================
@dataclass(frozen=True)
class Reading:
    """UN valor fisiológico que sale a una lectura, con su motor de registro y su procedencia.

    `certified` no es un campo: es una propiedad derivada del motor, y el único motor que la hace verdadera exige
    el testigo que `reading()` verifica. No hay forma de construir desde fuera una lectura heredada que se declare
    certificada: `reading()` la rechaza nombrando el campo.
    """

    field: str
    value: Any
    engine: str
    provenance: str
    reader: str
    case_id: str | None = None
    order_class: str | None = None
    grant_id: str | None = None
    committed_minute: int | None = None

    @property
    def certified(self) -> bool:
        return self.engine in CERTIFIED_ENGINES

    @property
    def says(self) -> str:
        return PROVENANCE[self.provenance]

    def as_row(self) -> dict:
        return {"field": self.field, "value": self.value, "produced_by": self.engine, "provenance": self.provenance,
                "says": self.says, "reader": self.reader, "case_id": self.case_id,
                "order_class": self.order_class, "grant_id": self.grant_id,
                "committed_minute": self.committed_minute, "certified": self.certified}


def witness_problems(witness: Any, field: str, case_id: Any) -> list:
    """Toda razón por la que un testigo no autoriza a llamar certificado a ese campo. Nunca lanza."""
    grants = published_grants()
    if not isinstance(witness, Mapping):
        return [f"{field}: una lectura certificada exige el testigo de la autoridad, y no hay ninguno"]
    problems = [f"{field}: al testigo le falta `{name}`" for name in WITNESS_FIELDS if name not in witness]
    if problems:
        return problems
    older = superseded_grants().get(str(witness["grant_id"]))
    if older is not None:
        return [f"{field}: el testigo nombra la concesión {witness['grant_id']!r}, que está **sustituida** por "
                f"{older!r}: una lectura no se certifica con una versión que ya no gobierna"]
    grant = grants.get(str(witness["grant_id"]))
    if grant is None:
        return [f"{field}: el testigo nombra la concesión {witness['grant_id']!r}, que el repositorio no publica "
                "como vigente"]
    if field not in grant["domain"]:
        problems.append(f"{field}: la concesión {witness['grant_id']} no gobierna ese canal "
                        f"(su dominio es {list(grant['domain'])})")
    if str(case_id) not in grant["cases"]:
        problems.append(f"{field}: la concesión {witness['grant_id']} no nombra el caso {case_id!r}")
    if str(witness["environment"]) not in grant["environments"]:
        problems.append(f"{field}: la concesión {witness['grant_id']} no nombra el entorno "
                        f"{witness['environment']!r}")
    minute = witness["committed_minute"]
    if isinstance(minute, bool) or not isinstance(minute, int) or minute < 0:
        problems.append(f"{field}: el testigo no nombra un minuto comprometido")
    return problems


def reading(field: str, value: Any, engine: str, *, reader: str, case_id: Any = None,
            order_class: Any = None, fate: str = "EXECUTED", witness: Mapping | None = None) -> Reading:
    """UNA lectura, con su procedencia derivada. Lanza `ProvenanceError` nombrando el campo cuando no se sostiene.

    La procedencia de la lectura heredada la deriva `TD-227` de tres cosas —lo que la familia declara modelar, lo
    que el encuentro hizo con la orden y lo que las concesiones publicadas nombran—: aquí no se escribe a mano.
    """
    name = str(field)
    if not name:
        raise ProvenanceError("una lectura sin campo no es una lectura")
    if str(engine) not in ENGINES:
        raise ProvenanceError(f"{name}: {engine!r} no es un motor de registro de este repositorio")
    if not str(reader):
        raise ProvenanceError(f"{name}: una lectura sale para ALGUIEN; el lector no puede quedar sin nombre")
    if str(engine) in CERTIFIED_ENGINES:
        problems = witness_problems(witness, name, case_id)
        if problems:
            raise ProvenanceError("; ".join(problems))
    elif witness is not None:
        raise ProvenanceError(f"{name}: la produce {engine} y lleva un testigo de la autoridad: un valor que no "
                              "viene de la autoridad no se acredita con el testigo de otra lectura")
    if str(engine) == LEGACY_ENGINE:
        if case_id is None:
            raise ProvenanceError(f"{name}: la procedencia heredada se deriva del caso, y no hay caso")
        derived = tr.provenance_of(str(case_id), str(order_class or "reassessment"), name, str(fate))["provenance"]
    else:
        derived = PROVENANCE_OF_ENGINE[str(engine)]
    return Reading(field=name, value=value, engine=str(engine), provenance=derived, reader=str(reader),
                   case_id=None if case_id is None else str(case_id),
                   order_class=None if order_class is None else str(order_class),
                   grant_id=None if witness is None else str(witness["grant_id"]),
                   committed_minute=None if witness is None else int(witness["committed_minute"]))


# == 3 · la compuerta: mezclar sin decirlo falla cerrado ========================================================
MIXED = ("Esta lectura junta valores de más de un motor de registro y no lo declara. Declararlo es nombrar los "
         "motores que van en ella: una lectura que no los nombra no sale.")


def presentation_problems(readings: Sequence[Reading], declares: Sequence[str] = ()) -> list:
    """Toda razón por la que esa presentación no puede salir. Nunca lanza: la compuerta es `present()`.

    Cada problema **nombra el campo**, porque lo que hay que poder ver es cuál de los valores es el que no dice de
    dónde viene.
    """
    problems: list = []
    rows = list(readings)
    if not rows:
        return ["una presentación sin ninguna lectura no es una presentación"]
    for row in rows:
        if not isinstance(row, Reading):
            problems.append(f"{getattr(row, 'field', row)!r}: no es una lectura construida por `reading()`, así "
                            "que nada garantiza su procedencia")
            continue
        if row.provenance not in PROVENANCE:
            problems.append(f"{row.field}: {row.provenance!r} no es una de las procedencias de este repositorio")
        if row.certified and not row.grant_id:
            problems.append(f"{row.field}: se presenta como certificada y no nombra ninguna concesión")
    if problems:
        return problems
    seen: dict = {}
    for row in rows:
        if row.field in seen and seen[row.field] != row.engine:
            problems.append(f"{row.field}: la misma lectura lleva el valor de dos motores "
                            f"({seen[row.field]} y {row.engine}) bajo un solo nombre")
        seen.setdefault(row.field, row.engine)
    engines = sorted({row.engine for row in rows})
    declared = sorted({str(name) for name in declares})
    unknown = [name for name in declared if name not in ENGINES]
    if unknown:
        problems.append(f"la lectura declara {unknown!r}, que no son motores de este repositorio")
    undeclared = [name for name in engines if name not in declared]
    for name in undeclared:
        fields = ", ".join(row.field for row in rows if row.engine == name)
        problems.append(f"{fields}: lo produce {name} y la lectura no lo declara")
    missing = [name for name in declared if name not in engines]
    if missing:
        problems.append(f"la lectura declara {missing!r} y no trae ningún valor de ese motor: una declaración que "
                        "no corresponde a lo que sale es tan ilegible como ninguna")
    return problems


def present(name: str, readings: Sequence[Reading], *, declares: Sequence[str] = ()) -> dict:
    """La presentación, o `ProvenanceError`. Es lo único por donde un valor fisiológico sale con procedencia."""
    problems = presentation_problems(readings, declares)
    if problems:
        raise ProvenanceError(f"{name}: " + "; ".join(problems))
    rows = list(readings)
    engines = sorted({row.engine for row in rows})
    return {
        "name": str(name),
        "engines": engines,
        "mixes_two_engines": len(engines) > 1,
        "says": MIXED if len(engines) > 1 else ENGINES[engines[0]],
        "grants": sorted({row.grant_id for row in rows if row.grant_id}),
        "certified_fields": sorted(row.field for row in rows if row.certified),
        "uncertified_fields": sorted(row.field for row in rows if not row.certified),
        "rows": [row.as_row() for row in rows],
    }


# == 4 · los controles positivos ================================================================================
CONTROL_READER = "test_physiology_provenance.py::controls"


def shaped_witness() -> dict:
    """Un testigo con la forma correcta, para los controles: la concesión **viva** del vasopresor, resuelta.

    No abre nada —la autoridad no se consulta aquí— y no nombra ninguna constante de versión.
    """
    import test_grant_version as gv
    import runtime_ne_grant as neg
    return {"grant_id": gv.live(neg).id, "committed_minute": 15, "environment": WITNESS_ENVIRONMENT}


def controls() -> dict:
    """Los casos que **tienen** que ser rechazados, construidos y ejercidos aquí mismo.

    Cada uno devuelve el mensaje con que la compuerta lo rechazó, y una prueba comprueba que el mensaje nombra el
    campo. El último es el control del control: la misma mezcla, declarada, sí sale.
    """
    found: dict = {}

    def refused(key: str, call) -> None:
        try:
            call()
        except ProvenanceError as error:
            found[key] = str(error)
            return
        found[key] = None                       # la compuerta no lo rechazó: la prueba lo hace fallar

    # a · un valor heredado vestido de certificado: el motor certificado, sin ningún testigo.
    refused("a_legacy_value_dressed_as_certified", lambda: reading(
        "sbp", 94, CERTIFIED_AUTHORITY, reader=CONTROL_READER, case_id="gi_bleed_57m"))
    # b · el mismo valor con un testigo de verdad, pero en un canal que ninguna concesión gobierna.
    refused("a_channel_no_grant_governs", lambda: reading(
        "hr", 124, CERTIFIED_AUTHORITY, reader=CONTROL_READER, case_id="gi_bleed_57m", witness=shaped_witness()))
    # c · el canal correcto, en un caso que la concesión no nombra.
    refused("a_case_the_grant_does_not_name", lambda: reading(
        "sbp", 94, CERTIFIED_AUTHORITY, reader=CONTROL_READER, case_id="pulmonary_edema_58m",
        witness=shaped_witness()))
    # d · una concesión que el repositorio no publica.
    refused("a_grant_the_repository_does_not_publish", lambda: reading(
        "sbp", 94, CERTIFIED_AUTHORITY, reader=CONTROL_READER, case_id="gi_bleed_57m",
        witness={**shaped_witness(), "grant_id": "GI_PRESSURE_AUTHORITY_GRANT_V99"}))
    # e · una concesión que existió y está SUSTITUIDA: la versión viva se resuelve, no se escribe.
    refused("a_superseded_grant", lambda: reading(
        "sbp", 94, CERTIFIED_AUTHORITY, reader=CONTROL_READER, case_id="gi_bleed_57m",
        witness={**shaped_witness(), "grant_id": sorted(superseded_grants())[0]}))
    # f · un valor heredado que se acredita con el testigo de otro.
    refused("a_legacy_value_borrowing_a_witness", lambda: reading(
        "hr", 124, LEGACY_ENGINE, reader=CONTROL_READER, case_id="gi_bleed_57m", order_class="norepinephrine",
        witness=shaped_witness()))
    # g · la mezcla sin declararla: la presión de la autoridad y la frecuencia del motor heredado, juntas.
    mixed = (reading("sbp", 94, CERTIFIED_AUTHORITY, reader=CONTROL_READER, case_id="gi_bleed_57m",
                     witness=shaped_witness()),
             reading("hr", 124, LEGACY_ENGINE, reader=CONTROL_READER, case_id="gi_bleed_57m",
                     order_class="norepinephrine"))
    refused("the_mix_without_declaring_it", lambda: present("la sala de un minuto comprometido", mixed))
    # h · declarando sólo uno de los dos motores.
    refused("the_mix_declaring_only_one_engine",
            lambda: present("la sala de un minuto comprometido", mixed, declares=(CERTIFIED_AUTHORITY,)))
    # i · el mismo campo con el valor de dos motores bajo un solo nombre.
    doubled = (reading("sbp", 94, CERTIFIED_AUTHORITY, reader=CONTROL_READER, case_id="gi_bleed_57m",
                       witness=shaped_witness()),
               reading("sbp", 93, LEGACY_ENGINE, reader=CONTROL_READER, case_id="gi_bleed_57m",
                       order_class="norepinephrine"))
    refused("one_field_two_engines", lambda: present("la presión de un minuto comprometido", doubled,
                                                    declares=(CERTIFIED_AUTHORITY, LEGACY_ENGINE)))
    # j · el control del control: la misma mezcla de (g), declarada, sale y cada valor dice de dónde viene.
    declared = present("la sala de un minuto comprometido", mixed,
                      declares=(CERTIFIED_AUTHORITY, LEGACY_ENGINE))
    found["the_declared_mix_is_allowed"] = declared
    return found


# == 5 · el inventario medido, campo por campo e intervención por intervención ==================================
#: Los dos casos de la excepción acotada, en el orden en que la concesión los nombra.
GI_CASES = ("gi_bleed_57m", "gi_bleed_72f")
#: Las intervenciones de esta familia, con la clase que el encuentro tiene que leer en cada texto. Las cuatro
#: primeras son las de `test_case_trajectories.INTERVENTIONS`, reutilizadas; ninguna se inventa aquí.
GI_INTERVENTIONS = tuple(tr.INTERVENTIONS["gi_bleed_57m"])


def visible_fields(case_id: str, *, seed: int = e2e.SEED) -> tuple:
    """Los campos que la sala muestra en ese caso, LEÍDOS del encuentro real, no de una lista escrita aquí."""
    control = tr.waiting_series(str(case_id), seed=seed)
    return tuple(sorted(control[max(control)]))


def inventory(case_id: str, *, seed: int = e2e.SEED) -> dict:
    """De qué motor sale hoy cada campo de ese caso, bajo cada intervención, y qué camino certificado lo nombra.

    Se mide jugando el mismo arribo dos veces —con la intervención y sólo esperando— exactamente como
    `TD-226`/`TD-242`: el campo «se mueve» bajo esa intervención cuando las dos lecturas difieren en algún minuto.
    """
    case = str(case_id)
    declared = tuple(pack.modelled_actions(case))
    grant = tr.certified_domain(case)
    fields = visible_fields(case, seed=seed)
    rows = []
    for text, expected in GI_INTERVENTIONS:
        measured_row = tr.horizon_of(case, f"{text} {tr.WAITING_TEXT}", seed=seed)
        classes = [item["class"] for item in measured_row["order_classes"] if item["class"] != "reassessment"]
        if classes != [expected]:
            raise ProvenanceError(f"{text!r} no se lee como {expected!r} sino como {classes!r}: la fila del "
                                  "inventario nombraría una intervención que el encuentro no leyó")
        fates = {item["class"]: item["fate"] for item in measured_row["order_classes"]}
        moves = tuple(measured_row["fields_that_diverge"])
        by_field = {row["field"]: row for row in measured_row["fields"]}
        per_field = []
        for field in fields:
            end = by_field[field]
            row = reading(field, end["with_it_at_the_end"], LEGACY_ENGINE,
                          reader="test_physiology_provenance.py::inventory", case_id=case,
                          order_class=expected, fate=fates[expected]).as_row()
            per_field.append({
                "field": field,
                "moves_under_this_intervention": field in moves,
                "first_minute": end["first_divergence_minute"],
                "waiting_at_the_end": end["waiting_at_the_end"],
                "with_it_at_the_end": end["with_it_at_the_end"],
                "engine_of_record_today": LEGACY_ENGINE,
                "provenance_today": row["provenance"],
                "a_certified_path_names_this_channel": field in grant["fields"],
                "the_engine_the_published_configuration_would_give_it": (
                    CERTIFIED_AUTHORITY if field in grant["fields"] else LEGACY_ENGINE),
            })
        rows.append({
            "class": expected, "text": text, "fate": fates[expected],
            "the_family_declares_it": expected in declared,
            "a_certified_path_names_this_order": expected in grant["order_classes"],
            "first_minute_that_differs_from_waiting": measured_row["earliest_divergence_minute"],
            "fields_that_move": list(moves),
            "fields_that_never_move": list(measured_row["fields_that_never_diverge"]),
            "per_field": per_field,
        })
    return {"case_id": case, "declared_actions": list(declared), "visible_fields": list(fields),
            "certified_domain": {key: value for key, value in grant.items() if key != "what_it_is_not"},
            "interventions": rows,
            "how_it_is_measured": ("El mismo arribo jugado dos veces, con la intervención y sólo esperando, cada "
                                   f"{tr.CONTROL_STEP_MINUTES} minutos hasta el minuto {tr.HORIZON_MINUTES}. Un "
                                   "campo se mueve cuando las dos lecturas difieren en algún minuto; no hay "
                                   "umbral."),
            "what_is_not_measured": ("De qué motor sale un campo no dice si el valor es correcto, y que una "
                                     "concesión nombre un canal no la abre.")}


# == 6 · la secuencia que el mandato pide verificar =============================================================
#: El registro de las veinte trayectorias ya certificadas y almacenadas, cargado y VERIFICADO por el lector
#: docente real (digesto propio y fijado). Ningún valor de aquí lo calcula este módulo.
def stored_set() -> dict:
    import faculty_gi_review as fgr
    found = fgr.load_set()
    if not found["ok"]:
        raise ProvenanceError(f"el conjunto almacenado no se pudo verificar: {found['problems']}")
    return {"set_id": fgr.SET_ID, "digest": found["digest"], "items": found["items"],
            "audit": found["audit"], "limitations": found["limitations"],
            "path": str(fgr.SET_PATH.relative_to(ROOT))}


def _series(item: Mapping, key: str) -> dict:
    return {int(point["minute"]): point["value"] for point in item["series"][key]}


def _mechanism(audit: Mapping, scenario_id: str) -> dict:
    found = next((row for row in audit["scenarios"] if row["scenario_id"] == scenario_id), None)
    return {} if found is None else {int(row["minute"]): row for row in found["mechanism_minutes"]}


#: Lo que la secuencia es, dicho una vez y usado por las tres mediciones.
SEQUENCE = ("la presión sube y el relleno capilar NO mejora en el mismo paso: un aumento de presión que la "
            "perfusión no acompaña")


def sequence_in_the_core(stored: Mapping) -> dict:
    """La secuencia medida sobre la serie del núcleo común, minuto a minuto, en las veinte trayectorias.

    Lleva, en cada paso, lo que hacían los otros indicadores: el gasto relativo y la presión relativa del
    mecanismo, el relleno y el lactato. Ninguno de esos valores se calcula aquí.
    """
    rows = []
    for scenario_id, item in stored["items"].items():
        sbp, crt, lactate = (_series(item, "sbp"), _series(item, "crt_s"), _series(item, "lactate"))
        mechanism = _mechanism(stored["audit"], scenario_id)
        minutes = sorted(set(sbp) & set(crt))
        for first, second in zip(minutes, minutes[1:]):
            if not (sbp[second] > sbp[first] and crt[second] >= crt[first]):
                continue
            before, after = (mechanism.get(first) or {}).get("mechanism") or {}, (mechanism.get(second) or {}).get("mechanism") or {}
            rows.append({
                "scenario_id": scenario_id, "from_minute": first, "to_minute": second,
                "sbp": [sbp[first], sbp[second]], "crt_s": [crt[first], crt[second]],
                "lactate": [lactate.get(first), lactate.get(second)],
                "output_rel": [before.get("output_rel"), after.get("output_rel")],
                "pressure_rel": [before.get("pressure_rel"), after.get("pressure_rel")],
            })
    return {"reading": "la serie del núcleo común que la página de revisión dibuja",
            "engine_of_record": COMMON_CORE_SHADOW,
            "step_minutes": 5, "steps": sum(len(set(_series(item, "sbp"))) - 1 for item in stored["items"].values()),
            "occurrences": len(rows),
            "trajectories": sorted({row["scenario_id"] for row in rows}),
            "rows": rows}


def sequence_at_the_decision_points(stored: Mapping) -> dict:
    """La misma secuencia, en los puntos de decisión y en los DOS motores a la vez.

    Importa que sea el mismo muestreo: la serie del núcleo tiene un punto cada cinco minutos y la sala uno cada
    quince, de modo que compararlas sin igualar el muestreo mediría la cadencia y no la fisiología.
    """
    core, room, both, only_core, only_room, pairs = 0, 0, 0, 0, 0, 0
    rows = []
    for scenario_id, item in stored["items"].items():
        points = list(item["room"])
        for first, second in zip(points, points[1:]):
            pairs += 1
            a, b = dict(first["core"]), dict(second["core"])
            c, d = dict(first["room"]), dict(second["room"])
            in_core = b["sbp"] > a["sbp"] and b["crt_s"] >= a["crt_s"]
            in_room = d["sbp"] > c["sbp"] and d["crt_s"] >= c["crt_s"]
            core, room = core + in_core, room + in_room
            both, only_core, only_room = both + (in_core and in_room), only_core + (in_core and not in_room), only_room + (in_room and not in_core)
            if in_core or in_room:
                rows.append({"scenario_id": scenario_id, "from_minute": int(first["minute"]),
                             "to_minute": int(second["minute"]), "in_the_core": bool(in_core),
                             "in_the_room": bool(in_room),
                             "core": {"sbp": [a["sbp"], b["sbp"]], "crt_s": [a["crt_s"], b["crt_s"]]},
                             "room": {"sbp": [c["sbp"], d["sbp"]], "crt_s": [c["crt_s"], d["crt_s"]]}})
    return {"decision_point_pairs": pairs, "in_the_core": core, "in_the_room": room, "in_both": both,
            "only_in_the_core": only_core, "only_in_the_room": only_room, "rows": rows,
            "what_only_in_the_core_means": ("En esos pasos la serie del núcleo enseña la secuencia y la sala "
                                            "enseña lo contrario —el relleno mejorando—, en el mismo minuto del "
                                            "mismo encuentro. No es que uno vaya con retraso: dicen cosas "
                                            "distintas."),
            "normal_refill_room": sum(1 for item in stored["items"].values() for point in item["room"]
                                      if point["room"]["crt_s"] < 3.0),
            "normal_refill_core": sum(1 for item in stored["items"].values() for point in item["room"]
                                      if point["core"]["crt_s"] < 3.0),
            "decision_points": sum(len(item["room"]) for item in stored["items"].values())}


def what_follows(case_id: str = "gi_bleed_57m", *, seed: int = e2e.SEED) -> dict:
    """Qué pasa DESPUÉS del aumento de presión, en la sala y contra esperar sin intervenir.

    Es la pregunta literal del mandato. Se mide en la lectura que el residente ve —la del motor heredado— jugando
    el vasopresor solo y comparándolo minuto a minuto con no hacer nada, y al lado la acción que sí mueve los otros
    indicadores, para que la secuencia no se lea como una propiedad del horizonte.
    """
    case = str(case_id)
    waiting = tr.waiting_series(case, seed=seed)
    texts = {"norepinephrine": "Start norepinephrine at 8 mcg/min.",
             "blood": "Transfuse 2 units of packed red cells."}
    series = {name: tr.intervention_series(case, f"{text} {tr.WAITING_TEXT}", seed=seed)
              for name, text in texts.items()}
    watched = ("sbp", "hr", "crt", "respiratory_rate", "mental_status")
    minutes = sorted(waiting)
    rows = []
    for minute in minutes:
        row = {"minute": minute, "waiting": {field: waiting[minute][field] for field in watched}}
        for name, found in series.items():
            row[name] = {field: found[minute][field] for field in watched}
        rows.append(row)
    identical = {name: sorted(field for field in watched
                              if all(found[minute][field] == waiting[minute][field] for minute in minutes))
                 for name, found in series.items()}
    return {
        "case_id": case, "minutes": minutes, "rows": rows,
        "fields_identical_to_waiting_at_every_minute": identical,
        "pressure_gain": {name: {minute: found[minute]["sbp"] - waiting[minute]["sbp"]
                                 for minute in (minutes[0], minutes[len(minutes) // 4], minutes[-1])}
                          for name, found in series.items()},
        "engine_of_record": LEGACY_ENGINE,
        "what_it_is_not": ("No dice nada de la medicina del vasopresor: dice qué modela este simulador a este "
                           "horizonte. La fisiología no se tocó para producir ni para evitar esta secuencia."),
    }


# == 7 · presión, flujo y perfusión: tres nombres, ¿cuántas cosas? ==============================================
def separation(stored: Mapping) -> dict:
    """Cuánta evidencia separada hay entre presión, flujo y perfusión en el material certificado y almacenado.

    Tres medidas, todas sobre valores que el registro ya trae: cuántos minutos tienen la presión relativa y el
    gasto relativo IGUALES; si donde difieren la diferencia es exactamente el tono; y si el relleno capilar añade
    algo que el gasto no diga ya (un ajuste afín por trayectoria, con su residuo máximo).
    """
    equal, differ, by_tone, exceptions = 0, 0, 0, []
    fits, control_fits, ranges = [], [], []
    for scenario_id, item in stored["items"].items():
        crt, lactate = _series(item, "crt_s"), _series(item, "lactate")
        mechanism = _mechanism(stored["audit"], scenario_id)
        pairs, against_pressure = [], []
        for minute, row in sorted(mechanism.items()):
            pressure, output = row["mechanism"]["pressure_rel"], row["mechanism"]["output_rel"]
            tone = row["state"]["T"]
            if abs(pressure - output) < 1e-12:
                equal += 1
            else:
                differ += 1
                if abs(pressure - output * tone) < 1e-9:
                    by_tone += 1
                else:
                    exceptions.append({"scenario_id": scenario_id, "minute": minute,
                                       "pressure_rel": pressure, "output_rel": output, "T": tone})
            if minute in crt:
                pairs.append((output, crt[minute]))
                against_pressure.append((pressure, crt[minute]))
        values = sorted(lactate.values())
        ranges.append({"scenario_id": scenario_id, "lactate_low": values[0], "lactate_high": values[-1],
                       "lactate_range": round(values[-1] - values[0], 4)})
        for target, bucket, key in ((pairs, fits, "slope_s_per_unit_of_output"),
                                    (against_pressure, control_fits, "slope_s_per_unit_of_pressure")):
            if len(target) < 3:
                continue
            xs = [x for x, _ in target]
            spread = sum((x - statistics.fmean(xs)) ** 2 for x in xs)
            if spread <= 1e-12:
                continue
            mean_x, mean_y = statistics.fmean(xs), statistics.fmean([y for _, y in target])
            slope = sum((x - mean_x) * (y - mean_y) for x, y in target) / spread
            intercept = mean_y - slope * mean_x
            bucket.append({"scenario_id": scenario_id, key: round(slope, 4),
                           "largest_residual_s": round(max(abs(intercept + slope * x - y) for x, y in target), 5),
                           "points": len(target)})
    return {
        "minutes": equal + differ,
        "pressure_equals_output": equal,
        "pressure_differs_from_output": differ,
        "and_the_difference_is_exactly_the_tone": by_tone,
        "exceptions": exceptions,
        "refill_against_output": {"trajectories": len(fits),
                                  "largest_residual_s": max(fit["largest_residual_s"] for fit in fits) if fits else None,
                                  "slopes": sorted({fit["slope_s_per_unit_of_output"] for fit in fits}),
                                  "fits": fits},
        #: El control del ajuste: el MISMO relleno contra la presión relativa. Si el residuo de arriba fuera un
        #: artefacto de ajustar cualquier cosa, éste saldría igual de pequeño.
        "refill_against_pressure": {"trajectories": len(control_fits),
                                    "largest_residual_s": max(fit["largest_residual_s"] for fit in control_fits) if control_fits else None,
                                    "slopes": sorted({fit["slope_s_per_unit_of_pressure"] for fit in control_fits})},
        "lactate": {"widest_range_mmol_l": max(row["lactate_range"] for row in ranges) if ranges else None,
                    "trajectories_that_never_move": [row["scenario_id"] for row in ranges if row["lactate_range"] == 0],
                    "ranges": ranges},
        "what_this_measures": ("Si los tres nombres son tres cosas con evidencia separada. No dice cuál de los dos "
                               "motores acierta, y no propone ninguna fisiología."),
    }


def legacy_separation(case_id: str = "gi_bleed_57m", *, seed: int = e2e.SEED) -> dict:
    """La misma pregunta en el motor heredado, que es lo que el residente ve, medida sobre el encuentro real.

    Se juega el vasopresor solo: si el relleno y la frecuencia quedan IDÉNTICOS a no hacer nada mientras la presión
    sube, entonces en esa lectura la presión y la perfusión no comparten vía, y la disociación no es un transitorio.
    """
    found = what_follows(case_id, seed=seed)
    identical = found["fields_identical_to_waiting_at_every_minute"]
    return {"case_id": str(case_id),
            "under_the_vasopressor_identical_to_waiting": identical["norepinephrine"],
            "under_red_cells_identical_to_waiting": identical["blood"],
            "pressure_gain": found["pressure_gain"],
            "engine_of_record": LEGACY_ENGINE}


# == 8 · qué lecturas llevan hoy su motor de registro ===========================================================
#: Cómo se cuenta un lector: por coincidencia textual, no por grafo de llamadas. Se declara porque el número que
#: sale de aquí es una cota inferior de lo que habría que enchufar, no un censo exacto.
READ_PATTERN = re.compile(r"""(?:\.get\(\s*["'](?:%s)["']|\[["'](?:%s)["']\])""" % ("|".join(("sbp", "dbp", "map")),
                                                                                   "|".join(("sbp", "dbp", "map"))))
MENTAL_PATTERN = re.compile(r"""(?:\.get\(\s*["']mental_status["']|\[["']mental_status["']\])""")


def reader_census(root: pathlib.Path | None = None) -> dict:
    """Cuántos módulos de la aplicación leen el dominio de presión, y cuántos pasan por una vista explícita.

    La comparación que importa: `mental_status` —el otro campo que una autoridad de desarrollo escribiría— ya tiene
    su capa de vista explícita, con lectores enrutados y una compuerta que falla cerrado (`observable_view.py`). El
    dominio de presión, que es el único que una autoridad certificada escribe HOY, no tiene ninguna.
    """
    import observable_view as ov
    base = pathlib.Path(root or ROOT)
    modules = sorted(path for path in base.glob("*.py") if not path.name.startswith("test_"))
    pressure, mental = {}, {}
    for path in modules:
        source = path.read_text(encoding="utf-8")
        hits = len(READ_PATTERN.findall(source))
        if hits:
            pressure[path.name] = hits
        hits = len(MENTAL_PATTERN.findall(source))
        if hits:
            mental[path.name] = hits
    return {
        "application_root_modules": len(modules),
        "pressure_domain": {"modules": len(pressure), "reads": sum(pressure.values()),
                            "busiest": sorted(pressure.items(), key=lambda item: (-item[1], item[0]))[:5]},
        "mental_status": {"modules": len(mental), "reads": sum(mental.values()),
                          "routed_readers": len(ov.ROUTED_READERS),
                          "readers_allowed_the_common_view": len(ov.COMMON_VIEW_READERS)},
        # FD-ROUTE-01 (adaptación declarada): el dominio de presión YA tiene su vista explícita
        # (`physiology_view`, el primer lote experimental de enrutado), así que este número se lee de ella
        # igual que el de `mental_status` se lee de `observable_view`. Era un cero escrito a mano.
        "pressure_domain_routed_readers": len(__import__("physiology_view").ROUTED_READERS),
        "how_it_is_counted": ("Por coincidencia textual de una lectura del campo (`.get(\"sbp\")` o `[\"sbp\"]`) en "
                              "los módulos raíz de la aplicación. No es un grafo de llamadas: es una cota inferior "
                              "de lo que habría que enrutar."),
        "what_passes_through_this_gate_today": 0,
    }


# == 9 · todo lo medido, en una estructura ======================================================================
def measured(*, seed: int = e2e.SEED) -> dict:
    """Todo lo que este módulo mide. Nada de aquí se teclea: sale del motor, del registro o de las fuentes."""
    stored = stored_set()
    gate = tr.certified_gate("gi_bleed_57m", seed=seed)
    return {
        "schema": SCHEMA, "state": PROPOSED, "seed": int(seed), "what_it_is_not": WHAT_IT_IS_NOT,
        "runtime_authority": runtime_authority_is_off(),
        "grants": published_grants(),
        "superseded_grants": superseded_grants(),
        #: Lo que la medición de `TD-227` nombra hoy como concesión que gobernaría el canal y la orden. Se lee de
        #: ella, no se corrige aquí: `TD-295` lo registra.
        "certified_domain_names": [name for name in (tr.certified_domain("gi_bleed_57m")["pressure_grant"],
                                                     tr.certified_domain("gi_bleed_57m")["norepinephrine_grant"])
                                   if name],
        "certified_gate": gate,
        "controls": controls(),
        "inventory": [inventory(case_id, seed=seed) for case_id in GI_CASES],
        "stored": {"set_id": stored["set_id"], "digest": stored["digest"], "path": stored["path"],
                   "trajectories": len(stored["items"]),
                   "that_repeat_another_course": sorted(key for key, item in stored["items"].items()
                                                        if item.get("same_course_as")),
                   "with_a_step_the_encounter_never_reached": sorted(key for key, item in stored["items"].items()
                                                                    if item.get("not_reached")),
                   "limitations": [row["id"] for row in stored["limitations"]]},
        "sequence_in_the_core": sequence_in_the_core(stored),
        "sequence_at_the_decision_points": sequence_at_the_decision_points(stored),
        "what_follows": what_follows(seed=seed),
        "separation": separation(stored),
        "legacy_separation": legacy_separation(seed=seed),
        "reader_census": reader_census(),
        "deterministic": {"model_calls": 0, "random": False, "clock": False},
    }


def measurement_fingerprint(found: Mapping) -> str:
    """El digesto de exactamente lo que el documento ENSEÑA, en valores clínicos.

    No entra la versión del código ni ningún digesto del registro: la huella tiene que cambiar cuando cambia una
    MEDICIÓN, no cuando cambia el commit.
    """
    body = {
        "inventory": [{"case": item["case_id"],
                       "fields": item["visible_fields"],
                       "interventions": [{"class": row["class"], "declared": row["the_family_declares_it"],
                                          "moves": row["fields_that_move"],
                                          "first": row["first_minute_that_differs_from_waiting"],
                                          "certified_order": row["a_certified_path_names_this_order"]}
                                         for row in item["interventions"]]}
                      for item in found["inventory"]],
        "sequence": {"core": found["sequence_in_the_core"]["occurrences"],
                     "core_trajectories": found["sequence_in_the_core"]["trajectories"],
                     "points": {key: found["sequence_at_the_decision_points"][key]
                                for key in ("decision_point_pairs", "in_the_core", "in_the_room", "in_both",
                                            "only_in_the_core", "only_in_the_room", "normal_refill_room",
                                            "normal_refill_core", "decision_points")}},
        "what_follows": {"identical": found["what_follows"]["fields_identical_to_waiting_at_every_minute"],
                         "gain": found["what_follows"]["pressure_gain"]},
        "separation": {key: found["separation"][key]
                       for key in ("minutes", "pressure_equals_output", "pressure_differs_from_output",
                                   "and_the_difference_is_exactly_the_tone")}
                      | {"refill": {key: found["separation"]["refill_against_output"][key]
                                    for key in ("trajectories", "largest_residual_s", "slopes")},
                         "refill_control": found["separation"]["refill_against_pressure"]["largest_residual_s"],
                         "lactate": found["separation"]["lactate"]["widest_range_mmol_l"]},
        "grants": {"live": sorted(found["grants"]), "superseded": len(found["superseded_grants"]),
                   "named_by_td227": found["certified_domain_names"]},
        "census": {"modules": found["reader_census"]["pressure_domain"]["modules"],
                   "reads": found["reader_census"]["pressure_domain"]["reads"],
                   "routed": found["reader_census"]["pressure_domain_routed_readers"]},
        "runtime_authority": found["runtime_authority"]["common_core_runtime_authority"],
    }
    canonical = json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False)
    return hashlib.sha256(canonical.encode("ascii")).hexdigest()


# == 10 · el documento ==========================================================================================
#: Dónde vive el documento publicado. Una prueba compara sus bytes con los de `render_all()`.
DOCUMENT = "docs/PHASE3_PHYSIOLOGY_PROVENANCE.md"

#: Los nombres en español de los campos de la sala. Se reutilizan los del paquete docente; los que falten salen
#: con su nombre técnico y una prueba lo comprueba, en vez de inventar una traducción aquí.
FIELD_LABEL: dict = dict(pack.FIELD_LABEL)

HEADER = """# La procedencia fisiológica de cada valor, y la mezcla que falla cerrado (`TD-227`)

**Qué es.** El mecanismo y la medición de una sola frase del mandato docente: «no presentes respuestas del motor
heredado como respuestas certificadas del núcleo común». Lleva cuatro cosas: un eje de procedencia nuevo —el motor
de registro de cada valor—, una compuerta que rechaza una lectura que junta dos motores sin declararlo y **nombra
el campo**, el inventario medido de los dos casos de hemorragia digestiva campo por campo e intervención por
intervención, y la verificación de la secuencia que el mandato pide mirar en `R2-01`: presión que sube sin mejoría
concordante de flujo y perfusión.

**Qué no es.** No es una pantalla. **Ninguna lectura de la aplicación pasa hoy por esta compuerta**: enchufarla es
una decisión docente y arquitectónica que este documento deja medida y nombrada, no tomada. No hay fisiología
nueva, ningún parámetro elegido ni calibrado, ninguna autoridad ampliada, ninguna concesión ni instantánea tocada,
ninguna IA y ningún puntaje. Medir la compuerta de la autoridad no la abre.

---
"""


def _yes(value: Any) -> str:
    return "sí" if value else "no"


def _field_name(field: str) -> str:
    return FIELD_LABEL.get(field, f"`{field}`")


def render_layer(found: Mapping) -> str:
    """Sección 1: qué es la capa, y los controles que la sostienen."""
    controls_found = found["controls"]
    refusals = {key: value for key, value in controls_found.items() if isinstance(value, str)}
    allowed = controls_found["the_declared_mix_is_allowed"]
    lines = ["## 1 · La capa: un valor no sale sin decir qué motor lo produjo", "",
             "El eje es **el motor de registro**. Son cuatro, y sólo uno puede producir un valor certificado:", ""]
    for name in (LEGACY_ENGINE, COMMON_CORE_SHADOW, CERTIFIED_AUTHORITY, NOT_MODELLED):
        mark = " — **el único que puede ser certificado**, y sólo con su testigo" if name in CERTIFIED_ENGINES else ""
        lines.append(f"- `{name}` — {ENGINES[name]}{mark}.")
    lines += ["", ("Las procedencias de la lectura heredada **no se reescriben**: son literalmente las de `TD-227` "
                   f"(`test_case_trajectories.PROVENANCE`), y esta capa añade {len(PROVENANCE) - len(tr.PROVENANCE)} "
                   "—una por cada motor que aquélla no nombraba—. El eje de *cómo* se obtuvo un valor (`OBSERVED`, "
                   "`AUTHORED`, `MODEL_DERIVED`, …) sigue siendo el del registro determinista (`clinical_trace.py`) "
                   "y no se duplica: un mismo valor puede llevar los dos ejes, que responden a preguntas "
                   "distintas —de dónde se leyó, y qué motor lo calculó—."), "",
              ("**Lo que hace imposible la confusión, y no sólo improbable.** `certified` no es un campo que se "
               "escriba: es una propiedad derivada del motor, y el motor certificado exige un testigo cuya "
               "concesión, caso, canal, entorno y minuto comprometido se **leen del repositorio**. Una lectura que "
               "junta dos motores sólo sale si los declara. Los controles son **positivos**: los casos "
               "prohibidos se construyen y se comprueba que la compuerta los rechaza, en vez de dar por hecho que "
               "nadie los construirá."), "",
              f"**Los {len(refusals)} casos que la compuerta rechaza, con el mensaje que da cada uno:**", ""]
    for key in sorted(refusals):
        lines.append(f"- `{key}` → «{refusals[key]}».")
    lines += ["", ("**El control del control.** La misma mezcla del vasopresor, declarada, sí sale: "
                   f"`{'`, `'.join(allowed['engines'])}`, con la concesión `{allowed['grants'][0]}`, el campo "
                   f"certificado `{allowed['certified_fields'][0]}` y el no certificado "
                   f"`{allowed['uncertified_fields'][0]}`, cada uno con su procedencia. Si la compuerta rechazara "
                   "todo, no serviría de nada."), ""]
    return "\n".join(lines).rstrip() + "\n"


def render_inventory(found: Mapping) -> str:
    """Sección 2: el inventario, por caso, por intervención y por campo."""
    lines = ["## 2 · El inventario medido de los dos casos de hemorragia digestiva", "",
             ("Jugado sobre el encuentro real, no leído de una lista: el mismo arribo dos veces —con la "
              "intervención y sólo esperando— cada "
              f"{tr.CONTROL_STEP_MINUTES} minutos hasta el minuto {tr.HORIZON_MINUTES}. Un campo «se mueve» bajo "
              "una intervención cuando las dos lecturas difieren en algún minuto; no hay umbral."), ""]
    live = found["grants"]
    pressure_grant = next(name for name, block in live.items() if not block["orders"])
    order_grant = next(name for name, block in live.items() if block["orders"])
    lines += [("**Qué concesión gobierna, resuelta y no escrita.** Las vigentes son "
               f"`{pressure_grant}` (versión {live[pressure_grant]['version']}) para los canales de presión y "
               f"`{order_grant}` (versión {live[order_grant]['version']}) para la orden de vasopresor, con "
               f"{len(found['superseded_grants'])} versiones sustituidas entre las dos. Se resuelven por la "
               "indirección del repositorio (`test_grant_version.live`), no por una constante. La medición de "
               "`TD-227` nombraba dos versiones **sustituidas**, escritas como constantes; desde el cierre de "
               "`TD-295` resuelve también por la indirección y nombra `"
               + "` y `".join(found["certified_domain_names"]) + "`, que son las vigentes. El alcance no cambió "
               "—mismos canales, mismos casos, mismo entorno—: cambió el nombre que se cita."), ""]
    for item in found["inventory"]:
        grant = item["certified_domain"]
        lines += [f"### `{item['case_id']}`", "",
                  (f"La familia declara modelar {', '.join(f'`{name}`' for name in item['declared_actions'])}. La "
                   f"sala muestra {len(item['visible_fields'])} campos. La concesión de presión vigente nombra los "
                   f"canales {', '.join(f'`{name}`' for name in live[pressure_grant]['domain'])}, y la del "
                   f"vasopresor nombra la orden "
                   f"{', '.join(f'`{name}`' for name in live[order_grant]['orders'])}; las dos nombran este caso: "
                   f"{_yes(str(item['case_id']) in live[order_grant]['cases'])}."), "",
                  "| Intervención | ¿la familia la declara? | ¿una vía certificada la nombra? | primer minuto que difiere de esperar | campos que mueve | campos que no mueve |",
                  "|---|---|---|---|---|---|"]
        for row in item["interventions"]:
            moves = ", ".join(_field_name(name) for name in row["fields_that_move"]) or "**ninguno**"
            never = len(row["fields_that_never_move"])
            first = row["first_minute_that_differs_from_waiting"]
            lines.append(f"| `{row['class']}` | {_yes(row['the_family_declares_it'])} | "
                         f"{_yes(row['a_certified_path_names_this_order'])} | "
                         f"{'—' if first is None else first} | {moves} | {never} |")
        lines += ["", ("«Se mueve» no dice **cuánto**: sin umbral, una décima cuenta igual que treinta milímetros. "
                        f"Al final del alcance medido (minuto {tr.HORIZON_MINUTES}), presión sistólica y relleno "
                        "capilar de cada intervención, al lado de esperar sin intervenir:"), "",
                  "| Intervención | presión sistólica | relleno capilar |", "|---|---|---|"]
        first = item["interventions"][0]["per_field"]
        waiting = {entry["field"]: entry["waiting_at_the_end"] for entry in first}
        lines.append(f"| *esperar sin intervenir* | {waiting['sbp']} mmHg | {waiting['crt']} s |")
        for row in item["interventions"]:
            ends = {entry["field"]: entry["with_it_at_the_end"] for entry in row["per_field"]}
            lines.append(f"| `{row['class']}` | {ends['sbp']} mmHg | {ends['crt']} s |")
        lines += ["", "Y por campo, el motor de registro de hoy y el que daría la configuración de desarrollo publicada:", "",
                  "| Campo | motor de registro hoy | procedencia bajo la orden de vasopresor | ¿la nombra una concesión? | motor bajo la configuración publicada | ¿se mueve con el vasopresor? | ¿con los glóbulos? |",
                  "|---|---|---|---|---|---|---|"]
        by_class = {row["class"]: {entry["field"]: entry for entry in row["per_field"]}
                    for row in item["interventions"]}
        for field in item["visible_fields"]:
            entry = by_class["norepinephrine"][field]
            lines.append(
                f"| {_field_name(field)} | `{entry['engine_of_record_today']}` | `{entry['provenance_today']}` | "
                f"{_yes(entry['a_certified_path_names_this_channel'])} | "
                f"`{entry['the_engine_the_published_configuration_would_give_it']}` | "
                f"{_yes(entry['moves_under_this_intervention'])} | "
                f"{_yes(by_class['blood'][field]['moves_under_this_intervention'])} |")
        lines.append("")
    lines += [("**Lo que la tabla dice y hay que leer entero.** Hoy **todos** los campos de los dos casos salen del "
               "motor heredado, el vasopresor incluido, que no está entre las acciones que la familia declara. Bajo "
               "la configuración de desarrollo publicada, los tres canales de presión —y sólo ésos— los gobernaría "
               "una autoridad certificada: es decir, en los dos casos la lectura que el residente ve quedaría "
               "**partida entre dos motores dentro de la misma pantalla**, con la presión certificada y todo lo "
               "demás no, y hoy nada en la lectura lo dice. Esa es la frontera por canal que `TD-242` nombró y que "
               "este inventario mide campo por campo."), ""]
    return "\n".join(lines).rstrip() + "\n"


def render_sequence(found: Mapping) -> str:
    """Sección 3: la secuencia que el mandato pide verificar, en los dos motores y en lo que pasa después."""
    core = found["sequence_in_the_core"]
    points = found["sequence_at_the_decision_points"]
    follows = found["what_follows"]
    identical = follows["fields_identical_to_waiting_at_every_minute"]["norepinephrine"]
    gain = follows["pressure_gain"]["norepinephrine"]
    blood_gain = follows["pressure_gain"]["blood"]
    opposite = [row for row in points["rows"] if row["in_the_core"] and not row["in_the_room"]]
    readable = [row for row in core["rows"] if None not in row["output_rel"]]
    worst = max(readable, key=lambda row: (row["sbp"][1] - row["sbp"][0]))
    lines = ["## 3 · `R2-01` · la secuencia posterior a un aumento de presión que los otros indicadores no acompañan", "",
             f"**La secuencia, definida una vez:** {SEQUENCE}. Medida sobre las "
             f"{core['steps']} transiciones de minuto de las {found['stored']['trajectories']} "
             f"trayectorias **ya certificadas y almacenadas** del conjunto `{found['stored']['set_id']}`, cargado y "
             f"verificado por el lector docente real (digesto `{found['stored']['digest'][:12]}…`).", "",
             ("**Ocurre.** No hubo que fabricarla y no se tocó ningún parámetro. Antes del número, lo que el propio "
              f"registro declara de su conjunto: {len(found['stored']['that_repeat_another_course'])} de "
              f"{found['stored']['trajectories']} trayectorias repiten el curso de otra porque un paso de su plan "
              f"nunca se alcanzó ({', '.join('`' + name + '`' for name in found['stored']['that_repeat_another_course'])}), "
              "así que los cursos distintos son menos que las pantallas:"), "",
             f"- en la serie del núcleo común, **{core['occurrences']} pasos** de "
             f"**{len(core['trajectories'])} de 20** trayectorias;",
             f"- en los puntos de decisión —el muestreo que de verdad se lee—, **{points['in_the_core']} de "
             f"{points['decision_point_pairs']}** pares en el núcleo y **{points['in_the_room']} de "
             f"{points['decision_point_pairs']}** en la sala, con {points['in_both']} coincidentes;",
             f"- el paso más ancho medido: `{worst['scenario_id']}`, del minuto {worst['from_minute']} al "
             f"{worst['to_minute']}: la sistólica del núcleo pasa de {worst['sbp'][0]} a {worst['sbp'][1]} mmHg y el "
             f"relleno de {worst['crt_s'][0]} a {worst['crt_s'][1]} s, con el gasto relativo cayendo de "
             f"{worst['output_rel'][0]:.3f} a {worst['output_rel'][1]:.3f} y el lactato quieto en "
             f"{worst['lactate'][1]}.", "",
             ("**Y qué pasa después, que es lo que el mandato pide verificar.** Medido en la lectura que el "
              "residente ve —la del motor heredado— jugando el vasopresor solo contra no hacer nada, en "
              f"`{follows['case_id']}`: la sistólica queda **+{gain[min(gain)]} mmHg** en el minuto {min(gain)} y "
              f"**+{gain[max(gain)]} mmHg** en el minuto {max(gain)} —la ganancia no se erosiona, aunque la presión "
              "absoluta siga cayendo con el sangrado—, mientras "
              + ", ".join(_field_name(name) for name in identical) +
              " quedan **idénticos a no haber intervenido en todos los minutos medidos**, cifra por cifra. No es "
              "que mejoren poco: no se mueven. Con los glóbulos, en el mismo caso y los mismos minutos, la "
              f"ganancia va de +{blood_gain[min(blood_gain)]} a +{blood_gain[max(blood_gain)]} mmHg y los otros "
              "indicadores sí acompañan, de modo que la disociación no es una propiedad del horizonte."), "",
             "| Minuto | esperar sin intervenir | con el vasopresor | con los glóbulos |", "|---|---|---|---|"]
    for row in follows["rows"]:
        if row["minute"] not in (5, 15, 30, 60):
            continue
        def _cell(block: Mapping) -> str:
            return (f"PAS {block['sbp']} · FC {block['hr']} · relleno {block['crt']} s · "
                    f"FR {block['respiratory_rate']}")
        lines.append(f"| {row['minute']} | {_cell(row['waiting'])} | {_cell(row['norepinephrine'])} | "
                     f"{_cell(row['blood'])} |")
    lines += ["", ("**El hallazgo de procedencia, que es el que importa aquí.** La secuencia existe en los dos "
                   "motores, y **no en los mismos pasos**: en "
                   f"{points['only_in_the_core']} de los {points['in_the_core']} pares en que la serie del núcleo "
                   "la enseña, la sala enseña **lo contrario** —el relleno mejorando— en el mismo minuto del mismo "
                   "encuentro."), ""]
    if opposite:
        lines += ["| Trayectoria | minutos | núcleo: presión → relleno | sala: presión → relleno |", "|---|---|---|---|"]
        for row in opposite:
            lines.append(
                f"| `{row['scenario_id']}` | {row['from_minute']} → {row['to_minute']} | "
                f"{row['core']['sbp'][0]:.0f}→{row['core']['sbp'][1]:.0f} mmHg · "
                f"{row['core']['crt_s'][0]}→{row['core']['crt_s'][1]} s | "
                f"{row['room']['sbp'][0]}→{row['room']['sbp'][1]} mmHg · "
                f"{row['room']['crt_s'][0]}→{row['room']['crt_s'][1]} s |")
        lines.append("")
    lines += [(f"Y el fondo del asunto: el relleno de la sala está por **debajo de 3 s** —perfusión normal— en "
               f"**{points['normal_refill_room']} de {points['decision_points']}** puntos de decisión con el "
               f"sangrado no controlado, y el del núcleo en **{points['normal_refill_core']} de "
               f"{points['decision_points']}**. Quien lea la secuencia en una pantalla sin saber de qué motor sale "
               "cada número no está leyendo una fisiología: está leyendo dos."), "",
              ("**Lo que esta sección no hace.** No elige cuál de los dos motores acierta —`TD-242` y la revisión "
               "preliminar de E4 ya dejaron medido que ninguno lo hace—, no recalibra nada y no amplía el "
               "horizonte para que la secuencia se vea mejor."), ""]
    return "\n".join(lines).rstrip() + "\n"


def render_separation(found: Mapping) -> str:
    """Sección 4: presión, flujo y perfusión, y dónde el modelo no los separa."""
    sep = found["separation"]
    refill = sep["refill_against_output"]
    legacy = found["legacy_separation"]
    lines = ["## 4 · Presión, flujo y perfusión: tres nombres, dos cantidades y una reparametrización", "",
             ("El encargo pide tratarlos como tres cosas con evidencia separada. Medido sobre los "
              f"{sep['minutes']} minutos de mecanismo que el registro almacenado trae:"), "",
             f"- **presión y flujo son el mismo número en {sep['pressure_equals_output']} de {sep['minutes']} "
             f"minutos**, exactamente iguales;",
             f"- en los {sep['pressure_differs_from_output']} restantes difieren, y en "
             f"**{sep['and_the_difference_is_exactly_the_tone']} de {sep['pressure_differs_from_output']}** la "
             f"diferencia es **exactamente el tono** (`pressure_rel = output_rel × T`, con "
             f"{len(sep['exceptions'])} excepciones). Lo único que separa la presión del flujo en este modelo es el "
             "vasopresor;",
             f"- **la perfusión no añade evidencia al flujo**: el relleno capilar es una función afín del gasto "
             f"relativo en **{refill['trajectories']} de 20** trayectorias, con un residuo máximo de "
             f"**{refill['largest_residual_s']} s** y pendientes entre {min(refill['slopes'])} y "
             f"{max(refill['slopes'])} s por unidad de gasto. Es el mismo número en otras unidades, más la "
             "constante de llegada;",
             f"- **y el control de ese ajuste**: el mismo relleno contra la **presión** relativa deja un residuo "
             f"máximo de **{sep['refill_against_pressure']['largest_residual_s']} s** —"
             f"{round(sep['refill_against_pressure']['largest_residual_s'] / refill['largest_residual_s']):d} veces "
             f"mayor— con pendientes de {min(sep['refill_against_pressure']['slopes'])} a "
             f"{max(sep['refill_against_pressure']['slopes'])}. El relleno **es** el flujo y **no es** la presión: "
             "no es un artefacto de ajustar cualquier cosa;",
             f"- **el lactato, que sería la evidencia separada, no se mueve**: su recorrido más ancho en dos horas "
             f"es {sep['lactate']['widest_range_mmol_l']} mmol/L y en "
             f"{len(sep['lactate']['trajectories_that_never_move'])} de 20 trayectorias no se mueve en absoluto. La "
             "causa aguas arriba está medida y no es de esta línea: los dos casos **no declaran severidad de "
             "llegada**, la deuda compartida vale cero y por eso no hay qué aclarar "
             "(`docs/PHASE3_GI_E4_AI_PRELIMINARY_REVIEW.md`, D0).", "",
             ("**Dónde el modelo no los separa, dicho sin rodeos.** En el núcleo común hay **dos** cantidades "
              "independientes —el gasto y el tono— presentadas con **tres** nombres: la presión es el gasto por el "
              "tono y la perfusión es el gasto reescalado. El único eje que de verdad separa presión de perfusión "
              "es el vasopresor, y es justo el que produce la secuencia de la sección 3."), "",
             ("**Y en la lectura que el residente ve.** Medido sobre el encuentro real de "
              f"`{legacy['case_id']}`: con el vasopresor solo, "
              + ", ".join(_field_name(name) for name in legacy["under_the_vasopressor_identical_to_waiting"]) +
              " son **idénticos a no intervenir**, mientras la presión sube. En el motor heredado la presión y la "
              "perfusión tampoco comparten vía —el refuerzo del vasopresor entra en la presión y no toca el "
              "relleno—, de modo que los dos motores separan presión de perfusión **por el mismo sitio** y "
              "discrepan en el valor, no en la estructura."), ""]
    return "\n".join(lines).rstrip() + "\n"


def render_census(found: Mapping) -> str:
    """Sección 5: qué lecturas pasan hoy por la compuerta, y la asimetría con `mental_status`."""
    census = found["reader_census"]
    pressure, mental = census["pressure_domain"], census["mental_status"]
    lines = ["## 5 · Qué lecturas pasan hoy por la compuerta: ninguna, y lo que costaría", "",
             ("La capa existe y está probada; **no está enchufada**. Decir eso con un número es lo honesto, y el "
              "número es éste:"), "",
             f"- módulos raíz de la aplicación: {census['application_root_modules']};",
             f"- los que leen el dominio de presión (`sbp`, `dbp`, `map`) del estado visible: "
             f"**{pressure['modules']}**, con **{pressure['reads']}** lecturas; los más cargados: "
             + ", ".join(f"`{name}` ({count})" for name, count in pressure["busiest"]) + ";",
             f"- de ésas, las que pasan por una vista explícita que diga de qué motor sale el valor: "
             f"**{census['pressure_domain_routed_readers']}**;",
             f"- las que pasan por esta compuerta: **{census['what_passes_through_this_gate_today']}**.", "",
             ("**La asimetría que esto deja a la vista.** El otro campo que una autoridad de desarrollo escribiría "
              "—`mental_status`— ya tiene su capa de vista explícita desde `P3-211`: "
              f"{mental['modules']} módulos lo leen con {mental['reads']} lecturas, de las que "
              f"{mental['routed_readers']} pasan por `observable_view.mental_status_for(state, reader_id)`, "
              f"{mental['readers_allowed_the_common_view']} tienen permitido ver el valor común, y un intento de "
              "dárselo a un lector congelado se rechaza. El dominio de presión, que es el **único** que una "
              "autoridad certificada escribe hoy de verdad, tiene desde `FD-ROUTE-01` su propia vista explícita "
              f"(`physiology_view`), por la que piden el valor los {census['pressure_domain_routed_readers']} "
              "lectores de los dos lotes de enrutado; el resto del dominio lo consume del campo vivo **sin saber "
              "quién lo puso**, y por eso `UNROUTED_DOMAIN_READERS_REMAIN` sigue siendo la condición estructural "
              "que impide que ningún lector vea el valor del núcleo común."), "",
             ("**Por qué no se enchufó aquí.** Porque no es una línea de código sino una decisión: con "
              f"{pressure['reads']} lecturas, enrutarlas cambia la forma de lo que se congela en cada evento del "
              "encuentro —`app.py::learner_vitals_snapshot` y `app.py::management_state_snapshot`, que son la "
              "persistencia de la que cuelgan la traza, las revisiones y los registros ya sellados— y lo que el "
              "residente ve en su pantalla. Qué se enruta primero, qué ve el residente y qué ve sólo el registro "
              "son decisiones docentes y arquitectónicas que esta línea deja planteadas con su medida."), ""]
    return "\n".join(lines).rstrip() + "\n"


def _gate_sentence(gate: Mapping) -> str:
    """La compuerta de la autoridad acotada de GI, en una frase que es cierta con y sin condiciones que fallen.

    La redacción anterior daba por hecho que FALLA alguna —escribía «y falla » y dejaba el nombre en blanco cuando no
    fallaba ninguna— y leía la compuerta una sola vez, sin decir con qué configuración. Desde la promoción de la
    Enmienda 5 la condición del linaje se cumple, así que la frase nombra las dos lecturas: la de desarrollo, que es
    con la que se mide, y la de un proceso ordinario, que es la que tiene la aplicación.
    """
    ordinary = gate["with_the_ordinary_configuration"]
    held = f"cumple {gate['conditions_that_hold']} de {gate['conditions_in_all']} condiciones"
    if gate["the_ones_that_fail"]:
        development = (f"La compuerta de la autoridad viva de desarrollo de presión de GI {held} y falla "
                       + ", ".join(f"`{name}`" for name in gate["the_ones_that_fail"]) + " (`TD-206`)")
    else:
        development = ("La compuerta de la autoridad viva de desarrollo de presión de GI "
                       f"{held} **con la configuración de desarrollo con que se mide** —banderas del operador, "
                       "entorno y concesión—, que es lo que la decisión docente de FD-P3-203 ya autorizaba y la "
                       "promoción de la Enmienda 5 deja de retener")
    if ordinary["the_ones_that_fail"]:
        return (development + f". En un proceso ORDINARIO, el de la aplicación, cumple "
                f"{ordinary['conditions_that_hold']} de {ordinary['conditions_in_all']} y falla "
                + ", ".join(f"`{name}`" for name in ordinary["the_ones_that_fail"]) + ": **no abre**.")
    return development + ". En un proceso ordinario cumple todas, y eso sería un hallazgo: no es lo medido hoy."


def render_not_done(found: Mapping) -> str:
    gate = found["certified_gate"]
    lines = ["## 6 · Lo que esta línea no hizo", "",
             ("- **No abrió ninguna autoridad.** `COMMON_CORE_RUNTIME_AUTHORITY`, leída de "
              f"`{found['runtime_authority']['read_from']}`: "
              f"`{found['runtime_authority']['common_core_runtime_authority']}`. "
              + _gate_sentence(gate) +
              " Esta capa lo dice midiéndolo, no afirmándolo, y no enciende ninguna de las dos configuraciones."),
             "- **No tocó la fisiología.** Ni un parámetro elegido o calibrado, ni `clinical_core/`, ni el lector, "
             "ni `validation/`, ni los baselines, ni ningún registro sellado de `docs/revision/`.",
             "- **No fabricó la secuencia.** Ocurre en el material que ya estaba almacenado; el mandato prohíbe "
             "expresamente mover la fisiología para producir oportunidades educativas, y no se movió.",
             "- **No cambió ninguna pantalla.** Lo que ve el residente y lo que ve la persona docente es, byte por "
             "byte, lo de antes.",
             "- **No tomó ninguna decisión docente.** Ni sobre si el motor heredado debe seguir ejecutando un "
             "vasopresor que la familia no declara, ni sobre qué lectores se enrutan, ni sobre cuál de los dos "
             "motores acierta en el relleno, la frecuencia o la consciencia.",
             "- **Sin IA.** Ninguna ruta de este módulo llama a ningún modelo.", ""]
    return "\n".join(lines).rstrip() + "\n"


APPENDIX = """---

## Apéndice técnico

- **Dónde está el código.** `test_physiology_provenance.py` (la capa y la medición) y
  `test_phase3_physiology_provenance.py` (las pruebas, con sus controles). El prefijo `test_` es deliberado: las
  guardas que cuentan los módulos raíz de la aplicación lo excluyen, y este módulo no lo importa ningún módulo del
  runtime.
- **De dónde sale cada número.** Del motor real jugado con semilla fija ({seed}) y del registro
  `{record}`, cargado y verificado por el lector docente (`faculty_gi_review.load_set`). Ningún valor clínico de
  este documento está escrito a mano.
- **Determinismo.** {calls} llamadas de IA, sin aleatoriedad y sin reloj. Dos corridas dan los mismos bytes y una
  prueba lo compara.
- **Deuda que este documento nombra.** `TD-206` (el linaje que cierra la compuerta), `TD-227` (los dos proveedores
  de una orden), `TD-242` (la frontera por canal), y las que esta línea abre: `TD-290` a `TD-295`.
- **Huella de lo medido**, para que un cambio de medición no pase inadvertido:

  - `{schema}` → `{fingerprint}`

**Sin:** fisiología nueva, parámetro elegido o calibrado, cambios en `clinical_core/`, el lector, los baselines,
`validation/` ni ningún registro sellado de `docs/revision/`; sin ampliar ninguna autoridad; sin tocar ninguna
concesión ni instantánea; sin cambiar ninguna pantalla; sin IA; sin puntaje, ranking ni tabla de posiciones; sin
iniciar el piloto.
"""


def render_all(*, seed: int = e2e.SEED) -> str:
    """El documento entero, derivado de la medición."""
    found = measured(seed=seed)
    body = "\n\n".join((render_layer(found), render_inventory(found), render_sequence(found),
                        render_separation(found), render_census(found), render_not_done(found)))
    appendix = APPENDIX.format(seed=int(seed), schema=SCHEMA, record=found["stored"]["path"],
                               calls=found["deterministic"]["model_calls"],
                               fingerprint=measurement_fingerprint(found))
    return f"{HEADER}\n{body}\n\n{appendix}"


def write_document(root=None) -> str:
    """Escribe el documento publicado. Herramienta: ninguna prueba la llama para comprobar nada."""
    base = pathlib.Path(root or ROOT)
    path = base / DOCUMENT
    path.write_text(render_all(), encoding="utf-8")
    return str(path)


if __name__ == "__main__":                             # pragma: no cover - el punto de entrada de la herramienta
    print(write_document())
